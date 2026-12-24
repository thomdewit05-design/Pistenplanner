#!/usr/bin/env python3
"""3D-film "Where is everyone?" (Instagram), deel 5 na promo-night.py, promo-lastlift.py, promo-whiteout.py en promo-unfold.py: je vindt je vrienden terug en jullie skiën samen naar de hut.

  ~/bl/v/bin/python tools/promo-friends.py <map> stills f0:1.0 f1:4.2     zelfde opdrachten en omgeving als promo-night.py
  ~/bl/v/bin/python tools/promo-friends.py pos store/video/promo-friends-pos.js     plek van de naamlabels in beeld, per beeld (zonder te renderen)

Shots: f0 alleen op de top, f1 lichtbundels, vlag en routes op de berg (één shot), f2 de afdaling waarin iedereen erbij komt, f3 bij de hut.
Teksten: store/video/promo-friends.html. Decor en camera komen uit de eerdere films.
"""
import importlib.util, json, os, sys
_s = importlib.util.spec_from_file_location("unfold", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-unfold.py")); U_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(U_)
globals().update({k: v for k, v in vars(U_).items() if not k.startswith("__")})
N.SHOTS = SHOTS = dict(f0=3.0, f1=7.5, f2=8.0, f3=5.5); N.MOVE = N.MOVE + ("maat", "marm", "mstok"); bpy.context.scene.cycles.transparent_max_bounces = 14
FR = (("Emma", "#FF3F8E"), ("Luca", "#25B8FF"), ("Sam", "#35E878")); GONE = Matrix.Translation((0, 0, -900)); LAB = {}

# ---------------------------------------------------------------- avondlicht: roze toppen, lage zon
def dusk(d, haze, e=3.0, k=.55, glow=.7, far=1.):
    day(d, haze, e, k, glow, far); d = V(d).normalized(); world("#2F4AA6", "#C688BE", "#FFAA74", "#C3A0BE", .3, k, d, "#FFA25C", glow)
    for n in S.world.node_tree.nodes:
        if n.type == "MATH" and n.operation == "POWER" and abs(n.inputs[1].default_value - 26) < .1: n.inputs[1].default_value = 34.
    for l in bpy.data.lights:
        if l.name.startswith("sun"): l.color = lin("#FF9E6C")[:3]
def add_mat(name, col, st):                                 # licht dat bij het beeld wordt opgeteld; st(n) geeft de sterkte
    n = NT(name); return n.done(n.n("AddShader", {0: n.n("BsdfTransparent").outputs[0], 1: n.n("Emission", {0: lin(col), 1: st(n)}).outputs[0]}).outputs[0])
def beam(name, col, key, h, r, e=6., fall=2.6, soft=400.):             # lichtbundel die omhoog schiet; sleutel key: 0..1.1 = hoe ver hij is
    def st(n):
        u, p = n.at("u"), n.val(key, 0.); on = n.ma("LESS_THAN", u, p); f = n.ma("SUBTRACT", 1., n.n("LayerWeight", {0: .5}).outputs["Facing"]); return n.ma("MULTIPLY", n.ma("MULTIPLY", on, n.val(key + "_dim", 1.)), n.ma("MULTIPLY", n.ma("MULTIPLY", n.ma("POWER", f, 2.2), n.ma("MULTIPLY", n.ma("EXPONENT", n.ma("MULTIPLY", u, -fall)), n.ma("SUBTRACT", 1., n.ma("EXPONENT", n.ma("MULTIPLY", u, -soft))))), e))
    o = []
    for q, k, m in (("a", 1., .22), ("b", .22, 1.)):
        v, f = lathe([(r * k, z) for z in np.linspace(0, 1, 40) ** 2 * h], 20); e0 = e; e = e0 * m; o.append(mesh(name + q, v, f, add_mat(name + q, col, st), u=np.repeat(np.linspace(0, 1, 40) ** 2, 20))); e = e0; o[-1].visible_shadow = False
    return o
def put(os_, M): [setattr(o, "matrix_world", M) for o in os_]

# ---------------------------------------------------------------- de vrienden
def limb(P, R, k=14, n=26):                                 # been of arm zonder knik: punten eerst vloeiend verbinden
    P = np.array(P, float); u = np.linspace(0, len(P) - 1, n); q = np.stack([gaussian_filter(np.interp(u, np.arange(len(P)), P[:, j]), 1.6, mode="nearest") for j in range(3)], 1); return tube(q, np.interp(u, np.arange(len(P)), R), k, (1, .01, 0))
def pal(i, col):
    e = obj("maat", None); J, D, L_m, G_m = flat("mjas%d" % i, col, .55, .10), flat("mbroek%d" % i, ("#20263A", "#3A2F4A", "#26324A")[i], .7), flat("mwit%d" % i, "#F1F4FA", .5), flat("mbril%d" % i, "#FF9A3C", .12, .35, None, .8); lean = Matrix.Translation((-.16, 0, .10)) @ Ry(.24); hd_ = Matrix.Translation((.09, 0, -.02))
    mesh("mlijf", *merge([lathe([(.001, .74), (.185, .76), (.215, .84), (.205, .95), (.24, 1.18), (.225, 1.34), (.13, 1.44), (.10, 1.50), (.001, 1.51)], 26)]), J, e).matrix_local = lean
    r = mesh("mrits", *merge([lathe([(.222, .83), (.226, .86), (.222, .89)], 26)]), L_m, e); r.matrix_local = lean
    if i != 1: mesh("mtas", *merge([tube(np.array([[-.27, 0, z] for z in (.92, .96, 1.10, 1.26, 1.32)]), [.06, .13, .16, .14, .05], 12)]), D, e).matrix_local = lean
    parts = []
    for q in (1, -1): parts += [limb([[-.07, q * .10, .90], [.05, q * .13, .72], [.17, q * .15, .50], [.08, q * .15, .32], [.0, q * .15, .17]], [.125, .115, .098, .090, .082])]
    mesh("mbenen", *merge(parts), D, e); mesh("mschoen", *merge([tube(np.array([[-.13, q * .15, .11], [-.05, q * .15, .13], [.06, q * .15, .11], [.17, q * .15, .075]]), [.05, .095, .09, .05], 12) for q in (1, -1)]), L_m, e)
    u = np.linspace(-.80, 1.0, 22); up = .30 * np.maximum(0, u - .72) ** 1.5 * 2.2; sk = []
    for q in (1, -1): w_ = .055 * (1 - np.clip((u - .84) / .18, 0, 1) ** 2.2 * .8); vs = np.stack([np.stack([u, q * .15 + sg * w_, up + h_], 1) for sg, h_ in ((-1, 0), (1, 0), (1, .022), (-1, .022))], 1).reshape(-1, 3); a = np.arange(21)[:, None] * 4; j = np.arange(4)[None]; sk.append((vs, np.stack([a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j], -1).reshape(-1, 4)))
    mesh("mski", *merge(sk), J, e, False)
    if i == 1:                                              # muts met pompon
        mesh("mmuts", *merge([lathe([(.139, 1.60), (.150, 1.62), (.150, 1.67), (.138, 1.685), (.128, 1.74), (.085, 1.81), (.001, 1.83)], 24)]), J, e).matrix_local = hd_; mesh("mpompon", *lathe([(.001, 1.80), (.05, 1.82), (.066, 1.865), (.05, 1.91), (.001, 1.93)], 14), L_m, e).matrix_local = hd_
    else: mesh("mhelm", *lathe([(.128, 1.56), (.148, 1.60), (.156, 1.67), (.142, 1.76), (.09, 1.815), (.001, 1.83)], 26), L_m if i else J, e).matrix_local = hd_
    mesh("mhoofd", *lathe([(.001, 1.40), (.105, 1.43), (.122, 1.52), (.127, 1.60), (.12, 1.68), (.001, 1.72)], 22), flat("mbuff%d" % i, ("#2A2440", "#E9EDF6", "#1D2B3C")[i], .9), e).matrix_local = hd_
    a = np.linspace(-1.15, 1.15, 22); mesh("mbril", *tube(np.stack([np.cos(a) * .122, np.sin(a) * .128, 1.585 + 0 * a], 1), .042 * np.clip(np.cos(a * 1.2) * 3, .25, 1), 12), G_m, e).matrix_local = hd_
    A = []
    for q in (1, -1):
        o = mesh("marm", *merge([limb([[0, 0, .03], [0, 0, -.05], [-.035, 0, -.28], [.03, 0, -.52]], [.07, .088, .075, .06])]), J, e); g = mesh("mwant", *lathe([(.001, -.69), (.045, -.67), (.062, -.62), (.058, -.55), (.066, -.52), (.066, -.49), (.001, -.48)], 14), D, o); g.matrix_local = Matrix.Translation((.035, 0, 0)); k = mesh("mstok", *merge([lathe([(.015, .12), (.015, -.04), (.009, -.08), (.008, -1.0), (.001, -1.05)], 8), lathe([(.004, -.94), (.05, -.945), (.004, -.95)], 10)]), flat("mstok%d" % i, "#D8E0EE", .35, 0., None, .5), o); A.append((o, k, q))
    return dict(e=e, A=A, i=i)
def quat(M): return M.to_quaternion() if isinstance(M, Matrix) else M
def pose(P, M, t=0., up=0., aim=None, k=0., wave=0.):
    """M = plek op de sneeuw. up: armen omhoog (sprong). aim/k: rechterarm met stok naar een punt in de wereld. wave: zwaaien"""
    e = P["e"]; e.matrix_world = M; inv = M.inverted(); i = P["i"]
    for o, st, q in P["A"]:
        s_ = V((.05, q * .235, 1.42)); r0 = quat(Matrix.Rotation(q * (.32 + 1.9 * up), 4, "X") @ Ry(-.72 + .16 * sin(t * 4.2 + i * 2 + q) * (1 - up) + .3 * up)); k0 = quat(Ry(1.32 - .5 * up))
        if q > 0 and wave: r0 = r0.slerp(quat(Rx(2.65 + .32 * sin(t * 11 + i)) @ Ry(-.15)), wave)
        if q < 0 and k and aim is not None: d = (inv @ V(aim)) - s_; r0 = r0.slerp(d.to_track_quat("-Z", "Y"), k); k0 = k0.slerp(quat(Ry(0)), k)
        o.matrix_basis = Matrix.Translation(s_) @ r0.to_matrix().to_4x4(); st.matrix_basis = Matrix.Translation((.035, 0, -.61)) @ k0.to_matrix().to_4x4()
def trail(i, col, n=46, w=.12):                             # lichtspoor achter iemand aan
    f = np.linspace(1, 0, n); o = mesh("spoor%d" % i, np.zeros((n * 2, 3)), quads(n, 2), add_mat("spoor%d" % i, col, lambda m: m.ma("MULTIPLY", m.ma("POWER", m.at("u"), 1.6), m.val("spoor%d" % i, 3.6))), u=np.repeat(f, 2)); o.visible_shadow = False; return o, n, w
def settrail(T_r, P):                                       # P: (n, 3), nieuwste punt eerst
    o, n, w = T_r; d = np.gradient(P, axis=0); d /= np.linalg.norm(d[:, :2], axis=1)[:, None] + 1e-6; s_ = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1) * w; o.data.vertices.foreach_set("co", np.stack([P - s_, P + s_], 1).astype(np.float32).reshape(-1)); o.data.update()
