#!/usr/bin/env python3
"""3D-tekenfilm "That friend who knows the way" (Instagram), gemaakt met Blender (Cycles) en alleen code.

  uv venv --python 3.13 ~/bl/v && uv pip install --python ~/bl/v/bin/python bpy==5.3.1 numpy
  ~/bl/v/bin/python tools/promo-friend.py <map> stills s1:1.2 s4:3.0      losse proefbeelden (shot:seconde)
  ~/bl/v/bin/python tools/promo-friend.py <map> all | s1 s2 ...           alle beelden van (deze) shots; wat er al is wordt overgeslagen
  Opties via de omgeving: W=864 (breedte), SPP=12, STEP=1 (2 = om het beeld), BLUR=1 (bewegingsonscherpte)

De teksten en het samenvoegen staan in store/video/promo-friend.html en tools/promo-friend-mix.py.
Elk shot is een functie van de tijd: er zijn geen vaste sleutelbeelden, dus alles is met getallen bij te stellen.
"""
import bpy, json, math, os, random, sys, time
import numpy as np
from mathutils import Euler, Matrix, Vector as V
FPS = 24; SHOTS = dict(s1=2.6, s2=2.8, s3=2.9, s4=3.7, s6=2.1, s7=2.7, s8=4.7)
W = int(os.environ.get("W", 864)); SPP = int(os.environ.get("SPP", 12)); STEP = int(os.environ.get("STEP", 1)); BLUR = os.environ.get("BLUR", "1") == "1"
pi, sin, cos, tau = math.pi, math.sin, math.cos, math.tau
cl = lambda x, a=0., b=1.: max(a, min(b, x)); mix = lambda a, b, x: a + (b - a) * x; seg = lambda t, a, b: cl((t - a) / (b - a))
eo = lambda x: 1 - (1 - x) ** 3; eio = lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def spring(t, a, f=2.6, d=5.): u = t - a; return 0. if u <= 0 else 1 - math.exp(-d * u) * cos(tau * f * u)         # 0 -> 1 met doorveren
Rx, Ry, Rz = (lambda a: Matrix.Rotation(a, 4, "X")), (lambda a: Matrix.Rotation(a, 4, "Y")), (lambda a: Matrix.Rotation(a, 4, "Z"))
T = lambda *p: Matrix.Translation(V(p) if len(p) == 3 else V(p[0])); Sc = lambda x, y=None, z=None: Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))

# ---------------------------------------------------------------- basis
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; MATS = {}
def lin(h): h = h.lstrip("#"); return [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))] + [1]
def mat(h, rough=.6, emit=0., sheen=0., sss=0., vcol=False, metal=0.):
    k = (h, rough, emit, sheen, sss, vcol, metal)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(h); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); i = b.inputs
    i["Base Color"].default_value = lin(h); i["Roughness"].default_value = rough; i["Metallic"].default_value = metal; i["Specular IOR Level"].default_value = .35
    if sheen: i["Sheen Weight"].default_value = sheen; i["Sheen Roughness"].default_value = .4
    if sss: i["Subsurface Weight"].default_value = sss; i["Subsurface Radius"].default_value = (.12, .04, .02); i["Subsurface Scale"].default_value = .5
    if emit: i["Emission Color"].default_value = lin(h); i["Emission Strength"].default_value = emit
    if vcol: a = m.node_tree.nodes.new("ShaderNodeVertexColor"); a.layer_name = "c"; m.node_tree.links.new(a.outputs[0], i["Base Color"])
    MATS[k] = m; return m
def obj(name, data, m=None, par=None):
    o = bpy.data.objects.new(name, data); COL.objects.link(o)
    if m is not None and data is not None: data.materials.clear(); [data.materials.append(x) for x in (m if isinstance(m, (list, tuple)) else [m])]
    if par: o.parent = par
    o.rotation_mode = "QUATERNION"; return o
def mesh(name, vs, fs, m=None, par=None, smooth=True, idx=None):
    d = bpy.data.meshes.new(name); d.from_pydata([tuple(map(float, v)) for v in vs], [], fs)
    if smooth: d.polygons.foreach_set("use_smooth", [True] * len(d.polygons))
    if idx: d.polygons.foreach_set("material_index", idx)
    d.update(); return obj(name, d, m, par)
def lathe_g(prof, seg_=28):
    vs, fs = [], []; n = len(prof)
    for r, z in prof: vs += [(r * cos(a), r * sin(a), z) for a in (tau * k / seg_ for k in range(seg_))]
    for i in range(n - 1): fs += [(i * seg_ + k, i * seg_ + (k + 1) % seg_, (i + 1) * seg_ + (k + 1) % seg_, (i + 1) * seg_ + k) for k in range(seg_)]
    fs += [tuple(range(seg_))[::-1], tuple((n - 1) * seg_ + k for k in range(seg_))]; return vs, fs
def smoothp(p, m=5):                                    # een profiel afronden (Catmull-Rom)
    o = []; g = lambda i: p[max(0, min(len(p) - 1, i))]
    for i in range(len(p) - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(m): t = j / m; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(len(b))))
    return o + [tuple(p[-1])]
lathe = lambda n, prof, m, par=None, seg_=28, soft=True: mesh(n, *lathe_g([(max(.0005, r), z) for r, z in (smoothp(prof) if soft else prof)], seg_), m, par)
def ball(n, m, par=None, r=1., q=20): return mesh(n, *lathe_g([(max(.0005, r * sin(pi * k / q)), -r * cos(pi * k / q)) for k in range(q + 1)], q + 8), m, par)
def dome(n, m, par=None, q=10): return mesh(n, *lathe_g([(max(.0005, cos(pi / 2 * k / q)), sin(pi / 2 * k / q)) for k in range(q + 1)], 26), m, par)
def torus(n, R, r, m, par=None, sz=1.): 
    vs = [((R + r * cos(b)) * cos(a), (R + r * cos(b)) * sin(a), r * sz * sin(b)) for a in (tau * i / 36 for i in range(36)) for b in (tau * j / 12 for j in range(12))]
    return mesh(n, vs, [(i * 12 + j, ((i + 1) % 36) * 12 + j, ((i + 1) % 36) * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12) for i in range(36) for j in range(12)], m, par)
def box(n, sx, sy, sz, m, par=None, bev=.03):
    o = mesh(n, [(x * sx / 2, y * sy / 2, z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, par)
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = min(bev, .49 * min(sx, sy, sz)); b.segments = 3
    return o
def setm(o, M): o.location, o.rotation_quaternion, o.scale = M.decompose()
class Tube:                                             # buigzame buis (armen, benen, sjaals): punten per beeld opnieuw gezet, ronde uiteinden
    def __init__(s, n, m, par, k=14, q=12): s.k, s.q = k, q; N = k + 6; s.o = mesh(n, [(0, 0, 0)] * (N * q), [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for i in range(N - 1) for j in range(q)], m, par)
    def set(s, pts, r, flat=1., up=(0, 0, 1)):
        P = np.array(smoothp([tuple(p) for p in pts], max(1, math.ceil((s.k * 2) / (len(pts) - 1))))); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], s.k); C = np.stack([np.interp(u, L, P[:, i]) for i in range(3)], 1)
        D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; R = np.array([r(x) if callable(r) else r for x in np.linspace(0, 1, s.k)])
        e = [(.0, 1.), (.55, .8), (.85, .45)]; C = np.vstack([[C[0] - D[0] * R[0] * b for a, b in e], C, [C[-1] + D[-1] * R[-1] * b for a, b in e[::-1]]]); D = np.vstack([[D[0]] * 3, D, [D[-1]] * 3]); R = np.r_[[R[0] * a for a, _ in e], R, [R[-1] * a for a, _ in e[::-1]]]
        A = np.cross(D, np.array(up, float)); bad = np.linalg.norm(A, axis=1) < .05; A[bad] = np.cross(D[bad], (1, 0, .01)); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(D, A); an = np.linspace(0, tau, s.q, endpoint=False)
        X = C[:, None] + R[:, None, None] * (np.cos(an)[None, :, None] * A[:, None] + flat * np.sin(an)[None, :, None] * B[:, None]); s.o.data.vertices.foreach_set("co", X.reshape(-1).astype(np.float32)); s.o.data.update()

