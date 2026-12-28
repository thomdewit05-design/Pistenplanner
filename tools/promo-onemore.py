#!/usr/bin/env python3
"""Grappige realistische POV-film "One more run": te laat bij de laatste lift, en dan een tweede kans. Bouwt op promo-follow.py. Blender (Cycles), alleen code.
  ~/bl/v/bin/python tools/promo-onemore.py <map> stills o1:1.0 ok:0.7 o2:3.0 o3:2.0
  o1 = te laat (0-7,2 s), ok = de klok draait terug (7,2-8,6 s), o2 = op tijd naar de lift (8,6-13,2 s), o3 = in de stoeltjeslift (13,2-20 s)
Tekst, geluid en montage: promo-onemore.html, promo-onemore-music.py en promo-night-mix.py (FILM=onemore). Station, tijden en namen zijn verzonnen.
"""
import importlib.util, os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_s = importlib.util.spec_from_file_location("follow", os.path.join(_d, "promo-follow.py")); Fo = importlib.util.module_from_spec(_s); _s.loader.exec_module(Fo)
globals().update({k: v for k, v in vars(Fo).items() if not k.startswith("__")})
SS, RW, LL, STAP = 115., 2.6, 250., 13.                     # plaats van het station, straal van het keerwiel, lengte van de lift, afstand tussen de stoelen
zs = lambda x: x ** 3 * (10 - 15 * x + 6 * x * x)            # zonder knik in de kromming: anders klapt het leunen in een paar beelden om
# ---------------------------------------------------------------- het terrein: de piste loopt uit in een dal, aan de overkant gaat de lift omhoog
def dal():
    sl = .25 + .07 * np.sin(XS / 34 + 1.) + .05 * np.sin(XS / 13.); basis_ = -np.cumsum(sl) * ds_; w = np.interp(XS, [-40, 72, 101, 122, 150, 300, 340, 1300], [-.25, -.25, -.012, .0, .30, .34, .05, -.1]); w = gaussian_filter(w, 6); want = np.cumsum(w) * ds_; i = np.argmin(np.abs(XS)); b = (want - want[i]) - (basis_ - basis_[i])
    R.bult = lambda s: np.interp(np.asarray(s, float), XS, b); R.LIP = -500.; R.FK = 4.; R.LINKS = (.30, .10)
def licht_(az, el, col, en, lucht_=.085):                   # zon verplaatsen: lamp en hemel samen
    zon(az, el); q = next(x for x in S.world.node_tree.nodes if x.type == "TEX_SKY"); q.sun_elevation = R.SUN_E; q.sun_rotation = pi / 2 - R.SUN_A; next(x for x in S.world.node_tree.nodes if x.type == "BACKGROUND").inputs[1].default_value = lucht_
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SUN": o.rotation_quaternion = V(tuple(-R.SD)).to_track_quat("-Z", "Y"); o.data.color = lin(col)[:3]; o.data.energy = en
def basis(*a):                                              # onderlaag van sneeuw: anders kijk je vanuit de lift door de naad tussen piste en omgeving heen (witte strepen)
    from scipy.spatial import cKDTree
    u = Fo.basis(*a); pl = u[2]; q = np.array([pl(k, 0)[:2] for k in np.arange(-10, 420, 2.)]); X, Y = np.meshgrid(np.arange(-20, 430, .8), np.arange(q[:, 1].min() - 70, q[:, 1].max() + 70, .8), indexing="ij"); d = cKDTree(q).query(np.stack([X.ravel(), Y.ravel()], 1))[0]; fs = quads(*X.shape); fs = fs[d[fs].max(1) < 60]; us = np.unique(fs); rm = np.zeros(X.size, np.int64); rm[us] = np.arange(len(us)); x, y = X.ravel()[us], Y.ravel()[us]; Z, L, S_, E_ = u[-1](x, y); mesh("onder", np.stack([x, y, Z - np.interp(np.abs(d[us] - 17.2), [1.3, 2.2], [.02, .16])], 1), rm[fs], bpy.data.objects["naast"].data.materials[0], l=L, s=S_, e=E_); return u
