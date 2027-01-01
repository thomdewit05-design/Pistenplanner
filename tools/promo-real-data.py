#!/usr/bin/env python3
"""Echte bergen rond Zermatt voor de POV-film (promo-real.py): hoogte en satellietkleuren, opgeslagen in ~/.cache/promo-real.

  uv pip install --python ~/bl/v/bin/python rasterio pyproj;  ~/bl/v/bin/python tools/promo-real-data.py

Hoogte: Copernicus DEM GLO-30 (cop.npz, gebruikt in de film); verder openbare terreintegels (Terrarium, s3.amazonaws.com/elevation-tiles-prod; bronnen o.a. SRTM en swisstopo).
Kleur: Sentinel-2 L2A van 13 februari 2023 (bevat bewerkte Copernicus Sentinel-gegevens 2023). Zon toen: azimut 161 graden, hoogte 29 graden.
Raster: UTM 32N, x oost, y noord; rij 0 is het noorden.
"""
import io, math, os, sys, urllib.request
import numpy as np, rasterio
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pyproj import Transformer
from rasterio.windows import from_bounds
OUT = os.path.expanduser("~/.cache/promo-real"); os.makedirs(OUT, exist_ok=True); SC = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/T/LR/2023/2/S2B_32TLR_20230213_0_L2A/"
F, I = Transformer.from_crs(4326, 32632, always_xy=True), Transformer.from_crs(32632, 4326, always_xy=True)
def dem(x0, y0, x1, y1, step, Z):
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y1, y0, -step)); lo, la = I.transform(X, Y); n = 2 ** Z; tx = (lo + 180) / 360 * n * 256 - .5; ty = (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * n * 256 - .5
    a0, b0, a1, b1 = int(tx.min()) // 256, int(ty.min()) // 256, int(tx.max() + 2) // 256, int(ty.max() + 2) // 256; big = np.zeros(((b1 - b0 + 1) * 256, (a1 - a0 + 1) * 256))
    def g(q): a, b = q; z = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{a}/{b}.png", timeout=60).read())).convert("RGB"), float); big[(b - b0) * 256:(b - b0 + 1) * 256, (a - a0) * 256:(a - a0 + 1) * 256] = z[..., 0] * 256 + z[..., 1] + z[..., 2] / 256 - 32768
    with ThreadPoolExecutor(8) as q: list(q.map(g, [(a, b) for a in range(a0, a1 + 1) for b in range(b0, b1 + 1)]))
    from scipy.ndimage import map_coordinates; return map_coordinates(big, [ty - b0 * 256, tx - a0 * 256], order=3).astype(np.float32)
def rgb(x0, y0, x1, y1):
    def g(b):
        with rasterio.open("/vsicurl/" + SC + b + ".tif") as d: return d.read(1, window=from_bounds(x0, y0, x1, y1, d.transform)).astype(np.float32)
    with ThreadPoolExecutor(3) as q: return np.stack(list(q.map(g, ("B04", "B03", "B02"))), -1)
def cop(x0, y0, x1, y1, st=20):                            # Copernicus DEM GLO-30: beter dan de tegels, met scherpe graten
    from rasterio.warp import Resampling, reproject
    from rasterio.transform import from_origin
    out = np.zeros(((y1 - y0) // st, (x1 - x0) // st), np.float32)
    for n in ("N45_00_E007", "N46_00_E007", "N45_00_E008", "N46_00_E008"):
        with rasterio.open(f"/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{n}_00_DEM/Copernicus_DSM_COG_10_{n}_00_DEM.tif") as d: t = np.zeros_like(out); reproject(rasterio.band(d, 1), t, dst_transform=from_origin(x0, y1, st, st), dst_crs=32632, resampling=Resampling.cubic); out = np.where(t > 0, t, out)
    np.savez_compressed(OUT + "/cop.npz", h=out, box=(x0, y0, x1, y1)); print("cop", out.shape, out.min(), out.max())
if __name__ == "__main__":
    cop(376000, 5068000, 424000, 5120000)
    if "cop" in sys.argv: sys.exit()
    cx, cy = F.transform(7.70, 45.985); x0, x1, y0, y1 = [round(v / 10) * 10 for v in (cx - 19000, cx + 15000, cy - 15000, cy + 13000)]
    h = dem(x0, y0, x1, y1, 20, 13); c = rgb(x0, y0, x1, y1); np.savez_compressed(OUT + "/ver.npz", h=h, c=c, box=(x0, y0, x1, y1)); print(h.shape, h.min(), h.max(), c.shape, np.percentile(c, (1, 50, 99, 99.9)))
    gx, gy = F.transform(7.765, 45.985); b = [round(v / 10) * 10 for v in (gx - 3600, gy - 3000, gx + 3000, gy + 3000)]; n = dem(*b, 5, 15); np.savez_compressed(OUT + "/dicht.npz", h=n, c=rgb(*b), box=b); print(n.shape, n.min(), n.max(), "Matterhorn", F.transform(7.6586, 45.9766), "Gornergrat", F.transform(7.7845, 45.9833))
