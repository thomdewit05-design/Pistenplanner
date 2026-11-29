// Echte schermen van de app voor de promovideo (store/video/promo.html): zonder kop en zonder frame.
//   node tools/promo-shots.mjs [taal, standaard en]
// Zelfde werkwijze als tools/store-shots.mjs. Heeft internet nodig voor de winterkaart en 3D.
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile, mkdir, writeFile } from "node:fs/promises";
import { extname, join } from "node:path";

const req = createRequire(import.meta.url);
const pw = await import("playwright").catch(() => req("playwright"));
const { chromium } = pw.chromium ? pw : pw.default;
const ROOT = new URL("..", import.meta.url).pathname, PORT = 8794, lang = process.argv[2] || "en";
const OUT = join(ROOT, "store/video/shots", lang + (process.env.TAG ? "-" + process.env.TAG : ""));
const TYPES = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".jpg":"image/jpeg", ".woff2":"font/woff2"};
const server = createServer(async (rq, res) => {
  const p = decodeURIComponent(new URL(rq.url, "http://x").pathname); const f = join(ROOT, p === "/" ? "index.html" : p);
  try{ const b = await readFile(f); res.writeHead(200, {"Content-Type":TYPES[extname(f)] || "application/octet-stream"}); res.end(b); }catch(e){ res.writeHead(404); res.end(); }
}).listen(PORT);
await mkdir(OUT, {recursive:true});
const AREA = process.env.AREA || "Les Trois Vallées", TAG = process.env.TAG ? "-" + process.env.TAG : "";   // TAG: eigen map per gebied, bv. en-zermatt
const browser = await chromium.launch();
const ctx = await browser.newContext({viewport:{width:430, height:932}, deviceScaleFactor:2, isMobile:true, hasTouch:true, serviceWorkers:"block", locale:lang, permissions:["geolocation"], geolocation:{latitude:45.33, longitude:6.58, accuracy:8}});
await ctx.addInitScript(l => {
  localStorage.setItem("pp-onboarded", "1"); localStorage.setItem("pp-new-2", "1"); localStorage.setItem("pp-lang", l); localStorage.setItem("pp-theme", "light");
  // een voorbeelddag voor het scherm met de cijfers van je skidag
  const d = new Date(), key = "pp-day:" + d.getFullYear() + String(d.getMonth() + 1).padStart(2, "0") + String(d.getDate()).padStart(2, "0");
  localStorage.setItem(key, JSON.stringify({areaName:"Les Trois Vallées", pts:[], sum:{n:900, km:31.4, hm:6200, runs:17, vmax:71, secs:5.2 * 3600, lifts:15, jumps:3, airMax:600, from:Date.now() - 6 * 3600e3, pistes:{}}}));
}, lang);
// CLOCK=08:30 (UTC+1, de Alpen in de winter): de klok van de pagina begint op die tijd en loopt gewoon door, zodat de dagroute een hele skidag plant, ook als je 's middags opneemt
if(process.env.CLOCK){ const [h, m] = process.env.CLOCK.split(":").map(Number), d = new Date(); d.setUTCHours(h - 1, m, 0, 0); const OFFSET = d.getTime() - Date.now();
  await ctx.addInitScript(off => { const D0 = Date; class D extends D0 { constructor(...a){ if(a.length) super(...a); else super(D0.now() + off); } static now(){ return D0.now() + off; } } window.Date = D; }, OFFSET); }
const p = await ctx.newPage(); p.on("pageerror", e => console.log("fout in de pagina:", e.message));
await p.goto(`http://localhost:${PORT}/index.html`); await p.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0);
await p.evaluate(async name => { closePicker(); const r = S.index.find(r => r[1] === name); localStorage.setItem("pp-dl-" + r[0], JSON.stringify({v:1, t:Date.now()})); await openArea(r[0]); document.documentElement.classList.add("ios"); return 0; }, AREA);
await p.waitForTimeout(12000);
const clean = () => p.evaluate(() => { document.getElementById("toast")?.classList.remove("on"); document.querySelectorAll(".ad-slot,.adsbygoogle,#adState").forEach(e => e.hidden = true); });
const shot = async name => { await clean(); await p.screenshot({path:join(OUT, name + ".png")}); console.log(name); };
const only = process.argv[3] ? process.argv[3].split(",") : null, want = n => !only || only.includes(n);

