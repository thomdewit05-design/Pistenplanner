#!/usr/bin/env python3
"""3D-film "Unfold" (Instagram), deel 4 na promo-night.py, promo-lastlift.py en promo-whiteout.py: de papieren pistekaart waait uit je handen en vouwt zich open tot de echte berg.

  ~/bl/v/bin/python tools/promo-unfold.py <map> stills u0:1.0 u1:4.2     zelfde opdrachten en omgeving als promo-night.py

Shots: u0 de kaart in je handen en de windvlaag, u1 vliegen, vouwen, de berg, de route (één shot), u2 de afdaling met de sprong, u3 de berg in het ochtendlicht.
Elk EXR krijgt een .json met de plek van de zon in beeld; daar maakt promo-night-mix.py de zonnestralen mee. Teksten: store/video/promo-unfold.html.
"""
import importlib.util, json, os
_s = importlib.util.spec_from_file_location("lastlift", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-lastlift.py")); L_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(L_)
globals().update({k: v for k, v in vars(L_).items() if not k.startswith("__")})
from scipy.interpolate import LinearNDInterpolator
N.SHOTS = SHOTS = dict(u0=3.0, u1=7.5, u2=8.0, u3=5.5); N.MOVE = N.MOVE + ("kaart", "zonschijf"); N.LEN = 520.; N.SS = SS = np.arange(-30, N.LEN, ds)
SUN = [V((1, 0, .2))]; T_ = lambda x, y, z: Matrix.Translation((x, y, z)); Sc = lambda k: Matrix.Diagonal((k, k, k, 1))
spring = lambda x: 0. if x <= 0 else 1 - math.exp(-6.2 * x) * cos(13.5 * x)               # klapt door en veert na

# ---------------------------------------------------------------- ochtendlicht
def day(d, haze, e=3.4, k=.62, glow=1.6, far=1.):
    """d = richting naar de zon"""
    d = V(d).normalized(); SUN[0] = d
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.split(".")[0] == "sun"]: bpy.data.objects.remove(o)
    for l in bpy.data.lights:
        if l.name.startswith("spot"): l.energy = 0          # overdag geen hoofdlamp
    world("#245CB8", "#74A8EC", "#FFBE86", "#C9D3E8", 0., k, d, "#FFC77E", glow)
    for n in S.world.node_tree.nodes:                       # smallere, warmere gloed om de zon
        if n.type == "MATH" and n.operation == "POWER" and abs(n.inputs[1].default_value - 26) < .1: n.inputs[1].default_value = 42.
    sun(-d, e, "#FFD9AC", .6)
    for m in bpy.data.materials:                            # nevel in de kleur van de ochtend
        if m.node_tree and any(n.type == "CAMERA" for n in m.node_tree.nodes):
            for n in m.node_tree.nodes:
                if n.type == "EMISSION" and any(q.to_node.type == "MIX_SHADER" and q.to_node.inputs[0].is_linked for l in n.outputs for q in l.links): n.inputs[0].default_value = lin(haze)
            c = next(n for n in m.node_tree.nodes if n.type == "CAMERA"); q = next(l.to_node for l in c.outputs["View Distance"].links); q.inputs[1].default_value /= far
