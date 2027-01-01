#!/usr/bin/env python3
"""3D-film "Last lift" (Instagram), vervolg op tools/promo-night.py: de liften gaan één voor één uit en jij skiet zelf naar de laatste.

  ~/bl/v/bin/python tools/promo-lastlift.py <map> stills r1:3.0 c2:2     zelfde opdrachten en omgeving als promo-night.py

Shots: r0 op de top, l1 de liften gaan uit, l2 de gouden route, r1 de race, c1 het station, c2 omhoog in het stoeltje.
Berg, afdaling, lijf en camera komen uit promo-night.py; hier staan alleen het nieuwe decor, het licht en de bewegingen.
"""
import importlib.util, os
_s = importlib.util.spec_from_file_location("night", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-night.py")); N = importlib.util.module_from_spec(_s); _s.loader.exec_module(N)
globals().update({k: v for k, v in vars(N).items() if not k.startswith("__")})
N.LEN = 520.; N.SS = SS = np.arange(-30, N.LEN, ds); N.SHOTS = SHOTS = dict(r0=2.2, l1=3.1, l2=2.5, r1=9.4, c1=2.4, c2=5.2); N.MOVE = N.MOVE + ("skier", "beugel")
sig = lambda x: 1 / (1 + np.exp(-x)); bell = lambda s, c, w, p=2: np.exp(-np.abs((s - c) / w) ** p)
BR, TU, ST = (157.5, 182.5), (216., 276.), 366.                # brug, tunnel en station langs de route

# ---------------------------------------------------------------- lucht die van zonsondergang naar nacht gaat
DAY, NIGHT = ("#3A4060", "#F0A070", "#3F5C9C", "#132650"), ("#1A2747", "#55628F", "#101F45", "#040918")
def sky(d, stars=1.1):
    world(DAY[3], DAY[2], DAY[1], DAY[0], stars, .8, d, "#FF8238", 1.777); t = S.world.node_tree; r = next(n for n in t.nodes if n.type == "VALTORGB"); m = lambda v: next(n for n in t.nodes if n.type == "MATH" and n.operation == "MULTIPLY" and abs(n.inputs[1].default_value - v) < 1e-4); g, st = m(1.777), m(1.6 * stars); bg = next(n for n in t.nodes if n.type == "BACKGROUND" and any(l.from_node == r for i in n.inputs for l in i.links))
    def go(q):                                              # q: 0 = zonsondergang, 1 = nacht
        for e, a, b in zip(r.color_ramp.elements, DAY, NIGHT): A, B = lin(a), lin(b); e.color = [mix(x, y, q) for x, y in zip(A, B)]
        g.inputs[1].default_value = mix(1.7, .30, q); st.inputs[1].default_value = 1.6 * stars * mix(.10, 1, q); bg.inputs[1].default_value = mix(.80, .55, q)
    return go

# ---------------------------------------------------------------- de race
def track(far=False):
    s = SS; ph = .50 * np.sin(s * tau / 82 + 2.6) + .20 * np.sin(s * tau / 37 + 1.); ph *= sig((s - 8) / 5) * (1 - bell(s, 170, 26, 4)) * (1 - .55 * bell(s, 246, 32, 4)) * (1 - sig((s - 330) / 7))
    sl = .27 + .07 * np.sin(s / 19.) - .20 * bell(s, 170, 17, 4) + .16 * bell(s, 200, 9) + .22 * bell(s, 22, 10) - (0. if far else 1.) * (.26 * sig((s - 346) / 6) + .36 * sig((s - 384) / 5)); return np.stack([np.cumsum(np.cos(ph)) * ds, np.cumsum(np.sin(ph)) * ds, -np.cumsum(sl) * ds], 1), ph
def arch(at, hd, s0, s1, R, a0, a1, st=.5, k=28, flat_=1.):  # gewelf dat de route volgt
    s = np.arange(s0, s1 + 1e-6, st); a = np.linspace(a0, a1, k); C = np.array([at(q) for q in s]); h = np.array([hd(q) for q in s]); L = np.cos(a) * R; vs = np.stack([C[:, :1] - np.sin(h)[:, None] * L, C[:, 1:2] + np.cos(h)[:, None] * L, C[:, 2:] + np.sin(a) * R * flat_], -1).reshape(-1, 3); return vs, quads(len(s), k)
def chair(name, m):
    return mesh(name, *merge([tube(np.array([[0, 0, 0], [0, 0, -1.5], [-.42, 0, -2.5]]), .035, 5, (1, 0, 0)), tube(np.array([[-.42, -1.05, -2.5], [-.42, 1.05, -2.5]]), .05, 5)] + [box(.09, 2.15, .55, (-.46, 0, -2.72)), box(.50, 2.15, .09, (-.18, 0, -3.02))] + [tube(np.array([[-.42, q, -2.5], [.14, q, -2.62], [.18, q, -2.98]]), .03, 5, (0, 1, 0)) for q in (-1.05, 1.05)]), m)
def skier(i, col):                                          # iemand anders op de piste, van achteren gezien, met hoofdlamp
    e = obj("skier", None); J, D, RF = flat("jas%d" % i, col, .6, .22), flat("broek", "#1A2130", .6), flat("reflectie", "#EAF2FF", .4, 5.)
    mesh("lijf", *merge([lathe([(.001, .78), (.17, .80), (.20, .95), (.23, 1.2), (.20, 1.38), (.09, 1.46), (.001, 1.47)], 18)] + [tube(np.array([[.0, q * .2, 1.34], [.06, q * .40, 1.12], [.36, q * .36, 1.05]]), [.075, .068, .055], 10) for q in (1, -1)]), J, e).matrix_local = Matrix.Translation((-.18, 0, .12)) @ Ry(.28)
    mesh("benen", *merge([tube(np.array([[.0, q * .10, .92], [.20, q * .14, .52], [.02, q * .15, .10]]), [.11, .085, .075], 10) for q in (1, -1)] + [lathe([(.001, 1.50), (.115, 1.56), (.135, 1.66), (.115, 1.77), (.001, 1.81)], 18)] + [box(1.7, .09, .025, (.1, q * .15, .03)) for q in (1, -1)] + [tube(np.array([[.42, q * .36, 1.12], [-.55, q * .52, .35]]), .011, 5) for q in (1, -1)]), D, e)
    r = lathe([(.236, 1.13), (.238, 1.18)], 18); o = mesh("streep", *r, RF, e); o.matrix_local = Matrix.Translation((-.18, 0, .12)) @ Ry(.28)
    l = bpy.data.lights.new("lampje", "SPOT"); l.energy = 420; l.spot_size = 1.3; l.spot_blend = .9; l.color = lin("#FFF0D8")[:3]; q = obj("lamp", l, None, e); q.matrix_local = Matrix.Translation((.3, 0, 1.7)) @ Ry(-pi / 2 + .28); return e
def race(far=False):                                        # far: vanaf de top gezien: geen helling omhoog achter het station
    G = {}
    def mk(): G["sky"] = sky((1, .10, -.03)); return ("#2B3352", 1 / 210., 1.25)
    def extra(field, at, hd, wd, HZ):
        G.update(at=at, hd=hd, field=field); side = lambda s, l, z=0.: np.array(at(s)) + [-sin(hd(s)) * l, cos(hd(s)) * l, z]; P = lambda s, l, z=0.: Matrix.Translation(side(s, l, z)) @ Rz(hd(s)); gr = lambda s, l: float(field(*[np.array([v]) for v in side(s, l)[:2]])[0][0]) - at(s)[2]
        W, W2, RP, WL = flat("plank", "#7A5233", .8, 0., HZ), flat("balk", "#3A2415", .8, 0., HZ), flat("touw", "#2A2E3A", .8), flat("lantaarn", "#FF9A40", .4, 15.)
        # brug: planken, leuning, lantaarns
        pl, bk, la = [], [], []; rg = np.random.default_rng(2); T4 = lambda b, M: (b[0] @ np.array(M)[:3, :3].T + np.array(M)[:3, 3], b[1])
        for s in np.arange(BR[0] - 1.6, BR[1] + 1.6, .42): pl.append(T4(box(.37, 6.4 + rg.uniform(-.2, .2), .12, (0, 0, -.045 - .12 * cl(abs(s - 170) - 12.6) + rg.uniform(-.012, .012))), P(s, 0)))
        for q in (-1, 1):
            for z, r_ in ((1.05, .05), (.6, .035), (-.25, .16)): bk.append(tube(np.array([side(s, q * 3.05, z) for s in np.arange(BR[0] - 2, BR[1] + 2.1, 1.)]), r_, 7))
            for s in np.arange(BR[0] - 1.5, BR[1] + 2, 3.): bk.append(T4(lathe([(.06, -.5), (.06, 1.1)], 8), P(s, q * 3.05)))
            for s in np.arange(BR[0] - 1.5, BR[1] + 2, 6.): bk.append(T4(lathe([(.045, 1.), (.045, 2.5)], 8), P(s, q * 3.05))); la.append(T4(lathe([(.001, 2.42), (.10, 2.5), (.12, 2.68), (.001, 2.8)], 10), P(s, q * 3.05)))
        mesh("planken", *merge(pl), W, None, False); mesh("leuning", *merge(bk), W2); mesh("lantaarns", *merge(la), WL)
        # tunnel: gewelf met lichtringen, rotsachtige ingang
        TM = flat("beton", "#343B4C", .75); mesh("gewelf", *arch(at, hd, *TU, 4.7, -.12, pi + .12), TM); mesh("ringen", *merge([tube(np.array([side(s, cos(a) * 4.55, sin(a) * 4.55) for a in np.linspace(.02, pi - .02, 30)]), .065, 7, (cos(hd(s)), sin(hd(s)), 0)) for s in np.arange(TU[0] + .3, TU[1] + .1, 6.6)]), flat("ring", "#FF8C32", .4, 7.5)); SM = bpy.data.materials["sneeuw"]
        for s, d in ((TU[0], -1), (TU[1], 1)):
            nr, na = 34, 90; R = 4.65 + 17 * np.linspace(0, 1, nr) ** 1.3; a = np.linspace(-.25, pi + .25, na); A, B = np.meshgrid(R, a, indexing="ij"); u = (A - 4.65) / 17; dp = d * (.5 - 9 * u ** .8 + 2.2 * (fbm(A * np.cos(B) / 3 + 40, A * np.sin(B) / 3 + 40, 5, 4) - .5) * np.clip(u * 7, 0, 1)); c, h = np.array(at(s)), hd(s); vs = np.stack([c[0] + np.cos(h) * dp - np.sin(h) * A * np.cos(B), c[1] + np.sin(h) * dp + np.cos(h) * A * np.cos(B), c[2] + A * np.sin(B)], -1).reshape(-1, 3); o = mesh("poort", vs, quads(nr, na), SM, l=np.zeros(len(vs)), a=np.full(len(vs), 30.), r=np.ones(len(vs)) * .8)
            mesh("poortrand", *tube(np.array([side(s + d * .45, cos(q) * 4.7, sin(q) * 4.7) for q in np.linspace(-.05, pi + .05, 40)]), .24, 10, (cos(h), sin(h), 0)), TM)
        # station: gebogen dak, lichtlijnen, bord, kabelwiel; dan de lift omhoog
        GR, HR = flat("staal2", "#9AA6BC", .4, 0., HZ, .3), flat("dak2", "#18233C", .5, 0., HZ); v, f = arch(at, hd, ST - 5, ST + 9, 4.6, .16, pi - .16, .5, 24, .52); mesh("stationsdak", v + [0, 0, 3.1], f, HR).modifiers.new("d", "SOLIDIFY").thickness = .22
        mesh("staanders", *merge([T4(lathe([(.13, -1), (.13, 3.6)], 10), P(s, q * 4.35)) for s in (ST - 4.5, ST + 2, ST + 8.5) for q in (-1, 1)] + [T4(lathe([(2.1, 4.4), (2.25, 4.45), (2.25, 4.6), (2.1, 4.65)], 30), P(ST + 6, 0))]), GR)
        mesh("lijnlicht", *merge([tube(np.array([side(s, l, z) for s in np.arange(ST - 5, ST + 9.1, 1.)]), .055, 6) for l, z in ((-4.2, 3.75), (4.2, 3.75), (-2.3, 4.95), (2.3, 4.95))]), flat("lijnlicht", "#FFD79A", .4, 5., key="st"))
        mesh("bord", *T4(box(.16, 6.0, 1.15, (0, 0, 5.35)), P(ST - 5.3, 0)), flat("bord", "#10151F", .4), None, False); c = bpy.data.curves.new("t", "FONT"); c.body = "LAST LIFT  16:30"; c.size = .68; c.extrude = .02; c.align_x = "CENTER"; c.align_y = "CENTER"; c.font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Bold.otf"); o = obj("bordtekst", c, flat("bordtekst", "#FFB02E", .4, 2.6, key="st")); o.matrix_world = P(ST - 5.42, 0, 5.35) @ Rz(-pi / 2) @ Rx(pi / 2)
        l = bpy.data.lights.new("stl", "AREA"); l.energy = 150; l.size = 6; l.color = lin("#FFD39A")[:3]; o = obj("stl", l); o.matrix_world = P(ST + 1, 0, 4.7); G["stl"] = l
        CH = chair("zitje", GR); lam = mesh("zl", *lathe([(.001, -.12), (.12, 0), (.001, .12)], 6), flat("zl", "#FFE3B0", .5, 60., key="up")); cb, pts = [], []; sc = np.arange(ST + 4, N.LEN - 8, 2.); hc = lambda s: 4.5 + 3.4 * sm(cl((s - ST - 4) / 22))
        for q in (-1, 1): C_ = np.array([side(s, q * 2.25, hc(s)) for s in sc]); cb.append(tube(C_, .03, 5)); pts.append(C_[9::7])
        for s in (404, 446, 488): z = gr(s, 0); cb += [T4(lathe([(.34, z - .5), (.2, hc(s) + .4)], 12), P(s, 0)), tube(np.array([side(s, l, hc(s) + .25) for l in (-2.7, 0, 2.7)]), .14, 6)]
        mesh("kabels", *merge(cb), GR); Pn = np.vstack(pts); h = np.full(len(Pn), hd(ST + 40)); scatter("zitjes", CH, Pn, np.ones(len(Pn)), h); scatter("zls", lam, Pn - [0, 0, 2.3], np.ones(len(Pn)), h)
        G["sk"] = [(skier(i, c), s0, l) for i, (c, s0, l) in enumerate((("#2F86FF", 50, 2.7), ("#1FC27A", 74, -2.8), ("#F0409A", 84, 2.9), ("#FF8A1F", 268, -2.7)))]
        G["zon"] = sun((-1, -.10, -.13), 2.4, "#FF9A55", 3); GRB = flat("beugel", "#B9C3D4", .35, 0., None, .6); G["bar"] = mesh("beugel", *barmesh(), GRB)
    marks = (("r", RED, 34, 150, 15.), ("w", "#FFC070", 280, 354, 9.))
    cfg = dict(track=lambda: track(far), sky=mk, extra=extra, hut=False, gold=ST - 3, lift=(132, 1.1), marks=marks, rock=lambda s: bell(s, 246, 33, 8), wd=lambda s: 7.2 - 4.1 * bell(s, 170, 22, 4) - 2.5 * bell(s, 246, 36, 6) + 2.5 * sig((s - 335) / 6) + 5 * bell(s, 5, 24, 4),
               carve=lambda z, s, l, a: z - 34 * sm_(np.clip((13.5 - np.abs(s - 170) + 1.5 * (fbm(l / 5, s / 5, 77, 3) - .5) * 2) / 5.5, 0, 1)), trees=lambda s, A: ~((s < 50) & (s > -40)) & ~((s > 148) & (s < 192)) & ~((s > 352) & (A < 13)))
    rider, spray, at = close(True, cfg); return rider, spray, at, G
sm_ = lambda x: x * x * (3 - 2 * x)
def barmesh(): return merge([tube(np.array([[0, q * .78, 0], [.30, q * .78, -.30], [.62, q * .74, -.42]]), .024, 8, (0, 1, 0)) for q in (1, -1)] + [tube(np.array([[.62, -.74, -.42], [.66, -.4, -.42], [.66, .4, -.42], [.62, .74, -.42]]), .026, 8), tube(np.array([[.66, 0, -.42], [.80, 0, -.85], [.86, 0, -1.22]]), .02, 7, (0, 1, 0)), tube(np.array([[.86, -.42, -1.22], [.86, .42, -1.22]]), .028, 8)])
def light(G, q): G["sky"](q); G["zon"].data.energy = 2.4 * (1 - q) ** 1.5
def others(G, t):
    for e, s0, l in G["sk"]: s = s0 + 14 * (t - (0 if s0 < 200 else 5)); w = l + .7 * sin(s * .22); a = .16 * cos(s * .22); c = G["at"](s); h = G["hd"](s); e.matrix_world = Matrix.Translation((c[0] - sin(h) * w, c[1] + cos(h) * w, c[2] + .06)) @ Rz(h + a) @ Rx(-a * 1.2)
def hide(G): G["bar"].matrix_world = Matrix.Translation((0, 0, -900))
def r0():
    rider, spray, at, G = race(True); hide(G); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith(("poort", "gewelf", "ringen"))]
    def go(t): light(G, 0.); others(G, -1); setv("st", 5.); setv("goud", 0.); q = eio(seg(t, 1.5, 2.2)); B, b = rider(4 + .5 * t + 3.2 * ei(seg(t, 1.4, 2.4)), t * .35, 0., pitch=mix(-.02, -.10, q), look=15, crouch=.12 + .5 * q, vel=3, lens=mix(19, 17, q)); spray(B, b, t, 0.)
    return go
