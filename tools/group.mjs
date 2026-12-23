// Groepen: een uitnodiging vraagt eerst, het eerste bericht en het afscheid zijn versleuteld,
// en een oud plan van de groep verandert je route niet na een herstart.
//   node tools/group.mjs
import { createRequire } from "node:module";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { extname, join } from "node:path";

const req = createRequire(import.meta.url);
const pw = await import("playwright").catch(() => req("playwright"));
const { chromium, devices } = pw.chromium ? pw : pw.default;
const ROOT = new URL("..", import.meta.url).pathname, PORT = 8793;
const TYPES = {".html":"text/html", ".js":"text/javascript", ".css":"text/css", ".json":"application/json", ".svg":"image/svg+xml", ".png":"image/png", ".woff2":"font/woff2"};
const server = createServer(async (rq, res) => {
  const p = decodeURIComponent(new URL(rq.url, "http://x").pathname); const f = join(ROOT, p === "/" ? "index.html" : p);
  try{ const b = await readFile(f); res.writeHead(200, {"Content-Type":TYPES[extname(f)] || "application/octet-stream"}); res.end(b); }catch(e){ res.writeHead(404); res.end(); }
}).listen(PORT);
const browser = await chromium.launch(), problems = [];
// alles wat naar de groepsdienst gaat wordt opgevangen: geen echt verkeer, wel zien wát er verstuurd zou zijn
const INIT = () => { localStorage.setItem("pp-onboarded", "1"); localStorage.setItem("pp-new-2", "1"); localStorage.setItem("pp-lang", "nl");
  window.__posts = []; window.__sse = [];
  const real = window.fetch; window.fetch = (u, o) => /ntfy/.test(String(u)) ? (window.__posts.push({u:String(u), body:o?.body}), Promise.resolve(new Response("{}", {status:200}))) : real(u, o);
  window.EventSource = class { constructor(u){ window.__sse.push(String(u)); this.readyState = 1; setTimeout(() => this.onopen?.(), 0); } close(){ this.readyState = 2; } }; };
const open = async (extra, hash = "") => { const ctx = await browser.newContext({...devices["iPhone 15"], serviceWorkers:"block"});
  await ctx.route(/^https?:\/\/(?!localhost)/, r => r.abort()); await ctx.addInitScript(INIT); if(extra) await ctx.addInitScript(extra);
  const p = await ctx.newPage(); p.on("pageerror", e => problems.push(`fout in de pagina: ${e.message}`));
  await p.goto(`http://localhost:${PORT}/index.html${hash}`); await p.waitForFunction(() => typeof S !== "undefined" && S.index.length > 0); return {ctx, p}; };
const wait = ms => new Promise(r => setTimeout(r, ms));

// 1. een groep beginnen: het eerste bericht is versleuteld en gaat naar hetzelfde kanaal als waarop geluisterd wordt
{ const {ctx, p} = await open();
  const r = await p.evaluate(async () => { closePicker(); document.getElementById("gName").value = "Test"; gStart("ABCD12"); await new Promise(r => setTimeout(r, 1500));
    const first = {...window.__posts[0]}, sse = window.__sse[0]; gLeave(); await new Promise(r => setTimeout(r, 800)); const bye = window.__posts[window.__posts.length - 1];
    return {n:window.__posts.length, first, sse, bye, code:G.code}; });
  const enc = b => { try{ return JSON.parse(b).e === 2; }catch(e){ return false; } }, topic = u => (/\/(skipilot-g-[0-9a-f]+|pistenplanner-[a-z0-9]+)/.exec(u) || [])[1];
  if(!r.first || !enc(r.first.body)) problems.push(`het eerste bericht is niet versleuteld: ${String(r.first?.body).slice(0, 80)}`);
  if(!/^skipilot-g-/.test(topic(r.first?.u || "") || "") || topic(r.first.u) !== topic(r.sse || "")) problems.push(`het eerste bericht en het luisteren gebruiken niet hetzelfde versleutelde kanaal: ${topic(r.first?.u || "")} en ${topic(r.sse || "")}`);
  if(r.n < 2 || !enc(r.bye.body) || topic(r.bye.u) !== topic(r.first.u)) problems.push(`het afscheid is niet versleuteld naar het kanaal van de groep gegaan: ${JSON.stringify({n:r.n, u:r.bye?.u, body:String(r.bye?.body).slice(0, 60)})}`);
  if(r.code) problems.push("na het verlaten staat de groepscode er nog");
  await ctx.close(); }

