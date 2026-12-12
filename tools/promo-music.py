#!/usr/bin/env python3
"""Muziek voor de trailer (store/video/promo-trailer.html), helemaal met code gemaakt, dus vrij van rechten.

  python3 tools/promo-music.py [trailer|feel|brand|motion|explain]

120 slagen per minuut, 15 s: twee seconden aanloop (alleen een aanzwellende klank), tien seconden beat
(basdrum op elke slag, klap op 2 en 4, hi-hat, bas en een getokkeld akkoord: Am, F, C, G), een stilte met één klap
en een lang uitklinkend slotakkoord. Schrijft in store/video/:
  skipilot-promo-trailer-en-music.wav / .mp3
  skipilot-promo-trailer-en-music.mp4     de trailer met de muziek (de trailer zonder geluid moet er al staan)
"""
import os, subprocess
import numpy as np, soundfile as sf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
import json, sys
TRACK = sys.argv[1] if len(sys.argv) > 1 else "trailer"
SR, DUR, BEAT = {"feel": (44100, 18.2, 0.64), "brand": (44100, 30.5, 0.64), "motion": (44100, 12.0, 0.5), "explain": (44100, 38.0, 0.5)}.get(TRACK, (44100, 15.0, 0.5))
VO = None
if TRACK == "explain":                                # de lengte en de scènes komen uit de stem (tools/promo-explain-voice.py)
    VO = json.loads(open(os.path.join(ROOT, "store/video/explain-voice.js")).read().split("window.VOICE = ")[1].rstrip().rstrip(";")); DUR = VO["dur"]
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
def trailer():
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

