#!/usr/bin/env python3
"""Grappige realistische POV-film "Follow me!": iedereen verdwijnt een andere kant op en vindt elkaar terug. Bouwt op promo-real.py en promo-easy.py. Blender (Cycles), alleen code.
  ~/bl/v/bin/python tools/promo-follow.py <map> stills f1:1.5 f2:6.0      f1 = volgen, kwijt, lichtzuilen (0-10,4 s), f2 = naar de vlag en weer samen (10,4-20 s)
Tekst, geluid en montage: promo-follow.html, promo-follow-music.py en promo-night-mix.py (FILM=follow). Piste- en bordnamen zijn verzonnen.
"""
import importlib.util, os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_s = importlib.util.spec_from_file_location("easy", os.path.join(_d, "promo-easy.py")); E = importlib.util.module_from_spec(_s); _s.loader.exec_module(E)
globals().update({k: v for k, v in vars(E).items() if not k.startswith("__")})
RD, GL, GR, PA = "#E0342A", "#F5B81E", "#1FA86B", "#8A4FD0"      # jassen en lichtzuilen: rood, geel, groen, paars
bol = lambda t, m, w: math.exp(-((t - m) / w) ** 2)
# ---------------------------------------------------------------- mensen
def mens(jk, tr, hl, sta=False, los=(), naam="sk"):         # skiër; los = armen (1 links, -1 rechts) die apart bewegen. Kijkt langs +x, voeten op z = 0
    P = lambda *a: [np.array(q, float) for q in a]; bb = ((-.45, .75), (-.7, .7), (-.05, 1.95)); st = .02; o = []; mt = lambda n, c, ro=.7: flat(n, c, ro, 0., None); mov = []
    if sta: legs = [(P((0, .14 * q, .12), (.05, .15 * q, .48), (-.02, .10 * q, .90)), (.092, .102, .125)) for q in (1, -1)]; body = [(P((-.02, .06 * q, .87), (0, .05 * q, 1.12), (.02, .05 * q, 1.40)), (.150, .150, .145)) for q in (1, -1)] + [(P((.03, 0, 1.44), (.05, 0, 1.56)), (.105, .088))]; sh = lambda q: (.02, .18 * q, 1.44); el, ha = (lambda q: (.02, .34 * q, 1.18)), (lambda q: (.16, .26 * q, 1.00)); hd_ = (.05, 0, 1.72)
    else: legs = [(P((0, .15 * q, .12), (.16, .17 * q, .48), (-.10, .10 * q, .86)), (.075, .088, .125)) for q in (1, -1)]; body = [(P((-.12, 0, .88), (-.02, 0, 1.12), (.12, 0, 1.36)), (.155, .165, .165))]; sh = lambda q: (.10, .19 * q, 1.38); el, ha = (lambda q: (.12, .36 * q, 1.14)), (lambda q: (.40, .34 * q, 1.06)); hd_ = (.18, 0, 1.64)
    body += [(P(np.array(sh(1)) * (1, .85, 1), np.array(sh(-1)) * (1, .85, 1)), (.087, .087))]; blk = [(P((-.05, .15 * q, .06), (.12, .15 * q, .06), (.01, .15 * q, .27)), (.062, .056, .069)) for q in (1, -1)]; pk = []
    for q in (1, -1):
        if q in los: continue
        body.append((P(sh(q), el(q), ha(q)), (.080, .067, .052))); h = np.array(ha(q)); blk.append((P(h + (.02, 0, -.01), h + (.07, 0, -.01)), (.056, .050)))
        pk.append(tube(np.array([h + (.05, 0, .08), h + ((-.55, .12 * q, -.84) if not sta else (.10, .10 * q, -.98))]), .009, 5))
    kreuk = lambda G: .008 * np.sin(G[..., 2] * 42 + 5 * np.sin(G[..., 1] * 9)); hx = np.array(hd_)
    for nm, pr, c, nz in (("broek", legs, tr, kreuk), ("jas", body, jk, kreuk), ("zwart", blk, "#15171B", None), ("helm", [(P(hx - (.02, 0, .02), hx + (.01, 0, .02)), (.130, .126))], hl, None)) + ((("tas", [(P((-.20, 0, 1.02), (-.08, 0, 1.36)), (.12, .11))], "#23272E", None),) if not sta else ()): v, f = sdf_mesh(pr, bb, st, .03, nz); o.append(mesh(naam, v, f, mt(naam + nm, c)))
    o.append(mesh(naam, *merge([box(1.72, .085, .02, (.12, .15 * q, .012)) for q in (1, -1)]), mt(naam + "ski", "#C23A2A", .4)))
    if pk: o.append(mesh(naam, *merge(pk), mt(naam + "stok", "#2A2E35", .4)))
    v, f = lathe([(.001, -.02), (.098, -.02), (.10, .02), (.001, .02)], 24); o.append(mesh(naam, v @ np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]) * np.array([1.3, 1., .62]) + hx + np.array([.115, 0, 0]), f, mt(naam + "bril", "#2B1B10", .12)))
    for q in los:                                           # losse arm: schouder in de oorsprong, wijst omhoog
        ab = ((-.2, .3), (-.25, .25), (-.15, .85)); a1 = mesh(naam, *sdf_mesh([(P((0, 0, 0), (.01, .06 * q, .27), (.05, .02 * q, .54)), (.082, .067, .052))], ab, st, .03, kreuk), mt(naam + "arm", jk)); a2 = mesh(naam, *sdf_mesh([(P((.05, .02 * q, .56), (.06, .01 * q, .64)), (.054, .058))], ab, st, .03), mt(naam + "want", "#15171B")); r = [a1, a2]
        if not sta: r.append(mesh(naam, *tube(np.array([[-.02, 0, .50], [.30, 0, 1.62]]), .010, 5), mt(naam + "stok2", "#2A2E35", .4)))
        mov.append((r, sh(q), q))
    return o, mov
