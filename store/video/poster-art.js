// De tekeningen voor promo-poster.html: zes scènes in de stijl van een oude, gezeefdrukte skiposter.
// Er zijn twee vellen: A = de vlakke kleuren, B = waar de korrel komt (rood = donkerder, groen = lichter, blauw = warm licht).
// Elke scène: back(tau, z) = alles achter het portaal, portal(tau) = waar de volgende scène zit, front(tau, z) = alles ervoor.
// tau = seconden sinds de scène schermvullend was (mag negatief zijn), z = hoe ver we al inzoomen (0..1).
const ART = (() => {
  let A, B; const use = (a, b) => { A = a; B = b; };
  const C = {cream:"#F4E7CC", snow:"#FBF3E1", peach:"#F3BE97", coral:"#E8755A", red:"#CF3B2A", dred:"#8E2424", navy:"#16304A", ink:"#0E2136", teal:"#2E7C86", dteal:"#1D5564", ice:"#A8CDD0", pale:"#D5E5DD", ochre:"#EBA937", wood:"#A65D33", dwood:"#6B3524", lwood:"#CF8A4E", skin:"#EDB38C", sky:"#6FB3BD"};
  const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const cl = x => Math.max(0, Math.min(1, x)), mix = (a, b, x) => a + (b - a) * x, TAU = Math.PI * 2;
  // ---------- gereedschap ----------
  const CH = {d:"255,0,0", l:"0,255,0", w:"0,0,255"};
  const Ln = (ch, x0, y0, x1, y1, a0, a1) => () => { const g = B.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, `rgba(${CH[ch]},${a0})`); g.addColorStop(1, `rgba(${CH[ch]},${a1})`); return g; };
  const Rd = (ch, x, y, r0, r1, a0, a1) => () => { const g = B.createRadialGradient(x, y, r0, x, y, r1); g.addColorStop(0, `rgba(${CH[ch]},${a0})`); g.addColorStop(1, `rgba(${CH[ch]},${a1})`); return g; };
  function F(p, col, ...sh){ A.fillStyle = col; A.fill(p); B.fillStyle = "#000"; B.fill(p); shade(p, ...sh); }
  function shade(p, ...sh){ if(!sh.length) return; B.globalCompositeOperation = "lighter"; for(const s of sh){ B.fillStyle = s(); B.fill(p); } B.globalCompositeOperation = "source-over"; }
  function S(p, col, w, cap = "round", dash){ for(const [c, k] of [[A, col], [B, "#000"]]){ c.strokeStyle = k; c.lineWidth = w; c.lineCap = cap; c.lineJoin = "round"; c.setLineDash(dash || []); c.stroke(p); c.setLineDash([]); } }
  const both = f => { f(A); f(B); }, grp = (x, y, r, s, f) => { both(c => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); }); f(); both(c => c.restore()); };
  const clip = (p, f) => { both(c => { c.save(); c.clip(p); }); f(); both(c => c.restore()); };
  const fade = (a, f) => { if(a <= .003) return; both(c => { c.save(); c.globalAlpha = a; }); f(); both(c => c.restore()); };
  const poly = (...v) => { const p = new Path2D(); for(let i = 0; i < v.length; i += 2) i ? p.lineTo(v[i], v[i + 1]) : p.moveTo(v[0], v[1]); p.closePath(); return p; };
  const pts = (a, close = true) => { const p = new Path2D(); a.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); if(close) p.closePath(); return p; };
  const curve = (a, close = false) => { const p = new Path2D(), n = a.length, at = i => close ? a[(i + n) % n] : a[Math.max(0, Math.min(n - 1, i))]; p.moveTo(...a[0]);
    for(let i = 0; i < (close ? n : n - 1); i++){ const [p0, p1, p2, p3] = [at(i - 1), at(i), at(i + 1), at(i + 2)]; p.bezierCurveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1]); } if(close) p.closePath(); return p; };
  const rect = (x, y, w, h, r = 0) => { const p = new Path2D(); r ? p.roundRect(x, y, w, h, r) : p.rect(x, y, w, h); return p; };
  const circ = (x, y, r, ry = r) => { const p = new Path2D(); p.ellipse(x, y, r, ry, 0, 0, TAU); return p; };
  function text(s, x, y, size, col, o = {}){ both(c => { c.font = `${o.script ? "" : "700 "}${size}px ${o.script ? "Yellowtail" : "Josefin"}`; c.textAlign = o.align || "center"; c.textBaseline = "alphabetic"; c.letterSpacing = (o.track || 0) + "px"; c.fillStyle = c === A ? col : "#000"; c.fillText(s, x + (o.track || 0) / 2, y); }); }
  // titel: een regel in schrijfletters met daaronder grote kapitalen
  function title(script, lines, col, col2, y = 330, size = 150, sw){ if(script) grp(540, y, -.06, 1, () => text(script, 0, 0, 104, col2, {script:1})); lines.forEach((l, k) => text(l, 540, y + size * .98 + k * size * .92, size, col, {track:sw ?? 4})); }
  // een berg met een lichte en een donkere kant
  function peak(o){
    const {x, y, w, h, lit, dark, seed = 1, n = 9, lean = .1} = o, R = rng(seed), by = y + h, L = [], Rr = [], M = [];
    for(let i = 1; i <= n; i++){ const f = i / n, j = () => (R() - .5) * w * .05; L.push([x - w * .5 * f ** .92 + j(), y + h * f - h * .02 * R()]); Rr.push([x + w * .5 * f ** .92 + j(), y + h * f - h * .02 * R()]); M.push([x + w * lean * f + (i % 2 ? -1 : 1) * w * (.018 + .045 * f) * (.6 + R() * .8), y + h * f]); }
    F(pts([[x, y], ...Rr, [x + w * .5, by + 4], [x - w * .5, by + 4], ...L.slice().reverse()]), lit, ...(o.litSh || []));
    F(pts([[x, y], ...Rr, [x + w * .5, by + 4], ...M.slice().reverse()]), dark, ...(o.darkSh || []));
    for(let k = 0; k < (o.cuts ?? 7); k++){                                   // scheuren en geulen
      const f = .16 + .74 * R(), left = k % 2 === 0, s = left ? -1 : 1, mx = x + w * lean * f, ex = w * .5 * f ** .92, a = mx + s * ex * (.25 + .5 * R()), yy = y + h * f, len = h * (.1 + .16 * R());
      F(pts([[a, yy - len], [a + s * w * .035, yy - len * .3], [a + s * w * .085, yy + len * .55], [a + s * w * .02, yy + len * .1], [a - s * w * .012, yy - len * .2]]), left ? dark : lit, ...((left ? o.darkSh : o.litSh) || [])); }
  }
  function ridge(seed, x0, x1, step, yf, amp, bottom){ const R = rng(seed), a = [[x0, bottom]]; for(let x = x0; x <= x1; x += step) a.push([x + (R() - .5) * step * .5, yf(x) + (R() - .5) * amp]); a.push([x1, bottom]); return a; }
  function pine(x, y, h, col, snow, lean = 0){ const w = h * .42; F(rect(x - h * .025, y - h * .12, h * .05, h * .14), C.dwood);
    for(let k = 0; k < 4; k++){ const f = k / 4, ty = y - h * (1 - f * .72), by = ty + h * .36, ww = w * (.32 + .68 * (k + 1) / 4) * .55, dx = lean * (1 - f) * h * .1;
      F(poly(x + dx, ty, x + ww, by, x + ww * .35, by - h * .035, x, by + h * .01, x - ww * .4, by - h * .035, x - ww, by), col, Ln("d", x - ww, 0, x + ww, 0, 0, .55));
      if(snow) F(poly(x + dx, ty, x - ww * .62, ty + (by - ty) * .66, x - ww * .3, ty + (by - ty) * .56, x - ww * .12, ty + (by - ty) * .74, x + ww * .1, ty + (by - ty) * .4), snow); } }
  function clouds(x, y, s, col){ F(curve([[x - 190 * s, y], [x - 150 * s, y - 34 * s], [x - 92 * s, y - 40 * s], [x - 50 * s, y - 82 * s], [x + 22 * s, y - 86 * s], [x + 66 * s, y - 44 * s], [x + 130 * s, y - 42 * s], [x + 190 * s, y], [x + 60 * s, y + 9 * s], [x - 80 * s, y + 9 * s]], true), col, Ln("l", 0, y - 80 * s, 0, y, .7, 0)); }
  function flakes(seed, n, tau, box, col, sz = 5){ const R = rng(seed), [x0, y0, x1, y1] = box, H = y1 - y0, p = new Path2D(); for(let k = 0; k < n; k++){ const v = 40 + 70 * R(), px = mix(x0, x1, R()) + Math.sin(tau * (.6 + R()) + k) * 14, py = y0 + (((R() * H + tau * v) % H) + H) % H, r = sz * (.4 + .8 * R()); p.moveTo(px + r, py); p.arc(px, py, r, 0, TAU); } F(p, col); }
  const along = (a, f) => { let L = 0; const d = a.slice(1).map((q, i) => { const l = Math.hypot(q[0] - a[i][0], q[1] - a[i][1]); L += l; return l; }); let r = cl(f) * L; for(let i = 0; i < d.length; i++){ if(r <= d[i] || i === d.length - 1){ const x = Math.min(1, r / d[i]), p = a[i], q = a[i + 1]; return {x:mix(p[0], q[0], x), y:mix(p[1], q[1], x), ang:Math.atan2(q[1] - p[1], q[0] - p[0]), i}; } r -= d[i]; } };
  const dense = (a, m = 14) => { const o = []; for(let i = 0; i < a.length - 1; i++){ const g = k => a[Math.max(0, Math.min(a.length - 1, k))], [p0, p1, p2, p3] = [g(i - 1), g(i), g(i + 1), g(i + 2)]; for(let j = 0; j < m; j++){ const t = j / m, c = q => .5 * (2 * p1[q] + (p2[q] - p0[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t * t + (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * t * t * t); o.push([c(0), c(1)]); } } o.push(a[a.length - 1]); return o; };
  function roofSnow(x, y, w, h, col, ...sh){ const p = new Path2D(), n = 7, t = 34; p.moveTo(x - w - 6, y + h + 6); p.quadraticCurveTo(x - w - 16, y + h - 26, x - w + 14, y + h - t); p.lineTo(x - 22, y - t + 4); p.quadraticCurveTo(x, y - t - 12, x + 22, y - t + 4); p.lineTo(x + w - 14, y + h - t); p.quadraticCurveTo(x + w + 16, y + h - 26, x + w + 6, y + h + 6);
    for(const s of [1, -1]) for(let k = 0; k < n; k++){ const f = s > 0 ? 1 - (k + 1) / n : (k + 1) / n, g = s > 0 ? 1 - (k + .5) / n : (k + .5) / n, d = 26 + 12 * Math.sin(k * 2.7 + s); p.quadraticCurveTo(x + s * w * g + s * 4, y + h * g + d, x + s * w * f, y + h * f + 8); } p.closePath(); F(p, col, ...sh); }
  // skiër van opzij, in vaart (hoogte ongeveer 200, voeten op 0,0, kijkt naar rechts)
  function skier(x, y, s, r, o){ grp(x, y, r, s, () => { const sx = o.flip ? -1 : 1; both(c => c.scale(sx, 1));
    S(curve([[-108, 4], [40, 4], [92, 2], [116, -14]]), o.ski || C.ink, 9);
    F(poly(-30, 0, 8, 0, 14, -26, -22, -30), o.boot || C.ink);
    F(curve([[-26, -24], [16, -22], [40, -66], [6, -112], [-46, -104], [-34, -70]], true), o.pant || C.navy, Ln("d", 30, 0, -40, 0, 0, .7));
    F(curve([[-50, -100], [2, -88], [46, -138], [50, -176], [18, -184], [-26, -156]], true), o.coat, Ln("d", 40, -150, -40, -110, 0, .75));
    S(curve([[-90, -58], [30, -96], [70, -112]]), o.ski || C.ink, 5); S(curve([[22, -160], [44, -124], [74, -112]]), o.coat, 22); F(circ(76, -112, 13), o.mitt || C.ink);
    F(circ(50, -200, 25), C.skin); F(curve([[22, -202], [32, -230], [58, -234], [78, -210], [50, -206]], true), o.hat); F(circ(36, -238, 10), o.pom || C.cream); S(poly(52, -204, 78, -202), C.ink, 8);
    F(curve([[30, -180], [-10, -190], [-56, -176 + 8 * Math.sin((o.t || 0) * 9)], [-92, -192 + 10 * Math.sin((o.t || 0) * 9 + 1)], [-88, -170], [-50, -158], [0, -168], [34, -164]], true), o.scarf || C.ochre); }); }

  // ================= 0. de berg =================
  const s0 = { portal(t){ const r = .014 * Math.sin(t * 1.3), px = 560, py = 905, cx = px - Math.sin(r) * 215, cy = py + Math.cos(r) * 215; this.r = r; const p = new Path2D(), q = rect(-62, -92, 124, 184, 20); p.addPath(q, new DOMMatrix([Math.cos(r), Math.sin(r), -Math.sin(r), Math.cos(r), cx, cy])); return {x:cx, y:cy, w:96, rot:r, path:p}; },
    back(t){
      F(rect(-900, -900, 2900, 3700), C.peach, Ln("l", 0, 1300, 0, 500, .9, 0), Ln("w", 0, 60, 0, 900, .0, .45));
      const ray = new Path2D(); for(let k = 0; k < 28; k++){ const a = k / 28 * TAU + t * .02, b = a + TAU / 56; ray.moveTo(620, 800); ray.lineTo(620 + Math.cos(a) * 2200, 800 + Math.sin(a) * 2200); ray.lineTo(620 + Math.cos(b) * 2200, 800 + Math.sin(b) * 2200); ray.closePath(); } A.fillStyle = "rgba(251,243,225,.34)"; A.fill(ray);
      F(circ(620, 800, 292), C.red, Ln("w", 0, 500, 0, 1050, .9, .05));
      clouds(170 + t * 9, 720, 1.1, C.snow); clouds(980 + t * 6, 640, .85, C.snow);
      peak({x:60, y:900, w:900, h:760, lit:"#E99A80", dark:"#A9545A", seed:4, cuts:5}); peak({x:1040, y:860, w:880, h:800, lit:"#E99A80", dark:"#A9545A", seed:9, cuts:5});
      peak({x:520, y:590, w:1150, h:1150, lit:C.snow, dark:C.teal, seed:21, n:11, lean:.02, cuts:13, litSh:[Ln("w", 0, 600, 0, 1300, .55, 0)], darkSh:[Ln("d", 0, 700, 0, 1650, .0, .75)]});
      F(pts(ridge(3, -900, 2000, 90, x => 1500 + 50 * Math.sin(x / 210), 70, 2800)), C.dteal, Ln("l", 0, 1440, 0, 1700, .28, 0));
      F(curve([[-900, 1660], [-200, 1640], [240, 1560], [640, 1640], [1100, 1560], [1500, 1600], [2000, 1580], [2000, 2800], [-900, 2800]], true), C.snow, Ln("d", 0, 1900, 900, 1560, .45, 0));
      const T = [[60, 1790, 330], [190, 1720, 210], [-60, 1700, 260], [1010, 1800, 380], [890, 1712, 220], [1130, 1700, 280], [300, 1690, 130], [800, 1672, 120]]; T.sort((a, b) => a[1] - b[1]).forEach(q => pine(...q, C.navy, C.snow));
      F(curve([[-900, 1840], [100, 1820], [560, 1880], [1000, 1810], [2000, 1830], [2000, 2800], [-900, 2800]], true), C.snow, Ln("d", 0, 2100, 0, 1820, .6, .0));
      skier(500, 1822, .62, .12, {coat:C.red, hat:C.ochre, t}); S(curve([[420, 1822], [250, 1800], [90, 1812], [-60, 1790]]), "#C9D6CF", 7);
      title("go on,", ["LOOK", "CLOSER"], C.navy, C.red, 262, 168, 14);
      S(poly(-900, 1080, 2000, 745), C.ink, 7); S(poly(-900, 1106, 2000, 771), C.ink, 4);
      grp(560, 905, this.r, 1, () => { F(rect(-52, -14, 104, 26, 8), C.ink); F(circ(-32, -3, 16), C.ink); F(circ(32, -3, 16), C.ink); S(poly(0, 0, 0, 92), C.ink, 14);
        F(rect(-176, 84, 352, 26, 10), C.ink); F(rect(-168, 104, 336, 262, 34), C.red, Ln("d", -60, 0, 170, 0, 0, .75), Ln("l", -168, 0, -100, 0, .5, 0)); F(rect(-168, 316, 336, 26), C.cream); F(rect(-120, 362, 240, 12, 6), C.ink);
        F(rect(-150, 121, 78, 186, 18), C.ink); F(rect(72, 121, 78, 186, 18), C.ink); F(rect(-142, 129, 62, 170, 13), C.ice, Ln("l", -140, 130, -80, 300, .8, 0)); F(rect(80, 129, 62, 170, 13), C.teal, Ln("l", 80, 130, 140, 300, .6, 0)); F(rect(-72, 113, 144, 204, 28), C.ink); });
    },
    front(t, z){ flakes(8, 70, t, [-200, 0, 1280, 1920], C.snow, 6); } };

  // ================= 1. in de gondel: portret =================
  const lens = () => curve([[540, 902], [690, 908], [806, 948], [832, 1040], [790, 1132], [680, 1160], [590, 1140], [540, 1112], [490, 1140], [400, 1160], [290, 1132], [248, 1040], [274, 948], [390, 908]], true);
  const s1 = { portal(t){ return {x:655, y:1030, w:118, rot:.05, path:lens()}; },
    back(t){
      F(rect(-600, -700, 2300, 3500), C.red, Ln("d", 0, 900, 0, 2200, 0, .8), Ln("w", 0, 0, 0, 700, .25, 0));
      const win = rect(-470, 560, 2020, 860, 90); F(rect(-500, 530, 2080, 920, 110), C.dred);
      clip(win, () => { F(win, C.ice, Ln("l", 0, 1200, 0, 600, .9, 0)); const m = t * 26;
        clouds(120 - m * .5, 720, 1.1, C.snow); clouds(1000 - m * .5, 660, .9, C.snow);
        peak({x:130 - m, y:700, w:900, h:760, lit:C.snow, dark:C.teal, seed:31, cuts:7}); peak({x:980 - m, y:760, w:860, h:700, lit:C.snow, dark:C.teal, seed:37, cuts:7}); peak({x:-420 - m, y:800, w:700, h:640, lit:C.snow, dark:C.teal, seed:39}); peak({x:1620 - m, y:740, w:800, h:700, lit:C.snow, dark:C.teal, seed:41});
        const R = rng(6); for(let k = 0; k < 22; k++) pine(((k * 118 - t * 120) % 2500 + 2500) % 2500 - 600, 1440 + R() * 50, 180 + R() * 150, C.dteal, C.snow); });
      [[-560, 480], [1640, 480]].forEach(() => 0); const rv = new Path2D(); for(let x = -440; x < 1540; x += 82){ rv.moveTo(x + 7, 1500); rv.arc(x, 1500, 7, 0, TAU); } F(rv, C.dred);
      title("", ["EVERY RUN.", "EVERY LIFT."], C.cream, C.ochre, 172, 146, 4);
      // jas, vlechten, hoofd
      const b = 5 * Math.sin(t * 2.1);
      F(curve([[540, 1330], [800, 1420], [960, 1560], [1040, 1960], [1060, 2700], [20, 2700], [40, 1960], [120, 1560], [280, 1420]], true), C.navy, Ln("d", 400, 0, 1050, 0, 0, .85));
      F(poly(60, 1860, 1022, 1860, 1036, 1950, 46, 1950), C.cream, Ln("d", 400, 0, 1050, 0, 0, .6)); F(poly(46, 1968, 1040, 1968, 1050, 2010, 36, 2010), C.ochre); S(poly(540, 1500, 540, 2700), C.ink, 9);
      [[-1, 278], [1, 802]].forEach(([s, x]) => { for(let k = 0; k < 6; k++) F(curve([[x - 40, 1190 + k * 58], [x + s * 6, 1168 + k * 58], [x + 40, 1190 + k * 58], [x + 26 * s, 1246 + k * 58], [x - 10, 1250 + k * 58]], true), k % 2 ? "#7A3B22" : "#8F4928", Ln("d", x - 40, 0, x + 40, 0, 0, .7)); F(rect(x - 26, 1524, 52, 20, 8), C.red); F(curve([[x - 22, 1544], [x + 22, 1544], [x + 14, 1612], [x, 1630], [x - 14, 1612]], true), "#8F4928"); });
      F(poly(440, 1260, 640, 1260, 660, 1420, 420, 1420), "#CF8E68", Ln("d", 0, 1260, 0, 1420, .9, .2));
      F(curve([[540, 820], [700, 850], [790, 980], [782, 1130], [724, 1258], [620, 1338], [540, 1352], [460, 1338], [356, 1258], [298, 1130], [290, 980], [380, 850]], true), C.skin, Ln("d", 520, 0, 800, 0, 0, .55), Rd("w", 400, 1200, 0, 90, .55, 0), Rd("w", 690, 1200, 0, 90, .6, 0));
      S(curve([[536, 1140], [520, 1184], [540, 1200], [562, 1194]]), "#B96A4A", 8);
      F(curve([[462, 1244], [506, 1234], [540, 1242], [574, 1234], [620, 1242], [588, 1276], [540, 1288], [494, 1276]], true), C.red); F(curve([[482, 1248], [540, 1253], [600, 1247], [570, 1262], [540, 1266], [510, 1262]], true), C.snow);
      // sjaal
      F(curve([[352, 1360], [540, 1412], [728, 1360], [764, 1440], [700, 1514], [540, 1546], [380, 1514], [318, 1440]], true), C.ochre, Ln("d", 440, 0, 760, 0, 0, .7)); F(curve([[610, 1490], [716, 1470], [752, 1600 + b], [762, 1770 + b], [640, 1788 + b], [628, 1640]], true), C.ochre, Ln("d", 0, 1480, 0, 1600, .8, .1)); for(let k = 0; k < 7; k++) S(poly(650 + k * 17, 1776 + b, 652 + k * 17, 1822 + b * 1.4), C.ochre, 8); S(poly(640, 1720 + b, 758, 1704 + b), C.red, 20);
      // muts
      F(circ(540, 588 + b * .3, 74), C.cream, Rd("d", 510, 560, 20, 110, 0, .7));
      const hat = curve([[268, 880], [282, 760], [360, 660], [540, 622], [720, 660], [798, 760], [812, 880], [540, 842]], true); F(hat, C.teal, Ln("d", 460, 0, 830, 0, 0, .8));
      clip(hat, () => { const zg = (y, c, w) => { const q = new Path2D(); for(let k = 0; k <= 20; k++) q[k ? "lineTo" : "moveTo"](240 + k * 30, y + (k % 2 ? 22 : -14) + ((k - 10) / 10) ** 2 * 34); S(q, c, w, "butt"); }; zg(706, C.cream, 12); zg(752, C.ochre, 14); zg(798, C.cream, 12); });
      F(curve([[246, 850], [540, 802], [834, 850], [846, 936], [540, 892], [234, 936]], true), C.cream, Ln("d", 460, 0, 850, 0, 0, .65)); const rb = new Path2D(); for(let k = 0; k < 21; k++){ const x = 262 + k * 27.8, d = ((k - 10) / 10) ** 2 * 44; rb.moveTo(x, 818 + d); rb.lineTo(x - (10 - k) * .8, 884 + d); } S(rb, "#CDB994", 5);
      // brilband en montuur
      F(poly(222, 990, 270, 970, 270, 1100, 226, 1080), C.ink); F(poly(858, 990, 810, 970, 810, 1100, 854, 1080), C.ink); S(lens(), C.ink, 62); S(lens(), C.red, 34);
    },
    front(t, z){ const L = lens(); fade(1 - cl(z * 2.6), () => clip(L, () => { A.fillStyle = "rgba(251,243,225,.30)"; A.fill(poly(330, 880, 420, 880, 330, 1180, 240, 1180)); A.fill(poly(446, 880, 470, 880, 380, 1180, 356, 1180)); })); } };

  // ================= 2. in de bril: de pistes =================
  const RT = dense([[470, 700], [520, 780], [700, 850], [760, 930], [600, 1000], [380, 1050], [300, 1130], [440, 1210], [640, 1250], [690, 1330], [560, 1420]]);
  const s2 = { portal(t){ return {x:540, y:1520, w:104, path:(() => { const p = new Path2D(); p.moveTo(470, 1640); p.lineTo(470, 1470); p.arc(540, 1470, 70, Math.PI, 0); p.lineTo(610, 1640); p.closePath(); return p; })()}; },
    back(t){
      F(rect(-2600, -900, 6300, 3900), C.sky, Ln("l", 0, 1200, 0, 300, .95, 0), Ln("d", 0, -900, 0, 500, .5, 0));
      clouds(-300 + t * 10, 560, 1.7, C.snow); clouds(1500 + t * 10, 520, 1.5, C.snow); clouds(160 + t * 14, 640, .8, C.snow); clouds(930 + t * 12, 600, 1, C.snow);
      [[-1500, 760, 1500, 51], [-650, 820, 1300, 52], [1750, 740, 1500, 53], [2600, 800, 1300, 54], [-2300, 800, 1300, 57]].forEach(([x, y, w, s]) => peak({x, y, w, h:1000, lit:C.pale, dark:"#5B9CA6", seed:s, cuts:8}));
      peak({x:480, y:640, w:2300, h:1200, lit:C.snow, dark:"#8DBCC2", seed:61, n:12, lean:.17, cuts:12, darkSh:[Ln("d", 0, 700, 0, 1700, 0, .35)], litSh:[Ln("d", -500, 1700, 500, 900, .4, 0)]});
      F(curve([[-2600, 1500], [-900, 1420], [-100, 1370], [500, 1440], [1200, 1360], [2100, 1440], [3700, 1400], [3700, 3000], [-2600, 3000]], true), C.snow, Ln("d", 0, 2100, 0, 1500, .6, .06));
      const run = (a, c, n, f) => { const d = dense(a); S(pts(d, false), c, 17); const m = along(d, f); F(circ(m.x, m.y, 27), c); S(circ(m.x, m.y, 27), C.snow, 5); text(n, m.x, m.y + 11, 31, C.snow); };
      run([[470, 700], [330, 800], [240, 930], [90, 1020], [-20, 1170], [60, 1330], [200, 1460]], C.ink, "7", .62); run([[470, 700], [640, 760], [860, 860], [960, 1000], [900, 1130], [1010, 1260], [900, 1420]], C.red, "12", .72); run([[960, 1000], [1160, 1120], [1240, 1300], [1420, 1420]], "#2B6CB0", "3", .55); run([[240, 930], [420, 940], [560, 1090], [520, 1230], [330, 1330], [300, 1470]], "#2B6CB0", "24", .8);
      // lift met stoeltjes
      const lx = [1010, 1480], ly = [500, 706]; const la = [[lx[0], lx[1]], [ly[0], ly[1]]]; for(const f of [.12, .4, .68]){ const q = along(la, f); S(poly(q.x, q.y, q.x, q.y + 84), C.ink, 9); S(poly(q.x - 22, q.y, q.x + 22, q.y), C.ink, 9); } S(pts(la, false), C.ink, 5);
      for(let k = 0; k < 8; k++){ const q = along(la, (((k / 8 + t * .022) % 1) + 1) % 1); S(poly(q.x, q.y, q.x, q.y + 34), C.ink, 4); F(rect(q.x - 17, q.y + 30, 34, 20, 5), k % 2 ? C.red : C.ochre); }
      // de route
      const f = cl((t + 2.2) / 3.6), pos = along(RT, f), done = [...RT.slice(0, pos.i + 1), [pos.x, pos.y]]; S(pts(RT, false), "rgba(235,169,55,.45)", 13, "round", [2, 26]); if(done.length > 1){ S(pts(done, false), C.snow, 36); S(pts(done, false), C.ochre, 23); }
      const Q = rng(12); [...Array(46)].map(() => [mix(-2100, 3200, Q()), 1450 + Q() * 230, 130 + Q() * 130]).filter(q => Math.abs(q[0] - 540) > 330).sort((a, b) => a[1] - b[1]).forEach(q => pine(...q, C.dteal, C.snow));
      title("the", ["BEST WAY", "DOWN"], C.navy, C.red, 262, 160, 6);
      if(f < .995){ const right = Math.cos(pos.ang) > 0; skier(pos.x, pos.y - 8, .46, right ? .16 : -.16, {coat:C.red, hat:C.teal, flip:!right, t}); }
      // de hut
      F(curve([[90, 1690], [540, 1640], [990, 1690], [1200, 1800], [-100, 1800]], true), C.snow);
      F(rect(270, 1420, 540, 240), C.wood, Ln("d", 300, 0, 810, 0, 0, .8)); const pl = new Path2D(); for(let y = 1450; y < 1660; y += 34){ pl.moveTo(270, y); pl.lineTo(810, y); } S(pl, C.dwood, 5, "butt"); F(poly(270, 1424, 540, 1262, 810, 1424), C.wood, Ln("d", 300, 0, 810, 0, 0, .8));
      F(rect(690, 1230, 56, 120), C.dwood); F(rect(680, 1216, 76, 22), C.snow); for(let k = 0; k < 4; k++){ const a = (((t * .28 + k / 4) % 1) + 1) % 1; fade((1 - a) * .9, () => F(circ(718 + a * 70 + 14 * Math.sin(a * 7), 1200 - a * 190, 14 + 32 * a), C.snow)); }
      F(poly(200, 1452, 540, 1222, 880, 1452, 838, 1474, 540, 1284, 242, 1474), C.red, Ln("d", 300, 0, 860, 0, 0, .7)); roofSnow(540, 1226, 330, 222, C.snow);
      [[310, 1520], [682, 1520]].forEach(([x, y]) => { F(rect(x, y, 88, 92, 6), C.cream); F(rect(x + 8, y + 8, 72, 76), C.ochre, Ln("w", 0, y, 0, y + 90, .8, 0)); S(poly(x + 44, y + 6, x + 44, y + 86), C.cream, 7); F(rect(x - 24, y, 20, 92), C.red); F(rect(x + 92, y, 20, 92), C.red); });
      F((() => { const p = new Path2D(); p.moveTo(454, 1650); p.lineTo(454, 1470); p.arc(540, 1470, 86, Math.PI, 0); p.lineTo(626, 1650); p.closePath(); return p; })(), C.cream);
      F(curve([[-2600, 1760], [-400, 1700], [240, 1652], [540, 1640], [840, 1652], [1500, 1700], [3700, 1740], [3700, 3000], [-2600, 3000]], true), C.snow, Ln("d", 0, 2050, 0, 1650, .7, 0));
      pine(120, 1800, 330, C.navy, C.snow); pine(985, 1810, 370, C.navy, C.snow); pine(20, 1850, 250, C.navy, C.snow); pine(1100, 1850, 270, C.navy, C.snow);
    }, front(t){ flakes(18, 40, t, [-600, 0, 1700, 1920], C.snow, 5); } };

  // ================= 3. in de hut: lunch en de Watch =================
  const wr = -.2, WC = [452, 1196], tr = (p) => { const q = new Path2D(); q.addPath(p, new DOMMatrix([Math.cos(wr), Math.sin(wr), -Math.sin(wr), Math.cos(wr), ...WC])); return q; };
  const s3 = { portal(t){ return {x:WC[0], y:WC[1], w:176, rot:wr, path:tr(rect(-132, -160, 264, 320, 58))}; },
    back(t){
      F(rect(-900, -900, 2900, 3700), C.dwood, Ln("d", 0, 500, 0, -500, .1, .8)); for(let k = -5; k < 12; k++) F(rect(k * 180, -900, 172, 2700), k % 2 ? "#7E4029" : "#74392A", Ln("d", k * 180, 0, k * 180 + 172, 0, 0, .5));
      // raam met avondzon
      F(rect(120, 560, 840, 560, 16), C.cream, Ln("d", 0, 560, 0, 1120, 0, .5)); const w = rect(152, 592, 776, 496); clip(w, () => { F(w, C.coral, Ln("w", 0, 1000, 0, 640, 1, .1)); F(circ(560, 880, 104), C.ochre, Ln("l", 0, 780, 0, 980, .7, 0)); clouds(300 + t * 8, 720, .8, C.peach); clouds(790 + t * 8, 680, .7, C.peach);
        peak({x:300, y:760, w:640, h:420, lit:"#F0A986", dark:"#7A3F5B", seed:71}); peak({x:800, y:800, w:560, h:380, lit:"#F0A986", dark:"#7A3F5B", seed:77}); F(curve([[100, 1060], [400, 1010], [700, 1050], [1000, 1000], [1000, 1200], [100, 1200]], true), C.navy); });
      S(poly(540, 592, 540, 1088), C.cream, 22, "butt"); S(poly(152, 800, 928, 800), C.cream, 16, "butt");
      [[-1, 60], [1, 1020]].forEach(([s, x]) => { F(curve([[x - s * 90, 530], [x + -s * -110, 530], [x - s * -70, 760], [x - s * -10, 960], [x - s * 10, 1140], [x - s * 100, 1140]], true), C.red, Ln("d", x + s * -90, 0, x + s * 110, 0, .7, 0)); }); F(rect(-60, 512, 1200, 22, 10), C.ochre);
      title("", ["LUNCH ON TIME.", "LAST LIFT TOO."], C.cream, C.ochre, 200, 106, 1);
      // tafel
      F(poly(-900, 1440, 2000, 1440, 2000, 2800, -900, 2800), C.lwood, Ln("d", 0, 1440, 0, 2050, .1, .8), Rd("w", 640, 1500, 0, 520, .55, 0)); const pl = new Path2D(); for(const y of [1530, 1650, 1810]){ pl.moveTo(-900, y); pl.lineTo(2000, y); } S(pl, C.wood, 7, "butt");
      // bord met strudel
      F(circ(250, 1700, 260, 70), C.dwood); F(circ(250, 1684, 258, 70), C.snow, Ln("d", 100, 0, 500, 0, 0, .4)); S(circ(250, 1682, 206, 50), C.red, 6); const kr = curve([[330, 1690], [250, 1640], [160, 1580], [120, 1610], [150, 1668], [215, 1684], [262, 1640], [308, 1584], [300, 1684], [362, 1668], [394, 1610], [350, 1580], [262, 1640], [180, 1690]]); S(kr, C.dwood, 44); S(kr, C.lwood, 34); const zt = new Path2D(), Z = rng(2); for(const [x, y] of [[140, 1604], [134, 1640], [172, 1590], [206, 1614], [372, 1606], [384, 1640], [340, 1588], [310, 1612], [250, 1650], [170, 1672], [350, 1670]]){ zt.moveTo(x + 5, y); zt.arc(x + Z() * 4, y, 4.5, 0, TAU); } F(zt, C.snow);
      // mok met damp
      for(let k = 0; k < 3; k++){ const p = [], x = 760 + k * 52; for(let y = 0; y <= 10; y++) p.push([x + Math.sin(y * .7 - t * 2.2 + k * .45) * (6 + y * 1.8), 1090 - y * 34]); A.globalAlpha = .55; S(curve(p), C.snow, 17 - k * 2); A.globalAlpha = 1; }
      F(circ(810, 1500, 190, 42), C.wood); S(curve([[930, 1200], [1040, 1210], [1056, 1330], [1010, 1410], [930, 1420]]), C.red, 40); F(curve([[650, 1120], [970, 1120], [964, 1380], [930, 1478], [810, 1500], [690, 1478], [656, 1380]], true), C.red, Ln("d", 780, 0, 990, 0, 0, .8), Ln("l", 650, 0, 700, 0, .4, 0)); F(circ(810, 1120, 162, 40), C.snow); F(circ(810, 1122, 142, 31), C.dwood); F(curve([[700, 1120], [760, 1086], [820, 1100], [880, 1088], [920, 1122], [820, 1144]], true), C.snow, Ln("d", 700, 0, 930, 0, 0, .3));
      // arm, want en band van de Watch
      grp(WC[0], WC[1], wr, 1, () => { F(curve([[-1400, -170], [-300, -186], [150, -156], [176, 0], [150, 160], [-300, 214], [-1400, 330]], true), C.navy, Ln("d", 0, -120, 0, 230, 0, .85), Ln("l", 0, -190, 0, -110, .35, 0)); F(poly(-560, -178, -470, -182, -470, 222, -560, 232), C.cream, Ln("d", 0, -120, 0, 230, 0, .6)); F(poly(-450, -182, -420, -183, -420, 218, -450, 220), C.ochre);
        F(curve([[170, -140], [290, -170], [440, -130], [520, -40], [510, 60], [400, 130], [280, 158], [170, 140]], true), C.ochre, Ln("d", 0, -100, 0, 170, 0, .8)); F(curve([[250, -120], [330, -210], [430, -200], [420, -130], [330, -70]], true), C.ochre, Ln("d", 0, -200, 0, -70, 0, .6)); F(rect(140, -156, 62, 312, 26), C.cream, Ln("d", 0, -100, 0, 160, 0, .6));
        const st = new Path2D(); for(let k = 0; k < 3; k++){ st.moveTo(300 + k * 56, 0); st.lineTo(328 + k * 56, -34); st.lineTo(356 + k * 56, 0); st.lineTo(328 + k * 56, 34); st.closePath(); } S(st, C.red, 9);
        F(poly(-104, -206, 104, -206, 118, -150, -118, -150), C.red); F(poly(-104, 226, 104, 226, 118, 150, -118, 150), C.red, Ln("d", 0, 150, 0, 226, .3, .8)); F(rect(-160, -190, 320, 380, 84), C.ink, Ln("l", -160, -190, 0, 0, .35, 0)); F(rect(156, -70, 22, 74, 9), C.ochre); });
    },
    front(t, z){ const a = 1 - cl((z - .02) * 5); fade(a, () => grp(WC[0], WC[1], wr, 1, () => { clip(rect(-132, -160, 264, 320, 58), () => { A.fillStyle = "rgba(14,33,54,.95)"; A.fill(rect(-140, -170, 280, 340)); B.fillStyle = "rgba(0,0,0,.97)"; B.fill(rect(-140, -170, 280, 340)); });
        const p = .5 + .5 * Math.sin(t * 6.28); S(pts([[52, 26], [52, -30], [30, -56], [-30, -56]], false), C.ochre, 26); F(poly(-92, -56, -30, -108, -30, -4), C.ochre); text("LAST LIFT", 0, 72, 34, C.cream, {track:1}); text("25 MIN", 0, 118, 44, p > .5 ? C.coral : C.cream, {track:1}); })); } };

  // ================= 4. blauw uur: vrienden en het dorp =================
  const TR = dense([[1500, 760], [1180, 850], [880, 900], [560, 930], [300, 1010], [260, 1110], [470, 1180], [760, 1220], [840, 1310], [660, 1390]]);
  function chalet(x, y, w, col, roof, seed, lit = 1){ const h = w * .52, R = rng(seed); F(rect(x - w / 2, y - h, w, h), col, Ln("d", x - w / 2, 0, x + w / 2, 0, .1, .8)); F(poly(x - w / 2, y - h, x, y - h * 1.75, x + w / 2, y - h), col, Ln("d", x - w / 2, 0, x + w / 2, 0, .1, .8)); F(poly(x - w * .62, y - h * .86, x, y - h * 1.95, x + w * .62, y - h * .86, x + w * .55, y - h * .78, x, y - h * 1.72, x - w * .55, y - h * .78), roof); F(poly(x - w * .62, y - h * .88, x, y - h * 1.98, x + w * .62, y - h * .88, x + w * .54, y - h * 1.08, x, y - h * 2.12, x - w * .54, y - h * 1.08), "#CFE0E2", Ln("d", x - w * .4, 0, x + w * .6, 0, 0, .7));
    if(lit) for(let a = 0; a < 3; a++) if(R() > .2 || a === 1) F(rect(x - w * .36 + a * w * .27, y - h * .66, w * .16, h * .4), C.ochre, Ln("w", 0, y - h * .6, 0, y, 1, .2)); }
  const s4 = { portal(t){ return {x:560, y:1590, w:112, path:rect(486, 1474, 148, 230, 8)}; },
    back(t){
      F(rect(-1500, -900, 4100, 3700), C.navy, Ln("d", 0, -200, 0, 500, .9, 0), Ln("l", 0, 1150, 0, 640, .34, 0));
      const R = rng(4), st = new Path2D(); for(let k = 0; k < 190; k++){ const x = mix(-1400, 2500, R()), y = mix(-600, 900, R()), r = (1.4 + 3.4 * R() ** 3) * (.8 + .3 * Math.sin(t * 3 + k)); st.moveTo(x + r, y); st.arc(x, y, r, 0, TAU); } F(st, C.cream);
      F(circ(850, 640, 78), C.cream, Rd("d", 820, 610, 40, 130, 0, .5)); const hl = circ(850, 640, 190); shade(hl, Rd("l", 850, 640, 78, 190, .42, 0));
      [[-700, 760, 1500, 81], [1900, 720, 1500, 83]].forEach(([x, y, w, s]) => peak({x, y, w, h:900, lit:"#5C8FA0", dark:"#1F4660", seed:s})); peak({x:330, y:700, w:1300, h:800, lit:"#9CC2C8", dark:"#2C5C74", seed:86, n:11, cuts:9, lean:.06}); peak({x:1050, y:800, w:1100, h:700, lit:"#7FAEB8", dark:"#285369", seed:88, cuts:7});
      F(curve([[-1500, 1260], [-400, 1180], [100, 1080], [560, 1010], [1000, 960], [1600, 900], [2600, 1000], [2600, 2900], [-1500, 2900]], true), "#8FB9C1", Ln("d", 1200, 1000, 300, 1700, 0, .85));
      const Q = rng(33); [...Array(26)].map(() => [mix(-1200, 2300, Q()), 1190 + Q() * 230, 110 + Q() * 110]).filter(q => q[0] < 130 || q[0] > 960).sort((a, b) => a[1] - b[1]).forEach(q => pine(...q, C.ink, "#A9CBD0"));
      S(pts(TR, false), "#C9DEDE", 12);
      title("", ["FRIENDS,", "ALL IN SIGHT"], C.cream, C.ochre, 172, 140, 2);
      const fr = [["M", C.red, 0], ["L", C.ochre, .13], ["S", C.teal, .26], ["J", C.coral, .39]];
      fr.map(([n, c, d]) => ({n, c, q:along(TR, cl(.66 + t * .045 - d))})).sort((a, b) => a.q.y - b.q.y).forEach(({n, c, q}) => { const right = Math.cos(q.ang) > 0, gx = right ? 1 : -1; shade(poly(q.x + gx * 24, q.y - 80, q.x + gx * 250, q.y - 40, q.x + gx * 230, q.y + 40), Ln("w", q.x, 0, q.x + gx * 250, 0, 1, 0)); skier(q.x, q.y, .43, gx * .1, {coat:c, hat:C.cream, pant:C.ink, flip:!right, pom:c, t}); const by = q.y - 158 + 5 * Math.sin(t * 3 + q.x);
        const pin = new Path2D(); pin.arc(q.x, by - 28, 38, Math.PI * .8, Math.PI * .2); pin.lineTo(q.x, by + 32); pin.closePath(); S(pin, C.snow, 12); F(pin, c); text(n, q.x, by - 13, 44, C.snow); });
      // dorp
      F(curve([[-1500, 1520], [-200, 1440], [500, 1500], [1200, 1430], [2600, 1500], [2600, 2900], [-1500, 2900]], true), "#7DAAB5", Ln("d", 0, 1450, 0, 2000, .2, .9));
      F(rect(905, 1290, 74, 230), C.cream, Ln("d", 900, 0, 985, 0, .2, .9)); F(poly(892, 1294, 942, 1110, 992, 1294), C.dred); F(rect(926, 1320, 32, 48, 14), C.ochre, Ln("w", 0, 1310, 0, 1370, 1, .4)); chalet(1050, 1540, 190, C.wood, C.dred, 3); chalet(110, 1540, 230, C.dwood, C.dred, 5); chalet(-90, 1560, 200, C.wood, C.dred, 8); chalet(1240, 1570, 220, C.dwood, C.dred, 9); chalet(-420, 1580, 230, C.wood, C.dred, 11); chalet(1580, 1590, 230, C.wood, C.dred, 13);
      // groot huis met het portaalraam
      F(rect(250, 1440, 620, 330), "#8A4A2C", Ln("d", 250, 0, 870, 0, 0, .8)); F(poly(250, 1444, 560, 1250, 870, 1444), "#8A4A2C", Ln("d", 250, 0, 870, 0, 0, .8)); const pl = new Path2D(); for(let y = 1470; y < 1760; y += 36){ pl.moveTo(250, y); pl.lineTo(870, y); } S(pl, C.dwood, 5, "butt");
      F(poly(170, 1486, 560, 1222, 950, 1486, 916, 1512, 560, 1284, 204, 1512), C.dred); roofSnow(560, 1226, 380, 257, "#DCEAEA", Ln("d", 400, 0, 950, 0, 0, .6));
      F(rect(530, 1334, 60, 72, 30), C.ochre, Ln("w", 0, 1330, 0, 1410, 1, .4)); [[300, 1560], [716, 1560]].forEach(([x, y]) => { F(rect(x - 8, y - 8, 120, 136, 6), C.cream); F(rect(x, y, 104, 120), C.ochre, Ln("w", 0, y, 0, y + 120, 1, .3)); S(poly(x + 52, y, x + 52, y + 120), C.cream, 8, "butt"); S(poly(x, y + 56, x + 104, y + 56), C.cream, 8, "butt"); });
      F(rect(470, 1458, 180, 262, 8), C.cream); F(rect(430, 1462, 36, 254), C.red); F(rect(654, 1462, 36, 254), C.red);
    },
    front(t, z){ F(rect(456, 1712, 208, 20, 6), C.cream); F(curve([[-1500, 1830], [-300, 1780], [250, 1752], [560, 1764], [870, 1752], [1400, 1790], [2600, 1820], [2600, 2900], [-1500, 2900]], true), "#A9CBD0", Ln("d", 0, 1760, 0, 1990, .05, .9)); shade(poly(486, 1766, 634, 1766, 800, 1960, 320, 1960), Ln("w", 0, 1760, 0, 1940, .95, 0)); pine(90, 1880, 380, C.ink, "#A9CBD0"); pine(1010, 1880, 420, C.ink, "#A9CBD0"); flakes(28, 80, t, [-300, 0, 1380, 1920], C.cream, 6); } };

  // ================= 5. de kamer met de poster (slot) =================
  const s5 = { portal(t){ return {x:540, y:926, w:296, rot:0, path:rect(392, 663, 296, 526)}; },
    back(t){
      const fl = .5 + .28 * Math.sin(t * 11) + .22 * Math.sin(t * 17.3 + 1);
      F(rect(-900, -900, 2900, 3700), C.dteal, Ln("d", 0, 700, 0, -300, 0, .85), Rd("w", 540, 1560, 100, 1150, .34 + .08 * fl, 0)); const wp = new Path2D(); for(let y = -780, r = 0; y < 1500; y += 92, r++) for(let x = -860 + (r % 2) * 60; x < 1980; x += 120){ wp.moveTo(x, y - 17); wp.lineTo(x + 10, y); wp.lineTo(x, y + 17); wp.lineTo(x - 10, y); wp.closePath(); } A.fillStyle = "rgba(168,205,208,.20)"; A.fill(wp);
      text("SKIPILOT", 540, 420, 186, C.cream, {track:6}); grp(540, 536, -.05, 1, () => text("Free on the App Store", 0, 0, 86, C.ochre, {script:1}));
      // lijst
      F(rect(352, 640, 400, 590, 6), "rgba(0,0,0,.28)"); F(rect(350, 621, 380, 610, 8), C.ochre, Ln("d", 350, 621, 740, 1230, 0, .7)); F(rect(372, 643, 336, 566, 3), C.cream);
      // schouw
      F(rect(90, 1268, 900, 46, 8), C.lwood, Ln("d", 0, 1268, 0, 1320, 0, .7)); F(rect(130, 1314, 820, 470), C.cream, Ln("d", 130, 0, 950, 0, .1, .5)); const br = new Path2D(); for(let y = 1336, r = 0; y < 1770; y += 48, r++) for(let x = 140 - (r % 2) * 50; x < 950; x += 104) br.roundRect(Math.max(136, x), y, Math.min(944, x + 94) - Math.max(136, x), 38, 6); F(br, C.red, Ln("d", 130, 0, 950, 0, 0, .55));
      const fp = (() => { const p = new Path2D(); p.moveTo(270, 1790); p.lineTo(270, 1560); p.bezierCurveTo(270, 1400, 810, 1400, 810, 1560); p.lineTo(810, 1790); p.closePath(); return p; })(); S(fp, C.cream, 34); F(fp, C.ink, Rd("w", 540, 1760, 60, 360, .75 + .2 * fl, 0));
      clip(fp, () => { [[C.red, 1, 300], [C.coral, .74, 240], [C.ochre, .5, 180], [C.snow, .24, 90]].forEach(([c, w, h], j) => { const p = [[540 - 200 * w, 1770]]; for(let k = 0; k <= 8; k++){ const x = 540 - 200 * w + 50 * w * k, e = Math.sin(Math.PI * (k + .5) / 9), up = k % 2 ? 1 : .55; p.push([x + 12 * Math.sin(t * 7 + k * 2 + j), 1750 - h * e * up * (.82 + .2 * Math.sin(t * 9 + k * 1.9 + j * 1.3))]); } p.push([540 + 200 * w, 1770]); F(curve(p, true), c, Ln("w", 0, 1780, 0, 1560, .5, 0)); }); const sp = new Path2D(); for(let k = 0; k < 9; k++){ const a = (((t * .55 + k * .113) % 1) + 1) % 1, x = 540 + Math.sin(k * 5) * 130 + 20 * Math.sin(a * 9 + k), y = 1700 - a * 270; sp.moveTo(x + 5, y); sp.arc(x, y, 5 * (1 - a), 0, TAU); } F(sp, C.ochre); });
      S(poly(400, 1772, 690, 1742), C.dwood, 40); S(poly(390, 1742, 680, 1774), C.wood, 40);
      // op de schouw
      F(rect(176, 1160, 92, 108, 12), C.red, Ln("d", 176, 0, 268, 0, 0, .7)); S(curve([[178, 1184], [146, 1196], [150, 1236], [180, 1242]]), C.red, 13); for(const [x, h] of [[850, 120], [912, 82]]){ F(rect(x - 17, 1268 - h, 34, h), C.cream, Ln("d", x - 17, 0, x + 17, 0, 0, .5)); F(curve([[x, 1268 - h - 58 - 6 * fl], [x + 13, 1268 - h - 20], [x, 1268 - h - 6], [x - 13, 1268 - h - 20]], true), C.ochre, Ln("l", 0, 1268 - h - 40, 0, 1268 - h, 0, .9)); shade(circ(x, 1268 - h - 30, 110), Rd("w", x, 1268 - h - 30, 10, 110, .6, 0)); }
      // vloer, kleed, ski's, kat
      F(rect(-900, 1784, 2900, 1200), C.wood, Ln("d", 0, 1784, 0, 2100, .1, .85), Rd("w", 540, 1800, 50, 520, .6, 0)); F(circ(540, 1880, 470, 70), C.red); S(circ(540, 1880, 420, 56), C.cream, 9); S(circ(540, 1880, 370, 44), C.ochre, 7);
      [[.075, 26, C.ochre], [.035, 74, C.red]].forEach(([r, x, c]) => grp(x, 1830, r, 1, () => { F(curve([[-15, 0], [15, 0], [13, -400], [15, -860], [9, -930], [0, -956], [-9, -930], [-15, -860], [-13, -400]], true), c, Ln("d", -15, 0, 15, 0, 0, .7)); F(rect(-17, -470, 34, 96, 6), C.ink); F(rect(-14, -760, 28, 16), C.cream); F(rect(-14, -730, 28, 8), C.cream); }));
      const br2 = 4 * Math.sin(t * 2.4); F(curve([[646, 1890], [650, 1822 - br2], [730, 1786 - br2], [830, 1800 - br2], [872, 1858], [850, 1896], [740, 1904]], true), C.ink, Ln("w", 640, 0, 780, 0, .65, 0)); F(curve([[610, 1880], [612, 1828], [650, 1808], [692, 1828], [694, 1878], [652, 1900]], true), C.ink, Ln("w", 606, 0, 680, 0, .7, 0)); F(poly(614, 1840, 616, 1786, 646, 1814), C.ink); F(poly(660, 1814, 690, 1786, 692, 1840), C.ink); S(curve([[626, 1858], [634, 1864], [642, 1858]]), C.ochre, 4); S(curve([[662, 1858], [670, 1864], [678, 1858]]), C.ochre, 4); S(curve([[860, 1880], [900, 1896], [860, 1914], [780, 1912], [730, 1906 + 3 * Math.sin(t * 2)]]), C.ink, 22);
    },
    front(t, z){ } };
  return {use, rng, scenes:[s0, s1, s2, s3, s4, s5]};
})();
