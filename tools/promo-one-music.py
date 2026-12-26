#!/usr/bin/env python3
"""Muziek en geluid voor de film "One line" (store/video/promo-one.html).

  python3 tools/promo-one-music.py [short]

Echte instrumentklanken: de noten gaan als MIDI naar FluidSynth met de klankbibliotheek FluidR3_GM (MIT-licentie, vrij te
gebruiken; `apt-get install fluidsynth fluid-soundfont-gm`). Daarbovenop met code: de tikken van de Watch, wind en een diepe klap.
120 slagen per minuut; de blokken zijn dezelfde als in de pagina (TL in promo-one.html):
  lang (24 s): dawn 0, lines 4, dive 8, watch 12, gold 16, end 20      kort (12 s): dawn 0, lines 2, dive 4, watch 6, end 9
Uitvoer in store/video/: skipilot-promo-one[12]-en-music.wav/.mp3 (eindmix, -14 LUFS) en, als de stille video bestaat, ...-final.mp4.
"""
import os, struct, subprocess, sys, tempfile
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHORT = "short" in sys.argv[1:]
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"; SR = 44100; BEAT = .5
TL = dict(dawn=0, lines=2, dive=4, watch=6, end=9) if SHORT else dict(dawn=0, lines=4, dive=8, watch=12, gold=16, end=20); DUR = 12 if SHORT else 24
ORD = sorted(TL.items(), key=lambda e: e[1]); END = {k: (ORD[i + 1][1] if i + 1 < len(ORD) else DUR) for i, (k, _) in enumerate(ORD)}
base = os.path.join(ROOT, "store/video", "skipilot-promo-one12-en" if SHORT else "skipilot-promo-one-en")
PIANO, STR, CELLO, TIMP, HARP, HORN, CHOIR, DR = 0, 1, 2, 3, 4, 5, 6, 9
PROG = {PIANO: 0, STR: 48, CELLO: 42, TIMP: 47, HARP: 46, HORN: 60, CHOIR: 52}
ev = []                                                # (tijd in s, kanaal, noot, sterkte, lengte in s)
def note(t, ch, n, vel, d): ev.append((t, ch, n, int(max(1, min(127, vel))), d))
def chord(t, ch, ns, vel, d):
    for n in ns: note(t, ch, n, vel, d)
