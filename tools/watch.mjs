// Controle van de koppeling met de Apple Watch, aan de webkant (de plug-in en de Watch zelf zijn nagebootst).
// - Bij het starten gaan de stappen mee met een geldige richting, en de instellingen van de trilsignalen.
// - De schakelaars en de oefenknoppen komen aan.
// - Opdrachten van de Watch (stoppen, naar het dal, opname) roepen de juiste functie aan.
// - Weer, groep en noodgegevens gaan zonder lege waarden mee, alleen als er iets verandert; "laatste lift" trilt één keer.
// - Siri: de namen van pistes, liften en hutten gaan mee, "go|gebied|soort|naam" start de navigatie daarheen, en een aankomst die
//   de iPhone-app met het scherm uit al meldde, stopt de navigatie hier ook.
// - Skidag: de iPhone-app neemt op met het scherm uit; de webpagina haalt de punten op en herkent pistes en liften, ook als er bij het
//   starten een ander gebied open stond.
// Niet getest: Siri zelf (spraak), de trillingen zelf en de verbinding tussen een echte iPhone en een echte Watch.
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join } from "node:path";

const req = createRequire(import.meta.url);
const pw = await import("playwright").catch(() => req("playwright"));
const { chromium, devices } = pw.chromium ? pw : pw.default;
const ROOT = new URL("..", import.meta.url).pathname, PORT = 8796;
const TYPES = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".webmanifest":"application/manifest+json"};
const server = createServer(async (rq, res) => {
  const p = decodeURIComponent(new URL(rq.url, "http://x").pathname); const f = join(ROOT, p === "/" ? "index.html" : p);
  try{ const b = await readFile(f); res.writeHead(200, {"Content-Type":TYPES[extname(f)] || "application/octet-stream"}); res.end(b); }catch(e){ res.writeHead(404); res.end(); }
}).listen(PORT);
const problems = [];
const browser = await chromium.launch();
const ctx = await browser.newContext({...devices["iPhone 15"], serviceWorkers:"block"});
await ctx.route(/^https?:\/\/(?!localhost)/, r => r.abort());
await ctx.addInitScript(() => {
  localStorage.setItem("pp-onboarded", "1"); localStorage.setItem("pp-new-2", "1"); localStorage.setItem("pp-lang", "nl");
  // nagebootste iPhone-plug-in: onthoudt wat de app verstuurt en geeft opdrachten van de Watch door
  Object.defineProperty(window, "PP_STORE", {get:() => "ios", set(){}});   // config.js zet hem anders op "web"
  const N = window.__nav = {calls:[], queue:[], reach:true};
  window.Capacitor = {nativePromise:(plugin, m, o) => {
    if(plugin !== "Nav") return Promise.reject(new Error("geen plug-in"));
    N.calls.push({m, o});
    if(m === "pending") return Promise.resolve({action:N.queue.shift() || null, arrived:N.arrived || ""});
    // opname met het scherm uit
    if(m === "track"){ N.track = o.on; return Promise.resolve({on:o.on}); }
    if(m === "trackTake") return Promise.resolve({pts:JSON.parse(JSON.stringify(N.pts || [])), ended:!!N.ended});
    if(m === "trackDone"){ N.pts = o.n < 0 ? [] : (N.pts || []).slice(o.n); return Promise.resolve({}); }
    if(m === "watch") return Promise.resolve(o.test ? {sent:N.reach} : {paired:true});
    return Promise.resolve({});
  }};
  window.__cmd = a => { N.queue.push(a); dispatchEvent(new Event("ppaction")); };
  // nagebootste locatiedienst: de test bepaalt zelf wanneer er een positie of een fout komt
  const G = window.__gps = {ok:null, bad:null, cleared:0};
  navigator.geolocation.watchPosition = (ok, bad) => { G.ok = ok; G.bad = bad; return 7; };
  navigator.geolocation.clearWatch = () => { G.cleared++; G.ok = G.bad = null; };
  window.__fix = (lat, lon) => G.ok?.({coords:{latitude:lat, longitude:lon, accuracy:8, altitude:1800, heading:null, speed:0}, timestamp:Date.now()});
});
const p = await ctx.newPage(); p.setDefaultTimeout(15000); p.on("pageerror", e => problems.push(`fout in de pagina: ${e.message}`));
await p.goto(`http://localhost:${PORT}/index.html`); await p.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0);
await p.evaluate(async () => { closePicker(); const r = S.index.find(r => /Arlberg/.test(r[1])); localStorage.setItem("pp-dl-" + r[0], JSON.stringify({v:1, t:Date.now()})); await openArea(r[0]); });
await p.waitForTimeout(600);
const wait = ms => p.waitForTimeout(ms);
const last = m => p.evaluate(m => __nav.calls.filter(c => c.m === m).pop() || null, m);