// 2. een uitnodigingslink: eerst de vraag, niets verstuurd; delen staat uit; "niet meedoen" doet niets
{ const {ctx, p} = await open(() => localStorage.setItem("pp-group", JSON.stringify({code:null, name:"Test", id:"x1", follow:true, sharePos:true})), "#/g/WXYZ99");
  await p.waitForSelector(".join-ask", {timeout:8000}).catch(() => problems.push("de vraag om mee te doen verscheen niet bij een uitnodigingslink"));
  await wait(600);
  const a = await p.evaluate(() => ({posts:window.__posts.length, sse:window.__sse.length, code:G.code, share:document.getElementById("jaShare")?.checked, title:document.querySelector(".join-ask .dl-title")?.textContent}));
  if(a.posts || a.sse || a.code) problems.push(`er is al iets verstuurd of meegedaan vóór de keuze: ${JSON.stringify(a)}`);
  if(a.share !== false) problems.push("'Mijn positie delen' staat al aan in de vraag");
  if(!/WXYZ99/.test(a.title || "")) problems.push(`de vraag noemt de groep niet: ${a.title}`);
  await p.locator("#jaNo").click().catch(() => {}); await wait(500);
  const b = await p.evaluate(() => ({posts:window.__posts.length, code:G.code}));
  if(b.posts || b.code) problems.push(`"Niet meedoen" deed toch iets: ${JSON.stringify(b)}`);
  await ctx.close(); }

// 3. dezelfde link, nu meedoen: je doet mee, je positie wordt niet gedeeld
{ const {ctx, p} = await open(() => localStorage.setItem("pp-group", JSON.stringify({code:null, name:"Test", id:"x1", follow:true, sharePos:true})), "#/g/WXYZ99");
  await p.waitForSelector(".join-ask", {timeout:8000}).catch(() => {}); await p.locator("#jaYes").click().catch(() => {}); await wait(1500);
  const c = await p.evaluate(() => ({code:G.code, share:G.sharePos, posts:window.__posts.length}));
  if(c.code !== "WXYZ99" || c.share !== false || !c.posts) problems.push(`meedoen via de link klopt niet: ${JSON.stringify(c)}`);
  await ctx.close(); }

// 4. herstart met een bestaande groep: een plan van een uur geleden verandert je route niet, een nieuw plan wel
{ const {ctx, p} = await open(() => localStorage.setItem("pp-group", JSON.stringify({code:"ABCD12", name:"Test", id:"x1", follow:true, sharePos:false})));
  const r = await p.evaluate(async () => { closePicker(); const row = S.index.find(r => /Arlberg/.test(r[1])); localStorage.setItem("pp-dl-" + row[0], JSON.stringify({v:1, t:Date.now()})); await openArea(row[0]);
    const A = S.area, ls = A.edges.filter(e => e.t === "l"), mine = {from:ls[0].a, to:ls[3].b}; S.from = mine.from; S.to = mine.to; S.wps = []; S.target = null; update();
    const plan = ts => ({v:1, id:"ander", name:"Anna", ts, t:"plan", area:A.id, from:ls[5].a, to:ls[9].b, via:null, dk:"n", de:null, closed:[]});
    gHandle(plan(Date.now() - 3600e3)); await new Promise(r => setTimeout(r, 900)); const afterOld = {to:S.to, by:S.planBy || null, shown:G.plan?.name || null};
    gHandle(plan(Date.now() + 1000)); await new Promise(r => setTimeout(r, 1200)); return {mine, afterOld, afterNew:{to:S.to, by:S.planBy || null}, want:ls[9].b, adoptAfter:!!G.adoptAfter}; });
  if(!r.adoptAfter) problems.push("na een herstart is niet vastgelegd vanaf wanneer plannen gelden");
  if(r.afterOld.to !== r.mine.to || r.afterOld.by) problems.push(`een oud plan heeft de route veranderd: ${JSON.stringify(r.afterOld)}`);
  if(r.afterOld.shown !== "Anna") problems.push("het oude plan is niet meer te zien in de groep");
  if(r.afterNew.to !== r.want || r.afterNew.by !== "Anna") problems.push(`een nieuw plan is niet overgenomen: ${JSON.stringify(r.afterNew)}`);
  await ctx.close(); }