# ---------------------------------------------------------------- figuren (kijken langs +X, links is +Y)
SKINP = "#E88B74"
class Friend:
    def __init__(s, name, jacket, trim, hat, pants, skin, scale=1., wide=1., tall=1., hair=None, haircol="#4A2B1B", scarf="#F4E7CC"):
        s.name, s.sc, s.w, s.h = name, scale, wide, tall; s.root = obj(name, None); R = s.root; J, TR, H, P, SK = mat(jacket, .55, sheen=.4), mat(trim, .5), mat(hat, .85, sheen=.6), mat(pants, .6), mat(skin, .5, sss=.15); dark = mat("#22262E", .4)
        s.p = {}; p = s.p
        p["torso"] = lathe("torso", [(.01, -.06), (.24, -.05), (.335, .06), (.35, .22), (.325, .42), (.25, .60), (.14, .71), (.01, .73)], J, R)
        p["band"] = lathe("band", [(.30, .27), (.357, .28), (.350, .38), (.30, .39)], TR, R, soft=False); p["hem"] = torus("hem", .315, .035, TR, R)
        p["zip"] = box("zip", .02, .03, .42, TR, R, .008); p["scarf"] = torus("scarf", .185, .085, mat(scarf, .9, sheen=.6), R, .9); s.tail = Tube("tail", mat(scarf, .9, sheen=.6), R)
        p["head"] = ball("head", SK, R, .43, 26); p["nose"] = ball("nose", mat(SKINP if skin == "#F2BE9B" else skin, .45), R, .062)
        for k in "LR":
            p["eye" + k] = ball("eye", mat("#FFFFFF", .15), R, .118); p["pup" + k] = ball("pup", mat("#17130F", .08), R, .062); p["gl" + k] = ball("gl", mat("#FFFFFF", .1, emit=1.), R, .017); p["lid" + k] = dome("lid", mat(skin, .5), R)
            p["brow" + k] = ball("brow", mat(haircol, .8), R, 1.); p["chk" + k] = ball("chk", mat("#EE9C86" if skin in ("#F2BE9B", "#EDB08A") else "#A9603F", .6), R, .07)
            p["mit" + k] = ball("mit", TR, R, .105); p["thumb" + k] = ball("thumb", TR, R, .048); p["cuff" + k] = torus("cuff", .075, .035, J, R)
            p["boot" + k] = box("boot", .34, .19, .17, dark, R, .07); p["shaft" + k] = lathe("shaft", [(.02, -.02), (.105, 0), (.115, .10), (.12, .2), (.02, .22)], TR, R)
            setattr(s, "arm" + k, Tube("arm", J, R)); setattr(s, "leg" + k, Tube("leg", P, R))
            xs = np.linspace(-.78, .98, 24); vs = []; 
            for x in xs: z = .32 * max(0, (x - .66)) ** 1.6 * 2.2 + .05 * max(0, -x - .6); w_ = .066 * (1 - max(0, (x - .74) / .24) ** 2.5 * .8) * (1 - max(0, (-x - .7) / .08) * .3); vs += [(x, -w_, z), (x, w_, z), (x, w_, z + .024), (x, -w_, z + .024)]
            fs = [(4 * i + a, 4 * i + (a + 1) % 4, 4 * i + 4 + (a + 1) % 4, 4 * i + 4 + a) for i in range(23) for a in range(4)] + [(3, 2, 1, 0), (92, 93, 94, 95)]
            p["ski" + k] = mesh("ski", vs, fs, [mat(jacket, .3), mat("#FFFFFF", .3)], R, False, [1 if 9 <= i // 4 <= 11 else 0 for i in range(92)] + [0, 0]); p["bind" + k] = box("bind", .42, .1, .05, dark, R, .02)
            p["pole" + k] = lathe("pole", [(.02, .07), (.026, .06), (.026, -.08), (.012, -.09), (.010, -.98), (.002, -1.02)], mat("#D8DDE3", .3, metal=.6), R, 12, False); p["bask" + k] = lathe("bask", [(.012, .012), (.06, .006), (.06, -.006), (.012, -.012)], dark, R, 14, False)
        a0 = math.radians(24); p["hat"] = lathe("hat", [(.452 * cos(a), .452 * sin(a) * 1.08) for a in np.linspace(a0, pi / 2, 14)], H, R, 30, False); p["fold"] = torus("fold", .422, .062, mat(trim, .9, sheen=.6), R, 1.25); p["pom"] = ball("pom", mat("#FBF3E1", .95, sheen=1.), R, .115)
        s.mouth = mesh("mouth", [(0, 0, 0)] * 34, [(i, i + 1, i + 18, i + 17) for i in range(16)], mat("#5A1620", .5), R); s.teeth = mesh("teeth", [(0, 0, 0)] * 34, [(i, i + 1, i + 18, i + 17) for i in range(16)], mat("#FFFFFF", .25), R); s.extra = []
        HC = mat(haircol, .8, sheen=.3); add = lambda o, M: s.extra.append((o, M))
        if hair == "stache":
            for q in (-1, 1): add(ball("st", HC, R, 1.), s.face(q * .17, -.23, .012) @ Rx(q * .38) @ Sc(.05, .098, .048)); add(ball("sb", HC, R, 1.), s.face(q * 1.32, .06, -.03) @ Sc(.05, .10, .19))
        if hair == "braids":
            add(ball("bh", HC, R, 1.), T(-.07, 0, -.02) @ Sc(.41, .455, .41)); s.braid = [Tube("br", HC, R, 22) for _ in "LR"]; s.bow = [torus("bow", .045, .022, TR, R) for _ in "LR"]
        if hair == "glasses":
            for q in (-1, 1): add(torus("gls", .142, .017, mat("#1B1F27", .25), R), s.face(q * .37, .10, .085) @ Ry(pi / 2)); add(ball("sb", HC, R, 1.), s.face(q * 1.3, .02, -.03) @ Sc(.05, .13, .2))
            add(box("brg", .02, .05, .02, mat("#1B1F27", .25), R, .005), s.face(0, .11, .062))
        if hair == "curls":
            rr = random.Random(4)
            for i in range(24): a = mix(.98, tau - .98, i / 23); add(ball("cu", HC, R, .12, 10), T(.41 * cos(a), .43 * sin(a), mix(.05, -.20, rr.random()) - .03 * (i % 2)))
        s.hidden = set()
    def face(s, az, el, out=0.): r = .43 + out; return T(r * cos(el) * cos(az), r * cos(el) * sin(az), r * sin(el)) @ Rz(az) @ Ry(-el)
    def show(s, on, *names):
        for n in names:
            for o in ([x.o if isinstance(x, Tube) else x for x in ([s.p[n + "L"], s.p[n + "R"]] if n + "L" in s.p else [s.p[n]])]): o.hide_render = not on
    def pose(s, M, crouch=0., lean=0., tilt=0., twist=0., yaw=0., pitch=0., roll=0., hl=(.12, .42, .2), hr=(.12, -.42, .2), look=(0, 0), lid=0., lid2=None, brow=0., angry=0., smile=.6, open_=0., mw=1., skew=0., st=1., px=0., pz=0., plow=0., pl=(-.35, 0, -1), pr=(-.35, 0, -1), wind=0., tm=0., feet=None, dang=0., gap=.17, teeth=1.):
        setm(s.root, M @ Sc(s.sc)); p = s.p; w = s.w; sq = 1 / math.sqrt(st)
        hip = V((px - .10 * crouch, 0, (.56 * s.h) * (1 - .42 * crouch) + pz)); B = T(hip) @ Ry(lean) @ Rx(tilt) @ Rz(twist); BS = B @ Sc(sq * w, sq * w * 1.05, st * s.h)
        for k in ("torso", "band"): setm(p[k], BS)
        setm(p["hem"], BS); setm(p["zip"], BS @ T(.335, 0, .19) @ Ry(-.04)); setm(p["scarf"], BS @ T(0, 0, .69) @ Sc(1 / w, 1 / w, 1 / s.h))
        nk = BS @ V((0, 0, .74)); H = T(nk) @ Ry(lean * .35) @ Rx(tilt * .5) @ Rz(twist + yaw) @ Ry(pitch) @ Rx(roll) @ T(0.02, 0, .36) @ Sc(sq ** .6, sq ** .6, st ** .6)
        setm(p["head"], H @ Sc(1, 1.03, .97)); setm(p["nose"], H @ s.face(0, -.07, .03) @ Sc(1, 1.1, .95)); s.H = H; s.B = B
        for q, k in ((1, "L"), (-1, "R")):
            E = H @ s.face(q * .37, .10, -.035); setm(p["eye" + k], E @ Sc(.72, .92, 1.12)); ly, lz = look; a, b = ly * .5, lz * .5; pp = E @ V((.118 * .72 * cos(a) * cos(b) - .012, .105 * sin(a) * 1.02, .128 * sin(b))); setm(p["pup" + k], T(pp) @ E.to_quaternion().to_matrix().to_4x4() @ Rz(a) @ Ry(-b) @ Sc(.42, 1, 1.12)); setm(p["gl" + k], E @ T(.118 * .72 + .016, .105 * sin(a) + .02, .128 * sin(b) + .03))
            ld = lid if (q == 1 or lid2 is None) else lid2; setm(p["lid" + k], E @ Sc(.118 * .72 * 1.1, .118 * .92 * 1.1, .118 * 1.12 * 1.1) @ Ry(mix(-1.25, 1.62, ld)) )
            setm(p["brow" + k], H @ s.face(q * .37, .395 + .085 * brow - .05 * abs(angry), .045) @ Rx(q * angry * .55 - q * .10) @ Sc(.026, .092, .027)); setm(p["chk" + k], H @ s.face(q * .66, -.20, -.012) @ Sc(.25, 1.1, .8))
            sh = BS @ V((0, q * .25, .56)); hd = B @ V(hl if q == 1 else hr); d = hd - sh; L = .66
            if d.length > L: hd = sh + d * (L / d.length); d = hd - sh
            bend = math.sqrt(max(0, L * L - d.length ** 2)) * .5; el = sh + d * .5 + (B.to_3x3() @ V((-.35, q * .75, -.55))).normalized() * bend
            getattr(s, "arm" + k).set([sh, el, hd], lambda x: mix(.115, .082, x)); dr = (hd - el).normalized(); Q = dr.to_track_quat("X", "Z").to_matrix().to_4x4(); setm(p["mit" + k], T(hd) @ Q @ T(.05, 0, 0) @ Sc(1.15, .85, 1)); setm(p["thumb" + k], T(hd) @ Q @ T(.05, -q * .07, .06) @ Ry(-.6) @ Sc(1.5, .9, .9)); setm(p["cuff" + k], T(hd) @ Q @ T(-.05, 0, 0) @ Ry(pi / 2)); s.__dict__["hand" + k] = T(hd) @ Q @ T(.05, 0, 0)
            ft = V(feet[0 if q == 1 else 1]) if feet else V((0, q * (gap + .04 * plow), 0)); FM = T(ft) @ Rz(-q * plow * .4) @ Ry(-dang)
            setm(p["ski" + k], FM @ T(.02, 0, .012)); setm(p["bind" + k], FM @ T(.02, 0, .055)); setm(p["boot" + k], FM @ T(.05, 0, .145)); setm(p["shaft" + k], FM @ T(-.02, 0, .17) @ Ry(.22))
            top = FM @ V((.03, 0, .36)); hp = BS @ V((0, q * .15, .02)); mid = (top + hp) / 2 + V((.05 + .26 * crouch, q * .05, 0)); getattr(s, "leg" + k).set([hp, mid, top], lambda x: mix(.155, .125, x) * w ** .5)
            pd = V(pl if q == 1 else pr); z = pd.normalized(); PM = T(s.__dict__["hand" + k].translation) @ (-z).to_track_quat("Z", "Y").to_matrix().to_4x4(); setm(p["pole" + k], PM); setm(p["bask" + k], PM @ T(0, 0, -.93))
        setm(p["hat"], H @ T(-.02, 0, .035) @ Ry(-.2) @ Sc(1, 1.03, 1)); setm(p["fold"], H @ T(-.02, 0, .035) @ Ry(-.2) @ T(0, 0, .2) @ Sc(1, 1.03, 1)); setm(p["pom"], H @ T(-.02, 0, .035) @ Ry(-.2) @ T(-.02 - .05 * wind, 0, .56))
        for o, M2 in s.extra: setm(o, H @ M2)
        a = BS @ V((-.13, .15, .70)); g = 1 - wind; f = [a]
        for i in range(1, 5): f.append(a + V((-.13 * i * wind - .05 * min(i, 2), .05 * i ** .5 + .045 * wind * sin(tm * 11 - i * 1.3), -.115 * i * g + .05 * wind * sin(tm * 13 - i * 1.5))) )
        s.tail.set(f, lambda x: .062 + .02 * x, .42, (0, 1, 0) if wind < .5 else (0, 0, 1))
        if hasattr(s, "braid"):
            for i, q in enumerate((1, -1)):
                a = H @ V((.05, q * .41, -.13)); b = [a] + [a + V((-.10 * j * wind + .02, q * (.055 + .012 * j), -.12 * j * (1 - .6 * wind) + .03 * wind * sin(tm * 12 + j + i))) for j in range(1, 4)]; s.braid[i].set(b, lambda x: .058 * (1 + .22 * sin(x * 26)) * (1 - .25 * x)); setm(s.bow[i], T(b[2] + (b[3] - b[2]) * .75))
        c = .20 * mw; ph = np.linspace(-1, 1, 17); X, Y, tY = [], [], []
        for u in ph:
            az = u * c / .43 * (1.25 if open_ > .3 else 1.15); base = -.40 + skew * u * .06 + smile * .13 * (u * u - .45) ; o_ = open_ * .30 * math.sqrt(max(0, 1 - u * u)) + .016 * (1 - u ** 8); X.append(H @ s.face(az, base + o_ * .18, .006).translation); Y.append(H @ s.face(az, base - o_ * .82, .006).translation); tY.append(H @ s.face(az, base + o_ * .18 - min(o_ * .42, .075), .010).translation)
        for me, A, Bq in ((s.mouth, X, Y), (s.teeth, [x + (H.to_3x3() @ V((.004, 0, 0))) for x in X], tY)): me.data.vertices.foreach_set("co", np.array(A + Bq, np.float32).reshape(-1)); me.data.update()
        s.teeth.hide_render = open_ < .12 or not teeth
    def crowd(s): return s
CAST = dict(red=dict(jacket="#D8352A", trim="#22314F", hat="#22314F", pants="#22314F", skin="#F2BE9B", scale=1.04, wide=1.08, hair="stache", haircol="#C2571E", scarf="#F2B33D"),
            yel=dict(jacket="#F5B52E", trim="#FFFFFF", hat="#E8503A", pants="#3B4C78", skin="#EDB08A", hair="braids", haircol="#5B3220", scarf="#E8503A"),
            tea=dict(jacket="#1F9A98", trim="#F6E6C6", hat="#F39A3B", pants="#2B3140", skin="#8A5234", scale=1.08, wide=.92, tall=1.18, hair="glasses", haircol="#1E1512", scarf="#F39A3B"),
            pur=dict(jacket="#8A55C7", trim="#FFD8E6", hat="#FF87AE", pants="#4A2F6B", skin="#C98A5E", scale=.88, wide=1.14, tall=.92, hair="curls", haircol="#3A2018", scarf="#FF87AE"))
class Marmot:                                           # loopt voorbij, en zit aan het eind gewoon aan tafel
    def __init__(s):
        R = s.root = obj("marmot", None); F, L, D = mat("#A8713F", .9, sheen=.8), mat("#E9C79B", .9, sheen=.6), mat("#17130F", .1); s.b = lathe("mb", [(.01, 0), (.15, .02), (.20, .14), (.17, .32), (.10, .44), (.01, .46)], F, R); s.bl = ball("bl", L, R); s.h = ball("mh", F, R); s.mz = ball("mz", L, R); s.n = ball("mn", D, R); s.e = [ball("me", D, R, .024) for _ in "ab"]; s.er = [ball("mr", F, R, .042) for _ in "ab"]; s.a = [Tube("ma", F, R) for _ in "ab"]; s.f = [ball("mf", mat("#7B4D28", .9), R) for _ in "ab"]; s.t = Tube("mt", mat("#7B4D28", .9), R); s.tt = [box("tt", .012, .026, .04, mat("#FFFFFF", .3), R, .004) for _ in "ab"]
    def pose(s, M, ph=0., yaw=0., pitch=0., hands=None):
        setm(s.root, M); B = Rx(.10 * sin(ph)); setm(s.b, B); setm(s.bl, B @ T(.075, 0, .19) @ Sc(.125, .125, .16)); H = B @ T(.02, 0, .52) @ Rz(yaw) @ Ry(pitch); setm(s.h, H @ Sc(.155, .15, .14)); setm(s.mz, H @ T(.11, 0, -.03) @ Sc(.075, .085, .06)); setm(s.n, H @ T(.18, 0, .0) @ Sc(.024, .032, .02))
        for i, q in enumerate((1, -1)):
            setm(s.e[i], H @ T(.118, q * .075, .045)); setm(s.er[i], H @ T(-.02, q * .115, .115)); setm(s.tt[i], H @ T(.17, q * .014, -.07)); h = hands[i] if hands else (.17 + .05 * sin(ph + i * pi), q * .15, .24); s.a[i].set([B @ V((.02, q * .14, .36)), B @ V((.06, q * .2, .28)), B @ V(h)], .04); setm(s.f[i], T(.06 + .09 * sin(ph + i * pi), q * .09, .02 + .05 * max(0, cos(ph + i * pi))) @ Sc(.09, .05, .035))
        s.t.set([(-.15, 0, .08), (-.28, 0, .06), (-.38, .03 * sin(ph), .14)], lambda x: .05)

# ---------------------------------------------------------------- decor
def grid(f, x0, x1, y0, y1, nx, ny, m, name="g", col=None):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing="ij"); Z = f(X, Y); vs = np.stack([X, Y, Z], -1).reshape(-1, 3)
    o = mesh(name, vs, [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], m)
    if col is not None: a = o.data.color_attributes.new("c", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", col(X, Y, Z).reshape(-1).astype(np.float32))
    return o
SNOW = lambda: mat("#F4F7FC", .75, sss=.0)
def vnoise(X, Y, s=0):
    xi, yi = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - xi, Y - yi; h = lambda a, b: (np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453) % 1; u, v = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v
def mount(x, y, z, R, H, seed, haze=.35, tint="#9FC3E6", n=120):
    a = np.array(lin(tint)[:3]); rock, snow = np.array(lin("#5E6F8E")[:3]), np.array(lin("#F6F9FE")[:3])
    def f(X, Y): r = np.hypot(X, Y) / R; b = np.clip(1 - r, 0, 1) ** 1.12; q = sum(np.abs(vnoise(X / R * k * 3.2 + 9, Y / R * k * 3.2, seed + k) - .5) * 2 / k for k in (1, 2, 4)); return H * b * (1.16 - .42 * q) - .06 * H * (r > 1)
    def c(X, Y, Z): gx, gy = np.gradient(Z, 2 * R / (n - 1)); s = np.hypot(gx, gy); k = np.clip((s - 1.0 * H / R) / (.5 * H / R), 0, 1) * np.clip(1.25 - Z / H * .5, 0, 1); k = k[..., None]; C = snow * (1 - k) + rock * k; C = C * (1 - haze) + a * haze; return np.concatenate([C, np.ones_like(k)], -1)
    o = grid(f, -R, R, -R, R, n, n, mat("#FFFFFF", .9, vcol=True), "mount", c); o.location = (x, y, z); return o
TREE = {}
def tree(x, y, z, h=2.6, rot=0., col="#2F7A55"):
    if col not in TREE:
        vs, fs, ix = [], [], []
        def put(prof, dz, mi, seg_=18, wob=0.):
            v, f = lathe_g(prof, seg_); b = len(vs); vs.extend((q[0] * (1 + wob * (1 if k % 2 else -1)), q[1] * (1 + wob * (1 if k % 2 else -1)), q[2] + dz) for k, q in enumerate(v)); fs.extend(tuple(b + i for i in g) for g in f); ix.extend([mi] * len(f))
        put([(.05, 0), (.045, .22)], 0, 2)
        for i, (r, zz, hh) in enumerate(((.34, .14, .40), (.27, .36, .36), (.19, .56, .30), (.11, .74, .26))): put(smoothp([(.001, .06), (r * .8, .0), (r, .03), (r * .62, hh * .42), (r * .22, hh * .82), (.001, hh)], 3), zz, 0, 18, .035); put(smoothp([(r * .80, .115), (r * .72, .15), (r * .52, hh * .56), (r * .2, hh * .93), (.001, hh + .035)], 3), zz, 1, 18, .06)
        d = bpy.data.meshes.new("tree"); d.from_pydata(vs, [], fs); d.polygons.foreach_set("use_smooth", [True] * len(fs)); [d.materials.append(m) for m in (mat(col, .8), SNOW(), mat("#6B4226", .8))]; d.polygons.foreach_set("material_index", ix); TREE[col] = d
    o = bpy.data.objects.new("tree", TREE[col]); COL.objects.link(o); o.location = (x, y, z); o.scale = (h, h, h); o.rotation_euler = (0, 0, rot); return o
def text3(s, size, m, M, par=None, ext=.012):
    c = bpy.data.curves.new("txt", "FONT"); c.body = s; c.size = size; c.extrude = ext; c.align_x = "CENTER"; c.align_y = "CENTER"; c.font = FONT(); o = obj("txt", c, m, par); setm(o, M); return o
_f = {}
def FONT():
    if "f" not in _f:
        import glob; _f["f"] = bpy.data.fonts.load(next(p for p in sorted(glob.glob("/usr/share/fonts/**/*", recursive=True)) if p.endswith((".ttf", ".otf")) and "Inter" in p and ("ExtraBold" in p or "Black" in p) and "Italic" not in p))
    return _f["f"]
def puff(n, m): return [ball("sp", m, None, 1., 6) for _ in range(n)]
def lamp(rot, e, col="#FFF1DC", ang=2.5): l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = lin(col)[:3]; l.angle = math.radians(ang); o = bpy.data.objects.new("sun", l); COL.objects.link(o); o.rotation_euler = rot; return o
def sky(top, hor, bot="#E8F1FB", light=1.):                            # kleurverloop; de lucht verlicht ook de scène
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear(); g, r, b, o = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld"); s = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Generated"], s.inputs[0]); m = n.new("ShaderNodeMapRange"); m.inputs[1].default_value = -.2; m.inputs[2].default_value = .8; l.new(s.outputs[2], m.inputs[0]); l.new(m.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs[0]); l.new(b.outputs[0], o.inputs[0]); e = r.color_ramp.elements; e[0].position = .1; e[0].color = lin(bot); e[1].position = .75; e[1].color = lin(top); q = e.new(.24); q.color = lin(hor); b.inputs[1].default_value = light
def cloud(x, y, z, s, seed=0):
    rr = random.Random(seed)
    for i in range(7): o = ball("cl", mat("#FFFFFF", 1., emit=.25), None, 1., 14); o.location = (x + rr.uniform(-.2, .2) * s, y + (i - 3) * .42 * s, z + rr.uniform(-.05, .1) * s); k = s * (.55 - abs(i - 3) * .09) * rr.uniform(.85, 1.15); o.scale = (k, k * 1.15, k * .72)