AVOND = (150, 8.5, "#FF9A5C", 3.4, .20); NA = (118, 19, "#FFD49A", 3.7, .105)      # 16:31: het dal in de schaduw, de toppen gloeien; 16:00: laag warm licht
def mengl(a, b, k): h = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float); c = h(a[2]) * (1 - k) + h(b[2]) * k; licht_(mix(a[0], b[0], k), mix(a[1], b[1], k), "#%02X%02X%02X" % tuple(int(q) for q in c), mix(a[3], b[3], k), mix(a[4], b[4], k))
# ---------------------------------------------------------------- het dalstation met klok, slagboom en draaiende stoelen
def station(pl, zz, hd):
    for o in list(bpy.data.objects):                        # het decor van de andere films weg: tweede lift en wegwijzer
        if o.name.split(".")[0] in ("lift", "stoel", "stoelen", "zitters", "wijzer", "rand", "bord", "tekst", "palen3"): bpy.data.objects.remove(o)
    c0 = pl(SS, 0); a = pl(SS + 170, 0); hl = math.atan2(a[1] - c0[1], a[0] - c0[0]); b0 = max(zz(c0[0] + q * cos(hl), c0[1] + q * sin(hl)) for q in (-6, -3, 0, 4)); M0 = T_(c0[0], c0[1], b0) @ Rz(hl); xy = lambda x, y: (lambda v: (v.x, v.y))(M0 @ V((x, y, 0))); gr = lambda x, y: zz(*xy(x, y)) - b0      # gr: sneeuwhoogte in het stelsel van het station
    fl = lambda n, c, ro=.55, me=0.: flat(n, c, ro, 0., HAZE, me); ant, wit, staal, zwart, rood_, hout, blauw = fl("st-ant", "#2B3440", .4), fl("st-wit", "#EEF1F5"), fl("st-staal", "#8A939D", .4, .4), fl("st-zwart", "#101215"), fl("st-rood", "#D8362B"), fl("st-hout", "#7A4E2C", .8), fl("st-blauw", "#1257B8"); sn = flat("st-sneeuw", "#F1F5FB", .8)
    put = lambda nm, vf, m, M=None, sm_=False: (lambda o: (setattr(o, "matrix_world", M0 @ M if M else M0), o)[1])(mesh(nm, *vf, m, smooth=sm_)); ro_ = lambda w, h, r=.55, k=7: [(sy * (w - r) + r * cos(a_), sz * (h - r) + r * sin(a_)) for sy, sz, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for a_ in np.linspace(a0, a0 + pi / 2, k)]
    pmesh("huis", *extrude(ro_(3.75, 1.05), 11.), ant, M0 @ T_(1.6, 0, 5.75)); pmesh("huis2", *extrude(ro_(3.80, .16, .10), 11.1), wit, M0 @ T_(1.6, 0, 5.15)); pmesh("dak", *extrude(ro_(3.35, .20, .19), 10.6), sn, M0 @ T_(1.6, 0, 6.93))
    put("zuilen", merge([box(1.1, 1.0, 5.4, (0, 0, 2.1)), box(1.1, 1.0, 5.4, (5.6, 0, 2.1))]), fl("beton", "#9AA0A6", .85)); put("wiel", lathe([(.2, 4.42), (RW, 4.42), (RW + .08, 4.5), (RW, 4.6), (.2, 4.6)], 48), staal, None, True)
    lampen = []
    for i in range(6): lampen.append(put("lampje", box(.12, .62, .16, (-3.95, 2.9 - 1.16 * i, 4.86)), flat("lamp%d" % i, "#FFC56B", .5, 0., None, 0., "lamp%d" % i)))
    # hokje met raam
    g = gr(-1.2, -7.4); put("hok", box(2.7, 2.7, 2.6, (-1.2, -7.4, g + 1.2)), hout); put("hokdak", box(3.4, 3.4, .16, (-1.2, -7.4, g + 2.6)), zwart); put("hoksneeuw", box(3.3, 3.3, .24, (-1.2, -7.4, g + 2.8)), sn); put("raam", box(.05, 1.5, .95, (-2.57, -7.2, g + 1.55)), flat("raamm", "#FFB65A", .4, 0., None, 0., "raam")); put("kozijn", merge([box(.07, 1.66, .08, (-2.58, -7.2, g + 1.55 + q)) for q in (-.5, .5)] + [box(.07, .08, 1.0, (-2.58, -7.2 + q, g + 1.55)) for q in (-.79, 0, .79)]), wit)
    # klok op een paal, met daaronder de tijd in cijfers en de laatste lift
    kx, ky = -5.0, 4.9; g = gr(kx, ky); K = M0 @ T_(kx, ky, g) @ Rz(math.atan2(ky - .25, kx + 11.5)); mesh("klokpaal", *tube(np.array([[.12, 0, -.5], [.12, 0, 3.9]]), .06, 14, (1, 0, 0)), staal).matrix_world = K; kz = 3.05
    skf = lambda r, x: schijf(r, 72, x); mesh("klokrand", *lathe([(.001, -.10), (.86, -.10), (.88, 0.), (.86, .06), (.80, .06), (.80, .02), (.001, .02)], 72), zwart).matrix_world = K @ T_(0, 0, kz) @ Ry(-pi / 2); mesh("klokwit", *skf(.80, -.035), flat("klokwitm", "#FBFBF8", .5, .32), smooth=False).matrix_world = K @ T_(0, 0, kz)
    st = [Rx(tau * i / 60) @ T_(-.045, 0, .70 if i % 5 else .65) for i in range(60)]; tk = [box(.01, .085 if i % 5 == 0 else .025, .24 if i % 5 == 0 else .09) for i in range(60)]; mesh("streep", *merge([(np.c_[v, np.ones(len(v))] @ np.array(m).T[:, :3], f) for (v, f), m in zip(tk, st)]), zwart, smooth=False).matrix_world = K @ T_(0, 0, kz)
    uur, mnt = mesh("wijzeru", *box(.012, .10, .56, (-.060, 0, .20)), zwart, smooth=False), mesh("wijzerm", *box(.012, .066, .82, (-.075, 0, .31)), zwart, smooth=False); mesh("naaf", *lathe([(.001, .03), (.06, .03), (.06, 0)], 24), rood_).matrix_world = K @ T_(-.06, 0, kz) @ Ry(-pi / 2)
    B = K @ T_(-.02, 0, 1.78); mesh("cijferbord", *box(.10, 1.50, .52), zwart, smooth=False).matrix_world = B; am = flat("cijfer", "#FF9A1E", .5, 2.4); cij = text("16:31", .50, am, B @ T_(-.058, 0, 0)); B2 = K @ T_(-.02, 0, 1.28); mesh("lastbord", *box(.06, 1.50, .36), blauw, smooth=False).matrix_world = B2; text("LAST LIFT  16:30", .185, wit, B2 @ T_(-.035, 0, 0))
    def klok(m):                                            # m = minuten na 16:00
        uur.matrix_world = K @ T_(0, 0, kz) @ Rx(tau * (4 + m / 60) / 12); mnt.matrix_world = K @ T_(0, 0, kz) @ Rx(tau * m / 60); s = "16:%02d" % int(m + 1e-3)
        if cij.data.body != s: cij.data.body = s
    # slagboom
    bx, by = -4.6, -5.2; g = gr(bx, by); put("boompaal", box(.22, .22, 1.25, (bx, by, g + .4)), zwart); bm = [mesh("boom", *merge([box(.05, .60, .11, (0, .4 + .6 * i, 0)) for i in range(r, 7, 2)]), m, smooth=False) for r, m in ((0, rood_), (1, wit))]
    boom_ = lambda k: [setattr(o, "matrix_world", M0 @ T_(bx, by, g + 1.0) @ Rx(mix(1.35, 0, k))) for o in bm]
    # kabel en masten
    mx = np.array([24., 64., 106., 148., 190., 232.]); mh = np.array([gr(x, 0) + h for x, h in zip(mx, (9.2, 11.5, 11.5, 11.5, 11.5, 11.5))]); X_, H_ = np.r_[-10, 8., mx, 300.], np.r_[4.5, 4.5, mh, mh[-1] + 22]
    def hc(x): x = np.asarray(x, float); i = np.clip(np.searchsorted(X_, x) - 1, 0, len(X_) - 2); L_ = X_[i + 1] - X_[i]; u = np.clip((x - X_[i]) / L_, 0, 1); k = u * u * (3 - 2 * u) * .35 + u * .65; return H_[i] * (1 - k) + H_[i + 1] * k - 4 * u * (1 - u) * L_ * .012
    q = np.linspace(-1.5, 252, 500); put("kabel", merge([tube(np.stack([q, 0 * q + y, hc(q)], 1), .024, 6) for y in (RW, -RW)]), zwart, None, True); dl = []
    for x, h in zip(mx, mh): dl += [tube(np.array([[x, 0, gr(x, 0) - 1.5], [x, 0, h + .3]]), .33, 16, (1, 0, 0)), tube(np.array([[x, -RW - .4, h + .12], [x, RW + .4, h + .12]]), .15, 10)] + [box(1.9, .10, .28, (x, y, h - .10)) for y in (RW, -RW)]
    put("mast", merge(dl[0::1][0:0] or [d for d in dl if d[1].shape[1] == 4]), staal, None, True)
    # stoel: hangt onder de klem; zitting 3,75 m lager
    zt_ = 3.75; buis = merge([tube(np.array([[0, 0, 0], [0, 0, -1.0], [-.42, 0, -1.55], [-.46, 0, -2.75]]), .040, 8), tube(np.array([[-.44, -1.12, -2.72], [-.44, 1.12, -2.72]]), .034, 8)] + [tube(np.array([[-.44, y, -2.72], [-.36, y, -3.4], [-.26, y, -zt_], [.24, y, -zt_ + .02]]), .024, 6) for y in (-1.1, 1.1)]); zit_ = merge([box(.50, .50, .09, (.02, y, -zt_)) for y in (-.81, -.27, .27, .81)] + [box(.08, .50, .56, (-.29, y, -zt_ + .36)) for y in (-.81, -.27, .27, .81)])
    bgl = merge([tube(np.array([[-.40, y, -zt_ + .62], [.05, y, -zt_ + 1.18], [.42, y, -zt_ + 1.42]]), .022, 6) for y in (-1.05, 1.05)] + [tube(np.array([[.42, -1.05, -zt_ + 1.42], [.42, 1.05, -zt_ + 1.42]]), .022, 6)]); ms, mz = fl("stoelbuis", "#9BA4AE", .35, .5), fl("stoelzit", "#23282F", .75); d1 = mesh("zetel", *merge([buis, bgl]), ms).data; d3 = mesh("zetel", *buis, ms).data; d2 = mesh("zetel", *zit_, mz, smooth=False).data
    PT = 2 * LL + pi * RW; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("zetel")]; nst = int(PT // STAP); SP = PT / nst; st_ = [(obj("zetel", d1), obj("zetel", d2)) for _ in range(nst)]
    def pad(p):                                             # omlaag langs de linkerkant, om het keerwiel, omhoog langs de rechterkant
        p = p % PT
        if p < LL: x, y, h = LL - p, RW, pi
        elif p < LL + pi * RW: a_ = (p - LL) / RW; x, y, h = -RW * sin(a_), RW * cos(a_), pi + a_
        else: x, y, h = p - LL - pi * RW, -RW, 0.
        return x, y, float(hc(x)), h
    def lift(tau_, zw=lambda i: 0.):                        # tau_ = afgelegde weg van de kabel; zw(i) = schommelen
        for i, (a_, b_) in enumerate(st_): x, y, z, h = pad(i * SP + tau_); a_.matrix_world = b_.matrix_world = M0 @ T_(x, y, z) @ Rz(h) @ Ry(zw(i))
    po = bpy.data.lights.new("gloed", "POINT"); po.color = lin("#FFB65A")[:3]; po.shadow_soft_size = .5; g2 = obj("gloed", po); g2.matrix_world = M0 @ T_(-4.6, -5.6, 2.6)
    def lamp(ks, r): [setv("lamp%d" % i, 9. * k) for i, k in enumerate(ks)]; setv("raam", 2.6 * r); po.energy = 260 * r + 60 * sum(ks)
    return dict(M0=M0, xy=xy, gr=gr, K=K, kz=kz, klok=klok, boom=boom_, lift=lift, lamp=lamp, SP=SP, hl=hl, b0=b0, pad=pad, zt=zt_, eigen=lambda: setattr(st_[0][0], "data", d3), p0=LL + pi * RW, nst=nst)
def bel(Z_naam="speld"):                                    # gouden lichtzuil met een belletje in de speld
    z = zuil("#FFB31A", True); vl = [o for o in bpy.data.objects if o.name.split(".")[0] == "speld"][-1]; mat = vl.data.materials[0]; pr = [(.10, .56)] + [(.34 * sin(q) if q < pi / 2 else .34 + .16 * ((q - pi / 2) / (pi / 2)) ** 2, .20 + .30 * cos(q) if q < pi / 2 else .20 - .52 * (q - pi / 2) / (pi / 2)) for q in np.linspace(.2, pi, 20)]
    L_ = pr + [(-y, z_) for y, z_ in pr[::-1]]; c = np.array([(-.04, 0, 0)] + [(-.04, y, z_) for y, z_ in L_]); f = np.array([(0, i + 1, i + 2) for i in range(len(L_) - 1)] + [(0, len(L_), 1)]); o = mesh("belvorm", c, f, mat, smooth=False); vl.data = o.data; bpy.data.objects.remove(o); return z, vl, mat
# ---------------------------------------------------------------- de rennende vriend: losse bovenbenen, onderbenen en armen; ski's op de schouder
def loper():
    P = lambda *a: [np.array(q, float) for q in a]; mt = lambda n, c, ro=.7: flat("lp" + n, c, ro, 0., None); st = .02; ab = lambda z0, z1: ((-.3, .4), (-.35, .35), (z0, z1)); kr = lambda G: .008 * np.sin(G[..., 2] * 42 + 5 * np.sin(G[..., 1] * 9)); jas, brk, zw = mt("jas", RD), mt("broek", "#20242B"), mt("zwart", "#15171B")
    romp = [mesh("lp", *sdf_mesh([(P((0, .05 * q, -.06), (.02, .05 * q, .22), (.05, .05 * q, .50)), (.150, .150, .145)) for q in (1, -1)] + [(P((.05, .16, .52), (.05, -.16, .52)), (.088, .088)), (P((.06, 0, .54), (.08, 0, .66)), (.105, .088))], ab(-.3, .9), st, .03, kr), jas), mesh("lp", *sdf_mesh([(P((.09, 0, .80), (.11, 0, .84)), (.130, .126))], ab(.5, 1.1), st, .03), mt("helm", "#F2F4F6"))]
    v, f = lathe([(.001, -.02), (.098, -.02), (.10, .02), (.001, .02)], 24); romp.append(mesh("lp", v @ np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]) * np.array([1.3, 1., .62]) + np.array([.215, 0, .82]), f, mt("bril", "#2B1B10", .12)))
    v, f = merge([box(1.75, .085, .022, (.15, 0, .02 * i)) for i in (0, 1.6)]); romp.append(mesh("lp", v @ np.array((Rz(.12) @ Ry(-.30)).to_3x3()).T + np.array([.02, -.24, .70]), f, mt("ski", "#C23A2A", .4)))
    dij = [mesh("lp", *sdf_mesh([(P((0, 0, 0), (0, 0, -.42)), (.125, .098))], ab(-.7, .25), st, .03, kr), brk) for _ in "ab"]; been = [[mesh("lp", *sdf_mesh([(P((0, 0, 0), (0, 0, -.30)), (.098, .080))], ab(-.6, .2), st, .03, kr), brk), mesh("lp", *sdf_mesh([(P((-.02, 0, -.38), (0, 0, -.26)), (.066, .070)), (P((-.03, 0, -.42), (.15, 0, -.42)), (.060, .055))], ab(-.6, .1), st, .03), zw)] for _ in "ab"]
    arm = [[mesh("lp", *sdf_mesh([(P((0, 0, 0), (-.02, .05 * q, -.27), (.20, .02 * q, -.40)), (.082, .067, .052))], ab(-.6, .2), st, .03, kr), jas), mesh("lp", *sdf_mesh([(P((.22, .02 * q, -.41), (.28, .02 * q, -.43)), (.054, .050))], ab(-.6, .2), st, .03), zw)] for q in (1, -1)]; vast = Rx(0) @ Ry(-1.05)
    def zetl(x, y, z, h, f, k=1., val=0.):                  # f = fase van de pas; val = 0..1 voorover in de sneeuw
        M = T_(x, y, z + mix(.90 + .05 * abs(sin(f)) * k, .20, val)) @ Rz(h) @ Ry(mix(.24, 1.50, val)) @ Rz(.10 * sin(f) * k)
        for o in romp: o.matrix_world = M
        for i in range(2):
            q = 1 - 2 * i; a = f + pi * i; th = -(.25 + .75 * sin(a)) * k * (1 - val) + .1 * val; kn = (.35 + .95 * max(0, cos(a))) * k * (1 - val) + .35 * val * (1 + .6 * sin(a * .7)); D_ = M @ T_(0, .10 * q, -.02) @ Ry(th - .15 * (1 - val)); dij[i].matrix_world = D_
            for o in been[i]: o.matrix_world = D_ @ T_(0, 0, -.42) @ Ry(kn)
            A = M @ T_(.05, .20 * q, .50) @ ((Rx(q * .10) @ Ry(mix(.9 * sin(a), -2.5, val))) if q > 0 else (vast if val < .5 else Ry(-2.7)))
            for o in arm[i]: o.matrix_world = A
    weg = lambda: [setattr(o, "matrix_world", T_(0, 0, -900)) for o in romp + dij + been[0] + been[1] + arm[0] + arm[1]]
    return zetl, weg
