import AppIntents
import Foundation

// Siri en de app Opdrachten: "Navigeer naar het dal met Skipilot" enzovoort. Een opdracht opent de app en zet
// een actie klaar; de webapp haalt die op (NavPlugin.pending) en voert hem uit.
@available(iOS 16.0, *)
enum SiriAction {
    static func run(_ action: String) {
        NavPlugin.setAction(action)
        NotificationCenter.default.post(name: NavPlugin.actionNote, object: nil)
    }
}

// Een piste, lift of hut bij naam. De webapp geeft de namen van het open skigebied door (NavPlugin.places, siriPlaces in app.js).
@available(iOS 16.0, *)
struct PlaceEntity: AppEntity {
    static let typeDisplayRepresentation: TypeDisplayRepresentation = "Piste, lift of hut"
    static let defaultQuery = PlaceQuery()
    let id: String      // gebied|soort|naam
    let name: String
    let kind: String    // r = piste, l = lift, h = hut
    let area: String
    var displayRepresentation: DisplayRepresentation { DisplayRepresentation(title: "\(name)", subtitle: "\(area)") }
}

@available(iOS 16.0, *)
struct PlaceQuery: EntityStringQuery {
    struct Saved: Decodable {
        struct Item: Decodable { let id: String; let k: String; let n: String }
        let lang: String; let area: String; let items: [Item]
    }
    static func saved() -> Saved? {
        guard let d = UserDefaults.standard.data(forKey: NavPlugin.placesKey) else { return nil }
        return try? JSONDecoder().decode(Saved.self, from: d)
    }
    // Nummers 1 tot en met 60 kent Siri altijd, ook als de app nog nooit open is geweest; * = het skigebied waar je bent.
    static func all() -> [PlaceEntity] {
        let s = saved(), run = runName(s?.lang)
        return (1...60).map { PlaceEntity(id: "*|r|\($0)", name: "\(run) \($0)", kind: "r", area: "Skipilot") }
            + (s?.items ?? []).map { PlaceEntity(id: $0.id, name: $0.n, kind: $0.k, area: s?.area ?? "") }
    }
    private static func runName(_ lang: String?) -> String {
        switch lang ?? String((Locale.preferredLanguages.first ?? "en").prefix(2)) {
        case "nl", "de", "fr": return "Piste"
        case "it", "es", "pt": return "Pista"
        default: return "Run"
        }
    }
    // Wat Siri niet kent, zoekt de app zelf op in het skigebied waar je bent (siriSearch in app.js)
    private static func free(_ text: String) -> PlaceEntity { PlaceEntity(id: "*|q|" + text, name: text, kind: "q", area: "Skipilot") }

    func entities(for identifiers: [String]) async throws -> [PlaceEntity] {
        let want = Set(identifiers)
        return Self.all().filter { want.contains($0.id) } + identifiers.filter { $0.hasPrefix("*|q|") }.map { Self.free(String($0.dropFirst(4))) }
    }
    // Siri mag per app hooguit 1000 zinnen kennen (zinnen maal namen); bij 5 zinnen blijft 150 namen daar ruim onder
    func suggestedEntities() async throws -> [PlaceEntity] { Array(Self.all().prefix(150)) }

    // Zo vergeeflijk mogelijk: zonder accenten, spaties en woorden als "piste", en met een kleine verspreking
    func entities(matching string: String) async throws -> [PlaceEntity] {
        let said = Self.words(string), core = said.filter { !Self.filler.contains($0) }
        let q = (core.isEmpty ? said : core).joined()
        guard !q.isEmpty else { return [] }
        let wantRun = !said.filter { Self.runWords.contains($0) }.isEmpty, wantLift = !said.filter { Self.liftWords.contains($0) }.isEmpty
        let isNumber = q.first?.isNumber ?? false
        var hits: [(PlaceEntity, Double)] = []
        for p in Self.all() {
            let w = Self.words(p.name), c = w.filter { !Self.filler.contains($0) }
            let t = (c.isEmpty ? w : c).joined()
            var score = 0.0
            if t == q { score = 1 }
            else if isNumber { continue }   // een nummer moet precies kloppen: 1 is niet 12
            else if q.count >= 3 && t.contains(q) { score = 0.7 + 0.2 * Double(q.count) / Double(t.count) }
            else if q.count >= 4 {
                let r = 1 - Double(Self.distance(q, t)) / Double(max(q.count, t.count))
                if r >= 0.7 { score = r * 0.85 }
            }
            if score == 0 { continue }
            if (wantRun && p.kind == "r") || (wantLift && p.kind == "l") { score += 0.1 }
            hits.append((p, score))
        }
        if hits.isEmpty { return [Self.free(string)] }
        hits.sort { $0.1 > $1.1 }
        // één duidelijke treffer: niet nog een keer laten kiezen
        if let first = hits.first, first.1 >= 1, hits.count < 2 || hits[1].1 < first.1 { return [first.0] }
        return hits.prefix(8).map { $0.0 }
    }