TT = np.linspace(0, 11.8, 2400); VV = np.interp(TT, [0, .6, 2.5, 4.0, 6.0, 8.3, 9.4, 10.3, 10.8, 11.8], [22, 33, 37, 34, 37, 39, 33, 9, 5, 5]); PS = 16 + np.r_[0, np.cumsum(VV[:-1] * np.diff(TT))]; PS = 16 + (PS - 16) * (ST - 2 - 16) / (float(np.interp(10.75, TT, PS)) - 16)
def r1():
    rider, spray, at, G = race(); hide(G)
    def go(t):
        s = float(np.interp(t, TT, PS)); light(G, sm(seg(t, .5, 8.6))); others(G, t); setv("goud", 1.1); setv("st", 5.); inn = seg(s, TU[0] - 4, TU[0] + 4) - seg(s, TU[1] - 4, TU[1] + 4); br = bell(s, 170, 17, 4)
        B, b = rider(s, t, 0., pitch=-.13, look=mix(11, 14, inn), crouch=.12 + .35 * inn + .2 * br, lens=mix(16.5, 15.5, inn), vel=29); spray(B, b, t, (1 - inn) * (1 - br))
    return go
def c1():
    rider, spray, at, G = race(); bar = G["bar"]
    def go(t):
        s = float(np.interp(t + 9.4, TT, PS)); light(G, 1.); others(G, t + 9.4); setv("goud", 1.1); sit = eio(seg(t, 1.32, 1.5)); up = max(0, s - ST - 1.5); air = .9 * sm(cl(up / 5)) + max(0, up - 3) * .10; bump = .06 * math.exp(-9 * max(0, t - 1.42)) * cos(30 * max(0, t - 1.42)) if t > 1.42 else 0
        off = 0. if t > 1.92 else 1.; setv("st", 5. * off); G["stl"].energy = 150 * off; setv("up", 60.)
        B, b = rider(s, t, air + bump * .3, pitch=mix(-.10, .03, sit), look=14, crouch=mix(.15, 1., sit), lens=17, vel=6); spray(B, b or .3, t, cl(1.5 - t * 1.3))
        a = mix(-1.9, 0, eio(seg(t, 1.55, 2.0))) + .06 * math.exp(-8 * max(0, t - 2.0)) * sin(26 * max(0, t - 2.0)); bar.matrix_world = (B @ Matrix.Translation((-.05, 0, 1.22)) @ Ry(a)) if t > 1.35 else Matrix.Translation((0, 0, -900))
    return go