def disc(r, dist): o = mesh("zonschijf", *[(v * r + np.array(SUN[0] * dist), f) for v, f in [lathe([(.001, -1), (.5, -.87), (.87, -.5), (1, 0), (.87, .5), (.5, .87), (.001, 1)], 24)]][0], flat("zonschijf", "#FFE2B0", .5, 40.)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o

# ---------------------------------------------------------------- de papieren kaart: 12 x 14 eenheden, precies het stuk berg dat eruit groeit
MX, MY0, MY1 = 6., -8.2, 5.8
def printed(D):
    f = f"{CACHE}/kaart1.png"
    if not os.path.exists(f):
        w, hh = 2400, 2800; h = D["h"]; x = np.linspace(-MX, MX, w); y = np.linspace(MY1, MY0, hh); k = (N1 - 1) / SZ; X, Y = np.meshgrid(x, y); z = map_coordinates(gaussian_filter(h, 1.5), [(X + SZ / 2) * k, (Y + SZ / 2) * k], order=1); gy, gx = np.gradient(z, 14 / hh, 12 / w); nl = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); sh = np.clip((-gx * -.55 - gy * .6 * -1 + .75) * nl, 0, 1.25) / 1.05
        c = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float); im = c("#8FB4DE") + (c("#FBFDFF") - c("#8FB4DE")) * np.clip(sh, 0, 1)[..., None] ** .9; st = np.clip((np.hypot(gx, gy) - 1.25) / .5, 0, 1) * np.clip(fbm(X * 6, Y * 6, 3) * 2.2 - .5, 0, 1); im = im * (1 - .55 * st[..., None]) + c("#7C8494") * .55 * st[..., None]
        ct = np.abs((z / .3) % 1 - .5); cg = np.hypot(gx, gy) * (12 / w) / .3; ln = np.clip(1 - np.abs(.5 - ct) / (cg * 1.2 + 1e-6), 0, 1) * .16; im = im * (1 - ln[..., None]) + c("#5F86B8") * ln[..., None]
        im = np.clip(im, 0, 255).astype(np.uint8).copy(); P = lambda p: (int((p[0] + MX) / 12 * w), int((MY1 - p[1]) / 14 * hh)); r = np.random.default_rng(5); q = r.uniform((-MX, MY0), (MX, 4.5), (52000, 2)); zq = D["F"](q[:, 0], q[:, 1]); ok = (zq < 1.75 + .5 * vnoise(q[:, 0], q[:, 1], 3)) & (fbm(q[:, 0] * .9, q[:, 1] * .9, 8) > .47); L = list(D["P"].items())
        for v in D["P"].values(): ok &= cKDTree(v[::4, :2]).query(q)[0] > .12
        for p in q[ok][np.argsort(-q[ok][:, 1])]: a, b = P(p); cv2.fillPoly(im, [np.array([(a - 6, b + 7), (a + 6, b + 7), (a, b - 11)])], (92, 138, 118) if r.random() < .5 else (74, 120, 104), cv2.LINE_AA)
        ft = cv2.FONT_HERSHEY_DUPLEX
        for a, b in ((D["vil"][1], D["R1"]), (D["vil"][0], D["L1"]), (D["vil"][2], D["M1"]), (D["M1"], D["T0"])):
            A, B = np.array(P(a), float), np.array(P(b), float); cv2.line(im, P(a), P(b), (40, 44, 58), 7, cv2.LINE_AA); n = (B - A) / np.hypot(*(B - A)); o = np.array([-n[1], n[0]]) * 15
            for u in np.arange(40, np.hypot(*(B - A)) - 20, 62): p = A + n * u; cv2.line(im, tuple((p - o).astype(int)), tuple((p + o).astype(int)), (40, 44, 58), 5, cv2.LINE_AA)
            for p in (P(a), P(b)): cv2.rectangle(im, (p[0] - 20, p[1] - 20), (p[0] + 20, p[1] + 20), (40, 44, 58), -1); cv2.rectangle(im, (p[0] - 11, p[1] - 11), (p[0] + 11, p[1] + 11), (255, 255, 255), -1)
        col = dict(b=(30, 100, 220), r=(222, 38, 44), k=(24, 26, 34))
        for wd_, cc in ((25, None), (16, 1)):
            for k_, v in L:
                if k_ != "g": cv2.polylines(im, [np.array([P(p) for p in v[::4]])], False, col[k_[0]] if cc else (255, 255, 255), wd_, cv2.LINE_AA)
        for i, (k_, v) in enumerate(q_ for q_ in L if q_[0] != "g"): p = P(v[int(len(v) * (.38 + .04 * i))]); s = str((3, 5, 8, 12, 14, 21, 24, 30)[i]); cv2.circle(im, p, 40, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, p, 34, col[k_[0]], -1, cv2.LINE_AA); t = cv2.getTextSize(s, ft, 1.35, 4)[0]; cv2.putText(im, s, (p[0] - t[0] // 2, p[1] + t[1] // 2), ft, 1.35, (255, 255, 255), 4, cv2.LINE_AA)
        cv2.rectangle(im, (0, 0), (w, 235), (205, 34, 40), -1); cv2.putText(im, "PISTE MAP", (90, 168), ft, 4.6, (255, 255, 255), 15, cv2.LINE_AA)
        for i, (n_, cc) in enumerate((("EASY", "b"), ("MEDIUM", "r"), ("HARD", "k"))): cv2.circle(im, (1400 + i * 330, 122), 30, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (1400 + i * 330, 122), 23, col[cc], -1, cv2.LINE_AA); cv2.putText(im, n_, (1445 + i * 330, 138), ft, 1.35, (255, 255, 255), 4, cv2.LINE_AA)
        im = im.astype(float)                               # vouwlijnen, slijtage en een witte rand
        for i in range(1, 4): e = np.abs(np.arange(w) - w * i / 4); im = im + (255 - im) * (np.exp(-(e / 5) ** 2) * .6)[None, :, None] * (.5 + .5 * vnoise(np.arange(hh) / 14., np.zeros(hh), i))[:, None, None]; im *= (1 - .06 * np.exp(-np.abs(np.arange(w) - w * i / 4 - 26) / 24))[None, :, None]
        for i in range(1, 3): e = np.abs(np.arange(hh) - hh * i / 3); im = im + (255 - im) * (np.exp(-(e / 5) ** 2) * .6)[:, None, None] * (.5 + .5 * vnoise(np.arange(w) / 14., np.zeros(w), i + 7))[None, :, None]
        im[:26] = im[-26:] = 248; im[:, :26] = im[:, -26:] = 248; cv2.imwrite(f, np.clip(im, 0, 255).astype(np.uint8)[:, :, ::-1])
    return f
NU, NV = 241, 281; GU, GV = np.meshgrid(np.linspace(-MX, MX, NU), np.linspace(MY0, MY1, NV), indexing="ij")
def sheet(D):
    n = NT("papier"); im = n.n("TexImage", {0: n.n("CombineXYZ", {0: n.at("tu"), 1: n.at("tv")}).outputs[0]}, extension="EXTEND"); im.image = bpy.data.images.load(printed(D)); bf = n.n("NewGeometry").outputs["Backfacing"]; c = n.n("Mix", {0: bf, 6: im.outputs[0], 7: n.n("Mix", {0: n.ma("GREATER_THAN", n.ma("ABSOLUTE", n.ma("SUBTRACT", n.at("tv"), .5)), .33), 6: lin("#C9222A"), 7: lin("#F4F1EA")}, data_type="RGBA").outputs[2]}, data_type="RGBA").outputs[2]
    d = n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .55, "Specular IOR Level": .3}).outputs[0]; tl = n.n("BsdfTranslucent", {0: c}).outputs[0]; sh = n.n("MixShader", {0: .24, 1: d, 2: tl}).outputs[0]
    df = n.ma("SUBTRACT", n.at("ds"), n.val("front", -9.)); gold = n.n("Emission", {0: lin("#FFA51E"), 1: n.ma("MULTIPLY", 9., n.ma("EXPONENT", n.ma("MULTIPLY", n.ma("MAXIMUM", df, 0.), -7.)))}).outputs[0]; sh = n.n("AddShader", {0: sh, 1: gold}).outputs[0]; m = n.done(n.n("MixShader", {0: n.ma("LESS_THAN", df, 0.), 1: sh, 2: n.n("BsdfTransparent").outputs[0]}).outputs[0])
    return mesh("kaart", np.stack([GU, GV, GU * 0], -1).reshape(-1, 3), quads(NU, NV), m, tu=(GU + MX) / 12, tv=(GV - MY0) / 14, ds=dist(D, GU, GV))