# ---------------------------------------------------------------- deel 1: net te laat
STOPT = 3.9                                                 # de lift valt stil
def kabel(t): return 3.6 * min(t, STOPT) + 3.6 * .30 * (1 - math.exp(-max(0, t - STOPT) / .12)) * .4
zwaai = lambda t: (lambda i: .20 * math.exp(-max(0, t - STOPT) * .55) * sin((t - STOPT) * 3.0 + .25 * i) * (t > STOPT) + .02 * sin(t * 1.3 + i))
def o1():
    dal(); zon(*AVOND[:2]); lw = lambda s: .9 * sin((s - 58) / 9.) * (1 - zs(seg(s, 68, 101))); ik, P3, pl, zz, at, hd, ht, _, S1, _ = basis([0, 1.8, 2.6, 3.95, 4.1], [11.4, 11.4, 10., 0., 0], 66.6, lw, lambda t: 18. + 8. * sm(seg(t, 2.6, 3.8)) + 72 * sm(seg(t, 4.75, 5.05)) * (1 - sm(seg(t, 5.75, 6.05))) + 12 * sm(seg(t, 5.8, 6.2)))
    A = station(pl, zz, hd); licht_(*AVOND); print("stop", S1, flush=True); rood = mens(RD, "#20242B", "#F2F4F6", los=(-1,)); sta = mens(RD, "#20242B", "#F2F4F6", True, (1, -1), "wa"); R0 = A["xy"](-6.3, -1.15); TR = 3.55; rn = lambda t: 73.2 + 11.6 * t - max(0, t - 2.35) ** 2 * 4.83; r_e = rn(TR)
    def pr(t): s = rn(min(t, TR)); k = zs(seg(s, r_e - 36, r_e)); a = pl(s, .55 * sin(s / 7.5) - .25); e = (R0[0] + cos(A["hl"]) * (s - r_e), R0[1] + sin(A["hl"]) * (s - r_e)); x, y = mix(a[0], e[0], k), mix(a[1], e[1], k); return x, y, zz(x, y)
    KP = A["K"] @ V((0, 0, A["kz"] - .62)); MID = A["M0"] @ V((0, .9, 3.4)); donker(); DP = T_(R0[0], R0[1], zz(*R0) - 3.)
    def blik(t, eye, h):
        r = pr(t); yw = mix(h, naar(eye, r), .6 * (1 - seg(t, 2.6, 3.3))); yw = mix(yw, naar(eye, MID), seg(t, 2.6, 3.4) * (1 - seg(t, 4.75, 5.))); hk = lambda p: -math.atan2(p.z - eye.z, math.hypot(p.x - eye.x, p.y - eye.y)); kk = sm(seg(t, 4.75, 5.05)) * (1 - sm(seg(t, 5.75, 6.1))); ff = sm(seg(t, 5.75, 6.1)); fp = V((R0[0], R0[1], zz(*R0) + 1.75)); yw = mix(yw, naar(eye, KP) + .03, kk); yw = mix(yw, naar(eye, fp) + .10, ff); neer = mix(.13, -.02, seg(t, 2.6, 3.6)); neer = mix(mix(neer, hk(KP) - .045, kk), hk(fp) - .05, ff); return yw, neer + .03 * bol(t, 4.0, .12), 0.
    def go(t):
        ik(t, blik); A["lift"](kabel(t), zwaai(t)); A["klok"](31.); A["boom"](eo((t - 3.95) / .55) + .05 * bol(t, 4.6, .08)); A["lamp"]([(1. if t < 4.12 + .13 * i else 0.) * (1 - .5 * bol(t, 4.0, .06)) for i in range(6)], 1. if t < 5.0 else 0.)
        arm_ = lambda q: Ry(mix(1.75, -.05 + .22 * sin(t * 11), 1 - seg(t, 2.2, 2.7))) @ Rx(-.12)
        if t < TR - .1: rijd(rood, pr, t, arm_); zet(sta, DP)
        elif t < 4.93: x, y, z = pr(t); zet(rood, T_(x, y, z) @ Rz(A["hl"]), arm_); zet(sta, DP)      # hij wisselt van houding terwijl de camera naar de klok zwaait
        else:
            zet(rood, DP); k = sm(seg(t, 5.35, 5.85)); a = A["hl"] + (pi - .22) * k; sh = sm(seg(t, 6.12, 6.32)); br = .06 * sin(max(0, t - 6.3) * 7) * (1 - seg(t, 6.3, 7.1)); zet(sta, T_(R0[0], R0[1], zz(*R0) + .10 * sin(pi * seg(t, 5.35, 5.85)) + .035 * sh) @ Rz(a) @ Rx(.07 * sh * sin(t * 2.2)), lambda q: Rx(-q * mix(2.86, 2.02 + br, sh)) @ Rz(0))
    return go
