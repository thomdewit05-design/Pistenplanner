#!/usr/bin/env python3
"""Muziek en geluid voor de donkere 3D-film (tools/promo-night.py), helemaal opgebouwd uit golven en ruis.

  ~/bl/v/bin/python tools/promo-night-music.py <uit.wav>      (23,2 s, -14 LUFS)

Verloop: wind en hartslag (0) / een klap per pistekleur (2,95 3,70 4,45 5,15) / oplopende route (6,2) / beat (9,2) / stilte in de sprong (12,72) / landing (13,82) / hut (16,8) / slotakkoord (18,8).
"""
import subprocess, sys, tempfile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; DUR = 23.2; N = int(DUR * SR); rng = np.random.default_rng(4); dry, wet = np.zeros((N + SR * 4, 2)), np.zeros((N + SR * 4, 2)); duck = np.ones(N + SR * 4); pump = np.zeros((N + SR * 4, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12); T = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output="sos"), x); nz = lambda d: rng.standard_normal(int(d * SR)); norm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
def add(x, at, g, pan=0., rev=.2, bus=None):
    i = int(max(0, at) * SR); x = np.asarray(x); x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.3 if x.ndim == 1 else x; n = min(len(x), len(dry) - i); (dry if bus is None else bus)[i:i + n] += x[:n] * g; wet[i:i + n] += x[:n] * g * rev
def env(d, a, r): t = T(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
def saw(f, d, ph=0.): t = T(d); return 2 * ((f * t + ph) % 1) - 1
def pad(notes, d, f0, f1, a=.3, r=.4):                      # brede akkoorden met een filter dat opengaat
    o = np.zeros((int(d * SR), 2))
    for m in notes:
        for c in range(2): o[:, c] += sum(saw(hz(m) * (1 + e), d, rng.random()) for e in (-.0045, .0002, .0052))
    lo, hi = np.stack([flt(o[:, c], "low", f0) for c in range(2)], 1), np.stack([flt(o[:, c], "low", f1) for c in range(2)], 1); u = np.linspace(0, 1, len(o))[:, None]; return (lo * (1 - u) + hi * u) / len(notes) / 2 * env(d, a, r)[:, None]
def kick(): t = T(.42); return np.sin(2 * np.pi * (46 * t + 7.2 * (1 - np.exp(-t * 34)))) * np.exp(-t * 8.5) + .25 * flt(nz(.42), "high", 2500) * np.exp(-t * 260)
def clap(): t = T(.45); n = flt(nz(.45), "band", [900, 6500]); return norm(n * (np.exp(-t * 15) + .6 * np.exp(-np.abs(t - .012) * 300) + .5 * np.exp(-np.abs(t - .026) * 300)) + .5 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 26))
def hat(d=.06): t = T(d); return flt(nz(d), "high", 8000) * np.exp(-t * (3.6 / d))
def boom(d=3.2): t = T(d); return np.tanh(1.6 * np.sin(2 * np.pi * (34 * t + 9 * (1 - np.exp(-t * 7)))) * np.exp(-t * 1.6)) + .35 * flt(nz(d), "low", 700) * np.exp(-t * 6)
def riser(d): t = T(d); u = t / d; n = nz(d); return norm((flt(n, "band", [300, 1200]) * (1 - u) + flt(n, "band", [1500, 9000]) * u) * u ** 2.4) + .22 * np.sin(2 * np.pi * np.cumsum(110 * 2 ** (u * 2.6)) / SR) * u ** 2
def bell(m, d=1.6): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 5) * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 3.4) + .3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6))
def pluck(m, d=.34, b=2600): t = T(d); return flt(saw(hz(m), d) + saw(hz(m) * 1.006, d, .3), "low", b) * np.exp(-t * 11) * .5
def bass(m, d): x = saw(hz(m), d) * .5 + np.sin(2 * np.pi * hz(m) * T(d)); return np.tanh(1.5 * flt(x, "low", 420)) * env(d, .006, .05)
def wind(d, lo, hi, s=1.): n = nz(d); t = T(d); return norm(flt(n, "band", [lo, hi])) * (.65 + .35 * np.sin(2 * np.pi * .37 * s * t + 1) * np.sin(2 * np.pi * .23 * t))
def carve(d=.9): t = T(d); n = flt(nz(d), "band", [1400, 7000]); return norm(n * np.exp(-((t - d * .42) / (d * .24)) ** 2) * (1 + .5 * np.sin(2 * np.pi * 31 * t)))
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
t = T(2.2); ir = np.stack([flt(rng.standard_normal(len(t)), "band", [250, 6500]) * np.exp(-t * 3.0) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rv = np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in range(2)], 1)
x = dry + pump * duck[:, None] + .55 * rv * (.5 + .5 * duck[:, None]); x = x[:N]; x[:, 0], x[:, 1] = flt(x[:, 0], "high", 28), flt(x[:, 1], "high", 28); x = np.tanh(x / np.percentile(np.abs(x), 99.7) * .95); f = int(.9 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.3
tmp = tempfile.mktemp(".wav"); wavfile.write(tmp, SR, (x * .8).astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-t", str(DUR), sys.argv[1]], check=True)
