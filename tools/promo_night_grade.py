"""Afwerking van de donkere 3D-film: gloed om de lichten, filmische kleur, vignet en korrel. grade(lineair beeld, nummer, maat) -> 8 bits RGB."""
import cv2, OpenEXR, numpy as np
def load(p):
    c = OpenEXR.File(p).channels(); a = next((v.pixels for k, v in c.items() if k in ("RGB", "RGBA")), None)
    return np.clip(np.nan_to_num((a if a is not None else np.stack([c[k].pixels for k in "RGB"], -1))[:, :, :3].astype(np.float32)), 0, 60)
def grade(x, i=0, size=(1080, 1920), exp=1.25, bloom=1.):
    x = np.maximum(cv2.resize(x, size, interpolation=cv2.INTER_CUBIC), 0) * exp; h, w = x.shape[:2]; k = w / 1080
    b = cv2.resize(np.maximum(x - .75, 0) * .9 + np.minimum(x, .75) * .03, (w // 2, h // 2), interpolation=cv2.INTER_AREA); b = np.minimum(b, 9); g = 0
    for s, a in ((3, .30), (9, .20), (26, .13), (70, .09)): g = g + a * cv2.resize(cv2.GaussianBlur(b, (0, 0), s * k), (w, h))
    x = x + g * bloom; m = x.max(2, keepdims=True); x = x + np.maximum(m - 1.4, 0) * .10                          # felle lichten worden wit in de kern
    y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); y = np.clip(y, 0, 1) ** (1 / 2.2)
    l = y.mean(2, keepdims=True); y = l + (y - l) * 1.10; y = y + (1 - l) ** 3 * np.array([-.006, .000, .016])   # schaduwen iets blauwer
    Y, X = np.mgrid[0:h, 0:w]; v = 1 - .34 * np.clip(((X / w - .5) ** 2 * 1.5 + (Y / h - .5) ** 2 * 1.2) * 1.7, 0, 1) ** 1.2; y = y * v[..., None]
    n = np.random.default_rng(i).normal(0, 1, (h // 2, w // 2)).astype(np.float32); y = y + cv2.resize(n, (w, h))[..., None] * .009; return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