// 1. navigatie starten: de stappen en de instellingen van de trilsignalen gaan mee
await p.evaluate(async () => { await dayRoute(); await new Promise(r => setTimeout(r, 400)); toggleFollow();
  const st = S.steps[0].line[0]; __fix(st[0], st[1]); await new Promise(r => setTimeout(r, 400)); });
const s1 = await last("start"), n1 = await p.evaluate(() => S.steps.length);
if(!s1) problems.push("bij het starten van de navigatie gaat er niets naar de plug-in");
else {
  const o = s1.o;
  if(o.steps.length !== n1) problems.push(`er gaan ${o.steps.length} stappen mee, de route heeft er ${n1}`);
  if(o.pre !== true || o.strong !== false || o.tap !== true || o.bg !== true) problems.push(`de standaardinstellingen van de trilsignalen kloppen niet: tap ${o.tap}, pre ${o.pre}, strong ${o.strong}, bg ${o.bg}`);
  const ok = new Set(["arrow.up", "arrow.turn.up.right", "arrow.turn.up.left", "arrow.up.right", "arrow.up.left", "cablecar", "figure.walk", "flag.checkered", "figure.skiing.downhill"]);
  const bad = o.steps.filter(s => !ok.has(s.icon) || !s.next || !s.line?.length);
  if(bad.length) problems.push(`${bad.length} stappen zonder geldige richting, tekst of lijn (de Watch kiest de trilling uit de richting)`);
  if(o.steps[o.steps.length - 1].icon !== "flag.checkered") problems.push("de laatste stap is niet 'aangekomen'");
}

// 2. een instelling wijzigen stuurt de route opnieuw, met de nieuwe waarde, en blijft bewaard
for(const [id, key] of [["watchStrong", "strong"], ["watchPre", "pre"]]){
  const before = (await last("start")).o[key];
  await p.evaluate(id => { const e = document.getElementById(id); e.checked = !e.checked; e.onchange({target:e}); }, id); await wait(150);
  const after = (await last("start")).o[key];
  if(after === before) problems.push(`de schakelaar ${id} komt niet aan op de Watch`);
}
const stored = await p.evaluate(() => localStorage.getItem("pp-watch"));
if(stored !== JSON.stringify({pre:false, strong:true, bg:true})) problems.push(`de instellingen van de trilsignalen worden niet bewaard: ${stored}`);

// 3. oefenknoppen: elk signaal gaat naar de Watch, en zonder Watch staat dat er
for(const k of ["left", "right", "lift", "off"]){
  await p.evaluate(k => document.querySelector(`.watch-try [data-wt="${k}"]`).onclick(), k); await wait(80);
  const c = await last("watch"); if(c?.o.test !== k) problems.push(`de oefenknop '${k}' stuurt ${JSON.stringify(c?.o)}`);
}
await p.evaluate(() => { __nav.reach = false; return document.querySelector('.watch-try [data-wt="left"]').onclick(); }); await wait(80);
const t3 = await p.evaluate(() => document.getElementById("toast").textContent);
if(!/niet bereikbaar/.test(t3)) problems.push(`zonder Watch meldt de oefenknop: "${t3}"`);

// 4. opdrachten van de Watch
await p.evaluate(() => __cmd("stop")); await wait(400);
const c4 = await p.evaluate(() => ({follow:S.follow, stop:__nav.calls.some(c => c.m === "stop")}));
if(c4.follow || !c4.stop) problems.push(`'Stop navigatie' vanaf de Watch stopt niet: ${JSON.stringify(c4)}`);

