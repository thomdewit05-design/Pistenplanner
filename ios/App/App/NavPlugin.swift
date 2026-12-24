import Capacitor
import CoreLocation
import AppTrackingTransparency
import UIKit
import StoreKit
import WatchConnectivity
import HealthKit
import AVFoundation
#if canImport(ActivityKit)
import ActivityKit
#endif

// Navigatie op het toegangsscherm en in het Dynamic Island (Live Activity), ook als de telefoon op slot zit.
// De webapp geeft bij het starten de stappen van de route door; daarna rekent deze plug-in zelf met de GPS
// (ook op de achtergrond) uit waar je bent en hoe ver de volgende aanwijzing is. Geeft ook opdrachten van Siri door.
// Vanuit de webapp: Capacitor.nativePromise("Nav", "start" | "stop" | "pending", {...}).
@objc(NavPlugin)
public class NavPlugin: CAPPlugin, CAPBridgedPlugin, CLLocationManagerDelegate, AVSpeechSynthesizerDelegate {
    public let identifier = "NavPlugin"
    public let jsName = "Nav"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stop", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "pending", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "track", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "trackTake", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "trackDone", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "places", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "tracking", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "review", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "day", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "health", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "battery", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "watch", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "voice", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "speak", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "hush", returnType: CAPPluginReturnPromise)
    ]
    static let actionKey = "pp-siri-action", actionAtKey = "pp-siri-action-at"
    /// Een opdracht voor de webapp klaarzetten (Siri of de Apple Watch), met het tijdstip: een oude opdracht mag niet later ineens beginnen.
    static func setAction(_ a: String) {
        UserDefaults.standard.set(a, forKey: actionKey)
        UserDefaults.standard.set(Date().timeIntervalSince1970, forKey: actionAtKey)
    }
    static let actionNote = Notification.Name("ppSiriAction")
    static let placesKey = "pp-siri-places"

    struct Step {
        let line: [CLLocationCoordinate2D]
        let title: String, next: String, icon: String
        let min: Double, len: Double
        let badge: String?, color: String?
        let say: String, pre: String   // wat de stem zegt aan het begin van de stap en vlak voor de afslag
        let kind: String               // "r" = piste, "l" = lift, "w" = lopen
    }
    private var steps: [Step] = []
    private var idx = 0
    private var dest = "", lang = "nl"
    private var tap = true          // Apple Watch: trilsignaal bij een afslag
    private var pre = true          // ook een vooraankondiging, ruim voor de afslag
    private var alerted = -1        // stap waarvoor het signaal bij de afslag al gegeven is
    private var preAlerted = -1     // stap waarvoor de vooraankondiging al gegeven is
    private var offRoute = false    // van de route af (één signaal per keer dat het gebeurt)
    private var manager: CLLocationManager?
    private var lastPush = Date.distantPast
    private var lastKey: [Int]? = nil
    private var activity: Any? = nil   // Activity<NavAttributes>, alleen vanaf iOS 16.2

    override public func load() {
        // een Siri-opdracht terwijl de app al open is: de webapp meteen laten kijken
        NotificationCenter.default.addObserver(forName: Self.actionNote, object: nil, queue: .main) { [weak self] _ in
            self?.bridge?.triggerWindowJSEvent(eventName: "ppaction")
        }
        loadTrack()
        // na een crash of geforceerd sluiten kan er nog een oude navigatie op het toegangsscherm staan
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) {
            for a in Activity<NavAttributes>.activities { Task { await a.end(nil, dismissalPolicy: .immediate) } }
            for a in Activity<DayAttributes>.activities { Task { await a.end(nil, dismissalPolicy: .immediate) } }
        }
        #endif
    }

    // ---------- starten en stoppen ----------
    @objc func start(_ call: CAPPluginCall) {
        guard let raw = call.options["steps"] as? [[String: Any]] else { return call.reject("Geen stappen") }
        let list: [Step] = raw.compactMap { s in
            guard let pts = s["line"] as? [[Double]] else { return nil }
            let line = pts.compactMap { $0.count >= 2 ? CLLocationCoordinate2D(latitude: $0[0], longitude: $0[1]) : nil }
            guard line.count >= 2 else { return nil }
            return Step(line: line, title: s["title"] as? String ?? "", next: s["next"] as? String ?? "",
                        icon: s["icon"] as? String ?? "arrow.up",
                        min: (s["min"] as? NSNumber)?.doubleValue ?? 0, len: (s["len"] as? NSNumber)?.doubleValue ?? 0,
                        badge: s["badge"] as? String, color: s["color"] as? String,
                        say: s["say"] as? String ?? "", pre: s["pre"] as? String ?? "", kind: s["t"] as? String ?? "")
        }
        guard !list.isEmpty else { return call.reject("Geen stappen") }
        let d = call.getString("dest") ?? "", l = call.getString("lang") ?? "nl", t = call.getBool("tap") ?? true
        let pr = call.getBool("pre") ?? true, strong = call.getBool("strong") ?? false
        let bg = call.getBool("bg") ?? true
        let sg = call.getString("sig") ?? ""
        let v = call.getObject("voice"), ann = call.getDouble("announce") ?? 120, arr = call.getString("arrive") ?? ""
        DispatchQueue.main.async {
            if let v = v { self.readVoice(on: v["on"] as? Bool, lang: v["lang"] as? String, name: v["name"] as? String) }
            self.announceAt = ann; self.arriveText = arr; self.spokenStep = -1; self.spokenPre = -1
            self.sig = sg; self.doneSig = ""; self.run += 1; self.clearStill()
            self.steps = list; self.idx = 0; self.lastKey = nil; self.alerted = -1; self.preAlerted = -1; self.offRoute = false
            self.dest = d; self.lang = l; self.tap = t; self.pre = pr
            WatchLink.shared.send(["hapt": ["on": t, "pre": pr, "strong": strong, "bg": bg]])
            if t && bg { WatchLink.shared.wake() }
            self.startLocation()
            self.push(self.manager?.location, force: true)
            call.resolve(["live": self.liveEnabled()])
        }
    }

    @objc func stop(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            self.steps = []; self.run += 1; self.clearStill()
            self.stopLocation()
            #if canImport(ActivityKit)
            if #available(iOS 16.2, *) { self.endLive() }
            #endif
            WatchLink.shared.send(["nav": [String: Any]()])
            call.resolve()
        }
    }

    // ---------- aankomst ----------
    // De webapp slaapt als de telefoon op slot is. Daarom stopt de navigatie hier zelf zodra je er bent; de webapp hoort het
    // via "pparrived", of vraagt het na het ontgrendelen op met pending ("arrived").
    // Je bent er binnen 40 meter van het eind, of als je op de laatste 80 meter 20 seconden stilstaat (zelfde regels als atEnd in app.js).
    private var sig = "", doneSig = ""
    private var run = 0             // telt mee bij starten en stoppen: opruimen hoort bij de navigatie van toen
    private var still: CLLocation?
    private var stillWork: DispatchWorkItem?

    private func clearStill() { stillWork?.cancel(); stillWork = nil; still = nil }
    private func watchStill(_ loc: CLLocation) {
        if let s = still, loc.distance(from: s) <= 15 { return }
        clearStill(); still = loc
        let w = DispatchWorkItem { [weak self] in
            guard let self = self, !self.steps.isEmpty else { return }
            self.push(loc, force: true, standing: true)
        }
        stillWork = w
        DispatchQueue.main.asyncAfter(deadline: .now() + 20, execute: w)
    }
    private func finish() {
        doneSig = sig; steps = []; clearStill()
        bridge?.triggerWindowJSEvent(eventName: "pparrived")
        // even wachten: de stem moet uitpraten, en op het horloge en het toegangsscherm staat eerst "Je bent er"
        let r = run
        DispatchQueue.main.asyncAfter(deadline: .now() + 10) { [weak self] in
            guard let self = self, self.run == r else { return }
            self.stopLocation()
            #if canImport(ActivityKit)
            if #available(iOS 16.2, *) { self.endLive(after: 120) }
            #endif
            WatchLink.shared.send(["nav": [String: Any]()])
        }
    }
    // alleen als niemand de GPS meer nodig heeft: de navigatie niet, en de skidagopname ook niet
    private func stopLocation() {
        guard let m = manager, steps.isEmpty, !trackOn else { return }
        m.stopUpdatingLocation()
        if backgroundAllowed { m.allowsBackgroundLocationUpdates = false }
    }

    // ---------- skidag opnemen ----------
    // De webapp krijgt geen posities als de telefoon op slot is. Daarom neemt de app zelf op, in een bestand op de telefoon.
    // Vanuit de webapp: "track" {on} | "trackTake" -> {pts: [[ms, lat, lon, nauwkeurigheid, hoogte]], ended} | "trackDone" {n} (n = -1: alles weg).
    private var trackOn = false, trackEnded = false
    private var points: [[Double]] = []
    private var anchor: CLLocation?, movedAt = Date(), idleTimer: Timer?
    private static let trackFile: URL = {
        let dir = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir.appendingPathComponent("skidag.csv")
    }()
    private static func line(_ p: [Double]) -> String { p.map { String($0) }.joined(separator: ",") + "\n" }
    private func loadTrack() {
        guard let s = try? String(contentsOf: Self.trackFile, encoding: .utf8) else { return }
        points = s.split(separator: "\n").map { $0.split(separator: ",").compactMap { Double($0) } }.filter { $0.count >= 4 }
    }
    private func saveTrack() {
        if points.isEmpty { try? FileManager.default.removeItem(at: Self.trackFile); return }
        // ook te schrijven met de telefoon op slot
        try? Data(points.map(Self.line).joined().utf8).write(to: Self.trackFile, options: [.atomic, .completeFileProtectionUntilFirstUserAuthentication])
    }
    @objc func track(_ call: CAPPluginCall) {
        let on = call.getBool("on") ?? false
        DispatchQueue.main.async {
            self.trackOn = on; self.idleTimer?.invalidate(); self.idleTimer = nil
            if on {
                self.trackEnded = false; self.anchor = nil; self.movedAt = Date(); self.block = []
                self.startLocation()
                // vergeten te stoppen: drie uur op dezelfde plek is geen skidag meer, dan de GPS uit om de batterij te sparen
                self.idleTimer = Timer.scheduledTimer(withTimeInterval: 300, repeats: true) { [weak self] _ in
                    guard let self = self, self.trackOn, Date().timeIntervalSince(self.movedAt) > 3 * 3600 else { return }
                    self.trackOn = false; self.trackEnded = true
                    self.idleTimer?.invalidate(); self.idleTimer = nil
                    self.stopLocation()
                }
            } else { self.stopLocation() }
            call.resolve(["on": on])
        }
    }
    @objc func trackTake(_ call: CAPPluginCall) {
        DispatchQueue.main.async { call.resolve(["pts": self.points, "ended": self.trackEnded]) }
    }
    @objc func trackDone(_ call: CAPPluginCall) {
        let n = call.getInt("n") ?? 0
        DispatchQueue.main.async {
            if n < 0 { self.points = [] } else { self.points.removeFirst(min(n, self.points.count)) }
            self.saveTrack()
            call.resolve()
        }
    }
    private func record(_ loc: CLLocation) {
        guard trackOn, loc.horizontalAccuracy >= 0, loc.horizontalAccuracy <= 40 else { return }
        if let a = anchor, loc.distance(from: a) < 150 {} else { anchor = loc; movedAt = Date() }
        let t = (loc.timestamp.timeIntervalSince1970 * 1000).rounded()
        if let l = points.last {
            let dt = t - l[0], d = loc.distance(from: CLLocation(latitude: l[1], longitude: l[2]))
            if dt < 4000 || (d < 6 && dt < 30000) { return }   // zelfde regel als diaryPoint in app.js
        }
        var p = [t, loc.coordinate.latitude, loc.coordinate.longitude, loc.horizontalAccuracy.rounded()]
        if loc.verticalAccuracy > 0 { p.append(loc.altitude.rounded()) }
        points.append(p)
        if let h = try? FileHandle(forWritingTo: Self.trackFile) {
            defer { try? h.close() }
            _ = try? h.seekToEnd(); try? h.write(contentsOf: Data(Self.line(p).utf8))
        } else { saveTrack() }
        liveAdd(loc)
    }
    // Zolang de webapp slaapt, telt de app zelf globaal door voor het toegangsscherm en het horloge. Zodra de webapp wakker is,
    // komen de precieze cijfers daarvandaan (die weet wat een lift is; hier telt alleen wat omlaag gaat).
    private struct Day { var km = 0.0, hm = 0, vmax = 0, runs = 0, since = Date(), area = "", lang = "nl" }
    private var dayNow: Day?
    private var block: [CLLocation] = []
    private func liveAdd(_ loc: CLLocation) {
        block.append(loc)
        guard let a = block.first, dayNow != nil else { return }
        let dt = loc.timestamp.timeIntervalSince(a.timestamp)
        guard dt >= 24 else { return }
        var d = 0.0; for i in 1..<block.count { d += block[i].distance(from: block[i - 1]) }
        let de = loc.altitude - a.altitude
        if dt < 120, de < -4, d / dt < 36 {
            dayNow?.km += d / 1000; dayNow?.hm += Int(-de.rounded())
            let v = block.filter { $0.speed > 0 && $0.speed < 36 && $0.horizontalAccuracy < 15 }.map { $0.speed }.max() ?? 0
            dayNow?.vmax = max(dayNow?.vmax ?? 0, Int((v * 3.6).rounded()))
            showDay()
        }
        block = [loc]
    }
    private func showDay() {
        guard let d = dayNow else { return }
        WatchLink.shared.send(["day": ["km": d.km, "hm": d.hm, "vmax": d.vmax, "runs": d.runs, "since": d.since.timeIntervalSince1970, "area": d.area]])
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) {
            let state = DayAttributes.ContentState(km: d.km, hm: d.hm, vmax: d.vmax, runs: d.runs, since: d.since)
            let content = ActivityContent(state: state, staleDate: Date().addingTimeInterval(1800))
            if let a = dayActivity as? Activity<DayAttributes> {
                Task { await a.update(content) }
            } else if ActivityAuthorizationInfo().areActivitiesEnabled {
                dayActivity = try? Activity.request(attributes: DayAttributes(area: d.area, lang: d.lang), content: content, pushType: nil)
            }
        }
        #endif
    }

    // De namen die Siri mag herkennen (siriPlaces in app.js): {lang, area, items: [{id, k, n}]}
    @objc func places(_ call: CAPPluginCall) {
        guard let items = call.options["items"] as? [[String: Any]],
              let data = try? JSONSerialization.data(withJSONObject: ["lang": call.getString("lang") ?? "nl", "area": call.getString("area") ?? "", "items": items]) else { return call.reject("Geen namen") }
        UserDefaults.standard.set(data, forKey: Self.placesKey)
        if #available(iOS 16.0, *) { SkipilotShortcuts.updateAppShortcutParameters() }
        call.resolve(["count": items.count])
    }

    // ---------- gesproken aanwijzingen ----------
    // De stem van iOS zelf, niet die van de webweergave: zo hoor je de aanwijzingen ook met de telefoon op slot of in je zak
    // en met de beltoon uit. Muziek gaat even zachter en komt daarna terug.
    // Vanuit de webapp: Capacitor.nativePromise("Nav", "voice", {on, lang, name}) | "speak", {text, lang, name} | "hush".
    private lazy var synth: AVSpeechSynthesizer = { let s = AVSpeechSynthesizer(); s.delegate = self; return s }()
    private var voiceOn = true, voiceLang = "nl-NL", voiceName = ""
    private var announceAt = 120.0, arriveText = ""
    private var spokenStep = -1, spokenPre = -1
    private var waiting = 0         // zinnen die nog uitgesproken moeten worden

    private func readVoice(on: Bool?, lang: String?, name: String?) {
        if let on = on { voiceOn = on }
        if let l = lang, !l.isEmpty { voiceLang = l }
        if let n = name { voiceName = n }
    }
    private func pickVoice() -> AVSpeechSynthesisVoice? {
        let pre = String(voiceLang.prefix(2)).lowercased()
        let all = AVSpeechSynthesisVoice.speechVoices().filter { $0.language.lowercased().hasPrefix(pre) }
        if !voiceName.isEmpty, let v = all.first(where: { voiceName == $0.name || voiceName.hasPrefix($0.name + " ") }) { return v }
        return AVSpeechSynthesisVoice(language: voiceLang) ?? all.first
    }
    private func sayText(_ text: String) {
        guard !text.isEmpty else { return }
        let session = AVAudioSession.sharedInstance()
        try? session.setCategory(.playback, mode: .voicePrompt, options: [.duckOthers, .interruptSpokenAudioAndMixWithOthers])
        try? session.setActive(true)
        // loopt de stem achter, dan gaat de nieuwste aanwijzing voor
        if waiting >= 2 { synth.stopSpeaking(at: .immediate); waiting = 0 }
        let u = AVSpeechUtterance(string: text)
        u.voice = pickVoice()
        u.rate = AVSpeechUtteranceDefaultSpeechRate
        waiting += 1
        synth.speak(u)
    }
    private func quiet() {
        synth.stopSpeaking(at: .immediate)
        waiting = 0
    }
    private func spoken() {
        DispatchQueue.main.async {
            self.waiting = max(0, self.waiting - 1)
            // klaar: andere apps (muziek) weer op volle sterkte
            if self.waiting == 0 && !self.synth.isSpeaking {
                try? AVAudioSession.sharedInstance().setActive(false, options: .notifyOthersOnDeactivation)
            }
        }
    }
    public func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) { spoken() }
    public func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didCancel utterance: AVSpeechUtterance) { spoken() }

    @objc func voice(_ call: CAPPluginCall) {
        let on = call.getBool("on"), l = call.getString("lang"), n = call.getString("name")
        DispatchQueue.main.async {
            self.readVoice(on: on, lang: l, name: n)
            if !self.voiceOn { self.quiet() }
            call.resolve(["ok": true])
        }
    }
    @objc func speak(_ call: CAPPluginCall) {
        let t = call.getString("text") ?? "", l = call.getString("lang"), n = call.getString("name")
        DispatchQueue.main.async {
            self.readVoice(on: nil, lang: l, name: n)
            self.sayText(t)
            call.resolve(["ok": true])
        }
    }
    @objc func hush(_ call: CAPPluginCall) {
        DispatchQueue.main.async { self.quiet(); call.resolve() }
    }

    // Vanuit de webapp: extra onderdelen voor de Apple Watch (weer, groep, noodgegevens, instellingen), of een trilsignaal om te oefenen.
    // Capacitor.nativePromise("Nav", "watch", {state: {...}, tap: "lastlift" | "group"}) of {test: "left" | "right" | ...}
    @objc func watch(_ call: CAPPluginCall) {
        if let t = call.getString("test") { call.resolve(["sent": WatchLink.shared.test(t)]); return }
        if let st = call.options["state"] as? [String: Any] { WatchLink.shared.send(st, tap: call.getString("tap")) }
        call.resolve(["paired": WatchLink.shared.available])
    }

    // opdracht van Siri of van de Apple Watch die nog uitgevoerd moet worden ("valley", "hut", "home", "stop", "rec", "recstop", "go|gebied|soort|naam"), of "";
    // arrived: de route (sig) waarvan de aankomst hier al gemeld is
    @objc func pending(_ call: CAPPluginCall) {
        let d = UserDefaults.standard, a = d.string(forKey: Self.actionKey) ?? ""
        let age = max(0, Date().timeIntervalSince1970 - d.double(forKey: Self.actionAtKey))
        d.removeObject(forKey: Self.actionKey)
        DispatchQueue.main.async { call.resolve(["action": a, "age": a.isEmpty ? 0 : age, "arrived": self.doneSig]) }
    }

    // ---------- App Tracking Transparency ----------
    // Apples vraag "Sta toe dat deze app je volgt", vóór er advertenties geladen worden. iOS laat de vraag alleen zien als
    // de app echt actief is (anders komt er stil "niet bepaald" terug), dus zo nodig wachten tot de app actief wordt.
    // Toestemming om te volgen (App Tracking Transparency). De vraag zelf stelt Tracking hieronder, vanuit
    // SceneDelegate zodra de app actief is; deze methode wacht tot er een antwoord is en geeft dat door.
    @objc func tracking(_ call: CAPPluginCall) {
        Tracking.whenDecided { call.resolve(["status": $0]) }
    }

    // ---------- batterijstand (de webweergave op iOS geeft die niet door) ----------
    @objc func battery(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            UIDevice.current.isBatteryMonitoringEnabled = true
            let st = UIDevice.current.batteryState
            call.resolve(["level": Double(UIDevice.current.batteryLevel), "charging": st == .charging || st == .full,
                          "lowPower": ProcessInfo.processInfo.isLowPowerModeEnabled])
        }
    }

    // ---------- beoordelen in de App Store ----------
    // Apples eigen sterrenvenster; iOS beslist zelf of het verschijnt (hooguit 3x per jaar).
    @objc func review(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard let scene = UIApplication.shared.connectedScenes
                .first(where: { $0.activationState == .foregroundActive }) as? UIWindowScene else { return call.resolve(["shown": false]) }
            if #available(iOS 16.0, *) { AppStore.requestReview(in: scene) } else { SKStoreReviewController.requestReview(in: scene) }
            call.resolve(["shown": true])
        }
    }

    // ---------- skidag live op het toegangsscherm ----------
    // Vanuit de webapp: Capacitor.nativePromise("Nav", "day", {action: "update" | "stop", km, hm, vmax, runs, since, area, lang})
    private var dayActivity: Any? = nil
    @objc func day(_ call: CAPPluginCall) {
        let stop = call.getString("action") == "stop"
        let d = Day(km: call.getDouble("km") ?? 0, hm: call.getInt("hm") ?? 0, vmax: call.getInt("vmax") ?? 0, runs: call.getInt("runs") ?? 0,
                    since: Date(timeIntervalSince1970: (call.getDouble("since") ?? Date().timeIntervalSince1970 * 1000) / 1000),
                    area: call.getString("area") ?? "", lang: call.getString("lang") ?? "nl")
        DispatchQueue.main.async {
            self.block = []
            if stop {
                self.dayNow = nil
                WatchLink.shared.send(["day": [String: Any]()])
                #if canImport(ActivityKit)
                if #available(iOS 16.2, *), let a = self.dayActivity as? Activity<DayAttributes> { Task { await a.end(nil, dismissalPolicy: .immediate) } }
                #endif
                self.dayActivity = nil
            } else {
                self.dayNow = d
                self.showDay()
            }
            call.resolve()
        }
    }

    // ---------- Apple Gezondheid ----------
    // Een skidag als training "Afdaling skiën": begin, einde, afstand en geschatte calorieën.
    // Vanuit de webapp: Capacitor.nativePromise("Nav", "health", {start, end, km, kcal}) (tijden in ms).
    private let healthStore = HKHealthStore()
    @objc func health(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else { return call.resolve(["saved": false, "reason": "unavailable"]) }
        let start = Date(timeIntervalSince1970: (call.getDouble("start") ?? 0) / 1000)
        let end = Date(timeIntervalSince1970: (call.getDouble("end") ?? Date().timeIntervalSince1970 * 1000) / 1000)
        let km = call.getDouble("km") ?? 0, kcal = call.getDouble("kcal") ?? 0
        guard end > start else { return call.resolve(["saved": false, "reason": "time"]) }
        let types: Set<HKSampleType> = [HKObjectType.workoutType(), HKQuantityType(.distanceDownhillSnowSports), HKQuantityType(.activeEnergyBurned)]
        healthStore.requestAuthorization(toShare: types, read: []) { ok, _ in   // alleen schrijven: de app leest niets uit Gezondheid
            guard ok else { return call.resolve(["saved": false, "reason": "denied"]) }
            let cfg = HKWorkoutConfiguration(); cfg.activityType = .downhillSkiing; cfg.locationType = .outdoor
            let builder = HKWorkoutBuilder(healthStore: self.healthStore, configuration: cfg, device: .local())
            builder.beginCollection(withStart: start) { _, _ in
                var samples: [HKSample] = []
                if km > 0 { samples.append(HKQuantitySample(type: HKQuantityType(.distanceDownhillSnowSports), quantity: HKQuantity(unit: .meter(), doubleValue: km * 1000), start: start, end: end)) }
                if kcal > 0 { samples.append(HKQuantitySample(type: HKQuantityType(.activeEnergyBurned), quantity: HKQuantity(unit: .kilocalorie(), doubleValue: kcal), start: start, end: end)) }
                builder.add(samples) { _, _ in
                    builder.endCollection(withEnd: end) { _, _ in
                        builder.finishWorkout { w, err in call.resolve(["saved": w != nil, "reason": err?.localizedDescription ?? ""]) }
                    }
                }
            }
        }
    }

    // ---------- GPS ----------
    private var backgroundAllowed: Bool {
        (Bundle.main.object(forInfoDictionaryKey: "UIBackgroundModes") as? [String])?.contains("location") ?? false
    }
    private func startLocation() {
        if manager == nil {
            let m = CLLocationManager()
            m.delegate = self
            m.desiredAccuracy = kCLLocationAccuracyBest
            m.distanceFilter = 5
            m.activityType = .otherNavigation
            m.pausesLocationUpdatesAutomatically = false
            manager = m
        }
        guard let m = manager else { return }
        if m.authorizationStatus == .notDetermined { m.requestWhenInUseAuthorization() }
        // op de achtergrond (telefoon op slot) doorgaan, met de blauwe balk bovenin
        if backgroundAllowed {
            m.allowsBackgroundLocationUpdates = true
            m.showsBackgroundLocationIndicator = true
        }
        m.startUpdatingLocation()
    }

    public func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        locations.forEach(record)
        guard let loc = locations.last, loc.horizontalAccuracy >= 0, loc.horizontalAccuracy < 80 else { return }
        push(loc)
    }

    // ---------- waar ben je op de route ----------
    private func meters(_ a: CLLocationCoordinate2D, _ b: CLLocationCoordinate2D) -> Double {
        let k = cos((a.latitude + b.latitude) / 2 * .pi / 180)
        return hypot((b.longitude - a.longitude) * 111320 * k, (b.latitude - a.latitude) * 110540)
    }
    private func segDist(_ p: CLLocationCoordinate2D, _ a: CLLocationCoordinate2D, _ b: CLLocationCoordinate2D) -> (d: Double, t: Double, len: Double) {
        let k = cos(a.latitude * .pi / 180)
        let bx = (b.longitude - a.longitude) * 111320 * k, by = (b.latitude - a.latitude) * 110540
        let px = (p.longitude - a.longitude) * 111320 * k, py = (p.latitude - a.latitude) * 110540
        let l2 = bx * bx + by * by
        let t = l2 > 0 ? max(0, min(1, (px * bx + py * by) / l2)) : 0
        return (hypot(px - t * bx, py - t * by), t, sqrt(l2))
    }
    // zelfde rekenwijze als navState() in app.js: dichtstbijzijnde stuk van de huidige en de volgende twee stappen
    private func locate(_ p: CLLocationCoordinate2D) -> (i: Int, rem: Double)? {
        var bi = -1, bk = 0, bt = 0.0, bd = Double.infinity, bs = 0.0
        for i in idx..<min(steps.count, idx + 3) {
            let line = steps[i].line
            for k in 0..<(line.count - 1) {
                let r = segDist(p, line[k], line[k + 1])
                if bi < 0 || r.d < bd - 3 { bi = i; bk = k; bt = r.t; bd = r.d; bs = r.len }
            }
        }
        guard bi >= 0, bd <= 300 else { return nil }
        let line = steps[bi].line
        var rem = (1 - bt) * bs
        if bk + 1 < line.count - 1 { for k in (bk + 1)..<(line.count - 1) { rem += meters(line[k], line[k + 1]) } }
        if rem < 15 && bi < steps.count - 1 { bi += 1; rem = steps[bi].len }   // vlak bij het eind: alvast de volgende
        return (bi, rem)
    }

    // de richting van een stap voor het trilsignaal op de Watch, uit het pictogram dat de webapp meegeeft
    static func turn(_ icon: String) -> String {
        if icon.contains("left") { return "left" }
        if icon.contains("right") { return "right" }
        if icon.contains("cablecar") { return "lift" }
        if icon.contains("flag") { return "arrive" }
        if icon.contains("walk") { return "walk" }
        return "straight"
    }

    private func push(_ loc: CLLocation?, force: Bool = false, standing: Bool = false) {
        guard !steps.isEmpty else { return }
        var dist = steps[idx].len, frac = 1.0, off = false, found = false
        if let loc = loc {
            if let r = locate(loc.coordinate) {
                idx = r.i; dist = r.rem; found = true
                frac = steps[idx].len > 0 ? min(1, r.rem / steps[idx].len) : 0
            } else if loc.horizontalAccuracy >= 0 && loc.horizontalAccuracy < 60 { off = true }   // ver van de lijn, met een bruikbare positie
        }
        // gesproken aanwijzingen: aan het begin van een stap, vlak voor de afslag en bij aankomst (zelfde momenten als in app.js)
        let lastStep = idx == steps.count - 1
        let near = found && lastStep && dist < 80 && frac <= 0.5 && steps[idx].kind != "l"
        let arrived = found && lastStep && (dist < 40 || (standing && near))
        if near && !arrived, let loc = loc { watchStill(loc) } else { clearStill() }
        if arrived {
            if voiceOn { sayText(arriveText) }
        } else if spokenStep != idx {
            spokenStep = idx
            if voiceOn { sayText(steps[idx].say) }
        } else if found && !lastStep && dist < announceAt && spokenPre != idx {
            spokenPre = idx
            if voiceOn { sayText(steps[idx].pre.replacingOccurrences(of: "99990", with: String(Int((dist / 10).rounded()) * 10))) }
        }
        let key = [idx, Int(dist / 10)], now = Date()
        // niet vaker dan nodig: bij een nieuwe stap of 10 m verschil, hooguit elke 2 seconden
        if !force && !arrived {
            if now.timeIntervalSince(lastPush) < 2 { return }
            if key == lastKey && now.timeIntervalSince(lastPush) < 20 { return }
        }
        lastKey = key; lastPush = now
        let s = steps[idx], last = idx == steps.count - 1
        let leftMin = s.min * frac + steps[(idx + 1)...].reduce(0) { $0 + $1.min }
        // Twee momenten per afslag. Vooraankondiging: ruim ervoor, verder weg naarmate je harder gaat (minstens 8 seconden vooruit).
        // Bij de afslag zelf (of bij aankomst): het volledige signaal. Op de iPhone hoort daar een melding bij.
        let speed = max(0, loc?.speed ?? 0)
        let nowDist = max(45.0, speed * 4), preDist = max(150.0, speed * 9)
        let alert = tap && alerted != idx && (arrived || (!last && dist <= nowDist))
        let preAlert = tap && pre && !alert && !last && preAlerted != idx && alerted != idx && dist <= preDist && dist > nowDist + 25
        if alert { alerted = idx; preAlerted = idx }
        if preAlert { preAlerted = idx }
        let offNow = tap && off && !offRoute
        offRoute = off
        let leftM = dist + steps[(idx + 1)...].reduce(0) { $0 + $1.len }
        // de twee stappen daarna, voor op het horloge
        var after: [[String: Any]] = []
        for k in (idx + 1)..<min(steps.count, idx + 3) {
            let n = steps[k]
            after.append(["text": n.next, "badge": n.badge ?? "", "color": n.color ?? "", "turn": k == steps.count - 1 ? "arrive" : Self.turn(n.icon)])
        }
        let turn = last ? "arrive" : Self.turn(s.icon)
        WatchLink.shared.send(["nav": ["dist": dist, "instruction": s.next, "icon": last ? "flag.checkered" : s.icon, "current": s.title,
                                        "eta": now.addingTimeInterval(leftMin * 60).timeIntervalSince1970, "badge": s.badge ?? "",
                                        "color": s.color ?? "", "arrived": arrived, "dest": dest, "turn": turn,
                                        "leftM": leftM, "off": off, "after": after]],
                               tap: offNow ? "off" : alert ? "now" : preAlert ? "pre" : nil)
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) {
            updateLive(NavAttributes.ContentState(dist: dist, instruction: s.next, icon: last ? "flag.checkered" : s.icon,
                                                  current: s.title, eta: now.addingTimeInterval(leftMin * 60),
                                                  badge: s.badge, color: s.color, arrived: arrived),
                       alert: alert ? (arrived ? s.next : "\(Int((dist / 10).rounded() * 10)) m", s.next) : nil)
        }
        #endif
        if arrived { finish() }
    }

    // ---------- Live Activity ----------
    private func liveEnabled() -> Bool {
        #if canImport(ActivityKit)
        if #available(iOS 16.2, *) { return ActivityAuthorizationInfo().areActivitiesEnabled }
        #endif
        return false
    }
    #if canImport(ActivityKit)
    @available(iOS 16.2, *)
    private func updateLive(_ state: NavAttributes.ContentState, alert: (String, String)? = nil) {
        let content = ActivityContent(state: state, staleDate: Date().addingTimeInterval(180))
        if let a = activity as? Activity<NavAttributes> {
            if let al = alert {
                let cfg = AlertConfiguration(title: LocalizedStringResource(stringLiteral: al.0), body: LocalizedStringResource(stringLiteral: al.1), sound: .default)
                Task { await a.update(content, alertConfiguration: cfg) }
            } else {
                Task { await a.update(content) }
            }
        } else if ActivityAuthorizationInfo().areActivitiesEnabled {
            activity = try? Activity.request(attributes: NavAttributes(dest: dest, lang: lang), content: content, pushType: nil)
        }
    }
    @available(iOS 16.2, *)
    private func endLive(after sec: Double = 0) {
        guard let a = activity as? Activity<NavAttributes> else { return }
        activity = nil
        Task { await a.end(nil, dismissalPolicy: sec > 0 ? .after(Date().addingTimeInterval(sec)) : .immediate) }
    }
    #endif
}

