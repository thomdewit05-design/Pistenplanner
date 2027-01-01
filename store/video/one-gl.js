// De 3D-weergave van de film "One line" (promo-one.html): WebGL2, eigen shaders, geen bibliotheek.
// Terrein: het echte hoogteveld uit one-terrain.js (tools/promo-one-terrain.py), met een echte perspectiefcamera.
// Licht: zon met slagschaduwen (per hoekpunt, een straal over het hoogteveld), hemellicht met omgevingsschaduw, hoogtenevel.
// Pistes en route: linten op het terrein. Telefoon en Watch: afgeronde 3D-vormen met een getekend scherm als textuur.
// Nabewerking: scherptediepte (afstand in het alfakanaal), gloed, kleurcurve, vignet en korrel.
// Wereld: x naar het oosten, y naar het zuiden, z omhoog, alles in kilometers; de hoogte is EX keer overdreven.
window.ONE = (function(){
  const T = window.TERRAIN, N = T.n, KM = T.km, EX = 1.3, W = 1080, H = 1920;
  const lerp = (a, b, x) => a + (b - a) * x, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  // ----- hoogteveld -----
  const raw = Uint8Array.from(atob(T.h), c => c.charCodeAt(0)), q16 = new Uint16Array(raw.buffer), HM = new Float32Array(N * N);
  for(let i = 0; i < N * N; i++) HM[i] = (T.zmin + q16[i] / 65535 * (T.zmax - T.zmin)) / 1000 * EX;
  const cell = KM / (N - 1), w2g = v => (v / KM + .5) * (N - 1);
  function hgt(x, y){ const fx = clamp(w2g(x), 0, N - 1.001), fy = clamp(w2g(y), 0, N - 1.001), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, k = j * N + i;
    return (HM[k] * (1 - u) + HM[k + 1] * u) * (1 - v) + (HM[k + N] * (1 - u) + HM[k + N + 1] * u) * v; }
  const world = p => { const x = (p[0] - .5) * KM, y = (p[1] - .5) * KM; return [x, y, hgt(x, y)]; };
  function dense(pts, step = .04){ const o = [];                                     // punten om de ±40 m, zodat een lint het terrein volgt
    for(let i = 0; i < pts.length - 1; i++){ const a = pts[i], b = pts[i + 1], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
      for(let k = 0; k < n; k++){ const x = lerp(a[0], b[0], k / n), y = lerp(a[1], b[1], k / n); o.push([x, y, hgt(x, y)]); } }
    const l = pts[pts.length - 1]; o.push([l[0], l[1], hgt(l[0], l[1])]); return o; }
  const smooth = (pts, r) => pts.map((p, i) => { let s = [0, 0, 0], n = 0; for(let k = Math.max(0, i - r); k <= Math.min(pts.length - 1, i + r); k++){ s[0] += pts[k][0]; s[1] += pts[k][1]; s[2] += pts[k][2]; n++; } return s.map(v => v / n); });
  const ROUTE = dense(T.route.map(p => world(p)));
  const along = (pts, u) => { const f = clamp(u) * (pts.length - 1), i = Math.min(pts.length - 2, f | 0), k = f - i; return [0, 1, 2].map(d => lerp(pts[i][d], pts[i + 1][d], k)); };

  // ----- matrices (kolomsgewijs) -----
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
  const mul = (a, b) => { const o = new Float32Array(16); for(let c = 0; c < 4; c++) for(let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
  const persp = (fov, near, far) => { const f = 1 / Math.tan(fov / 2), o = new Float32Array(16); o[0] = f / (W / H); o[5] = f; o[10] = (far + near) / (near - far); o[11] = -1; o[14] = 2 * far * near / (near - far); return o; };
  function basis(eye, at, roll = 0){ const f = norm(sub(at, eye)); let r = norm(cross(f, [0, 0, 1])), u = cross(r, f);
    if(roll){ const c = Math.cos(roll), s = Math.sin(roll), r2 = r.map((v, i) => v * c + u[i] * s); u = u.map((v, i) => v * c - r[i] * s); r = r2; } return {f, r, u}; }
  const view = (eye, B) => new Float32Array([B.r[0], B.u[0], -B.f[0], 0, B.r[1], B.u[1], -B.f[1], 0, B.r[2], B.u[2], -B.f[2], 0, -dot(B.r, eye), -dot(B.u, eye), dot(B.f, eye), 1]);
  const rotX = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); };
  const rotY = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); };
  const rotZ = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); };
  const trs = (x, y, z, s) => new Float32Array([s, 0, 0, 0, 0, s, 0, 0, 0, 0, s, 0, x, y, z, 1]);

  // ----- het licht per uur van de dag -----
  // [uur, zon (kleur), zenit, horizon, hemellicht, nevel, sterren, belichting]
  const LOOK = [
    [6.6, [.9, .35, .2], [.02, .04, .1], [.16, .14, .22], [.05, .08, .16], .028, 1, 1.15],
    [7.5, [1.9, .95, .5], [.07, .16, .36], [.95, .55, .42], [.16, .22, .38], .03, .25, 1.05],
    [9.0, [1.7, 1.45, 1.15], [.12, .32, .68], [.72, .82, .95], [.3, .42, .62], .016, 0, 1],
    [12.5, [1.55, 1.5, 1.42], [.1, .33, .78], [.62, .78, .98], [.36, .48, .68], .01, 0, 1],
    [15.5, [1.8, 1.3, .8], [.1, .27, .62], [.95, .76, .56], [.3, .38, .56], .016, 0, 1],
    [16.8, [1.9, .8, .38], [.06, .13, .34], [1., .5, .3], [.16, .2, .36], .024, .1, 1.05],
    [18.2, [.5, .25, .3], [.015, .03, .09], [.1, .1, .2], [.05, .08, .17], .026, 1, 1.25]];
  function look(h){ let i = 0; while(i < LOOK.length - 2 && h > LOOK[i + 1][0]) i++; const a = LOOK[i], b = LOOK[i + 1], k = clamp((h - a[0]) / (b[0] - a[0])), mix = j => typeof a[j] === "number" ? lerp(a[j], b[j], k) : a[j].map((v, d) => lerp(v, b[j][d], k));
    const az = lerp(112, 248, clamp((h - 7) / 10)) * Math.PI / 180, el = (Math.sin(Math.PI * clamp((h - 6.9) / 10.2)) * 27 + (h < 6.9 || h > 17.1 ? -3 : .8)) * Math.PI / 180;
    return {sunDir:[Math.sin(az) * Math.cos(el), -Math.cos(az) * Math.cos(el), Math.sin(el)], sun:mix(1), zen:mix(2), hor:mix(3), amb:mix(4), fog:mix(5), night:mix(6), expo:mix(7)}; }

  // ----- shaders -----
  const VS = `#version 300 es
    precision highp float; precision highp int;
    layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in float aS; layout(location=3) in float aA; layout(location=4) in vec3 aC; layout(location=5) in float aU; layout(location=6) in vec2 aT;
    uniform mat4 uVP, uM; uniform int uMode; uniform vec3 uEye; uniform vec4 uRib;
    out vec3 vP, vN, vC; out float vS, vA, vU; out vec2 vT;
    void main(){ vec3 p = aP; vN = aN; vS = aS; vA = aA; vC = aC; vU = aU; vT = aT;
      if(uMode == 2){ float d = length(aP - uEye); p += vec3(aN.xy, 0.) * aS * uRib.x * clamp(d / uRib.y, uRib.z, 1.); p.z += uRib.w * clamp(d / 6., .25, 1.); gl_Position = uVP * vec4(p, 1.); }
      else if(uMode == 3){ gl_Position = vec4(aP.xy, .9999, 1.); vT = aP.xy; }
      else if(uMode == 4){ vec4 w = uM * vec4(aP, 1.); p = w.xyz; vN = mat3(uM) * aN; gl_Position = uVP * w; }
      else gl_Position = uVP * vec4(p, 1.);
      vP = p; }`;
  const FS = `#version 300 es
    precision highp float; precision highp int; in vec3 vP, vN, vC; in float vS, vA, vU; in vec2 vT; out vec4 o;
    uniform int uMode; uniform vec3 uEye, uL, uSun, uZen, uHor, uAmb, uR, uUp, uF, uCol; uniform vec2 uTan; uniform float uFog, uNight, uCut, uAlpha, uTime, uSoft, uFocus, uEm; uniform vec4 uScr; uniform sampler2D uTex;
    float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p){ float a = .5, s = 0.; for(int i = 0; i < 4; i++){ s += a * ns(p); p = p * 2.03 + 11.; a *= .5; } return s; }
    vec3 sky(vec3 d){ float e = max(d.z, 0.), s = max(dot(d, uL), 0.); vec3 c = mix(uHor, uZen, pow(e, .42)); return c + uSun * (pow(s, 5.) * .16 + pow(s, 48.) * .45); }
    float fogK(vec3 p){ float d = length(p - uEye), m = .5 * (p.z + uEye.z); return 1. - exp(-d * (uFog * (.25 + 2.2 * exp(-max(m - 1.9, 0.) / .9)))); }
    vec3 fogC(vec3 p){ vec3 d = normalize(p - uEye); return mix(uHor, uZen, .18) + uSun * pow(max(dot(d, uL), 0.), 6.) * .3; }
    void main(){
      if(uMode == 0){ vec3 n = normalize(vN); float dist = length(vP - uEye); vec2 q = vP.xy;
        float f0 = fbm(q * 9.), fx = fbm((q + vec2(.03, 0.)) * 9.), fy = fbm((q + vec2(0., .03)) * 9.), g0 = fbm(q * 60.), gx = fbm((q + vec2(.004, 0.)) * 60.), gy = fbm((q + vec2(0., .004)) * 60.);
        float near = 1. - smoothstep(.3, 4., dist); n = normalize(n + vec3(f0 - fx, f0 - fy, 0.) * 1.6 * (1.2 - n.z) + vec3(g0 - gx, g0 - gy, 0.) * .9 * near);
        float slope = 1. - n.z, nz = fbm(q * 4.), zkm = vP.z / ${EX.toFixed(2)};
        float rock = smoothstep(.36, .5, slope + (nz - .5) * .2 + (f0 - .5) * .12);
        float forest = (1. - smoothstep(2.05, 2.4, zkm + (nz - .5) * .3)) * (1. - smoothstep(.25, .5, slope)) * smoothstep(.46, .58, fbm(q * 2.6 + 7.));
        vec3 alb = vec3(.86, .9, .96); alb = mix(alb, vec3(.6, .78, .92), smoothstep(3.1, 3.9, zkm) * (1. - rock) * .25);
        alb = mix(alb, mix(vec3(.1, .1, .115), vec3(.21, .2, .205), fbm(q * 26.)), rock); alb = mix(alb, mix(vec3(.035, .07, .055), vec3(.4, .46, .5), .3 * g0), forest * .9);
        float ndl = max(dot(n, uL), 0.), sh = vS;
        vec3 col = alb * (uSun * ndl * sh * 1.25 + uAmb * (.3 + .7 * n.z) * vA + uSun * .05 * vA);
        vec3 V = normalize(uEye - vP); float sp = pow(max(dot(reflect(-uL, n), V), 0.), 20.), gl = step(.988, h2(floor(q * 1400.) + floor(V.xy * 24.)));
        col += uSun * sh * (1. - rock) * (1. - forest) * (sp * .28 + gl * sp * near * 4.);
        col = mix(col, fogC(vP), fogK(vP)); o = vec4(col * .5, clamp(dist / 40., 0., 1.));
      } else if(uMode == 2){ float m = 1. - smoothstep(uCut - .03, uCut, vU), e = pow(clamp(1. - abs(vS), 0., 1.), uSoft), k = 1. - fogK(vP);
        o = vec4(vC * uCol * uEm * .5 * k, uAlpha * m * e * (.3 + .7 * k));
      } else if(uMode == 3){ vec3 d = normalize(uF + uR * vT.x * uTan.x + uUp * vT.y * uTan.y); vec3 c = sky(d) + uSun * pow(max(dot(d, uL), 0.), 1500.) * 6.;
        if(d.z > 0.){ vec2 s = d.xy / (d.z + .25) * 160.; c += uNight * step(.9965, h2(floor(s))) * (.4 + .6 * h2(floor(s) + 3.)) * smoothstep(0., .25, d.z); }
        if(d.z < 0.) c = mix(c, fogC(uEye + d), clamp(-d.z * 6., 0., 1.));
        o = vec4(c * .5, 1.);
      } else { vec3 n = normalize(vN), r = reflect(vec3(0., 0., -1.), n); float t = r.y * .5 + .5;
        vec3 env = mix(uHor * .35 + .02, uZen * 1.1 + .25, smoothstep(.1, .95, t)) + (uSun * .5 + .5) * pow(max(dot(r, normalize(vec3(.45, .65, .6))), 0.), 24.) * 1.8; vec3 col;
        if(vS < .5) col = uCol * env * 1.25 + pow(max(dot(n, normalize(vec3(-.5, .6, .62))), 0.), 10.) * .2;
        else if(vS < 1.5){ vec2 p = abs(vT * 2. - 1.) * uScr.xy; vec2 dd = max(p - (uScr.xy - uScr.z), 0.); float in_ = step(length(dd), uScr.z) * step(p.x, uScr.x) * step(p.y, uScr.y);
          vec2 uv = (vT - .5) / uScr.w + .5; vec3 scr = texture(uTex, vec2(uv.x, 1. - uv.y)).rgb * step(abs(uv.x - .5), .5) * step(abs(uv.y - .5), .5);
          float fr = pow(1. - max(n.z, 0.), 3.); col = scr * scr * uEm * in_ + env * (.035 + .5 * fr) + .05 * (1. - smoothstep(0., .06, abs(vT.x + vT.y * .6 - .55 - uTime))); }
        else col = uCol * .5 * (.2 + .8 * max(dot(n, normalize(vec3(.3, .6, .7))), 0.)) + env * .04;
        o = vec4(col * .5 * uAlpha, uFocus); }
    }`;
  const PV = `#version 300 es
    layout(location=0) in vec3 aP; out vec2 vT; void main(){ vT = aP.xy * .5 + .5; gl_Position = vec4(aP.xy, 0., 1.); }`;
  const PF = `#version 300 es
    precision highp float; in vec2 vT; out vec4 o; uniform sampler2D uTex, uBloom; uniform int uPass; uniform vec2 uPx; uniform float uFocus, uAper, uExpo, uTime, uFade; uniform vec3 uTint;
    float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    vec3 aces(vec3 x){ return clamp(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0., 1.); }
    void main(){
      if(uPass == 0){ vec3 c = texture(uTex, vT).rgb * 2.; float l = dot(c, vec3(.3, .59, .11)); o = vec4(c * max(l - 1.05, 0.) / max(l, .001) * .5, 1.); }
      else if(uPass == 1 || uPass == 2){ vec2 d = uPass == 1 ? vec2(uPx.x, 0.) : vec2(0., uPx.y); vec3 c = vec3(0.); float w = 0.;
        for(int i = -6; i <= 6; i++){ float k = exp(-float(i * i) / 14.); c += texture(uTex, vT + d * float(i) * 1.6).rgb * k; w += k; } o = vec4(c / w, 1.); }
      else { vec4 s = texture(uTex, vT); float coc = clamp(abs(s.a - uFocus) * uAper, 0., 1.) * 14.; vec3 c = s.rgb; float w = 1.;
        if(coc > .6) for(int i = 0; i < 20; i++){ float a = float(i) * 2.39996, r = sqrt((float(i) + .5) / 20.) * coc; vec4 t = texture(uTex, vT + vec2(cos(a), sin(a)) * r * uPx);
          float k = step(.3, clamp(abs(t.a - uFocus) * uAper, 0., 1.) * 14. / max(r, .5)); c += t.rgb * k; w += k; }
        c = c / w * 2. + texture(uBloom, vT).rgb * 1.6; c *= uExpo; vec2 v = vT - .5; c *= 1. - dot(v, v) * .75;
        c = aces(c * uTint); c = pow(c, vec3(1. / 2.2)); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.08); c = (c - .5) * 1.05 + .5;
        c += (h2(vT * vec2(1080., 1920.) + uTime * 61.) - .5) * .035; o = vec4(c * uFade, 1.); }
    }`;

  let gl, pr, pp, U = {}, UP = {}, terrain, quad, runs, route, routeN, dev = {}, tex = {}, fb = {}, shKey = "", cam = null;
  const vao = (attrs, idx) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); const o = {v, b:{}};
    for(const [loc, size, data, dyn] of attrs){ const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, dyn ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); o.b[loc] = b; }
    if(idx){ const b = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW); o.n = idx.length; } gl.bindVertexArray(null); return o; };
  function program(vs, fs, names){ const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if(!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if(!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for(const n of names) u[n] = gl.getUniformLocation(p, n); return [p, u]; }
  function target(w, h, ms){ const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); const o = {f, w, h};
    if(ms){ const c = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, c); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, ms, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, c);
      const d = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, d); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, ms, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, d); }
    else { o.t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, o.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      for(const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, o.t, 0); }
    return o; }

  // een lint: per stukje vier hoekpunten (midden, dwarsrichting, kant), zodat de breedte in de shader met de afstand mee kan schalen
  function ribbon(lines){ const P = [], Nn = [], S = [], C = [], Uu = [], I = []; let v = 0;
    for(const {pts, col, u0, u1} of lines) for(let i = 0; i < pts.length - 1; i++){ const a = pts[i], b = pts[i + 1], pa = pts[Math.max(0, i - 1)], nb = pts[Math.min(pts.length - 1, i + 2)];
      const d0 = norm([b[0] - pa[0], b[1] - pa[1], 0]), d1 = norm([nb[0] - a[0], nb[1] - a[1], 0]);
      for(const [p, d, k] of [[a, d0, i], [b, d1, i + 1]]) for(const s of [-1, 1]){ P.push(...p); Nn.push(-d[1], d[0], 0); S.push(s); C.push(...col); Uu.push(lerp(u0, u1, k / (pts.length - 1))); }
      I.push(v, v + 1, v + 2, v + 1, v + 3, v + 2); v += 4; }
    return vao([[0, 3, new Float32Array(P)], [1, 3, new Float32Array(Nn)], [2, 1, new Float32Array(S)], [4, 3, new Float32Array(C)], [5, 1, new Float32Array(Uu)]], new Uint32Array(I)); }

  // een afgeronde doos (telefoon, Watch-kast, bandje): voorkant met uv (deel 1), rand en achterkant (deel `part`)
  function box(w, h, d, r, bev, part, P, Nn, S, Tt, I, off = [0, 0, 0], tilt = 0){ const seg = 10, ring = [], base = P.length / 3;
    for(let c = 0; c < 4; c++) for(let k = 0; k <= seg; k++){ const a = (c + k / seg) * Math.PI / 2, cx = (c === 0 || c === 3 ? 1 : -1) * (w / 2 - r), cy = (c < 2 ? 1 : -1) * (h / 2 - r); ring.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r, Math.cos(a), Math.sin(a)]); }
    const R = ring.length, rows = [[1 - bev / Math.min(w, h) * 2, d / 2, .25], [1, d / 2 - bev, .9], [1, -d / 2 + bev, .9], [1 - bev / Math.min(w, h) * 2, -d / 2, .25]], ct = Math.cos(tilt), st = Math.sin(tilt);
    const put = (x, y, z, nx, ny, nz, s, u, v) => { P.push(off[0] + x, off[1] + y * ct - z * st, off[2] + y * st + z * ct); Nn.push(nx, ny * ct - nz * st, ny * st + nz * ct); S.push(s); Tt.push(u, v); };
    rows.forEach(([sc, z, side], ri) => { const nz = (ri < 2 ? 1 : -1) * Math.sqrt(1 - side * side); for(const [x, y, nx, ny] of ring) put(x * sc, y * sc, z, nx * side, ny * side, nz, part, 0, 0); });
    for(let ri = 0; ri < 3; ri++) for(let k = 0; k < R; k++){ const a = base + ri * R + k, b = base + ri * R + (k + 1) % R; I.push(a, b, a + R, b, b + R, a + R); }
    for(const [z, nz, s, ri] of [[d / 2, 1, part === 0 ? 1 : part, 0], [-d / 2, -1, part, 3]]){ const c0 = P.length / 3, sc = rows[ri][0]; put(0, 0, z, 0, 0, nz, s, .5, .5);
      for(const [x, y] of ring) put(x * sc, y * sc, z, 0, 0, nz, s, x * sc / w + .5, y * sc / h + .5); for(let k = 0; k < R; k++) I.push(c0, c0 + 1 + k, c0 + 1 + (k + 1) % R); } }
  function device(parts){ const P = [], Nn = [], S = [], Tt = [], I = []; for(const p of parts) box(...p.slice(0, 6), P, Nn, S, Tt, I, p[6], p[7]);
    return vao([[0, 3, new Float32Array(P)], [1, 3, new Float32Array(Nn)], [2, 1, new Float32Array(S)], [6, 2, new Float32Array(Tt)]], new Uint32Array(I)); }

  function init(canvas){
    gl = canvas.getContext("webgl2", {alpha:false, antialias:false, preserveDrawingBuffer:true}); if(!gl) return false;
    [pr, U] = program(VS, FS, ["uVP", "uM", "uMode", "uEye", "uRib", "uL", "uSun", "uZen", "uHor", "uAmb", "uR", "uUp", "uF", "uCol", "uTan", "uFog", "uNight", "uCut", "uAlpha", "uTime", "uSoft", "uFocus", "uEm", "uScr", "uTex"]);
    [pp, UP] = program(PV, PF, ["uTex", "uBloom", "uPass", "uPx", "uFocus", "uAper", "uExpo", "uTime", "uFade", "uTint"]);
    // terrein: posities, normalen en omgevingsschaduw (hoe diep een punt onder zijn omgeving ligt)
    const P = new Float32Array(N * N * 3), Nn = new Float32Array(N * N * 3), AO = new Float32Array(N * N), at = (i, j) => HM[clamp(j, 0, N - 1) * N + clamp(i, 0, N - 1)];
    for(let j = 0; j < N; j++) for(let i = 0; i < N; i++){ const k = j * N + i; P.set([(i / (N - 1) - .5) * KM, (j / (N - 1) - .5) * KM, HM[k]], k * 3);
      const nx = -(at(i + 1, j) - at(i - 1, j)) / (2 * cell), ny = -(at(i, j + 1) - at(i, j - 1)) / (2 * cell), l = Math.hypot(nx, ny, 1); Nn.set([nx / l, ny / l, 1 / l], k * 3);
      let s = 0, n = 0; for(const r of [3, 7, 14]) for(let a = 0; a < 8; a++){ s += at(i + Math.round(Math.cos(a * Math.PI / 4) * r), j + Math.round(Math.sin(a * Math.PI / 4) * r)) - HM[k]; n += r * cell; } AO[k] = clamp(1 - s / n * 1.6, .35, 1); }
    const I = new Uint32Array((N - 1) * (N - 1) * 6); let q = 0; for(let j = 0; j < N - 1; j++) for(let i = 0; i < N - 1; i++){ const a = j * N + i; I.set([a, a + 1, a + N, a + 1, a + N + 1, a + N], q); q += 6; }
    terrain = vao([[0, 3, P], [1, 3, Nn], [2, 1, new Float32Array(N * N).fill(1), true], [3, 1, AO]], I); terrain.sh = new Float32Array(N * N);
    quad = vao([[0, 3, new Float32Array([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0])]]);
    // pistes: kleur per moeilijkheid, volgorde van oplichten van hoog naar laag
    const COL = {g:[.1, .75, .3], b:[.16, .5, 1], r:[1, .2, .16], s:[.02, .02, .03]}, zr = (T.zmax - T.zmin) / 1000 * EX, z0 = T.zmin / 1000 * EX;
    runs = ribbon(T.runs.map((r, k) => { const pts = dense(r.p.map(world)), u = clamp(1 - (pts[0][2] - z0) / zr * 1.15) * .8 + ((k * 7919) % 97) / 97 * .1; return {pts, col:COL[r.d] || COL.b, u0:u, u1:u + .1}; }));
    route = ribbon([{pts:ROUTE, col:[1, .78, .1], u0:0, u1:1}]);
    // Watch: kast, twee bandjes (naar achteren gebogen) en de kroon; telefoon: één kast
    dev.watch = device([[1, 1.2, .3, .3, .07, 0], [.74, .9, .1, .1, .03, 2, [0, .9, -.24], -.62], [.74, .9, .1, .1, .03, 2, [0, -.9, -.24], .62], [.1, .22, .2, .05, .02, .2, [.53, .22, 0], 0]]);
    dev.phone = device([[1, 2.06, .1, .15, .03, 0]]);
    for(const k of ["watch", "phone"]){ tex[k] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex[k]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
      for(const [a, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, v); }
    fb.ms = target(W, H, Math.min(4, gl.getParameter(gl.MAX_SAMPLES))); fb.res = target(W, H); fb.a = target(W / 4, H / 4); fb.b = target(W / 4, H / 4);
    return true; }

  // slagschaduw per hoekpunt: een straal naar de zon over het hoogteveld; alleen opnieuw als de zon verschoven is
  function shadows(L){ const key = L.map(v => v.toFixed(3)).join(); if(key === shKey) return; shKey = key; const S = terrain.sh, hl = Math.hypot(L[0], L[1]) || 1e-6, dx = L[0] / hl / cell, dy = L[1] / hl / cell, tz = L[2] / hl;
    for(let j = 0; j < N; j++) for(let i = 0; i < N; i++){ const z = HM[j * N + i]; let m = 1, s = cell * 1.5;
      for(let k = 0; k < 44 && m > 0; k++){ const x = i + dx * s, y = j + dy * s; if(x < 0 || y < 0 || x > N - 1.01 || y > N - 1.01) break;
        const xi = x | 0, yi = y | 0, u = x - xi, v = y - yi, q = yi * N + xi, h = (HM[q] * (1 - u) + HM[q + 1] * u) * (1 - v) + (HM[q + N] * (1 - u) + HM[q + N + 1] * u) * v;
        m = Math.min(m, (z + s * tz - h) / s * 9 + .55); s *= 1.13; }
      S[j * N + i] = clamp(m); }
    gl.bindBuffer(gl.ARRAY_BUFFER, terrain.b[2]); gl.bufferSubData(gl.ARRAY_BUFFER, 0, S); }

  function screen(kind, canvas){ gl.bindTexture(gl.TEXTURE_2D, tex[kind]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas); }
  const project = p => { const c = cam; if(!c) return [0, 0, -1]; const m = c.vp, x = m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], y = m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
    return [(x / w * .5 + .5) * W, (.5 - y / w * .5) * H, w]; };

  // o = {eye, at, roll, fov (graden), hour, runs:[cut, alpha], route:[cut, alpha], focus (km), aper, fade, time, tint, device:{kind, rot:[x, y, z], pos:[x, y], size, alpha, em}}
  function draw(o){ const Lk = look(o.hour), B = basis(o.eye, o.at, o.roll || 0), fov = (o.fov || 40) * Math.PI / 180, vp = mul(persp(fov, .02, 90), view(o.eye, B)); cam = {vp};
    shadows(Lk.sunDir);
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb.ms.f); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND); gl.depthMask(true);
    gl.useProgram(pr); gl.uniformMatrix4fv(U.uVP, false, vp); gl.uniform3fv(U.uEye, o.eye); gl.uniform3fv(U.uL, Lk.sunDir); gl.uniform3fv(U.uSun, Lk.sun); gl.uniform3fv(U.uZen, Lk.zen); gl.uniform3fv(U.uHor, Lk.hor); gl.uniform3fv(U.uAmb, Lk.amb);
    gl.uniform1f(U.uFog, Lk.fog * (o.fog ?? 1)); gl.uniform1f(U.uNight, Lk.night); gl.uniform1f(U.uTime, o.time || 0); gl.uniform3fv(U.uR, B.r); gl.uniform3fv(U.uUp, B.u); gl.uniform3fv(U.uF, B.f); gl.uniform2f(U.uTan, Math.tan(fov / 2) * W / H, Math.tan(fov / 2));
    gl.uniform1i(U.uMode, 0); gl.bindVertexArray(terrain.v); gl.drawElements(gl.TRIANGLES, terrain.n, gl.UNSIGNED_INT, 0);
    gl.uniform1i(U.uMode, 3); gl.bindVertexArray(quad.v); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    // linten: eerst een brede gloed (opgeteld), dan de kern (dekkend); de afstand in het alfakanaal blijft staan
    gl.depthMask(false); gl.enable(gl.BLEND); gl.uniform1i(U.uMode, 2);
    const rib = (obj, cut, alpha, w, col, em, glow) => { if(alpha <= .002) return; gl.bindVertexArray(obj.v); gl.uniform1f(U.uCut, cut * 1.03); gl.uniform3fv(U.uCol, col);
      if(glow){ gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE, gl.ZERO, gl.ONE); gl.uniform4f(U.uRib, w * 4.5, 9, .16, .03); gl.uniform1f(U.uSoft, 2.2); gl.uniform1f(U.uAlpha, alpha * glow); gl.uniform1f(U.uEm, em); gl.drawElements(gl.TRIANGLES, obj.n, gl.UNSIGNED_INT, 0); }
      gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); gl.uniform4f(U.uRib, w, 9, .16, .03); gl.uniform1f(U.uSoft, .35); gl.uniform1f(U.uAlpha, alpha); gl.uniform1f(U.uEm, em); gl.drawElements(gl.TRIANGLES, obj.n, gl.UNSIGNED_INT, 0); };
    const dayK = clamp(Lk.sun[1]);                                                                    // overdag minder gloed, bij schemer meer
    if(o.runs) rib(runs, o.runs[0], o.runs[1], .034, [1, 1, 1], lerp(1.7, .8, dayK), lerp(.5, .1, dayK));
    if(o.route) rib(route, o.route[0], o.route[1], o.routeW || .05, [1, 1, 1], lerp(2.4, 1.5, dayK), lerp(.7, .25, dayK));
    gl.disable(gl.BLEND); gl.depthMask(true);
    if(o.device && o.device.alpha > .002){ const d = o.device, dist = 9, f2 = 18 * Math.PI / 180, pxu = 2 * dist * Math.tan(f2 / 2) / H;                  // pxu: wereldmaat per beeldpunt op de afstand van het toestel
      const m = mul(trs((d.pos[0] - W / 2) * pxu, (H / 2 - d.pos[1]) * pxu, -dist, d.size * pxu), mul(rotZ(d.rot[2] || 0), mul(rotX(d.rot[0] || 0), rotY(d.rot[1] || 0))));
      gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniform1i(U.uMode, 4); gl.uniformMatrix4fv(U.uVP, false, persp(f2, .5, 50)); gl.uniformMatrix4fv(U.uM, false, m);
      gl.uniform3fv(U.uCol, d.kind === "watch" ? [.16, .17, .19] : [.55, .57, .6]); gl.uniform1f(U.uAlpha, 1); gl.uniform1f(U.uEm, d.em ?? 1.6); gl.uniform1f(U.uFocus, (o.focus ?? 4) / 40);
      gl.uniform4f(U.uScr, ...(d.kind === "watch" ? [.86, .88, .22, .86] : [.93, .965, .12, .93])); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex[d.kind]); gl.uniform1i(U.uTex, 0);
      gl.bindVertexArray(dev[d.kind].v); gl.drawElements(gl.TRIANGLES, dev[d.kind].n, gl.UNSIGNED_INT, 0); }
    // nabewerking
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fb.ms.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, fb.res.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    gl.disable(gl.DEPTH_TEST); gl.useProgram(pp); gl.bindVertexArray(quad.v); gl.activeTexture(gl.TEXTURE0); gl.uniform1i(UP.uTex, 0); gl.uniform1i(UP.uBloom, 1);
    const pass = (n, src, dst) => { gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.viewport(0, 0, dst ? dst.w : W, dst ? dst.h : H); gl.uniform1i(UP.uPass, n); gl.uniform2f(UP.uPx, 1 / src.w, 1 / src.h); gl.bindTexture(gl.TEXTURE_2D, src.t); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    pass(0, fb.res, fb.a); pass(1, fb.a, fb.b); pass(2, fb.b, fb.a); pass(1, fb.a, fb.b); pass(2, fb.b, fb.a);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, fb.a.t); gl.activeTexture(gl.TEXTURE0);
    gl.uniform1f(UP.uFocus, (o.focus ?? 4) / 40); gl.uniform1f(UP.uAper, o.aper ?? 0); gl.uniform1f(UP.uExpo, Lk.expo * (o.expo ?? 1)); gl.uniform1f(UP.uTime, o.time || 0); gl.uniform1f(UP.uFade, o.fade ?? 1); gl.uniform3fv(UP.uTint, o.tint || [1, 1, 1]);
    pass(3, fb.res, null); }

  return {init, draw, screen, project, hgt, world, along, look, ROUTE, smooth, EX, KM, T};
})();
