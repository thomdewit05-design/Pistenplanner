#!/usr/bin/env python3
"""Realistische POV-film (helmcamera) met de echte bergen van Zermatt als decor. Blender (Cycles), alleen code.

  ~/bl/v/bin/python tools/promo-real-data.py                             eerst: hoogte en satellietkleur ophalen
  ~/bl/v/bin/python tools/promo-real.py <map> stills r:1.0               proefbeelden; zelfde opdrachten als promo-night.py

Hoogte: Copernicus DEM GLO-30 (© DLR 2010-2014, © Airbus Defence and Space 2014-2018, geleverd door de EU en ESA), met zelf toegevoegde rotsdetails. Kleur: Copernicus Sentinel-2, 2023.
De piste zelf is verzonnen; alleen de bergen erachter zijn echt.
"""
import importlib.util, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("night", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-night.py")); N = importlib.util.module_from_spec(_s); _s.loader.exec_module(N)
globals().update({k: v for k, v in vars(N).items() if not k.startswith("__")})
from scipy.ndimage import median_filter
RC = os.path.expanduser("~/.cache/promo-real"); PEAK = np.array([396010., 5092330.]); AZ, DI = math.radians(62.), 4500.; SUN_A, SUN_E = math.radians(92), math.radians(25)        # standpunt: 4,5 km ten oostnoordoosten van de Matterhorn; zon links
SD = V((cos(SUN_A) * cos(SUN_E), sin(SUN_A) * cos(SUN_E), sin(SUN_E))); HAZE = ("#8FB4E8", 1 / 30000., 1.1); T_ = lambda x, y, z: Matrix.Translation((x, y, z))
ridged = lambda X, Y, s, o: sum((1 - 2 * np.abs(vnoise(X * 2 ** i, Y * 2 ** i, s + i) - .5)) ** 2 / 1.85 ** i for i in range(o)) / sum(1 / 1.85 ** i for i in range(o))
LENG = 420.; ds_ = .5; XS = np.arange(-40, LENG + 200, ds_)

# ---------------------------------------------------------------- het echte decor
def far():
    f = RC + "/decor5.npz"
    if not os.path.exists(f):
        d = np.load(RC + "/cop.npz"); h = d["h"]; x0, y0, x1, y1 = map(float, d["box"]); g = lambda E, N_, o=3: map_coordinates(h, [(y1 - N_) / 20 - .5, (E - x0) / 20 - .5], order=o, mode="nearest"); P = PEAK + DI * np.array([sin(AZ), cos(AZ)]); fx = (PEAK - P) / DI; fy = np.array([-fx[1], fx[0]]); o = {}
        for nm, xa, xb, ya, yb, st in (("dicht", 350, 7850, -4300, 4300, 7.), ("ver", 350, 17000, -11000, 11000, 34.)):
            X, Y = np.meshgrid(np.arange(xa, xb, st), np.arange(ya, yb, st), indexing="ij"); E, N_ = P[0] + fx[0] * X + fy[0] * Y, P[1] + fx[1] * X + fy[1] * Y; z = g(E, N_); 
            # de top: het hoogtemodel vlakt de spits af, dus hier een piramide met vier wanden (N, O, Z, W) tot 4478 m
            dE, dN = E - PEAK[0] + 70 * (fbm(X / 170, Y / 170, 61, 4) - .5), N_ - PEAK[1] + 70 * (fbm(X / 170, Y / 170, 67, 4) - .5); dE = np.sign(dE) * np.maximum(0, np.abs(dE) - 25); d_ = np.max([(dE * sin(math.radians(a)) + dN * cos(math.radians(a))) * w for a, w in ((8, 1.12), (98, 1.), (186, .95), (272, .92))], 0); py = 4478 - 1.02 * d_ - 150 * (1 - np.exp(-d_ / 130)); z = np.maximum(z, py) + 12 * np.exp(-np.abs(z - py) / 25)
            gx, gy = np.gradient(gaussian_filter(z, 60 / st), st); sl = np.hypot(gx, gy); k = np.clip((sl - .45) / .8, 0, 1.4); wx, wy = 90 * (fbm(X / 400, Y / 400, 5, 3) - .5), 90 * (fbm(X / 400, Y / 400, 9, 3) - .5)
            u = (X * gx + Y * gy) / (sl + .05); rid = ridged((X + wx) / 330, (Y + wy) / 330, 21, 7 if nm == "dicht" else 4); fin = ridged((X + wx) / 74, (Y + wy) / 74, 31, 4) if nm == "dicht" else .5; z = z + k * (85 * (rid - .42) + 26 * (fin - .45)); st_ = 34 + 10 * fbm(X / 900, Y / 900, 3); q = (z + 40 * fbm(X / 300, Y / 300, 77, 3)) / st_; fr = q - np.floor(q); z = z + k * st_ * .16 * (np.clip((fr - .35) / .5, 0, 1) - fr)        # gesteentelagen
            z = z + (1 - np.clip(k * 2, 0, 1)) * 5 * (fbm(X / 60, Y / 60, 41, 4) - .5); z = z - (X * X + Y * Y) / (2 * 7.3e6); pl = 2830 - 130 - .27 * X - .05 * np.abs(Y); ov = np.maximum(0, z - pl); z = z - (ov - 60 * (1 - np.exp(-ov / 60)) * .5) * np.clip((2700 - X) / 900, 0, 1); o[nm] = np.stack([X, Y, z], -1).astype(np.float32)
        o["z0"] = 2830.; sa = np.load(RC + "/ver.npz"); a0, b0, a1, b1 = map(float, sa["box"])
        for nm in ("dicht", "ver"): X, Y = o[nm][..., 0], o[nm][..., 1]; E, N_ = P[0] + fx[0] * X + fy[0] * Y, P[1] + fx[1] * X + fy[1] * Y; c = gaussian_filter(sa["c"].mean(2), 1.); w = sa["c"]; warm = gaussian_filter(w[..., 0] - w[..., 2], 1.5); i = [(b1 - N_) / 10 - .5, (E - a0) / 10 - .5]; o["l_" + nm] = map_coordinates(c, i, order=1, mode="nearest").astype(np.float32); o["w_" + nm] = map_coordinates(warm, i, order=1, mode="nearest").astype(np.float32)
        np.savez(f, **o)
    D = np.load(f); z0 = float(D["z0"]); n = NT("gebergte"); geo = n.n("NewGeometry"); nz = n.n("SeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]; po = geo.outputs["Position"]; a = n.n("TexNoise", {"Vector": po, "Scale": .021, "Detail": 9., "Roughness": .72}).outputs[0]; b = n.n("TexNoise", {"Vector": n.n("Mapping", {"Vector": po, "Scale": (.012, .012, .03)}).outputs[0], "Scale": 1., "Detail": 7., "Roughness": .7}).outputs[0]
    gu = n.n("TexNoise", {"Vector": n.n("Mapping", {"Vector": po, "Scale": (.022, .022, .0045)}).outputs[0], "Scale": 1., "Detail": 6., "Roughness": .62}).outputs[0]
    sn = n.n("MapRange", {0: n.ma("ADD", n.ma("ADD", n.ma("ADD", nz, n.ma("MULTIPLY", n.ma("SUBTRACT", gu, .5), .9)), n.ma("MULTIPLY", n.ma("SUBTRACT", a, .5), .75)), n.ma("MULTIPLY", n.at("lum"), .22)), 1: .60, 2: .69}).outputs[0]; rk = n.n("Mix", {0: n.n("MapRange", {0: b, 1: .35, 2: .68}).outputs[0], 6: lin("#3E3B3A"), 7: lin("#7C736B")}, data_type="RGBA").outputs[2]; c = n.n("Mix", {0: sn, 6: rk, 7: lin("#EEF3FA")}, data_type="RGBA").outputs[2]
    bu = n.n("Bump", {"Height": n.ma("ADD", a, b), "Strength": .9, "Distance": 9.}).outputs[0]; m = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .85, "Specular IOR Level": .2, "Normal": bu}).outputs[0], HAZE)
    for nm in ("dicht", "ver"):
        v = D[nm].copy(); s = v.shape[:2]; v[..., 2] -= z0; f = quads(*s); X, Y = v[..., 0].ravel(), v[..., 1].ravel()
        if nm == "ver": f = f[~((X[f] > 410) & (X[f] < 7770) & (np.abs(Y[f]) < 4200)).all(1)]
        mesh("decor-" + nm, v.reshape(-1, 3), f, m, lum=np.clip((D["l_" + nm] - 2500) / 9000, 0, 1) - .6)