// App Tracking Transparency: Apple wil dat de vraag om te volgen verschijnt vóórdat er advertentiegegevens
// verzameld worden. iOS slaat de vraag stil over als de app op dat moment niet actief is of als er al een
// andere systeemmelding openstaat (bijvoorbeeld de vraag om je locatie). Daarom: bij elke keer dat de app
// actief wordt opnieuw proberen, net zo lang tot er een antwoord is. Los van de webapp, advertenties en Pro.
enum Tracking {
    private static var asking = false
    private static var waiters: [(String) -> Void] = []

    static var status: String {
        switch ATTrackingManager.trackingAuthorizationStatus {
        case .authorized: return "authorized"
        case .denied: return "denied"
        case .restricted: return "restricted"
        default: return "notDetermined"
        }
    }

    /// Aanroepen zodra de app actief wordt (SceneDelegate).
    static func askIfNeeded() {
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.0) {
            guard !asking, ATTrackingManager.trackingAuthorizationStatus == .notDetermined,
                  UIApplication.shared.applicationState == .active else { return }
            asking = true
            ATTrackingManager.requestTrackingAuthorization { _ in
                DispatchQueue.main.async {
                    asking = false
                    // nog steeds geen antwoord: de vraag is overgeslagen; bij de volgende keer actief opnieuw
                    if ATTrackingManager.trackingAuthorizationStatus != .notDetermined { finish() }
                }
            }
        }
    }

    /// Roept done aan zodra de gebruiker heeft gekozen (meteen als dat al gebeurd is).
    static func whenDecided(_ done: @escaping (String) -> Void) {
        DispatchQueue.main.async {
            if ATTrackingManager.trackingAuthorizationStatus != .notDetermined { return done(status) }
            waiters.append(done)
            askIfNeeded()
        }
    }

    private static func finish() {
        let s = status, w = waiters
        waiters = []
        w.forEach { $0(s) }
    }
}