# ---------------------------------------------------------------- de klok draait terug, en de zon mee
def ok():
    dal(); zon(*AVOND[:2]); ik, P3, pl, zz, at, hd, ht, _, S1, _ = basis([0, 1.8, 2.6, 3.95, 4.1], [11.4, 11.4, 10., 0., 0], 66.6, lambda s: .9 * sin((s - 58) / 9.) * (1 - zs(seg(s, 68, 101))), lambda t: 98.); A = station(pl, zz, hd); donker(); KP = A["K"] @ V((0, 0, A["kz"] - .62))
    def go(t):
        ik(9., lambda q, eye, h: (naar(eye, KP) + .03, -math.atan2(KP.z - eye.z, math.hypot(KP.x - eye.x, KP.y - eye.y)) - .045, .02 * sin(t * 9)), None); k = sm(seg(t, .12, 1.22)); mengl(AVOND, NA, k); A["klok"](31. - 31. * k); A["lift"](kabel(9.) - 26 * k * k, lambda i: .10 * sin(t * 6 + i) * sin(pi * k)); A["boom"](1 - sm(seg(t, .3, .7))); A["lamp"]([1. if t > .3 + .1 * i else 0. for i in range(6)], 1. if t > .4 else 0.)
    return go
# ---------------------------------------------------------------- deel 2: op tijd naar de lift
def o2():
    dal(); zon(*NA[:2]); s0 = 56.; lw = lambda s: 1.6 * sin((s - s0) / 8.4 + .5) * (1 - zs(seg(s, 70, 104))) - 1.6 * zs(seg(s, 80, 112)); ik, P3, pl, zz, at, hd, ht, _, S1, field = basis([0, .8, 3.0, 4.0, 4.8], [9.5, 11.8, 11.6, 7.4, 5.2], s0, lw, lambda t: 18. + 3 * sm(seg(t, 2.6, 4.)))
    A = station(pl, zz, hd); licht_(*NA); Z, g_, mw = bel(); kl_ = mesh("belletje", *schijf(.13, 24, -.04, (0, -.46)), mw, smooth=False); kl_.visible_diffuse = kl_.visible_shadow = False; vt_ = A["M0"] @ V((-2., 0, 6.9)); SM = [o for o in bpy.data.objects if o.name.split(".")[0] == "speld"][0]
    e_s = 109.; sl_ = np.arange(s0 - 4, e_s, .25); C = np.array([pl(k, lw(k)) for k in sl_]); hx = np.array([ht(k) for k in sl_]); rows = []
    for k in np.linspace(-.10, .10, 7): X, Y = C[:, 0] - np.sin(hx) * k, C[:, 1] + np.cos(hx) * k; rows.append(np.stack([X, Y, field(X, Y)[0] + .035], 1))
    n = NT("route"); u, v_ = n.at("u"), n.at("v"); g = n.n("Value"); g.name = "groei"; g2 = n.n("Value"); g2.name = "skier"; al = n.ma("MULTIPLY", n.n("MapRange", {0: n.ma("ABSOLUTE", v_), 1: .30, 2: 1., 3: .92, 4: 0.}).outputs[0], n.n("MapRange", {0: n.ma("SUBTRACT", g.outputs[0], u), 1: 0., 2: 5.}).outputs[0]); al = n.ma("MULTIPLY", al, n.n("MapRange", {0: n.ma("SUBTRACT", u, g2.outputs[0]), 1: 1.9, 2: 5., 3: 0., 4: .93}).outputs[0])
    n.done(n.n("MixShader", {0: al, 1: n.n("BsdfTransparent").outputs[0], 2: n.n("Emission", {0: lin("#FF8E08"), 1: 1.12}).outputs[0]}).outputs[0]); mesh("route", np.stack(rows, 1).reshape(-1, 3), quads(len(sl_), 7), n.m, u=np.repeat(sl_, 7), v=np.tile(np.linspace(-1, 1, 7), len(sl_))); donker(); nd = n.m.name; MID = A["M0"] @ V((-1., -2., 2.4))
    def blik(t, eye, h): return mix(mix(h, naar(eye, MID), .55), naar(eye, MID), seg(t, 3., 4.)), mix(.13, .02, seg(t, 2.6, 4.)), 0.
    def go(t):
        s, v, eye, _ = ik(t, blik); A["lift"](3.6 * t + 2., lambda i: .02 * sin(t * 2 + i)); A["klok"](0. if t < 1.6 else 24.); A["boom"](0.); A["lamp"]([1.] * 6, 1.)
        uit = 1 - seg(t, 2.7, 3.3); Z(vt_, eye, .27, 1.12 * eo((t - .30) / .42) * uit if t > .30 and uit > 0 else 0, 1.5, .020); r = .16 * sin(t * 26) * math.exp(-((t - .30) % .9) * 3.2) * (t > .30); g_.matrix_world = SM.matrix_world @ Rx(r); kl_.matrix_world = SM.matrix_world @ Rx(-r * .6)
        nn = bpy.data.materials[nd].node_tree.nodes; nn["skier"].outputs[0].default_value = s; nn["groei"].outputs[0].default_value = mix(s0 - 4, e_s + 6, seg(t, .75, 1.7))
    return go