CAM = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); COL.objects.link(CAM); S.camera = CAM; CAM.rotation_mode = "QUATERNION"; CAM.data.sensor_fit = "HORIZONTAL"; CAM.data.clip_end = 2000
def cam(eye, at, lens=40, fs=None, roll=0.): d = V(at) - V(eye); CAM.location = eye; CAM.rotation_quaternion = (d.to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Rz(roll)).to_quaternion(); CAM.data.lens = lens; CAM.data.dof.use_dof = bool(fs); CAM.data.dof.focus_distance = d.length; CAM.data.dof.aperture_fstop = fs or 8
def day(e=3.1): sky("#2F86D8", "#BFE0F7", light=.85); lamp((math.radians(48), 0, math.radians(52)), e)
def dusk(): sky("#4C8AD9", "#FFD9B5", "#F3DFE0", .85); lamp((math.radians(64), 0, math.radians(56)), 3.5, "#FFD09A")
def cast(*k): return [Friend(n, **CAST[n]) for n in k]
def flags(pts, f, c="#D8352A"):
    for x, y in pts: z = f(np.array(x), np.array(y)); o = lathe("fl", [(.02, 0), (.02, 1.15)], mat("#F6F6F6", .4), None, 8, False); o.location = (x, y, z); b = lathe("fb", [(.022, 1.0), (.022, 1.3)], mat(c, .4), None, 8, False); b.location = (x, y, z)
