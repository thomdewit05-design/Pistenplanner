#!/usr/bin/env python3
"""Stop-motionfilm "One perfect day" (Instagram): een skigebied van papier, karton en hout bouwt zichzelf op tafel. Blender (Cycles), alleen code.

  ~/bl/v/bin/python tools/promo-paper.py <map> stills w:3.0 w:12      proefbeelden (seconde)
  ~/bl/v/bin/python tools/promo-paper.py <map> w:0-132 w:132-264      standen, 12 per seconde; wat er al is wordt overgeslagen

Eén doorlopend shot van 22 s. De tijden staan in promo_paper_times.py, zodat beeld en geluid (promo-paper-music.py) dezelfde lijst gebruiken. Teksten: store/video/promo-paper.html.
"""
import importlib.util, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_s = importlib.util.spec_from_file_location("night", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-night.py")); N = importlib.util.module_from_spec(_s); _s.loader.exec_module(N)
globals().update({k: v for k, v in vars(N).items() if not k.startswith("__")})
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from promo_paper_times import *
N.FPS = 12; N.BLUR = False; N.SHOTS = dict(w=DUR)
RNG = np.random.default_rng(7); T_ = lambda x, y, z: Matrix.Translation((x, y, z)); Sc = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
spring = lambda x, k=6.5, w=13.5: 0. if x <= 0 else 1 - math.exp(-k * x) * cos(w * x)       # klapt door en veert na
def drop(x, d=.25): return 0. if x >= 0 else (min(1, -x / d)) ** 2                           # valt en staat stil op tijd 0
CREAM, KRAFT, GREEN, RED_, BLUE_, GOLD_, NAVY = "#F3EADB", "#B98A5A", "#2F6B4F", "#D43B2F", "#2D74C9", "#F0A722", "#1D3350"

# ---------------------------------------------------------------- materialen
def paper(name, col, grain=1., crease=False, glow=None):
    n = NT(name); tc = n.n("TexCoord").outputs["Object"]; f = n.n("TexNoise", {"Vector": tc, "Scale": 26., "Detail": 8., "Roughness": .75}); g = n.n("TexNoise", {"Vector": n.n("Mapping", {"Vector": tc, "Scale": (9, 70, 40)}).outputs[0], "Scale": 1.6, "Detail": 4.})
    q = n.ma("ADD", n.ma("MULTIPLY", n.ma("SUBTRACT", f.outputs[0], .5), .34 * grain), n.ma("MULTIPLY", n.ma("SUBTRACT", g.outputs[0], .5), .16 * grain)); c = n.n("HueSaturation", {"Value": n.ma("ADD", 1., q), "Color": lin(col)}).outputs[0]; hgt = n.ma("ADD", f.outputs[0], g.outputs[0])
    if crease:                                              # versleten vouwen: lichter op de rand, met een donker lijntje
        b = n.at("b"); w = n.ma("ADD", b, n.ma("MULTIPLY", n.ma("SUBTRACT", f.outputs[0], .5), .03)); e = n.n("MapRange", {0: w, 1: .0, 2: .013, 3: 1., 4: 0.}).outputs[0]; c = n.n("Mix", {0: n.ma("MULTIPLY", e, .55), 6: c, 7: lin("#B9A98F")}, data_type="RGBA").outputs[2]; hgt = n.ma("ADD", hgt, n.ma("MULTIPLY", e, .8))
    p = n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .88, "Specular IOR Level": .18, "Sheen Weight": .15, "Normal": n.n("Bump", {"Height": hgt, "Strength": .32, "Distance": .02}).outputs[0]}); return n.done(p.outputs[0])
def wood(name, a, b, sc=1., rough=.5, planks=False, ax=(1, 9, 9)):
    n = NT(name); tc = n.n("TexCoord").outputs["Object"]; x = n.n("SeparateXYZ", {0: tc}); v = tc
    if planks: i = n.ma("FLOOR", n.ma("DIVIDE", x.outputs[1], 2.3)); v = n.n("VectorMath", {0: tc, 1: n.n("CombineXYZ", {0: n.ma("MULTIPLY", i, 7.31), 1: 0., 2: n.ma("MULTIPLY", i, 3.7)}).outputs[0]}, operation="ADD").outputs[0]
    m = n.n("Mapping", {"Vector": v, "Scale": tuple(q * sc for q in ax)}).outputs[0]; w = n.n("TexNoise", {"Vector": m, "Scale": .55, "Detail": 9., "Roughness": .62, "Distortion": .9}).outputs[0]; r = n.n("TexNoise", {"Vector": n.n("Mapping", {"Vector": v, "Scale": tuple(q * sc for q in (ax[0] * 2, ax[1] * 7, ax[2] * 7))}).outputs[0], "Scale": 1., "Detail": 3.}).outputs[0]
    f = n.n("MapRange", {0: n.ma("ADD", n.ma("MULTIPLY", w, .75), n.ma("MULTIPLY", r, .3)), 1: .36, 2: .70}).outputs[0]; c = n.n("Mix", {0: f, 6: lin(a), 7: lin(b)}, data_type="RGBA").outputs[2]; h = f
    if planks: g = n.ma("ABSOLUTE", n.ma("SUBTRACT", n.ma("FRACT", n.ma("DIVIDE", x.outputs[1], 2.3)), .5)); k = n.n("MapRange", {0: g, 1: .492, 2: .4985}).outputs[0]; c = n.n("Mix", {0: n.ma("MULTIPLY", k, .85), 6: c, 7: lin("#1A0F08")}, data_type="RGBA").outputs[2]; h = n.ma("SUBTRACT", f, n.ma("MULTIPLY", k, 4.))
    p = n.n("BsdfPrincipled", {"Base Color": c, "Roughness": rough, "Specular IOR Level": .35, "Normal": n.n("Bump", {"Height": h, "Strength": .22, "Distance": .02}).outputs[0]}); return n.done(p.outputs[0])
