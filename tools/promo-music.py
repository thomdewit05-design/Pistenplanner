#!/usr/bin/env python3
"""Muziek voor de trailer (store/video/promo-trailer.html), helemaal met code gemaakt, dus vrij van rechten.

  python3 tools/promo-music.py

120 slagen per minuut, 15 s: twee seconden aanloop (alleen een aanzwellende klank), tien seconden beat
(basdrum op elke slag, klap op 2 en 4, hi-hat, bas en een getokkeld akkoord: Am, F, C, G), een stilte met één klap
en een lang uitklinkend slotakkoord. Schrijft in store/video/:
  skipilot-promo-trailer-en-music.wav / .mp3
  skipilot-promo-trailer-en-music.mp4     de trailer met de muziek (de trailer zonder geluid moet er al staan)
"""
import os, subprocess
import numpy as np, soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR, DUR, BEAT = 44100, 15.0, 0.5
N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(3)
tt = lambda d: np.arange(int(d * SR)) / SR
def add(x, at, gain=1.0):
    i = int(at * SR); x = x[:max(0, N - i)]; out[i:i + len(x)] += x * gain
def lowpass(x, a):                                    # eenvoudige lowpass (a klein = dof)
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
hz = lambda n: 440 * 2 ** ((n - 69) / 12)             # midi-nummer naar toonhoogte
def kick(): t = tt(.32); return np.sin(2 * np.pi * (45 * t + 60 * .045 * (1 - np.exp(-t / .045)))) * np.exp(-t / .13)
def clap(): t = tt(.2); return lowpass(rng.standard_normal(len(t)), .55) * np.exp(-t / .05) * (1 + .6 * (t < .012))
def hat(): t = tt(.06); x = rng.standard_normal(len(t)); return (x - lowpass(x, .3)) * np.exp(-t / .015)
def pluck(n, d=.26): t = tt(d); return (np.sin(2 * np.pi * hz(n) * t) + .4 * np.sin(4 * np.pi * hz(n) * t)) * np.exp(-t / .09)
def bass(n, d): t = tt(d); x = np.sign(np.sin(2 * np.pi * hz(n) * t)) * .5 + np.sin(2 * np.pi * hz(n) * t); return lowpass(x, .08) * np.minimum(1, t / .01) * np.exp(-t / (d * .9))
def pad(notes, d): t = tt(d); return sum(np.sin(2 * np.pi * hz(n) * t + k) + .5 * np.sin(2 * np.pi * hz(n) * 1.003 * t) for k, n in enumerate(notes)) / len(notes)

CH = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]   # Am, F, C, G: (bas, akkoord)
# aanloop: aanzwellend akkoord en ruis
t = tt(2.0); add(pad(CH[0][1], 2.0) * (t / 2) ** 2, 0, .22); add(lowpass(rng.standard_normal(len(t)), .12) * (t / 2) ** 3, 0, .35)
# de beat: 2 s tot 12 s, een akkoord per twee seconden
for b in range(20):
    at = 2.0 + b * BEAT; root, chord = CH[(b // 4) % 4]
    add(kick(), at, .95)
    if b % 2 == 1: add(clap(), at, .5)
    add(hat(), at + BEAT / 2, .22); add(hat(), at, .12)
    add(bass(root - 12, BEAT * .95), at, .5)
    for k in range(4): add(pluck(chord[(b + k) % 3] + (12 if k % 2 else 0)), at + k * BEAT / 4, .16)
    if b % 4 == 0: add(pad(chord, 2.0) * np.minimum(1, tt(2.0) / .2) * np.exp(-tt(2.0) / 1.6), at, .13)
# de stilte en het slot: een klap, dan het slotakkoord dat uitklinkt
add(kick(), 12.0, 1.0); add(clap(), 12.0, .6)
t = tt(2.0); add(pad(CH[0][1] + [69], 2.0) * np.minimum(1, t / .03) * np.exp(-t / .9), 13.0, .4); add(kick(), 13.0, .9); add(bass(33, 1.8), 13.0, .6)
out = np.tanh(out * 1.15); out = out / np.max(np.abs(out)) * .9; out[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
base = os.path.join(ROOT, "store/video", "skipilot-promo-trailer-en")
sf.write(base + "-music.wav", out.astype(np.float32), SR)
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
run("-i", base + "-music.wav", "-b:a", "192k", base + "-music.mp3")
if os.path.exists(base + ".mp4"):
    run("-i", base + ".mp4", "-i", base + "-music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", base + "-music.mp4")
print("muziek:", base + "-music.mp3")
