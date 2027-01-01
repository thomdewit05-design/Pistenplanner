#!/usr/bin/env python3
"""Muziek en geluid voor "Where is everyone?" (tools/promo-friends.py). 120 bpm; elke vriend heeft een eigen toon, samen zijn ze een akkoord.

  ~/bl/v/bin/python tools/promo-friends-music.py <uit.wav>

Verloop: alleen op de top (0) / opstijgen (3) / bundels (4 4,5 5) / vlag (8) / routes (8,25) / duik (9,6) / afdaling (10,5) / vrienden erbij (12 13 14) / sprong (15,45) / landing (17) / hut (18,5) / stokken tegen elkaar (20) / slotkaart (21,7).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "24")
from promo_synth import *
B = .5; CH = [(41, [57, 60, 65, 69]), (36, [55, 60, 64, 67]), (38, [57, 62, 65, 69]), (34, [58, 62, 65, 70])]      # F C Dm Bes
F_ = (77, 81, 84); PAN = (-.6, .6, 0.)                       # de tonen van Emma, Luca en Sam
def dk(t): i = int(t * SR); m = int(.26 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .25 + .75 * np.linspace(0, 1, m) ** 1.3)
def whoosh(d, c, w, lo=350, hi=3200): return norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
def shoot(m, d=1.5): t = T(d); f = hz(m) * (1 + 1.2 * np.exp(-t * 14)); return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + .35 * np.sin(4 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) + .22 * flt(nz(d), "high", 3000) * np.exp(-t * 9))
def tock(): t = T(.35); return norm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1240, 30), (2110, 38), (3470, 52), (420, 34))) + .5 * flt(nz(.35), "high", 2500) * np.exp(-t * 120))
def call(a, g=.12): [add(bell(m, 1.6), a + i * .12, g, PAN[i], .8) for i, m in enumerate(F_)]
# alleen: wind, één toon die geen antwoord krijgt
add(boom(1.8), 0, .34, 0, .5); add(wind(3.3, 220, 1300) * env(3.3, .1, .6), 0, .16, 0, .3); add(pad([41, 53, 60, 65], 3.2, 380, 900, .05, .5), 0, .60, 0, .6)
for a, g in ((.12, .20), (.62, .09), (1.12, .045)): add(bell(72, 2.2), a, g, .5 * (-1) ** int(a * 4), .95)
for a, g in ((1.50, .17), (2.0, .075)): add(bell(69, 2.2), a, g, -.4, .95)
add(whoosh(.9, .35, .16), .15, .07, -.5, .2); add(whoosh(1.1, .5, .2), 1.05, .08, .5, .2); add(riser(1.1), 1.95, .26, 0, .3)
# opstijgen, en op elke tel een vriend
add(whoosh(1.9, .5, .4, 250, 2600), 2.8, .24, 0, .5); add(boom(2.2), 3.0, .52, 0, .5); add(pad([41, 53, 57, 60, 65, 72], 2.1, 600, 2400, .1, .2), 2.95, .75, 0, .6)
for i, a in enumerate((4.0, 4.5, 5.0)):
    add(kick(), a, .85, 0, .05); add(boom(1.2), a, .25, 0, .4); add(shoot(F_[i]), a, .34, PAN[i], .6); add(bell(F_[i] + 12, 2.0), a + .02, .12, PAN[i], .9); add(clap(), a, .14 + .05 * i, 0, .5)
    r, c = CH[(0, 1, 0)[i]]; add(pad(c + [r, r + 12, c[1] + 12], .46 if i < 2 else 3.0, 1800 + 900 * i, 1500, .005, .12 if i < 2 else 1.), a, .85, 0, .4); add(bass(r, .42), a, .32)
for k in range(8): a = 5.5 + k * B / 2; add(hat(.04), a, .07, .3 * (-1) ** k, .1); add(pluck([65, 69, 72, 77][k % 4] + 12, .4, 2400), a, .11, .5 * (-1) ** k, .6)
for a in (5.5, 6.0, 6.5, 7.0): add(kick(), a, .55, 0, .04)
call(5.75, .10); add(riser(.8)[: int(.72 * SR)], 7.25, .24, 0, .3); add(whoosh(.6, .4, .12, 800, 6000), 7.55, .16, -.2, .2)
# de vlag landt; vier lijnen lopen ernaartoe
add(kick(), 8.0, .95, 0, .05); add(boom(2.4), 8.0, .72, 0, .5); add(clap(), 8.0, .30, 0, .5); add(norm(flt(nz(.8), "low", 2600) * np.exp(-T(.8) * 8)), 8.0, .28, 0, .3); add(pad([41, 53, 60, 65, 69, 72, 77], 1.7, 3200, 1500, .005, .3), 8.0, .9, 0, .5); call(8.02, .13); add(bell(89, 2.4), 8.40, .13, 0, .9)
for k in range(12): a = 8.25 + k * .11; add(pluck((60, 65, 69, 72)[k % 4] + 12 * (k // 4), .3, 1800 + 350 * k), a, .13, (-.6, .6, .2, -.2)[k % 4], .5)
add(pad([46, 58, 62, 65, 70, 74], 1.0, 700, 5200, .1, .08), 9.55, .9, 0, .4); add(riser(1.0), 9.5, .40, 0, .3)
for k in range(8): add(hat(.04), 9.5 + k * .125, .06 + .008 * k, .2 * (-1) ** k, .05)
# de afdaling: begint kaal, met elke vriend wordt de muziek voller
def groove(t0, n, k0, full):
    for k in range(n):
        t = t0 + k * B; r, c = CH[(k + k0) // 4 % 4]; l = full(t); add(kick(), t, .86, 0, .04); dk(t)
        if k % 2: add(clap(), t, .24 + .04 * l, 0, .4)
        for j in range(4):
            add(bass(r, B / 4 * .85), t + j * B / 4, .32 if j else .18, 0, .02, pump); add(hat(.05 if j == 2 else .03), t + j * B / 4, (.05, .035, .10, .045)[j] * (.6 + .14 * l), .3 * (-1) ** j, .1)
            if l > 0: add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6] + 12, .3, 3200 + 900 * l), t + j * B / 4, .07 + .035 * l, .6 * (-1) ** (k + j), .45, pump)
        if k % 2 == 0: add(pad(c + [r + 12] + ([c[1] + 12] if l > 1 else []) + ([c[2] + 12] if l > 2 else []), 2 * B + .04, 1500 + 700 * l, 2600 + 1200 * l, .02, .06), t, .8 + .08 * l, 0, .4, pump)
lev = lambda t: sum(t >= a - .01 for a in (12, 13, 14))
add(boom(3.), 10.5, .8, 0, .5); groove(10.5, 10, 0, lev)
for i, a in enumerate((12., 13., 14.)): add(whoosh(1.1, .7, .25, 500, 5000), a - .85, .17, PAN[i] * 1.3, .3); add(shoot(F_[i], 1.2), a, .30, PAN[i], .6); [add(bell(F_[j] + 12, 1.8), a + .06 * j, .14, PAN[j], .8) for j in range(i + 1)]
for i, a in enumerate((10.8, 11.6, 12.5, 13.4, 14.4, 17.3, 18.0)): add(carve(.95), a, .12, .5 * (-1) ** i, .2)
# samen door de lucht
add(whoosh(1.4, .45, .28, 250, 2600), 15.15, .26, 0, .4); add(pad([46, 58, 65, 69, 70, 74, 77, 81], 1.7, 3400, 1000, .03, .3), 15.46, .95, 0, .7); add(wind(1.7, 200, 900) * env(1.7, .3, .4), 15.45, .09, 0, .4)
for i, m in enumerate((89, 84, 81, 77, 84, 89)): add(bell(m, 2.2), 15.55 + i * .22, .13, .6 * (-1) ** i, .9)
add(riser(.7), 16.3, .26, 0, .3); add(boom(2.6), 17.0, .85, 0, .4); add(norm(flt(nz(.8), "band", [500, 7000]) * np.exp(-T(.8) * 7)), 17.0, .30, 0, .3); groove(17.0, 3, 8, lambda t: 3); call(17.02)
# bij de hut
add(boom(2.), 18.5, .45, 0, .5); add(pad([34, 46, 58, 62, 65, 70], 1.6, 1800, 1100, .05, .15), 18.48, .85, 0, .6); add(carve(1.2), 18.55, .16, 0, .2)
for i in range(6): add(pluck([62, 65, 70, 74][i % 4] + 12, .5, 1900), 18.5 + i * B / 2, .10, .5 * (-1) ** i, .7)
add(riser(.85), 19.12, .28, 0, .3); add(whoosh(.5, .35, .1, 800, 6000), 19.6, .14, .3, .2)
add(tock(), 20.0, .60, 0, .35); add(kick(), 20.0, .9, 0, .05); add(boom(3.2), 20.0, .80, 0, .5); add(clap(), 20.0, .30, 0, .5); add(pad([41, 53, 57, 60, 65, 69, 72, 77], 4.0, 4200, 1300, .005, 2.2), 20.0, 1.05, 0, .6)
for i, m in enumerate(F_ + (89,)): add(shoot(m, 1.8), 20.02 + i * .05, .18, (-.6, .6, .3, 0)[i], .7)
for i in range(18): add(bell(77 + [0, 4, 7, 12, 16, 19][i % 6] + 12 * (i // 9), 1.1), 20.2 + i * .06, .045, .8 * np.sin(i * 2.1), .9)
call(21.7, .17); add(bell(89, 2.6), 22.08, .17, 0, .9); add(bell(77, 2.4), 22.75, .09, -.3, .9); add(bell(84, 2.4), 22.87, .09, .3, .9)
finish(sys.argv[1])
