"""Bewegende mist voor "Whiteout" (promo-whiteout.py): marcheert per beeldpunt door een wolk in 3D en mengt die met het heldere beeld.

fog(pad naar EXR) -> lineair beeld. Nodig: Combined, Mist (afstand) en Emission in het EXR, en de camera in het .json ernaast.
De gouden lijn en andere lichten komen verder door de mist dan de rest, met een halo eromheen.
"""
import json, math, os
import cv2, numba as nb, numpy as np, OpenEXR
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., x))); seg = lambda t, a, b: min(1., max(0., (t - a) / (b - a))); mix = lambda a, b, x: a + (b - a) * x
lin = lambda h: np.array([((c + .055) / 1.055) ** 2.4 if c > .04 else c / 12.92 for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))], np.float32)
def _noise(n=96):                                           # wolkenruis die naadloos herhaalt
    r = np.random.default_rng(11).standard_normal((n, n, n)); f = np.fft.fftfreq(n) * n; k = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2); k[0, 0, 0] = 1; x = np.fft.ifftn(np.fft.fftn(r) * np.where((k >= 2.5) & (k < 40), k ** -2.35, 0)).real; x = x / x.std(); return (1 / (1 + np.exp(-1.7 * x))).astype(np.float32)
NZ = _noise()
@nb.njit(fastmath=True, inline="always")
def smp(N, x, y, z):
    n = N.shape[0]; fx, fy, fz = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - fx, y - fy, z - fz; i, j, k = int(fx) % n, int(fy) % n, int(fz) % n; a, b, c = (i + 1) % n, (j + 1) % n, (k + 1) % n
    return ((N[i, j, k] * (1 - w) + N[i, j, c] * w) * (1 - v) + (N[i, b, k] * (1 - w) + N[i, b, c] * w) * v) * (1 - u) + ((N[a, j, k] * (1 - w) + N[a, j, c] * w) * (1 - v) + (N[a, b, k] * (1 - w) + N[a, b, c] * w) * v) * u