    static let runWords: Set<String> = ["piste", "pistes", "run", "slope", "abfahrt", "pista", "afdaling"]
    static let liftWords: Set<String> = ["lift", "skilift", "stoeltjeslift", "gondel"]
    static let filler: Set<String> = runWords.union(liftWords).union(["de", "het", "naar", "nummer", "the", "to", "number", "die", "der", "zur", "zum", "la", "le", "numero", "hut", "restaurant"])
    static func words(_ s: String) -> [String] {
        s.folding(options: [.diacriticInsensitive, .caseInsensitive, .widthInsensitive], locale: Locale(identifier: "en"))
            .lowercased().split(whereSeparator: { !$0.isLetter && !$0.isNumber }).map(String.init)
    }
    static func distance(_ a: String, _ b: String) -> Int {
        let x = Array(a), y = Array(b)
        if x.isEmpty || y.isEmpty { return max(x.count, y.count) }
        var row = Array(0...y.count)
        for i in 1...x.count {
            var prev = row[0]; row[0] = i
            for j in 1...y.count {
                let old = row[j]
                row[j] = min(row[j] + 1, row[j - 1] + 1, prev + (x[i - 1] == y[j - 1] ? 0 : 1))
                prev = old
            }
        }
        return row[y.count]
    }
}

@available(iOS 16.0, *)
struct GoToIntent: AppIntent {
    static let title: LocalizedStringResource = "Navigeer naar piste, lift of hut"
    static let description = IntentDescription("Start de navigatie naar een piste, lift of hut in je skigebied.")
    static let openAppWhenRun: Bool = true
    @Parameter(title: "Bestemming") var place: PlaceEntity?
    @MainActor func perform() async throws -> some IntentResult {
        guard let p = place else { throw $place.needsValueError(IntentDialog(stringLiteral: Self.ask())) }
        SiriAction.run("go|" + p.id)
        return .result()
    }
    private static func ask() -> String {
        switch PlaceQuery.saved()?.lang ?? "en" {
        case "nl": return "Naar welke piste, lift of hut?"
        case "de": return "Zu welcher Piste, welchem Lift oder welcher Hütte?"
        case "fr": return "Vers quelle piste, remontée ou quel refuge ?"
        case "it": return "Verso quale pista, impianto o rifugio?"
        case "es": return "¿A qué pista, remonte o refugio?"
        default: return "Which run, lift or hut?"
        }
    }
}

@available(iOS 16.0, *)
struct ValleyIntent: AppIntent {
    static let title: LocalizedStringResource = "Naar het dal"
    static let description = IntentDescription("Navigeer vanaf je plek naar het dal.")
    static let openAppWhenRun: Bool = true
    @MainActor func perform() async throws -> some IntentResult { SiriAction.run("valley"); return .result() }
}

@available(iOS 16.0, *)
struct HutIntent: AppIntent {
    static let title: LocalizedStringResource = "Naar de dichtstbijzijnde hut"
    static let description = IntentDescription("Navigeer naar de hut of het restaurant dat het dichtst bij je is.")
    static let openAppWhenRun: Bool = true
    @MainActor func perform() async throws -> some IntentResult { SiriAction.run("hut"); return .result() }
}

@available(iOS 16.0, *)
struct HomeIntent: AppIntent {
    static let title: LocalizedStringResource = "Naar mijn verblijf"
    static let description = IntentDescription("Navigeer naar je hotel of appartement (ingesteld in Skipilot).")
    static let openAppWhenRun: Bool = true
    @MainActor func perform() async throws -> some IntentResult { SiriAction.run("home"); return .result() }
}

@available(iOS 16.0, *)
struct StopIntent: AppIntent {
    static let title: LocalizedStringResource = "Stop navigatie"
    static let description = IntentDescription("Stop de navigatie in Skipilot.")
    static let openAppWhenRun: Bool = true
    @MainActor func perform() async throws -> some IntentResult { SiriAction.run("stop"); return .result() }
}

@available(iOS 16.0, *)
struct StartDayIntent: AppIntent {
    static let title: LocalizedStringResource = "Begin skidag"
    static let description = IntentDescription("Start het skidagboek: kilometers, hoogtemeters en topsnelheid.")
    static let openAppWhenRun: Bool = true
    @MainActor func perform() async throws -> some IntentResult { SiriAction.run("rec"); return .result() }
}

