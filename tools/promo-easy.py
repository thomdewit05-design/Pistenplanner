#!/usr/bin/env python3
"""Grappige realistische POV-film "It's an easy run". Bouwt op promo-real.py (zelfde bergen, sneeuw en skiër). Blender (Cycles), alleen code.

  ~/bl/v/bin/python tools/promo-easy.py <map> stills e1:3.5 e2:6.0       e1 = de bobbelwand (0-7,6 s), e2 = de blauwe piste (8,8-20 s)

Het terugspoelen (7,6-8,8 s) en de sneeuw op de lens maakt promo-night-mix.py. Piste en bordnamen zijn verzonnen.
"""
import importlib.util, os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_s = importlib.util.spec_from_file_location("real", os.path.join(_d, "promo-real.py")); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
globals().update({k: v for k, v in vars(R).items() if not k.startswith("__")})
def zon(az, el): R.SUN_A, R.SUN_E = math.radians(az), math.radians(el); R.SD = V((cos(R.SUN_A) * cos(R.SUN_E), sin(R.SUN_A) * cos(R.SUN_E), sin(R.SUN_E)))
exp = math.exp; shake = lambda t, f, k: sin(t * f + k) * .5 + sin(t * f * 1.73 + k * 2.1) * .3 + sin(t * f * 2.9 + k * 3.3) * .2
def rots(P, sizes, seed):                                   # brokken rots met sneeuw bovenop
    r = np.random.default_rng(seed); n = NT("rots"); g = n.n("NewGeometry"); nz = n.n("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]; a = n.n("TexNoise", {"Vector": g.outputs["Position"], "Scale": 1.6, "Detail": 9., "Roughness": .7}).outputs[0]
    c = n.n("Mix", {0: a, 6: lin("#2E2C2C"), 7: lin("#8A8179")}, data_type="RGBA").outputs[2]; sn = n.n("MapRange", {0: n.ma("ADD", nz, n.ma("MULTIPLY", a, .5)), 1: .92, 2: 1.02}).outputs[0]; c = n.n("Mix", {0: sn, 6: c, 7: lin("#EEF3FA")}, data_type="RGBA").outputs[2]
    m = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .9, "Normal": n.n("Bump", {"Height": a, "Strength": 1., "Distance": .15}).outputs[0]}).outputs[0], HAZE); u, w = np.meshgrid(np.linspace(0, pi, 34), np.linspace(0, tau, 60), indexing="ij"); D = np.stack([np.sin(u) * np.cos(w), np.sin(u) * np.sin(w), np.cos(u)], -1); q = []
    for p, s in zip(P, sizes): k = r.uniform(0, 99); X = D * (.75 + .9 * np.abs(fbm(D[..., 0] * 1.7 + D[..., 2] + k, D[..., 1] * 1.7 - D[..., 2] * 1.3, 7, 5))[..., None]); X = np.round(X * 5) / 5 * .35 + X * .65; q.append(((X * s * np.array([1., .8, .8])).reshape(-1, 3) + p, quads(34, 60)))
    mesh("rots", *merge(q), m, smooth=False)

# ---------------------------------------------------------------- deel 1: de rand en de bobbelwand
EDGE = 0.; LX, LY = 4.7, 3.5
def wand(x, y, fijn=True):
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.maximum(0, x); h = -.10 * x                                      # vlakke aanloop
    q = np.clip((x - .25 - .12 * np.sin(y * 1.7) - .10 * np.sin(y * .6)) / .8, 0, 1); h = h - 7. * (1 - (1 - q) ** 1.6)                                                     # sneeuwrand: eerst een flinke stap naar beneden
    h = h - 1.02 * (np.sqrt(d * d + 1.1 ** 2) - 1.1) + .78 * np.maximum(0, d - 215)                                             # wand van 48 graden, onderaan uitlopend
    wx, wy = 3.4 * (fbm(x / 9, y / 9, 11, 3) - .5), 2.8 * (fbm(x / 8, y / 8, 23, 3) - .5); u, v = (x + wx) / LX * tau, (y + wy) / LY * tau; m = .5 + .5 * np.cos(u) * np.cos(v); m = m ** 1.25 * (.75 + .5 * fbm(x / 7, y / 7, 31, 2)); on = np.clip((x - 1.8) / 2.6, 0, 1) * np.clip((225 - x) / 25, 0, 1) * np.clip((30 - np.abs(y)) / 6, 0, 1)
    h = h + 1.02 * m * on; e = np.maximum(0, np.abs(y) - 17 - 3 * np.sin(x / 13)); h = h + 14 * (fbm(x / 95, y / 95, 71, 4) - .5) * np.clip((x - 225) / 90, 0, 1) + np.clip(d / 12, 0, 1) * np.clip((300 - x) / 75, 0, 1) * (.42 * np.minimum(e, 40) + 3.5 * (fbm(x / 14, y / 14, 41, 4) - .45) * np.clip(e / 8, 0, 1)) + .10 * e * np.clip(-x / 10, 0, 1)
    if fijn: h = h + .05 * (fbm(x / 1.1, y / 1.1, 51, 4) - .5) * np.clip(d / 2, .15, 1)
    return h