# ---------------------------------------------------------------- de berg
def berg(q, dsky=(.35, 1, .02)):
    D = mountain(); D["P"] = pistes(D); setsky = sky(dsky); setsky(q); v = D["vil"]; F = D["F"]; K = [(v[2], D["M1"]), (v[1], D["R1"]), (v[0], D["L1"]), (D["M1"], D["T0"]), (v[0], D["M1"]), (D["L1"], D["T0"]), (D["R1"], D["T0"])]; ico = lathe([(.001, -1), (.7, -.7), (1, 0), (.7, .7), (.001, 1)], 6); cab = flat("kabel", "#8FA3C8", .5, .2); L = []; m = 22
    for i, (a, b) in enumerate(K):
        n = 60; p = np.stack([np.linspace(a[j], b[j], n) for j in (0, 1)], 1); z = F(p[:, 0], p[:, 1]); tw = np.arange(0, n, 6); hz = np.interp(np.arange(n), tw, z[tw]); up = np.maximum(0, (z + .05 - hz)).max(); Q_ = np.stack([p[:, 0], p[:, 1], hz + min(up, .35) + .09], 1); mesh("kabel", *tube(Q_, .0045, 4), cab); o = mesh("lamp%d" % i, ico[0] * .021, ico[1], flat("ll%d" % i, "#FFE9BE", .5, 20., key="ll%d" % i)); L.append((scatter("rij%d" % i, o, np.zeros((m * 2, 3)), np.ones(m * 2), np.zeros(m * 2)), Q_))
    def upd(t):
        for o, q_ in L: P = np.concatenate([np.stack([np.interp((np.arange(m) / m + d * t * .012) % 1 * (len(q_) - 1), np.arange(len(q_)), q_[:, j]) for j in range(3)], 1) + [.02 * d, 0, 0] for d in (1, -1)]); o.data.vertices.foreach_set("co", P.astype(np.float32).reshape(-1)); o.data.update()
    D["up"] = upd; D["sky"] = setsky; D["L"] = L; dressing(D); return D
