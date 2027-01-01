#!/usr/bin/env python3
"""Grappige realistische POV-film "I know a good place": een dichte hut in de mist, en dan een lunchstop op je route. Bouwt op promo-onemore.py. Blender (Cycles), alleen code.
  ~/bl/v/bin/python tools/promo-lunch.py <map> stills h1:4.6 h2:3.0 h3:2.0
  h1 = naar de dichte hut (0-7,2 s), daarna in de montage achterstevoren (7,2-8,4 s), h2 = naar het terras (8,4-13,8 s), h3 = aan tafel (13,8-20 s)
Tekst, geluid en montage: promo-lunch.html, promo-lunch-music.py en promo-night-mix.py (FILM=lunch). Hut en bordjes zijn verzonnen.
"""
import importlib.util, os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_s = importlib.util.spec_from_file_location("onemore", os.path.join(_d, "promo-onemore.py")); Om = importlib.util.module_from_spec(_s); _s.loader.exec_module(Om)
globals().update({k: v for k, v in vars(Om).items() if not k.startswith("__")})
SS = 118.; ZON = (128, 33, "#FFF0D8", 4.0, .095); P_ = lambda *a: [np.array(q, float) for q in a]; fl = lambda n, c, ro=.6, me=0.: flat(n, c, ro, 0., None, me); WEG = T_(0, 0, -900)
def leeg():                                                 # decor van de andere films weg
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("lift", "stoel", "stoelen", "zitters", "wijzer", "rand", "bord", "tekst", "palen3"): bpy.data.objects.remove(o)
def mist(kl="#98A8BC", st=1.):                              # mist over alles heen, alleen voor de camera; dichtheid via setv("mist")
    c = lin(kl)
    for m in list(bpy.data.materials):
        n = NT.__new__(NT); n.m = m; n.t = m.node_tree; out = next(x for x in n.t.nodes if x.type == "OUTPUT_MATERIAL")
        if not out.inputs[0].links: continue
        sh = out.inputs[0].links[0].from_socket; d = n.n("CameraData").outputs["View Distance"]; w = n.n("TexNoise", {"Vector": n.n("NewGeometry").outputs["Position"], "Scale": .11, "Detail": 2.}).outputs[0]; f = n.ma("SUBTRACT", 1., n.ma("EXPONENT", n.ma("MULTIPLY", n.ma("MULTIPLY", n.ma("MULTIPLY", d, n.val("mist")), n.ma("ADD", .45, n.ma("MULTIPLY", w, 1.1))), -1.))); f = n.ma("MULTIPLY", f, n.n("LightPath").outputs["Is Camera Ray"]); n.t.links.new(n.n("MixShader", {0: f, 1: sh, 2: n.n("Emission", {0: c, 1: st}).outputs[0]}).outputs[0], out.inputs[0])
    t = S.world.node_tree; b = next(x for x in t.nodes if x.type == "BACKGROUND"); o = next(x for x in t.nodes if x.type == "OUTPUT_WORLD"); e = t.nodes.new("ShaderNodeBackground"); e.inputs[0].default_value = c; e.inputs[1].default_value = st; mx = t.nodes.new("ShaderNodeMixShader"); lp = t.nodes.new("ShaderNodeLightPath"); mu = t.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .97; t.links.new(lp.outputs["Is Camera Ray"], mu.inputs[0]); t.links.new(mu.outputs[0], mx.inputs[0]); t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
def plank(nm, c1, c2, br=.17, as_=2):                       # houten planken; as_ = richting waarin ze gestapeld zijn
    n = NT(nm); tc = n.n("TexCoord").outputs["Object"]; xyz = n.n("SeparateXYZ", {0: tc}); q = n.ma("DIVIDE", xyz.outputs[as_], br); fr = n.ma("FRACT", q); no = n.n("TexWhiteNoise", {"W": n.ma("FLOOR", q)}, noise_dimensions="1D").outputs[0]; mp = n.n("Mapping", {0: tc, "Scale": [(9., 1.2, 14.), (9., 14., 1.2), (1.2, 1.2, 16.)][{2: 0, 1: 1, 0: 2}[as_]]}).outputs[0]; ner = n.n("TexNoise", {"Vector": mp, "Scale": 2.2, "Detail": 7., "Roughness": .65}).outputs[0]
    c = n.n("Mix", {0: n.ma("ADD", n.ma("MULTIPLY", no, .5), n.ma("MULTIPLY", ner, .5)), 6: lin(c1), 7: lin(c2)}, data_type="RGBA").outputs[2]; vg = n.n("MapRange", {0: n.ma("ABSOLUTE", n.ma("SUBTRACT", fr, .5)), 1: .44, 2: .5}).outputs[0]; c = n.n("Mix", {0: n.ma("MULTIPLY", vg, .75), 6: c, 7: lin("#1B120C")}, data_type="RGBA").outputs[2]
    return n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .72, "Normal": n.n("Bump", {"Height": n.ma("SUBTRACT", n.ma("MULTIPLY", ner, .3), vg), "Strength": .6, "Distance": .015}).outputs[0]}).outputs[0])
def damp(nm, n_, col="#FFFFFF", al=.5, em=.9):              # wolkjes stoom of rook: plaatjes naar de camera, met vlokkige rand
    r = np.linspace(0, 1, 9); a = np.arange(28) * tau / 28; R_, A_ = np.meshgrid(r, a, indexing="ij"); X = np.stack([0 * R_, R_ * np.cos(A_), R_ * np.sin(A_)], -1).reshape(-1, 3); i = np.arange(8)[:, None] * 28; j = np.arange(28)[None]; j2 = (j + 1) % 28; fs = np.stack([i + j, i + j2, i + 28 + j2, i + 28 + j], -1).reshape(-1, 4); o = []
    for k in range(n_):
        n = NT(nm); rr = n.at("u"); no = n.n("TexNoise", {"Vector": n.n("VectorMath", {0: n.n("TexCoord").outputs["Object"], 1: (k * 3.7, k * 1.3, k * 2.1)}, operation="ADD").outputs[0], "Scale": 2.4, "Detail": 4.}).outputs[0]; f = n.ma("MULTIPLY", n.ma("MULTIPLY", n.ma("POWER", n.ma("MAXIMUM", 0., n.ma("SUBTRACT", 1., rr)), 1.5), n.n("MapRange", {0: no, 1: .36, 2: .66}).outputs[0]), n.val(f"{nm}{k}"))
        p = mesh(nm, X, fs, n.done(n.n("MixShader", {0: f, 1: n.n("BsdfTransparent").outputs[0], 2: n.n("Emission", {0: lin(col), 1: em}).outputs[0]}).outputs[0]), u=R_.ravel()); p.visible_shadow = p.visible_diffuse = p.visible_glossy = False; o.append(p)
    def zt(t, van, op, r0, r1, sp, wind=(0, 0)):            # van = bron (wereld), op = stijghoogte, r0 -> r1 = grootte
        e = CAM.matrix_world.translation
        for k, p in enumerate(o):
            q = (t * sp + k / n_) % 1.; x = V(van) + V((wind[0] * q + .10 * r1 * sin(k * 2.4 + q * 5), wind[1] * q + .25 * r1 * sin(k * 4.1 + q * 4), op * q)); p.matrix_world = T_(*x) @ Rz(math.atan2(e.y - x.y, e.x - x.x)) @ Rx(k * 1.9 + q) @ Matrix.Scale(mix(r0, r1, q), 4); setv(f"{nm}{k}", al * min(1, q * 7) * (1 - q) ** 1.3)
    return zt