def stap(*q): return np.concatenate([np.arange(a, b, s) for a, b, s in q])
def buiten(p, a, b): return np.interp(np.clip(p, a, b), [a, b], [a, b])
FR = (np.array([0, .5, 1.0, 1.5, 2.0, 2.6, 3.2, 4.2, 5.2, 7.7]), np.array([-5.2, -2.7, -.1, 3.2, 8.5, 15.5, 21, 29.5, 38, 66]))    # de vriend: plaats langs x
ME = (np.array([-.1, 0, .6, 1.2, 1.8, 2.4, 2.9, 4.8, 5.1, 5.5, 6.15, 6.5, 6.8, 7.2, 7.7]), np.array([-10.6, -10, -7.0, -4.4, -2.3, -.60, .02, .12, .30, 1.4, 4.0, 6.0, 8.2, 11.0, 13.]))   # jijzelf
AF, VAL_ = 5.12, 10.5                                        # moment van de rand af, en hoe hard je valt (iets sneller dan echt)
def e1():
    from scipy.interpolate import PchipInterpolator as PC
    zon(106, 27); sky(); far(); [setattr(o, 'location', (0, 0, -150)) for o in bpy.data.objects if o.name.startswith('decor')]; SN = snow(); ski, hands, arms, cufs, pol = gear(); CAM.data.clip_end = 60000; CAM.data.clip_start = .03; fx, mx_ = PC(*FR), PC(*ME)
    xs = stap((-34, -13, .3), (-13, 30, .1), (30, 60, .17), (60, 120, .35), (120, 230, .6), (230, 330, 2.), (330, 1000, 9.)); yy = stap((0, 8, .1), (8, 20, .18), (20, 40, .4), (40, 110, 2.), (110, 700, 12.)); ys = np.r_[-yy[:0:-1], yy]; X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = wand(X, Y); e = np.clip(np.maximum((X + 1.6) / 1.6, np.abs(Y) - 13), 0, 1)
    mesh("wand", np.stack([X, Y, Z], -1).reshape(-1, 3), quads(*X.shape), SN, l=Y.ravel(), s=X.ravel() + 30, e=e.ravel()); zz = lambda x, y: float(wand(np.array([x]), np.array([y]))[0]); glad = lambda x, y: float(wand(np.array([x]) + np.linspace(-1.1, 1.1, 9), np.array([y])).mean())
    r = np.random.default_rng(3); m = 9000; x = r.uniform(-12, 34, m); y = r.normal(0, 5, m); v, f = crumbs(np.stack([x, y, wand(x, y)], 1), .008 + .045 * r.random(m) ** 4, r); mesh("brokjes", v, f, SN, l=np.zeros(len(v)), s=np.zeros(len(v)), e=np.ones(len(v)))
    P = []; sz = []
    for x, y, s in ((7, 13.5, 2.0), (12, 16, 3.2), (17, 19, 3.6), (29, 21, 4.5), (9, -14.5, 2.4), (15, -18, 3.8), (24, -20, 4.6), (38, -22, 5.2), (46, 22, 5.5), (60, -21, 5.), (74, 23, 6.), (95, -22, 6.), (112, 21, 7.), (140, -23, 7.), (165, 22, 8.), (84, -4, 2.2), (128, 6, 3.), (21, 4.6, .8), (33, -8, 1.3), (50, 7, 1.6)): y += 3.2 * sin(x * 1.9) * (abs(y) > 10); P.append((x, y, zz(x, y) - .3 * s)); sz.append(s)
    P += [(1.6, y_, zz(1.6, y_) + dz) for y_, dz in ((-6.5, 1.2), (-9.5, 2.6), (5.6, .8), (8.8, 2.2), (12, 3.), (-13, 3.))]; sz += [1.3, 2., 1.1, 1.8, 2.4, 2.4]; rots(P, sz, 4); SIGN[:] = [0, 0]
    # het zwarte bord op de rand
    fl_ = lambda n, c, ro=.55: flat(n, c, ro, 0., HAZE); bx, by = -.25, -1.85; M = T_(bx, by, zz(bx, by)) @ Rz(math.atan2(by - .1, bx + 5.5)); mesh("wijzer", *tube(np.array([[0, 0, -.5], [0, 0, 2.5]]), .04, 12, (1, 0, 0)), fl_("staal", "#7E8790", .45)).matrix_world = M
    rh = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]; B = M @ T_(-.06, 0, 2.02); pmesh("rand", *extrude(rh(.66, .40), .02), fl_("wit", "#F2F4F7"), B @ T_(.012, 0, 0)); pmesh("bord", *extrude(rh(.63, .37), .03), fl_("bord-z", "#121316"), B); wm = fl_("letter", "#FFFFFF"); text("7", .44, wm, B @ T_(-.02, .45, 0)); text("Obere Wand", .150, wm, B @ T_(-.02, -.14, .11)); text("MOGULS", .165, fl_("geel", "#FFC93C"), B @ T_(-.02, -.14, -.13))
    for y in (-11, 11): mesh("palen", *tube(np.array([[-.5, y, zz(-.5, y) - .3], [-.5, y, zz(-.5, y) + 1.9]]), .025, 8, (1, 0, 0)), fl_("paal", "#17181B"))
    fr = skier("#D0352B", "#20242B", "#F2F4F6"); TA = float(np.interp(.2, fx(np.linspace(0, 3, 300)), np.linspace(0, 3, 300))); fy = lambda x: -.35 + 3.4 * seg(x, 6, 18) + 1.9 * sin(max(0, x - 1) / 5.5) * cl(x / 12) + .5 * cl(-x / 4)
    rg = np.random.default_rng(8); ns = 3200; rn = rg.random((ns, 7)); vs0, f0 = crumbs(np.zeros((ns, 3)), .002 + .012 * rg.random(ns) ** 3, rg); sj = mesh("spat", vs0, f0, flat("vlok", "#FFFFFF", .8, .06)); vs0 = vs0.reshape(-1, 6, 3)
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"
    def go(t):
        s = float(mx_(t)); v = float(mx_(t + .02) - mx_(t - .02)) / .04; val = seg(t, 6.35, 7.35); val = val * val; y = .10 * sin(t * 1.3) * (t < 5) + .55 * sin(cl((t - 5.3) / 1.6) * 3.4) - 1.1 * val; g = lambda q, w=.75: math.atan2(zz(q + w, y) - zz(q - w, y), 2 * w)
        zv = -.10 * s + .03 - VAL_ * max(0, t - AF) ** 2; los = t < AF or zv > glad(s, y); z = zv if los else glad(s, y); hel = mix(.10, .85, seg(t, AF, AF + .55)); sl = hel if los else mix(hel, -math.atan2(glad(s + .8, y) - glad(s - .8, y), 1.6), seg(t, 6.1, 6.35)); kij_ = -seg(t, 2.3, 3.2) * (1 - seg(t, 5.2, 5.8)); rem = seg(t, 1.6, 2.5) * (1 - seg(t, 2.8, 3.3)); wob = seg(t, 5.5, 6.4); hdg = .26 * rem + .16 * sin(t * 7.3) * wob - .55 * val; bank = .10 * rem + .22 * sin(t * 9.1 + 1) * wob * (1 - val)
        B = T_(s, y, z) @ Rz(hdg) @ Ry(sl) @ Rx(-bank); bob = .13 * wob * sin((s + 1.) / LX * tau)                       # knieën vangen de bobbels op, net niet genoeg
        for i, o in enumerate(ski):
            q = 1 - 2 * i; sp = .17 + .10 * wob * abs(sin(t * 6)) + .25 * val; fo = .42 + .12 * q * sin(t * 8) * wob; us_ = np.linspace(-.75, .8, 11); a = hdg - q * .10 * kij_ + q * (.07 * rem + .10 * wob * sin(t * 5.7 + i) + .5 * val); c = (Rz(hdg) @ V((fo, q * sp, 0))); px, py = s + c.x, y + c.y
            zs = wand(px + us_ * cos(a), py + us_ * sin(a)); zs = np.maximum(zs, z - math.tan(hel) * (fo + us_)) if los and t >= AF else (z - .10 * (fo + us_) if los else zs); k_, c_ = np.polyfit(us_, zs, 1); c_ += max(0, float((zs - k_ * us_ - c_).max()) - .02); lift = .5 * val * (1 if i else .35) + max(0, .16 * sin(t * 8 + i * 2.5)) * wob
            o.matrix_world = T_(px, py, c_ + lift) @ Rz(a) @ Ry(-math.atan(k_) - .55 * lift) @ Rx(-bank * .8 - q * .5 * val) @ T_(0, 0, .004)
        # romp en hoofd: het lichaam blijft rechterop dan de helling, bij de val rolt alles opzij de sneeuw in
        lean = sl * .30; kij = seg(t, 2.3, 3.2); BK = T_(s, y, z) @ Rz(hdg) @ Ry(lean + .30 * wob * (1 - val) * sin(t * 5.1) * .5) @ Rx(-bank - 1.15 * val); eye = (BK @ T_(.05 + .85 * kij * (1 - .7 * seg(t, 5.2, 5.8)), 0, 1.55 - .12 * kij - .16 * wob + bob - .62 * val)).translation + V((0, 0, .012 * shake(t, 21, 1) * (.3 + v / 8) + .015 * shake(t, 3.1, 2))); eye.z = max(eye.z, zz(eye.x, eye.y) + .16)
        dx = float(fx(t)); fz = zz(dx, fy(dx)); vol = V((dx, fy(dx), fz + 1.)) - eye; yv = cl(math.atan2(vol.y, vol.x), -.3, .3); neer = .10 + .16 * seg(t, .9, 1.7) + .92 * kij * (1 - .42 * seg(t, 5.0, 5.6)) + .10 * sin(t * 1.9) * kij * (t < 5) + .22 * wob * sin(t * 8.3) * (1 - val) + .25 * val
        yw = yv * .6 * (1 - wob) - .16 * exp(-((t - 1.1) / .45) ** 2) - .20 * exp(-((t - 4.0) / .32) ** 2) + .15 * exp(-((t - 4.55) / .25) ** 2) + hdg * .55 + .02 * shake(t, 6.1, 3); rol = -bank * .7 + .02 * shake(t, 5.7, 6) + .20 * wob * sin(t * 6.7) * (1 - val) + 1.45 * val
        camset(Matrix.Translation(eye) @ Rz(yw) @ Ry(neer + .012 * shake(t, 17, 4)) @ Rx(rol), 16.5)
        for i in range(2):
            q = 1 - 2 * i; zw = wob * (1 - .3 * val); H_ = BK @ T_(.50 + .50 * kij * (1 - .8 * seg(t, 5.2, 5.8)) + .05 * sin(t * 4 + i * pi) * (v > .6) + .22 * zw * sin(t * 9.5 + i * 2.6), q * (.33 + .10 * kij * (1 - zw) + .13 * zw + .10 * sin(t * 7 + i) * zw), 1.00 + .03 * sin(t * 2.2 + i) + zw * (.16 + .26 * sin(t * 10.3 + i * pi)) - .05 * kij + .1 * val); H_.translation.z = max(H_.translation.z, zz(H_.translation.x, H_.translation.y) + .15); hold(i, H_, BK, q, .5 * zw * (.5 + .5 * sin(t * 8 + i * 2)), hands, arms, cufs, pol)
        h = math.atan2(fy(dx + .3) - fy(dx - .3), .6); zf = glad(dx, fy(dx)) ; ta = max(0, t - TA); zf = max(zf, -.02 + 1.3 * ta - VAL_ * ta * ta) if ta > 0 else zf; sg = math.atan2(glad(dx + .9, fy(dx + .9)) - glad(dx - .9, fy(dx - .9)), 1.8); vf = float(fx(t + .05) - fx(t - .05)) * 10
        for o in fr: o.matrix_world = T_(dx, fy(dx), zf) @ Rz(h) @ Ry(-sg * .85) @ Rx(-cl((fy(dx + 1) - 2 * fy(dx) + fy(dx - 1)) * vf ** 2 / 9.8 * .5, -.5, .5))
        # spatten: weinig bij het remmen, een wolk bij de plof
        a_ = (rn[:, 0] + t * 2.2) % 1; k = cl(.5 * rem + .45 * wob * min(1, v / 5)); pl = seg(t, 7.12, 7.2); L = np.stack([.9 - a_ * 1.6 + rn[:, 1] * .7, (rn[:, 2] - .5) * (.7 + 2.2 * a_), a_ * (.35 + 1.2 * rn[:, 3]) - .9 * a_ * a_ + .02], 1)
        if pl > 0: b = max(0, t - 7.12); rk = CAM.matrix_world; dd = np.stack([(rn[:, 1] - .5) * 2.6, (rn[:, 2] - .5) * 3.6, -.45 - rn[:, 3] * 1.2], 1); W2 = dd @ np.array(rk)[:3, :3].T + np.array(rk)[:3, 3]; W2[:, 2] += (rn[:, 5] - .3) * 2.2 * b
        Mx = np.array(B); W_ = L @ Mx[:3, :3].T + Mx[:3, 3]; W_[rn[:, 4] > k] = (0, 0, -900)
        if pl > 0: W_ = np.where((rn[:, 6] < .75)[:, None], W2, W_)
        sj.data.vertices.foreach_set("co", (W_[:, None] + vs0 * (1 + 1.3 * pl)).astype(np.float32).reshape(-1)); sj.data.update()
    return go