// Verbinding met de Skipilot-app op de Apple Watch: navigatie en je skidag gaan als "application context"
// naar het horloge (komt ook aan als de horloge-app later opent); een afslag gaat er direct heen voor een tikje op je pols.
final class WatchLink: NSObject, WCSessionDelegate {
    static let shared = WatchLink()
    private var context: [String: Any] = [:]
    private var lastSent = Date.distantPast

    override init() {
        super.init()
        if WCSession.isSupported() { WCSession.default.delegate = self; WCSession.default.activate() }
    }

    /// Is er een Watch gekoppeld met de Skipilot-app erop?
    var available: Bool {
        guard WCSession.isSupported() else { return false }
        let s = WCSession.default
        return s.activationState == .activated && s.isPaired && s.isWatchAppInstalled
    }

    /// tap: welk trilsignaal de Watch nu moet geven ("pre" = vooraankondiging, "now" = bij de afslag, "off" = van de route af,
    /// of een eigen soort zoals "lastlift" en "group"); nil = alleen de toestand bijwerken.
    func send(_ part: [String: Any], tap: String? = nil) {
        guard available else { return }
        let s = WCSession.default
        for (k, v) in part { context[k] = v }
        context["ts"] = Date().timeIntervalSince1970
        if let t = tap, s.isReachable { s.sendMessage(["tap": t, "ctx": context], replyHandler: nil, errorHandler: nil) }
        if tap != nil || Date().timeIntervalSince(lastSent) > 3 {
            lastSent = Date()
            try? s.updateApplicationContext(context)
        }
    }