// 5. dezelfde code, elkaar zien: ook luisteren naar het oude kanaal (alleen aanmelden), antwoorden op een aanmelding, niet op het antwoord
const LIVE = () => { window.__fail = false; const real = window.fetch;
  window.fetch = (u, o) => /ntfy/.test(String(u)) ? (window.__fail ? Promise.resolve(new Response("", {status:503})) : (window.__posts.push({u:String(u), body:o?.body}), window.__bus?.(String(u), o?.body), Promise.resolve(new Response("{}", {status:200})))) : real(u, o);
  window.EventSource = class { constructor(u){ window.__sse.push(String(u)); window.__es = this; this.topics = String(u).split("/sse")[0].split("/").pop().split(","); this.readyState = 1; setTimeout(() => { this.onopen?.(); window.__sub?.(this.topics); }, 0); } close(){ this.readyState = 2; } };
  window.__deliver = (topic, message) => { const es = window.__es; if(es && es.readyState === 1 && es.topics.includes(topic)) es.onmessage?.({data:JSON.stringify({event:"message", time:Math.floor(Date.now() / 1000), topic, message})}); }; };
{ const {ctx, p} = await open(LIVE);
  const r = await p.evaluate(async () => { const sleep = ms => new Promise(r => setTimeout(r, ms)), plain = (id, t, extra = {}) => JSON.stringify({v:1, id, name:id, ts:Date.now(), t, ...extra});
    closePicker(); document.getElementById("gName").value = "Test"; gStart("ABCD12"); await sleep(1500);
    const enc = (await gKeys()).topic, old = "pistenplanner-abcd12", kind = async b => (await gOpen(b, enc))?.t, out = {sse:window.__sse[0], enc, n0:window.__posts.length};
    window.__deliver(old, plain("oud1", "hello")); window.__deliver(old, plain("oud2", "pos", {lat:47, lon:10})); await sleep(2600);
    out.oud1 = G.members.has("oud1"); out.oud2 = G.members.has("oud2"); out.n1 = window.__posts.length; out.reply = window.__posts[out.n1 - 1]; out.replyKind = await kind(out.reply.body);
    window.__deliver(enc, await gSeal({v:1, id:"nieuw1", name:"Nieuw", ts:Date.now(), t:"here"})); await sleep(2600); out.nieuw1 = G.members.has("nieuw1"); out.n2 = window.__posts.length;
    window.__deliver(enc, await gSeal({v:1, id:"nieuw2", name:"Nieuw2", ts:Date.now(), t:"hello"})); window.__deliver(enc, await gSeal({v:1, id:"nieuw3", name:"Nieuw3", ts:Date.now(), t:"hello"})); await sleep(2600); out.n3 = window.__posts.length; out.nieuw2 = G.members.has("nieuw2");
    window.__deliver(enc, plain("vals", "hello")); await sleep(300); out.vals = G.members.has("vals"); return out; });
  if(!r.sse.includes(r.enc + ",pistenplanner-abcd12/")) problems.push(`er wordt niet naar beide kanalen geluisterd: ${r.sse}`);
  if(!r.oud1) problems.push("een aanmelding van een oudere versie (oude kanaal) komt niet in de ledenlijst");
  if(r.oud2) problems.push("een onversleutelde positie op het oude kanaal is aangenomen");
  if(r.n1 !== r.n0 + 1 || r.replyKind !== "here" || !r.reply.u.includes(r.enc)) problems.push(`op een aanmelding volgt niet precies één versleuteld antwoord: ${JSON.stringify({n0:r.n0, n1:r.n1, kind:r.replyKind, u:r.reply?.u})}`);
  if(!r.nieuw1 || r.n2 !== r.n1) problems.push(`een antwoord ("here") is niet verwerkt of zelf weer beantwoord: ${JSON.stringify({lid:r.nieuw1, n1:r.n1, n2:r.n2})}`);
  if(!r.nieuw2 || r.n3 !== r.n2 + 1) problems.push(`twee aanmeldingen tegelijk geven niet samen één antwoord: ${JSON.stringify({n2:r.n2, n3:r.n3})}`);
  if(r.vals) problems.push("een onversleuteld bericht op het versleutelde kanaal is aangenomen");
  await ctx.close(); }

