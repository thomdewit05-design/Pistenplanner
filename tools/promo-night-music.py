#!/usr/bin/env python3
"""Muziek en geluid voor de donkere 3D-film (tools/promo-night.py), helemaal opgebouwd uit golven en ruis.

  ~/bl/v/bin/python tools/promo-night-music.py <uit.wav>      (23,2 s, -14 LUFS)

Verloop: wind en hartslag (0) / een klap per pistekleur (2,95 3,70 4,45 5,15) / oplopende route (6,2) / beat (9,2) / stilte in de sprong (12,72) / landing (13,82) / hut (16,8) / slotakkoord (18,8).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from promo_synth import *
# --- begin: in het donker
add(np.sin(2 * np.pi * 36.7 * T(2.6)) * env(2.6, .3, .2), 0, .30); add(wind(2.5, 180, 900) * env(2.5, .15, .2), 0, .13, 0, .3)
for a in (.15, .47, 1.15, 1.47, 2.05): add(boom(.5)[:int(.5 * SR)] * env(.5, .004, .3), a, .17 if a not in (.47, 1.47) else .11, 0, .1)
for i, a in enumerate((.1, .85, 1.55)): add(carve(.8), a, .10, (-1) ** i * .4, .25)
# --- de berg licht op: een klap en een noot per kleur
PR = {"Dm": (38, [50, 57, 62, 65]), "Bb": (34, [50, 58, 62, 65]), "F": (41, [53, 57, 60, 67]), "C": (36, [52, 55, 60, 67]), "D": (38, [50, 57, 62, 66, 69, 76])}
add(riser(.55), 2.40, .10); add(pad([38, 45, 50, 57], 3.4, 200, 1700, .5, .3), 2.6, .55, 0, .5)
for i, (a, ch) in enumerate(((2.95, [62, 69]), (3.70, [65, 72]), (4.45, [69, 76]), (5.15, [74, 81]))):
    add(boom(1.6) * env(1.6, .002, .6), a, .46 + .04 * i, 0, .25); [add(bell(m, 2.), a + .03 * k, .20, (-.4, .4)[k], .7) for k, m in enumerate(ch)]
    e = T(.5); add(np.sign(np.sin(2 * np.pi * 55 * 2 ** (i / 6) * e)) * flt(nz(.5), "band", [2000, 9000]) * np.exp(-e * 9) * .3, a, .16, 0, .5)        # tikje van een lamp die aanspringt
# --- de gouden route: loopje omhoog
seq = [62, 65, 69, 74, 70, 74, 77, 74, 69, 72, 77, 81, 72, 76, 79, 84]
for i in range(16): add(pluck(seq[i], .4, 1200 + 260 * i), 6.2 + i * .1875, .13 + .008 * i, .5 * np.sin(i * 1.9), .55)
add(pad([38, 50, 57, 62, 65], 1.5, 300, 1400, .2, .1), 6.2, .5, 0, .4); add(pad([34, 46, 58, 62, 65], 1.5, 700, 4200, .05, .05), 7.7, .6, 0, .4); add(riser(2.6), 6.6, .20, 0, .3)
for i in range(8): add(clap(), 8.45 + i * .09375, .03 + .018 * i, 0, .2)
# --- de afdaling
Bt = .375
def groove(t0, chords, t1, heavy=0):
    k = 0
    while t0 + k * Bt < t1 - .02:
        t = t0 + k * Bt; r, tri = PR[chords[min(len(chords) - 1, k // 4)]]; q = k % 4
        if q in (0, 1) and not (q == 1 and heavy == 0) or q == 0 or (heavy and q == 3): add(kick(), t, .80 if q == 0 else .55, 0, .03); i = int(t * SR); m = int(.26 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .22 + .78 * np.linspace(0, 1, m) ** 1.3)
        if q == 2: add(clap(), t, .36 + .06 * heavy, 0, .35)
        for j in range(4): add(hat(.035 if j % 2 else .055), t + j * Bt / 4, (.085, .035, .06, .045)[j], .3 * (-1) ** j, .1)
        for j in (0, 1): add(bass(r - (0 if r > 36 else -0), Bt / 2 * .9), t + j * Bt / 2, .30 if j or q else .20, 0, .02, pump)
        for j in range(4): m = (tri + [tri[1] + 12, tri[2] + 12])[(k * 4 + j) * 5 % 6 % (len(tri) + 2)] + 12; add(pluck(m, .3, 1900 + 1600 * heavy + 900 * np.sin(k * .5)), t + j * Bt / 4, .125, .6 * (-1) ** (k + j), .4, pump)
        if q == 0: add(pad([m for m in tri] + [r + 12], min(1.5, t1 - t) + .02, 900 + 900 * heavy, 2600 + 1700 * heavy, .02, .06), t, .85, 0, .3, pump)
        k += 1
add(boom(2.4), 9.2, .62, 0, .3); groove(9.2, ["Dm", "Bb", "F"], 12.72)
add(boom(2.8), 13.82, .85, 0, .35); groove(13.82, ["Dm", "Bb"], 16.82, 1); groove(16.82, ["F", "C"], 18.72, 0); add(riser(1.5), 17.3, .15, 0, .3)
# sprong: alles valt weg, alleen wind en één noot
add(wind(1.25, 300, 2600, 2) * env(1.25, .1, .12), 12.68, .20, 0, .5); add(bell(81, 1.4), 12.74, .22, .2, 1.); add(bell(77, 1.2), 13.1, .15, -.3, 1.); add(riser(.55), 13.28, .16)
# ski's in de sneeuw, stoeltjeslift, landing, afremmen
for i, a in enumerate((9.5, 10.5, 11.55, 12.3, 14.5, 15.4, 16.2, 17.1)): add(carve(.85), a - .3, .095, .5 * (-1) ** i, .15)
add(wind(9.4, 250, 1500, 2) * env(9.4, .3, .4), 9.25, .045, 0, .1); add(norm(flt(nz(.5), "low", 1500)) * np.exp(-T(.5) * 9), 13.82, .28, 0, .2); add(carve(1.1), 17.85, .22, .1, .25)
t = T(1.1); add(norm(flt(nz(1.1), "band", [500, 2200]) * (np.sin(2 * np.pi * 13 * t) > .6)) * np.exp(-((t - .5) / .2) ** 2), 15.97, .11, 0, .4)
# --- slot
add(boom(4.2), 18.8, .85, 0, .4); add(pad([38, 45, 50, 57, 62, 66, 69], 4.3, 3800, 700, .01, 2.2), 18.8, .85, 0, .6); [add(bell(m, 2.6), 18.8 + .14 * i, .15, .6 * (-1) ** i, .8) for i, m in enumerate((74, 78, 81, 86, 90))]; add(bell(86, 2.4), 19.85, .22, 0, .9); add(bell(93, 2.4), 20.6, .12, .2, .9)
finish(sys.argv[1])