def zet(p, M, arm=lambda q: Matrix.Identity(4)):            # mens neerzetten; arm(q) draait de losse arm om de schouder
    for o in p[0]: o.matrix_world = M
    for r, s, q in p[1]:
        for o in r: o.matrix_world = M @ T_(*s) @ arm(q)
def rijd(p, pos, t, arm=lambda q: Matrix.Identity(4), extra=None):   # pos(t) -> x, y, z; richting, helling en het leunen in de bocht volgen uit de baan
    a, b, c = (np.array(pos(t + k)) for k in (-.10, 0, .10)); u, w = b - a, c - b; h0, h1 = math.atan2(u[1], u[0]), math.atan2(w[1], w[0]); v = math.hypot(*(c - a)[:2]) / .2; dh = (h1 - h0 + pi) % tau - pi
    M = T_(*b) @ Rz((h0 + dh / 2)) @ Ry(-math.atan2(c[2] - a[2], v * .2 + 1e-6) * .85) @ Rx(-cl(math.atan(dh / .10 * v / 9.8) * .85, -.7, .7)); zet(p, M @ extra if extra else M, arm)
# ---------------------------------------------------------------- lichtzuil met een speld erboven (zoals op de kaart in de app)
def schijf(r, n=48, x=0., c=(0, 0)): a = np.arange(n) * tau / n; v = np.vstack([[x, *c], np.stack([np.full(n, x), c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)]); i = np.arange(n); return v, np.stack([np.zeros(n, int), 1 + i, 1 + (i + 1) % n], 1)
def licht(nm, col, k): n = NT(nm); return n.done(n.n("Emission", {0: lin(col), 1: k}).outputs[0])
def zuil(col, vlag=False):
    n = NT("zuilm"); u, v = n.at("u"), n.at("v"); r = n.ma("SUBTRACT", 1., n.ma("ABSOLUTE", u)); kern = n.ma("POWER", r, 5.); a = n.ma("MULTIPLY", n.ma("MINIMUM", 1., n.ma("ADD", n.ma("MULTIPLY", n.ma("POWER", r, 1.6), .85), n.ma("MULTIPLY", kern, .4))), n.ma("SUBTRACT", 1., n.ma("MULTIPLY", v, .35)))
    c = n.n("Mix", {0: n.ma("MULTIPLY", kern, .45), 6: lin(col), 7: (1, 1, 1, 1)}, data_type="RGBA").outputs[2]; m = n.done(n.n("MixShader", {0: a, 1: n.n("BsdfTransparent").outputs[0], 2: n.n("Emission", {0: c, 1: 1.25}).outputs[0]}).outputs[0])
    us, vs = np.linspace(-1, 1, 21), np.linspace(0, 1, 12); U, W_ = np.meshgrid(us, vs, indexing="ij"); b = mesh("zuil", np.stack([0 * U, U, W_], -1).reshape(-1, 3), quads(21, 12), m, u=U.ravel(), v=W_.ravel())
    wit, kl = licht("speldwit", "#FFFFFF", 1.15), licht("speldkleur", col, 1.05); pt = (np.array([(0, -.62, -.78), (0, .62, -.78), (0, 0, -1.62)]), np.array([(0, 1, 2)])); S_ = [mesh("speld", *schijf(1.), wit), mesh("speld", *pt, wit), mesh("speld", *schijf(.85, x=-.02), kl)]
    if vlag: S_.append(mesh("speld", *merge([(np.array([(-.04, .34, -.50), (-.04, .24, -.50), (-.04, .24, .52), (-.04, .34, .52)]), np.array([(0, 1, 2), (0, 2, 3)])), (np.array([(-.04, .24, .52), (-.04, -.44, .24), (-.04, .24, -.04)]), np.array([(0, 1, 2)]))]), wit))
    else:                                                   # poppetje: hoofd en schouders
        a_ = np.linspace(0, pi, 25); sc = np.stack([np.full(25, -.04), .50 * np.cos(a_), -.52 + .50 * np.sin(a_)], 1); S_.append(mesh("speld", *merge([schijf(.25, x=-.04, c=(0, .30)), (np.vstack([[-.04, 0, -.52], sc]), np.array([(0, i + 1, i + 2) for i in range(24)]))]), wit))
    for o in [b] + S_: o.visible_diffuse = o.visible_shadow = o.visible_glossy = False
    def zt(voet, eye, el, k, br=1., wd=.021):               # el = hoogte van de speld als hoek boven de kijker, k = 0..1 groei
        voet = V(voet); d = voet - eye; h = math.hypot(d.x, d.y); top = eye.z + h * math.tan(el); a = math.atan2(d.y, d.x); k = max(k, 1e-4); L_ = (top - 1.5 * h * .058 * br - voet.z)
        b.matrix_world = T_(*voet) @ Rz(a) @ Matrix.Diagonal((1, h * wd * br, L_ * min(k, 1), 1)); r_ = h * .058 * br * eo(cl((k - .55) / .45)) * (1 + .22 * bol(k, 1.12, .10)) + 1e-4
        for o in S_: o.matrix_world = T_(voet.x, voet.y, voet.z + L_ * min(k, 1.) + 1.55 * r_) @ Rz(a) @ Matrix.Scale(r_, 4)
    return zt
eo = lambda x: 1 - (1 - cl(x)) ** 3
def spatten(ns=2600, sd=8, a=.0016, b=.0075): r = np.random.default_rng(sd); rn = r.random((ns, 7)); v, f = crumbs(np.zeros((ns, 3)), a + b * r.random(ns) ** 3, r); o = mesh("spat", v, f, flat("vlok", "#FFFFFF", .8, .10)); v = v.reshape(-1, 6, 3); return rn, lambda W_: (o.data.vertices.foreach_set("co", (W_[:, None] + v).astype(np.float32).reshape(-1)), o.data.update())
# ---------------------------------------------------------------- jijzelf: ski's, handen en camera; blik(t, eye) geeft draaien en kantelen van het hoofd
def basis(vt, vv, s0, lw, lens=lambda t: 18.):
    sky(); far(); T, ph, at, hd, field, WD, BR = R.slope(); ski, hands, arms, cufs, pol = gear(); scenery(at, hd, field, WD, BR); CAM.data.clip_end = 60000; CAM.data.clip_start = .03; zz = lambda x, y: float(field(np.array([x]), np.array([y]))[0][0])
    def pl(s, l): c = at(s); h = hd(s); return c[0] - sin(h) * l, c[1] + cos(h) * l
    P3 = lambda s, l: (lambda q: (q[0], q[1], zz(*q)))(pl(s, l)); tt = np.linspace(-.1, 11, 1600); v_ = np.maximum(0, np.interp(tt, vt, vv)); ss = s0 + np.r_[0, np.cumsum(v_[:-1] * np.diff(tt))]; rn, sp = spatten(); ht = lambda s: hd(s) + math.atan2(lw(s + .3) - lw(s - .3), .6)
    def ik(t, blik, poot=None):
        s, v = float(np.interp(t, tt, ss)), float(np.interp(t, tt, v_)); acc = float(np.interp(t + .1, tt, v_) - np.interp(t - .1, tt, v_)) / .2; rem = cl(-acc / 6) * cl(v / 1.5); go_ = cl(v / 6); x, y, z = P3(s, lw(s)); a, b = P3(s + .8, lw(s + .8)), P3(s - .8, lw(s - .8)); sl = math.atan2(a[2] - b[2], 1.6); bank = cl((ht(s + 2) - ht(s - 1)) / 3 * v * v / 9.8 * .8, -.6, .6)
        H0 = ht(s) - .30 * rem; B = T_(x, y, z) @ Rz(H0) @ Ry(-sl); BK = B @ Rx(-bank - .10 * rem)
        for i, o in enumerate(ski):
            q = 1 - 2 * i; fo = .42 + .05 * q * np.sign(bank) * go_; us_ = np.linspace(-.7, .7, 9); wd = .17 + .05 * rem; W0 = [B @ V((fo + u, q * wd, 0)) for u in us_]; zs = field(np.array([w.x for w in W0]), np.array([w.y for w in W0]))[0]; k_, c_ = np.polyfit(us_, zs, 1); c_ += max(0, float((zs - k_ * us_ - c_).max()) - .008); W1 = B @ V((fo, q * wd, 0)); jt = .004 * shake(t, 47, i * 2.) * go_
            o.matrix_world = T_(W1.x, W1.y, c_ + abs(jt)) @ Rz(H0 - q * (.012 + .10 * rem) + jt) @ Ry(-math.atan(k_) - jt) @ Rx(-bank * .95 - .12 * rem) @ T_(0, 0, .004 + abs(sin(bank)) * .045)
        eye = (BK @ T_(-.02 + .08 * rem, 0, 1.54 - .10 * rem)).translation + V((0, 0, (.012 * shake(t, 21, 1) + .02 * shake(t, 5.3, 2)) * go_ + .010 * sin(t * 1.9))); yw, neer, rol = blik(t, eye, ht(s))
        camset(Matrix.Translation(eye) @ Rz(yw + (.010 * shake(t, 6.1, 3)) * (.3 + go_)) @ Ry(neer + .010 * shake(t, 19, 4) * go_ + .010 * shake(t, 4.1, 5) * (.4 + go_)) @ Rx(-bank * .6 + rol + .010 * shake(t, 7.7, 6) * go_), lens(t))
        for i in range(2):
            q = 1 - 2 * i; tap = max(0, -bank * q) * .22; sw = .05 * sin(t * 4.4 + i * pi) * go_ + tap; dh = poot(t, q) if poot else (0, 0, 0); hold(i, BK @ T_(.50 + sw + dh[0], q * (.33 + tap * .3 + .06 * rem) + dh[1], 1.00 + .03 * sin(t * 4.4 * go_ + i * pi + 1) + .5 * tap + .008 * shake(t, 23, i * 3.) * go_ + dh[2]), BK, q, tap, hands, arms, cufs, pol)
        a_ = (rn[:, 0] + t * 2.4) % 1; k = cl((abs(bank) * 2.2 + .12) * go_ + 1.1 * rem); out = np.sign(bank or 1); L = np.stack([.95 - a_ * 3.2 * (1 - .8 * rem) + rn[:, 1] * .7, (rn[:, 5] - .5) * (.34 + .7 * rem) + out * (.20 + a_ * (.35 + 1.7 * rn[:, 2]) * k) * (1 - rem) - rem * a_ * 1.6 * rn[:, 2], a_ * (.45 + 1.15 * rn[:, 3]) * k - 1.0 * a_ * a_ * k + .02], 1); Mx = np.array(B); W_ = L @ Mx[:3, :3].T + Mx[:3, 3]; W_[rn[:, 4] > k] = (0, 0, -900); sp(W_)
        return s, v, eye, BK
    return ik, P3, pl, zz, at, hd, ht, BR, float(ss[-1]), field
def donker():
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"
naar = lambda e, p: math.atan2(p[1] - e.y, p[0] - e.x)
# ---------------------------------------------------------------- deel 1: volgen, splitsing, alleen, en dan de lichtzuilen
KANT = 113.                                                 # hier zakt de piste ineens weg: wie eroverheen gaat, is uit beeld
def f1():
    zon(92, 25); R.LINKS = (-.26, 0.); R.bult = lambda s: -.24 * 5 * np.logaddexp(0, (np.asarray(s, float) - KANT) / 5); lw = lambda s: 1.3 * sin(s / 12.5 + .2) * seg(s, 20, 34) * (1 - seg(s, 60, 78))
    ik, P3, pl, zz, at, hd, ht, (TB, pb, SB), S1, _ = basis([0, 2.6, 3.6, 5.5, 5.7], [10.6, 12., 10.5, .0, 0], 27., lw, lambda t: 18. + 13. * sm(seg(t, 2.4, 3.2)) * (1 - sm(seg(t, 5.0, 5.9))) + 7. * sm(seg(t, 7.1, 8.1)))
    rood = mens(RD, "#20242B", "#F2F4F6", los=(-1,)); geel, groen, paars = mens(GL, "#2F3A48", "#16181C"), mens(GR, "#1C1F25", "#E8EBEF"), mens(PA, "#D9D5CC", "#22262C")
    def vm(s0, a, b, t1=1.5, t2=2.8): return lambda t: s0 + a * t + (b - a) * ((t2 - t1) * cl((t - t1) / (t2 - t1)) ** 2 / 2 + max(0, t - t2))      # eerst mee, dan gas geven
    sr, sg_, sn, sp_ = vm(33.4, 11.2, 17.5), vm(37.5, 11.2, 17.), vm(35.2, 11.2, 13.5), vm(35.8, 11.2, 14.5)
    pr = lambda t: P3(sr(t), .15 + 1.3 * sin(sr(t) / 9.)); pg = lambda t: P3(sg_(t), 1.3 + 1.0 * sin(sg_(t) / 7.5 + 2))
    pn = lambda t: P3(sn(t), 2.7 + .6 * sin(sn(t) / 7.) + .045 * max(0, sn(t) - 68) ** 2 / (1 + max(0, sn(t) - 68) / 22))
    def pp(t):
        s = sp_(t); q = s - 83; a = pl(s, -2.7 + .6 * sin(s / 8.))
        if q > 0: i = min(q, 250); c = [np.interp(i, SB, TB[:, j]) for j in (0, 1)]; h = np.interp(i, SB, pb); b = (c[0] + sin(h) * 2., c[1] - cos(h) * 2.); k = sm(q / 26); a = (mix(a[0], b[0], k), mix(a[1], b[1], k))
        return (*a, zz(*a))
    h1 = ht(S1); o1 = V((*pl(S1, lw(S1)), 0)); ver = lambda gr, d: (lambda x, y: (x, y, zz(x, y)))(o1.x + d * cos(h1 + math.radians(gr)), o1.y + d * sin(h1 + math.radians(gr)))
    Z = [(zuil(GL), ver(7., 205.), 7.50, .150), (zuil(GR), ver(20., 120.), 8.04, .040), (zuil(PA), ver(-19., 115.), 8.57, .075), (zuil(RD), ver(-6.5, 150.), 9.11, .205)]; donker()
    def blik(t, eye, h):
        a = naar(eye, pr(min(t, 4.9))); yw = mix(h, a, .55 * (1 - seg(t, 5.2, 5.9))); L_, R_ = naar(eye, pn(min(t, 4.6))), naar(eye, pp(min(t, 5.0))); kl_ = seg(t, 2.75, 3.15) * (1 - seg(t, 3.45, 3.8)); kr = seg(t, 3.55, 3.95) * (1 - seg(t, 4.3, 4.65)); yw = mix(mix(yw, L_, .8 * kl_), R_, .8 * kr)
        yw += .40 * (seg(t, 5.75, 6.15) * (1 - seg(t, 6.35, 6.75))) - .42 * (seg(t, 6.45, 6.9) * (1 - seg(t, 7.0, 7.4))); return yw, .135 - .02 * seg(t, 7.3, 8.) + .05 * bol(t, 5.4, .5), .05 * bol(t, 3.1, .3) - .05 * bol(t, 3.95, .3)
    def poot(t, q): k = seg(t, 5.7, 6.2) * (1 - seg(t, 7.0, 7.5)); return (.04 * k, .16 * q * k, .10 * k)                    # "waar zijn ze?"
    def go(t):
        _, _, eye, _ = ik(t, blik, poot); kr = 1 - seg(t, 1.9, 2.5)
        rijd(rood, pr, t, lambda q: Ry(mix(1.75, -.05 + .22 * sin(t * 11), kr)) @ Rx(-.12)); rijd(geel, pg, t); rijd(groen, pn, t); rijd(paars, pp, t)
        for p, k in ((rood, 6.6), (geel, 6.6), (groen, 6.4), (paars, 6.9)):
            if t > k: zet(p, T_(0, 0, -900))
        for z, v, a, el in Z: z(v, eye, el, (1.12 * eo((t - a) / .42) - .12 * seg(t, a + .42, a + .62)) if t > a else 0)
    return go
# ---------------------------------------------------------------- deel 2: de vlag, erheen, en de rode die als laatste binnenploft
def f2():
    zon(57, 17); R.LINKS = (.30, .10); R.bult = lambda s: 0. * np.asarray(s, float); s0, VL = 152., 206.; lw = lambda s: 1.7 * sin((s - s0) / 8.6 + .6) * (1 - seg(s, 186, 199))
    ik, P3, pl, zz, at, hd, ht, _, S1, field = basis([0, 1.0, 3.6, 5.2, 5.4], [8.5, 11.2, 11., .0, 0], s0, lw, lambda t: mix(18., 23., sm(seg(t, 3.6, 5.2))))
    for o in bpy.data.objects:
        if o.name.startswith("decor"): o.matrix_world = Rz(math.radians(-24))
        if o.type == "LIGHT": o.data.color = lin("#FFD79C")[:3]; o.data.energy = 3.9
    print("stop", S1, flush=True); D0 = S1; plek = lambda ds, l: P3(D0 + ds, l)
    G_ = [(mens(GL, "#2F3A48", "#16181C", True, (1,), "wa"), plek(5.7, 1.5), 0.), (mens(PA, "#D9D5CC", "#22262C", True, (1,), "wb"), plek(6.9, .62), 1.7), (mens(GR, "#1C1F25", "#E8EBEF", True, (-1, 1), "wc"), plek(5.6, -1.4), 3.1)]
    fv = plek(7.4, -.40); mesh("mast", *tube(np.array([[0, 0, -.4], [0, 0, 3.9]]), .032, 10, (1, 0, 0)), flat("mastm", "#F3F5F8", .4)); mast = bpy.data.objects["mast"]; U, W_ = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 12), indexing="ij"); vl = mesh("doek", np.zeros((26 * 12, 3)), quads(26, 12), flat("doekm", "#FFB31A", .6, .22)); vl.data.polygons.foreach_set("use_smooth", np.ones(len(vl.data.polygons), bool))
    rood = mens(RD, "#20242B", "#F2F4F6"); zit = vriend(); TP = 5.62; ze = plek(3.9, .12); a0, a1 = pl(D0 - 5.5, 3.3), pl(D0 + 3.9, .12); hr = math.atan2(a1[1] - a0[1], a1[0] - a0[0])
    r = np.random.default_rng(12); m = 800; a, d = r.uniform(0, tau, m), np.abs(r.normal(.25, .55, m)); px, py = ze[0] + d * np.cos(a), ze[1] + d * np.sin(a); v, f = crumbs(np.stack([px, py, field(px, py)[0]], 1), .012 + .06 * r.random(m) ** 3, r); sn = flat("hoop", "#F2F6FB", .8); kl = mesh("kluit", v, f, sn)
    q = np.linspace(0, 1, 26); w = np.arange(72) * tau / 72; Q, A = np.meshgrid(q, w, indexing="ij"); RR = Q * 1.15; hh = .30 * np.exp(-((RR - .48) / .26) ** 2) * (1 + .7 * (fbm(np.cos(A) * 2 + 4, np.sin(A) * 2 + RR * 3, 5, 4) - .5)) + .05 * (fbm(RR * 9 + np.cos(A) * 5, np.sin(A) * 5, 7, 3) - .5) * (Q < .97) - .05 * Q ** 6
    X, Y = ze[0] + RR * np.cos(A), ze[1] + RR * np.sin(A); i = np.arange(25)[:, None] * 72; j = np.arange(72)[None]; j2 = (j + 1) % 72; hoop = mesh("hoop", np.stack([X, Y, field(X.ravel(), Y.ravel())[0].reshape(X.shape) + hh], -1).reshape(-1, 3), np.stack([i + j, i + 72 + j, i + 72 + j2, i + j2], -1).reshape(-1, 4), sn)
    sk2 = [mesh("skilos", *box(1.72, .085, .02), flat("v-ski2", "#C23A2A", .4)) for _ in "ab"]; rn, sp = spatten(1900, 21, .006, .036); Z = zuil("#FFB31A", True)
    # de gouden route: van jou naar de vlag
    sl_ = np.arange(s0 - 4, D0 + 6.2, .25); C = np.array([pl(k, lw(k)) for k in sl_]); hx = np.array([ht(k) for k in sl_]); rows = []
    for k in np.linspace(-.10, .10, 7): X, Y = C[:, 0] - np.sin(hx) * k, C[:, 1] + np.cos(hx) * k; rows.append(np.stack([X, Y, field(X, Y)[0] + .035], 1))
    n = NT("route"); u, v_ = n.at("u"), n.at("v"); g = n.n("Value"); g.name = "groei"; g2 = n.n("Value"); g2.name = "skier"; al = n.ma("MULTIPLY", n.n("MapRange", {0: n.ma("ABSOLUTE", v_), 1: .30, 2: 1., 3: .92, 4: 0.}).outputs[0], n.n("MapRange", {0: n.ma("SUBTRACT", g.outputs[0], u), 1: 0., 2: 5.}).outputs[0]); al = n.ma("MULTIPLY", al, n.n("MapRange", {0: n.ma("SUBTRACT", u, g2.outputs[0]), 1: 1.9, 2: 5., 3: 0., 4: .93}).outputs[0])
    n.done(n.n("MixShader", {0: al, 1: n.n("BsdfTransparent").outputs[0], 2: n.n("Emission", {0: lin("#FF8E08"), 1: 1.12}).outputs[0]}).outputs[0]); mesh("route", np.stack(rows, 1).reshape(-1, 3), quads(len(sl_), 7), n.m, u=np.repeat(sl_, 7), v=np.tile(np.linspace(-1, 1, 7), len(sl_))); donker(); nd = n.m.name
    def blik(t, eye, h):
        a = naar(eye, plek(6.8, .15)); yw = mix(mix(h, a, .75), a, seg(t, 3.6, 4.8)); yw += .16 * seg(t, 5.0, 5.35) * (1 - seg(t, 5.5, 6.0)); return yw, mix(.13, .20, seg(t, 3.8, 5.0)) + .05 * bol(t, 5.75, .2) - .04 * seg(t, 6.3, 7.4), .02 * sin(t * 40) * bol(t, 5.70, .12)
    def go(t):
        s, v, eye, _ = ik(t, blik); T0 = .22; k = cl((t - T0) / .26); val = (1 - k * k) * 26 if t > 0 else 26; bnc = .35 * abs(sin((t - T0 - .26) * 14)) * math.exp(-(t - T0 - .26) * 7) if t > T0 + .26 else 0; mast.matrix_world = T_(fv[0], fv[1], fv[2] + val + bnc * .4)
        b = Matrix.Translation((fv[0], fv[1], fv[2] + val + bnc * .4)) @ Rz(hd(D0) - pi / 2 - .15); ph = t * 7.5; Xd = U * 1.2; Yd = .24 * U * np.sin(U * 6.5 - ph) + .05 * U * np.sin(U * 13 - ph * 1.7 + W_ * 2); Zd = 3.85 - W_ * .85 - .16 * U ** 2 + .04 * U * np.sin(U * 5 - ph); co = np.stack([Xd, Yd, Zd], -1).reshape(-1, 3); Mb = np.array(b); vl.data.vertices.foreach_set("co", (co @ Mb[:3, :3].T + Mb[:3, 3]).astype(np.float32).ravel()); vl.data.update()
        uit = 1 - seg(t, 2.9, 3.7); Z(fv, eye, .16, 1.12 * eo((t - T0 - .2) / .4) * uit if t > T0 + .2 and uit > 0 else 0, 1.15, .020)
        for p, w, f0 in G_:
            a = math.atan2(eye.y - w[1], eye.x - w[0]); spr = .05 * abs(sin(t * 5 + f0)) * (1 - seg(t, 6.2, 7.)); kijk = 0.; M = T_(w[0], w[1], w[2] + spr) @ Rz(a + kijk) @ Rx(.03 * sin(t * 3 + f0)); amp = mix(.42, .26, seg(t, 6.2, 7.2)); zet(p, M, lambda q, f0=f0: Rx(-q * (.42 + amp * sin(t * mix(9, 6.5, seg(t, 6.2, 7.2)) + f0))))
        DIEP = T_(ze[0], ze[1], ze[2] - 2.6)               # wissel onder de sneeuw: zo blijft er door de bewegingsonscherpte geen spookbeeld hangen
        if t < 4.4 or t >= TP: zet(rood, DIEP)              # voor 4,4 s nog nergens te zien; hij komt van achter je
        else:
            def baan(t_): e = cl((t_ - 4.55) / (TP - 4.55), -.2, 1); e = e * (1.25 - .25 * e) if e > 0 else 1.25 * e; x, y = mix(a0[0], a1[0], e), mix(a0[1], a1[1], e); return x, y, zz(x, y)
            tu = seg(t, TP - .42, TP); rijd(rood, baan, t, extra=T_(0, 0, .55 * sin(tu * pi) - .25 * tu) @ Rz(.5 * sin(t * 13) * seg(t, 4.7, 5.0)) @ Ry(1.15 * tu * tu) @ Rx(.35 * sin(t * 11) + .7 * tu))
        op = t >= TP; e = math.exp(-max(0, t - TP) * 7) if op else 0; a = math.atan2(eye.y - ze[1], eye.x - ze[0])
        for o in zit: o.matrix_world = T_(ze[0], ze[1], ze[2] - .60 - .18 * e) @ Rz(a + .12 * sin(max(0, t - TP) * 9) * e) @ Rx(.05 * sin(t * 3.1)) @ Ry(.03 * sin(t * 2) - .25 * e) if op else DIEP
        for o in (kl, hoop): o.location = (0, 0, 0 if op else -900)
        for i, o in enumerate(sk2): c = plek(4.6 + .25 * i, -.62 - .26 * i); o.matrix_world = T_(c[0], c[1], c[2] + .52) @ Rz(hr + .4 - .9 * i) @ Ry(1.25 + .12 * i) @ Rx(.3) if op else DIEP
        tb = t - TP; L = np.zeros((len(rn), 3)); a_ = rn[:, 0] * tau; vh = .5 + 3.2 * rn[:, 1]; L[:, 0] = ze[0] + (.25 * rn[:, 2] + vh * tb) * np.cos(a_) + 1.2 * tb * cos(hr); L[:, 1] = ze[1] + (.25 * rn[:, 2] + vh * tb) * np.sin(a_) + 1.2 * tb * sin(hr); L[:, 2] = ze[2] + .1 + (1.2 + 4.2 * rn[:, 3]) * tb - 4.9 * tb * tb; L[(L[:, 2] < ze[2] - .3) | (tb < 0)] = (0, 0, -900); sp(L)
        nn = bpy.data.materials[nd].node_tree.nodes; nn["skier"].outputs[0].default_value = s + 14 * seg(t, 4.9, 5.6); nn["groei"].outputs[0].default_value = mix(s0 - 4, D0 + 12, seg(t, .55, 1.7))
    return go
N.SHOTS = dict(f1=10.4, f2=9.6); N.FN = dict(f1=f1, f2=f2); N.MOVE = N.MOVE + ("wa", "wb", "wc", "zuil", "speld", "mast")
if __name__ == "__main__": N.main()
