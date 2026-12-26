#!/usr/bin/env python3
"""3D-film "The mountain lights up" (Instagram): donkere berg, oplichtende pistes en een afdaling door je eigen ogen. Blender (Cycles), alleen code.

  uv venv --python 3.13 ~/bl/v && uv pip install --python ~/bl/v/bin/python bpy==5.3.1 numpy scipy numba opencv-python-headless OpenEXR
  ~/bl/v/bin/python tools/promo-night.py <map> stills m1:1.2 p1:3.0     proefbeelden (shot:seconde)
  ~/bl/v/bin/python tools/promo-night.py <map> m1 p1:0-90 ...            alle beelden van een shot, of een deel; wat er al is wordt overgeslagen
  Omgeving: W=720 (breedte), SPP=12, STEP=1, BLUR=1

Shots: p0 in het donker, m1 de berg licht op, m2 de gouden route, p1 de afdaling, m3 slot. Teksten: store/video/promo-night.html.
"""
import bpy, math, os, random, sys, time
import numpy as np, cv2
from mathutils import Matrix, Vector as V
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.spatial import cKDTree
FPS = 30; SHOTS = dict(p0=2.4, m1=3.8, m2=3.0, p1=9.6, m3=4.4)
W = int(os.environ.get("W", 720)); H = round(W * 16 / 9 / 2) * 2; SPP = int(os.environ.get("SPP", 12)); STEP = int(os.environ.get("STEP", 1)); BLUR = os.environ.get("BLUR", "1") == "1"
CACHE = os.environ.get("CACHE", os.path.expanduser("~/.cache/promo-night")); os.makedirs(CACHE, exist_ok=True)
pi, sin, cos, tau = math.pi, math.sin, math.cos, math.tau
cl = lambda x, a=0., b=1.: max(a, min(b, x)); mix = lambda a, b, x: a + (b - a) * x; seg = lambda t, a, b: cl((t - a) / (b - a)); eo = lambda x: 1 - (1 - x) ** 3; ei = lambda x: x ** 3
eio = lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2; sm = lambda x: x * x * (3 - 2 * x)
Rx, Ry, Rz = (lambda a: Matrix.Rotation(a, 4, "X")), (lambda a: Matrix.Rotation(a, 4, "Y")), (lambda a: Matrix.Rotation(a, 4, "Z"))
def vnoise(X, Y, s=0):
    xi, yi = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - xi, Y - yi; h = lambda a, b: (np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453) % 1; u, v = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v
fbm = lambda X, Y, s=0, o=4: sum(vnoise(X * 2 ** i, Y * 2 ** i, s + i) / 2 ** i for i in range(o)) / (2 - 2 ** (1 - o))

# ---------------------------------------------------------------- de berg: opheffing plus uitslijting door water, zoals een echt gebergte
SZ, N0, N1 = 20., 420, 1500
def erode():
    f = f"{CACHE}/berg3.npy"
    if os.path.exists(f): return np.load(f)
    import numba as nb, heapq
    @nb.njit(cache=False)
    def step(h, up, K, dt, ms, dx):
        n = h.shape[0]; done = np.zeros((n, n), nb.boolean); rec = np.full(n * n, -1, nb.int64); order = np.empty(n * n, nb.int64); q = [(0., 0)]; q.pop(); c = 0
        for i in range(n):
            for j in (0, n - 1):
                for a, b in ((i, j), (j, i)):
                    if not done[a, b]: done[a, b] = True; heapq.heappush(q, (h[a, b], a * n + b))
        while len(q):
            z, k = heapq.heappop(q); order[c] = k; c += 1; i, j = k // n, k % n
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    a, b = i + di, j + dj
                    if (di or dj) and 0 <= a < n and 0 <= b < n and not done[a, b]: done[a, b] = True; rec[a * n + b] = k; heapq.heappush(q, (max(h[a, b], z + 1e-6), a * n + b))
        fl = h.ravel().copy()                                      # steilste daling als die er is, anders de overloop
        for m in range(n * n):
            k = order[m]
            if rec[k] < 0: continue
            i, j = k // n, k % n; best = 0.; r = -1
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    a, b = i + di, j + dj
                    if (di or dj) and 0 <= a < n and 0 <= b < n:
                        s = (fl[k] - fl[a * n + b]) / (dx * math.sqrt(di * di + dj * dj))
                        if s > best: best = s; r = a * n + b
            if r >= 0: rec[k] = r
        A = np.full(n * n, dx * dx); idx = np.argsort(fl)
        for m in range(n * n - 1, -1, -1):
            k = idx[m]
            if rec[k] >= 0 and fl[rec[k]] < fl[k]: A[rec[k]] += A[k]
        o = fl.copy()
        for m in range(n * n):
            k = idx[m]; r = rec[k]
            if r < 0: continue
            d = dx * math.sqrt(2. if (k // n != r // n and k % n != r % n) else 1.); F = K * dt * A[k] ** .45 / d; o[k] = (fl[k] + dt * up[k // n, k % n] + F * o[r]) / (1 + F)
            if o[k] > o[r] + ms[k // n, k % n] * d: o[k] = o[r] + ms[k // n, k % n] * d
        return o.reshape(n, n)
    x = np.linspace(-SZ / 2, SZ / 2, N0); X, Y = np.meshgrid(x, x, indexing="ij"); wx, wy = X + 2.2 * (fbm(X * .3 + 5, Y * .3, 1) - .5), Y + 2.2 * (fbm(X * .3, Y * .3 + 9, 2) - .5)
    up = 1.15 * np.exp(-((wx / 3.1) ** 2 + ((wy - .6) / 2.9) ** 2)) + .62 * np.exp(-(((wx - 5.2) / 2.2) ** 2 + ((wy - 3) / 2.6) ** 2)) + .6 * np.exp(-(((wx + 5.4) / 2.1) ** 2 + ((wy - 2.6) / 2.6) ** 2)) + .5 * np.exp(-((wy - 6) / 2.2) ** 2) + .03; up *= .75 + .5 * fbm(X * .7, Y * .7, 4)
    h = .25 * fbm(X * .8, Y * .8, 7); ms = .78 + .75 * fbm(X * 1.1, Y * 1.1, 11) ** 1.5
    for i in range(150): h = step(h, up, .62, .10, ms, SZ / (N0 - 1))
    h = gaussian_filter(h, .7); np.save(f, h); return h
def macro():
    f = f"{CACHE}/berg3-fijn.npz"
    if os.path.exists(f): d = np.load(f); return d["h"], d["g"]
    h = erode(); h = h / h.max() * 5.4; g = np.linspace(0, N0 - 1, N1); G = np.meshgrid(g, g, indexing="ij"); z = map_coordinates(h, G, order=3, mode="nearest"); x = np.linspace(-SZ / 2, SZ / 2, N1); X, Y = np.meshgrid(x, x, indexing="ij")
    r = np.clip(z / 3, .12, 1); z = z + r * (.10 * (np.abs(fbm(X * 5, Y * 5, 21, 5) - .5) * -2 + .5) + .018 * (fbm(X * 22, Y * 22, 31, 3) - .5)); np.savez(f, h=z.astype(np.float32), g=h.astype(np.float32)); return z.astype(np.float32), h.astype(np.float32)
class Field:
    def __init__(s, h): s.h = h; s.n = h.shape[0]
    def __call__(s, x, y): x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); k = (s.n - 1) / SZ; return map_coordinates(s.h, [(x + SZ / 2) * k, (y + SZ / 2) * k], order=1, mode="nearest")
def route(g, a, b, steep=.55, seed=0):                             # goedkoopste weg omlaag: niet te steil, liever niet omhoog
    import heapq; n = 210; h = zoom(g, n / g.shape[0], order=1); n = h.shape[0]; dx = SZ / (n - 1); I = lambda p: (int(round((p[0] + SZ / 2) / dx)), int(round((p[1] + SZ / 2) / dx))); A, B = I(a), I(b); D = {A: 0.}; P = {}; q = [(0., A)]; x = np.arange(n); no = fbm(*np.meshgrid(x * .13, x * .13, indexing="ij"), seed, 2); NB = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if math.gcd(i, j) == 1]
    while q:
        c, k = heapq.heappop(q)
        if k == B: break
        if c > D[k]: continue
        for di, dj in NB:
            m = (k[0] + di, k[1] + dj)
            if not (0 <= m[0] < n and 0 <= m[1] < n): continue
            d = dx * math.hypot(di, dj); s = (h[k] - h[m]) / d; w = d * (1 + (max(0, s - steep) * 7) ** 2 + (max(0, .04 - s) * 14) ** 2) * (.55 + no[m] * 1.1); e = c + w
            if e < D.get(m, 1e18): D[m] = e; P[m] = k; heapq.heappush(q, (e, m))
    o = [B]
    while o[-1] != A: o.append(P[o[-1]])
    p = np.array(o[::-1], float) * dx - SZ / 2; L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, L[-1], max(60, int(L[-1] / .02))); q = np.stack([np.interp(u, L, p[:, i]) for i in (0, 1)], 1); q2 = gaussian_filter(np.pad(q, ((60, 60), (0, 0)), "edge"), (9, 0))[60:-60]; w = np.clip(np.minimum(np.arange(len(q)), np.arange(len(q))[::-1]) / 20, 0, 1)[:, None]; return q * (1 - w) + q2 * w

