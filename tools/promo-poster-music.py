#!/usr/bin/env python3
"""Muziek en geluid voor de poster-film "Look closer" (store/video/promo-poster.html): een kleine alpenwals, zelf geschreven.

  python3 tools/promo-poster-music.py

Noten via MIDI naar FluidSynth met FluidR3_GM (MIT-licentie; `apt-get install fluidsynth fluid-soundfont-gm`), effecten met numpy.
180 slagen per minuut in driekwart: 1 maat = 1 seconde. Elke scène duurt 4 maten, het slot 6 (samen 26 s, net als in de pagina).
Uitvoer: store/video/skipilot-promo-poster-en-music.wav/.mp3 (-14 LUFS) en, als de stille video er is, ...-final.mp4.
"""
import os, struct, subprocess, tempfile
import numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); base = os.path.join(ROOT, "store/video/skipilot-promo-poster-en")
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"; SR = 44100; DUR = 26; N = DUR * SR; B = 1 / 3
ACC, BASS, PIZ, GLK, CLA, STR, WHI, HARP, DR = 0, 1, 2, 3, 4, 5, 6, 7, 9
PROG = {ACC: 21, BASS: 32, PIZ: 45, GLK: 9, CLA: 71, STR: 48, WHI: 78, HARP: 46}; PAN = {ACC: 50, BASS: 64, PIZ: 84, GLK: 92, CLA: 44, STR: 64, WHI: 72, HARP: 36}
ev = []
def note(t, ch, n, v, d): ev.append((max(0, t), ch, n, int(max(1, min(127, v))), d))
CH = {"C": (36, [60, 64, 67]), "G": (43, [59, 62, 67]), "G7": (43, [59, 65, 67]), "F": (41, [60, 65, 69]), "Am": (45, [60, 64, 69]), "Dm": (38, [62, 65, 69]), "E": (40, [59, 64, 68]),
      "Em": (40, [59, 64, 67]), "Fm": (41, [60, 65, 68]), "A": (45, [61, 64, 69]), "D7": (38, [60, 66, 69])}
bars = ["C", "C", "G7", "C",  "Am", "F", "D7", "G7",  "C", "E", "F", "G7",  "Am", "Em", "F", "C",  "Dm", "Am", "Fm", "G7",  "C", "F", "G7", "C", "F", "G7"]
# melodie per maat: (tel, noot, lengte in tellen)
mel = [[(0, 79, 1), (1, 76, 1), (2, 72, 1)], [(0, 76, 2), (2, 79, 1)], [(0, 83, 1), (1, 81, 1), (2, 77, 1)], [(0, 79, 3)],
       [(0, 81, 1.5), (1.5, 79, .5), (2, 76, 1)], [(0, 77, 1), (1, 81, 1), (2, 84, 1)], [(0, 81, 1), (1, 78, 1), (2, 74, 1)], [(0, 79, 1), (1, 81, 1), (2, 83, 1)],
       [(0, 84, 2), (2, 79, 1)], [(0, 83, 1), (1, 80, 1), (2, 76, 1)], [(0, 81, 1), (1, 84, 1), (2, 81, 1)], [(0, 79, 1), (1, 77, 1), (2, 74, 1)],
       [(0, 72, 2), (2, 76, 1)], [(0, 71, 2), (2, 76, 1)], [(0, 69, 1), (1, 72, 1), (2, 77, 1)], [(0, 76, 3)],
       [(0, 77, 2), (2, 81, 1)], [(0, 76, 2), (2, 81, 1)], [(0, 80, 2), (2, 77, 1)], [(0, 79, 1), (1, 77, 1), (2, 74, 1)],
       [(0, 72, 1), (1, 76, 1), (2, 79, 1)], [(0, 84, 1.5), (1.5, 81, .5), (2, 77, 1)], [(0, 79, 1), (1, 83, 1), (2, 86, 1)], [(0, 84, 3)], [(0, 81, 1), (1, 77, 1), (2, 81, 1)], [(0, 83, 1), (1, 81, 1), (2, 77, 1)]]
