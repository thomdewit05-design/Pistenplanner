#!/usr/bin/env python3
"""Geluid voor "Follow me!" (tools/promo-follow.py): vrolijk begin dat stilvalt, wind, een toon per lichtzuil, de vlag, dan de beat, de plof en het slot.
  ~/bl/v/bin/python tools/promo-follow-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "20")
from promo_synth import *
D = 20.; t = T(D); n = len(t); rng = np.random.default_rng(9); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f))); fade = np.clip(t / .05, 0, 1) * np.clip((D - t) / .7, 0, 1)
hsh = norm(flt(nz(D), "band", [900, 6000])); low = norm(flt(nz(D), "band", [90, 420])); ice_ = norm(flt(nz(D), "band", [2600, 9500])); wd_ = norm(flt(nz(D), "band", [180, 900]))
v = np.interp(t, [0, 2.6, 3.6, 5.5, 5.7, 10.4, 10.41, 11.4, 14., 15.6, 15.8, 20], [10.6, 12, 10.5, 0, 0, 0, 8.5, 11.2, 11, 0, 0, 0]); alleen = np.interp(t, [4.8, 6., 7.3, 8.2], [0, 1, 1, .15]); rem = np.interp(t, [3.6, 4.4, 5.4, 5.6, 14., 14.7, 15.5, 15.7], [0, .8, .9, 0, 0, .8, .9, 0])
add(wd_ * ((v / 16) ** 2 + .42 * alleen) * slow(1.7) * fade, 0, .22, 0, .1); add(low * (v / 16) * slow(9) * fade, 0, .15, 0, .02); add(hsh * (v / 14) * slow(13) * fade, 0, .10, 0, .03); add((hsh * .6 + ice_ * .6) * rem * slow(31) * fade, 0, .22, 0, .06)
puls = lambda d, lo, hi, k: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-T(d) * k)); whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
B = 60 / 112
def dk(a): i = int(a * SR); m = int(.24 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .4 + .6 * np.linspace(0, 1, m) ** 1.3)
# begin: vrolijk loopje, tot iedereen weg is
MEL = [67, 71, 74, 79, 76, 74, 71, 74]
for i in range(9): add(pluck(MEL[i % 8], .30, 2800), .05 + i * B / 2, .24, -.3 + .6 * (i % 2), .3); add(hat(.04), .05 + i * B / 2, .05, .2, .1)
for i in range(5): add(kick(), .05 + i * B, .42, 0, .03); add(bass((43, 43, 48, 48, 50)[i], B * .6), .05 + i * B, .20, 0, .02)
for a, p in ((3.0, .6), (3.75, -.7), (4.6, 0)): add(whoosh(.7, .3, .13, 900, 7000), a - .2, .30, p, .12)                   # drie kanten op
for i, m in enumerate((74, 71, 67, 62)): add(pluck(m, .4, 1900 - 250 * i), 3.0 + i * .6, .20 - .02 * i, .5 * (-1) ** i, .45)       # loopje raakt de weg kwijt
add(bell(86, 1.2), 6.45, .035, .5, .9)                                                                                      # eenzaam
# vier lichtzuilen
add(riser(.9), 6.62, .13, 0, .2)
for a, m, p in ((7.50, 67, .15), (8.04, 71, .5), (8.57, 74, -.5), (9.11, 79, -.1)): add(whoosh(.5, .16, .10, 500, 6000), a - .12, .24, p, .2); add(bell(m, 2.), a, .24, p, .7); add(bell(m + 12, 1.4), a + .02, .09, p, .7); add(boom(1.2), a, .30, 0, .1); add(pad([m - 12, m - 5, m], 2.4, 900, 2200, .05, 1.), a, .20, p, .5)
add(riser(.75), 9.65, .16, 0, .2); add(whoosh(.7, .5, .14, 800, 8000), 10.0, .30, 0, .1)
# deel twee: beat; de vlag landt op 10,88
T0 = 10.4; CH = [(43, [59, 62, 67, 71]), (40, [59, 64, 67, 71]), (48, [60, 64, 67, 72]), (50, [57, 62, 66, 69])]; K = 9
add(boom(2.), T0, .40, 0, .3); add(boom(1.), 10.88, .45, 0, .1); add(puls(.4, 300, 4000, 12), 10.88, .34, 0, .1); add(bell(83, 1.6), 10.98, .16, 0, .7)
for k in range(K):
    a = T0 + k * B; r, c = CH[k // 2 % 4]; add(kick(), a, .70, 0, .03); dk(a)
    if k % 2: add(clap(), a, .26, 0, .3)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.03, .02, .08, .03)[j], .3 * (-1) ** j, .1)
    for j in range(2): add(pluck(MEL[(k * 2 + j) % 8], .32, 3000 + 90 * k), a + j * B / 2, .20, -.3 + .6 * j, .35, pump)
    for j in (0, 2, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .24 if j else .16, 0, .02, pump)
    if k % 2 == 0: add(pad(c + [r, r + 12], 2 * B + .04, 1700 + 90 * k, 2700, .02, .1), a, .55, 0, .5, pump)
# de rode komt eraan en ploft
TP = 16.02; add(whoosh(1.2, .75, .20, 300, 5200), TP - 1.30, .42, .5, .1); add(whoosh(.35, .15, .07, 1200, 8000), TP - .38, .25, .1, .1)
add(boom(1.5), TP, .80, 0, .08); add(puls(.9, 250, 5200, 6), TP, .62, 0, .08); add(puls(.6, 1800, 9000, 6), TP + .12, .18, .2, .1)
E = TP + .48; add(boom(3.), E, .42, 0, .5); add(pad([43, 50, 55, 59, 62, 67, 71, 74], 20 - E, 2300, 700, .04, 1.6), E, .78, 0, .7)
for i, m in enumerate((67, 71, 74, 79, 83)): add(bell(m, 2.2), E + .05 + i * B / 2, .15, -.5 + .25 * i, .9)
finish(sys.argv[1])