# ---------------------------------------------------------------- Blender-basis
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; VAL = {}
def lin(h): h = h.lstrip("#"); return [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))] + [1]
class NT:                                                   # klein hulpje om materialen kort op te schrijven
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new("ShaderNodeOutputMaterial")
    def n(s, k, inp=None, **a):
        x = s.t.nodes.new("ShaderNode" + k); [setattr(x, q, v) for q, v in a.items()]
        for q, v in (inp or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[q])
            else: x.inputs[q].default_value = v
        return x
    def ma(s, op, a, b=0., c=None): x = s.n("Math", {0: a, 1: b} if c is None else {0: a, 1: b, 2: c}, operation=op); return x.outputs[0]
    def at(s, name): return s.n("Attribute", attribute_name=name).outputs["Fac"]
    def val(s, key, v=0.): x = s.n("Value"); x.outputs[0].default_value = v; VAL.setdefault(key, []).append(x.outputs[0]); return x.outputs[0]
    def done(s, sh, haze=None):
        if haze: col, k, p = haze; d = s.n("CameraData").outputs["View Distance"]; f = s.ma("SUBTRACT", 1., s.ma("EXPONENT", s.ma("MULTIPLY", s.ma("POWER", s.ma("MULTIPLY", d, k), p), -1.))); sh = s.n("MixShader", {0: f, 1: sh, 2: s.n("Emission", {0: lin(col), 1: 1.}).outputs[0]}).outputs[0]
        s.t.links.new(sh, s.out.inputs[0]); return s.m
def setv(k, v): 
    for x in VAL.get(k, []): x.default_value = v
def flat(name, col, rough=.7, emit=0., haze=None, metal=0., key=None):
    n = NT(name); b = n.n("BsdfPrincipled", {"Base Color": lin(col), "Roughness": rough, "Metallic": metal, "Emission Color": lin(col), "Emission Strength": emit})
    if key: n.t.links.new(n.val(key, emit), b.inputs["Emission Strength"])
    return n.done(b.outputs[0], haze)
def obj(name, d, m=None, par=None):
    o = bpy.data.objects.new(name, d); COL.objects.link(o); o.rotation_mode = "QUATERNION"
    if m is not None and d is not None: d.materials.clear(); d.materials.append(m)
    if par: o.parent = par
    return o
def mesh(name, vs, fs, m=None, par=None, smooth=True, **attrs):
    d = bpy.data.meshes.new(name); vs = np.asarray(vs, np.float32); fs = np.asarray(fs, np.int32); k = fs.shape[1]
    d.vertices.add(len(vs)); d.vertices.foreach_set("co", vs.reshape(-1)); d.loops.add(fs.size); d.loops.foreach_set("vertex_index", fs.reshape(-1)); d.polygons.add(len(fs)); d.polygons.foreach_set("loop_start", np.arange(0, fs.size, k, dtype=np.int32)); d.polygons.foreach_set("loop_total", np.full(len(fs), k, np.int32))
    if smooth: d.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
    d.update(calc_edges=True)
    for q, v in attrs.items(): d.attributes.new(q, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32).reshape(-1))
    return obj(name, d, m, par)
def quads(nx, ny): a = (np.arange(nx - 1)[:, None] * ny + np.arange(ny - 1)[None]).reshape(-1); return np.stack([a, a + ny, a + ny + 1, a + 1], 1)
def lathe(prof, k=10): a = np.arange(k) * tau / k; P = np.array(prof, float); vs = np.stack([P[:, :1] * np.cos(a), P[:, :1] * np.sin(a), np.repeat(P[:, 1:], k, 1)], -1).reshape(-1, 3); i = np.arange(len(P) - 1)[:, None] * k; j = np.arange(k)[None]; j2 = (j + 1) % k; return vs, np.stack([(i + j), (i + j2), (i + k + j2), (i + k + j)], -1).reshape(-1, 4)
def tube(P, r, k=6, up=(0, 0, 1)): 
    P = np.asarray(P, float); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; A = np.cross(D, up); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(A, D); a = np.arange(k) * tau / k; R = np.broadcast_to(np.asarray(r, float), (len(P),))[:, None, None]
    vs = (P[:, None] + R * (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3); i = np.arange(len(P) - 1)[:, None] * k; j = np.arange(k)[None]; j2 = (j + 1) % k; return vs, np.stack([(i + j), (i + j2), (i + k + j2), (i + k + j)], -1).reshape(-1, 4)
def merge(parts): vs, fs, b = [], [], 0; [(vs.append(v), fs.append(f + o)) for (v, f), o in zip(parts, np.cumsum([0] + [len(p[0]) for p in parts[:-1]]))]; return np.vstack(vs), np.vstack(fs)
def scatter(name, src, P, scale, rot):                      # veel exemplaren via een puntenwolk (snel, weinig geheugen)
    d = bpy.data.meshes.new(name); d.vertices.add(len(P)); d.vertices.foreach_set("co", np.asarray(P, np.float32).reshape(-1)); d.attributes.new("sc", "FLOAT", "POINT").data.foreach_set("value", np.asarray(scale, np.float32)); d.attributes.new("ro", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([np.zeros(len(P)), np.zeros(len(P)), rot], 1).astype(np.float32).reshape(-1)); o = obj(name, d)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = g.nodes; i, ot, ip, oi = n.new("NodeGroupInput"), n.new("NodeGroupOutput"), n.new("GeometryNodeInstanceOnPoints"), n.new("GeometryNodeObjectInfo"); oi.inputs[0].default_value = src
    a, b = n.new("GeometryNodeInputNamedAttribute"), n.new("GeometryNodeInputNamedAttribute"); a.data_type = "FLOAT"; a.inputs[0].default_value = "sc"; b.data_type = "FLOAT_VECTOR"; b.inputs[0].default_value = "ro"; e = n.new("FunctionNodeEulerToRotation"); L = g.links.new; L(i.outputs[0], ip.inputs["Points"]); L(oi.outputs["Geometry"], ip.inputs["Instance"]); L(b.outputs[0], e.inputs[0]); L(e.outputs[0], ip.inputs["Rotation"]); L(a.outputs[0], ip.inputs["Scale"]); L(ip.outputs[0], ot.inputs[0]); o.modifiers.new("s", "NODES").node_group = g; src.hide_render = True; return o
def world(top, mid, hor, bot, stars=1., s=1., glowdir=None, glowcol="#FF9A5A", glow=0.):
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = lambda k, **a: [x := t.nodes.new("ShaderNode" + k), [setattr(x, q, v) for q, v in a.items()]][0]; L = t.links.new
    tc = N("TexCoord"); sp = N("SeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); mr = N("MapRange"); mr.inputs[1].default_value = -.25; mr.inputs[2].default_value = .85; L(sp.outputs[2], mr.inputs[0]); r = N("ValToRGB"); L(mr.outputs[0], r.inputs[0]); r.color_ramp.interpolation = "B_SPLINE"; e = r.color_ramp.elements; e[0].position = .15; e[0].color = lin(bot); e[1].position = 1.; e[1].color = lin(top)
    for p, c in ((.235, hor), (.42, mid)): q = e.new(p); q.color = lin(c)
    vo = N("TexVoronoi"); vo.inputs["Scale"].default_value = 150; L(tc.outputs["Generated"], vo.inputs["Vector"]); a = N("Math", operation="LESS_THAN"); a.inputs[1].default_value = .075; L(vo.outputs["Distance"], a.inputs[0]); cs = N("SeparateColor"); L(vo.outputs["Color"], cs.inputs[0]); p = N("Math", operation="POWER"); p.inputs[1].default_value = 3.5; L(cs.outputs[0], p.inputs[0]); m = N("Math", operation="MULTIPLY"); L(a.outputs[0], m.inputs[0]); L(p.outputs[0], m.inputs[1]); up = N("MapRange"); up.inputs[1].default_value = .08; up.inputs[2].default_value = .4; L(sp.outputs[2], up.inputs[0]); m2 = N("Math", operation="MULTIPLY"); L(m.outputs[0], m2.inputs[0]); L(up.outputs[0], m2.inputs[1]); m3 = N("Math", operation="MULTIPLY"); m3.inputs[1].default_value = 1.6 * stars; L(m2.outputs[0], m3.inputs[0])
    b1, b2, ad, o = N("Background"), N("Background"), N("AddShader"), N("OutputWorld"); L(r.outputs[0], b1.inputs[0]); b1.inputs[1].default_value = s; b2.inputs[0].default_value = lin("#DCE8FF"); L(m3.outputs[0], b2.inputs[1]); L(b1.outputs[0], ad.inputs[0]); L(b2.outputs[0], ad.inputs[1]); last = ad
    if glow:                                                # de laatste gloed van de zon achter de bergen
        dp = N("VectorMath", operation="DOT_PRODUCT"); dp.inputs[1].default_value = V(glowdir).normalized(); L(tc.outputs["Generated"], dp.inputs[0]); cm = N("Math", operation="MAXIMUM"); cm.inputs[1].default_value = 0; L(dp.outputs["Value"], cm.inputs[0]); pw = N("Math", operation="POWER"); pw.inputs[1].default_value = 26; L(cm.outputs[0], pw.inputs[0]); mm = N("Math", operation="MULTIPLY"); mm.inputs[1].default_value = glow; L(pw.outputs[0], mm.inputs[0]); b3, a2 = N("Background"), N("AddShader"); b3.inputs[0].default_value = lin(glowcol); L(mm.outputs[0], b3.inputs[1]); L(last.outputs[0], a2.inputs[0]); L(b3.outputs[0], a2.inputs[1]); last = a2
    L(last.outputs[0], o.inputs[0])
def sun(d, e, col, ang=3.): l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = lin(col)[:3]; l.angle = math.radians(ang); o = obj("sun", l); o.rotation_quaternion = V(d).to_track_quat("-Z", "Y"); return o
CAM = obj("cam", bpy.data.cameras.new("cam")); S.camera = CAM; CAM.data.sensor_fit = "HORIZONTAL"; CAM.data.clip_end = 5000; CAM.data.clip_start = .02
def cam(eye, at, lens=30, roll=0.): d = V(at) - V(eye); CAM.location = eye; CAM.rotation_quaternion = (d.to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Rz(roll)).to_quaternion(); CAM.data.lens = lens
def conifer(snow, seed=0, k=9):                             # den met hangende takken; twee materialen in één mesh via attribuut "sn"
    r = np.random.default_rng(seed); P, F, A = [], [], []; b = 0
    def add(v, f, a): nonlocal b; P.append(v); F.append(f + b); A.append(a); b += len(v)
    v, f = lathe([(.022, 0), (.004, .98)], 5); add(v, f, np.zeros(len(v)) - 1)
    for i in range(k):
        q = i / (k - 1); z = .12 + .84 * q; R = .235 * (1 - q) ** .85 + .016; m = 13; a = np.arange(m) * tau / m + r.random() * 6; rr = R * (1 + .28 * (np.arange(m) % 2 * 2 - 1) + r.uniform(-.12, .12, m)); dz = -.42 * rr - .02 + r.uniform(-.012, .012, m); h = .10 * (1 - q * .4)
        ring = lambda s, zz: np.stack([np.cos(a) * rr * s, np.sin(a) * rr * s, z + zz], 1); v = np.vstack([ring(.02, np.full(m, h)), ring(.55, dz * .42 + h * .30), ring(1., dz), ring(.5, dz * .55)]); j = np.arange(m); j2 = (j + 1) % m; f = np.vstack([np.stack([o * m + j, o * m + j2, (o + 1) * m + j2, (o + 1) * m + j], 1) for o in range(3)]); add(v, f, np.r_[np.ones(m), np.ones(m) * .95, np.where(np.arange(m) % 2, .1, .75), np.zeros(m)] * snow)
    return np.vstack(P), np.vstack(F), np.concatenate(A)
def treemat(name, haze, green="#0E2A2A", snow="#C9D8EE"): n = NT(name); a = n.at("sn"); tc = n.n("TexNoise", {"Scale": 40.}); f = n.n("MapRange", {0: n.ma("ADD", a, n.ma("MULTIPLY", n.ma("SUBTRACT", tc.outputs[0], .5), .9)), 1: .42, 2: .62}).outputs[0]; c = n.n("Mix", {0: f, 6: lin(green), 7: lin(snow)}, data_type="RGBA").outputs[2]; return n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .8, "Specular IOR Level": .2}).outputs[0], haze)