if(want("map")) await shot("map");
// Vandaag (weer, sneeuw, liften) en Ik (skidag in cijfers)
if(want("today")){ await p.evaluate(() => { setTab("today"); return 0; }); await p.waitForTimeout(2500); await shot("today"); }
if(want("me")){ await p.evaluate(() => { setTab("me"); return 0; }); await p.waitForTimeout(2500); await shot("me"); }
// Vandaag aan het eind van de dag: de liften sluiten over 25 minuten (op de klok van het skigebied; lukt niet vlak voor middernacht)
if(want("closing")){
  const ok = await p.evaluate(() => { const d = zoned(Date.now() + 25 * 60000); if(d.getDate() !== zoned().getDate()) return false;
    const keep = S.liftClose; S.liftClose = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0"); setTab("today"); window.__keepClose = keep; return true; });
  await p.waitForTimeout(2500);
  if(ok && await p.evaluate(() => !!document.querySelector("#today .closing-card"))) await shot("today-closing"); else console.log("closing: de waarschuwing is nu niet na te bootsen");
  await p.evaluate(() => { if(window.__keepClose) S.liftClose = window.__keepClose; return 0; });
}
// de reisplanner: vertrek over 5 dagen, een deel van de paklijst al ingepakt (aftelkaart op Vandaag en het reispaneel)
// de instellingen "Mijn skiën": niveau en "Buckelpistes vermijden" (voor, na het niveau, na de schakelaar) plus de plek van beide knoppen
if(only?.includes("settings")){
  await p.evaluate(() => { S.level = 3; S.noMogul = false; update(); openMenuAt("level"); return 0; }); await p.waitForTimeout(1500);
  await p.evaluate(() => { document.querySelector("#menu .flash")?.classList.remove("flash"); document.getElementById("gear").previousElementSibling.scrollIntoView({block:"start"}); return 0; }); await p.waitForTimeout(600);
  const box = sel => p.evaluate(s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.x + r.width / 2), Math.round(r.y + r.height / 2)]; }, sel);
  await writeFile(join(OUT, "settings.json"), JSON.stringify({level:await box('#level [data-v="2"]'), mogul:await box("#noMogul + i")}));
  await shot("set-0");
  await p.click('#level [data-v="2"]'); await p.waitForTimeout(600); await shot("set-1");
  await p.evaluate(() => { document.getElementById("noMogul").click(); return 0; }); await p.waitForTimeout(600); await shot("set-2");
  await p.evaluate(() => { S.noMogul = false; S.level = 2; update(); document.getElementById("menuClose").click(); return 0; }); await p.waitForTimeout(500);
}
// de instellingen voor snowboarders: Snowboard kiezen en "Sleepliften vermijden" (de hint onder Snowboard schuift de lijst op, dus elke plek na zijn stap meten)
if(only?.includes("tbar")){
  await p.evaluate(() => { S.board = false; S.noDrag = false; S.level = 2; update(); openMenuAt("level"); return 0; }); await p.waitForTimeout(1500);
  await p.evaluate(() => { document.querySelector("#menu .flash")?.classList.remove("flash"); const g = document.getElementById("gear").previousElementSibling; g.scrollIntoView({block:"start"});
    let sc = g.parentElement; while(sc && sc.scrollHeight <= sc.clientHeight + 2) sc = sc.parentElement; sc?.scrollBy(0, -78); return 0; }); await p.waitForTimeout(600);
  const box = sel => p.evaluate(s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.x + r.width / 2), Math.round(r.y + r.height / 2)]; }, sel);
  const pos = {board:await box('#gear [data-v="board"]')};
  await shot("tbar-0");
  await p.click('#gear [data-v="board"]'); await p.waitForTimeout(600); await shot("tbar-1"); pos.drag = await box("#noDrag + i");
  await p.evaluate(() => { document.getElementById("noDrag").click(); return 0; }); await p.waitForTimeout(600); await shot("tbar-2");
  await writeFile(join(OUT, "tbar.json"), JSON.stringify(pos));
  await p.evaluate(() => { S.noDrag = false; S.board = false; update(); document.getElementById("menuClose").click(); return 0; }); await p.waitForTimeout(500);
}
// "alleen blauw": niveau Makkelijk, van Courchevel naar Val Thorens (FROM/TO = lat,lon). Schrijft wat de app echt plant naar blue.json:
// per kleur het aantal pistes en de meters, de liften, en de lijn (schermpunten) met per punt welke stap het is.
if(only?.includes("blue")){
  const ll = (v, d) => (v || d).split(",").map(Number), F = ll(process.env.FROM, "45.4153,6.6347"), T = ll(process.env.TO, "45.2981,6.5800");
  await p.evaluate(() => { S.level = 1; S.board = false; update(); openMenuAt("level"); return 0; }); await p.waitForTimeout(1500);
  await p.evaluate(() => { document.querySelector("#menu .flash")?.classList.remove("flash"); const g = document.getElementById("gear").previousElementSibling; g.scrollIntoView({block:"start"});
    let sc = g.parentElement; while(sc && sc.scrollHeight <= sc.clientHeight + 2) sc = sc.parentElement; sc?.scrollBy(0, -78); return 0; }); await p.waitForTimeout(600);
  const easy = await p.evaluate(() => { const r = document.querySelector('#level [data-v="1"]').getBoundingClientRect(); return [Math.round(r.x + r.width / 2), Math.round(r.y + r.height / 2)]; });
  await shot("blue-set");
  await p.evaluate(([F, T]) => { document.getElementById("menuClose").click(); S.fromMe = false; S.wps = []; S.target = null; S.via = null; S.from = nearestNode(F[0], F[1]).n; S.to = nearestNode(T[0], T[1]).n; update(); fitRoute(); return 0; }, [F, T]);
  await p.waitForTimeout(7000); await shot("blue-route");
  await p.addStyleTag({content:"#sheet,.topbar,.fabs,#tabbar,#ovBtn,#toast,.leaflet-control-container,#layerChips,.ad-slot,.sos-btn,#sosBtn{display:none!important}"});
  await p.evaluate(() => { S.labels = false; S.nums = false; S.hutsOn = false; S.svcOn = false; applyBase(); drawHuts(); map.invalidateSize();
    map.fitBounds(L.latLngBounds(S.steps.flatMap(s => s.line)), {paddingTopLeft:[30, 150], paddingBottomRight:[30, 200], animate:false}); return 0; });
  await p.waitForTimeout(7000); await clean(); await p.screenshot({path:join(OUT, "blue-map.png")}); console.log("blue-map");
  const info = await p.evaluate(() => { const by = {}, m = {}; let lifts = 0;
    for(const s of S.path){ const e = s.e; if(e.t === "r"){ by[e.diff] = (by[e.diff] || 0) + 1; m[e.diff] = Math.round((m[e.diff] || 0) + e.len); } else if(e.t === "l") lifts++; }
    return {peek:document.getElementById("peek")?.innerText.replace(/\s+/g, " ").trim(), runs:by, metres:m, lifts, kinds:[...new Set(S.path.map(s => s.e.t))],
      path:S.path.map(s => [s.e.t, s.e.diff || "", s.e.name || "", Math.round(s.e.len)]),
      line:S.steps.flatMap((s, i) => s.line.map(q => { const c = map.latLngToContainerPoint(q); return [Math.round(c.x), Math.round(c.y), i]; })), steps:S.steps.map(s => [s.t || "", s.e?.t || "", s.e?.diff || "", (s.title || "").replace(/<[^>]+>/g, ""), Math.round(s.len || 0)])}; });
  await writeFile(join(OUT, "blue.json"), JSON.stringify({easy, ...info})); console.log("blue:", JSON.stringify({...info, line:info.line.length, path:info.path.length}));
  await browser.close(); server.close(); process.exit(0);
}
if(want("trip")){
  await p.evaluate(() => { const f = new Date(Date.now() + 5 * 864e5), t = new Date(Date.now() + 11 * 864e5), iso = d => d.toISOString().slice(0, 10);
    localStorage.setItem("pp-trip", JSON.stringify({area:S.area.id, from:iso(f), to:iso(t), pack:[0, 1, 2, 3, 4, 9]})); setTab("today"); return 0; });
  await p.waitForTimeout(2500); await shot("trip-card");
  await p.evaluate(() => { document.getElementById("tripOpen").click(); return 0; }); await p.waitForTimeout(2500); await shot("trip");
  await p.evaluate(() => { const d = document.querySelector(".pack")?.closest("section"); d?.scrollIntoView({block:"start"}); return 0; }); await p.waitForTimeout(800); await shot("trip-pack");
  await p.evaluate(() => { document.getElementById("detClose")?.click(); localStorage.removeItem("pp-trip"); return 0; });
}
await p.evaluate(() => { setTab("map"); return 0; }); await p.waitForTimeout(800);
// de groep op de kaart: nagebootste groepsleden rond het midden van het gebied
if(want("group")){
  await p.evaluate(() => { const c = map.getCenter(), now = Date.now();
    G.code = "ALPS"; G.name = "You"; G.id = "me"; G.members = new Map([["a", {id:"a", name:"Emma", lat:c.lat + .035, lon:c.lng - .05, seen:now, posTs:now}],
      ["b", {id:"b", name:"Noah", lat:c.lat - .03, lon:c.lng + .045, seen:now, posTs:now}], ["c", {id:"c", name:"Mia", lat:c.lat + .06, lon:c.lng + .03, seen:now, posTs:now}]]);
    drawMembers(); renderGroup(); return 0; });
  await p.waitForTimeout(1500); await shot("group-map");
  await p.evaluate(() => { setTab("group"); return 0; }); await p.waitForTimeout(2000); await shot("group");
  await p.evaluate(() => { setTab("map"); G.code = null; G.members = new Map(); drawMembers(); return 0; }); await p.waitForTimeout(600);
}
// dagroute op de winterkaart, en het paneel met de stappen
await p.evaluate(() => { dayRoute(); return 0; }); await p.waitForTimeout(9000);
// de cijfers van de dagroute zoals de app ze toont, voor de video
{ const info = await p.evaluate(() => { const pk = document.getElementById("peek"); const nodes = S.path.flatMap(s => [s.e.a, s.e.b]).map(n => S.area.nodes[n]);
    return {area:S.area.row[1], cc:S.area.row[2], peek:pk ? pk.innerText.replace(/\s+/g, " ").trim() : "", top:Math.max(...nodes.map(n => n.ele || 0)), line:S.steps.flatMap(s => s.line).filter((p, i) => i % 3 === 0).map(p => { const q = map.latLngToContainerPoint([p[0], p[1]]); return [Math.round(q.x), Math.round(q.y), +p[0].toFixed(4), +p[1].toFixed(4)]; }), lifts:S.path.filter(s => s.e.t === "l").map(s => s.e.name || "").filter((n, i, a) => n && n !== a[i - 1]), minLat:Math.min(...nodes.map(n => n.lat)), maxLat:Math.max(...nodes.map(n => n.lat))}; });
  await (await import("node:fs/promises")).writeFile(join(OUT, "route.json"), JSON.stringify(info, null, 1)); console.log("route:", JSON.stringify(info)); }
if(want("route")) await shot("route");
if(want("steps")){ await p.click("#peek .eta").catch(() => {}); await p.waitForTimeout(1500); await shot("steps"); await p.click("#handle").catch(() => {}); await p.waitForTimeout(800); }
// 3D
if(want("3d")){ await p.evaluate(() => { document.getElementById("threeBtn").click(); return 0; }); await p.waitForTimeout(25000); await shot("3d"); }
// navigatie, met de telefoon op het begin van de route
if(want("nav")){
  const at = await p.evaluate(() => { const s = S.path[0], n = S.area.nodes[s.rev ? s.e.b : s.e.a]; return {latitude:n.lat, longitude:n.lon}; }).catch(() => null);
  if(at) await ctx.setGeolocation({...at, accuracy:6});
  await p.evaluate(() => { toggleFollow(); return 0; }); await p.waitForTimeout(30000); await shot("nav");
}
await browser.close(); server.close();