@nb.njit(fastmath=True, inline="always")
def st(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
@nb.njit(fastmath=True, inline="always")
def dens(N, x, y, z, p):
    # p: 0 soort, 1 dichtheid, 2 schaal, 3 wind, 4 voorkant, 5 onderkant, 6 bovenkant, 7 gaten, 8 randzachtheid
    s = p[2]; w = p[3]; a = smp(N, (x + w) * s, y * s, z * s * 1.4 + w * s * .15); b = smp(N, (x + w * 1.5) * s * 3.7, y * s * 3.7, z * s * 4.2); n = a * .72 + b * .28
    if p[0] == 1.:                                          # muur die op je af rolt, met een onderkant waar je uit schiet
        top = p[6] - .30 * x + 150. * (n - .5); d = (x - p[4] - 150. * (.62 - n) - .20 * abs(z - (p[6] - .30 * x - 45.))) / p[8]; e = min(d, (top - z) / 9.); base = st((z - p[5] + 14. * (n - .5)) / 7.)
        return p[1] * st(e) * base * (1. - p[7] + p[7] * st((n - .30) / .34))
    top = p[6] + .62 * (a - .5) + .20 * (b - .5); return p[1] * st((top - z) / p[8]) * (.35 + .65 * st((n - .28) / .3))     # wolkenzee
@nb.njit(parallel=True, fastmath=True)
def march(N, D, M, k, W, H, p, L, cs, ca, cl, lamp, tn, tf, n, sd, stp):
    O = np.zeros((H, W, 3), np.float32); TR = np.ones((H, W), np.float32); ox, oy, oz = M[0, 3], M[1, 3], M[2, 3]
    for j in nb.prange(H):
        for i in range(W):
            u = (i + .5 - W / 2) / H * k; v = -(j + .5 - H / 2) / H * k; l = math.sqrt(u * u + v * v + 1); u /= l; v /= l; q = -1 / l
            dx = M[0, 0] * u + M[0, 1] * v + M[0, 2] * q; dy = M[1, 0] * u + M[1, 1] * v + M[1, 2] * q; dz = M[2, 0] * u + M[2, 1] * v + M[2, 2] * q
            a, b = tn, min(D[j, i], tf)
            if p[0] == 2.:
                if dz >= -.002 and oz > p[6] + .45: continue
                if oz > p[6] + .45: a = max(a, (p[6] + .45 - oz) / dz)
            else: a = max(a, (p[4] - 90. - ox) / max(dx, .05))
            if a >= b: continue
            jt = (52.9829189 * ((.06711056 * (i + 5.588 * sd) + .00583715 * (j + 3.1 * sd)) % 1.)) % 1.; T = 1.; r = g = bb = 0.; mu = max(0., dx * L[0] + dy * L[1] + dz * L[2]); ph = .35 + 1.5 * mu ** 5; tm = b - a; pt = a
            cu = u * .0 + (v + .10); cone = math.exp(-((u * u) / .20 + (cu * cu) / .13))
            for s in range(n):
                f = (s + jt) / n; t = a + tm * (f ** p[9]); dt = tm * p[9] * f ** (p[9] - 1) / n; x, y, z = ox + dx * t, oy + dy * t, oz + dz * t; de = dens(N, x, y, z, p)
                if de <= 1e-6: continue
                o = dens(N, x + L[0] * stp, y + L[1] * stp, z + L[2] * stp, p) + dens(N, x + L[0] * stp * 2.6, y + L[1] * stp * 2.6, z + L[2] * stp * 2.6, p) * 1.6; li = math.exp(-o * stp * 1.0) * ph
                tr = math.exp(-de * dt); w = T * (1 - tr); lm = lamp * cone / (1. + .045 * t * t) * (.55 + .9 * de / p[1]); r += w * (ca[0] + cs[0] * li + cl[0] * lm); g += w * (ca[1] + cs[1] * li + cl[1] * lm); bb += w * (ca[2] + cs[2] * li + cl[2] * lm); T *= tr
                if T < .004: T = 0.; break
            O[j, i, 0], O[j, i, 1], O[j, i, 2] = r, g, bb; TR[j, i] = T
    return O, TR
def read(p):
    c = {k: v.pixels for q in OpenEXR.File(p).parts for k, v in q.channels.items()}; f = lambda s: next(np.asarray(v) for k, v in c.items() if s in k); cl = lambda a: np.clip(np.nan_to_num(a[:, :, :3].astype(np.float32)), 0, 60); return cl(f("Combined")), cl(f("Emission")), f("Mist").astype(np.float32), json.load(open(p[:-4] + ".json"))
def breath(x, t, W, H, f):                                 # adem die in de hoofdlamp wegdrijft
    for t0 in (5.55, 6.75):
        u = (t - t0) / 1.5
        if not 0 < u < 1: continue
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = X / W, Y / W; r = .10 + .34 * u ** .6; n = cv2.resize(NZ[:, :, int(t0 * 7) % 96], (W, H), interpolation=cv2.INTER_CUBIC); n2 = cv2.resize(np.roll(NZ[:, int(t0 * 9) % 96, :], int(u * 30), 0), (W, H), interpolation=cv2.INTER_CUBIC); d = np.sqrt((X - .5 - .06 * u) ** 2 + ((Y - 1.13 + .34 * u ** .7) * 1.25) ** 2) / r
        a = np.clip(1.25 - d - .95 * n * (.4 + u), 0, 1) ** 1.2 * (.35 + .65 * n2) * math.sin(math.pi * u ** .55) * .42; x = x * (1 - a[..., None]) + a[..., None] * np.array([.62, .70, .86], np.float32) * .8 * f
    return x
def fog(p, threads=4):
    C, E, Z, J = read(p); E = np.minimum(cv2.GaussianBlur(cv2.medianBlur(E, 3), (0, 0), .0014 * Z.shape[1]), C * 1.01) if J["shot"] == "w1" else E; nb.set_num_threads(threads); H, W = Z.shape; t = J["t"]; M = np.array(J["M"], np.float64); D = np.where(Z > .985, 1e5, Z * J["far"]).astype(np.float32); k = J["sensor"] / J["lens"]; sd = int(round(t * 30)) % 8
    if J["shot"] == "w1":
        cx = M[0, 3]; front = mix(390, 135, t / 3) if t < 3 else 135 - 70 * (t - 3); thick = mix(1 / 12., 1 / 3.6, sm(seg(t, 3.0, 5.2))); thick = mix(thick, 1 / 6., sm(seg(t, 8.0, 9.6))); thick = mix(thick, 1 / 11., sm(seg(t, 14.8, 16)))
        q = sm(seg(t, 9, 16)); day = 1 - sm(seg(t, 3.0, 5)); ca = mix(lin("#6F7FA6"), lin("#30406B"), q) * mix(.62, .30, day); cs = lin("#FF9C62") * mix(.40, 2.1, day) * (1 - .8 * q); lamp = mix(.10, .34, 1 - day)
        P = np.array([1., thick, .15, 9. * t + 260., front, BASEZ, TOPZ, mix(.45, .62, sm(seg(t, 8.5, 10))), 16., 1.9]); L = np.array([mix(.9, -.25, day), .45, mix(.10, .75, day)]); L = L / np.linalg.norm(L); go = lambda D: march(NZ, D, M, k, W, H, P, L, cs, ca, lin("#EAF1FF"), lamp, .25, 420., 88 if t < 5 or t > 15 else 56, sd, 7.)
        # randen: een punt dat half boom en half lucht is (ook door beweging) krijgt de mist van allebei, naar verhouding
        Z = cv2.medianBlur(Z, 3); K = np.ones((2 * (W // 60) + 1,) * 2, np.uint8); F = cv2.dilate(np.where(Z < .05, Z, 0), K); B = cv2.dilate(Z, np.ones((2 * (W // 18) + 1,) * 2, np.uint8)); mx = (Z >= .05) & (B > .3) & (F > 0) & (Z < B - .01); a = np.where(mx, np.clip((B - Z) / (B - F + 1e-6), 0, 1), 1.).astype(np.float32); D = np.where(mx, F * J["far"], np.where(Z > .985, 1e5, Z * J["far"])).astype(np.float32); O, T = go(D)
        if mx.any(): O2, T2 = go(np.where(mx, 1e5, 0).astype(np.float32)); O = np.where(mx[..., None], O * a[..., None] + O2 * (1 - a[..., None]), O); T = np.where(mx, T * a + T2 * (1 - a), T)
    else:
        P = np.array([2., 7.5, 5.2, .05 * t, 0, 0, 2.18, 0, .22, 1.]); L = np.array([.35, 1, .22]); L = L / np.linalg.norm(L); O, T = march(NZ, D, M, k, W, H, P, L, lin("#FF9468") * 1.15, lin("#3E5088") * .62, lin("#EAF1FF"), 0., .2, 26., 72, sd, .16)
    far = (D > 1e4).astype(np.float32); g = lambda a: cv2.GaussianBlur(a, (0, 0), .0019 * W); wt = g(far) + 1e-6; T = np.where(far > 0, g(T * far) / wt, T); O = np.where(far[..., None] > 0, g(O * far[..., None]) / wt[..., None], O)      # korrel van het marcheren weg tegen de lucht
    w1 = J["shot"] == "w1"; T = T[..., None]; Tg = np.maximum(T, 0 if w1 else .004); au = E[:, :, 1:2] / (E[:, :, :1] + 1e-4) > .30                      # goud en lampjes komen verder dan rood
    Te = np.where(au, Tg ** (.30 if w1 else .36), T ** .80); B = np.maximum(C - E, 0) * T + O + E * Te; h = np.minimum(E * np.where(au, Tg ** (.20 if w1 else .06), T ** .6) * (1 - T), 7)      # licht dat door de mist verstrooit
    if h.max() > .02:
        for s, a in ((.008, .20), (.025, .20), (.07, .16)) if w1 else ((.006, .55), (.018, .45), (.05, .40)): B = B + a * cv2.GaussianBlur(h, (0, 0), s * W)
    return breath(B, t, W, H, 1.) if J["shot"] == "w1" else B
BASEZ, TOPZ = -72., 118.