# ---------------------------------------------------------------- groot: de berg met alle pistes
BLUE, RED, BLACK, GOLD = "#1F7BFF", "#FF2A2A", "#E6ECFF", "#FFAE1A"
TOP = None
def mountain():
    global TOP
    h, g = macro(); x = np.linspace(-SZ / 2, SZ / 2, N1); X, Y = np.meshgrid(x, x, indexing="ij"); ed = np.clip((SZ / 2 - np.maximum(np.abs(X), np.abs(Y))) / 2.4, 0, 1); h = h * ed * ed * (3 - 2 * ed) - .052 * (1 - ed); fr = np.clip((-Y - 5.6) / 1.6, 0, 1); h = h * (1 - .97 * fr * fr * (3 - 2 * fr)) + .05 * fbm(X * .9, Y * .9, 40) * fr; F = Field(h); HZ = ("#22375F", 1 / 30., 1.7)
    world("#050B1E", "#122650", "#5B6FA0", "#1A2747", 1., .62, (.35, 1, .02), "#FF8A50", .75); sun((.72, .55, -.62), 1.05, "#A9C6FF", 2); sun((-.45, -1, -.30), .30, "#FF9E6B", 5)
    n = NT("berg"); geo = n.n("NewGeometry"); nz = n.n("SeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]; pz = n.n("SeparateXYZ", {0: geo.outputs["Position"]}).outputs[2]; no = n.n("TexNoise", {"Scale": 3.2, "Detail": 8., "Roughness": .65}).outputs[0]; f = n.n("MapRange", {0: n.ma("ADD", nz, n.ma("MULTIPLY", n.ma("SUBTRACT", no, .5), .55)), 1: .44, 2: .60}).outputs[0]
    rk = n.n("ValToRGB", {0: n.n("TexNoise", {"Scale": 14., "Detail": 6.}).outputs[0]}); rk.color_ramp.elements[0].color = lin("#1C2231"); rk.color_ramp.elements[1].color = lin("#5A6070"); c = n.n("Mix", {0: f, 6: rk.outputs[0], 7: lin("#DDE7F7")}, data_type="RGBA").outputs[2]
    bu = n.n("Bump", {"Strength": .35, "Distance": .03, "Height": n.n("TexNoise", {"Scale": 26., "Detail": 8., "Roughness": .7}).outputs[0]}); M = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .75, "Specular IOR Level": .25, "Normal": bu.outputs[0]}).outputs[0], HZ)
    mesh("berg", np.stack([X, Y, h], -1).reshape(-1, 3), quads(N1, N1), M)
    q = h[::4, ::4]; XX, YY = X[::4, ::4], Y[::4, ::4]; far = mesh("ver", np.stack([XX, YY, q], -1).reshape(-1, 3), quads(*q.shape), M)
    for i, (px, py, a, s) in enumerate(((-15, 15, 1.9, 1.15), (4, 19, 3.6, 1.25), (20, 12, .8, 1.1), (-30, 26, 2.6, 1.6), (26, 34, 5.1, 1.7), (-4, 40, 1.2, 1.8), (-20, 0, 4.0, .85), (20, -3, 2.2, .85))): o = far if i == 0 else obj("ver", far.data); o.matrix_world = Matrix.Translation((px, py, -.35)) @ Rz(a) @ Matrix.Diagonal((s, s, s * .95, 1))
    b = mesh("dal", [(-120, -120, -.05), (120, -120, -.05), (120, 120, -.05), (-120, 120, -.05)], [(0, 1, 2, 3)], M)
    c0 = (np.abs(X) < 3) & (np.abs(Y - .5) < 3); k = np.argmax(np.where(c0, h, -1)); TOP = V((X.flat[k], Y.flat[k], h.flat[k]))
    vil = [(-.9, -6.6), (1.5, -6.4), (.2, -6.9)]; tops = [(TOP.x, TOP.y)]
    def peak(cx, cy, r): c1 = (X - cx) ** 2 + (Y - cy) ** 2 < r * r; k = np.argmax(np.where(c1, h, -1)); return X.flat[k], Y.flat[k]
    R1, L1, M1 = peak(3.2, -.6, 1.3), peak(-3.2, -.4, 1.3), peak(.2, -2.2, .9); T0 = (TOP.x, TOP.y)
    return dict(F=F, g=g, h=h, X=X, Y=Y, R1=R1, L1=L1, M1=M1, T0=T0, vil=vil, HZ=HZ)
