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
LIP, FLY = 198.8, 13.5; LENG = 420.; ds_ = .5; XS = np.arange(-40, LENG + 800, ds_)

# ---------------------------------------------------------------- het echte decor
def far():
    f = RC + "/decor9.npz"
    if not os.path.exists(f):
        d = np.load(RC + "/cop.npz"); h = d["h"]; x0, y0, x1, y1 = map(float, d["box"]); g = lambda E, N_, o=3: map_coordinates(h, [(y1 - N_) / 20 - .5, (E - x0) / 20 - .5], order=o, mode="nearest"); P = PEAK + DI * np.array([sin(AZ), cos(AZ)]); fx = (PEAK - P) / DI; fy = np.array([-fx[1], fx[0]]); o = {}
        for nm, xa, xb, ya, yb, st in (("dicht", 350, 7850, -4300, 4300, 7.), ("ver", 350, 20000, -21000, 17000, 44.)):
            X, Y = np.meshgrid(np.arange(xa, xb, st), np.arange(ya, yb, st), indexing="ij"); E, N_ = P[0] + fx[0] * X + fy[0] * Y, P[1] + fx[1] * X + fy[1] * Y; z = g(E, N_); 
            # de top: het hoogtemodel vlakt de spits af, dus hier een piramide met vier wanden (N, O, Z, W) tot 4478 m
            dE, dN = E - PEAK[0] + 230 * (fbm(X / 330, Y / 330, 61, 6) - .5), N_ - PEAK[1] + 230 * (fbm(X / 330, Y / 330, 67, 6) - .5); dE = np.sign(dE) * np.maximum(0, np.abs(dE) - 25); d_ = np.max([(dE * sin(math.radians(a)) + dN * cos(math.radians(a))) * w for a, w in ((2, 1.16), (92, 1.06), (184, .98), (268, .86))], 0); py = 4478 - 1.22 * d_ - 60 * (1 - np.exp(-d_ / 60)) + .00028 * np.minimum(d_, 1100) ** 2; z = np.maximum(z, py) + 12 * np.exp(-np.abs(z - py) / 25)
            gx, gy = np.gradient(gaussian_filter(z, 60 / st), st); sl = np.hypot(gx, gy); k = np.clip((sl - .45) / .8, 0, 1.4); wx, wy = 90 * (fbm(X / 400, Y / 400, 5, 3) - .5), 90 * (fbm(X / 400, Y / 400, 9, 3) - .5)
            u = (X * gx + Y * gy) / (sl + .05); rid = ridged((X + wx) / 330, (Y + wy) / 330, 21, 7 if nm == "dicht" else 4); fin = ridged((X + wx) / 74, (Y + wy) / 74, 31, 4) if nm == "dicht" else .5; z = z + k * (85 * (rid - .42) + 26 * (fin - .45)); st_ = 34 + 10 * fbm(X / 900, Y / 900, 3); q = (z + 40 * fbm(X / 300, Y / 300, 77, 3)) / st_; fr = q - np.floor(q); z = z + k * st_ * .16 * (np.clip((fr - .35) / .5, 0, 1) - fr)        # gesteentelagen
            z = z + (1 - np.clip(k * 2, 0, 1)) * 5 * (fbm(X / 60, Y / 60, 41, 4) - .5); z = z - (X * X + Y * Y) / (2 * 7.3e6); pl = 2830 - 130 - .27 * X - .05 * np.abs(Y); ov = np.maximum(0, z - pl); z = z - (ov - 60 * (1 - np.exp(-ov / 60)) * .5) * np.clip((2700 - X) / 900, 0, 1); o[nm] = np.stack([X, Y, z], -1).astype(np.float32)
        o["z0"] = 2830.; sa = np.load(RC + "/ver.npz"); a0, b0, a1, b1 = map(float, sa["box"])
        for nm in ("dicht", "ver"): X, Y = o[nm][..., 0], o[nm][..., 1]; E, N_ = P[0] + fx[0] * X + fy[0] * Y, P[1] + fx[1] * X + fy[1] * Y; c = gaussian_filter(sa["c"].mean(2), 1.); w = sa["c"]; warm = gaussian_filter(w[..., 0] - w[..., 2], 1.5); i = [(b1 - N_) / 10 - .5, (E - a0) / 10 - .5]; o["l_" + nm] = map_coordinates(c, i, order=1, mode="nearest").astype(np.float32); o["w_" + nm] = map_coordinates(warm, i, order=1, mode="nearest").astype(np.float32)
        np.savez(f, **o)
    D = np.load(f); z0 = float(D["z0"]); n = NT("gebergte"); geo = n.n("NewGeometry"); nz = n.n("SeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]; po = geo.outputs["Position"]; a = n.n("TexNoise", {"Vector": po, "Scale": .0085, "Detail": 11., "Roughness": .66}).outputs[0]; b = n.n("TexNoise", {"Vector": n.n("Mapping", {"Vector": po, "Scale": (.012, .012, .03)}).outputs[0], "Scale": 1., "Detail": 7., "Roughness": .7}).outputs[0]
    gu = n.n("TexNoise", {"Vector": n.n("Mapping", {"Vector": po, "Scale": (.022, .022, .0045)}).outputs[0], "Scale": 1., "Detail": 6., "Roughness": .62}).outputs[0]
    sn = n.n("MapRange", {0: n.ma("ADD", n.ma("ADD", n.ma("ADD", nz, n.ma("MULTIPLY", n.ma("SUBTRACT", gu, .5), .9)), n.ma("MULTIPLY", n.ma("SUBTRACT", a, .5), .75)), n.ma("MULTIPLY", n.at("lum"), .22)), 1: .60, 2: .69}).outputs[0]; rk = n.n("Mix", {0: n.n("MapRange", {0: b, 1: .35, 2: .68}).outputs[0], 6: lin("#3E3B3A"), 7: lin("#7C736B")}, data_type="RGBA").outputs[2]; c = n.n("Mix", {0: sn, 6: rk, 7: lin("#EEF3FA")}, data_type="RGBA").outputs[2]
    bu = n.n("Bump", {"Height": n.ma("ADD", a, b), "Strength": .9, "Distance": 9.}).outputs[0]; m = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .85, "Specular IOR Level": .2, "Normal": bu}).outputs[0], HAZE)
    for nm in ("dicht", "ver"):
        v = D[nm].copy(); s = v.shape[:2]; v[..., 2] -= z0; f = quads(*s); X, Y = v[..., 0].ravel(), v[..., 1].ravel()
        if nm == "ver": f = f[~((X[f] > 410) & (X[f] < 7770) & (np.abs(Y[f]) < 4200)).all(1)]
        mesh("decor-" + nm, v.reshape(-1, 3), f, m, lum=np.clip((D["l_" + nm] - 2500) / 9000, 0, 1) - .6)