// 6. de aanmelding mislukt (dienst onbereikbaar): opnieuw zodra de verbinding er weer is, en daarna niet nog eens
{ const {ctx, p} = await open(LIVE);
  const r = await p.evaluate(async () => { const sleep = ms => new Promise(r => setTimeout(r, ms)); closePicker(); document.getElementById("gName").value = "Test"; window.__fail = true; gStart("ABCD12"); await sleep(1500);
    const a = {posts:window.__posts.length, ok:G.helloOk || null}; window.__fail = false; window.__es.onopen(); await sleep(1200); const b = {posts:window.__posts.length, ok:G.helloOk, kind:window.__posts[0] ? (await gOpen(window.__posts[0].body, (await gKeys()).topic))?.t : null};
    window.__es.onopen(); await sleep(800); return {a, b, again:window.__posts.length}; });
  if(r.a.posts || r.a.ok) problems.push(`een mislukte aanmelding telt als gelukt: ${JSON.stringify(r.a)}`);
  if(r.b.posts !== 1 || r.b.ok !== "ABCD12" || r.b.kind !== "hello") problems.push(`de aanmelding is niet opnieuw verstuurd toen de verbinding terug was: ${JSON.stringify(r.b)}`);
  if(r.again !== 1) problems.push("de aanmelding wordt bij elke nieuwe verbinding opnieuw verstuurd");
  await ctx.close(); }

// 7. twee telefoons met een nagebootste dienst ertussen (met geschiedenis, zoals since=3h): wie dezelfde code invult ziet elkaar;
//    daarna een "oudere versie" die zich onversleuteld op het oude kanaal aanmeldt: zichtbaar, en krijgt een versleuteld antwoord
{ const log = [], pages = [], topicOf = u => u.split("/").pop();
  const join = async name => { const o = await open(LIVE); pages.push(o.p);
    await o.p.exposeFunction("__bus", (u, body) => { const t = topicOf(u); log.push({t, body, at:Date.now()}); for(const q of pages) q.evaluate(([t, b]) => window.__deliver(t, b), [t, body]).catch(() => {}); });
    await o.p.exposeFunction("__sub", topics => { for(const m of log) if(topics.includes(m.t)) o.p.evaluate(([t, b]) => window.__deliver(t, b), [m.t, m.body]).catch(() => {}); });
    await o.p.evaluate(n => { closePicker(); document.getElementById("gName").value = n; }, name); return o; };
  const A = await join("Anna"); await A.p.evaluate(() => gStart("QWER56")); await wait(2500);     // Anna is er al even en deelt geen positie
  const B = await join("Bram"); await B.p.evaluate(() => { document.getElementById("gCode").value = "qwer56"; document.getElementById("gJoin").click(); }); await wait(4000);
  const names = p => p.evaluate(() => [...G.members.values()].map(m => m.name).sort().join(","));
  const a = await names(A.p), b = await names(B.p);
  if(a !== "Bram" || b !== "Anna") problems.push(`twee telefoons met dezelfde code zien elkaar niet: Anna ziet "${a}", Bram ziet "${b}"`);
  const before = log.length, enc = await A.p.evaluate(async () => (await gKeys()).topic);
  for(const q of pages) await q.evaluate(m => window.__deliver("pistenplanner-qwer56", m), JSON.stringify({v:1, id:"oud9", name:"Olaf", ts:Date.now(), t:"hello"})); await wait(3200);
  const a2 = await names(A.p), back = log.slice(before).filter(m => m.t === enc).length;
  if(!/Olaf/.test(a2)) problems.push(`een oudere versie met dezelfde code is niet te zien: Anna ziet "${a2}"`);
  if(back < 1) problems.push("de oudere versie krijgt geen versleuteld antwoord en ziet de groep dus niet");
  await A.ctx.close(); await B.ctx.close(); }

await browser.close(); server.close();
console.log(problems.length ? problems.join("\n") + `\n\n${problems.length} problemen.` : "Groepen in orde.");
process.exit(problems.length ? 1 : 0);