def glow(name, col, key, e, w=.05, head=6.):                # lijn die zichzelf tekent, met een felle kop
    n = NT(name); u = n.at("u"); p = n.val(key, 0.); on = n.ma("LESS_THAN", u, p); d = n.ma("MULTIPLY", n.ma("SUBTRACT", p, u), 1 / w); hd = n.ma("MULTIPLY", n.ma("EXPONENT", n.ma("MULTIPLY", d, -1.)), on); live = n.ma("LESS_THAN", p, 1.02); st = n.ma("MULTIPLY", on, n.ma("ADD", e, n.ma("MULTIPLY", n.ma("MULTIPLY", hd, live), head * e)))
    st = n.ma("MULTIPLY", st, n.val(key + "_dim", 1.)); em = n.n("Emission", {0: lin(col), 1: st}); tr = n.n("BsdfTransparent"); return n.done(n.n("MixShader", {0: on, 1: tr.outputs[0], 2: em.outputs[0]}).outputs[0])
def drape(F, p, lift): z = F(p[:, 0], p[:, 1]); z = np.maximum(gaussian_filter(z, 2, mode="nearest"), z) + lift; return np.stack([p[:, 0], p[:, 1], z], 1)
def pistes(D):
    f = f"{CACHE}/pistes3.npz"; J = [("b1", D["R1"], D["vil"][1], .35, 1), ("b2", D["L1"], D["vil"][0], .35, 2), ("b3", D["M1"], D["vil"][2], .3, 3), ("r1", D["T0"], D["vil"][1], .55, 5), ("r2", D["T0"], D["vil"][0], .6, 9), ("r3", D["R1"], D["vil"][2], .6, 7), ("k1", D["T0"], D["vil"][2], 1.0, 12), ("k2", D["L1"], D["vil"][2], 1.0, 14), ("g", D["T0"], D["vil"][2], .42, 23)]
    if os.path.exists(f): d = np.load(f); P = {k: d[k] for k in d.files}
    else: P = {k: route(D["g"], a, b, s, q) for k, a, b, s, q in J}; np.savez(f, **P)
    out = {}
    for i, (k, p) in enumerate(P.items()):
        gd = k == "g"; q = drape(D["F"], p, .03 if gd else .016); r = .030 if gd else .0165; v, fs = tube(q, r, 6); mesh("pi" + k, v, fs, glow("pi" + k, GOLD if gd else dict(b=BLUE, r=RED, k=BLACK)[k[0]], k, 9. if gd else dict(b=5.5, r=5., k=2.2)[k[0]], .05), None, True, u=np.repeat(np.linspace(0, 1, len(q)), 6)); out[k] = q
    return out
def lifts(D):
    F = D["F"]; out = []; cab = flat("kabel", "#8FA3C8", .5, .25); lamp_ = flat("liftlamp", "#FFF1D0", .5, 14., key="lift"); ico = lathe([(.001, -1), (.7, -.7), (1, 0), (.7, .7), (.001, 1)], 6)
    for i, (a, b) in enumerate(((D["vil"][1], D["R1"]), (D["vil"][0], D["L1"]), (D["vil"][2], D["M1"]), (D["M1"], D["T0"]))):
        n = 60; p = np.stack([np.linspace(a[j], b[j], n) for j in (0, 1)], 1); z = F(p[:, 0], p[:, 1]); tw = np.arange(0, n, 6); hz = np.interp(np.arange(n), tw, z[tw]); up = np.maximum(0, (z + .05 - hz)).max(); q = np.stack([p[:, 0], p[:, 1], hz + min(up, .35) + .09], 1); v, f = tube(q, .0045, 4); mesh("kabel", v, f, cab)
        for s in range(2): out.append((q + [.02 * (s * 2 - 1), 0, 0], 1 if s else -1))
    m = 26; o = mesh("lamp", *merge([(ico[0] * .017, ico[1])]), lamp_); pts = scatter("lampen", o, np.zeros((len(out) * m, 3)), np.ones(len(out) * m), np.zeros(len(out) * m))
    def upd(t):
        P = np.concatenate([np.stack([np.interp((np.arange(m) / m + d * t * .012) % 1 * (len(q) - 1), np.arange(len(q)), q[:, j]) for j in range(3)], 1) for q, d in out]); pts.data.vertices.foreach_set("co", P.astype(np.float32).reshape(-1)); pts.data.update()
    return upd
def dressing(D):                                            # bosjes en het dorp
    F, rg = D["F"], np.random.default_rng(5); n = 90000; x, y = rg.uniform(-8.5, 8.5, n), rg.uniform(-9.6, 5, n); z = F(x, y); e = .03; s = np.hypot(F(x + e, y) - F(x - e, y), F(x, y + e) - F(x, y - e)) / (2 * e); ok = (z < 1.75 + .5 * vnoise(x, y, 3)) & (s < 1.3) & (fbm(x * .9, y * .9, 8) > .43)
    keep = np.ones(n, bool)
    for q in D["P"].values(): keep &= cKDTree(q[::4, :2]).query(np.stack([x, y], 1))[0] > .075
    for vx, vy in D["vil"]: keep &= np.hypot(x - vx, y - vy) > .55
    i = np.where(ok & keep)[0][:26000]; v, f, a = conifer(.8, 1, 5); t = mesh("den", v, f, treemat("den", D["HZ"]), sn=a); scatter("bos", t, np.stack([x[i], y[i], z[i] - .01], 1), rg.uniform(.07, .15, len(i)), rg.uniform(0, 6, len(i)))
    P, r = [], []
    for vx, vy in D["vil"]: m = 70; a = rg.uniform(0, tau, m); d = np.abs(rg.normal(0, .26, m)); P.append(np.stack([vx + d * np.cos(a) * 1.5, vy + d * np.sin(a) * .8], 1))
    P = np.vstack(P); z = F(P[:, 0], P[:, 1]); c = np.array([(-.5, -.35, 0), (.5, -.35, 0), (.5, .35, 0), (-.5, .35, 0), (-.5, -.35, .55), (.5, -.35, .55), (.5, .35, .55), (-.5, .35, .55)]); w = mesh("huis", c, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], flat("raam", "#FFB45E", .5, 5.), smooth=False); scatter("dorp", w, np.stack([P[:, 0], P[:, 1], z], 1), rg.uniform(.035, .06, len(P)), rg.uniform(-.5, .5, len(P)))
    ro = mesh("dak", [(-.62, -.5, .5), (.62, -.5, .5), (.62, 0, .95), (-.62, 0, .95), (.62, .5, .5), (-.62, .5, .5)], [(0, 1, 2, 3), (3, 2, 4, 5)], flat("daksneeuw", "#CFDCF2", .8), smooth=False); s2 = scatter("daken", ro, np.stack([P[:, 0], P[:, 1], z], 1), np.array(bpy.data.objects["dorp"].data.attributes["sc"].data[0].value).repeat(len(P)), np.zeros(len(P)))
    for q in ("sc", "ro"): 
        A, B = bpy.data.objects["dorp"].data.attributes[q].data, s2.data.attributes[q].data
        for k in range(len(P)): setattr(B[k], "value" if q == "sc" else "vector", getattr(A[k], "value" if q == "sc" else "vector"))
def big():
    D = mountain(); D["P"] = pistes(D); D["up"] = lifts(D); dressing(D); return D
ORB = lambda a, r, z: (sin(a) * r, .3 - cos(a) * r, z)
def m1():
    D = big(); at = dict(b1=.55, b2=.68, b3=.82, r1=1.30, r2=1.42, r3=1.54, k1=2.05, k2=2.15)
    def go(t):
        D["up"](t); setv("g", 0.); setv("lift", 14 * eo(seg(t, 2.75, 3.1)))
        for k, a in at.items(): setv(k, 1.08 * sm(seg(t, a, a + 1.05)) if t > a else 0.)
        e = t / 3.8; cam(ORB(mix(-.34, .12, sm(e) * .5 + e * .5), mix(13.4, 11.2, e), mix(2.6, 3.9, e)), (.1, -1.0, mix(2.65, 2.30, e)), 31)
    return go