# ---------------------------------------------------------------- deel 3: in de stoeltjeslift, met de rode die erachteraan rent
def o3():
    dal(); zon(*NA[:2]); ik, P3, pl, zz, at, hd, ht, _, S1, _ = basis([0, 1], [0, 0], 60., lambda s: 0.); A = station(pl, zz, hd); licht_(104, 13, "#FFC27E", 3.8, .115); ski = [o for o in bpy.data.objects if o.name.split(".")[0] == "ski"]; hands, arms, cufs, pol = ([o for o in bpy.data.objects if o.name.split(".")[0] == k] for k in ("hand", "arm", "cuff", "stok")); M0 = A["M0"]
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("spat", "klokrand"): o.hide_render = o.name.startswith("spat")
    P = lambda *a: [np.array(q, float) for q in a]; kr = lambda G: .003 * np.sin(G[..., 0] * 46 + 5 * np.sin(G[..., 1] * 9)); pm = fabric("pijp", "#1E2A3A", 200., .7, .25, .3, .2); sm2 = flat("schoen", "#17191D", .45); been = []
    for q in (1, -1): been += [mesh("mijn", *sdf_mesh([(P((-.10, .13 * q, .10), (.44, .16 * q, .12), (.54, .17 * q, -.22)), (.115, .098, .080))], ((-.3, .8), (-.4, .4), (-.6, .4)), .012, .03, kr), pm), mesh("mijn", *sdf_mesh([(P((.54, .17 * q, -.22), (.55, .17 * q, -.40)), (.076, .076)), (P((.50, .17 * q, -.46), (.70, .17 * q, -.46)), (.062, .055))], ((-.3, .9), (-.4, .4), (-.7, 0)), .012, .03), sm2)]
    zit_i = 0; A["eigen"](); T00 = A["p0"] + 1.6 - zit_i * A["SP"]; tt = np.linspace(-.1, 7.2, 900); vv = np.interp(tt, [0, .6, 7], [3.6, 4.7, 5.3]); uu = np.r_[0, np.cumsum(vv[:-1] * np.diff(tt))]; weg_ = lambda t: float(np.interp(t, tt, uu)); zl, weg = loper(); TV = 3.35; donker()
    bg = [mesh("beugel", *merge([tube(np.array([[-.30, y, .60], [.12, y, .52], [.40, y, .40]]), .022, 8) for y in (-1.05, 1.05)] + [tube(np.array([[.40, -1.05, .40], [.40, 1.05, .40]]), .026, 10)] + [tube(np.array([[.40, .0, .40], [.52, .0, -.30], [.55, .0, -.50]]), .018, 8), tube(np.array([[.58, -.34, -.52], [.58, .34, -.52]]), .018, 8)]), flat("beugelm", "#A7AFB8", .35, 0., None, .5))]
    lx = lambda t: 1.6 + weg_(t); tl = np.linspace(0, 8, 500); vr = np.interp(tl, [0, .5, 2.4, 3.35, 3.8], [4.2, 5.1, 5.0, 4.0, 0.]); ur = 9.6 + np.r_[0, np.cumsum(vr[:-1] * np.diff(tl))]; rx = lambda t: float(np.interp(t, tl, ur)); RY = -7.4; r = np.random.default_rng(12); rn_, sp = spatten(1100, 21, .010, .055)
    def go(t):
        A["lift"](T00 + weg_(t), lambda i: .035 * sin(t * 2.1 + i) * (1 + 1.5 * math.exp(-t))); A["klok"](24.); A["boom"](0.); A["lamp"]([1.] * 6, 1.)
        x, y, z, h = A["pad"](T00 + weg_(t)); sw = .035 * sin(t * 2.1) * (1 + 1.5 * math.exp(-t)); Z0 = M0 @ T_(x, y, z) @ Ry(sw) @ T_(0, .27, -A["zt"] + .05)      # zitplaats: iets links van het midden
        for o in been: o.matrix_world = Z0
        for i, o in enumerate(ski): q = 1 - 2 * i; o.matrix_world = Z0 @ T_(.60, .17 * q, -.55) @ Rz(-.05 * q + .04 * sin(t * 1.9 + i)) @ Ry(mix(-.14, .10, sm(seg(t, .5, 1.6))) + .05 * sin(t * 2.3 + i * 1.4) * seg(t, .4, 1.2)) @ Rx(.05 * q)
        for o in bg: o.matrix_world = M0 @ T_(x, y, z) @ Ry(sw) @ T_(0, 0, -A["zt"] + .05) @ T_(-.3, 0, .6) @ Ry(-1.25 * (1 - sm(seg(t, .15, .75)))) @ T_(.3, 0, -.6)
        BK = Z0 @ T_(-.06, 0, -.55)
        for i in range(2): q = 1 - 2 * i; k = sm(seg(t, .15, .75)); hold(i, Z0 @ T_(.40 - .06 * (1 - k), q * .27, .44 + .10 * (1 - k)) @ Ry(.3), BK, q, .0, hands, arms, cufs, pol)
        xr, yr = A["xy"](rx(t), RY); val = sm(seg(t, TV, TV + .38)); zl(xr, yr, zz(xr, yr), A["hl"], 2.4 * pi * t * 1.25, 1 - .4 * val, val); xr2, yr2 = A["xy"](rx(min(t, TV + .3)) + .9, RY); zr = zz(xr2, yr2)
        tb = t - TV - .30; a_ = rn_[:, 0] * tau; vh = .3 + 2.2 * rn_[:, 1]; L = np.stack([xr2 + (.4 * rn_[:, 2] + vh * tb) * np.cos(a_) + 1.6 * tb * cos(A["hl"]), yr2 + (.4 * rn_[:, 2] + vh * tb) * np.sin(a_), zr + .05 + (.8 + 2.8 * rn_[:, 3]) * tb - 4.9 * tb * tb], 1); L[(L[:, 2] < zr - .3) | (tb < 0)] = (0, 0, -900); sp(L)
        eye = (Z0 @ T_(.02, 0, .86)).translation; kf = sm(seg(t, .55, 1.05)) * (1 - sm(seg(t, 3.75, 4.6))); fp = V((xr, yr, zz(xr, yr) + mix(1.1, .3, val))); vd = M0 @ V((x + 60, 0, 0)); yv = naar(eye, vd); yv -= .40 * sm(seg(t, 3.9, 5.4)); nv = mix(.20, -.02, sm(seg(t, 3.9, 5.2))); hk = -math.atan2(fp.z - eye.z, math.hypot(fp.x - eye.x, fp.y - eye.y))
        camset(Matrix.Translation(eye) @ Rz(mix(yv, naar(eye, fp) + .06, .92 * kf) + .012 * sin(t * .9)) @ Ry(mix(nv, hk - .03, .88 * kf) + sw * .5) @ Rx(.02 * sin(t * 1.7)), 18. + 15 * kf)
    return go
N.SHOTS = dict(o1=7.2, ok=1.4, o2=4.6, o3=6.8); N.FN = dict(o1=o1, ok=ok, o2=o2, o3=o3); N.MOVE = N.MOVE + ("zetel", "boom", "wijzeru", "wijzerm", "belletje", "lp", "mijn", "beugel")
if __name__ == "__main__": N.main()
