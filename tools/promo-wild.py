#!/usr/bin/env python3
"""Sketch "The lost skier": een nep-natuurdocumentaire over de verdwaalde rode vriend en een marmot die het beter weet. Bouwt op promo-lunch.py. Blender (Cycles), alleen code.
  ~/bl/v/bin/python tools/promo-wild.py <map> stills wa:1.0 wc:2.5
  wa = achter de takken, wb = het rondje om de boom, wc = de kaart, wd = het bord, we = roepen, wf = de kudde eet, wg = de telefoon, wh = skiën, wi = slot aan tafel
Stemmen en mondstanden komen uit promo_brabbel.py; tekst, geluid en montage: promo-wild.html, promo-wild-music.py en promo-night-mix.py (FILM=wild).
"""
import importlib.util, os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_s = importlib.util.spec_from_file_location("lunch", os.path.join(_d, "promo-lunch.py")); Lu = importlib.util.module_from_spec(_s); _s.loader.exec_module(Lu)
globals().update({k: v for k, v in vars(Lu).items() if not k.startswith("__")})
kl = lambda a, b, t: tuple(mix(p, q, t) for p, q in zip(a, b))
# ---------------------------------------------------------------- materialen
def stof(nm, c, ro=.75, sheen=.25, sc=260.): return fabric(nm, c, sc, ro, .14, sheen)
def huid(nm, c): n = NT(nm); return n.done(n.n("BsdfPrincipled", {"Base Color": lin(c), "Roughness": .5, "Subsurface Weight": .25, "Subsurface Radius": (.02, .008, .004), "Subsurface Scale": .5}).outputs[0])
def glans(nm, c, ro=.08): n = NT(nm); return n.done(n.n("BsdfPrincipled", {"Base Color": lin(c), "Roughness": ro, "Coat Weight": .6, "Coat Roughness": .04}).outputs[0])
def vacht(nm, c1, c2):
    n = NT(nm); u, h = n.at("u"), n.at("v"); c = n.n("Mix", {0: n.ma("ADD", n.ma("MULTIPLY", u, .6), n.ma("MULTIPLY", h, .45)), 6: lin(c1), 7: lin(c2)}, data_type="RGBA").outputs[2]; return n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .85, "Sheen Weight": .3}).outputs[0])