# ---------------------------------------------------------------- de hut: dicht en ingesneeuwd, of open met terras
def hut(pl, zz, hd, dicht):
    leeg(); c0 = pl(SS, 0); a = pl(SS + 60, 0); hl = math.atan2(a[1] - c0[1], a[0] - c0[0]); b0 = max(zz(c0[0] + q * cos(hl), c0[1] + q * sin(hl)) for q in (-7, -4, 0)); M0 = T_(c0[0], c0[1], b0) @ Rz(hl); xy = lambda x, y: (lambda v: (v.x, v.y))(M0 @ V((x, y, 0))); gr = lambda x, y: zz(*xy(x, y)) - b0
    sn = bpy.data.objects["naast"].data.materials[0]; wnd = plank("wand", *(("#4A3626", "#6B5038") if dicht else ("#8A5328", "#B87A42"))); dnk = plank("dakhout", "#3A2618", "#523824", .22, 1); wit, zw = fl("h-wit", "#EFEAE0"), fl("h-zwart", "#17181B"); steen = fl("h-steen", "#8B8780", .9); ggl = flat("ruit", "#1D2329" if dicht else "#FFC777", .12, 0. if dicht else .9)
    def put(nm, vf, m, M=None, s_=False, **k): o = mesh(nm, *vf, m, smooth=s_, **k); o.matrix_world = M0 @ M if M else M0; return o
    snw = lambda nm, vf, M=None, s_=True: put(nm, vf, sn, M, s_, l=np.zeros(len(vf[0])), s=np.zeros(len(vf[0])), e=np.ones(len(vf[0])))
    WH, SL = 3.1, .50; rf = lambda x: WH + SL * (x if x < 3. else 6. - x)
    put("wanden", box(6., 10., WH + 1.5, (3., 0, WH / 2 - .75)), wnd); put("voet", merge([box(6.2, 10.2, 1.9, (3., 0, -.42))]), steen)
    for y in (-5., 5.): pmesh("gevel", *extrude([(-3., 0), (3., 0), (0, 3 * SL)], .1), wnd, M0 @ T_(3., y, WH) @ Rz(pi / 2))
    dk = lambda th, off, x0, y_: merge([(np.array([(x, sy * y_, rf(x) + off + z) for x in ((x0, 3.) if k == 0 else (3., 6. - x0)) for sy in (-1, 1) for z in (0, th)]), box(1, 1, 1)[1]) for k in (0, 1)])
    put("dak", dk(.16, .02, -1.15, 5.9), dnk)
    # sneeuw op het dak, dik en met een golvende rand
    u, w = np.linspace(-1.27, 3., 40), np.linspace(-5.95, 5.95, 110); U, Y = np.meshgrid(u, w, indexing="ij"); dik = (.52 if dicht else .30) * np.minimum(1, np.minimum((U + 1.30) / .22, (5.99 - np.abs(Y)) / .22)) ** .5 * (.86 + .3 * fbm(U * .9 + 4, Y * .9, 5, 3)); Z = np.vectorize(rf)(U) + .17 + dik; rand = .10 * vnoise(Y * 1.7, 0 * Y, 3) * (U < -1.2); vb = np.stack([U - rand, Y, Z], -1).reshape(-1, 3); snw("daksneeuw", (vb, quads(40, 110))); snw("dakrand", merge([tube(np.stack([0 * w - 1.25 - .06 * vnoise(w * 1.7, 0 * w, 3), w, 0 * w + rf(-1.2) + .28 + (.10 if dicht else 0)], 1), .15 if dicht else .11, 10)])); snw("dakachter", dk(.4, .18, -1.1, 5.9), None, False)
    # deur en ramen
    DY = .9; put("deur", box(.10, 1.0, 2.05, (-.04, DY, 1.02)), plank("deurm", "#3E2A1C", "#5A3F2A", .16, 1)); put("deurlijst", merge([box(.14, .12, 2.2, (-.05, DY + q, 1.08)) for q in (-.57, .57)] + [box(.14, 1.26, .12, (-.05, DY, 2.13))]), dnk); ws = (-3.4, -1.35, 3.3)
    for y in ws: put("ruit", box(.06, 1.05, .95, (-.02, y, 1.5)), ggl); put("kozijn", merge([box(.12, 1.22, .10, (-.04, y, 1.5 + q)) for q in (-.52, .52)] + [box(.12, .10, 1.1, (-.04, y + q, 1.5)) for q in (-.57, .57)] + [box(.09, .05, .95, (-.04, y, 1.5)), box(.09, 1.05, .05, (-.04, y, 1.5))]), wit)
    B = M0 @ T_(-1.32, .3, rf(-1.2) - .20); pmesh("naambord", *extrude([(-1.95, -.27), (1.95, -.27), (1.95, .27), (-1.95, .27)], .06), dnk, B); text("BERGHÜTTE", .40, wit, B @ T_(-.035, 0, 0))
    put("schoorsteen", box(.75, .75, 2.2, (3.6, -3., 4.6)), steen); snw("schoorsneeuw", box(.8, .8, .16, (3.6, -3., 5.76)), None, False); D = dict(M0=M0, xy=xy, gr=gr, hl=hl, b0=b0, rf=rf, DY=DY, put=put, snw=snw, schoor=M0 @ V((3.6, -3., 5.9)))
    if dicht:
        ow = plank("oudhout", "#7B6A58", "#A08D78", .4, 0); pk = []
        for y in ws: pk += [(b @ np.array(Rx(g).to_3x3()).T + (-.16 - .04 * i, y, z), f) for i, (g, z) in enumerate(((.16, 1.78), (-.11, 1.45), (.07, 1.16))) for b, f in [box(.045, 1.62, .20)]]
        pk += [(b @ np.array(Rx(g).to_3x3()).T + (-.15 - .04 * i, DY, z), f) for i, (g, z) in enumerate(((.42, 1.0), (-.42, 1.0))) for b, f in [box(.045, 1.75, .19)]]; put("planken", merge(pk), ow)
        C = M0 @ T_(-.30, DY + .03, 1.42) @ Rx(-.13); pmesh("dichtbord", *extrude([(-.78, -.27), (.78, -.27), (.78, .27), (-.78, .27)], .04), wit, C); pmesh("dichtrand", *extrude([(-.82, -.31), (.82, -.31), (.82, .31), (-.82, .31)], .03), fl("h-rood", "#C22A20"), C @ T_(.012, 0, 0)); text("CLOSED", .37, fl("h-rood2", "#C22A20"), C @ T_(-.024, 0, 0)); D["bord"] = C.translation
        r = np.random.default_rng(4); ij = []                # ijspegels aan de dakrand
        for y in np.arange(-5.7, 5.7, .13):
            if r.random() < .8: h = .10 + .55 * r.random() ** 2.2; v, f = lathe([(.030 + .02 * h, .02), (.020 + .012 * h, -h * .5), (.001, -h)], 7); ij.append((v + (-1.30 + .03 * r.random(), y + .05 * r.random(), rf(-1.2) + .12), f))
        n = NT("ijs"); put("ijs", merge(ij), n.done(n.n("BsdfPrincipled", {"Base Color": lin("#CFE3F5"), "Roughness": .08, "Transmission Weight": .55, "IOR": 1.31}).outputs[0]), None, True)
        x, y = np.linspace(-3.6, .1, 60), np.linspace(-6.5, 6.5, 150); X, Y = np.meshgrid(x, y, indexing="ij"); hh = .98 * np.exp(-((X + .0) / 1.05) ** 2) * (.72 + .55 * fbm(X * .5, Y * .45, 3, 3)) * (1 - .55 * np.exp(-((Y - DY) / .8) ** 2)) * np.clip((6.5 - np.abs(Y)) / 1.2, 0, 1) * (1 - .55 * np.exp(-(((Y + 1.75) / .7) ** 2)))
        gx = [gr(p, 0) for p in x]; snw("duin", (np.stack([X, Y, np.array(gx)[:, None] - .05 + hh], -1).reshape(-1, 3), quads(60, 150)))
    return D
