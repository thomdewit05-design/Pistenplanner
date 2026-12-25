#!/usr/bin/env python3
"""Geluid voor de realistische POV-film (tools/promo-real.py): vooral wind, ski's en sneeuw; daaronder een rustige beat die inzet als de route verschijnt.

  ~/bl/v/bin/python tools/promo-real-music.py <uit.wav>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("DUR", "20")
from promo_synth import *
D = 20.; t = T(D); tt = np.linspace(-.1, 21, 2200); vv = np.interp(tt, [0, 2, 4.5, 6.5, 8, 11, 15, 17, 20.5], [11, 14.5, 14, 11.5, 13, 16.5, 16.5, 14, 11]); ss = 10 + np.r_[0, np.cumsum(vv[:-1] * np.diff(tt))] - 1.1       # zelfde snelheid als het beeld
s, v = np.interp(t, tt, ss), np.interp(t, tt, vv); cur = -2.6 / 11.5 ** 2 * np.sin(s / 11.5 + .5) + .20 / 58 * np.cos(s / 58 + .4) + .06 / 23 * np.cos(s / 23); bank = np.clip(cur * v * v / 9.8 * .8, -.62, .62); e = (np.abs(bank) / .45) ** 1.5; n = len(t)
rng = np.random.default_rng(4); slow = lambda f: np.interp(t, np.arange(int((D + 1) * f)) / f, rng.uniform(.55, 1.25, int((D + 1) * f)))
fade = np.clip((20 - t) / 1.2, 0, 1); hsh = norm(flt(nz(D), "band", [900, 6000])); low = norm(flt(nz(D), "band", [90, 420])); ice_ = norm(flt(nz(D), "band", [2600, 9500])); wd_ = norm(flt(nz(D), "band", [180, 1100]))
add(wd_ * (v / 16) ** 2 * slow(1.7) * fade, 0, .20, 0, .1); add(low * (v / 16) * slow(9) * fade, 0, .13, 0, .02)                                  # rijwind en gerommel van de ski's
for sd in (-1, 1): m = np.clip(bank * sd, 0, 1) / .45; add((hsh * .8 + ice_ * .5) * m ** 1.4 * slow(23) * fade, 0, .30, .45 * sd, .06)                      # kanten door de sneeuw, links en rechts
add(hsh * (.25 + .3 * e) * slow(31) * fade, 0, .085, 0, .05)
def breath(d=.8): q = T(d); return norm(flt(nz(d), "band", [500, 3000]) * np.exp(-((q - .28) / .17) ** 2))
for a in (.5, 2.0, 3.5, 5.1, 6.4): add(breath(), a, .07, .05, .05)
whoosh = lambda d, c, w, lo=350, hi=3200: norm(flt(nz(d), "band", [lo, hi]) * np.exp(-((T(d) - c) / w) ** 2)); add(whoosh(1.2, .6, .22, 500, 5000), 8.1, .26, .6, .1)                        # de rode skiër snijdt voorlangs
gate = np.clip(1 - 1.3 * np.exp(-((t - 13.85) / .33) ** 4), .06, 1); dry[:n] *= gate[:, None] if dry.ndim == 2 else gate                    # even los van de sneeuw: alleen wind
add(whoosh(1.1, .45, .25, 250, 1800), 13.4, .22, 0, .2); add(boom(1.4), 14.22, .42, 0, .1); add(norm(flt(nz(.7), 'band', [500, 6500]) * np.exp(-T(.7) * 6)), 14.22, .34, 0, .1)      # landing
# muziek: 100 bpm, warm en rustig
B = .6; CH = [(40, [59, 64, 67, 71]), (36, [60, 64, 67, 71]), (43, [59, 62, 67, 69]), (38, [57, 62, 66, 69])]; T0 = 7.8
def dk(a): i = int(a * SR); m = int(.28 * SR); duck[i:i + m] = np.minimum(duck[i:i + m], .35 + .65 * np.linspace(0, 1, m) ** 1.3)
add(pad([40, 52, 59, 64, 67], 4.4, 260, 620, .6, .5), 0, .40, 0, .6); add(pad([36, 48, 60, 64, 67, 71], 3.4, 520, 1500, .4, .1), 4.4, .46, 0, .6); add(riser(1.6), 6.2, .20, 0, .3)
for i, m in enumerate((76, 79, 83)): add(bell(m, 2.), 4.6 + i * .3, .05, -.4 + .4 * i, .9)
add(boom(2.8), T0, .62, 0, .4)
for i, m in enumerate((71, 76, 79, 83)): add(bell(m, 2.), T0 + i * .075, .11, -.5 + .33 * i, .9)
K = 15
for k in range(K):
    a = T0 + k * B; r, c = CH[k // 4 % 4]; add(kick(), a, .74, 0, .03); dk(a)
    if k % 2: add(clap(), a, .22, 0, .35)
    for j in range(4): add(hat(.05 if j == 2 else .03), a + j * B / 4, (.035, .022, .07, .03)[j], .3 * (-1) ** j, .1); add(pluck((c + [c[1] + 12, c[2] + 12])[(k * 4 + j) * 5 % 6], .34, 2300 + 150 * k), a + j * B / 4, .13, .55 * (-1) ** (k + j), .5, pump)
    for j in (0, 1, 3): add(bass(r, B / 4 * .9), a + j * B / 4, .24 if j else .14, 0, .02, pump)
    if k % 4 == 0: add(pad(c + [r, r + 12, c[1] + 12], 4 * B + .04 if k < 12 else 3 * B, 1500 + 130 * k, 2700, .02, .1), a, .72, 0, .5, pump)
E = T0 + K * B; add(boom(3.), E, .55, 0, .5); add(pad([40, 52, 59, 64, 67, 71, 76], 20 - E, 2400, 700, .04, 1.9), E, .85, 0, .7)
for i, m in enumerate((71, 76, 79, 83)): add(bell(m, 2.4), E + .1 + i * .14, .15, -.5 + .33 * i, .95)
finish(sys.argv[1])