await p.evaluate(() => __cmd("rec")); await wait(400);
if(!await p.evaluate(() => !!D.rec)) problems.push("'Start opname' vanaf de Watch start de opname niet");
await p.evaluate(() => __cmd("rec")); await wait(300);   // twee keer drukken mag niets stukmaken
if(!await p.evaluate(() => !!D.rec)) problems.push("twee keer 'Start opname' stopt de opname");
await p.evaluate(() => __cmd("recstop")); await wait(600);
if(await p.evaluate(() => !!D.rec)) problems.push("'Stop opname' vanaf de Watch stopt de opname niet");

const calls0 = await p.evaluate(() => __nav.calls.filter(c => c.m === "start").length);
await p.evaluate(() => { const st = S.steps[0].line[0]; __cmd("valley"); setTimeout(() => __fix(st[0], st[1]), 300); }); await wait(2500);
const c5 = await p.evaluate(() => ({follow:S.follow, steps:S.steps.length, starts:__nav.calls.filter(c => c.m === "start").length, toast:document.getElementById("toast").textContent}));
if(!c5.follow || !c5.steps || c5.starts <= calls0) problems.push(`'Naar het dal' vanaf de Watch start geen navigatie: ${JSON.stringify(c5)}`);

// 6. weer, groep en noodgegevens voor de Watch
const st = await p.evaluate(async () => {
  const pos = S.steps[0].line[0]; __fix(pos[0], pos[1]); await new Promise(r => setTimeout(r, 200));
  S.wx = {area:S.area.id, c:{temperature_2m:-6.6, wind_speed_10m:23.7}, cd:{temperature_2m:1.2}, next24:11.6, depth:null, txt:"Lichte sneeuw"};
  G.code = "TEST"; G.members = new Map([
    ["a", {id:"a", name:"Ver", lat:pos[0] + .02, lon:pos[1], seen:Date.now() - 60000}],
    ["b", {id:"b", name:"Dichtbij", lat:pos[0], lon:pos[1] + .002, seen:Date.now()}],
    ["c", {id:"c", name:"Zonder plek", seen:Date.now()}]]);
  S.liftClose = "16:30";
  return {st:watchState(), nowMin:areaMin()};
});
{
  const {wx, group, sos, lang} = st.st, raw = JSON.stringify(st.st);
  if(/null/.test(raw)) problems.push(`er gaat een lege waarde (null) naar de Watch; die weigert het hele bericht: ${raw.slice(0, 200)}`);
  if(lang !== "nl") problems.push(`de taal gaat niet mee naar de Watch: ${lang}`);
  if(wx.top !== -7 || wx.dal !== 1 || wx.wind !== 24 || wx.snow !== 12 || "depth" in wx || !wx.area || wx.close !== "16:30") problems.push(`het weer voor de Watch klopt niet: ${JSON.stringify(wx)}`);
  const left = Math.round((wx.closeAt - Date.now() / 1000) / 60), want = 16 * 60 + 30 - st.nowMin;
  if(Math.abs(left - want) > 1) problems.push(`de sluitingstijd voor de Watch klopt niet: nog ${left} min, verwacht ${want}`);
  const m = group.members || [];
  if(m.length !== 3 || m[0].name !== "Dichtbij" || m[2].name !== "Zonder plek") problems.push(`de groep staat niet op afstand: ${JSON.stringify(m)}`);
  else {
    if(Math.abs(m[0].brg - 90) > 5 || Math.abs(m[0].dist - 150) > 30) problems.push(`'Dichtbij' ligt 150 m naar het oosten, de Watch krijgt ${m[0].dist} m en ${m[0].brg}°`);
    if(m[1].brg % 360 !== 0 || Math.abs(m[1].dist - 2220) > 60) problems.push(`'Ver' ligt 2,2 km naar het noorden, de Watch krijgt ${m[1].dist} m en ${m[1].brg}°`);
    if("dist" in m[2] || "brg" in m[2]) problems.push("een groepslid zonder locatie krijgt toch een afstand");
  }
  if(sos.num !== "112" || typeof sos.lat !== "number" || typeof sos.lon !== "number" || !sos.place || !(sos.alt > 500)) problems.push(`de noodgegevens voor de Watch kloppen niet: ${JSON.stringify(sos)}`);
}
// versturen: alleen als er iets veranderd is; zonder groep gaat er een lege groep mee
const sent = await p.evaluate(async () => { const n = () => __nav.calls.filter(c => c.m === "watch" && c.o.state).length;
  WLINK.sig = "";   // de klok van 20 s kan deze toestand al verstuurd hebben
  const a = n(); await watchPush(); const b = n(); await watchPush(); const c = n();
  G.code = null; await watchPush(); const last = __nav.calls.filter(c => c.m === "watch" && c.o.state).pop().o;
  return {first:b - a, again:c - b, group:last.state.group, tap:last.tap || null}; });
