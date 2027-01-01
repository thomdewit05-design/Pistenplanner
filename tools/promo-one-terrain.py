#!/usr/bin/env python3
"""Echt terrein en echte pistes voor de film "One line" (store/video/promo-one.html).

  python3 tools/promo-one-terrain.py

Hoogte: openbare terreintegels (Terrarium, s3.amazonaws.com/elevation-tiles-prod; bronnen o.a. SRTM en swisstopo, vrij te gebruiken
met bronvermelding). Pistes en liften: het gebiedsbestand van Zermatt - Cervinia in data/, dezelfde bron als de app.
Schrijft store/video/one-terrain.js: window.TERRAIN = {n, km, zmin, zmax, h (base64, n*n uint16), runs, lifts, route, peak}.
Coördinaten: x naar het oosten, y naar het zuiden, beide 0..1 over een vierkant van `km` kilometer; z in meters.
"""
import base64, heapq, io, json, math, os, urllib.request
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID = "fc76f378a2f19efc5228c60d97c895dde82ac2c5"; Z = 12; N = 400; KM = 20.0
LAT0, LAT1 = 46.050, 45.870; LONC = 7.715; half = KM / 2 / (111.32 * math.cos(math.radians((LAT0 + LAT1) / 2))); LON0, LON1 = LONC - half, LONC + half

def tile_xy(lon, lat): n = 2 ** Z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
tiles = {}
def tile(tx, ty):
    if (tx, ty) not in tiles:
        b = urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{tx}/{ty}.png", timeout=60).read()
        a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB"), dtype=np.float64); tiles[(tx, ty)] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return tiles[(tx, ty)]
x0, y0 = tile_xy(LON0, LAT0); x1, y1 = tile_xy(LON1, LAT1)
big = np.block([[tile(tx, ty) for tx in range(int(x0), int(x1) + 1)] for ty in range(int(y0), int(y1) + 1)]); ox, oy = int(x0) * 256, int(y0) * 256
def sample(lon, lat):                                  # bilineair in de samengevoegde tegels
    fx, fy = tile_xy(lon, lat); px, py = fx * 256 - ox - .5, fy * 256 - oy - .5; ix, iy = int(px), int(py); u, v = px - ix, py - iy
    return (big[iy, ix] * (1 - u) + big[iy, ix + 1] * u) * (1 - v) + (big[iy + 1, ix] * (1 - u) + big[iy + 1, ix + 1] * u) * v
H = np.array([[sample(LON0 + (LON1 - LON0) * i / (N - 1), LAT0 + (LAT1 - LAT0) * j / (N - 1)) for i in range(N)] for j in range(N)])
zmin, zmax = float(H.min()), float(H.max()); q = np.round((H - zmin) / (zmax - zmin) * 65535).astype("<u2")

A = json.load(open(os.path.join(ROOT, "data/s003.json")))[ID]
xy = lambda lon, lat: [round((lon - LON0) / (LON1 - LON0), 4), round((lat - LAT0) / (LAT1 - LAT0), 4)]
def geo(d):                                            # delta-gecodeerde punten (lon, lat in 1e-5 graden), zoals geo() in app.js
    pts = []; x = y = 0
    for i in range(0, len(d), 2): x += d[i]; y += d[i + 1]; pts.append(xy(x / 1e5, y / 1e5))
    return pts
runs, lifts, adj = [], [], {}
for k, e in enumerate(A["e"]):
    pts = geo(e[8])
    if not all(0 < p[0] < 1 and 0 < p[1] < 1 for p in pts): continue
    if e[0] == "r": runs.append({"d": e[5], "p": pts}); adj.setdefault(e[1], []).append((e[2], e[6], len(runs) - 1))
    else: lifts.append({"p": [pts[0], pts[-1]]})
# De gouden lijn: de kortste afdaling over echte pistes van het hoogste punt naar het laagste bereikbare punt.
nodes = A["n"]; top = max(adj, key=lambda i: nodes[i][2]); dist = {top: 0}; prev = {}; pq = [(0, top)]
while pq:
    d, u = heapq.heappop(pq)
    if d > dist[u]: continue
    for v, w, r in adj.get(u, []):
        if d + w < dist.get(v, 1e18): dist[v] = d + w; prev[v] = (u, r); heapq.heappush(pq, (d + w, v))
end = min(dist, key=lambda i: nodes[i][2]); chain = []; u = end
while u != top: u, r = prev[u]; chain.append(r)
route = [p for r in reversed(chain) for p in runs[r]["p"]]
pk = np.unravel_index(np.argmax(H), H.shape)
out = {"n": N, "km": KM, "zmin": round(zmin), "zmax": round(zmax), "h": base64.b64encode(q.tobytes()).decode(), "runs": runs, "lifts": lifts, "route": route,
       "routeKm": round(dist[end] / 1000, 1), "routeTop": nodes[top][2], "routeEnd": nodes[end][2], "peak": [round(pk[1] / (N - 1), 4), round(pk[0] / (N - 1), 4)], "matterhorn": xy(7.6586, 45.9766)}
open(os.path.join(ROOT, "store/video/one-terrain.js"), "w").write("// Gemaakt door tools/promo-one-terrain.py (hoogte: Terrarium-tegels; pistes: data/ van de app)\nwindow.TERRAIN = " + json.dumps(out, separators=(",", ":")) + ";\n")
print(f"hoogte {zmin:.0f}-{zmax:.0f} m, {len(runs)} pistes, {len(lifts)} liften, route {out['routeKm']} km van {nodes[top][2]} naar {nodes[end][2]} m in {len(chain)} stukken; Matterhorn op {out['matterhorn']}, hoogte daar {sample(7.6586, 45.9766):.0f} m")