@available(iOS 16.0, *)
struct StopDayIntent: AppIntent {
    static let title: LocalizedStringResource = "Stop skidag"
    static let description = IntentDescription("Stop het skidagboek en bewaar je dag.")
    static let openAppWhenRun: Bool = true
    @MainActor func perform() async throws -> some IntentResult { SiriAction.run("recstop"); return .result() }
}

// zonder de app te openen: Siri leest je kilometers van vandaag voor (uit de gedeelde gegevens van de widget)
@available(iOS 16.0, *)
struct KmTodayIntent: AppIntent {
    static let title: LocalizedStringResource = "Kilometers van vandaag"
    static let description = IntentDescription("Hoeveel heb je vandaag geskied?")
    static let openAppWhenRun: Bool = false
    func perform() async throws -> some IntentResult & ProvidesDialog {
        struct D: Decodable { let date: String; let km: Double; let hm: Double; let runs: Int; let vmax: Double; let lang: String? }
        let f = DateFormatter(); f.dateFormat = "yyyyMMdd"
        guard let s = UserDefaults(suiteName: WidgetPlugin.group)?.string(forKey: "day"), let d = try? JSONDecoder().decode(D.self, from: Data(s.utf8)), d.date == f.string(from: Date()) else {
            return .result(dialog: "Je hebt vandaag nog geen skidag opgenomen.")
        }
        let km = String(format: "%.1f", d.km), hm = Int(d.hm.rounded()), v = Int(d.vmax.rounded())
        switch d.lang {
        case "en": return .result(dialog: "Today you skied \(km) km, \(hm) metres down in \(d.runs) runs. Top speed \(v) km/h.")
        case "de": return .result(dialog: "Heute bist du \(km) km gefahren, \(hm) Höhenmeter in \(d.runs) Abfahrten. Höchstgeschwindigkeit \(v) km/h.")
        default: return .result(dialog: "Vandaag skiede je \(km) km, \(hm) meter omlaag in \(d.runs) afdalingen. Topsnelheid \(v) km/u.")
        }
    }
}

@available(iOS 16.0, *)
struct SkipilotShortcuts: AppShortcutsProvider {
    static var appShortcuts: [AppShortcut] {
        AppShortcut(intent: GoToIntent(), phrases: [
            "Navigeer naar \(\.$place) met \(.applicationName)", "Ga naar \(\.$place) met \(.applicationName)", "\(.applicationName) naar \(\.$place)",
            "Take me to \(\.$place) with \(.applicationName)", "Bring mich zu \(\.$place) mit \(.applicationName)",
            "Navigeer met \(.applicationName)", "Navigate with \(.applicationName)", "Navigiere mit \(.applicationName)"
        ])
        AppShortcut(intent: ValleyIntent(), phrases: [
            "Navigeer naar het dal met \(.applicationName)", "\(.applicationName) naar het dal",
            "Take me to the valley with \(.applicationName)", "Bring mich ins Tal mit \(.applicationName)"
        ])
        AppShortcut(intent: HutIntent(), phrases: [
            "Navigeer naar de dichtstbijzijnde hut met \(.applicationName)", "\(.applicationName) naar een hut",
            "Take me to the nearest hut with \(.applicationName)", "Bring mich zur nächsten Hütte mit \(.applicationName)"
        ])
        AppShortcut(intent: HomeIntent(), phrases: [
            "Navigeer naar mijn verblijf met \(.applicationName)", "\(.applicationName) naar huis",
            "Take me home with \(.applicationName)", "Bring mich zur Unterkunft mit \(.applicationName)"
        ])
        AppShortcut(intent: StartDayIntent(), phrases: [
            "Begin skidag met \(.applicationName)", "Start mijn skidag in \(.applicationName)",
            "Start my ski day with \(.applicationName)", "Starte meinen Skitag mit \(.applicationName)"
        ])
        AppShortcut(intent: StopDayIntent(), phrases: [
            "Stop skidag in \(.applicationName)", "Stop my ski day in \(.applicationName)", "Skitag beenden in \(.applicationName)"
        ])
        AppShortcut(intent: KmTodayIntent(), phrases: [
            "Hoeveel heb ik geskied met \(.applicationName)", "Kilometers vandaag in \(.applicationName)",
            "How far did I ski with \(.applicationName)", "Wie weit bin ich gefahren mit \(.applicationName)"
        ])
        AppShortcut(intent: StopIntent(), phrases: [
            "Stop navigatie in \(.applicationName)", "Stop navigation in \(.applicationName)", "Navigation beenden in \(.applicationName)"
        ])
    }
}