def bolv(r=(1, 1, 1), c=(0, 0, 0), k=24): a = np.linspace(-pi / 2, pi / 2, k // 2 + 1); v, f = lathe([(max(1e-4, cos(q)), sin(q)) for q in a], k); return v * np.array(r, float) + np.array(c, float), f
def haren(vf, n, L, r, neer=.7, dik=.0021):                 # vacht: duizenden dunne sprietjes op het oppervlak
    v, f = vf; f = f[:, :3]; a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; N_ = np.cross(b - a, c - a); A = np.linalg.norm(N_, axis=1) + 1e-12; i = r.choice(len(f), n, p=A / A.sum()); u, w = r.random(n), r.random(n); k = u + w > 1; u[k], w[k] = 1 - u[k], 1 - w[k]; P = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * w[:, None]; no = N_[i] / A[i, None]
    d = no * .55 + r.normal(0, .22, (n, 3)) + np.array([0, 0, -neer]); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, no) + r.normal(0, .12, (n, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; l = L * r.uniform(.6, 1.25, n)[:, None]; P = P - no * .002; X = np.stack([P - s * dik, P + s * dik, P + d * l], 1).reshape(-1, 3); q = np.repeat(r.random(n), 3); h = np.tile([0., 0., 1.], n); return X, np.arange(3 * n).reshape(-1, 3), q, h
def naar_(a, b, rol=0.): d = V(b) - V(a); return Matrix.Translation(V(a)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Rz(rol)
def knik(a, c, l1, l2, pool):                               # elleboog of knie tussen twee punten
    a, c = V(a), V(c); d = c - a; L = min(d.length, (l1 + l2) * .999); u = d.normalized(); c = a + u * L; x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); p = V(pool) - u * V(pool).dot(u); p = p.normalized() if p.length > 1e-6 else V((0, 0, 1)); return a + u * x + p * h, c
# ---------------------------------------------------------------- de pop: een skiër met gewrichten en een gezicht. Kijkt langs +x
B3 = lambda a: ((-a, a),) * 3
class Pop:
    BA, OA, DB, SB = .27, .25, .37, .37
    def __init__(s, jas="#D3281E", broek="#262B34", helm="#F2F4F6", bril="#E8871E", huidk="#E2A07C", tas=False, ski=False, naam="pop"):
        s.o = {}; s.n = naam; J, H, Zw, W = stof(naam + "jas", jas), huid(naam + "huid", huidk), stof(naam + "zw", "#1B1D22", .6), fl(naam + "wit", "#FFFFFF", .25); Br = stof(naam + "broek", broek); He = glans(naam + "helm", helm, .22)
        def m(k, vf, mt, sm_=True, **a): s.o[k] = mesh(naam, *vf, mt, smooth=sm_, **a); return s.o[k]
        puf = lambda p, d: lambda G: .020 * np.abs(np.cos((G[..., 2] + p) * pi / d)) ** 7 + .007 * (vnoise(G[..., 0] * 16 + 3, G[..., 1] * 16 + G[..., 2] * 13, 5) - .5)
        m("romp", sdf_mesh([(P_((0, .05 * q, -.03), (0, .055 * q, .20), (.0, .05 * q, .40)), (.165, .185, .150)) for q in (1, -1)] + [(P_((0, .13, .41), (0, -.13, .41)), (.095, .095))], ((-.3, .3), (-.38, .38), (-.25, .58)), .014, .05, puf(.02, .115)), J)
        m("kraag", sdf_mesh([(P_((0, 0, .46), (.01, 0, .53)), (.105, .112))], ((-.2, .2), (-.2, .2), (.3, .7)), .012), J); m("rits", box(.05, .020, .52, (.185, 0, .19)), Zw)
        m("heup", sdf_mesh([(P_((0, .06, -.02), (0, -.06, -.02)), (.150, .150))], B3(.3), .014), Br)
        for q, k in ((1, "l"), (-1, "r")):
            m("ba" + k, sdf_mesh([(P_((0, 0, 0), (0, 0, s.BA)), (.090, .076))], ((-.15, .15), (-.15, .15), (-.13, .42)), .012, .01, puf(.03, .09)), J); m("oa" + k, sdf_mesh([(P_((0, 0, 0), (0, 0, s.OA - .03)), (.076, .060))], ((-.15, .15), (-.15, .15), (-.13, .36)), .012, .01, puf(.0, .09)), J)
            m("ha" + k, sdf_mesh([(P_((0, 0, -.01), (0, 0, .03)), (.044, .050)), (P_((-.018, 0, .06), (.018, 0, .06), (.0, 0, .10)), (.046, .046, .040)), (P_((.03, 0, .03), (.068, 0, .075)), (.022, .019))], ((-.1, .12), (-.1, .1), (-.09, .18)), .006, .012), Zw)
            m("db" + k, sdf_mesh([(P_((0, 0, 0), (0, 0, s.DB)), (.122, .090))], ((-.17, .17), (-.17, .17), (-.16, .5)), .013, .01, lambda G: .006 * np.sin(G[..., 2] * 48 + 5 * np.sin(G[..., 0] * 11))), Br); m("sb" + k, sdf_mesh([(P_((0, 0, 0), (0, 0, s.SB - .10)), (.092, .096))], ((-.17, .17), (-.17, .17), (-.14, .42)), .013, .01, lambda G: .006 * np.sin(G[..., 2] * 55 + 4 * np.sin(G[..., 1] * 13))), Br)
            m("vo" + k, sdf_mesh([(P_((0, 0, .16), (-.01, 0, .06)), (.074, .074)), (P_((-.05, 0, .055), (.15, 0, .050)), (.060, .052))], ((-.2, .3), (-.14, .14), (-.03, .30)), .010, .02), Zw)
            if ski: u = np.linspace(-.8, 1., 60); hw = .5 * np.interp(u, [-.8, -.7, 0, .72, .84, .93, 1.], [.09, .116, .08, .122, .118, .09, .012]); zc = .57 * np.maximum(0, u - .66) ** 1.7 + .002; vv = np.stack([np.stack([u, hw * a, zc + b], 1) for a, b in ((-1, 0), (-1, .016), (1, .016), (1, 0))], 1).reshape(-1, 3); i = np.arange(59)[:, None] * 4; j = np.arange(4)[None]; j2 = (j + 1) % 4; m("ski" + k, (vv, np.stack([i + j, i + 4 + j, i + 4 + j2, i + j2], -1).reshape(-1, 4)), glans(naam + "ski", "#F0A21E", .25), False)
        # hoofd: kop, helm met opgeschoven bril, ogen, wenkbrauwen, neus en mond
        m("kop", sdf_mesh([(P_((-.01, 0, .015), (.02, 0, -.045)), (.150, .138)), (P_((.05, .07, -.055), (.05, -.07, -.055)), (.095, .095)), (P_((.16, 0, -.022), (.195, 0, -.030)), (.026, .034))], B3(.30), .009, .02), H); s.wang = m("wang", bolv((.012, .034, .026), (0, 0, 0)), huid(naam + "wang", "#E0705A"))
        a = np.arange(48) * tau / 48; pr = [(math.radians(p), .186) for p in np.linspace(90, -22, 20)]; rows = []
        for p, R_ in pr: e = np.radians(p * 0) ; rows.append(np.stack([R_ * 1.04 * cos(p) * np.cos(a), R_ * cos(p) * np.sin(a), R_ * sin(p) + 0 * a], 1))
        rows.append(rows[-1] * (.90, .90, 1.)); hv = np.vstack(rows); i = np.arange(20)[:, None] * 48; j = np.arange(48)[None]; j2 = (j + 1) % 48; hv = hv @ np.array(Ry(-.78).to_3x3()).T + (-.018, 0, .035); m("helm", (hv, np.stack([i + j, i + 48 + j, i + 48 + j2, i + j2], -1).reshape(-1, 4)), He)
        gz = np.linspace(-1, 1, 25); gr = lambda R_, h, z0, w: (lambda A: (np.stack([np.stack([R_ * np.cos(A), R_ * .98 * np.sin(A), z0 + e_ * h * np.sqrt(np.maximum(0, 1 - (np.abs(gz) ** 5)))], 1) for e_ in np.linspace(-1, 1, 9)], 1).reshape(-1, 3), quads(25, 9)))(gz * w); L_ = Ry(-.80); tr = lambda vf: (vf[0] @ np.array(L_.to_3x3()).T + (-.012, 0, .040), vf[1]); m("brilr", tr(gr(.205, .058, .045, .92)), Zw); m("bril", tr(gr(.211, .046, .045, .84)), glans(naam + "bril", bril, .05))
        m("band", tr((np.vstack([np.stack([.196 * np.cos(a), .192 * np.sin(a), .045 + z + 0 * a], 1) for z in (-.02, .02)]), np.stack([np.arange(48), (np.arange(48) + 1) % 48, 48 + (np.arange(48) + 1) % 48, 48 + np.arange(48)], 1))), Zw)
        for q, k in ((1, "l"), (-1, "r")):
            m("oog" + k, bolv((.058,) * 3), W); m("pup" + k, bolv((.010, .025, .025), (.0525, 0, 0)), glans(naam + "pup", "#0E0F12")); m("glim" + k, bolv((.004, .0065, .0065), (.0605, .009, .010)), licht(naam + "glim", "#FFFFFF", 1.2))
            v, f = bolv((.0625,) * 3, k=32); fz = f[(v[f][:, :, 2].min(1) > -.004)]; m("lid" + k, (v, fz), H); m("brauw" + k, tube(np.array([[.012, -.036, -.006], [.018, -.01, .004], [.018, .012, .005], [.010, .038, -.004]]), [.007, .011, .011, .006], 10), fl(naam + "haar", "#4A2A18", .8))
        m("mond", bolv((.022, 1., 1.)), fl(naam + "mond", "#3A0D10", .5)); m("tong", bolv((.018, .62, .45), (.006, 0, -.52)), huid(naam + "tong", "#C8505A")); m("tand", box(.012, 1.05, .26, (.012, 0, .72)), W, False)
        if tas:
            m("tas", sdf_mesh([(P_((-.24, .05, .08), (-.24, .05, .36)), (.105, .095)), (P_((-.24, -.05, .08), (-.24, -.05, .36)), (.105, .095))], ((-.42, -.05), (-.25, .25), (-.1, .55)), .012, .03), stof(naam + "tas", "#1F5C8C"))
    def zet(s, x, y, z, yaw=0., hip=.80, buk=0., rol=0., draai=0., voet=((0, .11, 0), (0, -.11, 0)), teen=(0., 0.), vyaw=(.12, -.12), hand=((.06, .30, -.02), (.06, -.30, -.02)), hoofd=(0., 0., 0.), kijk=(0., 0.), mond=0., breed=1., lid=.18, brauw=(0., 0.), vlak=None, hrol=(0., 0.), knie=0., scheel=0., val=0., bneer=0.):
        R_ = T_(x, y, z) @ Rz(yaw) @ Ry(-val); P = R_ @ T_(0, 0, hip); B = P @ Rz(draai) @ Rx(rol) @ Ry(buk); s.B = B; o = s.o
        for k in ("romp", "kraag", "rits", "tas"):
            if k in o: o[k].matrix_world = B
        o["heup"].matrix_world = P @ Rz(draai * .5) @ Ry(buk * .5); s.H = []
        for i, (q, k) in enumerate(((1, "l"), (-1, "r"))):
            a = B @ V((0, .185 * q, .40)); c = B @ V(hand[i]); e, c = knik(a, c, s.BA, s.OA, B.to_3x3() @ V((-.6, .7 * q, -.6))); o["ba" + k].matrix_world = naar_(a, e); M = naar_(e, c, pi / 2 * q + hrol[i]); o["oa" + k].matrix_world = M; o["ha" + k].matrix_world = M @ T_(0, 0, s.OA - .01); s.H.append(M @ T_(0, 0, s.OA + .06))
            a = P @ V((0, .085 * q, -.03)); F = R_ @ T_(*voet[i]) @ Rz(vyaw[i]) @ Ry(teen[i]); c = F @ V((0, 0, .13)); e, c = knik(a, c, s.DB, s.SB - .02, R_.to_3x3() @ V((1, .25 * q + knie * q, 0))); o["db" + k].matrix_world = naar_(a, e); o["sb" + k].matrix_world = naar_(e, c); F = Matrix.Translation(c - F @ V((0, 0, .13))) @ F; o["vo" + k].matrix_world = F
            if "ski" + k in o: o["ski" + k].matrix_world = F @ T_(.05, 0, -.014)
        K = B @ T_(.015, 0, .665) @ Ry(-buk * .8) @ Rz(hoofd[0]) @ Ry(hoofd[1]) @ Rx(hoofd[2]); s.K = K
        for k in ("kop", "helm"): o[k].matrix_world = K
        for k in ("bril", "brilr", "band"): o[k].matrix_world = K @ T_(.012 * bneer, 0, -.012 * bneer) @ Ry(.74 * bneer)
        o["wang"].matrix_world = K @ T_(0, 0, -2) @ Matrix.Scale(.001, 4)
        for q, k in ((1, "l"), (-1, "r")):
            E_ = K @ T_(.118, .060 * q, .030); o["oog" + k].matrix_world = E_; G = E_ @ Rz(kijk[0] - scheel * q) @ Ry(kijk[1]); o["pup" + k].matrix_world = G; o["glim" + k].matrix_world = E_ @ Rz(kijk[0] * .6) @ Ry(kijk[1] * .6); o["lid" + k].matrix_world = E_ @ Ry(mix(-.75, 1.45, lid)); o["brauw" + k].matrix_world = K @ T_(.168, .062 * q, .098 + brauw[0]) @ Rx(-brauw[1] * q)
        w, h = .052 * breed, .005 + .052 * mond; Mm = K @ T_(.152, 0, -.098 - .030 * mond) @ Ry(.10); o["mond"].matrix_world = Mm @ Matrix.Diagonal((1, w, h, 1)); o["tong"].matrix_world = Mm @ Matrix.Diagonal((1, w, h, 1)) if mond > .25 else WEG; o["tand"].matrix_world = Mm @ Matrix.Diagonal((1, w, h, 1)) if mond > .3 else WEG
        return s
# ---------------------------------------------------------------- de marmot: 55 cm hoog, staat rechtop, onverstoorbaar
class Marmot:
    def __init__(s, r=None):
        r = r or np.random.default_rng(5); s.o = {}; V1, V2, V3 = vacht("mv1", "#6E4A2E", "#C4976A"), vacht("mv2", "#A87C50", "#E8CBA0"), vacht("mv3", "#D9BC90", "#F8EACB"); zw, wt = glans("mzw", "#0C0B0B"), fl("mtand", "#F6E9C8", .3)
        def dier(k, pr, bb, L, n, m, st=.007, neer=.7): v, f = sdf_mesh(pr, bb, st, .02); g = haren((v, f), n, L, r, neer); vs = np.vstack([v, g[0]]); fs = np.vstack([f, g[1] + len(v)]); s.o[k] = mesh("marmot", vs, fs, m, u=np.r_[.35 + 0 * v[:, 0], g[2]], v=np.r_[0 * v[:, 0], g[3]]); return s.o[k]
        dier("lijf", [(P_((0, 0, .09), (.005, 0, .22), (.0, 0, .36)), (.115, .118, .078)), (P_((.03, .07, .05), (.03, -.07, .05)), (.075, .075))], ((-.2, .22), (-.22, .22), (-.06, .5)), .040, 42000, V1)
        dier("buik", [(P_((.040, 0, .11), (.045, 0, .22), (.028, 0, .33)), (.088, .090, .062))], ((-.1, .2), (-.16, .16), (-.0, .45)), .032, 16000, V2)
        dier("kop", [(P_((-.02, 0, .0), (.035, 0, .0)), (.078, .066)), (P_((.03, .038, -.022), (.03, -.038, -.022)), (.044, .044))], ((-.14, .15), (-.13, .13), (-.12, .12)), .022, 20000, V1, .005, .35)
        dier("snuit", [(P_((.075, .018, -.022), (.092, .016, -.026)), (.031, .025)), (P_((.075, -.018, -.022), (.092, -.016, -.026)), (.031, .025))], ((0, .16), (-.08, .08), (-.09, .05)), .011, 7000, V3, .004, .1)
        for q, k in ((1, "l"), (-1, "r")):
            dier("oor" + k, [(P_((-.035, .056 * q, .052), (-.037, .064 * q, .066)), (.020, .016))], ((-.08, .02), (-.1, .1), (.01, .11)), .010, 1500, V1, .004, .0); dier("poot" + k, [(P_((0, 0, 0), (0, 0, .075), (.012, 0, .150)), (.030, .024, .020))], ((-.05, .06), (-.05, .05), (-.04, .19)), .013, 3500, V1, .005, -.4); s.o["hand" + k] = mesh("marmot", *merge([bolv((.017, .015, .020), (.012, 0, .165), 14)] + [tube(np.array([[.014, .009 * j, .175], [.022, .011 * j, .197], [.027, .011 * j, .205]]), [.0065, .005, .002], 7) for j in (-1, 0, 1)]), fl("mklauw", "#2B211C", .5)); s.o["voet" + k] = mesh("marmot", *bolv((.055, .026, .016), (.055, .062 * q, .012), 18), fl("mklauw", "#2B211C", .5))
            s.o["oog" + k] = mesh("marmot", *bolv((.0225,) * 3, k=24), zw); s.o["gl" + k] = mesh("marmot", *bolv((.003, .0062, .0062), (.0212, .005, .008), 12), licht("mglim", "#FFFFFF", 1.3)); v, f = bolv((.0250,) * 3, k=28); s.o["lid" + k] = mesh("marmot", v, f[v[f][:, :, 2].min(1) > -.002], fl("mlid", "#6B4A30", .8))
        s.o["neus"] = mesh("marmot", *bolv((.012, .017, .012), (.117, 0, -.008), 18), zw); s.o["tand"] = mesh("marmot", *merge([box(.006, .0115, .026, (.104, .0063 * q, -.062)) for q in (1, -1)]), wt, smooth=False); s.o["kaak"] = mesh("marmot", *bolv((.026, .020, .013), (.078, 0, 0), 18), V3 and fl("mkaak", "#C9A877", .9))
        s.o["snor"] = mesh("marmot", *merge([tube(np.array([[.095, .02 * q, -.022 + .006 * j], [.10, .055 * q, -.018 + .013 * j], [.085, .095 * q, -.022 + .022 * j]]), [.0009, .0007, .0003], 4) for q in (1, -1) for j in (-1, 0, 1)]), fl("msnor", "#2A221C")); dier("staart", [(P_((-.09, 0, .05), (-.17, 0, .035), (-.24, 0, .06)), (.034, .036, .022))], ((-.3, .0), (-.08, .08), (-.04, .13)), .032, 5000, V1, .008, .1)
        gz = np.linspace(-1, 1, 21); g_ = lambda R_, h, dx: (np.stack([np.stack([.01 + dx + R_ * np.cos(gz * 1.15), R_ * 1.03 * np.sin(gz * 1.15), .030 + e_ * h * np.sqrt(np.maximum(0, 1 - np.abs(gz) ** 5))], 1) for e_ in np.linspace(-1, 1, 7)], 1).reshape(-1, 3), quads(21, 7)); a = np.arange(40) * tau / 40; s.b = [mesh("marmot", *g_(.096, .034, 0), fl("mbrilr", "#D3281E", .4)), mesh("marmot", *g_(.0985, .026, 0), glans("mbril", "#E8871E", .05)), mesh("marmot", np.vstack([np.stack([.096 * np.cos(a), .098 * np.sin(a), .030 + z + 0 * a], 1) for z in (-.011, .011)]), np.stack([np.arange(40), (np.arange(40) + 1) % 40, 40 + (np.arange(40) + 1) % 40, 40 + np.arange(40)], 1), fl("mband", "#1B1D22"))]
    def zet(s, M, bril=False, buk=0., hoofd=(0., 0., 0.), arm=((.6, .2), (.6, .2)), lid=.30, mond=0., adem=0.):   # arm = (vooruit, opzij) per kant, 0 = hangend, pi/2 = recht vooruit
        o = s.o; B = M @ Ry(buk) @ Matrix.Diagonal((1 + adem * .02, 1 + adem * .02, 1 - adem * .01, 1)); s.H = []
        for k in ("lijf", "buik"): o[k].matrix_world = B
        for k in ("staart", "voetl", "voetr"): o[k].matrix_world = M
        K = B @ T_(.022, 0, .445) @ Ry(-buk) @ Rz(hoofd[0]) @ Ry(hoofd[1]) @ Rx(hoofd[2]); s.K = K
        for k in ("kop", "snuit", "oorl", "oorr", "neus", "tand", "snor"): o[k].matrix_world = K
        for q in s.b: q.matrix_world = K if bril else WEG
        o["kaak"].matrix_world = K @ T_(0, 0, -.052 - .020 * mond) @ Ry(.35 * mond)
        for i, (q, k) in enumerate(((1, "l"), (-1, "r"))):
            E_ = K @ T_(.070, .048 * q, .030) @ Rz(.42 * q); o["oog" + k].matrix_world = E_; o["gl" + k].matrix_world = E_ @ Rz(-.42 * q); o["lid" + k].matrix_world = E_ @ Ry(mix(-1.2, 1.35, lid)); a, b = arm[i]; A = B @ T_(.035, .078 * q, .325) @ Rx(b * q) @ Ry(pi - a); o["poot" + k].matrix_world = A; o["hand" + k].matrix_world = A; s.H.append(A @ V((.015, 0, .19)))
        return s
# ---------------------------------------------------------------- het veld: sneeuw met een spoor, besneeuwde dennen, de echte bergen erachter
def gz(x, y): x, y = np.asarray(x, float), np.asarray(y, float); d = np.maximum(0, x - 14.); return .55 * (fbm(x / 9 + 7, y / 9 + 2, 11, 3) - .5) + .06 * (fbm(x / 1.6, y / 1.6, 12, 3) - .5) - .20 * d * d / (d + 22.)
def sneeuw():
    n = NT("sneeuw"); po = n.n("NewGeometry").outputs["Position"]; a = n.n("TexNoise", {"Vector": po, "Scale": 5., "Detail": 9., "Roughness": .62}).outputs[0]; b = n.n("TexNoise", {"Vector": po, "Scale": 160., "Detail": 2.}).outputs[0]; bu = n.n("Bump", {"Height": n.ma("ADD", n.ma("MULTIPLY", a, 1.), n.ma("MULTIPLY", b, .10)), "Strength": .5, "Distance": .05}).outputs[0]
    return n.done(n.n("BsdfPrincipled", {"Base Color": lin("#F1F5FB"), "Roughness": .55, "Specular IOR Level": .35, "Normal": bu, "Subsurface Weight": .12, "Subsurface Radius": (.03, .05, .08)}).outputs[0], HAZE)
def veld(sporen=(), kuil=None):                             # sporen = lijst van (x, y, richting) voetstappen
    m = sneeuw(); st = np.array(sporen, float).reshape(-1, 3)
    def h(x, y, fijn=True):
        z = gz(x, y)
        for a, b, d in st: u, w = (x - a) * cos(d) + (y - b) * sin(d), -(x - a) * sin(d) + (y - b) * cos(d); q = (u / .17) ** 2 + (w / .085) ** 2; z = z - .11 * np.exp(-q ** 2) + .025 * np.exp(-((np.sqrt(q) - 1.5) / .3) ** 2)
        return z if kuil is None else z + kuil(x, y)
    for x0, x1, y0, y1, d, gat in ((-9, 9, -6, 6, .035, None), (-40, 60, -45, 45, .30, (-8.9, 8.9, -5.9, 5.9)), (-40, 420, -420, 420, 4., (-39, 59, -44, 44))):
        X, Y = np.meshgrid(np.arange(x0, x1 + d, d), np.arange(y0, y1 + d, d), indexing="ij"); Z = h(X, Y) if d < .1 else gz(X, Y); f = quads(*X.shape); v = np.stack([X, Y, Z - (0 if d < .1 else .015 * d / .3)], -1).reshape(-1, 3)
        if gat: c = v[f].mean(1); f = f[~((c[:, 0] > gat[0]) & (c[:, 0] < gat[1]) & (c[:, 1] > gat[2]) & (c[:, 1] < gat[3]))]
        mesh("grond", v, f, m)
    return lambda x, y: float(h(np.array([x]), np.array([y]))[0])
def tak(L, r, dicht=1.):                                    # één dennentak langs +x, met naalden en een kussentje sneeuw
    n = 26; t = np.linspace(0, 1, n); sp = np.stack([L * t, .05 * L * np.sin(t * 3 + r.random() * 6), -.34 * L * t ** 1.7 + .10 * L * t], 1); nd = []; twig = [(sp, L)]
    for k in range(3, n - 2, 2):
        for q in (1, -1): l = L * .42 * (1 - t[k] * .75) * r.uniform(.8, 1.15); u = np.linspace(0, 1, 9); d = np.array([.75, .8 * q, -.25]); twig.append((sp[k] + np.outer(u, d * l) + np.outer(u ** 2, [0, 0, -.12 * l]), l))
    for P, l in twig:
        m = int(150 * dicht * l / .5); i = r.random(m) ** .9 * (len(P) - 1.01); a = i.astype(int); p = P[a] + (P[a + 1] - P[a]) * (i - a)[:, None]; dr = (P[a + 1] - P[a]); dr /= np.linalg.norm(dr, axis=1)[:, None] + 1e-9; e = r.normal(0, 1, (m, 3)); e -= (e * dr).sum(1)[:, None] * dr; e /= np.linalg.norm(e, axis=1)[:, None]; w = np.cross(dr, e); ln = r.uniform(.045, .075, m)[:, None]; tip = p + (dr * .65 + e * .75) * ln; nd.append(np.stack([p - w * .0028, p + w * .0028, tip], 1).reshape(-1, 3))
    nv = np.vstack(nd); hout = merge([tube(P, np.linspace(.013, .003, len(P)) * (1 if l == L else .5), 5) for P, l in twig]); sn = []
    for P, l in twig: q = np.linspace(.06, .97, 12); c = np.stack([np.interp(q, np.linspace(0, 1, len(P)), P[:, j]) for j in range(3)], 1); R_ = (.050 if l == L else .032) * np.sqrt(np.maximum(.02, np.sin(q * pi))) * r.uniform(.7, 1.25, 12); v, f = tube(c + (0, 0, .022), R_, 9); v[:, 2] = np.where(True, v[:, 2], 0); sn.append((v, f))
    return (nv, np.arange(len(nv)).reshape(-1, 3)), hout, merge(sn)
def den(r, H=5., nr=0, dicht=.6):                           # hele den als drie meshes; geeft de meshes terug om te kopiëren
    N_, Ho, Sn = [], [], []; hs = 1 - np.linspace(.95, .10, int(H * 4.2)) ** 1.15; tk = [tak(1., r, dicht) for _ in range(5)]
    for h in hs:
        L = H * .27 * (1 - h) ** .8 + .16; k = int(7 + 7 * (1 - h)); a0 = r.random() * 6
        for j in range(k):
            a, b, c = tk[r.integers(5)]; R_ = np.array((Rz(a0 + j * tau / k + r.uniform(-.2, .2)) @ Ry(.30 * (1 - h) - .15 - .55 * h ** 4 + r.uniform(-.1, .1))).to_3x3()); s_ = L * r.uniform(.8, 1.15); P = np.array([0, 0, h * H]); [q.append((v[0] * s_ @ R_.T + P, v[1])) for q, v in zip((N_, Ho, Sn), (a, b, c))]
    Ho.append(tube(np.array([[0, 0, -.4], [0, 0, H * .5], [.01, 0, H]]), [H * .026, H * .014, .004], 12)); G = [mesh("den", *merge(q), m) for q, m in ((N_, fl("naald", "#2F5A3C", .7)), (Ho, fl("schors", "#4A3527", .9)), (Sn, bpy.data.objects["grond"].data.materials[0]))]; return G
def plant(G, x, y, z, s=1., a=0.):
    for o in G: q = obj("den", o.data); q.matrix_world = T_(x, y, z) @ Rz(a) @ Matrix.Scale(s, 4)
def bos(r, plekken, H=5.):
    G = [den(r, H, k) for k in range(2)]
    for i, (x, y, s) in enumerate(plekken): plant(G[i % 2], x, y, float(gz(x, y)) - .08, s, r.uniform(0, 6))
    for g in G:
        for o in g: o.matrix_world = WEG
def buiten(az=118, el=27, col="#FFE9CC", en=4.3, lucht_=.10): zon(az, el); sky(); far(); licht_(az, el, col, en, lucht_); CAM.data.clip_end = 60000; CAM.data.clip_start = .03
def kijkt(e, p, lens, scherp=None, f=2.8, rol=0., t=0., tril=1.):    # telelens uit de hand: kijkt van e naar p, met scherptediepte
    e, p = V(e), V(p); d = p - e; j = tril * 24 / lens; camset(Matrix.Translation(e) @ Rz(math.atan2(d.y, d.x) + j * .010 * shake(t, 2.3, 1) + j * .003 * shake(t, 9., 4)) @ Ry(-math.atan2(d.z, math.hypot(d.x, d.y)) + j * .008 * shake(t, 2.0, 2) + j * .003 * shake(t, 11., 5)) @ Rx(rol + j * .010 * shake(t, 1.4, 3)), lens); q = CAM.data.dof; q.use_dof = True; q.focus_distance = scherp or d.length; q.aperture_fstop = f
# ---------------------------------------------------------------- acteren: houdingen mengen en lopen met voeten die blijven staan
import promo_brabbel as Br_
def meng(a, b, k):
    f = lambda p, q: tuple(f(x, y) for x, y in zip(p, q)) if isinstance(p, tuple) else mix(p, q, k); D_ = dict(voet=((0., .11, 0.), (0., -.11, 0.)), vyaw=(.12, -.12), hand=((.06, .30, -.02), (.06, -.30, -.02)), hoofd=(0., 0., 0.), kijk=(0., 0.), brauw=(0., 0.), hip=.80, lid=.18, breed=1., teen=(0., 0.), hrol=(0., 0.)); return {q: f(a.get(q, D_.get(q, 0.)), b.get(q, D_.get(q, 0.))) for q in {**a, **b}}
def reeks(t, *K):                                           # sleutelhoudingen: (tijd, houding), vloeiend ertussen; duur van de overgang = laatste stuk
    p = K[0][1]
    for (t1, h, d) in K[1:]: p = meng(p, h, zs(seg(t, t1, t1 + d))) if t > t1 else p
    return p
knip = lambda t, *m: max([0.] + [1 - abs(t - q) / .07 for q in m if abs(t - q) < .07])          # knipperen
def loop(p, pad, s, z, C=.92, sjok=1., **h):                # pad(s) -> x, y, richting; de voeten staan stil op de grond tot ze een stap zetten
    x, y, a = pad(s); g = z(x, y); inv = (T_(x, y, g) @ Rz(a)).inverted(); vo, ya, te = [], [], []
    for i in (0, 1):
        u = s / C + .5 * i; n = math.floor(u); f = u - n; q = max(0, (f - .6) / .4); sp = (n + .3 - .5 * i) * C + C * zs(q); X, Y, A_ = pad(sp); d = .115 * (1 - 2 * i); X, Y = X - sin(A_) * d, Y + cos(A_) * d; v = inv @ V((X, Y, z(X, Y) + .17 * sin(pi * q))); vo.append(tuple(v)); ya.append(A_ - a + .12 * (1 - 2 * i)); te.append(.55 * sin(pi * q) * (1 - q))
    w = s / C * tau; D_ = dict(hip=.745 + .022 * cos(2 * w + .6), draai=.10 * sin(w), rol=.05 * sin(w) * sjok, buk=.16 * sjok, hand=((.05 + .20 * sin(w), .29, .0), (.05 - .20 * sin(w), -.29, .0))); D_.update(h); p.zet(x, y, g, a, voet=tuple(vo), vyaw=tuple(ya), teen=tuple(te), **D_)
def praat(t, w="rood"): m, b = Br_.mond(w, t); return dict(mond=m, breed=b)
def ronde(cx, cy, R_, a0): return lambda s: (cx + R_ * cos(a0 - s / R_), cy + R_ * sin(a0 - s / R_), a0 - s / R_ - pi / 2)          # met de klok mee
def stappen(pad, s0, s1, r=None, C=.92):
    o = []
    for k in range(int(s0 / C), int(s1 / C) + 1):
        for i in (0, 1): X, Y, A_ = pad((k + .3 - .5 * i) * C); d = .115 * (1 - 2 * i); j = r.normal(0, .05, 2) if r else (0, 0); o.append((X - sin(A_) * d + j[0], Y + cos(A_) * d + j[1], A_))
    return o
BOS = [(5.5, 3.6, 1.), (9, -4.4, 1.2), (12, 1.6, .95), (15, 6.5, 1.3), (16, -9, 1.2), (20, -3.5, 1.3), (21, 11, 1.3), (24, 3, 1.4), (25, -13, 1.4)]
def poef(n, sd, a=.006, b=.05): rn, sp = spatten(n, sd, a, b); [setattr(o, "name", "plof") for o in bpy.data.objects if o.name.split(".")[0] == "spat"]; return rn, sp
def wolk(rn, sp, t, c, r0=(.4, .4), v=2.2, op=2.4, z0=0.):  # opstuivende sneeuw vanaf tijd 0
    a = rn[:, 0] * tau; h = .3 + v * rn[:, 1] ** 1.4; W_ = np.stack([c[0] + (r0[0] * rn[:, 4] + h * t) * np.cos(a), c[1] + (r0[1] * rn[:, 5] + h * t) * np.sin(a), c[2] + .05 + (.3 + op * rn[:, 2]) * t - 4.9 * t * t], 1); W_[(W_[:, 2] < z0 - .05) | (t < 0)] = (0, 0, -900); sp(W_)
def telefoon():
    k = lambda a, b, c=.012: extrude([(q * (a - c) + c * cos(w) * 1., p * (b - c) + c * sin(w)) for q, p, w0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for w in np.linspace(w0, w0 + pi / 2, 6)], .010); o = [pmesh("tel", *k(.048, .100), glans("telz", "#15171C", .2), Matrix.Identity(4))]; v, f = k(.0445, .0965); v = v * (.2, 1, 1) + (-.0052, 0, 0); n = NT("scherm"); o.append(pmesh("tel", v, f, n.done(n.n("Emission", {0: lin("#0E4C5C"), "Strength": n.val("scherm")}).outputs[0]), Matrix.Identity(4)))
    n = NT("icoon"); im = n.n("TexImage", {0: n.n("CombineXYZ", {0: n.at("u"), 1: n.at("v")}).outputs[0]}); im.image = bpy.data.images.load(os.path.join(_d, "..", "store", "icon-512.png")); o.append(mesh("tel", np.array([(-.0068, .032, -.032), (-.0068, -.032, -.032), (-.0068, -.032, .032), (-.0068, .032, .032)]), np.array([(0, 1, 2, 3)]), n.done(n.n("Emission", {0: im.outputs[0], "Strength": n.val("scherm")}).outputs[0]), u=[0, 1, 1, 0], v=[0, 0, 1, 1])); return o
# ---------------------------------------------------------------- a: achter de takken
def wa():
    buiten(); r = np.random.default_rng(2); z = veld(stappen(lambda s: (4.6 - s, .9 - .20 * s, pi), 0, 4.2)); bos(r, BOS); A = Pop(tas=True); Mm = Marmot(); (nv, ho, sn), G = tak(1., r, 1.6), []
    for vf, m in ((nv, bpy.data.materials["naald"]), (ho, bpy.data.materials["schors"]), (sn, bpy.data.objects["grond"].data.materials[0])): G.append(mesh("voorgrond", *vf, m))
    TK = [(1, .62, 1.52, -.45), (1, .66, 1.18, -.15), (1, .58, 1.92, -.8), (-1, .60, 1.40, -.35), (-1, .66, 1.05, .0), (-1, .56, 1.80, -.75)]; VG = [[obj("voorgrond", g.data) for g in G] for _ in TK]
    for g in G: g.matrix_world = WEG
    donker()
    def go(t):
        g = z(0, 0); K0 = dict(hoofd=(.85, .02, 0.), kijk=(.35, 0.), hand=((.17, .20, .79), (.05, -.33, .0)), brauw=(.012, .35), lid=.10, draai=.25); K1 = dict(hoofd=(-.80, .0, .0), kijk=(-.40, 0.), hand=((.05, .33, .0), (.17, -.20, .79)), brauw=(.012, .35), lid=.10, draai=-.25); K2 = dict(hoofd=(.08, -.28, .22), kijk=(.1, -.3), hand=((.10, .33, .05), (.10, -.21, .76)), brauw=(.02, .45), lid=.15, draai=0., hrol=(0., .3 * sin(t * 22)))
        A.zet(0, 0, g, pi, **{**reeks(t, (0, K0), (.95, K1, .40), (1.95, K2, .40)), "mond": .10, "breed": .8})
        Mm.zet(T_(.9, -1.25, z(.9, -1.25) - .02) @ Rz(pi - .75), hoofd=(.35, .0, .0), lid=.34 + .6 * knip(t, 1.3), arm=((.9, -.2), (.9, -.2)), adem=sin(t * 3)); e = V((-7.6, .15, 1.32)); kijkt(e, (0, -.22, g + .80), 104 + 10 * zs(seg(t, 0, 3)), None, 2.2, 0, t, 1.5); op = zs(seg(t, .10, .95))
        for (q, zy, zz_, dr), os_ in zip(TK, VG):
            M = T_(e.x + .95, e.y + q * (zy - .24 + .13 * op), mix(1.32, zz_, .75) - .02) @ Rz(-q * pi / 2 + q * (.10 + .55 * op)) @ Ry(.10 + dr * .3 + .02 * sin(t * 3 + zz_ * 9)) @ Matrix.Scale(.50, 4)
            for o in os_: o.matrix_world = M
    return go
# ---------------------------------------------------------------- b: voor de vierde keer langs dezelfde boom
def wb():
    buiten(); r = np.random.default_rng(3); pad = ronde(1.25, .35, 1.45, 1.05 * pi); z = veld(stappen(pad, 0, 9.1, r) + stappen(ronde(1.25, .35, 1.6, pi), 0, 10, r)); bos(r, BOS[1:]); G = den(r, 3.4, 5); [setattr(o, "matrix_world", T_(1.25, .35, z(1.25, .35) - .1)) for o in G]; A = Pop(tas=True); Mm = Marmot(); hm = fl("stokje", "#5A3D28", .9); st = tube(np.array([[0, 0, -.08], [.004, .003, .07], [.0, 0, .20]]), [.019, .017, .012], 10); mx, my = -2.55, -.42; ks = [mesh("kist", *st, hm) for _ in range(4)]; px = [(mx - .36, my + .52 - .115 * i) for i in range(4)]; donker()
    for i in range(3): ks[i].matrix_world = T_(*px[i], z(*px[i])) @ Rx(.10 * (-1) ** i) @ Ry(.07 * i)
    def go(t):
        s = -2.1 + 1.32 * t; loop(A, pad, s, z, hoofd=(.25 * sin(t * 2.1), .22, .0), kijk=(.2 * sin(t * 2.1), .2), lid=.38, brauw=(0., .4), mond=.03, breed=.8); x, y, _ = pad(s); pl_ = zs(seg(t, 1.45, 1.80)) * (1 - zs(seg(t, 2.0, 2.3))); cam = zs(seg(t, 2.25, 2.5)); yw = pi - .35; ha = math.atan2(y - my, x - mx) - yw; ha = (ha + pi) % tau - pi; ha = max(-1.9, min(1.9, ha)); hy = mix(mix(ha, .30, pl_), .18, cam)
        Mm.zet(T_(mx, my, z(mx, my) - .02) @ Rz(yw), buk=.42 * pl_, hoofd=(hy, .35 * pl_ - .05 * cam, 0), lid=.30 + .10 * cam + .6 * knip(t, .5, 2.75), arm=((mix(1.1, 1.65, pl_), .0), (.9, -.2)), adem=sin(t * 3)); d = T_(*px[3], z(*px[3])) @ Rx(-.08); in_ = zs(seg(t, 1.74, 1.80)); hd_ = T_(*Mm.H[0]) @ Rx(.2); ks[3].matrix_world = d if NU[0] >= 1.80 else T_(*(hd_.translation * (1 - in_) + (d.translation + V((0, 0, .03))) * in_)) @ Rx(-.08)
        kijkt((-6.4, -.35, .98), (mix(-1.5, -1.8, zs(seg(t, 1.2, 2.2))), -.12, z(0, 0) + mix(.44, .32, zs(seg(t, 1.2, 2.2)))), mix(84, 112, zs(seg(t, 1.2, 2.2))), 3.95, 4.5, 0, t)
    return go
# ---------------------------------------------------------------- c: de kaart, op zijn kop
def kaart():
    m = [fl("k-wit", "#F6F3EA", .8), fl("k-kop", "#1257B8", .7), fl("k-berg", "#BFD6EC", .8), fl("k-rood", "#D3281E", .7), fl("k-zwart", "#17181B", .7), fl("k-blauw", "#2F7FC2", .7)]; B_, H_ = .36, .25; X, Z = np.meshgrid(np.linspace(-B_, B_, 41), np.linspace(-H_, H_, 27), indexing="ij"); f = quads(41, 27); D_ = [("k", np.stack([0 * X, X, Z], -1).reshape(-1, 3), f, m[0])]; k_ = f[Z.ravel()[f].min(1) > .125]; D_.append(("k", np.stack([0 * X - .0015, X, Z], -1).reshape(-1, 3), k_, m[1]))
    y = np.linspace(-.33, .33, 60); t_ = -.215 + .30 * np.exp(-((y - .04) / .085) ** 2) ** .8 + .17 * np.exp(-((y + .20) / .07) ** 2) + .15 * np.exp(-((y - .24) / .06) ** 2); D_.append(("k", np.vstack([np.stack([0 * y - .0015, y, 0 * y - .235], 1), np.stack([0 * y - .0015, y, t_], 1)]), np.stack([np.arange(59), np.arange(59) + 1, np.arange(59) + 61, np.arange(59) + 60], 1), m[2]))
    for pts, q in (([(.04, .07), (.01, .0), (.06, -.08), (.0, -.20)], 3), ([(.05, .06), (.09, -.04), (.07, -.12), (.14, -.21)], 5), ([(-.20, -.06), (-.17, -.12), (-.22, -.21)], 4), ([(.24, -.08), (.21, -.14), (.25, -.21)], 3)):
        u = np.linspace(0, 1, 30); P = np.stack([np.interp(u, np.linspace(0, 1, len(pts)), [p[j] for p in pts]) for j in (0, 1)], 1); P = gaussian_filter(P, (2, 0)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; w = np.stack([-d[:, 1], d[:, 0]], 1) * .0065; D_.append(("k", np.vstack([np.c_[0 * u - .003, P - w], np.c_[0 * u - .003, P + w]]), np.stack([np.arange(29), np.arange(29) + 1, np.arange(29) + 31, np.arange(29) + 30], 1), m[q]))
    c = text("PISTE MAP", .115, m[0], Matrix.Identity(4)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(c); v = np.array([q.co for q in me.vertices]); tri = np.array([(p.vertices[0], p.vertices[i], p.vertices[i + 1]) for p in me.polygons for i in range(1, len(p.vertices) - 1)]); D_.append(("k", np.stack([-.004 + 0 * v[:, 0], -v[:, 0], v[:, 1] + .185], 1), tri, m[0])); O_ = [(mesh("kaart", v, f, q), v) for _, v, f, q in D_]
    def zt(M, bol_, wap, t):                                # bol_ = kromming om de verticale as (1/straal); wap = fladderen
        for o, v in O_:
            y, zz_, x = v[:, 1], v[:, 2], v[:, 0]; k = bol_ if abs(bol_) > 1e-3 else 1e-3; r_ = 1 / k; a = y * k; d = x * 1. + wap * .035 * np.sin(y * 16 + zz_ * 9 + t * 21) + .012 * np.sin(zz_ * 14 + 1); X = np.stack([r_ * (np.cos(a) - 1) + d * np.cos(a), (r_ + d) * np.sin(a), zz_], 1); o.data.vertices.foreach_set("co", X.astype(np.float32).ravel()); o.data.update(); o.matrix_world = M
    return zt
def wc():
    buiten(); r = np.random.default_rng(4); z = veld(stappen(lambda s: (3.6 - s, .3, pi), 0, 3.3)); bos(r, BOS); A = Pop(tas=True); Mm = Marmot(); Kz = kaart(); donker(); TM = 2.98
    def go(t):
        g = z(0, 0); dr = pi * (1 - 0) - 2 * pi * 0; ro = pi + (.35 * sin(t * 2.4)) * (1 - seg(t, 1.0, 1.2)) + 1.0 * zs(seg(t, 1.25, 1.6)) - 1.35 * zs(seg(t, 1.75, 2.1)) + .35 * zs(seg(t, 2.25, 2.5)); kl_ = zs(seg(t, TM - .10, TM)); na = max(0, t - TM); kt = .25 * sin(t * 2.4) * (1 - seg(t, 1.0, 1.2)) + .45 * zs(seg(t, 1.25, 1.6)) - .85 * zs(seg(t, 1.75, 2.1)) + .4 * zs(seg(t, 2.25, 2.5)); T0_ = 6.2 + t; h1 = .40 + .02 * sin(t * 3)
        c = V((.40, 0, .42)); hs_ = [c + V((-.03, .27 * q * cos(kt * .5), .27 * sin(kt * .5) * q * 1. - .02)) for q in (1, -1)]; wv = zs(seg(t, TM + .02, TM + .16)); hs_ = [tuple(a.lerp(V((.30 + .10 * sin(t * 31 + q), .46 * q, .55 + .16 * sin(t * 27 + 2 * q))), wv)) for a, q in zip(hs_, (1, -1))]; wg = .12 * math.exp(-na * 5) * (na > 0)
        A.zet(.0, 0, g, pi + .10 * sin(t * 1.7), buk=.10 - wg * 2, hand=tuple(hs_), hoofd=(.12 * sin(na * 26) * (na > 0), mix(.10, -.05, kl_), kt * .7 + .15 * sin(na * 21) * (na > 0)), kijk=(.35 * sin(t * 5.2) * (1 - kl_), .30), lid=.24, brauw=(-.006, -.35), voet=((0, .13, 0), (0, -.13, 0)), hip=.78, **praat(T0_))
        P0 = A.B @ T_(.43, 0, .43) @ Ry(-.15) @ Rx(ro) @ Rz(pi); P1 = A.K @ T_(.245, 0, -.01) @ Rx(.35) @ Rz(pi); q = P0.to_quaternion().slerp(P1.to_quaternion(), kl_); M = Matrix.Translation(P0.translation.lerp(P1.translation, kl_)) @ q.to_matrix().to_4x4(); wi = zs(seg(t, 2.35, 2.75)); Kz(M, mix(.6, 3.6, kl_) * -1, .25 + .9 * wi, t)
        Mm.zet(T_(.30, -.66, z(.30, -.66) - .02) @ Rz(pi - .55), hoofd=(.55 - .5 * zs(seg(t, 3.2, 3.4)), -.22 * (1 - zs(seg(t, 3.2, 3.4))), (kt * .5)), lid=.32 + .6 * knip(t, .9, 2.2), arm=((.9, -.2), (.9, -.2)), adem=sin(t * 3)); kijkt((-5.6, .25, 1.15), (0, -.16, g + .80), mix(88, 106, zs(seg(t, 0, 2.6))), None, 3.2, .02 * sin(t), t)
    return go
# ---------------------------------------------------------------- d: bedreigd door een bord
def wd():
    buiten(); r = np.random.default_rng(5); z = veld(stappen(lambda s: (.1, 3.4 - s, -pi / 2), 0, 2.7)); bos(r, BOS); A = Pop(tas=False); Mm = Marmot(); ge, zw, pa = fl("b-geel", "#F5B81E", .4), fl("b-zwart", "#17181B", .5), fl("b-paal", "#8A939C", .4); sn = bpy.data.objects["grond"].data.materials[0]; sx, sy = .0, -.62; tri = lambda h: [(-h, -h * .62), (h, -h * .62), (0, h * 1.12)]; BK = Rz(-.62); delen = [(mesh("bordje", *tube(np.array([[0, 0, -.5], [0, 0, 1.55]]), .030, 12, (1, 0, 0)), pa), Matrix.Identity(4)), (pmesh("bordje", *extrude(tri(.40), .025), zw, WEG), BK @ T_(-.045, 0, 1.38)), (pmesh("bordje", *extrude(tri(.335), .025), ge, WEG), BK @ T_(-.055, 0, 1.38)), (pmesh("bordje", *extrude([(-.026, -.055), (.026, -.055), (.042, .20), (-.042, .20)], .02), zw, WEG), BK @ T_(-.066, 0, 1.36)), (mesh("bordje", *bolv((.012, .036, .036)), zw), BK @ T_(-.070, 0, 1.245))]
    v, f = tube(np.array([[0, .36 * a, .0 + .0 * a] for a in np.linspace(-1, 1, 14)]), .055 * np.sqrt(np.maximum(.03, 1 - np.linspace(-1, 1, 14) ** 4)), 10); rn, sp = poef(1500, 21, .005, .035); donker(); TV_ = 2.72; TG = 3.02
    def go(t):
        g = z(0, .52); T0_ = 9.8 + t; schrik = bol(t, .36, .10); K0 = dict(buk=.1, hoofd=(.9, .1, 0.), kijk=(.3, 0.), lid=.35, brauw=(0., .2), hand=((.06, .29, .0), (.06, -.29, .0))); K1 = dict(buk=-.18, hoofd=(.10, .0, 0.), kijk=(.0, 0.), lid=0., brauw=(.035, .3), hand=((.30, .20, .30), (.30, -.20, .30)), hip=.74); w = .02 * sin(t * 43) * seg(t, 1.2, 1.3); K2 = dict(buk=-.10, hoofd=(.35, -.12, 0.), kijk=(-.2, 0.), lid=.02, brauw=(.0, -.55), hand=((.10 + w, .52, .80), (.10 - w, -.52, .80)), voet=((.0, .30, 0.), (.0, -.30, 0.)), hip=.735, vyaw=(.4, -.4)); K3 = dict(buk=-.05, hoofd=(.30, -.35, 0.), kijk=(-.1, -.3), lid=0., brauw=(.035, .4), hand=((.24, .36, .50), (.24, -.36, .50)), voet=((.0, .24, 0.), (.0, -.24, 0.)), hip=.76)
        H_ = {**reeks(t, (0, K0), (.28, K1, .12), (.98, K2, .22), (2.45, K3, .14)), **praat(T0_)}; v_ = seg(t, TV_, TG) ** 2 * 1.50; y0 = .52 + .5 * (1 - zs(seg(t, 0, .30))) + .10 * zs(seg(t, .30, .42)); A.zet(.0, y0 + .15 * seg(t, TV_, TG), g + .06 * schrik * (t < .5) - .06 * (v_ > .1) * v_, -pi / 2 - .62, val=v_, **H_)
        k = 1.53 * seg(t, 2.38, TG) ** 2.3 - .05 * bol(t, TG + .09, .05); tr_ = .05 * bol(t, .40, .09) * sin(t * 60); B = T_(sx, sy, z(sx, sy)) @ Rx(-k - tr_)
        for o, M in delen: o.matrix_world = B @ M
        wolk(rn, sp, t - TG, (0, 1.25, g), (.5, .8), 2.4, 3.2, g); kp = zs(seg(t, 3.08, 3.22)); Mm.zet(T_(1.0, .02, z(1.0, .02) - .02) @ Rz(pi + .1), hoofd=(-.45 * seg(t, .3, .5) * (1 - kp), .05 + .35 * kp, 0), lid=.32 + .6 * max(kp, knip(t, .8, 1.9)), arm=((mix(.9, 2.35, kp), mix(-.2, -.42, kp)), (.9, -.2)), adem=sin(t * 3)); kijkt((-6.2, .1, 1.05), (0, -.02 + .85 * zs(seg(t, 2.75, 3.1)), g + mix(.84, .55, zs(seg(t, 2.75, 3.1)))), 84, None, 3.5, 0, t, 1 + 3 * math.exp(-max(0, t - TG) * 9) * (t > TG))
    return go
# ---------------------------------------------------------------- e: hij roept de kudde
def we():
    buiten(); r = np.random.default_rng(6); z = veld(stappen(lambda s: (2.6 - s, .1, pi), 0, 2.4)); bos(r, BOS); A = Pop(tas=True); Mm = Marmot(); donker()
    def go(t):
        g = z(0, 0); T0_ = 13.2 + t; K0 = dict(hoofd=(.35, -.05, 0.), kijk=(.2, 0.), lid=.15, brauw=(.01, .35), hand=((.08, .30, .02), (.08, -.30, .02))); K1 = dict(buk=-.20, hoofd=(.2, -.22, 0.), kijk=(0., -.1), lid=.55, brauw=(.02, .1), hand=((.18, .19, .50), (.18, -.19, .50)), hip=.81); K2 = dict(buk=.20, hoofd=(.2, -.22, 0.), kijk=(0., -.1), lid=.70, brauw=(.03, .3), hand=((.235, .15, .575), (.235, -.15, .575)), hip=.77); K3 = dict(buk=.05, draai=-.25, hoofd=(.55, .0, .25), kijk=(-.4, 0.), lid=.05, brauw=(.03, .4), hand=((.06, .235, .66), (.08, -.30, .02)))
        A.zet(0, 0, g, pi, **{**reeks(t, (0, K0), (.55, K1, .40), (1.05, K2, .12), (1.97, K3, .16)), **praat(T0_)}); Mm.zet(T_(-.10, -.50, z(-.10, -.50) - .02) @ Rz(pi - .35), hoofd=(.35, -.25 + .2 * zs(seg(t, 1.10, 1.2)), .0), lid=mix(.32, .95, zs(seg(t, 1.10, 1.2)) * (1 - zs(seg(t, 2.0, 2.1)))), arm=(((mix(.9, 2.75, zs(seg(t, 1.02, 1.16)))), -.02),) * 2, adem=sin(t * 3)); kijkt((-4.4, .30, .92), (0, -.14, g + mix(.98, 1.05, t / 2)), mix(96, 108, t / 2.2), None, 3.2, 0, t)
    return go
# ---------------------------------------------------------------- f en i: de kudde aan tafel (het decor van film 11)
def eettafel():
    oud = Lu.h3(); M0 = next(o for o in bpy.data.objects if o.name.split(".")[0] == "vlonder").matrix_world.copy(); gd = Pop("#F5B81E", "#2F3A48", "#3C4756", "#D64B8A", naam="geel"); gr = Pop("#1FA86B", "#1C1F25", "#E8EBEF", "#2F7FC2", huidk="#8A5A3C", naam="groen")
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("zit", "vork", "hap", "draad", "boter", "hand", "arm", "cuff", "stok", "stokg", "stokt", "ski", "spat"): o.hide_render = True
    br = bpy.data.objects["brok"].data; fk = [(obj("vork", bpy.data.objects["vork"].data), obj("hap", br)) for _ in range(3)]
    def zit(p, y, yaw, x=1.10, **h): q = M0 @ V((x, y, 0)); a = math.atan2(M0[1][0], M0[0][0]); D_ = dict(hip=.60, voet=((-.0 + .40, .12, 0), (.40, -.12, 0)), buk=.06); D_.update(h); p.zet(q.x, q.y, q.z, a + pi + yaw, **D_)
    def prik(i, H_, neer=0.):                              # vork in een hand, met brood eraan
        f, h = fk[i]; M = H_ @ Ry(-1.15 + neer) @ T_(0, 0, .13); f.matrix_world = M; h.matrix_world = M @ T_(0, 0, -.335) @ Matrix.Scale(.85, 4)
    return oud, M0, gd, gr, zit, prik, fk
def kauw(t, f=2.6, a=0.): return .10 + .14 * (.5 + .5 * sin(t * tau * f + a))
def wf():
    oud, M0, gd, gr, zit, prik, fk = eettafel(); donker(); [setattr(o, "matrix_world", WEG) for o in fk[2]]
    def go(t):
        oud(4. + t); op = zs(seg(t, .22, .38)); el = zs(seg(t, .72, .88)); te = zs(seg(t, 1.22, 1.42)); sh = zs(seg(t, .95, 1.08)) * (1 - zs(seg(t, 1.20, 1.34))); eet = lambda q, a: dict(hand=((.30, .20, .12), (mix(.36, .235, .5 + .5 * sin(q * 5 + a)), -.13, mix(.20, .50, .5 + .5 * sin(q * 5 + a)))), hoofd=(0., .25, 0.), kijk=(0., .3), lid=.35, brauw=(0., 0.), mond=kauw(t, 2.6, a), breed=.9)
        st = lambda q, a: dict(hand=((.30, .20, .12 + .16 * sh), (.33, -.20, .22 + .14 * sh)), hoofd=(q * .9 * el, -.10, .12 * sh * q), kijk=(.35 * q * el, -.05), lid=.04, brauw=(.028, .2), mond=.12 * (1 - el), breed=.8)
        for p, y, a, q in ((gd, .58, 0., 1), (gr, -.04, 2., -1)): H_ = meng(meng(eet(.1, a), st(q, a), op), eet(t, a), te); zit(p, y, .05 * q, **H_); prik(0 if q > 0 else 1, p.H[1])
        e = (M0 @ V((-1.75, .22, 1.42))); kijkt(e, M0 @ V((1.1, .27, mix(.86, .90, t / 2))), mix(58, 64, t / 2.2), None, 6., 0, t, .7)
    return go
def wi():
    oud, M0, gd, gr, zit, prik, fk = eettafel(); A = Pop(tas=False); Mm = Marmot(); donker()
    def go(t):
        oud(4. + t); n_ = zs(seg(t, .55, .75)); kn = .20 * bol(t, 1.0, .10); eet = lambda q, a: dict(hand=((.30, .20, .12), (mix(.36, .235, .5 + .5 * sin(q * 4.2 + a)), -.13, mix(.20, .50, .5 + .5 * sin(q * 4.2 + a)))), mond=kauw(t, 2.4, a), breed=1.)
        zit(gd, .74, .18, hoofd=(-.45, .05, 0.), kijk=(-.3, .05), lid=.15, brauw=(.01, .1), **eet(t, 0)); prik(0, gd.H[1]); zit(gr, .20, .05, hoofd=(-.35, .0, 0.), kijk=(-.35, .05), lid=.15, brauw=(.01, .1), **eet(t, 2.)); prik(1, gr.H[1])
        zit(A, -.90, -.22, hoofd=(.25, -.08 + .05 * sin(t * 9), .06 * sin(t * 4.5)), kijk=(.1, 0.), lid=.75, brauw=(.02, .3), **{**eet(t, 4.), "breed": 1.5}); prik(2, A.H[1])
        Mm.zet(M0 @ T_(.44, -.37, .765) @ Rz(pi + .10), bril=True, hoofd=(mix(.7, .0, n_), kn - .02, 0), lid=.3, arm=((1.7, -.35), (1.7, -.35)), mond=2. * Br_.mond("marmot", 24.4 + t)[0], adem=sin(t * 3)); e = M0 @ V((-1.75, -.08, 1.40)); kijkt(e, M0 @ V((1.05, -.06, mix(.90, 1.06, zs(seg(t, .9, 2.0))))), mix(50, 45, zs(seg(t, .9, 2.0))), None, 6., 0, t, .7)
    return go
# ---------------------------------------------------------------- g: evolutie
def lint(naam, C, z, br=.10):                               # gouden route in de sneeuw; groeit met setv(naam)
    d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; rows = []
    for k in np.linspace(-br, br, 5): X, Y = C[:, 0] - d[:, 1] * k, C[:, 1] + d[:, 0] * k; rows.append(np.stack([X, Y, [z(p, q) + .022 for p, q in zip(X, Y)]], 1))
    n = NT(naam); u, v = n.at("u"), n.at("v"); al = n.ma("MULTIPLY", n.n("MapRange", {0: n.ma("ABSOLUTE", v), 1: .30, 2: 1., 3: .97, 4: 0.}).outputs[0], n.n("MapRange", {0: n.ma("SUBTRACT", n.val(naam), u), 1: 0., 2: .5}).outputs[0]); n.done(n.n("MixShader", {0: al, 1: n.n("BsdfTransparent").outputs[0], 2: n.n("Emission", {0: lin("#FF9A10"), 1: 1.5}).outputs[0]}).outputs[0]); mesh("route", np.stack(rows, 1).reshape(-1, 3), quads(len(C), 5), n.m, u=np.repeat(s, 5), v=np.tile(np.linspace(-1, 1, 5), len(C))).visible_shadow = False; return s[-1]
def wg():
    buiten(118, 22, "#FFDDB0", 3.6, .085); r = np.random.default_rng(7); z = veld(); bos(r, BOS); A = Pop(tas=False); Mm = Marmot(); Te = telefoon(); q = np.linspace(0, 1, 90); L_ = lint("lroute", np.stack([-.62 - 3.6 * q, -.22 + .75 * np.sin(q * 3.6)], 1), z, .13); L2 = lint("lroute2", np.stack([-.2 + 13 * q, -.55 - 2.2 * np.sin(q * 5)], 1), z, .14); donker(); la = bpy.data.lights.new("glansl", "AREA"); la.size = .25; la.color = lin("#FFB52E")[:3]; lo = obj("glansl", la); mx, my = -.42, -.50; g = z(0, .28)
    def go(t):
        T0_ = 17.6 + t; du = zs(seg(t, .72, 1.15)); aan = zs(seg(t, 1.40, 1.62)); op = zs(seg(t, 2.55, 3.05)); zu = bol(t, .42, .20)
        Z0 = dict(hip=.17, voet=((.62, .20, .0), (.58, -.18, .0)), teen=(-.5, -.5), buk=.20, hoofd=(.0, .40, 0.), kijk=(0., .35), lid=.50, brauw=(-.004, .55), hand=((.24, .30, .04), (.24, -.30, .04)), mond=.02, breed=.7); Z1 = {**Z0, "hoofd": (-.70, .22, 0.), "kijk": (-.35, .25), "lid": .25, "brauw": (.01, .3)}; Z2 = {**Z0, "buk": .30, "hoofd": (-.70, .10, 0.), "kijk": (-.30, .30), "lid": .0, "brauw": (.035, .15), "breed": .7}; Z3 = dict(hip=.81, voet=((0., .17, 0.), (0., -.17, 0.)), buk=-.12, hoofd=(.35, -.18, 0.), kijk=(.2, 0.), lid=.22, brauw=(.0, -.4), hand=((-.02, .27, .06), (-.02, -.27, .06)), mond=.06, breed=1.45)
        m, b = Br_.mond("rood", T0_); H_ = reeks(t, (0, Z0), (.95, Z1, .22), (1.45, Z2, .16), (2.55, Z3, .50)); H_["mond"] = max(H_["mond"], m, .35 * aan * (1 - op)); A.zet(-.05 - .25 * (1 - op), .30, g - .03 * (1 - op) + .10 * sin(pi * op), pi, **H_)
        Mm.zet(T_(mx, my, z(mx, my) - .02) @ Rz(pi - .75), buk=.10 * zu, hoofd=(mix(-.1 + .55 * zs(seg(t, .0, .2)), -.40, du) + .85 * zs(seg(t, 2.75, 2.95)), .22 * zu - .12 * du, 0), lid=mix(.34, .85, zu) + .5 * knip(t, 1.9, 3.3), arm=((mix(1.1, 1.75, du), -.25),) * 2, mond=1.5 * Br_.mond("marmot", T0_)[0], adem=2.2 * zu); c = (Mm.H[0] + Mm.H[1]) / 2; M = T_(c.x, c.y, c.z + .035) @ Rz(-.42 - .10 * du) @ Ry(.16) @ Matrix.Scale(1.35, 4); [setattr(o, "matrix_world", M) for o in Te]; setv("scherm", .05 + 1.5 * aan); la.energy = (16 * aan + 8 * bol(t, 1.62, .12)); lo.matrix_world = M @ T_(-.10, .05, .05) @ Ry(pi / 2) @ Rx(-.5); setv("lroute", (L_ + 1) * zs(seg(t, 1.75, 2.5)) - .5); setv("lroute2", (L2 + 1) * seg(t, 2.0, 3.0) - .5)
        i = zs(seg(t, .5, 1.3)); u = zs(seg(t, 2.4, 3.1)); kijkt((-4.7, -.25, mix(.70, .55, u)), (mix(-.35, -.1, u), -.06, g + mix(.42, .74, u)), mix(92, mix(104, 92, u), i), None if u > .5 else 4.4, 3.5, 0, t)
    return go
# ---------------------------------------------------------------- h: prachtig
def wh():
    buiten(118, 22, "#FFDDB0", 4.0, .095); r = np.random.default_rng(8); z = veld(); bos(r, [(5 + r.uniform(0, 14), y, r.uniform(.9, 1.35)) for y in np.arange(-34, 34, 3.1)]); A = Pop(tas=True, ski=True); Mm = Marmot(); V0 = 9.2; Y = lambda t: 14 - V0 * t; bx = lambda y: .75 * np.sin(y / 2.9); q = np.arange(16, -40, -.15); lint("lroute", np.stack([bx(q), q], 1), z, .16); rn, sp = poef(3000, 33, .004, .022); donker()
    def go(t):
        y = Y(t); x = bx(y); dx = .75 / 2.9 * cos(y / 2.9); yaw = math.atan2(-1, -dx); kr = sin(y / 2.9); g = z(x, y); ln_ = .42 * kr; T0_ = 21.4 + t; setv("lroute", 100.); H_ = dict(hip=.60 + .03 * abs(cos(y / 2.9)), buk=.42, rol=-ln_ * .2, voet=((.06, .15, 0.), (-.06, -.15, 0.)), vyaw=(0., 0.), hoofd=(-.60, -.05, 0.), lid=.1, bneer=1., brauw=(.01, .0), hand=((.30, .42, .16), (.30, -.42, .16))); m, b = Br_.mond("rood", T0_); tr_ = zs(seg(t, 1.35, 1.6)); H_["hand"] = meng(dict(hand=H_["hand"]), dict(hand=((.05, .27, .04), (.05, -.27, .04))), tr_)["hand"]; A.zet(x, y, g + .02, yaw, **{**H_, "mond": max(m, .25), "breed": 1.45, "buk": mix(.42, .15, tr_), "hoofd": (-.75, mix(-.05, -.22, tr_), 0.)})
        Mm.zet(A.B @ T_(-.27, 0, .34) @ Rz(-.5) @ Ry(-.25), bril=True, hoofd=(-.75, -.05, .05 * sin(t * 14)), arm=((2.75 + .10 * sin(t * 13), .30), (2.75 + .10 * sin(t * 12), .30)), mond=.6); a = (rn[:, 0] + t * 1.9) % 1; k = abs(cos(y / 2.9)) * .5 + .4; ya = y + a * V0 * .42; W_ = np.stack([bx(ya) + (rn[:, 1] - .5) * .4 + np.sign(kr) * a * 1.2 * rn[:, 2], ya + (rn[:, 5] - .5) * .5 + .2, g + .03 + a * (1.4 * rn[:, 3]) * k * 1.6 - 1.5 * a * a], 1); W_[rn[:, 4] > k] = (0, 0, -900); sp(W_)
        yc = y + mix(-1.3, .35, zs(seg(t, .1, 2.6))); kijkt((-6.6, yc - .5, .80), (0, y - .10, g + mix(.66, .72, t / 3)), mix(80, 96, zs(seg(t, .2, 2.4))), None, 3.2, -.11, t, .8)
    return go
NU = Lu.NU; N.SHOTS = dict(wa=3., wb=3.2, wc=3.6, wd=3.4, we=2.2, wf=2.2, wg=3.8, wh=3., wi=3.6); N.FN = dict(wa=wa, wb=wb, wc=wc, wd=wd, we=we, wf=wf, wg=wg, wh=wh, wi=wi); N.MOVE = N.MOVE + ("pop", "geel", "groen", "marmot", "kaart", "bordje", "kist", "tel", "voorgrond")
if __name__ == "__main__": N.main()
