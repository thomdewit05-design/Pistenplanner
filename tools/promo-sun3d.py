#!/usr/bin/env python3
"""3D-film "Chase the sun" (Instagram), deel 6 na promo-night.py, promo-lastlift.py, promo-whiteout.py, promo-unfold.py en promo-friends.py: uit de schaduw, de zon achterna.

  ~/bl/v/bin/python tools/promo-sun3d.py <map> stills g0:1.0 g1:4.2     zelfde opdrachten en omgeving als promo-night.py

Shots: g0 rillen in de schaduw, g1 de dag trekt over de berg (één shot), g2 de afdaling: door de schaduwrand de zon in, g3 zonsondergang boven de wolken.
De schaduw is overal echt: op de berg wordt per piste en per tijdstip uitgerekend of de zon erbij kan (lit), op de piste staat een bergkam voor de zon.
Teksten en klok: store/video/promo-sun3d.html.
"""
import importlib.util, os
_s = importlib.util.spec_from_file_location("friends", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-friends.py")); R_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(R_)
globals().update({k: v for k, v in vars(R_).items() if not k.startswith("__")})
N.SHOTS = SHOTS = dict(g0=3.0, g1=7.5, g2=8.0, g3=5.5); N.MOVE = N.MOVE + ("schijf",)
rad = math.radians; unit = lambda az, el: V((cos(rad(az)) * cos(rad(el)), sin(rad(az)) * cos(rad(el)), sin(rad(el))))      # az: 0 = +x, 90 = +y
def ramp(x, xs, cs): x = cl(x, xs[0], xs[-1]); i = min(len(xs) - 2, int(np.searchsorted(xs, x, "right")) - 1); u = (x - xs[i]) / (xs[i + 1] - xs[i]); return [mix(a, b, u) for a, b in zip(lin(cs[i]), lin(cs[i + 1]))]

# ---------------------------------------------------------------- een zon die beweegt; lucht, licht en nevel kleuren mee met de hoogte
class Sun:
    EL = (-2, 3, 9, 20)
    PAL = dict(bot=("#7F86BC", "#9BA0CC", "#A9B6DC", "#A8BCE4"), hor=("#FF8A5C", "#FFA25E", "#FFC795", "#D6E6FA"), mid=("#8A74C0", "#8C93D2", "#6F9CE6", "#5C98EA"), top=("#1E3488", "#2447A2", "#1D4FAE", "#184FAC"), haze=("#7A78B4", "#A09CC8", "#9EACDA", "#8FAEE6"), sun=("#FF6E3C", "#FF8C48", "#FFC184", "#FFDDB0"))
    def __init__(s, r, dist, e=(.4, 2.2, 2.9, 2.7), k=(.30, .30, .28, .27), glow=(1.3, 1.1, .7, .5), pal=None, off=0.):
        s.e, s.k, s.g, s.dist, s.off = e, k, glow, dist, off; s.pal = {**s.PAL, **(pal or {})}; t = S.world.node_tree; s.ramp = next(n for n in t.nodes if n.type == "VALTORGB"); s.dot = next(n for n in t.nodes if n.type == "VECT_MATH"); s.pw = next(n for n in t.nodes if n.type == "MATH" and n.operation == "POWER" and abs(n.inputs[1].default_value - 3.5) > .1); mm = next(l.to_node for l in s.pw.outputs[0].links); s.mm = mm; s.b3 = next(l.to_node for l in mm.outputs[0].links); s.bg = next(n for n in t.nodes if n.type == "BACKGROUND" and any(l.from_node == s.ramp for i in n.inputs for l in i.links))
        s.hz = [n for m in bpy.data.materials if m.node_tree and any(q.type == "CAMERA" for q in m.node_tree.nodes) for n in m.node_tree.nodes if n.type == "EMISSION" and any(q.to_node.type == "MIX_SHADER" and q.to_node.inputs[0].is_linked for l in n.outputs for q in l.links)]
        for o in [o for o in bpy.data.objects if o.name.startswith("zonschijf")]: bpy.data.objects.remove(o)
        s.light = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.name.split(".")[0] == "sun"); s.d = mesh("schijf", *lathe([(.001, -r), (.5 * r, -.87 * r), (.87 * r, -.5 * r), (r, 0), (.87 * r, .5 * r), (.5 * r, .87 * r), (.001, r)], 24), flat("schijf", "#FFE2B0", .5, 40.)); s.d.visible_shadow = s.d.visible_diffuse = s.d.visible_glossy = False
    def __call__(s, d, dim=1.):                              # na cam() aanroepen: de schijf staat oneindig ver
        d = V(d).normalized(); SUN[0] = d; el = math.degrees(math.asin(d.z)) - s.off; q = lambda v: float(np.interp(el, s.EL, v)); c = lambda n: ramp(el, s.EL, s.pal[n])
        for e, n in zip(s.ramp.color_ramp.elements, ("bot", "hor", "mid", "top")): e.color = c(n)
        s.dot.inputs[1].default_value = d; s.mm.inputs[1].default_value = q(s.g); s.b3.inputs[0].default_value = c("sun"); s.bg.inputs[1].default_value = q(s.k); s.pw.inputs[1].default_value = 34.
        for n in s.hz: n.inputs[0].default_value = c("haze")
        l = s.light; l.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); l.data.energy = q(s.e) * dim; l.data.color = c("sun")[:3]; s.d.matrix_world = Matrix.Translation(V(CAM.matrix_basis.translation) + d * s.dist)