FU, FZ = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 16), indexing="ij")
def flag():                                                 # 5 m hoog, gouden doek
    n = NT("vlagdoek"); c = lin("#FFB020"); b = n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .6, "Emission Color": c, "Emission Strength": .55}).outputs[0]; m = n.done(n.n("MixShader", {0: .25, 1: b, 2: n.n("BsdfTranslucent", {0: c}).outputs[0]}).outputs[0]); e = obj("vlag", None); mesh("vlagstok", *merge([lathe([(.055, -1.), (.055, 5.), (.10, 5.02), (.11, 5.12), (.001, 5.22)], 12)]), flat("vlagstok", "#F4F6FB", .4), e); d = mesh("vlagdoek", np.zeros((FU.size, 3)), quads(*FU.shape), m, e); return e, d
def wave(d, t):
    x = FU * 2.5; y = (.05 + .24 * FU) * np.sin(FU * 6.2 - t * 7.5 + FZ) + .05 * np.sin(FU * 13 - t * 12); z = 4.9 - 1.5 * (1 - FZ) - .22 * FU ** 1.5 - .05 * np.sin(FU * 5 - t * 6); d.data.vertices.foreach_set("co", np.stack([.05 + x * (1 - .06 * np.sin(t * 3) * FU), y, z], -1).astype(np.float32).reshape(-1)); d.data.update()

