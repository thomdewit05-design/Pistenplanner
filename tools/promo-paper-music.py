#!/usr/bin/env python3
"""Muziek en knutselgeluiden voor "One perfect day" (tools/promo-paper.py). 120 bpm; elke tik en ritsel komt uit promo_paper_times.py, dus gelijk met het beeld.

  ~/bl/v/bin/python tools/promo-paper-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "22")
from promo_synth import *
from promo_paper_times import *
R = np.random.default_rng(12); B = .5
# --- knutselgeluiden
def rustle(d=.5, lo=1200, hi=9000, k=26):                   # papier: ruis die in korte kraakjes openbreekt
    t = T(d); x = flt(nz(d), "band", [lo, hi]); e = np.zeros(len(t))
    for a, g, w in zip(R.uniform(0, d * .85, k), R.uniform(.25, 1, k), R.uniform(.004, .03, k)): e += g * np.exp(-np.abs(t - a) / w) * (t >= a - .003)
    return norm(x * e * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5)
def knock(f=420, d=.16, b=.5): t = T(d); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 48) + .6 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 80) + b * flt(nz(d), "band", [1500, 7000]) * np.exp(-t * 190))
def pop(f=520): t = T(.12); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.minimum(t / .05, 1))) / SR) * np.exp(-t * 42))
def tink(m=88, d=.7): t = T(d); f = hz(m); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 16) + .3 * flt(nz(d), "high", 5000) * np.exp(-t * 260))
def twang(m, d=.6): t = T(d); return norm(flt(saw(hz(m) * 1., d), "low", 3200) * np.exp(-t * 7) * (1 + .3 * np.sin(2 * np.pi * 21 * t)))
def snap(): t = T(.14); return norm(flt(nz(.14), "band", [1300, 5200]) * (np.exp(-t * 60) + .7 * np.exp(-np.abs(t - .011) * 500)))
def brush(d=.16): t = T(d); return norm(flt(nz(d), "band", [3000, 11000]) * np.exp(-((t - d * .3) / (d * .28)) ** 2))
# --- instrumenten
def mar(m, d=.7): t = T(d); f = hz(m); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * (6 + (m - 60) * .12)) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + .10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60) + .10 * flt(nz(d), "low", 2500) * np.exp(-t * 150))
def upr(m, d=.5): t = T(d); f = hz(m); return norm((np.sin(2 * np.pi * f * t + .5 * np.exp(-t * 14) * np.sin(4 * np.pi * f * t)) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)) * np.exp(-t * 4.2) * np.clip(t / .004, 0, 1) * np.clip((d - t) / .04, 0, 1) + .12 * flt(nz(d), "band", [500, 2200]) * np.exp(-t * 90))
def soft(notes, d, f0=700, f1=1300, a=.25, r=.4): return pad(notes, d, f0, f1, a, r)
CH = [(41, [57, 60, 65, 69]), (38, [57, 62, 65, 69]), (46, [58, 62, 65, 70]), (36, [55, 60, 64, 67])]      # F Dm Bb C
MEL = {0: [72, None, 77, 76, 72, None, 69, None], 1: [74, None, 77, None, 74, 72, 69, None], 2: [74, None, 77, 79, 81, None, 77, None], 3: [79, None, 76, None, 72, None, 74, 76]}
def bar(t0, c, bs=1., arp=1., mel=0., drum=1., n=8):           # een maat van 2 s
    r, ch = CH[c]
    for k in range(n):
        t = t0 + k * B / 2
        if k in (0, 3, 4, 6) and bs: add(upr((r, 0, 0, r, r + 7, 0, r + 12)[k] - 0, .46), t, .52 * bs, 0, .05)
        if arp: add(mar(ch[(0, 2, 1, 3, 2, 3, 1, 2)[k]], .5), t, .17 * arp, -.35 + .1 * (k % 4), .3)
        if mel and MEL[c][k]: add(mar(MEL[c][k], .9), t, .30 * mel, .18, .45); add(tink(MEL[c][k] + 12, .5), t, .035 * mel, .3, .6)
        if drum: add(brush(), t + (.018 if k % 2 else 0), (.030, .055)[k % 2] * drum, .35, .1)
        if drum and k in (2, 6): add(snap(), t, .16 * drum, -.15, .3)
        if drum and k in (0, 4): add(norm(kick()), t, .34 * drum, 0, .03)
# 0-2: de lege tafel, de speld valt
add(rustle(.35, 900, 5000, 9), .30, .05, .2, .2); add(knock(900, .2, .9), TAP, .42, 0, .25); add(tink(93, .9), TAP, .20, .05, .6); add(norm(boom(1.2)), TAP, .16, 0, .3)
for i, m in enumerate((65, 69, 72, 77)): add(mar(m, .8), TAP + .5 + i * .125, .16 + .03 * i, -.3 + .2 * i, .5)
# 2-7: bouwen; elke 2 s komt er een laag bij
for i in range(3): add(rustle(.75, 700, 8000, 34), F0 - .03 + i * .5, .26, -.5 + .5 * i, .2); add(knock(130, .3, .2), F0 + .30 + i * .42, .26, -.4 + .4 * i, .2)
bar(2.0, 0, 1, .5, 0, .35); bar(4.0, 1, 1, .9, 0, .8); bar(6.0, 2, 1, 1, 0, 1, 4)
for a, p in zip(RT, (-.4, .4, .1)): add(rustle(.7, 1800, 11000, 40), a, .17, p, .15); add(carve(.7), a, .05, p, .1)
for i in range(12): add(pop(430 * 2 ** ((0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26)[i] / 12)), TREE + i * .125, .20, -.7 + 1.4 * i / 11, .2)
for k, n in enumerate((5, 4)):
    for i in range(n): add(knock(620 + 70 * i, .14), LT[k] + i * .125, .24, -.45 + .35 * k, .15)
    add(twang(57 + 5 * k), LT[k] + n * .125, .09, -.3 + .3 * k, .3)
for a, p, g in [(HT["hotel"], -.55, 1.), (HT["hut"], .1, .8)] + [(a, -.3 + .25 * i, .7) for i, a in enumerate(HT["dorp"])]: add(rustle(.25, 900, 6000, 10), a, .16 * g, p, .1); add(knock(250, .2, .6), a + .06, .24 * g, p, .15); add(knock(340, .2, .8), a + .37, .30 * g, p, .2)
add(tink(81), HT["hotel"] + .6, .10, -.5, .4)
add(rustle(.3, 1000, 7000, 9), SUN_T - .2, .08, -.5, .1); [add(mar(m, 1.1), SUN_T + i * .0625, .16, -.4 + .2 * i, .6) for i, m in enumerate((72, 77, 81, 84))]
# 7-9: de gouden draad, van speld naar speld
for i, (a, m) in enumerate(zip(PT, (77, 81, 84, 89))): add(knock(880, .16, .9), a, .30, -.5 + .3 * i, .2); add(tink(m, 1.2), a, .20, -.5 + .3 * i, .6)
for i in range(16): add(pluck((65, 69, 72, 77)[i % 4] + 12 * (i // 8), .2, 3200), 7.0 + i * .125, .09 + .003 * i, -.6 + .08 * i, .4)
add(soft([53, 60, 65, 69], 2.1, 600, 2400), 7.0, .55, 0, .5); [add(upr(41 + (0, 0, 7, 12)[i], .46), 7.0 + i * .5, .42, 0, .05) for i in range(4)]
# 9-17: het poppetje op pad, het hele deuntje
add(pop(380), OUT + .08, .26, -.5, .2); add(knock(300, .2), TRIP[0][0] - .25, .24, -.5, .2)
for i, c in enumerate((0, 1, 2, 3)): bar(9.0 + 2 * i, c, 1, .9, 1, 1); add(soft(CH[c][1], 2.05, 900, 1500, .1, .2), 9.0 + 2 * i, .34, 0, .5)
for a, b, _ in ((*TRIP[1], 0), (*TRIP[3], 0)):
    for k in range(int((b - a) / .125)): add(knock(1500 + 60 * k, .05, .8), a + k * .125, .045, -.4, .05)                       # de lift ratelt
for (a, b), n in ((TRIP[2], 4), (TRIP[4], 4), (TRIP[5], 2)):
    for k in range(n): add(carve(.46), a + (b - a) * k / n, .13, .5 * (-1) ** k, .15)
add(tink(86, .6), LUNCH[0], .14, .2, .4); add(knock(1100, .1), LUNCH[0], .20, .2, .2); [add(pop(300), LUNCH[0] + q, .08, .2, .1) for q in (.25, .5)]
# 17-20.5: avond, slotkaart
add(knock(500, .2, .9), WIN, .26, -.4, .2); add(upr(41, 1.6), 17.0, .55, 0, .1); add(soft([53, 57, 60, 65, 69], 3.7, 1500, 700, .05, 1.2), 17.0, .75, 0, .7)
for i, m in enumerate((77, 81, 84, 89)): add(mar(m, 1.4), 17.0 + i * .125, .24, -.4 + .25 * i, .7)
add(tink(84, 1.2), MOON, .14, -.4, .6); add(knock(200, .3, .7), 18.12, .34, 0, .3)
for i, a in enumerate((18.15, 18.6, 18.85)): add(rustle(.32, 1500, 9000, 16), a, .13, 0, .15)
for i, (a, m) in enumerate(((18.0, 65), (18.0, 72), (18.5, 69), (18.75, 72), (19.0, 77), (19.5, 74), (19.75, 76), (20.0, 77), (20.0, 81))): add(mar(m, 1.3), a, .24, -.2 + .05 * i, .6)
for i, m in enumerate((46, 48, 41)): add(upr(m, .9), 18.0 + (0, 1, 2)[i], .46, 0, .06)
# 20.5-22: alles klapt weer plat
add(rustle(1.2, 700, 9000, 60), FOLD, .34, 0, .15)
for i in range(14): add(knock(900 - 45 * i, .1, .7), FOLD + .04 + i * .07, .17, .6 - .09 * i, .1); add(pop(900 - 42 * i), FOLD + .07 + i * .07, .09, -.6 + .09 * i, .1)
add(knock(120, .35, .4), FOLD + 1.12, .40, 0, .2)
finish(sys.argv[1])
