"use strict";
const $ = id => document.getElementById(id);
// ---- animaties: panelen en menu's schuiven in beeld en weer weg ----
// Panelen gaan overal open en dicht met el.hidden; hier krijgt elk paneel een eigen "hidden" die bij sluiten eerst
// de weg-animatie afspeelt en dan pas echt verbergt. Code die el.hidden leest ziet meteen de nieuwe stand.
const HIDDEN = Object.getOwnPropertyDescriptor(HTMLElement.prototype, "hidden");
const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
// batterij sparen: zelf aangezet, of vanzelf onder 20% (als het toestel de batterijstand doorgeeft)
const POWER = {low:false, lite:false};
const saving = () => !!(S?.saver || POWER.low);
// lichte weergave: bij batterij sparen, en ook als iOS in de energiebesparingsmodus staat. iOS halveert dan de beeldsnelheid en knijpt de processor;
// met alle effecten aan gaat de app dan haperen. Dit gaat stil: geen melding, en de schakelaar 'Batterij sparen' verandert niet.
const light = () => saving() || POWER.lite;
function applySaver(){ const h = document.documentElement; h.classList.toggle("saver", saving()); h.classList.toggle("lite", light()); window.M3?.sync?.("sky"); }
// Batterij sparen gaat vanzelf aan bij een accu van 20% of lager (niet aan de lader). Alleen de echte accustand telt:
// de energiebesparingsmodus van iOS zetten veel mensen altijd aan, en dan ging sparen bij elke start aan met een onjuiste melding.
// level: 0..1, of onbekend (kleiner dan of gelijk aan 0, of geen getal): dan verandert er niets.
function setPower(level, charging, lowPower){
  if(lowPower !== undefined && POWER.lite !== !!lowPower){ POWER.lite = !!lowPower; applySaver(); }
  if(!(level > 0)) return;
  const was = POWER.low; POWER.low = !charging && level <= .2;
  if(was === POWER.low) return;
  applySaver();
  if(!POWER.low || S.saver) return;
  // de melding hooguit één keer per dag
  const day = new Date().toDateString(); let seen = ""; try{ seen = localStorage.getItem("pp-saver-told") || ""; }catch(e){}
  if(seen === day) return; try{ localStorage.setItem("pp-saver-told", day); }catch(e){}
  toast(`${tr("Batterij")} ${Math.round(level * 100)}%: ${tr("batterij sparen staat aan.")}`, 3500);
}
navigator.getBattery?.().then(b => { const upd = () => setPower(b.level, b.charging);
  b.addEventListener("levelchange", upd); b.addEventListener("chargingchange", upd); upd(); }).catch(() => {});
// iOS-app: de webweergave geeft de accustand niet door, dus die elke 5 minuten bij de app opvragen
if(window.PP_STORE === "ios" && !navigator.getBattery){ const ask = async () => { try{ const r = await window.Capacitor?.nativePromise?.("Nav", "battery", {});
  if(r) setPower(r.level, r.charging, !!r.lowPower); }catch(e){} };
  window.ppAskBattery = ask; ask(); setTimeout(ask, 3000); setInterval(ask, 5 * 60000);
  document.addEventListener("visibilitychange", () => { if(!document.hidden) ask(); }); }
function animHidden(el, ms = 220){
  if(!el) return;
  let want = el.hasAttribute("hidden"), timer = 0;
  Object.defineProperty(el, "hidden", {configurable:true, get(){ return want; }, set(v){
    v = !!v; if(v === want) return; want = v; clearTimeout(timer);
    if(!v){ el.classList.remove("closing"); HIDDEN.set.call(el, false); return; }
    if(calm()){ HIDDEN.set.call(el, true); return; }
    el.classList.add("closing");
    timer = setTimeout(() => { el.classList.remove("closing"); if(want) HIDDEN.set.call(el, true); }, ms);
  }});
}
// een los venster (zoals bij hotel of Pro) weghalen met een animatie
function animRemove(el, ms = 200){
  if(!el?.isConnected) return;
  if(calm()){ el.remove(); return; }
  el.removeAttribute("id"); el.querySelectorAll("[id]").forEach(x => x.removeAttribute("id"));   // een nieuw venster mag meteen dezelfde namen gebruiken
  el.classList.add("closing"); setTimeout(() => el.remove(), ms);
}

["picker", "status", "group", "diary", "menu", "sos", "layerMenu", "today", "me"].forEach(id => animHidden($(id), id === "layerMenu" ? 160 : 220));
const COUNTRY = {AT:"Oostenrijk", CH:"Zwitserland", FR:"Frankrijk", IT:"Italië", DE:"Duitsland", SI:"Slovenië", LI:"Liechtenstein", MC:"Monaco",
                 ES:"Spanje", AD:"Andorra", NO:"Noorwegen", SE:"Zweden", FI:"Finland", US:"Verenigde Staten", CA:"Canada",
                 JP:"Japan", CN:"China", KR:"Zuid-Korea", TW:"Taiwan", MN:"Mongolië", IN:"India", PK:"Pakistan", NP:"Nepal", IR:"Iran", IQ:"Irak",
                 TR:"Turkije", GE:"Georgië", AM:"Armenië", AZ:"Azerbeidzjan", LB:"Libanon", IL:"Israël", CY:"Cyprus", KZ:"Kazachstan", KG:"Kirgizië", UZ:"Oezbekistan",
                 TJ:"Tadzjikistan", RU:"Rusland"};
const REGIONS = [["alpen","Alpen"], ["pyreneeen","Pyreneeën"], ["scandinavie","Scandinavië"], ["noord-amerika","Noord-Amerika"], ["azie","Azië"]];
const regionName = r => (REGIONS.find(x => x[0] === r) || [, "Alpen"])[1];
const DIFF = {g:{nl:"groen",adj:"groene",lvl:1,spd:200,pen:1,col:"#22984A"}, b:{nl:"blauw",adj:"blauwe",lvl:1,spd:283,pen:1,col:"#1E66CC"},
              r:{nl:"rood",adj:"rode",lvl:2,spd:350,pen:1.8,col:"#D22E2E"}, s:{nl:"zwart",adj:"zwarte",lvl:3,spd:317,pen:3.5,col:"#121417"},
              f:{nl:"skiroute",adj:"skiroute",lvl:4,spd:250,pen:4,col:"#E08A1E"}, u:{nl:"onbekend",adj:"ongemarkeerde",lvl:2,spd:300,pen:1.8,col:"#8C99A6"},
              // Noord-Amerika: blauw vierkant is gemiddeld (zoals rood bij ons), dubbel zwart is expert
              B:{nl:"blauw (gemiddeld)",adj:"blauwe",lvl:2,spd:340,pen:1.8,col:"#1E66CC"}, x:{nl:"dubbel zwart",adj:"dubbelzwarte",lvl:3,spd:300,pen:4,col:"#121417"}};
const isDark = d => d === "s" || d === "x";
// eigenschappen van een piste: code -> [tekst, icoon]
const FLAG = {g:["Geprepareerd","check"], m:["Buckelpiste","warn"], b:["Niet geprepareerd","warn"], l:["Verlicht","moon"], s:["Kunstsneeuw","snow"], w:["Bospiste","tree"]};
const flagsOf = ids => { const f = new Set(); ids.forEach(i => (S.area.edges[i].f || "").split("").forEach(x => f.add(x))); return [...f].filter(x => FLAG[x]).sort((a, b) => "mbwlsg".indexOf(a) - "mbwlsg".indexOf(b)); };
const flagChips = fl => fl.length ? `<div class="flags">${fl.map(x => `<span class="flag f-${x}">${I(FLAG[x][1])}${FLAG[x][0]}</span>`).join("")}</div>` : "";
const LIFT = {chair_lift:"stoeltjeslift", gondola:"gondel", cable_car:"kabelbaan", "t-bar":"sleeplift", "j-bar":"sleeplift",
              platter:"schotellift", drag_lift:"sleeplift", rope_tow:"touwlift", magic_carpet:"lopende band", mixed_lift:"combibaan",
              funicular:"kabeltrein", lift:"lift"};
// eigen icoon per soort lift (gondel, stoeltjeslift, sleeplift, kabelbaan, lopende band, kabeltrein)
const LIFT_IC = {chair_lift:"chair", mixed_lift:"chair", cable_car:"cablecar", funicular:"train", magic_carpet:"carpet",
                 "t-bar":"drag", "j-bar":"drag", platter:"drag", drag_lift:"drag", rope_tow:"drag"};
const liftIc = kind => I(LIFT_IC[kind] || "lift");
const DRAG = new Set(["t-bar","j-bar","platter","drag_lift","rope_tow","magic_carpet"]);
const LIFT_WAIT = 2, WALK_SPD = 60;          // min wachten per lift, m/min lopen
const OFF_ROUTE = 120;                        // m van de route af = opnieuw plannen
const ANNOUNCE_AT = 120;                      // m voor een afslag: aankondigen

const S = {index:[], cc:"", q:"", area:null, from:null, to:null, via:null, target:null, level:2, free:false, down:true, mode:"fast",
           closed:new Set(), pick:"from", path:null, steps:[], sig:"", base:"winter", pistes:true, labels:true, nums:true, hutsOn:true, svcOn:true, region:"", voice:true, voiceLang:"", voiceName:"", pace:1, navAwake:true, speedo:true, noDrag:false, noMogul:false, board:false, peaksOn:true, watchTap:true, sunny:false, sunOn:false, lunch:null, night:false, liftOpen:"08:30", liftClose:"16:30", dayFrom:"", dayTo:"", closeWarned:null, wps:[], draw:false,
           pos:null, watch:null, follow:false, fromMe:false, offCount:0, nearSort:false, navIdx:0, spoken:{step:-1, pre:-1}};
// eerste keer openen: dan een korte kennismaking (welkomstschermen); bestaande gebruikers zien die niet
const FIRST_RUN = (() => { try{ return !localStorage.getItem("pistenplanner-app") && !localStorage.getItem("pp-onboarded"); }catch(e){ return false; } })();
try{ const s = JSON.parse(localStorage.getItem("pistenplanner-app")||"null");
  if(s) Object.assign(S, {level:s.level??2, free:!!s.free, down:s.down??true, mode:s.mode||"fast", base:s.base||"winter",
                          pistes:s.pistes??true, labels:s.labels??true, nums:s.nums??true, hutsOn:s.hutsOn??true, svcOn:s.svcOn??true, voice:s.voice??true, voiceLang:s.voiceLang||"", voiceName:s.voiceName||"", pace:+s.pace || 1, navAwake:s.navAwake ?? true, speedo:s.speedo ?? true, noDrag:!!s.noDrag, noMogul:!!s.noMogul, board:!!s.board, peaksOn:s.peaksOn ?? true, watchTap:s.watchTap ?? true, sunny:!!s.sunny, sunOn:!!s.sunOn, slopeOn:!!s.slopeOn, heatOn:!!s.heatOn, freeride:!!s.freeride, family:!!s.family, saver:!!s.saver, famPrev:s.famPrev ?? null, liftOpen:s.liftOpen||"08:30", liftClose:s.liftClose||"16:30", dayFrom:s.dayFrom||"", dayTo:s.dayTo||"", t3d:!!s.t3d, last:s.last}); }catch(e){}
const save = () => { try{ localStorage.setItem("pistenplanner-app", JSON.stringify({level:S.level, free:S.free, down:S.down,
  mode:S.mode, base:S.base, pistes:S.pistes, labels:S.labels, nums:S.nums, hutsOn:S.hutsOn, svcOn:S.svcOn, voice:S.voice, voiceLang:S.voiceLang, voiceName:S.voiceName, pace:S.pace, navAwake:S.navAwake, speedo:S.speedo, noDrag:S.noDrag, noMogul:S.noMogul, board:S.board, peaksOn:S.peaksOn, watchTap:S.watchTap, sunny:S.sunny, sunOn:S.sunOn, slopeOn:S.slopeOn, heatOn:S.heatOn, freeride:S.freeride, family:S.family, famPrev:S.famPrev, saver:S.saver, liftOpen:S.liftOpen, liftClose:S.liftClose, dayFrom:S.dayFrom, dayTo:S.dayTo, t3d:S.t3d, last:S.area?.id})); }catch(e){} };
// melding dat iets gelukt is: met een vinkje dat zich tekent
const okToast = (m, ms = 2600) => { toast(m, ms); const t = $("toast"); if(!t) return;
  t.insertAdjacentHTML("afterbegin", '<svg class="ok-draw" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M7 12.5l3.2 3.2L17 9"/></svg>'); };
let tt; const toast = (m, ms=2200) => { const t=$("toast"); t.textContent=m;
  // bij een open paneel boven het paneel (niet over de tekst erin); in een scherm als Vandaag onderaan boven de tabbalk
  const full = [...document.querySelectorAll(".picker")].some(e => !e.hidden), sh = $("sheet");
  t.classList.toggle("low", full); t.classList.toggle("over-sheet", !full && !!sh?.classList.contains("open")); t.classList.add("on"); clearTimeout(tt); tt=setTimeout(()=>t.classList.remove("on"), ms); };
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const norm = s => s.normalize("NFD").replace(/[̀-ͯ]/g,"").toLowerCase();
const meters = (a1, o1, a2, o2) => { const k = Math.cos((a1+a2)/2*Math.PI/180); return Math.hypot((o2-o1)*111320*k, (a2-a1)*110540); };
// afstand van punt p tot lijnstuk a-b (alles [lat, lon]); t = positie op het lijnstuk (0..1)
function segDist(p, a, b){
  const k = Math.cos(p[0]*Math.PI/180), ax = (a[1]-p[1])*111320*k, ay = (a[0]-p[0])*110540, bx = (b[1]-p[1])*111320*k, by = (b[0]-p[0])*110540;
  const dx = bx-ax, dy = by-ay, L2 = dx*dx+dy*dy, t = L2 ? Math.max(0, Math.min(1, -(ax*dx+ay*dy)/L2)) : 0;
  return {d:Math.hypot(ax+t*dx, ay+t*dy), t, len:Math.sqrt(L2)};
}
const bearing = (p, q) => Math.atan2((q[1]-p[1])*Math.cos(p[0]*Math.PI/180), q[0]-p[0]) * 180/Math.PI;
const I = n => `<svg class="ic"><use href="#i-${n}"/></svg>`;
// ================= eigen beeldtaal =================
// Eén stijl voor alle illustraties: vlakke berglagen in de kleuren van de app, met één geel accent. De kleuren komen uit CSS (--art-*), dus licht en donker kloppen vanzelf.
const ART_BG = `<rect width="160" height="120" fill="var(--art-sky)"/><circle class="a-sun" cx="126" cy="28" r="11" fill="var(--art-sun)"/>
  <path class="a-l1" d="M0 96 26 56l14 18 24-36 24 38 20-24 52 50v18H0Z" fill="var(--art-far)"/>
  <g class="a-l2"><path d="M0 120V88l28-28 22 24 32-46 34 50 14-14 30 28v18Z" fill="var(--art-mid)"/>
  <path d="M82 38 71 54l7-3 4 7 6-8 7 5Z" fill="var(--art-snow)"/><path d="M28 60l-8 9 6-1 3 5 4-6 5 2Z" fill="var(--art-snow)"/></g>
  <path d="M0 120v-16c28-12 52-3 82-9s50-13 78-3v28Z" fill="var(--art-near)"/>`;
const ART_FG = {
  route:`<path class="a-draw" pathLength="1" d="M82 46c16 9 18 18 2 26s-22 16-4 26 30 6 42 14" fill="none" stroke="var(--art-accent)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><circle class="a-pop" cx="82" cy="46" r="5" fill="var(--art-snow)" stroke="var(--art-accent)" stroke-width="3"/><path class="a-pop d2" d="M122 100v-13l10 4-10 4" fill="var(--art-accent)" stroke="var(--art-accent)" stroke-width="2" stroke-linejoin="round"/>`,
  skiday:`<path class="a-draw rev" pathLength="1" d="M96 92c-14 6-30 2-44 10s-24 12-40 14M104 94c-14 7-30 3-44 11s-22 11-38 13" fill="none" stroke="var(--art-track)" stroke-width="2.5" stroke-linecap="round"/><g class="a-ski"><circle cx="104" cy="86" r="4.5" fill="var(--art-accent)"/><path d="M104 91l-5 9m5-9 6 7m-13 3 16-4" fill="none" stroke="var(--art-ink)" stroke-width="2.6" stroke-linecap="round"/></g>`,
  season:`<g class="a-pop" transform="translate(22 66)"><rect width="44" height="40" rx="8" fill="var(--art-snow)"/><rect width="44" height="12" rx="6" fill="var(--art-accent)"/><path d="M10 22h6m6 0h6m6 0h2M10 30h6m6 0h6" stroke="var(--art-far)" stroke-width="4" stroke-linecap="round"/></g>`,
  group:`<g stroke="var(--art-snow)" stroke-width="2.5"><path class="a-drop" d="M48 70c-8 0-14 6-14 14 0 10 14 22 14 22s14-12 14-22c0-8-6-14-14-14Z" fill="var(--art-accent)"/><path class="a-drop d1" d="M92 58c-8 0-14 6-14 14 0 10 14 22 14 22s14-12 14-22c0-8-6-14-14-14Z" fill="var(--art-pin2)"/><path class="a-drop d2" d="M128 78c-7 0-12 5-12 12 0 9 12 18 12 18s12-9 12-18c0-7-5-12-12-12Z" fill="var(--art-pin3)"/></g><circle cx="48" cy="84" r="4.5" fill="var(--art-snow)"/><circle cx="92" cy="72" r="4.5" fill="var(--art-snow)"/><circle cx="128" cy="90" r="4" fill="var(--art-snow)"/>`,
  favs:`<path class="a-pop a-star" d="M44 14l5.6 11.6 12.6 1.7-9.2 8.8 2.3 12.5L44 42.5l-11.3 6.1L35 36.1l-9.2-8.8 12.6-1.7Z" fill="var(--art-accent)" stroke="var(--art-snow)" stroke-width="2.5" stroke-linejoin="round"/>`,
  offline:`<path class="a-pop" d="M40 44a13 13 0 0 1 25-5 10 10 0 0 1 3 20H42a8 8 0 0 1-2-15Z" fill="var(--art-snow)"/><path class="a-draw" pathLength="1" d="M36 28l36 36" stroke="var(--art-accent)" stroke-width="5" stroke-linecap="round"/>`,
  noarea:`<path d="M48 120V52" stroke="var(--art-ink)" stroke-width="5" stroke-linecap="round"/><path class="a-pop" d="M48 56h34l8 8-8 8H48Z" fill="var(--art-accent)"/><path class="a-pop d2" d="M48 78H20l-8 7 8 7h28Z" fill="var(--art-snow)"/>`,
  voice:`<rect x="30" y="50" width="40" height="64" rx="9" fill="var(--art-snow)"/><path d="M50 92V68m0 0-8 8m8-8 8 8" stroke="var(--art-far)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path class="a-draw" pathLength="1" d="M80 66c5 5 5 15 0 20M88 58c10 9 10 27 0 36" stroke="var(--art-accent)" stroke-width="4" fill="none" stroke-linecap="round"/>`};
const ART = k => `<svg class="art" viewBox="0 0 160 120" aria-hidden="true" preserveAspectRatio="xMidYMid slice">${ART_BG}${ART_FG[k] || ""}</svg>`;
// embleem van een prestatie: een schild in brons, zilver of goud; nog niet behaald als omtrek
const BADGE_TIER = {first:1, jump1:1, air1:2, days5:1, days20:3, km20:1, km50:3, runs20:2, hm5k:2, everest:3, hm100k:3, v60:1, v80:3, black:1, black10:2, areas3:1, areas10:3, early:1, long:2};
const emblem = (b, ok) => `<span class="emb t${BADGE_TIER[b.id] || 1}${ok ? " ok" : ""}"><svg viewBox="0 0 48 52" aria-hidden="true"><path class="emb-s" d="M24 3 43 11v17c0 10-7.5 17-19 21C12.500 45 5 38 5 28V11Z"/><path class="emb-h" d="M24 3 43 11v7L24 10 5 18v-7Z"/></svg>${I(b.icon)}</span>`;
const TURN_ICON = {"rechtdoor":"straight", "houd rechts aan":"sright", "ga rechtsaf":"right", "houd links aan":"sleft", "ga linksaf":"left"};
const hideSplash = () => { const sp = $("splash"); if(!sp || sp.classList.contains("out")) return; sp.classList.add("out"); setTimeout(() => sp.remove(), 600); if(FIRST_RUN) setTimeout(onboarding, 450); };
// trillingen bij belangrijke momenten (iPhone en Android via de Haptics-plug-in, anders de trilfunctie van de browser)
function buzz(kind = "light"){
  const cap = window.Capacitor;
  try{
    if(kind === "select"){ if(cap?.isNativePlatform?.()){ if(!buzz.sel){ buzz.sel = 1; cap.nativePromise("Haptics", "selectionStart", {}).catch(() => {}); } cap.nativePromise("Haptics", "selectionChanged", {}).catch(() => {}); } else navigator.vibrate?.(4); return; }
    if(cap?.isNativePlatform?.()){ (kind === "success" ? cap.nativePromise("Haptics", "notification", {type:"SUCCESS"}) : cap.nativePromise("Haptics", "impact", {style:kind === "medium" ? "MEDIUM" : "LIGHT"})).catch(() => {}); return; }
    navigator.vibrate?.(kind === "success" ? [12, 40, 12] : 10);
  }catch(e){}
}
// welkomstschermen: drie korte kaarten met wat de app doet, en waarom hij je locatie vraagt
function onboarding(custom){
  if(document.querySelector(".onb")) return;
  const art = k => ART(k);
  const slides = custom?.slides || [
    ["route", "Nooit meer verdwalen op de piste", "Kies een skigebied, tik aan waar je heen wilt en Skipilot plant de route over pistes en liften die bij je niveau passen."],
    ["ask", "Hoe ski jij?", "Dan past de eerste route meteen bij je. Je kunt dit later altijd aanpassen."],
    ["where", "Waar ga je skiën?", "Kies een skigebied en download het één keer. Daarna werkt alles op de berg, ook zonder bereik."]];
  const el = document.createElement("div"); el.className = "onb"; el.setAttribute("role", "dialog"); el.setAttribute("aria-modal", "true");
  let i = 0;
  const done = () => { try{ localStorage.setItem(custom?.key || "pp-onboarded", "1"); }catch(e){} el.classList.add("out"); setTimeout(() => el.remove(), 350); buzz("success"); };
  const paint = () => {
    const [k, h, t] = slides[i], last = i === slides.length - 1;
    // "ask": ski's of snowboard en je niveau (dezelfde knoppen als in de instellingen); "where": bij mij in de buurt of zelf zoeken
    const seg = (id, opts) => `<div class="seg onb-seg" data-for="${id}">${opts.map(([v, lab, sw]) => `<button type="button" data-v="${v}" aria-pressed="${id === "gear" ? (v === "board") === !!S.board : +v === S.level}">${sw ? `<span class="sw" style="background:${sw}"></span>` : ""}${lab}</button>`).join("")}</div>`;
    const body = k === "ask" ? `<div class="onb-q"><p class="label">Je gaat op</p>${seg("gear", [["ski", "Ski's"], ["board", "Snowboard"]])}<p class="label">Jouw niveau</p>${seg("level", [["1", "Makkelijk", "var(--p-blue)"], ["2", "Gemiddeld", "var(--p-red)"], ["3", "Moeilijk", "var(--p-black)"]])}</div>`
      : k === "where" ? `<div class="onb-q"><button type="button" class="btn primary" id="onbNear">${I("locate")}Bij mij in de buurt</button><button type="button" class="btn ghost" id="onbSearch">${I("search")}Zelf zoeken</button></div>`
      : `<div class="onb-art">${custom ? `<span class="onb-ic">${I(k)}</span>` : art(k)}</div>`;
    const ownBtns = k === "where";
    // "Overslaan" staat buiten de kaart: binnen de schuivende kaart zou hij aan de kaart hangen in plaats van aan het scherm, en over de titel vallen
    el.innerHTML = `<button type="button" class="onb-skip">Overslaan</button><div class="onb-card">${custom?.label ? `<p class="label onb-label">${custom.label}</p>` : ""}${k === "ask" || k === "where" ? "" : body}<h2>${tr(h)}</h2><p>${tr(t)}</p>${k === "ask" || k === "where" ? body : ""}
      <div class="onb-dots">${slides.map((_, j) => `<i class="${j === i ? "on" : ""}"></i>`).join("")}</div>
      ${ownBtns ? "" : `<button type="button" class="btn primary onb-next">${last ? "Aan de slag" : "Volgende"}</button>`}</div>`;
    el.querySelector(".onb-skip").onclick = done;
    el.querySelector(".onb-next")?.addEventListener("click", () => { buzz(); if(last) done(); else go(1); });
    el.querySelectorAll(".onb-seg button").forEach(b => b.onclick = () => { buzz("select"); document.querySelector(`#${b.parentElement.dataset.for} [data-v="${b.dataset.v}"]`)?.click();
      b.parentElement.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); });
    el.querySelector("#onbNear")?.addEventListener("click", () => { done(); $("nearBtn")?.click(); });
    el.querySelector("#onbSearch")?.addEventListener("click", () => { done(); setTimeout(() => $("q")?.focus(), 400); });
    const card = el.querySelector(".onb-card"); card.style.setProperty("--dx", `${dirNow * 60}px`); card.classList.add("onb-in");
  };
  // vegen tussen de schermen
  let dirNow = 0, x0 = null;
  const go = d => { const j = i + d; if(j < 0) return; if(j >= slides.length) return done(); dirNow = d; i = j; buzz(); paint(); };
  el.addEventListener("pointerdown", e => { x0 = e.clientX; });
  el.addEventListener("pointerup", e => { if(x0 == null) return; const dx = e.clientX - x0; x0 = null; if(Math.abs(dx) > 50) go(dx < 0 ? 1 : -1); });
  paint(); document.body.appendChild(el);
}

// ================= kaart =================
// een getekende tegel zonder kopiëren in zijn canvas zetten (bitmaprenderer); oudere toestellen: gewoon tekenen
function putBitmap(t, b){
  if(typeof ImageBitmap !== "undefined" && b instanceof ImageBitmap){ try{ const c = t.getContext("bitmaprenderer"); if(c){ c.transferFromImageBitmap(b); return; } }catch(e){} }
  t.getContext("2d").drawImage(b, 0, 0); b.close?.();
}
// tegels pas laden als het zoomen klaar is (niet voor elk tussenniveau tijdens het knijpen)
L.GridLayer.mergeOptions({updateWhenZooming:false});
const map = L.map("map", {zoomControl:false, preferCanvas:true, worldCopyJump:false, minZoom:6}).setView([46.4, 10.5], 7);
L.control.zoom({position:"bottomright"}).addTo(map);
map.attributionControl.setPrefix(false);
map.createPane("labels"); map.getPane("labels").style.zIndex = 350; map.getPane("labels").style.pointerEvents = "none";
const ESRI = "Satelliet © Esri, Maxar, Earthstar Geographics, GIS User Community";
// in config.js kun je eigen tegels met een sleutel instellen (nodig voor commercieel gebruik); anders de gratis tegels
const MAPCFG = window.PP_CONFIG?.maps || {};
const tiles = (k, url, opts) => MAPCFG[k]?.url
  ? L.tileLayer(MAPCFG[k].url, {...opts, ...(MAPCFG[k].options || {}), attribution:k === "labels" ? undefined : MAPCFG.attribution || opts.attribution})
  : L.tileLayer(url, opts);
const baseLayers = {
  sat: tiles("sat", "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        {maxZoom:19, maxNativeZoom:18, crossOrigin:true, attribution:ESRI}),
  topo: tiles("topo", "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
        {maxZoom:19, maxNativeZoom:17, subdomains:"abc", crossOrigin:true, attribution:"Kaart © OpenTopoMap (CC-BY-SA), © OpenStreetMap"}),
  osm: tiles("osm", "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        {maxZoom:19, crossOrigin:true, attribution:"© OpenStreetMap-bijdragers"}),
  // winterkaart: door de app zelf getekend uit hoogtegegevens (terrain.js), met wegen en plaatsnamen van Esri erover
  winter:new (L.GridLayer.extend({
    createTile(c, done){
      const t = document.createElement("canvas"), r = devicePixelRatio > 1.5 ? 2 : 1;   // scherp op een retinascherm
      t.width = t.height = 256 * r;
      PPterrain.get(darkMap() ? "winterd" : "winter", c.z, c.x, c.y, r).then(b => { putBitmap(t, b); done(null, t); }, e => done(e, t));
      return t;
    }
  }))({maxZoom:19, maxNativeZoom:16, keepBuffer:3, attribution:'Winterkaart van Skipilot · hoogte: <a href="https://github.com/tilezen/joerd/blob/master/docs/attribution.md">Mapzen Terrain Tiles</a> · wegen en namen: Esri'})
};
// steilheidskaart: hellingen van 30° en steiler gekleurd (terrain.js rekent het uit de hoogtetegels)
map.createPane("slope").style.cssText = "z-index:350;pointer-events:none";
const slopeLayer = new (L.GridLayer.extend({
  createTile(c, done){
    const t = document.createElement("canvas"); t.width = t.height = 256;
    PPterrain.get("slope", c.z, c.x, c.y, 1).then(b => { putBitmap(t, b); done(null, t); }, e => done(e, t));
    return t;
  }
}))({pane:"slope", minZoom:11, maxZoom:19, maxNativeZoom:15, opacity:.85, keepBuffer:2});
const roadsLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}",
        {maxZoom:19, maxNativeZoom:18, crossOrigin:true, pane:"labels", opacity:.8});
const labelLayer = tiles("labels", "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
        {maxZoom:19, maxNativeZoom:18, crossOrigin:true, pane:"labels", opacity:.95});
const canvas = L.canvas({padding:.4, tolerance:6});
const svgR = L.svg({padding:.4});
const pisteLayer = L.layerGroup().addTo(map), pisteDetail = L.layerGroup();
function syncDetail(){ const on = !!S.pistes && map.getZoom() >= 12 && map.hasLayer(pisteLayer); if(on !== map.hasLayer(pisteDetail)) on ? pisteDetail.addTo(map) : pisteDetail.remove(); }
map.createPane("dim").style.cssText = "z-index:405;pointer-events:none";
const dimR = L.canvas({padding:.4, pane:"dim"});
const dimLayer = L.layerGroup().addTo(map);     // pistes die je vanaf A niet kunt bereiken
const routeLayer = L.layerGroup().addTo(map);
const markLayer = L.layerGroup().addTo(map);
let meMarker = null, meCircle = null;

function applyBase(){
  Object.entries(baseLayers).forEach(([k, l]) => k===S.base ? l.addTo(map) : l.remove());
  baseLayers[S.base].bringToBack();
  ((S.base==="sat" || S.base==="winter") && S.labels) ? labelLayer.addTo(map) : labelLayer.remove();
  S.base==="winter" ? roadsLayer.addTo(map) : roadsLayer.remove();
  if(M3.mode) for(const l of [...Object.values(baseLayers), labelLayer, roadsLayer]) l.remove();   // onder de 3D-kaart niets laden
  S.pistes ? pisteLayer.addTo(map) : pisteLayer.remove(); syncDetail();
  S.slopeOn && !M3.mode ? slopeLayer.addTo(map) : slopeLayer.remove();
  document.querySelectorAll("input[name=base]").forEach(r => r.checked = r.value===S.base);
  $("showPistes").checked = S.pistes; $("showLabels").checked = S.labels; $("showNums").checked = S.nums; $("showPeaks").checked = S.peaksOn;
  if(typeof drawNumbers === "function") drawNumbers();
  M3.sync("base", "pistes");
  save();
}

// ================= gebieden =================
const shards = {};
// versie van de kaartdata: verhogen na het opnieuw bouwen van data/, zodat telefoons de nieuwe bestanden ophalen
const DATA_V = "d6";
// ================= kilometers: opgave van het gebied naast onze meting =================
// De kilometers in data/index.json zijn gemeten langs de pistes op de kaart. Skigebieden geven zelf vaak een hoger getal op
// (ze tellen de breedte van pistes mee, of skiroutes). Waar we de opgave van het gebied konden bevestigen, tonen we beide, elk met zijn naam.
// Sleutel: de eerste 8 tekens van het id. Waarde: [km volgens het gebied, bron, seizoen]. Alleen bevestigde getallen; de rest staat als "gemeten".
const OFFICIAL_KM = {b4c1b4b8:[1200, "dolomitisuperski.com", "2025/26"], "68b126bc":[600, "les3vallees.com", "2025/26"], "70b5c16a":[600, "portesdusoleil.com", "2025/26"],
  "91c44085":[425, "lesarcs.com", "2025/26"], dec537b6:[200, "lesarcs.com", "2025/26"], ab64447a:[445, "Evasion Mont-Blanc", "2025/26"], "53410fc6":[300, "skiarlberg.at", "2025/26"],
  "180faeea":[270, "austria.info", "2025/26"], "37ee9c6b":[275, "skiwelt.at", "2025/26"], fc76f378:[360, "myswitzerland.com", "2025/26"], a6e33a70:[300, "Tignes – Val d'Isère", "2025/26"],
  "1eeb56a8":[188, "austria.info", "2025/26"], fa9477e2:[410, "valais.ch", "2025/26"], efaa82d7:[265, "Grand Massif", "2025/26"], e587928e:[214, "tirol.at", "2025/26"],
  "7c2f2690":[239, "Ischgl / Samnaun", "2025/26"], "4ae9b0cb":[225, "Arosa Lenzerheide", "2025/26"], "94cb050e":[250, "Serre Chevalier", "2025/26"], "775634f8":[310, "Les Sybelles", "2025/26"],
  bbbfaa27:[150, "Zillertal Arena", "2025/26"], "0e7ba1fd":[142, "Mayrhofen", "2025/26"]};
// ================= deelgebieden =================
// Een aantal gebieden in de lijst is een deel van een groter, aaneengesloten skigebied (Courchevel in Les Trois Vallées,
// Lech/Zürs in Ski Arlberg). Wie zo'n deel opent, krijgt de hele pistekaart van het grote gebied, ingezoomd op het gekozen deel:
// anders ontbreken pistes die wel op de pistekaart van het gebied staan. Bepaald uit de brongegevens (welke pistes bij beide
// gebieden horen) en de gebouwde netwerken (wat echt aan elkaar vastzit). Sleutel en waarde: de eerste 8 tekens van het id.
const PARENT_AREA = {"05ec7627":"e7c4c03b", "075db540":"68b126bc", "097fee0c":"fc76f378", "13ba8696":"68b126bc", "23365b5c":"68b126bc", "29248afe":"53410fc6", "3ab7375c":"68b126bc", "3bfbf3fc":"e615b3d3", "4230b270":"3768b8c9", "4236aff4":"e7c4c03b", "44e5bfbf":"70b5c16a", "45c1ed53":"70b5c16a", "4bcf6fac":"00add16c", "4f8cc7c8":"f83cb97a", "52277e01":"f5fcc0e5", "5f7de23f":"1fd29b02", "66e67247":"53410fc6", "7382bc3c":"02196b1e", "7563abec":"02196b1e", "83250142":"f83cb97a", "8ab6f8a4":"70b5c16a", "a52b30a5":"1fd29b02", "ab812531":"4ae9b0cb", "b66cd0bd":"68b126bc", "b9dc9702":"1fd29b02", "c321766d":"f5fcc0e5", "c443cc10":"3768b8c9", "c5107fc2":"53410fc6", "c75c6ca0":"e615b3d3", "d8574809":"15f974c6", "dec537b6":"91c44085", "e13d9d82":"68b126bc", "f47f7e05":"91c44085", "fae4cdfb":"bd78d227"};
const parentRow = id => { const p = PARENT_AREA[String(id).slice(0, 8)]; return p ? S.index.find(r => r[0].startsWith(p)) || null : null; };
// het gebied dat werkelijk geopend wordt voor dit id
const areaKey = id => parentRow(id)?.[0] || id;
const officialKm = r => OFFICIAL_KM[String(r[0]).slice(0, 8)] || null;
// kort (lijst, bovenbalk): het getal van het gebied als we dat hebben, anders het gemeten getal met de naam erbij
const kmShort = r => { const o = officialKm(r); return o ? `${o[0]} km` : `${r[6]} km ${tr("gemeten")}`; };
// volledig (detail, download, vergelijken): beide getallen, elk benoemd
const kmFull = r => { const o = officialKm(r); return o ? `${o[0]} km ${tr("volgens het gebied")} · ${r[6]} km ${tr("gemeten")}` : `${r[6]} km ${tr("gemeten")}`; };
// een mislukte poging wordt niet onthouden: anders blijft na één netwerkstoring een heel blok gebieden onbereikbaar tot de app opnieuw start
const loadShard = n => shards[n] ??= fetch(`data/s${String(n).padStart(3,"0")}.json?${DATA_V}`).then(r => { if(!r.ok) throw new Error(r.status); return r.json(); }).catch(e => { delete shards[n]; throw e; });

function renderCountries(){
  const rc = {}; S.index.forEach(r => { const g = r[12] || "alpen"; rc[g] = (rc[g]||0)+1; });
  $("regions").innerHTML = [`<button type="button" class="chip" data-r="" aria-pressed="${!S.region}">Overal</button>`,
    ...REGIONS.filter(([k]) => rc[k]).map(([k, n]) => `<button type="button" class="chip" data-r="${k}" aria-pressed="${S.region===k}">${n} <span class="n">${rc[k]}</span></button>`)].join("");
  $("regions").querySelectorAll("button").forEach(b => b.onclick = () => { S.region = b.dataset.r; S.cc = ""; renderCountries(); renderAreas(); });
  const counts = {}; S.index.filter(r => !S.region || (r[12] || "alpen") === S.region).forEach(r => counts[r[2]] = (counts[r[2]]||0)+1);
  const ccs = Object.keys(counts).sort((a,b)=>counts[b]-counts[a]);
  $("countries").innerHTML = [`<button type="button" class="chip" data-cc="" aria-pressed="${!S.cc}">Alle landen</button>`,
    ...ccs.map(c => `<button type="button" class="chip" data-cc="${c}" aria-pressed="${S.cc===c}">${COUNTRY[c]||c} <span class="n">${counts[c]}</span></button>`)].join("");
  $("countries").querySelectorAll("button").forEach(b => b.onclick = () => { S.cc = b.dataset.cc; renderCountries(); renderAreas(); });
}
// favoriete gebieden: bovenaan de lijst, met een ster
let FAVS = []; try{ FAVS = JSON.parse(localStorage.getItem("pp-favs") || "[]"); }catch(e){}
const isFav = id => FAVS.includes(id);
function toggleFav(id){
  FAVS = isFav(id) ? FAVS.filter(x => x !== id) : [id, ...FAVS];
  try{ localStorage.setItem("pp-favs", JSON.stringify(FAVS)); }catch(e){}
  snowSync();
  const r = S.index.find(x => x[0] === id);
  toast(isFav(id) ? `${r?.[1] || "Gebied"} staat bij je favorieten.` : `${r?.[1] || "Gebied"} is geen favoriet meer.`);
}
// vlag van een land uit de tweeletterige code (de letters als "regional indicator"); onbekend: de code zelf
const flagOf = cc => /^[A-Z]{2}$/.test(cc || "") ? String.fromCodePoint(...[...cc].map(c => 0x1F1E6 + c.charCodeAt(0) - 65)) : esc(cc || "");
function areaRow(r, dist){
  return `<li><button type="button" class="area-main" data-id="${r[0]}" aria-current="${S.area?.id===areaKey(r[0])}">
      <span class="cc">${flagOf(r[2])}</span>
      <span><span class="nm">${esc(r[1])}</span><span class="rg">${dist != null ? `${(dist/1000).toFixed(0)} km van je · ` : ""}${parentRow(r[0]) ? `${tr("deel van")} ${esc(parentRow(r[0])[1])}` : `${r[13] ? esc(r[13]) + " · " : r[3] ? esc(r[3]) + " · " : ""}${r[7]} liften${r[10] ? ` · ${r[9]}–${r[10]} m` : ""}`}</span></span>
      <span class="km">${officialKm(r) ? officialKm(r)[0] : r[6]}<small>${officialKm(r) ? tr("km opgave") : tr("km gemeten")}</small></span></button>
    <button type="button" class="fav${isFav(r[0]) ? " on" : ""}" data-fav="${r[0]}" aria-pressed="${isFav(r[0])}" aria-label="${isFav(r[0]) ? "Uit favorieten halen" : "Als favoriet bewaren"}: ${esc(r[1])}"><svg class="ic"><use href="#i-star"/></svg></button></li>`;
}
function renderAreas(){
  const q = norm(S.q.trim());
  let rows = S.index.filter(r => (!S.cc || r[2]===S.cc) && (!S.region || (r[12] || "alpen") === S.region) && (!q || norm(r[1]+" "+r[3]+" "+(r[13] || "")).includes(q)));   // r[13]: de naam in eigen schrift (Azië)
  const dist = r => S.pos ? meters(S.pos.lat, S.pos.lon, r[5], r[4]) : null;
  rows.sort(S.nearSort && S.pos ? (a,b) => dist(a)-dist(b) : (a,b) => b[6]-a[6]);
  const favRows = !q && !S.nearSort ? FAVS.map(id => S.index.find(r => r[0] === id)).filter(Boolean) : [];
  if(favRows.length) rows = rows.filter(r => !isFav(r[0]));
  const shown = rows.slice(0, 80);
  $("areas").innerHTML = (favRows.length ? `<li class="area-sep">Favorieten</li>` + favRows.map(r => areaRow(r, S.nearSort ? dist(r) : null)).join("") + `<li class="area-sep">Alle skigebieden</li>` : "")
    + (shown.map(r => areaRow(r, S.nearSort ? dist(r) : null)).join("") || `<li class="empty" style="padding:16px 6px">Geen skigebied gevonden${S.q ? ` voor "${esc(S.q)}"` : ""}.</li>`);
  // universeel zoeken: ook pistes, liften en hutten in het skigebied dat open is, en recente zoekopdrachten
  const A = S.area; let local = "", localHits = [];
  if(A && q.length >= 2){
    const seen = new Set();
    for(const e of A.edges){
      if(e.t === "w" || !(e.name || e.ref)) continue;
      const lbl = e.t === "l" ? liftLabel(e) : pisteLabel(e), k = e.t + "|" + (e.key ?? lbl);
      if(seen.has(k) || !norm(lbl + " " + tr(lbl)).includes(q)) continue; seen.add(k);
      localHits.push({kind:e.t === "l" ? "lift" : "run", e, lbl}); if(localHits.length >= 8) break;
    }
    for(const h of A.huts || []) if(h.name && norm(h.name).includes(q) && localHits.length < 12) localHits.push({kind:"hut", h, lbl:h.name});
    if(localHits.length) local = `<li class="area-sep">${tr("In")} ${esc(A.row[1])}</li>` + localHits.map((x, i) => `<li><button type="button" class="area-main srch-hit" data-hit="${i}">
      <span class="node${x.kind === "run" && isDark(x.e.diff) ? " dark" : ""}" style="--c:${x.kind === "run" ? DIFF[x.e.diff]?.col : x.kind === "lift" ? "var(--p-lift)" : "#8A4B12"}">${x.kind === "run" ? (esc(x.e.ref) || I("ski")) : I(x.kind === "lift" ? "lift" : "hut")}</span>
      <span><span class="nm">${esc(uc(tr(x.lbl)))}</span><span class="rg">${x.kind === "run" ? tr("Piste") : x.kind === "lift" ? tr("Lift") : tr("Hut of restaurant")}</span></span><span></span></button></li>`).join("");
  }
  let recent = []; try{ recent = JSON.parse(localStorage.getItem("pp-recent-q") || "[]"); }catch(e){}
  const rec = !q && recent.length ? `<li class="area-sep">${tr("Recent gezocht")}</li><li class="recent-row">${recent.map(r => `<button type="button" class="chip" data-rq="${esc(r)}">${I("clock")}${esc(r)}</button>`).join("")}</li>` : "";
  if(local && !shown.length) $("areas").querySelector(".empty")?.remove();
  const acts = actionHits(q);
  const actHtml = acts.length ? `<li class="area-sep">${tr("Acties")}</li>` + acts.map((a, i) => `<li><button type="button" class="area-main srch-hit act-hit" data-act="${i}"><span class="node act-ic">${I(a.ic)}</span><span><span class="nm">${esc(tr(a.t))}</span><span class="rg">${esc(tr(a.where))}</span></span><span></span></button></li>`).join("") : "";
  if(actHtml){ $("areas").querySelector(".empty")?.remove(); }
  if(local || rec || actHtml) $("areas").insertAdjacentHTML("afterbegin", rec + actHtml + local);
  $("areas").querySelectorAll("[data-act]").forEach(b => b.onclick = e => { e.stopPropagation(); remember(S.q); closePicker(); acts[+b.dataset.act].fn(); });
  $("areas").querySelectorAll("[data-rq]").forEach(b => b.onclick = () => { $("q").value = S.q = b.dataset.rq; renderAreas(); });
  $("areas").querySelectorAll(".srch-hit").forEach(b => b.onclick = e => { e.stopPropagation(); const x = localHits[+b.dataset.hit]; remember(S.q); closePicker();
    if(x.kind === "hut"){ map.setView([x.h.lat, x.h.lon], 16); hutPopup(x.h); } else goPiste(x.e.i); });
  const total = rows.length + favRows.length;
  $("count").textContent = (local || acts.length) && !total ? "" : rows.length > shown.length ? `${shown.length + favRows.length} van ${total} getoond. Typ om te zoeken.` : `${total} skigebieden`;
  $("areas").querySelectorAll(".area-main:not(.srch-hit)").forEach(b => b.onclick = () => { remember(S.q); closePicker(); openArea(b.dataset.id); });
  $("areas").querySelectorAll(".fav").forEach(b => b.onclick = () => { toggleFav(b.dataset.fav); renderAreas(); });
  markOfflineAreas();
}
// advertenties alleen in schermen als de kiezer, het dagboek en het menu; nooit tijdens het navigeren
const fillAds = id => { if(!S.follow) window.ppAds?.fill($(id)); };
function remember(q){ q = (q || "").trim(); if(q.length < 2) return; try{ const r = JSON.parse(localStorage.getItem("pp-recent-q") || "[]").filter(x => x.toLowerCase() !== q.toLowerCase()); r.unshift(q); localStorage.setItem("pp-recent-q", JSON.stringify(r.slice(0, 6))); }catch(e){} }
function openPicker(){ $("picker").hidden = false; renderAreas(); setTimeout(() => $("q").focus(), 50); fillAds("picker"); }
function closePicker(){ $("picker").hidden = true; }

async function openArea(id, opts={}){
  // een deelgebied: het grote gebied openen, en straks inzoomen op het gekozen deel
  const part = S.index.find(r => r[0] === id), whole = part && parentRow(id);
  const focus = whole ? {name:part[1], lat:part[5], lon:part[4]} : null;
  if(whole) id = whole[0];
  const row = S.index.find(r => r[0]===id); if(!row) return;
  const tok = S.openTok = (S.openTok || 0) + 1; $("dlGate")?._close?.(false);   // een ander gebied gekozen: het oude downloadscherm weg
  $("areaName").textContent = row[1]; $("areaStats").textContent = "Kaart laden…";
  let raw;
  try{ raw = (await loadShard(row[8]))[id]; if(tok !== S.openTok) return; }
  catch(e){ hideSplash(); $("areaStats").textContent = "Laden mislukt. Controleer je verbinding."; toast("Kaartdata kon niet laden."); return; }
  const nodes = raw.n.map(n => ({lat:n[1]/1e5, lon:n[0]/1e5, ele:n[2]}));
  const geo = g => { const pts = []; let lo=0, la=0; for(let i=0;i<g.length;i+=2){ lo+=g[i]; la+=g[i+1]; pts.push([la/1e5, lo/1e5]); } return pts; };
  const edges = [];
  for(const e of raw.e){
    let nm = raw.t[e[3]]||"", ref = e[4] === nm ? "" : e[4];
    if(!ref && /^\d{1,3}[a-z]?$/i.test(nm)){ ref = nm; nm = ""; }   // naam die eigenlijk een pistenummer is
    if(ref.length > 5){ if(!nm) nm = ref; ref = ""; }   // lang "nummer" (bv. een lijst rondes): als naam tonen, past niet in het rondje
    // land per piste/lift (leeg = hetzelfde land als het skigebied)
    if(e[0]==="r") edges.push({t:"r", a:e[1], b:e[2], name:nm, ref, diff:e[5], len:e[6], drop:e[7], pts:geo(e[8]), cc:e[9] || row[2], f:e[10] || ""});
    else edges.push({t:"l", a:e[1], b:e[2], name:nm, ref, kind:e[5], len:e[6], dur:e[7], pts:geo(e[8]), down:!!e[9], cc:e[10] || row[2]});
  }
  const huts = (raw.h || []).map(h => ({lat:h[1]/1e5, lon:h[0]/1e5, kind:h[2], name:raw.t[h[3]] || "", node:h[4]})).filter(h => nodes[h.node]);
  for(const w of raw.w) edges.push({t:"w", a:w[0], b:w[1], len:w[2], pts:[[nodes[w[0]].lat,nodes[w[0]].lon],[nodes[w[1]].lat,nodes[w[1]].lon]]});
  edges.forEach((e,i) => e.i = i);
  // groepen: een hele lift of een hele piste (alle stukken met dezelfde naam, nummer en kleur) gaat samen open of dicht
  const groups = new Map();
  edges.forEach(e => {
    if(e.t==="w") return;
    const k = e.t==="l" ? (e.name || e.ref ? `l|${e.name}|${e.ref}|${e.kind}` : `e|${e.i}`) : (e.name || e.ref ? `r|${e.name}|${e.ref}|${e.diff}` : `e|${e.i}`);
    e.key = k;
    let g = groups.get(k); if(!g){ g = {key:k, t:e.t, e, edges:[], len:0, top:null}; groups.set(k, g); }
    g.edges.push(e.i); g.len += e.len;
    const hi = Math.max(nodes[e.a].ele ?? -1, nodes[e.b].ele ?? -1); if(hi > (g.top ?? -1)) g.top = hi;
  });
  const outRuns = nodes.map(() => []), inRuns = nodes.map(() => []);
  edges.forEach(e => { if(e.t==="r"){ outRuns[e.a].push(e.i); inRuns[e.b].push(e.i); } });

  const place = new Array(nodes.length).fill(null), names = new Map();
  const liftName = e => e.name || (e.ref ? `${LIFT[e.kind]||"lift"} ${e.ref}` : LIFT[e.kind]||"lift");
  const add = (n, s, p) => { if(!place[n] || p < place[n].p) place[n] = {s, p}; if(!names.has(s)) names.set(s, n); };
  edges.filter(e=>e.t==="l").forEach(e => { add(e.a, `Dalstation ${liftName(e)}`, 0); add(e.b, `Bergstation ${liftName(e)}`, 0); });
  edges.filter(e=>e.t==="r" && (e.name||e.ref)).forEach(e => { const nm = pisteLabel(e); if(!names.has(`Begin ${nm}`)) add(e.a, `Begin ${nm}`, 1); add(e.b, `Einde ${nm}`, 2); });

  // kaartuitsnede zonder losse uitschieters (een verdwaalde lift buiten het gebied)
  const q = (arr, f) => { const s = [...arr].sort((a,b) => a-b); return s[Math.min(s.length-1, Math.max(0, Math.round(f*(s.length-1))))]; };
  const lats = nodes.map(n => n.lat), lons = nodes.map(n => n.lon);
  const bounds = L.latLngBounds([q(lats,.02), q(lons,.02)], [q(lats,.98), q(lons,.98)]);
  if(!isDownloaded(id)){   // eerst downloaden, dan pas de kaart
    if(S.area) $("areaName").textContent = S.area.row[1], $("areaStats").textContent = S.area.statsTxt || "";
    if(!await downloadGate(row, bounds) || tok !== S.openTok) return;
  }
  S.area = {id, row, nodes, edges, place, names, outRuns, inRuns, bounds};
  // "Skiën: piste X" als bestemming
  const skiNames = new Map(), seen = new Set();
  edges.forEach(e => { if(e.t!=="r" || !(e.name||e.ref)) return; const k = e.name+"|"+e.ref+"|"+e.diff; if(seen.has(k)) return; seen.add(k);
    skiNames.set(`Skiën: ${pisteLabel(e)} (${DIFF[e.diff].nl})`, e.i); });
  S.area.skiNames = skiNames;
  setTimeout(() => { siriPush(); if(dayRematch()) diaryLive(); }, 1500);   // namen voor Siri en pistes bij je skidag; niet tijdens het openen zelf
  const litNodes = new Set(); edges.forEach(e => { if(e.t==="r" && e.f.includes("l")){ litNodes.add(e.a); litNodes.add(e.b); } });
  const nightLifts = new Set(edges.filter(e => e.t==="l" && (litNodes.has(e.a) || litNodes.has(e.b))).map(e => e.i));
  Object.assign(S.area, {groups, groupKeys:[...groups.keys()].sort(), huts, litNodes, nightLifts, litKm:edges.filter(e => e.t==="r" && e.f.includes("l")).reduce((t, e) => t + e.len, 0)/1000});
  huts.forEach(hh => { if(hh.name){ const lab = `${HUT_KIND[hh.kind]?.[0] || "Restaurant"}: ${hh.name}`; if(!names.has(lab)) names.set(lab, hh.node); } });
  S.risk = null; S.wps = [];
  if(S.night && !litNodes.size) setTimeout(() => toast("In dit gebied zijn geen verlichte pistes bekend.", 3500), 800);
  if(S.draw){ S.draw = false; document.body.classList.remove("drawing"); $("drawBtn").classList.remove("drawing"); $("drawBar").hidden = true; }
  loadStatus(); applyPendingShare();
  S.target = null; S.via = null;
  $("places").innerHTML = [...skiNames.keys(), ...names.keys()].sort((a,b)=>a.localeCompare(b,"nl")).map(s => `<option value="${esc(tr(s))}"></option>`).join("");
  S.area.statsTxt = `${COUNTRY[row[2]]||row[2]} · ${kmShort(row)} · ${row[7]} liften`;
  $("brandRegion").textContent = regionName(row[12]);
  $("areaStats").textContent = S.area.statsTxt;
  $("ticketCard").href = ticketUrl(); $("ticketCard").hidden = false;
  drawPistes(); buildNumbers(); drawHuts(); loadHuts(); peakLayer.clearLayers(); loadPeaks();
  if(!opts.keepView) fitArea(!!$("splash") && !$("splash").classList.contains("out"));
  // een deelgebied gekozen: de hele pistekaart is geladen, het beeld staat op het gekozen deel
  if(focus && !opts.keepView){ setTimeout(() => { map.setView([focus.lat, focus.lon], 13, {animate:false}); userMoved = true; }, 60);
    toast(`${focus.name} ${tr("hoort bij")} ${row[1]}: ${tr("je ziet de hele pistekaart.")}`, 4000); }
  if(S.fromMe && S.pos) { S.from = nearestNode(S.pos.lat, S.pos.lon).n; S.to = null; S.pick = "to"; }
  else { S.from = S.to = null; S.lunch = null; S.tour = null; S.pick = "from"; }   // nieuw gebied: een kale kaart, geen voorgestelde route
  try{ history.replaceState(null, "", "#" + id); }catch(e){}
  save(); update();
  if(!opts.keepView && S.path?.length){   // op de route inzoomen; die is interessanter dan het hele gebied
    map.fitBounds(L.latLngBounds(S.path.flatMap(s => s.e.pts)), {...sheetPad(), maxZoom:16, animate:false});
  }
  drawNumbers();
  setTimeout(hideSplash, 250);
  loadWeather(); widgetArea();
  if(!opts.keepView && (S.opened = (S.opened || 0) + 1) > 1) window.ppAds?.native?.pause?.();   // ander gebied gekozen: een natuurlijke pauze
}
// ---- widgets op het beginscherm (iOS-app) ----
// de app geeft het skigebied en de skidag door; het weer haalt de widget zelf op, zodat hij ook bijblijft als de app dicht is
function widgetSet(key, val){
  const cap = window.Capacitor;
  if(window.PP_STORE !== "ios" || !cap?.nativePromise) return;
  cap.nativePromise("Widget", "set", {key, value:JSON.stringify(val)}).catch(() => {});
}
function widgetArea(){
  const r = S.area?.row; if(!r) return;
  widgetSet("area", {id:r[0], name:r[1], lat:r[5], lon:r[4], hi:r[10] ?? 2400, lo:r[9] ?? 1200, open:S.liftOpen, close:S.liftClose, lang:LANG});
}
let widgetDayT = 0;
function widgetDay(day, sum, force){
  if(!day || !sum || sum.n < 2 || sum.km < .05 || (!force && Date.now() - widgetDayT < 60e3)) return;
  widgetDayT = Date.now();
  widgetSet("day", {date:day.date, area:day.areaName || "", km:+sum.km.toFixed(1), hm:Math.round(sum.hm), runs:sum.runs, lifts:sum.lifts, vmax:Math.round(sum.vmax), secs:Math.round(sum.secs), lang:LANG});
}

// pistenummers op de kaart (alleen ingezoomd en binnen beeld, anders wordt het te druk)
let numLabels = [];
const numLayer = L.layerGroup().addTo(map);
function buildNumbers(){
  const A = S.area, best = new Map();
  for(const e of A.edges){
    if(e.t!=="r" || !e.ref || e.ref.length > 4) continue;
    const k = e.ref+"|"+e.diff, cur = best.get(k);
    if(!cur || e.len > cur.len) best.set(k, e);
  }
  numLabels = [...best.values()].map(e => ({e, at:e.pts[Math.floor(e.pts.length/2)]}));
}
let numFor = null;
function drawNumbers(){
  if(numFor !== numLabels){ numLayer.clearLayers(); numFor = numLabels; }
  const on = S.area && S.nums && S.pistes && map.getZoom() >= 14;
  // ver ingezoomd staat de naam van de piste naast het nummer (dan is er ruimte voor)
  const zin = map.getZoom() >= 15, gapX = zin ? 130 : 34; map.getContainer().classList.toggle("zin", zin);
  const b = map.getBounds().pad(.1); let n = 0; const shown = [];
  for(const lab of numLabels){
    // geen bordjes over elkaar heen: binnen 34 px van een ander bordje laten we hem weg
    let want = on && b.contains(lab.at) && n < 160;
    if(want){ const pt = map.latLngToContainerPoint(lab.at); want = !shown.some(q => Math.abs(q.x - pt.x) < gapX && Math.abs(q.y - pt.y) < 22); if(want){ shown.push(pt); n++; } }
    if(!want){ if(lab.m && numLayer.hasLayer(lab.m)) numLayer.removeLayer(lab.m); continue; }
    lab.m ||= L.marker(lab.at, {interactive:false, keyboard:false, icon:L.divIcon({className:"", iconSize:null,
      html:`<span class="pnum ${lab.e.diff}" style="background:${DIFF[lab.e.diff].col}">${esc(lab.e.ref)}${lab.e.name ? `<i class="pname">${esc(lab.e.name)}</i>` : ""}</span>`})});
    if(!numLayer.hasLayer(lab.m)) lab.m.addTo(numLayer);
  }
}
const pisteLabel = e => e.name ? (e.ref ? `piste ${e.ref} ${e.name}` : e.name) : e.ref ? `piste ${e.ref}` : (e.diff==="f" ? "de skiroute" : `de ${DIFF[e.diff].adj} piste`);
const liftLabel = e => `de ${LIFT[e.kind]||"lift"} ${e.name || e.ref || ""}`.trim();

// een hele piste (alle stukken met dezelfde naam, nummer en kleur die op elkaar aansluiten)
function chainFrom(ei){
  const A = S.area, e0 = A.edges[ei];
  if(e0.t==="l") return {kind:"l", edges:[ei], start:e0.a, end:e0.b, e:e0, label:liftLabel(e0), len:e0.len};
  const named = !!(e0.name || e0.ref);
  const same = e => e.t==="r" && e.diff===e0.diff && e.name===e0.name && e.ref===e0.ref;
  const set = new Set([ei]); let start = e0.a, end = e0.b;
  for(;;){ const c = A.outRuns[end].filter(i => !set.has(i) && same(A.edges[i])); if(!c.length || (!named && A.outRuns[end].length > 1)) break; set.add(c[0]); end = A.edges[c[0]].b; }
  for(;;){ const c = A.inRuns[start].filter(i => !set.has(i) && same(A.edges[i])); if(!c.length || (!named && A.inRuns[start].length > 1)) break; set.add(c[0]); start = A.edges[c[0]].a; }
  const edges = [...set];
  return {kind:"r", edges, start, end, e:e0, label:pisteLabel(e0), len:edges.reduce((s,i) => s + A.edges[i].len, 0)};
}

// schaduw onder de pistes en de honderden stationsstippen pas vanaf zoom 12: uitgezoomd zie je ze toch niet, en het tekenen kost tijd
map.on("zoomend", () => { syncDetail(); scalePistes(); });
map.on("popupopen", () => document.body.classList.add("pop-open")); map.on("popupclose", () => document.body.classList.remove("pop-open"));
// tijdens schuiven en zoomen geen wazig glas boven de kaart (dat moet elk beeld opnieuw); daarna weer wel
let movingT = 0;
map.on("movestart zoomstart", () => { clearTimeout(movingT); document.body.classList.add("map-moving"); });
map.on("moveend zoomend", () => { clearTimeout(movingT); movingT = setTimeout(() => document.body.classList.remove("map-moving"), 180); });
// ver ingezoomd worden pistes en liften dikker getekend, zodat ze niet als draadjes in een groot vlak liggen
const pisteScale = () => { const z = map.getZoom(); return z >= 16 ? 1.7 : z >= 15 ? 1.4 : z >= 14 ? 1.15 : 1; };
let pisteZk = 1;
function scalePistes(){
  const k = pisteScale(); if(k === pisteZk) return; pisteZk = k;
  for(const g of [pisteLayer, pisteDetail]) g.eachLayer(l => { if(l.options?.bw) l.setStyle({weight:l.options.bw * k}); });
}
function drawPistes(){
  pisteZk = pisteScale();
  pisteLayer.clearLayers();
  const A = S.area, groups = {};
  for(const e of A.edges){
    if(e.t==="w") continue;
    const dark = S.night && (e.t==="r" ? !e.f.includes("l") : !A.nightLifts.has(e.i));
    const k = S.closed.has(e.i) ? "closed" : dark ? "dim" : e.t==="r" ? "r_"+e.diff : (DRAG.has(e.kind) ? "drag" : "lift");
    (groups[k] ||= []).push(e.pts);
  }
  const runs = Object.keys(groups).filter(k => k.startsWith("r_")).flatMap(k => groups[k]);
  const zk = pisteScale();
  const opt = (o) => ({renderer:canvas, interactive:false, lineCap:"round", lineJoin:"round", smoothFactor:1.5, ...o, bw:o.weight, weight:o.weight * zk});   // iets minder punten per lijn: sneller tekenen, geen zichtbaar verschil
  if(groups.dim) L.polyline(groups.dim, opt({color:"#8C99A6", weight:2, opacity:.45, dashArray:"3 5"})).addTo(pisteLayer);
  if(S.night && runs.length) L.polyline(runs, opt({color:"#FFE680", weight:13, opacity:.45})).addTo(pisteLayer);   // lichtgloed
  // zachte schaduw onder de pistes geeft diepte; daarop een witte rand en de pistekleur
  pisteDetail.clearLayers();
  if(runs.length) L.polyline(runs, opt({color:"#0B1A2A", weight:10, opacity:.16})).addTo(pisteDetail);
  if(runs.length) L.polyline(runs, opt({color:"#ffffff", weight:7.5, opacity:.72})).addTo(pisteLayer);
  for(const k of ["r_u","r_f","r_g","r_b","r_B","r_r","r_s","r_x"]){
    if(!groups[k]) continue; const d = k.slice(2);
    L.polyline(groups[k], opt({color:DIFF[d].col, weight:d==="u"?3:d==="x"?5:4, opacity:.97, dashArray:d==="f"?"7 5":null})).addTo(pisteLayer);
  }
  const lifts = [...(groups.lift||[]), ...(groups.drag||[])];
  if(lifts.length) L.polyline(lifts, opt({color:"#ffffff", weight:5, opacity:.85})).addTo(pisteLayer);
  if(groups.lift) L.polyline(groups.lift, opt({color:"#14202B", weight:2.4})).addTo(pisteLayer);
  if(groups.drag) L.polyline(groups.drag, opt({color:"#14202B", weight:1.6, dashArray:"5 4"})).addTo(pisteLayer);
  if(groups.closed) L.polyline(groups.closed, opt({color:"#9AA7B2", weight:3, dashArray:"2 6"})).addTo(pisteLayer);
  // liften die bij deze wind mogelijk dicht zijn
  const risky = [...(S.risk?.lifts || [])].filter(i => !S.closed.has(i)).map(i => A.edges[i].pts);
  if(risky.length) L.polyline(risky, opt({color:"#E28A12", weight:3, dashArray:"8 6"})).addTo(pisteLayer);
  persistStatus();
  const st = new Set(); A.edges.forEach(e => { if(e.t==="l"){ st.add(e.a); st.add(e.b); } });
  st.forEach(n => L.circleMarker([A.nodes[n].lat, A.nodes[n].lon], {renderer:canvas, interactive:false, radius:3, color:"#fff", weight:1.5, fillColor:"#14202B", fillOpacity:1}).addTo(pisteDetail));
  syncDetail();
  drawSun(); drawHeat(); syncLayerChips();
  M3.sync("pistes");
}
// paneel opzij: alleen op een groot scherm. Een liggende telefoon heeft een eigen indeling (zie "liggend" in app.css):
// de kaart over het hele scherm, de tabs als kolom links, de kaartknoppen rechts en onderaan één regel die uitschuift tot een lade.
const LAND_MQ = matchMedia("(orientation:landscape) and (max-height:500px)");
const SIDE_MQ = matchMedia("(min-width:900px) and (min-height:501px)");
const isSide = () => SIDE_MQ.matches;
const isLand = () => LAND_MQ.matches;
const landSync = () => document.body.classList.toggle("land", isLand());
landSync();
// liggend: links de tabkolom (en de lade als die open staat), rechts de kaartknoppen, onder de regel
const landPad = () => { const sh = $("sheet"), open = sh.classList.contains("open"), rail = document.body.classList.contains("following") ? 12 : 70;
  return {paddingTopLeft:[rail + (open ? sh.offsetWidth + 12 : 0), 58], paddingBottomRight:[66, open ? 16 : 70]}; };
const sheetPad = () => isLand() ? landPad()
  : isSide() ? {paddingTopLeft:[Math.round($("sheet").getBoundingClientRect().right || 416) + 24, 80], paddingBottomRight:[84, 30]}   // de kolom links (paneel en tabbalk) en de knoppen rechts
                                                 : {paddingTopLeft:[20, padTop()], paddingBottomRight:[70, padBottom()]};
// wat het paneel en de tabbalk onderaan echt bedekken (het paneel loopt door achter de tabbalk), en de chips bovenaan
function padBottom(){
  const sh = $("sheet"), tab = parseFloat(getComputedStyle(document.body).getPropertyValue("--tab-h")) || 0;
  let cover = sheetPeek() + tab;
  if(sh && !sh.classList.contains("open") && !sh.hidden){ const top = sh.getBoundingClientRect().top; if(top > 0 && top < innerHeight) cover = Math.max(cover, innerHeight - top); }
  const sb = $("sunBar"), sr = sb && !sb.hidden ? sb.getBoundingClientRect() : null; if(sr && sr.height && sr.top > 0) cover = Math.max(cover, innerHeight - sr.top);
  return Math.min(innerHeight * .6, cover) + 16;
}
function padTop(){ const c = $("layerChips"), r = c && !c.hidden ? c.getBoundingClientRect() : null; return Math.max(80, r && r.height ? r.bottom + 10 : 0); }
function fitArea(instant){ if(!S.area) return; refitSoon(); if(instant || calm()) map.fitBounds(S.area.bounds, {...sheetPad(), maxZoom:16, animate:false}); else map.flyToBounds(S.area.bounds, {...sheetPad(), maxZoom:16, duration:1.1, easeLinearity:.2}); }
// het paneel krijgt zijn echte hoogte pas na het tekenen: daarna één keer opnieuw passend maken, tenzij je de kaart zelf al bewoog
let refitT = 0, userMoved = false;
["pointerdown", "wheel"].forEach(ev => map.getContainer().addEventListener(ev, () => { if(refitT) userMoved = true; }, {passive:true}));
function refitSoon(){
  clearTimeout(refitT); userMoved = false;
  refitT = setTimeout(() => { refitT = 0; if(!S.area || userMoved || S.follow || POV.mode === "gl") return;
    const want = S.path?.length ? L.latLngBounds(S.path.flatMap(s => s.e.pts)) : S.area.bounds;
    map.fitBounds(want, {...sheetPad(), maxZoom:S.path?.length ? 16 : 16, animate:!calm()}); }, 700);
}
function fitRoute(){
  if(!S.path || !S.path.length) return fitArea();
  map.fitBounds(L.latLngBounds(S.path.flatMap(s => s.e.pts)), {...sheetPad(), maxZoom:17});
}
// opvouwbare iPhone open of dicht, telefoon gedraaid: na een flinke verandering in breedte de kaart opnieuw passend maken
// (alleen de breedte, zodat het toetsenbord niets laat verspringen; tijdens navigeren volgt de kaart je positie al)
let fitW = innerWidth, fitT = null;
addEventListener("resize", () => {
  clearTimeout(fitT);
  fitT = setTimeout(() => {
    if(POV.on){ povApply(true); return; }
    const changed = Math.abs(innerWidth - fitW) > 80; fitW = innerWidth;
    if(!changed || !S.area || S.follow) return;
    map.invalidateSize(); fitRoute();
  }, 250);
});

// ================= routeplanning =================
// bias: randen die de route zeker moet nemen (de gekozen piste); die krijgen voorrang en mogen ook boven je niveau
// RELAX: lukt het niet binnen je instellingen, dan stap voor stap ruimer zoeken
//   1 = ook met de lift omlaag en langere stukjes lopen, 2 = ook pistes één niveau hoger, 3 = alles (ook skiroutes)
let RELAX = 0;
const overLevel = e => { const lv = DIFF[e.diff].lvl; return lv===4 ? !S.free : lv > S.level; };
// toeristische route naar het dal: geldt zolang de bestemming dezelfde blijft
const tourOn = () => !!(S.tour && S.tour.to === S.to);
// hoe vlak een stuk piste is voor een snowboarder: 2 = vlak of omhoog (steppen), 1 = net genoeg verval, 0 = prima
// korte stukjes (< 60 m) glijd je zo over
function boardFlat(e){
  if(e.len < 60) return 0;
  const g = (e.drop || 0) / e.len;
  return g < .04 ? 2 : g < .07 ? 1 : 0;
}
// de bogen van één piste, lift of loopstuk: [[knooppunt, boog], …]; k = .05 voor een piste die je zelf koos (die moet erin)
function edgeArcs(e, k, c){
  if(S.closed.has(e.i)) return null;
  const A = c.A, R = c.R, sun = c.sun, tour = c.tour;
  if(e.t==="r"){
    const lv = DIFF[e.diff].lvl, over = k===1 && overLevel(e);
    if(over && !(R >= 3 || (R >= 2 && lv !== 4 && lv <= S.level + 1))) return null;
    if(S.night && k===1 && !e.f.includes("l")) return null;          // avondskiën: alleen verlichte pistes
    // snowboard: vlakke en licht oplopende stukken kosten veel tijd en moeite (steppen of lopen)
    const fl = S.board ? boardFlat(e) : 0;
    const m = e.len / (DIFF[e.diff].spd * S.pace) * (fl === 2 ? 3 : fl === 1 ? 1.6 : 1);
    const avoid = (S.noMogul && e.f.includes("m") ? 3 : 1) * (over ? (lv===4 ? 6 : 3) : 1)   // buckelpiste vermijden, boven je niveau alleen als het moet
                * (fl === 2 ? 3 : fl === 1 ? 1.4 : 1)
                * (sun && sun.alt > 2 && sun.v[e.i] < SUN_MIN ? 2.5 : 1);                    // zon opzoeken: schaduwpistes liever niet
    // toeristisch: de rustigste pistes, en een lange afdaling is juist mooi (pistes tellen lichter dan liften en lopen)
    return [[e.a, {to:e.b, e, rev:false, min:m, cost:k * avoid * (S.mode==="easy" || tour ? m*DIFF[e.diff].pen : m) * (tour ? .7 : 1)}]];
  }
  if(e.t==="l"){
    if(S.night && k===1 && !A.nightLifts.has(e.i)) return null;   // 's avonds alleen liften bij verlichte pistes
    const m = e.dur/60 + LIFT_WAIT;
    const avoid = (S.noDrag || tour) && DRAG.has(e.kind) ? 4 : S.board && DRAG.has(e.kind) && e.kind !== "magic_carpet" ? 3 : 1;   // sleeplift vermijden: alleen als het niet anders kan
    const arcs = [[e.a, {to:e.b, e, rev:false, min:m, cost:k*m*avoid + (avoid > 1 ? 5 : 0)}]];
    // met de lift naar beneden kan, maar skiën heeft de voorkeur
    if(e.down && (S.down || R >= 1)) arcs.push([e.b, {to:e.a, e, rev:true, min:m, cost:(m*1.5 + 10) * (tour ? 4 : 1)}]);
    return arcs;
  }
  if(e.extra && R < 1) return null;
  const m = e.len / WALK_SPD + .5 + (e.climb || 0) / 10, cst = m * (e.extra ? 3 : 1.5) * (S.board ? 2 : 1);   // met een plank lopen is zwaarder
  return [[e.a, {to:e.b, e, rev:false, min:m, cost:cst}], [e.b, {to:e.a, e, rev:true, min:m, cost:cst}]];
}
// De graaf wordt per gebied en per instelling één keer gebouwd en daarna hergebruikt: een dagroute vraagt hem honderden keren.
// Met "bias" (zelf gekozen pistes) worden alleen de knooppunten van die pistes opnieuw gemaakt, in dezelfde volgorde als voorheen.
function graph(bias){
  const A = S.area, R = RELAX, sun = S.sunny && !S.night ? sunShade() : null, tour = tourOn(), c = {A, R, sun, tour};
  // gesloten pistes als drie getallen (aantal, som, kwadraatsom): goedkoop en verandert bij elke wijziging
  let cn = 0, cs = 0, cq = 0; for(const i of S.closed){ cn++; cs += i; cq += i * i; }
  const sig = [S.level, S.free, S.night, S.board, S.noMogul, S.noDrag, S.down, S.mode, S.pace, tour, sun ? sun.key : 0, A.edges.length, A.nodes.length, cn, cs, cq].join("|");
  if(!A.gc || A.gc.sig !== sig) A.gc = {sig, r:[]};
  const G = A.gc.r[R] || (A.gc.r[R] = {out:null, sp:new Map()});
  let base = G.out;
  if(!base){
    base = G.out = A.nodes.map(() => []);
    for(const e of A.edges){ const arcs = edgeArcs(e, 1, c); if(arcs) for(const [n, arc] of arcs) base[n].push(arc); }
  }
  graph.memo = G.sp;   // kortste routes die bij deze graaf al zijn uitgerekend (zie shortest)
  if(!bias || !bias.size) return base;
  const out = base.slice(), touched = new Set();
  for(const i of bias){ const e = A.edges[i]; if(e){ touched.add(e.a); touched.add(e.b); } }
  for(const n of touched) out[n] = base[n].filter(arc => !bias.has(arc.e.i));
  for(const i of bias){ const e = A.edges[i], arcs = e && edgeArcs(e, .05, c); if(arcs) for(const [n, arc] of arcs) out[n].push(arc); }
  for(const n of touched) out[n].sort((x, y) => x.e.i - y.e.i);
  return out;
}
// extra loopstukjes tot 250 m tussen punten die in de kaart net niet op elkaar aansluiten
function addLongWalks(){
  const A = S.area; if(A.longWalks) return; A.longWalks = true;
  const N = A.nodes, MAX = 250, cell = .0025, near = new Set(), grid = new Map();
  for(const e of A.edges){ near.add(e.a + "," + e.b); near.add(e.b + "," + e.a); }
  N.forEach((p, i) => { const k = Math.floor(p.lat/cell) + "," + Math.floor(p.lon/cell); (grid.get(k) || grid.set(k, []).get(k)).push(i); });
  const add = [];
  N.forEach((p, i) => {
    const gy = Math.floor(p.lat/cell), gx = Math.floor(p.lon/cell), c = [];
    for(let dy = -1; dy <= 1; dy++) for(let dx = -2; dx <= 2; dx++) for(const j of grid.get((gy+dy) + "," + (gx+dx)) || []){
      if(j <= i || near.has(i + "," + j)) continue;
      const d = meters(p.lat, p.lon, N[j].lat, N[j].lon), up = Math.abs((N[j].ele ?? 0) - (p.ele ?? 0));
      if(d <= MAX && up <= 60) c.push([j, d + up*8, d, up]);     // klimmen telt zwaar mee
    }
    c.sort((x, y) => x[1] - y[1]).slice(0, 3).forEach(([j, , d, up]) => add.push([i, j, d, up]));
  });
  for(const [a, b, len, up] of add) A.edges.push({t:"w", extra:true, a, b, len:Math.round(len), climb:up, i:A.edges.length, pts:[[N[a].lat, N[a].lon], [N[b].lat, N[b].lon]]});
}
// alles wat je vanaf punt a kunt bereiken (afstand per knooppunt)
const reachFrom = a => dijkstra(a, null, graph()).dist;
// lukt het helemaal niet: het bereikbare punt dat het dichtst bij b ligt (zo ruim mogelijk gezocht)
function nearestReachable(a, b){
  if(a==null || b==null) return null;
  addLongWalks(); RELAX = 3;
  let dist; try{ dist = reachFrom(a); } finally{ RELAX = 0; }
  const N = S.area.nodes; let best = null;
  dist.forEach((d, n) => { if(d < Infinity && n !== a){ const m = meters(N[n].lat, N[n].lon, N[b].lat, N[b].lon); if(!best || m < best.d) best = {n, d:m}; } });
  return best;
}
function dijkstra(a, b, out = graph()){
  const n = out.length, dist = new Float64Array(n).fill(Infinity), prev = new Array(n), from = new Int32Array(n), heap = [[0,a]]; dist[a] = 0;
  const push = it => { heap.push(it); let i = heap.length-1; while(i>0){ const p=(i-1)>>1; if(heap[p][0]<=heap[i][0]) break; [heap[p],heap[i]]=[heap[i],heap[p]]; i=p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if(heap.length){ heap[0]=last; let i=0; for(;;){ const l=2*i+1, r=l+1; let m=i; if(l<heap.length&&heap[l][0]<heap[m][0]) m=l; if(r<heap.length&&heap[r][0]<heap[m][0]) m=r; if(m===i) break; [heap[m],heap[i]]=[heap[i],heap[m]]; i=m; } } return top; };
  while(heap.length){
    const [d,u] = pop();
    if(d > dist[u]) continue;
    if(u===b) break;
    for(const s of out[u]){ const nd = d + s.cost; if(nd < dist[s.to]){ dist[s.to] = nd; prev[s.to] = s; from[s.to] = u; push([nd, s.to]); } }
  }
  return {dist, prev, from};
}
function shortest(a, b, bias){
  if(a==null || b==null) return null;
  if(a===b) return [];
  // dezelfde vraag bij dezelfde graaf (een dagroute en de lunchzoeker stellen hem tientallen keren): uit het geheugen
  const out = graph(bias), memo = graph.memo;
  let bk = ""; if(bias && bias.size){ let s = 0, q = 0; for(const i of bias){ s += i; q += i * i; } bk = bias.size + "." + s + "." + q; }
  const key = a + ">" + b + ">" + bk, hit = memo.get(key);
  if(hit !== undefined) return hit && hit.map(s => ({...s}));
  const {dist, prev, from} = dijkstra(a, b, out);
  let path = null;
  if(dist[b] !== Infinity){ path = []; let v = b; while(v!==a){ path.push({...prev[v], from:from[v]}); v = from[v]; } path.reverse(); }
  if(memo.size > 4000) memo.clear();
  memo.set(key, path);
  return path && path.map(s => ({...s}));
}
// getekende route: punten (n) en hele pistes (p) achter elkaar
function wpLegs(){
  const legs = []; let cur = S.fromMe && S.pos && S.from != null ? S.from : null;
  for(const w of S.wps){
    if(w.k === "p"){
      const ch = w.ch || (w.ch = chainFrom(w.ei));
      if(cur != null && cur !== ch.start) legs.push([cur, ch.start]);
      legs.push([ch.start, ch.end, new Set(ch.edges)]); cur = ch.end;
    } else { if(cur != null && cur !== w.n) legs.push([cur, w.n]); cur = w.n; }
  }
  return legs;
}
const wpStart = w => w.k === "p" ? (w.ch || (w.ch = chainFrom(w.ei))).start : w.n;
const wpEnd = w => w.k === "p" ? (w.ch || (w.ch = chainFrom(w.ei))).end : w.n;
function computePath(){
  S.relax = 0;
  for(let r = 0; r <= 3; r++){
    if(r === 1) addLongWalks();
    RELAX = r;
    try{ const p = pathNow(); if(p){ S.relax = r; return p; } } finally{ RELAX = 0; }
  }
  return null;
}
function pathNow(){
  let legs;
  if(S.wps.length) legs = wpLegs();
  else {
    if(S.from==null) return null;
    legs = S.target ? [[S.from, S.target.start], [S.target.start, S.target.end, new Set(S.target.edges)]]
         : S.to==null ? null
         : S.via!=null ? [[S.from, S.via], [S.via, S.to]] : [[S.from, S.to]];
    if(!legs) return null;
  }
  S.lunchAt = null;
  if(S.lunch && legs.length && S.area.nodes[S.lunch.n]) return withLunch(legs);
  const path = [];
  for(const [a, b, bias] of legs){ const p = shortest(a, b, bias); if(!p) return null; path.push(...p); }
  return path;
}
// lunchstop: de hut op de plek in de route waar hij het minste omweg kost; je eindbestemming blijft hetzelfde
function withLunch(legs){
  const h = S.lunch.n, parts = legs.map(([a, b, bias]) => shortest(a, b, bias));
  if(parts.some(p => !p)) return null;
  const cost = p => p.reduce((t, x) => t + x.cost, 0), all = parts.reduce((t, p) => t + cost(p), 0);
  let best = null;
  legs.forEach(([a, b, bias], i) => {
    if(bias) return;
    const p1 = shortest(a, h), p2 = p1 && shortest(h, b); if(!p2) return;
    const c = all - cost(parts[i]) + cost(p1) + cost(p2);
    if(!best || c < best.c) best = {c, path:[...parts.slice(0, i).flat(), ...p1, ...p2, ...parts.slice(i+1).flat()], at:parts.slice(0, i).flat().length + p1.length};
  });
  if(!best) return null;
  S.lunchAt = best.at;
  return best.path;
}
// standaard: een rondje van het dalstation naar de hoogste top en via de pistes weer terug
function defaultRoute(){
  const {nodes, edges} = S.area, out = graph(), lifts = edges.filter(e => e.t==="l");
  const bottoms = [...new Set(lifts.map(e => e.a))].sort((x,y) => (nodes[x].ele ?? 1e9) - (nodes[y].ele ?? 1e9)).slice(0, 30);
  let best = null;
  for(const a of bottoms){
    const {dist} = dijkstra(a, null, out); let c = 0; for(const d of dist) if(d < Infinity) c++;
    if(!best || c > best.c) best = {a, c, dist};
  }
  S.target = null; S.via = null; S.wps = []; S.lunch = null;
  if(!best){ S.from = S.to = null; return; }
  S.from = best.a;
  // hoogste bergstation vanwaar je weer terug kunt naar het begin
  const tops = [...new Set(lifts.map(e => e.b))].filter(n => best.dist[n] < Infinity && n !== best.a)
    .sort((x, y) => (nodes[y].ele ?? -1) - (nodes[x].ele ?? -1));
  if(!tops.length){ S.to = null; return; }
  // terug zonder met de lift naar beneden te gaan, zodat het rondje echt over pistes gaat
  const down = S.down; S.down = false; const skiOnly = graph(); S.down = down;
  const loops = [];
  for(const top of tops.slice(0, 25)){
    if(dijkstra(top, best.a, skiOnly).dist[best.a] < Infinity){ loops.push(top); if(!S.sunny || S.night || loops.length >= 8) break; }
  }
  if(loops.length){
    // zon opzoeken: van de hoge toppen (tot 400 m lager dan de hoogste) het rondje met de meeste zon
    let pick = loops[0];
    if(loops.length > 1){
      const sun = sunShade(), hiE = nodes[loops[0]].ele ?? 0; let most = -1;
      for(const top of loops){
        if((nodes[top].ele ?? 0) < hiE - 400) continue;
        S.via = top; S.to = best.a; const p = pathNow(); if(!p) continue;
        const runs = p.filter(x => x.e.t === "r"), all = runs.reduce((t, x) => t + x.e.len, 0);
        const lit = runs.filter(x => sun.v[x.e.i] >= SUN_MIN).reduce((t, x) => t + x.e.len, 0) / (all || 1);
        if(lit > most){ most = lit; pick = top; }
      }
    }
    S.via = pick; S.to = best.a; return;
  }
  // lukt geen rondje: dan via een top zo ver mogelijk naar beneden skiën
  let pick = null;
  for(const top of tops.slice(0, 8)){
    const {dist} = dijkstra(top, null, skiOnly);
    let low = null; dist.forEach((d, n) => { if(d < Infinity && n !== top && (low==null || (nodes[n].ele ?? 1e9) < (nodes[low].ele ?? 1e9))) low = n; });
    if(low==null) continue;
    const drop = (nodes[top].ele ?? 0) - (nodes[low].ele ?? 0);
    if(!pick || drop > pick.drop) pick = {top, low, drop};
  }
  if(pick && pick.drop > 100){ S.via = pick.top; S.to = pick.low; }
  else S.to = tops[0];
}
function nearestNode(lat, lon){
  let n = -1, d = Infinity;
  S.area.nodes.forEach((p, i) => { const x = meters(lat, lon, p.lat, p.lon); if(x < d){ d = x; n = i; } });
  return {n, d};
}

// ================= routebeschrijving =================
const fmt = m => { m = Math.max(1, Math.round(m)); return m >= 60 ? `${Math.floor(m/60)}u ${String(m%60).padStart(2,"0")}` : `${m} min`; };
const km = m => m >= 1000 ? (m/1000).toFixed(1).replace(".", DEC)+" km" : Math.round(m/10)*10+" m";
const nodeLabel = n => S.area.place[n]?.s || `kruising op ${S.area.nodes[n].ele ?? "?"} m`;
const lc = s => s.charAt(0).toLowerCase() + s.slice(1);
const uc = s => s.charAt(0).toUpperCase() + s.slice(1);

// richting aan het eind van de ene stap t.o.v. het begin van de volgende
function turnBetween(a, b){
  const back = (line, m) => { let acc = 0; for(let i = line.length-1; i > 0; i--){ acc += meters(...line[i], ...line[i-1]); if(acc >= m) return line[i-1]; } return line[0]; };
  const fwd = (line, m) => { let acc = 0; for(let i = 0; i < line.length-1; i++){ acc += meters(...line[i], ...line[i+1]); if(acc >= m) return line[i+1]; } return line[line.length-1]; };
  const end = a.line[a.line.length-1], start = b.line[0];
  let x = bearing(start, fwd(b.line, 35)) - bearing(back(a.line, 35), end);
  x = ((x + 540) % 360) - 180;
  if(Math.abs(x) < 25) return "rechtdoor";
  const side = x > 0 ? "rechts" : "links";
  return Math.abs(x) < 75 ? `houd ${side} aan` : `ga ${side}af`;
}
function buildSteps(path){
  const out = [];
  for(const s of path){
    const e = s.e, last = out[out.length-1];
    const same = last && last.t===e.t && (e.t==="w" || (e.t==="r" && last.e.name===e.name && last.e.ref===e.ref && last.e.diff===e.diff));
    const pts = s.rev ? [...e.pts].reverse() : e.pts;
    if(same){ last.items.push(s); last.min += s.min; last.len += e.len; last.end = s.to; last.line.push(...pts.slice(1)); }
    else out.push({t:e.t, e, items:[s], min:s.min, len:e.len, start:s.from, end:s.to, rev:s.rev, line:[...pts]});
  }
  out.forEach((st, i) => {
    const e = st.e, prev = out[i-1];
    if(st.t==="l"){
      st.cls = "lift"; st.node = `<span class="node">${liftIc(e.kind)}</span>`; st.icon = "lift";
      st.title = `${st.rev ? "Ga met" : "Neem"} ${liftLabel(e)}${st.rev ? " naar beneden" : ""}`;
      const ele = S.area.nodes[st.end].ele;
      st.sub = `${uc(LIFT[e.kind]||"lift")} · ${km(e.len)} · ${st.rev ? "naar het dalstation" : "naar het bergstation"}${ele!=null ? ` op ${ele} m` : ""}`;
      st.say = `stap in bij ${liftLabel(e)}`;
    } else if(st.t==="r"){
      st.cls = "run d-" + e.diff; st.color = DIFF[e.diff].col;
      st.node = `<span class="node${isDark(e.diff) ? " dark" : ""}">${esc(e.ref) || I("ski")}</span>`;
      st.turn = prev && prev.t!=="l" ? turnBetween(prev, st) : null;
      st.icon = st.turn ? TURN_ICON[st.turn] : "straight";
      const what = pisteLabel(e);
      st.title = st.turn && st.turn !== "rechtdoor" ? `${uc(st.turn)} naar ${what}` : `Volg ${what}`;
      const drop = st.items.reduce((s, x) => s + Math.max(0, x.e.drop||0), 0);
      const fl = flagsOf(st.items.map(x => x.e.i)).filter(x => "mbw".includes(x)).map(x => FLAG[x][0].toLowerCase());
      st.sub = `${uc(DIFF[e.diff].nl)} · ${km(st.len)}${drop > 20 ? ` · ${Math.round(drop)} hm` : ""}${fl.length ? " · " + fl.join(" · ") : ""} · tot ${lc(nodeLabel(st.end))}`;
      st.say = st.turn ? `${st.turn} naar ${what}` : `volg ${what}`;
    } else {
      st.cls = "walk"; st.node = `<span class="node">${I("walk")}</span>`; st.icon = "walk";
      st.title = `Loop of skate ${km(st.len)}`;
      st.sub = `Naar ${lc(nodeLabel(st.end))}`;
      st.say = `loop of skate ${km(st.len).replace("km","kilometer").replace(" m"," meter")}`;
    }
  });
  return out;
}

// ---- de route: kleur, intekenen, komeet en het al afgelegde deel ----
// paarse routelijn: geen enkele piste heeft die kleur (blauwe pistes, blauwe selectie, blauwe stip van jezelf)
const ROUTE_BLUE = "#8E2BE6";
const passedLayer = L.layerGroup().addTo(map);
// een nieuwe route loopt in van start naar eind, daarna glijdt er één keer een lichtpuntje overheen
function routeIntro(layers, lines){
  if(calm()) return;
  requestAnimationFrame(() => {
    for(const l of layers){
      const el = l.getElement?.(); if(!el?.getTotalLength) continue;
      const len = el.getTotalLength();
      el.style.transition = "none"; el.style.strokeDasharray = `${len} ${len}`; el.style.strokeDashoffset = len;
      el.getBoundingClientRect();
      el.style.transition = "stroke-dashoffset 1s cubic-bezier(.45,.05,.25,1)"; el.style.strokeDashoffset = "0";
      setTimeout(() => { el.style.transition = ""; el.style.strokeDasharray = ""; el.style.strokeDashoffset = ""; }, 1100);
    }
    const pts = lines.flat(); if(pts.length < 2) return;
    const cum = [0]; for(let i = 1; i < pts.length; i++) cum.push(cum[i-1] + meters(pts[i-1][0], pts[i-1][1], pts[i][0], pts[i][1]));
    const tot = cum[cum.length-1] || 1, at = d => { let i = 1; while(i < cum.length - 1 && cum[i] < d) i++; const f = (d - cum[i-1]) / ((cum[i] - cum[i-1]) || 1); return [pts[i-1][0] + (pts[i][0] - pts[i-1][0]) * f, pts[i-1][1] + (pts[i][1] - pts[i-1][1]) * f]; };
    const mk = L.marker(pts[0], {icon:L.divIcon({className:"", html:'<i class="comet"></i>', iconSize:[18, 18], iconAnchor:[9, 9]}), interactive:false, keyboard:false, zIndexOffset:900});
    setTimeout(() => { mk.addTo(map); const t0 = performance.now(), T = 1500;
      const step = now => { const k = Math.min(1, (now - t0) / T), e = k < .5 ? 2*k*k : 1 - (-2*k + 2) ** 2 / 2; mk.setLatLng(at(tot * e)); if(k < 1) requestAnimationFrame(step); else mk.remove(); };
      requestAnimationFrame(step); }, 950);
  });
}
// tijdens het navigeren: het stuk dat je al gehad hebt grijs
function drawPassed(ns){
  passedLayer.clearLayers(); S.navPassed = null;
  if(!ns || !S.follow) return;
  const out = [];
  for(let i = 0; i < ns.i; i++) out.push(...S.steps[i].line);
  const L0 = S.steps[ns.i]?.line || [];
  for(let k = 0; k <= ns.k && k < L0.length; k++) out.push(L0[k]);
  if(L0[ns.k + 1]) out.push([L0[ns.k][0] + (L0[ns.k+1][0] - L0[ns.k][0]) * ns.t, L0[ns.k][1] + (L0[ns.k+1][1] - L0[ns.k][1]) * ns.t]);
  if(out.length < 2) return;
  S.navPassed = out;
  L.polyline(out, {renderer:svgR, interactive:false, color:"#ffffff", weight:11, opacity:1, lineCap:"round", lineJoin:"round"}).addTo(passedLayer);
  L.polyline(out, {renderer:svgR, interactive:false, color:"#9AA9B7", weight:7, opacity:1, lineCap:"round", lineJoin:"round"}).addTo(passedLayer);
}
function update(){
  document.querySelectorAll("#level button").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.v===S.level)));
  document.querySelectorAll("#mode button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.v===S.mode)));
  document.querySelectorAll("#gear button").forEach(b => b.setAttribute("aria-pressed", String((b.dataset.v==="board")===S.board))); $("gearHint").hidden = !S.board;
  $("free").checked = S.free; $("down").checked = S.down; $("voice").checked = S.voice;
  $("fromMe").classList.toggle("on", S.fromMe);
  $("pickHint").innerHTML = `Tik op een <strong>piste</strong> om hem te skiën, of op een punt om ${S.pick==="from" ? "het <strong>vertrekpunt (A)</strong>" : "de <strong>bestemming (B)</strong>"} te kiezen.`;
  save();
  document.body.classList.toggle("has-route", !!(S.from != null && (S.to != null || S.target || S.wps.length)));
  const A = S.area; if(!A) return;
  if(S.wps.length){
    S.target = null; S.via = null;
    if(!(S.fromMe && S.pos)) S.from = wpStart(S.wps[0]);
    S.to = wpEnd(S.wps[S.wps.length-1]);
  } else if(S.target) S.to = S.target.end;
  if(document.activeElement !== $("from")) $("from").value = tr(S.from!=null ? (S.fromMe ? "Mijn locatie (" + lc(nodeLabel(S.from)) + ")" : nodeLabel(S.from)) : "");
  if(document.activeElement !== $("to")) $("to").value = tr(S.wps.length && dayRouteOn() ? "Dagroute van vandaag" : S.wps.length ? `Getekende route · ${S.wps.length} ${S.wps.length===1 ? "punt" : "punten"}` : S.target ? `Skiën: ${S.target.label}`
    : S.to!=null && S.to===S.from && S.via!=null ? "Terug naar het vertrekpunt" : S.to!=null ? nodeLabel(S.to) : "");
  renderExtra();

  const path = computePath();
  S.path = path; S.steps = path ? buildSteps(path) : [];
  S.lunchStep = null;
  if(path && S.lunch && S.lunchAt != null){ let c = 0, i = 0; while(i < S.steps.length && c < S.lunchAt){ c += S.steps[i].items.length; i++; } S.lunchStep = i; }
  const sig = (path||[]).map(s => s.e.i).join(","), freshRoute = sig !== S.sig && !!sig;
  if(sig !== S.sig){ S.sig = sig; S.navIdx = 0; S.spoken = {step:-1, pre:-1}; S.navPassed = null; passedLayer.clearLayers(); }
  routeLayer.clearLayers(); markLayer.clearLayers();
  drawDim(); drawHome();
  if(path && path.length){
    // de route: strak merkblauw met een witte rand en een lichtere streep in het midden (zoals Apple Kaarten)
    const lines = path.map(st => st.rev ? [...st.e.pts].reverse() : st.e.pts);
    const ro = (color, weight, opacity) => ({renderer:svgR, interactive:false, color, weight, opacity, lineCap:"round", lineJoin:"round"});
    const rl = [L.polyline(lines, ro("#2A0B45", 16, .16)), L.polyline(lines, ro("#ffffff", 11, 1)), L.polyline(lines, ro(ROUTE_BLUE, 7, 1)), L.polyline(lines, ro("#D9B3FF", 2.4, .75))];
    rl.forEach(l => l.addTo(routeLayer));
    if(S.target) L.polyline(S.target.edges.map(i => A.edges[i].pts), {renderer:svgR, interactive:false, color:ROUTE_BLUE, weight:3, opacity:.55, dashArray:"8 8"}).addTo(routeLayer);
    if(freshRoute){ routeIntro(rl, lines); document.body.classList.add("route-fresh"); clearTimeout(S.freshT); S.freshT = setTimeout(() => document.body.classList.remove("route-fresh"), 1400); }
  }
  const day = S.wps.length && dayRouteOn();   // dagroute: geen genummerde punten, alleen begin en eind
  if(!day) S.wps.forEach((w, i) => {
    const n = wpStart(w), p = A.nodes[n];
    L.marker([p.lat, p.lon], {icon:L.divIcon({className:"", html:`<div class="wpn${w.k==="p" ? " p" : ""}${i===0 ? " first" : ""}">${i+1}</div>`, iconSize:[26,26], iconAnchor:[13,13]}),
      keyboard:false, interactive:false, zIndexOffset:600 + i}).addTo(markLayer);
  });
  const pins = day ? [[S.from,"a","<span></span>"],[S.to !== S.from ? S.to : null, "b", I("flag")]]
    : S.wps.length ? [[S.wps.length > 1 ? S.to : null, "b", I("flag")]]
    : [[S.from,"a","<span></span>"],[S.via,"v",I("loop")],[S.target ? S.target.start : null,"v",I("ski")],[S.to,"b",I("flag")]];
  for(const [n, cls, html] of pins){
    if(n==null || (cls==="a" && S.fromMe && S.pos) || (cls==="b" && S.to===S.from && S.via!=null)) continue;
    const p = A.nodes[n], sz = cls==="v" ? 26 : 30;
    L.marker([p.lat, p.lon], {icon:L.divIcon({className:"", html:`<div class="pin ${cls}${freshRoute ? " drop" : ""}">${html}</div>`, iconSize:[sz,sz], iconAnchor:[sz/2, sz*1.2]}),
      keyboard:false, interactive:false, zIndexOffset:cls==="v" ? 0 : 500}).addTo(markLayer);
  }
  if(S.lunch && S.lunchStep != null){ const p = A.nodes[S.lunch.n];
    L.marker([p.lat, p.lon], {icon:L.divIcon({className:"", html:`<div class="pin v lunch-pin">${I("food")}</div>`, iconSize:[26,26], iconAnchor:[13,31]}), keyboard:false, interactive:false, zIndexOffset:400}).addTo(markLayer); }
  drawArrows();
  renderResult();
  renderClosed();
  updateNav();
  navLive();
  M3.sync("route");
  if(S.draw) renderDrawBar();
  if($("myRoutes").open) renderRoutes();
}
// na het kiezen van A: grijs wat je met jouw niveau en instellingen niet kunt bereiken
function drawDim(){
  dimLayer.clearLayers(); S.dimmed = false;
  if(S.from==null || S.to!=null || S.target || S.wps.length || S.draw) return;
  const out = graph(), dist = dijkstra(S.from, null, out).dist, ok = new Set();
  out.forEach((list, u) => { if(dist[u] < Infinity) for(const s of list) ok.add(s.e.i); });
  const lines = S.area.edges.filter(e => e.t !== "w" && !ok.has(e.i) && !S.closed.has(e.i)).map(e => e.pts);
  if(!lines.length) return;
  L.polyline(lines, {renderer:dimR, interactive:false, color:"#4A5560", weight:7, opacity:.75, lineCap:"round"}).addTo(dimLayer);
  S.dimmed = true;
  $("pickHint").innerHTML += ` <span class="dim-hint">Grijs valt buiten je niveau. Kies je het toch, dan zoekt de app de makkelijkste weg.</span>`;
}
function renderExtra(){
  const x = $("extra"), parts = [];
  if(S.target) parts.push(`<button type="button" class="chip route" data-k="target" title="Weghalen">${I("ski")}Skiën: ${esc(S.target.label)} · ${km(S.target.len)}<span class="x">${I("close")}</span></button>`);
  if(S.via!=null && !S.target) parts.push(`<button type="button" class="chip route" data-k="via" title="Weghalen">${tourOn() && S.tour.hut ? `${I("food")}Stop bij ${esc(S.tour.hut)}` : `${I("loop")}${S.to===S.from ? "Rondje via" : "Via"} ${esc(lc(nodeLabel(S.via)))}`}<span class="x">${I("close")}</span></button>`);
  if(S.lunch) parts.push(`<button type="button" class="chip route lunch-chip" data-k="lunch" title="Lunchstop weghalen">${I("food")}Lunch: ${esc(S.lunch.name)}${S.lunch.eta != null && S.lunchStep != null ? ` · ${hhmm(S.lunch.eta)}` : ""}<span class="x">${I("close")}</span></button>`);
  if(S.wps.length && dayRouteOn()) parts.push(`<button type="button" class="chip route day-chip" data-k="wps" title="Dagroute wissen">${I("sun")}Dagroute van vandaag · ${S.wps.filter(w => w.k === "p").length} pistes<span class="x">${I("close")}</span></button><button type="button" class="chip" data-k="reroll" title="Een andere dagroute">${I("loop")}Andere</button><button type="button" class="chip" data-k="times" title="${tr("Begin- en eindtijd")}">${I("clock")}${S.dayFrom || tr("nu")}–${S.dayTo || tr("einde")}</button>`
    + (S.dayTimes ? `<div class="day-times"><label>Begin<input type="time" id="dtFrom" value="${S.dayFrom || ""}" step="900"></label><label>Terug om<input type="time" id="dtTo" value="${S.dayTo || ""}" step="900"></label><button type="button" class="btn primary" id="dtGo">${I("loop")}Plan opnieuw</button>
      <small>${tr("Leeg = vanaf nu (of de eerste lift) en tot een half uur voor de laatste lift.")} (${S.liftClose}) ${tr(homeNode() != null ? "De route eindigt bij je hotel." : "De route eindigt waar hij begon.")}</small></div>` : ""));
  else if(S.wps.length) parts.push(`<button type="button" class="chip route" data-k="wps" title="Getekende route wissen">${I("pencil")}Getekende route · ${S.wps.length} ${S.wps.length===1 ? "punt" : "punten"}<span class="x">${I("close")}</span></button>`);
  if(S.night) parts.unshift(`<button type="button" class="chip route night-chip" data-k="night" title="Avondskiën uitzetten">${I("moon")}Avondskiën · ${NIGHT_OPEN}–${NIGHT_CLOSE}<span class="x">${I("close")}</span></button>`);
  if(S.planBy) parts.unshift(`<button type="button" class="chip route group-chip" data-k="planby" title="Niet meer tonen">${I("group")}Route van ${esc(S.planBy)}<span class="x">${I("close")}</span></button>`);
  x.innerHTML = parts.join(""); x.hidden = !parts.length;
  if($("dtGo")) $("dtGo").onclick = () => {
    const f = $("dtFrom").value, t = $("dtTo").value;
    if(f && t && toMin(t) - toMin(f) < 45){ toast("Kies minstens drie kwartier tussen begin en eind."); return; }
    S.dayFrom = f; S.dayTo = t; S.dayTimes = false; save(); dayRoute(S.day?.extra || 0);
  };
  x.querySelectorAll("button:not(#dtGo)").forEach(b => b.onclick = () => {
    if(b.dataset.k==="night"){ setNight(false); return; }
    if(b.dataset.k==="reroll"){ dayRoute((S.day?.extra || 0) + 1); return; }
    if(b.dataset.k==="times"){ S.dayTimes = !S.dayTimes; renderExtra(); return; }
    if(b.dataset.k==="lunch"){ S.lunch = null; }
    else if(b.dataset.k==="wps"){ S.wps = []; S.to = null; S.from = null; S.lunch = null; S.day = null; if(S.draw) renderDrawBar(); }
    else if(b.dataset.k==="planby"){ S.planBy = null; } else if(b.dataset.k==="target"){ S.target = null; } else { if(S.to===S.from) S.to = S.via; S.via = null; }
    update();
  });
}

// een knop die rekenwerk start: eerst laten zien dat de tik is aangekomen, dan pas rekenen (anders lijkt de app te bevriezen)
function busyThen(btn, label, fn){
  if(btn){ btn.disabled = true; btn.classList.add("busy"); btn.innerHTML = `<i class="spin"></i>${tr(label)}`; }
  requestAnimationFrame(() => setTimeout(() => { try{ fn(); } finally{ if(btn?.isConnected){ btn.disabled = false; btn.classList.remove("busy"); } } }, 0));
}
let pendingDetail = null;
const detailNow = () => sheet.classList.contains("open") || sheet.classList.contains("dragging") || isSide();
function ensureDetail(){ if(pendingDetail){ const f = pendingDetail; pendingDetail = null; f(); } }
function renderResult(){
  const res = $("result"), peek = $("peek"); pendingDetail = null;
  if(S.from==null || S.to==null){
    res.innerHTML = `<p class="empty">Kies een vertrekpunt en een bestemming, of tik op een piste.</p>`;
    peek.innerHTML = `<div class="peek-empty"><div class="pe-main"><p><b>${S.from==null ? "Waar wil je heen?" : "Kies je bestemming"}</b></p>
      ${S.from==null ? `<div class="cta"><button type="button" class="btn primary day-btn" id="dayBtn">${I("sun")}Dagroute van vandaag</button></div>` : ""}</div>
      <div class="pe-more"><p>${S.from==null ? "Tik een piste of een punt op de kaart aan, of neem de dagroute van vandaag." : "Tik op de kaart op je bestemming, of tik een piste aan." + (S.dimmed ? " Grijs valt buiten je niveau." : "")}</p>
      <div class="cta"><button type="button" class="btn ghost" id="drawBtn2">${I("pencil")}Route tekenen</button>${ticketBtnHtml()}${homeBtnHtml(true)}</div></div></div>`;
    $("dayBtn")?.addEventListener("click", e => busyThen(e.currentTarget, "Route zoeken…", () => dayRoute()));
    $("homeBtn")?.addEventListener("click", goHome); $("homeSet")?.addEventListener("click", homeMenu);
    $("drawBtn2").onclick = startDraw;
    return setPeek();
  }
  if(S.wps.length && S.path && !S.path.length){ res.innerHTML = `<p class="empty">Tik het volgende punt aan om de route verder te tekenen.</p>`; peek.innerHTML = ""; return setPeek(); }
  if(S.from===S.to && S.via==null && !S.target && !S.wps.length){ res.innerHTML = `<p class="empty">Je bent al op je bestemming. Kies een andere bestemming.</p>`; peek.innerHTML = ""; return setPeek(); }
  if(!S.path){
    const tips = [];
    if(S.level < 3) tips.push("kies een hoger niveau");
    if(!S.free) tips.push("neem skiroutes mee");
    if(S.closed.size) tips.push("open een gesloten piste");
    const who = S.planBy ? `De route van ${esc(S.planBy)} is met jouw instellingen niet te halen. ` : "";
    // het punt het dichtst bij je bestemming dat je wél kunt halen
    const near = !S.wps.length && !S.target && S.via==null ? nearestReachable(S.from, S.to) : null, alt = near && near.d <= 2000 ? near : null;
    const altBtn = alt ? `<button type="button" class="btn primary" id="altBtn">${I("flag")}Naar het dichtstbijzijnde punt · ${km(alt.d)} van je bestemming</button>` : "";
    res.innerHTML = `<p class="empty"><strong>Geen route gevonden.</strong> ${who ? `<span>${who}</span> ` : ""}${S.closed.size ? "<span>Probeer een gesloten piste of lift te openen.</span> " : ""}<span>${tips.length ? "Met je huidige instellingen is dit punt niet te bereiken." : "Dit deel van het skigebied is vanaf je vertrekpunt niet over pistes en liften te bereiken, bijvoorbeeld omdat je er met de skibus heen moet; die staat niet in de kaart."}</span></p>`;
    const tipBtns = tips.length ? `<div class="cta nr-tips">${S.level < 3 ? `<button type="button" class="btn ghost" id="nrLevel">${I("ski")}Hoger niveau proberen</button>` : ""}${!S.free ? `<button type="button" class="btn ghost" id="nrFree">${I("flag")}Skiroutes meenemen</button>` : ""}${S.closed.size ? `<button type="button" class="btn ghost" id="nrOpen">${I("check")}Open en dicht bekijken</button>` : ""}</div>` : "";
    peek.innerHTML = S.planBy ? `<p class="empty"><strong>Je kunt de route van ${esc(S.planBy)} niet volgen</strong> met jouw niveau of instellingen. Kies een hoger niveau, of vraag om een makkelijkere bestemming.</p>`
                              : `<div class="peek-empty"><p><b>Hier kom je niet over de piste</b>${alt ? "Wel kun je dichtbij komen." : tips.length ? "Met je huidige instellingen is dit punt niet te bereiken." : "Kies een ander punt, of laat de app een rondje voorstellen."}</p>${tipBtns}
                                 <div class="cta">${altBtn || `<button type="button" class="btn ghost" id="suggestBtn">${I("loop")}Stel een route voor</button>`}<button type="button" class="btn ghost" id="clearBtn">${I("close")}Route wissen</button></div></div>`;
    $("altBtn")?.addEventListener("click", () => { S.to = alt.n; update(); fitRoute(); });
    $("suggestBtn")?.addEventListener("click", () => { defaultRoute(); update(); fitRoute(); });
    $("nrLevel")?.addEventListener("click", () => document.querySelector(`#level [data-v="${S.level + 1}"]`)?.click());
    $("nrFree")?.addEventListener("click", () => { const f = $("free"); if(f && !f.checked) f.click(); });
    $("nrOpen")?.addEventListener("click", openStatus);
    $("clearBtn")?.addEventListener("click", clearRoute);
    return setPeek();
  }
  const path = S.path, steps = S.steps;
  const tot = path.reduce((s,x)=>s+x.min,0) + (S.lunchStep != null ? S.lunch.dur : 0), pisteM = path.filter(s=>s.e.t==="r").reduce((s,x)=>s+x.e.len,0);
  const down = path.filter(s=>s.e.t==="r").reduce((s,x)=>s+Math.max(0,x.e.drop||0),0);
  const nP = steps.filter((s, i) => s.t==="r" && steps[i-1]?.t !== "r").length, nL = steps.filter(s=>s.t==="l").length;
  const tm = routeTiming(), arrive = hhmm(tm.end);
  peek.innerHTML = `<div class="eta"><b>${fmt(tot)}</b><span>${(pisteM/1000).toFixed(1).replace(".", DEC)} km piste · klaar om ${arrive}</span></div>
    <div class="stats"><span class="stat">${I("ski")}${nP} ${nP === 1 ? "afdaling" : "afdalingen"}</span><span class="stat">${I("lift")}${nL} liften</span><span class="stat">${Math.round(down).toLocaleString(LOCALE)} hm dalen</span>${S.board ? (flatM => flatM >= 50 ? `<span class="stat">${I("board")}${km(flatM)} vlak</span>` : "")(path.filter(x => x.e.t==="r" && boardFlat(x.e)===2).reduce((t, x) => t + x.e.len, 0)) : ""}${S.relax ? (ov => `<span class="stat ${ov ? "off" : "care"}">${I("warn")}${ov ? "Boven je niveau" : relaxOnlyWalk(path) ? `${relaxOnlyWalk(path)} m ${tr("lopen")}` : "Buiten je instellingen"}</span>`)(path.some(x => x.e.t==="r" && overLevel(x.e))) : ""}</div>
    <div class="cta">${S.follow ? `<button type="button" class="btn stop" id="goBtn">${I("stop")}Navigatie stoppen</button><button type="button" class="btn primary" id="povBtn">${I("nav")}3D-weergave</button>`
                               : `<button type="button" class="btn primary" id="goBtn">${I("play")}Start navigatie</button>${G.code ? `<button type="button" class="btn ghost" id="goAllBtn">${I("group")}Start voor iedereen</button>` : ""}`}
      ${!S.follow && M3.supported && !M3.failed ? `<button type="button" class="btn ghost" id="flyBtn" title="Vlieg door de route">${I("layers")}3D-vlucht</button>` : ""}<button type="button" class="btn ghost" id="valleyBtn" title="Naar het dal: snel of toeristisch">${I("down")}${tourOn() ? "Toeristisch naar het dal" : "Naar het dal"}</button>
      ${homeBtnHtml()}${G.code ? `<button type="button" class="btn ghost" id="gSendBtn" title="Stuur deze route naar je groep" aria-label="Stuur deze route naar je groep">${I("send")}</button>` : ""}</div>`;
  $("goBtn").onclick = toggleFollow;
  $("povBtn")?.addEventListener("click", () => setPov(true));
  $("valleyBtn").onclick = e => valleyChoice(e.currentTarget);
  $("flyBtn")?.addEventListener("click", flyRoute);
  $("clearBtn")?.addEventListener("click", clearRoute);
  $("homeBtn")?.addEventListener("click", goHome);
  $("gSendBtn")?.addEventListener("click", sendPlan);
  $("goAllBtn")?.addEventListener("click", startAll);
  let warn = S.target && S.target.kind==="r" && (DIFF[S.target.e.diff].lvl > S.level || (DIFF[S.target.e.diff].lvl===4 && !S.free))
    ? `<p class="notice bad">${I("warn")}<span data-notr><strong>${tr("Let op:")}</strong> ${trf("{0} is {1}, moeilijker dan je ingestelde niveau.", esc(S.target.label), tr(DIFF[S.target.e.diff].nl))}</span></p>` : "";
  // liftsluiting
  if(tm.late.length){
    const s = steps[tm.late[0]];
    warn += `<div class="notice bad">${I("clock")}<span data-notr><strong>${trf("Je haalt {0} niet meer.", esc(liftLabel(s.e)))}</strong> ${trf("Je bent er om {0}, de laatste lift gaat volgens jouw instelling om {1}.", hhmm(s.eta), S.liftClose)} <button type="button" class="linkbtn" id="valley2">${tr("Ga naar het dal")}</button> · <button type="button" class="linkbtn lift-times">${tr("Lifttijden aanpassen")}</button></span></div>`;
  } else if(tm.lastLift != null && tm.close - tm.lastLift < 30){
    warn += `<p class="notice info">${I("clock")}<span data-notr>${trf("Krap: je neemt de laatste lift om {0}. De liften sluiten volgens jouw instelling om {1}.", hhmm(tm.lastLift), S.liftClose)} <button type="button" class="linkbtn lift-times">${tr("Lifttijden aanpassen")}</button></span></p>`;
  }
  const riskyLifts = steps.filter(s => s.t==="l" && S.risk?.lifts.has(s.e.i)).length;
  if(riskyLifts) warn += `<p class="notice info">${I("wind")}<span data-notr>${riskyLifts === 1 ? trf("Eén lift op je route is bij deze wind mogelijk dicht ({0}).", S.risk.reason) : trf("{0} liften op je route zijn bij deze wind mogelijk dicht ({1}).", riskyLifts, S.risk.reason)} <button type="button" class="linkbtn" id="openStatus2" style="color:var(--accent)">${tr("Liftstatus bekijken")}</button></span></p>`;
  if(tm.planned) warn += `<p class="notice info">${I("clock")}<span data-notr>${trf("Volgens jouw instelling zijn de liften nu dicht. Tijden zijn gerekend vanaf de opening om {0}.", S.liftOpen)} <button type="button" class="linkbtn lift-times">${tr("Lifttijden aanpassen")}</button></span></p>`;
  // ruimer gezocht: vertel wat er buiten je instellingen valt
  if(S.relax){
    const over = steps.filter(s => s.t==="r" && s.items.some(x => overLevel(x.e) && !S.target?.edges.includes(x.e.i)));
    const downs = path.filter(s => s.rev && s.e.t==="l").length, walk = path.filter(s => s.e.extra).reduce((t, s) => t + s.e.len, 0);
    const bits = [];
    if(over.length) bits.push(over.length === 1 ? tr(over[0].e.diff==="f" ? "één skiroute boven je niveau" : "één piste boven je niveau") : trf("{0} pistes boven je niveau", over.length));
    if(downs && !S.down) bits.push(downs === 1 ? tr("één keer met de lift naar beneden") : trf("{0} keer met de lift naar beneden", downs));
    if(walk) bits.push(`${Math.round(walk/10)*10} m ${tr("lopen")}`);
    if(bits.length) warn = (!over.length && !(downs && !S.down) ? `<p class="notice info">${I("warn")}<span>${tr("Op deze route loop je")} ${Math.round(walk/10)*10} m.</span></p>`
      : `<p class="notice ${over.length ? "bad" : "info"}">${I("warn")}<span data-notr><strong>${tr("Binnen je instellingen kon het niet.")}</strong> ${trf("Deze route gaat via {0}.", bits.join(` ${tr("en")} `))}</span></p>`) + warn;
  }
  const lastWp = S.wps[S.wps.length-1];
  const home = getHome(), atHome = home && S.to === homeNode();
  const homeWalk = atHome ? meters(home.lat, home.lon, S.area.nodes[S.to].lat, S.area.nodes[S.to].lon) : 0;
  const lunchLi = () => `<li class="lunch"><span class="node">${I("food")}</span><div class="st-body"><div class="st-title"><span>Lunch bij ${esc(S.lunch.name)}</span></div><div class="st-sub">Rond ${hhmm(S.lunch.eta)} · ${S.lunch.dur} min pauze</div></div><div class="st-right"><span class="st-time">${fmt(S.lunch.dur)}</span></div></li>`;
  const endLabel = atHome ? (home.kind === "auto" ? "Bij je auto" : "Bij je hotel") : lastWp ? (lastWp.k === "p" ? `Einde ${lastWp.ch.label}` : nodeLabel(S.to)) : S.target ? `Einde ${S.target.label}` : S.to===S.from && S.via!=null ? "Terug bij je vertrekpunt" : nodeLabel(S.to);
  // De routebeschrijving (honderden regels bij een dagroute) pas opbouwen als je hem kunt zien: met het paneel open, of opzij op een groot scherm.
  // Ingeklapt zie je alleen de samenvatting; de lijst maken kostte bij elke wijziging de meeste tijd.
  const detail = () => {
    res.innerHTML = warn + profileHtml() + (S.lunch ? "" : `<div class="lunch-box" id="lunchBox"><button type="button" class="btn ghost" id="lunchAdd">${I("food")}Lunchstop toevoegen</button></div>`)
      + `<div class="route-head"><p class="label">Routebeschrijving</p><span>${steps.length} stappen</span></div><ol class="steps">`
      + steps.map((s, i) => (i === S.lunchStep ? lunchLi() : "") + `<li data-i="${i}" class="${s.cls}" style="${s.color ? `--c:${s.color}` : ""}">${s.node}
        <div class="st-body"><div class="st-title">${s.t==="r" && s.turn && s.turn!=="rechtdoor" ? I(s.icon) : ""}<span>${esc(s.title)}</span>${s.t!=="w" && s.e ? `<button type="button" class="st-info" data-ei="${s.e.i}" aria-label="${tr("Details")}">${I("chev")}</button>` : ""}</div><div class="st-sub">${esc(s.sub)}</div>${s.late ? `<span class="late-tag">${I("clock")}Om ${hhmm(s.eta)}, na sluitingstijd</span>` : ""}${s.t==="l" && S.risk?.lifts.has(s.e.i) ? `<span class="risk-chip">${I("wind")}Mogelijk dicht door wind</span>` : ""}${S.relax && s.t==="r" && s.items.some(x => overLevel(x.e)) ? `<span class="risk-chip">${I("warn")}Boven je niveau</span>` : ""}</div>
        <div class="st-right"><span class="st-time">${fmt(s.min)}</span>${s.t!=="w" ? `<button type="button" class="close-btn" data-i="${i}" title="Afsluiten en omrijden" aria-label="${s.t==="l" ? "Lift" : "Piste"} afsluiten">${I("ban")}</button>` : ""}</div></li>`).join("")
      + (S.lunchStep === steps.length ? lunchLi() : "")
      + `<li class="end"><span class="node">${atHome ? I(home.kind === "auto" ? "car" : "bed") : I("flag")}</span><div class="st-body"><div class="st-title"><span>${esc(endLabel)}</span></div><div class="st-sub">Aankomst rond ${arrive}</div>${homeWalk > 40 ? `<div class="st-sub">Daarna nog ${km(homeWalk)} lopen</div>` : ""}</div><span></span></li></ol>`;
    $("lunchAdd")?.addEventListener("click", lunchForm);
    $("valley2")?.addEventListener("click", () => toValley(false));
    document.querySelectorAll(".lift-times").forEach(b => b.onclick = liftTimes);
    bindProfile();
    $("openStatus2")?.addEventListener("click", openStatus);
    res.querySelectorAll(".st-info").forEach(b => b.onclick = ev => { ev.stopPropagation(); openDetail(+b.dataset.ei); });
    res.querySelectorAll("li[data-i]").forEach(li => li.onclick = ev => {
      if(ev.target.closest(".close-btn,.st-info")) return;
      const s = steps[+li.dataset.i]; map.fitBounds(L.latLngBounds(s.line), {...sheetPad(), maxZoom:17});
      if(!isSide()) setSheet(false);
    });
    res.querySelectorAll(".close-btn").forEach(b => b.onclick = () => {
      const s = steps[+b.dataset.i]; setClosed(s.items.map(x => x.e.i), true);
      if(S.target && s.items.some(x => S.target.edges.includes(x.e.i))) S.target = null;
      toast(`${s.t==="l" ? "Lift" : "Piste"} gesloten. Nieuwe route berekend.`);
      drawPistes(); update();
    });
  };
  if(detailNow()){ pendingDetail = null; detail(); }
  else { pendingDetail = detail; res.innerHTML = warn; }
  if(S.lunch) renderExtra();   // de lunchtijd is nu bekend
  setPeek();
}
function renderClosed(){
  const A = S.area, c = $("closed");
  if(!A || !S.closed.size){ c.innerHTML = `<span class="empty" style="font-size:13px">Alles is open.</span>`; return; }
  const groups = new Map();
  for(const i of S.closed){ const e = A.edges[i]; const k = e.t==="l" ? `Lift ${e.name||e.ref||LIFT[e.kind]}` : uc(pisteLabel(e)); (groups.get(k) || groups.set(k, []).get(k)).push(i); }
  const vals = [...groups.values()];
  c.innerHTML = [...groups.keys()].map((k,j) => `<button type="button" class="chip closed" data-j="${j}" title="Weer openen">${I("ban")}${esc(k)}</button>`).join("");
  c.querySelectorAll("button").forEach(b => b.onclick = () => { setClosed(vals[+b.dataset.j], false); drawPistes(); update(); });
}

// ================= kaart aantikken =================
// raakmarge rond een piste of lift, in schermpixels (een vinger is breder dan een muisaanwijzer)
const TAP_PX = 24;
// liftstations: begin- en eindpunt van een lift (één keer per gebied bepaald)
function isStation(n){
  const A = S.area; if(!A) return false;
  if(!A.stations){ A.stations = new Set(); for(const e of A.edges) if(e.t === "l"){ A.stations.add(e.a); A.stations.add(e.b); } }
  return A.stations.has(n);
}
map.on("click", ev => {
  if(!S.area || POV.on) return;
  if(S.pickHome){ setHome(ev.latlng.lat, ev.latlng.lng, S.pickHome); return; }
  if(S.meetPick){ sendMeet(ev.latlng.lat, ev.latlng.lng); return; }
  const A = S.area, p0 = map.latLngToContainerPoint(ev.latlng);
  let bn = -1, bd = Infinity; const cands = [];
  A.nodes.forEach((n, i) => { const d = p0.distanceTo(map.latLngToContainerPoint([n.lat, n.lon])); if(d < bd){ bd = d; bn = i; } if(d <= 36) cands.push([i, d]); });
  // liggen er meer punten onder je vinger: neem het dichtstbijzijnde dat je vanaf het vorige punt kunt bereiken
  const prevPt = S.draw ? (S.wps.length ? wpEnd(S.wps[S.wps.length-1]) : S.fromMe && S.pos ? S.from : null) : S.pick==="to" ? S.from : null;
  if(prevPt != null && cands.length > 1){
    const reach = reachFrom(prevPt), ok = cands.filter(([i]) => reach[i] < Infinity && i !== prevPt).sort((x, y) => x[1] - y[1])[0];
    if(ok) bn = ok[0];
  }
  // dichtstbijzijnde piste of lift (in schermpixels)
  let be = -1, bed = Infinity;
  for(const e of A.edges){
    if(e.t==="w") continue;
    let prev = null;
    for(const q of e.pts){
      const c = map.latLngToContainerPoint(q);
      if(prev){ const dx = c.x-prev.x, dy = c.y-prev.y, L2 = dx*dx+dy*dy, t = L2 ? Math.max(0, Math.min(1, ((p0.x-prev.x)*dx + (p0.y-prev.y)*dy)/L2)) : 0;
        const d = Math.hypot(p0.x-prev.x-t*dx, p0.y-prev.y-t*dy); if(d < bed){ bed = d; be = e.i; } }
      prev = c;
    }
  }
  if(S.draw){
    if(be >= 0 && bed < 16 && bd > 14 && A.edges[be].t === "r") return addWp({k:"p", ei:be});
    if(bd <= 36) return addWp({k:"n", n:bn});
    if(be >= 0 && bed < 16) return addWp({k:"n", n:bn});
    toast("Tik op een piste, een lift of een liftstation."); return;
  }
  // De piste of lift gaat voor: het informatievenster opent, tenzij je op een liftstation tikt (de getekende stip).
  // Eerst won elk punt binnen 14 px, ook de onzichtbare knippunten waar de kaartdata een piste in stukken deelt; die liggen
  // overal langs een piste, dus uitgezoomd kwam het venster bijna nooit en veranderde stilletjes je vertrekpunt of bestemming.
  const onStation = bd <= 10 && bd <= bed + 4 && isStation(bn);   // het station moet minstens zo dichtbij zijn als de lijn
  if(be >= 0 && bed < TAP_PX && !onStation) return edgePopup(be, ev.latlng, bn);
  if(bd > 36){ toast("Tik op een piste, een lift of een liftstation."); return; }
  if(S.pick==="from"){ S.from = bn; S.fromMe = false; S.pick = "to"; } else { S.to = bn; S.target = null; S.via = null; S.pick = "from"; S.planBy = null; S.wps = []; }
  update();
});
const nb = s => String(s).replace(/ /g, "\u00a0");
function edgePopup(ei, latlng, nearNode){
  const ch = chainFrom(ei), e = ch.e, A = S.area;
  const drop = ch.kind==="r" ? (A.nodes[ch.start].ele ?? 0) - (A.nodes[ch.end].ele ?? 0) : (A.nodes[ch.end].ele ?? 0) - (A.nodes[ch.start].ele ?? 0);
  const div = document.createElement("div"); div.className = "pop pc";
  const node = ch.kind==="l" ? `<span class="node" style="background:var(--surface);color:var(--p-lift);border:2px solid var(--p-lift)">${liftIc(e.kind)}</span>`
                             : `<span class="node${isDark(e.diff) ? " dark" : ""}" style="--c:${DIFF[e.diff].col}">${esc(e.ref) || I("ski")}</span>`;
  const mins = ch.kind==="l" ? e.dur/60 : ch.len / DIFF[e.diff].spd;
  const top = ch.kind==="l" ? A.nodes[ch.end].ele : A.nodes[ch.start].ele;
  const kind = ch.kind==="l" ? uc(LIFT[e.kind]||"lift") : e.diff==="f" ? "Skiroute" : `${uc(DIFF[e.diff].adj)} piste`;
  // compact: naam met één regel feiten, daaronder de knoppen
  div.innerHTML = `<div class="pc-head">${node}<div class="pc-title"><b>${esc(uc(ch.label.replace(/^(de|het) /, "")))}</b>
      <small title="${top != null ? `Top ${top} m` : ""}">${kind} · ${nb(km(ch.len))} · ${ch.kind==="l" ? "↑" : "↓"} ${Math.abs(Math.round(drop))} m · ${nb(fmt(mins))}</small></div></div>
    ${ch.kind==="r" ? flagChips(flagsOf(ch.edges)) + sunNote(ch.edges) : ""}
    <div class="pc-btns">
      <button type="button" class="pc-main" data-a="ski">${ch.kind==="l" ? liftIc(e.kind) : I("ski")}${ch.kind==="l" ? "Neem deze lift" : "Ski deze piste"}</button>
      <button type="button" class="pc-ic danger" data-a="close" title="${ch.kind==="l" ? "Lift" : "Piste"} afsluiten" aria-label="${ch.kind==="l" ? "Lift" : "Piste"} afsluiten">${I("ban")}</button>
      <button type="button" data-a="from" title="Vertrek hier">${I("play")}<span>Vertrek hier</span></button>
      <button type="button" data-a="to" title="Hierheen">${I("flag")}<span>Hierheen</span></button>
    </div><button type="button" class="pc-more" data-a="info">${I("chev")}<span>${tr("Details, profiel en zon")}</span></button>`;
  const pop = openPop(latlng, div, {closeButton:true, autoPan:true, maxWidth:262, className:"pop-wrap pc-wrap"});
  selectOnMap(ch.edges, latlng, pop);
  div.querySelectorAll("button").forEach(b => b.onclick = () => {
    const a = b.dataset.a;
    if(a==="info"){ pop.remove(); clearSel?.(); openDetail(ei); return; }
    if(a==="ski"){ S.target = ch; S.via = null; S.pick = "from"; S.planBy = null; S.wps = []; if(S.from==null) S.from = ch.start; }
    else if(a==="to"){ S.to = nearNode; S.target = null; S.via = null; S.pick = "from"; S.wps = []; }
    else if(a==="from"){ S.from = nearNode; S.fromMe = false; S.pick = "to"; }
    else { setClosed(ch.edges, true); if(S.target?.edges.some(i => ch.edges.includes(i))) S.target = null; drawPistes(); toast(`${uc(ch.label)} gesloten.`); }
    pop.remove(); update();
    if(a==="ski") fitRoute();
  });
}
// wat je hebt aangetikt, blijft zichtbaar zolang het menu open is: de hele piste of lift blauw omlijnd en een punt op de plek
map.createPane("sel").style.cssText = "z-index:395;pointer-events:none";
const selR = L.svg({pane:"sel", padding:.4}), selLayer = L.layerGroup().addTo(map);
let selPop = null;
function selectOnMap(edges, latlng, pop){
  clearSel(); selPop = pop;
  const A = S.area, lines = (edges || []).map(i => A.edges[i].pts);
  if(lines.length){
    L.polyline(lines, {renderer:selR, interactive:false, color:"#1E88FF", weight:14, opacity:.35, lineCap:"round", lineJoin:"round"}).addTo(selLayer);
    L.polyline(lines, {renderer:selR, interactive:false, color:"#1E88FF", weight:7, opacity:.55, lineCap:"round", lineJoin:"round"}).addTo(selLayer);
  }
  const ll = Array.isArray(latlng) ? latlng : [latlng.lat, latlng.lng];
  L.marker(ll, {interactive:false, keyboard:false, zIndexOffset:900, icon:L.divIcon({className:"", iconSize:[22, 22], iconAnchor:[11, 11], html:'<div class="sel-dot"></div>'})}).addTo(selLayer);
  M3.select?.(lines, ll, edges);
  if(lines.length && !calm()){
    // de rest van de kaart dimt even, zodat je ziet wat je gekozen hebt
    document.body.classList.remove("sel-flash"); void document.body.offsetWidth; document.body.classList.add("sel-flash");
    clearTimeout(selectOnMap._t); selectOnMap._t = setTimeout(() => document.body.classList.remove("sel-flash"), 700);
    // bij een lift loopt een stip over de kabel in de rijrichting (twee keer, daarna stil)
    const e0 = A.edges[edges[0]];
    if(e0?.t === "l" && e0.pts?.length > 1) cableDot(e0.pts);
  }
  const off = () => { if(selPop === pop) clearSel(); };
  pop?.on?.(pop instanceof L.Popup ? "remove" : "close", off);
}
let cableRaf = 0;
function cableDot(pts){
  cancelAnimationFrame(cableRaf);
  const seg = [], tot = pts.reduce((a, p, i) => { if(i){ const d = meters(pts[i - 1][0], pts[i - 1][1], p[0], p[1]); seg.push(d); return a + d; } return 0; }, 0); if(!(tot > 0)) return;
  const dot = L.circleMarker(pts[0], {renderer:selR, interactive:false, radius:5, color:"#fff", weight:2, fillColor:"#1E88FF", fillOpacity:1}).addTo(selLayer);
  const t0 = performance.now(), dur = 1500, loops = 2;
  const step = now => { const k = (now - t0) / dur; if(k >= loops || !selLayer.hasLayer(dot)){ selLayer.removeLayer(dot); return; }
    let d = (k % 1) * tot, i = 0; while(i < seg.length - 1 && d > seg[i]){ d -= seg[i]; i++; }
    const f = Math.min(1, d / (seg[i] || 1)), a = pts[i], b = pts[i + 1]; dot.setLatLng([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
    cableRaf = requestAnimationFrame(step); };
  cableRaf = requestAnimationFrame(step);
}
function clearSel(){ cancelAnimationFrame(cableRaf); selLayer.clearLayers(); selPop = null; M3.select?.(null); }

// ================= GPS en navigatie =================
let wakeLock = null;
// in de iOS-app via de KeepAwake-plug-in: daar werkt navigator.wakeLock niet op elke iOS-versie
async function keepAwake(){
  const on = (S.follow && S.navAwake) || (typeof D !== "undefined" && D.rec && D.awake);
  const cap = window.Capacitor;
  if(cap?.nativePromise && cap.isNativePlatform?.()){ try{ await cap.nativePromise("KeepAwake", on ? "keepAwake" : "allowSleep", {}); }catch(e){} return; }
  try{ if(on && "wakeLock" in navigator && !wakeLock){ wakeLock = await navigator.wakeLock.request("screen"); wakeLock.addEventListener("release", () => wakeLock = null); }
       if(!on && wakeLock){ await wakeLock.release(); wakeLock = null; } }catch(e){}
}
document.addEventListener("visibilitychange", () => { if(document.visibilityState==="visible") keepAwake(); });
// de stem mag een andere taal spreken dan de app; zelf een stem kiezen kan ook (menu > Navigatie)
const voiceLang = () => S.voiceLang || LANG;
const voicesFor = l => ("speechSynthesis" in window ? speechSynthesis.getVoices() : []).filter(v => (v.lang || "").toLowerCase().replace("_", "-").startsWith(l));
function voiceFor(l){
  const list = voicesFor(l);
  return list.find(v => v.name === S.voiceName) || list.find(v => v.default) || list.find(v => v.localService) || list[0] || null;
}
// Android-app: de WebView kan niet spreken; daar praat de spraakfunctie van Android (plug-in TextToSpeech)
const ANDROID_APP = window.PP_STORE === "android";
const nativeCall = (plugin, method, opts) => window.Capacitor.nativePromise(plugin, method, opts || {});
// iPhone-app: de stem komt uit de app zelf (NavPlugin.swift) en niet uit de webweergave. Die is niet te horen met de telefoon
// op slot of in je zak, en ook niet met de beltoon uit. De app zegt de afslagen zelf, ook op de achtergrond.
const IOS_APP = window.PP_STORE === "ios" && !!window.Capacitor?.nativePromise;
let IOS_VOICE = false;
const voiceNative = (m, o) => IOS_APP ? nativeCall("Nav", m, o).catch(() => null) : Promise.resolve(null);
const voiceOpts = () => ({lang:SPEECH_LANGS[voiceLang()], name:S.voiceName || ""});
const voiceTell = () => voiceNative("voice", {on:!!S.voice, ...voiceOpts()}).then(r => { if(r?.ok) IOS_VOICE = true; });
function hush(){
  if(IOS_VOICE){ voiceNative("hush"); return; }
  if(ANDROID_APP){ nativeCall("TextToSpeech", "stop").catch(() => {}); return; }
  try{ window.speechSynthesis?.cancel?.(); }catch(e){}
}
// delen: de WebView van Android heeft geen navigator.share; dan het deelmenu van Android
if(ANDROID_APP && !navigator.share){
  navigator.share = o => nativeCall("Share", "share", {title:o?.title, text:o?.text, url:o?.url, dialogTitle:o?.title});
}
function say(text, force){
  if(!(force || (S.voice && S.follow))) return;
  if(ANDROID_APP){
    const l = voiceLang();
    nativeCall("TextToSpeech", "stop").catch(() => {}).finally(() =>
      nativeCall("TextToSpeech", "speak", {text:trTo(text, l), lang:SPEECH_LANGS[l], rate:1.0, pitch:1.0, volume:1.0, category:"playback"}).catch(() => {}));
    return;
  }
  if(IOS_VOICE){ voiceNative("speak", {text:trTo(text, voiceLang()), ...voiceOpts()}); return; }
  if(!("speechSynthesis" in window)) return;
  try{ const l = voiceLang(), u = new SpeechSynthesisUtterance(trTo(text, l)); u.lang = SPEECH_LANGS[l]; u.rate = 1.02;
       const v = voiceFor(l); if(v) u.voice = v;
       speechSynthesis.cancel(); speechSynthesis.speak(u); }catch(e){}
}
const stepSay = s => `${uc(s.say)}${s.t!=="w" ? ", " + km(s.len).replace("km","kilometer").replace(" m"," meter") : ""}.`;
function speak(text){
  say(text);
}
// ---- kijkrichting: een lichtbundel aan je stip (zoals in Google Maps) ----
// Het kompas van de telefoon als dat mag; anders (en tijdens het skiën) de rijrichting van de GPS.
const HEAD = {deg:null, t:0, src:null, compass:false};
function headingSet(h, src){
  if(h == null || isNaN(h)) return;
  h = ((h % 360) + 360) % 360;
  // rustig meedraaien: kleine wiebels negeren, grote sprongen via de kortste kant
  if(HEAD.deg != null){ const d = ((h - HEAD.deg) % 360 + 540) % 360 - 180; if(Math.abs(d) < 3 && src === HEAD.src) return; h = HEAD.deg + d * (src === "compass" ? .35 : 1); }
  HEAD.deg = h; HEAD.t = Date.now(); HEAD.src = src;
  const root = document.documentElement;
  root.style.setProperty("--hd", h.toFixed(1) + "deg"); root.classList.add("has-hd");
}
function onOrient(e){
  let h = e.webkitCompassHeading;                                  // iPhone: al ten opzichte van het noorden
  if(h == null && (e.absolute || e.type === "deviceorientationabsolute") && e.alpha != null) h = 360 - e.alpha;   // Android
  if(h == null) return;
  if(e.webkitCompassAccuracy != null && (e.webkitCompassAccuracy < 0 || e.webkitCompassAccuracy > 50)) return;   // kompas nog niet gekalibreerd
  headingSet(h + (screen.orientation?.angle || window.orientation || 0), "compass");
}
function startCompass(){
  if(HEAD.compass || typeof DeviceOrientationEvent === "undefined") return;
  HEAD.compass = true; addEventListener("deviceorientationabsolute", onOrient); addEventListener("deviceorientation", onOrient);
  // iOS vraagt eerst toestemming (alleen na een tik); zonder toestemming komen er geen metingen en blijft de GPS-richting over
  if(typeof DeviceOrientationEvent.requestPermission === "function") DeviceOrientationEvent.requestPermission().catch(() => { HEAD.compass = false; });
}
function headingFromGps(c){
  const fresh = HEAD.src === "compass" && Date.now() - HEAD.t < 3000;
  if(c.speed > 1.5 && c.heading != null && !isNaN(c.heading) && (!fresh || c.speed > 4)) headingSet(c.heading, "gps");
}
function startWatch(){
  startCompass();
  if(S.watch != null) return true;
  if(!("geolocation" in navigator)){ toast("Dit apparaat geeft geen locatie door."); return false; }
  S.watch = navigator.geolocation.watchPosition(onPos, err => {
    // Alleen een geweigerde toestemming stopt de locatie. Even geen ontvangst (gondel, tunnel, binnen) is tijdelijk:
    // de dienst blijft zoeken, en opname en navigatie lopen door zodra er weer een positie is.
    if(err.code === 1){
      toast(window.PP_STORE === "ios" || window.PP_STORE === "android" ? "Locatie geweigerd. Sta locatie toe voor Skipilot in de instellingen van je telefoon." : "Locatie geweigerd. Sta locatie toe in je browserinstellingen.", 4000);
      stopWatch(); return;
    }
    if(Date.now() - (S.gpsWarn || 0) > 90000){ S.gpsWarn = Date.now(); toast("Even geen gps-ontvangst. De app zoekt door.", 3000); }
  }, {enableHighAccuracy:true, maximumAge:3000, timeout:25000});
  $("locBtn").classList.add("on");
  return true;
}
function stopWatch(){
  document.documentElement.classList.remove("has-hd");
  setTimeout(renderSpeedo, 0);
  if(S.watch != null) navigator.geolocation.clearWatch(S.watch);
  S.watch = null; S.pos = null; S.follow = false; keepAwake(false); povApply();
  document.body.classList.remove("following");   // anders blijft het scherm in de navigatie-indeling staan, zonder tabbalk
  $("locBtn").classList.remove("on","follow");
  meMarker?.remove(); meCircle?.remove(); meMarker = meCircle = null;
  update();
}
let firstFix = true;
// alleen een stukje lopen is geen reden voor de waarschuwing "buiten je instellingen": dan staat er hoeveel meter
// hele zinnen met een invulplek ({0}, {1}) vertalen: zo blijft de woordvolgorde per taal goed en valt een zin met vet erin niet in stukken uiteen
const trf = (t, ...v) => tr(t).replace(/\{(\d)\}/g, (m, i) => v[+i] ?? "");
const walkOnly = path => relaxOnlyWalk(path) > 0 && !path.some(x => x.e.t === "r" && overLevel(x.e));
function relaxOnlyWalk(path){
  if(path.some(s => s.rev && s.e.t === "l") && !S.down) return 0;
  return Math.round(path.filter(s => s.e.extra).reduce((t, s) => t + s.e.len, 0) / 10) * 10;
}
const nearArea = () => S.index.map(r => ({r, d:meters(S.pos.lat, S.pos.lon, r[5], r[4])})).sort((a, b) => a.d - b.d)[0];
async function onPos(p){
  const first = !S.pos;
  S.pos = {lat:p.coords.latitude, lon:p.coords.longitude, acc:p.coords.accuracy, alt:p.coords.altitude};
  POV.gps = {heading:p.coords.heading, speed:p.coords.speed};
  headingFromGps(p.coords);
  speedOnPos(p);
  const ll = [S.pos.lat, S.pos.lon];
  if(!meMarker){
    meCircle = L.circle(ll, {radius:S.pos.acc, color:"#1A8CFF", weight:1, fillOpacity:.12, interactive:false}).addTo(map);
    meMarker = L.marker(ll, {icon:L.divIcon({className:"", html:'<div class="me-dot"><i class="me-beam"></i></div>', iconSize:[18,18], iconAnchor:[9,9]}), interactive:false, zIndexOffset:1000}).addTo(map);
  } else { meMarker.setLatLng(ll); meCircle.setLatLng(ll).setRadius(S.pos.acc); }

  // ben je in een ander skigebied? laad dat dan
  const inArea = S.area && S.area.bounds.pad(0.15).contains(ll);
  if(!inArea && S.index.length){
    const near = nearArea();
    // Eén keer per gebied: anders opent elke nieuwe positie het gebied (of het downloadscherm) opnieuw, breekt dat een lopende
    // download af, en kun je niet rustig een ander gebied bekijken.
    S.nearSeen ||= new Set();
    const nk = near && areaKey(near.r[0]);   // een deelgebied opent het hele gebied
    if(near && near.d < 15000 && nk !== S.area?.id && !S.nearSeen.has(nk) && !document.querySelector(".dl-gate")){
      S.nearSeen.add(nk);
      const had = isDownloaded(nk);
      S.openingNear = nk; try{ await openArea(near.r[0], {keepView:true}); } finally { S.openingNear = null; }
      if(had && S.area?.id === nk) toast(`Je bent bij ${near.r[1]}. Kaart geladen.`);
    }
  }
  if(S.area && (S.fromMe || S.follow)){
    const nn = nearestNode(S.pos.lat, S.pos.lon);
    if(S.fromMe && (first || S.from == null)){ S.from = nn.n; update(); }
    // van de route af (en wel in het skigebied): opnieuw plannen vanaf waar je nu bent
    else if(S.follow && S.path && nn.d < 400 && distToRoute() > OFF_ROUTE){
      // met de telefoon op slot kan de iPhone-app de aankomst al gemeld hebben terwijl deze pagina sliep: dan niet opnieuw plannen.
      // En sta je naast je bestemming, dan ben je er; een route van nul meter bestaat niet.
      if(await nativeArrived()) return;
      if(nn.n === S.to && !S.target){ speak("Je bent op je bestemming."); arrived(); return; }
      // pas opnieuw rekenen als je sinds de vorige keer echt verplaatst bent: anders herhaalt dit zich bij elke positie
      const moved = !S.offPos || meters(S.offPos.lat, S.offPos.lon, S.pos.lat, S.pos.lon) > 80;
      if(++S.offCount >= 2 && moved){ S.offPos = {lat:S.pos.lat, lon:S.pos.lon}; dropPassed(); S.fromMe = true; S.from = nn.n; S.offCount = 0; toast("Je bent van de route af. Nieuwe route berekend."); speak("Je bent van de route af. Nieuwe route berekend."); update(); }
    } else S.offCount = 0;
  }
  if(firstFix && !S.follow){ firstFix = false; map.setView(ll, Math.max(map.getZoom(), 15)); }
  if(S.follow) showAt(ll, POV.on ? povZoom() : undefined);
  M3.meAt(S.pos.lat, S.pos.lon);
  updateNav();
  groupOnPos();
  if(!D.nat) diaryAdd(S.pos.lat, S.pos.lon, S.pos.acc, S.pos.alt);   // in de iPhone-app neemt de app zelf op (trackSync)
  coarseCheck(S.pos.acc);
  if(!$("group").hidden) renderGroup();
}
// bij opnieuw plannen: wat je al gehad hebt (de top van je rondje, de gekozen piste, getekende punten) niet nog eens
function dropPassed(){
  const seen = new Set(S.steps.slice(0, S.navIdx).flatMap(s => s.items.map(x => x.to)));
  if(S.via != null && seen.has(S.via)) S.via = null;
  if(S.target && seen.has(S.target.start)){ S.to = S.target.end; S.target = null; }
  while(S.wps.length > 1 && seen.has(wpEnd(S.wps[0]))) S.wps.shift();
}
function distToRoute(){
  if(!S.pos || !S.steps.length) return Infinity;
  const p = [S.pos.lat, S.pos.lon]; let d = Infinity;
  for(const s of S.steps) for(let k = 0; k < s.line.length-1; k++) d = Math.min(d, segDist(p, s.line[k], s.line[k+1]).d);
  return d;
}
// waar op de route ben je: stap, afstand tot het eind van die stap
function navState(){
  if(!S.pos || !S.steps.length) return null;
  const p = [S.pos.lat, S.pos.lon]; let best = null;
  for(let i = S.navIdx; i < Math.min(S.steps.length, S.navIdx + 3); i++){
    const L = S.steps[i].line;
    for(let k = 0; k < L.length-1; k++){
      const r = segDist(p, L[k], L[k+1]);
      if(!best || r.d < best.d - 3) best = {i, k, t:r.t, d:r.d, seg:r.len};
    }
  }
  if(!best || best.d > 300) return null;
  const L = S.steps[best.i].line; let rem = (1 - best.t) * best.seg;
  for(let k = best.k + 1; k < L.length-1; k++) rem += meters(...L[k], ...L[k+1]);
  // vlak bij het eind van een stap: alvast door naar de volgende
  if(rem < 15 && best.i < S.steps.length-1){ best.i++; rem = S.steps[best.i].len; best.k = 0; best.t = 0; }
  S.navIdx = best.i;
  return {i:best.i, rem, off:best.d, k:best.k, t:best.t};
}
// ben je er? Binnen ARRIVE_AT meter van het eind, of (behalve in een lift) vlakbij en al een tijdje stil:
// een liftstation of hut ligt vaak een stukje naast het punt waar de route eindigt. Zelfde regels in NavPlugin.swift.
const ARRIVE_AT = 40, ARRIVE_NEAR = 80, ARRIVE_STILL = 20000;
function atEnd(ns, frac){
  if(ns.i !== S.steps.length - 1){ S.still = null; return false; }
  if(ns.rem < ARRIVE_AT) return true;
  if(ns.rem > ARRIVE_NEAR || frac > .5 || S.steps[ns.i].t === "l"){ S.still = null; return false; }
  if(!S.still || meters(S.still.lat, S.still.lon, S.pos.lat, S.pos.lon) > 15) S.still = {lat:S.pos.lat, lon:S.pos.lon, t:Date.now()};
  return Date.now() - S.still.t >= ARRIVE_STILL;
}
function updateNav(){
  const ban = $("navBanner");
  document.querySelectorAll("ol.steps li.current").forEach(li => li.classList.remove("current"));
  const ns = S.follow ? navState() : null;
  povHeading(ns);
  if(POV.mode === "gl" && S.pos) M3.navCam(S.pos.lat, S.pos.lon, POV.rot, povZoom() - 1.3, S.area?.nodes[nearestNode(S.pos.lat, S.pos.lon).n]?.ele ?? S.pos.alt);
  drawPassed(ns); M3.sync("route");
  if(!ns){ ban.hidden = true; renderDash(null); return; }
  const s = S.steps[ns.i], nx = S.steps[ns.i+1];
  const frac = s.len ? Math.min(1, ns.rem / s.len) : 0;
  const left = s.min * frac + S.steps.slice(ns.i+1).reduce((t, x) => t + x.min, 0);
  ban.hidden = false;
  $("navDist").textContent = km(ns.rem);
  // nieuwe aanwijzing: pijl draait mee en de tekst schuift door; vlak voor de afslag pulseert de pijl
  if(S.navAnimStep !== ns.i){ if(S.navAnimStep != null && !calm()){ ban.classList.remove("nb-change"); void ban.offsetWidth; ban.classList.add("nb-change"); buzz(); } S.navAnimStep = ns.i; }
  ban.classList.toggle("near", ns.rem < 100);
  $("navNow").textContent = nx ? uc(nx.say) : "Je bent er bijna";
  $("navArrow").innerHTML = `<use href="#i-${nx ? nx.icon : "flag"}"/>`;
  const arrive = new Date(Date.now() + left*60000).toLocaleTimeString(LOCALE, {hour:"2-digit", minute:"2-digit", timeZone:areaTz()});
  // in de 3D-weergave staan tijd en aankomst onderin; bovenin dan alleen waar je nu bent
  $("navNext").innerHTML = `${I(s.t==="l" ? "lift" : s.t==="w" ? "walk" : "ski")}<span>${esc(s.title)}${POV.on ? "" : ` · nog ${fmt(left)} · aankomst ${arrive}`}</span>`;
  renderDash(ns, left, arrive);
  // liften gaan bijna dicht
  const nowM = areaMin(), close = toMin(S.liftClose), toGo = close - nowM;
  const liftAhead = S.steps.slice(ns.i).some(x => x.t==="l");
  const nw = $("navWarn");
  if(liftAhead && toGo > 0 && toGo <= 30){
    nw.hidden = false; nw.innerHTML = `${I("clock")}<span>Liften sluiten om ${S.liftClose}, over ${toGo} min</span><small class="nw-src">${tr("volgens jouw instelling")}</small>`;
    const key = new Date().toDateString();
    if(S.closeWarned !== key){ S.closeWarned = key; toast(`De liften sluiten over ${toGo} minuten.`, 4000); speak(`Let op: de liften sluiten over ${toGo} minuten.`); }
  } else nw.hidden = true;
  document.querySelector(`ol.steps li[data-i="${ns.i}"]`)?.classList.add("current");
  // gesproken aanwijzingen
  // in de iPhone-app zegt NavPlugin.swift de afslagen zelf (ook met het scherm uit); dan hier niet nog een keer
  const own = !(IOS_VOICE && liveSig != null);
  if(atEnd(ns, frac)){ if(S.spoken.pre !== ns.i){ S.spoken.pre = ns.i; if(own) speak("Je bent op je bestemming."); arrived(); } }
  else if(S.spoken.step !== ns.i){ S.spoken.step = ns.i; if(own) speak(stepSay(s)); }
  else if(nx && ns.rem < ANNOUNCE_AT && S.spoken.pre !== ns.i){ S.spoken.pre = ns.i; if(own) speak(`Over ${Math.round(ns.rem/10)*10} meter: ${nx.say}.`); }
}
function toggleFollow(end){
  setTimeout(renderSpeedo, 0);
  document.body.classList.toggle("following", !S.follow);
  if(S.follow){ S.follow = false; keepAwake(false); $("locBtn").classList.remove("follow"); if(end !== "arrived") hush(); povApply(); update(); updateNav(); return; }   // geen advertentie na het stoppen: je staat dan vaak nog op de piste
  if(!startWatch()) return;
  S.follow = true; S.spoken = {step:-1, pre:-1}; S.arrivedSig = null; S.still = null;   // dezelfde route nog een keer: ook dan stoppen bij aankomst
  keepAwake(true); $("locBtn").classList.add("follow"); buzz("medium");
  if(!isSide()) setSheet(false);
  povApply();
  if(S.pos) showAt([S.pos.lat, S.pos.lon], POV.on ? povZoom() : Math.max(map.getZoom(), 16));
  else toast("Locatie zoeken…");
  update();
}
// ================= navigatieweergave (3D) =================
// Tijdens het navigeren kantelt de kaart en draait hij mee met je richting, zoals een autonavigatie; onderin staan
// aankomst, reistijd, afstand, wat er daarna komt en de volgende hut op je route.
// De kaart wordt daarvoor groter dan het scherm (anders zie je bij het draaien lege hoeken). Pistes worden dan zonder
// retina-scherpte en met minder marge getekend, anders worden de canvassen te groot voor een iPhone.
const POV = {on:false, mode:"off", rot:0, gps:null, z:17};
const RETINA = L.Browser.retina;
try{ S.pov = localStorage.getItem("pp-pov") !== "0"; }catch(e){ S.pov = true; }
// hoe ver kantelen en hoe groot de kaart moet zijn om het scherm tot bovenin te vullen, bij elke draaiing
function povLayout(){
  const vh = innerHeight, y = Math.round(vh * .62), T = y, B = vh - y, W = innerWidth / 2;
  let best = null;
  for(let deg = 45; deg >= 15; deg -= 5){
    const a = deg * Math.PI / 180, sn = Math.sin(a), cs = Math.cos(a), p = Math.round(Math.max(1000, 1.8 * T));
    if(p * cs - T * sn < 100) continue;
    const yf = T * p / (p * cs - T * sn), xf = W * (p + yf * sn) / p;      // bovenrand van het scherm, op de kaart
    const yn = B * p / (p * cs + B * sn), xn = W * Math.max(0, p - yn * sn) / p;
    best = {tilt:deg, p, y, size:Math.ceil(2.08 * Math.max(Math.hypot(yf, xf), Math.hypot(yn, xn)))};
    if(best.size <= 2800) break;
  }
  return best;
}
// twee manieren: met echte bergen (MapLibre, "gl") of, als dat niet kan of nog laadt, de platte kaart gekanteld ("css")
function povApply(relayout){
  const want = !!(S.follow && S.pov && S.area), root = document.documentElement;
  if(want && M3.supported && !M3.loaded() && !M3.failed) M3.load().then(() => povApply()).catch(() => {});
  const mode = !want ? "off" : M3.supported && M3.loaded() ? "gl" : "css";
  if(mode === POV.mode && !(want && relayout)) return;
  const was = POV.mode; POV.mode = mode; POV.on = want;
  document.body.classList.toggle("nav3d", want); document.body.classList.toggle("gl3d", mode === "gl");
  const css = mode === "css";
  if(css !== (was === "css")){
    L.Browser.retina = css ? false : RETINA;
    for(const r of [canvas, dimR, sunR, svgR]) r.options.padding = css ? .05 : .4;
    map.getRenderer({options:{}}).options.padding = css ? .05 : .1;   // de standaardlaag van Leaflet (o.a. de nauwkeurigheidscirkel)
  }
  for(const h of ["dragging", "touchZoom", "doubleClickZoom", "scrollWheelZoom", "boxZoom", "keyboard"]) map[h]?.[want ? "disable" : "enable"]();
  if(want) map.closePopup();
  ["--pov-size", "--pov-y", "--pov-p", "--pov-tilt", "--pov-rot"].forEach(k => root.style.removeProperty(k));
  if(css){
    const l = povLayout();
    root.style.setProperty("--pov-size", l.size + "px"); root.style.setProperty("--pov-y", l.y + "px");
    root.style.setProperty("--pov-p", l.p + "px"); root.style.setProperty("--pov-tilt", l.tilt + "deg");
    root.style.setProperty("--pov-rot", (-POV.rot).toFixed(1) + "deg");
  } else if(mode === "gl") root.style.setProperty("--pov-y", Math.round(innerHeight * .63) + "px");
  if(mode === "gl"){ if(!M3.open("nav")) return povApply(true); }
  else if(M3.mode === "nav") M3.close();
  $("povMe").hidden = !want;
  map.invalidateSize({pan:false});
  if(S.pos) css ? map.setView([S.pos.lat, S.pos.lon], povZoom(), {animate:false}) : !want && S.follow && showAt([S.pos.lat, S.pos.lon]);
  else if(!want && S.path?.length && !S.follow) fitRoute();
  renderDash(null); updateNav(); renderSpeedo(); apply3d();
}
function setPov(on){
  S.pov = on; try{ localStorage.setItem("pp-pov", on ? "1" : "0"); }catch(e){}
  if(!on && !isSide()) setSheet(false);
  povApply(); update();
}
// dichterbij als je langzaam gaat, verder vooruit kijken als je hard gaat
function povZoom(){
  const v = typeof SPD !== "undefined" ? SPD.kmh || 0 : 0;
  if(v > 30) POV.z = 16; else if(v < 15) POV.z = 17;
  return POV.z;
}
// punt m meter verder langs de route
function aheadOn(ns, m){
  let i = ns.i, L = S.steps[i].line, k = Math.min(ns.k || 0, L.length - 2);
  let p = [L[k][0] + (L[k+1][0] - L[k][0]) * (ns.t || 0), L[k][1] + (L[k+1][1] - L[k][1]) * (ns.t || 0)];
  const from = p;
  for(let guard = 0; guard < 5000; guard++){
    if(k + 1 >= L.length){ if(++i >= S.steps.length) break; L = S.steps[i].line; k = 0; continue; }
    const q = L[k+1], d = meters(...p, ...q);
    if(d >= m){ const f = d ? m / d : 0; p = [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f]; break; }
    m -= d; p = q; k++;
  }
  return [from, p];
}
// kijkrichting: langs de route vooruit; van de route af (of zonder route) de richting van de GPS
function povHeading(ns){
  if(!POV.on) return;
  let h = null;
  if(ns && ns.off < 40){ const [a, b] = aheadOn(ns, 40); if(meters(...a, ...b) > 5) h = bearing(a, b); }
  const g = POV.gps;
  if(h == null && g && g.speed > 1.5 && g.heading != null && !isNaN(g.heading)) h = g.heading;
  if(h == null) return;
  const d = ((h - POV.rot) % 360 + 540) % 360 - 180;
  if(Math.abs(d) < 4) return;    // niet bij elk wiebeltje draaien
  POV.rot += d;
  document.documentElement.style.setProperty("--pov-rot", (-POV.rot).toFixed(1) + "deg");
}
// eerste plek om te eten die op de rest van je route ligt
function hutAhead(ns){
  const A = S.area; if(!A?.huts?.length) return null;
  const byNode = new Map();
  for(const h of A.huts) if(isFood(h) && h.node != null && !byNode.has(h.node)) byNode.set(h.node, h);
  if(!byNode.size) return null;
  let d = -(S.steps[ns.i].len - ns.rem);
  for(let j = ns.i; j < S.steps.length; j++) for(const it of S.steps[j].items){
    d += it.e.len;
    if(d > 15000) return null;
    if(d >= 0 && byNode.has(it.to)) return {h:byNode.get(it.to), d};
  }
  return null;
}
function stepBadge(st){
  if(st.t === "l") return `<span class="nd-badge lift">${liftIc(st.e.kind)}</span>`;
  if(st.t === "w") return `<span class="nd-badge walk">${I("walk")}</span>`;
  return `<span class="nd-badge${isDark(st.e.diff) ? " dark" : ""}" style="background:${st.color}">${esc(st.e.ref) || I("ski")}</span>`;
}
function renderDash(ns, left, arrive){
  const dash = $("navDash");
  dash.hidden = !POV.on;
  if(!POV.on) return;
  if(!ns){
    $("ndEta").textContent = $("ndLeft").textContent = $("ndKm").textContent = "–";
    $("ndNext").innerHTML = ""; $("ndHut").hidden = true;
  } else {
    const rest = ns.rem + S.steps.slice(ns.i + 1).reduce((t, x) => t + x.len, 0);
    $("ndEta").textContent = arrive; $("ndLeft").textContent = fmt(left); $("ndKm").textContent = km(rest);
    const total = S.steps.reduce((t, x) => t + x.len, 0); $("ndProg").style.width = (total ? Math.max(2, Math.min(100, 100 * (1 - rest / total))) : 0) + "%";
    // wat er na de volgende aanwijzing komt (die staat al groot bovenin)
    let at = ns.rem + (S.steps[ns.i + 1]?.len || 0);
    const later = S.steps.slice(ns.i + 2, ns.i + 4).map(st => { const li = `<li>${stepBadge(st)}<span class="nd-t">${esc(st.title)}</span><small><span>over</span> ${km(at)}</small></li>`; at += st.len; return li; });
    $("ndNext").innerHTML = later.length ? `<li class="nd-lbl">Daarna</li>${later.join("")}` : "";
    const ha = hutAhead(ns), hb = $("ndHut");
    hb.hidden = !ha;
    if(ha){ const k = HUT_KIND[ha.h.kind] || HUT_KIND.r;
      hb.innerHTML = `<span class="hut hut-${ha.h.kind}">${I(k[1])}</span><span class="nd-t"><small>Volgende hut op je route</small><b>${esc(ha.h.name || k[0])}</b></span><small><span>over</span> ${km(ha.d)}</small>`; }
  }
  document.documentElement.style.setProperty("--dash-h", dash.offsetHeight + "px");
}
$("ndStop").onclick = () => { if(S.follow) toggleFollow(); };
$("ndFlat").onclick = () => setPov(false);
// ================= 3D-kaart (bergen) =================
// Knop 3D: de kaart met echte hoogtes, om rond te kijken. Plannen werkt gewoon (tikken op pistes, liften, hutten);
// route tekenen gaat op de platte kaart. Tijdens het navigeren neemt de navigatieweergave het over.
// de 3D-bibliotheek alvast laden als de app even niets doet, zodat de 3D-knop meteen werkt
function prefetch3d(){
  if(!M3.supported || M3.failed || M3.loaded()) return;
  const go = () => M3.load().catch(() => {});
  (window.requestIdleCallback || (f => setTimeout(f, 1500)))(go, {timeout:6000});
  PPterrain.warm?.();
}
function apply3d(){
  const want = !!(S.t3d && M3.supported && !M3.failed && !POV.on && !S.draw);
  $("threeBtn").hidden = !M3.supported || M3.failed;
  $("threeBtn").classList.toggle("on", !!S.t3d && !M3.failed);
  $("threeBtn").setAttribute("aria-pressed", String(!!S.t3d));
  if(!want){ document.querySelector(".rp-bar")?.remove(); document.body.classList.remove("rp-on"); if(M3.mode === "view") M3.close(); return; }
  if(M3.mode === "view") return;
  if(M3.loaded()){ M3.open("view"); if(S.pos) M3.meAt(S.pos.lat, S.pos.lon); if(S.path?.length) tipOnce("fly", "Met Vlieg door de route zie je je hele route vooraf in 3D."); return; }
  document.body.classList.add("m3-loading");
  M3.load().then(() => { document.body.classList.remove("m3-loading"); apply3d(); })
    .catch(() => { document.body.classList.remove("m3-loading"); toast("De 3D-kaart kon niet laden. Probeer het later opnieuw."); S.t3d = false; save(); apply3d(); });
}
function popOpen(){ return M3.mode === "view"; }
// popups op de 3D-kaart als die open is, anders op de platte kaart
function openPop(latlng, div, opt){
  if(popOpen()) return M3.popup(latlng, div);
  return L.popup(opt).setLatLng(latlng).setContent(div).openOn(map);
}
// tikken op de 3D-kaart: zelfde keuzes als op de platte kaart, met afstanden in meters in plaats van pixels
function pick3d(lat, lon, edge, px){
  if(!S.area) return;
  if(S.pickHome){ setHome(lat, lon, S.pickHome); return; }
  if(S.meetPick){ sendMeet(lat, lon); return; }
  const nn = nearestNode(lat, lon);   // px = meters per pixel op de 3D-kaart
  if(edge != null && !(nn.d <= 14 * px && isStation(nn.n))) return edgePopup(edge, [lat, lon], nn.n);   // de piste gaat voor, behalve op een liftstation
  if(nn.d > 36 * px){ toast("Tik op een piste, een lift of een liftstation."); return; }
  if(S.pick==="from"){ S.from = nn.n; S.fromMe = false; S.pick = "to"; } else { S.to = nn.n; S.target = null; S.via = null; S.pick = "from"; S.planBy = null; S.wps = []; }
  update();
}
$("threeBtn").onclick = () => { S.t3d = !S.t3d; save(); apply3d(); };
$("ovBtn").onclick = () => M3.overview();
map.on("moveend", () => M3.followLeaflet());

// ================= iPhone: navigatie op het toegangsscherm en Siri =================
// Bij het starten van de navigatie gaan de stappen naar NavPlugin.swift; die houdt ook met de telefoon op slot
// de volgende afslag bij op het toegangsscherm en in het Dynamic Island (Live Activity).
const navNative = (m, o = {}) => {
  const cap = window.Capacitor;
  if(window.PP_STORE !== "ios" || !cap?.nativePromise) return Promise.resolve(null);
  return cap.nativePromise("Nav", m, o).catch(() => null);
};
const SF_ICON = {straight:"arrow.up", right:"arrow.turn.up.right", left:"arrow.turn.up.left", sright:"arrow.up.right", sleft:"arrow.up.left",
  lift:"cablecar", walk:"figure.walk", flag:"flag.checkered", ski:"figure.skiing.downhill"};
// Apple Watch: instellingen van de trilsignalen (de signalen zelf staan in SkipilotWatchApp.swift)
const WATCH = {pre:true, strong:false, bg:true};
try{ Object.assign(WATCH, JSON.parse(localStorage.getItem("pp-watch") || "{}")); }catch(e){}
const watchSave = () => { try{ localStorage.setItem("pp-watch", JSON.stringify(WATCH)); }catch(e){} };
let liveSig = null;
function navLive(){
  if(!S.follow || !S.steps.length){ if(liveSig){ liveSig = null; navNative("stop"); } return; }
  const sig = S.sig + "|" + voiceLang();
  if(liveSig === sig) return;    // dezelfde route: de plug-in rekent zelf verder
  liveSig = sig;
  const vl = voiceLang();
  const steps = S.steps.map((s, i) => {
    const nx = S.steps[i+1];
    return {line:s.line.map(p => [+p[0].toFixed(6), +p[1].toFixed(6)]), title:tr(s.title), min:s.min, len:s.len, t:s.t,
      next:nx ? uc(tr(nx.say)) : tr("Je bent er bijna"), icon:SF_ICON[nx ? nx.icon : "flag"] || "arrow.up",
      badge:s.t === "r" ? s.e.ref || "" : "", color:s.t === "r" ? s.color : "#14202B",
      // wat de stem zegt, al in de taal van de stem; 99990 vervangt de app door de afstand van dat moment
      say:trTo(stepSay(s), vl), pre:nx ? trTo(`Over 99990 meter: ${nx.say}.`, vl) : ""};
  });
  navNative("start", {steps, sig, voice:{on:!!S.voice, ...voiceOpts()}, announce:ANNOUNCE_AT, arrive:trTo("Je bent op je bestemming.", vl), dest:tr(S.to != null ? nodeLabel(S.to) : ""), lang:LANG, tap:S.watchTap, pre:WATCH.pre, strong:WATCH.strong, bg:WATCH.bg});
}

// Apple Watch: weer en lifttijden, je groep en de noodgegevens. De Watch rekent niets zelf; hij toont wat hier wordt samengesteld.
// Geen lege waarden (null) meesturen: de koppeling met de Watch weigert die.
const WLINK = {sig:"", paired:null, chk:0, closeKey:""};
function watchState(){
  const A = S.area, st = {lang:LANG};
  const w = A && S.wx && S.wx.area === A.id ? S.wx : null, wx = {};
  if(A){
    const toGo = toMin(S.liftClose) - areaMin();
    Object.assign(wx, {area:tr(A.row[1]), close:S.liftClose, closeAt:Math.floor(Date.now() / 60000) * 60 + toGo * 60});
    if(w){
      const num = (k, v) => { if(v != null && isFinite(v)) wx[k] = Math.round(v); };
      num("top", w.c?.temperature_2m); num("dal", w.cd?.temperature_2m); num("wind", w.c?.wind_speed_10m); num("snow", w.next24); num("depth", w.depth);
      wx.txt = tr(w.txt || "");
    }
  }
  st.wx = wx;
  const group = {};
  if(G.code){
    const me = S.pos ? [S.pos.lat, S.pos.lon] : null;
    group.members = [...G.members.values()].map(m => {
      const o = {name:m.name || "?", seen:Math.round((m.seen || 0) / 1000)};
      if(me && m.lat != null && isFinite(m.lat)){ o.dist = Math.round(meters(me[0], me[1], m.lat, m.lon) / 10) * 10; o.brg = Math.round(((bearing(me, [m.lat, m.lon]) % 360) + 360) % 360 / 5) * 5; }
      return o;
    }).sort((a, b) => (a.dist ?? 1e9) - (b.dist ?? 1e9) || a.name.localeCompare(b.name)).slice(0, 6);
  }
  st.group = group;
  const near = S.pos ? nearestPlace() : null, cc = near && near.d < 1000 ? near.cc : A?.row[2];
  const sos = {num:EMERGENCY[cc] || "112"};
  if(S.pos){
    Object.assign(sos, {lat:+S.pos.lat.toFixed(5), lon:+S.pos.lon.toFixed(5), place:near ? tr(near.txt) : ""});
    if(isFinite(S.pos.acc)) sos.acc = Math.round(S.pos.acc);
    const alt = sosAlt(); if(alt != null && isFinite(alt)) sos.alt = Math.round(alt);
  }
  st.sos = sos;
  return st;
}
// tap: een trilsignaal dat de Watch erbij moet geven ("lastlift", "group")
async function watchPush(tap){
  if(window.PP_STORE !== "ios") return;
  const now = Date.now();
  if(!tap && WLINK.paired === false && now - WLINK.chk < 300000) return;   // geen Watch: af en toe opnieuw kijken
  const st = watchState(), sig = JSON.stringify(st);
  if(!tap && sig === WLINK.sig) return;
  WLINK.sig = sig; WLINK.chk = now;
  const r = await navNative("watch", tap && S.watchTap ? {state:st, tap} : {state:st});
  if(r) WLINK.paired = !!r.paired;
}
function watchTick(){
  if(window.PP_STORE !== "ios") return;
  // laatste lift nadert: één keer per dag, en alleen als je op de berg bezig bent (navigeren of opnemen)
  const toGo = S.area ? toMin(S.liftClose) - areaMin() : -1, key = S.area ? S.area.id + new Date().toDateString() : "";
  const warn = toGo > 0 && toGo <= 30 && (S.follow || D.rec) && WLINK.closeKey !== key;
  if(warn) WLINK.closeKey = key;
  watchPush(warn ? "lastlift" : null);
}
setInterval(watchTick, 20000);

// De iPhone-app rekent met het scherm uit zelf verder en stopt ook zelf bij aankomst; hier de rest afmaken.
async function nativeArrived(r){
  if(!S.follow || !liveSig) return false;
  if(!r){ r = await navNative("pending"); if(r?.action) runAction(r.action); }
  if(!r?.arrived || r.arrived !== liveSig) return false;
  arrived(); return true;
}
addEventListener("pparrived", () => nativeArrived());

// "Navigeer naar piste 12 met Skipilot": Siri kent alleen namen die de app vooraf doorgeeft. Per skigebied gaat daarom de lijst
// met pistes (nummer en naam apart, want je zegt het een of het ander), liften en hutten naar Shortcuts.swift.
// De nummers 1 tot en met 60 kent Siri altijd al, ook als de app nog nooit open was (Shortcuts.swift); die gaan hier niet mee.
// De eerste 90 namen herkent Siri meteen in de zin; de rest als Siri vraagt waar je heen wilt.
let siriSig = "";
function siriPlaces(A){
  const run = new Map(), lift = new Map(), hut = new Map();
  const add = (m, k, v, n, len) => { const id = [A.id, k, v].join("|"), o = m.get(id); if(o) o.len += len; else m.set(id, {id, k, n, len}); };
  for(const e of A.edges){
    if(e.t === "r"){ if(e.ref && !/^([1-9]|[1-5]\d|60)$/.test(e.ref)) add(run, "r", e.ref, `${tr("Piste")} ${e.ref}`, e.len); if(e.name && e.name !== e.ref) add(run, "n", e.name, e.name, e.len); }
    else if(e.t === "l" && (e.name || e.ref)) add(lift, "l", e.name || e.ref, e.name || `${tr("Lift")} ${e.ref}`, e.len);
  }
  for(const h of A.huts || []) if(h.name && isFood(h)) add(hut, "h", h.name, h.name, 1);
  const [r, l, h] = [run, lift, hut].map(m => [...m.values()].sort((a, b) => b.len - a.len));
  return [...r.splice(0, 35), ...l.splice(0, 40), ...h.splice(0, 15), ...r, ...l, ...h].map(({id, k, n}) => ({id, k:k === "n" ? "r" : k, n}));
}
function siriPush(){
  const A = S.area; if(window.PP_STORE !== "ios" || !A?.edges) return;
  const items = siriPlaces(A), sig = [A.id, LANG, items.length].join("|");
  if(sig === siriSig) return; siriSig = sig;
  navNative("places", {lang:LANG, area:tr(A.row[1]), items});
}
// doel uit de opdracht: het begin van de piste, het instapstation van de lift, of de hut. Komt een naam vaker voor (in grote
// gebieden is er meer dan één piste 1), dan de dichtstbijzijnde die je kunt bereiken.
function siriTarget(kind, v, from){
  const A = S.area, c = new Map();
  if(kind === "q"){ const b = siriSearch(v); return b ? siriTarget(b[0], b[1], from) : null; }
  if(kind === "h"){ for(const h of A.huts || []) if(h.name === v) c.set(h.node, h.name); }
  else for(const e of A.edges){
    if(kind === "l" ? e.t !== "l" || (e.name || e.ref) !== v : e.t !== "r" || (kind === "r" ? e.ref : e.name) !== v) continue;
    const ch = chainFrom(e.i); if(!c.has(ch.start)) c.set(ch.start, ch.label);
  }
  if(!c.size) return null;
  const reach = reachFrom(from), best = [...c].sort((a, b) => (reach[a[0]] ?? Infinity) - (reach[b[0]] ?? Infinity) || 0)[0];
  return {node:best[0], label:best[1]};
}

// Siri kende de naam niet (nog nooit geopend, of een nieuw skigebied): dan komt hier binnen wat je zei. Zoeken met dezelfde regels
// als PlaceQuery in Shortcuts.swift: zonder accenten, spaties en woorden als "piste", een kleine verspreking mag, een nummer moet kloppen.
const SAY_RUN = ["piste", "pistes", "run", "slope", "abfahrt", "pista", "afdaling"], SAY_LIFT = ["lift", "skilift", "stoeltjeslift", "gondel"];
const SAY_SKIP = new Set([...SAY_RUN, ...SAY_LIFT, "de", "het", "naar", "nummer", "the", "to", "number", "die", "der", "zur", "zum", "la", "le", "numero", "hut", "restaurant"]);
function editDist(x, y){
  let row = Array.from({length:y.length + 1}, (_, j) => j);
  for(let i = 1; i <= x.length; i++){ const nw = [i]; for(let j = 1; j <= y.length; j++) nw[j] = Math.min(row[j] + 1, nw[j-1] + 1, row[j-1] + (x[i-1] === y[j-1] ? 0 : 1)); row = nw; }
  return row[y.length];
}
function siriSearch(said){
  const A = S.area, words = s => norm(String(s)).split(/[^\p{L}\p{N}]+/u).filter(Boolean), core = w => { const c = w.filter(x => !SAY_SKIP.has(x)); return (c.length ? c : w).join(""); };
  const w = words(said), q = core(w); if(!q) return null;
  const run = w.some(x => SAY_RUN.includes(x)), lift = w.some(x => SAY_LIFT.includes(x)), num = /^\d/.test(q), seen = new Set(); let best = null;
  const test = (k, v) => {
    if(!v || seen.has(k + "|" + v)) return; seen.add(k + "|" + v);
    const t = core(words(v)); let sc = 0;
    if(t === q) sc = 1;
    else if(num || !t) return;
    else if(q.length >= 3 && t.includes(q)) sc = .7 + .2 * q.length / t.length;
    else if(q.length >= 4){ const r = 1 - editDist(q, t) / Math.max(q.length, t.length); if(r >= .7) sc = r * .85; }
    if(!sc) return;
    if((run && (k === "r" || k === "n")) || (lift && k === "l")) sc += .1;
    if(!best || sc > best[2]) best = [k, v, sc];
  };
  for(const e of A.edges){ if(e.t === "r"){ test("r", e.ref); test("n", e.name); } else if(e.t === "l") test("l", e.name || e.ref); }
  for(const h of A.huts || []) test("h", h.name);
  return best;
}

// Een opdracht kan komen terwijl de app dicht was, nog nooit open is geweest, of een ander gebied open heeft dan waar je bent.
// Dan eerst de welkomstschermen, je locatie en het skigebied; na vijf minuten vervalt de opdracht, zodat er niet later ineens iets begint.
const ACTION_MAX = 5 * 60000;
const until = async (ok, end) => { while(!ok()){ if(Date.now() > end) return false; await new Promise(r => setTimeout(r, 300)); } return true; };
async function actionReady(end){
  const fresh = !S.area, onb = () => !FIRST_RUN || !!localStorage.getItem("pp-onboarded");
  if(!await until(onb, end)) return false;
  if(!startWatch()) return false;
  await until(() => S.pos || S.watch == null, Math.min(end, Date.now() + (fresh ? 60000 : 20000)));   // bij de eerste keer vraagt de telefoon nog om toestemming
  if(!S.pos){ if(S.watch != null) toast("Locatie niet gevonden. Probeer het buiten opnieuw.", 3500); return false; }
  const here = () => S.area?.bounds.pad(.15).contains([S.pos.lat, S.pos.lon]);
  if(!here()){
    const near = nearArea(), id = near && near.d < 15000 ? areaKey(near.r[0]) : null;
    if(id && id !== S.area?.id){
      (S.nearSeen ||= new Set()).add(id); closePicker();
      // openArea wacht op het downloadscherm; koos je daar iets anders, dan vervalt de opdracht
      if(S.openingNear !== id) await openArea(near.r[0]);
      else await until(() => S.openingNear !== id, end);
      if(S.area?.id !== id || Date.now() > end) return false;
    } else if(!S.area){ toast("Je bent niet in de buurt van een skigebied.", 3500); return false; }
  }
  return true;
}

// Siri-opdrachten (Shortcuts.swift): de app wordt geopend en vraagt hier welke opdracht er klaarstaat
let actionBusy = false, booted = false;   // tijdens het opstarten is er nog geen gebied: dan blijft de opdracht klaarstaan
async function pollAction(){
  if(actionBusy || !booted) return;
  const r = await navNative("pending");
  await nativeArrived(r);
  if(r?.action && !((r.age || 0) * 1000 > ACTION_MAX)) runAction(r.action, r.age);
}
async function runAction(a, age = 0){
  if(a === "stop"){ if(S.follow) toggleFollow(); return; }
  if(a === "rec"){ if(!D.rec){ startRec(); toast(tr("Skidag gestart. Veel plezier!")); } return; }
  if(a === "recstop"){ if(D.rec) stopRec(); return; }
  actionBusy = true;
  try{
    const go = a.startsWith("go|") ? a.split("|").slice(1) : null;   // go|gebied|soort|naam
    if(!await actionReady(Date.now() + ACTION_MAX - age * 1000)) return;
    S.fromMe = true;
    if(go){
      const from = nearestNode(S.pos.lat, S.pos.lon).n, name = go.slice(2).join("|");
      if((go[1] === "h" || go[1] === "q") && !S.area.huts) await until(() => S.area.huts, Date.now() + 4000);   // hutten laden na de kaart
      // * = het gebied waar je bent; een naam uit een ander gebied zoeken we hier ook gewoon op
      const d = (go[0] === "*" || go[0] === S.area.id ? siriTarget(go[1], name, from) : null) || (go[1] === "r" ? null : siriTarget("q", name, from));
      if(!d){ toast("Deze bestemming staat niet in dit skigebied.", 3500); return; }
      if(d.node === from){ if(S.follow) toggleFollow(); toast("Je bent er al."); speak("Je bent er al."); return; }
      S.from = from; S.to = d.node; S.via = null; S.target = null; S.wps = []; S.lunch = null; S.planBy = null; S.pick = "from";
      update(); fitRoute();
      if(!S.path?.length){ if(S.follow) toggleFollow(); speak("Hier is geen route naartoe gevonden."); toast("Hier is geen route naartoe gevonden.", 3500); return; }
      toast(`Naar ${d.label}.`, 3000);
    }
    else if(a === "valley") toValley(false);
    else if(a === "home") goHome();
    else if(a === "hut"){
      const from = nearestNode(S.pos.lat, S.pos.lon).n, reach = reachFrom(from);
      const h = (S.area.huts || []).filter(x => isFood(x) && reach[x.node] < Infinity && x.node !== from).sort((x, y) => reach[x.node] - reach[y.node])[0];
      if(!h){ toast("Geen hut gevonden die je vanaf hier kunt bereiken."); return; }
      S.from = from; S.to = h.node; S.via = null; S.target = null; S.wps = []; S.planBy = null; S.pick = "from";
      update(); fitRoute(); toast(`Naar ${h.name || "de dichtstbijzijnde hut"}.`, 3000);
    }
    if(S.path?.length && !S.follow) toggleFollow();
  } finally { actionBusy = false; setTimeout(pollAction, 0); }   // intussen nog een opdracht gegeven?
}
document.addEventListener("visibilitychange", () => { if(document.visibilityState === "visible") pollAction(); });
addEventListener("ppaction", pollAction);

$("locBtn").onclick = () => {
  startCompass();
  if(S.watch == null){ startWatch(); toast("Locatie zoeken…"); return; }
  if(S.pos) showAt([S.pos.lat, S.pos.lon], Math.max(map.getZoom(), 15));
};
$("fromMe").onclick = () => {
  if(S.fromMe){ S.fromMe = false; update(); return; }
  S.fromMe = true; S.pick = "to";
  if(S.via!=null && S.to===S.from){ S.to = S.via; S.via = null; }
  if(startWatch() && S.pos && S.area){ S.from = nearestNode(S.pos.lat, S.pos.lon).n; }
  else toast("Locatie zoeken…");
  update();
};

// ================= paneel =================
const sheet = $("sheet");
const sheetPeek = () => { if(peekRaf){ cancelAnimationFrame(peekRaf); peekRaf = 0; setPeekNow(); } return parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--sheet-peek")) || 170; };
// drie standen: open, half (de samenvatting) en klein (alleen de greep en de eerste regel, meer ruimte voor de kaart)
let sheetMini = false;
try{ sheetMini = localStorage.getItem("pp-sheet-mini") === "1"; }catch(e){}
// meten kost een volledige herberekening van de opmaak: één keer per beeld, na alle wijzigingen
let peekRaf = 0;
function setPeek(){ if(!peekRaf) peekRaf = requestAnimationFrame(() => { peekRaf = 0; setPeekNow(); }); }
function setPeekNow(){
  const pk = $("peek"), first = pk.firstElementChild, mini = sheetMini && !isSide();
  // lege toestand: in rust alleen de titel en de hoofdknop, zodat de kaart de ruimte krijgt
  const main = pk.querySelector(".pe-main");
  const h = mini ? $("handle").offsetHeight + 4 + (first ? first.offsetHeight : 0) + 12
             : (main ? main.offsetHeight + 4 : pk.offsetHeight) + 26 + 14;
  document.documentElement.style.setProperty("--sheet-peek", (mini ? Math.max(44, Math.min(h, 110)) : Math.max(main ? 84 : 110, Math.min(h, 260))) + "px");
  sheet.classList.toggle("mini", mini);
}
function setMini(on){
  sheetMini = on; try{ localStorage.setItem("pp-sheet-mini", on ? "1" : "0"); }catch(e){}
  setPeek();
}
function setSheet(open){ if(open) ensureDetail(); const was = sheet.classList.contains("open"); sheet.classList.toggle("open", open);
  // liggend verandert de vrije kaartruimte als de lade open of dicht gaat: route of gebied opnieuw in beeld
  if(isLand() && was !== open && !S.follow && typeof map !== "undefined") setTimeout(() => { if(S.path?.length) fitRoute(); else if(S.area && !userMoved) fitArea(true); }, 260); }
SIDE_MQ.addEventListener?.("change", () => ensureDetail());
(() => {   // veeggebaar op de greep
  const h = $("handle"); let y0 = null, moved = false, base = 0, lastY = 0, lastT = 0, vel = 0;
  h.addEventListener("pointerdown", e => { y0 = lastY = e.clientY; lastT = performance.now(); vel = 0; moved = false; ensureDetail(); base = sheet.getBoundingClientRect().top; h.setPointerCapture(e.pointerId); sheet.classList.add("dragging"); });
  h.addEventListener("pointermove", e => { if(y0==null) return; const dy = e.clientY - y0; if(Math.abs(dy) > 5) moved = true;
    const now = performance.now(); if(now > lastT){ vel = .7 * vel + .3 * (e.clientY - lastY) / (now - lastT); lastY = e.clientY; lastT = now; }
    // boven de hoogste stand: rubberband
    if(moved){ const full = window.innerHeight - sheet.offsetHeight; let top = base + dy; if(top < full) top = full - Math.sqrt(full - top) * 3; sheet.style.transform = `translateY(${top - full}px)`; } });
  const end = e => { if(y0==null) return; sheet.classList.remove("dragging"); sheet.style.transform = "";
    const dy = e.clientY - y0; y0 = null;
    const open = sheet.classList.contains("open"), fast = Math.abs(vel) > .55;
    if(!moved){ if(open) setSheet(false); else if(sheetMini) setMini(false); else setSheet(true); buzz("select"); return; }
    // snel vegen kiest de volgende stand in die richting, anders telt de afstand
    const up = fast ? vel < 0 : dy < 0;
    if(up){ if(sheetMini && !open && (fast ? false : dy > -220)) setMini(false); else setSheet(true); }
    else if(open){ if(fast && vel > 1.6 && !sheetMini) { setSheet(false); setMini(true); } else setSheet(false); }
    else if(!sheetMini) setMini(true);
    buzz("select"); };
  h.addEventListener("pointerup", end); h.addEventListener("pointercancel", end);
})();

// ================= invoer =================
function placeInput(inp, key){
  inp.addEventListener("change", () => {
    const A = S.area; if(!A) return;
    const raw = inp.value.trim(), v = norm(raw); if(!v) return;
    if(key==="to"){
      for(const [s, ei] of A.skiNames) if(norm(s)===v || norm(tr(s))===v){ S.target = chainFrom(ei); S.via = null; inp.blur(); update(); fitRoute(); return; }
    }
    let hit = null;
    for(const [s, n] of A.names){ const k = norm(s), kt = norm(tr(s)); if(k===v || kt===v){ hit = n; break; } if(hit==null && (k.includes(v) || kt.includes(v))) hit = n; }
    if(hit==null && key==="to") for(const [s, ei] of A.skiNames) if(norm(s).includes(v) || norm(tr(s)).includes(v)){ S.target = chainFrom(ei); S.via = null; inp.blur(); update(); fitRoute(); return; }
    if(hit==null){ toast(`Geen punt gevonden voor "${raw}".`); return; }
    S[key] = hit; if(key==="to"){ S.planBy = null; S.wps = []; }
    if(key==="from") S.fromMe = false; else { S.target = null; S.via = null; }
    inp.blur(); update();
  });
  inp.addEventListener("focus", () => { inp.select(); if(!isSide()) setSheet(true); });
}
placeInput($("from"), "from"); placeInput($("to"), "to");
$("toClear").onclick = clearRoute;
$("swap").onclick = () => {
  if(S.target){ S.from = S.target.end; S.to = S.target.start; S.target = null; }
  else if(S.via!=null && S.to===S.from){ /* rondje: omdraaien verandert niets */ }
  else [S.from, S.to] = [S.to, S.from];
  S.fromMe = false; update();
};
$("areaBtn").onclick = openPicker;
$("pickerClose").onclick = closePicker;
document.addEventListener("keydown", e => { if(e.key==="Escape"){ closePicker(); $("layerMenu").hidden = true; } });
$("q").addEventListener("input", e => { S.q = e.target.value; renderAreas(); });
$("nearBtn").onclick = () => {
  S.nearSort = true;
  if(S.pos) return renderAreas();
  if(startWatch()){ toast("Locatie zoeken…"); const t = setInterval(() => { if(S.pos){ clearInterval(t); renderAreas(); } }, 500); setTimeout(() => clearInterval(t), 30000); }
};
$("layersBtn").onclick = e => { e.stopPropagation(); $("layerMenu").hidden = !$("layerMenu").hidden; if(!$("layerMenu").hidden) renderHutInfo(); };
document.addEventListener("click", e => { if(!e.target.closest("#layerMenu,#layersBtn")) $("layerMenu").hidden = true; });
document.querySelectorAll("input[name=base]").forEach(r => r.onchange = () => { S.base = r.value; applyBase(); });
$("showPistes").onchange = e => { S.pistes = e.target.checked; applyBase(); };
$("showLabels").onchange = e => { S.labels = e.target.checked; applyBase(); };
$("showNums").onchange = e => { S.nums = e.target.checked; applyBase(); };
$("showPeaks").onchange = e => { S.peaksOn = e.target.checked; save(); drawPeaks(); M3.sync("peaks"); };
$("showHuts").onchange = e => {
  S.hutsOn = e.target.checked; save(); drawHuts(); renderHutInfo();
  const A = S.area; if(!S.hutsOn || !A) return;
  // laten weten waarom je (nog) niets ziet
  if(A.hutState === "error" || A.hutState === "offline"){ A.hutTry = 0; loadHuts(true); }
  else if(A.hutState === "ok" && A.huts.length && map.getZoom() < 13) toast("Zoom verder in om de hutten en restaurants te zien.");
};
$("showHuts").checked = S.hutsOn;
document.querySelectorAll("#level button").forEach(b => b.onclick = () => { S.level = +b.dataset.v; update(); });
document.querySelectorAll("#mode button").forEach(b => b.onclick = () => { S.mode = b.dataset.v; update(); });
document.querySelectorAll("#gear button").forEach(b => b.onclick = () => { S.board = b.dataset.v === "board"; update(); });
$("free").onchange = e => { S.free = e.target.checked; update(); };
$("down").onchange = e => { S.down = e.target.checked; update(); };
function setVoice(on, from){
  S.voice = on; if(!on) hush(); save(); syncVoice(); voiceTell();
  if(from === "nav"){ toast(on ? "Gesproken aanwijzingen aan." : "Gesproken aanwijzingen uit."); if(on) say("Gesproken aanwijzingen aan.", true); }
}
function syncVoice(){
  $("voice").checked = S.voice; $("voiceOpts").hidden = !S.voice;
  const b = $("navVoice"), lab = S.voice ? "Gesproken aanwijzingen uitzetten" : "Gesproken aanwijzingen aanzetten";
  b.setAttribute("aria-pressed", String(S.voice)); b.setAttribute("aria-label", lab); b.title = lab;
  b.querySelector("use").setAttribute("href", S.voice ? "#i-sound" : "#i-mute");
  $("voiceLangSel").value = S.voiceLang || "";
  fillVoices();
}
// de stemmen van het toestel in de gekozen taal; op iOS en Android komen ze soms pas na een tel binnen
function fillVoices(){
  const sel = $("voicePick"), list = voicesFor(voiceLang());
  const cur = voiceFor(voiceLang());
  sel.innerHTML = list.length
    ? list.map(v => `<option value="${esc(v.name)}"${cur && v.name === cur.name ? " selected" : ""}>${esc(v.name.replace(/\s*\(.*\)$/, ""))}${v.localService === false ? " (online)" : ""}</option>`).join("")
    : `<option value="">${esc(tr("Standaardstem van je toestel"))}</option>`;
  sel.disabled = !list.length;
}
if("speechSynthesis" in window) speechSynthesis.addEventListener?.("voiceschanged", fillVoices);
$("voice").onchange = e => setVoice(e.target.checked);
$("navVoice").onclick = () => setVoice(!S.voice, "nav");
$("voiceLangSel").onchange = e => { S.voiceLang = e.target.value; S.voiceName = ""; save(); syncVoice(); voiceTell(); navLive(); };
$("voicePick").onchange = e => { S.voiceName = e.target.value; save(); voiceTell(); };
$("adPrivacy").onclick = () => window.ppAds?.native?.privacy();
$("voiceTest").onclick = () => say("Over 200 meter: neem de stoeltjeslift.", true);
syncVoice(); voiceTell();
$("fitAreaBtn").onclick = () => { $("layerMenu").hidden = true; fitArea(); };
$("fitRouteBtn").onclick = fitRoute;

// ================= liftsluiting =================
const toMin = s => { const [h, m] = String(s || "0:0").split(":").map(Number); return (h||0)*60 + (m||0); };
const hhmm = m => { m = Math.round(m); return `${String(Math.floor(m/60) % 24).padStart(2,"0")}:${String(m % 60).padStart(2,"0")}`; };
const NIGHT_OPEN = "18:30", NIGHT_CLOSE = "22:00";   // gangbare tijden voor avondskiën
// wanneer ben je bij elke stap; buiten de openingstijden rekenen we vanaf de opening
function startTime(){
  const nowM = areaMin();
  const open = toMin(S.night ? NIGHT_OPEN : S.liftOpen), close = toMin(S.night ? NIGHT_CLOSE : S.liftClose);
  const planned = nowM < open || nowM >= close;
  // eigen begintijd van de dagroute (later dan de eerste lift, en nog niet voorbij)
  if(!S.night && S.dayFrom && S.wps.length && dayRouteOn()){ const f = Math.max(open, toMin(S.dayFrom)); if(nowM < f || planned) return {t:f, planned:true, open, close}; }
  return {t:planned ? open : nowM, planned, open, close};
}
function routeTiming(){
  const {t:t0, planned, close} = startTime();
  let t = t0, lastLift = null; const late = [];
  const lunch = i => { if(S.lunch && i === S.lunchStep){ S.lunch.eta = t; t += S.lunch.dur; } };
  S.steps.forEach((s, i) => {
    lunch(i);
    s.eta = t; s.late = s.t==="l" && t > close;
    if(s.late) late.push(i);
    if(s.t==="l" && !s.late) lastLift = t;
    t += s.min;
  });
  lunch(S.steps.length);
  return {end:t, planned, late, lastLift, close};
}
// naar het dal: kiezen tussen de snelste weg en een toeristische route
function valleyChoice(btn){
  $("valleyPick")?.remove();
  const box = document.createElement("div"); box.id = "valleyPick"; box.className = "valley-pick";
  box.innerHTML = `<button type="button" data-v="fast">${I("down")}<span><b>Snelste weg</b><small>Zo vlug mogelijk naar beneden</small></span></button>
    <button type="button" data-v="tour">${I("sun")}<span><b>Toeristische route</b><small>Rustige pistes, geen sleepliften, met een stop bij een hut</small></span></button>`;
  btn.closest(".cta").after(box);
  box.querySelectorAll("button").forEach(b => b.onclick = () => { box.remove(); toValley(b.dataset.v === "tour"); });
}
// een hut halverwege de afdaling, zonder al te grote omweg
function tourHut(from, to, dist){
  const A = S.area, fe = A.nodes[from].ele ?? 9999, te = A.nodes[to].ele ?? 0;
  const direct = computePath(); if(!direct) return null;
  const base = direct.reduce((t, x) => t + x.min, 0);
  const huts = (A.huts || []).filter(h => isFood(h) && h.name && A.nodes[h.node] && dist[h.node] < Infinity && h.node !== to
    && (A.nodes[h.node].ele ?? 0) < fe - 30 && (A.nodes[h.node].ele ?? 0) > te + 50);
  huts.sort((a, b) => dist[a.node] - dist[b.node]);
  let best = null;
  for(const h of huts.slice(0, 6)){
    S.via = h.node; const p = computePath(); S.via = null;
    if(!p) continue;
    const t = p.reduce((s, x) => s + x.min, 0);
    if(t <= base * 1.8 + 10 && (!best || t < best.t)) best = {h, t};
  }
  return best && best.h;
}
// snelste (of toeristische) weg naar het laagste bereikbare punt (het dorp of het dal)
function toValley(tour){
  const A = S.area; if(!A) return;
  let from = S.from;
  if(S.pos && (S.fromMe || S.follow)) from = nearestNode(S.pos.lat, S.pos.lon).n;
  if(from==null){ toast("Kies eerst waar je nu bent (A)."); return; }
  // net als bij gewone routes: lukt het niet binnen je niveau, dan ruimer zoeken
  // hoe laag kom je überhaupt; binnen je niveau moet je in de buurt van zo'n dal komen, anders ruimer zoeken
  const ele = n => A.nodes[n].ele ?? 9999, low = d => { let m = 9999; d.forEach((x, n) => { if(x < Infinity && n !== from) m = Math.min(m, ele(n)); }); return m; };
  addLongWalks(); RELAX = 3; let dist; try{ dist = reachFrom(from); } finally{ RELAX = 0; }
  const lowAll = low(dist);
  for(let r = 0; r < 3; r++){
    RELAX = r; let d; try{ d = reachFrom(from); } finally{ RELAX = 0; }
    if(low(d) <= lowAll + 300){ dist = d; break; }
  }
  // laag en dichtbij: elke 100 m hoger telt als 6 minuten extra, zo kies je het eigen dorp en niet het dal aan de andere kant
  const bottom = low(dist);
  let best = null;
  dist.forEach((d, n) => {
    if(d===Infinity || n===from || ele(n) > bottom + 300) return;
    const score = d + (ele(n) - bottom) * .06;
    if(!best || score < best.score) best = {n, e:ele(n), d, score};
  });
  if(!best){ toast("Vanaf hier is geen weg naar beneden gevonden."); return; }
  S.from = from; S.to = best.n; S.via = null; S.target = null; S.pick = "from"; S.planBy = null; S.wps = [];
  S.tour = tour === true ? {to:best.n} : null;
  const hut = S.tour ? tourHut(from, best.n, dist) : null;
  if(hut){ S.via = hut.node; S.tour.hut = hut.name; }
  update(); fitRoute();
  toast(S.tour ? (hut ? `Toeristisch naar het dal, met een stop bij ${hut.name}.` : "Toeristisch naar het dal, over de rustigste pistes.")
               : `Naar het dal: ${lc(nodeLabel(best.n))}${best.e < 9999 ? `, ${best.e} m` : ""}`, 3500);
}

// ================= weer en sneeuw =================
const WX = {0:["Helder","sun"],1:["Overwegend helder","sun"],2:["Half bewolkt","pcloud"],3:["Bewolkt","cloud"],45:["Mist","fog"],48:["Mist met rijp","fog"],
  51:["Lichte motregen","rain"],53:["Motregen","rain"],55:["Motregen","rain"],56:["IJzel","rain"],57:["IJzel","rain"],61:["Lichte regen","rain"],63:["Regen","rain"],
  65:["Zware regen","rain"],66:["IJzel","rain"],67:["IJzel","rain"],71:["Lichte sneeuw","snow"],73:["Sneeuw","snow"],75:["Zware sneeuw","snow"],77:["Korrelsneeuw","snow"],
  80:["Regenbuien","rain"],81:["Regenbuien","rain"],82:["Zware buien","rain"],85:["Sneeuwbuien","snow"],86:["Zware sneeuwbuien","snow"],95:["Onweer","storm"],96:["Onweer met hagel","storm"],99:["Onweer met hagel","storm"]};
const wxInfo = c => WX[c] || ["Onbekend","cloud"];
const AVALANCHE = {NO:["https://varsom.no/en/avalanche-bulletins/","Varsom lawinebericht"], SE:["https://lavinprognoser.se","Lavinprognoser"],
  US:["https://avalanche.org","avalanche.org"], CA:["https://avalanche.ca","Avalanche Canada"], AT:["https://lawinen.at","Lawinenwarndienste Österreich"], CH:["https://www.slf.ch/de/lawinenbulletin-und-schneesituation/","SLF lawinebulletin"],
  FR:["https://meteofrance.com/meteo-montagne","Météo-France bergweer"], IT:["https://bollettini.aineva.it/","AINEVA lawinebulletin"],
  DE:["https://www.lawinenwarndienst.bayern.de/","Lawinenwarndienst Bayern"], SI:["https://meteo.arso.gov.si/met/sl/avalanche/","ARSO lawinebulletin"],
  LI:["https://www.slf.ch/de/lawinenbulletin-und-schneesituation/","SLF lawinebulletin"]};
// waar een regio een eigen lawinedienst heeft: direct naar het juiste bericht
const AVALANCHE_REGION = {"AT|Tyrol":["https://avalanche.report","Lawinenwarndienst Tirol (avalanche.report)"],
  "IT|Bolzano/Bozen":["https://avalanche.report","Lawinenwarndienst Südtirol (avalanche.report)"], "IT|Trento":["https://avalanche.report","Meteotrentino valanghe (avalanche.report)"],
  "AT|Salzburg":["https://lawine.salzburg.at","Lawinenwarndienst Salzburg"]};
// de Europese gevarenschaal (EAWS), zodat je het lawinebericht kunt lezen
const AV_LEVELS = [["Gering", "Over het algemeen stabiel. Lawines vooral op extreem steile hellingen bij grote extra belasting.", "#CCFF66"],
  ["Matig", "Op sommige steile hellingen matig stabiel. Let op de genoemde hellingen en hoogtes.", "#FFFF00"],
  ["Aanzienlijk", "Op veel steile hellingen zwak. Lawines al mogelijk door één skiër. Hier gebeuren de meeste ongelukken.", "#FF9900"],
  ["Groot", "Op de meeste steile hellingen zwak. Spontane lawines waarschijnlijk. Blijf op open, beveiligde pistes.", "#FF0000"],
  ["Zeer groot", "Zeer instabiel. Veel grote spontane lawines, ook op matig steile hellingen.", "#7A0000"]];
function avScale(){
  return `<details class="av-scale"><summary>${I("warn")}Wat betekent het lawinegevaar?</summary><ol>${AV_LEVELS.map(([n, d, c], i) =>
    `<li><span class="av-n" style="background:${c};color:${i >= 3 ? "#fff" : "#1a1a1a"}">${i + 1}</span><span><b>${n}</b><small>${d}</small></span></li>`).join("")}</ol>
    <p class="av-note">Op beveiligde, open pistes ben je beschermd. Naast de piste niet: lees dan altijd het lawinebericht en ga nooit alleen.</p></details>`;
}
const wxCache = {};
const wxStore = id => { try{ return JSON.parse(localStorage.getItem("pp-wx:" + id) || "null"); }catch(e){ return null; } };
const deg = t => `${Math.round(t)}°`;
// ================= weerbron: MET Norway (api.met.no) =================
// De Noorse weerdienst levert wereldwijd een voorspelling onder CC BY 4.0: gratis, ook in een betaalde app, met bronvermelding.
// Het antwoord wordt omgezet naar de vorm die de rest van de app verwacht (current / hourly / daily).
// Wat deze bron niet levert, blijft leeg in plaats van geschat: windstoten, zicht in meters, sneeuwhoogte en sneeuw van de afgelopen 24 uur.
WX[68] = ["Natte sneeuw", "snow"];
const MET_SYM = {clearsky:0, fair:1, partlycloudy:2, cloudy:3, fog:45, lightrain:61, rain:63, heavyrain:65, lightrainshowers:80, rainshowers:81, heavyrainshowers:82,
  lightsleet:68, sleet:68, heavysleet:68, lightsleetshowers:68, sleetshowers:68, heavysleetshowers:68, lightsnow:71, snow:73, heavysnow:75, lightsnowshowers:85, snowshowers:85, heavysnowshowers:86};
const metCode = sym => { if(!sym) return 3; const b = sym.replace(/_(day|night|polartwilight)$/, ""); return b.includes("thunder") ? 95 : MET_SYM[b] ?? 3; };
const pad2 = n => String(n).padStart(2, "0");
const locIso = d => `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}T${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
// centimeters verse sneeuw uit millimeters neerslag: bij vorst ongeveer 1 cm per mm, rond het vriespunt de helft, daarboven regen
const snowOf = (mm, t) => mm * (t <= 0 ? 1 : t < 1.5 ? .5 : 0);
function metToOm(j, alt, tz){
  const Z = t => tz ? zoned(new Date(t).getTime(), tz) : new Date(t);   // dagen en uren op de klok van het skigebied
  const ts = j?.properties?.timeseries; if(!ts?.length) throw new Error("geen gegevens");
  const H = {time:[], temperature_2m:[], wind_speed_10m:[], snowfall:[], precipitation:[]}, sym = [];
  for(let i = 0; i < ts.length; i++){
    const d = ts[i].data, det = d.instant.details, t0 = new Date(ts[i].time).getTime();
    // het eerste deel is per uur, daarna per 6 uur: die blokken worden over de uren verdeeld
    const n = d.next_1_hours ? 1 : d.next_6_hours ? 6 : 0, b = d.next_1_hours || d.next_6_hours; if(!n) continue;
    const nx = ts[i + 1]?.data.instant.details, T0 = det.air_temperature, T1 = nx?.air_temperature ?? T0, W0 = det.wind_speed * 3.6, W1 = (nx?.wind_speed ?? det.wind_speed) * 3.6;
    const mm = (b.details?.precipitation_amount || 0) / n;
    for(let k = 0; k < n; k++){ const f = k / n, T = T0 + (T1 - T0) * f;
      H.time.push(locIso(Z(t0 + k * 3600e3)).slice(0, 13) + ":00"); H.temperature_2m.push(+T.toFixed(1)); H.wind_speed_10m.push(+(W0 + (W1 - W0) * f).toFixed(1));
      H.precipitation.push(+mm.toFixed(2)); H.snowfall.push(+snowOf(mm, T).toFixed(2)); sym.push(b.summary?.symbol_code); }
  }
  const D = {time:[], weather_code:[], temperature_2m_max:[], temperature_2m_min:[], snowfall_sum:[], wind_speed_10m_max:[], sure:[]}, by = new Map();
  H.time.forEach((t, i) => { const k = t.slice(0, 10); if(!by.has(k)) by.set(k, []); by.get(k).push(i); });
  let dn = 0;
  for(const [k, idx] of by){
    // het weerbeeld van de dag: wat tussen 8 en 17 uur het vaakst voorkomt
    const day = idx.filter(i => { const h = +H.time[i].slice(11, 13); return h >= 8 && h <= 17; }), use = day.length ? day : idx, cnt = {};
    for(const i of use){ const c = metCode(sym[i]); cnt[c] = (cnt[c] || 0) + 1; }
    const code = +Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a] || b - a)[0], T = idx.map(i => H.temperature_2m[i]);
    D.time.push(k); D.weather_code.push(code); D.temperature_2m_max.push(Math.max(...T)); D.temperature_2m_min.push(Math.min(...T));
    D.snowfall_sum.push(+idx.reduce((a, i) => a + H.snowfall[i], 0).toFixed(1)); D.wind_speed_10m_max.push(Math.max(...idx.map(i => H.wind_speed_10m[i])));
    // hoe zeker: de eerste drie dagen goed, daarna redelijk, vanaf dag 6 onzeker
    D.sure.push(dn < 3 ? 2 : dn < 5 ? 1 : 0); dn++;
  }
  const d0 = ts[0].data, det = d0.instant.details, T = det.air_temperature;
  const current = {time:locIso(Z(ts[0].time)), temperature_2m:T, apparent_temperature:det.apparent_air_temperature ?? T, weather_code:metCode((d0.next_1_hours || d0.next_6_hours)?.summary?.symbol_code),
    wind_speed_10m:det.wind_speed * 3.6, wind_gusts_10m:null, visibility:null, fog:det.fog_area_fraction ?? null, cloud:det.cloud_area_fraction ?? null, snow_depth:null,
    // nulgradengrens: afgeleid uit de temperatuur op deze hoogte (0,65 °C per 100 m); een schatting
    freezing_level_height:alt != null ? Math.max(0, alt + T / .0065) : null, flEst:true};
  return {current, hourly:H, daily:D, src:"MET Norway", updated:j.properties.meta?.updated_at || null};
}
const metCache = new Map();
// voorspelling voor één punt; een half uur bewaard (de dienst vraagt om niet vaker te vragen dan nodig, en om coördinaten op 4 decimalen)
function metGet(lat, lon, alt){
  const key = `${(+lat).toFixed(4)},${(+lon).toFixed(4)},${Math.round(alt || 0)}`, hit = metCache.get(key);
  if(hit && Date.now() - hit.t < 30 * 60e3) return hit.p;
  // de lopende aanvraag wordt gedeeld, zodat twee schermen tegelijk niet twee keer vragen
  const p = fetch(`https://api.met.no/weatherapi/locationforecast/2.0/complete?lat=${(+lat).toFixed(4)}&lon=${(+lon).toFixed(4)}${alt != null ? `&altitude=${Math.round(alt)}` : ""}`)
    .then(res => { if(!res.ok) throw new Error(res.status); return res.json(); }).then(j => metToOm(j, alt, tzAt(lat, lon)));
  metCache.set(key, {t:Date.now(), p}); p.catch(() => metCache.delete(key));
  return p;
}
// de voorspelling geldt voor een plek waar je echt staat: het hoogste en het laagste liftstation (niet het middelpunt van het gebied)
function wxPoints(A){
  const r = A.row; let hi = null, lo = null;
  for(const e of A.edges || []){ if(e.t !== "l") continue;
    for(const i of [e.a, e.b]){ const n = A.nodes[i]; if(!n || n.ele == null) continue; if(!hi || n.ele > hi.ele) hi = n; if(!lo || n.ele < lo.ele) lo = n; } }
  const ll = n => n ? [n.lat ?? n[0], n.lon ?? n[1]] : null, H = hi && ll(hi), L = lo && ll(lo);
  return {top:H && H[0] != null ? {lat:H[0], lon:H[1], ele:hi.ele} : {lat:r[5], lon:r[4], ele:r[10] ?? 2400}, dal:L && L[0] != null ? {lat:L[0], lon:L[1], ele:lo.ele} : {lat:r[5], lon:r[4], ele:r[9] ?? 1200}};
}

// ================= gemeten sneeuwhoogte =================
// Een meting bij een station in de buurt, of niets: geen getal uit een weermodel.
// Oostenrijk: automatische stations van GeoSphere Austria (CC BY 4.0). Zwitserland: IMIS-stations van het SLF (CC BY 4.0), alleen in de apps
// omdat die dienst geen aanroepen vanuit een webpagina toestaat.
const OBS_KM = 15;
const nativeGet = async url => { const C = window.Capacitor; if(!C?.isNativePlatform?.()) return null;
  const r = await C.nativePromise("CapacitorHttp", "request", {url, method:"GET"}); return typeof r?.data === "string" ? JSON.parse(r.data) : r?.data ?? null; };
const obsStore = (k, ms) => { try{ const v = JSON.parse(localStorage.getItem(k) || "null"); return v && Date.now() - v.t < ms ? v.d : null; }catch(e){ return null; } };
const obsSave = (k, d) => { try{ localStorage.setItem(k, JSON.stringify({t:Date.now(), d})); }catch(e){} };
const kmBetween = (a, b, c, d) => { const R = 6371, p = Math.PI / 180, x = (d - b) * p * Math.cos((a + c) / 2 * p), y = (c - a) * p; return Math.sqrt(x * x + y * y) * R; };
const niceName = n => String(n || "").toLowerCase().replace(/(^|[\s\-\/])(\p{L})/gu, (m, a, b) => a + b.toUpperCase());
// stations binnen 15 km op een hoogte die bij het gebied past, hoogste eerst: op de berg ligt de sneeuw waar het om gaat
const obsNear = (list, r) => list.map(s => ({...s, km:kmBetween(r[5], r[4], s.lat, s.lon)})).filter(s => s.km <= OBS_KM && s.ele >= (r[9] ?? 0) - 200 && s.ele <= (r[10] ?? 9000) + 300).sort((a, b) => b.ele - a.ele);
async function snowObs(r){
  const key = "pp-obs:" + r[0], hit = obsStore(key, 60 * 60e3); if(hit) return hit.none ? null : hit;
  let out = null;
  try{
    if(r[2] === "AT" || r[2] === "DE" || r[2] === "IT"){
      let st = obsStore("pp-obs-at", 30 * 864e5);
      if(!st){ const m = await (await fetch("https://dataset.api.hub.geosphere.at/v1/station/current/tawes-v1-10min/metadata")).json();
        st = m.stations.filter(x => x.is_active).map(x => ({id:x.id, name:x.name, lat:x.lat, lon:x.lon, ele:x.altitude})); obsSave("pp-obs-at", st); }
      const near = obsNear(st, r).slice(0, 6);
      if(near.length){ const j = await (await fetch(`https://dataset.api.hub.geosphere.at/v1/station/current/tawes-v1-10min?parameters=SCHNEE&${near.map(s => "station_ids=" + s.id).join("&")}&output_format=geojson`)).json();
        for(const s of near){ const f = j.features?.find(f => f.properties.station === s.id), v = f?.properties.parameters.SCHNEE?.data?.at(-1);
          if(v != null){ out = {cm:Math.round(v), name:niceName(s.name), ele:Math.round(s.ele), at:j.timestamps?.at(-1), src:"GeoSphere Austria", url:"https://data.hub.geosphere.at"}; break; } } }
    }
    if(!out && (r[2] === "CH" || r[2] === "LI" || r[2] === "IT" || r[2] === "AT" || r[2] === "FR")){
      let st = obsStore("pp-obs-ch", 30 * 864e5);
      if(!st){ const m = await nativeGet("https://measurement-api.slf.ch/public/api/imis/stations");
        if(m){ st = m.filter(x => x.type === "SNOW_FLAT").map(x => ({id:x.code, name:x.label, lat:x.lat, lon:x.lon, ele:x.elevation})); obsSave("pp-obs-ch", st); } }
      const near = st ? obsNear(st, r).slice(0, 6) : [];
      if(near.length){ let ds = obsStore("pp-obs-ch-d", 60 * 60e3);
        if(!ds){ ds = await nativeGet("https://measurement-api.slf.ch/public/api/imis/daily-snow?period_in_days=1"); if(ds) obsSave("pp-obs-ch-d", ds); }
        for(const s of near){ const v = (ds || []).filter(x => x.station_code === s.id && x.HS != null).at(-1);
          if(v){ out = {cm:Math.round(v.HS), fresh:v.HN_1D != null ? Math.round(v.HN_1D) : null, name:s.name, ele:Math.round(s.ele), at:v.measure_date, src:"WSL-Institut SLF", url:"https://www.slf.ch"}; break; } } }
    }
  }catch(e){ return null; }   // geen verbinding of een storing bij de dienst: nu geen getal, straks opnieuw proberen
  obsSave(key, out || {none:1}); return out;
}
const obsLine = o => o ? `${tr("gemeten")} · ${esc(o.name)} (${o.ele} m)` : tr("geen meting in de buurt");
// de gemeten sneeuwhoogte ophalen, los van het weer; eindigt altijd (meting, of "geen meting")
function loadObs(A){
  const id = A.id;
  snowObs(A.row).then(o => o, () => null).then(o => { A.obs = o || null; A.obsDone = true; if(S.area?.id !== id) return; const c = wxCache[id]; if(c) renderWeather(c.d, c.saved); });
}
async function loadWeather(){
  const A = S.area; if(!A) return;
  const id = A.id, r = A.row, hi = r[10] ?? 2400, lo = r[9] ?? 1200;
  const c = wxCache[id];
  if(c && Date.now() - c.t < 30*60e3){ renderWeather(c.d, c.saved); if(!A.obsDone) loadObs(A); return; }
  $("wxSum").innerHTML = `<span class="wx-loading">Weer en sneeuw laden…</span>`; $("wxBody").innerHTML = "";
  try{
    const P = wxPoints(A), d = await Promise.all([metGet(P.top.lat, P.top.lon, P.top.ele), metGet(P.dal.lat, P.dal.lon, P.dal.ele)]);
    d[0].ele = Math.round(P.top.ele); d[1].ele = Math.round(P.dal.ele);
    wxCache[id] = {t:Date.now(), d};
    try{ localStorage.setItem("pp-wx:" + id, JSON.stringify({t:Date.now(), d})); }catch(e){}
    if(S.area?.id === id) renderWeather(d);
    loadObs(A);
  }catch(e){
    const old = wxStore(id);
    if(S.area?.id !== id) return;
    if(old && Date.now() - old.t < 36*3600e3){ wxCache[id] = {t:0, d:old.d, saved:old.t}; renderWeather(old.d, old.t); loadObs(A); }
    else { $("wxSum").innerHTML = `${I("cloud")}<span class="wx-loading">Weer niet beschikbaar. Geen verbinding?</span><button type="button" class="btn ghost wx-retry" id="wxRetry">${I("reset")}Opnieuw</button>`;
      $("wxRetry").onclick = ev => { ev.stopPropagation(); loadWeather(); }; S.wxFail = id; if(!$("today").hidden) renderToday(); }
  }
}
function renderWeather(d, savedAt){
  const A = S.area, r = A.row, top = d[0], dal = d[1];
  let c = top.current, cd = dal.current;
  // Bewaard weer (zonder bereik): niet de waarden van het moment van bewaren als "nu" tonen, maar het uur van nu uit de reeks.
  if(savedAt && top.hourly?.time){
    const now = locIso(zoned()).slice(0, 13) + ":00", i = top.hourly.time.indexOf(now), j = dal.hourly?.time?.indexOf(now) ?? -1;
    if(i >= 0) c = {...c, time:now, temperature_2m:top.hourly.temperature_2m[i], apparent_temperature:top.hourly.temperature_2m[i], wind_speed_10m:top.hourly.wind_speed_10m?.[i] ?? c.wind_speed_10m};
    if(j >= 0) cd = {...cd, time:now, temperature_2m:dal.hourly.temperature_2m[j]};
  }
  const [txt, ic] = wxInfo(c.weather_code);
  const H = top.hourly, hourIdx = H.time.indexOf(c.time.slice(0, 13) + ":00");
  // sneeuw van de afgelopen 24 uur: alleen als die gemeten is (station), of als de bron de voorbije uren meelevert; anders onbekend
  const obs = A.obs || null, sum = a => a.reduce((s, x) => s + (x || 0), 0);
  const fresh = obs?.fresh != null ? obs.fresh : hourIdx >= 23 ? sum(H.snowfall.slice(hourIdx - 23, hourIdx + 1)) : null;
  const next24 = sum(H.snowfall.slice(Math.max(0, hourIdx), Math.max(0, hourIdx) + 24));
  // sneeuwhoogte: gemeten bij een station, of (oude bewaarde gegevens) uit het model; anders geen getal
  const depth = obs ? obs.cm : c.snow_depth != null ? Math.round(c.snow_depth * 100) : null;
  S.wx = {d, c, cd, fresh, next24, depth, obs, txt, ic, savedAt, area:A.id}; S.wxFail = null; M3.sync("sky");
  if(!$("today").hidden) setTimeout(renderToday, 0);
  $("wxSum").innerHTML = `<svg class="ic wx-ic"><use href="#i-${ic}"/></svg>
    <span class="wx-now"><b>${deg(c.temperature_2m)}<span>top · ${deg(cd.temperature_2m)} dal</span></b>
    <small>${txt} · wind ${Math.round(c.wind_speed_10m)} km/u${fresh >= 1 ? ` · ${Math.round(fresh)} cm vers` : ""}</small></span>
    <svg class="ic chev"><use href="#i-chev"/></svg>`;
  const notes = [];
  if(c.wind_gusts_10m >= 60) notes.push(`<p class="notice bad">${I("wind")}<span data-notr><strong>${tr("Harde wind op de top")}</strong> ${trf("(stoten tot {0} km/u).", Math.round(c.wind_gusts_10m))} ${tr("Hoge liften en gondels kunnen dicht zijn.")}</span></p>`);
  else if(c.wind_gusts_10m == null && c.wind_speed_10m >= 45) notes.push(`<p class="notice bad">${I("wind")}<span data-notr><strong>${tr("Harde wind op de top")}</strong> ${trf("(gemiddeld {0} km/u).", Math.round(c.wind_speed_10m))} ${tr("Hoge liften en gondels kunnen dicht zijn.")}</span></p>`);
  // poederdag en sneeuw op komst
  const Dd = top.daily, i0 = Math.max(0, Dd.time.indexOf(c.time.slice(0, 10)));
  const coming = Dd.snowfall_sum.slice(i0 + 1, i0 + 4).reduce((a, x) => a + (x || 0), 0);
  if(fresh >= 15) notes.push(`<p class="notice good">${I("snow")}<span data-notr><strong>${tr("Poederdag!")}</strong> ${trf("{0} cm verse sneeuw in 24 uur. Vroeg erbij zijn loont: pistes in de schaduw blijven het langst poederig.", Math.round(fresh))}</span></p>`);
  else if(coming >= 10) notes.push(`<p class="notice info">${I("snow")}<span data-notr><strong>${tr("Sneeuw op komst:")}</strong> ${trf("de komende drie dagen ongeveer {0} cm.", Math.round(coming))}</span></p>`);
  if(c.visibility == null && c.fog >= 50) notes.push(`<p class="notice bad">${I("fog")}<span data-notr><strong>${tr("Mist op de top.")}</strong> ${tr("Blijf op gemarkeerde pistes.")}</span></p>`);
  if(c.visibility != null && c.visibility < 1000) notes.push(`<p class="notice bad">${I("fog")}<span data-notr><strong>${tr("Slecht zicht op de top")}</strong> (${c.visibility < 200 ? tr("minder dan 200 m") : Math.round(c.visibility/100)*100 + " m"}). ${tr("Blijf op gemarkeerde pistes.")}</span></p>`);
  const D = top.daily, today = c.time.slice(0, 10), start = Math.max(0, D.time.indexOf(today));
  const days = D.time.slice(start, start + 4).map((t, k) => {
    const i = start + k, [dt, di] = wxInfo(D.weather_code[i]);
    const name = k===0 ? "Vandaag" : k===1 ? "Morgen" : new Date(t + "T12:00").toLocaleDateString(LOCALE, {weekday:"short"});
    const sn = D.snowfall_sum[i] || 0;
    return `<div class="wx-day${D.sure?.[i] === 0 ? " unsure" : ""}" title="${dt}"><b>${name}</b><svg class="ic"><use href="#i-${di}"/></svg>
      <span class="t">${deg(D.temperature_2m_max[i])} <i>${deg(D.temperature_2m_min[i])}</i></span><span class="sn">${sn >= 0.5 ? `${Math.round(sn)} cm` : ""}</span></div>`;
  }).join("");
  const av = AVALANCHE_REGION[`${r[2]}|${r[3]}`] || AVALANCHE[r[2]];
  const vis = c.visibility == null ? "" : c.visibility >= 10000 ? "> 10 km" : c.visibility >= 1000 ? `${(c.visibility/1000).toFixed(1).replace(".", DEC)} km` : `${Math.round(c.visibility/10)*10} m`;
  $("wxBody").innerHTML = (notes.length ? `<div style="padding:0 14px">${notes.join("")}</div>` : "") + `
    <div class="wx-grid">
      <div class="wx-cell"><span>${I("wind")}Wind</span><b>${Math.round(c.wind_speed_10m)}<small> km/u</small></b><small>${c.wind_gusts_10m != null ? `stoten ${Math.round(c.wind_gusts_10m)}` : "gemiddeld, op de top"}</small></div>
      <div class="wx-cell"><span>${I("thermo")}Gevoel</span><b>${deg(c.apparent_temperature)}</b><small>op ${top.ele ?? r[10] ?? "?"} m</small></div>
      ${c.visibility != null ? `<div class="wx-cell"><span>${I("eye")}Zicht</span><b>${vis}</b><small>op de top</small></div>`
        : `<div class="wx-cell"><span>${I("cloud")}Bewolking</span><b>${c.cloud != null ? Math.round(c.cloud) : "–"}<small> %</small></b><small>${c.fog >= 20 ? `mist ${Math.round(c.fog)}%` : "op de top"}</small></div>`}
      <div class="wx-cell"><span>${I("snow")}Sneeuw</span><b>${depth != null ? depth : "–"}<small>${depth != null ? " cm" : ""}</small></b><small>${obs ? obsLine(obs) : depth != null ? "op de top (model)" : A.obsDone ? obsLine(null) : "meting zoeken…"}</small></div>
      ${fresh != null ? `<div class="wx-cell"><span>${I("snow")}Vers</span><b>${Math.round(fresh)}<small> cm</small></b><small>${obs?.fresh != null ? "gemeten, 24 uur" : "laatste 24 uur"}</small></div>`
        : `<div class="wx-cell"><span>${I("snow")}Verwacht</span><b>${Math.round(next24)}<small> cm</small></b><small>komende 24 uur <span class="est">≈</span></small></div>`}
      <div class="wx-cell"><span>${I("thermo")}0°-grens</span><b>${c.freezing_level_height != null ? Math.round(c.freezing_level_height/50)*50 : "–"}<small> m</small></b><small>vriespunt${c.flEst ? ` <span class="est">≈</span>` : ""}</small></div>
    </div>
    <div class="wx-days">${days}</div>
    <div class="wx-foot"><span>${savedAt ? `<b class="offline-tag">Offline</b> bewaard ${new Date(savedAt).toLocaleDateString(LOCALE, {weekday:"short"})} ${new Date(savedAt).toLocaleTimeString(LOCALE, {hour:"2-digit", minute:"2-digit"})} · ` : ""}${top.src ? `<a class="wx-src" href="https://www.met.no/en" target="_blank" rel="noopener">${top.src}</a>` : "Open-Meteo"}${obs ? ` · <a class="wx-src" href="${obs.url}" target="_blank" rel="noopener">${obs.src}</a>` : ""} · ${c.time.slice(11, 16)} uur · temperatuur top/dal: ${top.ele ?? r[10] ?? "?"}/${dal.ele ?? r[9] ?? "?"} m${top.daily.sure ? " · na dag 5 onzeker" : ""}</span>
      ${av ? `<a href="${av[0]}" target="_blank" rel="noopener" title="${av[1]}">${I("warn")}Lawinebericht</a>` : `<a href="https://www.avalanches.org/" target="_blank" rel="noopener">${I("warn")}Lawinebericht</a>`}</div>
    ${avScale()}
    <div class="best-snow" id="bestSnow"></div>
    <div class="best-snow" id="picks"></div>`;
  $("areaStats").textContent = `${A.statsTxt} · ${deg(c.temperature_2m)} top${depth ? ` · ${depth} cm sneeuw` : ""}${fresh >= 5 ? ` · ${Math.round(fresh)} cm vers` : ""}`;
  computeRisk(c, fresh);
  renderBestSnow(c, cd, fresh);
  renderPicks();
}

// ================= beste sneeuw nu =================
// Schatting per piste uit zon en schaduw (sunShade), hoogte, temperatuur (top en dal), verse sneeuw, wind en zicht:
// na verse sneeuw de schaduw, als het warm is hoog en in de schaduw, in het voorjaar rond de middag de zon (firn),
// bij kou de zon, bij slecht zicht lager tussen de bomen. Alleen pistes binnen je niveau, met een naam of nummer.
function bestSnow(c, cd, fresh){
  const A = S.area; if(!A || S.night) return [];
  const sun = sunShade(), hr = sun.time.m / 60, r = A.row, hi = r[10] ?? 2400, lo = r[9] ?? 1200;
  const tAt = ele => cd.temperature_2m + (c.temperature_2m - cd.temperature_2m) * Math.max(0, Math.min(1, (ele - lo) / Math.max(1, hi - lo)));
  const month = new Date().getMonth() + 1, spring = month >= 3 && month <= 5, groups = new Map();
  for(const e of A.edges){
    if(e.t !== "r" || S.closed.has(e.i) || !e.len || overLevel(e) || !(e.ref || e.name)) continue;
    const ele = ((A.nodes[e.a].ele ?? lo) + (A.nodes[e.b].ele ?? lo)) / 2, t = tAt(ele), up = (ele - lo) / 100;
    const lit = sun.alt > 2 && sun.v[e.i] >= SUN_MIN;
    let sc, why;
    if(fresh >= 8){ sc = fresh * (lit ? .7 : 1.2) + up; why = lit ? "Verse sneeuw" : "Verse sneeuw in de schaduw: blijft het langst poederig"; }
    else if(t >= 3){ sc = -t * (lit ? 2 : 1) + up * 1.6 + (lit ? 0 : 6); why = lit ? "Zachte sneeuw" : "Hoog en in de schaduw: de sneeuw blijft stevig"; }
    else if(spring && lit && t > -2 && hr >= 10 && hr <= 13.5){ sc = 20 + up / 2; why = "Zon op de helling: zachte voorjaarssneeuw (firn)"; }
    else { sc = (lit ? 10 : 4) + up * .7 - (t < -12 ? 3 : 0); why = lit ? "In de zon, de sneeuw blijft koud en stroef" : "Koude, stroeve sneeuw"; }
    if(c.visibility != null ? c.visibility < 1500 : c.fog >= 50){ if(ele < 1900){ sc += 6; why = "Lager tussen de bomen: beter zicht"; } else sc -= 6; }
    if((c.wind_gusts_10m ?? c.wind_speed_10m * 1.4 ?? 0) >= 50) sc -= up * .8;
    const g = groups.get(e.key) || {e, len:0, sc:0, why:{}};
    g.len += e.len; g.sc += sc * e.len; g.why[why] = (g.why[why] || 0) + e.len; groups.set(e.key, g);
  }
  return [...groups.values()].filter(g => g.len >= 400)
    .map(g => ({e:g.e, score:g.sc / g.len, reason:Object.entries(g.why).sort((a, b) => b[1] - a[1])[0][0]}))
    .sort((a, b) => b.score - a.score).slice(0, 3);
}
function renderBestSnow(c, cd, fresh){
  const box = $("bestSnow"); if(!box) return;
  const list = bestSnow(c, cd, fresh);
  if(!list.length){ box.innerHTML = ""; return; }
  box.innerHTML = `<p class="label">${I("snow")}Beste sneeuw nu <span class="est">≈</span></p>` + list.map((g, i) =>
    `<button type="button" class="bs-row" data-i="${i}"><span class="node${isDark(g.e.diff) ? " dark" : ""}" style="--c:${DIFF[g.e.diff].col}">${esc(g.e.ref) || I("ski")}</span>
      <span class="bs-txt"><b>${esc(uc(pisteLabel(g.e)))}</b><small>${g.reason}</small></span>${I("chev")}</button>`).join("")
    + `<p class="bs-note">Schatting uit zon, hoogte, temperatuur en verse sneeuw. Tik om erheen te gaan.</p>`;
  box.querySelectorAll(".bs-row").forEach(b => b.onclick = () => {
    const ch = chainFrom(list[+b.dataset.i].e.i);
    S.target = ch; S.via = null; S.pick = "from"; S.planBy = null; S.wps = [];
    if(S.pos && S.fromMe) S.from = nearestNode(S.pos.lat, S.pos.lon).n; else if(S.from == null) S.from = ch.start;
    update(); fitRoute();
  });
}

// ================= aanraders per skigebied =================
// De mooiste afdalingen van het gebied, uit de kaart zelf: de langste, die met de meeste hoogtemeters,
// die het hoogst begint (uitzicht) en de langste makkelijke. Per piste (naam of nummer), met één tik erheen.
function areaPicks(){
  const A = S.area; if(!A) return [];
  const groups = new Map();
  for(const e of A.edges){
    if(e.t !== "r" || !e.len || !(e.ref || e.name) || e.diff === "f" || e.f === 1 || /skiroute|itinerar|freeride/i.test(e.name || "")) continue;   // skiroutes (vrij terrein) niet aanraden
    const g = groups.get(e.key) || {e, len:0, hi:-1e9, lo:1e9, diff:e.diff};
    g.len += e.len;
    for(const n of [e.a, e.b]){ const z = A.nodes[n].ele; if(z != null){ g.hi = Math.max(g.hi, z); g.lo = Math.min(g.lo, z); } }
    if((A.nodes[e.a].ele ?? 0) >= g.hi) g.e = e;     // de route begint bovenaan de piste
    groups.set(e.key, g);
  }
  const all = [...groups.values()].filter(g => g.len >= 500).map(g => ({...g, hm:g.hi > g.lo ? g.hi - g.lo : 0}));
  if(!all.length) return [];
  const used = new Set(), out = [];
  const pick = (label, why, list, score) => {
    const g = list.filter(x => !used.has(x.e.key)).sort((a, b) => score(b) - score(a))[0];
    if(!g) return; used.add(g.e.key); out.push({g, label, why:why(g)});
  };
  const km = g => `${(g.len / 1000).toLocaleString(LOCALE, {maximumFractionDigits:1})} km`;
  pick("Langste afdaling", g => `${km(g)} · ${Math.round(g.hm)} hm`, all, g => g.len);
  pick("Meeste hoogtemeters", g => `${Math.round(g.hm)} hm · ${km(g)}`, all, g => g.hm);
  pick("Mooiste uitzicht", g => `${tr("begint op")} ${Math.round(g.hi)} m`, all.filter(g => g.hi > -1e9), g => g.hi);
  const easy = all.filter(g => DIFF[g.diff]?.lvl === 1);
  pick("Fijn voor beginners", g => `${km(g)} ${tr("makkelijk skiën")}`, easy, g => g.len);
  return out;
}
function renderPicks(){
  const box = $("picks"); if(!box) return;
  const list = areaPicks();
  if(!list.length){ box.innerHTML = ""; return; }
  box.innerHTML = `<p class="label">${I("star")}${tr("Aanraders in")} ${esc(S.area.row[1])}</p>` + list.map((x, i) =>
    `<button type="button" class="bs-row" data-i="${i}"><span class="node${isDark(x.g.diff) ? " dark" : ""}" style="--c:${DIFF[x.g.diff]?.col || "#888"}">${esc(x.g.e.ref) || I("ski")}</span>
      <span class="bs-txt"><b>${tr(x.label)}: ${esc(uc(tr(pisteLabel(x.g.e))))}</b><small>${x.why}${overLevel(x.g.e) ? " · " + tr("boven je niveau") : ""}</small></span>${I("chev")}</button>`).join("")
    + `<p class="bs-note">Gekozen uit de pistekaart. Tik om erheen te gaan.</p>`;
  box.querySelectorAll(".bs-row").forEach(b => b.onclick = () => {
    const ch = chainFrom(list[+b.dataset.i].g.e.i);
    S.target = ch; S.via = null; S.pick = "from"; S.planBy = null; S.wps = [];
    if(S.pos && S.fromMe) S.from = nearestNode(S.pos.lat, S.pos.lon).n; else if(S.from == null) S.from = ch.start;
    update(); fitRoute();
  });
}

// ================= SOS =================
// Het nummer voor een ambulance of redding per land; waar niets staat geldt 112.
// Nagelopen in december 2026 bij de reisadviezen van de Britse, Australische en Canadese overheid (zie docs/noodnummers.md).
const EMERGENCY = {US:"911", CA:"911", JP:"119", KR:"119", CN:"120", TW:"119", MN:"103", PK:"115", NP:"102", IR:"115", IQ:"122", IL:"101", TJ:"103"};
// landen buiten Europa waar 112 het gewone alarmnummer is: daar klopt "Europees alarmnummer" niet als uitleg
const EM_112_LOCAL = new Set(["IN", "TR", "GE", "AM", "AZ", "CY", "KZ", "KG", "UZ", "LB", "RU"]);
// landen waar naast 112 een eigen nummer voor de ambulance bestaat: dat komt als tweede knop in het SOS-scherm
const AMBULANCE = {KZ:"103", KG:"103", UZ:"103", AZ:"103", AM:"103", LB:"140"};
const RESCUE = {AT:["140","Alpine noodlijn (Bergrettung Österreich)"], CH:["1414","Rega, luchtreddingsdienst Zwitserland"],
                LI:["1414","Rega, ook voor Liechtenstein"], IT:["118","Medische noodhulp Italië"]};
let sosTimer = null;
const dms = (v, pos, neg) => { const a = Math.abs(v), d = Math.floor(a), mf = (a - d)*60, m = Math.floor(mf), s = ((mf - m)*60).toFixed(1);
  return `${d}°${String(m).padStart(2,"0")}′${s.padStart(4,"0")}″ ${v >= 0 ? pos : neg}`; };
function nearestPlace(){
  const A = S.area; if(!A || !S.pos) return null;
  const p = [S.pos.lat, S.pos.lon]; let best = null;
  for(const e of A.edges){
    if(e.t==="w") continue;
    for(let k = 0; k < e.pts.length-1; k++){ const r = segDist(p, e.pts[k], e.pts[k+1]); if(!best || r.d < best.d) best = {d:r.d, e}; }
  }
  if(!best || best.d > 2000) return null;
  const e = best.e, name = e.t==="l" ? liftLabel(e).replace(/^de /, "") : `${pisteLabel(e).replace(/^de /, "")} (${DIFF[e.diff].nl})`;
  return {txt: best.d < 40 ? `Op ${name}` : `${Math.round(best.d/10)*10} m van ${name}`, d:best.d, cc:e.cc};
}
function sosText(){
  const {lat, lon, acc} = S.pos, pl = nearestPlace(), alt = sosAlt();
  return `NOODGEVAL – mijn locatie: ${lat.toFixed(5)}, ${lon.toFixed(5)} (± ${Math.round(acc)} m)` + (alt ? `, hoogte ca. ${alt} m` : "")
    + (pl ? `, ${lc(pl.txt)}` : "") + (S.area ? `, skigebied ${S.area.row[1]}` : "") + `. Kaart: https://maps.google.com/?q=${lat.toFixed(5)},${lon.toFixed(5)}`;
}
function sosAlt(){
  if(S.pos?.alt != null) return Math.round(S.pos.alt);
  if(S.area && S.pos){ const n = nearestNode(S.pos.lat, S.pos.lon); if(n.d < 300) return S.area.nodes[n.n].ele; }
  return null;
}
function renderSos(){
  // land van de piste of lift waar je bent; anders het land van het skigebied
  const near = S.pos ? nearestPlace() : null;
  const cc = near && near.d < 1000 ? near.cc : S.area?.row[2], loc = RESCUE[cc] || (AMBULANCE[cc] ? [AMBULANCE[cc], `${tr("Ambulance")} ${tr(COUNTRY[cc] || "")}`.trim()] : null), em = EMERGENCY[cc] || "112";
  $("sosMain").href = `tel:${em}`; $("sosMainNum").textContent = `Bel ${em}`;
  $("sosMainTxt").textContent = em === "112" && !EM_112_LOCAL.has(cc) ? "Europees alarmnummer, werkt in heel Europa" : `${tr("Alarmnummer")} ${tr(COUNTRY[cc] || "")}`.trim();
  $("sosLocal").hidden = !loc;
  if(loc){ $("sosLocal").href = `tel:${loc[0]}`; $("sosLocalNum").textContent = `Bel ${loc[0]}`; $("sosLocalTxt").textContent = loc[1]; }
  if(!S.pos){
    $("sosLoc").innerHTML = `<p class="empty" data-notr>${S.watch==null ? `<strong>${tr("Locatie staat uit.")}</strong> ${tr("Sta locatie toe voor deze app, of geef de naam van de piste of lift door.")}` : tr("Locatie zoeken… Ga zo mogelijk naar een open plek.")}</p>`;
    $("sosCopy").disabled = $("sosShare").disabled = true; return;
  }
  const {lat, lon, acc} = S.pos, pl = nearestPlace(), alt = sosAlt();
  $("sosCopy").disabled = $("sosShare").disabled = false;
  $("sosLoc").innerHTML = `<div class="sos-coord">${lat.toFixed(5)}, ${lon.toFixed(5)}</div>
    <div class="sos-dms">${dms(lat, "N", "Z")} · ${dms(lon, "O", "W")}</div>
    <div class="sos-facts">
      <div><span>Nauwkeurig</span><b>± ${Math.round(acc)} m</b></div>
      <div><span>Hoogte</span><b>${alt != null ? `ca. ${alt} m` : "onbekend"}</b></div>
      <div style="grid-column:1/-1"><span>Waar</span><b>${pl ? esc(pl.txt) : "Niet bij een piste of lift"}${S.area ? ` · ${esc(S.area.row[1])}` : ""}${cc && COUNTRY[cc] ? ` · ${COUNTRY[cc]}` : ""}</b></div>
    </div>`;
}
function openSos(){ buzz("medium"); $("sos").hidden = false; if(S.watch==null) startWatch(); renderSos(); clearInterval(sosTimer); sosTimer = setInterval(renderSos, 3000); }
function closeSos(){ $("sos").hidden = true; clearInterval(sosTimer); }
$("sosBtn").onclick = openSos;
$("colToggle")?.addEventListener("change", e => { showCollected(e.target.checked); syncLayerChips(); });
$("sosClose").onclick = closeSos;
$("sosCopy").onclick = async () => {
  if(!S.pos) return;
  try{ await navigator.clipboard.writeText(tr(sosText())); toast("Locatie gekopieerd. Plak hem in een bericht."); }
  catch(e){ toast("Kopiëren lukte niet. Lees de coördinaten voor."); }
};
$("sosShare").onclick = async () => {
  if(!S.pos) return;
  if(navigator.share){ try{ await navigator.share({title:tr("Mijn locatie (noodgeval)"), text:tr(sosText())}); }catch(e){} }
  else $("sosCopy").click();
};
document.addEventListener("keydown", e => { if(e.key==="Escape" && !$("sos").hidden) closeSos(); });

// ================= open en dicht vandaag =================
const todayKey = (d = new Date()) => { return `${d.getFullYear()}${String(d.getMonth()+1).padStart(2,"0")}${String(d.getDate()).padStart(2,"0")}`; };
const statusStoreKey = id => `pp-status:${id}:${todayKey()}`;
const closedKeys = () => { const A = S.area; return A ? [...A.groups.values()].filter(g => g.edges.some(i => S.closed.has(i))).map(g => g.key) : []; };
// open of dicht zetten gaat altijd per hele lift of hele piste
function setClosed(edgeIdxs, closed){
  const A = S.area, keys = new Set(edgeIdxs.map(i => A.edges[i].key).filter(Boolean));
  for(const k of keys) for(const i of A.groups.get(k).edges) closed ? S.closed.add(i) : S.closed.delete(i);
  if(closed && S.target?.edges.some(i => S.closed.has(i))) S.target = null;
}
function applyKeys(keys){
  const A = S.area; S.closed = new Set();
  for(const k of keys){ const g = A.groups.get(k); if(g) g.edges.forEach(i => S.closed.add(i)); }
}
function loadStatus(){
  let keys = [];
  try{ keys = JSON.parse(localStorage.getItem(statusStoreKey(S.area.id)) || "[]"); }catch(e){}
  applyKeys(keys);
  // oude dagen opruimen
  try{ for(let i = localStorage.length - 1; i >= 0; i--){ const k = localStorage.key(i); if(k?.startsWith("pp-status:") && !k.endsWith(":" + todayKey())) localStorage.removeItem(k); } }catch(e){}
}
function persistStatus(){
  if(!S.area) return;
  const keys = closedKeys();
  try{ keys.length ? localStorage.setItem(statusStoreKey(S.area.id), JSON.stringify(keys)) : localStorage.removeItem(statusStoreKey(S.area.id)); }catch(e){}
  $("statusCount").hidden = !keys.length; $("statusCount").textContent = keys.length;
}

// delen: #<gebied>/s/<datum>/<nummers van dichte groepen>
let pendingShare = null;
function parseShareHash(){
  const [id, tag, date, list] = location.hash.slice(1).split("/");
  if(tag === "s" && id) pendingShare = {id, date, list:list || ""};
  if(tag === "g" && date) G.pending = date.toUpperCase().replace(/[^A-Z0-9]/g, "");
}
function applyPendingShare(){
  if(!pendingShare || pendingShare.id !== S.area.id) return;
  const {date, list} = pendingShare; pendingShare = null;
  if(date !== todayKey()){
    const nice = `${date.slice(6,8)}-${date.slice(4,6)}`;
    setTimeout(() => toast(`Deze gedeelde status is van ${nice}, niet van vandaag. Niet toegepast.`, 4500), 600);
    return;
  }
  const keys = list.split(".").filter(Boolean).map(x => S.area.groupKeys[parseInt(x, 36)]).filter(Boolean);
  applyKeys(keys);
  setTimeout(() => toast(keys.length ? `Status van je groep geladen: ${keys.length} ${keys.length===1 ? "lift of piste" : "liften en pistes"} dicht.` : "Status van je groep geladen: alles open.", 4000), 600);
}
function shareUrl(){
  const A = S.area, list = closedKeys().map(k => A.groupKeys.indexOf(k)).filter(i => i >= 0).map(i => i.toString(36)).join(".");
  return `${location.origin}${location.pathname}#${A.id}/s/${todayKey()}/${list}`;
}
window.addEventListener("hashchange", () => {
  const before = pendingShare; parseShareHash();
  if(G.pending){
    const code = G.pending; G.pending = null;
    if(code !== G.code) askJoin(code);
    try{ history.replaceState(null, "", "#" + (S.area?.id || "")); }catch(e){}
    return;
  }
  if(!pendingShare || pendingShare === before) return;
  if(S.area && pendingShare.id === S.area.id){ applyPendingShare(); drawPistes(); update(); if(!$("status").hidden) renderStatus(); }
  else openArea(pendingShare.id);
  try{ history.replaceState(null, "", "#" + (S.area?.id || "")); }catch(e){}
});

// weerrisico: hoge liften bij harde wind
function computeRisk(c, fresh){
  // zonder gemeten windstoten rekenen we met de gemiddelde wind en lagere grenzen (45 en 62 km/u in plaats van 65 en 90 km/u aan stoten)
  const noGust = c.wind_gusts_10m == null, k = noGust ? 65 / 45 : 1;
  const A = S.area, gust = Math.round((noGust ? c.wind_speed_10m : c.wind_gusts_10m) * k || 0), top = A.row[10] ?? 0, before = S.risk?.lifts.size || 0;
  const AERIAL = new Set(["gondola","cable_car","chair_lift","mixed_lift"]);
  const lifts = new Set();
  if(gust >= 65){
    for(const g of A.groups.values()){
      if(g.t !== "l" || !AERIAL.has(g.e.kind)) continue;
      if(gust >= 90 || (g.top ?? 0) >= top - 500) g.edges.forEach(i => lifts.add(i));
    }
  }
  S.risk = {lifts, gust, fresh, reason:noGust ? trf("wind {0} km/u op {1} m", Math.round(c.wind_speed_10m), top) : trf("windstoten tot {0} km/u op {1} m", gust, top)};
  if(lifts.size || before){ drawPistes(); update(); }
  if(!$("status").hidden) renderStatus();
}

let stTab = "l";
const groupName = g => g.t==="l" ? uc(g.e.name || (g.e.ref ? `${LIFT[g.e.kind]||"lift"} ${g.e.ref}` : LIFT[g.e.kind]||"lift")) : uc(pisteLabel(g.e));
function statusSummary(){
  const A = S.area, keys = closedKeys(), nl = keys.filter(k => A.groups.get(k).t==="l").length, np = keys.length - nl;
  $("statusSummary").innerHTML = keys.length
    ? `Volgens jou dicht: <b>${nl} ${nl===1 ? "lift" : "liften"}</b> en <b>${np} ${np===1 ? "piste" : "pistes"}</b>. Routes gaan hier omheen.`
    : `<span>Alles staat op <b>open</b>.</span> Zet dicht wat vandaag dicht is; de routes houden er rekening mee.`;
}
function renderStatus(){
  const A = S.area; if(!A) return;
  const d = new Date();
  $("statusDate").textContent = `${A.row[1]} · ${d.toLocaleDateString(LOCALE, {weekday:"long", day:"numeric", month:"long"})}`;
  const site = A.row[11];
  $("officialLink").href = site || `https://www.google.com/search?q=${encodeURIComponent(A.row[1] + " liftstatus")}`;
  $("officialTxt").textContent = site ? "Officiële liftstatus" : "Zoek liftstatus";
  statusSummary();
  // weerwaarschuwing
  const R = S.risk, riskOpen = R ? [...R.lifts].filter(i => !S.closed.has(i)) : [];
  const nRisk = R ? new Set([...R.lifts].map(i => A.edges[i].key)).size : 0;
  $("riskBox").innerHTML = R && nRisk ? `<div class="risk"><p>${I("wind")}<span><strong>${nRisk} ${nRisk===1 ? "lift is" : "liften zijn"} mogelijk dicht door wind</strong> (${R.reason}). Hoge gondels en stoeltjesliften stoppen vaak vanaf 60–80 km/u.</span></p>
      ${riskOpen.length ? `<button type="button" class="btn ghost" id="riskApply">${I("ban")}Zet ze op dicht</button>` : ""}</div>`
    : R && R.fresh >= 30 ? `<div class="risk"><p>${I("snow")}<span><strong>${Math.round(R.fresh)} cm verse sneeuw</strong> in 24 uur. Hoge pistes en liften gaan dan vaak later open vanwege lawinewerk.</span></p></div>` : "";
  $("riskApply")?.addEventListener("click", () => { setClosed([...R.lifts], true); drawPistes(); update(); renderStatus(); toast("Liften met windrisico op dicht gezet."); });
  document.querySelectorAll("#statusTab button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.v===stTab)));
  // lijst
  const q = norm($("statusQ").value.trim());
  let list = [...A.groups.values()].filter(g => g.t===stTab && (stTab==="l" || !g.key.startsWith("e|")));
  if(q) list = list.filter(g => norm(groupName(g) + " " + (g.e.ref||"")).includes(q));
  const num = g => { const m = /^(\d+)/.exec(g.e.ref || ""); return m ? +m[1] : 9999; };
  list.sort(stTab==="l" ? (a, b) => groupName(a).localeCompare(groupName(b), "nl") : (a, b) => num(a) - num(b) || groupName(a).localeCompare(groupName(b), "nl"));
  $("statusList").innerHTML = list.map(g => {
    const off = g.edges.some(i => S.closed.has(i)), risk = g.t==="l" && g.edges.some(i => R?.lifts.has(i));
    const node = g.t==="l" ? `<span class="node liftnode">${liftIc(g.e.kind)}</span>` : `<span class="node${isDark(g.e.diff) ? " dark" : ""}" style="--c:${DIFF[g.e.diff].col}">${esc(g.e.ref) || I("ski")}</span>`;
    const fl = g.t==="r" ? flagsOf(g.edges).filter(x => x !== "g").map(x => FLAG[x][0].toLowerCase()) : [];
    const meta = g.t==="l" ? `${uc(LIFT[g.e.kind]||"lift")} · ${km(g.len)}${g.top!=null && g.top >= 0 ? ` · tot ${g.top} m` : ""}` : `${uc(DIFF[g.e.diff].nl)} · ${km(g.len)}${fl.length ? " · " + fl.join(" · ") : ""}`;
    return `<li class="${off ? "off" : ""}" data-k="${esc(g.key)}">${node}<span><span class="st-name">${esc(groupName(g))}</span><span class="st-meta">${meta}</span>${risk && !off ? `<span class="risk-tag">${I("wind")}Mogelijk dicht door wind</span>` : ""}</span>
      <label class="switch" title="${off ? "Dicht" : "Open"}"><input type="checkbox" ${off ? "" : "checked"} aria-label="${esc(groupName(g))} open"><i></i></label></li>`;
  }).join("") || `<li class="empty" style="display:block;padding:14px 6px">Niets gevonden${q ? ` voor "${esc($("statusQ").value)}"` : ""}.</li>`;
  $("statusList").querySelectorAll("li[data-k] input").forEach(inp => inp.onchange = () => {
    const li = inp.closest("li"), g = A.groups.get(li.dataset.k);
    setClosed(g.edges, !inp.checked); li.classList.toggle("off", !inp.checked);
    drawPistes(); update(); statusSummary();
  });
}
function openStatus(){ if(!S.area) return; $("status").hidden = false; $("sharePanel").hidden = true; renderStatus(); }
function closeStatus(){ $("status").hidden = true; }
$("statusBtn").onclick = openStatus;
$("statusClose").onclick = closeStatus;
$("statusQ").addEventListener("input", renderStatus);
document.querySelectorAll("#statusTab button").forEach(b => b.onclick = () => { stTab = b.dataset.v; renderStatus(); });
$("statusReset").onclick = e => { if(!S.closed.size) return; if(!tapTwice(e.currentTarget, "Tik nog een keer om alles weer op open te zetten.")) return; S.closed = new Set(); drawPistes(); update(); renderStatus(); toast("Alles staat weer op open."); };
document.addEventListener("keydown", e => { if(e.key==="Escape" && !$("status").hidden) closeStatus(); });
$("shareStatus").onclick = () => {
  const url = shareUrl(), p = $("sharePanel");
  p.hidden = !p.hidden; if(p.hidden) return;
  try{ const qr = qrcode(0, "M"); qr.addData(url); qr.make(); $("qrBox").innerHTML = qr.createSvgTag({cellSize:4, margin:0, scalable:true}); }
  catch(e){ $("qrBox").innerHTML = `<small class="empty">QR-code lukte niet. Stuur de link.</small>`; }
};
$("shareCopy").onclick = async () => {
  try{ await navigator.clipboard.writeText(shareUrl()); toast("Link gekopieerd. Plak hem in de groepsapp."); }
  catch(e){ toast("Kopiëren lukte niet."); }
};
$("shareSend").onclick = async () => {
  const url = shareUrl(), n = closedKeys().length;
  const text = `Liftstatus ${S.area.row[1]} vandaag: ${n ? `${n} ${n===1 ? "lift of piste" : "liften en pistes"} dicht` : "alles open"}. Open in Skipilot:`;
  if(navigator.share){ try{ await navigator.share({title:tr("Liftstatus vandaag"), text:tr(text), url}); }catch(e){} }
  else $("shareCopy").click();
};

// ================= groep =================
// Telefoons in een groep praten via ntfy.sh: elk bericht is een klein JSON-pakket op een geheim kanaal.
const NTFY = "https://ntfy.sh/";
const POS_MIN_MOVE = 60, POS_MIN_SEC = 60, POS_MAX_SEC = 300, POS_DAILY_SOFT = 180;   // zuinig met de gratis daglimiet
const G = {code:null, name:"", id:null, follow:true, sharePos:true, es:null, members:new Map(), planTs:0, plan:null,
           lastPos:null, conn:"", pending:null, planTimer:null};
try{ const g = JSON.parse(localStorage.getItem("pp-group") || "null");
  if(g) Object.assign(G, {code:g.code||null, name:g.name||"", id:g.id||null, follow:g.follow ?? true, sharePos:g.sharePos ?? true}); }catch(e){}
if(!G.id) G.id = Math.random().toString(36).slice(2, 10);
const gSave = () => { try{ localStorage.setItem("pp-group", JSON.stringify({code:G.code, name:G.name, id:G.id, follow:G.follow, sharePos:G.sharePos})); }catch(e){} };
const gTopic = () => "pistenplanner-" + G.code.toLowerCase();
const COLORS = ["#7C3AED","#DB2777","#0891B2","#EA580C","#16A34A","#4F46E5","#CA8A04","#DC2626"];
const gColor = id => COLORS[[...String(id)].reduce((s, c) => s + c.charCodeAt(0), 0) % COLORS.length];
const newCode = () => { const a = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"; let s = ""; const r = crypto.getRandomValues(new Uint8Array(8)); r.forEach(x => s += a[x % a.length]); return s; };
const memberLayer = L.layerGroup().addTo(map);

function sentToday(add){
  const k = "pp-sent:" + todayKey(); let n = 0;
  try{ n = +(localStorage.getItem(k) || 0) + (add || 0); if(add) localStorage.setItem(k, n); }catch(e){}
  return n;
}
// Groepsberichten (met je locatie) versleuteld: de sleutel komt uit de groepscode, het kanaal is een hash daarvan.
// ntfy.sh ziet dus alleen onleesbare tekst en kan de code niet uit de kanaalnaam halen. Zonder WebCrypto: het oude kanaal.
const gCry = {code:null, key:null, topic:null};
const b64 = u8 => btoa(String.fromCharCode(...u8)), unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
// De sleutel volgt uit de groepscode. Eén berekening per code: wie tegelijk vraagt (verbinden en het eerste bericht) wacht op dezelfde,
// anders ging dat eerste bericht onversleuteld naar het oude kanaal.
function gKeys(code = G.code){
  if(gCry.code === code && gCry.p) return gCry.p;
  gCry.code = code;
  return gCry.p = (async () => {
    const k = {code, key:null, topic:null};
    try{
      if(!code || !crypto?.subtle) throw 0;
      const enc = new TextEncoder(), base = await crypto.subtle.importKey("raw", enc.encode(code), "PBKDF2", false, ["deriveKey"]);
      k.key = await crypto.subtle.deriveKey({name:"PBKDF2", salt:enc.encode("skipilot-groep-v2"), iterations:120000, hash:"SHA-256"}, base, {name:"AES-GCM", length:256}, false, ["encrypt", "decrypt"]);
      const h = new Uint8Array(await crypto.subtle.digest("SHA-256", enc.encode("skipilot-kanaal-v2:" + code)));
      k.topic = "skipilot-g-" + [...h.slice(0, 12)].map(x => x.toString(16).padStart(2, "0")).join("");
    }catch(e){ k.key = null; k.topic = null; }
    return k;
  })();
}
async function gSeal(obj, code = G.code){
  const k = await gKeys(code); if(!k.key) return JSON.stringify(obj);
  const iv = crypto.getRandomValues(new Uint8Array(12)), ct = new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM", iv}, k.key, new TextEncoder().encode(JSON.stringify(obj))));
  return JSON.stringify({e:2, iv:b64(iv), c:b64(ct)});
}
// Oudere versies stuurden hun aanmelding onversleuteld naar het oude kanaal. Daarvan nemen we alleen aan- en afmelden aan (een naam);
// posities, routes en berichten tellen uitsluitend versleuteld.
async function gOpen(raw, topic){
  const m = JSON.parse(raw), k = await gKeys();
  if(m.e !== 2){ if(!k.key) return m;
    return G.code && topic === gTopic() && m.v === 1 && m.id && (m.t === "hello" || m.t === "bye") ? {v:1, id:m.id, name:m.name, ts:m.ts, t:m.t} : null; }
  if(!k.key) return null;
  try{ return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:"AES-GCM", iv:unb64(m.iv)}, k.key, unb64(m.c)))); }catch(e){ return null; }
}
async function gSend(obj){
  if(!G.code) return false;
  const code = G.code, legacy = gTopic();   // vastgehouden: de code kan tijdens het versleutelen al gewist zijn (groep verlaten)
  const msg = await gSeal({v:1, id:G.id, name:G.name, ts:Date.now(), ...obj}, code);
  try{
    const r = await fetch(NTFY + ((await gKeys(code)).topic || legacy), {method:"POST", body:msg, keepalive:true});
    if(r.status === 429){ G.conn = "De gratis dienst is even overbelast. Probeer het over een paar minuten opnieuw."; renderGroup(); return false; }
    if(r.ok) sentToday(1);
    return r.ok;
  }catch(e){ return false; }
}
async function gConnect(){
  if(!G.code) return;
  G.es?.close();
  G.members = new Map();
  G.conn = "Verbinden…"; renderGroup();
  const k = await gKeys(); if(!G.code) return;
  const topic = k.topic ? k.topic + "," + gTopic() : gTopic();   // ook het oude kanaal: daar melden oudere versies zich aan
  const es = new EventSource(`${NTFY}${topic}/sse?since=3h`);
  G.es = es;
  es.onopen = () => { G.conn = ""; renderGroup(); gHello(); };
  es.onerror = () => { G.conn = navigator.onLine ? "Verbinding met de groep herstellen…" : "Geen internet. Je ziet de groep weer zodra je verbinding hebt."; renderGroup(); };
  es.onmessage = async ev => {
    let m, d; try{ m = JSON.parse(ev.data); if(m.event !== "message") return; d = await gOpen(m.message, m.topic); if(!d) return; d.srv = m.time * 1000; }catch(e){ return; }
    if(!d || d.v !== 1 || !d.id) return;
    gHandle(d);
  };
}
// Je aanmelding: één keer per groep en per sessie. Kwam hij niet aan (geen bereik, dienst overbelast), dan opnieuw zodra de verbinding er is.
async function gHello(){
  if(!G.code || G.helloOk === G.code || G.helloBusy) return;
  G.helloBusy = true; const code = G.code, ok = await gSend({t:"hello"}); G.helloBusy = false;
  if(ok && G.code === code) G.helloOk = code;
}
function gHandle(d){
  // iemand meldt zich net aan: kort laten weten dat jij er ook bent, zodat de nieuwkomer iedereen ziet (ook wie geen positie deelt).
  // Op "here" volgt geen antwoord, dus geen kettingreactie; meerdere aanmeldingen tegelijk krijgen samen één antwoord.
  if(d.t === "hello" && d.id !== G.id && G.code && Date.now() - (d.srv || d.ts || 0) < 60000 && sentToday() <= POS_DAILY_SOFT){
    clearTimeout(G.hereTimer); G.hereTimer = setTimeout(() => gSend({t:"here"}), 500 + Math.random() * 1500); }
  if(d.t === "msg" || d.t === "meet") groupExtra(d);
  if(d.t === "bye"){ G.members.delete(d.id); drawMembers(); renderGroup(); return; }
  if(d.id !== G.id){
    const m = G.members.get(d.id) || {id:d.id};
    m.name = String(d.name || "?").slice(0, 20); m.seen = Math.max(m.seen || 0, d.ts || 0);
    if(d.t === "pos" && (!m.posTs || d.ts > m.posTs)){ m.lat = +d.lat; m.lon = +d.lon; m.posTs = d.ts; if(d.dk != null){ m.dk = +d.dk; m.dh = +d.dh; m.dv = +d.dv || 0; m.dr = +d.dr || 0; } }
    G.members.set(d.id, m);
  }
  if(d.t === "plan" && d.ts > G.planTs){
    G.planTs = d.ts; G.plan = d;
    // een plan van vóór het openen van de app laat je route met rust: je ziet het wel in de groep en kunt het daar overnemen
    if(d.ts < (G.adoptAfter || 0)){ drawMembers(); renderGroup(); return; }
    // bij het opnieuw verbinden komen oude berichten snel achter elkaar binnen: alleen de laatste toepassen
    clearTimeout(G.planTimer); G.planTimer = setTimeout(async () => {
      const p = G.plan; await adoptPlan(p);
      if(p.go && p.id !== G.id && G.follow && Date.now() - (p.srv || p.ts) < 120000){ goBanner(p); watchPush("group"); }
    }, 500);
  }
  drawMembers(); renderGroup();
}
async function adoptPlan(d){
  if(!d || !G.follow || d.id === G.id) { renderGroup(); return; }
  if(!S.area || S.area.id !== d.area){ if(!S.index.some(r => r[0] === d.area)) return; await openArea(d.area, {keepView:false}); }
  const A = S.area;
  applyKeys((d.closed || []).map(i => A.groupKeys[i]).filter(Boolean));
  S.wps = wpsIn(d.wps); if(S.draw) stopDraw();
  S.via = Number.isInteger(d.via) && A.nodes[d.via] ? d.via : null;
  if(d.dk === "t" && A.edges[d.de]){ S.target = chainFrom(d.de); S.to = S.target.end; }
  else if(Number.isInteger(d.to) && A.nodes[d.to]){ S.target = null; S.to = d.to; }
  if(S.pos){ S.fromMe = true; S.from = nearestNode(S.pos.lat, S.pos.lon).n; }
  else if(S.from == null || (S.via != null && d.to === d.from)) S.from = d.from;
  if(S.via != null && d.to === d.from && !S.pos) S.to = S.from;
  S.planBy = d.name;
  drawPistes(); update(); fitRoute();
  if(d.go) return;   // de startbalk vertelt het al
  toast(`${d.name} heeft de route gekozen. Jouw route staat klaar.`, 3500);
  speak(`${d.name} heeft een nieuwe route gekozen.`);
}
function planMsg(){
  const A = S.area;
  const closed = closedKeys().map(k => A.groupKeys.indexOf(k)).filter(i => i >= 0);
  const plan = {t:"plan", area:A.id, from:S.from, to:S.to, via:S.via, dk:S.target ? "t" : "n", de:S.target ? S.target.e.i : null, closed,
                wps: S.wps.length ? wpsOut() : undefined,
                label: S.wps.length ? `Getekende route (${S.wps.length} punten)` : S.target ? `Skiën: ${S.target.label}` : nodeLabel(S.to)};
  return plan;
}
async function sendPlan(){
  if(!G.code || !S.area || (S.to == null && !S.target)){ toast("Kies eerst een bestemming of piste."); return; }
  const plan = planMsg(), ok = await gSend(plan);
  if(ok){ G.planTs = Date.now(); G.plan = {...plan, name:G.name, id:G.id, ts:G.planTs}; S.planBy = null; renderGroup(); update(); toast("Route gestuurd naar de groep."); }
  else toast("Versturen lukte niet. Controleer je verbinding.");
}
// één persoon start de route voor de hele groep: iedereen krijgt de route en de navigatie gaat tegelijk aan
async function startAll(){
  if(!requirePro("group")) return;
  if(!G.code || !S.area || (S.to == null && !S.target)){ toast("Kies eerst een bestemming of piste."); return; }
  const plan = {...planMsg(), go:true}, ok = await gSend(plan);
  if(!ok){ toast("Versturen lukte niet. Controleer je verbinding."); return; }
  G.planTs = Date.now(); G.plan = {...plan, name:G.name, id:G.id, ts:G.planTs}; S.planBy = null;
  $("group").hidden = true; renderGroup();
  if(!S.follow) toggleFollow(); else update();
  toast("Route gestart voor de hele groep.");
}
// bij de anderen: balk met aftelling; zonder eerdere tik staat de telefoon spraak en scherm-aan niet toe, dan één tik
let goTimer = null;
function goBanner(p){
  clearInterval(goTimer); $("goBanner")?.remove();
  if(S.follow){ toast(`${p.name} heeft de route voor iedereen gestart.`, 3500); speak(`${p.name} heeft de route gestart.`); return; }
  const auto = navigator.userActivation ? navigator.userActivation.hasBeenActive : true;
  const div = document.createElement("div"); div.id = "goBanner"; div.className = "go-banner"; div.setAttribute("role", "alertdialog");
  div.innerHTML = `<span class="go-ic">${I("group")}</span><div class="go-txt"><b>${esc(p.name)} start de route</b><span id="goCount">${auto ? "Navigatie start over 5 s" : "Tik om mee te doen."}</span></div>
    <div class="go-btns"><button type="button" class="btn primary" id="goNow">${I("play")}${auto ? "Nu starten" : "Meedoen"}</button><button type="button" class="btn ghost" id="goSkip">Niet meedoen</button></div>`;
  document.body.appendChild(div); navigator.vibrate?.([200, 100, 200]);
  const close =() => { clearInterval(goTimer); div.remove(); };
  const go = () => { close(); if(!S.follow){ if(!S.wps.length) S.fromMe = true; toggleFollow(); } };
  $("goNow").onclick = go; $("goSkip").onclick = close;
  if(auto){
    speak(`${p.name} start de route. Navigatie start over vijf seconden.`);
    let n = 5; goTimer = setInterval(() => { n--; if(n <= 0) go(); else $("goCount").textContent = tr(`Navigatie start over ${n} s`); }, 1000);
  }
}
function groupOnPos(){
  if(!G.code || !G.sharePos || !S.pos) return;
  const now = Date.now(), last = G.lastPos;
  const moved = last ? meters(last.lat, last.lon, S.pos.lat, S.pos.lon) : Infinity, dt = last ? (now - last.t)/1000 : Infinity;
  const minSec = (sentToday() > POS_DAILY_SOFT ? 600 : POS_MIN_SEC) * (saving() ? 3 : 1);   // batterij sparen: groep minder vaak
  if(dt >= POS_MAX_SEC || (moved >= POS_MIN_MOVE && dt >= minSec)){
    G.lastPos = {lat:S.pos.lat, lon:S.pos.lon, t:now};
    const sm = D.rec ? D.day?.sum : null;
    gSend({t:"pos", lat:+S.pos.lat.toFixed(5), lon:+S.pos.lon.toFixed(5), ...(sm && sm.n > 1 ? {dk:+sm.km.toFixed(1), dh:Math.round(sm.hm), dv:Math.round(sm.vmax), dr:sm.runs} : {})});
  }
}
const ago = ts => { const m = Math.round((Date.now() - ts)/60000); return m < 1 ? "nu" : m < 60 ? `${m} min geleden` : `${Math.floor(m/60)} u geleden`; };
function placeOf(lat, lon){
  const A = S.area; if(!A) return null;
  const p = [lat, lon]; let best = null;
  for(const e of A.edges){ if(e.t==="w") continue; for(let k = 0; k < e.pts.length-1; k++){ const r = segDist(p, e.pts[k], e.pts[k+1]); if(!best || r.d < best.d) best = {d:r.d, e}; } }
  if(!best || best.d > 400) return null;
  const e = best.e; return (best.d < 50 ? "op " : "bij ") + (e.t==="l" ? liftLabel(e).replace(/^de /, "") : pisteLabel(e).replace(/^de /, ""));
}
function drawMembers(){
  memberLayer.clearLayers();
  for(const m of G.members.values()){
    if(m.lat == null) continue;
    const stale = Date.now() - m.posTs > 10*60000;
    L.marker([m.lat, m.lon], {interactive:false, keyboard:false, zIndexOffset:900, icon:L.divIcon({className:"", iconSize:[30,30], iconAnchor:[15,15],
      html:`<div class="mem-wrap${stale ? " stale" : ""}"><div class="mem" style="--c:${gColor(m.id)}">${esc(m.name.charAt(0).toUpperCase())}</div><span class="mem-name">${esc(m.name)}</span></div>`})}).addTo(memberLayer);
  }
  const n = G.members.size;
  $("groupCount").hidden = !G.code; $("groupCount").textContent = n + 1;
}
function renderGroup(){
  const inG = !!G.code;
  $("groupOut").hidden = inG; $("groupIn").hidden = !inG;
  $("groupLabel").textContent = inG ? "Jouw groep" : "Samen skiën";
  $("groupTitle").textContent = inG ? `Groep ${G.code}` : "Groep";
  $("gName").value = $("gName").value || G.name;
  if(!inG) return;
  $("gCodeShow").textContent = G.code;
  $("gFollow").checked = G.follow; $("gSharePos").checked = G.sharePos;
  $("gConn").textContent = G.conn; $("gConn").hidden = !G.conn;
  const p = G.plan;
  $("gPlan").innerHTML = p ? `${p.id === G.id ? "<b>Jij</b> hebt" : `<b>${esc(p.name)}</b> heeft`} de route gekozen: <b>${esc(p.label || "bestemming")}</b> · ${ago(p.ts)}` : "";
  const me = `<li><div class="mem" style="--c:${gColor(G.id)}">${esc((G.name || "?").charAt(0).toUpperCase())}</div><span><b>${esc(G.name || "Jij")} (jij)</b><small>${S.pos ? esc(placeOf(S.pos.lat, S.pos.lon) || "positie gedeeld") : G.sharePos ? "positie nog onbekend" : "positie niet gedeeld"}</small></span><span class="ago"></span></li>`;
  const others = [...G.members.values()].sort((a, b) => a.name.localeCompare(b.name, "nl")).map(m => {
    const where = m.lat != null ? (placeOf(m.lat, m.lon) || "in de buurt") : "positie niet gedeeld";
    const dist = m.lat != null && S.pos ? ` · ${km(meters(S.pos.lat, S.pos.lon, m.lat, m.lon))} van je` : "";
    const day = m.dk != null ? ` · vandaag ${kmTxt(m.dk)} km, ${hmTxt(m.dh)} hm` : "";
    return `<li><div class="mem" style="--c:${gColor(m.id)}">${esc(m.name.charAt(0).toUpperCase())}</div><span><b>${esc(m.name)}</b><small>${esc(where)}${dist}${day}</small></span><span class="ago">${ago(m.posTs || m.seen)}</span></li>`;
  }).join("");
  renderRank();
  if(!$("gQuickBox")) $("gRank").insertAdjacentHTML("afterend", `<div id="gQuickBox"></div>`);
  $("gQuickBox").innerHTML = quickHtml(); wireQuick(); drawMeet();
  $("gMembers").innerHTML = me + (others || `<li class="empty empty-li"><div class="empty-ill">${ART("group")}</div><span>Nog niemand anders. Laat ze de code scannen.</span></li>`);
}
// link naar de website (ook vanuit de app); de website opent zelf de app als die op de telefoon staat
function gUrl(){
  const web = /^https?:$/.test(location.protocol) && !/^(localhost|127\.)/.test(location.hostname);
  return `${web ? location.origin + location.pathname : (window.PP_CONFIG?.site || location.origin + location.pathname)}#${S.area?.id || ""}/g/${G.code}`;
}
function gDrawQr(){ try{ const qr = qrcode(0, "M"); qr.addData(gUrl()); qr.make(); $("gQr").innerHTML = qr.createSvgTag({cellSize:4, margin:0, scalable:true}); }catch(e){ $("gQr").innerHTML = ""; } }
function gStart(code){
  const name = $("gName").value.trim();
  if(!name){ toast("Vul eerst je naam in."); $("gName").focus(); return; }
  G.name = name; G.code = code.toUpperCase(); G.plan = null; G.planTs = 0; G.lastPos = null; G.adoptAfter = 0; G.helloOk = null; gSave();   // net meegedaan: het lopende plan van de groep geldt
  gConnect(); gHello(); renderGroup(); gDrawQr(); drawMembers();
  if(G.sharePos && S.watch == null) startWatch();
}
function gLeave(){
  gSend({t:"bye"});   // gSend houdt de code zelf vast, dus het afscheid gaat versleuteld naar het goede kanaal
  G.es?.close(); G.es = null; clearTimeout(G.hereTimer);
  G.code = null; G.helloOk = null; G.members = new Map(); G.plan = null; S.planBy = null; gSave();
  drawMembers(); renderGroup(); update(); toast("Je hebt de groep verlaten.");
}
// Een uitnodigingslink doet je niet vanzelf meedoen: eerst vragen, met de keuze om je positie te delen.
function askJoin(code){
  document.querySelector(".join-ask")?.remove();
  const g = document.createElement("div"); g.className = "dl-gate join-ask"; g.setAttribute("role", "dialog"); g.setAttribute("aria-modal", "true");
  g.innerHTML = `<div class="dl-card"><div class="dl-art">${I("group")}</div><p class="dl-kick">${tr("Uitnodiging")}</p><h2 class="dl-title" data-notr>${trf("Meedoen met groep {0}?", esc(code.toUpperCase()))}</h2>
    <p class="dl-lead">${G.code ? `<span>Je verlaat dan je huidige groep.</span> ` : ""}<span>De groep ziet je naam en de route die je deelt.</span></p>
    <label class="g-field">Jouw naam<input type="text" id="jaName" maxlength="20" placeholder="Bijvoorbeeld Sam" autocomplete="nickname"></label>
    <label class="switch"><span>Mijn positie delen met de groep</span><input type="checkbox" id="jaShare"><i></i></label>
    <button type="button" class="btn primary" id="jaYes">${I("check")}Meedoen</button><button type="button" class="btn ghost" id="jaNo">Niet meedoen</button></div>`;
  document.body.appendChild(g);
  $("jaName").value = G.name || ""; $("jaShare").checked = false;   // delen staat uit tot je het zelf aanzet
  const close = () => { g.classList.add("out"); setTimeout(() => g.remove(), 280); };
  $("jaNo").onclick = close;
  $("jaYes").onclick = () => {
    const name = $("jaName").value.trim(); if(!name){ toast("Vul eerst je naam in."); $("jaName").focus(); return; }
    if(G.code) gLeave();
    G.sharePos = $("jaShare").checked; $("gSharePos").checked = G.sharePos; $("gName").value = name; $("gCode").value = code;
    close(); openGroup(); gStart(code); toast(trf("Je doet mee met groep {0}.", code.toUpperCase()));
  };
}
function openGroup(){ $("group").hidden = false; renderGroup(); if(G.code) gDrawQr(); }
$("groupBtn").onclick = openGroup;
$("groupClose").onclick = () => $("group").hidden = true;
$("gCreate").onclick = () => { if(requirePro("group")) gStart(newCode()); };   // meedoen met een groep is gratis, een groep maken is Pro
$("gJoin").onclick = () => { const c = $("gCode").value.trim().replace(/[^A-Za-z0-9]/g, ""); if(c.length < 4){ toast("Vul de groepscode in."); return; } gStart(c); };
$("gLeave").onclick = gLeave;
$("gSendPlan").onclick = sendPlan;
$("gStartAll").onclick = startAll;
$("gFollow").onchange = e => { G.follow = e.target.checked; gSave(); if(G.follow && G.plan && G.plan.id !== G.id) adoptPlan(G.plan); };
$("gSharePos").onchange = e => { G.sharePos = e.target.checked; gSave(); if(G.sharePos){ G.lastPos = null; if(S.watch == null) startWatch(); else groupOnPos(); } };
$("gCopy").onclick = async () => { try{ await navigator.clipboard.writeText(gUrl()); toast("Link gekopieerd."); }catch(e){ toast("Kopiëren lukte niet."); } };
$("gShare").onclick = () => shareInvite();
document.addEventListener("keydown", e => { if(e.key==="Escape" && !$("group").hidden) $("group").hidden = true; });
setInterval(() => { if(G.code){ drawMembers(); if(!$("group").hidden) renderGroup(); } }, 30000);
window.addEventListener("online", () => { if(G.code && G.es?.readyState === 2) gConnect(); gHello(); });

// ================= route tekenen =================
const wpsOut = () => S.wps.map(w => w.k === "p" ? ["p", w.ei] : ["n", w.n]);
const wpsIn = arr => (arr || []).filter(x => Array.isArray(x) && Number.isInteger(x[1])).map(([k, v]) => k === "p" ? {k:"p", ei:v} : {k:"n", n:v})
  .filter(w => w.k === "p" ? S.area.edges[w.ei]?.t === "r" : !!S.area.nodes[w.n]);
function addWp(w){
  const last = S.wps[S.wps.length-1];
  if(last && last.k === w.k && (w.k === "n" ? last.n === w.n : last.ei === w.ei)){ toast("Dit punt staat er al."); return; }
  S.wps.push(w); S.planBy = null;
  if(S.wps.length > 1 || (S.fromMe && S.pos)){
    if(!computePath()){
      S.wps.pop();
      toast("Dit punt is vanaf het vorige niet over pistes en liften te bereiken. Kies een ander punt.", 3500);
      return;
    }
  }
  update(); renderDrawBar();
}
function renderDrawBar(){
  const n = S.wps.length;
  $("dbUndo").disabled = $("dbClear").disabled = !n;
  if(!n){ $("dbTitle").textContent = "Route tekenen"; $("dbSub").textContent = S.fromMe && S.pos ? "Start bij jou. Tik het eerste punt aan." : "Tik je startpunt aan: een liftstation, kruising of piste"; return; }
  if(!S.path || !S.path.length){ $("dbTitle").textContent = `${n} ${n===1 ? "punt" : "punten"}`; $("dbSub").textContent = "Tik het volgende punt aan"; return; }
  const tot = S.path.reduce((t, x) => t + x.min, 0), kmp = S.path.filter(x => x.e.t==="r").reduce((t, x) => t + x.e.len, 0);
  $("dbTitle").textContent = `${n} punten · ${fmt(tot)}`;
  $("dbSub").textContent = `${(kmp/1000).toFixed(1).replace(".", DEC)} km piste · tik verder of kies Klaar`;
}
function startDraw(){
  if(!S.area) return;
  S.draw = true; S.wps = []; S.target = null; S.via = null; S.planBy = null;
  if(!(S.fromMe && S.pos)) S.from = null;
  S.to = null;
  document.body.classList.add("drawing"); $("drawBtn").classList.add("drawing");
  $("drawBar").hidden = false; map.closePopup(); apply3d();
  if(!isSide()) setSheet(false);
  update(); renderDrawBar();
}
function stopDraw(){
  S.draw = false;
  document.body.classList.remove("drawing"); $("drawBtn").classList.remove("drawing");
  $("drawBar").hidden = true; apply3d();
  if(S.wps.length === 1 && !(S.fromMe && S.pos)) S.wps = [];   // één los punt is nog geen route
  update();
  if(S.path?.length){ fitRoute(); if(!isSide()) setSheet(true); }
}
$("drawBtn").onclick = () => S.draw ? stopDraw() : startDraw();
$("dbDone").onclick = stopDraw;
$("dbUndo").onclick = () => { S.wps.pop(); update(); renderDrawBar(); };
$("dbClear").onclick = () => { S.wps = []; update(); renderDrawBar(); };
document.addEventListener("keydown", e => {
  if(!S.draw) return;
  if(e.key === "Escape") stopDraw();
  if((e.ctrlKey || e.metaKey) && e.key === "z"){ e.preventDefault(); $("dbUndo").click(); }
});

// ================= mijn routes =================
const routesKey = () => `pp-routes:${S.area.id}`;
function loadRoutes(){ try{ return JSON.parse(localStorage.getItem(routesKey()) || "[]"); }catch(e){ return []; } }
function saveRoutes(list){
  const put = () => localStorage.setItem(routesKey(), JSON.stringify(list));
  try{ put(); return true; }catch(e){ pruneStore(true); try{ put(); return true; }catch(e2){ toast("Opslaan lukte niet: de opslag is vol."); return false; } }
}
// elke route kan als reeks punten bewaard worden
function currentWps(){
  if(S.wps.length) return wpsOut();
  if(S.from == null || (S.to == null && !S.target)) return [];
  const out = [["n", S.from]];
  if(S.via != null) out.push(["n", S.via]);
  if(S.target) out.push(["p", S.target.e.i]); else if(S.to !== S.from || S.via != null) out.push(["n", S.to]);
  return out;
}
function renderRoutes(){
  if(!S.area) return;
  const list = loadRoutes();
  $("mrCount").textContent = list.length ? list.length : "";
  $("mrSave").disabled = !S.path?.length;
  $("mrList").innerHTML = list.map((r, i) => `<li><button type="button" class="mr-open" data-i="${i}"><b>${esc(r.name)}</b><small>${r.n} punten · ${fmt(r.min)} · ${r.km.toFixed(1).replace(".", DEC)} km piste</small></button>
    <button type="button" class="icon-btn" data-del="${i}" title="Verwijderen" aria-label="${esc(r.name)} verwijderen"><svg class="ic"><use href="#i-trash"/></svg></button></li>`).join("")
    || `<li class="empty" style="display:block;font-size:13px">Nog geen routes bewaard. Teken of plan een route en bewaar hem hier.</li>`;
  $("mrList").querySelectorAll(".mr-open").forEach(b => b.onclick = () => {
    const r = loadRoutes()[+b.dataset.i]; if(!r) return;
    if(S.draw) stopDraw();
    S.wps = wpsIn(r.wps); S.target = null; S.via = null; S.planBy = null; S.fromMe = false;
    update(); fitRoute(); toast(`Route "${r.name}" geladen.`);
    if(!isSide()) setSheet(false);
  });
  $("mrList").querySelectorAll("[data-del]").forEach(b => b.onclick = () => {
    if(!tapTwice(b, "Tik nog een keer om deze route te verwijderen.")) return;
    const list = loadRoutes(), [r] = list.splice(+b.dataset.del, 1);
    saveRoutes(list); renderRoutes(); toast(`"${r.name}" verwijderd.`);
  });
}
$("mrSave").onclick = () => {
  const wps = currentWps();
  if(!S.path?.length || wps.length < 2){ toast("Teken of plan eerst een route."); return; }
  const name = $("mrName").value.trim() || `Route ${new Date().toLocaleDateString(LOCALE, {day:"numeric", month:"short"})}`;
  const list = loadRoutes();
  list.unshift({name, wps, n:wps.length, ts:Date.now(), min:S.path.reduce((t, x) => t + x.min, 0),
                km:S.path.filter(x => x.e.t==="r").reduce((t, x) => t + x.e.len, 0)/1000});
  if(!saveRoutes(list.slice(0, 30))) return; $("mrName").value = ""; renderRoutes(); toast(`Route "${name}" bewaard.`);
};
$("myRoutes").addEventListener("toggle", renderRoutes);

// ================= skidagboek =================
// Het spoor van de dag: [seconden sinds start, lat*1e5, lon*1e5, hoogte, rand-index, soort (0 los, 1 lift, 2 piste)]
const D = {rec:false, nat:false, day:null, view:null, show:true, awake:false, lastSave:0, lastDraw:0};
try{ const d = JSON.parse(localStorage.getItem("pp-diary") || "null");
  if(d) Object.assign(D, {rec:!!d.rec && d.date === todayKey(), show:d.show ?? true, awake:!!d.awake}); }catch(e){}
D.nat = D.rec && window.PP_STORE === "ios";   // na een herstart eerst ophalen wat de app bewaarde, dan pas nieuwe punten
const dSaveSettings = () => { try{ localStorage.setItem("pp-diary", JSON.stringify({rec:D.rec, date:todayKey(), show:D.show, awake:D.awake})); }catch(e){} };
const dayKey = k => "pp-day:" + k;
const niceDate = k => new Date(+k.slice(0,4), +k.slice(4,6)-1, +k.slice(6,8)).toLocaleDateString(LOCALE, {weekday:"long", day:"numeric", month:"long"});
const trackLayer = L.layerGroup().addTo(map);
function loadDay(k){ try{ return JSON.parse(localStorage.getItem(dayKey(k)) || "null"); }catch(e){ return null; } }
// Opslag: tijdelijke gegevens (bewaard weer, hutten, tellers per dag) mogen weg; je skidagen en instellingen nooit.
// all = alles wat tijdelijk is; anders alleen wat oud is. Geeft het aantal weggegooide sleutels terug.
function pruneStore(all){
  let n = 0;
  try{
    const now = Date.now(), tk = todayKey(), keys = []; for(let i = 0; i < localStorage.length; i++) keys.push(localStorage.key(i));
    for(const k of keys){
      let drop = false;
      if(k.startsWith("pp-wx:")){ if(all) drop = true; else { let t = 0; try{ t = JSON.parse(localStorage.getItem(k)).t || 0; }catch(e){} drop = now - t > 3 * 864e5; } }
      else if(k.startsWith("pp-huts")) drop = all || !k.startsWith(`pp-huts2:${DATA_V}:`);          // hutten van oude kaartgegevens
      else if(/^pp-(gear-|sr-n-|sent:)/.test(k)) drop = !k.endsWith(tk);                              // tellers van eerdere dagen
      else if(k.startsWith("pp-status:")) drop = !k.endsWith(":" + tk);
      if(drop){ localStorage.removeItem(k); n++; }
    }
  }catch(e){}
  return n;
}
function saveDay(day){
  const put = () => localStorage.setItem(dayKey(day.date), JSON.stringify(day));
  try{ put(); return true; }
  catch(e){
    // vol: eerst ruimte maken met wat opnieuw op te halen is, dan nog één keer proberen
    pruneStore(true);
    try{ put(); return true; }
    catch(e2){ if(Date.now() - (D.fullTold || 0) > 60000){ D.fullTold = Date.now(); toast("De opslag is vol: je skidag wordt niet bewaard. Verwijder een paar oude dagen in je skidagboek.", 6000); } return false; }
  }
}
function listDays(){
  const out = [];
  try{ for(let i = 0; i < localStorage.length; i++){ const k = localStorage.key(i); if(k?.startsWith("pp-day:")) out.push(k.slice(7)); } }catch(e){}
  return out.sort().reverse();
}
function today(){
  if(D.day && D.day.date === todayKey()) return D.day;
  D.day = loadDay(todayKey()) || {date:todayKey(), start:Date.now(), area:S.area?.id || null, areaName:S.area?.row[1] || "", pts:[], sum:null};
  return D.day;
}
// punt koppelen aan een piste of lift binnen 35 m; de hoogte komt dan uit de kaart
function matchPoint(lat, lon){
  const A = S.area; if(!A) return null;
  const p = [lat, lon]; let best = null;
  for(const e of A.edges){
    if(e.t === "w") continue;
    // te ver weg om binnen 35 m te kunnen liggen: overslaan (na een ochtend met het scherm uit komen er duizenden punten tegelijk)
    const bb = e.bb ||= e.pts.reduce((b, q) => [Math.min(b[0], q[0]), Math.min(b[1], q[1]), Math.max(b[2], q[0]), Math.max(b[3], q[1])], [90, 180, -90, -180]);
    if(lat < bb[0] - .0005 || lat > bb[2] + .0005 || lon < bb[1] - .001 || lon > bb[3] + .001) continue;
    let acc = 0, hit = null;
    for(let k = 0; k < e.pts.length-1; k++){
      const r = segDist(p, e.pts[k], e.pts[k+1]);
      if(!best || r.d < best.d){ best = {d:r.d, e}; hit = acc + r.t*r.len; }
      acc += r.len;
    }
    if(hit != null){ best.along = hit; best.tot = acc; }
  }
  if(!best || best.d > 35) return null;
  const e = best.e, ea = A.nodes[e.a].ele, eb = A.nodes[e.b].ele;
  const ele = ea != null && eb != null ? ea + (eb - ea) * (best.tot ? best.along / best.tot : 0) : null;
  return {e, ele};
}
// Het gebied van de dag volgt uit waar je echt bent, niet uit welk gebied er open stond toen je de opname startte.
// Punten van buiten het open gebied krijgen rand-index -2 (nog niet bekeken) en worden alsnog gekoppeld als het gebied opengaat.
function dayArea(day, lat, lon){
  const A = S.area; if(!A || day.area === A.id || !A.bounds.pad(.15).contains([lat, lon]) || day.pts.some(p => p[5])) return;
  day.area = A.id; day.areaName = A.row[1]; for(const p of day.pts) p[4] = -2;
}
function dayRematch(day = D.day || loadDay(todayKey())){
  if(!day || !S.area) return false;
  const l = day.pts[day.pts.length - 1]; if(l) dayArea(day, l[1]/1e5, l[2]/1e5);
  if(day.area !== S.area.id) return false;
  let n = 0;
  for(const p of day.pts) if(p[4] === -2){ const m = matchPoint(p[1]/1e5, p[2]/1e5); p[4] = m ? m.e.i : -1; p[5] = m ? (m.e.t === "l" ? 1 : 2) : 0; if(m?.ele != null) p[3] = Math.round(m.ele); n++; }
  if(n){ day.sum = daySummary(day); saveDay(day); }
  return n > 0;
}
function diaryAdd(lat, lon, acc, alt, t = Date.now()){
  if(!D.rec) return;
  const day = today();
  if(!diaryPoint(day, lat, lon, acc, alt, t)) return;
  if(t - D.lastSave > 30000 || day.pts.length % 20 === 0){ D.lastSave = t; day.sum = daySummary(day); saveDay(day); }
  diaryLive();
}
function diaryPoint(day, lat, lon, acc, alt, t){
  if(acc != null && acc > 40) return;                       // te onnauwkeurig
  const last = day.pts[day.pts.length-1], ts = Math.round((t - day.start)/1000);
  if(last){ const dt = ts - last[0], d = meters(last[1]/1e5, last[2]/1e5, lat, lon); if(dt < 4 || (d < 6 && dt < 30)) return; }
  if(!day.area && S.area){ day.area = S.area.id; day.areaName = S.area.row[1]; }
  dayArea(day, lat, lon);
  const known = day.area === S.area?.id, m = known ? matchPoint(lat, lon) : null;
  const ele = m?.ele ?? (alt != null ? alt : (last ? last[3] : null));
  // in een lift is één punt per 20 seconden genoeg: scheelt meer dan de helft van de opslag van een hele dag
  const prev = day.pts[day.pts.length - 2];
  if(m?.e.t === "l" && prev && last[4] === m.e.i && prev[4] === m.e.i && ts - prev[0] < 20) day.pts.pop();
  day.pts.push([ts, Math.round(lat*1e5), Math.round(lon*1e5), ele == null ? null : Math.round(ele), m ? m.e.i : known ? -1 : -2, m ? (m.e.t === "l" ? 1 : 2) : 0]);
  return true;
}
// ---- iPhone: opnemen met het scherm uit ----
// Met de telefoon op slot slaapt deze pagina en komen er geen posities binnen. In de iPhone-app neemt NavPlugin.swift daarom zelf op
// en bewaart de punten; hier halen we ze op zodra dat kan. Pas als ze in je dagboek staan, gooit de app zijn kopie weg.
let trackJob = null;
const trackOn = async on => { const r = await navNative("track", {on}); D.nat = !!(on && r?.on); };
function trackSync(){ return window.PP_STORE !== "ios" ? Promise.resolve() : trackJob ||= trackRun().finally(() => { trackJob = null; }); }
async function trackRun(){
  const r = await navNative("trackTake"); if(!r?.pts) return;
  if(r.pts.length){
    const tk = todayKey(), days = new Map(); let ok = true;
    for(const [t, lat, lon, acc, alt] of r.pts){
      const k = todayKey(new Date(t));
      let day = days.get(k); if(!day){ day = k === tk ? today() : loadDay(k) || {date:k, start:t, area:S.area?.id || null, areaName:S.area?.row[1] || "", pts:[], sum:null}; days.set(k, day); }
      if(!day.pts.length && t < day.start) day.start = t;
      diaryPoint(day, lat, lon, acc, alt, t);
    }
    for(const day of days.values()){ if(day.pts.length){ day.sum = daySummary(day); ok = saveDay(day) && ok; } }
    if(ok) await navNative("trackDone", {n:r.pts.length});
    diaryLive();
  }
  if(r.ended && D.rec) setTimeout(() => { if(D.rec){ stopRec(); toast("Je skidag is vanzelf gestopt: je was drie uur op dezelfde plek.", 5000); } }, 0);
}
setInterval(() => { if(D.nat && document.visibilityState === "visible") trackSync(); }, 5000);
document.addEventListener("visibilitychange", () => { if(document.visibilityState === "visible" && D.nat) trackSync(); });
// "Exacte locatie" uit in de instellingen: dan zit elke positie er kilometers naast en valt er niets op te nemen
let coarseN = 0;
function coarseCheck(acc){
  coarseN = D.rec && acc > 500 ? coarseN + 1 : 0;
  if(coarseN === 5) toast("Je locatie is te onnauwkeurig om je dag op te nemen. Zet Exacte locatie aan voor Skipilot in de instellingen van je telefoon.", 6000);
}
function daySummary(day){
  const P = day.pts, A = day.area && day.area === S.area?.id ? S.area : null;
  const s = {km:0, hm:0, vmax:0, runs:0, lifts:0, secs:0, liftSecs:0, n:P.length, pisteList:[], liftList:[], from:null, to:null,
    jumps:(day.jumps || []).length, airMax:(day.jumps || []).reduce((m, j) => Math.max(m, j[1]), 0)};
  if(P.length < 2){ if(day.sum){ s.pisteList = day.sum.pisteList || []; s.liftList = day.sum.liftList || []; } return s; }
  s.from = day.start + P[0][0]*1000; s.to = day.start + P[P.length-1][0]*1000;
  // hoogte gladstrijken (mediaan van drie), tegen sprongen in de GPS-hoogte
  const ele = P.map((p, i) => { const w = [P[i-1]?.[3], p[3], P[i+1]?.[3]].filter(x => x != null).sort((a, b) => a - b); return w.length ? w[Math.floor(w.length/2)] : null; });
  let inLift = false, gain = 0, liftEdge = -1, drop = 0, prevV = null;
  const lifts = [], pistes = []; let curKey = null, curN = 0;
  const flushPiste = () => { if(curKey && curN >= 2) pistes.push(curKey); curKey = null; curN = 0; };
  for(let i = 1; i < P.length; i++){
    const a = P[i-1], b = P[i], dt = b[0] - a[0]; if(dt <= 0) continue;
    const d = meters(a[1]/1e5, a[2]/1e5, b[1]/1e5, b[2]/1e5), v = d/dt*3.6;
    const de = ele[i-1] != null && ele[i] != null ? ele[i] - ele[i-1] : 0;
    s.secs += Math.min(dt, 300);
    if(a[5] === 1 && b[5] === 1){
      s.liftSecs += Math.min(dt, 300);
      // nieuwe rit: net ingestapt, of direct overgestapt op een andere lift
      if(inLift && b[4] !== liftEdge && a[4] !== b[4]){ if(gain >= 30){ s.lifts++; lifts.push(liftEdge); } inLift = false; }
      if(!inLift){ inLift = true; gain = 0; liftEdge = b[4]; if(drop >= 80) s.runs++; drop = 0; }
      gain += Math.max(0, de); prevV = null;
    } else {
      if(inLift){ inLift = false; if(gain >= 30){ s.lifts++; lifts.push(liftEdge); } }
      if(v < 130 && dt <= 120){
        if(de < 0 || v > 7) s.km += d/1000;
        if(de < 0){ s.hm -= de; drop -= de; }
        // topsnelheid: gemiddelde van twee stukken achter elkaar, zodat één GPS-sprong niet telt
        if(dt >= 2 && dt <= 30){ if(prevV != null) s.vmax = Math.max(s.vmax, (v + prevV)/2); prevV = v; }
      }
    }
    if(A && b[5] === 2){ const k = A.edges[b[4]]?.key; if(k === curKey) curN++; else { flushPiste(); curKey = k; curN = 1; } }
    else flushPiste();
  }
  flushPiste();
  if(inLift && gain >= 30){ s.lifts++; lifts.push(liftEdge); }
  if(drop >= 80) s.runs++;
  if(A){
    const pc = new Map(); for(const k of pistes) if(!k.startsWith("e|")) pc.set(k, (pc.get(k) || 0) + 1);
    s.pisteList = [...pc].map(([k, n]) => { const g = A.groups.get(k); return g ? {ref:g.e.ref, name:uc(pisteLabel(g.e)), diff:g.e.diff, n} : null; }).filter(Boolean);
    const lcnt = new Map(); for(const ei of lifts){ const e = A.edges[ei]; if(!e) continue; const nm = uc(e.name || e.ref || LIFT[e.kind] || "lift"); lcnt.set(nm, (lcnt.get(nm) || 0) + 1); }
    s.liftList = [...lcnt].map(([name, n]) => ({name, n}));
  } else if(day.sum){ s.pisteList = day.sum.pisteList || []; s.liftList = day.sum.liftList || []; }
  return s;
}
const hmTxt = x => Math.round(x).toLocaleString(LOCALE);
const kmTxt = x => x.toFixed(1).replace(".", DEC);
const durTxt = sec => { const m = Math.round(sec/60); return m >= 60 ? `${Math.floor(m/60)}u ${String(m%60).padStart(2,"0")}` : `${m} min`; };
// skidag live op het toegangsscherm en in het Dynamic Island (iOS), hooguit elke 20 seconden bijgewerkt
let dayLiveT = 0, dayLiveOn = false;
function dayLiveNative(day, sum){
  if(!D.rec){ if(dayLiveOn){ dayLiveOn = false; navNative("day", {action:"stop"}); } return; }
  if(Date.now() - dayLiveT < 20000 && dayLiveOn) return; dayLiveT = Date.now(); dayLiveOn = true;
  navNative("day", {action:"update", km:+(sum?.km || 0).toFixed(1), hm:Math.round(sum?.hm || 0), vmax:Math.round(sum?.vmax || 0), runs:sum?.runs || 0,
    since:sum?.from || day?.start || Date.now(), area:day?.areaName || S.area?.row[1] || "", lang:LANG});
}
function diaryLive(){
  const day = D.day && D.day.date === todayKey() ? D.day : loadDay(todayKey());
  const sum = day ? (day.sum = daySummary(day)) : null;
  widgetDay(day, sum, !D.rec); dayLiveNative(day, sum);
  $("diaryRecPill").hidden = !D.rec; document.body.classList.toggle("recording", D.rec);
  $("diaryMini").textContent = sum && sum.n > 1 ? `Vandaag: ${kmTxt(sum.km)} km · ${hmTxt(sum.hm)} hm · ${Math.round(sum.vmax)} km/u` : D.rec ? "Opname loopt. Ga skiën!" : "Houd je skidag bij: kilometers, hoogtemeters en topsnelheid";
  if(Date.now() - D.lastDraw > 3000){ D.lastDraw = Date.now(); drawTrack(); }
  if(D.rec) checkBadges();
  if(!$("diary").hidden) renderDiary();
}
// spoor in stukjes met een kleur naar snelheid (gemiddeld over een paar punten, tegen gps-sprongen)
const SPEED_COLS = [[0, "#2B7FC4"], [20, "#1F9D57"], [35, "#E0A100"], [50, "#F06A1D"], [65, "#D9264B"]];
function speedSegments(day){
  const P = day.pts, out = [];
  for(let i = 1; i < P.length; i++){
    const a = P[Math.max(0, i - 2)], b = P[i], dt = b[0] - a[0];
    let dd = 0; for(let k = Math.max(1, i - 1); k <= i; k++) dd += meters(P[k-1][1]/1e5, P[k-1][2]/1e5, P[k][1]/1e5, P[k][2]/1e5);
    const d2 = meters(a[1]/1e5, a[2]/1e5, b[1]/1e5, b[2]/1e5), kmh = dt > 0 && dt < 60 ? d2 / dt * 3.6 : 0;
    let col = SPEED_COLS[0][1]; for(const [v, c] of SPEED_COLS) if(kmh >= v) col = c;
    if(b[5] === 1) col = "#7C3AED";
    if(meters(P[i-1][1]/1e5, P[i-1][2]/1e5, b[1]/1e5, b[2]/1e5) > 400) continue;   // gat in de gps: geen rechte streep tekenen
    out.push({ll:[[P[i-1][1]/1e5, P[i-1][2]/1e5], [b[1]/1e5, b[2]/1e5]], kmh:b[5] === 1 ? 0 : kmh, col, dd});
  }
  return out;
}
// heatmap: al je sporen in dit gebied samen als gloed (waar skiede je het meest?)
map.createPane("heat").style.cssText = "z-index:395;pointer-events:none";
const heatR = L.canvas({padding:.3, pane:"heat"}), heatLayer = L.layerGroup().addTo(map);
function drawHeat(){
  heatLayer.clearLayers();
  const A = S.area; if(!A || !S.heatOn) return;
  let n = 0;
  for(const d of listDays()){ const x = loadDay(d); if(!x || x.area !== A.id || x.pts.length < 2) continue; n++;
    const ll = x.pts.map(p => [p[1]/1e5, p[2]/1e5]);
    L.polyline(ll, {renderer:heatR, interactive:false, color:"#FF5A1F", weight:10, opacity:.16, lineJoin:"round", lineCap:"round"}).addTo(heatLayer);
    L.polyline(ll, {renderer:heatR, interactive:false, color:"#FFD24A", weight:3, opacity:.35, lineJoin:"round"}).addTo(heatLayer); }
  $("heatInfo").hidden = false;
  $("heatInfo").textContent = n ? `${n} ${n === 1 ? tr("skidag") : tr("skidagen")} ${tr("in dit gebied")}` : tr("Nog geen skidagen in dit gebied.");
}
function drawTrack(){
  trackLayer.clearLayers();
  if(!D.show) return;
  const k = D.view || todayKey(), day = k === todayKey() ? (D.day?.date === k ? D.day : loadDay(k)) : loadDay(k);
  if(!day || day.pts.length < 2) return;
  const pts = day.pts.map(p => [p[1]/1e5, p[2]/1e5]);
  L.polyline(pts, {renderer:svgR, interactive:false, color:"#ffffff", weight:7, opacity:.7, lineJoin:"round"}).addTo(trackLayer);
  // kleur naar snelheid: rustig blauw, via groen en geel naar rood (snel); liften paars
  const segs = speedSegments(day), groups = new Map();
  for(const sg of segs){ const g = groups.get(sg.col) || []; g.push(sg.ll); groups.set(sg.col, g); }
  for(const [col, lines] of groups) L.polyline(lines, {renderer:svgR, interactive:false, color:col, weight:4.5, opacity:.95, lineJoin:"round", lineCap:"round"}).addTo(trackLayer);
  const top = segs.reduce((m, x) => x.kmh > (m?.kmh || 0) && x.kmh < 130 ? x : m, null);
  drawPhotos(day);
  if(top && top.kmh > 8) L.marker(top.ll[1], {interactive:false, keyboard:false, zIndexOffset:500, icon:L.divIcon({className:"", iconSize:[0,0], html:`<span class="top-pin">${I("speed")}${Math.round(top.kmh)} km/u</span>`})}).addTo(trackLayer);
  for(const j of day.jumps || []) if(j[2] != null) L.marker([j[2], j[3]], {interactive:false, keyboard:false, icon:L.divIcon({className:"", iconSize:[0,0], html:`<span class="jump-pin">${I("flag")}${airTxt(j[1])} s</span>`})}).addTo(trackLayer);
}
function renderDiary(){
  const tk = todayKey(), k = D.view || tk, isToday = k === tk;
  const day = isToday ? (D.day?.date === tk ? D.day : loadDay(tk)) : loadDay(k);
  const sum = day ? (day.area === S.area?.id || !day.sum ? daySummary(day) : day.sum) : null;
  $("diaryDate").textContent = `${isToday ? "Vandaag · " : ""}${niceDate(k)}${day?.areaName ? " · " + day.areaName : ""}`;
  $("diaryTitle").textContent = isToday ? "Skidagboek" : "Eerdere dag";
  // bediening
  if(!isToday) $("diaryCtrl").innerHTML = `<button type="button" class="btn ghost" id="dBack">${I("book")}Terug naar vandaag</button>`;
  else if(D.rec) $("diaryCtrl").innerHTML = `<div class="rec-line"><span class="rec-pill">${I("rec")}Opname</span><span>${sum?.from ? `sinds ${new Date(sum.from).toLocaleTimeString(LOCALE, {hour:"2-digit", minute:"2-digit"})} · ` : ""}${day?.pts.length || 0} punten${S.pos ? "" : " · <b>wacht op GPS…</b>"}</span></div>
      <div class="rec-btns"><button type="button" class="btn ghost" id="dPhoto">${I("eye")}${tr("Foto")}</button><button type="button" class="btn stop" id="dStop">${I("stop")}Opname stoppen</button></div>`;
  else $("diaryCtrl").innerHTML = `<button type="button" class="btn primary" id="dStart">${I("rec")}${day?.pts.length ? "Verder opnemen" : "Begin met opnemen"}</button>`;
  $("dStart")?.addEventListener("click", startRec);
  $("dPhoto")?.addEventListener("click", pickPhoto);
  $("dStop")?.addEventListener("click", stopRec);
  $("dBack")?.addEventListener("click", () => { D.view = null; drawTrack(); renderDiary(); });
  // cijfers
  if(sum && sum.n > 1){
    $("diaryStats").innerHTML = `<div class="d-stat big"><b>${kmTxt(sum.km)}<small>km</small></b><span>${I("ski")}geskied</span></div>
      <div class="d-stat"><span>${I("down")}Omlaag</span><b>${hmTxt(sum.hm)}<small>hm</small></b></div>
      <div class="d-stat"><span>${I("speed")}Top</span><b>${Math.round(sum.vmax)}<small>km/u</small></b></div>
      <div class="d-stat"><span>${I("ski")}Afdalingen</span><b>${sum.runs}</b></div>
      <div class="d-stat"><span>${I("lift")}Liften</span><b>${sum.lifts}</b></div>
      <div class="d-stat"><span>${I("clock")}Op de berg</span><b>${durTxt(sum.secs)}</b></div>
      <div class="d-stat"><span>${I("lift")}In de lift</span><b>${durTxt(sum.liftSecs)}</b></div>`;
  } else $("diaryStats").innerHTML = isToday ? `<div class="empty-ill">${ART("skiday")}</div><p class="empty" style="grid-column:1/-1">${D.rec ? "Zodra je beweegt, verschijnen hier je kilometers, hoogtemeters en topsnelheid." : "Tik op <strong>Begin met opnemen</strong> als je gaat skiën. De app houdt dan je dag bij."}</p>` : "";
  // pistes en liften
  const pl = sum?.pisteList || [], ll = sum?.liftList || [];
  $("diaryLists").innerHTML = (pl.length ? `<div class="d-list"><p class="label">Pistes (${pl.length})</p><div class="d-chips">${pl.map(x =>
      `<span class="d-chip${day?.area === S.area?.id ? " link" : ""}" data-pn="${esc(x.name)}"><span class="node${isDark(x.diff) ? " dark" : ""}" style="--c:${DIFF[x.diff]?.col || "#888"}">${esc(x.ref) || I("ski")}</span>${esc(x.name)}${x.n > 1 ? ` <i>${x.n}×</i>` : ""}</span>`).join("")}</div></div>` : "")
    + (ll.length ? `<div class="d-list"><p class="label">Liften (${ll.length})</p><div class="d-chips">${ll.map(x =>
      `<span class="d-chip"><span class="node" style="background:var(--surface);color:var(--p-lift);border:1.5px solid var(--p-lift)">${I("lift")}</span>${esc(x.name)}${x.n > 1 ? ` <i>${x.n}×</i>` : ""}</span>`).join("")}</div></div>` : "")
    + (sum && sum.n > 1 ? `<div class="d-actions"><button type="button" class="btn ghost" id="dShare">${I("share")}Deel mijn dag</button><button type="button" class="btn ghost" id="dGpx">${I("route")}Exporteer GPX</button>${M3.supported && !M3.failed ? `<button type="button" class="btn primary" id="d3d">${I("layers")}Bekijk je dag in 3D</button>` : ""}</div>` : "");
  $("dShare")?.addEventListener("click", () => shareDay(day, sum));
  $("diaryLists").querySelectorAll(".d-chip.link").forEach(c => c.onclick = () => { const g = [...S.area.groups.values()].find(g => g.t === "r" && uc(pisteLabel(g.e)) === c.dataset.pn); if(g) openDetail(g.e.i); });
  $("dGpx")?.addEventListener("click", () => exportGpx(day));
  $("d3d")?.addEventListener("click", () => replayDay(day));
  renderSeason(k); renderBadges();
  $("dShow").checked = D.show; $("dAwake").checked = D.awake;
  // geschiedenis
  const days = listDays();
  $("diaryHistory").innerHTML = days.length ? `<div class="d-hist"><p class="label">Mijn skidagen</p><ul>${days.map(d => {
      const x = loadDay(d), sm = x?.sum;
      return `<li class="${d === k ? "cur" : ""}"><button type="button" class="mr-open" data-d="${d}"><b>${niceDate(d)}</b><small>${esc(x?.areaName || "")}${sm && sm.n > 1 ? ` · ${kmTxt(sm.km)} km · ${hmTxt(sm.hm)} hm` : ""}</small></button>
        <button type="button" class="icon-btn" data-del="${d}" title="Verwijderen" aria-label="Dag verwijderen"><svg class="ic"><use href="#i-trash"/></svg></button></li>`; }).join("")}</ul></div>` : "";
  $("diaryHistory").querySelectorAll(".mr-open").forEach(b => b.onclick = () => {
    D.view = b.dataset.d === tk ? null : b.dataset.d; drawTrack(); renderDiary();
    const x = loadDay(b.dataset.d); if(x?.pts.length > 1) map.fitBounds(L.latLngBounds(x.pts.map(p => [p[1]/1e5, p[2]/1e5])), {...sheetPad(), maxZoom:16});
  });
  $("diaryHistory").querySelectorAll("[data-del]").forEach(b => b.onclick = () => {
    const d = b.dataset.del;
    if(d === tk && D.rec){ toast("Stop eerst de opname van vandaag."); return; }
    if(b.dataset.sure !== "1"){ b.dataset.sure = "1"; b.style.color = "var(--danger)"; toast("Tik nog een keer om deze dag te verwijderen."); return; }
    try{ localStorage.removeItem(dayKey(d)); }catch(e){}
    if(D.day?.date === d) D.day = null;
    if(D.view === d) D.view = null;
    drawTrack(); renderDiary(); diaryLive(); toast("Dag verwijderd.");
  });
}
// je skidag terugkijken op de 3D-kaart: de camera vliegt langs je spoor
// video van je skidag in 3D (9:16, voor Stories): het beeld van de 3D-kaart met je cijfers en het logo eroverheen
async function recordReplay(day, coords, bar){
  const glc = M3.gl?.getCanvas(); if(!glc) return;
  const W = 720, H = 1280, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"), {F, UI} = cardFonts(), sm = daySummary(day);
  const logo = new Image(); logo.src = "icons/logo.svg"; try{ await logo.decode(); }catch(e){}
  const draw = () => {
    const sw = glc.width, sh = glc.height, s = Math.max(W / sw, H / sh), dw = sw * s, dh = sh * s;
    x.drawImage(glc, (W - dw) / 2, (H - dh) / 2, dw, dh);
    const g = x.createLinearGradient(0, 0, 0, 220); g.addColorStop(0, "rgba(8,20,36,.75)"); g.addColorStop(1, "rgba(8,20,36,0)"); x.fillStyle = g; x.fillRect(0, 0, W, 220);
    const g2 = x.createLinearGradient(0, H - 300, 0, H); g2.addColorStop(0, "rgba(8,20,36,0)"); g2.addColorStop(1, "rgba(8,20,36,.8)"); x.fillStyle = g2; x.fillRect(0, H - 300, W, 300);
    x.drawImage(logo, 36, 44, 64, 64); x.fillStyle = "#fff"; x.textAlign = "left"; x.font = `750 38px ${F}`; x.fillText("Skipilot", 116, 84);
    x.font = `600 24px ${UI}`; x.globalAlpha = .85; x.fillText(`${day.areaName || ""} · ${niceDate(day.date)}`.slice(0, 44), 116, 116); x.globalAlpha = 1;
    if(sm?.n > 1){ const st = [[kmTxt(sm.km), "km"], [hmTxt(sm.hm), "hm"], [String(Math.round(sm.vmax)), "km/u"], [String(sm.runs), tr("afdalingen")]];
      st.forEach(([v, u], i) => { const X = 40 + i * 166; x.font = `800 46px ${F}`; x.fillText(v, X, H - 92); x.font = `600 22px ${UI}`; x.globalAlpha = .85; x.fillText(u, X, H - 58); x.globalAlpha = 1; }); }
  };
  const gl = M3.gl; gl.on("render", draw);
  const mime = ["video/mp4;codecs=avc1", "video/mp4", "video/webm;codecs=vp9", "video/webm"].find(m => MediaRecorder.isTypeSupported?.(m)) || "";
  const rec = new MediaRecorder(c.captureStream(30), mime ? {mimeType:mime, videoBitsPerSecond:5e6} : undefined), parts = [];
  rec.ondataavailable = e => e.data.size && parts.push(e.data);
  const label = bar.querySelector(":scope > span"); label.innerHTML = `${I("rec")}${tr("Video opnemen…")}`; bar.classList.add("recording");
  rec.start(500);
  const finish = () => setTimeout(() => { rec.stop(); }, 1200);
  rec.onstop = async () => {
    gl.off("render", draw); bar.classList.remove("recording");
    const type = (rec.mimeType || mime || "video/webm").split(";")[0], ext = type.includes("mp4") ? "mp4" : "webm";
    const blob = new Blob(parts, {type}), file = new File([blob], `skipilot-${day.date}.${ext}`, {type});
    label.innerHTML = `${I("check")}${tr("Video klaar")}`;
    if(navigator.canShare?.({files:[file]})){ try{ await navigator.share({files:[file], text:`${tr("Mijn skidag")} · Skipilot`}); return; }catch(e){ if(e.name === "AbortError") return; } }
    const url = URL.createObjectURL(blob), m = document.createElement("div"); m.className = "card-modal";
    m.innerHTML = `<div class="card-box"><video src="${url}" controls playsinline autoplay muted loop style="max-width:100%;max-height:60vh;border-radius:16px"></video><div class="card-btns"><a class="btn primary" href="${url}" download="skipilot-${day.date}.${ext}">${I("down")}${tr("Bewaren")}</a><button type="button" class="btn ghost" data-close>${I("close")}${tr("Sluiten")}</button></div></div>`;
    m.querySelector("[data-close]").onclick = () => { m.remove(); URL.revokeObjectURL(url); }; document.body.appendChild(m);
  };
  if(!M3.replay(coords, finish, {speed:1.4})) rec.stop();
}
// vooraf door je route vliegen: de 3D-camera volgt de route, de blauwe lijn groeit mee
async function flyRoute(){
  if(!S.path?.length) return;
  const coords = [];
  const lifts = [];   // welke stukken van de vlucht over een lift gaan: daar volgt het bolletje de kabel in plaats van de grond
  for(const s of S.path){ const pts = s.rev ? [...s.e.pts].reverse() : s.e.pts, a = Math.max(0, coords.length - 1);
    for(const p of pts){ const c = [p[1], p[0]]; const l = coords[coords.length - 1]; if(!l || l[0] !== c[0] || l[1] !== c[1]) coords.push(c); }
    if(s.e.t === "l") lifts.push({a, b:coords.length - 1, i:s.e.i}); }
  if(coords.length < 2) return;
  if(!await open3dForReplay()) return;
  document.querySelector(".rp-bar")?.remove();
  const bar = document.createElement("div"); bar.className = "rp-bar";
  bar.innerHTML = `<span>${I("play")}${tr("Je route in 3D")}</span><button type="button" class="btn" id="rpStop">${I("close")}Stoppen</button>`;
  document.body.appendChild(bar); document.body.classList.add("rp-on");
  const end = () => { M3.stopReplay(); bar.remove(); document.body.classList.remove("rp-on"); };
  $("rpStop").onclick = end;
  if(!M3.replay(coords, () => { bar.querySelector(":scope > span").innerHTML = `${I("check")}${tr("Klaar voor de start!")}`; $("rpStop").innerHTML = `${I("close")}${tr("Sluiten")}`; }, {lifts, color:ROUTE_BLUE, speed:2.2})) end();
}
async function open3dForReplay(){
  if(!M3.loaded()){
    document.body.classList.add("m3-loading");
    try{ await M3.load(); }catch(e){ document.body.classList.remove("m3-loading"); toast("De 3D-kaart kon niet laden. Probeer het later opnieuw."); return false; }
    document.body.classList.remove("m3-loading");
  }
  if(!S.t3d){ S.t3d = true; save(); }
  apply3d();
  if(M3.mode !== "view"){ toast("De 3D-kaart kon niet openen."); return false; }
  return true;
}
async function replayDay(day){
  const coords = day.pts.map(p => [p[2]/1e5, p[1]/1e5]).filter((c, i, a) => !i || c[0] !== a[i-1][0] || c[1] !== a[i-1][1]);
  if(coords.length < 2) return;
  $("diary").hidden = true;
  if(!M3.loaded()){
    document.body.classList.add("m3-loading");
    try{ await M3.load(); }catch(e){ document.body.classList.remove("m3-loading"); toast("De 3D-kaart kon niet laden. Probeer het later opnieuw."); return; }
    document.body.classList.remove("m3-loading");
  }
  if(!S.t3d){ S.t3d = true; save(); }
  apply3d();
  if(M3.mode !== "view") return toast("De 3D-kaart kon niet openen.");
  // knop om te stoppen
  document.querySelector(".rp-bar")?.remove();
  const bar = document.createElement("div"); bar.className = "rp-bar";
  bar.innerHTML = `<span>${I("play")}${esc(day.areaName || tr("Je skidag"))} · ${niceDate(day.date)}</span>${typeof MediaRecorder !== "undefined" ? `<button type="button" class="btn" id="rpVideo">${I("rec")}${tr("Video")}</button>` : ""}<button type="button" class="btn" id="rpStop">${I("close")}Stoppen</button>`;
  document.body.appendChild(bar); document.body.classList.add("rp-on");
  const end = () => { bar.remove(); document.body.classList.remove("rp-on"); };
  $("rpStop").onclick = () => { M3.stopReplay(); end(); };
  $("rpVideo")?.addEventListener("click", () => { if(!requirePro("video")) return; M3.stopReplay(); recordReplay(day, coords, bar); });
  if(!M3.replay(coords, () => { const sm = daySummary(day); if(sm?.n > 1){ const c = document.createElement("div"); c.className = "rp-sum"; c.innerHTML = `<span>${num(sm.km, 1)}<small>km</small></span><span>${num(Math.round(sm.hm))}<small>hm</small></span><span>${num(sm.runs)}<small>${tr("afdalingen")}</small></span><span>${num(Math.round(sm.vmax))}<small>km/u</small></span>`; bar.prepend(c); countUp(c); confetti(40); }
    bar.querySelector(":scope > span").innerHTML = `${I("check")}Klaar! Zo zag je dag eruit.`; $("rpStop").innerHTML = `${I("close")}Sluiten`; $("rpStop").onclick = () => { M3.stopReplay(); end(); }; })) end();
}
// GPX 1.1: punten met tijd en hoogte, te openen in Strava, Garmin Connect, Komoot en dergelijke
function dayGpx(day){
  const name = `${day.areaName || "Skidag"} ${day.date.slice(0,4)}-${day.date.slice(4,6)}-${day.date.slice(6,8)}`;
  const pts = day.pts.map(p => `<trkpt lat="${(p[1]/1e5).toFixed(5)}" lon="${(p[2]/1e5).toFixed(5)}">${p[3] != null ? `<ele>${p[3]}</ele>` : ""}<time>${new Date(day.start + p[0]*1000).toISOString()}</time></trkpt>`).join("\n      ");
  return `<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="Skipilot" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata><name>${esc(name)}</name><time>${new Date(day.start).toISOString()}</time></metadata>
  <trk>
    <name>${esc(name)}</name>
    <type>alpine_ski</type>
    <trkseg>
      ${pts}
    </trkseg>
  </trk>
</gpx>
`;
}
async function exportGpx(day){
  if(!requirePro("gpx")) return;
  if(!day || day.pts.length < 2){ toast("Deze dag heeft nog te weinig punten."); return; }
  const fname = `skipilot-${day.date.slice(0,4)}-${day.date.slice(4,6)}-${day.date.slice(6,8)}${day.areaName ? "-" + norm(day.areaName).replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 30) : ""}.gpx`;
  const blob = new Blob([dayGpx(day)], {type:"application/gpx+xml"});
  // op de telefoon via het deelmenu (direct naar Strava e.d.), anders als download
  try{
    const file = new File([blob], fname, {type:"application/gpx+xml"});
    if(navigator.canShare?.({files:[file]})){ await navigator.share({files:[file], title:fname}); return; }
  }catch(e){ if(e?.name === "AbortError") return; }
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = fname;
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  okToast("GPX-bestand opgeslagen.");
}

// ================= dagkaart =================
// Een afbeelding van je skidag in het formaat van Instagram (1080×1350): je spoor op de winterkaart, de pistes
// eromheen en de cijfers eronder. De kaart komt van terrain.js, dus er zit geen vreemde afbeelding in (canvas blijft schoon).
const mercX = (lon, z) => (lon + 180) / 360 * 256 * 2 ** z;
const mercY = (lat, z) => { const s = Math.sin(lat * Math.PI / 180); return (.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * 256 * 2 ** z; };
async function dayCard(day, sum){
  // dagkaart in de ijsblauwe huisstijl, formaat Story (1080×1920): kaart met je spoor, grote cijfers en een hoogteprofiel
  const W = 1080, H = 1920, MX = 60, MY = 250, MW = 960, MH = 960, c = document.createElement("canvas");
  c.width = W; c.height = H;
  const x = c.getContext("2d"), pts = day.pts.map(p => [p[1] / 1e5, p[2] / 1e5]);
  const bg = x.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, "#EAF3FA"); bg.addColorStop(.6, "#D3E5F2"); bg.addColorStop(1, "#BCD5E8");
  x.fillStyle = bg; x.fillRect(0, 0, W, H);
  const rr = (X0, Y0, w, h, r) => { x.beginPath(); x.moveTo(X0 + r, Y0); x.arcTo(X0 + w, Y0, X0 + w, Y0 + h, r); x.arcTo(X0 + w, Y0 + h, X0, Y0 + h, r); x.arcTo(X0, Y0 + h, X0, Y0, r); x.arcTo(X0, Y0, X0 + w, Y0, r); x.closePath(); };
  // kaart
  let s = 90, n = -90, w = 180, e = -180;
  for(const [la, lo] of pts){ s = Math.min(s, la); n = Math.max(n, la); w = Math.min(w, lo); e = Math.max(e, lo); }
  let z = 16;
  while(z > 9 && (mercX(e, z) - mercX(w, z) > MW * .78 || mercY(s, z) - mercY(n, z) > MH * .78)) z--;
  const ox = (mercX(w, z) + mercX(e, z)) / 2 - MW / 2, oy = (mercY(n, z) + mercY(s, z)) / 2 - MH / 2;
  const P = ([la, lo]) => [MX + mercX(lo, z) - ox, MY + mercY(la, z) - oy];
  x.save(); x.shadowColor = "rgba(8,24,44,.25)"; x.shadowBlur = 50; x.shadowOffsetY = 20; rr(MX, MY, MW, MH, 56); x.fillStyle = "#E8EEF4"; x.fill(); x.restore();
  x.save(); rr(MX, MY, MW, MH, 56); x.clip();
  const jobs = [];
  for(let ty = Math.floor(oy / 256); ty <= Math.floor((oy + MH) / 256); ty++)
    for(let tx = Math.floor(ox / 256); tx <= Math.floor((ox + MW) / 256); tx++)
      jobs.push(PPterrain.get("winter", z, tx, ty, 1).then(b => { x.drawImage(b, MX + tx * 256 - ox, MY + ty * 256 - oy, 256, 256); b.close?.(); }, () => {}));
  await Promise.all(jobs);
  const A = day.area && S.area?.id === day.area ? S.area : null;
  x.lineCap = x.lineJoin = "round";
  if(A) for(const ed of A.edges){
    if(ed.t === "w") continue;
    x.beginPath(); ed.pts.forEach((p, i) => { const [px, py] = P(p); i ? x.lineTo(px, py) : x.moveTo(px, py); });
    x.strokeStyle = ed.t === "l" ? "rgba(20,32,43,.6)" : DIFF[ed.diff].col; x.lineWidth = ed.t === "l" ? 2.5 : 4; x.globalAlpha = .6; x.stroke(); x.globalAlpha = 1;
  }
  const line = () => { x.beginPath(); pts.forEach((p, i) => { const [px, py] = P(p); i ? x.lineTo(px, py) : x.moveTo(px, py); }); };
  x.shadowColor = "rgba(11,34,54,.3)"; x.shadowBlur = 16; line(); x.strokeStyle = "#fff"; x.lineWidth = 18; x.stroke(); x.shadowBlur = 0;
  line(); x.strokeStyle = "#1F7FD6"; x.lineWidth = 10; x.stroke();
  line(); x.strokeStyle = "rgba(124,192,245,.8)"; x.lineWidth = 3.5; x.stroke();
  const [sx, sy] = P(pts[0]), [ex, ey] = P(pts[pts.length - 1]);
  x.beginPath(); x.arc(sx, sy, 16, 0, 7); x.fillStyle = "#fff"; x.fill(); x.lineWidth = 7; x.strokeStyle = "#1F7FD6"; x.stroke();
  x.beginPath(); x.arc(ex, ey, 18, 0, 7); x.fillStyle = "#1F7FD6"; x.fill(); x.lineWidth = 6; x.strokeStyle = "#fff"; x.stroke();
  x.restore();
  await document.fonts?.ready;
  const F = getComputedStyle(document.documentElement).getPropertyValue("--f-display").trim() || "sans-serif";
  const UI = getComputedStyle(document.documentElement).getPropertyValue("--f-ui").trim() || "sans-serif";
  // kop: logo, naam, datum en gebied
  const logo = new Image(); logo.src = "icons/logo.svg";
  try{ await logo.decode(); x.drawImage(logo, 60, 84, 96, 96); }catch(err){}
  x.fillStyle = "#0F2233"; x.font = `750 56px ${F}`; x.textBaseline = "alphabetic"; x.fillText("Skipilot", 180, 136);
  x.fillStyle = "#4E6679"; x.font = `600 32px ${UI}`; x.fillText(`${uc(niceDate(day.date))}${day.areaName ? " · " + day.areaName : ""}`.slice(0, 52), 180, 180);
  // grote kilometers
  x.fillStyle = "#0F2233"; x.font = `800 200px ${F}`; const big = kmTxt(sum.km); x.fillText(big, 56, 1420);
  const bw = x.measureText(big).width; x.font = `750 72px ${F}`; x.fillStyle = "#1F7FD6"; x.fillText("km", 74 + bw, 1420);
  x.fillStyle = "#4E6679"; x.font = `600 32px ${UI}`; x.fillText(tr("geskied"), 62, 1468);
  // drie glazen tegels
  const tile = (v, label, i) => { const tx = 60 + i * 330, ty = 1510; rr(tx, ty, 300, 170, 36); x.fillStyle = "rgba(255,255,255,.62)"; x.fill(); x.lineWidth = 2; x.strokeStyle = "rgba(255,255,255,.9)"; x.stroke();
    x.fillStyle = "#0F2233"; x.font = `750 60px ${F}`; x.fillText(v, tx + 30, ty + 92); x.fillStyle = "#5A7084"; x.font = `600 28px ${UI}`; x.fillText(tr(label), tx + 30, ty + 138); };
  tile(`${hmTxt(sum.hm)} m`, "omlaag", 0); tile(`${Math.round(sum.vmax)}`, "km/u top", 1); tile(String(sum.runs), "afdalingen", 2);
  // hoogteprofiel van de dag
  const alts = day.pts.map(p => p[3]).filter(v => v != null);
  if(alts.length > 8){
    const PX = 60, PY = 1720, PW = 960, PH = 120, lo = Math.min(...alts), hi = Math.max(...alts), step = Math.max(1, Math.floor(alts.length / 240));
    const ys = alts.filter((_, i) => i % step === 0), Xp = i => PX + i / (ys.length - 1) * PW, Yp = v => PY + PH - (v - lo) / ((hi - lo) || 1) * PH;
    x.beginPath(); x.moveTo(PX, PY + PH); ys.forEach((v, i) => x.lineTo(Xp(i), Yp(v))); x.lineTo(PX + PW, PY + PH); x.closePath();
    const pg = x.createLinearGradient(0, PY, 0, PY + PH); pg.addColorStop(0, "rgba(31,127,214,.45)"); pg.addColorStop(1, "rgba(31,127,214,0)"); x.fillStyle = pg; x.fill();
    x.beginPath(); ys.forEach((v, i) => i ? x.lineTo(Xp(i), Yp(v)) : x.moveTo(Xp(i), Yp(v))); x.strokeStyle = "#1F7FD6"; x.lineWidth = 5; x.stroke();
  }
  x.fillStyle = "#4E6679"; x.font = `600 26px ${UI}`; x.textAlign = "center"; x.fillText(`Skipilot · ${tr("de skiroute-app")}`, W / 2, H - 40); x.textAlign = "left";
  return c;
}
// de kaart tonen als delen niet kan (op een computer): bewaren met de knop, op een telefoon lang indrukken
function showCard(url, name, text){
  const m = document.createElement("div"); m.className = "card-modal";
  m.innerHTML = `<div class="card-box"><img src="${url}" alt="${esc(tr("Dagkaart"))}"><p>${esc(tr("Houd de afbeelding ingedrukt om hem te bewaren, of gebruik de knop."))}</p>
    <div class="card-btns"><a class="btn primary" href="${url}" download="${name}">${I("down")}${tr("Bewaren")}</a><button type="button" class="btn ghost" data-copy>${I("copy")}${tr("Tekst kopiëren")}</button><button type="button" class="btn ghost" data-close>${I("close")}${tr("Sluiten")}</button></div></div>`;
  m.querySelector("[data-close]").onclick = () => { m.remove(); URL.revokeObjectURL(url); };
  m.querySelector("[data-copy]").onclick = async () => { try{ await navigator.clipboard.writeText(text); toast("Tekst gekopieerd."); }catch(e){} };
  m.onclick = ev => { if(ev.target === m) m.querySelector("[data-close]").click(); };
  document.body.appendChild(m);
}
async function shareDay(day, sum){
  const lines = [`Mijn skidag in ${day.areaName || "de bergen"} (${niceDate(day.date)}):`,
    `${kmTxt(sum.km)} km geskied · ${hmTxt(sum.hm)} hoogtemeters omlaag · topsnelheid ${Math.round(sum.vmax)} km/u`,
    `${sum.runs} afdalingen · ${sum.lifts} liften`];
  if(sum.pisteList.length) lines.push("Pistes: " + sum.pisteList.slice(0, 12).map(x => x.ref || x.name).join(", "));
  const text = lines.map(tr).join("\n") + "\n\n" + tr("Bijgehouden met Skipilot");
  // eerst als afbeelding (dagkaart), anders alleen de tekst
  toast("Dagkaart maken…", 4000);
  let blob = null;
  try{ const c = await dayCard(day, sum); blob = await new Promise(r => c.toBlob(r, "image/jpeg", .9)); }catch(e){}
  if(blob){
    const name = `skipilot-${day.date}.jpg`, file = new File([blob], name, {type:"image/jpeg"});
    if(navigator.canShare?.({files:[file]})){
      try{ await navigator.share({files:[file], text}); return; }catch(e){ if(e.name === "AbortError") return; }
    }
    showCard(URL.createObjectURL(blob), name, text); return;
  }
  if(navigator.share){ try{ await navigator.share({title:"Mijn skidag", text}); return; }catch(e){ return; } }
  try{ await navigator.clipboard.writeText(text); toast("Samenvatting gekopieerd."); }catch(e){ toast("Delen lukte niet."); }
}
// ================= prestaties =================
// Badges uit alle bewaarde skidagen. Een nieuwe badge geeft een melding; de lijst staat in het skidagboek.
const BADGES = [
  {id:"first", icon:"ski", t:"Eerste skidag", d:"Je eerste skidag bijgehouden", v:a => a.days, goal:1},
  {id:"jump1", icon:"flag", t:"Eerste sprong", d:"Je eerste sprong gemeten", v:a => a.jumps, goal:1},
  {id:"air1", icon:"star", t:"Vliegende skiër", d:"Een hele seconde in de lucht", v:a => a.air >= 1000 ? 1 : 0, goal:1},
  {id:"days5", icon:"calendar", t:"Vaste gast", d:"5 skidagen", v:a => a.days, goal:5},
  {id:"days20", icon:"calendar", t:"Seizoensheld", d:"20 skidagen", v:a => a.days, goal:20},
  {id:"km20", icon:"ski", t:"Kilometervreter", d:"20 km op één dag", v:a => a.km, goal:20},
  {id:"km50", icon:"ski", t:"Marathonskiër", d:"50 km op één dag", v:a => a.km, goal:50},
  {id:"runs20", icon:"loop", t:"Nog eentje dan", d:"20 afdalingen op één dag", v:a => a.runs, goal:20},
  {id:"hm5k", icon:"down", t:"Hoogtevrees? Nee hoor", d:"5.000 hoogtemeters omlaag op één dag", v:a => a.hm, goal:5000},
  {id:"everest", icon:"down", t:"Everest op een dag", d:"8.848 hoogtemeters omlaag op één dag", v:a => a.hm, goal:8848},
  {id:"hm100k", icon:"star", t:"100 km omlaag", d:"100.000 hoogtemeters in totaal", v:a => a.hmTot, goal:100000},
  {id:"v60", icon:"speed", t:"Snelheidsduivel", d:"Topsnelheid 60 km/u", v:a => a.vmax, goal:60},
  {id:"v80", icon:"speed", t:"Raket", d:"Topsnelheid 80 km/u", v:a => a.vmax, goal:80},
  {id:"black", icon:"ski", t:"Zwart gezien", d:"Een zwarte piste geskied", v:a => a.blacks, goal:1},
  {id:"black10", icon:"ski", t:"Zwarte reeks", d:"10 verschillende zwarte pistes", v:a => a.blacks, goal:10},
  {id:"areas3", icon:"flag", t:"Ontdekker", d:"3 verschillende skigebieden", v:a => a.areas, goal:3},
  {id:"areas10", icon:"flag", t:"Wereldreiziger", d:"10 verschillende skigebieden", v:a => a.areas, goal:10},
  {id:"early", icon:"sun", t:"Vroege vogel", d:"Vóór 9:00 op de piste", v:a => a.early, goal:1},
  {id:"long", icon:"clock", t:"Van open tot dicht", d:"6 uur op de berg op één dag", v:a => a.secs / 3600, goal:6}
];
function badgeStats(){
  const a = {days:0, km:0, runs:0, hm:0, hmTot:0, vmax:0, secs:0, blacks:0, areas:0, early:0, jumps:0, air:0}, blacks = new Set(), areas = new Set();
  for(const x of allDays()){
    const s = x.s; a.days++;
    a.km = Math.max(a.km, s.km); a.runs = Math.max(a.runs, s.runs); a.hm = Math.max(a.hm, s.hm); a.hmTot += s.hm;
    a.vmax = Math.max(a.vmax, s.vmax); a.secs = Math.max(a.secs, s.secs); a.jumps += s.jumps || 0; a.air = Math.max(a.air, s.airMax || 0);
    if(x.area) areas.add(x.area);
    for(const p of s.pisteList || []) if(p.diff === "s" || p.diff === "x") blacks.add(x.area + "|" + (p.ref || p.name));
    if(s.from && new Date(s.from).getHours() < 9) a.early = 1;
  }
  a.blacks = blacks.size; a.areas = areas.size;
  return a;
}
const badgeSeen = () => { try{ return new Set(JSON.parse(localStorage.getItem("pp-badges") || "[]")); }catch(e){ return new Set(); } };
let badgeT = 0;
function checkBadges(force){
  if(!force && Date.now() - badgeT < 60e3) return;
  badgeT = Date.now();
  const a = badgeStats(), seen = badgeSeen(), got = BADGES.filter(b => b.v(a) >= b.goal).map(b => b.id);
  const fresh = got.filter(id => !seen.has(id));
  try{ localStorage.setItem("pp-badges", JSON.stringify(got)); }catch(e){}
  // de eerste keer (alles wat er al was) stil opslaan, daarna elke nieuwe melden
  let init = false; try{ init = !!localStorage.getItem("pp-badges-init"); localStorage.setItem("pp-badges-init", "1"); }catch(e){}
  if(init && fresh.length) toast(`Nieuwe prestatie: ${tr(BADGES.find(x => x.id === fresh[fresh.length - 1]).t)}!`, 4000);
}
function renderBadges(){
  const box = $("diaryBadges"); if(!box) return;
  const days = allDays(); if(!days.length){ box.innerHTML = ""; return; }
  const a = badgeStats(), got = BADGES.filter(b => b.v(a) >= b.goal).length;
  box.innerHTML = `<div class="badges"><p class="label">Prestaties (${got}/${BADGES.length})</p><div class="badge-grid">${BADGES.map(b => {
    const v = b.v(a), ok = v >= b.goal, pct = Math.min(100, Math.round(100 * v / b.goal));
    return `<div class="badge${ok ? " ok" : ""}" style="--i:${Math.min(BADGES.indexOf(b), 14)}" title="${esc(b.d)}">${emblem(b, ok)}<b>${b.t}</b><small>${b.d}</small>${ok ? "" : `<i class="b-bar"><i style="width:${pct}%"></i></i>`}</div>`;
  }).join("")}</div></div>`;
}
function startRec(){
  motionOn();
  if(!startWatch()) return;
  D.rec = true; D.view = null; today(); dSaveSettings(); keepAwake(); trackOn(true);
  toast("Het dagboek neemt op. Veel skiplezier!");
  diaryLive(); renderDiary(); liftAlertPlan();
}
async function stopRec(){
  if(D.stopping) return; D.stopping = true;
  try{ if(D.nat){ await trackSync(); await navNative("track", {on:false}); await trackSync(); D.nat = false; } } finally { D.stopping = false; }   // eerst de laatste punten ophalen
  D.rec = false; const day = today(); day.sum = daySummary(day); saveDay(day); dSaveSettings(); keepAwake();
  okToast("Opname gestopt. Je dag is bewaard.");
  dayFly(day.sum);
  setTimeout(() => checkBadges(true), 2500);
  if(day.sum?.km >= 8) setTimeout(askReview, 6000); else setTimeout(offerWrapped, 5000);
  saveHealth(day);
  diaryLive(); renderDiary(); window.ppAds?.native?.pause?.(); liftAlertPlan();
}
// De bewaarde skidag vouwt samen en vliegt naar de tab Ik: zo zie je waar hij terechtkomt.
function dayFly(sm){
  const tab = document.querySelector('#tabbar button[data-tab="me"]'); if(!tab || calm() || !sm) return;
  const el = document.createElement("div"); el.className = "day-fly";
  el.innerHTML = `${I("ski")}<b>${(+sm.km || 0).toLocaleString(LOCALE, {maximumFractionDigits:1})} km</b><small>${Math.round(sm.hm || 0).toLocaleString(LOCALE)} hm</small>`;
  document.body.appendChild(el);
  const a = el.getBoundingClientRect(), b = tab.getBoundingClientRect();
  el.style.setProperty("--fx", `${b.left + b.width / 2 - (a.left + a.width / 2)}px`); el.style.setProperty("--fy", `${b.top + b.height / 2 - (a.top + a.height / 2)}px`);
  el.classList.add("go");
  setTimeout(() => { el.remove(); tab.classList.add("got"); setTimeout(() => tab.classList.remove("got"), 700); }, 1150);
}
// winterseizoen: juli t/m juni, genoemd naar de twee jaren ("2026–27")
const seasonOf = k => { const y = +k.slice(0,4), m = +k.slice(4,6); const a = m >= 7 ? y : y - 1; return `${a}–${String(a + 1).slice(2)}`; };
let seasonPick = null;
function allDays(){
  return listDays().map(d => { const x = loadDay(d); if(!x) return null; const sm = x.sum && x.sum.n > 1 ? x.sum : daySummary(x); return {d, area:x.areaName || "", s:sm}; })
    .filter(x => x && x.s && x.s.n > 1);
}
function renderSeason(curKey){
  const days = allDays(), box = $("diarySeason");
  if(!days.length){ box.innerHTML = ""; return; }
  if(!isPro()){ box.innerHTML = proTeaser("season"); return; }
  const seasons = [...new Set(days.map(x => seasonOf(x.d)))].sort().reverse();
  const sel = seasonPick && seasons.includes(seasonPick) ? seasonPick : seasons[0];
  const sd = days.filter(x => seasonOf(x.d) === sel);
  const tot = sd.reduce((a, x) => ({km:a.km + x.s.km, hm:a.hm + x.s.hm, runs:a.runs + x.s.runs, secs:a.secs + x.s.secs}), {km:0, hm:0, runs:0, secs:0});
  const areaCount = new Map(); sd.forEach(x => x.area && areaCount.set(x.area, (areaCount.get(x.area) || 0) + 1));
  const fav = [...areaCount].sort((a, b) => b[1] - a[1])[0];
  const best = (list, f) => list.reduce((m, x) => !m || f(x) > f(m) ? x : m, null);
  const rec = (title, x, val, icon) => x ? `<button type="button" class="d-rec" data-d="${x.d}">${I(icon)}<span><small>${title}</small><b>${val}</b><i>${niceDate(x.d)}${x.area ? " · " + esc(x.area) : ""}</i></span></button>` : "";
  const r1 = best(days, x => x.s.vmax), r2 = best(days, x => x.s.km), r3 = best(days, x => x.s.hm), r4 = best(days, x => x.s.runs);
  box.innerHTML = `<div class="d-season">
      <div class="d-season-head"><p class="label">Seizoen</p>${seasons.length > 1 ? `<div class="chips">${seasons.map(x => `<button type="button" class="chip" data-season="${x}" aria-pressed="${x === sel}">${x}</button>`).join("")}</div>` : `<span class="d-season-name">${sel}</span>`}</div>
      <div class="d-stats">
        <div class="d-stat"><span>${I("calendar")}Dagen</span><b>${sd.length}</b></div>
        <div class="d-stat"><span>${I("ski")}Geskied</span><b>${hmTxt(tot.km)}<small>km</small></b></div>
        <div class="d-stat"><span>${I("down")}Omlaag</span><b>${tot.hm >= 10000 ? kmTxt(tot.hm/1000) + "<small>km</small>" : hmTxt(tot.hm) + "<small>hm</small>"}</b></div>
        <div class="d-stat"><span>${I("ski")}Afdalingen</span><b>${tot.runs}</b></div>
        <div class="d-stat"><span>${I("clock")}Op de berg</span><b>${durTxt(tot.secs)}</b></div>
        <div class="d-stat"><span>${I("star")}Per dag</span><b>${kmTxt(tot.km / sd.length)}<small>km</small></b></div>
      </div>
      ${fav ? `<p class="d-fav">${I("star")}Favoriet gebied: <b>${esc(fav[0])}</b> (${fav[1]} ${fav[1] === 1 ? "dag" : "dagen"})</p>` : ""}
    </div>
    <div class="d-records"><p class="label">Persoonlijke records</p>
      ${rec("Topsnelheid", r1, `${Math.round(r1.s.vmax)} km/u`, "speed")}
      ${rec("Langste dag", r2, `${kmTxt(r2.s.km)} km`, "ski")}
      ${rec("Meeste hoogtemeters", r3, `${hmTxt(r3.s.hm)} hm`, "down")}
      ${rec("Meeste afdalingen", r4, `${r4.s.runs}`, "lift")}
    </div>`;
  box.querySelectorAll("[data-season]").forEach(b => b.onclick = () => { seasonPick = b.dataset.season; renderSeason(curKey); });
  box.querySelectorAll(".d-rec").forEach(b => b.onclick = () => {
    const d = b.dataset.d; D.view = d === todayKey() ? null : d; drawTrack(); renderDiary(); $("diary").scrollTop = 0;
    const x = loadDay(d); if(x?.pts.length > 1) map.fitBounds(L.latLngBounds(x.pts.map(p => [p[1]/1e5, p[2]/1e5])), {...sheetPad(), maxZoom:16});
  });
}

function openDiary(){ $("diary").hidden = false; renderDiary(); drawTrack(); fillAds("diary"); }
$("diaryOpen").onclick = openDiary;
$("diaryClose").onclick = () => { $("diary").hidden = true; };
$("dShow").onchange = e => { D.show = e.target.checked; dSaveSettings(); drawTrack(); };
$("dAwake").onchange = e => { D.awake = e.target.checked; dSaveSettings(); keepAwake(); };
document.addEventListener("keydown", e => { if(e.key === "Escape" && !$("diary").hidden) $("diary").hidden = true; });
// oude dagen opruimen: hooguit 60 dagen bewaren
(() => { const days = listDays(); days.slice(60).forEach(d => { try{ localStorage.removeItem(dayKey(d)); }catch(e){} }); })();
pruneStore(false);   // oud bewaard weer en hutten van oude kaartgegevens opruimen

// ================= hoogteprofiel =================
// hoogte per knooppunt langs de route; tussen knooppunten lineair (de kaart kent alleen hoogtes op kruisingen en stations)
function profileData(){
  const A = S.area, P = S.path; if(!A || !P || !P.length) return null;
  const pts = []; let d = 0;
  const e0 = A.nodes[P[0].from].ele; if(e0 != null) pts.push({d:0, ele:e0, i:0});
  P.forEach((s, k) => {
    d += s.e.len;
    const ele = A.nodes[s.to].ele;
    if(ele != null) pts.push({d, ele, k});
  });
  if(pts.length < 2) return null;
  // stap-index per stuk, voor kleur en tooltip
  const stepOf = new Map(); let n = 0;
  S.steps.forEach((st, i) => st.items.forEach(() => stepOf.set(n++, i)));
  return {pts, total:d, stepOf};
}
let PROF = null;
let profCache = {key:"", html:"", pd:null}, resultW = 0;
function profileHtml(){
  // zelfde route en breedte: het hoogteprofiel van de vorige keer (opnieuw tekenen kost veel)
  const W0 = resultW || ($("result").clientWidth || 360), key = `${S.sig}|${W0}|${S.lunchStep}|${LANG}`;
  if(key === profCache.key){ PROF = profCache.pd; return profCache.html; }
  const html = profileHtmlNow(W0);
  profCache = {key, html, pd:PROF};
  return html;
}
if(window.ResizeObserver) new ResizeObserver(es => { resultW = es[0].target.clientWidth; }).observe($("result"));
function profileHtmlNow(W0){
  const pd = profileData(); PROF = pd;
  if(!pd) return "";
  const W = Math.max(260, W0), H = 120, padL = 40, padR = 8, padT = 10, padB = 20;
  const eles = pd.pts.map(p => p.ele), lo = Math.min(...eles), hi = Math.max(...eles);
  const span = Math.max(50, hi - lo), y0 = lo - span*0.08, y1 = hi + span*0.08;
  const X = d => padL + (W - padL - padR) * d / pd.total, Y = e => padT + (H - padT - padB) * (1 - (e - y0)/(y1 - y0));
  Object.assign(pd, {W, H, padL, padR, padT, padB, X, Y, lo, hi});
  let up = 0, down = 0;
  for(let i = 1; i < pd.pts.length; i++){ const de = pd.pts[i].ele - pd.pts[i-1].ele; if(de > 0) up += de; else down -= de; }
  const area = `M${X(0)},${Y(y0)} ` + pd.pts.map(p => `L${X(p.d).toFixed(1)},${Y(p.ele).toFixed(1)}`).join(" ") + ` L${X(pd.total)},${Y(y0)} Z`;
  // lijnstukken in de kleur van de stap
  let segs = "", prev = pd.pts[0];
  for(let i = 1; i < pd.pts.length; i++){
    const p = pd.pts[i], st = S.steps[pd.stepOf.get(p.k)] || {};
    const lift = st.t === "l", col = lift ? "var(--p-lift)" : st.t === "w" ? "var(--faint)" : (st.color || "var(--accent)");
    segs += `<line x1="${X(prev.d).toFixed(1)}" y1="${Y(prev.ele).toFixed(1)}" x2="${X(p.d).toFixed(1)}" y2="${Y(p.ele).toFixed(1)}" stroke="${col}" stroke-width="3" stroke-linecap="round"${lift || st.t === "w" ? ' stroke-dasharray="3 4"' : ""}/>`;
    prev = p;
  }
  const yl = v => `<text x="${padL - 6}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end">${hmTxt(v)}</text><line x1="${padL}" x2="${W - padR}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" class="grid"/>`;
  return `<div class="profile" id="profile">
    <div class="prof-head"><p class="label">Hoogteprofiel</p><span>↑ ${hmTxt(up)} m · ↓ ${hmTxt(down)} m · hoogste ${hmTxt(hi)} m</span></div>
    <div class="prof-box">
      <svg id="profSvg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Hoogteprofiel van ${hmTxt(lo)} tot ${hmTxt(hi)} meter over ${km(pd.total)}">
        <defs><linearGradient id="profGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1F7FD6" stop-opacity=".35"/><stop offset="1" stop-color="#1F7FD6" stop-opacity="0"/></linearGradient></defs>
        ${yl(hi)}${yl(lo)}
        <path d="${area}" class="prof-area" fill="url(#profGrad)"/>
        ${segs}
        <text x="${padL}" y="${H - 5}" text-anchor="start">0 km</text>
        <text x="${W - padR}" y="${H - 5}" text-anchor="end">${km(pd.total)} ${tr("met liften")}</text>
        <line id="profCross" x1="0" x2="0" y1="${padT}" y2="${H - padB}" class="cross" visibility="hidden"/>
        <circle id="profDot" r="4.5" class="dot" visibility="hidden"/>
        <rect x="${padL}" y="0" width="${W - padL - padR}" height="${H}" fill="transparent" id="profHit"/>
      </svg>
      <div class="prof-tip" id="profTip" hidden></div>
    </div>
  </div>`;
}
let profMarker = null;
function bindProfile(){
  const hit = $("profHit"); if(!hit || !PROF) return;
  const pd = PROF, svg = $("profSvg");
  const at = d => { // hoogte en stap op afstand d
    let i = pd.pts.findIndex(p => p.d >= d); if(i <= 0) i = 1;
    const a = pd.pts[i-1], b = pd.pts[i], f = b.d > a.d ? (d - a.d)/(b.d - a.d) : 0;
    return {ele:a.ele + (b.ele - a.ele)*f, k:b.k, f, a, b};
  };
  const move = ev => {
    const r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) * pd.W / r.width;
    const d = Math.max(0, Math.min(pd.total, (x - pd.padL) / (pd.W - pd.padL - pd.padR) * pd.total));
    const q = at(d), st = S.steps[pd.stepOf.get(q.k)];
    $("profCross").setAttribute("x1", pd.X(d)); $("profCross").setAttribute("x2", pd.X(d)); $("profCross").setAttribute("visibility", "visible");
    $("profDot").setAttribute("cx", pd.X(d)); $("profDot").setAttribute("cy", pd.Y(q.ele)); $("profDot").setAttribute("visibility", "visible");
    const bucket = Math.floor(d / 100); if(bucket !== pd.lastBucket){ pd.lastBucket = bucket; buzz("select"); }   // tikje per 100 m
    const tip = $("profTip"); tip.hidden = false;
    tip.innerHTML = `<b>${hmTxt(q.ele)} m</b> · ${km(d)}<span>${esc(st?.title || "")}</span>`;
    const left = Math.min(Math.max(pd.X(d) * r.width / pd.W - 70, 0), r.width - 150); tip.style.left = left + "px";
    // dezelfde plek op de kaart
    const item = S.path[q.k]; if(item){
      const line = item.rev ? [...item.e.pts].reverse() : item.e.pts;
      let tot = 0; const seg = []; for(let j = 0; j < line.length-1; j++){ const l = meters(...line[j], ...line[j+1]); seg.push(l); tot += l; }
      let want = q.f * tot, j = 0; while(j < seg.length-1 && want > seg[j]){ want -= seg[j]; j++; }
      const g = seg[j] ? want/seg[j] : 0, A_ = line[j], B_ = line[j+1] || line[j];
      const ll = [A_[0] + (B_[0]-A_[0])*g, A_[1] + (B_[1]-A_[1])*g];
      if(!profMarker) profMarker = L.circleMarker(ll, {renderer:svgR, radius:8, color:"#fff", weight:3, fillColor:ROUTE_BLUE, fillOpacity:1, interactive:false}).addTo(map);
      else profMarker.setLatLng(ll);
    }
  };
  const leave = () => { $("profCross")?.setAttribute("visibility", "hidden"); $("profDot")?.setAttribute("visibility", "hidden"); if($("profTip")) $("profTip").hidden = true; profMarker?.remove(); profMarker = null; };
  hit.addEventListener("pointermove", move); hit.addEventListener("pointerdown", move);
  hit.addEventListener("pointerleave", leave);
}

// ================= hutten en restaurants =================
const HUT_KIND = {h:["Berghut","hut"], r:["Restaurant","food"], c:["Café","cup"], b:["Bar","glass"], f:["Snackbar","food"],
  // voorzieningen in en rond het skigebied
  p:["Skipaskassa","ticket"], v:["Skiverhuur","ski"], d:["Skidepot","locker"], s:["Skischool","school"], o:["Bushalte","bus"]};
const SVC = "pvdso", isSvc = h => SVC.includes(h.kind), isFood = h => !isSvc(h);
const hutLayer = L.layerGroup();
// bij elke verschuiving: alleen de knopjes toevoegen of weghalen die in of uit beeld gaan (aanmaken gebeurt één keer per hut)
let hutArea = null;
function drawHuts(hutsChanged){
  const A = S.area;
  if(hutsChanged !== false) M3.sync("huts");
  if(hutArea !== A?.huts){ hutLayer.clearLayers(); hutArea = A?.huts; }
  if(!A || !(S.hutsOn || S.svcOn) || map.getZoom() < 13){ hutLayer.remove(); return; }
  hutLayer.addTo(map);
  const b = map.getBounds().pad(.15), z = map.getZoom(); let fresh = 0;
  for(const h of A.huts){
    const want = b.contains([h.lat, h.lon]) && (isSvc(h) ? S.svcOn : S.hutsOn) && !(h.kind === "o" && z < 14);   // bushaltes pas van dichtbij
    if(!want){ if(h.m && hutLayer.hasLayer(h.m)) hutLayer.removeLayer(h.m); continue; }
    if(!h.m){
      const k = HUT_KIND[h.kind] || HUT_KIND.r;
      h.m = L.marker([h.lat, h.lon], {keyboard:false, zIndexOffset:300, title:h.name || k[0],
        icon:L.divIcon({className:"", iconSize:[26,26], iconAnchor:[13,13], html:`<div class="hut hut-${h.kind}">${I(k[1])}</div>`})});
      h.m.on("click", ev => { L.DomEvent.stopPropagation(ev); hutPopup(h); });
    }
    if(!hutLayer.hasLayer(h.m)){ h.m.addTo(hutLayer); h.m.getElement()?.firstElementChild?.style.setProperty("--i", Math.min(fresh++, 14)); }
  }
}
function hutPopup(h){
  const k = HUT_KIND[h.kind] || HUT_KIND.r, A = S.area, ele = A.nodes[h.node]?.ele;
  const div = document.createElement("div"); div.className = "pop";
  // vertrektijden van een bushalte: Apple Kaarten op een iPhone, anders Google Maps (beide tonen de vertrektijden van de halte)
  const ios = window.PP_STORE === "ios" || /iPhone|iPad/.test(navigator.userAgent);
  const times = ios ? `https://maps.apple.com/?q=${encodeURIComponent(h.name || "Bushalte")}&ll=${h.lat},${h.lon}`
                    : `https://www.google.com/maps/search/?api=1&query=${h.lat},${h.lon}`;
  const web = h.web ? `<a href="${esc(h.web)}" target="_blank" rel="noopener" style="grid-column:1/-1">${I("link")}Website</a>` : "";
  div.innerHTML = `<div class="pop-head"><span class="hut big hut-${h.kind}">${I(k[1])}</span><div><b>${esc(h.name || k[0])}</b><small>${k[0]}${ele != null && !isSvc(h) ? ` · ca. ${ele} m` : ""}</small></div></div>
    <div class="pop-btns">
      ${h.kind === "o" ? `<a href="${times}" target="_blank" rel="noopener" class="primary" style="grid-column:1/-1">${I("clock")}Vertrektijden</a>` : ""}
      ${web}
      <button type="button" class="${h.kind === "o" ? "" : "primary"}" data-a="to" style="grid-column:1/-1">${I("flag")}${isSvc(h) ? "Route hierheen" : "Hierheen"}</button>
      ${isSvc(h) ? "" : `<button type="button" data-a="via" style="grid-column:1/-1">Als tussenstop in mijn route</button>`}
      ${isFood(h) && S.path?.length ? `<button type="button" data-a="lunch" style="grid-column:1/-1">${I("food")}${tr("Lunch hier in mijn route")}</button>` : ""}
    </div>${isSvc(h) ? "" : `<p class="pop-hours" id="hutOh"></p>`}`;
  const pop = openPop([h.lat, h.lon], div, {maxWidth:280, className:"pop-wrap"});
  selectOnMap(null, [h.lat, h.lon], pop);
  if(!isSvc(h)) hutHours(h).then(oh => { const p = div.querySelector("#hutOh"); if(p && oh) p.innerHTML = `${I("clock")}<span>${esc(oh)} <small class="est">${tr("volgens OpenStreetMap")}</small></span>`; });
  div.querySelectorAll("button").forEach(b => b.onclick = () => {
    if(b.dataset.a === "lunch"){ const k = HUT_KIND[h.kind] || HUT_KIND.r; S.lunch = {n:h.node, at:S.lunchPref?.at || "12:30", dur:S.lunchPref?.dur || 60, name:h.name || k[0], kind:h.kind}; pop.remove(); update(); toast(`${tr("Lunch bij")} ${S.lunch.name}`); return; }
    if(b.dataset.a === "to"){ S.to = h.node; S.target = null; S.via = null; S.wps = []; S.planBy = null; }
    else{
      // huidige route als punten, de hut als stop vóór de eindbestemming
      const w = wpsIn(currentWps());
      if(w.length < 2){ toast("Kies eerst een route, dan kun je er een stop aan toevoegen."); return; }
      w.splice(w.length - 1, 0, {k:"n", n:h.node}); S.wps = w; S.planBy = null;
      if(!computePath()){ S.wps = []; toast("Deze plek is niet in je route te passen met jouw niveau."); update(); return; }
    }
    pop.remove(); update(); fitRoute();
    toast(b.dataset.a === "to" ? `Route naar ${h.name || k[0].toLowerCase()}.` : `${h.name || k[0]} toegevoegd als tussenstop.`);
  });
}
map.on("zoomend", () => { if(S.area && !$("layerMenu").hidden) renderHutInfo(); });

// Hutten en restaurants komen van de eigen site (data/h000.json ..., elke maand bijgewerkt door GitHub).
// Lukt dat niet, dan live van OpenStreetMap (Overpass); die servers zijn vaak druk, dus een paar keer opnieuw proberen.
// Het resultaat blijft 30 dagen op de telefoon, zodat het daarna ook zonder bereik werkt.
const HUT_TTL = 30*864e5, HUT_RETRY = [5e3, 20e3, 60e3, 180e3];
const hutKey = A => `pp-huts2:${DATA_V}:${A.id}`;   // 2: met voorzieningen en websites
async function loadHuts(force){
  const A = S.area; if(!A) return;
  let cached = null; try{ cached = JSON.parse(localStorage.getItem(hutKey(A)) || "null"); }catch(e){}
  if(cached){ setHuts(A, cached.h); if(!force && Date.now() - cached.t < HUT_TTL) return; }
  if(!navigator.onLine){ if(!cached) hutState(A, "offline"); return; }
  if(!cached) hutState(A, "loading");
  let list = null;
  try{
    // de iOS- en Android-app dragen hun eigen bestanden mee; de verse hutten staan op de website
    const base = window.PP_STORE === "ios" || window.PP_STORE === "android" ? (window.PP_CONFIG?.site || "") : "";
    const r = await fetch(`${base}data/h${String(A.row[8]).padStart(3, "0")}.json?${DATA_V}`);
    if(r.ok){ const j = await r.json(); if(j[A.id]) list = j[A.id].map(([lon, lat, kind, name, web]) => ({lon, lat, kind, name, web})); }
  }catch(e){}
  if(!list) list = await overpassHuts(A);
  if(S.area !== A) return;
  if(!list){
    if(cached) return;
    hutState(A, "error");
    const wait = HUT_RETRY[A.hutTry = (A.hutTry || 0)]; A.hutTry++;
    if(wait) setTimeout(() => { if(S.area === A && A.hutState === "error") loadHuts(); }, wait);
    return;
  }
  const out = processHuts(A, list);
  try{ localStorage.setItem(hutKey(A), JSON.stringify({t:Date.now(), h:out})); }catch(e){}
  setHuts(A, out);
}
const OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter"];
async function overpassHuts(A){
  const lats = A.nodes.map(n => n.lat), lons = A.nodes.map(n => n.lon);
  const bb = `${(Math.min(...lats) - .004).toFixed(4)},${(Math.min(...lons) - .006).toFixed(4)},${(Math.max(...lats) + .004).toFixed(4)},${(Math.max(...lons) + .006).toFixed(4)}`;
  const q = `[out:json][timeout:60];(nwr["amenity"~"^(restaurant|cafe|bar|pub|fast_food|biergarten|ski_rental|ski_school|locker|luggage_locker|ski_storage)$"](${bb});nwr["tourism"="alpine_hut"](${bb});`
    + `nwr["shop"~"^(ticket|ski)$"](${bb});nwr["office"="ski_school"](${bb});nwr["shop"="sports"]["rental"~"ski"](${bb});node["highway"="bus_stop"](${bb}););out center tags;`;
  for(const url of OVERPASS){
    try{
      const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 65000);
      const r = await fetch(url, {method:"POST", body:"data=" + encodeURIComponent(q), headers:{"Content-Type":"application/x-www-form-urlencoded"}, signal:ctl.signal});
      clearTimeout(timer);
      if(!r.ok) continue;
      const j = await r.json();
      if(/error|timed out/i.test(j.remark || "")) continue;    // server liep vast: dit is geen echt (leeg) antwoord
      return (j.elements || []).map(el => {
        const t = el.tags || {}, c = el.center || el, kind = osmKind(t);
        const web = (t.website || t["contact:website"] || t.url || "").split(";")[0].trim();
        return kind && {lon:c.lon, lat:c.lat, name:t.name || "", kind, web:/^https?:\/\//.test(web) ? web.slice(0, 200) : ""};
      }).filter(x => x && x.lat != null);
    }catch(e){}
  }
  return null;
}
// zelfde indeling als tools/update_huts.py
function osmKind(t){
  if(t.tourism === "alpine_hut") return "h";
  const a = t.amenity || "", shop = t.shop || "";
  const food = {restaurant:"r", cafe:"c", bar:"b", pub:"b", biergarten:"b", fast_food:"f"}[a]; if(food) return food;
  if(shop === "ticket") return "p";
  if(a === "ski_school" || t.office === "ski_school") return "s";
  if(a === "ski_rental" || shop === "ski" || (t.rental || "").includes("ski")) return "v";
  if(["locker", "luggage_locker", "ski_storage"].includes(a)) return "d";
  if(t.highway === "bus_stop") return "o";
  return null;
}
function processHuts(A, list){
  const out = [];
  for(const c of list){
    // eten en drinken alleen bij een piste of lift (hooguit 120 m); voorzieningen mogen in het dorp ernaast liggen (tot 600 m)
    const svc = SVC.includes(c.kind), max = svc ? 600 : 120;
    const p = [c.lat, c.lon]; let near = Infinity;
    for(const e of A.edges){ if(e.t === "w") continue; for(let k = 0; k < e.pts.length-1 && near > 30; k++) near = Math.min(near, segDist(p, e.pts[k], e.pts[k+1]).d); if(near <= 30) break; }
    if(near > max) continue;
    const nn = nearestNode(c.lat, c.lon); if(nn.d > (svc ? 1200 : 400)) continue;
    out.push([+c.lon.toFixed(5), +c.lat.toFixed(5), c.kind, (c.name || "").slice(0, 60), nn.n, c.web || ""]);
  }
  return out;
}
// hoe staat het met de hutten in dit gebied: tonen in het lagenmenu
function hutState(A, st){ A.hutState = st; if(S.area === A) renderHutInfo(); }
function renderHutInfo(){
  renderSvcInfo();
  const el = $("hutInfo"), A = S.area; if(!el) return;
  if(!A || !S.hutsOn){ el.hidden = true; return; }
  const n = (A.huts || []).filter(isFood).length, st = A.hutState;
  el.hidden = false;
  el.innerHTML = st === "loading" ? `<span>Hutten en restaurants laden…</span>`
    : st === "error" ? `<span>Ophalen lukte niet; de dienst is even druk.</span> <button type="button" class="linkbtn" id="hutRetry">Opnieuw proberen</button>`
    : st === "offline" ? `<span>Geen internet. De hutten verschijnen zodra je weer online bent.</span>`
    : n ? `<span>${n === 1 ? "1 hut of restaurant" : `${n} hutten en restaurants`} in dit gebied${map.getZoom() < 13 ? ". Zoom in om ze te zien." : "."}</span>`
    : `<span>Geen hutten of restaurants bekend bij de pistes in dit gebied.</span>`;
  $("hutRetry")?.addEventListener("click", () => { A.hutTry = 0; loadHuts(true); });
}
window.addEventListener("online", () => { const A = S.area; if(A && (A.hutState === "error" || A.hutState === "offline")) loadHuts(); });
// voorzieningen per soort, met een knop die de kaart erop laat inzoomen
function renderSvcInfo(){
  const el = $("svcInfo"), A = S.area; if(!el) return;
  if(!A || !S.svcOn || A.hutState !== "ok"){ el.hidden = true; return; }
  const by = {}; for(const h of A.huts || []) if(isSvc(h)) (by[h.kind] ||= []).push(h);
  el.hidden = false;
  el.innerHTML = [...SVC].filter(k => by[k]).map(k => `<button type="button" data-k="${k}"><span class="hut hut-${k}">${I(HUT_KIND[k][1])}</span>${HUT_KIND[k][0]} <b>${by[k].length}</b></button>`).join("")
    || `<p>Geen skipaskassa's, verhuur, skischolen of bushaltes bekend bij dit gebied.</p>`;
  el.querySelectorAll("button").forEach(b => b.onclick = () => {
    const list = by[b.dataset.k]; $("layerMenu").hidden = true;
    map.fitBounds(L.latLngBounds(list.map(h => [h.lat, h.lon])).pad(.3), {...sheetPad(), maxZoom:b.dataset.k === "o" ? 15 : 16});
    if(list.length === 1) setTimeout(() => hutPopup(list[0]), 400);
  });
}
$("showSvc").checked = S.svcOn;
$("showSvc").onchange = e => { S.svcOn = e.target.checked; save(); drawHuts(); renderHutInfo(); };
function setHuts(A, list){
  A.hutState = "ok";
  A.huts = list.filter(x => A.nodes[x[4]]).map(x => ({lon:x[0], lat:x[1], kind:x[2], name:x[3], node:x[4], web:x[5] || ""}));
  if(S.area === A) renderHutInfo();
  // namen ook in de zoeklijst voor de bestemming
  const extra = [];
  for(const hh of A.huts){ if(!hh.name || hh.kind === "o") continue; const lab = `${HUT_KIND[hh.kind]?.[0] || "Restaurant"}: ${hh.name}`; if(!A.names.has(lab)){ A.names.set(lab, hh.node); extra.push(lab); } }
  if(extra.length) $("places").insertAdjacentHTML("beforeend", extra.map(x => `<option value="${esc(tr(x))}"></option>`).join(""));
  if(S.area === A){ drawHuts(); siriPush(); }
}

// ================= offline =================
async function renderOffline(){
  const A = S.area, box = $("offlineBox"); if(!A || !box) return;
  const inf = dlInfo(A.id), wx = wxStore(A.id), when = inf ? new Date(inf.t).toLocaleDateString(LOCALE, {day:"numeric", month:"short"}) : "";
  box.innerHTML = `<p class="label">Offline</p>
    <p class="off-line ${inf ? "ok" : ""}">${I(inf ? "check" : "cloud")}<span>${inf ? `<b>${esc(A.row[1])} ${tr("staat op je telefoon")}</b> · ${tr("gedownload op")} ${when}${inf.b ? ` · ${fmtMB(inf.b)} MB` : ""}. ${tr("Pistes, liften, routes, de winterkaart en 3D werken zonder bereik.")}` : `<b>${tr("Nog niet gedownload.")}</b>`}</span></p>
    <p class="off-line">${I("snow")}<span>${wx ? `Laatste weerbericht bewaard om ${new Date(wx.t).toLocaleTimeString(LOCALE, {hour:"2-digit", minute:"2-digit"})}.` : "Nog geen weerbericht bewaard."}</span></p>
    <p class="off-line">${I("layers")}<span>${tr("Satelliet- en terreinkaart alleen met internet.")}</span></p>
    <button type="button" class="btn ghost m-wide" id="dlArea">${I("down")}${tr("Gebied opnieuw downloaden")}</button>`;
  $("dlArea")?.addEventListener("click", e => { e.stopPropagation(); downloadArea(e.currentTarget); });
}
$("layersBtn").addEventListener("click", () => setTimeout(renderOffline, 0));
// vinkje in de gebiedenlijst voor gebieden die al op de telefoon staan
function markOfflineAreas(){
  for(const b of document.querySelectorAll("#areas .area-main")){
    if(isDownloaded(b.dataset.id) && !b.querySelector(".off-mark")) b.querySelector(".nm")?.insertAdjacentHTML("beforeend", ` <span class="off-mark" title="${tr("Gedownload")}">${I("check")}</span>`);
  }
}

// ================= openingstijden =================
$("liftOpen").value = S.liftOpen; $("liftClose").value = S.liftClose;
$("liftOpen").onchange = e => { if(e.target.value){ S.liftOpen = e.target.value; save(); update(); widgetArea(); } };
$("liftClose").onchange = e => { if(e.target.value){ S.liftClose = e.target.value; save(); update(); widgetArea(); } };

// een punt in het midden van het zichtbare deel van de kaart zetten (niet achter het paneel)
function showAt(ll, zoom){
  const z = zoom ?? map.getZoom(), sh = $("sheet");
  if(POV.mode === "gl") return;                                   // de 3D-kaart volgt je zelf (M3.navCam)
  if(POV.on){ map.setView(ll, z, {animate:true}); return; }   // gekantelde platte kaart: het midden van de kaart is jouw plek
  let dx = 0, dy = 0;
  if(isLand()){ if(sh.classList.contains("open")) dx = (sh.offsetWidth + 16) / 2; else dy = -28; }
  else if(isSide()) dx = (sh.offsetWidth + 16) / 2;
  else if(!sh.classList.contains("open")) dy = -(sheetPeek()) / 2;
  const c = map.project(L.latLng(ll), z).subtract([dx, dy]);
  map.setView(map.unproject(c, z), z, {animate:true});
}

// ================= draaien =================
LAND_MQ.addEventListener("change", () => {
  landSync(); setSheet(false);
  setTimeout(() => { map.invalidateSize(); tabPaint(); if(S.follow && S.pos) map.panTo([S.pos.lat, S.pos.lon]); else if(S.path?.length) fitRoute(); else if(S.area) fitArea(true); setPeek(); }, 250);
});
// liggend: tik op de regel onderaan (niet op een knop erin) schuift de lade uit
$("peek").addEventListener("click", e => { if(!isLand() || e.target.closest("button, a, input, select")) return; if(!sheet.classList.contains("open")){ setSheet(true); buzz("select"); } });

// ================= avondskiën =================
function setNight(on){
  S.night = on;
  $("nightToggle").checked = on; $("nightToggle2").checked = on;
  document.body.classList.toggle("night", on);
  if(!S.area){ return; }
  if(on && !S.area.litNodes.size) toast("In dit gebied zijn geen verlichte pistes bekend.", 3500);
  else if(on) toast(`Avondskiën: ${kmTxt(S.area.litKm)} km verlichte piste.`);
  S.wps = []; S.target = null; S.planBy = null; defaultRoute();
  drawPistes(); update(); if(S.path?.length) fitRoute();
}

// ================= live snelheidsmeter =================
// snelheid uit de GPS als die er is, anders uit de laatste twee posities (licht gladgestreken)
const SPD = {last:null, kmh:0, top:0, topDay:null};
function speedOnPos(p){
  const t = p.timestamp || Date.now(), c = p.coords;
  let v = c.speed != null && c.speed >= 0 ? c.speed * 3.6 : null;
  if(v == null && SPD.last){
    const dt = (t - SPD.last.t) / 1000;
    if(dt >= 1 && dt <= 20) v = meters(SPD.last.lat, SPD.last.lon, c.latitude, c.longitude) / dt * 3.6;
  }
  SPD.last = {t, lat:c.latitude, lon:c.longitude};
  if(v == null || !(c.accuracy < 40) || v > 140) v = SPD.kmh * .6;    // onbetrouwbaar: rustig laten zakken
  SPD.kmh = SPD.kmh ? SPD.kmh * .35 + v * .65 : v;
  if(SPD.topDay !== todayKey()){ SPD.topDay = todayKey(); SPD.top = 0; }
  if(SPD.kmh > SPD.top && c.accuracy < 25) SPD.top = SPD.kmh;
  renderSpeedo();
}
function renderSpeedo(){
  const box = $("speedo");
  const show = S.speedo && S.watch != null && S.pos && (S.follow || D.rec);
  box.hidden = !show; if(!show) return;
  const daySum = D.rec ? D.day?.sum : null;
  const top = Math.max(SPD.top, daySum?.vmax || 0), alt = sosAlt();
  $("spdNow").textContent = Math.round(SPD.kmh < 2 ? 0 : SPD.kmh);
  $("spdTop").textContent = Math.round(top);
  $("spdAlt").textContent = alt != null ? hmTxt(alt) : "–";
}

// ================= route wissen =================
// ================= zon en schaduw =================
// stand van de zon (hoogte en richting in graden) voor een tijdstip en plek
function sunPos(ms, lat, lon){
  const rad = Math.PI/180, d = ms/864e5 - 10957.5;
  const g = rad*(357.529 + .98560028*d), q = 280.459 + .98564736*d;
  const L_ = rad*(q + 1.915*Math.sin(g) + .02*Math.sin(2*g)), eps = rad*(23.439 - .00000036*d);
  const ra = Math.atan2(Math.cos(eps)*Math.sin(L_), Math.cos(L_)), dec = Math.asin(Math.sin(eps)*Math.sin(L_));
  const H = rad*(((18.697374558 + 24.06570982441908*d) % 24)*15 + lon) - ra, phi = rad*lat;
  const alt = Math.asin(Math.sin(phi)*Math.sin(dec) + Math.cos(phi)*Math.cos(dec)*Math.cos(H));
  const az = Math.atan2(-Math.sin(H)*Math.cos(dec), Math.cos(phi)*Math.sin(dec) - Math.sin(phi)*Math.cos(dec)*Math.cos(H));
  return {alt:alt/rad, az:(az/rad + 360) % 360};
}
// tijdzone van het skigebied (de zon hangt af van de klok daar, niet van die op je telefoon thuis)
// Bij benadering, uit land en lengtegraad: goed genoeg voor "welke dag en welk uur is het daar", niet tot op de staatsgrens.
const TZ_CC = {JP:"Asia/Tokyo", KR:"Asia/Seoul", CN:"Asia/Shanghai", TW:"Asia/Taipei", MN:"Asia/Ulaanbaatar", IN:"Asia/Kolkata", PK:"Asia/Karachi",
  NP:"Asia/Kathmandu", IR:"Asia/Tehran", IQ:"Asia/Baghdad", TR:"Europe/Istanbul", GE:"Asia/Tbilisi", AM:"Asia/Yerevan", AZ:"Asia/Baku", LB:"Asia/Beirut", IL:"Asia/Jerusalem",
  CY:"Asia/Nicosia", KG:"Asia/Bishkek", UZ:"Asia/Tashkent", TJ:"Asia/Dushanbe"};
function tzOf(cc, lon = 10){
  if(cc === "US") return lon < -130 ? "America/Anchorage" : lon < -114 ? "America/Los_Angeles" : lon < -101 ? "America/Denver" : lon < -87 ? "America/Chicago" : "America/New_York";
  if(cc === "CA") return lon < -114 ? "America/Vancouver" : lon < -101 ? "America/Edmonton" : lon < -90 ? "America/Winnipeg" : lon < -68 ? "America/Toronto" : lon < -59 ? "America/Halifax" : "America/St_Johns";
  if(cc === "RU") return lon < 67 ? "Asia/Yekaterinburg" : lon < 82 ? "Asia/Omsk" : lon < 98 ? "Asia/Krasnoyarsk" : lon < 113 ? "Asia/Irkutsk" : lon < 127 ? "Asia/Yakutsk" : lon < 141 ? "Asia/Vladivostok" : lon < 150 ? "Asia/Sakhalin" : "Asia/Kamchatka";
  if(cc === "KZ") return lon < 56 ? "Asia/Aqtobe" : "Asia/Almaty";
  if(TZ_CC[cc]) return TZ_CC[cc];
  return cc === "FI" ? "Europe/Helsinki" : "Europe/Paris";
}
function areaTz(row){ row ||= S.index.find(r => r[0] === S.area?.id); return tzOf(row?.[2], row?.[4] ?? 10); }
// de tijdzone bij een punt: die van het dichtstbijzijnde skigebied
function tzAt(lat, lon){ let best = null, bd = 1e9; for(const r of S.index){ const d = Math.abs(r[5] - lat) + Math.abs(r[4] - lon); if(d < bd){ bd = d; best = r; } } return tzOf(best?.[2], lon); }
// Een datum waarvan getHours(), getDate() enzovoort de klok in die tijdzone geven. Alleen om af te lezen, niet om mee te rekenen.
const ZFMT = {};
function zoned(ms = Date.now(), tz = areaTz()){
  try{ const f = ZFMT[tz] ||= new Intl.DateTimeFormat("en-GB", {timeZone:tz, year:"numeric", month:"2-digit", day:"2-digit", hour:"2-digit", minute:"2-digit", hourCycle:"h23"});
    const p = {}; for(const x of f.formatToParts(new Date(ms))) p[x.type] = +x.value; return new Date(p.year, p.month - 1, p.day, p.hour, p.minute); }
  catch(e){ return new Date(ms); }
}
const areaMin = () => { const d = zoned(); return d.getHours() * 60 + d.getMinutes(); };   // minuten op de klok in het skigebied
// we rekenen met nu, of met de opening als de liften dicht zijn; m = minuten op de klok in het skigebied
function sunTime(){
  const now = Date.now(); let m;
  m = areaMin();
  const open = toMin(S.liftOpen), close = toMin(S.liftClose);
  if(S.sunAt != null) return {ms:now + (S.sunAt - m) * 6e4, m:S.sunAt};   // gekozen met de tijdschuif
  if(m >= open && m < close) return {ms:now, m};
  return {ms:now + ((m < open ? open - m : open + 1440 - m) * 6e4), m:open, closed:true};
}
const SUN_MIN = .12;   // minder licht dan dit = schaduw (zon schuurt langs of staat achter de helling)
// per piste: hoe recht schijnt de zon erop (helling en richting van de piste; bergen die schaduw werpen tellen niet mee)
// only (optioneel): alleen deze pistes uitrekenen, zonder het geheugen aan te raken (voor de zonbalk van één piste)
function sunShade(only){
  const A = S.area, d = sunTime(), key = Math.floor(d.ms / 6e5) + (S.sunAt ?? -1) * 1e9;
  if(!only && A.sun?.key === key) return A.sun;
  const c = A.bounds.getCenter(), {alt, az} = sunPos(d.ms, c.lat, c.lng), rad = Math.PI/180;
  const v = new Float32Array(A.edges.length).fill(-1), N = A.nodes;
  // bergen rondom: hoe lager de piste, hoe hoger de horizon (dalbodem ca. 12 graden, toppen vrij)
  let lo = Infinity, hi = -Infinity; for(const n of N) if(n.ele != null){ lo = Math.min(lo, n.ele); hi = Math.max(hi, n.ele); }
  if(alt > 2) for(const e of (only ? only.map(i => A.edges[i]) : A.edges)){
    if(!e || e.t !== "r") continue;
    const ele = ((N[e.a].ele ?? lo) + (N[e.b].ele ?? lo)) / 2, hz = hi > lo ? 12 * (1 - (ele - lo) / (hi - lo)) : 0, a = alt - hz;
    if(a <= 0){ v[e.i] = -.2; continue; }
    const sl = Math.min(35, Math.max(6, Math.atan(Math.max(0, e.drop || 0) / Math.max(e.len, 1)) / rad)) * rad;
    let acc = 0, len = 0;
    for(let k = 0; k < e.pts.length - 1; k++){
      const l = meters(...e.pts[k], ...e.pts[k+1]); if(!l) continue;
      const asp = bearing(e.pts[k], e.pts[k+1]);   // pistes lopen bergaf: de rijrichting is de kant waar de helling naar toe kijkt
      acc += l * (Math.sin(a*rad)*Math.cos(sl) + Math.cos(a*rad)*Math.sin(sl)*Math.cos((az - asp)*rad)); len += l;
    }
    v[e.i] = len ? acc/len : -1;
  }
  if(only) return {key, alt, az, v, time:d};
  return A.sun = {key, alt, az, v, time:d};
}
map.createPane("sun").style.cssText = "z-index:390;pointer-events:none";
const sunR = L.canvas({padding:.4, pane:"sun"}), sunLayer = L.layerGroup().addTo(map);
function drawSun(){
  sunLayer.clearLayers();
  const info = $("sunInfo"), A = S.area, bar = $("sunBar");
  const on = !!(A && S.sunOn && !S.night);
  bar.hidden = !on; document.body.classList.toggle("sun-on", on);
  M3.sync("sun");
  if(!on) return;
  const sun = sunShade(), t = hhmm(sun.time.m);
  $("sunRange").value = Math.max(480, Math.min(1020, sun.time.m)); $("sunAtTxt").textContent = S.sunAt == null && !sun.time.closed ? tr("nu") : t;
  if(sun.alt <= 2){ info.textContent = `${tr("Om")} ${t} ${tr("staat de zon te laag. Alles ligt in de schaduw.")}`; return; }
  const lit = [], shade = [];
  for(const e of A.edges) if(e.t === "r" && !S.closed.has(e.i)) (sun.v[e.i] >= SUN_MIN ? lit : shade).push(e.pts);
  // onder de pistes, als gloed: geel = zon, donker paarsgrijs = schaduw (valt op tegen de blauwe winterkaart en een satellietfoto)
  if(shade.length) L.polyline(shade, {renderer:sunR, interactive:false, color:"#3B3F6B", weight:11, opacity:.55, lineCap:"round"}).addTo(sunLayer);
  if(lit.length) L.polyline(lit, {renderer:sunR, interactive:false, color:"#FFB800", weight:14, opacity:.72, lineCap:"round"}).addTo(sunLayer);
  const pct = Math.round(100 * lit.length / Math.max(1, lit.length + shade.length));
  info.innerHTML = (sun.time.closed && S.sunAt == null ? `<b>${tr("Liften dicht")}</b> · ` : "") + `${tr("Om")} ${t}: <b>${pct}%</b> ${tr("van de pistes in de zon")} <span class="est">≈</span>`;
}
function sunNote(edges){
  if(S.night) return "";
  const sun = sunShade(); if(sun.alt <= 2) return "";
  const A = S.area; let acc = 0, len = 0;
  for(const i of edges){ if(sun.v[i] === -1) continue; acc += sun.v[i] * A.edges[i].len; len += A.edges[i].len; }
  if(!len) return "";
  const lit = acc/len >= SUN_MIN, t = hhmm(sun.time.m);
  return `<p class="pop-sun ${lit ? "lit" : "shade"}">${I(lit ? "sun" : "cloud")}${lit ? `Om ${t} in de zon` : `Om ${t} in de schaduw`}</p>`;
}
setInterval(() => { if(S.area && (S.sunOn || S.sunny)){ drawSun(); if(S.sunny) update(); } M3.sync("sky"); }, 10*60000);

// ================= lunchstop =================
function lunchForm(){
  if(!requirePro("lunch")) return;
  ensureDetail();
  const box = $("lunchBox"); if(!box) return;
  box.innerHTML = `<div class="lunch-form"><p class="label">Lunchstop</p>
    <div class="lf-row"><label>Lunchen rond<input type="time" id="lfAt" value="${S.lunchPref?.at || "12:30"}" step="300"></label>
    <label>Pauze<select id="lfDur">${[30, 45, 60, 90].map(m => `<option value="${m}"${m === (S.lunchPref?.dur || 60) ? " selected" : ""}>${m} min</option>`).join("")}</select></label></div>
    <div class="lf-btns"><button type="button" class="btn primary" id="lfGo">${I("food")}Zoek een plek</button><button type="button" class="btn ghost" id="lfCancel">Annuleren</button></div>
    <p class="m-hint">De app kiest een hut of restaurant op of vlak bij je route, waar je rond die tijd bent.</p></div>`;
  $("lfGo").onclick = () => planLunch($("lfAt").value || "12:30", +$("lfDur").value || 60);
  $("lfCancel").onclick = () => update();
}
function planLunch(at, dur, quiet, noDraw){
  const A = S.area, huts = (A.huts || []).filter(h => A.nodes[h.node] && isFood(h));
  S.lunchPref = {at, dur};
  if(!S.path || !S.path.length){ toast("Kies eerst een route, dan zoekt de app een plek voor de lunch."); return; }
  if(!huts.length){ toast("In dit gebied zijn nog geen hutten of restaurants bekend. Open het gebied met internet en probeer het opnieuw.", 4000); return; }
  const want = toMin(at), t0 = startTime().t, base = S.path.reduce((t, x) => t + x.min, 0);
  // per knooppunt één plek; alleen plekken die je kunt bereiken, de 40 die het dichtst bij je route liggen
  const byNode = new Map(); for(const h of huts){ const o = byNode.get(h.node); if(!o || (!o.name && h.name)) byNode.set(h.node, h); }
  const reach = reachFrom(S.from), route = S.path.map(x => A.nodes[x.to]);
  // Eerst goedkoop schatten welke plekken kansrijk zijn: hoe ver van de route, en hoe laat je daar ongeveer langskomt.
  // Alleen voor de beste 14 wordt de route echt doorgerekend (voorheen voor 40: dat kostte op een telefoon een halve seconde).
  const cum = []; S.path.reduce((t, x, i) => (cum[i] = t + x.min), 0);
  const cands = [...byNode.values()].filter(h => reach[h.node] < Infinity)
    .map(h => { let d = Infinity, j = 0; route.forEach((p, i) => { const m = meters(p.lat, p.lon, h.lat, h.lon); if(m < d){ d = m; j = i; } });
      return {h, d, pre:Math.abs(t0 + cum[j] - want) + d / 40 + (h.kind === "b" || h.kind === "f" ? 15 : 0) + (h.name ? 0 : 20)}; })
    .filter(c => c.d < 2500).sort((a, b) => a.pre - b.pre).slice(0, 14);
  const keep = S.lunch; let best = null;
  for(const {h} of cands){
    S.lunch = {n:h.node, at, dur};
    const p = computePath(); if(!p || S.lunchAt == null || (quiet && S.relax)) continue;
    const eta = t0 + p.slice(0, S.lunchAt).reduce((t, x) => t + x.min, 0), extra = p.reduce((t, x) => t + x.min, 0) - base;
    const score = Math.abs(eta - want) + .6 * Math.max(0, extra) + (h.kind === "b" || h.kind === "f" ? 15 : 0) + (h.name ? 0 : 20);
    if(!best || score < best.score) best = {h, score, eta};
  }
  if(!best){ S.lunch = keep; if(!noDraw) update(); if(!quiet) toast("Geen hut of restaurant gevonden die in je route past."); return; }
  const k = HUT_KIND[best.h.kind] || HUT_KIND.r;
  S.lunch = {n:best.h.node, at, dur, name:best.h.name || k[0], kind:best.h.kind};
  if(!noDraw) update(); if(quiet) return; fitRoute();
  const eta = S.lunch.eta ?? best.eta;
  toast(Math.abs(eta - want) > 30 ? `Lunch bij ${S.lunch.name} rond ${hhmm(eta)}. Dichter bij ${at} lukt niet met deze route.` : `Lunch bij ${S.lunch.name} rond ${hhmm(eta)}.`, 4000);
}

// ================= pijltjes op de route =================
// Om de zoveel pixels een punthaak in de rijrichting; ze lichten na elkaar op, zodat je ziet welke kant de route op gaat.
const arrowLayer = L.layerGroup().addTo(map);
function drawArrows(){
  arrowLayer.clearLayers();
  if(!S.path?.length || M3.mode) return;
  const z = map.getZoom(), gap = z >= 16 ? 78 : z >= 14 ? 62 : 48, view = map.getPixelBounds(), pad = 40;
  const inView = p => p.x > view.min.x - pad && p.x < view.max.x + pad && p.y > view.min.y - pad && p.y < view.max.y + pad;
  let next = gap / 2, run = 0, prev = null, n = 0;
  for(const s of S.path){
    const pts = s.rev ? [...s.e.pts].reverse() : s.e.pts;
    for(const ll of pts){
      const p = map.project(ll, z);
      if(prev){
        const dx = p.x - prev.x, dy = p.y - prev.y, d = Math.hypot(dx, dy);
        while(d && next <= run + d){
          const t = (next - run) / d, at = L.point(prev.x + dx * t, prev.y + dy * t);
          if(inView(at)){
            const ang = Math.atan2(dy, dx) * 180 / Math.PI, k = Math.round(next / gap);
            L.marker(map.unproject(at, z), {interactive:false, keyboard:false, zIndexOffset:-1000, icon:L.divIcon({className:"", iconSize:[18, 18], iconAnchor:[9, 9],
              html:`<div class="rarrow" style="transform:rotate(${ang.toFixed(0)}deg)"><i style="animation-delay:${(-(1.6 - (k * .2) % 1.6)).toFixed(2)}s"></i></div>`})}).addTo(arrowLayer);
            if(++n > 260) return;
          }
          next += gap;
        }
        run += d;
      }
      prev = p;
    }
  }
}

// ================= bergtoppen =================
// Toppen met naam en hoogte uit OpenStreetMap, per gebied lang bewaard (bergen veranderen niet).
// Op de kaart alleen de hoogste die in beeld passen, zodat het niet druk wordt.
const PEAK_TTL = 120 * 864e5;
map.createPane("peaks").style.cssText = "z-index:440;pointer-events:none";
const peakLayer = L.layerGroup().addTo(map);
async function loadPeaks(){
  const A = S.area; if(!A) return;
  const key = `pp-peaks:${A.id}`;
  let c = null; try{ c = JSON.parse(localStorage.getItem(key) || "null"); }catch(e){}
  if(c){ A.peaks = c.p; drawPeaks(); M3.sync("peaks"); if(Date.now() - c.t < PEAK_TTL) return; }
  if(!navigator.onLine) return;
  const lats = A.nodes.map(n => n.lat), lons = A.nodes.map(n => n.lon);
  const bb = `${(Math.min(...lats) - .03).toFixed(4)},${(Math.min(...lons) - .04).toFixed(4)},${(Math.max(...lats) + .03).toFixed(4)},${(Math.max(...lons) + .04).toFixed(4)}`;
  const q = `[out:json][timeout:40];node["natural"~"^(peak|volcano)$"]["ele"](${bb});out;`;
  for(const url of OVERPASS){
    try{
      const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 45000);
      const r = await fetch(url, {method:"POST", body:"data=" + encodeURIComponent(q), headers:{"Content-Type":"application/x-www-form-urlencoded"}, signal:ctl.signal});
      clearTimeout(timer);
      if(!r.ok) continue;
      const j = await r.json(); if(/error|timed out/i.test(j.remark || "")) continue;
      const p = (j.elements || []).map(el => { const t = el.tags || {}, ele = parseFloat(String(t.ele).replace(",", "."));
        return isFinite(ele) && ele > 300 && ele < 9000 ? [+el.lat.toFixed(5), +el.lon.toFixed(5), Math.round(ele), (t.name || "").slice(0, 40)] : null; })
        .filter(Boolean).sort((x, y) => y[2] - x[2]).slice(0, 400);
      try{ localStorage.setItem(key, JSON.stringify({t:Date.now(), p})); }catch(e){}
      if(S.area === A){ A.peaks = p; drawPeaks(); M3.sync("peaks"); }
      return;
    }catch(e){}
  }
}
// de toppen die nu in beeld komen: hoogste eerst, en niet te dicht op elkaar
function visiblePeaks(max = 18, gap = 95){
  const A = S.area; if(!A?.peaks || !S.peaksOn || map.getZoom() < 11) return [];
  const b = map.getBounds().pad(.05), out = [];
  for(const pk of A.peaks){
    if(!b.contains([pk[0], pk[1]])) continue;
    const pt = map.latLngToContainerPoint([pk[0], pk[1]]);
    if(out.some(o => Math.abs(o.pt.x - pt.x) < gap && Math.abs(o.pt.y - pt.y) < 40)) continue;
    out.push({pk, pt}); if(out.length >= max) break;
  }
  return out;
}
function drawPeaks(){
  peakLayer.clearLayers();
  if(M3.mode) return;
  for(const {pk} of visiblePeaks()){
    const [lat, lon, ele, name] = pk;
    L.marker([lat, lon], {pane:"peaks", interactive:false, keyboard:false, icon:L.divIcon({className:"", iconSize:null, iconAnchor:[0, 0],
      html:`<div class="peak"><i></i>${name ? `<b>${esc(name)}</b>` : ""}<span>${ele.toLocaleString(LOCALE)} m</span></div>`})}).addTo(peakLayer);
  }
}
// Na schuiven of zoomen: nummers, hutten, toppen en routepijltjes samen bijwerken, één keer per beeld.
// (Bij zoomen komen "zoomend" en "moveend" allebei; eerst liep al dit werk dan twee keer achter elkaar.)
let settleRaf = 0;
function mapSettled(){
  if(settleRaf) return;
  settleRaf = requestAnimationFrame(() => { settleRaf = 0; drawNumbers(); if(S.area){ drawHuts(false); drawPeaks(); } if(S.path?.length) drawArrows(); });
}
map.on("zoomend moveend", mapSettled);

// ================= dagroute =================
// Elke dag (per skigebied) een andere kant-en-klare dag: vanaf je hotel of het dalstation langs een handvol mooie pistes
// van jouw niveau, verspreid over het gebied, met een lunchstop in een hut rond half één en weer terug.
const wpsSig = () => JSON.stringify(S.wps.map(w => w.k === "p" ? "p" + w.ei : "n" + w.n));
const dayRouteOn = () => !!(S.day && S.day.key === wpsSig());
function seeded(str){   // eenvoudige voorspelbare toevalsgenerator, zodat dezelfde dag dezelfde route geeft
  let h = 1779033703 ^ str.length;
  for(let i = 0; i < str.length; i++){ h = Math.imul(h ^ str.charCodeAt(i), 3432918353); h = h << 13 | h >>> 19; }
  return () => { h = Math.imul(h ^ h >>> 16, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); return ((h ^= h >>> 16) >>> 0) / 4294967296; };
}
function dayRoute(extra = 0){
  const A = S.area; if(!A) return;
  if(S.follow) toggleFollow();
  const {nodes, edges} = A, today = new Date().toISOString().slice(0, 10), rnd = seeded(today + A.id + ":" + extra);
  S.target = null; S.via = null; S.lunch = null; S.tour = null; S.planBy = null; S.wps = []; S.fromMe = false; S.pick = "from";
  // vertrek: je hotel of auto als je die bewaard hebt, anders het dalstation vanwaar je het meeste kunt bereiken
  const out = graph(); let start = homeNode(), dist = start != null ? dijkstra(start, null, out).dist : null;
  if(start == null || dist.filter(d => d < Infinity).length < nodes.length * .2){
    const lifts = edges.filter(e => e.t==="l"), bottoms = [...new Set(lifts.map(e => e.a))].sort((x, y) => (nodes[x].ele ?? 1e9) - (nodes[y].ele ?? 1e9)).slice(0, 30);
    let best = null;
    for(const b of bottoms){ const d = dijkstra(b, null, out).dist; let c = 0; for(const x of d) if(x < Infinity) c++; if(!best || c > best.c) best = {b, c, d}; }
    if(!best){ toast("Voor dit gebied lukt geen dagroute."); return; }
    start = best.b; dist = best.d;
  }
  // kandidaten: hele pistes (met naam of nummer) van jouw niveau, die je kunt bereiken en die de moeite waard zijn
  const seen = new Set(), cands = [];
  for(const e of edges){
    if(e.t!=="r" || !(e.name || e.ref) || overLevel(e) || S.closed.has(e.i) || dist[e.a] === Infinity || seen.has(e.key)) continue;
    seen.add(e.key);
    const ch = chainFrom(e.i); if(ch.len < 500) continue;
    const drop = (nodes[ch.start].ele ?? 0) - (nodes[ch.end].ele ?? 0);
    if(drop < 120 || (S.board && ch.edges.some(i => boardFlat(edges[i]) === 2 && edges[i].len > 150))) continue;
    const mid = edges[ch.edges[Math.floor(ch.edges.length / 2)]].pts[0];
    cands.push({ei:e.i, ch, mid, w:(drop / 100 + ch.len / 1000) * (.5 + rnd())});
  }
  if(!cands.length){ toast("Voor dit gebied lukt geen dagroute met jouw niveau."); return; }
  // hoe lang je wilt skiën: van je begintijd (of nu / de eerste lift) tot je eindtijd (of een half uur voor de laatste lift)
  const st = startTime(), nowM = areaMin();
  let t0 = st.t; if(!S.night && S.dayFrom){ const f = Math.max(st.open, toMin(S.dayFrom)); if(nowM < f || st.planned) t0 = f; }
  const close = st.close, until = !S.night && S.dayTo ? Math.min(close - 10, toMin(S.dayTo)) : close - 30;
  const budget = Math.max(45, Math.min(540, until - t0));
  // kies om de beurt een piste: zwaar gewogen naar mooi en ver van de pistes die er al in zitten (zo zie je het hele gebied)
  const pick = [], used = new Set();
  const far = c => pick.length ? Math.min(...pick.map(p => meters(p.mid[0], p.mid[1], c.mid[0], c.mid[1]))) : 1000;
  // terug naar het begin; lukt dat niet zonder pistes boven je niveau, dan eindigt de dag onderaan de laatste piste
  const dMemo = new Map(), distFrom = n => dMemo.get(n) || (dMemo.set(n, dijkstra(n, null, out).dist), dMemo.get(n));   // elke afstandsberekening maar één keer
  const build = (list, back = true) => [{k:"n", n:start}, ...list.map(c => ({k:"p", ei:c.ei})), ...(back ? [{k:"n", n:start}] : [])];
  let back = true;
  let path = null, mins = 0;
  for(let round = 0; round < 20 && mins < budget * .8; round++){
    const pool = cands.filter(c => !used.has(c.ei)); if(!pool.length) break;
    pool.forEach(c => c.s = c.w * Math.min(3, .4 + far(c) / 1500) * (.6 + .8 * rnd()));
    const c = pool.sort((x, y) => y.s - x.s)[0]; used.add(c.ei);
    // in de volgorde waarin je ze het makkelijkst na elkaar skiet: steeds de dichtstbijzijnde volgende
    const list = [...pick, c], order = []; let cur = start, left = [...list];
    while(left.length){ const d = distFrom(cur); left.sort((x, y) => d[x.ch.start] - d[y.ch.start]); const n = left.shift(); order.push(n); cur = n.ch.end; }
    S.wps = build(order); let p = computePath(), b = true;
    if(p && S.relax){ S.wps = build(order, false); const q = computePath(); if(q && !S.relax){ p = q; b = false; } }
    if(!p || (S.relax && (round < 8 || !walkOnly(p)))) continue;   // liever niets buiten je instellingen; een stukje lopen mag als het anders een halve dag wordt   // liever niets boven je niveau of buiten je instellingen
    const m = p.reduce((t, x) => t + x.min, 0);
    if(m > budget * 1.1 && pick.length) continue;
    pick.length = 0; pick.push(...order); path = p; mins = m; back = b;
  }
  if(!pick.length){ S.wps = []; update(); toast("Voor dit gebied lukt geen dagroute."); return; }
  S.wps = build(pick, back);
  S.day = {key:wpsSig(), extra};
  // lunch rond half één, als je dag daar overheen loopt (de lunchzoeker heeft alleen de route nodig, nog geen getekend scherm)
  if(t0 < toMin("12:15") && t0 + mins > toMin("12:15") && (A.huts || []).some(isFood)){
    S.target = null; S.via = null; S.from = wpStart(S.wps[0]); S.to = wpEnd(S.wps[S.wps.length-1]); S.path = computePath();
    planLunch("12:30", 60, true, true);
  }
  S.day.key = wpsSig();
  update(); requestAnimationFrame(fitRoute);   // eerst het paneel tonen, dan de kaart verschuiven
  buzz("success");
  toast("Dagroute klaar. Morgen weer een andere.", 4000);
}

// ================= hotel of auto =================
// per skigebied één plek waar je 's avonds terug wilt zijn
const homeAll = () => { try{ return JSON.parse(localStorage.getItem("pp-home") || "{}"); }catch(e){ return {}; } };
const getHome = () => S.area ? homeAll()[S.area.id] || null : null;
const homeNode = () => { const h = getHome(); return h ? nearestNode(h.lat, h.lon).n : null; };
// skipas kopen: de ticketshop van het gebied (via een zoekopdracht, die vindt de juiste webshop ook als die op een eigen adres staat)
function ticketUrl(){
  const r = S.area?.row; if(!r) return "";
  return `https://www.google.com/search?q=${encodeURIComponent(`${r[1]} skipass online kopen tickets`)}`;
}
function ticketBtnHtml(){
  return S.area ? `<a class="btn ghost" id="ticketBtn" href="${esc(ticketUrl())}" target="_blank" rel="noopener">${I("ticket")}Skipas kopen</a>` : "";
}
function homeBtnHtml(empty){
  const h = getHome();
  if(h) return `<button type="button" class="btn ghost" id="homeBtn" title="Route naar je ${h.kind === "auto" ? "auto" : "hotel"}">${I(h.kind === "auto" ? "car" : "bed")}${h.kind === "auto" ? "Naar je auto" : "Naar je hotel"}</button>`;
  return empty ? `<button type="button" class="linkbtn home-set" id="homeSet">${I("bed")}Hotel of auto bewaren</button>` : "";
}
function setHome(lat, lon, kind, name){
  S.pickHome = null; document.body.classList.remove("picking-home");
  const all = homeAll(); all[S.area.id] = {lat:+lat.toFixed(5), lon:+lon.toFixed(5), kind, t:Date.now(), ...(name ? {name} : {})};
  try{ localStorage.setItem("pp-home", JSON.stringify(all)); }catch(e){}
  const nn = nearestNode(lat, lon);
  toast(`${kind === "auto" ? "Je auto" : "Je hotel"} is bewaard${nn.d > 60 ? `, ${km(nn.d)} van de dichtstbijzijnde piste of lift` : ""}.`, 3500);
  update();
}
function clearHome(){
  const all = homeAll(); delete all[S.area.id];
  try{ localStorage.setItem("pp-home", JSON.stringify(all)); }catch(e){}
  toast("Plek gewist."); update();
}
const homeLayer = L.layerGroup().addTo(map);
function drawHome(){
  homeLayer.clearLayers();
  const h = getHome(); if(!h) return;
  L.marker([h.lat, h.lon], {icon:L.divIcon({className:"", html:`<div class="home-pin">${I(h.kind === "auto" ? "car" : "bed")}</div>`, iconSize:[30,30], iconAnchor:[15,15]}), keyboard:false, zIndexOffset:450, title:h.kind === "auto" ? "Je auto" : "Je hotel"})
    .on("click", ev => { L.DomEvent.stopPropagation(ev); homeMenu(); }).addTo(homeLayer);
}
function homeMenu(){
  $("homePop")?.remove();
  if(!requirePro("home")) return;
  if(!S.area) return;
  const h = getHome(), div = document.createElement("div"); div.id = "homePop"; div.className = "home-pop"; div.setAttribute("role", "dialog");
  let kind = h?.kind || "hotel";
  div.innerHTML = `<div class="hp-head"><b>Waar verblijf je?</b><button type="button" class="close-btn" id="hpClose" aria-label="Sluiten">${I("close")}</button></div>
    <div class="seg" id="hpKind"><button type="button" data-v="hotel">${I("bed")}Hotel</button><button type="button" data-v="auto">${I("car")}Auto</button></div>
    <form class="hp-addr" id="hpAddr" role="search"><input type="search" id="hpQ" placeholder="Adres of naam van je hotel" autocomplete="street-address" aria-label="Adres van je verblijf"><button type="submit" class="btn primary" aria-label="Zoeken">${I("search")}</button></form>
    <ul class="hp-res" id="hpRes" hidden></ul>
    <div class="hp-btns"><button type="button" class="btn ghost" id="hpHere">${I("locate")}Mijn huidige locatie</button><button type="button" class="btn ghost" id="hpMap">${I("flag")}Tik op de kaart</button>
    ${h ? `<button type="button" class="btn ghost" id="hpGo">${I("route")}Route erheen</button><button type="button" class="btn ghost" id="hpDel">${I("trash")}Wissen</button>` : ""}</div>
    <p class="m-hint">${h ? `Bewaard${h.name ? `: ${esc(h.name)}` : ""}. Kies opnieuw om de plek te veranderen.` : "Vul het adres van je hotel of appartement in, of waar je auto staat. De dagroute begint daar, en aan het eind van de dag brengt één knop je terug."}</p>`;
  document.body.appendChild(div);
  const seg = () => div.querySelectorAll("#hpKind button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.v === kind)));
  seg(); div.querySelectorAll("#hpKind button").forEach(b => b.onclick = () => { kind = b.dataset.v; seg(); });
  const close = () => animRemove(div);
  $("hpClose").onclick = close;
  $("hpHere").onclick = () => {
    if(S.pos){ close(); setHome(S.pos.lat, S.pos.lon, kind); return; }
    if(!startWatch()) return;
    toast("Locatie zoeken…");
    const t = setInterval(() => { if(S.pos){ clearInterval(t); close(); setHome(S.pos.lat, S.pos.lon, kind); } }, 500); setTimeout(() => clearInterval(t), 30000);
  };
  $("hpMap").onclick = () => { close(); S.pickHome = kind; document.body.classList.add("picking-home"); if(!isSide()) setSheet(false); toast(`Tik op de kaart waar je ${kind === "auto" ? "auto staat" : "hotel is"}.`, 4000); };
  $("hpGo")?.addEventListener("click", () => { close(); goHome(); });
  // adres zoeken (OpenStreetMap via Photon), dicht bij het skigebied eerst
  $("hpAddr").onsubmit = async ev => {
    ev.preventDefault();
    const q = $("hpQ").value.trim(), res = $("hpRes"); if(q.length < 3) return;
    res.hidden = false; res.innerHTML = `<li class="m-hint">Zoeken…</li>`;
    const r = S.area.row, lang = ["de", "en", "fr"].includes(LANG) ? LANG : "default";
    try{
      const j = await (await fetch(`https://photon.komoot.io/api/?q=${encodeURIComponent(q)}&lat=${r[5]}&lon=${r[4]}&limit=6&lang=${lang}`)).json();
      const list = (j.features || []).map(f => { const p = f.properties || {}, [lon, lat] = f.geometry.coordinates;
        return {lat, lon, d:meters(lat, lon, r[5], r[4]), t:p.name || [p.street, p.housenumber].filter(Boolean).join(" ") || p.city || q,
                sub:[p.name && p.street ? [p.street, p.housenumber].filter(Boolean).join(" ") : "", p.postcode, p.city || p.town || p.village, p.country].filter(Boolean).join(", ")}; })
        .filter(x => x.d < 60000).sort((x, y) => x.d - y.d);
      res.innerHTML = list.length ? list.map((x, i) => `<li><button type="button" data-i="${i}"><b>${esc(x.t)}</b><small>${esc(x.sub)} · ${km(x.d)}</small></button></li>`).join("")
        : `<li class="m-hint">Niets gevonden in de buurt van ${esc(r[1])}. Probeer een ander adres, of tik op de kaart.</li>`;
      res.querySelectorAll("button[data-i]").forEach(b => b.onclick = () => { const x = list[+b.dataset.i]; close(); setHome(x.lat, x.lon, kind, x.t); map.panTo([x.lat, x.lon]); });
    }catch(e){ res.innerHTML = `<li class="m-hint">Zoeken lukt nu niet. Geen verbinding? Tik dan op de kaart waar je verblijf is.</li>`; }
  };
  $("hpDel")?.addEventListener("click", () => { close(); clearHome(); });
}
function goHome(){
  if(!requirePro("home")) return;
  const h = getHome(); if(!h){ homeMenu(); return; }
  let from = S.from;
  if(S.pos && (S.fromMe || S.follow || from == null)){ from = nearestNode(S.pos.lat, S.pos.lon).n; S.fromMe = true; }
  if(from == null){ toast("Kies eerst waar je nu bent (A), of zet je locatie aan."); return; }
  const to = homeNode();
  if(to === from){ toast(h.kind === "auto" ? "Je bent al bij je auto." : "Je bent al bij je hotel."); return; }
  S.from = from; S.to = to; S.via = null; S.target = null; S.wps = []; S.lunch = null; S.planBy = null; S.pick = "from";
  update(); fitRoute();
}

// ================= Skipilot Pro =================
// Op de website loopt betalen via Lemon Squeezy (zij zijn de verkoper en regelen btw en terugbetaling).
// Na de aankoop krijg je een licentiecode; die wordt hier één keer geactiveerd en daarna eens per week gecontroleerd.
// In de iOS-app is Pro een eenmalige aankoop in de App Store (StorePlugin.swift); Apple houdt bij wie hem gekocht heeft.
// Zolang Pro in config.js niet aan staat, kan iedereen alles gebruiken.
const PRO_CFG = window.PP_CONFIG?.pro || {};
const IOS_PRO = window.PP_STORE === "ios" ? PRO_CFG.ios || {} : null;
// in de Play Store-app mag niet buiten Google Play om betaald worden: daar is alles vrij tot er Play Billing is
const proLive = () => IOS_PRO ? !!(IOS_PRO.enforce && IOS_PRO.productId)
  : window.PP_STORE === "web" && (!!(PRO_CFG.enforce && PRO_CFG.checkout) || /[?&]pro=preview/.test(location.search));
const PRO_FEATURES = [
  ["group", "group", "Een groep maken en de route voor iedereen starten"],
  ["lunch", "food", "Lunchstop bij een hut op het juiste moment"],
  ["sun", "sun", "Zon en schaduw, en routes door de zon"],
  ["home", "bed", "Terug naar je hotel of auto"],
  ["season", "calendar", "Seizoensoverzicht en persoonlijke records"],
  ["gpx", "share", "Je skidagen als GPX-bestand"],
  ["video", "play", "Video van je skidag in 3D om te delen"],
  ...(window.PP_STORE === "ios" ? [["noads", "ban", "Geen advertenties"]] : [])
];
let PRO = (() => { try{ return JSON.parse(localStorage.getItem("pp-pro") || "null"); }catch(e){ return null; } })();
const proSave = () => { try{ PRO ? localStorage.setItem("pp-pro", JSON.stringify(PRO)) : localStorage.removeItem("pp-pro"); }catch(e){} };
const proActive = () => PRO?.store === "ios" || !!(PRO?.key && !["expired", "disabled"].includes(PRO.status) && !(PRO.expires && Date.parse(PRO.expires) < Date.now()));
const isPro = () => !proLive() || proActive();
function requirePro(f){ if(isPro()) return true; openPro(f); return false; }
const proTeaser = f => `<div class="pro-teaser">${I("star")}<span><b>${esc(PRO_FEATURES.find(x => x[0] === f)?.[2] || "Deze functie")}</b> hoort bij Skipilot Pro.</span><button type="button" class="btn ghost" onclick="openPro('${f}')">Bekijk Pro</button></div>`;
const LS_API = "https://api.lemonsqueezy.com/v1/licenses/";
async function lsCall(action, params){
  const r = await fetch(LS_API + action, {method:"POST", headers:{Accept:"application/json", "Content-Type":"application/x-www-form-urlencoded"}, body:new URLSearchParams(params)});
  return r.json();
}
// alleen codes van onze eigen winkel en ons eigen product tellen
const proMatches = m => (!PRO_CFG.storeId || m?.store_id === PRO_CFG.storeId) && (!PRO_CFG.productId || m?.product_id === PRO_CFG.productId);
async function proActivate(key){
  key = (key || "").trim();
  if(!key){ toast("Vul je licentiecode in."); return; }
  try{
    const d = await lsCall("activate", {license_key:key, instance_name:"Skipilot op " + (/iPhone|iPad/.test(navigator.userAgent) ? "iPhone" : /Android/.test(navigator.userAgent) ? "Android" : "computer")});
    if(!d.activated){ toast(/limit/i.test(d.error || "") ? "Deze code is al op het maximale aantal apparaten gebruikt. Zet Pro eerst uit op een ander apparaat." : "Deze code werkt niet. Controleer of je hem goed hebt overgenomen.", 4500); return; }
    if(!proMatches(d.meta)){ toast("Deze code hoort niet bij Skipilot."); return; }
    PRO = {key, instance:d.instance?.id || null, status:d.license_key?.status || "active", expires:d.license_key?.expires_at || null, checked:Date.now(), email:d.meta?.customer_email || ""};
    proSave(); renderPro(); openPro(); update();
    toast("Pro staat aan. Veel skiplezier!", 3500);
  }catch(e){ toast("Geen verbinding met de licentieserver. Probeer het later opnieuw."); }
}
// ---- App Store (iOS-app) ----
const appStore = (method, extra) => window.Capacitor.nativePromise("Store", method, {id:IOS_PRO.productId, ...extra});
let iosPrice = null;
// bij elke start: de App Store weet het ook zonder internet, en een terugbetaalde aankoop valt zo weer weg
async function iosCheck(){
  try{ const {owned} = await appStore("owned"); iosOwned(owned); }catch(e){}
}
function iosOwned(owned){
  if(owned === (PRO?.store === "ios")) return;
  PRO = owned ? {store:"ios"} : null; proSave(); renderPro(); update();
  if($("proDlg")) openPro();
}
async function iosBuy(){
  const b = $("proBuy"); if(b) b.disabled = true;
  try{
    const {state} = await appStore("buy");
    if(state === "bought"){ iosOwned(true); toast("Pro staat aan. Veel skiplezier!", 3500); }
    else if(state === "pending") toast("De aankoop wacht op goedkeuring. Pro gaat vanzelf aan zodra hij rond is.", 4500);
  }catch(e){ toast("De App Store is nu niet bereikbaar. Probeer het later opnieuw.", 4000); }
  if(b) b.disabled = false;
}
async function iosRestore(){
  try{
    const {owned} = await appStore("restore");
    if(owned){ iosOwned(true); toast("Pro is teruggezet. Veel skiplezier!", 3500); }
    else toast("Geen eerdere aankoop van Pro gevonden op deze Apple ID.", 4000);
  }catch(e){ toast("De App Store is nu niet bereikbaar. Probeer het later opnieuw.", 4000); }
}
async function iosLoadPrice(){
  if(iosPrice) return;
  try{ iosPrice = (await appStore("product")).price; const el = $("proPrice"); if(el) el.textContent = iosPrice; }catch(e){}
}

// eens per week kijken of de code nog geldig is; zonder internet blijft Pro gewoon werken
async function proCheck(){
  if(IOS_PRO){ if(proLive()) iosCheck(); return; }
  if(!proLive() || !PRO?.key || !navigator.onLine || Date.now() - (PRO.checked || 0) < 7*864e5) return;
  try{
    const d = await lsCall("validate", {license_key:PRO.key, ...(PRO.instance ? {instance_id:PRO.instance} : {})});
    if(d.license_key){ if(!proMatches(d.meta)) PRO = null; else Object.assign(PRO, {status:d.license_key.status, expires:d.license_key.expires_at, checked:Date.now()}); }
    else if(/not found/i.test(d.error || "")) PRO = null;
    proSave(); renderPro();
  }catch(e){}
}
async function proDeactivate(){
  if(PRO?.instance){ try{ await lsCall("deactivate", {license_key:PRO.key, instance_id:PRO.instance}); }catch(e){} }
  PRO = null; proSave(); renderPro(); openPro(); update();
  toast("Pro staat uit op dit apparaat. Je kunt je code nu op een ander apparaat gebruiken.", 4000);
}
function openPro(f){
  $("proDlg")?.remove();
  const feat = PRO_FEATURES.find(x => x[0] === f), on = proActive();
  const div = document.createElement("div"); div.id = "proDlg"; div.className = "pro-dlg"; div.setAttribute("role", "dialog"); div.setAttribute("aria-modal", "true");
  div.innerHTML = `<div class="pro-card">
    <div class="pro-head"><img src="icons/logo.svg" alt="" width="44" height="44"><div><p class="label">Skipilot</p><h2>Pro</h2></div><button type="button" class="icon-btn" id="proClose" aria-label="Sluiten">${I("close")}</button></div>
    <div class="pro-hero"><b>${tr("Haal alles uit elke skidag")}</b><span>${tr("Eenmalig, geen abonnement. Steun een onafhankelijke app.")}</span></div>
    ${feat && !on ? `<p class="pro-why">${I(feat[1])}<span><b>${esc(feat[2])}</b> hoort bij Pro.</span></p>` : ""}
    ${on ? `<p class="pro-on">${I("check")}<span><b>Pro staat aan op dit apparaat.</b>${PRO.store === "ios" ? " Gekocht via de App Store." : PRO.email ? ` Gekocht met ${esc(PRO.email)}.` : ""}</span></p>` : ""}
    <ul class="pro-list pro-grid">${PRO_FEATURES.map(([k, ic, t]) => `<li class="${k === f ? "hl" : ""}">${I(ic)}<span>${esc(tr(t))}</span>${k === "video" ? `<em>${tr("Nieuw")}</em>` : ""}</li>`).join("")}</ul>
    <p class="m-hint">Alles voor je veiligheid blijft gratis: route plannen, navigatie, weer, de laatste-liftwaarschuwing en SOS. Meedoen met een groep is ook gratis.</p>
    ${on ? (IOS_PRO ? "" : `<button type="button" class="btn ghost" id="proOff">Pro op dit apparaat uitzetten</button>`) : IOS_PRO ? `
      <div class="pro-buy"><div class="pro-price"><b id="proPrice">${esc(iosPrice || PRO_CFG.price || "")}</b><span>${esc(PRO_CFG.period || "")}</span></div>
      <button type="button" class="btn primary" id="proBuy">${I("star")}Koop Pro</button></div>
      <button type="button" class="btn ghost" id="proRestore">Aankopen herstellen</button>
      <p class="m-hint">Eenmalige aankoop via de App Store. Werkt op al je iPhones met dezelfde Apple ID.</p>` : `
      <div class="pro-buy"><div class="pro-price"><b>${esc(PRO_CFG.price || "")}</b><span>${esc(PRO_CFG.period || "")}</span></div>
      ${PRO_CFG.checkout ? `<a class="btn primary" id="proBuy" href="${esc(PRO_CFG.checkout)}" target="_blank" rel="noopener">${I("star")}Koop Pro</a>` : `<button type="button" class="btn primary" disabled>Binnenkort te koop</button>`}</div>
      <p class="label">Heb je al een licentiecode?</p>
      <div class="pro-key"><input type="text" id="proKey" placeholder="XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX" autocomplete="off" autocapitalize="characters" spellcheck="false"><button type="button" class="btn ghost" id="proAct">Activeren</button></div>
      <p class="m-hint">Na het betalen krijg je de code per e-mail. Je kunt hem op meerdere eigen apparaten gebruiken.</p>`}
    <p class="pro-links"><a href="privacy.html" target="_blank" rel="noopener">Privacyverklaring</a> · <a href="voorwaarden.html" target="_blank" rel="noopener">Voorwaarden</a></p>
  </div>`;
  document.body.appendChild(div);
  const close = () => animRemove(div);
  $("proClose").onclick = close;
  div.addEventListener("click", e => { if(e.target === div) close(); });
  $("proAct")?.addEventListener("click", () => proActivate($("proKey").value));
  $("proKey")?.addEventListener("keydown", e => { if(e.key === "Enter") proActivate(e.target.value); });
  $("proOff")?.addEventListener("click", proDeactivate);
  $("proRestore")?.addEventListener("click", iosRestore);
  if(IOS_PRO){ $("proBuy")?.addEventListener("click", iosBuy); iosLoadPrice(); }
}
function renderPro(){
  const sec = $("proSec"); if(!sec) return;
  sec.hidden = !proLive();
  $("proState").textContent = proActive() ? "Pro staat aan op dit apparaat." : "Groepen, lunchstop, zon en schaduw, je hotel of auto, en je seizoensrecords.";
  $("proMore").textContent = tr(proActive() ? "Beheer Pro" : "Bekijk Pro");
  // zonder Pro staan de Pro-instellingen uit, ook als ze eerder aan stonden
  if(!isPro() && (S.sunOn || S.sunny)){ S.sunOn = S.sunny = false; save(); if(S.area){ drawSun(); } }
}
$("proMore").onclick = () => openPro();
renderPro(); setTimeout(proCheck, IOS_PRO ? 0 : 5000);

// navigatie stoppen en alles van de route van het scherm halen; daarna direct een nieuwe kiezen
function clearRoute(){
  if(S.follow) toggleFollow();
  if(S.draw) stopDraw();
  map.closePopup();
  S.from = null; S.to = null; S.via = null; S.target = null; S.wps = []; S.planBy = null; S.fromMe = false; S.pick = "from"; S.lunch = null; S.tour = null;
  profMarker?.remove(); profMarker = null;
  update(); setPeek();
  if(!isSide()) setSheet(false);
  toast("Route gewist. Tik op de kaart voor een nieuwe.");
}


// ================= tabbalk en dashboards =================
// Onderin een zwevende glazen tabbalk: Kaart · Vandaag · Groep · Ik. Vandaag en Ik zijn dashboards met kaarten van matglas;
// Groep is het bestaande groepsvenster. Tijdens navigeren, tekenen en de 3D-terugblik verdwijnt de balk.
let TAB = "map";
const TAB_PANELS = {today:"today", plan:"plan", group:"group", me:"me"};
function setTab(t){
  if(t === TAB && t !== "map"){ $(TAB_PANELS[t]).scrollTop = 0; return; }
  buzz();
  ["picker", "status", "diary", "menu", ...Object.values(TAB_PANELS)].forEach(id => { if(id !== TAB_PANELS[t]) $(id).hidden = true; });
  $("layerMenu").hidden = true;
  // vensters schuiven in de richting van de tab binnen
  const dir = Math.sign(TAB_ORDER.indexOf(t) - TAB_ORDER.indexOf(TAB)) || 1, panel = $(TAB_PANELS[t]);
  if(panel){ panel.style.setProperty("--dx", `${dir * 36}px`); panel.classList.remove("tab-in"); void panel.offsetWidth; panel.classList.add("tab-in"); }
  TAB = t; tabPaint();
  if(t === "today") openToday(); else if(t === "plan") openPlan(); else if(t === "group") openGroup(); else if(t === "me") openMe();
}
function tabPaint(){
  // met het menu open is geen enkele tab actief (het menu hoort bij geen van de vijf)
  const menuOpen = !$("menu").hidden, ind0 = $("tabInd"); if(ind0) ind0.style.opacity = menuOpen ? "0" : "";
  document.querySelectorAll("#tabbar button").forEach(b => b.toggleAttribute("aria-current", !menuOpen && b.dataset.tab === TAB));
  // de donkere pil schuift mee naar de actieve tab
  requestAnimationFrame(() => { const b = document.querySelector(`#tabbar button[data-tab="${TAB}"]`), ind = $("tabInd"); if(!b || !ind) return;
    // liggend staan de tabs onder elkaar: de pil schuift dan verticaal
    if(ind.dataset.tab && ind.dataset.tab !== TAB && !calm()){ ind.classList.remove("go"); void ind.offsetWidth; ind.classList.add("go"); } ind.dataset.tab = TAB;
    if(isLand()){ ind.style.width = b.offsetWidth + "px"; ind.style.height = b.offsetHeight + "px"; ind.style.transform = `translateY(${b.offsetTop - 5}px)`; }
    else { ind.style.height = ""; ind.style.width = b.offsetWidth + "px"; ind.style.transform = `translateX(${b.offsetLeft - 6}px)`; } });
}
addEventListener("resize", tabPaint); setTimeout(tabPaint, 300);
const TAB_ORDER = ["map", "today", "plan", "group", "me"];
document.querySelectorAll("#tabbar button").forEach(b => b.onclick = () => setTab(b.dataset.tab));
// gaat een venster dicht (kruisje, vegen), dan staat de tabbalk weer op Kaart
new MutationObserver(() => {
  if(TAB !== "map" && $(TAB_PANELS[TAB])?.hidden){ TAB = "map"; tabPaint(); }
}).observe(document.body, {subtree:true, attributes:true, attributeFilter:["hidden"]});

// getallen tellen op bij het openen (alleen zonder "minder beweging")
function countUp(root){
  if(calm()) return;
  root.querySelectorAll("[data-n]").forEach(el => {
    const to = +el.dataset.n, dec = +(el.dataset.dec || 0), t0 = performance.now(), dur = 700;
    const fmt = v => v.toLocaleString(LOCALE, {minimumFractionDigits:dec, maximumFractionDigits:dec});
    const step = now => { const k = Math.min(1, (now - t0) / dur), e = 1 - (1 - k) ** 3; el.textContent = fmt(to * e); if(k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  });
}
const num = (v, dec = 0) => `<b data-n="${v}" data-dec="${dec}">${(+v).toLocaleString(LOCALE, {minimumFractionDigits:dec, maximumFractionDigits:dec})}</b>`;
function greeting(){
  const h = zoned().getHours();
  return h < 5 ? "Goedenacht" : h < 11 ? "Goedemorgen" : h < 15 ? "Goedemiddag" : h < 18 ? "Nog één afdaling?" : "Goedenavond";
}
const dashHead = (label, title, closeId) => `<div class="dash-head"><div><p class="label">${label}</p><h2>${title}</h2></div><button type="button" class="icon-btn" id="${closeId}" aria-label="Sluiten"><svg class="ic"><use href="#i-close"/></svg></button></div>`;
// een piste aantikken: route erheen en terug naar de kaart
function goPiste(ei){
  const ch = chainFrom(ei);
  const go = () => {
    S.target = ch; S.via = null; S.pick = "from"; S.planBy = null; S.wps = [];
    if(S.pos && S.fromMe) S.from = nearestNode(S.pos.lat, S.pos.lon).n; else if(S.from == null) S.from = ch.start;
    // vensters meteen weg (de overgang zelf verzorgt de animatie)
    ["today", "me", "group", "picker"].forEach(id => { const el = $(id); if(el && !el.hidden){ HIDDEN.set.call(el, true); el.hidden = true; } });
    TAB = "map"; tabPaint(); update(); fitRoute();
  };
  // View Transitions: het venster gaat vloeiend over in de kaart met de route
  if(document.startViewTransition && !calm() && !light()) document.startViewTransition(go); else go();
}
// berg-illustratie voor de bovenste kaart (zelfde stijl als het logo en de App Store-header)
const HERO_ART = `<svg class="hero-art" viewBox="0 0 400 200" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
  <defs><linearGradient id="hSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7DB3E0"/><stop offset="1" stop-color="#2F6E9F"/></linearGradient>
  <linearGradient id="hSh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#DCE9F4"/><stop offset="1" stop-color="#9DBBD3"/></linearGradient></defs>
  <rect width="400" height="200" fill="url(#hSky)"/><circle cx="330" cy="46" r="20" fill="#fff" opacity=".85"/>
  <path d="M120 200 210 70 250 110 290 80 400 170V200Z" fill="#A9C6DD" opacity=".7"/>
  <path d="M150 200 255 40 360 200Z" fill="#fff"/><path d="M255 40 360 200H272L265 120 278 96Z" fill="url(#hSh)"/>
  <path d="M255 52c18 12 18 26 2 36s-16 22 4 34 18 26-2 40" fill="none" stroke="#FFC400" stroke-width="5" stroke-linecap="round"/>
  <path d="M0 200V178q90-22 190-6t210-4V200Z" fill="#F2F7FB"/></svg>`;

// eigen skyline per skigebied: uit de echte toppen (of, zolang die er niet zijn, de hoogste punten van het pistenet),
// gezien vanuit het zuiden; drie lagen, sneeuwkappen, de naam van de hoogste top en een lucht naar het moment van de dag
function heroSky(){
  const h = areaMin() / 60;
  if(h >= 5 && h < 8) return {k:"dawn", a:"#F7C9A9", b:"#8FB0DE", fg:"#4B5E86"};
  if(h >= 8 && h < 16) return {k:"day", a:"#86BCE6", b:"#2F6E9F", fg:"#2B5A82"};
  if(h >= 16 && h < 18.5) return {k:"gold", a:"#F7C873", b:"#6E8EC6", fg:"#4A5F8E"};
  if(h >= 18.5 && h < 21.5) return {k:"dusk", a:"#9A72B8", b:"#283C6E", fg:"#2A2F5A"};
  return {k:"night", a:"#13274A", b:"#0A1630", fg:"#0D1B36"};
}
function heroSkyline(A){
  const pts = (A.peaks?.length ? A.peaks.map(p => [p[0], p[1], p[2], p[3]]) : A.nodes.filter(n => n.ele != null).map(n => [n.lat, n.lon, n.ele, ""]));
  if(pts.length < 3) return HERO_ART;
  const W = 400, H = 200, lons = pts.map(p => p[1]), l0 = Math.min(...lons), l1 = Math.max(...lons), span = (l1 - l0) || .01;
  const eles = pts.map(p => p[2]).sort((a, b) => a - b), eMax = eles[eles.length - 1], eMin = Math.min(eles[Math.floor(eles.length * .25)], eMax - 400);
  const X = lon => 20 + (lon - l0) / span * (W - 40), Y = (e, top, bot) => bot - (e - eMin) / ((eMax - eMin) || 1) * (bot - top);
  // hoogte per kolom: elke top als een kegel met een zachte flank
  const ridge = (list, top, bot, slope) => { const N = 80, col = [];
    for(let i = 0; i <= N; i++){ const x = i / N * W; let y = bot + 40;
      for(const p of list){ const px = X(p[1]), py = Y(p[2], top, bot); y = Math.min(y, py + Math.abs(x - px) * slope); }
      y += Math.sin(x * .13 + top) * 1.6 + Math.sin(x * .41 + bot) * .9;   // grillige graat
      col.push([x, Math.min(y, bot + 40)]); }
    return col; };
  const path = col => `M0 ${H}L` + col.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join("L") + `L${W} ${H}Z`;
  const sorted = [...pts].sort((a, b) => b[2] - a[2]);
  const far = ridge(sorted.slice(0, 80), 70, 140, .55), mid = ridge(sorted.slice(0, 30), 64, 156, .75), near = ridge(sorted.slice(8, 60).map(p => [p[0], p[1], p[2] * .9, p[3]]), 150, 196, 1);
  const sky = heroSky(), top = sorted.find(p => p[3]) || sorted[0], tx = X(top[1]), ty = Y(top[2], 64, 156);
  const hour = areaMin() / 60, sunX = 30 + ((hour - 6) / 14) * 340, sunY = 70 - Math.sin(Math.max(0, Math.min(1, (hour - 6) / 14)) * Math.PI) * 45;
  const stars = sky.k === "night" ? Array.from({length:26}, (_, i) => `<circle cx="${(i * 97) % 400}" cy="${(i * 53) % 90}" r="${(i % 3) * .4 + .5}" fill="#fff" opacity="${.4 + (i % 4) * .15}"/>`).join("") : "";
  return `<svg class="hero-art" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
    <defs><linearGradient id="hsSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky.b}"/><stop offset="1" stop-color="${sky.a}"/></linearGradient>
    <linearGradient id="hsSnow" x1="0" y1="0" x2="0" y2="1">${sky.k === "night" || sky.k === "dusk" ? `<stop offset="0" stop-color="#DCE5F2"/><stop offset=".5" stop-color="#8FA5C4"/><stop offset="1" stop-color="#3E5478"/>` : `<stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#EEF4FA"/><stop offset="1" stop-color="#B7CEE0"/>`}</linearGradient>
    <linearGradient id="hsFar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="${sky.fg}" stop-opacity=".35"/></linearGradient></defs>
    <rect width="${W}" height="${H}" fill="url(#hsSky)"/>${stars}
    <circle class="sun" cx="${sunX.toFixed(0)}" cy="${sunY.toFixed(0)}" r="${sky.k === "night" ? 11 : 17}" fill="${sky.k === "night" ? "#F2F6FF" : "#FFF6DC"}" opacity=".9"/>
    <path class="hs-far" d="${path(far)}" fill="url(#hsFar)"/>
    <path class="hs-mid" d="${path(mid)}" fill="url(#hsSnow)"/>
    <path class="hs-near" d="${path(near)}" fill="${sky.k === "night" ? "#203a5c" : "#DCE8F2"}" opacity=".95"/>
    ${top[3] ? `<g class="hs-lbl"><circle cx="${tx.toFixed(0)}" cy="${(ty - 2).toFixed(0)}" r="2.6" fill="#fff"/><text x="${Math.min(W - 6, Math.max(6, tx)).toFixed(0)}" y="${(ty - 9).toFixed(0)}" text-anchor="${tx > W - 80 ? "end" : tx < 80 ? "start" : "middle"}">${esc(top[3])} · ${top[2].toLocaleString(LOCALE)} m</text></g>` : ""}
  </svg>`;
}
function openToday(){ const b = $("today"); b.hidden = false; b._fresh = true; b._h = ""; renderToday(); if(S.area && (!S.wx || S.wx.area !== S.area.id)) loadWeather(); }
function renderToday(){
  const box = $("today"), A = S.area;
  if(!A){ box.innerHTML = dashHead(greeting(), "Vandaag", "tdClose") + `<div class="dash-empty"><div class="empty-ill">${ART("noarea")}</div><p>Kies eerst een skigebied, dan zie je hier het weer, de sneeuw en de mooiste pistes van vandaag.</p><button type="button" class="btn primary" id="tdPick">${I("search")}Kies een skigebied</button></div>`;
    $("tdClose").onclick = () => box.hidden = true; $("tdPick").onclick = () => { box.hidden = true; openPicker(); }; return; }
  const r = A.row, w = S.wx && S.wx.area === A.id ? S.wx : null;
  const lifts = A.edges.filter(e => e.t === "l"), liftKeys = new Set(lifts.map(e => e.key ?? e.i));
  const openKeys = new Set(lifts.filter(e => !S.closed.has(e.i)).map(e => e.key ?? e.i));
  const windRisk = [...(S.risk?.lifts || [])].filter(i => !S.closed.has(i)).length;
  const nowM = areaMin(), close = toMin(S.liftClose), toGo = close - nowM;
  const sk = S.wxFail === A.id ? '<i class="nodata">–</i>' : '<i class="skel"></i>';
  const tile = (icon, label, val, unit, sub) => `<div class="tile">${I(icon)}<span>${label}</span><p>${val ?? sk}${val != null && unit ? `<small>${unit}</small>` : ""}</p>${sub ? `<small class="t-sub">${sub}</small>` : ""}</div>`;
  const home = getHome?.();
  const act = (id, icon, label) => `<button type="button" class="act" id="${id}"><span>${I(icon)}</span>${label}</button>`;
  const picks = areaPicks(), best = w ? bestSnow(w.c, w.cd, w.fresh) : [];
  const pcard = (e, top, why, i, k) => `<button type="button" class="pcard" data-k="${k}" data-i="${i}" style="--c:${DIFF[e.diff]?.col || "#888"}"><span class="node${isDark(e.diff) ? " dark" : ""}" style="--c:${DIFF[e.diff]?.col || "#888"}">${esc(e.ref) || I("ski")}</span><small>${top}</small><b>${esc(uc(tr(pisteLabel(e))))}</b><i>${why}</i></button>`;
  const tday = D.day?.date === todayKey() ? D.day : loadDay(todayKey()), ts = tday && tday.pts.length > 1 ? daySummary(tday) : null;
  let days = "";
  if(w){
    const Dd = w.d[0].daily, i0 = Math.max(0, Dd.time.indexOf(w.c.time.slice(0, 10)));
    days = Dd.time.slice(i0, i0 + 4).map((t, k) => { const i = i0 + k, [dt, di] = wxInfo(Dd.weather_code[i]), sn = Dd.snowfall_sum[i] || 0;
      return `<div class="fday"><small>${k === 0 ? "Vandaag" : k === 1 ? "Morgen" : new Date(t + "T12:00").toLocaleDateString(LOCALE, {weekday:"short"})}</small>${I(di)}<b>${deg(Dd.temperature_2m_max[i])}</b><i>${deg(Dd.temperature_2m_min[i])}</i>${sn >= .5 ? `<em>${I("snow")}${Math.round(sn)} cm</em>` : "<em></em>"}</div>`; }).join("");
  }
  const html = dashHead(`${greeting()} · ${tr("vandaag in")}`, esc(r[1]), "tdClose")
    + `<section class="hero dc sky-${heroSky().k}${w ? "" : " nowx"}">${heroSkyline(A)}<div class="hero-txt">
        <p class="hero-temp">${w ? `${num(Math.round(w.c.temperature_2m))}<span>°</span>` : `<b class="hero-name">${S.wxFail === A.id ? tr("Weer niet beschikbaar") : tr("Weer laden…")}</b>`}</p>
        <p class="hero-sub">${w ? `${esc(w.txt)} · ${deg(w.cd.temperature_2m)} ${tr("in het dal")}${w.savedAt ? ` · ${tr("bewaard")} ${new Date(w.savedAt).toLocaleDateString(LOCALE, {weekday:"short"})} ${new Date(w.savedAt).toLocaleTimeString(LOCALE, {hour:"2-digit", minute:"2-digit"})}` : ""}` : S.wxFail === A.id ? `<button type="button" class="hero-retry" id="tdRetry">${I("reset")}${tr("Opnieuw")}</button>` : ""}</p>
        <p class="hero-alt">${I("flag")}${r[9] ?? "?"}–${r[10] ?? "?"} m · ${COUNTRY[r[2]] || r[2]}</p></div></section>`
    + `<div class="tiles dc">
        ${w || S.wxFail !== A.id ? (!w ? tile("snow", "Vers", null, "cm", "") : w.fresh != null ? tile("snow", "Vers", num(Math.round(w.fresh)), "cm", w.obs?.fresh != null ? tr("gemeten, 24 uur") : `${tr("laatste 24 uur")} <span class="est">≈</span>`)
          : tile("snow", "Verwacht", num(Math.round(w.next24 || 0)), "cm", `${tr("komende 24 uur")} <span class="est">≈</span>`)) : ""}
        ${w || S.wxFail !== A.id ? (!w ? tile("depth", "Sneeuw", null, "cm", "") : w.depth != null ? tile("depth", "Sneeuw", num(w.depth), "cm", w.obs ? obsLine(w.obs) : `${tr("op de top")} <span class="est">≈</span>`)
          : A.obsDone ? "" : tile("depth", "Sneeuw", null, "cm", tr("meting zoeken…"))) : ""}
        ${!(w || S.wxFail !== A.id) ? "" : tile("wind", "Wind", w ? num(Math.round(w.c.wind_speed_10m)) : null, "km/u", w && w.c.wind_gusts_10m >= 60 ? `<span class="warnc">${tr("stoten tot")} ${Math.round(w.c.wind_gusts_10m)}</span>` : (w && w.c.wind_gusts_10m != null ? `${tr("stoten tot")} ${Math.round(w.c.wind_gusts_10m)}` : tr("op de top")))}
        ${tile("lift", "Liften", num(liftKeys.size), "", windRisk ? `<span class="warnc">${windRisk} ${tr("mogelijk dicht door wind")} <span class="est">≈</span></span>` : liftKeys.size > openKeys.size ? `${liftKeys.size - openKeys.size} ${tr("door jou gesloten")}` : tr("in dit gebied"))}
      </div>`
    + (toGo > 0 && toGo <= 90 ? `<div class="closing-card dc">${I("clock")}<span><b>${tr("Liften sluiten over")} ${toGo} min</b><small>${tr("Laatste lift om")} ${S.liftClose}</small></span></div>` : "")
    + (tripGet() && dayDiff(tripGet().to) >= 0 ? tripCard() : "")
    + `<div class="acts dc">${act("tdDay", "sun", "Dagroute")}${`<a class="act" id="tdTicket" href="${esc(ticketUrl())}" target="_blank" rel="noopener"><span>${I("ticket")}</span>${tr("Skipas")}</a>`}${act("tdHome", home?.kind === "auto" ? "car" : "bed", home ? (home.kind === "auto" ? "Naar je auto" : "Naar je hotel") : "Hotel bewaren")}${act("tdGroup", "group", "Groep")}</div>`
    + `<button type="button" class="day-card dc" id="tdMe"><div><p class="label">${tr("Jouw dag")}</p>${ts && ts.n > 1
        ? `<div class="mini-stats"><span>${num(ts.km, 1)}<small>km</small></span><span>${num(Math.round(ts.hm))}<small>hm</small></span><span>${num(ts.runs)}<small>${tr("afdalingen")}</small></span></div>`
        : `<p class="muted">${D.rec ? tr("Het dagboek neemt op. Zodra je skiet, zie je hier je kilometers.") : tr("Houd je skidag bij: kilometers, hoogtemeters en topsnelheid.")}</p>`}</div>${I("chev")}</button>`
    + (best.length ? `<section class="dc"><p class="label">${I("snow")}Beste sneeuw nu <span class="est">≈</span></p><div class="hscroll">${best.map((g, i) => pcard(g.e, tr("Beste sneeuw"), g.reason, i, "b")).join("")}</div></section>` : "")
    + (picks.length ? `<section class="dc"><p class="label">${I("star")}${tr("Aanraders")}</p><div class="hscroll">${picks.map((x, i) => pcard(x.g.e, tr(x.label), x.why, i, "p")).join("")}</div></section>` : "")
    + (w ? `<section class="dc"><p class="label">${I("calendar")}${tr("Komende dagen")}</p><div class="fdays">${days}</div></section>` : "")
    // Het belangrijkste staat bovenaan (weer, liften, jouw dag, aanraders); de rest zit achter één rij, zodat het scherm geen negen blokken lang is.
    + `<details class="more-area" id="tdMore"${S.moreOpen ? " open" : ""}><summary>${I("flag")}<span>${tr("Meer over dit gebied")}</span>${I("chev")}</summary>`
    + freeSection() + wxCharts() + collectSection(A) + areaInfo()
    + camsSection(A)
    + `<section class="dc"><p class="label">${I("warn")}${tr("Lawinegevaar")}</p>${avScale()}${(() => { const av = AVALANCHE_REGION[`${r[2]}|${r[3]}`] || AVALANCHE[r[2]]; return `<a class="btn ghost av-link" href="${av ? av[0] : "https://www.avalanches.org/"}" target="_blank" rel="noopener">${I("warn")}Lawinebericht</a>`; })()}</section></details>`;
  // Het weer en de webcams komen later binnen en tekenen dit scherm opnieuw: dan niets doen als er niets veranderd is,
  // en de kaarten niet opnieuw laten binnenkomen (dat flikkerde en kostte elke keer een volledige opbouw).
  if(box._h === html && box.firstElementChild) return;
  box.classList.toggle("still", !box._fresh); box._fresh = false;
  box._h = html; box.innerHTML = html;
  $("tdMore")?.addEventListener("toggle", e => { S.moreOpen = e.target.open; box._h = ""; });
  $("tdClose").onclick = () => box.hidden = true;
  $("tdRetry")?.addEventListener("click", () => { S.wxFail = null; renderToday(); loadWeather(); });
  $("tdDay").onclick = () => { setTab("map"); dayRoute(); };
  $("tdHome").onclick = () => { setTab("map"); home ? goHome() : homeMenu(); };
  $("tdGroup").onclick = () => setTab("group");
  $("tdMe").onclick = () => setTab("me");
  $("aiCompare")?.addEventListener("click", openCompare);
  $("tripOpen")?.addEventListener("click", openTrip);
  $("colMap")?.addEventListener("click", () => { box.hidden = true; if(typeof setTab === "function") setTab("map"); showCollected(true); });
  wireFree(box);
  box.querySelectorAll("[data-cam]").forEach(b => b.onclick = () => camView(A.cams[+b.dataset.cam]));
  if(A.cams === undefined){ A.cams = null; loadCams(A).then(() => { if(S.area === A && !box.hidden) renderToday(); }); }
  box.querySelectorAll(".pcard").forEach(b => b.onclick = () => goPiste(b.dataset.k === "b" ? best[+b.dataset.i].e.i : picks[+b.dataset.i].g.e.i));
  countUp(box);
  heroWeather(box);
}

// ---- Ik: jouw skidag, je seizoen, prestaties en instellingen ----
function ring(v, max, color, label, val, unit){
  const k = Math.max(0, Math.min(1, max ? v / max : 0)), R = 34, C = 2 * Math.PI * R;
  return `<div class="ring"><svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="${R}" class="rg-bg"/><circle cx="40" cy="40" r="${R}" class="rg-fg" style="stroke:${color};stroke-dasharray:${C};--dash:${C};stroke-dashoffset:${C * (1 - k)}"/></svg><p>${val}<small>${unit}</small></p><span>${label}</span></div>`;
}
function openMe(){ $("me").hidden = false; renderMe(); }
function renderMe(){
  const box = $("me"), days = allDays(), tk = todayKey();
  const tday = D.day?.date === tk ? D.day : loadDay(tk), ts = tday && tday.pts.length > 1 ? daySummary(tday) : null;
  const rec = days.reduce((m, x) => ({km:Math.max(m.km, x.s.km), hm:Math.max(m.hm, x.s.hm), runs:Math.max(m.runs, x.s.runs)}), {km:0, hm:0, runs:0});
  const season = days.length ? seasonOf(days[0].d) : null, sd = season ? days.filter(x => seasonOf(x.d) === season) : [];
  const tot = sd.reduce((a, x) => ({km:a.km + x.s.km, hm:a.hm + x.s.hm}), {km:0, hm:0});
  const bars = sd.slice(0, 14).reverse(), bmax = Math.max(1, ...bars.map(x => x.s.km));
  const a = days.length ? badgeStats() : null, got = a ? BADGES.filter(b => b.v(a) >= b.goal) : [];
  const row = (id, icon, color, label, sub) => `<button type="button" class="me-row" id="${id}"><span class="sq" style="background:${color}">${I(icon)}</span><span class="mr-t"><b>${label}</b>${sub ? `<small>${sub}</small>` : ""}</span>${I("chev")}</button>`;
  box.innerHTML = dashHead(season ? `${tr("Seizoen")} ${season}` : tr("Jouw skiseizoen"), "Ik", "meClose")
    + `<section class="me-today dc"><div class="me-top"><p class="label">${I("rec")}${tr("Vandaag")}</p>${D.rec ? `<span class="rec-pill">${I("rec")}${tr("Opname")}</span>` : ""}</div>`
    + (ts && ts.n > 1 ? `<div class="rings">${ring(ts.km, Math.max(20, rec.km), "#2B7FC4", tr("kilometer"), num(ts.km, 1), "km")}${ring(ts.hm, Math.max(3000, rec.hm), "#7C3AED", tr("hoogtemeters"), num(Math.round(ts.hm)), "hm")}${ring(ts.runs, Math.max(15, rec.runs), "#1F9D57", tr("afdalingen"), num(ts.runs), "")}</div>
        <div class="me-speed">${I("speed")}<span>${tr("Topsnelheid")}</span>${num(Math.round(ts.vmax))}<small>km/u</small></div>
        ${ts.jumps ? `<div class="me-speed me-jump">${I("flag")}<span>${tr("Langste sprong")} · ${ts.jumps}×</span><b>${airTxt(ts.airMax)}</b><small>s</small></div>` : ""}
        <div class="me-btns">${D.rec ? `<button type="button" class="btn ghost" id="mePhoto">${I("eye")}${tr("Foto")}</button>` : ""}<button type="button" class="btn ghost" id="meDiary">${I("book")}Skidagboek</button>${M3.supported && !M3.failed ? `<button type="button" class="btn primary" id="me3d">${I("layers")}Bekijk je dag in 3D</button>` : ""}</div>`
      : `<p class="muted">${D.rec ? tr("Het dagboek neemt op. Zodra je skiet, zie je hier je kilometers.") : tr("Houd je skidag bij: kilometers, hoogtemeters en topsnelheid.")}</p>${D.rec ? "" : `<button type="button" class="btn primary" id="meStart">${I("rec")}Begin met opnemen</button>`}`)
    + `</section>`
    + (sd.length ? `<section class="dc"><p class="label">${I("calendar")}${tr("Mijn seizoen")}</p><div class="me-season"><div class="ms-tot"><span>${num(sd.length)}<small>${tr("dagen")}</small></span><span>${num(Math.round(tot.km))}<small>km</small></span><span>${num(Math.round(tot.hm))}<small>hm</small></span></div>
        <div class="bars">${bars.map((x, bi) => `<i style="--h:${Math.max(6, Math.round(100 * x.s.km / bmax))}%;animation-delay:${bi * 40}ms" title="${niceDate(x.d)}: ${kmTxt(x.s.km)} km"></i>`).join("")}</div></div>
        <div class="goal">${goalKm() ? `<div class="goal-bar"><div class="goal-t"><b>${tr("Seizoensdoel")}</b><span>${num(Math.round(Math.min(tot.km, goalKm())))} / ${goalKm()} km</span></div><div class="goal-track"><i style="--k:${Math.min(100, tot.km / goalKm() * 100).toFixed(1)}%"></i></div></div>` : `<p class="goal-q">${tr("Stel een seizoensdoel in")}</p>`}
          <div class="chips goal-chips">${GOALS.map(g => `<button type="button" class="chip" data-goal="${g}" aria-pressed="${goalKm() === g}">${g} km</button>`).join("")}</div></div></section>
      ${weekChallenges()}${seasonCal(sd)}
      <button type="button" class="wr-tease dc" id="meWrapped"><span class="wr-tease-art">${I("star")}</span><span><b>${tr("Jouw seizoen in beeld")}</b><small>${tr("Je hoogtepunten om te delen")}</small></span>${I("chev")}</button>`
      : `<section class="dc me-empty"><div class="empty-ill wide">${ART("season")}</div><p class="label">${I("calendar")}${tr("Mijn seizoen")}</p><div class="ms-tot"><span>0<small>${tr("dagen")}</small></span><span>0<small>km</small></span><span>0<small>hm</small></span></div>
        <p class="muted">${tr("Na je eerste skidag zie je hier je seizoen, je records en je prestaties.")}</p><div class="bdg-row">${BADGES.slice(0, 8).map(b => emblem(b, false)).join("")}</div></section>`)
    + (a ? `<button type="button" class="me-badges dc" id="meBadges"><div><p class="label">${I("star")}${tr("Prestaties")}</p><b>${got.length} / ${BADGES.length}</b><div class="bdg-row">${BADGES.slice(0, 8).map(b => emblem(b, b.v(a) >= b.goal)).join("")}</div></div>${I("chev")}</button>` : "")
    + `<section class="me-list dc">${row("meDiary2", "book", "#7C3AED", "Skidagboek", tr("Je dagen, records en GPX"))}${row("meSettings", "gear", "#5E6E80", "Instellingen", tr("Niveau, stem, kaart en taal"))}${$("proSec") && !$("proSec").hidden ? row("mePro", "star", "#E0A100", "Skipilot Pro", "") : ""}${row("meHelp", "help", "#1D6FB0", "Hulp en contact", "")}</section>`;
  $("meClose").onclick = () => box.hidden = true;
  const toDiary = () => { box.hidden = true; openDiary(); };
  $("meDiary")?.addEventListener("click", toDiary); $("meDiary2").onclick = toDiary; $("meBadges")?.addEventListener("click", toDiary);
  $("mePhoto")?.addEventListener("click", pickPhoto);
  $("me3d")?.addEventListener("click", () => { box.hidden = true; replayDay(tday); });
  $("meStart")?.addEventListener("click", () => { startRec(); renderMe(); });
  $("meSettings").onclick = () => { box.hidden = true; openMenu(); };
  $("mePro")?.addEventListener("click", () => { box.hidden = true; openPro(); });
  $("meWrapped")?.addEventListener("click", openWrapped);
  box.querySelectorAll("[data-goal]").forEach(b => b.onclick = () => { const g = +b.dataset.goal; localStorage.setItem("pp-goal", goalKm() === g ? "0" : String(g)); buzz("select"); renderMe(); });
  if(season) goalCheck(tot.km, season);
  $("meHelp").onclick = () => window.open(window.PP_STORE === "ios" || window.PP_STORE === "android" ? (window.PP_CONFIG?.site || "") + "support.html" : "support.html", "_blank");
  countUp(box);
}


// ================= animaties en microinteracties =================
// Alles met transform en opacity, en niets als iemand "minder beweging" heeft ingesteld (calm()).
// ripple op knoppen
document.addEventListener("pointerdown", e => {
  const b = e.target.closest(".btn.primary,.act,.tabbar button,.near-btn"); if(!b || calm()) return;
  const r = b.getBoundingClientRect(), d = Math.max(r.width, r.height) * 1.2, sp = document.createElement("span");
  sp.className = "ripple"; sp.style.cssText = `width:${d}px;height:${d}px;left:${e.clientX - r.left - d/2}px;top:${e.clientY - r.top - d/2}px`;
  b.appendChild(sp); setTimeout(() => sp.remove(), 600);
}, {passive:true});
// sneeuwvlokjes-confetti (aankomst, nieuwe prestatie)
// sneeuwvlokken die van boven naar beneden dwarrelen (bij aankomst)
function snowfall(n = 40){
  if(calm()) return;
  const c = document.createElement("canvas"), x = c.getContext("2d"), dpr = Math.min(2, devicePixelRatio || 1);
  c.className = "confetti"; c.width = innerWidth * dpr; c.height = innerHeight * dpr; document.body.appendChild(c); x.scale(dpr, dpr);
  const P = Array.from({length:n}, () => ({x:Math.random() * innerWidth, y:-20 - Math.random() * innerHeight * .6, v:1.2 + Math.random() * 2.2, r:1.5 + Math.random() * 3, w:Math.random() * 6, s:.6 + Math.random()}));
  const t0 = performance.now(), dur = 3200;
  const step = now => { const t = now - t0; x.clearRect(0, 0, innerWidth, innerHeight); x.fillStyle = "#fff";
    for(const p of P){ p.y += p.v; p.w += .03 * p.s; x.globalAlpha = Math.max(0, Math.min(.9, 1.2 - t / dur)); x.beginPath(); x.arc(p.x + Math.sin(p.w) * 10, p.y, p.r, 0, 7); x.fill(); }
    if(t < dur) requestAnimationFrame(step); else c.remove(); };
  requestAnimationFrame(step);
}
function confetti(n = 60){
  if(calm()) return;
  const c = document.createElement("canvas"), x = c.getContext("2d"), dpr = Math.min(2, devicePixelRatio || 1);
  c.className = "confetti"; c.width = innerWidth * dpr; c.height = innerHeight * dpr; document.body.appendChild(c); x.scale(dpr, dpr);
  const cols = ["#ffffff", "#A7C7DC", "#7CC0F5", "#FFC400", "#1F7FD6"];
  const P = Array.from({length:n}, () => ({x:innerWidth / 2 + (Math.random() - .5) * 80, y:innerHeight * .42, vx:(Math.random() - .5) * 9, vy:-Math.random() * 11 - 4, r:2 + Math.random() * 4, c:cols[Math.random() * cols.length | 0], a:Math.random() * 6, s:Math.random() < .5}));
  const t0 = performance.now();
  const step = now => { const t = now - t0; x.clearRect(0, 0, innerWidth, innerHeight);
    for(const p of P){ p.vy += .28; p.vx *= .99; p.x += p.vx; p.y += p.vy; p.a += .1; x.save(); x.translate(p.x, p.y); x.rotate(p.a); x.globalAlpha = Math.max(0, 1 - t / 2400); x.fillStyle = p.c;
      if(p.s){ x.beginPath(); for(let k = 0; k < 6; k++){ x.rotate(Math.PI / 3); x.fillRect(-.6, 0, 1.2, p.r * 1.6); } } else { x.beginPath(); x.arc(0, 0, p.r, 0, 7); x.fill(); } x.restore(); }
    if(t < 2400) requestAnimationFrame(step); else c.remove(); };
  requestAnimationFrame(step);
}
// aangekomen: kaart "Je bent er!" met confetti en een succestrilling (één keer per route)
function arrived(){
  if(S.arrivedSig === S.sig) return; S.arrivedSig = S.sig;
  const tot = S.steps.reduce((a, x) => ({len:a.len + x.len, min:a.min + x.min}), {len:0, min:0});
  buzz("success"); confetti(80); snowfall(45);
  document.querySelector(".arrive")?.remove();
  const el = document.createElement("div"); el.className = "arrive";
  el.innerHTML = `<div class="arr-card"><span class="arr-ic">${I("flag")}</span><h3>Je bent er!</h3><p>${km(tot.len)} · ${fmt(tot.min)}</p><button type="button" class="btn primary">${I("check")}Mooi</button></div>`;
  document.body.appendChild(el);
  const close = () => { el.classList.add("out"); setTimeout(() => el.remove(), 300); };
  // de navigatie is klaar: scherm en gps niet aan laten staan
  if(S.follow){ const sig = S.sig; setTimeout(() => { if(S.follow && S.sig === sig) toggleFollow("arrived"); }, 1200); }   // koos je intussen een nieuwe route, dan loopt die door
  el.querySelector("button").onclick = () => { close(); askReview(); }; setTimeout(close, 6000);
}
// nieuwe prestatie behaald: munt die binnendraait
function badgeCheck(){
  try{
    const days = allDays(); if(!days.length) return;
    const a = badgeStats(), got = BADGES.filter(b => b.v(a) >= b.goal), seen = JSON.parse(localStorage.getItem("pp-badges-seen") || "null");
    localStorage.setItem("pp-badges-seen", JSON.stringify(got.map(b => b.t)));
    if(!seen) return;   // eerste keer: alleen onthouden
    const fresh = got.filter(b => !seen.includes(b.t)); if(!fresh.length) return;
    const b = fresh[0]; buzz("success"); confetti(70);
    document.querySelector(".coin-pop")?.remove();
    const el = document.createElement("div"); el.className = "coin-pop";
    el.innerHTML = `<span class="coin-emb">${emblem(b, true)}</span><div><small>Nieuwe prestatie</small><b>${b.t}</b><i>${b.d}</i></div>`;
    document.body.appendChild(el); setTimeout(() => { el.classList.add("out"); setTimeout(() => el.remove(), 400); }, 4200);
  }catch(e){}
}
setTimeout(badgeCheck, 4000); setInterval(badgeCheck, 60000);

// ================= groei: beoordelen, deeplinks, uitnodigen, seizoen in beeld, seizoensdoel =================
// Beoordelen in de App Store / Play Store: alleen na een mooi moment, na minstens 3 skidagen, hooguit eens per 120 dagen en nooit tijdens het navigeren.
function askReview(){
  try{
    const cap = window.Capacitor; if(!cap?.isNativePlatform?.() || S.follow) return;
    if(allDays().length < 3) return;
    const last = +(localStorage.getItem("pp-review") || 0); if(Date.now() - last < 120 * 864e5) return;
    localStorage.setItem("pp-review", String(Date.now()));
    setTimeout(() => cap.nativePromise(ANDROID_APP ? "Review" : "Nav", "review", {}).catch(() => {}), 1600);
  }catch(e){}
}
// skipilot://open/<gebied>/g/<CODE> en skipilot://g/<CODE>: in de app dezelfde weg als een #-link op de website
function openDeepLink(url){
  const m = /^skipilot:\/\/(?:open\/?)?(.*)$/i.exec(url || ""); if(!m) return false;
  let rest = decodeURIComponent(m[1] || "").replace(/^[#/]+/, "");
  if(/^g\//i.test(rest)) rest = "/" + rest;
  if(!rest) return false;
  if(location.hash === "#" + rest) window.dispatchEvent(new HashChangeEvent("hashchange")); else location.hash = "#" + rest;
  return true;
}
(() => {
  const cap = window.Capacitor; if(!cap?.isNativePlatform?.() || !cap.registerPlugin) return;
  try{
    const App = cap.registerPlugin("App");
    App.addListener("appUrlOpen", e => openDeepLink(e?.url));
    App.getLaunchUrl?.().then(r => r?.url && setTimeout(() => openDeepLink(r.url), 400)).catch(() => {});
  }catch(e){}
})();
// gedeelde helpers voor afbeeldingen om te delen
const cardFonts = () => { const cs = getComputedStyle(document.documentElement); return {F:cs.getPropertyValue("--f-display").trim() || "sans-serif", UI:cs.getPropertyValue("--f-ui").trim() || "sans-serif"}; };
function rrect(x, X0, Y0, w, h, r){ x.beginPath(); x.moveTo(X0 + r, Y0); x.arcTo(X0 + w, Y0, X0 + w, Y0 + h, r); x.arcTo(X0 + w, Y0 + h, X0, Y0 + h, r); x.arcTo(X0, Y0 + h, X0, Y0, r); x.arcTo(X0, Y0, X0 + w, Y0, r); x.closePath(); }
async function drawLogo(x, X, Y, s){ const logo = new Image(); logo.src = "icons/logo.svg"; try{ await logo.decode(); x.drawImage(logo, X, Y, s, s); }catch(e){} }
async function shareCanvas(c, name, text){
  let blob = null; try{ blob = await new Promise(r => c.toBlob(r, "image/jpeg", .9)); }catch(e){}
  if(!blob) return false;
  const file = new File([blob], name, {type:"image/jpeg"});
  if(navigator.canShare?.({files:[file]})){ try{ await navigator.share({files:[file], text}); return true; }catch(e){ if(e.name === "AbortError") return true; } }
  showCard(URL.createObjectURL(blob), name, text); return true;
}
// uitnodigingskaart voor de groep: logo, gebied, de code in grote letters en een QR-code
async function inviteCard(){
  const W = 1080, H = 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"), {F, UI} = cardFonts();
  const bg = x.createLinearGradient(0, 0, W, H); bg.addColorStop(0, "#EAF3FA"); bg.addColorStop(1, "#BCD5E8"); x.fillStyle = bg; x.fillRect(0, 0, W, H);
  // bergen onderaan
  x.fillStyle = "rgba(255,255,255,.55)"; x.beginPath(); x.moveTo(0, H); [[0,1080],[180,930],[300,1010],[470,840],[640,990],[790,900],[1080,1060],[1080,H]].forEach(([a,b]) => x.lineTo(a, b)); x.fill();
  await document.fonts?.ready;
  await drawLogo(x, 80, 90, 100);
  x.fillStyle = "#0F2233"; x.font = `750 58px ${F}`; x.fillText("Skipilot", 204, 160);
  x.fillStyle = "#1F7FD6"; x.font = `700 34px ${UI}`; x.fillText(tr("Uitnodiging").toUpperCase(), 80, 300);
  x.fillStyle = "#0F2233"; x.font = `800 84px ${F}`; x.fillText(tr("Ski mee met"), 80, 400); x.fillText(tr("mijn groep"), 80, 492);
  if(S.area){ x.fillStyle = "#4E6679"; x.font = `600 38px ${UI}`; x.fillText(S.area.row[1].slice(0, 40), 80, 556); }
  // code in losse vakjes
  const code = (G.code || "").split(""), bw = 104, gap = 14, cx0 = 80;
  code.forEach((ch, i) => { const X = cx0 + i * (bw + gap); rrect(x, X, 620, bw, 132, 26); x.fillStyle = "rgba(255,255,255,.85)"; x.fill();
    x.fillStyle = "#0F2233"; x.font = `800 74px ${F}`; x.textAlign = "center"; x.fillText(ch, X + bw / 2, 712); x.textAlign = "left"; });
  // QR
  try{
    const qr = qrcode(0, "M"); qr.addData(gUrl()); qr.make(); const n = qr.getModuleCount(), size = 330, cell = size / n, QX = W - 80 - size - 30, QY = 830;
    rrect(x, QX - 30, QY - 30, size + 60, size + 60, 40); x.fillStyle = "#fff"; x.fill();
    x.fillStyle = "#0F2233"; for(let r = 0; r < n; r++) for(let k = 0; k < n; k++) if(qr.isDark(r, k)) x.fillRect(QX + k * cell, QY + r * cell, Math.ceil(cell), Math.ceil(cell));
  }catch(e){}
  x.fillStyle = "#0F2233"; x.font = `700 40px ${UI}`; x.fillText(tr("Scan de code"), 80, 900);
  x.fillStyle = "#4E6679"; x.font = `500 32px ${UI}`;
  [tr("of open de link en zie elkaar"), tr("live op de pistekaart.")].forEach((l, i) => x.fillText(l, 80, 952 + i * 44));
  x.fillStyle = "#4E6679"; x.font = `600 28px ${UI}`; x.textAlign = "center"; x.fillText(`Skipilot · ${tr("de skiroute-app")}`, W / 2, H - 50); x.textAlign = "left";
  return c;
}
async function shareInvite(){
  const text = tr(`Doe mee met mijn groep in Skipilot (code ${G.code}):`) + " " + gUrl();
  try{
    const c = await inviteCard(); const blob = await new Promise(r => c.toBlob(r, "image/jpeg", .9));
    const file = blob && new File([blob], `skipilot-groep-${G.code}.jpg`, {type:"image/jpeg"});
    if(file && navigator.canShare?.({files:[file]})){ try{ await navigator.share({files:[file], text}); return; }catch(e){ if(e.name === "AbortError") return; } }
  }catch(e){}
  if(navigator.share){ try{ await navigator.share({title:tr("Skiën in een groep"), text, url:gUrl()}); }catch(e){} }
  else $("gCopy").click();
}

// ---------- seizoen in beeld (zoals een jaaroverzicht): kaarten om doorheen te tikken en te delen ----------
function wrapData(){
  const days = allDays(); if(!days.length) return null;
  const season = seasonOf(days[0].d), sd = days.filter(x => seasonOf(x.d) === season);
  const tot = sd.reduce((a, x) => ({km:a.km + x.s.km, hm:a.hm + x.s.hm, runs:a.runs + x.s.runs, secs:a.secs + (x.s.secs || 0)}), {km:0, hm:0, runs:0, secs:0});
  const top = sd.reduce((m, x) => !m || x.s.vmax > m.s.vmax ? x : m, null), best = sd.reduce((m, x) => !m || x.s.km > m.s.km ? x : m, null);
  const pc = new Map(), ac = new Map();
  for(const x of sd){ x.area && ac.set(x.area, (ac.get(x.area) || 0) + 1);
    for(const p of x.s.pisteList || []){ const k = p.name || p.ref || ""; if(k.trim()) pc.set(k.trim(), (pc.get(k.trim()) || 0) + (p.n || 1)); } }
  const favP = [...pc].sort((a, b) => b[1] - a[1])[0], favA = [...ac].sort((a, b) => b[1] - a[1])[0];
  return {season, days:sd.length, tot, top, best, favP, favA, areas:ac.size};
}
function wrapCards(w){
  const ev = w.tot.hm / 8849, mar = w.tot.km / 42.195;
  const L = [
    {k:tr("Jouw seizoen"), big:w.season, sub:tr("Tik om je seizoen te zien"), g:["#1F7FD6", "#0F2A47"]},
    {k:tr("Je skiede in totaal"), big:kmTxt(w.tot.km), unit:"km", sub:mar >= 1 ? `${tr("Dat zijn")} ${num1(mar)} ${tr("marathons")}` : tr("Elke meter telt"), g:["#2B7FC4", "#163B63"]},
    {k:tr("Je ging omlaag"), big:hmTxt(w.tot.hm), unit:"hm", sub:ev >= .1 ? `${num1(ev)}× ${tr("de Mount Everest")}` : `${w.tot.runs} ${tr("afdalingen")}`, g:["#7C3AED", "#2B1659"]},
    w.top && w.top.s.vmax > 5 ? {k:tr("Je topsnelheid"), big:String(Math.round(w.top.s.vmax)), unit:"km/u", sub:`${niceDate(w.top.d)}${w.top.area ? " · " + w.top.area : ""}`, g:["#E5484D", "#5A1218"]} : null,
    w.favP ? {k:tr("Je favoriete piste"), big:w.favP[0], small:true, sub:`${w.favP[1]}× ${tr("gereden")}`, g:["#1F9D57", "#0D3B22"]} : null,
    {k:tr("Op de berg"), big:String(w.days), unit:w.days === 1 ? tr("dag") : tr("dagen"), sub:w.favA ? `${tr("Favoriet gebied")}: ${w.favA[0]}${w.areas > 1 ? ` · ${w.areas} ${tr("skigebieden")}` : ""}` : "", g:["#E0A100", "#5C3B00"]},
    w.best ? {k:tr("Je beste dag"), big:kmTxt(w.best.s.km), unit:"km", sub:`${niceDate(w.best.d)}${w.best.area ? " · " + w.best.area : ""}`, g:["#0F8B8D", "#08333A"], end:true} : null,
  ];
  return L.filter(Boolean);
}
const num1 = v => v.toLocaleString(LOCALE, {maximumFractionDigits:v >= 10 ? 0 : 1});
async function wrapCanvas(card, w){
  const W = 1080, H = 1920, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"), {F, UI} = cardFonts();
  const bg = x.createLinearGradient(0, 0, W * .4, H); bg.addColorStop(0, card.g[0]); bg.addColorStop(1, card.g[1]); x.fillStyle = bg; x.fillRect(0, 0, W, H);
  // zachte bergen en sneeuwvlokjes
  x.fillStyle = "rgba(255,255,255,.08)"; x.beginPath(); x.moveTo(0, H); [[0,1500],[220,1290],[400,1420],[620,1180],[820,1380],[1080,1250],[1080,H]].forEach(([a,b]) => x.lineTo(a, b)); x.fill();
  x.fillStyle = "rgba(255,255,255,.12)"; x.beginPath(); x.moveTo(0, H); [[0,1660],[300,1500],[540,1640],[760,1480],[1080,1620],[1080,H]].forEach(([a,b]) => x.lineTo(a, b)); x.fill();
  let seed = 7; const rnd = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
  for(let i = 0; i < 70; i++){ x.globalAlpha = .15 + rnd() * .35; x.fillStyle = "#fff"; x.beginPath(); x.arc(rnd() * W, rnd() * H * .75, 2 + rnd() * 5, 0, 7); x.fill(); } x.globalAlpha = 1;
  await document.fonts?.ready; await drawLogo(x, 80, 100, 92);
  x.fillStyle = "#fff"; x.font = `750 54px ${F}`; x.fillText("Skipilot", 196, 164);
  x.globalAlpha = .75; x.font = `600 32px ${UI}`; x.fillText(`${tr("Seizoen")} ${w.season}`, 196, 208); x.globalAlpha = 1;
  x.font = `700 46px ${UI}`; x.globalAlpha = .85; x.fillText(card.k.toUpperCase(), 80, 760); x.globalAlpha = 1;
  let size = card.small ? 120 : 300; x.font = `800 ${size}px ${F}`;
  while(x.measureText(card.big).width > W - 160 - (card.unit ? 200 : 0) && size > 70){ size -= 10; x.font = `800 ${size}px ${F}`; }
  x.fillText(card.big, 72, 760 + size + 20);
  if(card.unit){ const bw = x.measureText(card.big).width; x.font = `750 90px ${F}`; x.globalAlpha = .8; x.fillText(card.unit, 100 + bw, 760 + size + 20); x.globalAlpha = 1; }
  if(card.sub){ x.font = `600 44px ${UI}`; x.globalAlpha = .9; x.fillText(card.sub.slice(0, 44), 80, 760 + size + 120); x.globalAlpha = 1; }
  x.font = `600 30px ${UI}`; x.globalAlpha = .75; x.textAlign = "center"; x.fillText(`Skipilot · ${tr("de skiroute-app")}`, W / 2, H - 70); x.textAlign = "left"; x.globalAlpha = 1;
  return c;
}
function openWrapped(){
  const w = wrapData(); if(!w){ toast("Neem eerst een skidag op."); return; }
  const cards = wrapCards(w); let i = 0, tm = 0, paused = false;
  document.querySelector(".wrapped")?.remove();
  const el = document.createElement("div"); el.className = "wrapped"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", tr("Jouw seizoen"));
  el.innerHTML = `<div class="wr-bars">${cards.map(() => `<i><b></b></i>`).join("")}</div>
    <button type="button" class="wr-x" aria-label="${tr("Sluiten")}">${I("close")}</button>
    <div class="wr-stage"></div>
    <div class="wr-foot"><button type="button" class="btn wr-share">${I("share")}${tr("Delen")}</button></div>`;
  document.body.appendChild(el); buzz("medium");
  const stage = el.querySelector(".wr-stage"), bars = [...el.querySelectorAll(".wr-bars b")];
  const show = n => {
    i = Math.max(0, Math.min(cards.length - 1, n)); const c = cards[i];
    el.style.setProperty("--g1", c.g[0]); el.style.setProperty("--g2", c.g[1]);
    stage.innerHTML = `<div class="wr-card"><p class="wr-k">${esc(c.k)}</p><p class="wr-big${c.small ? " sm" : (c.big.length + (c.unit ? c.unit.length : 0)) > 6 ? " md" : ""}">${esc(c.big)}${c.unit ? `<small>${esc(c.unit)}</small>` : ""}</p>${c.sub ? `<p class="wr-sub">${esc(c.sub)}</p>` : ""}${c.end ? `<p class="wr-end">${tr("Tot op de piste!")}</p>` : ""}</div>`;
    bars.forEach((b, k) => { b.style.animation = "none"; b.style.width = k < i ? "100%" : "0"; });
    void bars[i].offsetWidth; bars[i].style.animation = calm() ? "none" : ""; if(calm()) bars[i].style.width = "100%";
    clearTimeout(tm); if(!paused && !calm()) tm = setTimeout(() => i < cards.length - 1 ? show(i + 1) : 0, 5200);
    buzz("select"); if(c.end) confetti(70);
  };
  const close = () => { clearTimeout(tm); el.classList.add("out"); setTimeout(() => el.remove(), 300); };
  el.querySelector(".wr-x").onclick = close;
  stage.onclick = e => { const r = el.getBoundingClientRect(); show(e.clientX - r.left < r.width * .3 ? i - 1 : i + 1); };
  el.addEventListener("pointerdown", e => { if(e.target.closest("button")) return; paused = true; clearTimeout(tm); el.classList.add("paused"); });
  el.addEventListener("pointerup", () => { if(paused){ paused = false; el.classList.remove("paused"); } });
  el.querySelector(".wr-share").onclick = async () => { const c = await wrapCanvas(cards[i], w);
    await shareCanvas(c, `skipilot-seizoen-${i + 1}.jpg`, `${tr("Mijn skiseizoen")} ${w.season} · Skipilot`); };
  document.addEventListener("keydown", function k(e){ if(!document.body.contains(el)){ document.removeEventListener("keydown", k); return; }
    if(e.key === "Escape") close(); if(e.key === "ArrowRight") show(i + 1); if(e.key === "ArrowLeft") show(i - 1); });
  localStorage.setItem("pp-wrapped", String(Date.now()));
  show(0);
}
// na een skivakantie (3 dagen in een week) een uitnodiging om je seizoen te bekijken
function offerWrapped(){
  try{
    const days = allDays(), wk = days.filter(x => Date.now() - new Date(+x.d.slice(0,4), +x.d.slice(4,6) - 1, +x.d.slice(6,8)).getTime() < 7 * 864e5);
    if(wk.length < 3 || Date.now() - +(localStorage.getItem("pp-wrapped") || 0) < 5 * 864e5) return;
    document.querySelector(".wr-offer")?.remove();
    const el = document.createElement("div"); el.className = "coin-pop wr-offer";
    el.innerHTML = `<span class="coin">${I("star")}</span><div><small>${tr("Nieuw")}</small><b>${tr("Jouw seizoen in beeld")}</b><i>${tr("Tik om te bekijken en te delen")}</i></div>`;
    el.onclick = () => { el.remove(); openWrapped(); };
    document.body.appendChild(el); setTimeout(() => { el.classList.add("out"); setTimeout(() => el.remove(), 400); }, 7000);
  }catch(e){}
}

// ================= op de piste: sprongen, ranglijst, webcams =================
// Sprongen: tijdens het opnemen kijkt de bewegingssensor naar vrije val (bijna geen versnelling) terwijl je met minstens 15 km/u skiet.
const JMP = {low:0, last:0};
function gpsKmh(){
  const s = POV.gps?.speed; if(s != null && s >= 0) return s * 3.6;
  const P = D.day?.pts; if(P?.length > 1){ const a = P[P.length - 2], b = P[P.length - 1], dt = b[0] - a[0]; if(dt > 0 && dt < 30) return meters(a[1]/1e5, a[2]/1e5, b[1]/1e5, b[2]/1e5) / dt * 3.6; }
  return 0;
}
function onMotion(e){
  if(!D.rec) return; const a = e.accelerationIncludingGravity; if(!a || a.x == null) return;
  const g = Math.hypot(a.x, a.y, a.z), now = e.timeStamp || performance.now();
  if(g < 2.5){ if(!JMP.low) JMP.low = now; return; }
  if(JMP.low){ const ms = now - JMP.low; JMP.low = 0;
    if(ms >= 250 && ms <= 3000 && now - JMP.last > 1500 && gpsKmh() >= 15){ JMP.last = now; addJump(Math.round(ms)); } }
}
const airTxt = ms => (ms / 1000).toLocaleString(LOCALE, {minimumFractionDigits:1, maximumFractionDigits:2});
function addJump(ms){
  const day = today(); (day.jumps ||= []).push([Math.round((Date.now() - day.start) / 1000), ms, S.pos ? +S.pos.lat.toFixed(5) : null, S.pos ? +S.pos.lon.toFixed(5) : null]);
  saveDay(day); buzz("success"); toast(`${tr("Sprong")}: ${airTxt(ms)} s ${tr("in de lucht")}`, 2600); drawTrack();
}
async function motionOn(){
  try{ if(typeof DeviceMotionEvent !== "undefined" && typeof DeviceMotionEvent.requestPermission === "function"){ if(await DeviceMotionEvent.requestPermission() !== "granted") return; } }catch(e){ return; }
  if(!motionOn.on){ motionOn.on = 1; addEventListener("devicemotion", onMotion, {passive:true}); }
}
// na een herstart met een lopende opname: op iOS mag de vraag pas na een tik
if(D.rec){ if(typeof DeviceMotionEvent !== "undefined" && typeof DeviceMotionEvent.requestPermission === "function") addEventListener("pointerdown", function once(){ removeEventListener("pointerdown", once); if(D.rec) motionOn(); }); else motionOn(); }

// Ranglijst van vandaag in de groep: km, hoogtemeters en topsnelheid
G.rankBy = "dk"; G.rankPrev = [];
function renderRank(){
  const box = $("gRank"); if(!box) return;
  const sm = D.day?.date === todayKey() && D.day.pts.length > 1 ? (D.day.sum || daySummary(D.day)) : null;
  const list = [...G.members.values()].filter(m => m.dk != null).map(m => ({id:m.id, name:m.name, dk:m.dk, dh:m.dh || 0, dv:m.dv || 0}));
  if(sm && sm.n > 1) list.push({id:G.id, name:G.name || tr("Jij"), me:true, dk:+sm.km.toFixed(1), dh:Math.round(sm.hm), dv:Math.round(sm.vmax)});
  if(!list.length){ box.innerHTML = ""; return; }
  const by = G.rankBy; list.sort((a, b) => b[by] - a[by]);
  const unit = by === "dk" ? "km" : by === "dh" ? "hm" : "km/u", fmtV = v => by === "dk" ? kmTxt(v) : hmTxt(v);
  const prev = G.rankPrev; G.rankPrev = list.map(x => x.id);
  box.innerHTML = `<div class="rank-head"><p class="label">${I("star")}${tr("Ranglijst van vandaag")}</p>
    <div class="seg rank-seg">${[["dk", "Km"], ["dh", "Hoogte"], ["dv", "Snelst"]].map(([k, t]) => `<button type="button" data-rk="${k}" aria-pressed="${by === k}">${tr(t)}</button>`).join("")}</div></div>
    <ol class="rank">${list.map((x, i) => { const was = prev.indexOf(x.id), up = was > i && was >= 0;
      return `<li class="${x.me ? "me" : ""}${up ? " up" : ""}${i === 0 ? " first" : ""}"><span class="rk-pos">${i === 0 ? `<svg class="crown" viewBox="0 0 24 24"><path d="M3 18h18l-1.6-9.5-4.9 4L12 5l-2.5 7.5-4.9-4z"/></svg>` : i + 1}</span>
        <span class="mem" style="--c:${gColor(x.id)}">${esc(x.name.charAt(0).toUpperCase())}</span><b class="rk-nm">${esc(x.name)}${x.me ? ` <small>(${tr("jij")})</small>` : ""}</b>
        <span class="rk-v">${fmtV(x[by])}<small>${unit}</small></span><i class="rk-bar" style="--k:${Math.max(4, Math.round(100 * x[by] / (list[0][by] || 1)))}%"></i></li>`; }).join("")}</ol>
    ${list.length < 2 ? `<p class="muted rank-tip">${tr("Zodra je groep opneemt, zie je hier wie de meeste kilometers maakt.")}</p>` : ""}`;
  box.querySelectorAll("[data-rk]").forEach(b => b.onclick = () => { G.rankBy = b.dataset.rk; G.rankPrev = []; buzz("select"); renderRank(); });
}

// Webcams per gebied uit OpenStreetMap (contact:webcam / webcam), lang bewaard
async function loadCams(A){
  const key = `pp-cams:${A.id}`;
  let c = null; try{ c = JSON.parse(localStorage.getItem(key) || "null"); }catch(e){}
  if(c && Date.now() - c.t < 14 * 864e5){ A.cams = c.c; return c.c; }
  if(!navigator.onLine){ A.cams = c?.c || []; return A.cams; }
  const lats = A.nodes.map(n => n.lat), lons = A.nodes.map(n => n.lon);
  const bb = `${(Math.min(...lats) - .02).toFixed(4)},${(Math.min(...lons) - .03).toFixed(4)},${(Math.max(...lats) + .02).toFixed(4)},${(Math.max(...lons) + .03).toFixed(4)}`;
  const q = `[out:json][timeout:30];(nwr["contact:webcam"](${bb});nwr["webcam"](${bb});nwr["surveillance:type"="webcam"](${bb}););out center tags 40;`;
  for(const url of OVERPASS){
    try{
      const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 35000);
      const r = await fetch(url, {method:"POST", body:"data=" + encodeURIComponent(q), headers:{"Content-Type":"application/x-www-form-urlencoded"}, signal:ctl.signal});
      clearTimeout(timer); if(!r.ok) continue;
      const j = await r.json(); if(/error|timed out/i.test(j.remark || "")) continue;
      const seen = new Set(), cams = [];
      for(const el of j.elements || []){
        const t = el.tags || {}, u = [t["contact:webcam"], t.webcam, t.image, t.url, t.website].map(v => (v || "").split(";")[0].trim()).find(v => /^https?:\/\//.test(v));
        if(!u || seen.has(u)) continue; seen.add(u);
        const p = el.center || el;
        cams.push({u:u.slice(0, 300), n:(t.name || t.description || "").slice(0, 50), e:+t.ele || null, img:/\.(jpe?g|png|webp)(\?|$)/i.test(u), lat:p.lat, lon:p.lon});
      }
      cams.sort((a, b) => (b.img - a.img) || ((b.e || 0) - (a.e || 0)));
      try{ localStorage.setItem(key, JSON.stringify({t:Date.now(), c:cams.slice(0, 12)})); }catch(e){}
      A.cams = cams.slice(0, 12); return A.cams;
    }catch(e){}
  }
  A.cams = c?.c || []; return A.cams;
}
function camsSection(A){
  const cams = A.cams, site = A.row[11], more = site || `https://www.google.com/search?q=${encodeURIComponent(A.row[1] + " webcam")}`;
  const cards = (cams || []).map((c, i) => c.img
    ? `<button type="button" class="cam" data-cam="${i}"><img src="${esc(c.u)}${c.u.includes("?") ? "&" : "?"}t=${Math.floor(Date.now() / 6e5)}" alt="" loading="lazy" onerror="this.closest('.cam').remove()"><span>${esc(c.n || tr("Webcam"))}${c.e ? ` · ${hmTxt(c.e)} m` : ""}</span></button>`
    : `<a class="cam cam-link" href="${esc(c.u)}" target="_blank" rel="noopener"><span class="cam-ic">${I("eye")}</span><span>${esc(c.n || tr("Webcam"))}${c.e ? ` · ${hmTxt(c.e)} m` : ""}</span></a>`).join("");
  if(cams != null && !cards && !site) return "";   // geen webcams bekend: geen lege sectie met alleen een zoeklink
  return `<section class="dc cams-sec"><p class="label">${I("eye")}${tr("Webcams")}</p>${cams == null ? `<div class="cams"><i class="skel cam-skel"></i><i class="skel cam-skel"></i></div>` : cards ? `<div class="cams">${cards}</div>` : ""}
    <a class="btn ghost cam-more" href="${esc(more)}" target="_blank" rel="noopener">${I("eye")}${tr(cards ? "Meer webcams" : "Webcams bekijken")}</a></section>`;
}
function camView(c){
  const el = document.createElement("div"); el.className = "cam-full";
  el.innerHTML = `<img src="${esc(c.u)}${c.u.includes("?") ? "&" : "?"}t=${Date.now()}" alt=""><p>${esc(c.n || tr("Webcam"))}</p><button type="button" class="wr-x" aria-label="${tr("Sluiten")}">${I("close")}</button>`;
  el.onclick = () => { el.classList.add("out"); setTimeout(() => el.remove(), 250); };
  document.body.appendChild(el);
}

// ================= meldingen: poederalarm en laatste lift (alleen in de apps) =================
const NOTIF_APP = !!window.Capacitor?.isNativePlatform?.();
const notifCfg = () => { try{ return {snow:false, lift:true, ...JSON.parse(localStorage.getItem("pp-notif") || "{}")}; }catch(e){ return {snow:false, lift:true}; } };
const LN = () => window.Capacitor?.nativePromise ? (m, o = {}) => window.Capacitor.nativePromise("LocalNotifications", m, o) : null;
async function notifAllowed(ask){
  const ln = LN(); if(!ln) return false;
  try{ let r = await ln("checkPermissions"); if(r?.display !== "granted" && ask) r = await ln("requestPermissions"); return r?.display === "granted"; }catch(e){ return false; }
}
// de favorieten en de taal doorgeven aan de achtergrondcontrole (iOS: App Group, Android: SnowPlugin)
function snowSync(){
  if(!NOTIF_APP) return;
  const areas = FAVS.map(id => S.index.find(r => r[0] === id)).filter(Boolean).slice(0, 8).map(r => [r[1], r[5], r[4], r[10] || 2400]);
  const value = JSON.stringify({on:notifCfg().snow && areas.length > 0, lang:LANG, areas});
  if(ANDROID_APP) window.Capacitor.nativePromise("Snow", "set", {value}).catch(() => {});
  else widgetSet("snow", JSON.parse(value));
}
// ook in de app zelf kijken (bij openen), hooguit elke 3 uur
async function snowCheckNow(){
  const cfg = notifCfg(); if(!NOTIF_APP || !cfg.snow || !FAVS.length) return;
  if(Date.now() - +(localStorage.getItem("pp-snowchk") || 0) < 3 * 3600e3) return;
  localStorage.setItem("pp-snowchk", String(Date.now()));
  if(!await notifAllowed(false)) return;
  for(const id of FAVS.slice(0, 8)){
    const r = S.index.find(x => x[0] === id); if(!r) continue;
    const key = "pp-snowtold:" + id; if(Date.now() - +(localStorage.getItem(key) || 0) < 48 * 3600e3) continue;
    try{
      const j = await metGet(r[5], r[4], r[10] || 2400);
      const cm = j.hourly.snowfall.slice(0, 48).reduce((a, v) => a + (v || 0), 0); if(cm < 20) continue;
      localStorage.setItem(key, String(Date.now()));
      LN()("schedule", {notifications:[{id:7000 + (FAVS.indexOf(id) % 900), title:`${tr("Poederalarm in")} ${r[1]}`, body:`${Math.round(cm)} ${tr("cm verse sneeuw verwacht in de komende 48 uur.")}`, extra:{url:"gebied/" + r[0]}, schedule:{at:new Date(Date.now() + 1500).toISOString()}}]}).catch(() => {});
    }catch(e){}
  }
}
// laatste lift: een melding 30 minuten voor sluitingstijd, alleen als het dagboek opneemt
async function liftAlertPlan(){
  const ln = LN(); if(!NOTIF_APP || !ln) return;
  try{ await ln("cancel", {notifications:[{id:7777}]}); }catch(e){}
  if(!D.rec || !notifCfg().lift) return;
  const [h, m] = (S.liftClose || "16:30").split(":").map(Number), at = new Date(); at.setHours(h, m - 30, 0, 0);
  if(at.getTime() < Date.now() + 60000 || !await notifAllowed(true)) return;
  ln("schedule", {notifications:[{id:7777, title:tr("Laatste lift over 30 minuten"), body:tr("Tik om de route naar je auto of hotel te zien."), extra:{url:"kaart"}, schedule:{at:at.toISOString()}}]}).catch(() => {});
}
if(NOTIF_APP){
  $("notifSec").hidden = false;
  if(window.PP_STORE === "ios"){ $("healthRow").hidden = false; $("healthToggle").checked = localStorage.getItem("pp-health") === "1"; $("weightRow").hidden = false; $("weightIn").value = localStorage.getItem("pp-kg") || ""; $("weightIn").placeholder = "75";
    $("weightIn").onchange = e => { const v = Math.round(+e.target.value); if(v >= 20 && v <= 200) localStorage.setItem("pp-kg", v); else { localStorage.removeItem("pp-kg"); e.target.value = ""; } };
    $("healthToggle").onchange = async e => { localStorage.setItem("pp-health", e.target.checked ? "1" : "0");
      if(e.target.checked) toast(tr("Na elke skidag vraagt Apple de eerste keer om toestemming."), 3500); }; }
  const c0 = notifCfg(); $("snowAlert").checked = c0.snow; $("liftAlert").checked = c0.lift;
  const save = c => localStorage.setItem("pp-notif", JSON.stringify(c));
  $("snowAlert").onchange = async e => { const c = notifCfg(); c.snow = e.target.checked;
    if(c.snow && !await notifAllowed(true)){ c.snow = false; e.target.checked = false; toast("Sta meldingen toe in de instellingen van je telefoon."); }
    if(c.snow && !FAVS.length) toast("Zet een skigebied bij je favorieten (ster) voor het poederalarm.", 3500);
    save(c); snowSync(); if(c.snow){ localStorage.removeItem("pp-snowchk"); snowCheckNow(); } };
  $("liftAlert").onchange = e => { const c = notifCfg(); c.lift = e.target.checked; save(c); liftAlertPlan(); };
  setTimeout(() => { snowSync(); snowCheckNow(); }, 8000);
  document.addEventListener("visibilitychange", () => { if(document.visibilityState === "visible") snowCheckNow(); });
}

// ================= fase 2: details, grafieken, infographic, vergelijken, seizoenskalender =================
// hoogte op willekeurige punten uit de hoogtetegels (zoom 14, ±10 m nauwkeurig), zelfde bron als de 3D-kaart
const demPix = new Map();
function demTile(z, x, y){
  const k = `${z}/${x}/${y}`;
  if(!demPix.has(k)){ demPix.set(k, PPterrain.get("dem", z, x, y, 1).then(b => { const c = document.createElement("canvas"); c.width = b.width; c.height = b.height;
    const cx = c.getContext("2d", {willReadFrequently:true}); cx.drawImage(b, 0, 0); b.close?.(); return cx.getImageData(0, 0, c.width, c.height); }).catch(() => null));
    if(demPix.size > 40) demPix.delete(demPix.keys().next().value); }
  return demPix.get(k);
}
async function elevAt(list){
  const z = 14, n = 2 ** z;
  return Promise.all(list.map(async ([la, lo]) => {
    const fx = (lo + 180) / 360 * n, s = Math.sin(la * Math.PI / 180), fy = (.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * n;
    const tx = Math.floor(fx), ty = Math.floor(fy), img = await demTile(z, tx, ty); if(!img) return null;
    const px = Math.min(img.width - 1, Math.floor((fx - tx) * img.width)), py = Math.min(img.height - 1, Math.floor((fy - ty) * img.height)), i = (py * img.width + px) * 4, d = img.data;
    return d[i] * 256 + d[i + 1] + d[i + 2] / 256 - 32768;
  }));
}
// punten van een piste op volgorde (van boven naar beneden), om de ±20 m
function chainPts(ch){
  const A = S.area, set = new Set(ch.edges), out = []; let cur = ch.start, guard = 0;
  while(set.size && guard++ < 500){ const i = [...set].find(j => A.edges[j].a === cur); if(i == null) break; set.delete(i); const e = A.edges[i];
    for(const p of e.pts){ const l = out[out.length - 1]; if(!l || l[0] !== p[0] || l[1] !== p[1]) out.push(p); } cur = e.b; }
  if(out.length < 2) for(const i of ch.edges) out.push(...A.edges[i].pts);
  const res = [out[0]]; let acc = 0;
  for(let k = 1; k < out.length; k++){ const d = meters(...out[k-1], ...out[k]); acc += d; if(acc >= 20 || k === out.length - 1){ res.push(out[k]); acc = 0; } }
  return res;
}
const SLOPE_CLS = [[0, "#22984A"], [15, "#1E66CC"], [25, "#D22E2E"], [35, "#121417"]];
const slopeCol = deg => { let c = SLOPE_CLS[0][1]; for(const [v, col] of SLOPE_CLS) if(deg >= v) c = col; return c; };
// hoogteprofiel met de helling als gekleurde band eronder
function profileSvg(dist, ele){
  const W = 340, H = 150, PB = 22, lo = Math.min(...ele), hi = Math.max(...ele), tot = dist[dist.length - 1] || 1;
  const X = d => 8 + d / tot * (W - 16), Y = v => 10 + (hi - v) / ((hi - lo) || 1) * (H - PB - 22);
  const line = ele.map((v, i) => `${i ? "L" : "M"}${X(dist[i]).toFixed(1)},${Y(v).toFixed(1)}`).join("");
  let band = "";
  for(let i = 1; i < ele.length; i++){ const dd = dist[i] - dist[i-1]; if(dd <= 0) continue; const deg = Math.atan(Math.abs(ele[i-1] - ele[i]) / dd) * 57.3;
    band += `<rect x="${X(dist[i-1]).toFixed(1)}" y="${H - PB + 6}" width="${(X(dist[i]) - X(dist[i-1]) + .6).toFixed(1)}" height="9" fill="${slopeCol(deg)}"/>`; }
  return `<svg class="det-prof" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${tr("Hoogteprofiel")}">
    <defs><linearGradient id="dpG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2B7FC4" stop-opacity=".45"/><stop offset="1" stop-color="#2B7FC4" stop-opacity="0"/></linearGradient></defs>
    <path d="${line}L${X(tot)},${H - PB}L${X(0)},${H - PB}Z" fill="url(#dpG)"/><path d="${line}" fill="none" stroke="#1F7FD6" stroke-width="2.6" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>
    <text x="8" y="${Y(hi) - 2}" class="dp-t">${Math.round(hi)} m</text><text x="${W - 8}" y="${H - PB - 4}" text-anchor="end" class="dp-t">${Math.round(lo)} m</text>${band}</svg>`;
}
// zon of schaduw per uur (8-17) voor een piste
function sunTimeline(edges){
  const keep = S.sunAt, cells = [];
  for(let h = 8; h <= 16; h++){
    S.sunAt = h * 60 + 30;
    const sun = sunShade(edges); let acc = 0, len = 0;
    for(const i of edges){ if(sun.v[i] === -1) continue; acc += sun.v[i] * S.area.edges[i].len; len += S.area.edges[i].len; }
    cells.push({h, lit:sun.alt > 2 && len && acc / len >= SUN_MIN});
  }
  S.sunAt = keep;
  const lit = cells.filter(c => c.lit), first = lit[0]?.h, last = lit[lit.length - 1]?.h;
  const cap = !lit.length ? tr("Hele dag schaduw") : lit.length === cells.length ? tr("Hele dag zon") : `${tr("Zon van")} ${first} ${tr("tot")} ${last + 1} ${tr("uur")}`;
  return `<div class="sun-tl">${cells.map(c => `<span class="${c.lit ? "lit" : "sh"}" title="${c.h}:30"><i></i><small>${c.h}</small></span>`).join("")}</div>
    <p class="sun-cap"><i class="k lit"></i>${tr("zon")}<i class="k sh"></i>${tr("schaduw")}<b>${cap}</b></p>`;
}
// temperatuur op een hoogte: tussen dal en top in (uit het weer van het gebied)
function tempAt(ele){
  const w = S.wx; if(!w || w.area !== S.area?.id) return null;
  const hi = S.area.row[10] ?? 2400, lo = S.area.row[9] ?? 1200, tTop = w.c.temperature_2m, tLow = w.cd.temperature_2m;
  return tLow + (tTop - tLow) * Math.max(0, Math.min(1, (ele - lo) / ((hi - lo) || 1)));
}
function detailPanel(){
  let el = $("detail");
  if(!el){ el = document.createElement("div"); el.id = "detail"; el.className = "picker dash detail"; el.setAttribute("role", "dialog"); el.hidden = true; document.body.appendChild(el);
    if(typeof swipeDismiss === "function") swipeDismiss(el); }
  return el;
}
async function _openDetail(ei){
  const ch = chainFrom(ei), e = ch.e, A = S.area, el = detailPanel(), lift = ch.kind === "l";
  const eS = A.nodes[ch.start].ele, eE = A.nodes[ch.end].ele, drop = Math.abs((eS ?? 0) - (eE ?? 0));
  const node = lift ? `<span class="node" style="background:var(--surface);color:var(--p-lift);border:2px solid var(--p-lift)">${liftIc(e.kind)}</span>`
                    : `<span class="node${isDark(e.diff) ? " dark" : ""}" style="--c:${DIFF[e.diff].col}">${esc(e.ref) || I("ski")}</span>`;
  const kind = lift ? uc(LIFT[e.kind] || "lift") : e.diff === "f" ? "Skiroute" : `${uc(DIFF[e.diff].adj)} piste`;
  const mins = lift ? e.dur / 60 : ch.len / DIFF[e.diff].spd;
  const tile = (ic, label, val, unit) => `<div class="det-tile">${I(ic)}<small>${tr(label)}</small><b>${val}<i>${unit || ""}</i></b></div>`;
  const risky = lift && S.risk?.lifts?.has?.(ei);
  el.innerHTML = `<div class="picker-head"><div class="det-head">${node}<div><p class="label">${esc(kind)}</p><h2>${esc(uc(ch.label.replace(/^(de|het) /, "")))}</h2></div></div>
      <button type="button" class="icon-btn" id="detClose" aria-label="${tr("Sluiten")}">${I("close")}</button></div>
    <div class="det-tiles">${tile("route", "Lengte", nb(km(ch.len)))}${tile(lift ? "lift" : "down", lift ? "Omhoog" : "Hoogteverschil", Math.round(drop), " m")}
      ${lift ? tile("clock", "Ritduur", Math.max(1, Math.round(mins)), " min") + tile("speed", "Snelheid", ((ch.len / Math.max(1, e.dur)) * 3.6).toFixed(1).replace(".", DEC), " km/u")
             : `<div class="det-tile" id="detAvg">${I("ski")}<small>${tr("Gem. helling")}</small><b>…</b></div><div class="det-tile" id="detMax">${I("warn")}<small>${tr("Steilste stuk")}</small><b>…</b></div>`}
      ${tile("flag", lift ? "Bovenstation" : "Start", Math.round((lift ? eE : eS) ?? 0), " m")}${!lift ? tile("clock", "Tijd", nb(fmt(mins))) : tile("clock", "Open", `${S.liftOpen}–${S.liftClose}`)}</div>
    ${risky ? `<p class="notice bad">${I("wind")}<span>${tr("Kans op sluiting door harde wind.")}</span></p>` : ""}
    ${!lift ? `<section class="dc"><p class="label">${I("down")}${tr("Hoogteprofiel en steilheid")}</p><div id="detProf" class="det-prof-box"><i class="skel" style="height:150px;display:block;border-radius:14px"></i></div>
      <div class="slope-key"><span><i style="background:#22984A"></i>&lt;15°</span><span><i style="background:#1E66CC"></i>15–25°</span><span><i style="background:#D22E2E"></i>25–35°</span><span><i style="background:#121417"></i>35°+</span></div></section>
      <section class="dc"><p class="label">${I("sun")}${tr("Zon en schaduw vandaag")} <span class="est">≈</span></p>${sunTimeline(ch.edges)}</section>
      <section class="dc"><p class="label">${I("snow")}${tr("Hoe is de sneeuw?")}</p><div id="detSnow"></div></section>` : ""}
    ${(() => { const t = tempAt(((eS ?? 0) + (eE ?? 0)) / 2); return t == null ? "" : `<section class="dc det-now"><p class="label">${I("thermo")}${tr("Nu op deze hoogte")} <span class="est">≈</span></p><div class="det-tiles">${tile("thermo", "Temperatuur", Math.round(t), "°")}${S.wx.fresh != null ? tile("snow", "Vers", Math.round(S.wx.fresh), " cm") : tile("snow", "Verwacht", Math.round(S.wx.next24 || 0), " cm")}${tile("wind", "Wind top", Math.round(S.wx.c.wind_speed_10m), " km/u")}</div></section>`; })()}
    <div class="det-btns"><button type="button" class="btn primary" id="detGo">${lift ? liftIc(e.kind) : I("ski")}${lift ? tr("Neem deze lift") : tr("Ski deze piste")}</button>
      ${!lift && M3.supported && !M3.failed ? `<button type="button" class="btn ghost" id="detFly">${I("layers")}${tr("Vlieg erlangs in 3D")}</button>` : ""}</div>`;
  el.hidden = false; buzz("light");
  if(!lift && isDark(e.diff) && !S.slopeOn) tipOnce("slope", "Zet de steilheidskaart aan (chip Steilheid) om de steilste stukken te zien.");
  $("detClose").onclick = () => el.hidden = true;
  $("detGo").onclick = () => { el.hidden = true; S.target = ch; S.via = null; S.pick = "from"; S.planBy = null; S.wps = []; if(S.from == null) S.from = ch.start; update(); fitRoute(); };
  $("detFly")?.addEventListener("click", async () => { el.hidden = true; const pts = chainPts(ch).map(p => [p[1], p[0]]); if(await open3dForReplay()) M3.replay(pts, null, {color:DIFF[e.diff].col, speed:1.6}); });
  if(!lift){
    snowReportBox(ch);
    const pts = chainPts(ch), ele = await elevAt(pts);
    if(el.hidden || !$("detProf")) return;
    const ok = ele.every(v => v != null);
    const E = ok ? ele.map((v, i, a) => (a[Math.max(0, i - 1)] + v + a[Math.min(a.length - 1, i + 1)]) / 3) : pts.map((_, i) => (eS ?? 0) - drop * i / (pts.length - 1));
    const dist = [0]; for(let i = 1; i < pts.length; i++) dist.push(dist[i-1] + meters(...pts[i-1], ...pts[i]));
    let mx = 0; for(let i = 2; i < E.length; i++){ const dd = dist[i] - dist[i-2]; if(dd > 25) mx = Math.max(mx, Math.atan(Math.abs(E[i-2] - E[i]) / dd) * 57.3); }
    const avg = Math.atan(Math.abs(E[0] - E[E.length - 1]) / (dist[dist.length - 1] || 1)) * 57.3;
    $("detProf").innerHTML = profileSvg(dist, E);
    $("detAvg").querySelector("b").innerHTML = `${Math.round(avg)}<i>°</i>`; $("detMax").querySelector("b").innerHTML = `${Math.round(mx)}<i>°</i>`;
  }
}
// weer in grafieken: per uur (temperatuur, sneeuw, wind) en sneeuw de komende 7 dagen
function wxCharts(){
  const w = S.wx; if(!w || w.area !== S.area?.id) return "";
  const H = w.d[0].hourly; if(!H?.temperature_2m) return "";
  const i0 = Math.max(0, H.time.indexOf(w.c.time.slice(0, 13) + ":00")), N = 24, idx = [...Array(N)].map((_, k) => i0 + k).filter(i => i < H.time.length);
  const T = idx.map(i => H.temperature_2m[i]), SN = idx.map(i => H.snowfall[i] || 0), WI = idx.map(i => H.wind_speed_10m?.[i] || 0);
  const W = 340, Hh = 120, tlo = Math.min(...T, 0) - 1, thi = Math.max(...T, 0) + 1, snMax = Math.max(1, ...SN);
  const X = k => 10 + k / (idx.length - 1) * (W - 20), Y = v => 12 + (thi - v) / (thi - tlo) * (Hh - 40);
  const tl = T.map((v, k) => `${k ? "L" : "M"}${X(k).toFixed(1)},${Y(v).toFixed(1)}`).join("");
  const bars = SN.map((v, k) => v > 0.05 ? `<rect x="${(X(k) - 4).toFixed(1)}" y="${(Hh - 18 - v / snMax * 40).toFixed(1)}" width="8" height="${(v / snMax * 40).toFixed(1)}" rx="2" fill="#7CC0F5"/>` : "").join("");
  const lbl = idx.map((i, k) => k % 4 === 0 ? `<text x="${X(k)}" y="${Hh - 3}" text-anchor="middle" class="dp-t">${H.time[i].slice(11, 13)}</text>` : "").join("");
  const zero = tlo < 0 && thi > 0 ? `<line x1="10" x2="${W - 10}" y1="${Y(0)}" y2="${Y(0)}" stroke="currentColor" stroke-opacity=".18" stroke-dasharray="3 4"/>` : "";
  const D = w.d[0].daily, ds = Math.max(0, D.time.indexOf(w.c.time.slice(0, 10))), days = D.time.slice(ds, ds + 7);
  const dmax = Math.max(5, ...days.map((_, k) => D.snowfall_sum[ds + k] || 0));
  const wk = days.map((t, k) => { const v = D.snowfall_sum[ds + k] || 0; return `<div class="sb"><b>${v >= .5 ? Math.round(v) : ""}</b><i style="--h:${Math.max(3, v / dmax * 100)}%"></i><small>${k ? new Date(t + "T12:00").toLocaleDateString(LOCALE, {weekday:"short"}) : tr("Vandaag")}</small></div>`; }).join("");
  const fl = w.c.freezing_level_height, hi = S.area.row[10] ?? 2400, lo = S.area.row[9] ?? 1200;
  const flBar = fl != null ? `<div class="fl"><div class="fl-bar"><i class="fl-area" style="--a:${Math.min(100, lo / 4000 * 100)}%;--b:${Math.min(100, hi / 4000 * 100)}%"></i><i class="fl-line" style="--f:${Math.min(100, fl / 4000 * 100)}%"></i></div>
    <p>${fl > hi ? tr("Het vriest nergens in het gebied: ook boven dooi.") : fl < lo ? tr("Overal in het gebied vriest het.") : `${tr("Boven")} ${Math.round(fl / 50) * 50} m ${tr("vriest het, daaronder dooi.")}`}</p></div>` : "";
  return `<section class="dc"><p class="label">${I("thermo")}${tr("De komende 24 uur")}</p><svg class="wx-chart" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="${tr("Temperatuur en sneeuw per uur")}">${zero}${bars}
      <path d="${tl}" fill="none" stroke="#F06A1D" stroke-width="2.4" stroke-linejoin="round"/>${T.map((v, k) => k % 4 === 0 ? `<text x="${X(k)}" y="${Y(v) - 6}" text-anchor="middle" class="dp-t b">${Math.round(v)}°</text>` : "").join("")}${lbl}</svg>
      <div class="wx-key"><span><i style="background:#F06A1D"></i>${tr("Temperatuur")}</span><span><i style="background:#7CC0F5"></i>${tr("Sneeuw")}</span><span>${I("wind")}${tr("max.")} ${Math.round(Math.max(...WI))} km/u</span></div></section>
    <section class="dc"><p class="label">${I("snow")}${tr("Sneeuw de komende 7 dagen")}</p><div class="snow-bars">${wk}</div></section>
    ${flBar ? `<section class="dc"><p class="label">${I("thermo")}${tr("Nulgradengrens")}</p>${flBar}</section>` : ""}`;
}
// infographic van het gebied: km per moeilijkheid, liften per soort, hoogte, en het "DNA"
function areaInfo(){
  const A = S.area, r = A.row, km = {g:0, b:0, r:0, s:0, f:0};
  const kmOf = d => d === "B" ? "r" : d === "x" ? "s" : d === "u" ? "r" : d;
  for(const e of A.edges) if(e.t === "r"){ const k = kmOf(e.diff); km[k] = (km[k] || 0) + e.len / 1000; }
  const tot = Object.values(km).reduce((a, b) => a + b, 0) || 1, lifts = {};
  for(const e of A.edges) if(e.t === "l"){ const k = LIFT_IC[e.kind] || "lift"; lifts[k] = (lifts[k] || 0) + 1; }
  const seg = [["g", "#22984A", "Groen"], ["b", "#1E66CC", "Blauw"], ["r", "#D22E2E", "Rood"], ["s", "#121417", "Zwart"], ["f", "#E08A1E", "Skiroute"]].filter(x => km[x[0]] > .05);
  let acc = 0; const R = 42, C = 2 * Math.PI * R;
  const arcs = seg.map(([k, col]) => { const f = km[k] / tot, s = `<circle cx="60" cy="60" r="${R}" fill="none" stroke="${col}" stroke-width="16" stroke-dasharray="${(f * C).toFixed(2)} ${C}" stroke-dashoffset="${(-acc * C).toFixed(2)}" transform="rotate(-90 60 60)"/>`; acc += f; return s; }).join("");
  const dna = [];
  if((km.g + km.b) / tot > .45) dna.push(["star", "Beginnersvriendelijk"]);
  if(km.s / tot > .18) dna.push(["warn", "Uitdagend"]);
  if((r[10] ?? 0) >= 2800) dna.push(["snow", "Hoog en sneeuwzeker"]);
  if(tot > 150) dna.push(["map", "Groot gebied"]);
  if(A.nightLifts?.size) dna.push(["moon", "Avondskiën"]);
  if(km.f / tot > .08) dna.push(["ski", "Veel skiroutes"]);
  const lo = r[9] ?? 0, hi = r[10] ?? 0;
  return `<section class="dc area-info"><p class="label">${I("flag")}${tr("Over dit gebied")}</p>
    <div class="ai-top"><svg viewBox="0 0 120 120" class="ai-donut"><circle cx="60" cy="60" r="${R}" fill="none" stroke="currentColor" stroke-opacity=".08" stroke-width="16"/>${arcs}<text x="60" y="58" text-anchor="middle" class="ai-n">${Math.round(tot)}</text><text x="60" y="74" text-anchor="middle" class="ai-u" style="font-size:10px">km ${tr("gemeten")}</text></svg>
      <ul class="ai-leg">${seg.map(([k, col, nm]) => `<li><i style="background:${col}"></i>${tr(nm)}<b>${Math.round(km[k])} km</b></li>`).join("")}</ul></div>
    <p class="ai-km">${I("help")}<span>${officialKm(r) ? `<b>${officialKm(r)[0]} km ${tr("volgens het gebied")}</b> (${esc(officialKm(r)[1])}, ${officialKm(r)[2]}) · <b>${Math.round(tot)} km ${tr("gemeten")}</b>. ` : `<b>${Math.round(tot)} km ${tr("gemeten")}</b>. `}${tr("Gemeten is de lengte langs de pistes op de kaart. Skigebieden tellen vaak ook de breedte van pistes en skiroutes mee, en komen daardoor hoger uit.")}</span></p>
    <div class="ai-alt"><span>${lo} m</span><div class="ai-altbar"><i style="--a:${lo / 4000 * 100}%;--b:${hi / 4000 * 100}%"></i></div><span>${hi} m</span></div>
    <div class="ai-lifts">${Object.entries(lifts).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<span>${I(k)}<b>${n}</b></span>`).join("")}<span>${I("hut")}<b>${A.huts?.length || 0}</b></span></div>
    ${dna.length ? `<div class="ai-dna">${dna.map(([ic, t]) => `<span>${I(ic)}${tr(t)}</span>`).join("")}</div>` : ""}
    <button type="button" class="btn ghost" id="aiCompare">${I("swap")}${tr("Vergelijk met andere gebieden")}</button></section>`;
}
// skigebieden vergelijken: dit gebied naast je favorieten (of een paar grote), met verse sneeuw en sneeuwhoogte
async function _openCompare(){
  const A = S.area, el = detailPanel();
  const others = [...FAVS.filter(id => id !== A.id), ...S.index.filter(r => r[0] !== A.id && r[2] === A.row[2]).sort((a, b) => b[6] - a[6]).map(r => r[0])].filter((v, i, a) => a.indexOf(v) === i).slice(0, 2);
  const rows = [A.row, ...others.map(id => S.index.find(r => r[0] === id)).filter(Boolean)];
  const col = (r, i) => `<th${i ? "" : ' class="me"'}>${esc(r[1])}</th>`;
  el.innerHTML = `<div class="picker-head"><div><p class="label">${tr("Skigebieden")}</p><h2>${tr("Vergelijken")}</h2></div><button type="button" class="icon-btn" id="detClose" aria-label="${tr("Sluiten")}">${I("close")}</button></div>
    <div class="cmp-wrap"><table class="cmp"><thead><tr><th></th>${rows.map(col).join("")}</tr></thead><tbody>
      <tr><td>${I("ski")}${tr("Pistes")}</td>${rows.map(r => `<td>${officialKm(r) ? `${officialKm(r)[0]} km<small class="km-sub">${r[6]} ${tr("gemeten")}</small>` : `${r[6]} km<small class="km-sub">${tr("gemeten")}</small>`}</td>`).join("")}</tr>
      <tr><td>${I("lift")}${tr("Liften")}</td>${rows.map(r => `<td>${r[7]}</td>`).join("")}</tr>
      <tr><td>${I("down")}${tr("Hoogte")} (m)</td>${rows.map(r => `<td>${r[9] ?? "?"}–${r[10] ?? "?"}</td>`).join("")}</tr>
      <tr><td>${I("snow")}${tr("Sneeuwhoogte")}</td>${rows.map((r, i) => `<td id="cmpD${i}"><i class="skel" style="width:40px;height:14px;display:inline-block"></i></td>`).join("")}</tr>
      <tr><td>${I("snow")}${tr("Vers (24 u)")}</td>${rows.map((r, i) => `<td id="cmpF${i}">–</td>`).join("")}</tr>
      <tr><td>${I("calendar")}${tr("Komende 3 dagen")}</td>${rows.map((r, i) => `<td id="cmpC${i}">–</td>`).join("")}</tr>
    </tbody></table></div><p class="m-hint">${tr("Zet een gebied bij je favorieten (ster) om het hier te vergelijken.")}</p>`;
  el.hidden = false; $("detClose").onclick = () => el.hidden = true;
  rows.forEach(async (r, i) => {
    try{
      const [j, o] = await Promise.all([metGet(r[5], r[4], r[10] || 2400), snowObs(r)]);
      const di = Math.max(0, j.daily.time.indexOf(j.current.time.slice(0, 10))), coming = j.daily.snowfall_sum.slice(di + 1, di + 4).reduce((a, x) => a + (x || 0), 0);
      if($("cmpD" + i)){ $("cmpD" + i).innerHTML = o ? `${o.cm} cm<small class="km-sub">${tr("gemeten")}</small>` : "–"; $("cmpF" + i).innerHTML = o?.fresh != null ? `${o.fresh} cm<small class="km-sub">${tr("gemeten")}</small>` : "–"; $("cmpC" + i).innerHTML = `${Math.round(coming)} cm <span class="est">≈</span>`; }
    }catch(e){ if($("cmpD" + i)) $("cmpD" + i).textContent = "–"; }
  });
}
// seizoenskalender: een vakje per dag (kleur naar km) en km per maand
function seasonCal(sd){
  if(!sd.length) return "";
  const byDay = new Map(sd.map(x => [x.d, x.s.km])), mx = Math.max(...sd.map(x => x.s.km), 1);
  const y0 = +seasonOf(sd[0].d).slice(0, 4), months = [[y0, 11], [y0, 12], [y0 + 1, 1], [y0 + 1, 2], [y0 + 1, 3], [y0 + 1, 4]];
  const lvl = v => v ? Math.min(4, 1 + Math.floor(v / mx * 3.999)) : 0;
  const cal = months.map(([y, m]) => { const n = new Date(y, m, 0).getDate(), off = (new Date(y, m - 1, 1).getDay() + 6) % 7;
    const cells = [...Array(off)].map(() => `<i class="e"></i>`).join("") + [...Array(n)].map((_, k) => { const key = `${y}${String(m).padStart(2, "0")}${String(k + 1).padStart(2, "0")}`, v = byDay.get(key);
      return `<i class="l${lvl(v)}" title="${v ? `${niceDate(key)}: ${kmTxt(v)} km` : ""}"></i>`; }).join("");
    const sum = sd.filter(x => +x.d.slice(4, 6) === m && +x.d.slice(0, 4) === y).reduce((a, x) => a + x.s.km, 0);
    return `<div class="cal-m"><p>${new Date(y, m - 1, 1).toLocaleDateString(LOCALE, {month:"short"})}<b>${sum ? Math.round(sum) + " km" : ""}</b></p><div class="cal-g">${cells}</div></div>`; }).join("");
  return `<section class="dc"><p class="label">${I("calendar")}${tr("Seizoenskalender")}</p><div class="cal">${cal}</div><div class="cal-key">${tr("minder")}<i class="l1"></i><i class="l2"></i><i class="l3"></i><i class="l4"></i>${tr("meer km")}</div></section>`;
}

// ================= fase 3: verzamelen, groepsberichten, ontmoetpunt, gezin, freeride, sneeuwberichten, foto's =================
// ---- pistes verzamelen: welke pistes in dit gebied heb je ooit gereden (uit je skidagboek) ----
function collected(A){
  const got = new Set();
  for(const d of listDays()){ const x = loadDay(d); if(!x || x.area !== A.id) continue;
    for(const p of x.pts) if(p[5] === 2 && p[4] >= 0){ const e = A.edges[p[4]]; if(e?.key?.startsWith("r|")) got.add(e.key); } }
  const all = [...A.groups.values()].filter(g => g.t === "r" && g.key.startsWith("r|"));
  const by = {}; for(const g of all){ const k = isDark(g.e.diff) ? "s" : g.e.diff === "B" ? "r" : g.e.diff; (by[k] ||= {n:0, got:0}).n++; if(got.has(g.key)) by[k].got++; }
  return {got, all, by, pct:all.length ? got.size / all.length : 0};
}
function collectSection(A){
  const c = collected(A); if(!c.all.length) return "";
  const R = 30, C = 2 * Math.PI * R, rows = [["g", "#22984A", "Groen"], ["b", "#1E66CC", "Blauw"], ["r", "#D22E2E", "Rood"], ["s", "#121417", "Zwart"], ["f", "#E08A1E", "Skiroute"]].filter(x => c.by[x[0]]);
  const allBlack = c.by.s && c.by.s.got === c.by.s.n;
  return `<section class="dc collect"><p class="label">${I("check")}${tr("Pistes verzameld")}</p>
    <div class="col-top"><svg viewBox="0 0 80 80" class="col-ring"><circle cx="40" cy="40" r="${R}" class="rg-bg"/><circle cx="40" cy="40" r="${R}" fill="none" stroke="#E0A100" stroke-width="9" stroke-linecap="round" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - c.pct)}" transform="rotate(-90 40 40)" style="--dash:${C}" class="rg-fg"/><text x="40" y="46" text-anchor="middle" class="col-pct">${Math.round(c.pct * 100)}%</text></svg>
      <div><b>${c.got.size} / ${c.all.length}</b><small>${tr("pistes van")} ${esc(A.row[1])}</small>${allBlack ? `<span class="col-badge">${I("star")}${tr("Alle zwarte pistes!")}</span>` : ""}</div></div>
    <div class="col-rows">${rows.map(([k, col, nm]) => `<div><span><i style="background:${col}"></i>${tr(nm)}</span><div class="col-bar"><i style="--k:${(c.by[k].got / c.by[k].n * 100).toFixed(0)}%;background:${col}"></i></div><b>${c.by[k].got}/${c.by[k].n}</b></div>`).join("")}</div>
    <button type="button" class="btn ghost" id="colMap">${I("map")}${tr("Toon op de kaart")}</button></section>`;
}
map.createPane("collect").style.cssText = "z-index:396;pointer-events:none";
const colR = L.canvas({padding:.3, pane:"collect"}), colLayer = L.layerGroup().addTo(map);
function showCollected(on){
  colLayer.clearLayers(); S.colOn = on; const A = S.area; if(!A || !on) return;
  const c = collected(A), yes = [], no = [];
  for(const g of c.all) for(const i of g.edges) (c.got.has(g.key) ? yes : no).push(A.edges[i].pts);
  if(no.length) L.polyline(no, {renderer:colR, interactive:false, color:"#ffffff", weight:7, opacity:.55}).addTo(colLayer);
  if(yes.length) L.polyline(yes, {renderer:colR, interactive:false, color:"#FFC531", weight:9, opacity:.85, lineCap:"round"}).addTo(colLayer);
  toast(`${tr("Goud = gereden")} · ${c.got.size}/${c.all.length}`, 3000);
}
// ---- weekuitdagingen ----
function weekChallenges(){
  const now = new Date(), mon = new Date(now.getFullYear(), now.getMonth(), now.getDate() - (now.getDay() + 6) % 7);
  const key = d => `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`, from = key(mon);
  const wk = allDays().filter(x => x.d >= from), km = wk.reduce((a, x) => a + x.s.km, 0), hm = wk.reduce((a, x) => a + x.s.hm, 0);
  const L = [[tr("50 km deze week"), km, 50, "km"], [tr("3 dagen op de berg"), wk.length, 3, ""], [tr("10.000 hoogtemeters"), hm, 10000, "hm"]];
  return `<section class="dc"><p class="label">${I("flag")}${tr("Uitdagingen van de week")}</p><div class="chal">${L.map(([t, v, goal, u]) => { const k = Math.min(1, v / goal);
    return `<div class="${k >= 1 ? "done" : ""}"><span>${k >= 1 ? I("check") : ""}${t}</span><div class="col-bar"><i style="--k:${(k * 100).toFixed(0)}%"></i></div><b>${u === "hm" ? hmTxt(Math.min(v, goal)) : Math.round(Math.min(v, goal) * (u === "km" ? 1 : 1))}/${u === "hm" ? hmTxt(goal) : goal}${u === "km" ? " km" : ""}</b></div>`; }).join("")}</div></section>`;
}
// ---- groep: snelle berichten en een ontmoetpunt ----
const QUICK = [["lift", "lift", "Ik ben bij de lift"], ["lunch", "food", "Lunch om 12:30?"], ["wait", "clock", "Wacht even op mij"], ["ok", "check", "Alles goed hier"], ["help", "alert", "Ik heb hulp nodig"]];
function quickHtml(){
  return `<div class="g-quick"><p class="label">${tr("Snel bericht")}</p><div class="chips">${QUICK.map(([k, ic, t]) => `<button type="button" class="chip" data-q="${k}">${I(ic)}${tr(t)}</button>`).join("")}</div>
    <button type="button" class="btn ghost" id="gMeet">${I("flag")}${tr("Zet een ontmoetpunt")}</button>${G.meet ? `<button type="button" class="btn primary" id="gMeetGo">${I("route")}${tr("Route naar het ontmoetpunt")}</button>` : ""}</div>`;
}
function wireQuick(){
  document.querySelectorAll("[data-q]").forEach(b => b.onclick = () => { const q = QUICK.find(x => x[0] === b.dataset.q); gSend({t:"msg", k:q[0]}); buzz("success"); toast(`${tr("Verstuurd")}: ${tr(q[2])}`); });
  $("gMeet")?.addEventListener("click", () => { $("group").hidden = true; if(typeof setTab === "function") setTab("map"); S.meetPick = true; toast(tr("Tik op de kaart waar jullie afspreken."), 4000); });
  $("gMeetGo")?.addEventListener("click", () => { const m = G.meet; if(!m) return; $("group").hidden = true; if(typeof setTab === "function") setTab("map");
    if(S.pos){ S.from = nearestNode(S.pos.lat, S.pos.lon).n; S.fromMe = true; } S.to = nearestNode(m.lat, m.lon).n; S.target = null; S.wps = []; update(); fitRoute(); });
}
const meetLayer = L.layerGroup().addTo(map);
function drawMeet(){
  meetLayer.clearLayers(); const m = G.meet; if(!m || !G.code) return;
  L.marker([m.lat, m.lon], {interactive:false, keyboard:false, zIndexOffset:950, icon:L.divIcon({className:"", iconSize:[0,0], html:`<span class="meet-pin">${I("flag")}${tr("Ontmoetpunt")}<small>${esc(m.name)}</small></span>`})}).addTo(meetLayer);
}
function sendMeet(lat, lon){
  S.meetPick = false; G.meet = {lat:+lat.toFixed(5), lon:+lon.toFixed(5), name:G.name || tr("Jij"), ts:Date.now()};
  gSend({t:"meet", lat:G.meet.lat, lon:G.meet.lon}); drawMeet(); buzz("success"); toast(tr("Ontmoetpunt gedeeld met je groep."));
}
function groupExtra(d){
  if(d.id === G.id) return;
  const nm = String(d.name || "?").slice(0, 20);
  if(d.t === "msg"){ const q = QUICK.find(x => x[0] === d.k); if(!q || Date.now() - (d.ts || 0) > 15 * 60e3) return;
    toast(`${nm}: ${tr(q[2])}`, 5000); buzz(d.k === "help" ? "medium" : "light"); notifyGroup(`${nm}`, tr(q[2])); }
  if(d.t === "meet" && d.lat != null){ G.meet = {lat:+d.lat, lon:+d.lon, name:nm, ts:d.ts}; drawMeet(); if(Date.now() - (d.ts || 0) < 30 * 60e3){ toast(`${nm}: ${tr("nieuw ontmoetpunt op de kaart")}`, 4500); notifyGroup(nm, tr("nieuw ontmoetpunt op de kaart")); } }
}
function notifyGroup(title, body){
  if(!document.hidden || !window.Capacitor?.isNativePlatform?.()) return;
  window.Capacitor.nativePromise("LocalNotifications", "schedule", {notifications:[{id:8000 + Math.floor(Math.random() * 900), title, body, extra:{url:"groep"}, schedule:{at:new Date(Date.now() + 1000).toISOString()}}]}).catch(() => {});
}
// ---- gezin: makkelijke routes en een "kind kwijt"-kaart voor het vergrendelscherm ----
async function lostCard(name, phone){
  const W = 1170, H = 2532, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d"), {F, UI} = cardFonts();
  const bg = x.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, "#1F7FD6"); bg.addColorStop(1, "#0F2A47"); x.fillStyle = bg; x.fillRect(0, 0, W, H);
  await document.fonts?.ready; x.textAlign = "center"; x.fillStyle = "#fff";
  rrect(x, 90, 1180, W - 180, 980, 70); x.fillStyle = "rgba(255,255,255,.96)"; x.fill();
  x.fillStyle = "#D9264B"; x.font = `800 64px ${F}`; x.fillText(tr("Ben ik kwijt?").toUpperCase(), W / 2, 1320);
  x.fillStyle = "#0F2233"; x.font = `800 120px ${F}`; x.fillText(name.slice(0, 18), W / 2, 1490);
  x.fillStyle = "#4E6679"; x.font = `600 52px ${UI}`; x.fillText(tr("Bel alsjeblieft mijn ouders:"), W / 2, 1620);
  x.fillStyle = "#0F2233"; x.font = `800 104px ${F}`; x.fillText(phone.slice(0, 20), W / 2, 1780);
  x.fillStyle = "#4E6679"; x.font = `600 44px ${UI}`;
  { const words = tr("Of breng me naar de skischool of het liftpersoneel.").split(" "), lines = []; let ln = "";
    for(const w of words){ const t = ln ? ln + " " + w : w; if(x.measureText(t).width > W - 300 && ln){ lines.push(ln); ln = w; } else ln = t; } if(ln) lines.push(ln);
    lines.slice(0, 2).forEach((l, i) => x.fillText(l, W / 2, 1880 + i * 56)); }
  x.fillStyle = "#D9264B"; x.font = `750 56px ${UI}`; x.fillText(`${tr("Noodnummer")} 112`, W / 2, 2070);
  await drawLogo(x, W / 2 - 50, 2300, 100); x.fillStyle = "rgba(255,255,255,.8)"; x.font = `600 38px ${UI}`; x.fillText("Skipilot", W / 2, 2450);
  return c;
}
function _openLostCard(){
  const el = detailPanel(); let st = {}; try{ st = JSON.parse(localStorage.getItem("pp-lost") || "{}"); }catch(e){}
  el.innerHTML = `<div class="picker-head"><div><p class="label">${tr("Gezin")}</p><h2>${tr("Kind kwijt-kaart")}</h2></div><button type="button" class="icon-btn" id="detClose" aria-label="${tr("Sluiten")}">${I("close")}</button></div>
    <p class="m-hint">${tr("Maak een achtergrond voor het vergrendelscherm van je kind, met jouw telefoonnummer. Als het kind de weg kwijt is, ziet iedereen meteen wie hij of zij moet bellen.")}</p>
    <div class="g-field"><label>${tr("Naam van het kind")}<input type="text" id="lcName" maxlength="18" value="${esc(st.n || "")}"></label></div>
    <div class="g-field"><label>${tr("Jouw telefoonnummer")}<input type="tel" id="lcTel" maxlength="20" value="${esc(st.t || "")}" placeholder="+31 6 …"></label></div>
    <button type="button" class="btn primary" id="lcMake">${I("share")}${tr("Maak en deel de kaart")}</button>`;
  el.hidden = false; $("detClose").onclick = () => el.hidden = true;
  $("lcMake").onclick = async () => { const n = $("lcName").value.trim(), t = $("lcTel").value.trim(); if(!n || !t){ toast(tr("Vul een naam en telefoonnummer in.")); return; }
    try{ localStorage.setItem("pp-lost", JSON.stringify({n, t})); }catch(e){}
    await shareCanvas(await lostCard(n, t), "skipilot-kind-kwijt.jpg", `${n} · ${t}`); };
}
// ---- freeride: steilheidskaart aan, uitrusting afvinken, lawinegevaar groot in beeld ----
const GEAR = ["Lawinepieper (aan en getest)", "Schep", "Sonde", "Rugzak met airbag", "Telefoon opgeladen", "Iemand weet waar je bent"];
function freeSection(){
  if(!S.freeride) return "";
  let ok = []; try{ ok = JSON.parse(localStorage.getItem("pp-gear-" + todayKey()) || "[]"); }catch(e){}
  return `<section class="dc free-sec"><p class="label">${I("warn")}${tr("Freeride-check")}</p>${avScale()}
    <ul class="gear">${GEAR.map((g, i) => `<li><label><input type="checkbox" data-gear="${i}" ${ok.includes(i) ? "checked" : ""}><span>${tr(g)}</span></label></li>`).join("")}</ul>
    <p class="m-hint">${tr("Ga nooit alleen buiten de piste en lees het lawinebericht voor je vertrekt.")}</p></section>`;
}
function wireFree(box){
  box.querySelectorAll("[data-gear]").forEach(cb => cb.onchange = () => { const ok = [...box.querySelectorAll("[data-gear]:checked")].map(x => +x.dataset.gear);
    try{ localStorage.setItem("pp-gear-" + todayKey(), JSON.stringify(ok)); }catch(e){} buzz("select"); if(ok.length === GEAR.length){ buzz("success"); toast(tr("Alles mee. Veilige run!")); } });
}
// ---- sneeuwberichten: skiërs beoordelen een piste (anoniem, via ntfy, 12 uur geldig) ----
const SNOWQ = [["poeder", "snow", "Poeder"], ["grip", "check", "Gripvast"], ["ijs", "warn", "IJzig"], ["pap", "sun", "Papsneeuw"], ["bult", "ski", "Hobbels"]];
const snowTopic = A => "skipilot-snow-" + String(A.id).slice(0, 12);
async function snowReports(A, key){
  try{ const r = await fetch(`${NTFY}${snowTopic(A)}/json?poll=1&since=12h`); if(!r.ok) return [];
    return (await r.text()).split("\n").filter(Boolean).map(l => { try{ const m = JSON.parse(l); const d = JSON.parse(m.message || "{}"); return d.g === key ? {k:d.k, ts:m.time * 1000} : null; }catch(e){ return null; } }).filter(Boolean);
  }catch(e){ return []; }
}
function snowReportHtml(list){
  if(!list.length) return `<p class="m-hint">${tr("Nog geen berichten vandaag. Wees de eerste!")}</p>`;
  const cnt = {}; list.forEach(x => cnt[x.k] = (cnt[x.k] || 0) + 1);
  const last = Math.max(...list.map(x => x.ts)), ago = Math.round((Date.now() - last) / 60e3);
  return `<div class="sr-sum">${Object.entries(cnt).sort((a, b) => b[1] - a[1]).map(([k, n]) => { const q = SNOWQ.find(x => x[0] === k); return q ? `<span>${I(q[1])}${tr(q[2])}<b>${n}</b></span>` : ""; }).join("")}</div>
    <p class="m-hint">${list.length} ${list.length === 1 ? tr("bericht") : tr("berichten")} · ${tr("laatste")} ${ago < 60 ? ago + " min" : Math.round(ago / 60) + " u"} ${tr("geleden")}</p>`;
}
async function snowReportBox(ch){
  const A = S.area, key = A.edges[ch.edges[0]].key, box = $("detSnow"); if(!box) return;
  box.innerHTML = `<div class="chips sr-pick">${SNOWQ.map(([k, ic, t]) => `<button type="button" class="chip" data-sr="${k}">${I(ic)}${tr(t)}</button>`).join("")}</div><div id="srList"><i class="skel" style="height:20px;display:block;border-radius:8px"></i></div>`;
  const list = await snowReports(A, key); if($("srList")) $("srList").innerHTML = snowReportHtml(list);
  box.querySelectorAll("[data-sr]").forEach(b => b.onclick = async () => {
    const last = +(localStorage.getItem("pp-sr-" + key) || 0); if(Date.now() - last < 30 * 60e3){ toast(tr("Je hebt deze piste net al beoordeeld.")); return; }
    if(!S.pos || !A.bounds.pad(.05).contains([S.pos.lat, S.pos.lon])){ toast(tr("Beoordelen kan alleen als je zelf in dit skigebied bent."), 3500); return; }
    const dayN = +(localStorage.getItem("pp-sr-n-" + todayKey()) || 0); if(dayN >= 20){ toast(tr("Genoeg beoordelingen voor vandaag. Bedankt!")); return; }
    localStorage.setItem("pp-sr-n-" + todayKey(), String(dayN + 1));
    try{ await fetch(NTFY + snowTopic(A), {method:"POST", body:JSON.stringify({g:key, k:b.dataset.sr}), headers:{"X-Cache":"yes"}}); localStorage.setItem("pp-sr-" + key, String(Date.now()));
      buzz("success"); toast(tr("Bedankt! Andere skiërs zien je bericht.")); list.push({k:b.dataset.sr, ts:Date.now()}); if($("srList")) $("srList").innerHTML = snowReportHtml(list);
    }catch(e){ toast(tr("Versturen lukte niet. Geen verbinding?")); }
  });
}
// ---- foto's op je spoor (alleen op deze telefoon, in IndexedDB) ----
const photoDb = () => new Promise((ok, bad) => { const r = indexedDB.open("pp-photos", 1); r.onupgradeneeded = () => r.result.createObjectStore("p", {keyPath:"id"}); r.onsuccess = () => ok(r.result); r.onerror = () => bad(r.error); });
async function photoPut(rec){ const db = await photoDb(); return new Promise((ok, bad) => { const t = db.transaction("p", "readwrite"); t.objectStore("p").put(rec); t.oncomplete = ok; t.onerror = () => bad(t.error); }); }
async function photosOf(day){ try{ const db = await photoDb(); return await new Promise(ok => { const out = [], r = db.transaction("p").objectStore("p").openCursor();
  r.onsuccess = () => { const c = r.result; if(!c) return ok(out); if(c.value.day === day) out.push(c.value); c.continue(); }; r.onerror = () => ok(out); }); }catch(e){ return []; } }
async function addPhoto(file){
  const img = new Image(); img.src = URL.createObjectURL(file); try{ await img.decode(); }catch(e){ toast(tr("Deze foto kan niet worden geopend.")); return; }
  const s = Math.min(1, 900 / Math.max(img.width, img.height)), c = document.createElement("canvas"); c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
  c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(img.src);
  const data = c.toDataURL("image/jpeg", .78), day = today();
  await photoPut({id:Date.now(), day:day.date, lat:S.pos?.lat ?? null, lon:S.pos?.lon ?? null, data});
  buzz("success"); toast(tr("Foto bewaard op je spoor.")); drawTrack();
}
function pickPhoto(){
  const inp = document.createElement("input"); inp.type = "file"; inp.accept = "image/*"; inp.capture = "environment";
  inp.onchange = () => inp.files?.[0] && addPhoto(inp.files[0]); inp.click();
}
async function drawPhotos(day){
  for(const ph of await photosOf(day.date)) if(ph.lat != null)
    L.marker([ph.lat, ph.lon], {keyboard:false, zIndexOffset:600, icon:L.divIcon({className:"", iconSize:[0,0], html:`<span class="photo-pin"><img src="${ph.data}" alt=""></span>`})})
      .on("click", () => { const el = document.createElement("div"); el.className = "cam-full"; el.innerHTML = `<img src="${ph.data}" alt=""><button type="button" class="wr-x" aria-label="${tr("Sluiten")}">${I("close")}</button>`;
        el.onclick = () => { el.classList.add("out"); setTimeout(() => el.remove(), 250); }; document.body.appendChild(el); }).addTo(trackLayer);
}
// skidag naar Apple Gezondheid (iOS): training "Afdaling skiën" met afstand en geschatte calorieën (±5,5 MET bij 75 kg)
async function saveHealth(day){
  if(window.PP_STORE !== "ios" || localStorage.getItem("pp-health") !== "1") return;
  const sm = day.sum; if(!sm || sm.n < 2 || sm.km < .3) return;
  const start = sm.from || day.start, end = sm.to || Date.now(), kcal = Math.round(5.5 * (+localStorage.getItem("pp-kg") || 75) * Math.max(0, (end - start) / 3.6e6) * .7);   // schatting: MET 5,5, 70% van de tijd actief
  const r = await navNative("health", {start, end, km:+sm.km.toFixed(2), kcal});
  if(r?.saved) toast(`${tr("Opgeslagen in Apple Gezondheid")} · ${kmTxt(sm.km)} km · ≈ ${kcal} kcal`, 3500);
}

// ================= fase 4: skivakantie plannen =================
const PACK = ["Ski's of snowboard", "Skischoenen", "Helm", "Skibril en zonnebril", "Skijas en -broek", "Thermokleding", "Handschoenen (en een extra paar)", "Muts en buff", "Zonnebrand en lippenbalsem", "Skipas", "Paspoort of ID-kaart", "Zorgverzekeringspas", "Oplader en powerbank", "Rugzakje"];
const tripGet = () => { try{ return JSON.parse(localStorage.getItem("pp-trip") || "null"); }catch(e){ return null; } };
const tripSet = t => { try{ t ? localStorage.setItem("pp-trip", JSON.stringify(t)) : localStorage.removeItem("pp-trip"); }catch(e){}
  if(window.PP_STORE === "ios"){ const r = t && S.index.find(x => x[0] === t.area); window.Capacitor?.nativePromise?.("Widget", "set", {key:"trip", value:t && t.from ? JSON.stringify({area:r?.[1] || "", from:t.from, to:t.to || t.from, lang:LANG}) : ""}).catch(() => {}); } };
const dayDiff = iso => Math.ceil((new Date(iso + "T00:00").getTime() - new Date(new Date().toDateString()).getTime()) / 864e5);
// kaart bovenin Vandaag: aftellen naar je vakantie
function tripCard(){
  const t = tripGet(); if(!t) return `<button type="button" class="trip-add dc" id="tripOpen">${I("calendar")}<span><b>${tr("Plan je skivakantie")}</b><small>${tr("Aftellen, weer, paklijst en route")}</small></span>${I("chev")}</button>`;
  const r = S.index.find(x => x[0] === t.area), d = dayDiff(t.from), end = dayDiff(t.to);
  if(end < 0){ return `<button type="button" class="trip-add dc" id="tripOpen">${I("calendar")}<span><b>${tr("Plan je volgende skivakantie")}</b><small>${tr("Aftellen, weer, paklijst en route")}</small></span>${I("chev")}</button>`; }
  const packed = (t.pack || []).length;
  return `<button type="button" class="trip-card dc" id="tripOpen"><div class="tc-l"><p class="label">${I("calendar")}${d > 0 ? tr("Nog") : tr("Op vakantie")}</p>
      <b class="tc-n">${d > 0 ? `${d}<small>${d === 1 ? tr("dag") : tr("dagen")}</small>` : `${tr("Dag")} ${1 - d}`}</b><span>${esc(r?.[1] || "")}</span></div>
    <div class="tc-r"><small>${new Date(t.from + "T12:00").toLocaleDateString(LOCALE, {day:"numeric", month:"short"})} – ${new Date(t.to + "T12:00").toLocaleDateString(LOCALE, {day:"numeric", month:"short"})}</small>
      <div class="col-bar"><i style="--k:${Math.round(packed / PACK.length * 100)}%"></i></div><small>${packed}/${PACK.length} ${tr("ingepakt")}</small></div></button>`;
}
async function _openTrip(){
  const el = detailPanel(), t = tripGet() || {area:S.area?.id || FAVS[0] || "", from:"", to:"", pack:[]};
  const today = new Date().toISOString().slice(0, 10);
  const areaOpts = [...new Set([t.area, S.area?.id, ...FAVS].filter(Boolean))].map(id => S.index.find(r => r[0] === id)).filter(Boolean);
  el.innerHTML = `<div class="picker-head"><div><p class="label">${tr("Skivakantie")}</p><h2>${tr("Reisplanner")}</h2></div><button type="button" class="icon-btn" id="detClose" aria-label="${tr("Sluiten")}">${I("close")}</button></div>
    <div class="trip-form">
      <label>${tr("Skigebied")}<select id="tpArea">${areaOpts.map(r => `<option value="${r[0]}" ${r[0] === t.area ? "selected" : ""}>${esc(r[1])}</option>`).join("")}<option value="__pick">${tr("Ander gebied kiezen…")}</option></select></label>
      <div class="trip-dates"><label>${tr("Van")}<input type="date" id="tpFrom" min="${today}" value="${t.from || ""}"></label><label>${tr("Tot en met")}<input type="date" id="tpTo" min="${today}" value="${t.to || ""}"></label></div>
      <button type="button" class="btn primary" id="tpSave">${I("check")}${tr("Bewaar mijn vakantie")}</button>
    </div>
    <div id="tpInfo"></div>
    <section class="dc"><p class="label">${I("check")}${tr("Paklijst")}</p><ul class="gear pack">${PACK.map((p, i) => `<li><label><input type="checkbox" data-pk="${i}" ${(t.pack || []).includes(i) ? "checked" : ""}><span>${tr(p)}</span></label></li>`).join("")}</ul></section>
    ${tripGet() ? `<button type="button" class="btn ghost danger-btn" id="tpDel">${I("trash")}${tr("Vakantie verwijderen")}</button>` : ""}`;
  el.hidden = false; $("detClose").onclick = () => el.hidden = true;
  $("tpArea").onchange = e => { if(e.target.value === "__pick"){ el.hidden = true; openPicker(); toast(tr("Kies een gebied en zet het bij je favorieten (ster), dan staat het in de reisplanner."), 4500); } else tripInfo(e.target.value); };
  $("tpSave").onclick = () => { const a = $("tpArea").value, f = $("tpFrom").value, to = $("tpTo").value || f;
    if(!a || a === "__pick" || !f){ toast(tr("Kies een gebied en een begindatum.")); return; }
    if(to < f){ toast(tr("De einddatum ligt voor de begindatum.")); return; }
    const cur = tripGet() || {}; tripSet({...cur, area:a, from:f, to, pack:cur.pack || []}); tripRemind(); buzz("success"); okToast(tr("Vakantie bewaard. Het aftellen begint!")); detailGo(_openTrip, true); if(!$("today").hidden) renderToday(); };
  el.querySelectorAll("[data-pk]").forEach(cb => cb.onchange = () => { const cur = tripGet() || {area:$("tpArea").value, from:$("tpFrom").value, to:$("tpTo").value};
    cur.pack = [...el.querySelectorAll("[data-pk]:checked")].map(x => +x.dataset.pk); tripSet(cur.from ? cur : {...cur}); buzz("select");
    if(cur.pack.length === PACK.length){ buzz("success"); confetti(50); toast(tr("Alles ingepakt. Goede reis!")); } });
  $("tpDel")?.addEventListener("click", e => { if(!tapTwice(e.currentTarget, "Tik nog een keer om je vakantie te verwijderen.")) return; tripSet(null); el.hidden = true; if(!$("today").hidden) renderToday(); toast(tr("Vakantie verwijderd.")); });
  tripInfo($("tpArea").value);
}
// weer, sneeuwzekerheid, skipas en de route ernaartoe voor het gekozen gebied
async function tripInfo(id){
  const box = $("tpInfo"), r = S.index.find(x => x[0] === id); if(!box || !r) return;
  const hi = r[10] ?? 0, sure = hi >= 2800 ? [3, tr("Zeer sneeuwzeker")] : hi >= 2200 ? [2, tr("Sneeuwzeker")] : hi >= 1700 ? [1, tr("Redelijk sneeuwzeker")] : [0, tr("Laag gelegen: let op de sneeuw")];
  const dest = `${r[5]},${r[4]}`, nav = window.PP_STORE === "ios" || /iPhone|iPad/.test(navigator.userAgent) ? `https://maps.apple.com/?daddr=${dest}` : `https://www.google.com/maps/dir/?api=1&destination=${dest}`;
  box.innerHTML = `<section class="dc"><p class="label">${I("map")}${esc(r[1])}</p>
    <div class="det-tiles"><div class="det-tile">${I("ski")}<small>${tr("Pistes")} · ${officialKm(r) ? tr("opgave") : tr("gemeten")}</small><b>${officialKm(r) ? officialKm(r)[0] : r[6]}<i> km</i></b></div><div class="det-tile">${I("down")}<small>${tr("Hoogte")}</small><b>${r[10] ?? "?"}<i> m</i></b></div><div class="det-tile">${I("snow")}<small>${tr("Sneeuwhoogte")}</small><b id="tpDepth">…</b></div></div>
    <p class="sure s${sure[0]}">${I("snow")}${sure[1]} <small class="est">${tr("schatting op hoogte")}</small></p><div id="tpWx"></div>
    <div class="det-btns"><a class="btn ghost" href="${nav}" target="_blank" rel="noopener">${I("car")}${tr("Route ernaartoe")}</a><a class="btn ghost" href="https://www.google.com/search?q=${encodeURIComponent(r[1] + " skipas prijs")}" target="_blank" rel="noopener">${I("ticket")}${tr("Skipasprijzen")}</a></div></section>`;
  try{
    const [j, o] = await Promise.all([metGet(r[5], r[4], hi || 2400), snowObs(r)]);
    if($("tpDepth")) $("tpDepth").innerHTML = o ? `${o.cm}<i> cm</i>` : "–";
    const t = tripGet(), D = j.daily;
    const days = D.time.map((d, i) => ({d, i})).filter(x => !t || t.area !== id || !t.from || (x.d >= t.from && x.d <= (t.to || t.from)));
    const show = days.length ? days : D.time.map((d, i) => ({d, i}));
    if($("tpWx")) $("tpWx").innerHTML = `<p class="m-hint">${days.length && t?.area === id ? tr("Weer tijdens je vakantie:") : tr("Weer de komende dagen:")}</p><div class="wx-days trip-wx">${show.slice(0, 7).map(({d, i}) => { const [dt, ic] = wxInfo(D.weather_code[i]);
      return `<div class="wx-day" title="${dt}"><b>${new Date(d + "T12:00").toLocaleDateString(LOCALE, {weekday:"short"})}</b>${I(ic)}<span class="t">${deg(D.temperature_2m_max[i])}</span><span class="sn">${D.snowfall_sum[i] >= .5 ? Math.round(D.snowfall_sum[i]) + " cm" : ""}</span></div>`; }).join("")}</div>`;
  }catch(e){ if($("tpDepth")) $("tpDepth").textContent = "–"; }
}
// herinnering de avond voor vertrek (alleen in de apps)
function tripRemind(){
  const t = tripGet(), ln = window.Capacitor?.isNativePlatform?.() && window.Capacitor.nativePromise; if(!t || !ln) return;
  const at = new Date(t.from + "T18:00"); at.setDate(at.getDate() - 1); if(at.getTime() < Date.now()) return;
  const r = S.index.find(x => x[0] === t.area);
  window.Capacitor.nativePromise("LocalNotifications", "requestPermissions", {}).then(() =>
    window.Capacitor.nativePromise("LocalNotifications", "schedule", {notifications:[{id:7600, title:`${tr("Morgen naar")} ${r?.[1] || ""}!`, body:tr("Check je paklijst en download het gebied voor offline gebruik."), extra:{url:"reis"}, schedule:{at:at.toISOString()}}]})).catch(() => {});
}
// ---- hutten: lunch hier en openingstijden (OpenStreetMap) ----
const ohCache = new Map();
async function hutHours(h){
  const k = `${h.lat.toFixed(4)},${h.lon.toFixed(4)}`; if(ohCache.has(k)) return ohCache.get(k);
  const q = `[out:json][timeout:15];nwr(around:45,${h.lat},${h.lon})["opening_hours"];out tags 3;`;
  const p = (async () => { for(const url of OVERPASS){ try{ const r = await fetch(url, {method:"POST", body:"data=" + encodeURIComponent(q), headers:{"Content-Type":"application/x-www-form-urlencoded"}}); if(!r.ok) continue;
    const j = await r.json(); const el = (j.elements || []).find(e => !h.name || (e.tags?.name || "") === h.name) || j.elements?.[0]; return el?.tags?.opening_hours?.slice(0, 80) || ""; }catch(e){} } return ""; })();
  ohCache.set(k, p); return p;
}
// ---- een skigebied downloaden: verplicht voordat je de kaart gebruikt, zodat alles ook zonder bereik werkt ----
// hoogtetegels (winterkaart, steilheid, 3D) zoom 10-14 rond het gebied; de kaartdata zelf is dan al binnen
const DL_KB = 120;   // gemiddelde grootte van een hoogtetegel, voor de schatting vooraf
function areaTiles(b){
  const tiles = [];
  for(let z = 10; z <= 14; z++){ const n = 2 ** z, X = lo => Math.floor((lo + 180) / 360 * n), Y = la => { const s = Math.sin(la * Math.PI / 180); return Math.floor((.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * n); };
    for(let x = X(b.getWest() - .02); x <= X(b.getEast() + .02); x++) for(let y = Y(b.getNorth() + .015); y <= Y(b.getSouth() - .015); y++) tiles.push([z, x, y]); }
  return tiles;
}
const dlInfo = id => { try{ const v = localStorage.getItem("pp-dl-" + id); if(!v) return null; const j = JSON.parse(v); return typeof j === "object" && j ? j : {t:+v || Date.now()}; }catch(e){ return null; } };
const isDownloaded = id => !!dlInfo(id);
function downloadedList(){
  const out = [];
  try{ for(let i = 0; i < localStorage.length; i++){ const k = localStorage.key(i); if(!k?.startsWith("pp-dl-")) continue;
    const id = k.slice(6), r = S.index.find(x => x[0] === id), inf = dlInfo(id); if(r && inf) out.push({id, row:r, ...inf}); } }catch(e){}
  return out.sort((a, b) => (b.t || 0) - (a.t || 0));
}
const fmtMB = b => (b / 1048576).toFixed(b < 10485760 ? 1 : 0).replace(".", DEC);
// tegels ophalen; ontbrekende tegels tellen als fout, zodat "opnieuw proberen" verdergaat waar het stopte (wat binnen is, blijft bewaard)
async function fetchTiles(tiles, onStep, signal){
  let done = 0, bytes = 0, fails = 0;
  const one = async ([z, x, y]) => { if(signal?.aborted) return; try{ const r = await PPterrain.get("keep", z, x, y, 1); bytes += r?.size || 0; }catch(e){ fails++; } done++; onStep?.(done, bytes); };
  for(let i = 0; i < tiles.length && !signal?.aborted; i += 6) await Promise.all(tiles.slice(i, i + 6).map(one));
  return {bytes, fails};
}
// het downloadscherm; geeft true terug als het gebied klaar is, false als je een ander gebied kiest
function downloadGate(row, bounds){
  return new Promise(resolve => {
    hideSplash(); $("dlGate")?.remove();
    const tiles = areaTiles(bounds), est = tiles.length * DL_KB * 1024, ctl = {aborted:false};
    const g = document.createElement("div"); g.id = "dlGate"; g.className = "dl-gate"; g.setAttribute("role", "dialog"); g.setAttribute("aria-modal", "true"); g.setAttribute("aria-label", tr("Skigebied downloaden"));
    const close = ok => { ctl.aborted = true; g._close = null; g.id = ""; g.classList.add("out"); setTimeout(() => g.remove(), 280); resolve(ok); };
    g._close = close;
    const others = () => { const l = downloadedList().filter(d => d.id !== row[0]).slice(0, 6);
      return l.length ? `<p class="dl-sub">${tr("Gedownloade gebieden")}</p><div class="dl-list">${l.map(d => `<button type="button" class="dl-row" data-go="${d.id}">${I("check")}<b>${esc(d.row[1])}</b>${I("chev")}</button>`).join("")}</div>` : ""; };
    const head = `<div class="dl-art">${I("down")}</div><p class="dl-kick">${esc(COUNTRY[row[2]] || row[2])} · ${kmShort(row)} · ${row[7]} ${tr("liften")}</p><h2 class="dl-title">${esc(row[1])}</h2>`;
    const offline = () => {
      g.innerHTML = `<div class="dl-card">${head.replace(/<div class="dl-art">.*?<\/div>/, `<div class="empty-ill">${ART("offline")}</div>`)}<p class="dl-lead off">${I("cloud")}<span>${tr("Je bent offline en dit gebied staat nog niet op je telefoon. Maak verbinding om het te downloaden.")}</span></p>
        <button type="button" class="btn primary dl-go" id="dlRetry">${I("reset")}${tr("Opnieuw proberen")}</button>${others()}
        <button type="button" class="btn ghost dl-back" id="dlBack">${tr("Ander gebied kiezen")}</button></div>`;
      wire(); $("dlRetry").onclick = () => navigator.onLine ? intro() : toast(tr("Nog steeds geen verbinding."));
    };
    const intro = () => {
      if(!navigator.onLine) return offline();
      g.innerHTML = `<div class="dl-card">${head}<p class="dl-lead">${tr("Download dit skigebied om het te gebruiken. Daarna werkt alles op de berg, ook zonder bereik.")}</p>
        <ul class="dl-what">
          <li>${I("ski")}<span>${tr("Pistes, liften en routes")}</span></li>
          <li>${I("layers")}<span>${tr("Winterkaart, steilheid en 3D")}</span></li>
          <li>${I("food")}<span>${tr("Hutten, toppen en het laatste weer")}</span></li>
        </ul>
        <button type="button" class="btn primary dl-go" id="dlGo">${I("down")}${tr("Download")} (${tr("ca.")} ${fmtMB(est)} MB)</button>
        <button type="button" class="btn ghost dl-back" id="dlBack">${tr("Ander gebied kiezen")}</button></div>`;
      wire(); $("dlGo").onclick = run;
    };
    const run = async () => {
      g.innerHTML = `<div class="dl-card">${head}<p class="dl-step" id="dlStep">${tr("Winterkaart en 3D")}</p>
        <div class="dl-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i id="dlFill"></i></div>
        <p class="dl-num"><b id="dlPct">0%</b><span id="dlMB">0 ${tr("van")} ${fmtMB(est)} MB</span></p>
        <button type="button" class="btn ghost dl-back" id="dlBack">${tr("Annuleren")}</button></div>`;
      wire();
      const bar = g.querySelector(".dl-bar"), fill = $("dlFill"), pct = $("dlPct"), mb = $("dlMB");
      const show = p => { p = Math.min(100, Math.round(p)); fill.style.width = p + "%"; pct.textContent = p + "%"; bar.setAttribute("aria-valuenow", p); };
      const {bytes, fails} = await fetchTiles(tiles, (d, b) => { show(d / tiles.length * 92); mb.textContent = `${fmtMB(b)} ${tr("van")} ${fmtMB(Math.max(est, b))} MB`; }, ctl);
      if(ctl.aborted) return;
      // te veel tegels mislukt: verbinding weg; wat binnen is blijft bewaard
      if(fails > tiles.length * .05){
        $("dlStep").innerHTML = `${I("cloud")}${tr("De verbinding viel weg. Wat al binnen is, blijft bewaard.")}`; g.querySelector(".dl-card").classList.add("err");
        $("dlBack").insertAdjacentHTML("beforebegin", `<button type="button" class="btn primary dl-go" id="dlRetry">${I("reset")}${tr("Opnieuw proberen")}</button>`);
        $("dlRetry").onclick = () => navigator.onLine ? run() : offline(); return;
      }
      // hutten en toppen alvast in de opslag (mag mislukken)
      $("dlStep").textContent = tr("Hutten, toppen en weer"); show(96);
      try{ await Promise.race([fetch(`${window.PP_STORE === "ios" || window.PP_STORE === "android" ? (window.PP_CONFIG?.site || "") : ""}data/h${String(row[8]).padStart(3, "0")}.json?${DATA_V}`), new Promise(r => setTimeout(r, 6000))]); }catch(e){}
      if(ctl.aborted) return;
      try{ localStorage.setItem("pp-dl-" + row[0], JSON.stringify({v:1, t:Date.now(), n:tiles.length, b:bytes})); }catch(e){}
      show(100); $("dlStep").innerHTML = `${I("check")}${tr("Klaar")} · ${fmtMB(bytes)} MB`; g.querySelector(".dl-card").classList.add("ok"); $("dlBack").remove();
      buzz("success"); setTimeout(() => close(true), 650);
    };
    const wire = () => {
      $("dlBack").onclick = () => { close(false); if(!S.area) openPicker(); };
      g.querySelectorAll("[data-go]").forEach(b => b.onclick = () => { close(false); openArea(b.dataset.go); });
    };
    document.body.appendChild(g); intro();
  });
}
// opnieuw downloaden vanuit het lagenmenu of Plannen (het gebied staat al open)
async function downloadArea(btn, A = S.area){
  if(!A) return;
  const tiles = areaTiles(A.bounds); btn.disabled = true;
  const {bytes, fails} = await fetchTiles(tiles, d => btn.innerHTML = `${I("down")}${tr("Downloaden…")} ${Math.round(d / tiles.length * 100)}%`);
  btn.disabled = false;
  // mislukt (geen bereik): niet "Klaar" melden en de oude download laten staan
  if(fails > tiles.length * .1){ btn.innerHTML = `${I("warn")}${tr("Niet gelukt, tik om het opnieuw te proberen")}`; toast(fails >= tiles.length ? "Downloaden is niet gelukt. Controleer je verbinding." : "Een deel van de kaart is niet gedownload. Probeer het opnieuw met een betere verbinding.", 4500); return; }
  btn.innerHTML = `${I("check")}${tr("Klaar")} · ${fmtMB(bytes)} MB`;
  try{ localStorage.setItem("pp-dl-" + A.id, JSON.stringify({v:1, t:Date.now(), n:tiles.length, b:bytes})); }catch(e){}
  buzz("success"); toast(`${A.row[1]}: ${tiles.length} ${tr("kaarttegels bewaard voor offline.")}`, 3500);
}

// ================= structuur: terugnavigatie, links naar elk scherm, Plannen, acties, lagenchips =================
// ---- detailvensters onthouden waar je vandaan kwam (terugpijl) ----
const dHist = [];
function detailGo(fn, back){
  if(!back) dHist.push(fn); if(dHist.length > 12) dHist.shift();
  fn();
  const el = $("detail"); if(!el || el.hidden) return;
  el.querySelector(".det-back")?.remove();
  if(dHist.length > 1){ const b = document.createElement("button"); b.type = "button"; b.className = "det-back"; b.setAttribute("aria-label", tr("Terug"));
    b.innerHTML = `${I("chev")}<span>${tr("Terug")}</span>`; b.onclick = () => { dHist.pop(); detailGo(dHist[dHist.length - 1], true); buzz("select"); };
    el.prepend(b); }
}
new MutationObserver(() => { const el = $("detail"); if(el && el.hidden && dHist.length) dHist.length = 0; })
  .observe(document.body, {subtree:true, attributes:true, attributeFilter:["hidden"]});
// terug: het bovenste venster sluiten (Android-terugknop, Escape)
function navBack(){
  const top = [".wrapped", ".card-modal", ".cam-full", "#proDlg", ".onb"].map(q => document.querySelector(q)).find(Boolean);
  if(top){ top.querySelector(".wr-x,[data-close],#proClose,.onb-skip")?.click() || top.remove(); return true; }
  const det = $("detail"); if(det && !det.hidden){ if(dHist.length > 1){ dHist.pop(); detailGo(dHist[dHist.length - 1], true); } else det.hidden = true; return true; }
  for(const id of ["sos", "layerMenu", "menu", "status", "picker", "diary"]){ const el = $(id); if(el && !el.hidden){ id === "menu" ? closeMenu() : id === "picker" ? closePicker() : el.hidden = true; return true; } }
  if(TAB !== "map"){ setTab("map"); return true; }
  if(S.draw){ stopDraw?.(); return true; }
  return false;
}
document.addEventListener("keydown", e => { if(e.key === "Escape" && document.querySelector(".wrapped,.card-modal,.cam-full,#detail:not([hidden])")) navBack(); });
(() => { const cap = window.Capacitor; if(!cap?.isNativePlatform?.() || !cap.registerPlugin) return;
  try{ const App = cap.registerPlugin("App"); App.addListener("backButton", () => { if(!navBack()) App.minimizeApp?.(); }); }catch(e){} })();
// ---- links naar elk scherm: #vandaag, #plannen, #groep, #ik, #kaart, #piste/<nr>, #dag/<jjjjmmdd> (ook skipilot://open/...) ----
const ROUTES = {kaart:"map", vandaag:"today", plannen:"plan", groep:"group", ik:"me"};
function routeHash(){
  const h = decodeURIComponent(location.hash.slice(1)), [a, b] = h.split("/");
  if(ROUTES[a]){ setTab(ROUTES[a]); clearHash(); return true; }
  if(a === "piste" && S.area && S.area.edges[+b]){ setTab("map"); openDetail(+b); clearHash(); return true; }
  if(a === "dag" && /^\d{8}$/.test(b || "")){ D.view = b === todayKey() ? null : b; openDiary(); clearHash(); return true; }
  if(a === "reis"){ openTrip(); clearHash(); return true; }
  if(a === "gebied" && b && S.index.some(r => r[0] === b)){ clearHash(); (S.area?.id === b ? Promise.resolve() : openArea(b)).then(() => setTab("today")); return true; }
  return false;
}
const clearHash = () => { try{ history.replaceState(null, "", "#" + (S.area?.id || "")); }catch(e){} };
addEventListener("hashchange", e => { if(routeHash()) e.stopImmediatePropagation(); }, true);
setTimeout(() => { if(location.hash.length > 1) routeHash(); }, 2500);
// ---- meldingen openen het juiste scherm ----
(() => { const cap = window.Capacitor; if(!cap?.isNativePlatform?.() || !cap.registerPlugin) return;
  try{ cap.registerPlugin("LocalNotifications").addListener("localNotificationActionPerformed", ev => { const u = ev?.notification?.extra?.url; if(u) setTimeout(() => { location.hash = u; }, 300); }); }catch(e){} })();
// ---- Plannen: alles om vooruit te kijken op één plek ----
function openPlan(){ $("plan").hidden = false; renderPlan(); }
function renderPlan(){
  const box = $("plan"), A = S.area, t = tripGet();
  const tile = (id, ic, title, sub, col) => `<button type="button" class="plan-tile" id="${id}"><span class="pt-ic" style="background:${col}">${I(ic)}</span><b>${tr(title)}</b><small>${tr(sub)}</small></button>`;
  const favRows = FAVS.map(id => S.index.find(r => r[0] === id)).filter(Boolean).slice(0, 8);
  box.innerHTML = dashHead(tr("Vooruitkijken"), "Plannen", "plClose")
    + (t && dayDiff(t.to) >= 0 ? tripCard().replace('class="trip-card dc"', 'class="trip-card dc big"') : `<button type="button" class="trip-add dc big" id="tripOpen">${I("calendar")}<span><b>${tr("Plan je skivakantie")}</b><small>${tr("Aftellen, weer, paklijst en route")}</small></span>${I("chev")}</button>`)
    + `<div class="plan-grid">
        ${tile("plCompare", "swap", "Vergelijken", "Gebieden naast elkaar", "linear-gradient(135deg,#1F9D57,#0F8B8D)")}
        ${tile("plArea", "search", "Skigebied kiezen", A ? A.row[1] : "2494 gebieden", "linear-gradient(135deg,#5E6E80,#2B3A4B)")}
        ${tile("plOffline", "down", "Offline", "Gebied op je telefoon", "linear-gradient(135deg,#0F4C86,#2B7FC4)")}
      </div>`
    + (() => { const l = downloadedList(), tot = l.reduce((t, d) => t + (d.b || 0), 0);
        return `<section class="dc" id="plDl" hidden><p class="label">${I("down")}${tr("Gedownloade gebieden")}${tot ? ` · ${fmtMB(tot)} MB` : ""}</p>${l.length
          ? `<div class="fav-list">${l.map(d => `<button type="button" class="fav-row" data-area="${d.id}"><span class="cc">${flagOf(d.row[2])}</span><b>${esc(d.row[1])}</b><small>${d.b ? fmtMB(d.b) + " MB · " : ""}${new Date(d.t).toLocaleDateString(LOCALE, {day:"numeric", month:"short"})}</small>${I("chev")}</button>`).join("")}</div>`
          : `<p class="m-hint">${tr("Nog geen gebieden gedownload. Kies een skigebied om het te downloaden.")}</p>`}</section>`; })()
    + (favRows.length ? `<section class="dc"><p class="label">${I("star")}${tr("Je favorieten")}</p><div class="fav-list">${favRows.map(r => `<button type="button" class="fav-row" data-area="${r[0]}"><span class="cc">${flagOf(r[2])}</span><b>${esc(r[1])}</b><small>${r[6]} km · ${r[10] ?? "?"} m</small>${I("chev")}</button>`).join("")}</div></section>`
      : `<section class="dc fav-empty"><div class="empty-ill">${ART("favs")}</div><p class="m-hint">${tr("Zet skigebieden bij je favorieten (ster) om ze hier snel te openen en te vergelijken.")}</p></section>`);
  $("plClose").onclick = () => box.hidden = true;
  $("tripOpen")?.addEventListener("click", openTrip);
  $("plCompare").onclick = () => { if(!S.area){ toast(tr("Kies eerst een skigebied.")); return; } openCompare(); };
  $("plArea").onclick = () => { box.hidden = true; openPicker(); };
  $("plOffline").onclick = () => { const sec = $("plDl"); sec.hidden = !sec.hidden; if(!sec.hidden) sec.scrollIntoView({block:"nearest", behavior:"smooth"}); };
  box.querySelectorAll("[data-area]").forEach(b => b.onclick = () => { box.hidden = true; openArea(b.dataset.area); setTab("map"); });
}
// ---- acties in de zoekbalk: "begin skidag", "steilheid", "reisplanner", "niveau"… ----
function actionList(){
  const L = (id, ic, t, fn, where) => ({id, ic, t, fn, where});
  const layer = id => () => { const c = $(id); c.checked = !c.checked; c.dispatchEvent(new Event("change")); syncLayerChips(); };
  return [
    D.rec ? L("rs", "stop", "Stop skidag", stopRec, "Skidagboek") : L("rb", "rec", "Begin skidag", startRec, "Skidagboek"),
    L("val", "down", "Naar het dal", () => runAction("valley"), "Navigatie"),
    L("home", "bed", "Naar mijn hotel of auto", () => runAction("home"), "Navigatie"),
    L("hut", "food", "Naar de dichtstbijzijnde hut", () => runAction("hut"), "Navigatie"),
    L("sos", "alert", "SOS en noodnummers", () => $("sosBtn")?.click(), "Veiligheid"),
    L("slope", "warn", "Steilheidskaart", layer("slopeToggle"), "Kaartlagen"),
    L("sun", "sun", "Zon en schaduw", layer("sunToggle"), "Kaartlagen"),
    L("heat", "star", "Mijn sporen (heatmap)", layer("heatToggle"), "Kaartlagen"),
    L("3d", "layers", "3D-kaart", () => $("threeBtn")?.click(), "Kaart"),
    L("trip", "calendar", "Reisplanner", openTrip, "Plannen"),
    L("cmp", "swap", "Gebieden vergelijken", openCompare, "Plannen"),
    L("day", "sun", "Dagroute van vandaag", dayRoute, "Plannen"),
    L("diary", "book", "Skidagboek", openDiary, "Ik"),
    L("wrap", "star", "Jouw seizoen in beeld", openWrapped, "Ik"),
    L("lost", "user", "Kind kwijt-kaart", openLostCard, "Gezin"),
    L("grp", "group", "Groep", () => setTab("group"), "Groep"),
    L("lvl", "ski", "Niveau en voorkeuren", () => openMenuAt("level"), "Instellingen"),
    L("voice", "sound", "Stem en navigatie", () => openMenuAt("voice"), "Instellingen"),
    L("theme", "moon", "Thema en taal", () => openMenuAt("themeSeg"), "Instellingen"),
    L("notif", "alert", "Meldingen en Gezondheid", () => openMenuAt("snowAlert"), "Instellingen"),
    ...(proLive() ? [L("pro", "star", "Skipilot Pro", () => openPro(), "Pro")] : []),
  ];
}
function actionHits(q){
  if(q.length < 2) return [];
  return actionList().filter(a => norm(tr(a.t) + " " + a.t + " " + tr(a.where)).includes(q)).slice(0, 5);
}
// wissen vraagt om een tweede tik (dezelfde manier als bij een skidag)
function tapTwice(b, msg){ if(b.dataset.sure === "1") return true; b.dataset.sure = "1"; b.style.color = "var(--danger)"; toast(msg); setTimeout(() => { b.dataset.sure = ""; b.style.color = ""; }, 4000); return false; }
const liftTimes = () => openMenuAt("liftClose");   // de lifttijden zijn een eigen instelling, geen gegeven van het skigebied
function openMenuAt(id){
  setTab("map"); openMenu();
  setTimeout(() => { const el = $(id) || document.querySelector(`#${id}`); const sec = el?.closest(".m-sec") || el; if(!sec) return;
    if(sec.classList.contains("m-sec")) menuOpenSec(sec, true);
    sec.scrollIntoView({block:"start", behavior:calm() ? "auto" : "smooth"}); sec.classList.remove("flash"); void sec.offsetWidth; sec.classList.add("flash"); }, 250);
}
// zoeken in de instellingen
// Instellingen als overzicht: elke sectie is een rij die openklapt; er staat er hooguit één open, zodat het geen lijst van vier schermen is.
function menuOpenSec(sec, on){
  document.querySelectorAll("#menu .m-sec").forEach(s => { const o = s === sec && on; s.classList.toggle("open", o); s.querySelector("h3")?.setAttribute("aria-expanded", String(o)); });
}
document.querySelectorAll("#menu .m-sec > h3").forEach(h => { h.tabIndex = 0; h.setAttribute("role", "button"); h.setAttribute("aria-expanded", "false");
  const go = () => { const sec = h.parentElement, on = !sec.classList.contains("open"); buzz("select"); menuOpenSec(sec, on); if(on) setTimeout(() => sec.scrollIntoView({block:"nearest", behavior:calm() ? "auto" : "smooth"}), 60); };
  h.addEventListener("click", go); h.addEventListener("keydown", e => { if(e.key === "Enter" || e.key === " "){ e.preventDefault(); go(); } }); });
function menuFilter(q){
  q = norm(q.trim()); $("menu").classList.toggle("searching", !!q);
  document.querySelectorAll("#menu .m-sec").forEach(sec => {
    if(!q){ sec.style.display = ""; sec.querySelectorAll(".switch,.seg,label,.btn").forEach(x => x.classList.remove("m-hit")); return; }
    const hit = norm(sec.textContent).includes(q); sec.style.display = hit ? "" : "none";
  });
}
// ---- lagenchips op de kaart: in één tik aan of uit ----
const LAYER_CHIPS = [["slopeToggle", "warn", "Steilheid"], ["sunToggle", "sun", "Zon"], ["heatToggle", "star", "Heatmap"], ["colChip", "check", "Gereden"], ["nightToggle2", "moon", "Avond"]];
function syncLayerChips(){
  const box = $("layerChips"); if(!box) return;
  box.hidden = !S.area;
  // Avond alleen als het aan staat (de schakelaar zit in het lagenmenu); zo past de rij op een telefoon
  // alleen de lagen die aan staan krijgen een knop (om ze snel uit te zetten); aanzetten doe je in het lagenmenu
  const isOn = id => id === "colChip" ? !!S.colOn : id === "nightToggle2" ? !!S.night : !!$(id)?.checked;
  box.innerHTML = LAYER_CHIPS.filter(([id]) => isOn(id)).map(([id, ic, t]) =>
    `<button type="button" class="lchip" data-lc="${id}" aria-pressed="true">${I(ic)}${tr(t)}<span class="x">${I("close")}</span></button>`).join("");
  box.hidden = !S.area || !box.children.length;
  const ct = $("colToggle"); if(ct) ct.checked = !!S.colOn;
  box.querySelectorAll("[data-lc]").forEach(b => b.onclick = () => { const id = b.dataset.lc; buzz("select");
    if(id === "colChip"){ showCollected(!S.colOn); syncLayerChips(); return; }
    const c = $(id); c.checked = !c.checked; c.dispatchEvent(new Event("change")); setTimeout(syncLayerChips, 50); });
  requestAnimationFrame(() => box.classList.toggle("more", box.scrollWidth > box.clientWidth + 2));
}
["slopeToggle", "sunToggle", "heatToggle", "nightToggle2", "nightToggle"].forEach(id => $(id)?.addEventListener("change", () => setTimeout(syncLayerChips, 50)));
// ---- nieuw in Skipilot: één keer een korte rondleiding na de update ----
function whatsNew(){
  if(FIRST_RUN){ try{ localStorage.setItem("pp-new-2", "1"); }catch(e){} return; }
  if(localStorage.getItem("pp-new-2")) return;
  onboarding({key:"pp-new-2", label:tr("Nieuw in Skipilot"), slides:[
    ["warn", "Steilheidskaart", "Zie in één oogopslag hoe steil een helling is. Zet hem aan met de chip Steilheid op de kaart."],
    ["sun", "Zon en schaduw met een tijdschuif", "Kies een tijd en zie welke pistes dan in de zon liggen."],
    ["calendar", "Plannen", "Reisplanner met aftellen, paklijst en weer, gebieden vergelijken en de dagroute op één plek."],
    ["play", "Je skidag als video", "Bekijk je dag in 3D en deel hem als video op Instagram of TikTok."]]});
}
setTimeout(whatsNew, 3500);
// ---- slimme tips: hooguit één per dag, elke tip maar één keer ----
function tipOnce(key, text){
  try{ if(localStorage.getItem("pp-tip-" + key) || localStorage.getItem("pp-tipday") === todayKey()) return;
    localStorage.setItem("pp-tip-" + key, "1"); localStorage.setItem("pp-tipday", todayKey()); }catch(e){ return; }
  setTimeout(() => toast(`${tr("Tip")}: ${tr(text)}`, 5000), 900);
}
function openDetail(...a){ detailGo(() => _openDetail(...a)); }
function openCompare(...a){ detailGo(() => _openCompare(...a)); }
function openTrip(...a){ detailGo(() => _openTrip(...a)); }
function openLostCard(...a){ detailGo(() => _openLostCard(...a)); }
// seizoensdoel in kilometers
const GOALS = [100, 200, 300, 500, 1000];
function goalKm(){ return +(localStorage.getItem("pp-goal") || 0); }
function goalCheck(totKm, season){
  const g = goalKm(); if(!g || totKm < g) return;
  const key = season + ":" + g; if(localStorage.getItem("pp-goal-done") === key) return;
  localStorage.setItem("pp-goal-done", key); buzz("success"); confetti(90); toast(`${tr("Doel gehaald")}: ${g} km!`, 3500);
}
// weer op de bovenste kaart: vallende sneeuw, zonnegloed of wind, en lichte parallax bij het kantelen
let heroFx = 0;
function heroWeather(box){
  cancelAnimationFrame(heroFx);
  const hero = box.querySelector(".hero"); if(!hero || !S.wx || calm()) return;
  const code = S.wx.c.weather_code, snow = [71, 73, 75, 77, 85, 86].includes(code), sun = code <= 1, wind = S.wx.c.wind_speed_10m >= 35;
  hero.classList.toggle("sunny", sun); hero.classList.toggle("windy", wind); hero.classList.toggle("cloudy", [2, 3, 45, 48].includes(code));
  if(!snow) return;
  const c = document.createElement("canvas"); c.className = "hero-snow"; hero.appendChild(c);
  const dpr = Math.min(2, devicePixelRatio || 1), W = hero.clientWidth, H = hero.clientHeight; c.width = W * dpr; c.height = H * dpr; const x = c.getContext("2d"); x.scale(dpr, dpr);
  const F = Array.from({length:40}, () => ({x:Math.random() * W, y:Math.random() * H, r:.8 + Math.random() * 2.2, v:.3 + Math.random() * .8, d:Math.random() * 6}));
  const step = () => { if(!c.isConnected) return; x.clearRect(0, 0, W, H); x.fillStyle = "rgba(255,255,255,.9)";
    for(const f of F){ f.y += f.v; f.d += .02; f.x += Math.sin(f.d) * .4; if(f.y > H) { f.y = -4; f.x = Math.random() * W; } x.beginPath(); x.arc(f.x, f.y, f.r, 0, 7); x.fill(); }
    heroFx = requestAnimationFrame(step); };
  step();
}
addEventListener("deviceorientation", e => { if(e.gamma == null) return; const h = document.querySelector(".hero"); if(!h) return;
  h.style.setProperty("--px", `${Math.max(-1, Math.min(1, e.gamma / 30)) * 8}px`); h.style.setProperty("--py", `${Math.max(-1, Math.min(1, (e.beta - 45) / 40)) * 5}px`); }, {passive:true});
// SOS: één seconde vasthouden om te bellen (zo bel je niet per ongeluk)
document.querySelectorAll("#sos .call").forEach(a => {
  let t = 0, ok = false;
  a.addEventListener("click", e => { if(!ok){ e.preventDefault(); if(!a.classList.contains("holding")) toast("Houd de knop even vast om te bellen."); } ok = false; });
  const start = () => { a.classList.add("holding"); buzz(); t = setTimeout(() => { ok = true; a.classList.remove("holding"); buzz("success"); location.href = a.href; }, 900); };
  const stop = () => { clearTimeout(t); a.classList.remove("holding"); };
  a.addEventListener("pointerdown", start); ["pointerup", "pointerleave", "pointercancel"].forEach(ev => a.addEventListener(ev, stop));
  a.addEventListener("contextmenu", e => e.preventDefault());
});
// kopiëren: de knop wordt even een vinkje
document.addEventListener("click", e => { const b = e.target.closest("#sosCopy,#gCopy,.copy-btn"); if(!b) return;
  b.classList.add("copied"); setTimeout(() => b.classList.remove("copied"), 1400); });
// favorietenster: kleine deeltjes
document.addEventListener("click", e => { const b = e.target.closest(".fav"); if(!b || calm()) return;
  setTimeout(() => { if(!b.classList.contains("on")) return; b.classList.add("pop"); setTimeout(() => b.classList.remove("pop"), 600); }, 0); });

// ---- offline: een rustige banner bovenin ----
function netState(){
  let b = document.querySelector(".net-banner");
  if(navigator.onLine){ if(b){ b.classList.add("out"); setTimeout(() => b.remove(), 350); } return; }
  if(b) return;
  b = document.createElement("div"); b.className = "net-banner"; b.setAttribute("role", "status");
  b.innerHTML = `${I("cloud")}<span>Je bent offline. Bewaarde kaarten en routes werken gewoon.</span>`;
  document.body.appendChild(b);
}
addEventListener("online", () => { netState(); toast("Weer online."); if(S.area && (!S.wx || S.wx.area !== S.area.id)) loadWeather(); });
addEventListener("offline", netState); setTimeout(netState, 1500);
// selectietrilling bij schakelaars, segmenten en chips
document.addEventListener("change", e => { if(e.target.closest(".switch")) buzz("select"); });
document.addEventListener("click", e => { if(e.target.closest(".seg button,.chip,.layer-card")) buzz("select"); });

// ---- vensters omlaag wegvegen vanaf de kop, en grote titels die bij het scrollen inklappen ----
function swipeDismiss(el){
  if(!el) return;
  let y0 = null, lastY = 0, lastT = 0, vel = 0, dy = 0;
  el.addEventListener("pointerdown", e => {
    if(!e.target.closest(".picker-head,.dash-head,.menu-head,.sos-head") || e.target.closest("button,a,input")) return;
    if(el.scrollTop > 4) return;
    y0 = lastY = e.clientY; lastT = performance.now(); vel = 0; dy = 0; el.style.transition = "none";
  });
  el.addEventListener("pointermove", e => {
    if(y0 == null) return; dy = e.clientY - y0;
    const now = performance.now(); if(now > lastT){ vel = .7 * vel + .3 * (e.clientY - lastY) / (now - lastT); lastY = e.clientY; lastT = now; }
    el.style.transform = `translateY(${dy > 0 ? dy : dy * .2}px)`; el.style.opacity = String(Math.max(.6, 1 - Math.max(0, dy) / 900));
  });
  const end = () => {
    if(y0 == null) return; y0 = null;
    el.style.transition = "transform .4s var(--spring),opacity .3s";
    if(dy > 120 || vel > .7){ buzz("select"); el.style.transform = "translateY(100%)"; el.style.opacity = "0";
      setTimeout(() => { el.style.transition = "none"; el.style.transform = ""; el.style.opacity = ""; HIDDEN.set.call(el, true); el.hidden = true; requestAnimationFrame(() => el.style.transition = ""); }, 320); }
    else { el.style.transform = ""; el.style.opacity = ""; setTimeout(() => el.style.transition = "", 420); }
  };
  el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
  // grote titel klapt in tot een compacte kop met matglas
  el.addEventListener("scroll", () => el.classList.toggle("scrolled", el.scrollTop > 36), {passive:true});
}
["today", "me", "plan", "group", "diary", "menu", "status", "picker", "sos"].forEach(id => swipeDismiss($(id)));

// ================= menu en instellingen =================
// testgereedschap alleen tonen als het aan staat (zie het versienummer in het menu)
const debugOn = () => { try{ return localStorage.getItem("pp-debug") === "1"; }catch(e){ return false; } };
function debugRows(){ const on = debugOn(); const pr = $("perfToggle")?.closest("label"); if(pr) pr.hidden = !on; const ad = $("adState"); if(ad) ad.hidden = !on || !ad.textContent; }
// ================= hapermeter (Menu › App › Prestaties tonen) =================
// Telt beelden die te lang duurden en onthoudt wat de app toen deed, zodat een hapering op een echte telefoon terug te vinden is.
const PERF = {on:false, log:[], spans:[], act:"", actT:0};
const PERF_FNS = ["dayRoute", "openArea", "update", "renderResult", "renderToday", "renderMe", "renderPlan", "renderGroup", "renderAreas", "renderDiary", "renderStatus", "renderWeather",
  "drawPistes", "drawNumbers", "drawHuts", "drawPeaks", "drawSun", "drawHeat", "drawArrows", "fitRoute", "fitArea", "planLunch", "computePath", "defaultRoute", "onPos", "apply3d", "openDetail",
  "mapSettled", "setTab", "openPicker", "openTrip", "openCompare", "renderSeason", "renderBadges", "loadWeather", "buildSteps", "toggleFollow", "navTick", "applyBase", "showCollected", "ensureDetail"];
function perfStart(){
  if(PERF.on) return; PERF.on = true;
  for(const n of PERF_FNS){ const f = window[n]; if(typeof f !== "function" || f._p) continue;
    const w = function(...a){ const t = performance.now(); try{ return f.apply(this, a); } finally{ const d = performance.now() - t; if(d > 24) PERF.spans.push([n, d, t]); } };
    w._p = 1; try{ window[n] = w; }catch(e){} }
  addEventListener("pointerdown", e => { const t = e.target.closest?.("button,a,label,[id]"); PERF.act = t ? (t.id ? "#" + t.id : (t.textContent || "").trim().slice(0, 24)) : "kaart"; PERF.actT = performance.now(); }, true);
  const el = document.createElement("button"); el.type = "button"; el.id = "perfBox"; el.className = "perf-box"; el.setAttribute("aria-label", "Prestaties"); document.body.appendChild(el);
  el.onclick = async () => { const txt = perfReport(); try{ await navigator.clipboard.writeText(txt); toast(tr("Lijst met haperingen gekopieerd."), 2500); }catch(e){ try{ await navigator.share({text:txt}); }catch(e2){ prompt("Haperingen", txt); } } };
  let last = performance.now(), t0 = last, frames = 0, skip = true;
  document.addEventListener("visibilitychange", () => { skip = true; });
  const tick = t => {
    if(!PERF.on){ el.remove(); return; }
    const d = t - last; last = t; frames++;
    if(skip) skip = false;
    else if(d > 90 && d < 8000){
      const sp = PERF.spans.filter(s => s[2] >= t - d - 20).sort((x, y) => y[1] - x[1]).slice(0, 3).map(s => `${s[0]} ${Math.round(s[1])}`);
      const act = t - PERF.actT < 1500 + d ? PERF.act : "";
      PERF.log.push({at:new Date().toTimeString().slice(0, 8), ms:Math.round(d), what:sp.join(", ") || "tekenen", act, tab:typeof TAB !== "undefined" ? TAB : "", d3:M3.mode || ""});
      if(PERF.log.length > 40) PERF.log.shift();
    }
    PERF.spans = PERF.spans.filter(s => s[2] > t - 3000);
    if(t - t0 >= 1000){ const fps = Math.round(frames * 1000 / (t - t0)); el.textContent = `${fps} · ${PERF.log.length}`; el.classList.toggle("bad", fps < 40); frames = 0; t0 = t; }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
function perfReport(){
  const A = S.area;
  return [`Skipilot ${APP_VERSION} · ${light() ? "licht" : "vol"}${POWER.lite ? " (iOS energiebesparing)" : ""} · ${window.PP_STORE || "web"} · ${innerWidth}x${innerHeight}@${devicePixelRatio} · ${A ? A.row[1] : "geen gebied"} · ${LANG}`,
    ...PERF.log.map(x => `${x.at}  ${String(x.ms).padStart(5)} ms  ${x.what}${x.act ? "  ← " + x.act : ""}  [${x.tab}${x.d3 ? "/3D" : ""}]`)].join("\n") || "Geen haperingen gemeten.";
}
$("perfToggle").checked = localStorage.getItem("pp-perf") === "1";
$("perfToggle").onchange = e => { try{ localStorage.setItem("pp-perf", e.target.checked ? "1" : "0"); }catch(x){} if(e.target.checked) perfStart(); else PERF.on = false; };
if($("perfToggle").checked) setTimeout(perfStart, 0);

const APP_VERSION = "1.1.0";
function applyTheme(){
  // standaard licht: de ijsblauwe huisstijl (in het menu kun je automatisch of donker kiezen)
  let t = "light"; try{ t = localStorage.getItem("pp-theme") || "light"; }catch(e){}
  if(t === "auto") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = t;
  document.querySelectorAll("#themeSeg button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.v === t)));
  // de winterkaart is in de donkere stand gedempt: opnieuw tekenen als de stand wisselt
  const dk = darkMap(); if(applyTheme.dk !== undefined && applyTheme.dk !== dk){ try{ baseLayers.winter.redraw(); }catch(e){} document.body.classList.toggle("map-dark", dk); }
  applyTheme.dk = dk; document.body?.classList.toggle("map-dark", dk);
}
function darkMap(){ const t = document.documentElement.dataset.theme; return t === "dark" || (!t && matchMedia("(prefers-color-scheme:dark)").matches); }
window.ppDarkMap = darkMap;
try{ matchMedia("(prefers-color-scheme:dark)").addEventListener("change", () => applyTheme()); }catch(e){}
applyTheme();
document.querySelectorAll("#themeSeg button").forEach(b => b.onclick = () => { try{ localStorage.setItem("pp-theme", b.dataset.v); }catch(e){} applyTheme(); });
function syncMenu(){
  document.querySelectorAll("#pace button").forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.v === S.pace)));
  $("navAwake").checked = S.navAwake; $("speedoToggle").checked = S.speedo; $("watchTap").checked = S.watchTap; $("watchPre").checked = WATCH.pre; $("watchStrong").checked = WATCH.strong; $("watchBg").checked = WATCH.bg; $("watchRow").hidden = window.PP_STORE !== "ios"; $("noDrag").checked = S.noDrag; $("noMogul").checked = S.noMogul; $("sunny").checked = S.sunny; $("nightToggle").checked = S.night;
  $("setName").value = G.name || "";
  $("menuVer").textContent = `Versie ${APP_VERSION} · ${S.index.length.toLocaleString(LOCALE)} skigebieden`;
  // Testgereedschap (status van de advertenties, hapermeter) staat niet in het menu van gebruikers: zeven keer tikken op het versienummer zet het aan of uit.
  let verTaps = 0, verT = 0;
  $("menuVer").onclick = () => { clearTimeout(verT); verT = setTimeout(() => verTaps = 0, 1500);
    if(++verTaps < 7) return; verTaps = 0; const on = localStorage.getItem("pp-debug") !== "1";
    try{ localStorage.setItem("pp-debug", on ? "1" : "0"); }catch(e){} debugRows(); toast(on ? "Testgereedschap staat aan." : "Testgereedschap staat uit."); };
  debugRows();
  renderStorage(); renderInstall();
}
async function renderStorage(){
  let routes = 0, days = 0;
  try{ for(let i = 0; i < localStorage.length; i++){ const k = localStorage.key(i) || "";
    if(k.startsWith("pp-routes:")) routes += (JSON.parse(localStorage.getItem(k) || "[]")).length;
    if(k.startsWith("pp-day:")) days++; } }catch(e){}
  let used = "";
  try{ const est = await navigator.storage?.estimate?.(); if(est?.usage) used = `${(est.usage/1048576).toFixed(0)} MB in gebruik · `; }catch(e){}
  $("storageInfo").textContent = `${used}${routes} bewaarde ${routes === 1 ? "route" : "routes"} · ${days} ${days === 1 ? "skidag" : "skidagen"} in het dagboek`;
}
// wissen gaat in twee tikken: eerst vragen, dan doen
document.querySelectorAll("[data-clear]").forEach(b => b.onclick = async () => {
  if(!b.classList.contains("sure")){
    document.querySelectorAll("[data-clear].sure").forEach(x => { x.classList.remove("sure"); x.textContent = x.dataset.label; });
    b.dataset.label = b.textContent; b.classList.add("sure"); b.textContent = "Tik nogmaals om te wissen"; return;
  }
  const what = b.dataset.clear;
  const drop = pre => { try{ for(let i = localStorage.length - 1; i >= 0; i--){ const k = localStorage.key(i); if(k?.startsWith(pre)) localStorage.removeItem(k); } }catch(e){} };
  if(what === "routes"){ drop("pp-routes:"); toast("Je bewaarde routes zijn gewist."); }
  if(what === "diary"){ D.rec = false; dSaveSettings(); keepAwake(); trackOn(false); navNative("trackDone", {n:-1}); drop("pp-day:"); D.day = null; D.view = null; drawTrack(); diaryLive(); toast("Je skidagboek is gewist."); }
  if(what === "offline"){ try{ for(const k of await caches.keys()) if(k.startsWith("tiles") || k.startsWith("data")) await caches.delete(k); }catch(e){} drop("pp-huts"); drop("pp-wx:"); drop("pp-dl-"); await PPterrain.clear?.(); toast(tr("Gedownloade gebieden gewist. Je downloadt een gebied opnieuw zodra je het opent.")); }
  if(what === "all"){
    try{ localStorage.clear(); }catch(e){}
    try{ for(const k of await caches.keys()) await caches.delete(k); }catch(e){}
    try{ for(const r of await navigator.serviceWorker.getRegistrations()) await r.unregister(); }catch(e){}
    location.replace(location.pathname); return;
  }
  b.classList.remove("sure"); b.textContent = b.dataset.label; renderStorage();
});
// installeren als app
let installEvt = null;
window.addEventListener("beforeinstallprompt", e => { e.preventDefault(); installEvt = e; if(!$("menu").hidden) renderInstall(); });
window.addEventListener("appinstalled", () => { installEvt = null; toast("Skipilot staat nu tussen je apps."); renderInstall(); });
function renderInstall(){
  const standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone || window.PP_STORE !== "web";
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent);
  const card = (txt, btn) => `<div class="install-card"><img src="icons/logo.svg" alt="" width="44" height="44"><div>${txt}</div>${btn || ""}</div>`;
  $("installBox").innerHTML = standalone ? card(`<b>Geïnstalleerd</b>Je gebruikt Skipilot als app.`)
    : installEvt ? card(`<b>Installeer als app</b>Met een eigen icoon, schermvullend en offline.`, `<button type="button" class="btn primary" id="installBtn">Installeren</button>`)
    : ios ? card(`<b>Op je beginscherm zetten</b>Tik in Safari op het deel-icoon en kies <b style="display:inline">Zet op beginscherm</b>.`)
    : card(`<b>Op je beginscherm zetten</b>Open het browsermenu (⋮) en kies <b style="display:inline">App installeren</b> of <b style="display:inline">Toevoegen aan startscherm</b>.`);
  $("installBtn")?.addEventListener("click", async () => { if(!installEvt) return; installEvt.prompt(); try{ await installEvt.userChoice; }catch(e){} installEvt = null; renderInstall(); });
}
function openMenu(){ $("menu").hidden = false; tabPaint(); syncMenu(); fillAds("menu"); }
$("menuSearch").oninput = e => menuFilter(e.target.value);
function closeMenu(){ setTimeout(tabPaint, 0); $("menuSearch").value = ""; menuFilter(""); $("menu").hidden = true; document.querySelectorAll("[data-clear].sure").forEach(x => { x.classList.remove("sure"); x.textContent = x.dataset.label; }); }
$("menuBtn").onclick = openMenu;
$("menuClose").onclick = closeMenu;
document.addEventListener("keydown", e => { if(e.key === "Escape" && !$("menu").hidden) closeMenu(); });
$("menuLayers").onclick = e => { e.stopPropagation(); closeMenu(); $("layerMenu").hidden = false; renderOffline(); };
document.querySelectorAll("#pace button").forEach(b => b.onclick = () => { S.pace = +b.dataset.v; syncMenu(); update(); });
$("navAwake").onchange = e => { S.navAwake = e.target.checked; save(); keepAwake(); };
$("saverToggle").checked = !!S.saver; applySaver();
$("saverToggle").onchange = e => { S.saver = e.target.checked; save(); applySaver(); toast(tr(S.saver ? "Batterij sparen staat aan." : "Batterij sparen staat uit."), 2500); };
$("speedoToggle").onchange = e => { S.speedo = e.target.checked; save(); renderSpeedo(); };
$("noDrag").onchange = e => { S.noDrag = e.target.checked; save(); update(); };
$("watchTap").onchange = e => { S.watchTap = e.target.checked; save(); liveSig = null; navLive(); };
$("watchPre").onchange = e => { WATCH.pre = e.target.checked; watchSave(); liveSig = null; navLive(); };
$("watchStrong").onchange = e => { WATCH.strong = e.target.checked; watchSave(); liveSig = null; navLive(); };
$("watchBg").onchange = e => { WATCH.bg = e.target.checked; watchSave(); liveSig = null; navLive(); };
// een signaal laten voelen op de Watch, om de code te leren
document.querySelectorAll(".watch-try [data-wt]").forEach(b => b.onclick = async () => {
  const r = await navNative("watch", {test:b.dataset.wt});
  toast(r?.sent ? "Kijk en voel op je Watch." : "Je Watch is niet bereikbaar. Open Skipilot op je Watch en probeer het opnieuw.", 3500);
});
$("noMogul").onchange = e => { S.noMogul = e.target.checked; save(); update(); };
$("sunny").onchange = e => { if(e.target.checked && !requirePro("sun")){ e.target.checked = false; return; } S.sunny = e.target.checked; save(); update(); };
$("sunToggle").onchange = e => { if(e.target.checked && !requirePro("sun")){ e.target.checked = false; return; } S.sunOn = e.target.checked; save();
  const whole = S.area && POV.mode !== "gl" && map.getBounds().contains(S.area.bounds); drawSun(); if(S.sunOn && whole) setTimeout(() => map.fitBounds(S.area.bounds, {...sheetPad(), maxZoom:16}), 60); };
$("sunToggle").checked = S.sunOn;
$("familyToggle").checked = S.family; $("freeToggle").checked = S.freeride;
$("familyToggle").onchange = e => { S.family = e.target.checked;
  if(S.family){ S.famPrev = S.level; S.level = 1; S.free = false; } else { S.level = S.famPrev ?? 2; }
  save(); typeof syncSettings === "function" && syncSettings(); update(); toast(S.family ? tr("Gezinsmodus aan: routes over groene en blauwe pistes.") : tr("Gezinsmodus uit."), 3000); };
$("freeToggle").onchange = e => { S.freeride = e.target.checked;
  if(S.freeride){ S.slopeOn = true; S.free = true; $("slopeToggle").checked = true; $("slopeLegend").hidden = false; } 
  save(); applyBase(); M3.sync("slope"); update(); toast(S.freeride ? tr("Freeride-modus aan. Check je uitrusting in Vandaag.") : tr("Freeride-modus uit."), 3200); };
$("lostBtn").onclick = () => { $("menu").hidden = true; openLostCard(); };
$("slopeToggle").checked = S.slopeOn; $("heatToggle").checked = S.heatOn;
$("slopeToggle").onchange = e => { S.slopeOn = e.target.checked; save(); applyBase(); M3.sync("slope"); $("slopeLegend").hidden = !S.slopeOn;
  if(S.slopeOn && map.getZoom() < 11) toast("Zoom verder in om de steilheid te zien.", 2600); };
$("slopeLegend").hidden = !S.slopeOn;
$("heatToggle").onchange = e => { S.heatOn = e.target.checked; save(); drawHeat(); if(!S.heatOn) $("heatInfo").hidden = true; };
$("sunRange").oninput = e => { const v = +e.target.value; S.sunAt = v; $("sunAtTxt").textContent = hhmm(v); drawSun(); buzz("select"); };
$("sunOff").onclick = () => { const c = $("sunToggle"); c.checked = false; c.dispatchEvent(new Event("change")); };
$("sunNow").onclick = () => { S.sunAt = null; $("sunRange").value = Math.max(480, Math.min(1020, sunTime().m)); $("sunAtTxt").textContent = tr("nu"); drawSun(); };
$("nightToggle").onchange = e => setNight(e.target.checked);
$("nightToggle2").onchange = e => setNight(e.target.checked);
$("setName").onchange = e => { const v = e.target.value.trim().slice(0, 20); if(!v) return; G.name = v; gSave(); $("gName").value = v; toast(`Je naam is nu ${v}.`); };

// ================= taal =================
i18nStart();
$("langSel").value = LANG;
$("langSel").onchange = e => { if(e.target.value !== LANG) setLang(e.target.value); };

// privacy, voorwaarden en hulp: de pagina in de taal van de app (gemaakt door tools/legal.mjs)
document.addEventListener("click", e => { const l = e.target.closest?.("a[href]"); if(!l) return;
  const m = /^(?:.*\/)?(privacy|voorwaarden|terms|support)(?:-[a-z]{2})?\.html$/.exec(l.getAttribute("href")); if(!m || /^https?:/.test(l.getAttribute("href"))) return;
  const kind = m[1] === "voorwaarden" ? "terms" : m[1];
  l.setAttribute("href", LANG === "nl" ? {privacy:"privacy.html", terms:"voorwaarden.html", support:"support.html"}[kind] : `${kind}-${LANG}.html`); }, true);
// eerste start zonder verbinding: geen dood spoor, maar een scherm met een knop
function startFail(){
  const g = document.createElement("div"); g.className = "dl-gate start-fail"; g.setAttribute("role", "dialog"); g.setAttribute("aria-modal", "true");
  g.innerHTML = `<div class="dl-card"><div class="empty-ill">${ART("offline")}</div><h2 class="dl-title">Geen verbinding</h2><p class="dl-lead">De lijst met skigebieden kon niet laden. Controleer je internet en probeer het opnieuw.</p><button type="button" class="btn primary" id="startRetry">${I("loop")}Opnieuw proberen</button></div>`;
  document.body.appendChild(g); $("startRetry").onclick = () => location.reload();
}
// ================= start =================
if("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) navigator.serviceWorker.register("sw.js").catch(() => {});
applyBase(); update(); setPeek(); $("threeBtn").hidden = !M3.supported;
setTimeout(prefetch3d, 3000);
(async () => {
  try{ const r = await fetch(`data/index.json?${DATA_V}`); if(!r.ok) throw new Error(r.status); S.index = await r.json(); }
  catch(e){ hideSplash(); startFail(); return; }
  renderCountries();
  parseShareHash();
  const nAreas = S.index.length.toLocaleString(LOCALE);
  $("pickerCount").textContent = `${nAreas} skigebieden`;
  const st = $("splashTag"); if(st) st.textContent = `${nAreas} skigebieden`;
  const want = location.hash.slice(1).split("/")[0], byName = n => S.index.find(r => r[1].startsWith(n))?.[0];
  const start = [want, S.last].find(id => id && S.index.some(r => r[0]===id));
  // eerste keer: zelf een skigebied kiezen (en dat dan downloaden), niet meteen een gebied dat je niet koos
  if(start) await openArea(start);
  else { map.setView([46.6, 10.4], 6, {animate:false}); hideSplash(); setTimeout(openPicker, FIRST_RUN ? 600 : 0); }
  if(G.pending && G.pending !== G.code){
    const code = G.pending; G.pending = null;
    if(G.code){ G.adoptAfter = Date.now(); gConnect(); drawMembers(); if(G.sharePos && S.watch == null) startWatch(); }   // je huidige groep blijft tot je kiest
    askJoin(code);
  } else if(G.code){ G.adoptAfter = Date.now(); gConnect(); drawMembers(); if(G.sharePos && S.watch == null) startWatch(); }
  try{ history.replaceState(null, "", "#" + S.area.id); }catch(e){}
  diaryLive(); drawTrack(); apply3d(); booted = true; pollAction();
  // wat de iPhone-app nog bewaarde (ook van gisteren), en de opname daar weer aan of uit zetten
  trackOn(D.rec).then(trackSync);
  if(D.rec){ startWatch(); keepAwake(); toast("Het skidagboek neemt weer op."); }
})();
