#!/usr/bin/env python3
"""Geluid voor "The lost skier" (tools/promo-wild.py): plechtige documentairemuziek, brabbelstemmen uit promo_brabbel.py, wind, stappen, en de beat vanaf "evolution".
  ~/bl/v/bin/python tools/promo-wild-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["DUR"] = "28"
from promo_synth import *
import promo_synth as Y_
from promo_brabbel import LIJN, lettergrepen
from scipy.signal import lfilter
D = 28.; t = T(D); rng = np.random.default_rng(12); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f))); fade = np.clip(t / .05, 0, 1) * np.clip((D - t) / .7, 0, 1)
puls = lambda d, lo, hi, k: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-T(d) * k)); whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2))
buiten = np.interp(t, [0, 15.39, 15.4, 17.59, 17.6, 24.39, 24.4, 28], [1, 1, .25, .25, 1, 1, .25, .2]); add(norm(flt(nz(D), "band", [180, 900])) * slow(1.3) * buiten * fade, 0, .075, 0, .1); add(norm(flt(nz(D), "band", [600, 1500])) * slow(.8) ** 2 * buiten * fade, 0, .025, .3, .5)
# ---------------------------------------------------------------- muziek: strijkers en een hoorn, veel te plechtig
STR = [(0, 6.2, [38, 45, 50, 57, 62, 65]), (3.1, 3.2, [36, 43, 52, 55, 60, 64]), (6.2, 1.9, [34, 46, 53, 58, 62, 65]), (8.1, 1.7, [33, 45, 52, 57, 61, 64]), (13.2, 1.9, [38, 45, 50, 57, 62, 65]), (17.6, 2.9, [34, 46, 53, 58, 62, 65])]
for a, d, c in STR: add(pad(c, min(d, 3.3) + .3, 900, 1500, .5, .6), a, .46, 0, .7)
def hoorn(m, d): x = T(d); f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5 * x) * np.clip(x * 2, 0, 1)); p = 2 * np.pi * np.cumsum(f) / SR; return flt(sum(np.sin(p * k) / k ** 1.3 for k in range(1, 7)), "low", 1500) * env(d, .08, .25)
for a, m, d in ((.15, 62, .55), (.75, 69, 1.1), (1.95, 67, .4), (2.35, 65, .8), (13.3, 62, .35), (13.65, 69, .6)): add(hoorn(m, d), a, .085, -.3, .7)
PZ = [(62, 0), (65, .5), (69, 1), (65, 1.5), (60, 2), (64, 2.5), (67, 3), (64, 3.5)]                                             # sluipende pizzicato onder het sjokken en de kaart
for k in range(13): m, _ = PZ[k % 8]; add(pluck(m - 12, .22, 1500), 3.15 + k * .46, .20, -.4 + .8 * (k % 2), .35)
# ---------------------------------------------------------------- geluiden bij het beeld
for i in range(7): add(whoosh(.28, .10, .06, 500, 4200), 3.2 + i * .345, .13, .5 - .14 * i, .05)                            # stappen in de sneeuw
add(puls(.16, 500, 5000, 35), 4.99, .30, -.4, .1); add(bell(79, .5), 5.02, .07, -.4, .4)                                   # het vierde stokje
for a in (.35, .95, 1.35, 1.85, 2.3): add(puls(.22, 1400, 9000, 14), 6.2 + a, .13, .1, .05)                                 # papier
add(whoosh(1.1, .75, .22, 300, 3000), 8.40, .34, 0, .1); add(puls(.25, 700, 8000, 18), 9.17, .45, 0, .05)
for i in range(9): add(puls(.05, 1500, 9000, 60), 9.26 + i * .055, .10, (-1) ** i * .2, .05)
add(boom(.9), 10.10, .30, 0, .3); add(puls(.12, 300, 2500, 25), 10.12, .25, .2, .2)                                         # schrik
for i in range(10): add(kick(), 10.8 + i * .14, .07 + .018 * i, 0, .1)                                                      # tromgeroffel
x = T(.62); add(norm(np.sin(2 * np.pi * np.cumsum(620 - 260 * x / .62 + 25 * np.sin(x * 60)) / SR) * (.6 + .4 * np.sign(np.sin(x * 210)))) * env(.62, .1, .1), 11.92, .07, .3, .2)
add(boom(1.2), 12.54, .75, 0, .15); add(puls(.7, 200, 4500, 8), 12.54, .48, 0, .1); add(puls(.3, 900, 3500, 16), 12.52, .22, .2, .3)
add(whoosh(.35, .2, .07, 300, 2500), 14.0, .16, 0, .05)
gr = np.interp(t, [15.38, 15.4, 17.58, 17.6, 24.38, 24.4, 26, 28], [0, 1, 1, 0, 0, .8, .5, .3])                                # terras en pruttelende pan
for a in np.r_[15.42 + np.cumsum(rng.exponential(.085, 23)), 24.42 + np.cumsum(rng.exponential(.09, 34))]:
    if a < 27.6: d = rng.uniform(.03, .07); x = T(d); f = rng.uniform(190, 420); add(np.sin(2 * np.pi * (f * x + f * 2.2 * x * x / d / 2)) * np.sin(np.pi * x / d), a, .075 * rng.uniform(.4, 1), rng.uniform(-.2, .2), .05)
for a in (15.6, 16.12, 17.1, 24.6, 26.4): add(bell(98, .4), a, .05, .4, .4)
add(whoosh(.7, .35, .16, 250, 1800), 17.85, .16, .4, .1); add(puls(.4, 400, 3500, 9), 18.45, .14, .3, .05)                    # zucht, schuiven
for m, a in ((74, 19.02), (81, 19.12), (86, 19.24)): add(bell(m, 1.8), a, .16, .2, .7)
add(riser(1.45), 19.05, .22, 0, .3)
# ---------------------------------------------------------------- evolutie: groots en met een beat
B = 60 / 116; T0 = 20.5; CH = [(38, [62, 66, 69, 74]), (45, [61, 64, 69, 73]), (47, [62, 66, 71, 74]), (43, [62, 67, 71, 74])]; ME = [74, 78, 81, 86, 85, 81, 78, 81]; add(boom(2.4), T0, .50, 0, .4)
for k in range(8):
    a = T0 + k * B; r, c = CH[k // 2 % 4]; add(kick(), a, .66, 0, .03); i = int(a * SR); m = int(.22 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .45 + .55 * np.linspace(0, 1, m))
    if k % 2: add(clap(), a, .26, 0, .3)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.03, .02, .08, .03)[j], .3 * (-1) ** j, .1)
    for j in range(2): add(pluck(ME[(k * 2 + j) % 8] - 12, .30, 3400), a + j * B / 2, .17, -.3 + .6 * j, .35, pump)
    for j in (0, 2, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .22, 0, .02, pump)
    if k % 2 == 0: add(pad(c + [r, r + 12], 2 * B + .04, 2000, 3200, .02, .1), a, .62, 0, .5, pump); add(hoorn(ME[k % 8], 2 * B), a, .10, -.2, .7)
for i in range(6): add(whoosh(.5, .22, .10, 1200, 8000), 21.45 + i * .49, .24, .5 * (-1) ** i, .1)
E = 25.3; add(pad([38, 50, 57, 62, 66, 69], 1.2, 1500, 1200, .1, .5), 24.4, .40, 0, .6); add(boom(2.4), E + .35, .36, 0, .5); add(pad([38, 45, 50, 57, 62, 66, 69, 74], 28 - E - .35, 2300, 700, .04, 1.4), E + .35, .72, 0, .7)
for i, m in enumerate((74, 78, 81, 86)): add(bell(m, 2.2), E + .40 + i * B / 2, .14, -.4 + .26 * i, .9)
# ---------------------------------------------------------------- de muziek zakt weg als er iemand praat, daarna de stemmen
g = np.ones(len(dry))
for w, a, b, _ in LIJN: g = np.minimum(g, 1 - (.70 if w == "verteller" else .35) * np.clip(np.minimum((np.arange(len(g)) / SR - a + .12) / .12, (b + .18 - np.arange(len(g)) / SR) / .18), 0, 1))
for q in (dry, wet, pump): q *= g[:, None]
FM = dict(a=(740, 1150, 2500), e=(520, 1800, 2520), i=(310, 2200, 2950), o=(540, 860, 2450), u=(330, 900, 2250), m=(260, 980, 2100)); WIE = dict(verteller=(98, 1.0, .20, .62, -.05), rood=(205, 1.16, .07, .58, .1), marmot=(132, 1.45, .12, .60, .35))
def stem(w, a, b, tx):
    f0, sch, adem, vol, pan = WIE[w]; L = lettergrepen(w, a, b, tx); hard = tx.isupper(); d = b - a + .18; n = int(d * SR); x = np.arange(n) / SR; r = np.random.default_rng(int(a * 100)); kt, kf, ka = [0.], [f0 * 1.05], [0.]; F = [[0., *FM["e"]]]; ruis = np.zeros(n)
    for i, (p, q, k, c, s) in enumerate(L):
        if w == "verteller": k = "aeiou"[r.integers(5)] if k != "m" else k
        p, q = p - a, q - a; u = i / max(1, len(L) - 1); m = f0 * (1.22 - .34 * u + .12 * (r.random() - .5) + .10 * s) * (1.45 if hard else 1.); hoog = 1.35 if hard and tx.startswith("HELL") and i == len(L) - 1 else 1.; kt += [p + .03, (p + q) / 2, q - .02]; kf += [m * .95, m * 1.06 * hoog, m * (.90 if i < len(L) - 1 else (.78 if not hard else 1.05))]; pk = (.7 + .4 * s) * (1.25 if hard else 1); ka += [pk * .5, pk, pk * .45 if i < len(L) - 1 else .0]; F += [[p + .035, *FM[k]], [q - .03, *FM[k]]]
        if c and c not in "mnlrw" and k != "m":           # medeklinker: plof of sis
            fr = c in "sfzvhxc"; l = .075 if fr else .022; z = flt(r.standard_normal(int(l * SR)), "band", [3200, 9000] if c in "szcx" else [900, 4500]); z = z * np.hanning(len(z)) if fr else z * np.exp(-np.arange(len(z)) / SR * 160); j = int(max(0, p - .02) * SR); ruis[j:j + len(z)] += norm(z)[:max(0, n - j)] * (.20 if fr else .30)
    f = np.interp(x, kt + [d], kf + [kf[-1]]) * (1 + .012 * np.sin(2 * np.pi * 5.4 * x) + .008 * np.interp(x, np.arange(0, d + .02, .02), r.standard_normal(len(np.arange(0, d + .02, .02))))); am = np.interp(x, kt + [d], ka + [0.]); ph = np.cumsum(f) / SR % 1
    gl = np.where(ph < .4, .5 * (1 - np.cos(np.pi * ph / .4)), np.where(ph < .56, np.cos(np.pi / 2 * (ph - .4) / .16), 0.)); gl = np.diff(gl, prepend=0.); gl = gl / np.abs(gl).max() + (.25 * np.sign(gl) * np.abs(gl) ** .5 / np.abs(gl).max() ** .5 if hard else 0); src = gl + adem * r.standard_normal(n) * (.4 + .6 * (ph < .5)) * .35
    F = np.array(F + [[d, *F[-1][1:]]]); blk = int(.004 * SR); o = np.zeros(n)
    for h, (bw, gi) in enumerate(((75, 1.), (105, .62), (170, .32), (260, .16))):
        zi = np.zeros(2); y = np.zeros(n); fc = np.interp(x[::blk], F[:, 0], F[:, h + 1]) * sch if h < 3 else np.full(len(x[::blk]), 3500 * sch)
        for i in range(0, n, blk): q = np.exp(-np.pi * bw / SR); co = 2 * q * np.cos(2 * np.pi * min(fc[i // blk], 9000) / SR); y[i:i + blk], zi = lfilter([1 - q], [1, -co, q * q], src[i:i + blk], zi=zi)
        o += y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * gi
    o = o / (np.abs(o).max() + 1e-9) * am + ruis * .8; o = flt(o, "high", 85 if w == "verteller" else 140); return norm(np.tanh(o * 1.6)), vol, pan
for w, a, b, tx in LIJN:
    o, vol, pan = stem(w, a, b, tx); roep = tx == "HELLOOO"; vol *= .55 if tx.startswith(("hm", "MM", "oh")) and w == "rood" else 1; add(o, a, vol * (1.15 if tx.isupper() else 1), pan, .12 if w == "verteller" else .2)
    if roep: [add(flt(o, "low", 2600 - 500 * i), a + .75 * i + .2, vol * .34 / i ** 1.2, .6 * (-1) ** i, .6) for i in (1, 2)]
finish(sys.argv[1])