def dist(D, x, y): return np.hypot(x - D["T0"][0], y - D["T0"][1]) + 1.1 * (fbm(x * .8, y * .8, 61) - .5) + .35 * (fbm(x * 4, y * 4, 62, 3) - .5)
def setz(o, z, X=None, Y=None):
    X, Y = (GU, GV) if X is None else (X, Y); o.data.vertices.foreach_set("co", np.stack([X, Y, z], -1).astype(np.float32).reshape(-1)); o.data.update()
def paper(t, fl, fold):                                     # vouwribbels (4 x 3 vakken) en klapperen in de wind
    zz = fold * (.42 * np.abs(((GU + MX) / 3 + 1) % 2 - 1) + .30 * np.abs(((GV - MY0) / (14 / 3)) % 2 - 1)); w = np.sin(GU * .55 + GV * .25 - t * 21) * .55 + np.sin(GU * .9 - GV * .5 - t * 33 + 1) * .25 + np.sin(GV * 1.3 + GU * .3 - t * 46) * .12
    return zz + fl * w
def seat(o, M):                                             # stand zetten zonder dat het quaternion omklapt (anders draait de bewegingsonscherpte rond)
    q = o.rotation_quaternion.copy(); o.matrix_world = M; r_ = o.rotation_quaternion.copy(); r_.make_compatible(q); o.rotation_quaternion = r_