def zitter(jk, tr, hl, arms=None, st=.022, sneeuw=False):   # iemand op een bank: kijkt langs +x, zitvlak op z = .46
    arms = arms or [((.10, .31, .84), (.38, .20, .84)), ((.10, -.31, .84), (.38, -.20, .84))]; bb = ((-.4, .8), (-.6, .6), (-.05, 1.7)); mt = lambda n, c, ro=.7: fl("z-" + n, c, ro); kr = lambda G: .007 * np.sin(G[..., 2] * 42 + 5 * np.sin(G[..., 1] * 9)); o = []
    legs = [(P_((-.02, .10 * q, .56), (.42, .13 * q, .56), (.46, .14 * q, .12)), (.125, .100, .075)) for q in (1, -1)]; body = [(P_((-.03, .05 * q, .60), (0, .05 * q, .82), (.02, .05 * q, 1.06)), (.150, .150, .142)) for q in (1, -1)] + [(P_((.02, .15, 1.09), (.02, -.15, 1.09)), (.088, .088)), (P_((.03, 0, 1.12), (.05, 0, 1.24)), (.10, .085))] + [(P_((.02, .18 * q, 1.10), e, h), (.080, .067, .052)) for q, (e, h) in zip((1, -1), arms)]
    zw = [(P_((.44, .14 * q, .07), (.60, .14 * q, .06), (.46, .14 * q, .26)), (.062, .056, .069)) for q in (1, -1)] + [(P_(h, np.array(h) + (.05, 0, .01)), (.056, .050)) for e, h in arms]; parts = [("broek", legs, tr, kr), ("jas", body, jk, kr), ("zwart", zw, "#15171B", None), ("helm", [(P_((.03, 0, 1.40), (.06, 0, 1.43)), (.128, .126))], hl, None), ("huid", [(P_((.075, 0, 1.325), (.100, 0, 1.345)), (.078, .078)), (P_((.150, 0, 1.345), (.185, 0, 1.335)), (.015, .014))], "#D9A07C", None)]
    for nm, pr, c, nz in parts:
        v, f = sdf_mesh(pr, bb, st, .03, nz); o.append(mesh("zit", v, f, mt(nm, c)))
        if sneeuw and nm in ("jas", "helm"):                # laag sneeuw die de vorm volgt: boven op helm, schouders en armen, en in vlekken op de borst
            d = o[-1].data; no = np.zeros(len(v) * 3, np.float32); d.vertex_normals.foreach_get("vector", no); no = no.reshape(-1, 3); g = 1.25 * no[:, 2] + 2.6 * (fbm(v[:, 0] * 9 + v[:, 2] * 7 + 3, v[:, 1] * 9 + v[:, 2] * 6, 8, 3) - .5) + (.35 if nm == "helm" else -.12) - .25; k = np.clip(g / .35, 0, 1); k = k * k * (3 - 2 * k); o.append(mesh("zit", v + no * (-.010 + (.050 if nm == "helm" else .036) * k)[:, None], f, mt("sneeuw", "#F6F9FC", .85)))
    v, f = lathe([(.001, -.02), (.098, -.02), (.10, .02), (.001, .02)], 24); o.append(mesh("zit", v @ np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]) * np.array([1.3, 1., .62]) + (.165, 0, 1.41), f, mt("bril", "#B8521A", .10))); return o
def parasol(M, c, r=1.6, h=2.55):
    k = 8; a = np.arange(k + 1) * tau / k; top = np.array([[0, 0, h + .42]]); rim = np.stack([r * np.cos(a[:k]), r * np.sin(a[:k]), 0 * a[:k] + h], 1); val = rim + (0, 0, -.17); v = np.vstack([top, rim, val]); f = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [(1 + i, 1 + k + i, 1 + k + (i + 1) % k) for i in range(k)] + [(1 + i, 1 + k + (i + 1) % k, 1 + (i + 1) % k) for i in range(k)]; n = NT("doek"); n.done(n.n("MixShader", {0: .35, 1: n.n("BsdfDiffuse", {0: lin(c)}).outputs[0], 2: n.n("BsdfTranslucent", {0: lin(c)}).outputs[0]}).outputs[0]); o = [mesh("parasol", v, np.array(f), n.m, smooth=False), mesh("parasol", *tube(np.array([[0, 0, 0], [0, 0, h + .46]]), .028, 10, (1, 0, 0)), fl("paal", "#D9CDB8"))]; [setattr(q, "matrix_world", M) for q in o]