face_cam = lambda x, y, z=0, a=0.: T(x, y, z) @ Rz(a)
blink = lambda t, *at: max([0] + [1 - abs(t - a) / .09 for a in at if abs(t - a) < .09])

# ---------------------------------------------------------------- shots: elk geeft een functie(t) terug
def summit(warm=False):
    day(); f = lambda X, Y: -.035 * np.maximum(0, np.hypot(X * .8 - .2, Y) - 1.6) ** 1.7 + .05 * vnoise(X * .7, Y * .7, 3); grid(f, -14, 10, -14, 14, 90, 100, SNOW())
    mount(-120, -46, -34, 62, 60, 3); mount(-150, 26, -36, 80, 82, 8, .42); mount(-105, 66, -30, 46, 42, 5); mount(-100, -8, -34, 40, 34, 12, .3); mount(-170, -110, -34, 80, 66, 15, .5); mount(-170, 120, -34, 80, 70, 16, .5); grid(lambda X, Y: -26 + 6 * vnoise(X / 22, Y / 22, 5), -190, -24, -170, 170, 60, 80, mat("#DCE9F8", .9))
    cloud(-110, 34, 34, 13, 1); cloud(-100, -30, 30, 9, 2); cloud(-120, -6, 46, 8, 4)
    sg = lathe("post", [(.05, -.4), (.05, 2.0)], mat("#8A5A35", .7), None, 12, False); sg.location = (-1.6, 1.75, 0)
    return f
def sh1():
    f = summit(); red, yel, tea, pur = cast("red", "yel", "tea", "pur")
    b = box("sgn", .06, .95, .3, mat("#8A5A35", .7), None, .05); setm(b, T(-1.55, 1.75, 1.75) @ Rx(.05)); text3("SUMMIT", .2, mat("#FFF3DA", .6), T(-1.50, 1.75, 1.75) @ Rx(.05) @ Rz(pi / 2) @ Rx(pi / 2))
    def go(t):
        a = spring(t, .35, 1.9, 5); br = .012 * sin(t * 5); pt = V((.30, -.60, .98)); rest = V((.16, -.40, .12)); h = rest.lerp(pt, a)
        red.pose(T(.75, .05, 0) @ Rz(-.12), crouch=.06 + br, lean=-.08 * a, twist=-.18 * a, yaw=mix(0, .16, a), pitch=-.06 * a, roll=.10 * a, hl=(.10, .36, .16), hr=h, look=(mix(-.25, .1, a), .08), lid=blink(t, 1.55), brow=.5 + .5 * a, smile=1.1, open_=.55 * a + .1, mw=1.2, st=1 + .05 * sin(tau * 1.9 * max(0, t - .35)) * math.exp(-4 * max(0, t - .35)), pr=(-.05, -.5, .10) if a > .3 else (-.2, 0, -1), tm=t, wind=.25)
        y = eio(seg(t, 1.0, 1.35)); yel.pose(T(-.15, 1.02, 0) @ Rz(-.25), crouch=.05 - br, yaw=mix(-.35, -.62, y), roll=.05, look=(mix(-.2, .2, y), 0), lid=max(.12 + .22 * y, blink(t, .7, 1.9)), brow=-.1 + .6 * y, angry=0, smile=mix(.3, -.35, y), skew=.8 * y, mw=.75, tm=t, wind=.25)
        q = eio(seg(t, 1.3, 1.6)); tea.pose(T(-.75, -.60, 0) @ Rz(.08), crouch=.03 + br, yaw=mix(0, .42, q), look=(mix(-.1, .5, q), -.1), lid=blink(t, .5, 1.75), brow=.3 + .5 * q, smile=mix(.4, -.2, q), mw=.7, tm=t, wind=.25)
        pur.pose(T(.15, -1.0, 0) @ Rz(.25), crouch=.08 + abs(sin(t * 6.5)) * .08, yaw=.15, pitch=-.1, look=(.4, .1), lid=blink(t, 1.1), brow=.8, smile=1., open_=.45, mw=.95, hl=(.28, .22, .34 + .05 * sin(t * 13)), hr=(.28, -.22, .34 + .05 * sin(t * 13)), pl=(.1, .3, -1), pr=(.1, -.3, -1), tm=t, wind=.25)
        z = eio(seg(t, 0, 2.6)); cam((mix(6.4, 5.7, z), .10, 1.45), (0, .0, mix(1.62, 1.56, z)), 53, 6.3)
    return go