def m2():
    D = big(); q = D["P"]["g"]; sg = gaussian_filter(q, (90, 0), mode="nearest")
    def go(t):
        D["up"](t + 4); setv("lift", 9.)
        for k in ("b1", "b2", "b3", "r1", "r2", "r3", "k1", "k2"): setv(k, 1.2); setv(k + "_dim", mix(1, .22, sm(seg(t, 0, .5))))
        p = cl(.02 + .98 * sm(seg(t, .15, 2.55))); setv("g", p if t > .1 else 0.); 
        if p >= 1: setv("g", 1.1)
        u = min(len(q) - 1, p * (len(q) - 1)); f = V(sg[int(u)]); e = eio(seg(t, 2.1, 3.0)); d = V((sin(.5 - t * .35), -cos(.5 - t * .35), .62)).normalized(); eye = f + d * mix(3.3, 3.0, t / 3); cam(eye, f + V((0, .1, mix(.12, 1.25, sm(seg(t, .3, 1.7))) - 1.0 * sm(seg(t, 2.3, 3.0)))), 26, .04 * sin(t * 1.3))
    return go
def m3():
    D = big()
    def go(t):
        D["up"](t + 7); setv("lift", 12.); setv("g", 1.1); setv("g_dim", 1 + .25 * sin(t * 3))
        for k in ("b1", "b2", "b3", "r1", "r2", "r3", "k1", "k2"): setv(k, 1.2); setv(k + "_dim", .75)
        e = eo(seg(t, 0, 2.6)); cam(ORB(mix(-.12, .16, e) + .02 * t, mix(8.2, 13.2, e) + .10 * t, mix(1.5, 3.9, e)), (.1, mix(-3.2, -1.0, e), mix(.9, 2.15, e)), 31)
    return go

# ---------------------------------------------------------------- dichtbij: de afdaling door je eigen ogen (meters)
LEN = 420.; ds = .25; SS = np.arange(-30, LEN, ds)
def track():
    s = SS; ph = .52 * np.sin(s * tau / 88 + .4) * np.clip(s / 30 + .4, 0, 1) + .22 * np.sin(s * tau / 41 + 2.); ph *= 1 - .65 * np.exp(-((s - 152) / 26) ** 2) - .5 * np.exp(-((s - 330) / 30.) ** 2)
    sl = .26 + .07 * np.sin(s / 23.) + .30 * (1 / (1 + np.exp(-(s - 146) / 1.6)) - 1 / (1 + np.exp(-(s - 196) / 9))) - .34 * np.exp(-((s - 139) / 6.5) ** 2) - .20 / (1 + np.exp(-(s - 300) / 9)); x = np.cumsum(np.cos(ph)) * ds; y = np.cumsum(np.sin(ph)) * ds; z = -np.cumsum(sl) * ds; return np.stack([x, y, z], 1), ph
