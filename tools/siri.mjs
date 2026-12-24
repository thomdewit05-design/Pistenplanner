// Controle van Siri-opdrachten als de app dicht was, nog nooit open is geweest, of een ander skigebied open heeft (de plug-in is nagebootst).
// - De opdracht wacht op de welkomstschermen, je locatie en het downloaden, en start dan de navigatie.
// - Namen die Siri niet kent, zoekt de app zelf op, ook met een kleine verspreking; een nummer moet precies kloppen.
// - Een oude opdracht (langer dan 5 minuten geleden) doet niets.
// Niet getest: Siri zelf (spraak) en het openen van de app door iOS.
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join } from "node:path";

const req = createRequire(import.meta.url);
const pw = await import("playwright").catch(() => req("playwright"));
const { chromium, devices } = pw.chromium ? pw : pw.default;
const ROOT = new URL("..", import.meta.url).pathname, PORT = 8811;
const TYPES = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".webmanifest":"application/manifest+json"};
const server = createServer(async (rq, res) => {
  const p = decodeURIComponent(new URL(rq.url, "http://x").pathname); const f = join(ROOT, p === "/" ? "index.html" : p);
  try{ const b = await readFile(f); res.writeHead(200, {"Content-Type":TYPES[extname(f)] || "application/octet-stream"}); res.end(b); }catch(e){ res.writeHead(404); res.end(); }
}).listen(PORT);
const problems = [];
const browser = await chromium.launch();

// Eén keer de app openen met een klaarstaande opdracht. o: action, age, pos, store (localStorage), gate (true = downloaden, false = weigeren)
async function open(o){
  const ctx = await browser.newContext({...devices["iPhone 15"], serviceWorkers:"block"});
  await ctx.route(/^https?:\/\/(?!localhost)/, r => r.abort());
  await ctx.addInitScript(o => {
    localStorage.setItem("pp-lang", "nl"); localStorage.setItem("pp-new-2", "1"); for(const [k, v] of Object.entries(o.store || {})) localStorage.setItem(k, v);
    Object.defineProperty(window, "PP_STORE", {get:() => "ios", set(){}});
    const N = window.__nav = {calls:[], queue:o.action ? [o.action] : []};
    window.Capacitor = {nativePromise:(plugin, m, a) => {
      if(plugin !== "Nav") return Promise.reject(new Error("geen plug-in"));
      N.calls.push({m, a}); if(m === "pending"){ const x = N.queue.shift(); return Promise.resolve({action:x || "", age:x ? o.age || 0 : 0, arrived:""}); }
      return Promise.resolve({});
    }};
    navigator.geolocation.clearWatch = () => {};
    navigator.geolocation.watchPosition = ok => { setInterval(() => ok({coords:{latitude:o.pos[0], longitude:o.pos[1], accuracy:8, altitude:1800, heading:null, speed:0}, timestamp:Date.now()}), 500); return 7; };
  }, o);
  const p = await ctx.newPage(); p.setDefaultTimeout(15000); p.on("pageerror", e => problems.push(`fout in de pagina (${o.naam}): ${e.message}`));
  await p.goto(`http://localhost:${PORT}/index.html`); await p.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0);
  const out = {};
  if(!o.store?.["pp-onboarded"]){ await p.waitForSelector(".onb-skip"); out.vroeg = await p.evaluate(() => S.follow || S.watch != null); await p.click(".onb-skip"); }
  if(o.gate != null){ await p.waitForSelector("#dlGate"); out.voorDownload = await p.evaluate(() => S.follow); await p.evaluate(ok => document.getElementById("dlGate")._close(ok), o.gate); }
  if(o.start === false) await p.waitForTimeout(3500); else await p.waitForFunction(() => S.follow, null, {timeout:12000}).catch(() => {});
  Object.assign(out, await p.evaluate(() => ({follow:S.follow, area:S.area?.id, steps:S.steps.length, to:S.to, toast:document.getElementById("toast").textContent, place:S.to != null && S.area ? nodeLabel(S.to) : ""})));
  await ctx.close(); return out;
}

