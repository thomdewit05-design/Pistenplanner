#!/usr/bin/env python3
"""Muziek en geluid voor "Unfold" (tools/promo-unfold.py). 120 bpm; elke vouw valt op een tel.

  ~/bl/v/bin/python tools/promo-unfold-music.py <uit.wav>

Verloop: papier en wind (0) / losgerukt (2,42) / vliegen (3) / landt (5) / vouwen (5,5 6 6,5) / goud veegt eroverheen (6,85) / pistes (7,72) / gouden lijn (8,75) / afdaling (10,5) / sprong, alles zweeft (13,6) / landing (16) / berg (18,5).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "24")
from promo_synth import *
B = .5; CH = [(43, [59, 62, 67, 71]), (38, [57, 62, 66, 69]), (40, [55, 59, 64, 67]), (36, [55, 60, 64, 71])]      # G D Em C
def dk(t): i = int(t * SR); m = int(.26 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .25 + .75 * np.linspace(0, 1, m) ** 1.3)
def rustle(d=.5, n=26, hi=9000):                            # papier: losse knisperingen op een zachte ruis
    x = flt(nz(d), "band", [1800, hi]) * .10; k = int(.012 * SR)
    for i in rng.integers(0, len(x) - k, n): x[i:i + k] += flt(rng.standard_normal(k), "high", 1500) * np.exp(-np.linspace(0, 7, k)) * rng.uniform(.2, 1)
    return norm(x) * env(d, .02, min(.2, d / 2))
def snap(): t = T(.28); return norm(flt(nz(.28), "band", [700, 8000]) * np.exp(-t * 42) + .9 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 34) + .5 * rustle(.28, 9) * np.exp(-t * 9))
def rip(): t = T(.42); return norm(flt(nz(.42), "band", [1200, 9000]) * np.exp(-((t - .10) / .11) ** 2) * (1 + .8 * np.sign(np.sin(2 * np.pi * 95 * t))))
def flap(d, r0, r1): t = T(d); f = np.linspace(r0, r1, len(t)); p = np.cumsum(f) / SR; return norm(flt(nz(d), "band", [300, 3800]) * np.clip(np.sin(2 * np.pi * p), 0, 1) ** 3) * env(d, .08, .1)
def low(x, f): return np.stack([flt(x[:, c], "low", f) for c in range(2)], 1) if x.ndim == 2 else flt(x, "low", f)
# de top: papier, wind die aanwakkert
add(boom(1.6), 0, .30, 0, .5); add(rustle(.9, 40), 0, .24, -.1, .1); add(pad([43, 55, 62, 66, 67], 2.6, 500, 1500, .05, .3), 0, .62, 0, .5); add(rustle(.5, 14), .95, .13, .2, .1)
w = np.linspace(.15, 1, int(2.7 * SR)) ** 2; add(wind(2.7, 250, 1500, 2.) * w * env(2.7, .3, .25), 0, .22, 0, .2); add(flap(1.45, 7, 17) * np.linspace(.2, 1, int(1.45 * SR)), 1.0, .22, .1, .1); add(riser(1.3), 1.12, .26, 0, .3)
for i, (a, m) in enumerate(((.12, 74), (.62, 71), (1.12, 78), (1.62, 74))): add(pluck(m, .7, 2200), a, .13, .3 * (-1) ** i, .8)
# losgerukt, en vliegen
add(rip(), 2.40, .52, .15, .25); add(boom(2.), 2.44, .5, 0, .5); add(norm(flt(nz(1.1), "band", [400, 3200]) * np.exp(-((T(1.1) - .35) / .22) ** 2)), 2.35, .22, .4, .3)
add(pad([48, 55, 60, 64, 67, 71], 2.1, 900, 2600, .1, .25), 2.95, .8, 0, .6); add(wind(2.2, 300, 1400) * env(2.2, .2, .4), 2.9, .09, 0, .3); add(flap(1.9, 9, 5) * np.linspace(1, .35, int(1.9 * SR)), 3.0, .13, -.3, .3)
for i, m in enumerate((67, 71, 74, 79, 83, 79, 86, 83, 91, 86)): add(pluck(m, .5, 2600 + 200 * i), 3.0 + i * .19, .11, .7 * np.sin(i * 1.7), .8)
# landt: plof in de sneeuw
add(boom(1.6), 5.0, .62, 0, .4); add(norm(flt(nz(.9), "low", 2600) * np.exp(-T(.9) * 7)), 5.0, .30, 0, .3); add(rustle(.35, 20), 5.0, .20, 0, .2)
# drie vouwen, elke tel eentje, steeds hoger
for i, a in enumerate((5.5, 6.0, 6.5)):
    add(kick(), a, .85, 0, .05); add(snap(), a, .62, (-.3, .3, 0)[i], .25); add(rustle(.3, 14), a + .06, .20, (.3, -.3, 0)[i], .2); add(clap(), a, .16 + .05 * i, 0, .5); r, c = CH[(1, 2, 3)[i]]; add(pad(c + [r, r + 12, c[1] + 12], .46, 2200 + 900 * i, 1200, .005, .12), a, 1.0, 0, .4); add(bass(r, .42), a, .34)
    for j, m in enumerate(c): add(bell(m + 12, 1.2), a + .02 * j, .06, .5 * (-1) ** j, .7)
# de gouden rand
add(riser(1.5)[::-1], 6.85, .18, 0, .6); add(norm(flt(nz(1.3), "band", [2500, 11000]) * np.sin(np.pi * T(1.3) / 1.3) ** 2), 6.85, .14, 0, .5); add(boom(2.6), 6.98, .55, 0, .5)
for i in range(16): add(bell(79 + [0, 4, 7, 11, 12, 16, 19, 23][i % 8] - (12 if i < 8 else 0), 1.1), 6.88 + i * .07, .05, .8 * np.sin(i * 2.1), .9)
add(pad([43, 50, 59, 62, 66, 67, 74], 1.85, 700, 3400, .15, .2), 6.95, .95, 0, .5)
for i, a in enumerate((7.72, 7.80, 7.88, 7.98, 8.06, 8.14, 8.24, 8.30)): add(pluck((67, 71, 74, 78, 79, 83, 86, 90)[i], .4, 4200), a, .15, .6 * (-1) ** i, .6); add(tick := bell(98, .3), a, .03, .6 * (-1) ** i, .4)
# de gouden lijn: aanloop naar de duik
add(pad([48, 55, 60, 64, 67, 71, 74], 1.85, 500, 5200, .1, .1), 8.72, .95, 0, .4); add(riser(1.75), 8.75, .42, 0, .3)
for k in range(14): a = 8.75 + k * .125; add(kick() if k % 4 == 0 and k < 12 else hat(.04), a, .6 if k % 4 == 0 and k < 12 else .08, .2 * (-1) ** k, .05); add(pluck(67 + [0, 4, 7, 12][k % 4] + 12 * (k // 8), .3, 1500 + 400 * k), a, .13, .5 * (-1) ** k, .4)
# de afdaling, met een zwevend stuk tijdens de sprong
def groove(t0, n, k0, g=1.):
    for k in range(n):
        t = t0 + k * B; r, c = CH[(k + k0) // 4 % 4]; add(kick(), t, .86, 0, .04); dk(t)
        if k % 2: add(clap(), t, .36, 0, .4)
        for j in range(4): add(hat(.05 if j == 2 else .03), t + j * B / 4, (.05, .035, .10, .045)[j], .3 * (-1) ** j, .1); add(bass(r, B / 4 * .85), t + j * B / 4, .32 if j else .18, 0, .02, pump); add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6] + 12, .3, 5200), t + j * B / 4, .17, .6 * (-1) ** (k + j), .45, pump)
        if k % 2 == 0: add(pad(c + [r + 12, c[1] + 12], 2 * B + .04, 2800, 5600, .02, .06), t, 1.0 * g, 0, .4, pump)
add(boom(3.), 10.5, .8, 0, .5); groove(10.5, 6, 0)
for i, m in enumerate((83, 86, 91, 90, 86, 83)): add(bell(m, 1.8), 10.5 + i * B, .15, .4 * (-1) ** i, .8)
for a, p in ((10.75, .6), (12.1, -.6), (16.75, .6)): add(bell(86, 1.), a, .07, p, .6); add(bell(91, 1.), a + .09, .07, p, .6)
for i, a in enumerate((10.7, 11.6, 12.4, 13.0, 16.5, 17.4)): add(carve(.95), a, .13, .5 * (-1) ** i, .2)
add(norm(flt(nz(1.4), "band", [250, 2600]) * np.exp(-((T(1.4) - .45) / .28) ** 2)), 13.2, .26, 0, .4); add(pad([48, 60, 64, 67, 71, 74, 79], 2.7, 3200, 900, .03, .5), 13.52, .95, 0, .7); add(wind(2.6, 200, 900) * env(2.6, .4, .5), 13.5, .09, 0, .4); add(flap(2.0, 4.5, 3.2), 13.9, .13, .3, .4)
for i, m in enumerate((91, 86, 83, 79, 86, 83, 79, 74)): add(bell(m, 2.2), 13.62 + i * .27, .12, .6 * (-1) ** i, .9)
for a in (13.7, 14.6, 15.4): add(low(kick(), 200), a, .42, 0, .3)
add(riser(.9), 15.1, .28, 0, .3)
add(boom(2.6), 16.0, .85, 0, .4); add(norm(flt(nz(.8), "band", [500, 7000]) * np.exp(-T(.8) * 7)), 16.0, .30, 0, .3); groove(16.0, 5, 8)
for i, m in enumerate((86, 90, 91, 95, 98)): add(bell(m, 1.8), 16.0 + i * B, .14, .4 * (-1) ** i, .8)
# de berg in het ochtendlicht
add(boom(3.2), 18.5, .75, 0, .5); add(pad([43, 55, 59, 62, 66, 67, 74], 5.5, 2600, 1500, .02, 2.2), 18.48, 1.0, 0, .6)
for i, (a, m) in enumerate(((18.9, 79), (19.3, 83), (19.7, 86), (21.05, 91), (21.3, 86), (21.6, 90), (22.1, 95), (22.6, 91))): add(bell(m, 2.6), a, .18, .5 * (-1) ** i, .9)
for i in range(8): add(pluck([67, 71, 74, 78][i % 4] + 12, .5, 2200), 18.5 + i * B / 2, .09, .5 * (-1) ** i, .7)
finish(sys.argv[1])