if(sent.first !== 1 || sent.again !== 0) problems.push(`de toestand gaat niet precies één keer naar de Watch: ${JSON.stringify(sent)}`);
if(sent.group.members || sent.tap) problems.push(`zonder groep gaat er toch een groep of een trilsignaal mee: ${JSON.stringify(sent)}`);
// laatste lift: één keer een trilsignaal, een half uur voor sluiten en alleen als je bezig bent
const ll = await p.evaluate(async () => { const m = areaMin() + 20, hh = String(Math.floor(m / 60) % 24).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
  S.liftClose = hh; const taps = () => __nav.calls.filter(c => c.m === "watch" && c.o.tap === "lastlift").length;
  const a = taps(); watchTick(); await new Promise(r => setTimeout(r, 100)); const b = taps(); watchTick(); await new Promise(r => setTimeout(r, 100)); const c = taps();
  return {follow:S.follow, first:b - a, again:c - b, ok:m < 24 * 60}; });
if(ll.ok && ll.follow && (ll.first !== 1 || ll.again !== 0)) problems.push(`het signaal 'laatste lift' komt niet precies één keer: ${JSON.stringify(ll)}`);

// 8. Siri: bestemming bij naam
const pl = (await last("places"))?.o;
if(!pl?.items?.length) problems.push("de namen voor Siri gaan niet naar de plug-in");
else {
  const kinds = pl.items.slice(0, 150).reduce((m, x) => (m[x.k] = (m[x.k] || 0) + 1, m), {});
  if(!kinds.r || !kinds.l || new Set(pl.items.map(x => x.id)).size !== pl.items.length) problems.push(`de namen voor Siri kloppen niet: ${JSON.stringify(kinds)}`);
  const area = await p.evaluate(() => S.area.id);
  for(const k of ["r", "l", "h"]){
    // een bestemming die vanaf hier echt bereikbaar is
    const it = await p.evaluate(({items, k}) => { const from = nearestNode(S.pos.lat, S.pos.lon).n, re = reachFrom(from);
      return items.filter(x => x.k === k).map(x => ({x, t:siriTarget(...x.id.split("|").slice(1, 2), x.id.split("|").slice(2).join("|"), from)})).find(o => o.t && o.t.node !== from && re[o.t.node] < Infinity) || null; }, {items:pl.items, k});
    if(!it){ if(k !== "h") problems.push(`geen bereikbare bestemming van soort ${k}`); continue; }
    await p.evaluate(() => { if(S.follow) toggleFollow(); }); await p.evaluate(a => __cmd(a), "go|" + it.x.id); await wait(900);
    const r = await p.evaluate(() => ({follow:S.follow, to:S.to, steps:S.steps.length}));
    if(!r.follow || r.to !== it.t.node || !r.steps) problems.push(`Siri "${it.x.n}" start de navigatie niet goed: ${JSON.stringify({...r, wil:it.t.node})}`);
  }
  const busy = await p.evaluate(() => S.follow);
  await p.evaluate(a => __cmd(a), `go|${area}|r|bestaat-niet`); await wait(500);
  if(await p.evaluate(() => S.follow) !== busy) problems.push("een onbekende bestemming verandert de lopende navigatie");
  // aankomst gemeld door de iPhone-app
  await p.evaluate(() => { __nav.arrived = "oude route"; dispatchEvent(new Event("pparrived")); }); await wait(1600);
  if(!await p.evaluate(() => S.follow)) problems.push("een aankomst van een oude route stopt de nieuwe navigatie");
  await p.evaluate(() => { __nav.arrived = liveSig; dispatchEvent(new Event("pparrived")); }); await wait(1800);
  if(await p.evaluate(() => S.follow)) problems.push("aankomst met het scherm uit stopt de navigatie in de app niet");
}

