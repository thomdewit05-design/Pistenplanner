#!/usr/bin/env python3
"""De stem van de uitlegvideo (store/video/promo-explain.html). Hier bepaalt de stem het tempo, niet andersom:

  python3 tools/promo-explain-voice.py <map met kokoro-v1.0.onnx en voices-v1.0.bin> [short] [--voice af_heart] [--take <map>]
  python3 tools/promo-explain-voice.py <map> --proef <uitvoermap>      vier stemmen die de eerste twee zinnen zeggen, om uit te kiezen

Elke zin wordt ingesproken (Kokoro) en gemeten; daarna krijgt elke scène de lengte die zijn zin nodig heeft (met een minimum,
zodat de animatie tijd heeft). Met --take <map> komen de zinnen uit eigen opnames (01.wav, 02.wav, … in de volgorde van het script):
de video past zich dan vanzelf aan die stem aan. "short" maakt de korte versie (explain15).
Schrijft in store/video/:
  explain-voice.js / explain-voice-short.js      window.VOICE = {dur, scenes:[{id, a, b, lines:[{a, b, show}]}]}; de pagina en de muziek lezen dit
  skipilot-promo-explain[15]-en-voice.wav        alleen de stem (licht bewerkt: laag eruit, compressie, een fractie ruimte)
  skipilot-promo-explain[15]-en.srt              ondertitels
"say" is wat het model uitspreekt (soms fonetisch geschreven), "show" wat er in beeld staat.
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); KDIR = sys.argv[1]
opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SHORT = "short" in sys.argv[2:]; VOICE = opt("--voice", "af_heart"); TAKE = opt("--take"); PROEF = opt("--proef")
# (scène, minimale lengte, [(say, show, stilte erna)]); de stiltes na "Left." en "Right." zijn voor de tikken van de Watch
FULL = [
  ("hook",  3.0, [("Six hundred kilometres of runs. One perfect line.", "600 km of runs. One perfect line.", 0)]),
  ("tap",   3.4, [("One tap, and Ski pilot plans your whole day.", "One tap, and Skipilot plans your whole day.", 0)]),
  ("prefs", 3.4, [("Your level. No moguls. No T-bars.", "Your level. No moguls. No T-bars.", 0)]),
  ("fly",   3.8, [("Fly it in three D. See where the sun is.", "Fly it in 3D. See where the sun is.", 0)]),
  ("watch", 5.0, [("Then your Watch taps the way.", "Then your Watch taps the way.", .1), ("Left.", "Left.", 1.05), ("Right.", "Right.", .7)]),
  ("group", 2.8, [("Find your friends.", "Find your friends.", 0)]),
  ("last",  3.6, [("Never miss the last lift.", "Never miss the last lift.", 0)]),
  ("sos",   3.0, [("Help knows exactly where you are.", "Help knows exactly where you are.", 0)]),
  ("world", 3.4, [("Two thousand, four hundred and ninety-four ski areas.", "2,494 ski areas.", 0)]),
  ("brand", 3.4, [("One app. Ski pilot. Free.", "One app. Skipilot. Free.", 0)]),
]
CUT = [
  ("hook",  2.6, [("Six hundred kilometres of runs. One perfect line.", "600 km of runs. One perfect line.", 0)]),
  ("tap",   2.6, [("One tap plans your whole day.", "One tap plans your whole day.", 0)]),
  ("fly",   2.6, [("Fly it in three D.", "Fly it in 3D.", 0)]),
  ("watch", 3.0, [("Your Watch taps the way.", "Your Watch taps the way.", .1), ("Right.", "Right.", .7)]),
  ("brand", 3.0, [("Ski pilot. Free.", "Skipilot. Free.", 0)]),
]
SCENES = CUT if SHORT else FULL; LEAD, GAP, SPEED = .3, .35, 1.0
from kokoro_onnx import Kokoro
k = Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))
def trim(x, sr):
    idx = np.where(np.abs(x) > .012)[0]; x = x[max(0, idx[0] - int(.01 * sr)):min(len(x), idx[-1] + int(.04 * sr))].copy()
    n = int(.008 * sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
def say(text, voice=VOICE, speed=SPEED):
    x, sr = k.create(text, voice=voice, speed=speed, lang="en-us"); return trim(np.asarray(x, dtype=np.float32), sr), sr
run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
FX = "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,aecho=0.9:0.6:17|29:0.10|0.06"
if PROEF:
    os.makedirs(PROEF, exist_ok=True)
    for name, voice, speed in [("1-heart", "af_heart", 1.0), ("2-bella", "af_bella", 1.0), ("3-sarah", "af_sarah", 1.0), ("4-michael", "am_michael", 1.0)]:
        parts = []
        for text in (FULL[0][2][0][0], FULL[1][2][0][0]): x, sr = say(text, voice, speed); parts += [x, np.zeros(int(.45 * sr), dtype=np.float32)]
        tmp = os.path.join(PROEF, name + ".wav"); sf.write(tmp, np.concatenate(parts) * .9, sr); run("-i", tmp, "-af", FX, "-ar", "44100", "-b:a", "160k", os.path.join(PROEF, f"skipilot-stem-{name}.mp3")); os.remove(tmp); print(name)
    sys.exit()
t, clips, scenes, n = 0.0, [], [], 0
for sid, minlen, lines in SCENES:
    a, at, out = t, t + LEAD, []
    for text, show, pause in lines:
        n += 1
        if TAKE: x, sr = sf.read(os.path.join(TAKE, f"{n:02d}.wav"), dtype="float32"); x = trim(x if x.ndim == 1 else x.mean(axis=1), sr)
        else: x, sr = say(text)
        d = len(x) / sr; clips.append((at, x)); out.append({"a": round(at, 3), "b": round(at + d, 3), "show": show}); at += d + pause + .12
    t = round(max(a + minlen, at - .12 + GAP) * 2) / 2                                             # scènegrenzen op een halve seconde (een slag)
    scenes.append({"id": sid, "a": round(a, 3), "b": t, "lines": out}); print(f"{sid:6s} {a:5.2f}–{t:5.2f}  " + " | ".join(f"{l['a']:.2f}–{l['b']:.2f} {l['show']}" for l in out))
out = np.zeros(int(t * sr), dtype=np.float32)
for at, x in clips: i = int(at * sr); x = x[:len(out) - i]; out[i:i + len(x)] += x
out = out / float(np.max(np.abs(out))) * .9
tag = "explain15" if SHORT else "explain"; base = os.path.join(ROOT, "store/video", f"skipilot-promo-{tag}-en")
open(os.path.join(ROOT, "store/video", "explain-voice-short.js" if SHORT else "explain-voice.js"), "w").write("// Gemaakt door tools/promo-explain-voice.py: de gemeten tijden van de stem per scène\nwindow.VOICE = " + json.dumps({"dur": t, "scenes": scenes}) + ";\n")
sf.write(base + "-raw.wav", out, sr); run("-i", base + "-raw.wav", "-af", FX, "-ar", "44100", base + "-voice.wav"); os.remove(base + "-raw.wav")
ts = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)):03d}"
open(base + ".srt", "w").write("".join(f"{i + 1}\n{ts(l['a'])} --> {ts(l['b'] + .25)}\n{l['show']}\n\n" for i, l in enumerate(l for s in scenes for l in s["lines"])))
print(f"totaal {t:.1f} s")