def window():                                               # raampjes: overdag donkerblauw papier, 's avonds licht
    n = NT("raam"); k = n.val("raam", 0.); c = n.n("Mix", {0: k, 6: lin("#3E5A78"), 7: lin("#FFC46A")}, data_type="RGBA").outputs[2]; p = n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .7, "Emission Color": lin("#FFB04A"), "Emission Strength": n.ma("MULTIPLY", k, 4.5)}); return n.done(p.outputs[0])

# ---------------------------------------------------------------- de berg: een vel papier met vouwen
X0, X1, Y0, Y1 = -3.25, 3.25, -3.7, 3.0; PK = [(.15, 1.25, 4.7, 1.62), (-1.80, .95, 3.0, 1.22), (2.0, .75, 3.35, 1.42), (-.7, 1.7, 3.4, 1.5), (1.15, 1.6, 3.5, 1.5), (2.6, -.6, 1.55, 1.3), (-2.45, -.55, 1.75, 1.3)]
def hfun(x, y):
    z = np.max([h - s * np.hypot((x - a) * 1.02, (y - b) * (.93 if h > 4 else 1.)) + .20 * np.sin(3.6 * x + b * 5) * np.cos(1.5 * y + a) for a, b, h, s in PK], 0); led = 1.42 - 1.6 * np.maximum(0, np.hypot((x - .15) / 1.0, (y + .62) / .42) - 1); z = np.maximum(z, np.minimum(led, 1.42)); e = np.minimum.reduce([x - X0, X1 - x, Y1 - y]) ; return np.clip(z, 0, np.maximum(0, e * 2.6)) * np.clip((y + 1.95) / .35, 0, 1)
def sheet():
    r = np.random.default_rng(21); s = .60; P = []; nx, ny = round((X1 - X0) / s), round((Y1 - Y0) / s)
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = X0 + (X1 - X0) * i / nx, Y0 + (Y1 - Y0) * j / ny; a = r.uniform(-.26, .26, 2) * s; P.append((x + (a[0] if 0 < i < nx else 0), y + (a[1] if 0 < j < ny else 0)))
    P = np.array(P); P = np.array([p for p in P if min(np.hypot(p[0] - a, p[1] - b) for a, b, h, _ in PK[:3]) > .3 or abs(p[0]) > 3.2]); P = np.vstack([P, [(a, b) for a, b, *_ in PK[:3]], [(-.55, -.62), (.8, -.62), (.15, -.30), (.15, -.95)]]); z = hfun(P[:, 0], P[:, 1]); z = z + (z > .15) * r.uniform(-.17, .17, len(z)) * (np.hypot(P[:, 0] - .15, P[:, 1] + .62) > .75); tri = Delaunay(P); return P, z, tri
def lay(P, z, tri):
    t = tri.simplices; v = np.c_[P, z][t]; n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); t = np.where((n[:, 2] < 0)[:, None], t[:, ::-1], t); k = 7; idx, W3 = [], []                    # elk vlak eigen punten, fijn verdeeld zodat 'b' (afstand tot de vouw) klopt
    for i in range(k + 1):
        for j in range(k + 1 - i): W3.append((1 - (i + j) / k, i / k, j / k))
    W3 = np.array(W3); id_ = {}; c = 0
    for i in range(k + 1):
        for j in range(k + 1 - i): id_[i, j] = c; c += 1
    F = [(id_[i, j], id_[i + 1, j], id_[i, j + 1]) for i in range(k) for j in range(k - i)] + [(id_[i + 1, j], id_[i + 1, j + 1], id_[i, j + 1]) for i in range(k) for j in range(k - 1 - i)]; F = np.array(F); m = len(W3)
    A = np.linalg.norm(np.cross(np.c_[P, z][t[:, 1]] - np.c_[P, z][t[:, 0]], np.c_[P, z][t[:, 2]] - np.c_[P, z][t[:, 0]]), axis=1); pts = np.c_[P, z][t]; L = np.linalg.norm(pts[:, [2, 0, 1]] - pts[:, [1, 2, 0]], axis=2); hgt = A[:, None] / (L + 1e-9); b = (W3[None] * hgt[:, None]).min(2)
    return t, W3, (np.arange(len(t))[:, None, None] * m + F[None]).reshape(-1, 3), b.ravel()

def curve(pts, n=160):                                      # vloeiende lijn door punten (x, y)
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(p) - 2):
        u = np.linspace(0, 1, 24, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    q = np.vstack(o + [p[-2:-1]]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, q[:, i]) for i in (0, 1)], 1)
HOTEL, HUT = (-2.15, -2.45), (.42, -.50); A0, A1, B0, B1 = (-1.35, -1.98), (-1.72, .62), (-.22, -.72), (.12, 1.02)
BLUE = [(-1.62, .55), (-1.18, .22), (-1.42, -.42), (-1.0, -.98), (-.52, -.55), (-.42, -.22), (.0, -.72)]; REDR = [(.22, .98), (.72, .62), (.62, .18), (1.22, .02), (1.62, -.38), (1.12, -.82), (1.50, -1.32), (1.0, -1.85)]; HOME = [(1.0, -1.85), (.35, -2.42), (-.6, -2.72), (-1.45, -2.72), (-2.0, -2.86)]