# ---------------------------------------------------------------- de piste: verzonnen, boven de boomgrens
def bult(s): d = np.asarray(s, float) - LIP; return .95 * np.where(d < 0, np.exp(-(d / 6.5) ** 2), np.exp(-(d / 3.6) ** 2))          # richel waar je even loskomt
def lucht(s): u = (s - LIP) / FLY; return max(0., .95 * (1 - u) + .95 * 4 * u * (1 - u) - float(bult(s))) if 0 < u < 1 else 0.
def line():
    ph = .20 * np.sin(XS / 58 + .4) * np.clip((XS + 20) / 40, 0, 1) + .06 * np.sin(XS / 23); sl = .25 + .07 * np.sin(XS / 34 + 1.) + .05 * np.sin(XS / 13.); T = np.stack([np.cumsum(np.cos(ph)) * ds_, np.cumsum(np.sin(ph)) * ds_, -np.cumsum(sl) * ds_], 1); i = np.argmin(np.abs(XS)); T = T - T[i]; T[:, 2] += bult(XS); return T, ph
FK = 83.; LINKS = (.30, .10)                                  # LINKS: hoe de helling links van de piste oploopt
def crumbs(P, R_, r):                                       # veel losse brokjes sneeuw als één mesh (acht vlakken per stuk): scheelt per beeld veel tijd
    o = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); a = r.uniform(0, 6, len(P)); c, s_ = np.cos(a), np.sin(a); q = o[None] * r.uniform(.6, 1.3, (len(P), 6, 1)); q = np.stack([q[..., 0] * c[:, None] - q[..., 1] * s_[:, None], q[..., 0] * s_[:, None] + q[..., 1] * c[:, None], q[..., 2]], -1) * np.asarray(R_)[:, None, None]; return (P[:, None] + q).reshape(-1, 3), (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3)
def snow():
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
    return SN