# ---------------------------------------------------------------- de piste: verzonnen, boven de boomgrens
def line():
    ph = .20 * np.sin(XS / 58 + .4) * np.clip((XS + 20) / 40, 0, 1) + .06 * np.sin(XS / 23); sl = .25 + .07 * np.sin(XS / 34 + 1.) + .05 * np.sin(XS / 13.); T = np.stack([np.cumsum(np.cos(ph)) * ds_, np.cumsum(np.sin(ph)) * ds_, -np.cumsum(sl) * ds_], 1); i = np.argmin(np.abs(XS)); return T - T[i], ph
def slope():
    T, ph = line(); K = cKDTree(T[:, :2]); at = lambda s: np.array([np.interp(s, XS, T[:, i]) for i in range(3)]); hd = lambda s: float(np.interp(s, XS, ph)); gz = gaussian_filter(T[:, 2], 60)
    def field(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack([x.ravel(), y.ravel()], 1); d, i = K.query(q); s = XS[i]
        for _ in range(3): c_, s_ = np.interp(s, XS, T[:, 0]), np.interp(s, XS, T[:, 1]); p_ = np.interp(s, XS, ph); s = np.clip(s + (q[:, 0] - c_) * np.cos(p_) + (q[:, 1] - s_) * np.sin(p_), XS[0], XS[-1])
        c_, s_, p_ = np.interp(s, XS, T[:, 0]), np.interp(s, XS, T[:, 1]), np.interp(s, XS, ph); l = -(q[:, 0] - c_) * np.sin(p_) + (q[:, 1] - s_) * np.cos(p_); tz = np.interp(s, XS, T[:, 2]); gg = np.interp(s, XS, gz); a = np.abs(l); w = 13 + 3 * np.sin(s / 31); e = np.maximum(0, a - w); k = np.clip(e / 30, 0, 1); z = tz * (1 - k) + gg * k
        big = fbm(q[:, 0] / 46, q[:, 1] / 46, 3, 4) - .45; sm_ = fbm(q[:, 0] / 6.5, q[:, 1] / 6.5, 8, 4) - .5; dr = ridged(q[:, 0] / 9 + .35 * q[:, 1] / 9, q[:, 1] / 26, 14, 3) - .4                                       # duinen en windribbels naast de piste
        z = z + .30 * np.exp(-((a - w - .6) / .8) ** 2) + np.clip(e / 14, 0, 1) * (9 * big + 1.1 * sm_ + .35 * dr) + np.where(l > 0, .30 * np.minimum(e, 45) + .10 * e, -.20 * e - .0016 * e * e); z = z + .10 * (fbm(q[:, 0] / 5.5, q[:, 1] / 5.5, 5, 3) - .5) * np.clip(1 - e, 0, 1)
        return z.reshape(x.shape), l.reshape(x.shape), s.reshape(x.shape), e.reshape(x.shape)
    # sporen van andere skiërs: een kaart van 2,5 cm per punt, als reliëf op de sneeuw
    RS, RL = .05, .025; f = RC + "/sporen3.npy"; ns, nl = int((LENG + 60) / RS), int(36 / RL)
    if not os.path.exists(f):
        r = np.random.default_rng(5); H_ = np.zeros((ns, nl), np.float32); sx = np.arange(ns) * RS - 20
        for j in range(64):
            c0, A, L_, p0 = r.uniform(-12, 12), r.uniform(.8, 4.2), r.uniform(9, 26), r.uniform(0, 6); y = c0 + A * np.sin(sx / L_ * 2.2 + p0) + .8 * np.sin(sx / 41 + p0); dy = np.gradient(y, RS); ed = np.abs(np.gradient(dy, RS)); dep = r.uniform(.4, 1.) * np.clip(ed / (ed.max() + 1e-9) * 1.6, .12, 1)
            for off in (-.16, .16):
                for q in np.arange(-10, 11):
                    i = np.round((y + off * r.uniform(.95, 1.05) + q * RL + 18) / RL).astype(int); g = np.abs(q) * RL; ok = (i >= 0) & (i < nl); w_ = .055 + .10 * dep; p = np.where(g < w_ * .55, -.022 * dep, .016 * dep * np.exp(-((g - w_ * .8) / .03) ** 2)); H_[np.arange(ns)[ok], i[ok]] = np.where(np.abs(p[ok]) > np.abs(H_[np.arange(ns)[ok], i[ok]]) * .6, p[ok], H_[np.arange(ns)[ok], i[ok]])
        H_ = gaussian_filter(H_, (1.2, .7)); np.save(f, H_)
    H_ = np.load(f); im = bpy.data.images.new("sporen", nl, ns, float_buffer=True, is_data=True); px = np.ones((ns, nl, 4), np.float32); px[..., 0] = H_ * 10 + .5; px[..., 1] = np.clip(np.abs(gaussian_filter(H_, 1)) * 90, 0, 1); px[..., 2] = 0; im.pixels.foreach_set(px.ravel()); im.pack() if 0 else None
    n = NT("sneeuw"); geo = n.n("NewGeometry"); po = geo.outputs["Position"]; l, s, e = n.at("l"), n.at("s"), n.at("e"); on = n.n("MapRange", {0: e, 1: .5, 2: .0}).outputs[0]; tx = n.n("TexImage", {"Vector": n.n("CombineXYZ", {0: n.ma("DIVIDE", n.ma("ADD", l, 18.), 36.), 1: n.ma("DIVIDE", n.ma("ADD", s, 20.), LENG + 60)}).outputs[0]}, interpolation="Linear", extension="EXTEND"); tx.image = im; sc = n.n("SeparateColor", {0: tx.outputs[0]})
    wob = n.n("TexNoise", {"Vector": po, "Scale": 1.3, "Detail": 3.}).outputs[0]; wv = n.ma("SINE", n.ma("ADD", n.ma("MULTIPLY", l, 2 * pi / .055), n.ma("MULTIPLY", wob, 5.))); cor = n.ma("MULTIPLY", n.ma("MULTIPLY", wv, on), n.ma("SUBTRACT", 1., sc.outputs[1])); n1 = n.n("TexNoise", {"Vector": po, "Scale": 9., "Detail": 10., "Roughness": .68}).outputs[0]; n2 = n.n("TexNoise", {"Vector": po, "Scale": 90., "Detail": 4., "Roughness": .7}).outputs[0]
    hh = n.ma("ADD", n.ma("ADD", n.ma("MULTIPLY", cor, .0075), n.ma("MULTIPLY", n.ma("SUBTRACT", sc.outputs[0], .5), .16)), n.ma("ADD", n.ma("MULTIPLY", n1, n.ma("ADD", .035, n.ma("MULTIPLY", sc.outputs[1], .05))), n.ma("MULTIPLY", n2, .0035))); bu = n.n("Bump", {"Height": hh, "Strength": 1., "Distance": 1.}).outputs[0]
    vo = n.n("TexVoronoi", {"Vector": po, "Scale": 260.}); vc = n.n("SeparateColor", {0: vo.outputs["Color"]}); spn = n.n("VectorMath", {0: n.n("VectorMath", {0: vo.outputs["Color"], 1: (.5, .5, .5)}, operation="SUBTRACT").outputs[0], "Scale": 1.4}, operation="SCALE").outputs[0]; gl = n.n("VectorMath", {0: n.n("VectorMath", {0: bu, 1: spn}, operation="ADD").outputs[0]}, operation="NORMALIZE").outputs[0]; flake = n.n("BsdfGlossy", {"Color": (1, 1, 1, 1), "Roughness": .12, "Normal": gl}).outputs[0]
    base = n.n("BsdfPrincipled", {"Base Color": lin("#F0F4FA"), "Roughness": .62, "Specular IOR Level": .28, "Normal": bu}).outputs[0]; SN = n.done(n.n("MixShader", {0: n.ma("MULTIPLY", n.ma("GREATER_THAN", vc.outputs[0], .80), .16), 1: base, 2: flake}).outputs[0], HAZE)
    lo, hi = T.min(0), T.max(0)
    for nm, r0, r1, st, xa, xb in (("piste", 0, 17.5, .16, -12, LENG + 40), ("naast", 16.9, 80, .7, -30, LENG + 160), ("helling", 78, 700, 5., -60, LENG + 420)):
        x = np.arange(xa, xb, st); y = np.arange(lo[1] - r1, hi[1] + r1, st); X, Y = np.meshgrid(x, y, indexing="ij"); d = K.query(np.stack([X.ravel(), Y.ravel()], 1), distance_upper_bound=r1 + 3)[0]; fs = quads(*X.shape); dd = d[fs]; ok = (dd.min(1) >= r0) & (dd.max(1) < r1); fs = fs[ok]; us = np.unique(fs); rm = np.zeros(X.size, np.int64); rm[us] = np.arange(len(us)); Z, L, S_, E_ = field(X.ravel()[us], Y.ravel()[us]); mesh(nm, np.stack([X.ravel()[us], Y.ravel()[us], Z], 1), rm[fs], SN, l=L, s=S_, e=E_)
    # losse brokjes sneeuw op de piste
    r = np.random.default_rng(2); m = 26000; s = r.uniform(-8, LENG, m); l = r.uniform(-14, 14, m); c = np.stack([np.interp(s, XS, T[:, i]) for i in (0, 1)], 1); a = np.interp(s, XS, ph); x, y = c[:, 0] - np.sin(a) * l, c[:, 1] + np.cos(a) * l; z = field(x, y)[0]; v, f = lathe([(.001, -.8), (.7, -.5), (1, .1), (.6, .7), (.001, .9)], 7); v = v * (1 + .35 * np.sin(v[:, :1] * 5 + v[:, 1:2] * 7)); b = mesh("brok", v, f, SN, l=np.zeros(len(v)), s=np.zeros(len(v)), e=np.ones(len(v))); scatter("brokjes", b, np.stack([x, y, z], 1), .007 + .024 * r.random(m) ** 3.5, r.uniform(0, 6, m))
    return T, ph, at, hd, field

# ---------------------------------------------------------------- de skiër: handschoenen uit één stuk (gladde samenvoeging), mouwen met plooien, ski's
def sdf_mesh(prims, box_, st, k=.007, noise=None):
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b, st) for a, b in box_]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1); D_ = None
    for pts, rad in prims:
        dm = None
        for i in range(len(pts) - 1): a, b = np.array(pts[i]), np.array(pts[i + 1]); h = np.clip(((G - a) @ (b - a)) / ((b - a) @ (b - a) + 1e-12), 0, 1); d = np.linalg.norm(G - a - h[..., None] * (b - a), axis=-1) - (rad[i] * (1 - h) + rad[i + 1] * h); dm = d if dm is None else np.minimum(dm, d)
        D_ = dm if D_ is None else -np.logaddexp(-D_ / k, -dm / k) * k
    if noise is not None: D_ = D_ + noise(G)
    v, f, _, _ = marching_cubes(D_.astype(np.float32), 0, spacing=(st,) * 3); return v + [a[0] for a in box_], f[:, ::-1]