RUNS = ("b1", "b2", "b3", "r1", "r2", "r3", "k1", "k2")
OFF = {3: .75, 1: 1.05, 5: 1.33, 2: 1.59, 6: 1.83, 4: 2.05}     # tijdstip waarop elke lift uitgaat; lift 0 blijft branden
def l1():
    D = berg(.25)
    def go(t):
        D["up"](t); D["sky"](mix(.22, .5, t / 3.1)); setv("g", 0.); [(setv(k, 1.2), setv(k + "_dim", .22)) for k in RUNS]
        for i in range(7): a = OFF.get(i, 99); setv("ll%d" % i, 20. * (1 if t < a or a + .07 < t < a + .11 else 0) if i else 20 + 16 * sm(seg(t, 2.25, 2.7)))
        e = t / 3.1; cam(ORB(mix(.16, -.10, e), mix(12.4, 11.0, e), mix(3.7, 3.2, e)), (.1, -1.0, mix(2.55, 2.45, e)), 31)
    return go
def l2():
    D = berg(.55); q = D["P"]["g"]; sg = gaussian_filter(q, (90, 0), mode="nearest")
    def go(t):
        D["up"](t + 4); D["sky"](.55); [(setv(k, 1.2), setv(k + "_dim", .12)) for k in RUNS]; [setv("ll%d" % i, 0 if i else 34.) for i in range(7)]; p = cl(.02 + .98 * sm(seg(t, .08, 2.0))); setv("g", 1.1 if p >= 1 else p); f = V(sg[int(min(len(q) - 1, p * (len(q) - 1)))]); a = -.45 + t * .34; d = V((sin(a), -cos(a), .55)).normalized(); cam(f + d * 3.2, f + V((0, .1, mix(.3, 1.2, sm(seg(t, .2, 1.4))) - .9 * sm(seg(t, 1.9, 2.5)))), 26, -.04 * sin(t * 1.3))
    return go