# ---------------------------------------------------------------- de berg: waar valt de zon?
HRS = np.linspace(8, 14.5, 53); STOP = 14.5
def sundir(h):                                              # links op, hoog voor de berg langs, rechts omlaag
    u = (h - 12) / 4; el = rad(27 - 21 * abs(u) ** 1.7); return V((sin(rad(78 * u)) * cos(el), mix(-.42, .30, abs(u) ** 1.5) * cos(el), sin(el))).normalized()
def lit(F, P, d, n=90, far=9.):                             # 0..1: staat dit punt in de zon? straal over het hoogteveld, plus of de helling naar de zon kijkt
    P = np.asarray(P, float); r = np.linspace(.04, 1, n) ** 1.5 * far; m = np.full(len(P), 9.)
    for q in r: m = np.minimum(m, (P[:, 2] + .03 + d.z * q - F(P[:, 0] + d.x * q, P[:, 1] + d.y * q)) / (.02 + .03 * q))
    e = .05; nx, ny = -(F(P[:, 0] + e, P[:, 1]) - F(P[:, 0] - e, P[:, 1])) / (2 * e), -(F(P[:, 0], P[:, 1] + e) - F(P[:, 0], P[:, 1] - e)) / (2 * e); f = (nx * d.x + ny * d.y + d.z) / np.sqrt(nx * nx + ny * ny + 1); return np.clip(m + .5, 0, 1) * np.clip(f / .12, 0, 1)
def sunroute(D, a, b, d):                                   # als route(), maar schaduw is duur: de weg zoekt de zon op
    import heapq; n = 210; h = zoom(D["g"], n / D["g"].shape[0], order=1); n = h.shape[0]; dx = SZ / (n - 1); I = lambda p: (int(round((p[0] + SZ / 2) / dx)), int(round((p[1] + SZ / 2) / dx))); x = np.linspace(-SZ / 2, SZ / 2, n); X, Y = np.meshgrid(x, x, indexing="ij"); L = lit(D["F"], np.stack([X.ravel(), Y.ravel(), D["F"](X.ravel(), Y.ravel())], 1), d).reshape(n, n); w_ = 1 + 5 * (1 - gaussian_filter(L, 1.2)); A, B = I(a), I(b); C = {A: 0.}; P = {}; q = [(0., A)]; NB = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if math.gcd(i, j) == 1]
    while q:
        c, k = heapq.heappop(q)
        if k == B: break
        if c > C[k]: continue
        for i, j in NB:
            m = (k[0] + i, k[1] + j)
            if not (0 <= m[0] < n and 0 <= m[1] < n): continue
            l = dx * math.hypot(i, j); s = (h[k] - h[m]) / l; e = c + l * (1 + (max(0, s - .5) * 7) ** 2 + (max(0, .04 - s) * 14) ** 2) * w_[m]
            if e < C.get(m, 1e18): C[m] = e; P[m] = k; heapq.heappush(q, (e, m))
    o = [B]
    while o[-1] != A: o.append(P[o[-1]])
    p = np.array(o[::-1], float) * dx - SZ / 2; L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, L[-1], int(L[-1] / .02)); q = np.stack([np.interp(u, L, p[:, i]) for i in (0, 1)], 1); return np.stack([gaussian_filter(np.pad(q[:, i], 60, "edge"), 10)[60:-60] for i in (0, 1)], 1)