def close(route_on, CF={}):
    """CF: wd, rock, carve, trees, sky, haze, marks, gold, lift, hut, extra; alles leeg = de afdaling van deze film"""
    T, ph = CF.get("track", track)(); K = cKDTree(T[:, :2]); at = lambda s: np.array([np.interp(s, SS, T[:, i]) for i in range(3)]); hd = lambda s: float(np.interp(s, SS, ph)); wd = CF.get("wd") or (lambda s: 8.5 - 3.4 * np.exp(-((s - 232) / 24.) ** 2) + 5 / (1 + np.exp(-(s - 312) / 6)))
    rock = CF.get("rock") or (lambda s: np.exp(-((s - 232) / 24.) ** 4))
    def crag(rg, e, n1, n2, q):                               # rotswand: oplopend in richels, met scherpe ribben
        m = rg > .02; o = np.zeros(len(e)); q = q[m]; rb = 1 - 2 * np.abs(fbm(q[:, 0] / 3.4, q[:, 1] / 3.4, 51, 4) - .5); rs = rg[m] * np.clip((e[m] - .4 - 2.2 * (rb - .75)) / 6.5, 0, 1) ** .75 * (7 + 13 * n1[m]); h = rs / 1.9 + .9 * n2[m]; fr = h - np.floor(h); st = (np.floor(h) + np.clip((fr - .55) / .45, 0, 1) ** 1.5 - .9 * n2[m]) * 1.9; o[m] = np.maximum(0, .8 * st + .2 * rs) * np.clip(rs / 1.2, 0, 1) + np.clip(rs / 2, 0, 1) * .7 * (rb - .6); o[m] *= np.clip((e[m] - .5) / 1.2, 0, 1); return o
    def field(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack([x.ravel(), y.ravel()], 1); d, i = K.query(q); c, sn = np.cos(ph[i]), np.sin(ph[i]); l = (-(q[:, 0] - T[i, 0]) * sn + (q[:, 1] - T[i, 1]) * c); s = SS[i]; a = np.abs(d); e = np.maximum(0, a - wd(s)); z = gz[i] * np.clip(e / 12, 0, 1) + T[i, 2] * (1 - np.clip(e / 12, 0, 1))
        rg = rock(s); n1 = fbm(q[:, 0] / 9, q[:, 1] / 9, 3); n2 = fbm(q[:, 0] / 2.2, q[:, 1] / 2.2, 6, 3); z = z + np.clip(e / 2.5, 0, 1) ** 1.5 * (.55 + 1.2 * n1 + .35 * n2) + .10 * e * (l > 0) - .05 * e * (l < 0) + crag(rg, e, n1, n2, q)
        z += .035 * (vnoise(q[:, 0] / 1.7, q[:, 1] / 1.7, 9) - .5) * np.clip(1 - e, 0, 1); z = CF["carve"](z, s, l, a) if "carve" in CF else z; return z.reshape(x.shape), l.reshape(x.shape), s.reshape(x.shape), a.reshape(x.shape)
    gz = gaussian_filter(T[:, 2], 30); HZ = ("#15233F" if route_on else "#0A1222", 1 / (190. if route_on else 60.), 1.25)
    if "sky" in CF: HZ = CF["sky"]()
    elif route_on: world("#050B1E", "#14284F", "#8A7F9E", "#1A2747", 1., .60, (1, .12, -.02), "#FF8A50", .95)
    else: world("#02040B", "#060D1D", "#0D1830", "#0A1222", .5, .35)
    # sneeuw: geribbeld waar de piste is, met glinstering
    n = NT("sneeuw"); l = n.at("l"); a = n.at("a"); wv = n.ma("SINE", n.ma("MULTIPLY", l, 34.)); on = n.n("MapRange", {0: a, 1: 7.5, 2: 6.5}).outputs[0]; ns = n.n("TexNoise", {"Scale": 2.4, "Detail": 9., "Roughness": .7}); geo = n.n("NewGeometry"); n.t.links.new(geo.outputs["Position"], ns.inputs["Vector"]); hh = n.ma("ADD", n.ma("MULTIPLY", n.ma("MULTIPLY", wv, on), .012), n.ma("MULTIPLY", ns.outputs[0], .10)); bu = n.n("Bump", {"Strength": .8, "Distance": 1.}); rf = n.at("r"); n.t.links.new(n.ma("ADD", hh, n.ma("MULTIPLY", n.ma("MULTIPLY", rf, ns.outputs[0]), .45)), bu.inputs["Height"]); nz = n.n("SeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]; f = n.ma("MULTIPLY", rf, n.n("MapRange", {0: n.ma("ADD", nz, n.ma("MULTIPLY", n.ma("SUBTRACT", ns.outputs[0], .5), .8)), 1: .90, 2: .74}).outputs[0]); c = n.n("Mix", {0: f, 6: lin("#D5E1F5"), 7: lin("#3A3F4C")}, data_type="RGBA").outputs[2]
    vo = n.n("TexVoronoi", {"Scale": 38.}); n.t.links.new(geo.outputs["Position"], vo.inputs["Vector"]); sp = n.n("SeparateColor", {0: vo.outputs["Color"]}).outputs[0]; ro = n.n("MapRange", {0: sp, 1: .93, 2: .97, 3: .55, 4: .16}).outputs[0]; SN = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": ro, "Specular IOR Level": .45, "Normal": bu.outputs[0]}).outputs[0], HZ)
    lo, hi = T.min(0), T.max(0)
    for nm, r, st in (("piste", 16., .22), ("rand", 95., 1.1)):
        x = np.arange(lo[0] - 40, hi[0] + 60, st); y = np.arange(lo[1] - r, hi[1] + r, st); X, Y = np.meshgrid(x, y, indexing="ij"); d, _ = K.query(np.stack([X.ravel(), Y.ravel()], 1)); d = d.reshape(X.shape); Z, L, s_, A = field(X, Y); fs = quads(*X.shape); dd = d.reshape(-1)[fs]; fs = fs[(dd.max(1) < r) if nm == "piste" else ((dd.min(1) > 14.6) & (dd.max(1) < r))]; us = np.unique(fs); rm = np.zeros(X.size, np.int64); rm[us] = np.arange(len(us)); g = lambda q: q.reshape(-1)[us]
        e = g(A) - wd(g(s_)); mesh(nm, np.stack([g(X), g(Y), g(Z)], 1), rm[fs], SN, l=g(L), a=g(A) - wd(g(s_)) + 8.5, r=np.clip(rock(g(s_)) * np.clip(e / 1.2, 0, 1), 0, 1))
    rg = np.random.default_rng(11); m = 9000; s = rg.uniform(-25, LEN, m); dl = rg.choice([-1, 1], m) * (wd(s) + 1.8 + 46 * rg.random(m) ** 1.5); p = np.array([[np.interp(q, SS, T[:, i]) for q in s] for i in (0, 1)]); a = np.interp(s, SS, ph); x, y = p[0] - np.sin(a) * dl, p[1] + np.cos(a) * dl; z, _, s2, A = field(x, y); ok = (A > wd(s2) + 1.5) & (rock(s2) < .15) & (CF["trees"](s2, A) if "trees" in CF else ~((s2 > 143) & (s2 < 205) & (rg.random(m) < .72)) & ~((s2 > 318) & (A < 30)))
    v, f, sn = conifer(1., 3, 12); TM = treemat("den", HZ); ts = [mesh("den%d" % k, *conifer(1., 3 + k, 12)[:2], TM, sn=conifer(1., 3 + k, 12)[2]) for k in range(3)]
    for k in range(3): i = np.where(ok)[0][k::3]; scatter("bos%d" % k, ts[k], np.stack([x[i], y[i], z[i] - .3], 1), rg.uniform(7, 15, len(i)), rg.uniform(0, 6, len(i)))
    LT = {}
    if route_on:
        for k, col, a, b, e in CF.get("marks") or (("b", BLUE, 4, 128, 22.), ("r", RED, 134, 208, 20.), ("k", "#DDE6FF", 212, 296, 9.), ("h", "#FFC070", 302, 372, 10.)):
            q = []; pq = []
            for s0 in np.arange(a, b, 9.):
                for sd in (-1, 1): c = at(s0); h_ = hd(s0); w_ = (wd(s0) - .5) * sd; xx, yy = c[0] - sin(h_) * w_, c[1] + cos(h_) * w_; zz = float(field(np.array([xx]), np.array([yy]))[0][0]); v, f = lathe([(.03, 1.15), (.055, 1.2), (.055, 1.75), (.001, 1.8)], 8); q.append((v + [xx, yy, zz], f)); v, f = lathe([(.022, 0), (.022, 1.2)], 6); pq.append((v + [xx, yy, zz], f))
            sl = np.arange(a - 2, b + 5, .5); cc = np.array([at(q_) for q_ in sl]); hh = np.array([hd(q_) for q_ in sl])
            for sd in (-1, 1):
                w_ = (np.array([wd(q_) for q_ in sl]) + .15) * sd; xx, yy = cc[:, 0] - np.sin(hh) * w_, cc[:, 1] + np.cos(hh) * w_; zz = field(xx, yy)[0]; v, f = tube(np.stack([xx, yy, gaussian_filter(zz, 1.5, mode="nearest") + .16], 1), .045, 6); mesh("rand" + k, v, f, flat("rand" + k, col, .5, e * .55))
            mesh("top" + k, *merge(q), flat("top" + k, col, .5, e)); mesh("paal" + k, *merge(pq), flat("paal", "#20283A", .6))
        s = np.arange(-12, CF.get("gold", 342), .3); C = np.array([at(q) for q in s]); h_ = np.array([hd(q) for q in s]); wv = 1.5 * np.sin(s * tau / 44 + 1.); air = np.maximum(0, np.interp(s, [147, 154, 176, 188], [0, .8, .8, 0])) * 0; hw = .11; vs = np.stack([np.stack([C[:, 0] - np.sin(h_) * (wv + q), C[:, 1] + np.cos(h_) * (wv + q), C[:, 2] + .075 + 0 * air], 1) for q in (-hw, hw)], 1).reshape(-1, 3); mesh("goud", vs, quads(len(s), 2), glow("goud", GOLD, "goud", 6., .02, 2.), u=np.repeat(np.linspace(0, 1, len(s)), 2)); LT["gold"] = (s, lambda q: 1.5 * sin(q * tau / 44 + 1.))
        # stoeltjeslift die de piste kruist, met verlichte stoelen
        mt, lm = flat("staal", "#7A879E", .5, 0., HZ), flat("stoellamp", "#FFE3B0", .5, 26.); parts = []; lp = []
        ls_, la_ = CF.get("lift", (286, 1.05)); c = at(ls_); h_ = hd(ls_) + la_; dr = np.array([cos(h_), sin(h_)]); 
        for sd in (-1, 1): q = np.linspace(-90, 90, 40); off = np.array([-dr[1], dr[0]]) * sd * 2.2; cb = np.stack([c[0] + off[0] + dr[0] * q, c[1] + off[1] + dr[1] * q, c[2] + 7.6 + q * .10 + .0012 * q * q], 1); parts.append(tube(cb, .035, 5)); LT.setdefault("cab", []).append(cb)
        for q in (-34, 40): bx, by = c[0] + dr[0] * q, c[1] + dr[1] * q; bz = float(field(np.array([bx]), np.array([by]))[0][0]); v, f = lathe([(.38, -1), (.24, c[2] + 8.1 + q * .1 - bz)], 12); parts.append((v + [bx, by, bz], f)); parts.append(tube(np.array([[bx - dr[1] * w_, by + dr[0] * w_, c[2] + 8.0 + q * .1] for w_ in (-2.8, 0, 2.8)]), .16, 6))
        mesh("lift", *merge(parts), mt); A = Matrix.Translation((0, 0, 0)); cb = merge([tube(np.array([[0, 0, 0], [0, 0, -1.6], [-.35, 0, -2.6]]), .035, 5, (1, 0, 0)), tube(np.array([[-.35, -1., -2.6], [-.35, 1., -2.6]]), .05, 5), tube(np.array([[-.3, -1.1, -3.1], [-.3, 1.1, -3.1]]), .24, 6), tube(np.array([[-.4, -1.1, -2.7], [-.4, 1.1, -2.7]]), .16, 6)]); v, f = lathe([(.001, -.09), (.09, 0), (.001, .09)], 6); ch = mesh("stoel", *cb, mt); cl_ = mesh("lampje", v + [0, 0, -2.35], f, lm); P = np.vstack([c_[4:-3:6] for c_ in LT["cab"]]); scatter("stoelen", ch, P, np.ones(len(P)), np.full(len(P), h_)); scatter("lampjes", cl_, P, np.ones(len(P)), np.full(len(P), h_))
        if CF.get("hut", True): hut(field, at, hd, HZ)
        # dal in de verte: het dorp en de bergen rondom
        h, g = macro(); q = h[::5, ::5]; k_ = q.shape[0]; x = np.linspace(-SZ / 2, SZ / 2, k_); X, Y = np.meshgrid(x, x, indexing="ij"); n = NT("verre"); geo = n.n("NewGeometry"); nz = n.n("SeparateXYZ", {0: geo.outputs["Normal"]}).outputs[2]; c = n.n("Mix", {0: n.n("MapRange", {0: nz, 1: .55, 2: .75}).outputs[0], 6: lin("#1D2538"), 7: lin("#C9D8F0")}, data_type="RGBA").outputs[2]; FM = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .9}).outputs[0], ("#3A4468", 1 / 3000., 1.6)); far = mesh("ver", np.stack([X, Y, q], -1).reshape(-1, 3), quads(k_, k_), FM); z0 = -185.
        for i, (px, py, a, s) in enumerate(((2700, 250, .5, 120), (2300, -1500, 2.4, 110), (2200, 1750, 4., 110), (4300, 300, 1.2, 210))): o = far if i == 0 else obj("ver", far.data); o.matrix_world = Matrix.Translation((px, py, z0 - 30)) @ Rz(a) @ Matrix.Diagonal((s, s, s, 1))
        mesh("dalbodem", [(-300, -3000, z0), (3500, -3000, z0), (3500, 3000, z0), (-300, 3000, z0)], [(0, 1, 2, 3)], FM); m = 620; r = np.random.default_rng(3); py = r.normal(60, 300, m); px = 1250 + r.gamma(1.6, 260, m) + 90 * np.sin(py / 160); v, f = lathe([(.001, -1), (1, 0), (.001, 1)], 5); o = mesh("licht", v, f, flat("dorpslicht", "#FFB45E", .5, 30.)); scatter("dorp", o, np.stack([px, py, np.full(m, z0 + 4)], 1), r.uniform(.8, 2.4, m), np.zeros(m))
    # hoofdlamp en zwevende sneeuw
    if "extra" in CF: CF["extra"](field, at, hd, wd, HZ)
    ski, hands, arms, cufs, pol = body()
    l = bpy.data.lights.new("spot", "SPOT"); l.energy = 1500 if route_on else 2600; l.spot_size = math.radians(104); l.spot_blend = 1.; l.shadow_soft_size = .06; l.color = lin("#EAF1FF")[:3]; lp = obj("spot", l); sun((.35, -.5, -.55), .55 if route_on else .10, "#9DBBFF", 2)
    fl = mesh("vlok", *lathe([(.001, -1), (.8, -.5), (.8, .5), (.001, 1)], 5), flat("vlok", "#FFFFFF", .8, .25)); nf = 1500; r = np.random.default_rng(8); s = r.uniform(-5, LEN, nf); F0 = np.array([at(q) for q in s]) + np.stack([r.uniform(-1, 1, nf), r.uniform(-7, 7, nf), r.uniform(.1, 6, nf)], 1); scatter("vlokken", fl, F0, r.uniform(.006, .017, nf), np.zeros(nf))
    ns = 1100; sj = scatter("spat", fl, np.zeros((ns, 3)), r.uniform(.002, .011, ns) * (1 + (r.random(ns) < .06)), np.zeros(ns)); rn = r.random((ns, 6))
    def rider(s, t, air=0., pitch=-.18, look=9., crouch=0., extra=0., lens=17., vel=26., roll=0., arms_=0.):
        """camera op ooghoogte op plek s van de route; de ski's liggen op de sneeuw of in de lucht"""
        gy = (LT["gold"][1](s) if route_on else 1.5 * sin(s * tau / 44 + 1.)); g1 = (LT["gold"][1](s + 1.5) if route_on else 1.5 * sin((s + 1.5) * tau / 44 + 1.)); h_ = hd(s) + math.atan2(g1 - gy, 1.5); c = at(s); P = V((c[0] - sin(hd(s)) * gy, c[1] + cos(hd(s)) * gy, c[2] + air)); nx = at(s + 1.2); pv = at(s - 1.2); sl = math.atan2(nx[2] - pv[2], 2.4); cv = (hd(s + 3) - hd(s - 3)) / 6 + (1.5 * sin((s + 3) * tau / 44 + 1.) + 1.5 * sin((s - 3) * tau / 44 + 1.) - 2 * gy) / 9 * (1 if route_on or 1 else 0); bank = cl(-cv * vel * vel / 9.8 * .16, -.5, .5) * (1 - cl(air)) + roll
        sl = mix(sl, -.16, cl(air * .8)); B = Matrix.Translation(P) @ Rz(h_) @ Ry(-sl); BK = B @ Rx(bank)
        for i, e in enumerate(ski): q = 1 if i == 0 else -1; M = BK @ Matrix.Translation((.30 + (.06 if q * bank > 0 else -.02), q * (.15 + .05 * cl(air)), .10 + .02)) @ Rz(-q * .015) @ Ry(-.10 * cl(air) * (1 + .3 * q)) @ Rx(bank * .5); e.matrix_world = M
        eh = mix(1.62, 1.30, crouch); eye = BK @ V((-.10, 0, eh)); bob = .012 * sin(t * 23) + .010 * sin(t * 37); eye.z += bob * (1 - cl(air)); s2 = s + look; tg = at(s2); g2 = 1.5 * sin(s2 * tau / 44 + 1.); aim = V((tg[0] - sin(hd(s2)) * g2 * .6, tg[1] + cos(hd(s2)) * g2 * .6, tg[2])); d = aim - eye; ya = math.atan2(d.y, d.x); C = Matrix.Translation(eye) @ Rz(ya) @ Ry(-(sl * .55 + pitch + extra)) @ Rx(bank * .55); CAM.matrix_world = C @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); CAM.data.lens = lens; lp.matrix_world = C @ Matrix.Translation((.05, 0, .12)) @ Ry(-.06) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        for i, (q, e, k, a) in enumerate(zip((1, -1), hands, pol, arms)):
            sw = .05 * sin(t * 4.2 + i * pi) - .10 * bank * q; HM = BK @ Matrix.Translation((.52 + sw - .1 * arms_, q * (.36 + .24 * arms_), .96 - .28 * crouch + sw * .6 + .30 * arms_)); k.matrix_world = HM @ Rx(q * -(.16 + .5 * arms_)) @ Ry(.95 + .25 * arms_); el = (BK @ V((-.05, q * .42, .92 - .2 * crouch + .2 * arms_))) - HM.translation; cufs[i].matrix_world = a.matrix_world = Matrix.Translation(HM.translation) @ el.to_track_quat("Z", "Y").to_matrix().to_4x4(); X_ = -el.normalized(); Z_ = (k.matrix_world.to_3x3() @ V((0, 0, 1))).normalized(); Y_ = Z_.cross(X_).normalized(); X_ = Y_.cross(Z_); e.matrix_world = Matrix.Translation(HM.translation) @ Matrix((X_, Y_ * -q, Z_)).transposed().to_4x4()
        return BK, bank
    def spray(BK, bank, t, amt):                            # sneeuw die van de ski's opspat in de bocht
        a = (rn[:, 0] + t * 2.6) % 1; side = -np.sign(bank or 1); k = cl(abs(bank) * 2.6) * amt; L = np.stack([1.25 - a * 3.0 + rn[:, 1] * .5, side * (.22 + a * (.5 + 1.9 * rn[:, 2]) * k), a * (1.0 + 1.5 * rn[:, 3]) * k - 1.5 * a * a * k + .02], 1); M = np.array(BK); W_ = L @ M[:3, :3].T + M[:3, 3]; W_[rn[:, 4] > k] = (0, 0, -900); sj.data.vertices.foreach_set("co", W_.astype(np.float32).reshape(-1)); sj.data.update()
    return rider, spray, at