def fabric(name, col, sc, rough, st=.25, sheen=.3, dust=0.):
    n = NT(name); tc = n.n("TexCoord").outputs["Object"]; w1 = n.n("TexWave", {"Vector": tc, "Scale": sc}, wave_type="BANDS", bands_direction="X").outputs[1]; w2 = n.n("TexWave", {"Vector": tc, "Scale": sc}, wave_type="BANDS", bands_direction="Z").outputs[1]; ns = n.n("TexNoise", {"Vector": tc, "Scale": 60., "Detail": 6.}).outputs[0]; hs = n.n("HueSaturation", {"Value": n.ma("ADD", .85, n.ma("MULTIPLY", ns, .3)), "Color": lin(col)}).outputs[0]
    if dust: g = n.n("NewGeometry"); u = n.n("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]; d = n.n("TexNoise", {"Vector": tc, "Scale": 45., "Detail": 8., "Roughness": .75}).outputs[0]; hs = n.n("Mix", {0: n.n("MapRange", {0: n.ma("ADD", d, n.ma("MULTIPLY", u, .16)), 1: .72 - dust * .2, 2: .80 - dust * .2}).outputs[0], 6: hs, 7: lin("#EEF3FA")}, data_type="RGBA").outputs[2]
    return n.done(n.n("BsdfPrincipled", {"Base Color": hs, "Roughness": rough, "Sheen Weight": sheen, "Normal": n.n("Bump", {"Height": n.ma("ADD", n.ma("MAXIMUM", w1, w2), n.ma("MULTIPLY", ns, 1.2)), "Strength": st, "Distance": .002}).outputs[0]}).outputs[0])
def gear():
    leather = fabric("leer", "#17191D", 40., .42, .35, .1, .35); shell = fabric("stof", "#2C4A63", 260., .62, .22, .35, .15); cuffm = fabric("boord", "#22262C", 160., .7, .3, .3, .3); pal = fabric("palm", "#8A5A2E", 30., .5, .4, .1, .2)
    F = [([(.030, -.034, z), (.066, -.012, z - .002), (.070, .022, z - .004), (.044, .048, z - .005), (.006, .046, z - .004)], (.0175, .0185, .0175, .0165, .0145)) for z in (.049, .017, -.016, -.047)]; th = ([(-.018, -.036, .038), (.012, -.056, .066), (.046, -.042, .078), (.064, -.014, .076)], (.021, .020, .018, .0145)); pm = ([(-.030, -.026, -.034), (-.030, -.026, .034)], (.030, .031)); pm2 = ([(.004, -.036, -.040), (.004, -.036, .044)], (.024, .025)); wr = ([(-.038, -.018, 0), (-.062, -.012, 0)], (.034, .033))
    wrk = lambda G: .0005 * np.sin(G[..., 0] * 260 + 9 * np.sin(G[..., 2] * 40)) + .0016 * (vnoise(G[..., 0] * 60, G[..., 2] * 60 + G[..., 1] * 45, 4) - .5)
    v, f = sdf_mesh(F + [th, pm, pm2, wr], ((-.15, .11), (-.10, .085), (-.095, .115)), .0022, .0052, wrk); hands = []
    for i in range(2): hands.append(mesh("hand", v, f, leather))
    def sleeve():                                           # onderarm langs +z vanaf de pols, met plooien
        t = np.linspace(0, 1, 90); a = np.linspace(0, tau, 73)[:-1]; R = np.interp(t, [0, .05, .25, .6, 1], [.056, .062, .069, .080, .094]); X = np.zeros((90, 72, 3)); fold = .008 * np.sin(t[:, None] * 46 + 2.2 * np.sin(a[None] * 2 + t[:, None] * 6) + 1.3 * np.cos(a[None])) * np.clip(t[:, None] * 6, 0, 1) * (.35 + .65 * fbm(a[None] * 1.2 + 3, t[:, None] * 5, 6, 3)) * 1.3 + .006 * (fbm(np.cos(a)[None] * 2 + 5, t[:, None] * 9 + np.sin(a)[None] * 2, 9, 3) - .5); r_ = R[:, None] + fold; X[..., 0], X[..., 1], X[..., 2] = np.cos(a) * r_, np.sin(a) * r_, (.105 + .52 * t)[:, None]
        i = np.arange(89)[:, None] * 72; j = np.arange(72)[None]; j2 = (j + 1) % 72; return X.reshape(-1, 3), np.stack([i + j, i + j2, i + 72 + j2, i + 72 + j], -1).reshape(-1, 4)
    sv = sleeve(); arms = [mesh("arm", *sv, shell) for _ in "ab"]; cufs = [mesh("cuff", *lathe([(.001, .012), (.034, .016), (.043, .03), (.047, .05), (.055, .07), (.064, .10), (.0665, .125), (.0655, .135), (.050, .139)], 48), cuffm) for _ in "ab"]
    grip, alu = flat("greep", "#101214", .5), flat("alu", "#2A2E35", .28, 0., None, .6); pol = []
    for _ in "ab": o = mesh("stok", *lathe([(.0085, -.06), (.0075, -.3), (.0055, -1.0), (.001, -1.06)], 14), alu); mesh("stokg", *lathe([(.001, .092), (.015, .089), (.018, .080), (.0145, .066), (.0150, .02), (.0140, -.06), (.0085, -.066)], 18), grip, o); mesh("stokt", *lathe([(.006, -.965), (.044, -.975), (.046, -.980), (.006, -.985)], 20), grip, o); pol.append(o)
    u = np.linspace(-.82, 1.0, 90); hw = .5 * np.interp(u, [-.82, -.7, 0, .72, .84, .93, .98, 1.0], [.105, .116, .078, .122, .118, .090, .050, .012]); zc = .30 * np.maximum(0, u - .66) ** 1.7 * 1.9 + .05 * np.maximum(0, -u - .72); cr = np.linspace(-1, 1, 11); top = np.stack([np.stack([u, hw * q, zc + .014 + .004 * (1 - q * q)], 1) for q in cr], 1); bot = np.stack([np.stack([u, hw * q, zc], 1) for q in cr[::-1]], 1); W_ = np.concatenate([top, bot], 1); i = np.arange(89)[:, None] * 22; j = np.arange(22)[None]; j2 = (j + 1) % 22; fs = np.stack([i + j, i + 22 + j, i + 22 + j2, i + j2], -1).reshape(-1, 4)
    n = NT("skibovenkant"); uu, vv = n.at("u"), n.at("v"); d = n.ma("FRACT", n.ma("ADD", n.ma("MULTIPLY", uu, 1.55), n.ma("MULTIPLY", n.ma("ABSOLUTE", vv), .16))); st1 = n.ma("MULTIPLY", n.ma("GREATER_THAN", d, .55), n.ma("LESS_THAN", d, .66)); ed = n.ma("GREATER_THAN", n.ma("ABSOLUTE", vv), .90); po = n.n("TexCoord").outputs["Object"]; sn = n.n("TexNoise", {"Vector": po, "Scale": 26., "Detail": 9., "Roughness": .78}).outputs[0]; c = n.n("Mix", {0: st1, 6: lin("#14171C"), 7: lin("#F0A21E")}, data_type="RGBA").outputs[2]; c = n.n("Mix", {0: ed, 6: c, 7: lin("#9AA3AE")}, data_type="RGBA").outputs[2]; f_ = n.n("MapRange", {0: sn, 1: .55, 2: .62}).outputs[0]; c = n.n("Mix", {0: n.ma("MULTIPLY", f_, .92), 6: c, 7: lin("#F2F6FB")}, data_type="RGBA").outputs[2]; m = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": n.ma("ADD", .22, n.ma("MULTIPLY", f_, .55)), "Coat Weight": .35, "Normal": n.n("Bump", {"Height": f_, "Strength": .5, "Distance": .004}).outputs[0]}).outputs[0]); va = np.concatenate([cr, cr[::-1]]); ski = [mesh("ski", W_.reshape(-1, 3), fs, m, u=np.repeat(u, 22), v=np.tile(va, 90)) for _ in "ab"]
    return ski, hands, arms, cufs, pol
def camset(M, lens): CAM.matrix_world = M @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); CAM.data.lens = lens
def sky():
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; q = t.nodes.new("ShaderNodeTexSky"); q.sky_type = "MULTIPLE_SCATTERING"; q.sun_disc = False; q.sun_elevation = SUN_E; q.sun_rotation = pi / 2 - SUN_A; q.altitude = 2800; b = next(x for x in t.nodes if x.type == "BACKGROUND"); t.links.new(q.outputs[0], b.inputs[0]); b.inputs[1].default_value = .085; return sun(tuple(-SD), 3.1, "#FFF0DC", .53)