def c2():
    D = berg(1.); K = .02; ski, hands, arms, cufs, pol = body(); [setattr(o, "hide_render", True) for o in pol]; GRB = flat("beugel", "#B9C3D4", .35, 0., None, .6); bar = mesh("beugel", *barmesh(), GRB); GR = flat("staal2", "#9AA6BC", .4); CH = chair("zitje", GR); lam = mesh("zl", *lathe([(.001, -.12), (.12, 0), (.001, .12)], 6), flat("zl", "#FFE3B0", .5, 10.))
    A, B_ = V((.95, -8.3, .85)), V((.10, -2.3, 3.05)); d = (B_ - A).normalized(); yaw = math.atan2(d.y, d.x); u = np.linspace(-.1, 1, 60); cb = np.array([A + (B_ - A) * q for q in u]) + [0, 0, .066]; sd = V((-sin(yaw), cos(yaw), 0)); mesh("kabel2", *merge([tube(cb, .0007, 5), tube(cb + np.array(sd) * -.10, .0007, 5)]), flat("kabel2", "#141C30", .8)); P = np.array([A + (B_ - A) * q + V((0, 0, .066)) + sd * o for o, r_ in ((0, np.arange(.16, .97, .085)), (-.10, np.arange(.06, .97, .085))) for q in r_]); hh = np.full(len(P), yaw); scatter("zitjes", CH, P, np.full(len(P), K), hh); scatter("zls", lam, P - [0, 0, 2.3 * K], np.full(len(P), K), hh)
    r = np.random.default_rng(5); n = 900; fl = mesh("vlok", *lathe([(.001, -1), (.8, -.5), (.8, .5), (.001, 1)], 5), flat("vlok", "#FFFFFF", .8, .35)); U = r.random((n, 6)); so = scatter("vlokken", fl, np.zeros((n, 3)), r.uniform(.00012, .0003, n), np.zeros(n)); l = bpy.data.lights.new("eigen", "POINT"); l.energy = .0045; l.color = lin("#FFD9A8")[:3]; l.shadow_soft_size = .004; lo = obj("eigen", l); CAM.data.clip_start = .0008
    def go(t):
        D["up"](t + 7); D["sky"](1.); [(setv(k, 1.2), setv(k + "_dim", .85)) for k in RUNS]; setv("g", 1.1); [setv("ll%d" % i, 0. if i else 26.) for i in range(7)]
        p = A + (B_ - A) * (.006 * t + .03); sw = .035 * sin(t * 1.5); M = Matrix.Translation(p) @ Rz(yaw) @ Matrix.Diagonal((K, K, K, 1)) @ Ry(sw * .5); E = M @ V((0, 0, .0)); C = Matrix.Translation(E) @ Rz(yaw + .03 * sin(t * .6) - .02) @ Ry(mix(.20, -.13, eio(seg(t, .15, 2.3)))) @ Rx(sw * .25); CAM.matrix_world = C @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); CAM.data.lens = 19; lo.matrix_world = M @ Matrix.Translation((.25, .0, .55))
        for i, q in enumerate((1, -1)): ski[i].matrix_world = M @ Matrix.Translation((.98, q * .19, -1.30 + .02 * sin(t * 2 + i))) @ Rz(q * (.05 + .03 * sin(t * 1.7 + i))) @ Ry(.10 + .07 * sin(t * 1.9 + i * 1.3))
        bar.matrix_world = M @ Matrix.Translation((-.02, 0, -.12))
        for q, e, a, c in zip((1, -1), hands, arms, cufs): HM = M @ Matrix.Translation((.60, q * .30, -.52)); e.matrix_world = HM @ Rz(-q * .1) @ Rx(pi / 2) @ Ry(.25); el = (M @ V((-.02, q * .44, -.50))) - HM.translation; a.matrix_world = c.matrix_world = Matrix.Translation(HM.translation) @ el.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((K, K, K, 1))
        W_ = np.array(M @ V((0, 0, 0))) + np.stack([(U[:, 0] - .5) * .5 + .010 * np.sin(t + U[:, 3] * 9), (U[:, 1] - .15) * .5, ((U[:, 2] - t * .10 * (.6 + U[:, 4])) % 1 - .5) * .42], 1); so.data.vertices.foreach_set("co", W_.astype(np.float32).reshape(-1)); so.data.update()
    return go
N.FN = dict(r0=r0, l1=l1, l2=l2, r1=r1, c1=c1, c2=c2)
if __name__ == "__main__": N.main()