def slope():
    T, ph = line(); K = cKDTree(T[:, :2]); at = lambda s: np.array([np.interp(s, XS, T[:, i]) for i in range(3)]); hd = lambda s: float(np.interp(s, XS, ph)); gz = gaussian_filter(T[:, 2], 60)
    b0 = at(FK); h0 = hd(FK); SB = np.arange(0, 260, ds_); pb = h0 - .62 * (1 - np.exp(-SB / 26)); sb = .27 + .2 * np.clip((SB - 20) / 50, 0, 1); TB = b0 + np.stack([np.cumsum(np.cos(pb)) * ds_, np.cumsum(np.sin(pb)) * ds_, -np.cumsum(sb) * ds_], 1); KB = cKDTree(TB[:, :2])
    def proj(q, K_, S_, T_a, p_a):
        d, i = K_.query(q); s = S_[i]
        for _ in range(3): c_, s_, p_ = (np.interp(s, S_, a) for a in (T_a[:, 0], T_a[:, 1], p_a)); s = np.clip(s + (q[:, 0] - c_) * np.cos(p_) + (q[:, 1] - s_) * np.sin(p_), S_[0], S_[-1])
        c_, s_, p_ = (np.interp(s, S_, a) for a in (T_a[:, 0], T_a[:, 1], p_a)); return s, -(q[:, 0] - c_) * np.sin(p_) + (q[:, 1] - s_) * np.cos(p_), np.hypot(q[:, 0] - c_, q[:, 1] - s_)
    sm, lm, _ = proj(TB[:, :2], K, XS, T, ph); TB[:, 2] = gaussian_filter(np.interp(sm, XS, T[:, 2]) - .20 * np.maximum(0, np.abs(lm) - 20) - .06 * np.maximum(0, SB - 40), 6)          # de zijpiste begint gelijk met de hoofdpiste en zakt daarna weg
    WD = lambda s: 12.5 + 2.5 * np.sin(s / 31)
    def field(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack([x.ravel(), y.ravel()], 1); s, l, a = proj(q, K, XS, T, ph); e = np.maximum(0, a - WD(s)); tz = np.interp(s, XS, T[:, 2]); gg = np.interp(s, XS, gz)
        s2, l2, a2 = proj(q, KB, SB, TB, pb); e2 = np.maximum(0, a2 - 9.5) + 60 * (s2 <= 0); w1, w2 = 1 / (e + .6) ** 2, 1 / (e2 + .6) ** 2 * np.clip(s2 / 25, 0, 1); zc = (tz * w1 + np.interp(s2, SB, TB[:, 2]) * w2) / (w1 + w2); side = np.where(e2 < e, -1, l); m = e2 < e; s, l, a = np.where(m, s2 + FK, s), np.where(m, l2, l), np.where(m, a2, a); e = np.minimum(e, e2); w = np.where(m, 9.5, WD(s))
        k = np.clip(e / 30, 0, 1); z = zc * (1 - k) + np.minimum(gg, zc + 30) * k; big = fbm(q[:, 0] / 46, q[:, 1] / 46, 3, 4) - .45; sm_ = fbm(q[:, 0] / 6.5, q[:, 1] / 6.5, 8, 4) - .5; dr = ridged(q[:, 0] / 9 + .35 * q[:, 1] / 9, q[:, 1] / 26, 14, 3) - .4       # duinen en windribbels naast de piste
        z = z + .30 * np.exp(-((e - .6) / .8) ** 2) * (e > 0) * np.clip(e / .4, 0, 1) + np.clip(e / 14, 0, 1) * (9 * big + 1.1 * sm_ + .35 * dr) + np.where(side > 0, LINKS[0] * np.minimum(e, 45) + LINKS[1] * e, -.20 * e - .0016 * e * e) + .10 * (fbm(q[:, 0] / 5.5, q[:, 1] / 5.5, 5, 3) - .5) * np.clip(1 - e, 0, 1)
        return z.reshape(x.shape), l.reshape(x.shape), s.reshape(x.shape), e.reshape(x.shape)
    SN = snow()
    lo, hi = T.min(0), T.max(0)
    for nm, r0, r1, st, xa, xb in (("piste", 0, 17.5, .16, -12, LENG + 40), ("naast", 16.9, 80, .7, -30, LENG + 160), ("helling", 62, 700, 5., -60, LENG + 420)):
        x = np.arange(xa, xb, st); y = np.arange(lo[1] - r1, hi[1] + r1, st); X, Y = np.meshgrid(x, y, indexing="ij"); d = K.query(np.stack([X.ravel(), Y.ravel()], 1), distance_upper_bound=r1 + 3)[0]; fs = quads(*X.shape); dd = d[fs]; ok = (dd.min(1) >= r0) & (dd.max(1) < r1); fs = fs[ok]; us = np.unique(fs); rm = np.zeros(X.size, np.int64); rm[us] = np.arange(len(us)); Z, L, S_, E_ = field(X.ravel()[us], Y.ravel()[us]); Z = Z - (1.2 * np.clip((82 - d[us]) / 8, 0, 1) if nm == "helling" else 0); mesh(nm, np.stack([X.ravel()[us], Y.ravel()[us], Z], 1), rm[fs], SN, l=L, s=S_, e=E_)
    # losse brokjes sneeuw op de piste
    r = np.random.default_rng(2); m = 26000; s = r.uniform(-8, LENG, m); l = r.uniform(-14, 14, m); c = np.stack([np.interp(s, XS, T[:, i]) for i in (0, 1)], 1); a = np.interp(s, XS, ph); x, y = c[:, 0] - np.sin(a) * l, c[:, 1] + np.cos(a) * l; z = field(x, y)[0]; v, f = crumbs(np.stack([x, y, z], 1), .007 + .024 * r.random(m) ** 3.5, r); mesh("brokjes", v, f, SN, l=np.zeros(len(v)), s=np.zeros(len(v)), e=np.ones(len(v)))
    return T, ph, at, hd, field, WD, (TB, pb, SB)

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
    if dust: g = n.n("NewGeometry"); u = n.n("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]; d = n.n("TexNoise", {"Vector": tc, "Scale": 45., "Detail": 8., "Roughness": .75}).outputs[0]; hs = n.n("Mix", {0: n.n("MapRange", {0: n.ma("ADD", d, n.ma("MULTIPLY", u, .16)), 1: .80 - dust * .2, 2: .86 - dust * .2}).outputs[0], 6: hs, 7: lin("#EEF3FA")}, data_type="RGBA").outputs[2]
    return n.done(n.n("BsdfPrincipled", {"Base Color": hs, "Roughness": rough, "Sheen Weight": sheen, "Normal": n.n("Bump", {"Height": n.ma("ADD", n.ma("MAXIMUM", w1, w2), n.ma("MULTIPLY", ns, 1.2)), "Strength": st, "Distance": .002}).outputs[0]}).outputs[0])
def gear():
    leather = fabric("leer", "#1A1C20", 40., .62, .35, .1, .35); shell = fabric("stof", "#2C4A63", 260., .62, .22, .35, .15); cuffm = fabric("boord", "#22262C", 160., .7, .3, .3, .3); pal = fabric("palm", "#8A5A2E", 30., .5, .4, .1, .2)
    F = [([(.030, -.034, z), (.066, -.012, z - .002), (.070, .022, z - .004), (.044, .048, z - .005), (.006, .046, z - .004)], (.0175, .0185, .0175, .0165, .0145)) for z in (.049, .017, -.016, -.047)]; th = ([(-.018, -.036, .038), (.012, -.056, .066), (.046, -.042, .078), (.064, -.014, .076)], (.021, .020, .018, .0145)); pm = ([(-.030, -.026, -.034), (-.030, -.026, .034)], (.030, .031)); pm2 = ([(.004, -.036, -.040), (.004, -.036, .044)], (.024, .025)); wr = ([(-.038, -.018, 0), (-.062, -.012, 0)], (.034, .033))
    wrk = lambda G: .0005 * np.sin(G[..., 0] * 260 + 9 * np.sin(G[..., 2] * 40)) + .0016 * (vnoise(G[..., 0] * 60, G[..., 2] * 60 + G[..., 1] * 45, 4) - .5)
    v, f = sdf_mesh(F + [th, pm, pm2, wr], ((-.15, .11), (-.10, .085), (-.095, .115)), .0022, .0052, wrk); hands = []
    for i in range(2): hands.append(mesh("hand", v, f, leather))
    def sleeve():                                           # onderarm langs +z vanaf de pols, met plooien
        t = np.linspace(0, 1, 90); a = np.linspace(0, tau, 73)[:-1]; R = np.interp(t, [0, .05, .25, .6, 1], [.056, .062, .069, .080, .094]); X = np.zeros((90, 72, 3)); fold = .0042 * np.sin(t[:, None] * 74 + 2.2 * np.sin(a[None] * 2 + t[:, None] * 6) + 1.3 * np.cos(a[None])) * np.clip(t[:, None] * 6, 0, 1) * (.35 + .65 * fbm(a[None] * 1.2 + 3, t[:, None] * 5, 6, 3)) * 1.3 + .013 * (fbm(np.cos(a)[None] * 2 + 5, t[:, None] * 13 + np.sin(a)[None] * 2, 9, 3) - .5); r_ = R[:, None] + fold; X[..., 0], X[..., 1], X[..., 2] = np.cos(a) * r_, np.sin(a) * r_, (.105 + .52 * t)[:, None]
        i = np.arange(89)[:, None] * 72; j = np.arange(72)[None]; j2 = (j + 1) % 72; return X.reshape(-1, 3), np.stack([i + j, i + j2, i + 72 + j2, i + 72 + j], -1).reshape(-1, 4)
    sv = sleeve(); arms = [mesh("arm", *sv, shell) for _ in "ab"]; cufs = [mesh("cuff", *lathe([(.001, .012), (.034, .016), (.043, .03), (.047, .05), (.055, .07), (.064, .10), (.0665, .125), (.0655, .135), (.050, .139)], 48), cuffm) for _ in "ab"]
    grip, alu = flat("greep", "#101214", .5), flat("alu", "#2A2E35", .28, 0., None, .6); pol = []
    for _ in "ab": o = mesh("stok", *lathe([(.0085, -.06), (.0075, -.3), (.0055, -1.0), (.001, -1.06)], 14), alu); mesh("stokg", *lathe([(.001, .092), (.015, .089), (.018, .080), (.0145, .066), (.0150, .02), (.0140, -.06), (.0085, -.066)], 18), grip, o); mesh("stokt", *lathe([(.006, -.965), (.044, -.975), (.046, -.980), (.006, -.985)], 20), grip, o); pol.append(o)
    u = np.linspace(-.82, 1.0, 90); hw = .5 * np.interp(u, [-.82, -.7, 0, .72, .84, .93, .98, 1.0], [.105, .116, .078, .122, .118, .090, .050, .012]); zc = .30 * np.maximum(0, u - .66) ** 1.7 * 1.9 + .05 * np.maximum(0, -u - .72); cr = np.linspace(-1, 1, 11); top = np.stack([np.stack([u, hw * q, zc + .014 + .004 * (1 - q * q)], 1) for q in cr], 1); bot = np.stack([np.stack([u, hw * q, zc], 1) for q in cr[::-1]], 1); W_ = np.concatenate([top, bot], 1); i = np.arange(89)[:, None] * 22; j = np.arange(22)[None]; j2 = (j + 1) % 22; fs = np.stack([i + j, i + 22 + j, i + 22 + j2, i + j2], -1).reshape(-1, 4)
    n = NT("skibovenkant"); uu, vv = n.at("u"), n.at("v"); d = n.ma("FRACT", n.ma("ADD", n.ma("MULTIPLY", uu, 1.55), n.ma("MULTIPLY", n.ma("ABSOLUTE", vv), .16))); st1 = n.ma("MULTIPLY", n.ma("GREATER_THAN", d, .55), n.ma("LESS_THAN", d, .66)); ed = n.ma("GREATER_THAN", n.ma("ABSOLUTE", vv), .90); po = n.n("TexCoord").outputs["Object"]; sn = n.n("TexNoise", {"Vector": po, "Scale": 26., "Detail": 9., "Roughness": .78}).outputs[0]; c = n.n("Mix", {0: st1, 6: lin("#14171C"), 7: lin("#F0A21E")}, data_type="RGBA").outputs[2]; c = n.n("Mix", {0: ed, 6: c, 7: lin("#9AA3AE")}, data_type="RGBA").outputs[2]; f_ = n.n("MapRange", {0: sn, 1: .59, 2: .66}).outputs[0]; c = n.n("Mix", {0: n.ma("MULTIPLY", f_, .92), 6: c, 7: lin("#F2F6FB")}, data_type="RGBA").outputs[2]; m = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": n.ma("ADD", .22, n.ma("MULTIPLY", f_, .55)), "Coat Weight": .35, "Normal": n.n("Bump", {"Height": f_, "Strength": .5, "Distance": .004}).outputs[0]}).outputs[0]); va = np.concatenate([cr, cr[::-1]]); ski = [mesh("ski", W_.reshape(-1, 3), fs, m, u=np.repeat(u, 22), v=np.tile(va, 90)) for _ in "ab"]
    return ski, hands, arms, cufs, pol
def camset(M, lens): CAM.matrix_world = M @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); CAM.data.lens = lens
def sky():
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; q = t.nodes.new("ShaderNodeTexSky"); q.sky_type = "MULTIPLE_SCATTERING"; q.sun_disc = False; q.sun_elevation = SUN_E; q.sun_rotation = pi / 2 - SUN_A; q.altitude = 2800; b = next(x for x in t.nodes if x.type == "BACKGROUND"); t.links.new(q.outputs[0], b.inputs[0]); b.inputs[1].default_value = .085
    n = t.nodes; g = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.1, 3.4, 9.); mp.inputs["Rotation"].default_value = (0, .06, .5); ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.5; ns.inputs["Detail"].default_value = 9.; ns.inputs["Roughness"].default_value = .62; ns.inputs["Distortion"].default_value = .7; mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .85; mr.inputs[4].default_value = .55; mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (9.5, 10., 10.8, 1)       # dunne sluierwolken
    t.links.new(g.outputs["Generated"], mp.inputs[0]); t.links.new(mp.outputs[0], ns.inputs["Vector"]); t.links.new(ns.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], mx.inputs[0]); t.links.new(q.outputs[0], mx.inputs[6]); t.links.new(mx.outputs[2], b.inputs[0]); return sun(tuple(-SD), 3.1, "#FFF0DC", .53)