def body():                                                 # ski's, handschoenen, mouwen en stokken van de skiër zelf
    ski = []; 
    u = np.linspace(-.75, 1.02, 26); 
    for sd in (1, -1): z = .34 * np.maximum(0, u - .72) ** 1.5 * 2.2; w_ = .050 * (1 - np.clip((u - .84) / .18, 0, 1) ** 2.2 * .85); vs = np.stack([np.stack([u, sg * w_, z + h_], 1) for sg, h_ in ((-1, 0), (1, 0), (1, .02), (-1, .02))], 1).reshape(-1, 3); i = np.arange(25)[:, None] * 4; j = np.arange(4)[None]; f = np.stack([i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j], -1).reshape(-1, 4); e = mesh("ski", vs, f, skimat(), None, False, u=np.repeat(u, 4)); ski.append(e)
    fing = [tube(np.array([[.045, -.030, z], [.070, .012, z - .004], [.052, .050, z - .006], [.010, .052, z - .006], [-.012, .028, z - .004]]), [.017, .0205, .0205, .019, .014], 10) for z in (.052, .017, -.018, -.052)]; thumb = [tube(np.array([[-.02, -.045, .045], [.015, -.058, .062], [.050, -.040, .072], [.062, -.010, .074]]), [.022, .023, .021, .013], 10)]
    palm = lathe([(.001, -.075), (.030, -.070), (.046, -.045), (.050, 0), (.046, .045), (.030, .070), (.001, .078)], 18); palm = (palm[0] * [1.05, .85, 1] + [.002, -.012, 0], palm[1]); gl = merge([palm] + fing + thumb)
    GM = flat("want", "#1B2130", .5); CM = flat("manchet", "#F2A516", .55); hands = [mesh("hand", *gl, GM) for _ in "ab"]; arms = [mesh("arm", *lathe([(.048, .085), (.060, .10), (.066, .14), (.078, .2), (.078, .27), (.088, .33), (.084, .42), (.096, .5), (.10, .62)], 22), flat("mouw", "#B3241D", .65)) for _ in "ab"]; cufs = [mesh("cuff", *lathe([(.030, .03), (.044, .045), (.052, .07), (.066, .10), (.070, .12), (.058, .125)], 22), CM) for _ in "ab"]; pol = [mesh("stok", *merge([lathe([(.014, .1), (.014, -.05), (.008, -.1), (.007, -1.0), (.001, -1.05)], 8), (lathe([(.004, -.94), (.045, -.945), (.004, -.95)], 10))]), flat("stok", "#C9D2E2", .3, 0., None, .7)) for _ in "ab"]
    return ski, hands, arms, cufs, pol
