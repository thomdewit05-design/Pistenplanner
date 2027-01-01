#!/usr/bin/env python3
"""Muziek en geluid voor "Chase the sun" (tools/promo-sun3d.py). 120 bpm; koud en ijl in de schaduw, op 12,0 s gaat alles in één klap open.

  ~/bl/v/bin/python tools/promo-sun3d-music.py <uit.wav>

Verloop: schaduw (0) / omhoog (3) / de dag draait door, elke halve tel een klok (4-8) / de zonnige route (8) / duik (9,6) / afdaling in de schaduw (10,5) / DE ZON (12) / bomen (13,5 14,5) / sprong (15,4) / landing (17) / wolkenzee (18,5) / zon onder (21,3) / slotkaart (21,7).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "24")
from promo_synth import *
B = .5; CH = [(38, [57, 62, 66, 69]), (45, [57, 61, 64, 69]), (35, [59, 62, 66, 71]), (43, [59, 62, 67, 71])]      # D A Bm G
SUNNY = (74, 78, 81, 86)
def dk(t): i = int(t * SR); m = int(.26 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .25 + .75 * np.linspace(0, 1, m) ** 1.3)
def whoosh(d, c, w, lo=350, hi=3200): return norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
def ice(m, d=1.8): t = T(d); f = hz(m); return norm((np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5) + .35 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9)) * np.exp(-t * 3.2))
def tick(hi): t = T(.08); return norm(np.sin(2 * np.pi * (2600 if hi else 1900) * t) * np.exp(-t * 90) + .5 * flt(nz(.08), "high", 4000) * np.exp(-t * 160))
def breath(d=.8): t = T(d); return norm(flt(nz(d), "band", [700, 3600]) * np.exp(-((t - .28) / .17) ** 2))
# in de schaduw: ijle wind, losse ijstonen in mineur, adem
add(wind(3.6, 260, 1500) * env(3.6, .1, .7), 0, .17, 0, .3); add(boom(1.8), 0, .28, 0, .5); add(pad([35, 47, 54, 59, 62], 3.3, 320, 700, .08, .5), 0, .62, 0, .7)
for a, m, g in ((.12, 83, .15), (.62, 78, .12), (1.12, 74, .11), (1.62, 85, .09), (2.12, 78, .08)): add(ice(m), a, g, .6 * (-1) ** int(a * 2), .95)
for a in (.22, 1.16, 2.10): add(breath(), a, .055, .1, .15)
add(riser(1.0), 2.0, .24, 0, .3); add(carve(.7), 2.35, .10, .2, .2)
# omhoog; de dag draait versneld door: tikkende klok en akkoorden die steeds warmer worden
add(whoosh(1.9, .5, .4, 250, 2600), 2.8, .24, 0, .5); add(boom(2.4), 3.0, .52, 0, .5); add(pad([35, 47, 54, 59, 62, 66], 1.1, 500, 1100, .05, .15), 2.98, .8, 0, .6)
for k in range(32): a = 4.0 + k * B / 4; add(tick(k % 4 == 0), a, .05 + .0016 * k, .35 * (-1) ** k, .15)
for i, (r, c) in enumerate(((35, [59, 62, 66, 71]), (43, [59, 62, 67, 71]), (38, [57, 62, 66, 69]), (45, [57, 61, 64, 69]))):
    a = 4.0 + i; add(pad(c + [r, r + 12, c[1] + 12] + ([c[2] + 12] if i > 1 else []), 1.04, 700 + 620 * i, 1200 + 900 * i, .02, .06), a, .8, 0, .45); add(bass(r, .9), a, .24); add(kick(), a, .6, 0, .04); add(kick(), a + .5, .42, 0, .04)
    for j in range(8): add(pluck((c + [c[0] + 12, c[1] + 12])[(j * 5) % 6] + 12, .35, 1500 + 550 * i), a + j * B / 4, .075 + .015 * i, .6 * (-1) ** j, .55)
    if i > 1: add(clap(), a + .5, .15, 0, .4)
add(riser(1.5), 6.5, .26, 0, .3)
# de zonnige route
add(boom(2.2), 8.0, .62, 0, .5); add(kick(), 8.0, .9, 0, .05); add(clap(), 8.0, .24, 0, .5); add(pad([38, 50, 57, 62, 66, 69, 74], 1.65, 2700, 1500, .005, .25), 8.0, .9, 0, .5)
for k in range(13): add(pluck((62, 66, 69, 74)[k % 4] + 12 * (k // 4), .3, 1800 + 330 * k), 8.05 + k * .105, .12, -.7 + .11 * k, .55)
for i, m in enumerate(SUNNY): add(bell(m, 1.8), 8.02 + i * .10, .10, -.4 + .27 * i, .9)
add(pad([43, 55, 59, 62, 67, 71], 1.0, 700, 5200, .1, .08), 9.55, .9, 0, .4); add(riser(1.0), 9.5, .38, 0, .3)
# afdaling in de schaduw: dof en gespannen, dan houdt alles even de adem in
add(boom(2.6), 10.5, .62, 0, .5); add(pad([35, 47, 54, 59, 62], 1.35, 420, 900, .02, .05), 10.5, .95, 0, .4); add(wind(1.5, 300, 1600) * env(1.5, .05, .2), 10.5, .12, 0, .3)
for k in range(5): add(kick(), 10.5 + k * .25, .42 + .06 * k, 0, .04)
for k in range(10): add(bass(35, B / 4 * .8), 10.5 + k * B / 4, .24, 0, .02); add(hat(.03), 10.5 + k * B / 4, .035 + .004 * k, .3 * (-1) ** k, .1)
add(riser(1.42), 10.5, .46, 0, .35); add(carve(.9), 10.8, .12, -.3, .2)
# DE ZON
def groove(t0, n, k0, l=1.):
    for k in range(n):
        t = t0 + k * B; r, c = CH[(k + k0) // 4 % 4]; add(kick(), t, .88, 0, .04); dk(t)
        if k % 2: add(clap(), t, .32, 0, .4)
        for j in range(4): add(bass(r, B / 4 * .85), t + j * B / 4, .32 if j else .18, 0, .02, pump); add(hat(.05 if j == 2 else .03), t + j * B / 4, (.05, .035, .10, .045)[j], .3 * (-1) ** j, .1); add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6] + 12, .3, 5600), t + j * B / 4, .16 * l, .6 * (-1) ** (k + j), .45, pump)
        if k % 2 == 0: add(pad(c + [r, r + 12, c[1] + 12, c[2] + 12], 2 * B + .04, 3400, 5400, .008, .06), t, 1.02 * l, 0, .45, pump)
add(boom(3.4), 12.0, .95, 0, .5); add(norm(flt(nz(1.4), "high", 3500) * np.exp(-T(1.4) * 3.2)), 12.0, .26, 0, .5)
for i, m in enumerate(SUNNY + (90, 93)): add(bell(m, 2.4), 12.0 + i * .055, .16, -.6 + .24 * i, .95)
groove(12.0, 7, 0)
for k in range(20): add(bell(86 + (0, 2, 4, 7, 9, 12)[k * 5 % 6], .9), 12.3 + k * .11, .030, .85 * np.sin(k * 2.3), .9)
for a in (13.5, 14.5): add(whoosh(.5, .2, .07, 400, 2600), a - .2, .20, -.5, .15); add(whoosh(.5, .2, .07, 400, 2600), a - .02, .12, .5, .15)
for i, a in enumerate((12.6, 13.2, 14.0, 14.8, 17.3, 18.0)): add(carve(.95), a, .12, .5 * (-1) ** i, .2)
# door de lucht, voor de zon langs
add(whoosh(1.4, .45, .28, 250, 2600), 15.12, .26, 0, .4); add(pad([43, 55, 62, 66, 67, 71, 74, 78], 1.6, 3600, 1100, .03, .3), 15.46, .95, 0, .7); add(wind(1.7, 200, 900) * env(1.7, .3, .4), 15.45, .09, 0, .4)
for i, m in enumerate((93, 90, 86, 81, 86, 90)): add(bell(m, 2.2), 15.55 + i * .22, .13, .6 * (-1) ** i, .9)
add(riser(.7), 16.3, .26, 0, .3); add(boom(2.6), 17.0, .85, 0, .4); add(norm(flt(nz(.8), "band", [500, 7000]) * np.exp(-T(.8) * 7)), 17.0, .28, 0, .3); groove(17.0, 3, 0)
# boven de wolken
add(boom(3.2), 18.5, .62, 0, .5); add(pad([31, 43, 55, 59, 62, 66, 71], 1.7, 3000, 1500, .02, .3), 18.48, 1.0, 0, .7); add(carve(1.2), 18.6, .16, 0, .2); add(wind(5.2, 180, 800) * env(5.2, .5, 1.5), 18.6, .07, 0, .4)
add(pad([33, 45, 57, 61, 64, 69, 73], 1.5, 1900, 2400, .25, .3), 20.0, .92, 0, .7)
for i, m in enumerate((74, 78, 81, 78, 83, 81, 78, 81, 86, 85, 81, 78)): add(bell(m, 2.0), 18.75 + i * .25, .085, .5 * (-1) ** i, .9)
add(boom(3.), 21.5, .50, 0, .5); add(pad([38, 50, 57, 62, 66, 69, 74, 78], 2.5, 2900, 900, .05, 1.7), 21.48, 1.05, 0, .75)
for i, m in enumerate(SUNNY): add(bell(m, 2.6), 21.72 + i * .12, .17, -.5 + .33 * i, .95)
add(bell(90, 2.4), 22.5, .10, .2, .95)
finish(sys.argv[1])