# ---------------------------------------------------------------- deel 2: de brede blauwe piste, met de vriend onder de sneeuw
def vriend():                                               # staat rechtop, armen half omhoog ("tja"), alles onder de sneeuw
    P = lambda *a: [np.array(q, float) for q in a]; b = lambda x, y, z: ((x[0], x[1]), (y[0], y[1]), (z[0], z[1])); bb = b((-.5, .7), (-.9, .9), (-.05, 2.05)); st = .018; mt = lambda n, c, ro=.7: flat(n, c, ro, 0., None); o = []
    legs = [(P((.0, .14 * q, .12), (.06, .15 * q, .48), (-.02, .10 * q, .90)), (.078, .088, .125)) for q in (1, -1)]; jas = [(P((-.02, 0, .92), (.0, 0, 1.16), (.03, 0, 1.44)), (.155, .168, .160)), (P((.02, .17, 1.46), (.02, -.17, 1.46)), (.088, .088))] + [(P((.02, .21 * q, 1.45), (.05, .40 * q, 1.20), (.24, .62 * q, 1.34)), (.080, .066, .052)) for q in (1, -1)]
    blk = [(P((-.05, .14 * q, .06), (.12, .14 * q, .06), (.0, .14 * q, .27)), (.062, .056, .07)) for q in (1, -1)] + [(P((.26, .65 * q, 1.36), (.31, .70 * q, 1.40)), (.056, .046)) for q in (1, -1)]; kop = [(P((.05, 0, 1.72), (.07, 0, 1.76)), (.130, .126))]
    sn = [(P((.03, -.03, 1.88), (.06, .05, 1.90)), (.115, .10)), (P((.0, .20, 1.545), (.03, .30, 1.44)), (.07, .055)), (P((.0, -.22, 1.545), (.04, -.34, 1.38)), (.075, .05)), (P((.10, .46, 1.29), (.22, .60, 1.40)), (.045, .040)), (P((.10, -.48, 1.30), (.20, -.58, 1.39)), (.045, .035)), (P((.15, .03, 1.36), (.16, -.06, 1.12)), (.055, .075)), (P((.12, .08, 1.02), (.13, .15, .70)), (.06, .055)), (P((.10, -.14, .62), (.10, -.16, .40)), (.06, .05)), (P((.15, .0, 1.66), (.17, .03, 1.64)), (.045, .035))]
    ruw = lambda G: .035 * (vnoise(G[..., 0] * 13 + G[..., 2] * 9, G[..., 1] * 13 + G[..., 2] * 5, 3) - .5) + .014 * (vnoise(G[..., 0] * 41, G[..., 1] * 41 + G[..., 2] * 37, 5) - .5)
    for nm, pr, c, nz in (("v-broek", legs, "#20242B", None), ("v-jas", jas, "#D0352B", lambda G: .008 * np.sin(G[..., 2] * 42 + 5 * np.sin(G[..., 1] * 9))), ("v-zwart", blk, "#15171B", None), ("v-helm", kop, "#F2F4F6", None), ("v-sneeuw", sn, "#F4F7FB", ruw)): v, f = sdf_mesh(pr, bb, st, .03, nz); o.append(mesh("vriend", v, f, mt(nm, c, .85 if nm == "v-sneeuw" else .7)))
    v, f = lathe([(.001, -.02), (.098, -.02), (.10, .02), (.001, .02)], 24); g = mesh("vriend", v @ np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]) * np.array([1.3, 1.0, .62]) + np.array([.17, 0, 1.755]), f, mt("v-bril", "#2B1B10", .12)); o.append(g); o.append(mesh("vriend", *box(1.72, .085, .02, (.12, .15, .012)), mt("v-ski", "#C23A2A", .4))); return o
