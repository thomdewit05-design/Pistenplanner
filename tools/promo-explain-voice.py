#!/usr/bin/env python3
"""De stem van de uitlegvideo (store/video/promo-explain.html). Hier bepaalt de stem het tempo, niet andersom:

  python3 tools/promo-explain-voice.py <map met kokoro-v1.0.onnx en voices-v1.0.bin>

Elke zin wordt ingesproken (Kokoro, af_heart) en gemeten; daarna krijgt elke scène de lengte die zijn zin nodig heeft
(met een minimum, zodat de animatie tijd heeft). Schrijft in store/video/:
  explain-voice.js                          window.VOICE = {dur, scenes:[{id, a, b, lines:[{a, b, show}]}]}; de pagina en de muziek lezen dit
  skipilot-promo-explain-en-voice.wav       alleen de stem
"say" is wat het model uitspreekt (soms fonetisch geschreven), "show" wat er als ondertitel staat.
"""
import os, sys, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); KDIR = sys.argv[1]
# (scène, minimale lengte, [(say, show, stilte erna)])
SCENES = [
  ("hook",  2.6, [("Six hundred kilometres of runs. Where do you even start?", "600 km of runs. Where do you even start?", 0)]),
  ("route", 3.2, [("One tap. Ski pilot plans your whole day.", "One tap. Skipilot plans your whole day.", 0)]),
  ("prefs", 3.4, [("Built around you. Your level. No moguls. No T-bars.", "Built around you. Your level. No moguls. No T-bars.", 0)]),
  ("fly",   3.2, [("Fly it in three D, before you ski it.", "Fly it in 3D, before you ski it.", 0)]),
  ("sun",   3.0, [("See where the sun is. All day long.", "See where the sun is. All day long.", 0)]),
  ("group", 3.0, [("Find your friends on the map.", "Find your friends on the map.", 0)]),
  ("nav",   3.0, [("Then it guides you. Turn by turn.", "Then it guides you. Turn by turn.", 0)]),
  ("watch", 5.6, [("Phone away. Your Watch taps your wrist.", "Phone away. Your Watch taps your wrist.", .15), ("Left.", "Left.", 1.05), ("Right.", "Right.", .75)]),
  ("wx",    3.4, [("Fresh snow, wind, and a warning before the last lift.", "Fresh snow, wind, and a warning before the last lift.", 0)]),
  ("sos",   3.4, [("And if something goes wrong: help, with your exact position.", "If something goes wrong: help, with your exact position.", 0)]),
  ("stats", 3.0, [("Tonight: your whole day, in numbers.", "Tonight: your whole day, in numbers.", 0)]),
  ("world", 3.4, [("Two thousand, four hundred and ninety-four ski areas.", "2,494 ski areas.", 0)]),
  ("brand", 3.6, [("One app. Ski pilot. Free.", "One app. Skipilot. Free.", 0)]),
]
LEAD, GAP, SPEED = .3, .4, 1.02
k = Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))
def say(text):
    x, sr = k.create(text, voice="af_heart", speed=SPEED, lang="en-us"); x = np.asarray(x, dtype=np.float32)
    idx = np.where(np.abs(x) > .012)[0]; x = x[max(0, idx[0] - int(.01 * sr)):min(len(x), idx[-1] + int(.04 * sr))].copy()
    n = int(.008 * sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x, sr
t, clips, scenes = 0.0, [], []
for sid, minlen, lines in SCENES:
    a, at, out = t, t + LEAD, []
    for text, show, pause in lines:
        x, sr = say(text); d = len(x) / sr; clips.append((at, x)); out.append({"a": round(at, 3), "b": round(at + d, 3), "show": show}); at += d + pause + .12
    t = round(max(a + minlen, at - .12 + GAP) * 2) / 2 if sid != "brand" else a + minlen       # scènegrenzen op een halve seconde (een slag)
    scenes.append({"id": sid, "a": round(a, 3), "b": t, "lines": out}); print(f"{sid:6s} {a:5.2f}–{t:5.2f}  " + " | ".join(f"{l['a']:.2f}–{l['b']:.2f} {l['show']}" for l in out))
out = np.zeros(int(t * sr), dtype=np.float32)
for at, x in clips: i = int(at * sr); x = x[:len(out) - i]; out[i:i + len(x)] += x
out = out / float(np.max(np.abs(out))) * .9
open(os.path.join(ROOT, "store/video/explain-voice.js"), "w").write("// Gemaakt door tools/promo-explain-voice.py: de gemeten tijden van de stem per scène\nwindow.VOICE = " + json.dumps({"dur": t, "sr": sr, "scenes": scenes}) + ";\n")
sf.write(os.path.join(ROOT, "store/video/skipilot-promo-explain-en-voice.wav"), out, sr); print(f"totaal {t:.1f} s")