def sunline(name):                                          # piste die goud is in de zon en ijsblauw in de schaduw
    n = NT(name); a = n.at("zon"); on = n.ma("LESS_THAN", n.at("u"), n.val("sp", 0.)); c = n.n("Mix", {0: a, 6: lin("#2F7DFF"), 7: lin("#FFA824")}, data_type="RGBA").outputs[2]; st = n.ma("MULTIPLY", n.ma("ADD", 1.7, n.ma("MULTIPLY", a, 5.2)), n.val("sp_dim", 1.)); em = n.n("Emission", {0: c, 1: st}); return n.done(n.n("MixShader", {0: on, 1: n.n("BsdfTransparent").outputs[0], 2: em.outputs[0]}).outputs[0])
def g1():
    D = alps(); F = D["F"]; setv("lift", .2); sn = Sun(.75, 60.); next(n for n in bpy.data.materials["raam"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 1.2; f = f"{CACHE}/zon2.npz"; ks = [k for k in D["P"] if k != "g"]
    if not os.path.exists(f): W_ = {k: np.stack([gaussian_filter(lit(F, D["P"][k], sundir(h)), 5, mode="nearest") for h in HRS]).astype(np.float32) for k in ks}; np.savez(f, route=sunroute(D, D["T0"], D["vil"][1], sundir(STOP)), **W_)
    Z = np.load(f); LI = {k: Z[k] for k in ks}; m = sunline("zonlijn"); OB = []
    for k in ks: o = bpy.data.objects["pi" + k]; o.hide_render = True; q = D["P"][k]; v, fs = tube(q, .021, 6); OB.append((mesh("zp" + k, v, fs, m, u=np.repeat(np.linspace(0, 1, len(q)), 6), zon=np.zeros(len(v))), LI[k]))
    bpy.data.objects["pig"].hide_render = True; w = drape(F, Z["route"], .04); mesh("zonroute", *tube(w, .036, 8), glow("zonroute", "#FFB21E", "zr", 11., .05, 5.), u=np.repeat(np.linspace(0, 1, len(w)), 8)); sg = gaussian_filter(w, (80, 0), mode="nearest"); P0 = V(D["P"]["b3"][int(len(D["P"]["b3"]) * .45)])
    def go(t):
        D["up"](t * .7); bpy.data.objects["lampen"].hide_render = t < 1.2; h = mix(8, STOP, eio(seg(t, .9, 4.95)) * .45 + seg(t, .9, 4.95) * .55); j = np.interp(h, HRS, np.arange(len(HRS))); a = int(min(j, len(HRS) - 2))
        for o, L in OB: v = np.repeat(L[a] * (1 - (j - a)) + L[a + 1] * (j - a), 6); o.data.attributes["zon"].data.foreach_set("value", v.astype(np.float32)); o.data.update()
        setv("sp", 1.2 * sm(seg(t, .35, 1.6))); setv("sp_dim", mix(1, .42, sm(seg(t, 5.0, 5.6)))); p = sm(seg(t, 5.0, 6.45)); setv("zr", 0. if t < 5.0 else 1.1 if p >= 1 else max(.01, p))
        e = eio(seg(t, -.35, 1.7)); eye = (P0 + V((.35, -1.5, .42))).lerp(V(ORB(-.30 + .085 * t, 11.9 - .12 * t, 3.75)), e); at_ = (P0 + V((0, .3, .35))).lerp(V((.05, -1.0, 2.45)), e); ln = mix(24, 29.5, e)
        if t > 5.: q_ = V(sg[int(p * .93 * (len(sg) - 1))]); a_ = .12 - (t - 5) * .16; d = V((sin(a_), -cos(a_), .60)).normalized(); w1 = eio(seg(t, 5.0, 6.3)); dv = ei(seg(t, 6.5, 7.5)); eye = eye.lerp(q_ + d * mix(4.6, .55, dv), w1); at_ = at_.lerp(q_ + V((0, .15, .75 * (1 - dv))), w1); ln = mix(ln, 27, w1)
        cam(eye, at_, ln, .02 * sin(t * .8)); sn(sundir(h), dim=1 - .52 * math.exp(-((h - 11.9) / 1.75) ** 2))
    return go

# ---------------------------------------------------------------- de afdaling: een bergkam staat voor de zon, tot precies TS
J0, J1 = 176., 220.; TS = 1.5; AZ, EL = 31., 15.5; SD = unit(AZ, EL); STOPS = 352.
TT = np.linspace(0, 8.8, 3000); VV = np.interp(TT, [0, 1.0, 4.6, 4.95, 5.2, 6.5, 6.8, 8.8], [30, 34, 35, 31, 25, 25, 34, 36]); PS = 14 + np.r_[0, np.cumsum(VV[:-1] * np.diff(TT))]; PS = 14 + (PS - 14) * (J0 - 14) / (float(np.interp(4.95, TT, PS)) - 14); you = lambda t: float(np.interp(t, TT, PS)); SL = you(TS)
def gtrack():
    s = SS; en = sig((s - 322) / 7); ph = (.17 * np.sin(s * tau / 88 - 2.4) + .12 * np.sin(s * tau / 41 + 1.)) * sig((s - 8) / 5) * (1 - .9 * bell(s, 198, 36, 4)) + .20 * sig((s - SL - 6) / 6) + .12 * bell(s, 198, 40, 4) - .06 * sig((s - 12) / 4) * (1 - sig((s - SL) / 6)); ph = ph * (1 - en) + .30 * en
    sl = (.25 + .045 * np.sin(s / 19.)) * (1 - .97 * en) - .40 * bell(s, J0 - 5, 7, 2) + .46 * bell(s, 197, 19, 4); return np.stack([np.cumsum(np.cos(ph)) * ds, np.cumsum(np.sin(ph)) * ds, -np.cumsum(sl) * ds], 1), ph
def crest(T, SM):                                           # de bergkam waarachter de zon schuilt; de rechterrand valt precies langs SL
    p = np.array([np.interp(SL, SS, T[:, i]) for i in range(3)]); a = rad(AZ); u, w = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); q = np.arange(120, 470, 2.6); c = np.arange(-60, 760, 3.4); Q, C = np.meshgrid(q, c, indexing="ij"); x, y = p[0] + u[0] * Q + w[0] * C, p[1] + u[1] * Q + w[1] * C; base = p[2] - .27 * Q * cos(a) - 14
    rb = 1 - 2 * np.abs(fbm(x / 46, y / 46, 71, 6) - .5); need = p[2] + 1.3 + Q * math.tan(rad(EL)); z = need + np.where(C > 0, 150 * (1 - np.exp(-np.maximum(C, 0) * 4.2 / 150)) + 60 * (fbm(x / 210 + 7, y / 210, 73, 2) - .4) * np.clip(C / 120, 0, 1), 3.2 * C) - .675 * np.abs(Q - 290) - 1.7 * np.maximum(0, 225 + 95 * (rb - .5) + 50 * (fbm(C / 34, Q / 90, 75, 4) - .5) - Q) + 46 * (rb - .60) * np.clip(np.abs(C) / 26, 0, 1); z = np.maximum(z, base - 20); g = np.gradient(z, 2.6, 3.4); st = np.hypot(*g); mesh("kam", np.stack([x, y, z], -1).reshape(-1, 3), quads(*x.shape), SM, l=np.zeros(x.size), a=np.full(x.size, 40.), r=np.clip(.35 + 1.5 * (fbm(C / 18, z / 30, 76, 4) - .42) + .25 * (st > 2), .0, 1).ravel())
def gslope(end=False):
    G = {}; T, ph = gtrack(); wd = lambda s: 8.4 + 4 * bell(s, 5, 24, 4) + 2.5 * bell(s, 198, 34, 4) + 7 * sig((s - 326) / 6)
    def mk(): world("#1F5CB8", "#74A8EC", "#D6E6FA", "#C9D3E8", 0., .55, (1, 0, .2), "#FFC77E", .6); return ("#BCC8E8", 1 / 900., 1.2)
    def carve(z, s, l, a): e = np.maximum(0, s - STOPS - 4.2 - 1.6 * (fbm(l / 9, s / 9, 31, 3) - .5)); r = np.maximum(0, a - 13) * sig((s - 318) / 9); return z - 1.5 * e ** 1.3 - np.where(r > 0, .55 * r ** 1.18, 0)
    def extra(field, at, hd, wd_, HZ):
        G.update(at=at, hd=hd, field=field)
        if not end:
            crest(T, bpy.data.materials["sneeuw"]); Q = []
            for t in (3.0, 4.0, 7.0, 7.5):         # bomen precies tussen jou en de zon: hun schaduw komt op de tel voorbij
                s = you(t); g_ = 1.5 * sin(s * tau / 44 + 1.); c = at(s) + np.array([-sin(hd(s)) * g_, cos(hd(s)) * g_, 1.4]); e = np.arange(4., 150, 1.); x, y = c[0] + SD.x * e, c[1] + SD.y * e; z, _, s_, a = field(x, y); k = np.argmax((a > wd(s_) + 2.6)); hz_ = c[2] + SD.z * e[k] - z[k]; Q.append((x[k], y[k], z[k] - .3, hz_ / .82))
            Q = np.array(Q); v, f, a = conifer(1., 5, 16); scatter("maatbos", mesh("slank", v * [.36, .36, 1], f, bpy.data.materials["den"], sn=a), Q[:, :3], np.clip(Q[:, 3], 9, 44), np.arange(len(Q)) * 2.1)
    tr = lambda s, A: ~((s < 95) & (s > -40) & (A < 34)) & ~((s > 95) & (s < 172) & (A < 17)) & ~((s > 172) & (s < 262) & (A < 30)) & ~(s > 296)
    cfg = dict(track=gtrack, sky=mk, extra=extra, hut=False, gold=500 if not end else 300, lift=(262, 1.1) if not end else (120, 1.1), marks=(("b", BLUE, 4, 60, 1.5), ("r", RED, 150, 172, 1.5), ("w", "#FFC070", 232, 320, 1.5)), rock=lambda s: 0 * s, wd=wd, carve=carve, trees=tr)
    rider, spray, at = close(True, cfg); day(SD, "#BCC8E8", 4.2, .55, .6, 2.0)
    for m in bpy.data.materials:
        if m.name.startswith(("lamp", "stoellamp")): [setattr(n.inputs["Emission Strength"], "default_value", 0.) for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
    G["fl"] = [n for m in bpy.data.materials if m.name.startswith("vlok") for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]; z0, z1 = float(at(J0)[2]), float(at(J1)[2])
    def air(s): u = (s - J0) / (J1 - J0); return max(0., mix(z0, z1, u) + 4.2 * 4 * u * (1 - u) * .8 - float(at(s)[2])) if 0 < u < 1 else 0.
    G["air"] = air; G["ph"] = ph; return rider, spray, at, G
def dust(G, k): [setattr(n.inputs["Emission Strength"], "default_value", k) for n in G["fl"]]        # ijskristallen: glinsteren in de zon

def breath():                                               # ademwolkjes: zachte vlakken met ruis die optellen bij het beeld
    P = []; g = np.linspace(-1, 1, 9); X, Y = np.meshgrid(g, g, indexing="ij")
    for i in range(3 * 9):
        n = NT("adem%d" % i); a, b = n.at("px"), n.at("py"); r = n.ma("ADD", n.ma("MULTIPLY", a, a), n.ma("MULTIPLY", b, b)); tx = n.n("TexNoise", {"Scale": 1.3, "Detail": 7., "Vector": n.n("CombineXYZ", {0: a, 1: b, 2: n.val("az%d" % i, 0.)}).outputs[0]}).outputs[0]; f = n.ma("MULTIPLY", n.ma("MAXIMUM", n.ma("SUBTRACT", 1., n.ma("ADD", r, n.ma("MULTIPLY", n.ma("SUBTRACT", tx, .42), 4.2))), 0.), n.ma("MAXIMUM", n.ma("SUBTRACT", 1., r), 0.)); m = n.done(n.n("AddShader", {0: n.n("BsdfTransparent").outputs[0], 1: n.n("Emission", {0: lin("#BFD4F4"), 1: n.ma("MULTIPLY", f, n.val("ad%d" % i, 0.))}).outputs[0]}).outputs[0])
        o = mesh("adem%d" % i, np.stack([X, Y, 0 * X], -1).reshape(-1, 3), quads(9, 9), m, None, True, px=X.ravel(), py=Y.ravel()); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; P.append(o)
    r = np.random.default_rng(3).random((len(P), 4))
    def go(t, C):
        for i, o in enumerate(P):
            t0 = (.18, 1.12, 2.06)[i // 9] + (i % 9) * .035; u = (t - t0) / 1.05
            if not 0 < u < 1: o.matrix_world = GONE; setv("ad%d" % i, 0.); continue
            d = .34 + .95 * eo(u) * (.7 + .5 * r[i, 0]); s = .07 + .34 * eo(u) * (.6 + .9 * r[i, 1]); o.matrix_world = C @ Matrix.Translation((.05 + (r[i, 2] - .5) * .8 * u + .16 * u, -.30 + .26 * u * (.6 + r[i, 3]), -d)) @ Rz(r[i, 0] * 6 + u) @ Sc(s); setv("ad%d" % i, .06 * min(1, u * 5) * (1 - u) ** 1.6); setv("az%d" % i, i + u * .8)
    return go
def g0():                                                   # rillen in de schaduw; verderop ligt de piste in de zon
    rider, spray, at, G = gslope(); br = breath(); sn = Sun(75, 4200., (.4, 2.2, 3.3, 3.3), (.3, .3, .25, .25)); dust(G, .5)
    def go(t):
        setv("goud", 0.); k = .5 + .5 * sin(t * 5.2); sh = k * .0045 * sin(t * 71) + .002 * sin(t * 113); B, b = rider(6. + .3 * t + 3.0 * ei(seg(t, 2.2, 3.0)), t * .22, 0., pitch=mix(-.05, .015, eio(seg(t, .9, 2.0))), look=24, crouch=.10 + .10 * sm(seg(t, .3, 1.)) + .3 * eio(seg(t, 2.2, 2.9)), vel=2, lens=mix(18.5, 21, sm(seg(t, .6, 2.4))), roll=.012 * sin(t * 1.4)); spray(B, .3, t, 0.); CAM.matrix_world = CAM.matrix_world.copy() @ Matrix.Translation((sh, sh * .6, 0)) @ Ry(.22 * (1 - eio(seg(t, .2, 1.5)))) @ Rz(sh * .8)
        for o in bpy.data.objects:
            if o.name.split(".")[0] in ("hand", "arm", "cuff", "stok"): o.matrix_world = Matrix.Translation((sh * 2.2, sh * 1.6, sh * 1.2)) @ o.matrix_world
        br(t, CAM.matrix_world.copy()); sn(SD)
    return go
def g2():
    rider, spray, at, G = gslope(); sn = Sun(75, 4200., (.4, 2.2, 3.3, 3.3), (.3, .3, .25, .25))
    def go(t):
        s = you(t); a = G["air"](s); fl = cl(a / 1.5); land = math.exp(-((s - J1 - 4) / 7) ** 2) if s > J1 - 2 else 0; pre = math.exp(-((s - J0 + 7) / 7) ** 2); ta = t if t < 4.9 else 4.9 + (t - 4.9) * .4 if t < 6.6 else 5.58 + t - 6.6; li = sm(seg(t, TS - .10, TS + .25)); bur = math.exp(-((t - TS - .55) / .5) ** 2)
        setv("goud", 1.1); setv("goud_dim", mix(.035, .5, li)); dust(G, mix(.4, 5., li)); B, b = rider(s, ta, a, pitch=mix(-.13, .02, fl) + .09 * bur, look=mix(12, 30, fl), crouch=cl(land + .8 * pre + .14), lens=mix(17, 18.5, fl), vel=27, arms_=max(.8 * fl, .55 * bur), roll=.05 * sin(s * .06) * fl); spray(B, b if land < .3 else .5, t, (1 - fl) * (1 + 1.3 * land)); sn(SD)
    return go

# ---------------------------------------------------------------- zonsondergang boven de wolken
def clouds(z, SM):                                          # bolle koppen van verschillende maat, dichtbij fijner
    g = np.concatenate([-np.geomspace(4200, 60, 330), np.linspace(-58, 58, 30), np.geomspace(60, 4200, 330)]); X, Y = np.meshgrid(g, g, indexing="ij"); Z = 70 * fbm(X / 900, Y / 900, 97, 3); w1, w2 = X + 60 * (fbm(X / 160, Y / 160, 91, 3) - .5), Y + 60 * (fbm(X / 160, Y / 160, 92, 3) - .5)
    for sz, a, sd in ((230, 125, 1), (110, 66, 2), (50, 30, 3), (23, 13, 4)):
        r_ = np.random.default_rng(sd); n = 0; R = 4200 if sz > 60 else 1700 if sz > 40 else 700; n = int((2 * R / sz) ** 2 * 1.3); q = r_.uniform(-R, R, (n, 2)); hh = r_.uniform(.45, 1, n); d, k = cKDTree(q).query(np.stack([w1.ravel(), w2.ravel()], 1), k=3); b = np.sqrt(np.clip(1 - (d / (sz * .80)) ** 2, 0, 1)) * hh[k]; Z += a * b.max(1).reshape(X.shape) * (.35 + 1.1 * fbm(X / sz / 3, Y / sz / 3, 95 + sd, 2))
    n = NT("wolken"); m = n.done(n.n("BsdfPrincipled", {"Base Color": lin("#F4F1F8"), "Roughness": 1., "Specular IOR Level": 0.}).outputs[0], ("#C495AE", 1 / 3400., 1.5)); return mesh("wolken", np.stack([X, Y, z + Z], -1).reshape(-1, 3), quads(*X.shape), m)
def g3():
    rider, spray, at, G = gslope(True); p = V(at(STOPS)); h = G["hd"](STOPS); clouds(p.z - 205, None).matrix_world = Matrix.Translation((p.x, p.y, 0)); az = math.degrees(h) + 2.; [setattr(bpy.data.objects[q], "hide_render", True) for q in ("dalbodem", "dorp")]; sn = Sun(88, 4200., (1.6, 5.0, 5.2, 5.2), (.62, .50, .36, .32), (2.0, 1.9, 1.3, .6), dict(bot=("#E08CA8", "#E8A0A4", "#D8B4C4", "#B8BCE0"), hor=("#FF8A5C", "#FFA45E", "#FFC288", "#FFE0C0"), mid=("#B070C0", "#B486CC", "#8FA0E0", "#6F9CE6"), haze=("#C07CA8", "#D898A4", "#D0AEC0", "#A9B6DC")), off=6.5); dust(G, 3.)
    def go(t):
        s = STOPS - 11 * (1 - eo(seg(t, -.35, 1.5))); up = eio(seg(t, 1.35, 2.2)); setv("goud", 0.); B, b = rider(s, .5 + t * .4, 0., pitch=-.07 + .06 * eio(seg(t, 1.6, 3.6)), look=40, crouch=.10 * (1 - up), lens=mix(18, 20, sm(seg(t, 0, 3))), vel=3, roll=.01 * sin(t), arms_=.42 * up); spray(B, .5, t, 1.4 * (1 - seg(t, .5, 1.3))); sn(unit(az, 15.6 - 1.32 * t))
    return go
N.FN = dict(g0=g0, g1=g1, g2=g2, g3=g3)
if __name__ == "__main__": N.main()