# "feel" (store/video/promo-feel.html): de tikken van de Watch zijn het ritme. De patronen komen uit de Watch-app (Signal.pattern):
# links = tik-tik, pauze, tik-tik (0 / 0,16 / 0,61 / 0,77 s), rechts = tik-tik-tik (0 / 0,16 / 0,32 s). Een zestiende noot is 0,16 s,
# dus een slag 0,64 s (93,75 per minuut); in de beat valt het tweede paar van links precies op de volgende slag (0,64 / 0,80 s).
LEFT, RIGHT = [0, .16, .61, .77], [0, .16, .32]
def tap(): t = tt(.11); return (np.sin(2 * np.pi * (150 * t + 90 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-t / .03) + lowpass(rng.standard_normal(len(t)), .5) * np.exp(-t / .004) * .5)
def feel():
    G0, BAR, S16 = 3.2, 2.56, .16; pats = [[.3, "L", 1], [1.9, "R", 1]]
    for t0, side, _ in pats:
        for o in (LEFT if side == "L" else RIGHT): add(tap(), t0 + o, .9)
    for bar in range(4):                                                    # 4 maten: 3,2 s tot 13,44 s; de eerste alleen tikken en basdrum
        b0 = G0 + bar * BAR; root, chord = CH[bar % 4]; full = bar > 0
        pats += [[b0, "L", 0], [b0 + 8 * S16, "R", 0]]
        for o in (0, 1, 4, 5): add(tap(), b0 + o * S16, .85)
        for o in (8, 9, 10): add(tap(), b0 + o * S16, .85)
        for q in range(4): add(kick(), b0 + q * BEAT, .9 if full else .6)
        if full:
            add(clap(), b0 + BEAT, .45); add(clap(), b0 + 3 * BEAT, .45)
            for h in range(16): add(hat(), b0 + h * S16, .2 if h % 2 else .1)
            for q in range(4): add(bass(root - 12, BEAT * .9), b0 + q * BEAT + (S16 * 2 if q % 2 else 0), .5)
            for k in range(8): add(pluck(chord[k % 3] + (12 if k % 4 > 1 else 0), .3), b0 + k * 2 * S16 + S16, .15)
            add(pad(chord, BAR) * np.minimum(1, tt(BAR) / .3) * np.exp(-tt(BAR) / 2.2), b0, .14)
        if bar == 0:                                                         # aanzwellende ruis naar de inzet
            t = tt(BAR); add(lowpass(rng.standard_normal(len(t)), .1) * (t / BAR) ** 3, b0, .3)
    brk = G0 + 4 * BAR; add(kick(), brk, 1.0); add(clap(), brk, .5)
    pats.append([brk + .16, "R", 1])
    for o in RIGHT: add(tap(), brk + .16 + o, .95)
    hit = brk + 2 * BEAT; t = tt(3.4); add(pad(CH[0][1] + [69], 3.4) * np.minimum(1, t / .03) * np.exp(-t / 1.3), hit, .4); add(kick(), hit, .95); add(bass(33, 2.4), hit, .6)
    with open(os.path.join(ROOT, "store/video", "feel-beats.json"), "w") as f:
        json.dump({"beat": BEAT, "g0": G0, "bar": BAR, "drop": G0 + BAR, "brk": brk, "hit": hit, "left": LEFT, "right": RIGHT, "leftGrid": [0, .16, .64, .80],
                   "patterns": [{"t": round(t0, 3), "side": sd, "exact": ex} for t0, sd, ex in pats]}, f)

# "brand" (store/video/promo-brand.html): de merkfilm van 30,5 s. Rustig en breed: wind en een lage klank bij het eerste licht,
# getokkelde noten bij de telefoon, de volle beat met de tikken van de Watch tijdens de afdaling, lucht bij de zon, alles terug
# bij het gouden uur, en een slotklank met het tikpatroon als herkenningsgeluid. Maten van 2,56 s vanaf 1,28 s; de scènes beginnen op een maat.
def brand():
    G0, BAR, S16 = 1.28, 2.56, .16; pats = []
    t = tt(DUR); wind = lowpass(rng.standard_normal(len(t)), .03) * (.6 + .4 * np.sin(2 * np.pi * .23 * t))
    add(wind * np.clip(1 - t / 9, 0, 1) * np.minimum(1, t / 1.5), 0, 1.6); add(wind * np.clip((t - 26) / 3, 0, 1), 0, 1.0)
    t = tt(4.2); add(np.sin(2 * np.pi * 55 * t) * np.minimum(1, t / 2.5) * np.exp(-np.maximum(0, t - 3.4) / .5), 0, .3)           # lage klank bij het eerste licht
    for bar in range(10):                                                      # maat 0 begint op 1,28 s; maat 10 (26,88 s) is het slot
        b0 = G0 + bar * BAR; root, chord = CH[bar % 4]
        sec = "light" if bar < 1 else "phone" if bar < 3 else "dive" if bar < 6 else "sun" if bar < 8 else "gold"
        add(pad(chord, BAR + .4) * np.minimum(1, tt(BAR + .4) / .5) * np.exp(-tt(BAR + .4) / 2.6), b0, .2 if sec != "light" else .12)
        if sec in ("phone", "sun"):                                             # getokkeld, open
            for k in range(8): add(pluck(chord[k % 3] + (12 if sec == "sun" or k % 4 > 1 else 0), .5), b0 + k * 2 * S16, .2)
            if sec == "sun":
                for q in range(4): add(kick(), b0 + q * BEAT, .45)
                for h in range(8): add(hat(), b0 + h * 2 * S16 + S16, .12)
        if sec in ("dive", "gold"):                                             # de volle beat
            for q in range(4): add(kick(), b0 + q * BEAT, .9)
            add(clap(), b0 + BEAT, .42); add(clap(), b0 + 3 * BEAT, .42)
            for h in range(16): add(hat(), b0 + h * S16, .18 if h % 2 else .09)
            for q in range(4): add(bass(root - 12, BEAT * .9), b0 + q * BEAT + (S16 * 2 if q % 2 else 0), .5)
            for k in range(8): add(pluck(chord[k % 3] + (12 if k % 4 > 1 else 0) + (12 if sec == "gold" else 0), .3), b0 + k * 2 * S16 + S16, .14)
        if sec == "dive":                                                       # de tikken van de Watch: links op de eerste slag, rechts op de derde
            pats += [[b0, "L", 0], [b0 + 8 * S16, "R", 0]]
            for o in (0, 1, 4, 5): add(tap(), b0 + o * S16, .8)
            for o in (8, 9, 10): add(tap(), b0 + o * S16, .8)
        if bar in (2, 7):                                                       # aanzwellen naar de volgende scène
            t = tt(BAR); add(lowpass(rng.standard_normal(len(t)), .1) * (t / BAR) ** 3, b0, .28)
    hit = G0 + 10 * BAR; t = tt(3.6)
    add(pad(CH[0][1] + [69, 76], 3.6) * np.minimum(1, t / .03) * np.exp(-t / 1.5), hit, .42); add(kick(), hit, .95); add(bass(33, 2.6), hit, .6)
    pats.append([hit + .96, "R", 1])
    for o in RIGHT: add(tap(), hit + .96 + o, .9)                               # het herkenningsgeluid onder het logo
    # galm: een paar vertraagde, gedempte kopieën van het geheel
    global out
    wet = np.zeros(N)
    for d, g in ((.089, .28), (.137, .22), (.211, .17), (.331, .12), (.487, .08)):
        k = int(d * SR); wet[k:] += out[:-k] * g
    out = out + lowpass(wet, .25) * .7
    with open(os.path.join(ROOT, "store/video", "brand-beats.json"), "w") as f:
        json.dump({"beat": BEAT, "g0": G0, "bar": BAR, "scenes": {"phone": G0 + BAR, "dive": G0 + 3 * BAR, "sun": G0 + 6 * BAR, "gold": G0 + 8 * BAR, "end": hit}, "left": LEFT, "right": RIGHT, "leftGrid": [0, .16, .64, .80],
                   "patterns": [{"t": round(t0, 3), "side": sd, "exact": ex} for t0, sd, ex in pats]}, f)

# "motion" (store/video/promo-motion.html): 12 s, 120 slagen per minuut, loopt rond. Een aanzwellende klank bij de lijn (0–2,5 s),
# een lichte beat bij de onderdelen, vol bij het scherm (5,5 s), drie tikken van de Watch (9,0 s) en een slotklank bij het merk (10,5 s).
def motion():
    t = tt(2.5); add(pad(CH[0][1], 2.5) * (t / 2.5) ** 2, 0, .2); add(lowpass(rng.standard_normal(len(t)), .1) * (t / 2.5) ** 3, 0, .3)
    for b in range(16):                                                     # 2,5 s tot 10,5 s
        at = 2.5 + b * BEAT; root, chord = CH[(b // 4) % 4]; full = b >= 6
        add(kick(), at, .9 if full else .55)
        if full and b % 2 == 1: add(clap(), at, .45)
        add(hat(), at + BEAT / 2, .2); add(hat(), at, .1)
        if full: add(bass(root - 12, BEAT * .95), at, .5)
        for k in range(4): add(pluck(chord[(b + k) % 3] + (12 if k % 2 else 0)), at + k * BEAT / 4, .15)
        if b % 4 == 0: add(pad(chord, 2.0) * np.minimum(1, tt(2.0) / .2) * np.exp(-tt(2.0) / 1.6), at, .13)
    for o in RIGHT: add(tap(), 9.0 + o, .9)
    t = tt(1.5); add(pad(CH[0][1] + [69], 1.5) * np.minimum(1, t / .03) * np.exp(-t / .55), 10.5, .42); add(kick(), 10.5, .95); add(bass(33, 1.3), 10.5, .6)

# "explain" (store/video/promo-explain.html): de scènes komen uit explain-voice.js. Aanloop tijdens de opening, beat vanaf de dagroute,
# bij de Watch valt de beat weg en hoor je alleen de tikken (direct na "Left." en "Right."), slotklap bij het merk.
# Onder de stem gaat de muziek zachter (zie het eind van dit script).
def explain():
    S = {x["id"]: x for x in VO["scenes"]}; a0, a1 = S["route"]["a"], S["brand"]["a"]; wl = S["watch"]["lines"]
    t = tt(a0); add(pad(CH[0][1], a0) * (t / a0) ** 2, 0, .2); add(lowpass(rng.standard_normal(len(t)), .1) * (t / a0) ** 3, 0, .28)
    for x in VO["scenes"][1:]:
        n = tt(.55); add((rng.standard_normal(len(n)) - lowpass(rng.standard_normal(len(n)), .2)) * np.sin(np.pi * n / .55) ** 2, x["a"] - .3, .1)   # zoef bij elke overgang
    for b in range(int(round((a1 - a0) / BEAT))):
        at = a0 + b * BEAT; sid = next(x["id"] for x in VO["scenes"] if x["a"] <= at < x["b"]); root, chord = CH[(b // 4) % 4]
        watch = sid == "watch"; soft = sid in ("sos", "route"); full = not watch and sid != "route"
        if b % 4 == 0: add(pad(chord, 2.0) * np.minimum(1, tt(2.0) / .2) * np.exp(-tt(2.0) / 1.6), at, .2 if watch else .13)
        if watch: continue
        add(kick(), at, .9 if full else .6)
        if full and not soft and b % 2 == 1: add(clap(), at, .42)
        add(hat(), at + BEAT / 2, .2); add(hat(), at, .1)
        if full: add(bass(root - 12, BEAT * .95), at, .5)
        if not soft:
            for k in range(4): add(pluck(chord[(b + k) % 3] + (12 if (k % 2) ^ ((b // 8) % 2) else 0)), at + k * BEAT / 4, .15)
    for o in LEFT: add(tap(), wl[1]["b"] + .1 + o, 1.0)
    for o in RIGHT: add(tap(), wl[2]["b"] + .1 + o, 1.0)
    d = DUR - a1; t = tt(d); add(pad(CH[0][1] + [69], d) * np.minimum(1, t / .03) * np.exp(-t / 1.0), a1, .42); add(kick(), a1, .95); add(bass(33, 2.0), a1, .6)

{"feel": feel, "brand": brand, "motion": motion, "explain": explain}.get(TRACK, trailer)()
out = np.tanh(out * 1.15); out = out / np.max(np.abs(out)) * .9; out[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
base = os.path.join(ROOT, "store/video", f"skipilot-promo-{TRACK}-en")
sf.write(base + "-music.wav", out.astype(np.float32), SR)
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
run("-i", base + "-music.wav", "-b:a", "192k", base + "-music.mp3")
if os.path.exists(base + ".mp4"):
    run("-i", base + ".mp4", "-i", base + "-music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", base + "-music.mp4")
print("muziek:", base + "-music.mp3")
if VO:                                                # stem erbij: de muziek zakt weg zolang er gesproken wordt
    v, vsr = sf.read(base + "-voice.wav"); v = np.interp(np.arange(N) / SR, np.arange(len(v)) / vsr, v, right=0)
    env = np.abs(v); w = int(.12 * SR); env = np.convolve(np.maximum.reduceat(np.pad(env, (0, w)), np.arange(0, len(env), w)).repeat(w)[:N], np.ones(int(.25 * SR)) / int(.25 * SR), "same")
    duck = 1 - .62 * np.minimum(1, env / .08); taps = np.zeros(N)
    for l, pat in zip(VO["scenes"][7]["lines"][1:], (LEFT, RIGHT)):      # de tikken van de Watch blijven op volle sterkte
        i0 = int((l["b"] + .05) * SR); taps[i0:i0 + int((pat[-1] + .25) * SR)] = 1
    mixd = out * np.maximum(duck, taps) * .8 + v * 1.0; mixd = mixd / max(1.0, float(np.max(np.abs(mixd))) / .95)
    sf.write(base + "-mix.wav", mixd.astype(np.float32), SR)
    if os.path.exists(base + ".mp4"):
        run("-i", base + ".mp4", "-i", base + "-mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", base + "-voiced.mp4")
    os.remove(base + "-mix.wav"); print("met stem:", base + "-voiced.mp4")