// 9. skidag met het scherm uit: een lift omhoog en een piste omlaag, terwijl de pagina sliep
const d9 = await p.evaluate(async () => {
  const w = ms => new Promise(r => setTimeout(r, ms)); if(S.follow) toggleFollow(); if(D.rec) await stopRec();
  localStorage.removeItem("pp-day:" + todayKey()); D.day = null;
  const A = S.area, lift = A.edges.filter(e => e.t === "l" && e.len > 1200 && A.nodes[e.b].ele - A.nodes[e.a].ele > 300 && A.outRuns[e.b].some(i => A.edges[i].len > 600 && A.edges[i].drop > 100)).sort((a, b) => a.i - b.i)[0];
  const run = A.edges[A.outRuns[lift.b].find(i => A.edges[i].len > 600 && A.edges[i].drop > 100)];
  S.area = {id:"ander-gebied", row:["ander-gebied", "Ander gebied"], bounds:L.latLngBounds([0, 0], [1, 1]), nodes:[], edges:[], huts:[]};   // verkeerd gebied open bij het starten
  startRec(); await w(100); const on = __nav.track; S.area = A;
  const walk = (pts, v, t) => { const out = []; let left = 0; for(let i = 1; i < pts.length; i++){ const a = pts[i-1], b = pts[i], d = meters(...a, ...b); for(let x = left; x < d; x += v * 5){ out.push([t, a[0] + (b[0]-a[0]) * x / d, a[1] + (b[1]-a[1]) * x / d, 8, 1800]); t += 5000; left = x + v * 5 - d; } } return [out, t]; };
  const t0 = Math.max(Date.now() - 3600000, new Date().setHours(0, 0, 1, 0)); const [up, t1] = walk(lift.pts, 5, t0), [down] = walk(run.pts, 12, t1 + 20000);
  __nav.pts = [...up, ...down]; const sent = __nav.pts.length;
  dispatchEvent(new Event("x")); await trackSync(); const s = D.day.sum, again = D.day.pts.length; __nav.pts = [...up, ...down]; await trackSync();   // nog een keer dezelfde punten: niet dubbel
  const res = {on, sent, left:__nav.pts.length, n:again, n2:D.day.pts.length, area:D.day.area === A.id, km:s.km, want:run.len / 1000, lifts:s.lifts, runs:s.runs, pistes:s.pisteList.length, vmax:s.vmax};
  // verkeerd gebied tijdens het ophalen: na het openen van het goede gebied alsnog herkend
  D.day.pts.forEach(p => { p[4] = -2; p[5] = 0; }); dayRematch(); res.rematch = D.day.pts.some(p => p[5] === 1) && D.day.pts.some(p => p[5] === 2);
  __nav.ended = true; await trackSync(); await w(300); res.rec = D.rec; res.off = __nav.track; __nav.ended = false; return res; });
if(!d9.on || d9.off || d9.rec) problems.push(`de opname in de iPhone-app gaat niet goed aan of uit: ${JSON.stringify(d9)}`);
if(d9.left || d9.n < 20 || d9.n !== d9.n2 || !d9.area || d9.lifts !== 1 || d9.runs !== 1 || !d9.pistes || Math.abs(d9.km - d9.want) > .25 * d9.want || Math.abs(d9.vmax - 43) > 6 || !d9.rematch) problems.push(`de skidag met het scherm uit klopt niet: ${JSON.stringify(d9)}`);

// 7. een onbekende opdracht doet niets
const errs = problems.length; await p.evaluate(() => __cmd("bestaat-niet")); await wait(300);
if(problems.length !== errs) problems.push("een onbekende opdracht geeft een fout");

await browser.close(); server.close();
console.log(problems.length ? problems.join("\n") + `\n\n${problems.length} problemen.` : "Apple Watch (webkant) in orde.");
process.exit(problems.length ? 1 : 0);
