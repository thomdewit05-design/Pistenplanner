#!/usr/bin/env python3
"""Geluid voor "It's an easy run" (tools/promo-easy.py): wind en ski's, stilte aan de rand, vallen, plof, terugspoelen, daarna een vrolijke beat.

  ~/bl/v/bin/python tools/promo-easy-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "20")
from promo_synth import *
D = 20.; t = T(D); n = len(t); rng = np.random.default_rng(4); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f)))
hsh = norm(flt(nz(D), "band", [900, 6000])); low = norm(flt(nz(D), "band", [90, 420])); ice_ = norm(flt(nz(D), "band", [2600, 9500])); wd_ = norm(flt(nz(D), "band", [180, 1100]))
v = np.interp(t, [0, 1.2, 2.4, 2.9, 5.0, 5.4, 6.2, 7.1, 7.3, 7.6, 8.8, 9., 10.8, 12.8, 15, 16.3, 20], [5, 4, 1.8, 0, 0, 3, 9, 11, 0, 0, 0, 10.5, 12.8, 13, 8.5, 12.5, 11]); grond = np.interp(t, [0, 5.1, 5.2, 6.12, 6.2, 7.2, 7.25, 8.8, 9.0, 20], [1, 1, 0, 0, 1, 1, 0, 0, 1, 1]); fade = np.clip((20 - t) / 1.2, 0, 1)
hoog = np.interp(t, [2.3, 3.2, 5.0, 5.2, 6.1, 7.2, 7.3], [0, .55, .55, 1.1, 1.5, .8, 0])                                                       # wind aan de rand en in de val
add(wd_ * ((v / 16) ** 2 + .30 * hoog) * slow(1.7) * fade, 0, .22, 0, .1); add(low * (v / 16) * grond * slow(9) * fade, 0, .16, 0, .02); add(hsh * (v / 14) * grond * slow(27) * fade, 0, .10, 0, .05)
u = np.interp(t, [8.8, 20], [0, 11.2]); s = 60 + 12.2 * u; bank = np.clip(-2.6 / 11.5 ** 2 * np.sin(s / 11.5 + .5) * v * v / 9.8, -.6, .6)
for sd in (-1, 1): m = np.clip(bank * sd, 0, 1) / .3 * (t > 8.85); add((hsh * .8 + ice_ * .4) * np.minimum(m, 1.2) ** 1.4 * slow(23) * fade, 0, .20, .45 * sd, .06)
puls = lambda d, lo, hi, k: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-T(d) * k)); whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
def breath(d=.8, w=.17): q = T(d); return norm(flt(nz(d), "band", [500, 3000]) * np.exp(-((q - .28) / w) ** 2))
add(whoosh(1.3, .4, .28, 300, 2400), .75, .24, -.1, .3); add(whoosh(.9, .5, .16, 1500, 8000), 2.25, .30, 0, .06)                                # vriend springt; zelf remmen
for a, g in ((3.0, .13), (3.75, .15), (4.5, .19)): add(breath(.8, .15), a, g, .03, .05)
add(whoosh(1.4, .95, .35, 250, 2600), 5.1, .40, 0, .15)
for a, g in ((6.13, .60), (6.62, .5), (6.93, .5)): add(boom(.7), a, g, 0, .05); add(puls(.4, 400, 5000, 11), a, .30, .2, .06)                 # bobbels
add(boom(1.5), 7.2, .80, 0, .08); add(puls(.9, 250, 5200, 6), 7.2, .62, 0, .08); add(puls(.5, 1800, 9000, 7), 7.34, .16, .3, .1)                       # plof in de sneeuw
# muziek: eerst een onschuldig deuntje dat stilvalt, na het terugspoelen dezelfde melodie als echte beat (112 bpm)
B = 60 / 112
def dk(a): i = int(a * SR); m = int(.24 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .4 + .6 * np.linspace(0, 1, m) ** 1.3)
MEL = [72, 76, 79, 76, 81, 79, 76, 74]
for i, m in enumerate(MEL): add(pluck(m, .30, 2600), .12 + i * B / 2, .20, -.3 + .6 * (i % 2), .3)
for i in range(4): add(bass((48, 45)[i // 2], B * .5), .12 + i * B, .17, 0, .02)
for a, m in ((3.4, 41), (4.2, 40)): add(pad([m, m + 12, m + 18], 1.5, 300, 700, .25, .5), a, .34, 0, .6)                                     # spanning
add(riser(1.0), 4.15, .10, 0, .2)
# terugspoelen: stijgende, haperende band
d = 1.18; q = T(d); f = 260 + 1900 * (q / d) ** 1.5 + 90 * np.sin(q * 2 * np.pi * 13); w = np.sin(2 * np.pi * np.cumsum(f) / SR); w = np.tanh(2.2 * w) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 21 * q))); add(norm(flt(w + .9 * nz(d), "band", [500, 5200])) * np.clip(q / .04, 0, 1) * np.clip((d - q) / .05, 0, 1), 7.62, .26, 0, .08)
add(puls(.12, 700, 6000, 30), 7.6, .40, 0, .02); add(puls(.12, 700, 6000, 30), 8.78, .45, 0, .02)
T0 = 8.8; CH = [(48, [60, 64, 67, 71]), (45, [60, 64, 67, 69]), (41, [60, 65, 69, 72]), (43, [59, 62, 67, 71])]; K = 16
add(boom(2.2), T0, .5, 0, .3)
for k in range(K):
    a = T0 + k * B; r, c = CH[k // 4 % 4]; add(kick(), a, .70, 0, .03); dk(a)
    if k % 2: add(clap(), a, .26, 0, .3)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.03, .02, .08, .03)[j], .3 * (-1) ** j, .1)
    for j in range(2): add(pluck(MEL[(k * 2 + j) % 8] + (0 if k // 4 % 2 == 0 else 0), .32, 3000 + 90 * k), a + j * B / 2, .20, -.3 + .6 * j, .35, pump)
    for j in (0, 2, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .24 if j else .16, 0, .02, pump)
    if k % 4 == 0: add(pad(c + [r, r + 12], 4 * B + .04, 1700 + 90 * k, 2700, .02, .1), a, .60, 0, .5, pump)
E = T0 + K * B; add(boom(3.), E, .5, 0, .5); add(pad([48, 55, 60, 64, 67, 71, 76], 20 - E, 2400, 700, .04, 1.6), E, .80, 0, .7)
for i, m in enumerate((72, 76, 79, 84)): add(bell(m, 2.2), E + .05 + i * B / 2, .15, -.5 + .33 * i, .9)
finish(sys.argv[1])