# ---------------------------------------------------------------- de afdaling
J0, J1 = 128., 172.
def track():
    s = SS; ph = (.48 * np.sin(s * tau / 92 + 2.4) + .18 * np.sin(s * tau / 41 + 1.)) * sig((s - 8) / 5) * (1 - .92 * bell(s, 152, 34, 4)) * (1 - .5 * sig((s - 330) / 10))
    sl = .25 + .05 * np.sin(s / 19.) - .40 * bell(s, J0 - 5, 7, 2) + .46 * bell(s, 152, 19, 4) + .06 * sig((s - 260) / 10); return np.stack([np.cumsum(np.cos(ph)) * ds, np.cumsum(np.sin(ph)) * ds, -np.cumsum(sl) * ds], 1), ph
def slope(top=False):
    G = {}; dr = (1, .16, .34) if not top else (1, .30, .36)
    def mk(): world("#2C62B8", "#79A8E4", "#FFD3A6", "#C9D3E8", 0., .6); return ("#C6D2EA", 1 / 900., 1.2)
    def extra(field, at, hd, wd, HZ): G.update(at=at, hd=hd); G["sk"] = [(skier(i, c), l) for i, (c, l) in enumerate((("#2F86FF", 2.8), ("#F0409A", -2.8), ("#1FC27A", 3.)))]
    marks = (("b", BLUE, 4, 116, 1.6), ("r", RED, 182, 420, 1.6))
    cfg = dict(track=track, sky=mk, extra=extra, hut=False, gold=500, lift=(238, 1.1), marks=marks, rock=lambda s: bell(s, 292, 22, 8), wd=lambda s: 8.2 - 3.2 * bell(s, 292, 30, 6) + 4 * bell(s, 5, 24, 4) + 3 * bell(s, 160, 30, 4), trees=lambda s, A: ~((s < 60) & (s > -40)) & ~((s > 122) & (s < 215) & (A < 30)))
    rider, spray, at = close(True, cfg); day(dr, "#C6D2EA", 3.8, .60, .55, 1.8); disc(70, 4200)
    for m in bpy.data.materials:
        if m.name.startswith("lamp"): [setattr(n.inputs["Emission Strength"], "default_value", 0) for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
    return rider, spray, at, G
def others(G, t, S0):
    for (e, l), (s0, v0) in zip(G["sk"], S0): s = s0 + v0 * t; w = l + .7 * sin(s * .22); a = .16 * cos(s * .22); c = G["at"](s); h = G["hd"](s); e.matrix_world = Matrix.Translation((c[0] - sin(h) * w, c[1] + cos(h) * w, c[2] + .06)) @ Rz(h + a) @ Rx(-a * 1.2)
def data():                                                 # alleen de gegevens van de berg (voor de druk op de kaart), zonder hem in beeld
    D = mountain(); D["P"] = pistes(D); f = printed(D); clear_all = [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o is not CAM]; VAL.clear(); return D
def u0():
    D = data(); rider, spray, at, G = slope(True); K = sheet(D); hands = [o for o in bpy.data.objects if o.name.split(".")[0] == "hand"]; arms = [o for o in bpy.data.objects if o.name.split(".")[0] == "arm"]; cufs = [o for o in bpy.data.objects if o.name.split(".")[0] == "cuff"]; [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.split(".")[0] == "stok"]; k = .043
    r = np.random.default_rng(4); m = 420; U = r.random((m, 4)); st = scatter("jacht", mesh("streep2", *lathe([(.001, -1), (1, 0), (.001, 1)], 5), flat("jacht", "#FFFFFF", .8, .7)), np.zeros((m, 3)), r.uniform(.0012, .0035, m), np.zeros(m)); bpy.data.objects["streep2"].data.transform(Ry(pi / 2) @ Matrix.Diagonal((1, 1, 9, 1)))
    def go(t):
        setv("goud", 0.); others(G, t, ((44, 6), (70, 7), (30, 0))); g = sm(seg(t, 1.0, 2.0)); near = 1 - eio(seg(t, .15, 1.05)); rl = 2.42; fr = max(0, t - rl); look = eo(seg(t, rl, 3.0)); B, b = rider(6., t * .2, 0., pitch=mix(-.16, .02, look), look=22, crouch=0, vel=2, lens=21, roll=.02 * sin(t * 1.3) + .05 * look); spray(B, .3, t, 0.); C = CAM.matrix_world.copy(); jt = g * .012
        C = C @ Rx(jt * sin(t * 61)) @ Ry(jt * sin(t * 47)); CAM.matrix_world = C; pull = seg(t, 2.1, rl) ** 2
        o = np.array(CAM.matrix_basis.translation); x = (U[:, 0] * 9 + t * 11 * (.7 + .6 * U[:, 3])) % 9 - 1.5; w_ = np.stack([o[0] + x, o[1] + (U[:, 1] - .5) * 5 + .15 * np.sin(x * 2 + U[:, 3] * 9), o[2] + (U[:, 2] - .55) * 3.2], 1); w_[U[:, 3] > g * 1.1 - .05] = (0, 0, -900); st.data.vertices.foreach_set("co", w_.astype(np.float32).reshape(-1)); st.data.update()
        P = C @ T_(.012 * sin(t * 1.7) + .05 * pull, -.065 + .008 * sin(t * 2.3) + .05 * pull + .01 * near, -.60 + .20 * near) @ Rx(-.16 + .10 * near - .30 * g + .05 * sin(t * 40) * g) @ Rz(.02 * sin(t * 1.1) + .10 * pull)
        if fr: P = C @ T_(.05 + 1.0 * fr + 1.2 * fr * fr, -.01 + 1.7 * fr + 1.6 * fr * fr, -.60 - 2.6 * fr - 3.4 * fr * fr) @ Rx(-.46 - 5.5 * fr) @ Rz(.1 + 3.6 * fr) @ Ry(4.2 * fr)
        seat(K, P @ Sc(k) @ T_(0, 1.2, 0)); edge = 1 - .85 * (np.abs(GU) / MX) ** 3 if not fr else 1.; setz(K, paper(t, 1, 0) * edge * (mix(.20, 1.25, g) + fr * 3) + paper(t, 0, mix(1.1, .8, g)))
        for q, e, a, c in zip((1, -1), hands, arms, cufs):
            op = eo(seg(t, rl, rl + .22)); rch = eo(seg(t, rl + .10, rl + .45)) * (q < 0); h = C @ T_(0, 0, .20 * near) @ T_(-q * (.275 + .10 * op - .10 * rch) + .05 * pull, -.115 + .05 * pull - .05 * op + .20 * rch, -.585 - .22 * rch); el = (C @ V((-q * .42, -.62, -.30))) - h.translation; X_ = -el.normalized(); Z_ = (C.to_3x3() @ V((.12 * q, 1, .10))).normalized(); Y_ = Z_.cross(X_).normalized(); X_ = Y_.cross(Z_); e.matrix_world = Matrix.Translation(h.translation) @ Matrix((X_, Y_ * -q, Z_)).transposed().to_4x4(); a.matrix_world = c.matrix_world = Matrix.Translation(h.translation) @ el.to_track_quat("Z", "Y").to_matrix().to_4x4()
    return go
TT = np.linspace(0, 8.6, 3000); VV = np.interp(TT, [0, 1.0, 2.6, 3.0, 3.35, 5.35, 5.7, 6.4, 8.0, 8.6], [30, 36, 36, 30, 13, 13, 34, 40, 42, 42]); PS = 14 + np.r_[0, np.cumsum(VV[:-1] * np.diff(TT))]; PS = 14 + (PS - 14) * (J0 - 14) / (float(np.interp(3.12, TT, PS)) - 14)
def u2():
    D = data(); rider, spray, at, G = slope(); K = sheet(D); z0, z1 = at(J0)[2], at(J1)[2]
    def go(t):
        s = float(np.interp(t, TT, PS)); u = (s - J0) / (J1 - J0); air = max(0, mix(z0, z1, u) + 4.2 * 4 * u * (1 - u) * .8 - at(s)[2]) if 0 < u < 1 else 0.; fl = cl(air / 1.5); land = math.exp(-((s - J1 - 4) / 7) ** 2) if s > J1 - 2 else 0; pre = math.exp(-((s - J0 + 7) / 7) ** 2)
        setv("goud", 1.1); setv("goud_dim", .42); others(G, t, ((58, 14), (240, 10), (212, 12))); B, b = rider(s, t if t < 3.1 else 3.1 + (t - 3.1) * .35 if t < 5.4 else 3.9 + t - 5.4, air, pitch=mix(-.14, -.02, fl), look=mix(12, 30, fl), crouch=cl(land + .8 * pre + .14), lens=mix(16.5, 18, fl), vel=28, arms_=.8 * fl, roll=.07 * sin(s * .06) * fl); spray(B, b if land < .3 else .5, t, (1 - fl) * (1 + 1.4 * land))
        e = seg(t, 3.35, 5.45); q = CAM.matrix_world @ T_(mix(1.0, -.80, e), mix(1.25, .50, e) + .05 * sin(t * 3), -mix(3.3, 1.05, e ** .9)); seat(K, (q @ Rx(-.5 + 1.5 * e) @ Ry(.7 - 1.5 * e) @ Rz(.5 + 1.3 * e) @ Sc(.078)) if 0 < e < 1 else Matrix.Translation((0, 0, -900))); setz(K, paper(t * .28, .8, .5))
    return go

# ---------------------------------------------------------------- vliegen, vouwen, de berg
MD = (.80, .46, .40)                                        # zon rechts achter de berg
def facet(D, sp, seed):                                     # de berg als gevouwen papier: grote platte vlakken met scherpe vouwen
    r = np.random.default_rng(seed); g = np.arange(-SZ / 2 - sp, SZ / 2 + sp * 1.5, sp); X, Y = np.meshgrid(g, g, indexing="ij"); p = np.stack([X.ravel(), Y.ravel()], 1) + r.uniform(-.3, .3, (X.size, 2)) * sp; h = gaussian_filter(D["h"], sp * 9); q = np.clip(p, -SZ / 2, SZ / 2); d = np.hypot(p[:, 0] - D["T0"][0], p[:, 1] - D["T0"][1]); p[np.argmin(d)] = D["T0"]; q[np.argmin(d)] = D["T0"]; z = Field(h)(q[:, 0], q[:, 1]) * 1.2; return LinearNDInterpolator(p, z)
LINES = dict(b1=4.72, b2=4.80, b3=4.88, r1=4.98, r2=5.06, r3=5.14, k1=5.24, k2=5.30)
def alps(grow=False):
    D = mountain(); D["P"] = pistes(D); D["up"] = lifts(D); dressing(D); day(MD, "#A9C2EC", 4.4, .62, .55, 2.6); disc(.75, 60); setv("lift", 1.2)
    for n in bpy.data.materials["berg"].node_tree.nodes:    # overdag meer sneeuw en minder ruis
        if n.type == "MAP_RANGE": n.inputs[1].default_value, n.inputs[2].default_value = .33, .47
    for nm in ("k1", "k2"): next(n for n in bpy.data.materials["pi" + nm].node_tree.nodes if n.type == "EMISSION").inputs[0].default_value = lin("#0B0E16")
    next(n for n in bpy.data.materials["raam"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 1.6
    for o in bpy.data.objects:
        if o.name.startswith("ver") and abs(o.location.x) == 20 and o.location.y < 1: o.hide_render = True
    return D
def u1():
    D = alps(); K = sheet(D); V_ = bpy.data.objects["berg"]; X, Y, H_ = D["X"][::2, ::2], D["Y"][::2, ::2], D["h"][::2, ::2]; A = mesh("groei", np.stack([X, Y, H_ * 0], -1).reshape(-1, 3), quads(*X.shape), bpy.data.materials["berg"]); FN_ = [facet(D, sp, sd) for sp, sd in ((3.4, 2), (1.9, 3), (1.05, 4))]; LV = [f(X, Y) for f in FN_]; LS = [f(GU, GV) for f in FN_]; HS = D["F"](GU, GV).reshape(GU.shape); dT, dS = dist(D, X, Y), dist(D, GU, GV)
    sc = {}
    for nm in ("bos", "dorp", "daken"): o = bpy.data.objects[nm]; n = len(o.data.vertices); p = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get("co", p); p = p.reshape(-1, 3); a = np.zeros(n, np.float32); o.data.attributes["sc"].data.foreach_get("value", a); sc[nm] = (o, a, dist(D, p[:, 0], p[:, 1]))
    q = D["P"]["g"]; sg = gaussian_filter(q, (90, 0), mode="nearest"); LAND = 2.0; ST_ = (2.5, 3.0, 3.5); hid = [o for o in bpy.data.objects if o.name.split(".")[0] in ("kabel", "lampen", "lamp") or o.name.startswith("pi")]; ED = np.clip((SZ / 2 - np.maximum(np.abs(X), np.abs(Y))) / 2., 0, 1)
    r = np.random.default_rng(9); m = 1500; a = r.random(m); sd = r.integers(0, 4, m); px = np.select([sd == 0, sd == 1], [np.full(m, -MX), np.full(m, MX)], a * 12 - 6); py = np.select([sd == 2, sd == 3], [np.full(m, MY0), np.full(m, MY1)], a * 14 + MY0); od = np.stack([(sd == 1) * 1. - (sd == 0), (sd == 3) * 1. - (sd == 2)], 1); rr = r.random((m, 3)); fl_ = mesh("vlok", *lathe([(.001, -1), (.8, -.5), (.8, .5), (.001, 1)], 5), flat("stuif", "#FFFFFF", .8, .5)); PF = scatter("stuif", fl_, np.zeros((m, 3)), .008 + .035 * rr[:, 2] ** 3, np.zeros(m))
    def puff(t):                                            # sneeuw stuift onder de randen vandaan als de kaart landt
        u = max(0, t - LAND + .03); f = 1 - math.exp(-2.6 * u); o = (.3 + 2.2 * rr[:, 0] ** 2) * f; z = (.5 + 1.5 * rr[:, 1]) * u * 1.6 - 1.5 * u * u; W_ = np.stack([px + od[:, 0] * o + (rr[:, 1] - .5) * f, py + od[:, 1] * o + (rr[:, 2] - .5) * f, z], 1); W_[(z < -.05) | (u <= 0)] = (0, 0, -900); PF.data.vertices.foreach_set("co", W_.astype(np.float32).reshape(-1)); PF.data.update()
    def terr(L, h, d, t, fr, e=1.):
        z = 0.
        for i, a in enumerate(ST_): z = z + (L[i] - (L[i - 1] if i else 0)) * spring(t - a)
        k = np.clip((fr - d + .55) / 1.1, 0, 1); k = k * k * (3 - 2 * k); return z * e * (1 - k) + h * k - .055 * (1 - e * e * (3 - 2 * e)) * (1 - k)
    G_ = {}
    def go(t):
        if t < 4.75: puff(t)
        D["up"](t); fr = -2 + 15.5 * sm(seg(t, 3.85, 5.05)) ** 1.15; setv("front", fr); done = t > 5.12; V_.hide_render = not done; A.hide_render = done; K.hide_render = done or t < 0
        if not done: setz(A, terr(LV, H_, dT, t, fr, ED), X, Y); land = sm(seg(t, 1.55, LAND)); fl = 1 - land; setz(K, terr(LS, HS, dS, t, fr) + .035 + .02 * (t > 2.4) + paper(t * .75, .75 * fl + .02, .62 * (1 - eo(seg(t, 1.9, 2.4)))))
        [setattr(o, "hide_render", t < 4.68) for o in hid]
        full = fr > 13.4                                    # alles staat: niets meer bijwerken, dat scheelt veel tijd per beeld
        for nm, (o, a, d) in sc.items() if not (full and G_.get("full")) else (): g = np.clip((fr - d - .4) / 1.4, 0, 1); g = 1 - (1 - g) ** 3 * np.cos(g * 7); o.data.attributes["sc"].data.foreach_set("value", (a * np.maximum(g, 1e-4)).astype(np.float32)); o.data.update()
        G_["full"] = full
        [setv(k, 1.08 * sm(seg(t, a, a + .75)) if t > a else 0.) for k, a in LINES.items()]; dm = mix(1, .35, sm(seg(t, 5.7, 6.1))); [setv(k + "_dim", .55 * dm) for k in LINES]
        p = cl(.02 + .98 * sm(seg(t, 5.75, 7.2))); setv("g", 0. if t < 5.75 else 1.1 if p >= 1 else p); setv("g_dim", .6)
        e = seg(t, 0, 5.75); ez = sm(e); eye = V(ORB(mix(-.42, .20, ez), mix(14.6, 11.2, ez), mix(6.6, 4.0, sm(seg(t, 1.2, 5.2))))); at_ = V((.1, -1.1, mix(1.9, .2, sm(seg(t, .5, 2.0))) + 2.1 * sm(seg(t, 2.4, 4.6)))); ln = mix(27, 30, ez)
        if t > 5.6:                                         # achter de gouden route aan en erin duiken
            f = V(sg[int(p * (len(q) - 1))]); a = .20 - (t - 5.6) * .22; d = V((sin(a), -cos(a), .62)).normalized(); w = eio(seg(t, 5.6, 6.7)); dv = ei(seg(t, 6.75, 7.5)); eye = eye.lerp(f + d * mix(3.4, .7, dv), w); at_ = at_.lerp(f + V((0, .1, .55 * (1 - dv))), w); ln = mix(ln, 26, w)
        sh = .05 * math.exp(-7 * max(0, t - LAND)) * sin(60 * (t - LAND)) if t > LAND else 0; sh += sum(.028 * math.exp(-9 * (t - a)) * sin(70 * (t - a)) for a in ST_ if t > a); cam(eye + V((0, 0, sh)), at_, ln, .03 * sin(t * .9))
        # de kaart: begint vlak voor de camera en wordt groter terwijl hij wegvliegt, tot hij het dal vult
        w = seg(t, 0, LAND); C = CAM.matrix_basis.copy(); P0 = C @ V((mix(-.5, .35, eo(seg(w, 0, .5))), mix(.15, -.1, w), -2.6 - 3 * w)); y = w ** 1.7; k = math.exp(mix(math.log(.16), 0, w ** 1.25)); pos = P0.lerp(V((0, 0, 0)), sm(y)) + V((0, 0, 1.6 * sin(pi * w) * w)); r = 1 - eo(w); seat(K, Matrix.Translation(pos) @ Rz(2.2 * r) @ Rx(1.25 * r + tau * 1. * (1 - sm(seg(w, 0, .80)))) @ Ry(.9 * sin(w * 9) * (1 - w) ** 1.2) @ Sc(k))
    return go
def u3():
    D = alps()
    def go(t):
        D["up"](t + 7); [(setv(k, 1.2), setv(k + "_dim", .45)) for k in LINES]; setv("g", 1.1); setv("g_dim", .8); e = eo(seg(t, 0, 2.8)); cam(ORB(mix(.42, .06, e) - .018 * t, mix(7.6, 11.3, e) + .06 * t, mix(1.7, 3.5, e)), (.1, mix(-2.6, -1., e), mix(1.4, 2.45, e)), 30)
    return go

# plek van de zon in beeld meeschrijven
_f = N.frame
def frame(go, t, path):
    def go2(t):
        go(t); z = bpy.data.objects.get("zonschijf")
        if z: z.matrix_world = Matrix.Translation(CAM.matrix_basis.translation)      # de zon staat oneindig ver: schuift met de camera mee
    _f(go2, t, path); d = CAM.matrix_world.to_3x3().transposed() @ SUN[0]; k = CAM.data.lens / CAM.data.sensor_width; s = [.5 + k * d.x / -d.z, .5 - k * d.y / -d.z * W / H] if d.z < -.05 else None; json.dump(dict(sun=s), open(path.replace(".tmp.exr", "").replace(".exr", "") + ".json", "w"))
N.frame = frame; N.FN = dict(u0=u0, u1=u1, u2=u2, u3=u3)
if __name__ == "__main__": N.main()