class World:
    def __init__(s):
        s.P, s.z, s.tri = sheet(); s.t, s.W3, F, b = lay(s.P, s.z, s.tri); s.f = LinearNDInterpolator(s.tri, s.z); s.zf = lambda x, y: np.nan_to_num(s.f(x, y))
        s.m = mesh("berg", np.zeros((len(b), 3)), F, paper("bergpapier", "#E6DCCB", .6, True), None, False, b=b); s.parts()
    def z_at(s, x, y): return float(s.zf(x, y))
    def fold(s, tb):
        g = np.stack([spring_v(tb - F0 - np.abs(s.P[:, 0] + 1.6) * .22, 5.2, 10.)]).ravel(); wob = .012 * np.sin(s.P[:, 0] * 5 + s.P[:, 1] * 3); v = np.c_[s.P, s.z * g + .012 + wob * (s.z < .05)][s.t]; q = np.einsum("kj,tjc->tkc", s.W3, v).reshape(-1, 3); s.m.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); s.m.data.update()
    def ribbon(s, name, pts, w, m, n=170):
        q = curve(pts, n); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); r = np.random.default_rng(len(name)); rows = []
        for k in np.linspace(-1, 1, 7): e = q + nn * (w / 2 * k * (1 + .03 * r.standard_normal(n)))[:, None]; rows.append(np.c_[e, s.zf(e[:, 0], e[:, 1]) + .036])
        R = np.stack(rows, 1); R[:, :, 2] = np.maximum(R[:, :, 2], gaussian_filter(R[:, :, 2], (1.2, .8), mode="nearest") + .012); o = mesh(name, R.reshape(-1, 3), quads(n, 7), m, None, True); return o, R
    def unroll(s, o, R, u):                                 # een strook papier rolt uit; het rolletje ligt aan de kop
        n = len(R); k = u * (n - 1); i = np.arange(n); j = np.minimum(i, k); a = np.floor(j).astype(int); f = (j - a)[:, None, None]; Q = R[a] * (1 - f) + R[np.minimum(a + 1, n - 1)] * f; e = np.clip(i - k, 0, None); on = (u < 1) * (u > 0); rr = .09 * on * np.clip((1 - u) * 6, .25, 1)
        if on: d = R[min(int(k) + 1, n - 1), 3] - R[max(int(k) - 1, 0), 3]; d = d / (np.linalg.norm(d) + 1e-9); a_ = np.clip(e / 6, 0, 2 * tau); Q[e > 0] += ((np.sin(a_) * rr)[:, None] * d + (1 - np.cos(a_))[:, None] * rr * np.array([0, 0, 1.]))[e > 0][:, None, :]
        o.data.vertices.foreach_set("co", Q.astype(np.float32).ravel()); o.data.update(); o.hide_render = u <= 0
    def parts(s):
        r = np.random.default_rng(3); s.obj = []; card, stick, pin = paper("karton", KRAFT, 1.3), wood("lucifer", "#D9AE74", "#B47F45", 2.2), flat("goudspeld", GOLD_, .22, 0., None, .35); s.blue, s.red = s.ribbon("blauw", BLUE, .34, paper("blauwpapier", BLUE_)), s.ribbon("rood", REDR, .34, paper("roodpapier", RED_)); s.home = s.ribbon("thuis", HOME, .26, paper("blauwpapier2", BLUE_))
        # bomen: drie gevouwen kegels van groen papier
        gr = [paper("groen%d" % i, c, 1.2) for i, c in enumerate(("#2F6B4F", "#3F7F58", "#24563F"))]; tm = []
        for i, m in enumerate(gr):
            v, f = merge([lathe([(R, z), (R * .93, z + .012), (.004, z + h)], 9) for R, z, h in ((.21, .10, .34), (.165, .28, .31), (.115, .45, .27))]); o = mesh("boom%d" % i, v, f, m, None, False); o.hide_render = True; k = mesh("stam%d" % i, *lathe([(.028, 0), (.028, .13)], 6), stick); k.hide_render = True; tm.append((o.data, k.data))
        L = [curve(q, 60) for q in (BLUE, REDR, HOME, [A0, A1], [B0, B1])]; L = np.vstack(L); s.trees = []; tr = 0
        while len(s.trees) < 74 and tr < 30000:
            tr += 1; x, y = r.uniform(-3.0, 3.0), r.uniform(-3.4, .9); z = s.z_at(x, y); g = abs(s.z_at(x + .1, y) - z) + abs(s.z_at(x, y + .1) - z)
            if z > 2.5 or g > .24 or np.min(np.hypot(L[:, 0] - x, L[:, 1] - y)) < .33 or np.any((np.abs(L[:, 0] - x) < .30) & (L[:, 1] > y) & (L[:, 1] < y + (.75 if y < -1.7 else .5))) or any(np.hypot(x - a, y - b) < d for a, b, d in ((*HOTEL, .95), (*HUT, .62), (-1.15, -3.25, .55), (.1, -3.2, .5), (1.95, -2.7, .5), (2.65, -2.2, .4))) or any(np.hypot(x - q[0], y - q[1]) < .29 for q in s.trees) or (z > .1 and y < -1.95): continue
            if z < .05 and (r.random() < .5 or x > .7 and r.random() < .55): continue
            s.trees.append((x, y, z - .02, r.uniform(.72, 1.15) * (1.12 if z < .1 else .95), r.uniform(0, 6), r.integers(3)))
        s.trees.sort(key=lambda q: q[0] + .4 * q[1]); s.to = []
        for i, q in enumerate(s.trees): e = obj("bo%d" % i, tm[q[5]][0]); k = obj("sm%d" % i, tm[q[5]][1], None, e); s.to.append(e)
        # huisjes: wanden klappen omhoog, daken vallen erop
        win = window(); white = paper("wit", "#FBF6EC", .8); s.houses = []
        def house(x, y, a, w, d, h, wall, roof, t, wins, name, door=True):
            z = max(s.z_at(x + p * w * .5, y + q * d * .5) for p in (-1, 1) for q in (-1, 1)); M = T_(x, y, z - .02) @ Rz(a); th = .025; o = dict(M=M, t=t, h=h, w=w, d=d, walls=[], roof=[]); g = w * .5 * .85
            def gable(sx):                                  # voorgevel met punt, ligt in het vlak x-z
                v = np.array([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (0, 0, h + g), (-w / 2, 0, h)]); v = np.vstack([v, v + [0, th * sx, 0]]); f = [(0, 1, 2, 4), (2, 3, 4, 4), (5, 9, 7, 6), (7, 9, 8, 8), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)]; return v, f
            def poly(nm, v, f, m, par=None): me = bpy.data.meshes.new(nm); me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(dict.fromkeys(q)) for q in f]); return obj(nm, me, m, par)
            for sx, yy in ((1, -d / 2), (-1, d / 2)):
                q = poly(name + "gevel", *gable(sx), wall); o["walls"].append((q, (0, yy, 0), "X", sx)) 
                if sx == 1:
                    for wx, wz, ww, wh in wins: mesh(name + "raam", *box(ww, .012, wh, (wx, -.008, wz)), win, q, False); mesh(name + "kozijn", *merge([box(ww + .05, .016, .022, (wx, -.012, wz + k * (wh / 2 + .008))) for k in (-1, 1)] + [box(.022, .016, wh + .03, (wx + k * (ww / 2 + .008), -.012, wz)) for k in (-1, 1)] + [box(.014, .018, wh, (wx, -.012, wz)), box(ww, .018, .014, (wx, -.012, wz))]), white, q, False)
                    if door: mesh(name + "deur", *box(.17, .02, .27, (0, -.01, .135)), s.doorm if hasattr(s, "doorm") else setattr(s, "doorm", paper("deur", RED_)) or s.doorm, q, False)
            for sx in (1, -1): q = mesh(name + "zij", *box(th, d - .03, h, (0, 0, h / 2)), wall, None, False); o["walls"].append((q, (sx * w / 2, 0, 0), "Y", sx)); [mesh(name + "zr", *box(.012, .12, .13, (sx * .016, k * d * .26, h * .55)), win, q, False) for k in (-1, 1)]
            sl = math.atan2(g, w / 2); ln = math.hypot(g, w / 2) + .12
            for sx in (1, -1): q = mesh(name + "dak", *box(ln, d + .2, .035, (ln / 2 - .0, 0, 0)), roof, None, False); o["roof"].append((q, T_(0, 0, h + g + .015) @ (Rz(pi) if sx < 0 else Matrix()) @ Ry(sl)))
            s.houses.append(o); return M
        gd = [(x, .40 + .30 * k, .13, .16) for k in range(2) for x in (-.33, .33)] + [(0, .72, .15, .17), (0, 1.12, .13, .15)]; s.MH = house(*HOTEL, .22, 1.02, .80, .82, paper("hotel", "#E9D3AE", 1.2), paper("dakrood", "#B5382C", 1.2), HT["hotel"], gd, "hotel"); s.MU = house(*HUT, -.10, .60, .46, .34, card, paper("dakhut", "#7A4B2A", 1.3), HT["hut"], [(-.19, .20, .10, .11), (.19, .20, .10, .11), (0, .43, .10, .10)], "hut")
        for i, (x, y, a, c, rf) in enumerate(((-1.15, -3.25, .3, "#DDBB8C", "#3C5F84"), (.10, -3.22, -.05, "#EFE2CB", "#A9402F"), (1.95, -2.72, -.35, "#D9B184", "#466B52"), (2.66, -2.2, -.5, "#EBDCC2", "#3C5F84"))): house(x, y, a, .52, .46, .34, paper("hw%d" % i, c, 1.2), paper("hd%d" % i, rf, 1.2), HT["dorp"][i], [(-.16, .22, .09, .11), (.16, .22, .09, .11)], "dorp%d" % i)
        sg = mesh("bord", *box(.52, .03, .15, (0, 0, 0)), paper("bordp", NAVY)); s.sign = sg; tx = bpy.data.curves.new("hotelt", "FONT"); tx.body = "HOTEL"; tx.size = .135; tx.align_x = "CENTER"; tx.align_y = "CENTER"; tx.extrude = .004; to = obj("hotelt", tx, white, sg); to.matrix_local = T_(0, -.022, 0) @ Rx(pi / 2)
        # liften: lucifers als masten, een draad als kabel, kleine houten bankjes
        s.lifts = []; cord = flat("koord", "#4A3A30", .8)
        for k, (a, b, nm) in enumerate(((A0, A1, 5), (B0, B1, 4))):
            p = np.array([np.array(a) * (1 - u) + np.array(b) * u for u in np.linspace(0, 1, nm)]); z = np.array([s.z_at(*q) for q in p]); hp = .62; top = np.c_[p, z + hp]; d = np.array(b) - np.array(a); an = math.atan2(d[1], d[0]); ms = []
            for i, q in enumerate(p): v, f = merge([lathe([(.030, -.1), (.030, hp)], 8), tuple(box(.05, .50, .05, (0, 0, hp)))]); o = mesh("mast", v, f, stick, None, False); ms.append((o, T_(*q, z[i]) @ Rz(an), LT[k] + i * .125))
            u = np.linspace(0, nm - 1, 90); C = np.stack([np.interp(u, np.arange(nm), top[:, i]) for i in range(3)], 1); C[:, 2] += .03 - .10 * np.sin(pi * (u % 1)) * (u < nm - 1); nn = np.array([-sin(an), cos(an), 0]); cb = [(mesh("kabel", *tube(C + nn * e, .010, 5), cord), C + nn * e) for e in (-.21, .21)]; ch = []
            for i in range(6): v, f = merge([box(.02, .02, .22, (0, 0, -.11)), box(.13, .26, .025, (0, 0, -.22)), box(.02, .26, .12, (-.06, 0, -.17))]); ch.append(mesh("stoel", v, f, paper("st", NAVY) if i == 0 and k == 0 else bpy.data.materials["st"], None, False))
            s.lifts.append(dict(m=ms, c=cb, ch=ch, C=C, n=nn, an=an, t=LT[k] + nm * .125))
        # spelden en de gouden draad
        v, f = merge([lathe([(.001, 0), (.012, .16), (.012, .2)], 8), lathe([(.012, .19), (.12, .2), (.12, .225), (.055, .25), (.05, .37), (.10, .40), (.10, .43), (.001, .44)], 18)]); s.pin = lambda nm: mesh(nm, v, f, pin); s.tap = s.pin("tik"); s.pins = [(s.pin("speld"), np.array([*q, s.z_at(*q)]), t) for q, t in zip(((-1.62, -2.78), A1, (.0, -.90), B1, (-2.0, -3.1)), PT)]
        up = lambda k: np.c_[s.lifts[k]["C"][:, :2], s.lifts[k]["C"][:, 2] * 1.] - s.lifts[k]["n"] * .21; dr = lambda q, l=.055: np.c_[q, gaussian_filter(np.maximum(s.zf(q[:, 0], q[:, 1]), gaussian_filter(s.zf(q[:, 0], q[:, 1]), 1.5)), .8) + l]
        leg = lambda a, b, n=40: dr(curve([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .04), b], n)); s.R = [leg((-1.95, -2.92), A0), up(0), dr(curve(BLUE)), up(1), dr(curve(REDR)), dr(curve(HOME))]
        thread = NT("draad"); th = thread.n("BsdfPrincipled", {"Base Color": lin(GOLD_), "Roughness": .35, "Metallic": .35, "Emission Color": lin("#FFAE2A"), "Emission Strength": thread.val("draad", .5)}); tm_ = thread.done(th.outputs[0]); s.thr = []
        J = np.vstack([s.R[0], s.R[1], s.R[2], s.R[3], s.R[4], s.R[5]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))]; q = np.linspace(0, L[-1], 1100); s.J = np.stack([np.interp(q, L, J[:, i]) for i in range(3)], 1); e = np.cumsum([len(x) for x in s.R]) - 1; s.leg = np.r_[0, L[e] / L[-1]]; s.dr = mesh("draad", *tube(s.J, .026, 7), tm_)
        # het houten poppetje
        w1 = wood("popje", "#E8C08A", "#CB955A", 3.); rd = flat("lak", "#F23D86", .35); v, f = lathe([(.001, .03), (.085, .03), (.10, .08), (.085, .24), (.05, .31), (.001, .32)], 18); s.doll = mesh("pop", v, f, rd); mesh("hoofd", *lathe([(.001, .28), (.05, .295), (.078, .35), (.078, .39), (.05, .44), (.001, .455)], 18), w1, s.doll); mesh("muts", *lathe([(.083, .385), (.083, .42), (.06, .47), (.012, .50), (.001, .50)], 18), flat("mutsb", NAVY, .8), s.doll); v, f = lathe([(.001, -.035), (.03, -.02), (.035, 0), (.03, .02), (.001, .035)], 10); mesh("bol", v + [0, 0, .52], f, flat("bolw", "#FFF6E6", .9), s.doll); mesh("sjaal", *lathe([(.06, .275), (.088, .285), (.088, .315), (.06, .325)], 16), flat("sjaalg", GOLD_, .8), s.doll); mesh("oog", *merge([(lathe([(.001, -.011), (.011, 0), (.001, .011)], 8)[0] + [.074, k * .03, .368], lathe([(.001, -.011), (.011, 0), (.001, .011)], 8)[1]) for k in (-1, 1)]), flat("zwart", "#15120F", .4), s.doll)
        s.skis = mesh("ski", *merge([box(.46, .055, .018, (.03, k * .06, .015)) for k in (-1, 1)] + [box(.09, .055, .018, (.29, k * .06, .035)) for k in (-1, 1)]), w1, s.doll, False); s.stok = mesh("stok", *merge([tube([(.05, k * .14, .20), (-.13, k * .19, .02)], .009, 5) for k in (-1, 1)] + [tube([(.0, k * .075, .23), (.05, k * .14, .20)], .022, 6) for k in (-1, 1)]), stick, s.doll)
        # zon en maan van karton aan een draadje
        a = np.arange(32) * tau / 32; rr = np.where(np.arange(32) % 2, .62, .46); v = np.vstack([np.c_[rr * np.cos(a), 0 * a, rr * np.sin(a)], np.c_[rr * np.cos(a), 0 * a + .03, rr * np.sin(a)]]); sm_ = paper("zonp", "#F6B62F", .8); me = bpy.data.meshes.new("zon"); me.from_pydata(v.tolist(), [], [tuple(range(32)), tuple(range(63, 31, -1))] + [(i, 32 + i, 32 + (i + 1) % 32, (i + 1) % 32) for i in range(32)]); s.sunp = obj("zon", me, sm_); mesh("zonb", *[(q[0] @ np.array(Rx(pi / 2).to_3x3()).T + [0, -.02, 0], q[1]) for q in [lathe([(.001, .0), (.36, 0), (.36, .03), (.001, .03)], 32)]][0], paper("zonp2", "#FFD15C", .8), s.sunp, False)
        k = 26; a = np.linspace(-2.05, 2.05, k); o_ = np.c_[.44 * np.cos(a), .44 * np.sin(a)]; i_ = np.c_[.44 * math.cos(2.05) + .36 * (np.cos(a * .72) - math.cos(2.05 * .72)) * 1.0, .44 * np.sin(2.05) / math.sin(2.05 * .72) * np.sin(a * .72)][::-1]; q = np.vstack([o_, i_[1:-1]]); m = len(q); me = bpy.data.meshes.new("maan"); me.from_pydata([(x, 0, z) for x, z in q] + [(x, .03, z) for x, z in q], [], [(i, i + 1, 2 * k - 3 - i, 2 * k - 2 - i) if 0 < i < k - 2 else () for i in range(1, k - 2)] and [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]); s.moon = obj("maan", me, flat("maanp", "#FFE9B0", .9, .55)); s.moon.visible_shadow = s.sunp.visible_shadow = False
        for o in (s.sunp, s.moon): mesh("touw", *tube([(0, .015, .3), (0, .015, 9)], .006, 5), cord, o)
        s.cup = mesh("mok", *merge([lathe([(.001, 0), (.055, 0), (.065, .12), (.055, .12), (.05, .02)], 14), (tube([(.06 + .035 * sin(q), 0, .06 + .035 * cos(q)) for q in np.linspace(0, pi, 9)], .008, 5, (0, 1, 0)))]), flat("mokr", RED_, .3))