def sh2():
    day(); f = lambda X, Y: .06 * vnoise(X * .5, Y * .5, 2) + .02 * vnoise(X * 2, Y * 2, 7) + .05 - .05 * np.exp(-((np.abs(Y) - .17) / .07) ** 2) * (X < 4.2); grid(f, -40, 12, -14, 14, 200, 200, SNOW()); grid(lambda X, Y: .0 * X - .06, -320, 14, -200, 200, 4, 4, SNOW())
    mount(-250, -70, -4, 90, 62, 3, .45); mount(-280, 60, -4, 110, 84, 8, .5); mount(-230, 10, -4, 60, 32, 5, .4); cloud(-200, 40, 62, 16, 1); cloud(-190, -44, 52, 13, 2)
    for x, y, h in ((-30, 7, 2.6), (-34, -8, 3), (-44, 12, 3.4), (-50, -15, 3)): tree(x, y, 0, h)
    red, yel, tea, pur = cast("red", "yel", "tea", "pur"); mm = Marmot(); drops = [ball("sw", mat("#8FD3FF", .1), None, .028, 8) for _ in range(9)]
    def go(t):
        for i, (c, k) in enumerate(((red, 0), (yel, 1), (tea, 2), (pur, 3))):
            ph = t * 5.2 - k * 1.25; u = (ph / tau) % 1; push = eio(seg(u, 0, .45)) - eio(seg(u, .55, 1)); x = 2.1 - k * 1.38 + .34 * t + .10 * math.sin(ph - 1.); y = (.10, .02, -.04, .06)[k]
            hx, hz = mix(.50, -.30, push), mix(.42, .18, push) + .12 * sin(pi * seg(u, .55, 1)); tired = k > 0; pd = (mix(-.25, -.85, push), 0, -1)
            kw = dict(lid=.30 + .1 * sin(t * 2 + k), brow=.1, angry=-.55, smile=-.75, open_=.28 + .14 * push, mw=.6, pitch=.12 + .16 * push, look=(-.2, -.3)) if tired else dict(lid=blink(t, 1.2), brow=.6, smile=1.05, open_=.5, mw=1.1, pitch=-.12 + .14 * push, look=(.0, .1))
            if k == 1: q = eio(seg(t, 1.35, 1.6)); kw.update(yaw=-.42 * q, look=(-.75 * q, -.55 * q), lid=mix(kw["lid"], .1, q), brow=mix(.1, .9, q))
            if k == 0 and t > 1.9: q = eio(seg(t, 1.9, 2.15)); kw.update(yaw=-.35 * q, look=(-.7 * q, -.6 * q), smile=mix(1.05, -.2, q), open_=mix(.5, .16, q), mw=mix(1.1, .55, q), brow=1.)
            c.pose(T(x, y, .02), crouch=.18 + .28 * push, lean=.22 + .42 * push, hl=(hx, .36, hz), hr=(hx, -.36, hz), pl=pd, pr=pd, tm=t, wind=.05, **kw)
            if tired:
                for j in range(3): a = (t * 1.5 + j / 3 + k * .21) % 1; o = drops[(k - 1) * 3 + j]; h = c.root.matrix_basis @ c.H.translation; o.location = h + V((-.12 - .42 * a, (.35 if j % 2 else -.35) * (1 + a * .5), .32 + .5 * a - 1.0 * a * a)); o.scale = [max(.01, 1 - a) * z for z in (1, 1, 1.4)]
        q = eio(seg(t, 1.75, 1.95)) - eio(seg(t, 2.35, 2.5)); mm.pose(T(-.5 + 1.75 * t, -1.30, .0) @ Rz(-.05) @ Sc(1.3), t * 17, -.62 * q, .02)
        cam((7.0 + .25 * t, -3.2, 1.75), (.85 + .3 * t, -.12, 1.52), 54, 7)
    return go
def sh3():
    day(2.3); A = math.radians(31); k = 1.75; f = lambda X, Y: -math.tan(A) * X + .40 * np.cos(k * X) * np.cos(k * Y) + .04 * vnoise(X * 2, Y * 2, 4); grid(f, -24, 12, -14, 14, 260, 200, SNOW())
    mount(-120, -70, -10, 60, 74, 3, .4); mount(-130, 78, -10, 60, 80, 8, .4); cloud(-70, 24, 56, 9, 3); cloud(-60, -20, 50, 7, 5)
    rr = random.Random(5); [tree(x, y, float(f(np.array(x), np.array(y))) - .1, rr.uniform(2.6, 4), rr.random() * 6) for x, y in ((-19, 4.8), (-17, -5.4), (-12, 5.4), (-9, -5.2), (-14, 7), (-5, 5.2), (-6, -6.5), (-2, -5.0), (-20, 0.5), (-22, -2.4), (1, 5.4))]
    red, yel, tea, pur = cast("red", "yel", "tea", "pur"); sb = ball("snowball", SNOW(), None, 1., 26); sp = puff(39, SNOW()); hop = tau / k; hp = .46
    def path(u, y0, h=1.0): i = math.floor(u); a = u - i; g = lambda n: float(f(np.array(n * hop), np.array(y0))); x = u * hop; return x, mix(g(i), g(i + 1), a) + 4 * h * a * (1 - a), a
    def go(t):
        n = 0
        for i, (c, y0, st, sg) in enumerate(((red, .0, -.95, 1), (yel, hop / 2 * .98, -.42, -1), (tea, -hop / 2 * .98, .10, 1))):
            u = (t - st) / hp - 4.; y = y0 + .10 * sin(u * 2.2); uu = u + (.0 if abs(y0) < .1 else .5); x, z, a = path(uu, 0. if abs(y0) < .1 else y0, .95 + .15 * i); q = max(0, 1 - min(a, 1 - a) / .16); fl = t * 15 + i
            pre = u < -3.6
            c.pose(T(x, y, z) @ Rz(sg * .35 * sin(u * 1.9)) @ Ry(mix(-.25, .55, a)) @ Rx(.22 * sin(u * 2.6 + i)), crouch=.1 + .6 * q, st=1.16 - .42 * q, lean=.1 + .25 * sin(u * 3), hl=(.12 + .25 * sin(fl), .42, .62 + .28 * cos(fl)), hr=(.12 - .25 * sin(fl), -.42, .62 - .28 * cos(fl)), pl=(.5 * cos(fl), .9, .3 * sin(fl)), pr=(-.5 * cos(fl), -.9, .3 * cos(fl)), look=(.2 * sin(fl * .5), .1), brow=1., angry=-.6, smile=-.5 if i else .8, open_=.95, mw=.85 if i else 1.15, wind=.75, tm=t, plow=.4 * sin(u * 3), roll=.15 * sin(fl * .6), pitch=-.15)
            for j in range(13):                                          # opstuivende sneeuw bij elke landing
                o = sp[n]; n += 1; e = a * hp; rj = random.Random(j * 7 + i * 100 + math.floor(uu)); an = rj.random() * tau; v = rj.uniform(.8, 2.4); bx = math.floor(uu) * hop; bz = float(f(np.array(bx), np.array(0. if abs(y0) < .1 else y0))); o.location = (bx + cos(an) * v * e + .8 * e, y + sin(an) * v * e, bz + rj.uniform(1.5, 3.8) * e - 5 * e * e); r = rj.uniform(.04, .12) * max(0, 1 - a * 1.1); o.scale = (r, r, r)
        u = (t - 2.9) / .5 + 1.98; y = mix(.75, -.25, seg(t, .9, 2.8)); x, z, a = path(u, .35, .5); R = .74; z += R * .72; M = T(x, y, z) @ Ry(u * 4.1) ; setm(sb, M @ Sc(R, R * .97, R)); pur.pose(M @ T(0, 0, -.88), hl=(.05, .85, .75), hr=(.05, -.85, .75), pl=(.3, 1, .5), pr=(-.3, -1, .5), feet=((0, .22, -.02), (0, -.22, -.02)), brow=1, angry=-.8, smile=-.6, open_=1., mw=.9, look=(.5 * sin(t * 9), .4 * cos(t * 9)), wind=.2, tm=t)
        s_ = .05 * math.exp(-((t * 1000 % 460) / 90)) ; cam((7.6, -.4, float(-math.tan(A) * 7.6) + 2.3 + s_), (-.8, .05, float(math.tan(A) * .8) + .15 + s_), 47, 9)
    return go