// een plek in Arlberg, met een lift en een piste die je vanaf daar kunt bereiken
const prep = await browser.newContext({serviceWorkers:"block"}); await prep.route(/^https?:\/\/(?!localhost)/, r => r.abort());
await prep.addInitScript(() => { localStorage.setItem("pp-onboarded", "1"); localStorage.setItem("pp-lang", "nl"); });
const q = await prep.newPage(); await q.goto(`http://localhost:${PORT}/index.html`); await q.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0);
const T = await q.evaluate(async () => {
  closePicker(); const r = S.index.find(r => /Arlberg/.test(r[1])), other = S.index.find(r => /SkiWelt/.test(r[1])); localStorage.setItem("pp-dl-" + r[0], JSON.stringify({v:1, t:Date.now()})); await openArea(r[0]);
  const A = S.area, reachable = (d, n) => d[n] > 0 && d[n] < Infinity;
  for(const e0 of A.edges.filter(e => e.t === "l" && e.len > 1000)){
    const from = e0.a, d = reachFrom(from), names = new Map(); for(const e of A.edges) if(e.t === "l" && e.name) names.set(norm(e.name), (names.get(norm(e.name)) || 0) + 1);
    const lift = A.edges.find(e => e.t === "l" && /^[a-zäöüß]{9,}$/i.test(e.name || "") && names.get(norm(e.name)) === 1 && reachable(d, e.a)), run = A.edges.find(e => e.t === "r" && /^\d{1,2}$/.test(e.ref) && reachable(d, siriTarget("r", e.ref, from)?.node));
    if(lift && run){ const n = A.nodes[from], fout = lift.name.slice(0, 4) + lift.name.slice(5);   // één letter ingeslikt
      return {id:A.id, other:areaKey(other[0]), pos:[n.lat, n.lon], lift:lift.name, liftNode:lift.a, run:run.ref, runNode:siriTarget("r", run.ref, from).node, fout,
        exact:siriSearch("piste " + run.ref)?.slice(0, 2), slik:siriSearch("lift " + fout)?.slice(0, 2), niks:siriSearch("piste 9999"), onzin:siriSearch("xyzzyqwerty")}; }
  }
});
await prep.close();
if(T.exact?.[1] !== T.run || T.slik?.[1] !== T.lift || T.niks || T.onzin) problems.push(`zoeken op wat je zei klopt niet: ${JSON.stringify(T)}`);
const dl = (...ids) => Object.fromEntries(ids.map(id => ["pp-dl-" + id, JSON.stringify({v:1, t:Date.now()})]));
const known = {"pp-onboarded":"1"};
const cases = [
  {naam:"nog nooit geopend", action:`go|*|q|${T.fout}`, gate:true, to:T.liftNode},
  {naam:"nog nooit geopend, naar het dal", action:"valley", gate:true},
  {naam:"app dicht, geen gebied open", action:`go|*|r|${T.run}`, store:{...known, ...dl(T.id)}, to:T.runNode},
  {naam:"ander gebied open", action:`go|*|r|${T.run}`, store:{...known, ...dl(T.id, T.other), "pistenplanner-app":JSON.stringify({last:T.other})}, to:T.runNode},
  {naam:"downloaden geweigerd", action:`go|*|r|${T.run}`, store:known, gate:false, start:false},
  {naam:"onbekende naam", action:"go|*|q|xyzzyqwerty", store:{...known, ...dl(T.id)}, start:false, toast:/staat niet in dit skigebied/},
  {naam:"oude opdracht", action:`go|*|r|${T.run}`, age:400, store:{...known, ...dl(T.id)}, start:false},
  {naam:"niet bij een skigebied", action:`go|*|r|${T.run}`, pos:[52.1, 5.1], store:known, start:false, toast:/niet in de buurt/},
];
await Promise.all([0, 1].map(async h => { for(const c of cases.filter((_, i) => i % 2 === h)){
  const r = await open({pos:T.pos, ...c, toast:undefined}).catch(e => ({fout:e.message})), ok = c.start === false ? !r.fout && !r.follow && (!c.toast || c.toast.test(r.toast)) : r.follow && r.steps > 0 && r.area === T.id && (c.to == null || r.to === c.to) && !r.vroeg && !r.voorDownload;
  if(!ok) problems.push(`Siri, ${c.naam}: ${JSON.stringify(r)}${c.to != null ? ` (verwacht punt ${c.to})` : ""}`);
} }));

await browser.close(); server.close();
console.log(problems.length ? problems.join("\n") + `\n\n${problems.length} problemen.` : "Siri bij een dichte of nieuwe app in orde.");
process.exit(problems.length ? 1 : 0);