# akkoorden in d-klein: Dm, Bb, F, C; het slot eindigt in D-groot
DM, BB, F, C, DMAJ = [50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [48, 55, 60, 64], [50, 57, 62, 66]
MOT = [74, 72, 69, 65, 69, 72]                         # het motief (piano), per halve tel

def dawn(a, b):                                        # piano alleen, strijkers zwellen aan
    chord(a, STR, [50, 57], 34, b - a + .5); note(a, CELLO, 38, 40, b - a)
    for k, n in enumerate(MOT[:int((b - a) / BEAT) + 1]): note(a + .5 + k * BEAT * (1 if SHORT else 1), PIANO, n, 58 + 4 * k, 1.6)
    if not SHORT: note(a + 3.0, PIANO, 77, 60, 1.5)
def lines(a, b):                                       # opbouw: arpeggio, strijkers omhoog, paukenroffel naar de duik
    half = (b - a) / 2
    for i, ch in enumerate((BB, C)):
        t0 = a + i * half; chord(t0, STR, [n + 12 for n in ch[1:]], 52 + 16 * i, half + .1); note(t0, CELLO, ch[0] - 12, 60 + 10 * i, half)
        for k in range(int(half / (BEAT / 2))): note(t0 + k * BEAT / 2, PIANO, ch[1:][k % 3] + 12 + (12 if k % 6 > 2 else 0), 56 + 2 * k + 10 * i, .5); note(t0 + k * BEAT / 2, HARP, ch[k % 4] + 12, 44 + 8 * i, .6)
    n = int(1.0 / .0625)
    for k in range(n): note(b - 1.0 + k * .0625, TIMP, 38, 38 + k * 5, .2)
def dive(a, b):                                        # vol: ostinato in de strijkers, bas, trommen, hoorns met het motief
    note(a, DR, 49, 110, 2.5); note(a, DR, 36, 120, .5); note(a, TIMP, 38, 118, 1.5); half = (b - a) / 2
    for i, ch in enumerate((DM, BB)):
        t0 = a + i * half; note(t0, CELLO, ch[0] - 12, 100, half); chord(t0, HORN, [ch[1], ch[2]], 78, half); chord(t0, CHOIR, [n + 12 for n in ch[1:]], 54, half)
        for k in range(int(half / (BEAT / 2))):
            t = t0 + k * BEAT / 2; chord(t, STR, [ch[1] + 12, ch[2] + 12] if k % 2 == 0 else [ch[2] + 12, ch[3] + 12], 92 if k % 4 == 0 else 74, .16)
            if k % 2 == 0: note(t, DR, 36, 112 if k % 4 == 0 else 92, .3)
            if k % 4 == 2: note(t, DR, 41, 96, .3); note(t, DR, 38, 70, .2)
            if k % 8 == 7: note(t, DR, 45, 90, .2)
        for k, n in enumerate(MOT[:int(half / BEAT)]): note(t0 + k * BEAT, PIANO, n + 12, 96, .9); note(t0 + k * BEAT, PIANO, n, 86, .9)
def watch(a, b):                                       # stilte: alleen een hoge, zachte toon; de tikken komen er met code bij
    note(a, STR, 81, 26, b - a - .2); note(a, STR, 86, 20, b - a - .2)
    note(b - .5, PIANO, 62, 50, 1.0) if not SHORT else None
def gold(a, b):                                        # warm: F en C, het motief een octaaf lager, rustig
    half = (b - a) / 2
    for i, ch in enumerate((F, C)):
        t0 = a + i * half; chord(t0, STR, [n + 12 for n in ch[1:]], 70, half + .1); note(t0, CELLO, ch[0], 74, half); chord(t0, HORN, ch[1:3], 52, half)
        for k in range(4): note(t0 + k * BEAT, DR, 36, 64 if k % 2 == 0 else 0, .3) if k % 2 == 0 else None
        for k, n in enumerate([ch[3] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12]): note(t0 + k * BEAT, PIANO, n, 76, 1.0); note(t0 + k * BEAT + BEAT / 2, HARP, n - 12, 50, .8)
    for k in range(12): note(b - .75 + k * .0625, TIMP, 41, 40 + k * 6, .2)
def end(a, b):                                         # slot: Bes naar D-groot, één grote inzet, daarna het motief dat uitklinkt
    note(a, DR, 49, 118, 3); note(a, DR, 36, 124, .5); note(a, TIMP, 34, 120, 2)
    chord(a, STR, [n + 12 for n in BB[1:]], 96, 1.05); chord(a, HORN, BB[1:3], 86, 1.05); note(a, CELLO, 34, 104, 1.05); chord(a, CHOIR, [n + 12 for n in BB[1:]], 70, 1.05)
    t = a + 1.0; d = b - t - .3; note(t, TIMP, 38, 112, 2); note(t, DR, 36, 110, .5)
    chord(t, STR, [n + 12 for n in DMAJ[1:]], 90, d); chord(t, HORN, DMAJ[1:3], 76, d * .8); note(t, CELLO, 38, 98, d); chord(t, CHOIR, [n + 12 for n in DMAJ[1:]], 60, d)
    for k, n in enumerate([74, 78, 81, 86]): note(t + .5 + k * BEAT, PIANO, n, 84 - 8 * k, 2.0); note(t + .5 + k * BEAT, HARP, n - 12, 60, 1.5)
for k, a in ORD: {"dawn": dawn, "lines": lines, "dive": dive, "watch": watch, "gold": gold, "end": end}[k](a, END[k])

def midi(path):                                        # een eenvoudig MIDI-bestand (één spoor, 1000 tikken per seconde)
    msgs = [(0, bytes([0xFF, 0x51, 3, 0x07, 0xA1, 0x20]))] + [(0, bytes([0xC0 | ch, p])) for ch, p in PROG.items()] + [(0, bytes([0xB0 | ch, 91, 70 if ch != DR else 40])) for ch in list(PROG) + [DR]]
    for t, ch, n, v, d in ev: msgs.append((int(t * 1000) + 100, bytes([0x90 | ch, n, v]))); msgs.append((int((t + d) * 1000) + 100, bytes([0x80 | ch, n, 0])))
    msgs.sort(key=lambda m: (m[0], m[1][0] & 0xF0 == 0x90)); out = b""; last = 0
    for t, b in msgs:
        dt = t - last; last = t; vl = [dt & 0x7F]; dt >>= 7
        while dt: vl.insert(0, (dt & 0x7F) | 0x80); dt >>= 7
        out += bytes(vl) + b
    out += b"\x00\xFF\x2F\x00"; open(path, "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 500) + b"MTrk" + struct.pack(">I", len(out)) + out)
tmp = tempfile.mkdtemp(); midi(tmp + "/one.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.9", "-r", str(SR), "-F", tmp + "/one.wav", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.9", SF2, tmp + "/one.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
x, _ = sf.read(tmp + "/one.wav"); N = int(DUR * SR); mus = np.zeros((N, 2)); x = x[int(.1 * SR):][:N]; mus[:len(x)] = x      # .1 s aanloop van het MIDI-bestand eraf

rng = np.random.default_rng(3); fx = np.zeros((N, 2)); tt = lambda d: np.arange(int(d * SR)) / SR
def add(x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if 0 <= i < N: x = x[:N - i]; a = (pan + 1) * np.pi / 4; fx[i:i + len(x), 0] += x * gain * np.cos(a) * 1.414; fx[i:i + len(x), 1] += x * gain * np.sin(a) * 1.414
def lowpass(x, a):
    y = np.empty_like(x); v = 0.0
    for i, s in enumerate(x): v += a * (s - v); y[i] = v
    return y
def wtap(): t = tt(.12); return np.sin(2 * np.pi * (150 * t + 90 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / .032) + lowpass(rng.standard_normal(len(t)), .5) * np.exp(-t / .008) * .5
def wind(d): x = lowpass(rng.standard_normal(int(d * SR)), .035) * 6; t = tt(d)[:len(x)]; return x * np.sin(np.pi * t / d) ** 1.4 * (1 + .35 * np.sin(2 * np.pi * .6 * t))
def sub(d=1.6): t = tt(d); return np.sin(2 * np.pi * (38 * t + 30 * .08 * (1 - np.exp(-t / .08)))) * np.exp(-t / .45)
LEFT, RIGHT = [0, .16, .61, .77], [0, .16, .32]; W = TL["watch"]
add(wind(END["dawn"] + 1), 0, .22); add(wind(END["dive"] - TL["dive"] + .6), TL["dive"] - .3, .5); add(sub(), TL["dive"], .7); add(sub(2.2), TL["end"] + 1.0, .8)
if not SHORT:
    for o in LEFT: add(wtap(), W + 1.0 + o, 1.0, -.4)
for o in RIGHT: add(wtap(), W + (1.0 if SHORT else 2.5) + o, 1.0, .4)
for o in RIGHT: add(wtap(), DUR - 1.3 + o, .5)                        # het herkenningsgeluid onder het logo
mix = mus * .95 + fx * .8; f = int(.4 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]; mix[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))[:, None]
sf.write(tmp + "/mix.wav", mix.astype(np.float32), SR)
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
run("-i", tmp + "/mix.wav", "-af", "loudnorm=I=-14:TP=-2.0:LRA=11", "-ar", "44100", base + "-music.wav"); run("-i", base + "-music.wav", "-b:a", "192k", base + "-music.mp3")
if os.path.exists(base + ".mp4"):
    run("-i", base + ".mp4", "-i", base + "-music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", base + "-final.mp4"); print("video:", base + "-final.mp4")
print("muziek:", base + "-music.mp3")