def lift(run):                                          # dalstation met stoeltjes; run(t) = hoe ver de kabel al gelopen is
    st, rd, wh = mat("#5E6B7D", .4), mat("#C8372C", .45), mat("#F4F1EA", .5)
    for y in (1.55,): 
        for z0 in (0,): p = lathe("pyl", [(.2, 0), (.15, 4.4)], st, None, 18, False); p.location = (-3.6, y, z0)
    h = box("house", 2.6, 2.3, .95, rd, None, .2); h.location = (-3.7, 1.55, 4.55); h2 = box("stripe", 2.64, 2.34, .16, wh, None, .05); h2.location = (-3.7, 1.55, 4.42); r = box("roofs", 2.7, 2.4, .2, SNOW(), None, .1); r.location = (-3.7, 1.55, 5.1)
    p = lathe("pyl2", [(.2, 0), (.13, 7.5)], st, None, 18, False); p.location = (-13, -.6, 0); a = box("arm", .3, 3.4, .22, st, None, .05); a.location = (-13, -.6, 7.4)
    ends = (V((-3.3, 2.3, 4.1)), V((-13, .8, 7.25)), V((-3.3, .75, 4.1)), V((-13, -1.9, 7.25))); 
    for a_, b_ in ((ends[0], ends[1]), (ends[2], ends[3])): c = Tube("cable", mat("#30353D", .4), None, 6, 6); c.set([a_, b_, b_ + (b_ - a_) * 1.4], .028)
    ch = []
    for i in range(4):
        e = obj("chair", None); s_ = box("seat", .42, 1.15, .07, mat("#2C3440", .4), e, .03); s_.location = (0, 0, -1.72); b = box("back", .07, 1.15, .5, mat("#F5B52E", .5), e, .03); b.location = (-.2, 0, -1.45); g = Tube("hang", st, e, 14, 8); g.set([(0, 0, 0), (-.02, 0, -.6), (-.28, 0, -1.1), (-.24, 0, -1.7)], .03); b2 = Tube("bar", st, e, 10, 8); b2.set([(-.24, -.55, -1.2), (.26, -.55, -1.42), (.26, .55, -1.42), (-.24, .55, -1.2)], .02); ch.append(e)
    def upd(t):
        for i, e in enumerate(ch):
            ln = i % 2; a_, b_ = (ends[0], ends[1]) if ln == 0 else (ends[2], ends[3]); u = (i // 2 * .52 + (.16 if ln else .1) + (run(t) if ln else -run(t))) % 1.15; vel = (run(t + .02) - run(t - .02)) / .04; sw = 1.0 * math.exp(-2.6 * max(0, t - .55)) * sin(8 * max(0, t - .55)) * .28; setm(e, T(a_.lerp(b_, u)) @ Rz(pi if ln == 0 else 0) @ Ry(sw))
    return upd
def sh4():
    dusk(); f = lambda X, Y: .05 * vnoise(X * .6, Y * .6, 3) + np.maximum(0, -X - 6) * .42; grid(f, -60, 9, -30, 30, 160, 120, SNOW()); mount(-130, -30, 8, 70, 80, 3, .35, "#E9BFC4"); mount(-140, 50, 8, 70, 72, 8, .4, "#E9BFC4")
    rr = random.Random(8); [tree(x, y, float(f(np.array(x), np.array(y))) - .1, rr.uniform(2.8, 4.4), rr.random() * 6) for x, y in ((-9, -4.5), (-12, -6.5), (-15, -4), (-18, -8), (-10, 6), (-14, 5), (-19, 6.5), (-24, -5), (-26, 3), (-8, -7.5), (-22, 10), (-30, -10), (-30, 8))]
    up = lift(lambda t: .13 * (1 - (1 - cl(t / .55)) ** 1.6)); red, yel, tea, pur = cast("red", "yel", "tea", "pur")
    po = lathe("sp", [(.06, 0), (.06, 2.5)], mat("#8A5A35", .7), None, 12, False); po.location = (-1.5, -1.28, 0); po.scale = (1, 1, 1.22); B = obj("board", None); b = box("bd", .08, 1.45, .62, mat("#C8372C", .5), B, .06); text3("CLOSED", .32, mat("#FFFFFF", .5), T(.05, 0, 0) @ Rz(pi / 2) @ Rx(pi / 2), B); g = box("bg", .06, 1.45, .62, mat("#2E9B5B", .5), B, .06); g.location = (-.06, 0, 0); text3("OPEN", .34, mat("#FFFFFF", .5), T(-.10, 0, 0) @ Rz(-pi / 2) @ Rx(pi / 2), B)
    clump = lathe("clump", [(.01, -.10), (.30, -.09), (.36, .02), (.24, .15), (.01, .20)], SNOW(), None); bits = puff(16, SNOW())
    def go(t):
        up(t); setm(B, T(-1.4, -1.28, 2.95) @ Sc(1.15) @ Rz(pi * (1 - spring(t, .5, 1.6, 5)) if t > .5 else pi)); br = .012 * sin(t * 4.5); L = 1.0
        away = dict(yaw=1.0, pitch=-.28, look=(.6, .3), brow=.9, smile=-.4, open_=.35, mw=.55)
        def turn(c, M, at, to, look, **k):
            q = eio(seg(t, at, at + .5)); e = eio(seg(t, at + .55, at + .8)); a = dict(away); a.update(k); y0 = a["yaw"]
            c.pose(M, crouch=.05 + br, yaw=mix(y0, to, q), pitch=mix(a["pitch"], .02, q), roll=.04 * q, look=(mix(a["look"][0], look, q), mix(.3, 0, q)), lid=max(mix(.02, .44, e), blink(t, at + .12)), brow=mix(.9, -.35, e), angry=.25 * e, smile=mix(-.4, -.55, q), open_=.35 * (1 - q), mw=.62, hl=(.12, .38, .08), hr=(.12, -.38, .08), tm=t, wind=.08)
        turn(tea, T(-.62, -.72, 0), 1.30, .62, .75); turn(yel, T(-.35, .98, 0), 1.05, -.78, -.8, yaw=.75); turn(pur, T(.55, -1.0, 0) @ Rz(.1), 1.62, .85, .8)
        q = eio(seg(t, 2.05, 2.25)); g = eio(seg(t, 2.45, 2.6)); hit = 3.02; sq = math.exp(-9 * max(0, t - hit)) * cos(26 * max(0, t - hit)) if t > hit else 0; ey = -.75 if t < 2.2 else .75 if t < 2.38 else -.1
        red.pose(T(.42, .10, 0), crouch=.05 + br + .28 * max(0, sq), st=1 - .16 * sq, yaw=mix(1.0, 0, q), pitch=mix(-.28, .02, q) + (.10 if t > hit else 0), look=(mix(.6, ey, q), mix(.3, .0, q)), lid=1. if t > hit and t < hit + .16 else (.5 if t > hit else blink(t, 2.02)), brow=mix(.9, 1.1, q), angry=-.7 * g, smile=mix(-.4, .75, g) if t < hit else -.3, open_=mix(.35, .30, g) if t < hit else .12, mw=mix(.55, 1.25, g) if t < hit else .7, hl=(.12 + .1 * g, .40, .08 + .32 * g), hr=(.12 + .1 * g, -.40, .08 + .32 * g), pl=(-.2, .3, -1), pr=(-.2, -.3, -1), tm=t, wind=.08)
        hd = red.root.matrix_basis @ red.H; top = (hd @ T(-.04, 0, .56)).translation; z = top.z if t > hit else top.z + 6 * (1 - ((t - hit + .42) / .42) ** 2) if t > hit - .42 else 30; setm(clump, T(top.x, top.y, z) @ Sc(1 + .18 * max(0, sq), 1 + .18 * max(0, sq), 1 - .3 * sq)); 
        for i, o in enumerate(bits):
            e = t - hit; rj = random.Random(i); an = rj.random() * tau; v = rj.uniform(.6, 1.7); o.location = (top.x + cos(an) * (.3 + v * e), top.y + sin(an) * (.3 + v * e), top.z + 1.6 * e - 5 * e * e) if e > 0 else (0, 0, -5); r = rj.uniform(.02, .06); o.scale = (r,) * 3
        cam((mix(6.5, 5.6, eio(seg(t, .9, 2.6))), -.02, 1.55), (0, -.02, mix(2.15, 1.72, eio(seg(t, .9, 2.6)))), mix(42, 48, eio(seg(t, .9, 2.6))), 7)
    return go
GOLD = lambda: mat("#FFB81F", .35, emit=.9)
class Ribbon:                                           # de gouden route als een plat, lichtgevend lint
    def __init__(s, n=160): s.n = n; s.o = mesh("rib", [(0, 0, 0)] * (n * 2), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], GOLD()); m = s.o.modifiers.new("s", "SOLIDIFY"); m.thickness = .05; m.offset = 1
    def set(s, fn, a, b, w):
        P = [V(fn(mix(a, b, i / (s.n - 1)))) for i in range(s.n)]; X = []
        for i, p in enumerate(P): d = (P[min(i + 1, s.n - 1)] - P[max(i - 1, 0)]); side = V((-d.y, d.x, 0)); side = side.normalized() if side.length > 1e-6 else V((0, 1, 0)); ww = w * min(1, (i + 1) / 5, (s.n - i) / 5); X += [p - side * ww, p + side * ww]
        s.o.data.vertices.foreach_set("co", np.array(X, np.float32).reshape(-1)); s.o.data.update()