# ---------------------------------------------------------------- de afdaling: tijd, sprong en waar iedereen skiet
J0, J1 = 180., 222.; TJ, SIDE = (1.5, 2.5, 3.5), (1, -1, 1); GAP, LL = (5.7, 5.2, 9.2), (2.9, -3.0, .5)
TT = np.linspace(0, 8.8, 3000); VV = np.interp(TT, [0, 1.0, 4.6, 4.95, 5.2, 6.5, 6.8, 8.8], [30, 34, 35, 31, 25, 25, 34, 36]); PS = 14 + np.r_[0, np.cumsum(VV[:-1] * np.diff(TT))]; PS = 14 + (PS - 14) * (J0 - 14) / (float(np.interp(4.95, TT, PS)) - 14); you = lambda t: np.interp(t, TT, PS)
def where(i, t):                                            # plek (langs, dwars) van vriend i op tijd t; hij komt er schuin van opzij bij
    t = np.asarray(t, float); u = np.clip((t - TJ[i] + 1.25) / 1.6, 0, 1); q = (1 - u) ** 2.2; s = you(t) + GAP[i] + 13 * q + .6 * np.sin(t * 1.1 + i * 2); return s, LL[i] + SIDE[i] * 30 * q + (.75 * np.sin(s * .19 + i * 2.1)) * u * (1 - .7 * bell(s, 201, 30, 4))