BS, BL_ = 135., 3.3
def extra(xy, zz, hd):
    x, y = xy(BS, BL_); SIGN[:] = [x, y]; o = vriend(); z = zz(x, y); s2 = xy(BS + 1.4, BL_ + 1.0); v, f = box(1.72, .085, .02); mesh("vriend", v @ np.array(Rz(.5).to_3x3() @ Ry(1.32).to_3x3()).T + np.array([s2[0], s2[1], zz(*s2) + .55]), f, flat("v-ski2", "#C23A2A", .4)); r = np.random.default_rng(12); m = 700; a, d = r.uniform(0, tau, m), np.abs(r.normal(0, 1.0, m)); px, py = x + d * np.cos(a), y + d * np.sin(a)
    v, f = crumbs(np.array([(p, q, zz(p, q)) for p, q in zip(px, py)]), .012 + .06 * r.random(m) ** 3, r); mesh("kluit", v, f, flat("kluitm", "#F2F6FB", .8))
    def more(t, s, eye):
        h = math.atan2(eye.y - y, eye.x - x); k = .05 * sin(t * 3.1)
        for q in o: q.matrix_world = T_(x, y, z) @ Rz(h) @ Rx(k * .5) @ Ry(.02 * sin(t * 2))
    return more
KE = dict(vt=[0, 2, 4, 5, 6.2, 7.5, 11.5], vv=[10.5, 12.8, 13, 9.5, 8.5, 12.5, 11.5], s0=60., look=(4.2, 5.2, 6.15, 6.9), grow=(.35, 2.3), end=(7.4, 9.6), extra=extra, crew=((("#E3B437", "#3A4A5C", "#16181C"), (92, 9.6, -5.6, 2.2, 8.)), (("#3E8C7A", "#1C1F25", "#D9DEE5"), (131, 9.4, -4.6, 2.4, 10.)), (("#5B6FB5", "#D9D5CC", "#22262C"), (176, 9.8, 3.2, 2.4, 9.))))
def e2():
    zon(57, 17); R.bult = lambda s: 0. * np.asarray(s, float); R.lucht = lambda s: 0.; go = R.r0(KE)
    for o in bpy.data.objects:
        if o.name.startswith("decor"): o.matrix_world = Rz(math.radians(-24))
        if o.type == "LIGHT": o.data.color = lin("#FFD79C")[:3]; o.data.energy = 3.9
    return go
N.SHOTS = dict(e1=7.6, e2=11.2); N.FN = dict(e1=e1, e2=e2); N.MOVE = N.MOVE + ("vriend",)
if __name__ == "__main__": N.main()
