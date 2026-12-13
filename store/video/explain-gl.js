// De getekende berg van promo-explain.html, in echt 3D (WebGL, eigen shader, geen bibliotheek).
// Eén hoogtevorm (hgt), daarop pistes als linten, liften als kabels, boompjes in de dalen en een sokkel eromheen.
// De projectie is dezelfde scheve projectie als MTN.proj, zodat alles wat de pagina eroverheen legt (stip, vrienden) precies klopt.
// Schaduwen: per hoekpunt in JavaScript uitgerekend (een straal richting de zon over het hoogteveld) en alleen opnieuw als het licht verandert.
window.MTN = (function(){
  const lerp = (a, b, x) => a + (b - a) * x, clamp = x => Math.max(0, Math.min(1, x));
  // ----- de vorm -----
  const hash = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
  const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return lerp(lerp(hash(i, j), hash(i + 1, j), a), lerp(hash(i, j + 1), hash(i + 1, j + 1), a), b); };
  const g = (x, y, cx, cy, a, s) => a * Math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (s * s));
  function hgt(x, y){ const e = Math.max(0, 1 - Math.pow(Math.hypot(x, y) / 1.22, 6));
    const base = g(x, y, -.3, -.2, 1, .36) + g(x, y, .38, .08, .82, .3) + g(x, y, 0, .62, .3, .42) + g(x, y, -.72, .45, .36, .3) + g(x, y, .7, -.55, .42, .3) + g(x, y, -.1, -.75, .3, .28);
    const rid = 1 - Math.abs(2 * noise(x * 3.1 + 7, y * 3.1 + 3) - 1);                              // kammen
    return e * (base + base * .16 * rid + .035 * noise(x * 7 + 1, y * 7 + 5) + .012 * noise(x * 17, y * 17)) + .02; }
  const P1 = [-.3, -.2], P2 = [.38, .08], MID = [.03, .3], V1 = [-.15, .8], V2 = [.45, .82];
  function curve(pts, n = 16){ const o = [], P = [pts[0], ...pts, pts[pts.length - 1]];              // Catmull-Rom door de punten
    for(let k = 1; k < P.length - 2; k++) for(let q = 0; q < n; q++){ const u = q / n, u2 = u * u, u3 = u2 * u, f = d => .5 * (2 * P[k][d] + (-P[k - 1][d] + P[k + 1][d]) * u + (2 * P[k - 1][d] - 5 * P[k][d] + 4 * P[k + 1][d] - P[k + 2][d]) * u2 + (-P[k - 1][d] + 3 * P[k][d] - 3 * P[k + 1][d] + P[k + 2][d]) * u3); o.push([f(0), f(1)]); }
    o.push(pts[pts.length - 1]); return o.map(([x, y]) => [x, y, hgt(x, y) + .008]); }
  const BLUE = [.23, .55, .94], RED = [.9, .27, .24], BLACK = [.04, .055, .075], GOLD = [1, .77, 0];
  const PISTES = [[BLUE, [P1, [-.55, .05], [-.6, .42], V1]], [RED, [P1, [-.15, .02], MID]], [BLACK, [P2, [.2, .14], MID]], [BLUE, [P2, [.64, .3], [.62, .6], V2]], [BLUE, [MID, [-.06, .55], V1]], [RED, [MID, [.26, .56], V2]],
    [RED, [P1, [-.5, -.45], [-.78, -.15], [-.6, .42]]], [BLACK, [P2, [.55, -.2], [.8, .1], [.62, .6], V2]]].map(([c, p]) => ({col:c, pts:curve(p), black:c === BLACK}));
  const lift = (a, b) => Array.from({length:25}, (_, k) => { const u = k / 24, x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u); return [x, y, Math.max(lerp(hgt(...a), hgt(...b), u), hgt(x, y)) + .045]; });
  const LIFTS = [lift(V1, P1), lift(V2, P2)];
  // de dagroute: eerst over de zwarte piste (ROUTE_A), na "geen buckels" over de blauwe (ROUTE_B); het eerste stuk is gelijk
  const HEAD = [...LIFTS[0], ...PISTES[1].pts, ...PISTES[5].pts, ...LIFTS[1]], ROUTE_A = [...HEAD, ...PISTES[7].pts], ROUTE_B = [...HEAD, ...PISTES[3].pts], SPLIT = HEAD.length / ROUTE_A.length;
  const VALLEY = [...PISTES[1].pts.slice(8), ...PISTES[4].pts];                                    // van halverwege naar het dal
  const along = (pts, u) => { const f = clamp(u) * (pts.length - 1), i = Math.min(pts.length - 2, Math.floor(f)), k = f - i; return [0, 1, 2].map(d => lerp(pts[i][d], pts[i + 1][d], k)); };
  const proj = (C, p) => { const xr = p[0] * C.c - p[1] * C.s, yr = p[0] * C.s + p[1] * C.c; return [540 + xr * C.sc, C.cy + yr * C.sc * C.pt - p[2] * C.hs * C.sc / 400, yr]; };

  // ----- WebGL -----
  const VS = `attribute vec3 aP; attribute vec3 aN; attribute float aU; attribute float aS;
    uniform vec4 uCam; uniform vec2 uSc; uniform float uBias, uPt; varying vec3 vP, vN; varying float vU, vS;
    void main(){ float xr = aP.x * uCam.x - aP.y * uCam.y, yr = aP.x * uCam.y + aP.y * uCam.x;
      float sx = 540. + xr * uSc.x, sy = uSc.y + yr * uSc.x * uCam.z - aP.z * uCam.w * uSc.x, d = (yr * uCam.w + aP.z * uCam.z) / length(uCam.zw);
      gl_Position = vec4(sx / 540. - 1., 1. - sy / 960., -(d + uBias) * .45, 1.); gl_PointSize = uPt * uSc.x / 400.; vP = aP; vN = aN; vU = aU; vS = aS; }`;
  const FS = `precision highp float; varying vec3 vP, vN; varying float vU, vS;
    uniform int uMode; uniform vec3 uL, uCol; uniform float uWarm, uDusk, uFlat, uAlpha, uCut;
    void main(){ vec3 col; float a = 1.;
      if(uMode == 0){ float r = length(vP.xy); if(r > 1.) discard; vec3 n = normalize(vN); float lit = max(dot(n, uL), 0.) * vS;
        vec3 sun = mix(vec3(.97, .985, 1.), vec3(1., .88, .62), uWarm), shade = mix(vec3(.27, .41, .64), vec3(.16, .22, .42), uWarm);
        float k = mix(pow(lit, .8), .52 + .48 * lit, uFlat); col = mix(shade, sun, k);
        float rock = smoothstep(.42, .62, 1. - n.z) * (1. - uFlat * .9); col = mix(col, vec3(.3, .33, .4) * (.55 + .75 * lit), rock * .85);
        float tree = smoothstep(.2, .1, vP.z) * smoothstep(.5, .25, 1. - n.z); col = mix(col, col * vec3(.86, .93, .9), tree * .5);
        float cl = 1. - smoothstep(0., .07, abs(fract(vP.z * 13.) - .5)); col *= 1. - .1 * uFlat * cl;
        col *= .82 + .18 * smoothstep(1., .9, r); col = mix(col, col * vec3(.5, .62, 1.05), uDusk);
      } else if(uMode == 1){ float t = clamp((vP.z + .2) / .26, 0., 1.); col = mix(vec3(.03, .06, .11), vec3(.13, .2, .32), t * t) * (.7 + .5 * max(dot(normalize(vN), uL), 0.)); col = mix(col, col * vec3(.5, .62, 1.05), uDusk);
      } else if(uMode == 2){ if(vU > uCut) discard; col = uCol; a = uAlpha;
      } else { vec2 q = gl_PointCoord * 2. - 1.; float w = (q.y + 1.) * .5; if(abs(q.x) > w * .62 || q.y > .86) discard;
        col = mix(vec3(.1, .3, .22), vec3(.05, .17, .13), w) * (.6 + .6 * vS) * mix(vec3(1.), vec3(1.15, 1.02, .8), uWarm); col = mix(col, col * vec3(.5, .62, 1.05), uDusk); }
      gl_FragColor = vec4(col * a, a); }`;
  let gl, U = {}, mesh, wall, trees, ribbons = {}, shKey = "", N = 180, HM;
  const hm = (x, y) => { const fx = clamp((x + 1) / 2) * N, fy = clamp((y + 1) / 2) * N, i = Math.min(N - 1, Math.floor(fx)), j = Math.min(N - 1, Math.floor(fy)), u = fx - i, v = fy - j, r0 = j * (N + 1) + i, r1 = r0 + N + 1;
    return lerp(lerp(HM[r0], HM[r0 + 1], u), lerp(HM[r1], HM[r1 + 1], u), v); };
  const buf = (data, loc, size, dyn) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, dyn ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW); return {b, loc, size}; };
  const bind = o => { for(const k of ["P", "N", "U", "S"]){ const a = o[k], loc = U["a" + k]; if(a){ gl.bindBuffer(gl.ARRAY_BUFFER, a.b); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, a.size, gl.FLOAT, false, 0, 0); } else { gl.disableVertexAttribArray(loc); gl.vertexAttrib4f(loc, 0, 0, 1, 1); } } };
  function ribbon(pts, w){ const n = pts.length, P = new Float32Array(n * 6), Uu = new Float32Array(n * 2);
    for(let i = 0; i < n; i++){ const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * w / 2, ny = (b[0] - a[0]) / l * w / 2, p = pts[i];
      P.set([p[0] + nx, p[1] + ny, Math.max(p[2], hgt(p[0] + nx, p[1] + ny) + .008), p[0] - nx, p[1] - ny, Math.max(p[2], hgt(p[0] - nx, p[1] - ny) + .008)], i * 6); Uu[i * 2] = Uu[i * 2 + 1] = i / (n - 1); }
    return {P:buf(P, 0, 3), U:buf(Uu, 0, 1), n:n * 2}; }
  function init(canvas){
    gl = canvas.getContext("webgl", {alpha:true, premultipliedAlpha:true, antialias:true, preserveDrawingBuffer:true}); if(!gl) return false;
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if(!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
    for(const a of ["aP", "aN", "aU", "aS"]) U[a] = gl.getAttribLocation(pr, a);
    for(const u of ["uCam", "uSc", "uBias", "uPt", "uMode", "uL", "uCol", "uWarm", "uDusk", "uFlat", "uAlpha", "uCut"]) U[u] = gl.getUniformLocation(pr, u);
    // het terrein
    const M = N + 1, P = new Float32Array(M * M * 3), Nn = new Float32Array(M * M * 3), d = 2 / N; HM = new Float32Array(M * M);
    for(let j = 0; j < M; j++) for(let i = 0; i < M; i++){ const x = -1 + i * d, y = -1 + j * d, h = hgt(x, y), k = j * M + i; HM[k] = h; P.set([x, y, h], k * 3);
      const e = .006, nx = -(hgt(x + e, y) - hgt(x - e, y)) / (2 * e), ny = -(hgt(x, y + e) - hgt(x, y - e)) / (2 * e), l = Math.hypot(nx, ny, 1); Nn.set([nx / l, ny / l, 1 / l], k * 3); }
    const I = new Uint16Array(N * N * 6); let q = 0; for(let j = 0; j < N; j++) for(let i = 0; i < N; i++){ const a = j * M + i; I.set([a, a + 1, a + M, a + 1, a + M + 1, a + M], q); q += 6; }
    mesh = {P:buf(P, 0, 3), N:buf(Nn, 0, 3), S:buf(new Float32Array(M * M).fill(1), 0, 1, true), pos:P, sh:new Float32Array(M * M), n:I.length}; mesh.I = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.I); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW);
    // de sokkel
    const W = 240, wp = new Float32Array((W + 1) * 6), wn = new Float32Array((W + 1) * 6); for(let k = 0; k <= W; k++){ const a = k / W * Math.PI * 2, x = Math.cos(a), y = Math.sin(a); wp.set([x, y, hgt(x, y), x * .97, y * .97, -.2], k * 6); wn.set([x, y, .3, x, y, .3], k * 6); }
    wall = {P:buf(wp, 0, 3), N:buf(wn, 0, 3), n:(W + 1) * 2};
    // boompjes: laag en niet te steil, niet op een piste
    const tp = [], near = (x, y) => PISTES.some(p => p.pts.some(c => Math.hypot(c[0] - x, c[1] - y) < .045)) || LIFTS.some(l => l.some(c => Math.hypot(c[0] - x, c[1] - y) < .03));
    for(let k = 0; tp.length < 520 * 3 && k < 6000; k++){ const x = hash(k, 1) * 2 - 1, y = hash(k, 2) * 2 - 1, h = hgt(x, y); if(Math.hypot(x, y) > .95 || h > .3 || h < .04) continue;
      const sl = Math.hypot(hgt(x + .01, y) - h, hgt(x, y + .01) - h) / .01; if(sl > .9 || near(x, y) || noise(x * 4 + 9, y * 4) < .42) continue; tp.push(x, y, h + .016); }
    trees = {P:buf(new Float32Array(tp), 0, 3), S:buf(new Float32Array(tp.length / 3).fill(1), 0, 1, true), pos:tp, n:tp.length / 3};
    ribbons.pistes = PISTES.map(p => ribbon(p.pts, .02)); ribbons.lifts = LIFTS.map(l => ribbon(l, .007)); ribbons.A = ribbon(ROUTE_A, .03); ribbons.Ag = ribbon(ROUTE_A, .075); ribbons.B = ribbon(ROUTE_B, .03); ribbons.Bg = ribbon(ROUTE_B, .075); ribbons.V = ribbon(VALLEY, .03); ribbons.Vg = ribbon(VALLEY, .075);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(0, 0, 0, 0); return true;
  }
  function shadows(L){ const key = L.map(v => v.toFixed(3)).join(); if(key === shKey) return; shKey = key;
    const cast = (x, y, z) => { let s = 1; for(let i = 1; i <= 30; i++){ const px = x + L[0] * .028 * i, py = y + L[1] * .028 * i; if(px * px + py * py > 1.1) break; s = Math.min(s, clamp((z + L[2] * .028 * i - hm(px, py)) * 16 + 1)); if(s <= 0) break; } return s; };
    const P = mesh.pos, S = mesh.sh; for(let k = 0; k < S.length; k++) S[k] = cast(P[k * 3], P[k * 3 + 1], P[k * 3 + 2] + .004);
    gl.bindBuffer(gl.ARRAY_BUFFER, mesh.S.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, S);
    const T = new Float32Array(trees.n); for(let k = 0; k < trees.n; k++) T[k] = cast(trees.pos[k * 3], trees.pos[k * 3 + 1], trees.pos[k * 3 + 2]) * .7 + .3; gl.bindBuffer(gl.ARRAY_BUFFER, trees.S.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, T); }
  // o: {light:[x,y,z], warm, dusk, flat, draw, black, lifts, a:[deel, sterkte], b:[deel, sterkte], valley, trees}
  function draw(C, o){
    const l = Math.hypot(...o.light), L = o.light.map(v => v / l); shadows(L);
    gl.viewport(0, 0, 1080, 1920); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniform4f(U.uCam, C.c, C.s, C.pt, C.hs / 400); gl.uniform2f(U.uSc, C.sc, C.cy); gl.uniform3fv(U.uL, L); gl.uniform1f(U.uWarm, o.warm || 0); gl.uniform1f(U.uDusk, o.dusk || 0); gl.uniform1f(U.uFlat, o.flat || 0);
    gl.depthMask(true); gl.uniform1f(U.uBias, 0); gl.uniform1i(U.uMode, 1); bind(wall); gl.drawArrays(gl.TRIANGLE_STRIP, 0, wall.n);
    gl.uniform1i(U.uMode, 0); bind(mesh); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.I); gl.drawElements(gl.TRIANGLES, mesh.n, gl.UNSIGNED_SHORT, 0);
    gl.uniform1i(U.uMode, 2);
    const strip = (r, col, alpha, cut, bias, write = true) => { if(alpha <= 0 || cut <= 0) return; gl.depthMask(write); gl.uniform1f(U.uBias, bias); gl.uniform3fv(U.uCol, col); gl.uniform1f(U.uAlpha, alpha); gl.uniform1f(U.uCut, cut); bind(r); gl.drawArrays(gl.TRIANGLE_STRIP, 0, r.n); };
    PISTES.forEach((p, i) => strip(ribbons.pistes[i], p.col, p.black ? o.black : 1, clamp(o.draw - i * .09) * 1.001, .012));
    ribbons.lifts.forEach(r => strip(r, [1, 1, 1], .85 * (o.lifts || 0), 2, .012));
    for(const [r, rg, v] of [[ribbons.A, ribbons.Ag, o.a], [ribbons.B, ribbons.Bg, o.b], [ribbons.V, ribbons.Vg, o.valley && [o.valley, 1]]]) if(v && v[0] > 0 && v[1] > 0){ strip(rg, GOLD, .26 * v[1], v[0], .02, false); strip(r, GOLD, v[1], v[0], .024); }
    gl.depthMask(true); gl.uniform1f(U.uBias, .004); gl.uniform1i(U.uMode, 3); gl.uniform1f(U.uPt, 26 * (o.trees == null ? 1 : o.trees)); bind(trees); if(o.trees !== 0) gl.drawArrays(gl.POINTS, 0, trees.n);
  }
  return {hgt, PISTES, LIFTS, ROUTE_A, ROUTE_B, VALLEY, SPLIT, P1, P2, MID, V1, V2, along, proj, init, draw};
})();