# ---------------------------------------------------------------- alles naast de piste
def extrude(pts, th):                                       # platte vorm in het y-z-vlak, dikte langs x
    n = len(pts); v = np.array([(x, a, b) for x in (-th / 2, th / 2) for a, b in pts]); return v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
def pmesh(nm, v, f, m, M): me = bpy.data.meshes.new(nm); me.from_pydata([tuple(q) for q in v], [], [tuple(q) for q in f]); me.materials.append(m); o = obj(nm, me); o.matrix_world = M; return o
def text(tx, size, m, M):
    c = bpy.data.curves.new("tekst", "FONT"); c.body = tx; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .003; c.materials.append(m); o = obj("tekst", c); o.matrix_world = M @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); return o
def skier(jk, tr, hl):                                      # hele skiër uit gladde capsules, kijkt langs +x, voeten op z = 0
    P = lambda *a: [np.array(q, float) for q in a]; bx = lambda x, y, z: ((x[0], x[1]), (y[0], y[1]), (z[0], z[1])); st = .02; o = []
    legs = [(P((.0, .15 * q, .12), (.16, .17 * q, .48), (-.10, .10 * q, .86)), (.075, .088, .125)) for q in (1, -1)]; body_ = [(P((-.12, 0, .88), (-.02, 0, 1.12), (.12, 0, 1.36)), (.155, .165, .165)), (P((.10, .16, 1.38), (.10, -.16, 1.38)), (.085, .085))] + [(P((.10, .20 * q, 1.38), (.12, .36 * q, 1.14), (.40, .34 * q, 1.06)), (.080, .068, .052)) for q in (1, -1)]
    blk = [(P((-.06, .15 * q, .06), (.12, .15 * q, .06), (.02, .15 * q, .26)), (.06, .055, .068)) for q in (1, -1)] + [(P((.42, .34 * q, 1.05), (.47, .34 * q, 1.05)), (.055, .05)) for q in (1, -1)]; hd_ = [(P((.17, 0, 1.63), (.20, 0, 1.66)), (.130, .125))]; bp = [(P((-.20, 0, 1.02), (-.08, 0, 1.36)), (.12, .11))]
    mt = lambda n, c, ro=.7: flat(n, c, ro, 0., None)
    for nm, pr, c in (("s-broek", legs, tr), ("s-jas", body_, jk), ("s-zwart", blk, "#15171B"), ("s-helm", hd_, hl), ("s-tas", bp, "#23272E")): v, f = sdf_mesh(pr, bx((-.4, .7), (-.6, .6), (-.05, 1.9)), st, .03, lambda G: .008 * np.sin(G[..., 2] * 42 + 5 * np.sin(G[..., 1] * 9)) if nm in ("s-broek", "s-jas") else 0); o.append(mesh("sk", v, f, mt(nm, c)))
    o.append(mesh("sk", *merge([box(1.72, .085, .02, (.12, .15 * q, .012)) for q in (1, -1)] + [tube(np.array([[.46, .34 * q, 1.14], [-.30, .46 * q, .30]]), .008, 5) for q in (1, -1)]), mt("s-ski", "#C23A2A", .4)))
    return o
