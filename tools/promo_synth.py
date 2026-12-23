"""Klanken voor de 3D-films (promo-night-music.py, promo-lastlift-music.py): golven, ruis, galm en de eindmix. DUR in de omgeving = lengte in seconden."""
import os, subprocess, sys, tempfile
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; DUR = float(os.environ.get("DUR", 23.2)); N = int(DUR * SR); rng = np.random.default_rng(4); dry, wet = np.zeros((N + SR * 4, 2)), np.zeros((N + SR * 4, 2)); duck = np.ones(N + SR * 4); pump = np.zeros((N + SR * 4, 2))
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
def finish(path):
    t = T(2.2); ir = np.stack([flt(rng.standard_normal(len(t)), "band", [250, 6500]) * np.exp(-t * 3.0) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); rv = np.stack([fftconvolve(wet[:, c], ir[:, c])[:len(wet)] for c in range(2)], 1)
    x = dry + pump * duck[:, None] + .55 * rv * (.5 + .5 * duck[:, None]); x = x[:N]; x[:, 0], x[:, 1] = flt(x[:, 0], "high", 28), flt(x[:, 1], "high", 28); x = np.tanh(x / np.percentile(np.abs(x), 99.7) * .95); f = int(.9 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.3
    tmp = tempfile.mktemp(".wav"); wavfile.write(tmp, SR, (x * .8).astype(np.float32)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-t", str(DUR), path], check=True)
