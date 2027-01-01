#!/usr/bin/env python3
"""Geluid voor "The herd" (tools/promo-herd.py): plechtige documentairemuziek, overdreven heldenmuziek, botsingen, echte brabbelstemmen (promo_herd_stem.py) en een beat vanaf het ontmoetingspunt.
  ~/bl/v/bin/python tools/promo-herd-music.py <map met stemmen> <uit.wav>
"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["DUR"] = "35.4"
from promo_synth import *
from promo_herd_stem import LIJN, WIE
from scipy.signal import resample_poly
D = 35.4; t = T(D); rng = np.random.default_rng(13); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f))); fade = np.clip(t / .05, 0, 1) * np.clip((D - t) / .7, 0, 1)
puls = lambda d, lo, hi, k: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-T(d) * k)); whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
wind = np.interp(t, [0, 2.69, 2.7, 5.59, 5.6, 17, 18, 19, 30.6, 31, 31.8, D], [1, 1, 2.0, 2.0, .9, .9, 1.3, .8, .7, 1.7, 1.7, .5]); add(norm(flt(nz(D), "band", [180, 900])) * slow(1.3) * wind * fade, 0, .065, 0, .1); add(norm(flt(nz(D), "band", [600, 1500])) * slow(.8) ** 2 * wind * fade, 0, .024, .3, .5)
def hoorn(m, d): x = T(d); f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5 * x) * np.clip(x * 2, 0, 1)); p = 2 * np.pi * np.cumsum(f) / SR; return flt(sum(np.sin(p * k) / k ** 1.3 for k in range(1, 7)), "low", 1700) * env(d, .06, .25)
def toet(m, d, buig=0.): x = T(d); f = hz(m) * 2 ** (buig * x / d / 12) * (1 + .010 * np.sin(2 * np.pi * 5.5 * x)); p = 2 * np.pi * np.cumsum(f) / SR; return flt(sum(np.sin(p * k) / k for k in (1, 3, 5, 7)), "low", 1400) * env(d, .03, .10)     # fagot
def pauk(m, d=.9): x = T(d); return np.sin(2 * np.pi * np.cumsum(hz(m) * (1 + .25 * np.exp(-x * 30))) / SR) * np.exp(-x * 4.5)
# ---------------------------------------------------------------- plechtig begin, sluipende pizzicato en een onhandige fagot
for a, d, c in ((0, 2.7, [38, 45, 50, 57, 62, 65]), (2.7, 2.9, [34, 46, 53, 58, 62, 65]), (17.0, 2.0, [33, 45, 52, 57, 61, 64])): add(pad(c, d + .3, 900, 1500, .4, .6), a, .44, 0, .7)
for a, m, d in ((.15, 62, .5), (.7, 69, 1.1), (1.9, 67, .6), (2.85, 65, .6), (3.5, 62, 1.5)): add(hoorn(m, d), a, .08, -.3, .7)
PZ = [50, 57, 53, 57, 48, 55, 52, 55]
for k in range(24): add(pluck(PZ[k % 8], .20, 1500), 5.65 + k * .245, .21 if k % 2 == 0 else .13, -.4 + .8 * (k % 2), .3)
for a, m, d in ((5.65, 50, .18), (5.9, 53, .18), (6.14, 57, .22), (7.98, 56, .16), (8.15, 50, .45), (8.85, 53, .16), (9.1, 52, .16), (9.35, 51, .2)): add(toet(m, d), a, .10, .25, .3)
add(toet(57, .8, -9), 11.2, .15, .1, .4)
# ---------------------------------------------------------------- de heldenmuziek, die in elkaar zakt
H0 = 11.9; add(riser(.7), 11.35, .12, 0, .3); add(boom(1.6), H0, .6, 0, .3)
for a, d, c in ((H0, 1.3, [38, 50, 57, 62, 66, 69, 74]), (H0 + 1.3, 1.35, [43, 50, 59, 62, 67, 71, 74])): add(pad(c, d + .2, 1900, 3200, .03, .3), a, .80, 0, .8); add(pad([m + 12 for m in c[3:]], d + .2, 1600, 3000, .1, .3), a, .30, 0, .9)
for a, m, d in ((0, 62, .32), (.33, 69, .62), (.98, 67, .16), (1.15, 66, .16), (1.32, 74, 1.25)): add(hoorn(m, d + .1), H0 + a, .22, -.2, .8); add(hoorn(m - 12, d + .1), H0 + a, .15, .2, .8)
for k in range(5): add(pauk(38 if k % 2 == 0 else 43), H0 + k * .65, .42, 0, .5); add(whoosh(.5, .2, .09, 300, 2600), H0 + .25 + k * .65, .10, .3 * (-1) ** k, .1)
for k in range(8): add(puls(.05, 2500, 9000, 50), 14.5 + k * .055, .11, .5 - .1 * k, .05)                                      # meetlint schiet uit
add(bell(86, .5), 15.02, .10, .3, .4); add(toet(50, .5, -3), 15.3, .09, .2, .3)
for i in range(5): a = 15.95 + .165 * i + .32; add(pauk(45 - i * 2, .5), a, .34 + .05 * i, .5 - .25 * i, .2); add(puls(.3, 250, 3000, 14), a, .20 + .03 * i, .5 - .25 * i, .1)
add(boom(1.3), 16.95, .62, -.3, .15); add(puls(.6, 200, 4500, 8), 16.95, .36, -.3, .1)
# ---------------------------------------------------------------- uit elkaar, de handschoen, en de boom
add(bell(74, .3), 17.05, .12, 0, .2); add(toet(74, .25, 5), 17.05, .12, 0, .3)
for i in range(5): add(whoosh(.7, .18, .10, 300, 4200), 17.36 + .035 * i, .24, (-.9, .9, -.6, .6, 0)[i], .15)
for i in range(5):
    for k in range(6): add(puls(.07, 250, 1800, 40), 17.45 + .03 * i + k * .085, .11 * (1 - k / 7), (-.9, .9, -.6, .6, 0)[i], .1)
x = T(.55); add(np.sin(2 * np.pi * np.cumsum(900 - 700 * x / .55) / SR) * env(.55, .05, .1), 17.82, .06, -.2, .2); add(puls(.16, 200, 1500, 22), 18.38, .30, -.1, .1)
for a, b in zip((19., 19.92, 20.91, 21.61), (.92, .99, .70, .81)): add(whoosh(.22, .06, .035, 700, 6000), a - .05, .22, 0, .1); [add(pluck(m, .10, 2400), a + k * .115, .20, -.3 + .6 * (k % 2), .15) for k, m in enumerate([50, 62, 50, 62, 51, 63, 51, 63][:int(b / .115)])]
add(bell(62, .5), 22.42, .12, 0, .5); add(toet(50, .7, -2), 22.48, .14, .1, .5); [add(puls(.06, 300, 2200, 40), 22.9 + .14 * k, .05, .4, .1) for k in range(3)]                # stilte na de onthulling
add(bell(91, .5), 24.84, .14, .1, .4); add(bell(98, .7), 24.90, .12, .1, .5)                                                # tik
# ---------------------------------------------------------------- de pin landt en de beat begint
x = T(.33); add(np.sin(2 * np.pi * np.cumsum(1500 - 1000 * x / .33) / SR) * env(.33, .1, .02), 25.30, .08, 0, .3); T0 = 25.62; add(boom(2.2), T0, .72, 0, .4); add(puls(.5, 200, 5000, 9), T0, .34, 0, .2)
for i, m in enumerate((74, 78, 81, 85, 88)): add(bell(m, 1.2), T0 + .15 + .05 * i, .13, -.6 + .3 * i, .6)
B = 60 / 118; CH = [(38, [62, 66, 69, 74]), (45, [61, 64, 69, 73]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74])]; ME = [74, 78, 81, 86, 85, 81, 78, 81, 83, 86, 90, 86, 85, 81, 78, 74]; NB = 10
for k in range(NB):
    a = T0 + k * B; r, c = CH[k // 2 % 4]; add(kick(), a, .62, 0, .03); i = int(a * SR); m = int(.22 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .45 + .55 * np.linspace(0, 1, m))
    if k % 2: add(clap(), a, .25, 0, .3)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.03, .02, .08, .03)[j], .3 * (-1) ** j, .1)
    for j in range(2): add(pluck(ME[(k * 2 + j) % 16] - 12, .30, 3400), a + j * B / 2, .17, -.3 + .6 * j, .35, pump)
    for j in (0, 2, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .21, 0, .02, pump)
    if k % 2 == 0: add(pad(c + [r, r + 12], 2 * B + .04, 2000, 3200, .02, .1), a, .58, 0, .5, pump); add(hoorn(ME[k % 16], 2 * B), a, .08, -.2, .7)
for a, p in ((28.02, -.1), (28.12, .6), (28.22, .7), (28.32, .3), (28.40, -.4)): add(puls(.22, 150, 1600, 18), a, .34, p, .1)          # botsen in de knuffel
E_ = T0 + NB * B; add(pad([38, 50, 57, 62, 66, 69], .9, 1500, 700, .02, .6), E_, .36, 0, .7); x = T(.5); add(norm(flt(nz(.5), "band", [900, 5000]) * (1 - x / .5) * (1 + np.sin(2 * np.pi * (30 - 40 * x) * x))) * env(.5, .01, .1), E_ - .06, .10, 0, .2)
# ---------------------------------------------------------------- ik moet plassen, en het slot
add(toet(50, .30), 31.28, .10, 0, .3); add(toet(49, .30), 31.62, .10, 0, .3); add(boom(1.4), 32.58, .42, 0, .3); F = 32.95
add(pad([38, 45, 50, 57, 62, 66, 69, 74], D - F, 2300, 700, .04, 1.2), F, .70, 0, .7); [add(bell(m, 2.), F + .05 + i * B / 2, .14, -.4 + .26 * i, .9) for i, m in enumerate((74, 78, 81, 86))]
# ---------------------------------------------------------------- muziek zakt weg onder de stemmen; daarna de stemmen zelf
g = np.ones(len(dry)); tt = np.arange(len(g)) / SR
for w, a, b, _, tx in LIJN:
    if w == "verteller" or tx: g = np.minimum(g, 1 - .32 * np.clip(np.minimum((tt - a + .12) / .12, (b + .15 - tt) / .2), 0, 1))
for q in (dry, wet, pump): q *= g[:, None]
K_T, K_V = zip((0, 1.5), (2.7, 1.6), (5.5, 1.7), (5.7, 4.2), (11.1, 4.2), (11.5, 1.35), (14.4, 1.5), (14.6, 2.6), (15.8, 1.4), (18.9, 1.5), (19.1, 3.0), (22.35, 3.0), (22.6, 2.4), (25.2, 2.2), (25.6, 1.35), (30.7, 1.35), (31.2, 2.6), (32.5, 1.4), (36, 1.35)); kv = np.interp(tt, K_T, K_V)
for q in (dry, wet, pump): q *= kv[:, None]                 # sectie voor sectie op gelijke sterkte
if os.environ.get("KIJK"): print("muziek per seconde:", " ".join("%d:%.0f" % (k, 20 * np.log10(np.sqrt(np.mean((dry + pump)[k * SR:(k + 1) * SR] ** 2)) + 1e-9)) for k in range(35)))
METING = []
for n, (w, a, b, _, tx) in enumerate(LIJN):
    sr, x = wavfile.read(f"{sys.argv[1]}/{n:02d}-{w}.wav"); _, _, vol, pan = WIE[w]; rms = np.sqrt(np.mean(x ** 2)); x = x * (.125 if w == "verteller" else .11) / rms; x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .3 * np.tanh((np.abs(x) - .5) / .3)), x); i = int(a * SR); M_ = np.sqrt(np.mean((dry + pump)[i:i + len(x)] ** 2)) + 1e-9; v = .80 * vol * (1. if tx or w == "marmot" else .62); METING.append((w, a, tx, 20 * np.log10(np.sqrt(np.mean((x * v) ** 2)) / M_))); add(x, a, v, pan, .10 if w == "verteller" else .14)
if __name__ == "__main__":
    for q in METING: print("%-10s %6.2f %-40s stem %+5.1f dB boven muziek" % q)
    finish(sys.argv[2])