def skimat():
    n = NT("ski"); u = n.at("u"); b = n.ma("GREATER_THAN", u, .52); s1 = n.ma("MULTIPLY", n.ma("GREATER_THAN", u, .40), n.ma("LESS_THAN", u, .48)); f = n.ma("MAXIMUM", b, s1); c = n.n("Mix", {0: f, 6: lin("#11151E"), 7: lin("#F2A516")}, data_type="RGBA").outputs[2]; return n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .28, "Coat Weight": .6}).outputs[0])
def box(sx, sy, sz, c=(0, 0, 0)): v = np.array([(x * sx / 2, y * sy / 2, z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) + c; return v, np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def hut(field, at, hd, HZ):
    c = at(366); h = hd(366); z = c[2] - .3; M = Matrix.Translation((c[0], c[1], z)) @ Rz(h + pi); wood, dark = flat("hout", "#5A3520", .7, 0., HZ), flat("balk", "#2E1B10", .7, 0., HZ); snow = flat("daks", "#D5E1F5", .8, 0., HZ); win = flat("ruit", "#FFB65C", .4, 6.5)
    P = lambda nm, parts, m: setattr(mesh(nm, *merge(parts), m, None, False), "matrix_world", M)                # gevel kijkt langs +x: naar de skiër toe
    P("wand", [box(9, 15, 4.2, (-4.5, 0, 2.1))] + [box(9 - .01 * i, 15 - 2.05 * i, .55, (-4.5, 0, 4.4 + .52 * i)) for i in range(7)], wood); P("balken", [box(.22, 15.3, .22, (.1, 0, q)) for q in (.3, 2.3, 4.2)] + [box(3.6, 17, .25, (1.7, 0, .15))] + [box(.12, .12, 1.0, (3.4, y, .7)) for y in np.arange(-8.4, 8.5, 1.4)] + [box(.1, 17, .1, (3.4, 0, 1.2))], dark)
    P("ruiten", [box(.12, 1.5, 1.25, (.03, y, 2.75 - 1.4)) for y in (-6, -3.7, 3.7, 6)] + [box(.12, 1.3, 1.1, (.03, y, 3.3)) for y in (-6, -3.7, -1.2, 1.2, 3.7, 6)] + [box(.12, 1.5, 1.3, (.03, y, 5.5)) for y in (-1.1, 1.1)] + [box(.12, 1.7, 2.2, (.03, 0, 1.2))], win); P("kruis", [box(.18, .08, 1.3, (.05, y, 1.35)) for y in (-6, -3.7, 3.7, 6)] + [box(.18, .08, 1.15, (.05, y, 3.3)) for y in (-6, -3.7, -1.2, 1.2, 3.7, 6)], dark)
    a = math.atan2(3.75, 7.5); L = math.hypot(3.75, 7.5) + 1.6
    for q in (1, -1): v, f = box(11.6, L, .5); o = mesh("dak", v, f, snow, None, False); o.matrix_world = M @ Matrix.Translation((-4., q * 4.1, 6.35)) @ Rx(-q * a); b = o.modifiers.new("b", "BEVEL"); b.width = .2; b.segments = 4
    y = np.linspace(-9, 9, 19); v, f = lathe([(.001, -.09), (.09, 0), (.001, .09)], 7); P("lampjes", [(v + [3.4, q, 3.6 - .9 * (1 - ((q % 6) / 3 - 1) ** 2)], f) for q in y], flat("feest", "#FFCB7A", .4, 40.)); l = bpy.data.lights.new("warm", "AREA"); l.energy = 1500; l.size = 9; l.color = lin("#FFB45E")[:3]; o = obj("warm", l); o.matrix_world = M @ Matrix.Translation((4., 0, 3.6)) @ Ry(-1.0)
def p0():
    rider, spray, at = close(False)
    def go(t): B, b = rider(18 + 15 * t - 1.1 * t * t, t, pitch=-.16, vel=15, lens=18); spray(B, b, t, .7)
    return go
J0, J1 = 145.5, 186.
def p1():
    rider, spray, at = close(True); tt = np.linspace(0, 9.6, 2000); v = np.interp(tt, [0, .5, 2.6, 4.25, 4.5, 5.25, 5.5, 6.6, 8.2, 9.3, 9.6], [30, 34, 40, 38, 30, 29, 40, 41, 40, 5, 1.]); s = 14 + np.r_[0, np.cumsum(v[:-1] * np.diff(tt))]; k = (350 - 14) / (s[-1] - 14); s = 14 + (s - 14) * k; z0, z1 = at(J0)[2], at(J1)[2]
    def go(t):
        q = float(np.interp(t, tt, s)); u = (q - J0) / (J1 - J0); air = max(0, mix(z0, z1, u) + 3.4 * 4 * u * (1 - u) * .8 - at(q)[2]) if 0 < u < 1 else 0.; fl = cl(air / 1.5); land = math.exp(-((q - J1 - 4) / 7) ** 2) if q > J1 - 2 else 0; pre = math.exp(-((q - J0 + 7) / 7) ** 2); st = seg(t, 8.5, 9.4)
        setv("goud", 1.1); B, b = rider(q, t, air, pitch=mix(-.15, -.13, fl) + .05 * st, look=mix(11, 26, fl), crouch=cl(land + .8 * pre + .15), lens=mix(16.5, 19, st), vel=mix(28, 8, st), arms_=.75 * fl, roll=.05 * sin(q * .05) * fl); spray(B, b if land < .3 else .5, t, (1 - fl) * (1 + 1.2 * land))
    return go

# ---------------------------------------------------------------- renderen naar EXR; de afwerking (gloed, kleur, korrel) doet promo-night-mix.py
r = S.render; r.engine = "CYCLES"; c = S.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.seed = 3
r.resolution_x, r.resolution_y = W, H; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "DWAA"; r.use_persistent_data = True; r.use_motion_blur = BLUR; r.motion_blur_shutter = .45; S.view_settings.view_transform = "Raw"
FN = dict(p0=p0, m1=m1, m2=m2, p1=p1, m3=m3); MOVE = ("cam", "spot", "ski", "hand", "arm", "cuff", "stok")
def frame(go, t, path):
    if BLUR:
        obs = [o for o in bpy.data.objects if o.name.split(".")[0] in MOVE]; [o.animation_data_clear() for o in obs]
        for k in (0, 2, 1):
            go(max(0, t + (k - 1) / FPS)); bpy.context.view_layer.update()
            for o in obs: [o.keyframe_insert(q, frame=k) for q in ("location", "rotation_quaternion", "scale")]
        S.frame_set(1)
    else: go(t)
    r.filepath = path; bpy.ops.render.render(write_still=True)
def clear():
    VAL.clear()
    for o in list(bpy.data.objects):
        if o is not CAM: bpy.data.objects.remove(o)
    for q in (bpy.data.meshes, bpy.data.lights, bpy.data.materials, bpy.data.worlds, bpy.data.node_groups): [q.remove(x) for x in list(q)]
def main():
    out = sys.argv[1]; a = sys.argv[2:]; os.makedirs(out, exist_ok=True)
    if a[0] == "stills":
        for g in dict.fromkeys(x.split(":")[0] for x in a[1:]):
            clear(); t0 = time.time(); go = FN[g](); print(g, "opbouw", round(time.time() - t0, 1), "s", flush=True)
            for x in a[1:]:
                if x.split(":")[0] == g: t0 = time.time(); frame(go, float(x.split(":")[1]), f"{out}/{x.replace(':', '-')}.exr"); print(x, round(time.time() - t0, 1), "s", flush=True)
    else:
        for x in a:
            g, _, d = x.partition(":"); clear(); go = FN[g](); n = round(SHOTS[g] * FPS); i0, i1 = map(int, d.split("-")) if d else (0, n); t0 = time.time(); k = 0
            for i in range(i0, min(i1, n), STEP):
                p = f"{out}/{g}-{i:04d}.exr"
                if os.path.exists(p): continue
                frame(go, i / FPS, p + ".tmp.exr"); os.replace(p + ".tmp.exr", p); k += 1
                if k % 10 == 0: print(g, i, "/", i1, round((time.time() - t0) / k, 1), "s per beeld", flush=True)
            print(x, "klaar", flush=True)
if __name__ == "__main__": main()
