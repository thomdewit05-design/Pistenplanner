#!/usr/bin/env python3
"""Muziek, geluidseffecten en eindmix voor de uitlegvideo (store/video/promo-explain.html).

  python3 tools/promo-explain-mix.py [short]

Leest de tijden uit explain-voice[-short].js (tools/promo-explain-voice.py) en de stem uit ...-voice.wav.
Alles is met code gemaakt (vrij van rechten), stereo, 44,1 kHz. Uitvoer in store/video/:
  ...-music.wav/.mp3  muziek + effecten zonder stem      ...-music.mp4   video met alleen muziek
  ...-voiced.mp4      video met stem, muziek en effecten, eindmix op -14 LUFS (pieken onder -1 dB)
De tijdstippen van de effecten zijn dezelfde als in de pagina (TAP, TOG, SUN0, TL, TR).
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHORT = "short" in sys.argv[1:]
VO = json.loads(open(os.path.join(ROOT, "store/video", "explain-voice-short.js" if SHORT else "explain-voice.js")).read().split("window.VOICE = ")[1].rstrip().rstrip(";"))
base = os.path.join(ROOT, "store/video", "skipilot-promo-explain15-en" if SHORT else "skipilot-promo-explain-en")
SR, DUR, BEAT = 44100, VO["dur"], 0.5; N = int(DUR * SR); S = {x["id"]: x for x in VO["scenes"]}
rng = np.random.default_rng(7); mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
tt = lambda d: np.arange(int(d * SR)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)

def add(buf, x, at, gain=1.0, pan=0.0):               # pan -1 (links) .. 1 (rechts), gelijk vermogen
    i = int(at * SR)
    if i >= N or i < 0: return
    x = x[:N - i]; a = (pan + 1) * np.pi / 4; buf[i:i + len(x), 0] += x * gain * np.cos(a) * 1.414; buf[i:i + len(x), 1] += x * gain * np.sin(a) * 1.414
def lowpass(x, a):
    y = np.empty_like(x); v = 0.0
    for i, s in enumerate(x): v += a * (s - v); y[i] = v
    return y
noise = lambda d: rng.standard_normal(int(d * SR))
def kick(): t = tt(.32); return np.sin(2 * np.pi * (45 * t + 60 * .045 * (1 - np.exp(-t / .045)))) * np.exp(-t / .13)
def hat(): x = noise(.06); return (x - lowpass(x, .3)) * np.exp(-tt(.06) / .015)
def clap(): t = tt(.2); return lowpass(noise(.2), .55) * np.exp(-t / .05)
def pluck(n, d=.3): t = tt(d); return (np.sin(2 * np.pi * hz(n) * t) + .4 * np.sin(4 * np.pi * hz(n) * t)) * np.exp(-t / .1)
def bass(n, d): t = tt(d); x = np.sign(np.sin(2 * np.pi * hz(n) * t)) * .5 + np.sin(2 * np.pi * hz(n) * t); return lowpass(x, .08) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05)
def pad(notes, d, det=1.004): t = tt(d); return sum(np.sin(2 * np.pi * hz(n) * t + k) + .5 * np.sin(2 * np.pi * hz(n) * det * t) for k, n in enumerate(notes)) / len(notes)
def bell(n, d=.9): t = tt(d); return (np.sin(2 * np.pi * hz(n) * t) + .5 * np.sin(2 * np.pi * hz(n) * 2.76 * t) * np.exp(-t / .15)) * np.exp(-t / .28)
def click(f=1900): t = tt(.03); return np.sin(2 * np.pi * f * t) * np.exp(-t / .006)
def touch(): t = tt(.09); return np.sin(2 * np.pi * (520 * t - 900 * t * t)) * np.exp(-t / .025)
def wtap(): t = tt(.11); return np.sin(2 * np.pi * (150 * t + 90 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / .03) + lowpass(noise(.11), .5) * np.exp(-t / .008) * .5
def whoosh(d=.7): x = noise(d); return (x - lowpass(x, .15)) * np.sin(np.pi * tt(d)[:len(x)] / d) ** 2
def wind(d): x = lowpass(noise(d), .04) * 6; t = tt(d)[:len(x)]; return x * np.sin(np.pi * t / d) ** 1.5 * (1 + .4 * np.sin(2 * np.pi * .7 * t))
def reverb(x, mix=.22):                               # eenvoudige galm: vier vertragingen per kant, licht verschillend voor breedte
    y = x.copy()
    for ch, ds in ((0, (.029, .047, .071, .113)), (1, (.033, .053, .079, .127))):
        for k, d in enumerate(ds):
            n = int(d * SR); y[n:, ch] += x[:-n, 1 - ch if k % 2 else ch] * mix * .7 ** k
    return y

CH = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]   # Am F C G
LEFT, RIGHT = [0, .16, .61, .77], [0, .16, .32]
A = lambda i: S[i]["a"]; B = lambda i: S[i]["b"]; has = lambda i: i in S
a0, a1 = A("tap"), A("brand"); wl = S["watch"]["lines"]; TL = wl[1]["b"] + .1 if len(wl) > 2 else None; TR = wl[-1]["b"] + .1

# Muziek: aanloop onder de haak, puls vanaf de tik, volle inzet bij de 3D-vlucht, stilte bij de Watch, slotakkoord.
t = tt(a0); add(mus, pad(CH[0][1], a0) * (t / a0) ** 2, 0, .22); add(mus, lowpass(noise(a0), .1) * (t / a0) ** 3, 0, .3)
for b in range(int(round((a1 - a0) / BEAT))):
    at = a0 + b * BEAT; sid = next(x["id"] for x in VO["scenes"] if x["a"] <= at < x["b"]); root, chord = CH[(b // 4) % 4]
    watch = sid == "watch"; soft = sid in ("tap", "prefs", "sos"); full = sid in ("fly", "group", "last", "world")
    if b % 4 == 0: add(mus, pad(chord, 2.0) * np.minimum(1, tt(2.0) / .2) * np.exp(-tt(2.0) / 1.6), at, .22 if watch else .15)
    if watch: continue
    add(mus, kick(), at, .85 if full else .55); add(mus, hat(), at + BEAT / 2, .2, .35); add(mus, hat(), at, .1, -.35)
    if full and b % 2 == 1: add(mus, clap(), at, .36, .1)
    if not soft: add(mus, bass(root - 12, BEAT * .95), at, .5)
    for k in range(4):
        if soft and k % 2: continue
        add(mus, pluck(chord[(b + k) % 3] + (12 if (k % 2) ^ ((b // 8) % 2) else 0)), at + k * BEAT / 4, .15, (-.6, .6, -.25, .25)[k])
d = DUR - a1; t = tt(d); add(mus, pad(CH[0][1] + [69], d) * np.minimum(1, t / .03) * np.exp(-t / 1.1), a1, .45); add(mus, kick(), a1, .95); add(mus, bass(33, min(2.0, d)), a1, .6)
mus = reverb(mus)

# Effecten per handeling.
add(fx, whoosh(.9), max(0, B("hook") - 1.9), .35); add(fx, bell(81, .7), max(0, B("hook") - 1.25), .3)          # wirwar trekt strak tot één lijn
for x in VO["scenes"][1:]: add(fx, whoosh(.55), x["a"] - .3, .22, rng.uniform(-.5, .5))                          # zoef bij elke overgang
add(fx, touch(), a0 + 1.35, .7); add(fx, bell(76, .6), a0 + 1.5, .22)                                           # de tik op "Today's day route"
if has("prefs"):
    for k, o in enumerate((1.3, 1.9, 2.5)): add(fx, click(1700 + 250 * k), A("prefs") + o, .6, -.3 + .3 * k)    # drie schakelaars
add(fx, wind(B("fly") - A("fly")), A("fly"), .5); add(fx, bell(88, 1.0), A("fly") + (2.0 if not SHORT else 1.2), .2, .4)
if TL is not None:
    for o in LEFT: add(fx, wtap(), TL + o, 1.0, -.45)
for o in RIGHT: add(fx, wtap(), TR + o, 1.0, .45)
if has("group"):
    for k in range(3): add(fx, bell(84 + (0, 4, 7)[k], .5), A("group") + 1.5 + .22 * k, .22, -.4 + .4 * k)      # drie vinkjes
if has("last"): add(fx, wind(B("last") - A("last")), A("last"), .28)
if has("sos"):
    for k in range(2): add(fx, bell(69, .5), A("sos") + .35 + .6 * k, .3)
add(fx, kick(), a1, .5); add(fx, bell(93, 1.6), a1 + .05, .2)                                                   # klap bij het logo
fx = reverb(fx, .15)

out = np.tanh((mus + fx) * 1.1); out = out / np.max(np.abs(out)) * .89; f = int(.06 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
sf.write(base + "-music.wav", out.astype(np.float32), SR); run("-i", base + "-music.wav", "-b:a", "192k", base + "-music.mp3")

# Stem erbij: de muziek zakt weg onder de stem; de tikken van de Watch blijven op volle sterkte.
v, vsr = sf.read(base + "-voice.wav"); v = v if v.ndim == 1 else v.mean(1); v = np.interp(np.arange(N) / SR, np.arange(len(v)) / vsr, v, right=0)
w = int(.12 * SR); env = np.maximum.reduceat(np.pad(np.abs(v), (0, w)), np.arange(0, N, w)).repeat(w)[:N]; env = np.convolve(env, np.ones(int(.25 * SR)) / int(.25 * SR), "same")
duck = 1 - .6 * np.minimum(1, env / .06); mix = (mus * duck[:, None] + fx) * .62 + v[:, None] * 1.0
sf.write(base + "-mix.wav", mix.astype(np.float32), SR)
LN = "loudnorm=I=-14:TP=-1.2:LRA=9"                   # eindmix op de norm voor sociale media
run("-i", base + "-mix.wav", "-af", LN, "-ar", "44100", base + "-mix.mp3"); os.remove(base + "-mix.wav")
if os.path.exists(base + ".mp4"):
    mux = lambda a, o: run("-i", base + ".mp4", "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", o)
    mux(base + "-music.wav", base + "-music.mp4"); mux(base + "-mix.mp3", base + "-voiced.mp4"); print("video's:", base + "-voiced.mp4")
print("mix:", base + "-mix.mp3")