def phone(par=None, glow=1.):
    e = obj("phone", None, None, par); box("body", .035, .27, .54, mat("#14181F", .25), e, .017); s_ = box("scr", .008, .245, .51, mat("#DDEBF7", .3, emit=glow * .5), e, .003); s_.location = (.018, 0, 0)
    for pts, c, w in (([(-.08, .20), (.07, .10), (-.05, -.02), (.06, -.12), (.0, -.20)], "#FFB81F", .012), ([(.08, .22), (.10, .05), (.04, -.06)], "#D8352A", .006), ([(-.10, .16), (-.09, 0), (-.10, -.16)], "#2B6CB0", .006)): q = Tube("ln", mat(c, .4, emit=.6), e, 24, 6); q.set([(.023, y, z) for y, z in pts], w, .3, (1, 0, 0))
    d = bpy.data.meshes.new("ic"); d.from_pydata([(-.0185, .085, -.03), (-.0185, -.085, -.03), (-.0185, -.085, .14), (-.0185, .085, .14)], [], [(0, 1, 2, 3)]); uv = d.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; m = bpy.data.materials.new("ic"); m.use_nodes = True; n = m.node_tree.nodes; im = n.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "store/icon-512.png")); bs = next(x for x in n if x.type == "BSDF_PRINCIPLED"); m.node_tree.links.new(im.outputs[0], bs.inputs["Base Color"]); m.node_tree.links.new(im.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .35; obj("ic", d, m, e); return e
    e = obj("phone", None, None, par); box("body", .035, .27, .54, mat("#14181F", .25), e, .017); s_ = box("scr", .008, .245, .51, mat("#BFE3FF", .3, emit=glow), e, .003); s_.location = (.018, 0, 0); return e
def sh6():
    f = summit(); red, yel, tea, pur = cast("red", "yel", "tea", "pur"); ph = phone(); rib = Ribbon(); gl = bpy.data.lights.new("gl", "POINT"); gl.color = lin("#FFD070")[:3]; gl.shadow_soft_size = .3; go_ = bpy.data.objects.new("gl", gl); COL.objects.link(go_)
    def go(t):
        u = spring(t, .12, 1.7, 5); wow = eo(seg(t, .62, .85)); br = .012 * sin(t * 5); hop = .10 * abs(sin(max(0, t - .8) * 7)) * wow
        yel.pose(T(.75, .10, 0), crouch=.05 + br, lean=-.04, yaw=.04, pitch=mix(.0, .18, u) - .22 * wow, look=(-.1, mix(0, -.5, u) + .6 * wow), lid=blink(t, .45, 1.6), brow=.3 + .7 * wow, smile=1.1, open_=.15 + .5 * wow, mw=1.1, hr=(mix(.12, .47, u), mix(-.40, -.17, u), mix(.1, .30, u)), hl=(mix(.12, .30, wow), mix(.4, .48, wow), mix(.1, .85, wow)), pl=(-.3, .2, -1), tm=t, wind=.25); yel.show(False, "pole")
        H = yel.root.matrix_basis @ yel.handR; P = T(H.translation + V((.03, .0, .27))) @ Rz(pi - .25) @ Ry(.18); setm(ph, P)
        tea.pose(T(-.10, -.72, 0) @ Rz(.12), crouch=.05 - br, lean=.16, yaw=.28, pitch=.14 - .16 * wow, look=(.45, -.45 + .5 * wow), lid=blink(t, 1.2), brow=.3 + .8 * wow, smile=mix(.2, 1., wow), open_=.5 * wow, mw=.9, tm=t, wind=.25)
        pur.pose(T(.62, 1.02, hop) @ Rz(-.3), crouch=.05, yaw=-.32, pitch=.05 - .15 * wow, look=(-.5, -.1 + .3 * wow), brow=.4 + .7 * wow, smile=1.1, open_=.2 + .6 * wow, mw=1.05, hl=(.15, mix(.4, .36, wow), mix(.1, .95, wow)), hr=(.15, mix(-.4, -.36, wow), mix(.1, .95, wow)), pl=(0, .5, 1 if wow > .5 else -1), pr=(0, -.5, 1 if wow > .5 else -1), tm=t, wind=.25)
        a = spring(t, .9, 1.9, 5); rx, ry = -2.3 - .5 * max(0, t - 1.2), -1.95 - .35 * max(0, t - 1.2); red.pose(T(rx, ry, float(f(np.array(rx), np.array(ry)))) @ Rz(.15), crouch=.03, lean=-.05, twist=-.2 * a, yaw=.10, look=(.4 - .6 * a, .0), lid=.12, brow=.7, smile=.9, open_=.35 * a, mw=1.1, hr=V((.12, -.40, .12)).lerp(V((.25, -.60, .85)), a), hl=(.12, .4, .1), pr=(0, -.6, .2) if a > .3 else (-.2, 0, -1), tm=t, wind=.25)
        c0 = P.translation + V((.05, 0, .1)); e = eio(seg(t, .55, 1.75))
        def fn(s_): x = s_; z = c0.z + 1.15 * sin(min(1, x * 1.25) * pi * .55) * (1 - x * .25) + .10 * sin(x * 16) - 2.9 * max(0, x - .52) ** 1.35; return (c0.x + 3.6 * x ** 1.2, c0.y - .2 - 1.25 * sin(x * 5.2) * x ** .5 * 1.0, z)
        rib.o.hide_render = e < .02; rib.set(fn, 0, max(.03, e), .085); go_.location = c0 + V((.3, 0, .1)); gl.energy = 30 * wow
        z = eio(seg(t, 0, 2.1)); cam((mix(5.4, 6.0, z), .05, 1.55), (0, .05, mix(1.60, 1.72, z)), 50, 6.3)
    return go
def sh7():
    dusk(); sl = .30; f = lambda X, Y: -sl * X + .012 * np.maximum(0, np.abs(Y - 1.5 * np.sin(X * .42)) - 4) ** 2 + .05 * vnoise(X * .7, Y * .7, 3); grid(f, -40, 60, -26, 26, 330, 150, SNOW()); mount(-130, -46, 16, 74, 84, 3, .35, "#E9BFC4"); mount(-150, 52, 16, 80, 96, 8, .4, "#E9BFC4"); cloud(-90, 14, 74, 9, 3)
    rr = random.Random(3)
    for i in range(110):
        x = rr.uniform(-38, 34); s_ = rr.choice((-1, 1)); y = 1.5 * sin(x * .42) + s_ * (4.4 + 12 * rr.random() ** 1.6); tree(x, y, float(f(np.array(x), np.array(y))) - .1, rr.uniform(2.4, 4.6), rr.random() * 6)
    trk = lambda x: 1.5 * sin(x * .42) + .0; rib = Ribbon(260); yel, tea, pur = cast("yel", "tea", "pur"); sp = puff(66, SNOW()); fz = lambda x, y: float(f(np.array(x), np.array(y)))
    def at(x, dy): y = trk(x) + dy; d = .63 * cos(x * .42); tn = -.265 * sin(x * .42); return V((x, y, fz(x, y) + .02)), math.atan(d), tn
    def go(t):
        v = 6.6; n = 0
        for i, (c, off, dy) in enumerate(((yel, 0, 0.), (tea, -2.0, .75), (pur, -2.7, -.95))):
            x = -9 + v * t + off; p, a, tn = at(x, dy); bank = tn * 1.9; h = .10 * sin(t * 6 + i)
            c.pose(T(p) @ Rz(a) @ Ry(math.atan(sl) * .95) @ Rx(-bank), crouch=.38 + .1 * sin(t * 5 + i), lean=.32, tilt=bank * .5, yaw=-.0 - a * .3, pitch=-.32, look=(0, .05), lid=blink(t, .8 + .4 * i), brow=.9, smile=1.15, open_=(.55, .4, .75)[i], mw=1.1, hl=(.30, .55, .34 + h), hr=(.30, -.55, .34 - h), pl=(-1, .25, -.35), pr=(-1, -.25, -.35), wind=.95, tm=t, gap=.13)
            for j in range(22):
                o = sp[n]; n += 1; ag = ((t * 2.1 + j / 22) % 1); rj = random.Random(j + i * 40); xx = x - ag * v * .476; q, aa, tq = at(xx, dy); sd = 1 if tq > 0 else -1; e = ag * .476; o.location = q + V((.0, -sd * (.12 + (1.1 + 2.2 * rj.random()) * e), (1.4 + 2. * rj.random()) * e - 4.5 * e * e + .03)); r = rj.uniform(.03, .10) * min(1, abs(tq) * 6) * (1 - ag); o.scale = (max(.001, r),) * 3
        xc = -9 + v * t; rib.set(lambda x: (x, trk(x), fz(x, trk(x)) + .035), xc - 1.0, xc + 9, .17)
        cx = xc + 4.3; cy = trk(cx) * .75 - .75; tx = xc - .9; cam((cx, cy, fz(cx, cy) + 1.35), (tx, trk(tx) * .92 - .05, fz(tx, trk(tx)) + 1.12), 36, 9, .05 * sin(t * 2.4))
    return go
def sh8():
    dusk(); f = lambda X, Y: .05 * vnoise(X * .6, Y * .6, 3) - .25 + 1.75 * np.exp(-((X + 8.2) / 2.6) ** 2); grid(f, -80, 8, -40, 40, 260, 120, SNOW()); mount(-150, -44, -4, 70, 66, 3, .35, "#E9BFC4"); mount(-170, 36, -4, 90, 92, 8, .42, "#E9BFC4"); cloud(-120, -18, 46, 9, 2); cloud(-120, 26, 58, 8, 4)
    rr = random.Random(9); [tree(x, y, -.25, rr.uniform(2.6, 4.2), rr.random() * 6) for x, y in ((-22, -9), (-24, -5.5), (-20, 9), (-26, 6), (-30, -2.4), (-32, 2.4), (-28, 11), (-19, -12), (-34, -8), (-36, 7))]
    wd, dw = mat("#A9693B", .7), mat("#7A4526", .75)
    for i in range(9): b = box("deck", .42, 7, .12, wd if i % 2 else mat("#B57444", .7), None, .02); b.location = (1.7 - i * .44, 0, -.10)
    for y in np.arange(-3.3, 3.4, 1.1): b = lathe("ps", [(.055, 0), (.055, .95)], dw, None, 12, False); b.location = (-2.15, y, -.05)
    for z in (.45, .88): b = box("rail", .09, 7, .1, dw, None, .03); b.location = (-2.15, 0, z)
    b = box("rs", .13, 7, .06, SNOW(), None, .03); b.location = (-2.15, 0, .96)
    tb = box("table", .85, 3.0, .10, mat("#C98A52", .5), None, .04); tb.location = (.85, 0, .78); [setattr(lathe("tl", [(.06, 0), (.05, .75)], dw, None, 12, False), "location", (.85, y, 0)) for y in (-1.2, 1.2)]
    bn = box("bench", .4, 3.0, .08, dw, None, .03); bn.location = (-.12, 0, .42)
    P = [(-1.72, 3.1, 0), (-1.72, -3.1, 0)]; lamps = []
    pr = Tube("wire", mat("#2A2A2A", .5), None, 26, 6); wp = [V((-1.9, y, 3.4 + .10 * y * y * .55)) for y in np.linspace(-2.8, 2.8, 9)]; pr.set(wp, .012)
    for i in range(11): y = -2.5 + i * .5; o = ball("bulb", mat("#FFD27A", .3, emit=9), None, .055, 10); o.location = (-1.9, y, 3.4 + .055 * y * y - .08)
    yel, tea, pur, red = cast("yel", "tea", "pur", "red"); mm = Marmot()
    def mug(col, s=1.):
        e = obj("mug", None); lathe("m", [(.075, 0), (.085, .01), (.09, .16), (.08, .165), (.074, .13)], mat(col, .3), e, 22, False); c = lathe("cr", [(.001, .19), (.05, .185), (.078, .155), (.07, .13)], mat("#FFFFFF", .8), e, 18); h = torus("mh", .055, .015, mat(col, .3), e); setm(h, T(0, -.10, .085) @ Ry(pi / 2)); setm(e, Sc(s)); return e
    mg = [mug("#D8352A"), mug("#FFFFFF"), mug("#1F9A98"), mug("#F5B52E", .62)]; stm = [Tube("steam", mat("#FFFFFF", 1., emit=.35), None, 14, 8) for _ in range(3)]
    ph = phone(None, 1.2); setm(ph, T(1.0, .45, .845) @ Rz(.25) @ Ry(-1.50)); text3("", .1, GOLD(), Matrix())
    def go(t):
        lk = eio(seg(t, .75, 1.0)) - eio(seg(t, 1.95, 2.25)); lg = eio(seg(t, 2.25, 2.45)); hk = abs(sin(t * 15)) * lg * (1 - .5 * seg(t, 3.4, 4.4)); toast_ = eio(seg(t, 2.7, 2.95)) - eio(seg(t, 3.5, 3.8)); br = .01 * sin(t * 4)
        seat = [(yel, -.02, 1), (tea, -.98, -1), (pur, .96, 1)]
        for i, (c, y, q) in enumerate(seat):
            up_ = toast_ * .16; hx, hz = .52 + .06 * toast_, .30 + up_; look = {0:(-.1, 0), 1:(.35, 0), 2:(-.35, 0)}[i]; yw = {0:0, 1:.32, 2:-.36}[i]; side = (-1.35, -1.0, -1.6)[i]
            c.pose(T(-.12, y, .0), px=0, pz=(-.02, -.10, .02)[i], crouch=.12, feet=((.34, .15, 0.02), (.34, -.15, 0.02)), lean=.03 + .05 * hk, yaw=mix(yw, side, lk), pitch=mix(.03, -.04, lk) - .16 * lg + .06 * hk, roll=.06 * sin(t * 3 + i) * lg, look=(mix(look[0], -.7, lk), 0), lid=max(blink(t, .4 + .2 * i), .82 * lg * (1 if i != 0 else .0)), brow=.5 + .3 * lg, smile=1.15, open_=mix(.08, .72, lg) * (1 - .15 * hk), mw=1.1, st=1 + .02 * hk, hl=(hx, .13, hz + .01 * br), hr=(hx, -.13, hz), tm=t, wind=.06); c.show(False, "pole", "ski", "bind")
            hM = c.root.matrix_basis; m_ = (hM @ c.handL).translation.lerp((hM @ c.handR).translation, .5); setm(mg[i], T(m_ + V((.035, 0, -.09))) @ Rz(.3 * i)); stm[i].set([m_ + V((.03 + .0, .035 * sin(z * 9 - t * 3.5 + i) * (z * 2.2), .14 + z)) for z in np.linspace(0, .42, 6)], lambda x: .020 * sin(pi * cl(x * .96 + .04)), 1.)
        mm.pose(T(.98, -1.18, .83) @ Rz(.35 - .9 * lk), 0, .1 + .25 * sin(t * 2) * lg, -.1 * lg, hands=((.20, .06, .24 + .06 * toast_), (.20, -.06, .24 + .06 * toast_))); setm(mg[3], T(.98, -1.18, .83) @ Rz(.35 - .9 * lk) @ T(.23, 0, .17 + .06 * toast_) @ Sc(.62))
        ph_ = t * 5.6; u = (ph_ / tau) % 1; push = eio(seg(u, 0, .45)) - eio(seg(u, .55, 1)); hx = mix(.5, -.3, push); hz = mix(.42, .18, push); y = 2.75 - 1.02 * t; wv = eio(seg(t, 1.0, 1.2)) - eio(seg(t, 1.9, 2.1)); red.pose(T(-8.2, y, float(f(np.array(-8.2), np.array(y))) + .02) @ Rz(-pi / 2 + .25) @ Sc(1.15), crouch=.2 + .25 * push * (1 - wv), lean=(.25 + .4 * push) * (1 - .7 * wv), yaw=.95, pitch=-.05, look=(.5, 0), brow=.8, smile=1.1, open_=.6, mw=1.15, hl=V((hx, .36, hz)).lerp(V((.05, .62 + .10 * sin(t * 18), 1.02)), wv), hr=(hx, -.36, hz), pl=V((mix(-.25, -.85, push), 0, -1)).lerp(V((.2, .3, 1)), wv), pr=(mix(-.25, -.85, push), 0, -1), tm=t, wind=.05)
        z = eio(seg(t, 0, 4.7)); cam((mix(5.6, 5.9, z), .0, 1.72), (0, 0, mix(1.66, 1.70, z)), 48, 9)
    return go

# ---------------------------------------------------------------- renderen
r = S.render; r.engine = "CYCLES"; c = S.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "BALANCED"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.seed = 7
r.resolution_x = W; r.resolution_y = round(W * 16 / 9 / 2) * 2; r.image_settings.file_format = "PNG"; r.use_persistent_data = True; r.film_transparent = False; S.view_settings.view_transform = os.environ.get("VIEW", "Standard"); r.use_motion_blur = BLUR; r.motion_blur_shutter = .4
FN = dict(s1=sh1, s2=sh2, s3=sh3, s4=sh4, s6=sh6, s7=sh7, s8=sh8)
def clear():
    global TREE; TREE.clear(); MATS.clear(); _f.clear(); Tube.c = 0
    for o in list(bpy.data.objects):
        if o is not CAM: bpy.data.objects.remove(o)
    for col in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.materials, bpy.data.worlds):
        for x in list(col): col.remove(x)