LANE = []
for i in range(3): _t = np.linspace(TJ[i] - 1.7, TJ[i] + .3, 80); _a, _b = where(i, _t); LANE.append((_a[np.argsort(_a)], _b[np.argsort(_a)]))
def ftrack():
    s = SS; en = sig((s - 318) / 7); ph = (.42 * np.sin(s * tau / 92 + 2.2) + .15 * np.sin(s * tau / 41 + 1.)) * sig((s - 8) / 5) * (1 - .92 * bell(s, 201, 36, 4)) * (1 - en)
    sl = (.25 + .045 * np.sin(s / 19.)) * (1 - .97 * en) - .40 * bell(s, J0 - 5, 7, 2) + .46 * bell(s, 201, 19, 4); return np.stack([np.cumsum(np.cos(ph)) * ds, np.cumsum(np.sin(ph)) * ds, -np.cumsum(sl) * ds], 1), ph
def lane(s, l, w=6.):
    m = np.zeros_like(s)
    for a, b in LANE: m = np.maximum(m, np.exp(-((np.abs(l) - np.abs(np.interp(s, a, b))) / w) ** 4) * ((s > a[0] - 6) & (s < a[-1] + 4)))
    return m
def fslope(top=False, d=None, stop=False):
    G = {}; T, ph = ftrack(); d = d or ((1, .62, .30) if not top else (1, .50, .30)); wd = lambda s: 8.4 + 4 * bell(s, 5, 24, 4) + 2 * bell(s, 201, 34, 4) + 6 * sig((s - 322) / 6)
    def mk(): world("#2F4AA6", "#C688BE", "#FFAA74", "#C3A0BE", .3, .55); return ("#E0AEB8", 1 / 900., 1.2)
    def carve(z, s, l, a): m = lane(s, l) * np.clip((a - 6) / 3, 0, 1); return z * (1 - m) + (np.interp(s, SS, T[:, 2]) + .06 * np.maximum(0, a - 8)) * m
    def extra(field, at, hd, wd_, HZ):
        G.update(at=at, hd=hd, field=field); G["P"] = [pal(i, c) for i, (_, c) in enumerate(FR)]; G["T"] = [trail(i, c) for i, (_, c) in enumerate(FR)]; G["vlag"], G["doek"] = flag(); G["vlag"].matrix_world = Matrix.Translation(V(at(357.5)) + V((-sin(hd(357.5)) * 4.6, cos(hd(357.5)) * 4.6, 0))) @ Rz(hd(357.5) - pi / 2)
    cfg = dict(track=ftrack, sky=mk, extra=extra, hut=True, gold=337, lift=(262, 1.1), marks=(("b", BLUE, 4, 36, 1.8), ("r", RED, 150, 176, 1.8), ("w", "#FFC070", 232, 318, 1.8)), rock=lambda s: 0 * s, wd=wd, carve=carve, trees=lambda s, A: ~((s < 60) & (s > -40) & (A < 40 if top else A < 13)) & ~((s > 174) & (s < 262) & (A < 26)) & ~((s > 322) & (A < 30)) & ~((s > 20) & (s < 175) & (lane(s, A, 8.) > .25)))
    rider, spray, at = close(True, cfg); dusk(d, "#D3A0B6", 3.9, .50, .7, 1.8); disc(75, 4200); l = bpy.data.lights["warm"]; l.energy = 900
    for m in bpy.data.materials:
        if m.name.startswith(("lamp", "stoellamp")): [setattr(n.inputs["Emission Strength"], "default_value", 3.) for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
    z0, z1 = float(at(J0)[2]), float(at(J1)[2])
    def air(s): u = (np.asarray(s, float) - J0) / (J1 - J0); return np.where((u > 0) & (u < 1), np.maximum(0, mix(z0, z1, u) + 4.0 * 4 * u * (1 - u) * .8 - np.interp(s, SS, T[:, 2])), 0.)
    def spot(s, l): s, l = np.atleast_1d(np.asarray(s, float)), np.atleast_1d(np.asarray(l, float)); h = np.interp(s, SS, ph); x, y = np.interp(s, SS, T[:, 0]) - np.sin(h) * l, np.interp(s, SS, T[:, 1]) + np.cos(h) * l; return np.stack([x, y, field_(x, y) + air(s)], 1)
    field_ = lambda x, y: G["field"](x, y)[0]; G.update(air=air, spot=spot); [pose(P, GONE) for P in G["P"]]; [settrail(q, np.zeros((q[1], 3)) - [0, 0, 900]) for q in G["T"]]; wave(G["doek"], 0); return rider, spray, at, G

def f0():                                                   # alleen op de top; om je heen kijken
    rider, spray, at, G = fslope(True); r = np.random.default_rng(4); G["vlag"].matrix_world = GONE
    def go(t):
        setv("goud", 0.); B, b = rider(5. + .25 * t, t * .22, 0., pitch=mix(.0, -.05, eio(seg(t, 2.1, 2.8))), look=20, crouch=.0, vel=2, lens=18.5, roll=.012 * sin(t * 1.4)); spray(B, .3, t, 0.); y = .62 * eio(seg(t, .10, .95)) - 1.16 * eio(seg(t, 1.05, 2.05)) + .54 * eio(seg(t, 2.15, 2.8)); CAM.matrix_world = CAM.matrix_world.copy() @ Ry(y) @ Rx(.02 * sin(t * 2.6)); wave(G["doek"], t)
    return go
def f2():
    rider, spray, at, G = fslope()
    def go(t):
        s = float(you(t)); a = float(G["air"](s)); fl = cl(a / 1.5); land = math.exp(-((s - J1 - 4) / 7) ** 2) if s > J1 - 2 else 0; pre = math.exp(-((s - J0 + 7) / 7) ** 2); ta = t if t < 4.9 else 4.9 + (t - 4.9) * .4 if t < 6.6 else 5.58 + t - 6.6
        setv("goud", 1.1); setv("goud_dim", .40); B, b = rider(s, ta, a, pitch=mix(-.13, -.03, fl), look=mix(12, 28, fl), crouch=cl(land + .8 * pre + .14), lens=mix(17, 18, fl), vel=27, arms_=.8 * fl, roll=.05 * sin(s * .06) * fl); spray(B, b if land < .3 else .5, t, (1 - fl) * (1 + 1.3 * land)); wave(G["doek"], t)
        for i, P in enumerate(G["P"]):
            if t < TJ[i] - 1.25: pose(P, GONE); settrail(G["T"][i], np.zeros((G["T"][i][1], 3)) - [0, 0, 900]); LAB.pop(FR[i][0], None); continue
            q = np.array([t + .06, t, t - .06, t + .16, t - .16]); p = G["spot"](*where(i, q)); d = p[0] - p[2]; h = math.atan2(d[1], d[0]); h1, h0 = (math.atan2(*(p[a_] - p[b_])[1::-1]) for a_, b_ in ((3, 1), (1, 4))); dh = (h1 - h0 + pi) % tau - pi; bank = cl(-dh * 1.5, -.5, .5); sl = math.atan2(d[2], math.hypot(d[0], d[1])); f_ = cl(float(G["air"](where(i, t)[0])) / 1.4)
            pose(P, Matrix.Translation(V(p[1]) + V((0, 0, .03))) @ Rz(h) @ Ry(-mix(sl, .05, f_)) @ Rx(bank * (1 - f_) + f_ * .22 * sin(t * 3 + i * 2)), t, up=eo(f_) * (.55, 1., .8)[i]); LAB[FR[i][0]] = V(p[1]) + V((0, 0, 2.15))
            n = G["T"][i][1]; tp = t - .02 - np.linspace(0, 1.0, n); tp = np.maximum(tp, TJ[i] - 1.25); settrail(G["T"][i], G["spot"](*where(i, tp)) + [0, 0, .07])
    return go
def f3():                                                   # bij de hut: stokken tegen elkaar, vier kleuren worden goud
    rider, spray, at, G = fslope(d=(.55, -1, .24)); S1 = 349.; h = hd = G["hd"](S1); c0 = V(at(S1 + 2.05)); C0 = c0 + V((0, 0, 2.12)); gy = lambda s: 1.5 * sin(s * tau / 44 + 1.); c0 += V((-sin(h) * gy(S1), cos(h) * gy(S1), 0)); C0 = c0 + V((0, 0, 2.12)); hands = [o for o in bpy.data.objects if o.name.split(".")[0] == "hand"]; arms = [o for o in bpy.data.objects if o.name.split(".")[0] == "arm"]; cufs = [o for o in bpy.data.objects if o.name.split(".")[0] == "cuff"]; pol = [o for o in bpy.data.objects if o.name.split(".")[0] == "stok"]
    SP = []
    for x, y in ((.72, 1.50), (1.80, .42), (1.22, -1.42)): p = c0 + Rz(h).to_3x3() @ V((x, y, 0)); p.z = float(G["field"](np.array([p.x]), np.array([p.y]))[0][0]) + .03; SP.append(Matrix.Translation(p) @ Rz(math.atan2(c0.y - p.y, c0.x - p.x) + (.22, 0, -.22)[len(SP)]))
    TAP = 1.5; col = [c for _, c in FR] + [GOLD]; hel = []; z = np.linspace(0, 1, 150)
    for i, c in enumerate(col): R = .42 * (1 - z) ** 1.6 * np.minimum(1, z * 9 + .05); a = i * tau / 4 + z * 15; hel.append(mesh("slinger%d" % i, *tube(np.stack([R * np.cos(a), R * np.sin(a), z * 9], 1), .022, 6), add_mat("slinger%d" % i, c, lambda n: n.ma("MULTIPLY", n.ma("MULTIPLY", n.ma("LESS_THAN", n.at("u"), n.val("sl", 0.)), n.val("sl_dim", 1.)), n.ma("MULTIPLY", 7., n.ma("SUBTRACT", 1.15, n.at("u"))))), u=np.repeat(z, 6))); hel[-1].matrix_world = Matrix.Translation(C0); hel[-1].visible_shadow = False
    bm = beam("goudbundel", GOLD, "gb", 420., .34, 22., 1.6, 45.); put(bm, Matrix.Translation(C0 + V((0, 0, 5)))); l = bpy.data.lights.new("tik", "POINT"); l.color = lin("#FFC870")[:3]; l.shadow_soft_size = .15; obj("tik", l).matrix_world = Matrix.Translation(C0 + V((0, 0, .1)))
    r = np.random.default_rng(7); m = 420; U = r.normal(size=(m, 3)); U /= np.linalg.norm(U, axis=1)[:, None]; sp = 1.2 + 3.8 * r.random(m); vk = scatter("vonk", mesh("vonkje", *lathe([(.001, -1), (1, 0), (.001, 1)], 5), flat("vonk", "#FFD27A", .5, 14.)), np.zeros((m, 3)), .004 + .012 * r.random(m) ** 2, np.zeros(m))
    def go(t):
        s = S1 - 7.5 * (1 - eo(seg(t, -.3, 1.15))); up = eio(seg(t, 1.9, 3.3)); setv("goud", 0.); B, b = rider(s, .5 + t * .4, 0., pitch=.02, look=14, crouch=.05, lens=17.5, vel=3, roll=.01 * sin(t)); spray(B, .4, t, 1 - seg(t, .3, 1.0)); wave(G["doek"], t); u = t - TAP; hit = math.exp(-7 * u) if u > 0 else 0
        k = eio(seg(t, .85, TAP)); bob = .03 * math.exp(-5 * max(0, u)) * sin(26 * u) if u > 0 else 0; aim = C0 + V((0, 0, bob + .06 * max(0, sin(2.2 * max(0, u))) - .12 * (1 - k)))
        for i, (P, M) in enumerate(zip(G["P"], SP)): pose(P, M @ T_(0, 0, .02 * abs(sin(t * 3.4 + i)) * (1 - k)) @ Rx(.03 * sin(t * 2 + i * 2)), t, aim=aim + (M.translation - c0) * .03, k=k, wave=(1 - k) * (1, .0, 1)[i])
        C = CAM.matrix_world.copy(); h_ = C @ V((.27, mix(-.52, -.36, k), mix(-.42, -.58, k))); a = 1; d = (aim - h_).normalized(); q0 = pol[a].matrix_world.to_quaternion(); q1 = d.to_track_quat("-Z", "Y"); q0.make_compatible(q1); pq = q0.slerp(q1, k); pol[a].matrix_world = Matrix.Translation(h_) @ pq.to_matrix().to_4x4(); el = (C @ V((.42, -.62, -.12))) - h_; X_ = -el.normalized(); Z_ = (pq @ V((0, 0, 1))).normalized(); Y_ = Z_.cross(X_).normalized(); X_ = Y_.cross(Z_); hands[a].matrix_world = Matrix.Translation(h_) @ Matrix((X_, Y_, Z_)).transposed().to_4x4(); arms[a].matrix_world = cufs[a].matrix_world = Matrix.Translation(h_) @ el.to_track_quat("Z", "Y").to_matrix().to_4x4()
        CAM.matrix_world = C @ Rx(.10 + .42 * up)
        p = max(0, u) / .75; dm = 1 - sm(seg(t, 2.7, 3.5)); setv("sl", cl(p) * 1.1 if u > 0 else 0.); setv("sl_dim", dm); setv("gb", 1.1 * eo(seg(u, .35, 1.0)) if u > .35 else 0.); setv("gb_dim", dm); l.energy = 260 * hit + (35 * dm if u > 0 else 0)
        x = np.zeros((m, 3)) - [0, 0, 900.]
        if 0 < u < 1.5: f_ = (1 - np.exp(-3.2 * u)) / 3.2; x = np.array(C0) + U * (sp * f_)[:, None] - [0, 0, 2.4 * u * u]; x[r.permutation(m)[:0]] = 0; x[np.arange(m) / m < seg(u, .5, 1.4)] = (0, 0, -900)
        vk.data.vertices.foreach_set("co", x.astype(np.float32).reshape(-1)); vk.data.update()
    return go

# ---------------------------------------------------------------- de berg: bundels, vlag, routes
def f1():
    D = alps(); dusk((-.95, -.10, .30), "#BE90B6", 4.0, .46, .5, 2.4); disc(.75, 60); F = D["F"]; q = D["P"]; z_ = lambda p: V((p[0], p[1], float(F(p[0], p[1])[0]))); next(n for n in bpy.data.materials["raam"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 5.
    MP = q["r2"][int(len(q["r2"]) * .88)][:2]; ST_ = [D["T0"], tuple(q["b2"][int(len(q["b2"]) * .02)][:2]), tuple(q["r3"][int(len(q["r3"]) * .02)][:2]), tuple(q["b3"][int(len(q["b3"]) * .60)][:2])]; f = f"{CACHE}/vrienden4.npz"; col = [GOLD] + [c for _, c in FR]
    if not os.path.exists(f): np.savez(f, **{"w%d" % i: route(D["g"], p, MP, .5, 30 + i) for i, p in enumerate(ST_)})
    W_ = np.load(f); B_ = []; RG = []; AT = [1.0, 1.0, 1.5, 2.0]; a = np.linspace(0, tau, 73)
    for i, p in enumerate(ST_):
        w = drape(F, W_["w%d" % i], .035); mesh("weg%d" % i, *tube(w, .030, 6), glow("weg%d" % i, col[i], "weg%d" % i, 8., .06, 5.), u=np.repeat(np.linspace(0, 1, len(w)), 6)); P = z_(p); b = beam("bundel%d" % i, col[i], "bu%d" % i, 7. if i else 1.2, .11 if i else .07, 7., 2.4); put(b, Matrix.Translation(P - V((0, 0, .05)))); l = bpy.data.lights.new("voet%d" % i, "POINT"); l.color = lin(col[i])[:3]; l.shadow_soft_size = .05; obj("voet%d" % i, l).matrix_world = Matrix.Translation(P + V((0, 0, .22))); B_.append((P, l)); RG.append((mesh("kring%d" % i, np.zeros((73 * 2, 3)), quads(73, 2), add_mat("kring%d" % i, col[i], lambda n: n.val("kr%d" % i, 0.))), P))
    M_ = z_(MP); vl, dk = flag(); KV = .26; RG.append((mesh("kring9", np.zeros((73 * 2, 3)), quads(73, 2), add_mat("kring9", GOLD, lambda n: n.val("kr9", 0.))), M_)); lv = bpy.data.lights.new("voet9", "POINT"); lv.color = lin(GOLD)[:3]; obj("voet9", lv).matrix_world = Matrix.Translation(M_ + V((0, 0, .5)))
    def ring(k, u, key, amp=1.):                             # kring over de sneeuw die uitdijt vanaf de voet
        o, P = RG[k]; r_ = .05 + .85 * amp * eo(cl(u)); x, y = P.x + np.outer(np.cos(a), [r_, r_ + .035]), P.y + np.outer(np.sin(a), [r_, r_ + .035]); zz = F(x.ravel(), y.ravel()).reshape(x.shape) + .03; o.data.vertices.foreach_set("co", np.stack([x, y, zz if 0 < u < 1 else zz - 90], -1).astype(np.float32).reshape(-1)); o.data.update(); setv(key, 6 * (1 - cl(u)) ** 1.5)
    TF = 5.0; TOP_ = z_(D["T0"]); IK = pal(0, "#D8281C"); sg = gaussian_filter(drape(F, W_["w0"], .035), (70, 0), mode="nearest")
    def go(t):
        D["up"](t); setv("lift", .25); bpy.data.objects["lampen"].hide_render = t < 1.0; pose(IK, Matrix.Translation(TOP_ + V((0, -.02, .0))) @ Rz(-pi / 2 + .5 * sin(t * 2.2)) @ Sc(.11), t); [(setv(k, 0. if t < .8 else 1.2 * sm(seg(t, .8, 1.7))), setv(k + "_dim", mix(.42, .07, sm(seg(t, 1.5, 2.2))))) for k in LINES]; setv("g", 0.); wave(dk, t)
        for i in range(4):
            u = t - (AT[i] if i else .75); g = eo(seg(u, 0, .45)) * 1.1 if u > 0 else 0.; setv("bu%d" % i, g); setv("bu%d_dim" % i, (1 + 1.6 * math.exp(-5 * max(0, u))) * (1 - .55 * sm(seg(t, 5.2, 5.8)))); B_[i][1].energy = (3.0 + 14 * math.exp(-5 * u)) * (1 if i else .5) if u > 0 else 0; ring(i, (u % 1.5) / 1.1 if u > 0 else 0, "kr%d" % i, 1. if i else .7)
            if i: LAB[FR[i - 1][0]] = B_[i][0] + V((0, 0, .1)) if u > .1 else None
            v = seg(t, 5.25 + .06 * i, 6.55); v = sm(v); setv("weg%d" % i, 0. if v <= 0 else 1.1 if v >= 1 else v)
        u = t - TF; dz = 5 * (1 - ei(seg(t, TF - .35, TF))); sq = 1 - .30 * math.exp(-8 * u) * cos(24 * u) if u > 0 else 1.; vl.matrix_world = Matrix.Translation(M_ + V((0, 0, dz - .02))) @ Rz(.15) @ Matrix.Diagonal((KV * (2 - sq), KV * (2 - sq), KV * sq, 1)) if t > TF - .35 else GONE; ring(4, u / 1.0 if u > 0 else 0, "kr9", 1.6); lv.energy = 30 * math.exp(-4 * u) + 6 if u > 0 else 0
        e = eio(seg(t, 0, 2.3)); w = eio(seg(t, 4.3, 5.4)); sh = .04 * math.exp(-8 * u) * sin(60 * u) if u > 0 else 0
        eye = V((TOP_.x + .25, TOP_.y - 1.9, TOP_.z + .55)).lerp(V(ORB(-.16 + .055 * t, 11.6 - .16 * t, 3.8)), e); at_ = (TOP_ + V((0, 0, .1))).lerp(V((.05, -1.0, 2.55)), e); eye = eye.lerp(M_ + V((.9 - .12 * (t - 5), -5.4, 1.9)), w); at_ = at_.lerp(M_ + V((0, .6, 1.25)), w); dv = seg(t, 6.35, 7.5) ** 2.2; f_ = V(sg[0]); eye = eye.lerp(M_ + V((.15, -.9, .5)), dv); at_ = at_.lerp(M_ + V((0, .5, .35)), dv); cam(eye + V((0, 0, sh)), at_, mix(24, 29, e), .02 * sin(t * .8))
    return go
N.FN = dict(f0=f0, f1=f1, f2=f2, f3=f3)
def positions(out):
    R = {}
    for g, a, b in (("f1", 30, 150), ("f2", 0, 165)):
        clear(); LAB.clear(); go = N.FN[g](); k = CAM.data.sensor_width
        for i in range(a, b):
            go(i / FPS); bpy.context.view_layer.update(); M = CAM.matrix_world.inverted(); z = CAM.data.lens / k
            for n, p in LAB.items():
                if p is None: continue
                d = M @ p
                if d.z < -.05: R.setdefault(g, {}).setdefault(n, {})[i] = [round(.5 + z * d.x / -d.z, 4), round(.5 - z * d.y / -d.z * W / H, 4), round(-d.z, 2)]
    open(out, "w").write("// gemaakt door tools/promo-friends.py pos: plek van elke vriend in beeld per beeldnummer [x, y, afstand]\nconst POS = " + json.dumps(R, separators=(",", ":")) + ";\n")
if __name__ == "__main__": positions(sys.argv[2]) if sys.argv[1] == "pos" else N.main()
