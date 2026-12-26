"""Afwerking van de donkere 3D-film: gloed om de lichten, filmische kleur, vignet en korrel. grade(lineair beeld, nummer, maat) -> 8 bits RGB."""
import cv2, OpenEXR, numpy as np
def load(p):
    c = OpenEXR.File(p).channels(); a = next((v.pixels for k, v in c.items() if k in ("RGB", "RGBA")), None)
    return np.clip(np.nan_to_num((a if a is not None else np.stack([c[k].pixels for k in "RGB"], -1))[:, :, :3].astype(np.float32)), 0, 60)
def grade(x, i=0, size=(1080, 1920), exp=1.25, bloom=1., vig=.34, sat=1.10, gain=1.):
    x = np.maximum(cv2.resize(x, size, interpolation=cv2.INTER_CUBIC), 0) * exp; h, w = x.shape[:2]; k = w / 1080
    b = cv2.resize(np.maximum(x - .75, 0) * .9 + np.minimum(x, .75) * .03, (w // 2, h // 2), interpolation=cv2.INTER_AREA); b = np.minimum(b, 9); g = 0
    for s, a in ((3, .30), (9, .20), (26, .13), (70, .09)): g = g + a * cv2.resize(cv2.GaussianBlur(b, (0, 0), s * k), (w, h))
    x = x + g * bloom; m = x.max(2, keepdims=True); x = x + np.maximum(m - 1.4, 0) * .10                          # felle lichten worden wit in de kern
    y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); y = np.clip(y, 0, 1) ** (1 / 2.2)
    l = y.mean(2, keepdims=True); y = l + (y - l) * sat; y = y * gain; y = y + (1 - l) ** 3 * np.array([-.006, .000, .016])   # schaduwen iets blauwer
    Y, X = np.mgrid[0:h, 0:w]; v = 1 - vig * np.clip(((X / w - .5) ** 2 * 1.5 + (Y / h - .5) ** 2 * 1.2) * 1.7, 0, 1) ** 1.2; y = y * v[..., None]
    n = np.random.default_rng(i).normal(0, 1, (h // 2, w // 2)).astype(np.float32); y = y + cv2.resize(n, (w, h))[..., None] * .009; return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)

def rays(x, s):
    """zonnestralen: het felle deel van de lucht vanuit de zon naar buiten uitgesmeerd; bergen en bomen onderbreken ze. s = zon in beeld (0..1) of None"""
    if s is None or not (-.4 < s[0] < 1.4 and -.4 < s[1] < 1.1): return x
    h, w = x.shape[:2]; a, b = w // 4, h // 4; cx, cy = s[0] * a, s[1] * b; q = cv2.resize(x, (a, b), interpolation=cv2.INTER_AREA); Y, X = np.mgrid[0:b, 0:a].astype(np.float32); d = np.hypot(X - cx, Y - cy) / a
    m = np.clip((q.mean(2) - .62) / .5, 0, 1) * np.exp(-(d / .42) ** 2) + np.clip(q.mean(2) - 6, 0, 8); m = m.astype(np.float32); o = np.zeros_like(m); n = 28
    for j in range(n): k = 1 + 1.5 * j / n; o += cv2.warpAffine(m, np.float32([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]]), (a, b)) * (1 - j / n) ** 1.3
    o = cv2.resize(cv2.GaussianBlur(o / n, (0, 0), 1.2), (w, h)); return x + o[..., None] * np.array([1., .74, .42], np.float32) * .85
def daylight(x, i=0, size=(1080, 1920), s=None):
    """afwerking voor een film bij daglicht; x = lineair beeld, of het pad (dan komt de zon uit de .json ernaast)"""
    if isinstance(x, str): import json; s = json.load(open(x.replace(".exr", ".json")))["sun"]; x = load(x)
    return grade(rays(x, s), i, size, 1.62, .5, .16, 1.24, 1.075)