SIGN = []
def scenery(at, hd, field, WD, BR):
    zz = lambda x, y: float(field(np.array([x]), np.array([y]))[0][0]); TB, pb, SB = BR; fl = lambda n, c, ro=.55: flat(n, c, ro, 0., HAZE); bl, bk, org, wh, gr = fl("bord-b", "#1257B8"), fl("bord-z", "#121316"), fl("oranje", "#F06A1A"), fl("wit", "#F2F4F7"), fl("staal", "#7E8790", .45)
    qb, qo, qk = [], [], []                                 # pistepalen; rechts met oranje top
    for s0 in np.arange(6, LENG, 21.):
        for sd in (1, -1):
            w = (WD(s0) + 1.1) * sd; c = at(s0); h = hd(s0); x, y = c[0] - sin(h) * w, c[1] + cos(h) * w
            if sd < 0 and FK - 12 < s0 < FK + 62: continue
            z = zz(x, y); qb.append(tube(np.array([[x, y, z - .3], [x + .02, y, z + 1.95]]), .024, 8)); (qo.append(tube(np.array([[x + .017, y, z + 1.6], [x + .02, y, z + 1.97]]), .027, 8)) if sd < 0 else 0)
    for s0 in np.arange(34, 200, 18.):
        for sd in (1, -1): i = int(s0 / ds_); w = 10.4 * sd; x, y = TB[i, 0] - sin(pb[i]) * w, TB[i, 1] + cos(pb[i]) * w; z = zz(x, y); qk.append(tube(np.array([[x, y, z - .3], [x, y, z + 1.95]]), .024, 8, (1, 0, 0)))
    mesh("palen", *merge(qb), bl); mesh("palen2", *merge(qo), org); mesh("palen3", *merge(qk), bk)
    # wegwijzer op het eiland tussen de twee pistes
    c = at(FK + 26); h = hd(FK + 26); x, y = c[0] + sin(h) * 10.5, c[1] - cos(h) * 10.5; z = zz(x, y); SIGN[:] = [x, y]; M = T_(x, y, z) @ Rz(math.atan2(y - at(FK - 12)[1], x - at(FK - 12)[0])) @ Matrix.Scale(1.4, 4); parts = [tube(np.array([[0, q, -.6], [0, q, 3.35]]), .045, 12, (1, 0, 0)) for q in (-.55, .55)]; mesh("wijzer", *merge(parts), gr).matrix_world = M
    ar = lambda q, w=1.15, a=.29: [(q * -w, -a), (q * (w - .32), -a), (q * w, 0), (q * (w - .32), a), (q * -w, a)][::q]; wm = fl("letter", "#FFFFFF")
    for q, zb, m, t1, t2 in ((1, 2.95, bl, "12", "Blauherd"), (-1, 2.22, bk, "7", "Obere Wand")): B = M @ T_(-.07, 0, zb); pmesh("rand", *extrude([(a * 1.03, b * 1.12) for a, b in ar(q)], .03), wh, B @ T_(.012, 0, 0)); pmesh("bord", *extrude(ar(q), .035), m, B); text(t1, .40, wm, B @ T_(-.022, q * .62, 0)); text(t2 if t2 != "Blauherd" else "Sonnenpiste", .235, wm, B @ T_(-.022, -q * .22, 0))
    # stoeltjeslift links, evenwijdig aan de piste
    c0, c1 = at(30), at(LENG); d = c1 - c0; L = np.hypot(*d[:2]); d /= L; nr = np.array([-d[1], d[0], 0]); base = c0 + nr * 46; ps = [base + d * q for q in np.arange(-60, 560, 88.)]; top = []; parts = []
    for p in ps: z = zz(p[0], p[1]); H_ = z + 12.5; parts += [tube(np.array([[p[0], p[1], z - 2], [p[0], p[1], H_]]), .30, 14, (1, 0, 0)), tube(np.array([[*(p - nr * 3)[:2], H_], [*(p + nr * 3)[:2], H_]]), .16, 8)]; top.append(H_ + .1)
    cb = []; ch = []; cp = []
    for sd in (-1, 1):
        for i in range(len(ps) - 1): u = np.linspace(0, 1, 24); X = np.outer(1 - u, ps[i]) + np.outer(u, ps[i + 1]) + nr * 2.8 * sd; X[:, 2] = top[i] * (1 - u) + top[i + 1] * u - 2.6 * 4 * u * (1 - u); cb.append(X); parts.append(tube(X, .025, 5)); cp += [X[k] for k in (2, 8, 14, 20)]
    mesh("lift", *merge(parts), gr); ch = merge([tube(np.array([[0, 0, 0], [0, 0, -1.9], [-.5, 0, -2.6]]), .04, 6), box(.55, 2.1, .10, (-.1, 0, -3.3)), box(.10, 2.1, .62, (-.42, 0, -2.95)), tube(np.array([[-.42, -1.05, -2.6], [-.42, 1.05, -2.6]]), .035, 6)]); o = mesh("stoel", *ch, fl("stoelkleur", "#2B3138")); scatter("stoelen", o, np.array(cp), np.ones(len(cp)), np.full(len(cp), math.atan2(d[1], d[0]))); mesh("zitters", *merge([(np.array(v_), f_) for v_, f_ in [tube(np.array([[p[0] + .05 * d[0] - nr[0] * y_, p[1] - nr[1] * y_, p[2] - 3.15], [p[0] - nr[0] * y_, p[1] - nr[1] * y_, p[2] - 2.45]]), .20, 8) for p in cp[::3] for y_ in (-.5, .4)]]), fl("zitjas", "#B8342B"))