def r0():
    sky(); far(); T, ph, at, hd, field = slope(); ski, hands, arms, cufs, pol = gear(); CAM.data.clip_end = 60000; CAM.data.clip_start = .03; wig = lambda s: 2.6 * sin(s / 11.5 + .5); ht = lambda s: hd(s) + math.atan2(2.6 / 11.5 * cos(s / 11.5 + .5), 1)
    def xy(s): c = at(s); h = hd(s); return c[0] - sin(h) * wig(s), c[1] + cos(h) * wig(s)
    zz = lambda x, y: float(field(np.array([x]), np.array([y]))[0][0])
    def go(t):
        s = 8 + 15 * t; x, y = xy(s); z = zz(x, y); a, b = xy(s + .8), xy(s - .8); sl = math.atan2(zz(*a) - zz(*b), 1.6); cv = (ht(s + 1.5) - ht(s - 1.5)) / 3; bank = cl(-cv * 15 * 15 / 9.8 * -.75, -.62, .62); B = T_(x, y, z) @ Rz(ht(s)) @ Ry(-sl); BK = B @ Rx(-bank)
        for i, o in enumerate(ski): q = 1 - 2 * i; fo = .42 + .05 * q * np.sign(bank); us_ = np.linspace(-.7, .7, 9); W0 = [B @ V((fo + u, q * .17, 0)) for u in us_]; zs = field(np.array([w.x for w in W0]), np.array([w.y for w in W0]))[0]; k_, c_ = np.polyfit(us_, zs, 1); c_ += max(0, float((zs - k_ * us_ - c_).max()) - .008); W1 = B @ V((fo, q * .17, 0)); o.matrix_world = T_(W1.x, W1.y, c_) @ Rz(ht(s) - q * .012) @ Ry(-math.atan(k_)) @ Rx(-bank * .95) @ T_(0, 0, .004 + abs(sin(bank)) * .045)
        eye = (BK @ T_(-.02, 0, 1.52)).translation; s2 = s + 13; g = at(s2); d = V((g[0], g[1], zz(g[0], g[1]) + .9)) - eye; ya = math.atan2(d.y, d.x); pit = math.atan2(d.z, math.hypot(d.x, d.y)); camset(Matrix.Translation(eye) @ Rz(ya * .55 + ht(s) * .45) @ Ry(-(pit * .55 - .13)) @ Rx(-bank * .62), 16.5)
        for i in range(2):
            q = 1 - 2 * i; sw = .05 * sin(t * 4.4 + i * pi); H_ = BK @ T_(.50 + sw, q * .33, 1.00 + .04 * sin(t * 4.4 + i * pi + 1)); el = (BK @ V((.02, q * .42, .98))) - H_.translation; k = H_ @ Rx(q * .16) @ Ry(.85); pol[i].matrix_world = k; X_ = -el.normalized(); Z_ = (k.to_3x3() @ V((0, 0, 1))).normalized(); Y_ = Z_.cross(X_).normalized(); X_ = Y_.cross(Z_); hands[i].matrix_world = T_(*H_.translation) @ Matrix((X_, Y_ * -q, Z_)).transposed().to_4x4(); wr = hands[i].matrix_world @ V((-.035, -.015, 0)); e2 = (BK @ V((-.02, q * .44, .97))) - wr; arms[i].matrix_world = cufs[i].matrix_world = T_(*wr) @ e2.to_track_quat("Z", "Y").to_matrix().to_4x4()
    return go
N.SHOTS = dict(r=6.); N.FN = dict(r=r0); N.S.cycles.max_bounces = 4; N.S.cycles.diffuse_bounces = 3
if __name__ == "__main__": N.main()
