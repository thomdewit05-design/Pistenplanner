#!/usr/bin/env python3
"""Muziek en geluid voor "Last lift" (tools/promo-lastlift.py): een tikkende klok die een steeds snellere beat wordt.

  DUR=24.8 ~/bl/v/bin/python tools/promo-lastlift-music.py <uit.wav>

Verloop: klok (0) / liften vallen uit (2,2) / route (5,3) / race (7,8), brug (12,0), tunnel (13,7), eindsprint (15,4) / je zit (18,62), lampen uit (19,12) / stil omhoog (19,6).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "24.8")
from promo_synth import *
def tick(hi=1): t = T(.09); return (np.sin(2 * np.pi * (2350 if hi else 1750) * t) * np.exp(-t * 95) + .6 * flt(nz(.09), "band", [2500, 9000]) * np.exp(-t * 190))
def thud(): t = T(1.3); return np.tanh(1.5 * np.sin(2 * np.pi * (42 * t + 5 * (1 - np.exp(-t * 16)))) * np.exp(-t * 4.2)) + .5 * norm(flt(nz(1.3), "band", [300, 1800])) * np.exp(-t * 26)
def off(): t = T(.5); return np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t * 5)) / SR) * np.exp(-t * 7) * .5 + flt(nz(.5), "band", [1500, 6000]) * np.exp(-t * 60) * .4
R0 = 7.8; TRI = {"Dm": (38, [50, 57, 62, 65]), "Bb": (34, [50, 58, 62, 65]), "Gm": (31, [50, 55, 58, 62]), "A": (33, [49, 57, 61, 64]), "F": (41, [53, 57, 60, 65])}
# klok op de top, wind
for i in range(15): add(tick(i % 2 == 0), i * .5 + .02, .30 if i < 5 else .20, .15 * (-1) ** i, .35)
add(wind(8., 200, 1000) * env(8., .3, 1.), 0, .075, 0, .3); add(pad([38, 45, 50, 53], 5.4, 200, 700, .8, .4), 0, .42, 0, .5)
# de liften vallen uit
for i, a in enumerate((.75, 1.05, 1.33, 1.59, 1.83, 2.05)): add(thud(), 2.2 + a, .52 + .03 * i, 0, .5); add(off(), 2.2 + a, .16, (-.6, .6, -.2, .3, .7, -.5)[i], .6); add(bell(74 - 2 * i, 1.0), 2.2 + a, .07, 0, .8)
add(bell(81, 2.2), 4.5, .20, .1, .9); add(bell(86, 2.0), 4.62, .10, -.2, .9)
# de route
seq = [62, 65, 69, 70, 69, 74, 77, 74, 77, 81, 82, 81, 84, 86]
for i, m in enumerate(seq): add(pluck(m, .4, 1200 + 300 * i), 5.35 + i * .17, .13 + .009 * i, .5 * np.sin(i * 1.9), .55)
add(pad([34, 46, 58, 62, 65], 2.5, 300, 4200, .2, .05), 5.3, .6, 0, .4); add(riser(2.2), 5.6, .22, 0, .3)
# de race: de slag wordt korter
bt, x, k = [], R0, 0
while x < 18.45: bt.append(x); x += .400 - .085 * min(1, (x - R0) / 9.5)
CH = ["Dm", "Dm", "Bb", "Gm", "Dm", "F", "Bb", "A"]; add(boom(2.4), R0, .62, 0, .3)
for k, t in enumerate(bt):
    B = (bt[k + 1] if k + 1 < len(bt) else 18.5) - t; r, tri = TRI[CH[k // 4 % 8]]; q = k % 4; tun = 13.70 < t < 15.30; br = 11.95 < t < 12.80; fin = t > 15.30
    add(tick(q == 0), t, .17 + .06 * fin, .2, .15)
    if fin: add(tick(0), t + B / 2, .13, -.2, .15)
    if not tun and not br and (q in (0, 2) or fin or q == 3 and t > 11): add(kick(), t, .82 if q in (0, 2) else .6, 0, .03); i = int(t * SR); m = int(.24 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .22 + .78 * np.linspace(0, 1, m) ** 1.3)
    if q in (1, 3) and not tun: add(clap(), t, .26 + .10 * fin, 0, .35)
    if not tun: [add(hat(.05 if j == 2 else .03), t + j * B / 4, (.05, .035, .085, .045)[j], .3 * (-1) ** j, .1) for j in range(4)]
    for j in range(4): add(bass(r, B / 4 * .85), t + j * B / 4, (.16 if tun else .27) if j else .18, 0, .02, pump)
    for j in range(4): m = (tri + [tri[1] + 12, tri[2] + 12])[(k * 4 + j) * 5 % 6] + 12; add(pluck(m, .28, 1000 if tun else 2200 + 2600 * fin + 700 * np.sin(k * .5)), t + j * B / 4, .13, .6 * (-1) ** (k + j), 1.2 if tun else .4, pump)
    if q == 0: d = min(4 * B, 18.5 - t); add(pad(tri + [r + 12], d + .02, 500 if tun else 1300, 900 if tun else 3000 + 1500 * fin, .02, .06), t, .8, 0, .3, pump)
for i in range(9): a = 13.78 + i * .183; w = T(.26); add(norm(flt(nz(.26), "band", [250, 1500])) * np.exp(-((w - .1) / .05) ** 2), a - .1, .17, .7 * (-1) ** i, .8)      # lichtringen die voorbijflitsen
for i in range(26): w = T(.08); add((np.sin(2 * np.pi * (150 + 40 * (i % 3)) * w) + .5 * flt(nz(.08), "band", [300, 2500])) * np.exp(-w * 60), 12.0 + i * .032, .16, .3 * (-1) ** i, .25)      # planken van de brug
add(riser(.9), 12.9, .13); add(riser(1.5), 13.85, .20, 0, .3); add(boom(2.), 15.37, .75, 0, .3)
for i, a in enumerate((8.2, 9.2, 10.1, 11.1, 13.2, 15.7, 16.5)): add(carve(.85), a - .3, .095, .5 * (-1) ** i, .15)
for a, p in ((9.75, .8), (10.9, -.8), (11.25, .8), (16.5, -.8)): w = T(.6); add(norm(flt(nz(.6), "band", [200, 1800])) * np.exp(-((w - .3) / .11) ** 2), a - .3, .16, p, .2)      # langs de andere skiërs
add(wind(9., 250, 1500, 2) * env(9., .3, .3), 7.9, .045, 0, .1)
# remmen, zitten, lampen uit
w = T(1.15); add(norm(flt(nz(1.15), "band", [900, 6500]) * np.exp(-((w - .45) / .28) ** 2)), 17.45, .30, .1, .25); add(thud(), 18.62, .85, 0, .4); add(bell(74, 2.6), 18.64, .20, 0, .9)
add(norm(np.sin(2 * np.pi * 310 * T(.3)) * np.exp(-T(.3) * 18) + flt(nz(.3), "band", [1200, 5000]) * np.exp(-T(.3) * 45)), 18.85, .10, .2, .4); add(thud(), 19.12, .55, 0, .6); add(off(), 19.12, .15, 0, .6)
# stil omhoog
add(wind(5.2, 160, 700) * env(5.2, .8, 1.4), 19.5, .055, 0, .3); add(pad([38, 50, 57, 62, 66, 69], 5.1, 500, 2300, .9, 1.9), 19.6, .75, 0, .6)
for i, (a, m) in enumerate(((20.35, 74), (20.72, 78), (21.1, 81), (21.85, 86), (22.1, 81), (22.6, 90), (23.2, 86))): add(bell(m, 2.6), a, .19, .5 * (-1) ** i, .9)
add(boom(3.), 22.05, .34, 0, .4)
finish(sys.argv[1])
