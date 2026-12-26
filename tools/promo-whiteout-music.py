#!/usr/bin/env python3
"""Muziek en geluid voor "Whiteout" (tools/promo-whiteout.py).

  ~/bl/v/bin/python tools/promo-whiteout-music.py <uit.wav>

Verloop: lekker skiën (0) / de muur, alles wordt dof (2,9) / stilstaan: adem en hartslag (5,3) / tik op de pols (7,72) / de lijn (8,05) / puls die groeit (9,4) / onder de wolken uit (16,1) / wolkenzee (19,4).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "24.8")
from promo_synth import *
B = .5; CH = [(38, [57, 62, 66, 69]), (35, [54, 59, 62, 66]), (43, [55, 59, 62, 69]), (45, [57, 61, 64, 69])]
def dk(t): i = int(t * SR); m = int(.26 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .25 + .75 * np.linspace(0, 1, m) ** 1.3)
def low(x, f): return np.stack([flt(x[:, c], "low", f) for c in range(2)], 1) if x.ndim == 2 else flt(x, "low", f)
def thump(g=1.): t = T(.5); return np.sin(2 * np.pi * (44 * t + 3 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11)
def puff(d, a, lo, hi): t = T(d); return norm(flt(nz(d), "band", [lo, hi])) * np.sin(np.pi * np.clip(t / d, 0, 1) ** a) ** 2
def tap(): t = T(.12); return np.sin(2 * np.pi * 175 * t) * np.exp(-t * 40) + .5 * np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 130)
# lekker skiën: licht en open, tot de muur er is
for k in range(6):
    t = k * B; add(kick(), t, .72, 0, .04); dk(t); r, c = CH[k // 4]
    if k % 2: add(clap(), t, .22, 0, .35)
    for j in range(4): add(hat(.05 if j == 2 else .03), t + j * B / 4, (.05, .03, .08, .04)[j], .3 * (-1) ** j, .1); add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6] + 12, .3, 3600), t + j * B / 4, .13, .6 * (-1) ** (k + j), .4, pump); add(bass(r, B / 4 * .85), t + j * B / 4, .26 if j else .15, 0, .02, pump)
add(pad([38, 57, 62, 66, 69], 2.1, 900, 3000, .05, .15), 0, .8, 0, .3, pump); add(pad([35, 54, 59, 62, 66], 1.3, 2800, 300, .05, .6), 2.0, .8, 0, .4, pump)
for a in (.35, 1.25, 2.1, 3.4, 4.2): add(carve(1.0), a, .10, .4 * (-1) ** int(a * 3), .15)
# de muur: ruisen dat aanzwelt, muziek zakt weg
add(norm(flt(nz(4.2), "band", [60, 700]) * np.exp(-((T(4.2) - 1.7) / .95) ** 2)), 1.4, .42, 0, .4); add(boom(3.), 3.02, .62, 0, .5); add(low(pad([26, 38, 45, 50, 53], 3.4, 700, 160, .1, 1.6), 900), 3.0, .8, 0, .6)
for k in range(4): add(low(kick(), 180), 3.0 + k * (.52 + .03 * k), .55 - .11 * k, 0, .3)
w = T(1.2); add(norm(flt(nz(1.2), "band", [700, 5200]) * np.exp(-((w - .5) / .3) ** 2)), 4.35, .17, .1, .2)
# stil: wind, adem, hart
add(wind(6., 180, 620) * env(6., 1.2, 1.4), 4.0, .055, 0, .3)
add(puff(.55, .9, 900, 3800), 5.0, .045, 0, .1); add(puff(1.15, .55, 350, 1900), 5.55, .115, .05, .12); add(puff(.5, .9, 900, 3800), 6.25, .04, 0, .1); add(puff(1.1, .55, 350, 1900), 6.75, .115, -.05, .12)
for a in (5.35, 6.2, 7.05): add(thump(), a, .50, 0, .05); add(thump(), a + .20, .30, 0, .05)
# tik op de pols, en de lijn schiet weg
add(tap(), 7.72, .55, -.35, .15); add(tap(), 8.0, .60, -.35, .15); add(bell(81, 2.), 8.02, .20, -.2, .9); add(bell(86, 2.4), 8.14, .22, .2, .9)
add(riser(.5)[::-1] * .8, 8.06, .22, 0, .5); add(boom(2.6), 8.06, .52, 0, .4)
for i, m in enumerate((62, 66, 69, 74, 78, 81, 86, 90)): add(pluck(m, .5, 1800 + 300 * i), 8.1 + i * .085, .13, .5 * np.sin(i * 2.), .7)
add(pad([38, 50, 57, 62, 66], 2.0, 260, 1100, .1, .7), 8.05, .75, 0, .5)
# door de mist: puls die stap voor stap groeit
S0 = 9.15; n = int((16.15 - S0) / B)
for k in range(n):
    t = S0 + k * B; u = k / n; r, c = CH[k // 4 % 4]; add(low(kick(), 300 + 5000 * u ** 2), t, .60 + .15 * u, 0, .06); dk(t)
    if k >= 6 and k % 2: add(low(clap(), 1500 + 6000 * u), t, .20, 0, .4)
    for j in range(4): add(bass(r, B / 4 * .85), t + j * B / 4, (.12 + .14 * u) * (1 if j else .7), 0, .02, pump); add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6] + 12, .32, 700 + 3200 * u ** 1.4), t + j * B / 4, .12, .6 * (-1) ** (k + j), .7, pump)
    if u > .35: [add(hat(.03), t + j * B / 4, .05 * u, .3 * (-1) ** j, .1) for j in range(4)]
    if k % 4 == 0: d = min(4 * B, 16.15 - t); add(pad(c + [r + 12], d + .05, 300 + 900 * u, 500 + 2200 * u, .05, .1), t, .72, 0, .4, pump)
for a, p in ((9.55, -.6), (11.2, .6), (13.2, -.6)): add(tap(), a, .30, p, .2); add(tap(), a + .16, .32, p, .2); add(bell(86, 1.2), a, .08, p, .8)
for i, a in enumerate((10.1, 12.2, 14.1, 15.2)): add(carve(.95), a, .10, .5 * (-1) ** i, .2)
w = T(.7); add(norm(flt(nz(.7), "band", [200, 1800]) * np.exp(-((w - .35) / .13) ** 2)), 12.25, .16, .7, .3); add(riser(2.2), 13.95, .27, 0, .3)
# onder de wolken uit
add(boom(3.4), 16.15, .95, 0, .5)
for k in range(7):
    t = 16.15 + k * B; r, c = CH[k // 2 % 4]; add(kick(), t, .82, 0, .04); dk(t)
    if k % 2: add(clap(), t, .32, 0, .4)
    if t > 19.2: continue
    for j in range(4): add(hat(.05 if j == 2 else .03), t + j * B / 4, (.05, .035, .09, .045)[j], .3 * (-1) ** j, .1); add(bass(r, B / 4 * .85), t + j * B / 4, .30 if j else .18, 0, .02, pump); add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6] + 12, .3, 5200), t + j * B / 4, .16, .6 * (-1) ** (k + j), .5, pump)
    if k % 2 == 0: add(pad(c + [r + 12, c[1] + 12], 2 * B + .04, 2600, 5200, .02, .06), t, .95, 0, .4, pump)
for i, m in enumerate((78, 81, 86, 85, 81, 78)): add(bell(m, 1.8), 16.15 + i * .5, .17, .4 * (-1) ** i, .8)
# wolkenzee
add(boom(3.2), 19.42, .55, 0, .5); add(pad([38, 50, 57, 62, 66, 69], 5.3, 1600, 2800, .05, 2.2), 19.4, .85, 0, .6); add(wind(5.3, 160, 700) * env(5.3, .6, 1.6), 19.4, .04, 0, .3)
for i, (a, m) in enumerate(((19.95, 74), (20.35, 78), (20.75, 81), (22.0, 86), (22.3, 81), (22.75, 90), (23.3, 86))): add(bell(m, 2.6), a, .19, .5 * (-1) ** i, .9)
finish(sys.argv[1])