def tafel(put, x, y, z, hm, mm, r, lx=.76, ly=1.9):         # tafel met twee banken, borden en mokken
    top = [box(lx, ly, .05, (x, y, z + .735)), box(lx * .8, .08, .72, (x, y - ly * .36, z + .36)), box(lx * .8, .08, .72, (x, y + ly * .36, z + .36))]; [top.extend([box(.30, ly, .05, (x + s * (lx / 2 + .33), y, z + .44)), box(.24, .07, .42, (x + s * (lx / 2 + .33), y - ly * .36, z + .21)), box(.24, .07, .42, (x + s * (lx / 2 + .33), y + ly * .36, z + .21))]) for s in (-1, 1)]; put("tafel", merge(top), hm)
    bo = lathe([(.001, .010), (.075, .010), (.115, .026), (.117, .022), (.07, .0), (.001, .0)], 24); mo = lathe([(.001, 0), (.038, 0), (.040, .095), (.034, .095), (.034, .02), (.001, .02)], 16); put("servies", merge([(b[0] + (x + s * .22, y + q + .04 * r.random(), z + .762), b[1]) for s in (-1, 1) for q in (-.55, 0., .55) for b in (bo, (mo[0] + (0, .19, 0), mo[1]))]), mm, None, True)
# ---------------------------------------------------------------- deel 1: "I know a good place"
TV = 6.52                                                   # de plak sneeuw raakt hem
def h1():
    dal(); zon(118, 30); lw = lambda s: 1.0 * sin((s - 76) / 9.) * (1 - zs(seg(s, 80, 108))); pan = lambda t: sm(seg(t, 4.30, 4.62)) * (1 - sm(seg(t, 5.38, 5.70)))
    ik, P3, pl, zz, at, hd, ht, _, S1, _ = basis([0, 1.4, 2.6, 4.5, 4.7], [11., 11., 8.6, 0, 0], SS - 43.8, lw, lambda t: 18. + 5. * sm(seg(t, 2.6, 4.2)) + 34 * pan(t) + 9 * sm(seg(t, 5.4, 5.8))); A = hut(pl, zz, hd, True); licht_(118, 34, "#E9EEF5", .55, .17); print("stop", S1, flush=True); M0 = A["M0"]
    rood = mens(RD, "#20242B", "#F2F4F6", los=(-1,)); sta = mens(RD, "#20242B", "#F2F4F6", True, (1, -1), "wa"); RX, RY = -1.62, -1.75; R0 = A["xy"](RX, RY); z0 = zz(*R0); TR = 4.0; rn = lambda t: SS - 39.2 + 11.4 * t - max(0, t - 2.6) ** 2 * 4.07; r_e = rn(TR)
    def pr(t): s = rn(min(t, TR)); k = zs(seg(s, r_e - 34, r_e)); a = pl(s, .5 * sin(s / 7.5) - .25); e = (R0[0] + cos(A["hl"]) * (s - r_e), R0[1] + sin(A["hl"]) * (s - r_e)); x, y = mix(a[0], e[0], k), mix(a[1], e[1], k); return x, y, zz(x, y)
    vr = vriend(); sx, sy = np.meshgrid(np.linspace(-1.05, 1.05, 26), np.linspace(-1.6, 1.6, 40), indexing="ij"); e_ = np.minimum(1, np.minimum((1.05 - np.abs(sx)) / .3, (1.6 - np.abs(sy)) / .35)); zp = .50 * np.maximum(0, e_) ** .5 * (.75 + .5 * fbm(sx * 1.6 + 3, sy * 1.6, 9, 3)); pv = np.vstack([np.stack([sx, sy, zp], -1).reshape(-1, 3), np.stack([sx, sy, -.03 + 0 * sx], -1).reshape(-1, 3)]); pf = quads(26, 40); plak = A["snw"]("plak", (pv, np.vstack([pf, pf[:, ::-1] + 1040])))
    hp = lathe([(.001, .62), (.35, .56), (.62, .40), (.86, .16), (1.25, -.05)], 40); hv = hp[0] * (1 + .30 * (fbm(hp[0][:, 0] * 2 + 9, hp[0][:, 1] * 2, 4, 3) - .5))[:, None]; hoop = A["snw"]("hoop", (hv, hp[1])); rn_, sp = spatten(4600, 31, .014, .105); mist(); DP = T_(R0[0], R0[1], z0 - 4.); FR = V((R0[0], R0[1], z0 + 1.35)); MID = M0 @ V((-.5, -.2, 1.9)); BD = A["bord"]; donker()
    def go(t):
        setv("mist", mix(mix(.020, .052, sm(seg(t, .3, 2.2))), .040, sm(seg(t, 3., 4.6))))
        def blik(t, eye, h):
            r = pr(t); yw = mix(h, naar(eye, r), .6); yw = mix(yw, naar(eye, MID), zs(seg(t, 2.0, 3.6))); hk = lambda p: -math.atan2(p.z - eye.z, math.hypot(p.x - eye.x, p.y - eye.y)); n_ = mix(.10, -.09, zs(seg(t, 2.2, 4.0))); k = pan(t); f = sm(seg(t, 5.38, 5.75)); yw = mix(yw, naar(eye, BD), k) if t < 5.38 else mix(naar(eye, BD), naar(eye, FR), f); n_ = mix(n_, hk(BD) - .05, k) if t < 5.38 else mix(hk(BD) - .05, hk(FR) - .10, f); sk = math.exp(-max(0, t - TV) * 7) * (t > TV); return yw + .010 * sk * sin(t * 70), n_ + .016 * sk * sin(t * 83), 0.
        ik(t, blik); arm_ = lambda q: Ry(mix(1.75, -.05 + .22 * sin(t * 11), 1 - seg(t, 2.1, 2.6))) @ Rx(-.12)
        if t < TR - .1: rijd(rood, pr, t, arm_); zet(sta, DP)
        elif t < 4.52: x, y, z = pr(t); zet(rood, T_(x, y, z) @ Rz(A["hl"]), arm_); zet(sta, DP)
        else: zet(rood, DP)
        geraakt = NU[0] >= TV; tk = A["hl"] + pi + .12
        if t >= 4.52 and not geraakt: sh = sm(seg(t, 5.72, 5.92)); zet(sta, T_(R0[0], R0[1], z0 + .035 * sh) @ Rz(tk) @ Rx(.06 * sh * sin(t * 2.4)), lambda q: Rx(-q * mix(2.86, 2.05, sh)))
        elif geraakt: zet(sta, DP)
        q_ = math.exp(-max(0, t - TV - .05) * 6); [setattr(o, "matrix_world", T_(R0[0], R0[1], z0 - .16 * q_) @ Rz(tk) @ Rx(.03 * sin((t - TV) * 9) * q_) if geraakt else WEG) for o in vr]; hoop.matrix_world = T_(R0[0], R0[1], z0 - .10 - .4 * q_) @ Matrix.Diagonal((1.15, 1.15, 1.15, 1)) if geraakt else WEG
        # de plak glijdt van het dak en valt
        g = max(0, t - 5.50); x_ = .75 - .5 * 7. * g * g; te = math.sqrt(2 * 1.95 / 7.); v_ = 7. * te
        if x_ > -1.20: L_ = T_(x_, RY, A["rf"](x_) + .40) @ Ry(-math.atan(.5))
        else: d = g - te; L_ = T_(-1.20 - v_ * .22 * d, RY, A["rf"](-1.2) + .40 - .5 * v_ * d - 4.9 * d * d) @ Ry(-math.atan(.5) - 1.6 * d)
        plak.matrix_world = WEG if geraakt else M0 @ L_
        tb = t - TV; a_ = rn_[:, 0] * tau; hf = rn_[:, 2]; br_ = np.sqrt(rn_[:, 4]) * (1 - .75 * hf ** 1.6); vh = .4 + 4.2 * rn_[:, 1] ** 1.5; W_ = np.stack([R0[0] + (.8 * br_ + vh * tb) * np.cos(a_), R0[1] + (1.35 * br_ + vh * tb) * np.sin(a_), z0 + .05 + 2.25 * hf + (-1.2 + 4.0 * rn_[:, 3]) * tb - 4.9 * tb * tb], 1); W_[(W_[:, 2] < z0 - .1) | (tb < 0)] = (0, 0, -900); sp(W_)
    return go