    /// De Watch-app starten met een trainingssessie, zodat hij tijdens het navigeren actief blijft en kan trillen
    /// met het scherm uit. De Watch bewaart die sessie niet (zie Workout.swift in de Watch-app).
    func wake() {
        guard available, HKHealthStore.isHealthDataAvailable() else { return }
        let c = HKWorkoutConfiguration(); c.activityType = .downhillSkiing; c.locationType = .outdoor
        health.startWatchApp(with: c) { _, _ in }
    }
    private let health = HKHealthStore()

    /// Een trilsignaal laten voelen om te oefenen. Geeft terug of de Watch bereikbaar was.
    func test(_ kind: String) -> Bool {
        guard available, WCSession.default.isReachable else { return false }
        WCSession.default.sendMessage(["test": kind], replyHandler: nil, errorHandler: nil)
        return true
    }

    // Opdracht van de Watch ("stop", "valley", "rec", "recstop"): door dezelfde deur als een Siri-opdracht naar de webapp.
    private func command(_ message: [String: Any]) -> Bool {
        guard let cmd = message["cmd"] as? String, ["stop", "valley", "rec", "recstop", "home", "hut"].contains(cmd) else { return false }
        NavPlugin.setAction(cmd)
        DispatchQueue.main.async { NotificationCenter.default.post(name: NavPlugin.actionNote, object: nil) }
        return true
    }
    func session(_ session: WCSession, didReceiveMessage message: [String: Any], replyHandler: @escaping ([String: Any]) -> Void) {
        replyHandler(["ok": command(message)])
    }
    func session(_ session: WCSession, didReceiveMessage message: [String: Any]) { _ = command(message) }

    func session(_ session: WCSession, activationDidCompleteWith activationState: WCSessionActivationState, error: Error?) {}
    func sessionDidBecomeInactive(_ session: WCSession) {}
    func sessionDidDeactivate(_ session: WCSession) { WCSession.default.activate() }
}
