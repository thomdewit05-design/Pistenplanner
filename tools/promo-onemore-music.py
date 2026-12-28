#!/usr/bin/env python3
"""Geluid voor "One more run" (tools/promo-onemore.py): vrolijk begin, de lift valt stil, wind, de klok tikt terug, een belletje, de beat, en het slot in de stoeltjeslift.
  ~/bl/v/bin/python tools/promo-onemore-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "20")
from promo_synth import *
D = 20.; t = T(D); n = len(t); rng = np.random.default_rng(10); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f))); fade = np.clip(t / .05, 0, 1) * np.clip((D - t) / .7, 0, 1)
hsh = norm(flt(nz(D), "band", [900, 6000])); low = norm(flt(nz(D), "band", [90, 420])); ice_ = norm(flt(nz(D), "band", [2600, 9500])); wd_ = norm(flt(nz(D), "band", [180, 900]))
v = np.interp(t, [0, 2.6, 4., 4.1, 8.6, 8.61, 9.4, 11.6, 13.2, 13.21, 20], [11.4, 10., 0, 0, 0, 9.5, 11.8, 11.6, 5.2, 0, 0]); alleen = np.interp(t, [4., 4.8, 7., 7.4, 13.2, 14.5, 20], [0, 1, 1, 0, 0, .55, .45]); rem = np.interp(t, [2.7, 3.2, 3.9, 4.05], [0, .9, 1, 0])
add(wd_ * ((v / 16) ** 2 + .42 * alleen) * slow(1.7) * fade, 0, .22, 0, .1); add(low * (v / 16) * slow(9) * fade, 0, .15, 0, .02); add(hsh * (v / 14) * slow(13) * fade, 0, .10, 0, .03); add((hsh * .6 + ice_ * .6) * rem * slow(31) * fade, 0, .22, 0, .06)
puls = lambda d, lo, hi, k: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-T(d) * k)); whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
B = 60 / 112
def dk(a): i = int(a * SR); m = int(.24 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .4 + .6 * np.linspace(0, 1, m) ** 1.3)
# de liftmotor: bromt, zakt weg als hij stilvalt op 3,9 s, draait weer in deel twee
f_ = np.interp(t, [0, 3.9, 4.5, 7.2, 7.4, 20], [98, 98, 30, 30, 98, 98]); g_ = np.interp(t, [0, 1.5, 3.2, 3.9, 4.45, 4.6, 10.5, 12.5, 13.5, 15, 20], [0, .3, 1, 1, .5, 0, 0, .9, .8, .3, .15]); ph = 2 * np.pi * np.cumsum(f_) / SR; add((np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.01 * ph)) * g_ * slow(7) * fade, 0, .075, .1, .1)
MEL = [67, 71, 74, 79, 76, 74, 71, 74]
for i in range(14): add(pluck(MEL[i % 8], .30, 2800), .05 + i * B / 2, .24, -.3 + .6 * (i % 2), .3); add(hat(.04), .05 + i * B / 2, .05, .2, .1)
for i in range(7): add(kick(), .05 + i * B, .42, 0, .03); add(bass((43, 43, 48, 48, 50, 50, 43)[i], B * .6), .05 + i * B, .20, 0, .02)
# stilvallen: klap, lampen een voor een uit, slagboom
add(boom(1.3), 3.92, .55, 0, .1); add(puls(.5, 200, 3200, 9), 3.92, .34, 0, .15)
for i in range(6): add(puls(.12, 700, 5200, 55), 4.12 + .13 * i, .26, -.5 + .2 * i, .25); add(pluck(62 - 2 * i, .22, 1500), 4.12 + .13 * i, .13, -.5 + .2 * i, .3)
add(puls(.3, 160, 1500, 16), 4.52, .30, .4, .1)
for i in range(3): add(puls(.06, 1800, 6500, 90), 5.05 + .4 * i, .22, -.2, .3)                                             # de klok tikt in de stilte
add(pluck(55, .5, 1100), 6.22, .30, 0, .3); add(pluck(50, .7, 900), 6.50, .30, 0, .3)                                        # oeps
# de klok draait terug: steeds sneller tikken, dan omhoog
x = np.linspace(0, 1, 27); tk = 7.30 + 1.12 * (.5 - np.arcsin(1 - 2 * x) / np.pi)
for i, a in enumerate(tk): add(puls(.05, 1800, 7500, 90), a, .20, .4 * (-1) ** i, .1); add(pluck(60 + i % 3 * 4 + i // 3, .10, 3200), a, .08, -.3 * (-1) ** i, .2)
add(riser(1.25), 7.32, .24, 0, .2); add(whoosh(.7, .5, .14, 800, 8000), 8.18, .30, 0, .1)
# deel twee: beat, bel op 8,90
T0 = 8.6; CH = [(43, [59, 62, 67, 71]), (40, [59, 64, 67, 71]), (48, [60, 64, 67, 72]), (50, [57, 62, 66, 69])]; K = 14
add(boom(2.), T0, .40, 0, .3)
for a in (8.98, 9.16, 9.88): add(bell(83, 1.4), a, .17, .1, .6); add(bell(90, 1.), a + .01, .08, -.1, .6)
add(whoosh(1.1, .5, .22, 600, 6000), 9.25, .22, 0, .1)                                                                      # de route groeit
for k in range(K):
    a = T0 + k * B; r, c = CH[k // 2 % 4]; add(kick(), a, .70, 0, .03); dk(a)
    if k % 2: add(clap(), a, .26, 0, .3)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.03, .02, .08, .03)[j], .3 * (-1) ** j, .1)
    for j in range(2): add(pluck(MEL[(k * 2 + j) % 8], .32, 3000 + 60 * k), a + j * B / 2, .20, -.3 + .6 * j, .35, pump)
    for j in (0, 2, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .24 if j else .16, 0, .02, pump)
    if k % 2 == 0: add(pad(c + [r, r + 12], 2 * B + .04, 1700 + 60 * k, 2700, .02, .1), a, .55, 0, .5, pump)
add(whoosh(.6, .3, .12, 400, 5000), 12.92, .32, 0, .1); add(puls(.3, 160, 1800, 14), 13.24, .32, 0, .1); add(puls(.18, 900, 5000, 30), 13.92, .22, .1, .2)      # instappen, beugel dicht
for i in range(17): add(puls(.10, 350, 3000, 38), 13.7 + i * .167, .10, .45, .08)                                            # rennen
# hij valt in de sneeuw, en het slot
TP = 16.70; add(whoosh(.4, .2, .09, 700, 6000), TP - .32, .24, .4, .1); add(boom(1.2), TP, .55, .3, .08); add(puls(.8, 250, 5200, 7), TP, .52, .35, .08)
E = 17.1; add(boom(3.), E, .42, 0, .5); add(pad([43, 50, 55, 59, 62, 67, 71, 74], 20 - E, 2300, 700, .04, 1.6), E, .78, 0, .7)
for i, m in enumerate((67, 71, 74, 79, 83)): add(bell(m, 2.2), E + .05 + i * B / 2, .15, -.5 + .25 * i, .9)
finish(sys.argv[1])
