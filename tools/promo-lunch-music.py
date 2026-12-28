#!/usr/bin/env python3
"""Geluid voor "I know a good place" (tools/promo-lunch.py): vrolijk begin dat vals wegzakt in de mist, wind, een krakend bordje, een plak sneeuw, terugspoelen, de beat, terrasgeluid en een pruttelende pan.
  ~/bl/v/bin/python tools/promo-lunch-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "20")
from promo_synth import *
D = 20.; t = T(D); n = len(t); rng = np.random.default_rng(11); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f))); fade = np.clip(t / .05, 0, 1) * np.clip((D - t) / .7, 0, 1)
hsh = norm(flt(nz(D), "band", [900, 6000])); low = norm(flt(nz(D), "band", [90, 420])); wd_ = norm(flt(nz(D), "band", [180, 900])); hoog = norm(flt(nz(D), "band", [500, 1300])); ice_ = norm(flt(nz(D), "band", [2600, 9500]))
v = np.interp(t, [0, 2.6, 4.5, 4.6, 8.4, 8.41, 11.4, 13.7, 13.81, 20], [11, 11, 0, 0, 0, 11.8, 11.2, 2.4, 0, 0]); alleen = np.interp(t, [0, 2.5, 4.4, 7.1, 7.4, 13.8, 20], [.25, .5, 1.15, 1.15, 0, .05, .10])
add(wd_ * ((v / 16) ** 2 + .42 * alleen) * slow(1.7) * fade, 0, .22, 0, .1); add(hoog * alleen ** 2 * slow(.9) * fade, 0, .05, .2, .5); add(low * (v / 16) * slow(9) * fade, 0, .15, 0, .02); add(hsh * (v / 14) * slow(13) * fade, 0, .10, 0, .03)
puls = lambda d, lo, hi, k: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-T(d) * k)); whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
B = 60 / 112
def dk(a): i = int(a * SR); m = int(.24 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .4 + .6 * np.linspace(0, 1, m) ** 1.3)
def piep(f0, f1, d): x = T(d); f = f0 + (f1 - f0) * np.sin(np.pi * x / d) + 30 * np.sin(x * 90); p_ = 2 * np.pi * np.cumsum(f) / SR; return norm((np.sin(p_) + .6 * np.sin(2.01 * p_) + .4 * np.sin(3.02 * p_)) * (.6 + .4 * np.sign(np.sin(x * 260))) * np.sin(np.pi * x / d) ** .7)
# vrolijk wijsje dat steeds langzamer en valser wordt als de mist dichttrekt
MEL = [67, 71, 74, 79, 76, 74, 71, 74]; a = .05
for i in range(15): z = max(0, a - 2.2); add(pluck(MEL[i % 8] - 1.6 * z, .30 + .1 * z, 2800 - 700 * z), a, .24 - .05 * z, -.3 + .6 * (i % 2), .3 + .12 * z); a += B / 2 * (1 + .30 * z)
for i in range(5): add(kick(), .05 + i * B, .42, 0, .03); add(bass((43, 43, 48, 48, 50)[i], B * .6), .05 + i * B, .20, 0, .02)
add(pad([38, 45, 50, 53], 4.6, 700, 380, .9, .8), 2.7, .42, 0, .6)
# voor de dichte hut: het bordje piept, een kraai van stilte, "tja", en dan het dak
add(boom(1.2), 4.62, .26, 0, .3); add(piep(620, 860, .55), 4.75, .075, -.25, .35); add(piep(560, 760, .60), 5.42, .055, -.25, .35); add(pluck(55, .5, 1100), 5.78, .24, .1, .3); add(pluck(50, .7, 900), 6.02, .24, .1, .3)
add(whoosh(.9, .62, .28, 200, 2600), 5.80, .34, .15, .1); add(puls(.9, 120, 3600, 6), 6.53, .60, .12, .1); add(boom(1.3), 6.53, .62, .1, .1)
for i in range(7): add(puls(.10, 500, 3000, 45), 6.72 + .06 * i, .12, -.4 + .13 * i, .1)
# terugspoelen
x = np.linspace(0, 1, 22); tk = 7.22 + 1.12 * (.5 - np.arcsin(1 - 2 * x) / np.pi)
for i, a in enumerate(tk): add(puls(.05, 1800, 7500, 90), a, .16, .4 * (-1) ** i, .1); add(pluck(60 + i % 3 * 4 + i // 3, .10, 3200), a, .08, -.3 * (-1) ** i, .2)
add(riser(1.2), 7.2, .24, 0, .2); add(whoosh(.7, .5, .14, 800, 8000), 7.98, .30, 0, .1)
# deel twee: beat, speld, route
T0 = 8.4; CH = [(43, [59, 62, 67, 71]), (40, [59, 64, 67, 71]), (48, [60, 64, 67, 72]), (50, [57, 62, 66, 69])]; K = 16
add(boom(2.), T0, .40, 0, .3)
for a, m in ((8.74, 83), (8.88, 88)): add(bell(m, 1.4), a, .17, .1, .6)
add(whoosh(1.2, .55, .25, 600, 6000), 9.10, .22, 0, .1)
for k in range(K):
    a = T0 + k * B; r, c = CH[k // 2 % 4]; add(kick(), a, .70, 0, .03); dk(a)
    if k % 2: add(clap(), a, .26, 0, .3)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.03, .02, .08, .03)[j], .3 * (-1) ** j, .1)
    for j in range(2): add(pluck(MEL[(k * 2 + j) % 8], .32, 3000 + 60 * k), a + j * B / 2, .20, -.3 + .6 * j, .35, pump)
    for j in (0, 2, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .24 if j else .16, 0, .02, pump)
    if k % 2 == 0: add(pad(c + [r, r + 12], 2 * B + .04, 1700 + 60 * k, 2700, .02, .1), a, .55, 0, .5, pump)
# het terras: geroezemoes (veel zachte stemklanken door elkaar), servies en glazen
gr = np.interp(t, [10.8, 13.2, 13.8, 17, 20], [0, .8, 1, .7, .4])
for s_ in range(9):
    f0 = rng.uniform(105, 230); lt = np.interp(t, np.arange(0, D + .2, .16), np.clip(rng.normal(.1, .55, int((D + .2) / .16) + 1)[:len(np.arange(0, D + .2, .16))], 0, 1)); w_ = np.interp(t, np.arange(0, D + .5, .33), rng.uniform(.86, 1.16, len(np.arange(0, D + .5, .33)))); p_ = 2 * np.pi * np.cumsum(f0 * w_) / SR; st_ = sum(np.sin(p_ * h) / h for h in range(1, 9)); add(norm(flt(st_, "band", [(320, 1100), (420, 1500), (260, 800)][s_ % 3])) * lt * gr * fade, 0, .017, -.8 + .2 * s_, .35)
for a, p_ in ((12.55, .5), (12.63, .5), (13.35, -.5), (14.95, -.6), (16.35, .5), (18.3, -.4)): add(bell(98 + int(3 * p_), .5), a, .055, p_, .4)
bl = np.interp(t, [13.75, 13.85, 17, 20], [0, 1, .7, .5])
for a in 13.85 + np.cumsum(rng.exponential(.085, 66)):
    if a < 19.3: d = rng.uniform(.03, .07); x = T(d); f = rng.uniform(190, 420); add(np.sin(2 * np.pi * (f * x + f * 2.2 * x * x / d / 2)) * np.sin(np.pi * x / d), a, .085 * rng.uniform(.4, 1), rng.uniform(-.2, .2), .05)
add(puls(.25, 300, 1500, 18), 14.28, .22, .1, .05); add(whoosh(.5, .25, .10, 500, 3000), 14.62, .14, .1, .05)
# de rode ploft op de bank
TP = 15.75; add(whoosh(.5, .3, .10, 500, 5000), TP - .32, .24, .5, .1); add(boom(1.), TP, .55, .3, .08); add(puls(.5, 180, 2600, 11), TP, .42, .35, .08); add(puls(.12, 700, 4000, 40), TP + .04, .26, .2, .2)
E = 17.0; add(boom(3.), E, .42, 0, .5); add(pad([43, 50, 55, 59, 62, 67, 71, 74], 20 - E, 2300, 700, .04, 1.6), E, .78, 0, .7)
for i, m in enumerate((67, 71, 74, 79, 83)): add(bell(m, 2.2), E + .05 + i * B / 2, .15, -.5 + .25 * i, .9)
finish(sys.argv[1])