def frame(go, t, path):
    if BLUR:                                            # drie standen rond dit beeld vastleggen: Cycles maakt er bewegingsonscherpte van
        obs = [o for o in bpy.data.objects if o.name.split(".")[0] not in ("tree", "mount", "g", "cl", "sun")]
        for o in obs: o.animation_data_clear()
        for k in (0, 2, 1):
            go(max(0, t + (k - 1) / FPS))
            for o in obs: o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_quaternion", frame=k); o.keyframe_insert("scale", frame=k)
        S.frame_set(1)
    else: go(t)
    r.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
    out = sys.argv[1]; a = sys.argv[2:]; os.makedirs(out, exist_ok=True)
    if a[0] == "stills":
        for g in sorted({x.split(":")[0] for x in a[1:]}):
            clear(); go = FN[g]()
            for x in a[1:]:
                if x.split(":")[0] == g: t0 = time.time(); frame(go, float(x.split(":")[1]), f"{out}/{x.replace(':', '-')}.png"); print(x, round(time.time() - t0, 1), "s", flush=True)
    else:
        for g in (SHOTS if a[0] == "all" else a):
            clear(); go = FN[g](); n = round(SHOTS[g] * FPS); t0 = time.time(); d = 0
            for i in range(0, n, STEP):
                p = f"{out}/{g}-{i:04d}.png"
                if os.path.exists(p): continue
                frame(go, i / FPS, p + ".tmp.png"); os.replace(p + ".tmp.png", p); d += 1
                if d % 10 == 0: print(g, i, "/", n, round((time.time() - t0) / d, 1), "s per beeld", flush=True)
            print(g, "klaar", flush=True)