rng = np.random.default_rng(8); hum = lambda: rng.normal(0, .006)
for i, c in enumerate(bars):
    r, tri = CH[c]; quiet = 12 <= i < 20; night = 16 <= i < 20; big = i >= 20
    note(i + hum(), BASS, r if i % 2 == 0 or c != bars[i - 1] else r + 7 if r < 40 else r - 5, 100 if not quiet else 82, B * 1.1)
    for k in (1, 2):
        for n in tri: note(i + k * B + hum(), PIZ, n, 76 if not quiet else 60, .2)
        if not night:
            for n in tri: note(i + k * B + hum(), ACC, n, (62 if not quiet else 44) + (8 if big else 0), .16)
    if night or big:
        for n in tri: note(i, STR, n + (0 if night else 12), 50 if night else 58, 1.02)
        for k in range(6): note(i + k * B / 2, HARP, ([r + 12] + [n for n in tri] + [tri[0] + 12, tri[1] + 12])[k], 56, .5)
    if not quiet:
        note(i, DR, 36, 70 if i else 84, .1)
        for k in (1, 2): note(i + k * B, DR, 42 if i < 8 else 37 if big else 42, 48, .05)
        if i % 4 == 3: note(i + 2.5 * B, DR, 54, 50, .05)
    for q, n, d in mel[i]:
        t = i + q * B + hum(); lead = WHI if i < 4 else CLA if i < 12 else ACC if i < 16 else GLK if i < 20 else ACC
        note(t, lead, n - (12 if lead == CLA and i < 12 else 0), 96 if lead != GLK else 88, d * B * .92)
        if i < 4 or 8 <= i < 12 or big: note(t, GLK, n, 62, d * B)
        if big: note(t, CLA, n - 12, 78, d * B * .92); note(t, WHI, n, 60, d * B * .9)
    if i % 4 == 3 and i < 20 or i == 25:                # klein loopje omhoog door het portaal heen
        for k in range(6): note(i - .5 + k * .083, HARP, [60, 64, 67, 72, 76, 79][k] + (0 if i % 8 == 3 else 2), 50 + 6 * k, .5)
def midi(path):
    m = [(0, bytes([0xC0 | c, p])) for c, p in PROG.items()] + [(0, bytes([0xB0 | c, 91, 58 if c not in (BASS, DR) else 24])) for c in [*PROG, DR]] + [(0, bytes([0xB0 | c, 10, p])) for c, p in PAN.items()]
    for t, c, n, v, d in ev: m += [(int(t * 1000) + 100, bytes([0x90 | c, n, v])), (int((t + d) * 1000) + 100, bytes([0x80 | c, n, 0]))]
    m.sort(key=lambda q: (q[0], q[1][0] & 0xF0 == 0x90)); out = b"\x00\xFF\x51\x03\x07\xA1\x20"; last = 0
    for t, b in m:
        dt = t - last; last = t; vl = [dt & 127]; dt >>= 7
        while dt: vl.insert(0, dt & 127 | 128); dt >>= 7
        out += bytes(vl) + b
    out += b"\x00\xFF\x2F\x00"; open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 500) + b"MTrk" + struct.pack(">I", len(out)) + out)
tmp = tempfile.mkdtemp(); midi(tmp + "/a.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", tmp + "/a.wav", SF2, tmp + "/a.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
x, _ = sf.read(tmp + "/a.wav"); x = x[int(.1 * SR):]; mus = np.zeros((N, 2)); mus[:min(N, len(x))] = x[:N]
tail = x[N:N + SR]; mus[:len(tail)] += tail * np.linspace(1, 0, len(tail))[:, None]          # de uitklank komt aan het begin terug: ook het geluid loopt rond
def band(x, lo, hi): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f * (1 / (1 + (lo / np.maximum(q, 1)) ** 4)) * (1 / (1 + (q / hi) ** 4)), len(x))
fx = np.zeros((N, 2))
def add(x, at, g, pan=0.):
    i = np.arange(len(x)) + int(at * SR); a = (pan + 1) * np.pi / 4; np.add.at(fx, (i % N, 0), x * g * np.cos(a)); np.add.at(fx, (i % N, 1), x * g * np.sin(a))
norm = lambda x: x / np.max(np.abs(x))
def whoosh(d=1.5): t = np.arange(int(d * SR)) / SR; n = rng.standard_normal(len(t)); e = np.exp(-((t - d * .55) / (d * .19)) ** 2); return norm(band(n, 250, 900) * e * (1 - t / d) + band(n, 700, 3200) * e * t / d)
for i, c in enumerate([2, 6, 10, 14, 18, 24]): add(whoosh(), c - .82, .11, -.3 if i % 2 else .3)
def tap(): t = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * 150 * t) * np.exp(-t / .03)
for o in (0, .16, .32): add(tap(), 11.75 + o, .30, -.2)                                   # de Watch tikt
cr = np.zeros(int(5 * SR))
for p in rng.integers(0, len(cr) - 400, 75): cr[p:p + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * rng.uniform(.2, 1)
env = np.clip(np.minimum(np.arange(len(cr)) / SR / 1.2, (len(cr) - np.arange(len(cr))) / SR / 1.2), 0, 1); add(norm(cr) * env, 19.3, .10)   # haardvuur
sf.write(tmp + "/m.wav", (mus / np.max(np.abs(mus)) * .7 + fx).astype(np.float32), SR)
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
run("-i", tmp + "/m.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", base + "-music.wav"); run("-i", base + "-music.wav", "-b:a", "192k", base + "-music.mp3")
if os.path.exists(base + ".mp4"):
    run("-i", base + ".mp4", "-i", base + "-music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", base + "-final.mp4"); print("video:", base + "-final.mp4")
print("muziek:", base + "-music.mp3")
