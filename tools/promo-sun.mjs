// Opnames voor de video "Chase the sun" (store/video/promo-sun.html): de echte zon-en-schaduwlaag van de app.
//   node tools/promo-sun.mjs            → store/video/clips/en/sun/0000.jpg … (de dag van 08:00 tot 17:00, een beeld per 4 minuten)
//                                         store/video/shots/en/sun-off.png, sun-on.png (dagroute zonder en met "Zonnige pistes opzoeken")
//                                         store/video/shots/en/sun.json (per beeld het aandeel pistes in de zon; per route het aandeel in de zon)
// Beeldvullend (1080×1920), zonder knoppen of namen. AREA kiest het gebied. Heeft internet nodig voor de winterkaart.
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile, mkdir, writeFile } from "node:fs/promises";
import { extname, join } from "node:path";

const req = createRequire(import.meta.url);
const pw = await import("playwright").catch(() => req("playwright"));
const { chromium } = pw.chromium ? pw : pw.default;
const ROOT = new URL("..", import.meta.url).pathname, PORT = 8794, AREA = process.env.AREA || "Les Trois Vallées", AT = +(process.env.AT || 630);
const CLIP = join(ROOT, "store/video/clips/en/sun"), OUT = join(ROOT, "store/video/shots/en");
const TYPES = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".jpg":"image/jpeg", ".woff2":"font/woff2"};
const server = createServer(async (rq, res) => {
  const p = decodeURIComponent(new URL(rq.url, "http://x").pathname); const f = join(ROOT, p === "/" ? "index.html" : p);
  try{ const b = await readFile(f); res.writeHead(200, {"Content-Type":TYPES[extname(f)] || "application/octet-stream"}); res.end(b); }catch(e){ res.writeHead(404); res.end(); }
}).listen(PORT);
await mkdir(CLIP, {recursive:true});
const browser = await chromium.launch();
const ctx = await browser.newContext({viewport:{width:432, height:768}, deviceScaleFactor:2.5, isMobile:true, hasTouch:true, serviceWorkers:"block", locale:"en"});
await ctx.addInitScript(() => { localStorage.setItem("pp-onboarded", "1"); localStorage.setItem("pp-new-2", "1"); localStorage.setItem("pp-lang", "en"); localStorage.setItem("pp-theme", "light"); });
{ const d = new Date(); d.setUTCHours(7, 30, 0, 0); const OFFSET = d.getTime() - Date.now();   // de klok begint op 08:30 in de Alpen en loopt door: de dagroute plant een hele dag
  await ctx.addInitScript(off => { const D0 = Date; class D extends D0 { constructor(...a){ if(a.length) super(...a); else super(D0.now() + off); } static now(){ return D0.now() + off; } } window.Date = D; }, OFFSET); }
const p = await ctx.newPage(); p.on("pageerror", e => console.log("fout in de pagina:", e.message));

await p.goto(`http://localhost:${PORT}/index.html`); await p.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0);
await p.evaluate(async name => { closePicker(); const r = S.index.find(r => r[1] === name); localStorage.setItem("pp-dl-" + r[0], JSON.stringify({v:1, t:Date.now()})); await openArea(r[0]);
  S.labels = false; S.nums = false; S.peaksOn = false; S.hutsOn = false; S.svcOn = false; applyBase(); drawPeaks(); drawHuts(); return 0; }, AREA);
await p.addStyleTag({content:"#sheet,.topbar,.fabs,#tabbar,#ovBtn,#toast,.leaflet-control-container,#layerChips,.ad-slot,.sos-btn,#sosBtn,#sunBar{display:none!important}"});
await p.evaluate(() => { map.invalidateSize(); map.fitBounds(S.area.bounds, {paddingTopLeft:[10, 60], paddingBottomRight:[10, 110], animate:false}); return 0; });
await p.waitForTimeout(9000);
// de dag in beelden
const frames = [];
for(let m = 480, i = 0; m <= 1020; m += 4, i++){
  const pct = await p.evaluate(m => { S.sunOn = true; S.sunAt = m; drawSun(); const sun = sunShade(); let lit = 0, all = 0;
    for(const e of S.area.edges) if(e.t === "r"){ all++; if(sun.v[e.i] >= SUN_MIN) lit++; } return sun.alt > 2 ? Math.round(100 * lit / Math.max(1, all)) : 0; }, m);
  await p.waitForTimeout(120); await p.screenshot({path:join(CLIP, String(i).padStart(4, "0") + ".jpg"), type:"jpeg", quality:88}); frames.push([m, pct]);
}
console.log("beelden:", frames.length, "zon om 08:00 / 12:00 / 16:00:", frames[0][1], frames[60][1], frames[120][1]);
// de dagroute zonder en met "Zonnige pistes opzoeken", op tijdstip AT
const route = async sunny => { await p.evaluate(([sunny, at]) => { S.sunAt = at; S.sunny = sunny; drawSun(); dayRoute(); return 0; }, [sunny, AT]); await p.waitForTimeout(10000);
  await p.evaluate(() => { map.fitBounds(S.area.bounds, {paddingTopLeft:[10, 60], paddingBottomRight:[10, 110], animate:false}); return 0; }); await p.waitForTimeout(2500);
  const r = await p.evaluate(() => { const sun = sunShade(); let lit = 0, tot = 0; for(const s of S.path){ const e = s.e; if(e.t !== "r") continue; tot += e.len; if(sun.v[e.i] >= SUN_MIN) lit += e.len; }
    return {share:Math.round(100 * lit / Math.max(1, tot)), km:+(tot / 1000).toFixed(1), peek:document.getElementById("peek")?.innerText.replace(/\s+/g, " ").trim() || ""}; });
  await p.screenshot({path:join(OUT, sunny ? "sun-on.png" : "sun-off.png")}); return r; };
const off = await route(false), on = await route(true);
await writeFile(join(OUT, "sun.json"), JSON.stringify({area:AREA, at:AT, frames, off, on}));
console.log("route zonder:", JSON.stringify(off)); console.log("route met:", JSON.stringify(on));
await browser.close(); server.close();
