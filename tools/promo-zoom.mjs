// Opname voor de video "From space to piste" (store/video/promo-space.html): één doorlopende zoom op de echte kaart van de app,
// van de hele wereld naar één piste. Beeld voor beeld (elke stand wacht tot de kaart getekend is), 1080×1920, zonder knoppen.
//   node tools/promo-zoom.mjs [aantal beelden, standaard 330]
//   AREA="Zermatt" kiest het gebied (deel van de naam); de piste is de langste rode of zwarte met een naam.
// Over de kaart liggen stippen voor alle skigebieden uit data/index.json (dat is een tekening voor de video, de app zelf toont ze niet);
// ze vervagen bij het inzoomen. Schrijft store/video/clips/en/space/0000.jpg …, shots/en/space-end.png (het echte menu van de piste)
// en shots/en/space.json (per beeld het zoomniveau en hoeveel gebieden er in beeld zijn; de naam en cijfers van de piste).
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile, mkdir, rm, writeFile } from "node:fs/promises";
import { extname, join } from "node:path";

const req = createRequire(import.meta.url);
const pw = await import("playwright").catch(() => req("playwright"));
const { chromium } = pw.chromium ? pw : pw.default;
const ROOT = new URL("..", import.meta.url).pathname, PORT = 8792, N = +process.argv[2] || 330, AREA = process.env.AREA || "Zermatt";
const CLIP = join(ROOT, "store/video/clips/en/space"), OUT = join(ROOT, "store/video/shots/en");
const TYPES = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".jpg":"image/jpeg", ".woff2":"font/woff2"};
const server = createServer(async (rq, res) => {
  const p = decodeURIComponent(new URL(rq.url, "http://x").pathname); const f = join(ROOT, p === "/" ? "index.html" : p);
  try{ const b = await readFile(f); res.writeHead(200, {"Content-Type":TYPES[extname(f)] || "application/octet-stream"}); res.end(b); }catch(e){ res.writeHead(404); res.end(); }
}).listen(PORT);
await rm(CLIP, {recursive:true, force:true}); await mkdir(CLIP, {recursive:true});
const browser = await chromium.launch();
const ctx = await browser.newContext({viewport:{width:432, height:768}, deviceScaleFactor:2.5, isMobile:true, hasTouch:true, serviceWorkers:"block", locale:"en"});
await ctx.addInitScript(() => { localStorage.setItem("pp-onboarded", "1"); localStorage.setItem("pp-new-2", "1"); localStorage.setItem("pp-lang", "en"); localStorage.setItem("pp-theme", "light"); });
const p = await ctx.newPage(); p.on("pageerror", e => console.log("fout in de pagina:", e.message));
await p.goto(`http://localhost:${PORT}/index.html`); await p.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0);
const T = await p.evaluate(async name => { closePicker(); const r = S.index.find(r => r[1].includes(name)); localStorage.setItem("pp-dl-" + r[0], JSON.stringify({v:1, t:Date.now()})); await openArea(r[0]);
  S.labels = false; S.nums = false; S.peaksOn = false; S.hutsOn = false; S.svcOn = false; applyBase(); drawPeaks(); drawHuts();
  // de piste waar we landen: de langste rode of zwarte met een naam
  const A = S.area, e = A.edges.filter(e => e.t === "r" && e.name && (e.diff === "r" || e.diff === "s")).sort((a, b) => b.len - a.len)[0], mid = e.pts[Math.floor(e.pts.length / 2)];
  return {area:r[1], cc:r[2], total:S.index.length, ei:e.i, name:e.name, diff:e.diff, lat:mid[0], lng:mid[1]}; }, AREA);
console.log("doel:", JSON.stringify(T));
await p.addStyleTag({content:"#sheet,.topbar,.fabs,#tabbar,#ovBtn,#toast,.leaflet-control-container,#layerChips,.ad-slot,.sos-btn,#sosBtn{display:none!important} #map,.leaflet-container{background:#0A1420!important}"});
// stippen voor alle skigebieden, en de kaart mag verder uitzoomen dan in de app
await p.evaluate(() => { map.setMaxBounds(null); map.options.minZoom = 0; map.options.zoomSnap = 0; map.options.zoomDelta = .01; map.invalidateSize();
  const pane = map.createPane("dots"); pane.style.zIndex = 380; pane.style.pointerEvents = "none"; const R = L.canvas({pane:"dots", padding:.3});
  window.__dots = S.index.map(r => L.circleMarker([r[5], r[4]], {renderer:R, interactive:false, radius:2, stroke:false, fillColor:"#FFC400", fillOpacity:.95}).addTo(map)); return 0; });
const Z0 = 1.55, Z1 = 14.4, C0 = [44, 22], ease = u => u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
// eerst naar de beginstand en wachten tot de wereldkaart er staat (anders toont het eerste beeld nog het skigebied)
await p.evaluate(([C0, Z0]) => { map.setView(C0, Z0, {animate:false}); return 0; }, [C0, Z0]); await p.waitForTimeout(6000);
const frames = [], t0 = Date.now();
for(let i = 0; i < N; i++){
  const u = i / (N - 1), z = Z0 + (Z1 - Z0) * ease(u);
  const row = await p.evaluate(([z, u, T, C0, Z0]) => new Promise(done => {
    // het doel blijft op zijn plek in beeld staan terwijl we inzoomen, en schuift intussen naar het midden
    const a = map.project(C0, 0), b = map.project([T.lat, T.lng], 0), k = Math.pow(2, -(z - Z0)) * (1 - u) ** 1.2, c = map.unproject([b.x + (a.x - b.x) * k, b.y + (a.y - b.y) * k], 0);
    map.setView(c, z, {animate:false});
    const o = z < 6 ? .95 : Math.max(0, .95 * (1 - (z - 6) / 4)), rad = z < 3 ? 1.6 : z < 6 ? 2.4 : 3.5; for(const d of window.__dots) d.setStyle({fillOpacity:o, radius:rad});
    const bb = map.getBounds(); let n = 0; for(const r of S.index) if(bb.contains([r[5], r[4]])) n++;
    requestAnimationFrame(() => requestAnimationFrame(() => done([+z.toFixed(3), n]))); }), [z, u, T, C0, Z0]);
  await p.waitForFunction(() => ![...document.querySelectorAll(".leaflet-tile")].some(t => !t.classList.contains("leaflet-tile-loaded")), null, {timeout:6000}).catch(() => {});
  await p.waitForTimeout(i === 0 ? 2500 : 180);
  await p.screenshot({path:join(CLIP, String(i).padStart(4, "0") + ".jpg"), type:"jpeg", quality:88}); frames.push(row);
  if(i % 30 === 0) console.log(i, row.join(" "), Math.round((Date.now() - t0) / 1000) + " s");
}
// het echte menu van de piste als slotbeeld
const info = await p.evaluate(T => { const e = S.area.edges[T.ei]; edgePopup(T.ei, [T.lat, T.lng], nearestNode(T.lat, T.lng).n); return {len:Math.round(e.len), pop:""}; }, T);
await p.waitForTimeout(3500); info.pop = await p.evaluate(() => document.querySelector(".leaflet-popup-content")?.innerText.replace(/\s+/g, " ").trim() || "");
await p.screenshot({path:join(OUT, "space-end.png")});
await writeFile(join(OUT, "space.json"), JSON.stringify({target:{...T, ...info}, z0:Z0, z1:Z1, frames}));
console.log("klaar:", N, "beelden,", info.pop.slice(0, 120));
await browser.close(); server.close();