# ---------------------------------------------------------------- deel 2: de route naar het terras
def terras(A, r):
    put, M0 = A["put"], A["M0"]; hm = plank("vlonder", "#A9805A", "#CDA67C", .15, 1); tm = plank("tafelhout", "#B98550", "#DDB17C", .19, 1); mm = fl("servies", "#F4F1EA", .25); kl = lambda c, n="k": fl(n, c, .5); put("vlonder", merge([box(7.6, 11.4, .9, (-4.0, -.3, -.33))]), hm); Z = .12
    G = [("#2F7FC2", "#1F2A38", "#F2F4F6"), ("#E8782A", "#2A2E35", "#16181C"), ("#D64B8A", "#E8E4DA", "#F2F4F6"), ("#2FA98C", "#20242B", "#E9C23A"), ("#F0F0EC", "#303B4C", "#B8342B"), ("#7A4FC0", "#1C1F25", "#D9DEE5")]; pr = [zitter(*g, st=.032) for g in G]; plek = []
    for i, (x, y, c) in enumerate(((-2.4, -3.3, "#D9332B"), (-2.5, 3.6, "#F5B81E"), (-5.6, -3.9, "#F4EFE4"), (-5.7, 3.3, "#D9332B"))):
        tafel(put, x, y, Z, tm, mm, r); parasol(M0 @ T_(x, y, Z), c); plek += [(x + s * .71, y + q, 0 if s < 0 else pi) for s in (-1, 1) for q in (-.55, .5)]
    plek += [(-3.9 + s * .71, .15 + y, 0 if s < 0 else pi) for s in (-1, 1) for y in (-.55, .5)]
    for k, (x, y, h) in enumerate(plek):
        if k in (3, 8, 13): continue
        for o in pr[(k * 5 + k // 3) % 6]: o2 = obj("gast", o.data); o2.matrix_world = M0 @ T_(x, y, Z) @ Rz(h + r.uniform(-.25, .25))
    for q in pr:
        for o in q: bpy.data.objects.remove(o)
    tafel(put, -3.9, .15, Z, tm, mm, r)
    # skirek, vlaggetjes en een bord met het menu
    sk = []; cs = ("#D9332B", "#F0A21E", "#2F7FC2", "#F4F4F0", "#2FA98C"); put("rek", merge([box(.08, 3.2, .08, (-9.1, 4.6, .95 + A["gr"](-9.1, 4.6)))] + [box(.09, .09, 1.6, (-9.1, 4.6 + q, .3 + A["gr"](-9.1, 4.6))) for q in (-1.5, 1.5)]), hm)
    for i in range(14): put("rekski", box(.02, .085, 1.72, (0, 0, .86)), kl(cs[i % 5], "sk"), T_(-9.22, 3.15 + .22 * i, A["gr"](-9.1, 4.6) - .12) @ Ry(.10) @ Rx(.03 * (-1) ** i))
    ps = [(-7.6, -5.8), (-7.6, 5.2), (-1.1, 5.6), (-1.1, -5.9)]; put("vlagpaal", merge([tube(np.array([[x, y, 0], [x, y, 3.1]]), .035, 8, (1, 0, 0)) for x, y in ps[:2]]), hm); vl = {c: [] for c in cs}; ln = []
    for (x0, y0, z0_), (x1, y1, z1_) in (((-7.6, -5.8, 3.05), (-1.2, -5.8, 2.6)), ((-7.6, 5.2, 3.05), (-1.2, 5.7, 2.6)), ((-7.6, 5.2, 3.05), (-1.2, -1.2, 2.75)), ((-7.6, -5.8, 3.05), (-1.2, .8, 2.75))):
        u = np.linspace(0, 1, 23); X = np.stack([x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0_ + (z1_ - z0_) * u - 4 * .35 * u * (1 - u)], 1); ln.append(tube(X, .008, 5)); d = (X[-1] - X[0]) / np.linalg.norm(X[-1] - X[0]) * .10
        for i in range(1, 22): vl[cs[i % 5]].append((np.array([X[i] - d, X[i] + d, X[i] + (0, 0, -.24)]), np.array([(0, 1, 2)])))
    put("lijn", merge(ln), fl("lijnm", "#F4F1EA")); [put("vlaggen", merge(v), kl(c, "vl")) for c, v in vl.items()]; return Z
def h2():
    dal(); zon(*ZON[:2]); s0 = 57.; lw = lambda s: 1.5 * sin((s - s0) / 8.4 + .4) * (1 - zs(seg(s, 72, 106))); ik, P3, pl, zz, at, hd, ht, _, S1, field = basis([0, 3.0, 5.4, 6.], [11.8, 11.2, 2.2, 2.], s0, lw, lambda t: 18. + 5 * sm(seg(t, 3., 5.2))); A = hut(pl, zz, hd, False); licht_(*ZON); print("stop", S1, flush=True); r = np.random.default_rng(6); terras(A, r); rook = damp("rook", 9, "#EEF2F7", .55, .8)
    Z = zuil("#FFB31A", True); vl = [o for o in bpy.data.objects if o.name.split(".")[0] == "speld"][-1]; mw = vl.data.materials[0]; qd = lambda y0, y1, z0, z1: (np.array([(-.04, y0, z0), (-.04, y1, z0), (-.04, y1, z1), (-.04, y0, z1)]), np.array([(0, 1, 2, 3)])); o = mesh("bestek", *merge([qd(.20, .29, -.56, .10), qd(.09, .40, .04, .14)] + [qd(.09 + .1225 * i, .09 + .1225 * i + .065, .12, .56) for i in range(3)] + [qd(-.31, -.21, -.56, .02), (np.array([(-.04, -.31, 0), (-.04, -.13, 0), (-.04, -.15, .40), (-.04, -.31, .58)]), np.array([(0, 1, 2, 3)]))]), mw, smooth=False); vl.data = o.data; bpy.data.objects.remove(o); vt_ = A["M0"] @ V((2.4, .3, 4.9))
    e_s = SS - 7.9; sl_ = np.arange(s0 - 4, e_s, .25); C = np.array([pl(k, lw(k)) for k in sl_]); hx = np.array([ht(k) for k in sl_]); rows = []
    for k in np.linspace(-.10, .10, 7): X, Y = C[:, 0] - np.sin(hx) * k, C[:, 1] + np.cos(hx) * k; rows.append(np.stack([X, Y, field(X, Y)[0] + .035], 1))
    n = NT("route"); u, v_ = n.at("u"), n.at("v"); g = n.n("Value"); g.name = "groei"; g2 = n.n("Value"); g2.name = "skier"; al = n.ma("MULTIPLY", n.n("MapRange", {0: n.ma("ABSOLUTE", v_), 1: .30, 2: 1., 3: .95, 4: 0.}).outputs[0], n.n("MapRange", {0: n.ma("SUBTRACT", g.outputs[0], u), 1: 0., 2: 5.}).outputs[0]); al = n.ma("MULTIPLY", al, n.n("MapRange", {0: n.ma("SUBTRACT", u, g2.outputs[0]), 1: 1.9, 2: 5., 3: 0., 4: .95}).outputs[0])
    n.done(n.n("MixShader", {0: al, 1: n.n("BsdfTransparent").outputs[0], 2: n.n("Emission", {0: lin("#FF8E08"), 1: 1.12}).outputs[0]}).outputs[0]); mesh("route", np.stack(rows, 1).reshape(-1, 3), quads(len(sl_), 7), n.m, u=np.repeat(sl_, 7), v=np.tile(np.linspace(-1, 1, 7), len(sl_))); donker(); nd = n.m.name; MID = A["M0"] @ V((-2., -.2, 2.0))
    def blik(t, eye, h): return mix(mix(h, naar(eye, MID), .55), naar(eye, MID), zs(seg(t, 2.6, 4.4))), mix(.12, -.04, zs(seg(t, 2.4, 4.6))), 0.
    def go(t):
        s, v, eye, _ = ik(t, blik); uit = 1 - seg(t, 3.0, 3.6); Z(vt_, eye, .27, 1.12 * eo((t - .30) / .42) * uit if t > .30 and uit > 0 else 0, 1.5, .020); rook(t, A["schoor"], 3.6, .35, 1.5, .16, (-.6, 1.6)); nn = bpy.data.materials[nd].node_tree.nodes; nn["skier"].outputs[0].default_value = s; nn["groei"].outputs[0].default_value = mix(s0 - 4, e_s + 6, seg(t, .75, 1.8))
    return go
# ---------------------------------------------------------------- deel 3: aan tafel, met uitzicht en fondue
PL = 1.95                                                   # de rode ploft op de bank
def h3():
    dal(); zon(132, 34); ik, P3, pl, zz, at, hd, ht, _, S1, _ = basis([0, 1], [0, 0], 50., lambda s: 0.); leeg(); licht_(138, 34, "#FFF0D8", 3.9, .095); c0 = pl(50, 0); a = pl(75, 0); hl = math.atan2(a[1] - c0[1], a[0] - c0[0]); b0 = max(zz(*pl(s, l)) for s in (46, 48, 50) for l in (-3, 0, 3)) + .15; M0 = T_(c0[0], c0[1], b0) @ Rz(hl)
    for o in list(bpy.data.objects):
        if o.name.split(".")[0] in ("ski", "stok", "stokg", "stokt", "spat"): o.hide_render = True
    hands, arms, cufs, pol = ([o for o in bpy.data.objects if o.name.split(".")[0] == k] for k in ("hand", "arm", "cuff", "stok"))
    def put(nm, vf, m, M=None, s_=False): o = mesh(nm, *vf, m, smooth=s_); o.matrix_world = M0 @ M if M else M0; return o
    hm, tm = plank("vlonder", "#A9805A", "#CDA67C", .15, 1), plank("tafelhout", "#A8713E", "#D9A870", .16, 1); put("vlonder", box(6.4, 9., .16, (-.4, 0, -.08)), hm); put("hek", merge([box(.07, 9., .10, (2.75, 0, 1.0)), box(.05, 9., .07, (2.75, 0, .55))] + [box(.09, .09, 1.05, (2.75, y, .5)) for y in np.arange(-4.4, 4.5, 1.46)]), hm); put("tafelblad", box(1.02, 2.3, .055, (.22, 0, .735)), tm); put("bank", merge([box(.32, 2.3, .05, (1.13, 0, .44)), box(.28, .07, .42, (1.13, -.85, .21)), box(.28, .07, .42, (1.13, .85, .21))]), tm)
    vl = [zitter("#F5B81E", "#2F3A48", "#3C4756", [((.10, .31, .84), (.36, .22, .86)), ((.14, -.30, .92), (.34, -.16, 1.04))], .016), zitter("#1FA86B", "#1C1F25", "#E8EBEF", None, .016)]; RM = zitter(RD, "#20242B", "#F2F4F6", [((.14, .29, .90), (.33, .10, 1.02)), ((.14, -.29, .90), (.33, -.10, 1.02))], .016, True); FY = (.62, .0)
    # de pan met kaas, op een brandertje
    px, py, pz = .16, .0, .765; rd = fl("pan", "#C8281E", .22); zw = fl("h-zwart", "#17181B", .4); ms = fl("messing", "#C9A45A", .25, .9); put("rechaud", merge([tube(np.array([[px + .13 * cos(q), py + .13 * sin(q), pz], [px + .11 * cos(q), py + .11 * sin(q), pz + .10]]), .008, 8) for q in (.5, 2.6, 4.7)]), zw, None, True)
    PM = T_(px, py, pz + .10); put("pan", lathe([(.001, 0), (.120, 0), (.150, .022), (.163, .065), (.158, .108), (.166, .120), (.157, .124), (.147, .112), (.150, .065), (.12, .02), (.001, .015)], 64), rd, PM, True); put("steel", tube(np.array([[-.02, -.155, .085], [-.04, -.24, .10], [-.06, -.36, .115]]), [.018, .015, .019], 14), rd, PM, True); put("brander", lathe([(.001, 0), (.05, 0), (.052, .035), (.02, .045), (.001, .045)], 24), ms, T_(px, py, pz), True)
    vm = NT("vlam"); put("vlam", lathe([(.001, 0), (.014, .012), (.010, .035), (.001, .055)], 14), vm.done(vm.n("Emission", {0: lin("#6FA8FF"), 1: 3.}).outputs[0]), T_(px, py, pz + .045), True)
    q, a = np.linspace(0, 1, 30), np.linspace(0, tau, 73)[:-1]; R_, A_ = np.meshgrid(q * .150, a, indexing="ij"); X, Y = R_ * np.cos(A_), R_ * np.sin(A_); rg = np.random.default_rng(3); H_ = .006 * fbm(X * 22 + 4, Y * 22, 3, 3)
    for _ in range(26): bx, by, br = *(rg.uniform(-.12, .12, 2)), rg.uniform(.006, .016); H_ += .55 * br * np.exp(-(((X - bx) ** 2 + (Y - by) ** 2) / br ** 2) ** 2)
    kn = NT("kaas"); no = kn.n("TexNoise", {"Vector": kn.n("TexCoord").outputs["Object"], "Scale": 26., "Detail": 4.}).outputs[0]; km = kn.done(kn.n("BsdfPrincipled", {"Base Color": kn.n("Mix", {0: no, 6: lin("#F0AE2C"), 7: lin("#FFD974")}, data_type="RGBA").outputs[2], "Roughness": .22, "Subsurface Weight": .25, "Subsurface Radius": (.02, .012, .004), "Coat Weight": .4}).outputs[0]); i = np.arange(29)[:, None] * 72; j = np.arange(72)[None]; j2 = (j + 1) % 72; put("kaas", (np.stack([X, Y, H_ + .094], -1).reshape(-1, 3), np.stack([i + j, i + 72 + j, i + 72 + j2, i + j2], -1).reshape(-1, 4)), km, PM, True)
    # brood in een mandje, borden, mokken
    def brood(s=.034): r2 = s * .32; return sdf_mesh([(P_((-s * .5, y, z), (s * .5, y, z)), (s * .5, s * .5)) for y in (-s * .4, s * .4) for z in (-s * .4, s * .4)], ((-s * 1.6, s * 1.6),) * 3, s / 9, .004, lambda G: .0016 * (vnoise(G[..., 0] * 420 + G[..., 2] * 300, G[..., 1] * 420, 2) - .5))
    bn = NT("brood"); tc = bn.n("TexCoord").outputs["Object"]; nb = bn.n("TexNoise", {"Vector": tc, "Scale": 90., "Detail": 5.}).outputs[0]; kst = bn.n("MapRange", {0: bn.n("SeparateXYZ", {0: tc}).outputs[2], 1: .008, 2: .016}).outputs[0]; bm = bn.done(bn.n("BsdfPrincipled", {"Base Color": bn.n("Mix", {0: kst, 6: lin("#F3DDAF"), 7: lin("#A9622A")}, data_type="RGBA").outputs[2], "Roughness": .8, "Normal": bn.n("Bump", {"Height": nb, "Strength": .7, "Distance": .004}).outputs[0]}).outputs[0]); bv = brood(); b1 = mesh("brok", *bv, bm); mx, my = .02, .56
    w = np.linspace(0, tau, 49); put("mand", merge([tube(np.stack([(.13 + .012 * k) * np.cos(w), (.17 + .012 * k) * np.sin(w), 0 * w + .012 + .018 * k + .004 * np.sin(w * 12 + k * pi)], 1), .010, 7) for k in range(4)] + [(np.array([(-.12, -.16, .006), (.12, -.16, .006), (.12, .16, .006), (-.12, .16, .006)]), np.array([(0, 1, 2, 3)]))]), plank("riet", "#8E6233", "#C99A5C", .02, 2), T_(mx, my, .765), True)
    for k in range(26): o = obj("brokje", b1.data); o.matrix_world = M0 @ T_(mx + rg.uniform(-.09, .09), my + rg.uniform(-.125, .125), .765 + .03 + .032 * (k // 11)) @ Rz(rg.uniform(0, 6)) @ Rx(rg.uniform(-.7, .7)) @ Ry(rg.uniform(-.7, .7))
    bo = lathe([(.001, .010), (.075, .010), (.115, .026), (.117, .022), (.07, .0), (.001, .0)], 40); mm = fl("servies", "#F4F1EA", .22); put("borden", merge([(bo[0] + p, bo[1]) for p in ((-.16, .06, .765), (.52, .66, .765), (.52, .05, .765), (.52, -.66, .765))]), mm, None, True); mk = lathe([(.001, 0), (.040, 0), (.043, .10), (.036, .10), (.036, .085), (.001, .085)], 32); oor = tube(np.stack([0 * w, .043 + .028 * np.sin(w / 2), .05 + .03 * np.cos(w / 2)], 1), .007, 8, (1, 0, 0)); put("mokken", merge([(v + p, f) for p in ((.40, .30, .765), (.42, -.30, .765), (-.08, -.42, .765)) for v, f in (mk, oor)]), fl("mok", "#1D5FA8", .25), None, True)
    # jouw vork met brood; de kaas trekt een draad
    vk = mesh("vork", *merge([tube(np.array([[0, 0, .10], [0, 0, -.30]]), .0032, 8, (1, 0, 0))] + [tube(np.array([[0, y, -.30], [0, y, -.345]]), .0018, 6, (1, 0, 0)) for y in (-.006, .006)]), fl("rvs", "#C6CCD3", .2, 1.)); gp = mesh("vork", *lathe([(.001, .13), (.009, .125), (.010, .06), (.007, .0), (.001, .0)], 14), fl("greepje", "#7A4A22")); hap = mesh("hap", bv[0] * 1.08, bv[1], bm); kv, kf = sdf_mesh([(P_((-.012, 0, -.008), (.012, 0, -.012)), (.030, .030)), (P_((0, .004, -.02), (.002, .004, -.052)), (.020, .006))], ((-.06, .06), (-.06, .06), (-.08, .05)), .003, .008); kap = mesh("hap", kv, kf, km); dr = mesh("draad", *lathe([(.007, 0), (.0022, .25), (.0018, .6), (.004, 1.)], 10), km); stoom = damp("stoom", 10, "#FFFFFF", .55, .95)
    # de boterham van de rode, een parasol aan de zijkant
    bt = [mesh("boter", *box(.018, .15, .12, (.012 * s, 0, 0)), fl("bruin", "#A8763F", .85), smooth=False) for s in (-1, 1)] + [mesh("boter", *box(.010, .16, .105), fl("beleg", "#E58A8A", .5), smooth=False)]; parasol(M0 @ T_(1.9, 2.75, 0), "#D9332B", 1.5, 2.35); rn_, sp = spatten(1100, 44, .004, .022); donker(); BK = M0 @ T_(-.70, 0, -.36); hh = lambda t, K, W_: [float(np.interp(sm(0) + t, K, [w_[i] for w_ in W_])) for i in range(3)]
    def vloei(t, K, W_):                                    # vloeiend van punt naar punt
        for k in range(len(K) - 1):
            if t <= K[k + 1]: u = zs(seg(t, K[k], K[k + 1])); return [mix(W_[k][i], W_[k + 1][i], u) for i in range(3)]
        return list(W_[-1])
    for o in bpy.data.objects:
        if o.name.startswith("spat"): o.hide_render = False
    def go(t):
        eye = (M0 @ T_(-.60 + .006 * sin(t * 1.1), .02 + .008 * sin(t * .9), 1.30)).translation; om = zs(seg(t, 2.7, 4.3)); kr = zs(seg(t, 1.5, 2.0)) * (1 - zs(seg(t, 2.6, 3.4))); camset(Matrix.Translation(eye) @ Rz(hl - .13 * kr + .008 * sin(t * .8)) @ Ry(mix(.23, .04, om) - .08 * kr + .006 * sin(t * 1.3)), 25.)
        T = vloei(t, [.0, .50, .90, 1.35, 1.95], [(px - .06, py - .04, 1.08), (px - .01, py - .02, .940), (px + .01, py + .01, .940), (px - .08, py - .05, 1.08), (-.13, -.13, .90)]); u_ = zs(seg(t, 1.25, 1.95)); tp_ = (.85 + mix(.90, 1.02, u_)) / 1.5; H1 = Rz(mix(.62, .85, u_)); ar = (H1 @ Rx(-.16) @ Ry(.85 - 1.5 * tp_)) @ V((0, 0, -.335)); H0 = V(T) - ar          # T = waar het stuk brood is
        hold(1, M0 @ T_(*H0) @ H1, BK, -1, tp_, hands, arms, cufs, pol); k_ = pol[1].matrix_world; vk.matrix_world = k_; gp.matrix_world = k_ @ T_(0, 0, -.02); hap.matrix_world = k_ @ T_(0, 0, -.335); tip = (k_ @ V((0, 0, -.335)))
        kap.matrix_world = T_(*tip) @ Rz(hl) if t > .62 else WEG; pk_ = (M0 @ PM @ V((0, 0, .098))).z; ho = tip.z - .05 - pk_; dk_ = 1 - sm(seg(t, 1.35, 1.75)); dr.matrix_world = T_(tip.x, tip.y, pk_) @ Matrix.Diagonal((dk_, dk_, ho, 1)) if t > .95 and ho > .004 and dk_ > .02 else WEG
        hold(0, M0 @ T_(-.30, .34, .84), BK, 1, .55, hands, arms, cufs, pol)
        for z_, (y, f) in zip(vl, ((FY[0], 1.), (FY[1], 2.4))):
            hp_ = .035 * bol(t, PL + .06, .07); M = M0 @ T_(1.13, y, hp_) @ Rz(pi - .10 * (y - .1) - .30 * sm(seg(t, 1.5, 1.8)) * (1 - sm(seg(t, 3., 3.6)))) @ Rx(.018 * sin(t * 2.1 + f)) @ Ry(.02 * sin(t * 1.7 + f))
            for o in z_: o.matrix_world = M
        q = seg(t, PL - .75, PL); y = mix(-2.7, -.60, 1 - (1 - q) ** 1.6); z = .40 * (1 - q ** 3) + .05 * abs(sin(q * 9)) * (1 - q) - .03 * bol(t, PL + .05, .05); MR = M0 @ T_(1.13, y, z) @ Rz(pi + .16 + .5 * (1 - q)) @ Rx(-.16 * sin(pi * q)) @ Ry(.02 * sin(t * 2.3))
        for o in RM: o.matrix_world = MR
        for o in bt: o.matrix_world = MR @ T_(.40, 0, 1.055) @ Rx(.05) @ Ry(.10)
        b_ = (M0 @ T_(1.13, -.60, 1.25)).translation; tb = t - PL; a_ = rn_[:, 0] * tau; vh = .2 + 1.1 * rn_[:, 1]; L = np.stack([b_.x + (.16 + vh * tb) * np.cos(a_), b_.y + (.16 + vh * tb) * np.sin(a_), b_.z + .35 * (rn_[:, 2] - .4) + (.2 + 1.5 * rn_[:, 3]) * tb - 4.9 * tb * tb], 1); L[(L[:, 2] < b0) | (tb < 0)] = (0, 0, -900); sp(L); stoom(t, M0 @ PM @ V((0, 0, .10)), .46, .05, .16, .42, (.03, .05))
    return go
NU = [0.]; _fr = N.frame                                    # wissel van houding per beeld, niet halverwege de bewegingsonscherpte (anders zie je een schim)
def frame(go, t, path): NU[0] = t; _fr(go, t, path)
N.frame = frame; N.SHOTS = dict(h1=7.2, h2=5.4, h3=6.2); N.FN = dict(h1=h1, h2=h2, h3=h3); N.MOVE = N.MOVE + ("vriend", "plak", "hoop", "zit", "vork", "hap", "draad", "boter")
S.cycles.transparent_max_bounces = 40; S.cycles.max_bounces = max(S.cycles.max_bounces, 6)     # stoom: veel doorzichtige plaatjes achter elkaar
if __name__ == "__main__": N.main()