def spring_v(x, k, w): x = np.asarray(x); return np.where(x <= 0, 0., 1 - np.exp(-k * np.maximum(x, 0)) * np.cos(w * np.maximum(x, 0)))
def room():
    v, f = box(60, 40, .6, (0, 6, -.3)); mesh("tafel", v, f, wood("tafelhout", "#6E4527", "#A8713F", .55, .42, True, (.35, 5, 5)), None, False); n = NT("muur"); w = n.n("TexNoise", {"Vector": n.n("TexCoord").outputs["Object"], "Scale": .35, "Detail": 2.}).outputs[0]; k = n.val("muur", 0.); c = n.n("Mix", {0: k, 6: n.n("Mix", {0: w, 6: lin("#2F7C86"), 7: lin("#4B9AA0")}, data_type="RGBA").outputs[2], 7: lin("#2A4078")}, data_type="RGBA").outputs[2]; mesh("muur", *box(80, .2, 50, (0, 13, 20)), n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .95}).outputs[0]), None, False)
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); return b
def lamp(name, e, size, col): l = bpy.data.lights.new(name, "AREA"); l.shape = "DISK"; l.size = size; l.energy = e; l.color = lin(col)[:3]; return obj(name, l)

def w():
    bg = room(); D = World(); key, fill = lamp("lamp", 1, 1.5, "#FFE2B8"), lamp("vul", 1, 7, "#BFD8FF"); wall = lamp("muurlamp", 1, 5, "#FFE6C8"); hl = lamp("hotellicht", 0, .5, "#FFB04A"); LG = D.leg; CAM.data.dof.use_dof = True; CAM.data.dof.aperture_blades = 7; legs = [(a, b, c, d) for (a, b), c, d in zip(TRIP, LG[:-1], LG[1:])]
    def where(t):                                           # plek op de route (0..1) en welk stuk
        q, k = 0., 0
        for i, (a, b, c, d) in enumerate(legs):
            if t >= a: x = seg(t, a, b); q = mix(c, d, x if i in (1, 3) else (sm(x) * .5 + x * .5)); k = i
        return q, k
    def pt(q): x = q * (len(D.J) - 1); i = min(int(x), len(D.J) - 2); return D.J[i] * (1 - x + i) + D.J[i + 1] * (x - i)
    def go(t):
        t = round(t * 12) / 12; fr = int(round(t * 12)); r = np.random.default_rng(900 + fr); j = lambda s_: float(r.uniform(-s_, s_)); tb = t if t < FOLD else max(0., mix(FULL, .0, sm(seg(t, FOLD, FOLD + 1.17)) ** .8)); back = t >= FOLD
        D.fold(tb if tb > .02 else 0.)
        # de speld die alles start
        h = 5.5 * drop(tb - TAP, .42); D.tap.matrix_world = T_(PIN[0], PIN[1], .02 + h) @ Rx(.10 + .25 * math.exp(-7 * max(0, tb - TAP)) * sin(26 * max(0, tb - TAP))) @ Sc(1.5); D.tap.hide_render = tb < TAP - .42 or tb > F0 + .30
        for (o, R), a in ((D.blue, RT[0]), (D.red, RT[1]), (D.home, RT[2])): D.unroll(o, R, sm(seg(tb, a, a + .75)))
        for i, (o, q) in enumerate(zip(D.to, D.trees)): x = tb - (TREE + (i * 12 // len(D.to)) * .125 + (i * 7 % 5) * .02); k = spring(x, 7, 15); o.hide_render = k <= 0; [setattr(c, "hide_render", k <= 0) for c in o.children]; o.matrix_world = T_(q[0], q[1], q[2]) @ Rz(q[4] + j(.02)) @ Rx(.45 * math.exp(-7 * max(x, 0)) * sin(14 * max(x, 0)) + j(.012)) @ Sc(max(.01, q[3] * mix(1.25, 1, cl(k))), None, max(.01, q[3] * k))
        for H_ in D.houses:
            x = tb - H_["t"]; on = x > -.01
            for i, (o, p, ax, sg) in enumerate(H_["walls"]): k = spring(x - .04 * i, 8, 15); a = (1 - k) * pi / 2; o.hide_render = not on; [setattr(c, "hide_render", not on) for c in o.children]; o.matrix_world = H_["M"] @ T_(*p) @ (Rx(a * sg) if ax == "X" else Ry(a * sg))
            for i, (o, M) in enumerate(H_["roof"]): y = x - .33 - .06 * i; o.hide_render = y < -.26; o.matrix_world = H_["M"] @ T_(0, 0, 1.6 * drop(y)) @ M
        x = tb - HT["hotel"] - .6; D.sign.hide_render = x < -.26; D.sign.children[0].hide_render = x < -.26; D.sign.matrix_world = D.MH @ T_(0, -.47, .94 + 1.4 * drop(x)) @ Ry(.35 * math.exp(-5 * max(0, x)) * sin(16 * max(0, x)) + .03) @ Sc(1.12)
        for k, L in enumerate(D.lifts):
            for o, M, a in L["m"]: x = tb - a; o.hide_render = x < -.26; o.matrix_world = M @ T_(0, 0, 1.8 * drop(x)) @ Rx(.16 * math.exp(-8 * max(0, x)) * sin(22 * max(0, x)))
            u = seg(tb, L["t"], L["t"] + .42)
            for o, C in L["c"]: o.hide_render = u <= 0; i = np.minimum(np.arange(len(C)), u * (len(C) - 1)); a = np.floor(i).astype(int); f = (i - a)[:, None]; Q = C[a] * (1 - f) + C[np.minimum(a + 1, len(C) - 1)] * f; o.data.vertices.foreach_set("co", tube(Q + np.arange(len(C))[:, None] * np.array([1e-5, 0, 1e-5]), .012, 5)[0].astype(np.float32).ravel()); o.data.update()
            a0, a1 = TRIP[1 + 2 * k]; sp = (1 / (a1 - a0)); ph = (t - a0) * sp if a0 - 1.5 < t < a1 + 6 else (0. if back else (a0 - a0)); ph = (t - a0) * sp
            for i, o in enumerate(L["ch"]):
                v = (i / 3 + ph) % 2 if not back else (i / 3 + (FOLD - a0) * sp) % 2; dn = v > 1; v = 2 - v if dn else v; m = v * (len(L["C"]) - 1); a = min(int(m), len(L["C"]) - 2); p = L["C"][a] * (1 - m + a) + L["C"][a + 1] * (m - a) + L["n"] * (.21 if dn else -.21); o.hide_render = tb < L["t"] + .42 + i * .05; o.matrix_world = T_(*p) @ Rz(L["an"] + (pi if dn else 0)) @ Ry(j(.05))
        for i, (o, p, a) in enumerate(D.pins): x = tb - a; o.hide_render = x < -.3 or i == 4; o.matrix_world = T_(p[0], p[1], p[2] + 2.6 * drop(x, .3)) @ Rx(-.12 + .3 * math.exp(-8 * max(0, x)) * sin(24 * max(0, x))) @ Ry(.14 * (-1) ** i) @ Sc(.86)
        # de draad spant zich van speld naar speld
        u = float(np.interp(tb, THR_T, [LG[0], LG[1], LG[2], LG[3], LG[4], LG[6]])) if tb > THR_T[0] else 0.; n = len(D.J); i = np.minimum(np.arange(n), u * (n - 1)); a = np.floor(i).astype(int); f = (i - a)[:, None]; Q = D.J[a] * (1 - f) + D.J[np.minimum(a + 1, n - 1)] * f; D.dr.hide_render = u <= 0; D.dr.data.vertices.foreach_set("co", tube(Q + np.arange(n)[:, None] * np.array([1e-6, 0, 0]), .026, 7)[0].astype(np.float32).ravel()); D.dr.data.update()
        # het poppetje
        q, k = where(t); p, p2 = pt(q), pt(min(1, q + .006)); d = p2 - p if q < .994 else np.array([-1., -.1, 0]); ride = k in (1, 3) and t < legs[k][1]; an = math.atan2(d[1], d[0]); an = D.lifts[(k - 1) // 2]["an"] if ride else an; pit = 0 if ride else -math.atan2(d[2], math.hypot(d[0], d[1]) + 1e-6) * .8; turn = 0.
        if not ride and k in (2, 4, 5): b = pt(min(1, q + .03)) - p2; turn = math.atan2(d[0] * b[1] - d[1] * b[0], d[0] * b[0] + d[1] * b[1] + 1e-9)
        hop = 0.; z = p[2] - .05
        if ride: z = p[2] - .22 - .20
        if t < TRIP[0][0]: x = seg(t, OUT, TRIP[0][0] - .25); hop = .55 * sin(pi * x); p = np.array([*(np.array(D.MH.translation[:2]) * (1 - x) + D.J[0][:2] * x), 0]); p[1] -= .3 * sin(pi * x); z = .02; an = -.4
        if TRIP[2][1] <= t < TRIP[3][0]: an = -pi / 2 - .3; pit = 0; hop = .07 * abs(sin((t - TRIP[2][1]) * 2 * tau)); p = p + np.array([.0, -.12, 0]) * 0
        if t >= TRIP[5][1]: an = -pi / 2 + .15; pit = 0; x = t - TRIP[5][1]; hop = .22 * abs(sin(x * tau)) * (x < 1.0)
        if back: hop += 9 * seg(t, FOLD, FOLD + .5) ** 2
        D.doll.hide_render = hd_ = t < OUT + .08 or t > FOLD + .5; [setattr(c, "hide_render", hd_) for c in D.doll.children]; [setattr(c, "hide_render", hd_ or t < TRIP[0][0] - .17 and c is D.skis) for c in (D.skis, D.stok)]
        D.doll.matrix_world = T_(p[0], p[1], z + hop) @ Rz(an + j(.03)) @ Ry(pit * .3) @ Rx(cl(-turn * 1.1, -.45, .45) + j(.02)) @ Sc(1.95)
        D.skis.matrix_local = Ry(pit * .7)
        a, b = LUNCH; D.cup.hide_render = not a - .25 <= t < b; D.cup.matrix_world = T_(p[0] + .24, p[1] - .10, z + .02 + 1.5 * drop(t - a)) @ Sc(1.7); 
        # licht: kartonnen zon van links naar rechts, het echte licht gaat mee
        dy = seg(t, DAY[0], DAY[1]) if not back else 1.; day = eio(seg(t, DAY[0], DAY[0] + .8)) if False else 1.; ev = sm(seg(t, *EVE)) * (1 - sm(seg(t, FOLD, FOLD + 1.1))); set_ = sm(seg(t, 16.6, 17.4))
        an_ = mix(-1.25, 1.35, dy); D.sunp.hide_render = tb < SUN_T - .3 or t > 17.6; [setattr(c, "hide_render", D.sunp.hide_render) for c in D.sunp.children]; D.sunp.matrix_world = T_(3.5 * sin(an_), 3.4, 2.4 + 3.1 * cos(an_) + 6 * drop(tb - SUN_T, .3) - 3 * set_) @ Ry(t * .5) @ Sc(1.12)
        mo = MOON; D.moon.hide_render = not mo - .3 < t < FOLD + .6; [setattr(c, "hide_render", D.moon.hide_render) for c in D.moon.children]; D.moon.matrix_world = T_(-2.75, 3.4, 3.85 + 6 * drop(t - mo, .3) + 9 * seg(t, FOLD, FOLD + .5) ** 2) @ Ry(.35 + .10 * sin((t - mo) * 5) * math.exp(-1.2 * max(0, t - mo))) @ Sc(1.25)
        fl = 1 + j(.018); la = mix(-1.0, 1.0, dy) * (1 - sm(seg(t, FOLD, FOLD + 1.2))) + -1.0 * sm(seg(t, FOLD, FOLD + 1.2)) if back else mix(-1.0, 1.0, dy); lp = V((9 * sin(la), -4.6, 8.6 * cos(la) + 1.2)); key.location = lp; key.rotation_quaternion = (V((0, -.4, 1.2)) - lp).to_track_quat("-Z", "Y"); key.data.energy = 1250 * (.70 + .30 * abs(la)) * fl * mix(1, .19, ev); warm = abs(la); key.data.color = [mix(a_, b_, ev) for a_, b_ in zip([mix(x, y, warm ** 2 * .6) for x, y in zip(lin("#FFEBD0"), lin("#FFC079"))][:3], lin("#8FA8FF")[:3])]
        fill.location = (-6, -9, 9); fill.rotation_quaternion = (V((0, 0, 1)) - fill.location).to_track_quat("-Z", "Y"); fill.data.energy = mix(210, 260, ev); wall.location = (0, 6, 1.0 + 6); wall.rotation_quaternion = (V((0, 13, 5)) - wall.location).to_track_quat("-Z", "Y"); wall.data.energy = mix(560, 260, ev); setv("muur", ev); bg.inputs[0].default_value = lin("#C9DAF2"); bg.inputs[1].default_value = mix(.13, .13, ev)
        lit = [seg(t, WIN + .0, WIN + .1)][0] * (1 - seg(t, FOLD, FOLD + .3)); setv("raam", lit); hl.location = D.MH @ V((0, -1.0, .75)); hl.rotation_quaternion = V((0, -.2, -1)).to_track_quat("-Z", "Y"); hl.data.energy = 11 * lit; setv("draad", mix(.35, 1.6, ev))
        # camera: laag boven de tafel, trekt op met de berg, volgt het poppetje
        up_ = eio(seg(t, 1.0, 4.2)) if not back else 1 - eio(seg(t, FOLD - .1, FOLD + 1.35)); fo = sm(seg(t, 9.2, 10.4)) * (1 - sm(seg(t, 15.9, 17.4))); e0, a0, e1, a1 = V((.6, -11.6, 9.6)), V((0, 1.2, 0)), V((mix(-1.5, 1.3, sm(seg(t, 3, 17))), -13.2, 5.6)), V((0, 0, 2.95 + .42 * sm(seg(t, 16.8, 18.0)))); e, a = e0.lerp(e1, up_), a0.lerp(a1, up_); pp = V((float(CP(t, 0)), float(CP(t, 1)), float(CP(t, 2)))); a = a.lerp(V((pp.x * .80, pp.y * .7, pp.z * .85 + .95)), fo); e = e + V((pp.x * .35, 1.2, pp.z * .25)) * fo
        cam(e + V((j(.012), j(.012), j(.012))), a, mix(52, 56, up_) + 76 * fo, 0); f_ = V((0, -1.2, .6)).lerp(pp, fo); CAM.data.dof.focus_distance = (f_ - e).length; CAM.data.dof.aperture_fstop = mix(.42, .30, fo) * 1.0
    tt = np.arange(0, DUR + .1, 1 / 12); tr = np.array([pt(where(x)[0]) for x in tt]); tr = gaussian_filter(tr, (5, 0), mode="nearest"); CP = lambda t, i: np.interp(t, tt, tr[:, i])
    return go
N.FN = dict(w=w); N.S.cycles.max_bounces = 5; N.S.cycles.diffuse_bounces = 4
if __name__ == "__main__": N.main()