WL = 11.5
wig = lambda s: 2.6 * sin(s / WL + .5); dw = lambda s: 2.6 / WL * cos(s / WL + .5); LSTART = 58.
def hold(i, H_, BK, q, tap, hands, arms, cufs, pol):        # stok, hand en mouw i aan het punt H_
    el = (BK @ V((.02, q * .42, .98))) - H_.translation; k = H_ @ Rx(q * .16) @ Ry(.85 - 1.5 * tap); pol[i].matrix_world = k; X_ = -el.normalized(); Z_ = (k.to_3x3() @ V((0, 0, 1))).normalized(); Y_ = Z_.cross(X_).normalized(); X_ = Y_.cross(Z_); hands[i].matrix_world = T_(*H_.translation) @ Matrix((X_, Y_ * -q, Z_)).transposed().to_4x4(); wr = hands[i].matrix_world @ V((-.035, -.015, 0)); e2 = (BK @ V((-.02, q * .44, .97))) - wr; arms[i].matrix_world = cufs[i].matrix_world = T_(*wr) @ e2.to_track_quat("Z", "Y").to_matrix().to_4x4()
REAL = dict(vt=[0, 2, 4.5, 6.5, 8, 11, 15, 17, 20.5], vv=[11, 14.5, 14, 11.5, 13, 16.5, 16.5, 14, 11], s0=10., look=(4.4, 5.3, 6.55, 7.35), grow=(6.0, 8.2), end=(16.2, 18.5), extra=None, crew=(((("#C9402E", "#20242B", "#E9ECEF"), (36, 11., -4.6, 2.6, 9.)), (("#E3B437", "#3A4A5C", "#16181C"), (74, 9.8, 6., 2.2, 8.)), (("#3E8C7A", "#1C1F25", "#D9DEE5"), (101, 9., -5.4, 2.2, 10.)), (("#7A4FA0", "#D9D5CC", "#22262C"), (150, 9.6, 3.5, 2.4, 9.)))))
def r0(K_=REAL):
    sky(); far(); T, ph, at, hd, field, WD, BR = slope(); ski, hands, arms, cufs, pol = gear(); scenery(at, hd, field, WD, BR); CAM.data.clip_end = 60000; CAM.data.clip_start = .03; ht = lambda s: hd(s) + math.atan2(dw(s), 1)
    def xy(s, l=None): c = at(s); h = hd(s); l = wig(s) if l is None else l; return c[0] - sin(h) * l, c[1] + cos(h) * l
    zz = lambda x, y: float(field(np.array([x]), np.array([y]))[0][0])
    # de routelijn: smal, met zachte randen, vlak boven de sneeuw; groeit vanaf de skiër naar voren
    sl_ = np.arange(LSTART - 40, LENG, .25); C = np.array([xy(q) for q in sl_]); hh = np.array([ht(q) for q in sl_]); rows = []
    for q in np.linspace(-.10, .10, 7): X, Y = C[:, 0] - np.sin(hh) * q, C[:, 1] + np.cos(hh) * q; rows.append(np.stack([X, Y, field(X, Y)[0] + .035], 1))
    n = NT("route"); u, v_ = n.at("u"), n.at("v"); g = n.n("Value"); g.label = g.name = "groei"; a = n.ma("MULTIPLY", n.n("MapRange", {0: n.ma("ABSOLUTE", v_), 1: .30, 2: 1., 3: .92, 4: 0.}).outputs[0], n.n("MapRange", {0: n.ma("SUBTRACT", g.outputs[0], u), 1: 0., 2: 5.}).outputs[0]); g2 = n.n("Value"); g2.name = "skier"; a = n.ma("MULTIPLY", a, n.n("MapRange", {0: n.ma("SUBTRACT", u, g2.outputs[0]), 1: 1.9, 2: 5., 3: 0., 4: .93}).outputs[0]); em = n.n("Emission", {0: lin("#FF8E08"), 1: 1.12}).outputs[0]; n.done(n.n("MixShader", {0: a, 1: n.n("BsdfTransparent").outputs[0], 2: em}).outputs[0]); mesh("route", np.stack(rows, 1).reshape(-1, 3), quads(len(sl_), 7), n.m, u=np.repeat(sl_, 7), v=np.tile(np.linspace(-1, 1, 7), len(sl_)))
    crew = [(skier(*c), *q) for c, q in K_["crew"]]
    r = np.random.default_rng(8); ns = 2600; rn = r.random((ns, 7)); vs0, f0 = crumbs(np.zeros((ns, 3)), .0016 + .0075 * r.random(ns) ** 3, r); sj = mesh("spat", vs0, f0, flat("vlok", "#FFFFFF", .8, .12)); vs0 = vs0.reshape(-1, 6, 3)
    tt = np.linspace(-.1, 21, 2200); vv = np.interp(tt, K_["vt"], K_["vv"]); ss = K_["s0"] + np.r_[0, np.cumsum(vv[:-1] * np.diff(tt))] - 1.1; shake = lambda t, f, k: sin(t * f + k) * .5 + sin(t * f * 1.73 + k * 2.1) * .3 + sin(t * f * 2.9 + k * 3.3) * .2; BL = {}
    more = K_["extra"](xy, zz, hd) if K_["extra"] else None; lk, gr_, en = K_["look"], K_["grow"], K_["end"]
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"        # de nevel in elk materiaal is geen lamp: scheelt per beeld ruim 8 seconden lichtlijst
    def path(s, w=wig, d=dw): x, y = xy(s, w(s)); return x, y, zz(x, y)
    def go(t):
        s = float(np.interp(t, tt, ss)); v = float(np.interp(t, tt, vv)); x, y, z = path(s); a, b = path(s + .8), path(s - .8); sl = math.atan2(a[2] - b[2], 1.6); cv = lambda q: (ht(q + 1.5) - ht(q - 1.5)) / 3; bank = cl(cv(s + .5) * v * v / 9.8 * .80, -.62, .62); B = T_(x, y, z) @ Rz(ht(s)) @ Ry(-sl); air = lucht(s); fl = cl(air / .7); ld = math.exp(-((s - LIP - FLY - 2.2) / 2.4) ** 2) if s > LIP + FLY - 1.5 else 0.; pre = math.exp(-((s - LIP + 5) / 4) ** 2) if s < LIP else 0.; bank *= 1 - fl; sl = mix(sl, -.20, fl); BK = T_(0, 0, air) @ T_(x, y, z) @ Rz(ht(s)) @ Ry(-sl) @ Rx(-bank)
        for i, o in enumerate(ski): q = 1 - 2 * i; fo = .42 + .05 * q * np.sign(bank); us_ = np.linspace(-.7, .7, 9); W0 = [B @ V((fo + u, q * .17, 0)) for u in us_]; zs = field(np.array([w.x for w in W0]), np.array([w.y for w in W0]))[0]; k_, c_ = np.polyfit(us_, zs, 1); c_ += max(0, float((zs - k_ * us_ - c_).max()) - .008); W1 = B @ V((fo, q * .17, 0)); jt = .004 * shake(t, 47, i * 2.); o.matrix_world = T_(W1.x, W1.y, c_ + abs(jt) + air) @ Rz(ht(s) - q * .012 + jt) @ Ry(-mix(math.atan(k_), -.12 + .05 * q, fl) - jt) @ Rx(-bank * .95) @ T_(0, 0, .004 + abs(sin(bank)) * .045)
        eye = (BK @ T_(-.02 + .10 * ld, 0, 1.52 - .30 * ld - .14 * pre)).translation + V((0, 0, (.012 + .03 * ld) * shake(t, 21, 1) + .02 * shake(t, 5.3, 2))); e_ = mix(0, 1, seg(t, *en)); s2 = s + 14; g_ = at(s2); d = V((g_[0], g_[1], zz(g_[0], g_[1]) + .9)) - eye; ya = math.atan2(d.y, d.x); pit = math.atan2(d.z, math.hypot(d.x, d.y)); kb = .70 * seg(t, *lk[:2]) * (1 - seg(t, *lk[2:])); kb = kb if kb > 0 else 0; yw = mix(ya * .62 + ht(s) * .38, math.atan2(SIGN[1] - eye.y, SIGN[0] - eye.x), kb) + .010 * shake(t, 6.1, 3); yw = mix(yw, yw * .5, e_)
        camset(Matrix.Translation(eye) @ Rz(yw) @ Ry(-(pit * .55 - mix(.13, .02, e_) + .008 * shake(t, 19, 4) + .012 * shake(t, 4.1, 5))) @ Rx(-bank * mix(.62, .4, e_) + .012 * shake(t, 7.7, 6)), 16.5)
        for i in range(2):
            q = 1 - 2 * i; tap = max(0, -bank * q) * .22; sw = .05 * sin(t * 4.4 + i * pi) + tap; H_ = BK @ T_(.50 + sw, q * (.33 + tap * .3 + .16 * fl), 1.00 - .26 * ld - .12 * pre + .14 * fl + .03 * sin(t * 4.4 + i * pi + 1) + .5 * tap + .008 * shake(t, 23, i * 3.)); hold(i, H_, BK, q, tap, hands, arms, cufs, pol)
        for ob, s0, v0, l0, A, P_ in crew:
            sq = s0 + v0 * t; w = lambda q: l0 + A * sin(q / P_); x, y, z = path(sq, w); h = hd(sq) + math.atan2(A / P_ * cos(sq / P_), 1); sg = math.atan2(path(sq + .8, w)[2] - path(sq - .8, w)[2], 1.6); bk = cl(-A / P_ ** 2 * sin(sq / P_) * v0 * v0 / 9.8 * 1.6, -.6, .6)
            for o in ob: o.matrix_world = T_(x, y, z) @ Rz(h) @ Ry(-sg * .8) @ Rx(-bk)
        a_ = (rn[:, 0] + t * 2.4) % 1; k = cl((abs(bank) * 2.2 + .12) * (1 - fl) + 1.1 * ld); out = np.sign(bank or 1); L = np.stack([.95 - a_ * 3.2 + rn[:, 1] * .7, out * (.20 + a_ * (.35 + 1.7 * rn[:, 2]) * k) + (rn[:, 5] - .5) * .34, a_ * (.45 + 1.15 * rn[:, 3]) * k - 1.0 * a_ * a_ * k + .02], 1); Mx = np.array(B); W_ = L @ Mx[:3, :3].T + Mx[:3, 3]; W_[rn[:, 4] > k] = (0, 0, -900); sj.data.vertices.foreach_set("co", (W_[:, None] + vs0).astype(np.float32).reshape(-1)); sj.data.update()
        bpy.data.materials[n.m.name].node_tree.nodes["skier"].outputs[0].default_value = s
        bpy.data.materials[n.m.name].node_tree.nodes["groei"].outputs[0].default_value = mix(LSTART - 40, s + 120, seg(t, *gr_)) if t < gr_[1] else s + 120 + 40 * (t - gr_[1])
        if more: more(t, s, eye)
    return go
N.SHOTS = dict(r=20.); N.FN = dict(r=r0); N.MOVE = N.MOVE + ("sk",); N.S.cycles.use_light_tree = False; N.S.cycles.max_bounces = 4; N.S.cycles.diffuse_bounces = 3
if __name__ == "__main__": N.main()
