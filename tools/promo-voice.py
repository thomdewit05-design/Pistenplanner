#!/usr/bin/env python3
"""Voice-overs voor de promovideo's in store/video (Engels).

  python3 tools/promo-voice.py <map met kokoro-v1.0.onnx en voices-v1.0.bin> [video ...] [--voice af_heart]
  video: tiktok, tips, resort, wrapped, types; zonder naam alle.

Maakt per zin een fragment met het gratis stemmodel Kokoro (pip install kokoro-onnx soundfile; het model staat bij de
releases van github.com/thewh1teagle/kokoro-onnx), zet elke zin op het begin van zijn scène en schrijft per video:
  store/video/skipilot-promo-<video>-en-voice.wav/.mp3    alleen de stem
  store/video/skipilot-promo-<video>-en-voiced.mp4        de video met de stem eronder
Het model zelf hoort niet in het project.
"""
import os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
KDIR = args[0]; VOICE = sys.argv[sys.argv.index("--voice") + 1] if "--voice" in sys.argv else "af_heart"
GAP, MAXSPEED = 0.10, 1.25
# Per video: de lengte en de zinnen als (begin van de scène, einde van de scène, wat er gezegd wordt).
# Sommige woorden zijn voor het model anders geschreven, anders spreekt het ze verkeerd uit:
# "Ski pilot" (Skipilot), "P O V", "three D", "Lay twah valay" (Les Trois Vallées), "ah-pray" (après).
SCRIPTS = {
  "tiktok": (22.0, [
    (0.10, 1.75, "P O V: you never get lost on the mountain again."),
    (1.85, 3.30, "One tap."),
    (3.35, 5.30, "And your whole ski day is planned."),
    (5.40, 7.00, "Phone stays in your pocket."),
    (7.05, 9.70, "Your Watch taps your wrist. Left, or right."),
    (9.80, 12.10, "Check the whole mountain in three D."),
    (12.20, 14.40, "Find your friends."),
    (14.45, 16.10, "Weather, snow, lifts. All there."),
    (16.20, 19.00, "Then flex your numbers."),
    (19.30, 22.00, "Ski pilot. Free on the App Store.")]),
  "tips": (17.0, [
    (0.25, 2.20, "Three Apple Watch settings for skiers."),
    (2.40, 6.20, "One. Fall detection, always on. Fall hard, and it calls for help."),
    (6.40, 10.20, "Two. Set haptics to prominent, so you feel it through your jacket."),
    (10.40, 14.10, "Three. Let Ski pilot tap you the way. Left, or right."),
    (14.40, 17.00, "Save this for your next ski trip.")]),
  "resort": (14.0, [
    (0.50, 2.90, "Lay twah valay. Today's best day route."),
    (3.10, 6.60, "Twenty-four runs. Twenty-three lifts. Fifty-four kilometers."),
    (6.80, 9.80, "And ten thousand meters of descent."),
    (11.30, 14.00, "Any resort. One tap. Ski pilot.")]),
  "wrapped": (15.0, [
    (0.20, 1.75, "Your ski day, wrapped."),
    (1.95, 4.05, "You skied thirty-one kilometers."),
    (4.25, 6.35, "You dropped six thousand two hundred meters."),
    (6.55, 8.65, "Seventeen runs."),
    (8.85, 10.95, "Top speed, seventy-one. Easy."),
    (11.15, 12.85, "You're a speed hunter."),
    (13.05, 15.00, "Track yours with Ski pilot.")]),
  "types": (18.0, [
    (0.20, 1.95, "Which skier are you?"),
    (2.10, 4.20, "The map reader. Stops everywhere."),
    (4.35, 6.45, "The first-lift fanatic. Up at five."),
    (6.60, 8.70, "The ah-pray pro. Two runs. Done."),
    (8.85, 10.95, "The speed demon. What slow sign?"),
    (11.10, 13.20, "The one who gets lost. Which lift?"),
    (13.35, 15.45, "The photographer. So many photos."),
    (15.65, 18.00, "Tag yours.")]),
  # quiz: de tijden horen bij promo-quiz.html (T0 = 2.6, elke ronde 4 s: 3 s aftellen, dan het antwoord)
  "quiz": (26.0, [
    (0.15, 2.45, "Guess the ski resort. Ready?"),
    (2.65, 3.55, "Number one."), (5.65, 6.55, "Lay twah valay!"),
    (6.65, 7.55, "Number two."), (9.65, 10.55, "Arlberg!"),
    (10.65, 11.55, "Number three."), (13.65, 14.55, "Zermatt!"),
    (14.65, 15.55, "Number four."), (17.65, 18.55, "Whistler!"),
    (18.65, 19.55, "Last one."), (21.65, 22.55, "Port doo so-lay!"),
    (22.75, 26.00, "How many did you get? Comment your score.")]),
  # zermatt: tijden horen bij promo-zermatt.html (vlucht 3.8–17 s, Italië bij 9.97 s, terug in Zwitserland bij 14.56 s)
  "zermatt": (22.0, [
    (0.10, 2.60, "Can one tap plan a full day, from Switzerland to Italy?"),
    (3.90, 6.60, "Eight thirty, Zermatt. Let's find out."),
    (6.90, 9.85, "Your Watch taps every turn. Phone stays in your pocket."),
    (10.00, 12.35, "And just like that, we're in Italy!"),
    (12.45, 14.45, "Thirty-eight hundred metres up."),
    (14.60, 17.25, "Back to Switzerland, before the lifts close."),
    (17.35, 19.95, "Back by four forty. Seventy-three kilometres!"),
    (20.05, 22.00, "Which resort next? Comment below.")]),
  # before: tijden horen bij promo-before.html (punten van 2,9 s vanaf 2,2 s, vinkje 2,3 s na het begin, slot vanaf 19,6 s)
  "before": (22.0, [
    (0.10, 2.15, "Do this before your ski trip. Save it!"),
    (2.30, 5.05, "One. Plan the trip. Countdown, weather, packing list."),
    (5.20, 7.95, "Two. Save the map offline. No signal? No problem."),
    (8.10, 10.85, "Three. Plan day one, in one tap."),
    (11.00, 13.75, "Four. Make a group, so nobody gets lost."),
    (13.90, 16.65, "Five. Check the snow before you go."),
    (16.80, 19.55, "Six. Turn on fall detection on your Watch."),
    (19.70, 22.00, "Ski pilot does it all. Comment ski!")]),
  # pov: het deel achter een Stitch (promo-pov.html): instellingen 2–6,3 s, stempels op 6,8 / 7,9 / 9,0 s, slot vanaf 10,3 s
  "pov": (13.0, [
    (0.25, 1.95, "Yeah... there's a setting for that."),
    (2.20, 4.20, "Step one. Be honest about your level."),
    (4.35, 6.30, "Step two. Flip this switch."),
    (6.75, 7.85, "Black runs? Nope."),
    (7.90, 8.95, "Moguls? Nope."),
    (9.00, 10.25, "Ice? Still your problem."),
    (10.45, 13.00, "Your knees will thank you. Ski pilot. It's free.")]),
  # tbar: zelfde tijden als pov (promo-tbar.html)
  "tbar": (13.0, [
    (0.25, 1.95, "Snowboarders. Let's talk tee bars."),
    (2.20, 4.20, "Step one. Tell it you snowboard."),
    (4.35, 6.30, "Step two. Flip this switch."),
    (6.75, 7.85, "Tee bars? Nope."),
    (7.90, 8.95, "Cat tracks? Fewer."),
    (9.00, 10.70, "Chairlift exit? Still on you."),
    (10.80, 13.00, "Your legs will thank you. Ski pilot.")]),
  # top5: promo-top5.html (plekken van 3,2 s vanaf 2,2 s; de naam komt 1,1 s na het begin van elke plek)
  "top5": (21.0, [
    (0.20, 2.10, "The five biggest ski areas. Ready?"),
    (2.30, 3.25, "Number five."), (3.35, 5.35, "Mont Blanc, France."),
    (5.50, 6.45, "Number four."), (6.55, 8.55, "Ski ah-mah-day, Austria."),
    (8.70, 9.65, "Tied for second."), (9.75, 11.75, "Port doo so-lay."),
    (11.90, 12.85, "And..."), (12.95, 14.95, "Lay twah valay."),
    (15.10, 16.05, "Number one."), (16.15, 18.15, "The Dolomites. Twelve hundred kilometres!"),
    (18.30, 21.00, "Is yours missing? Comment it below.")]),
  # vs: promo-vs.html (rondes van 3,55 s vanaf 2,1 s; de winnaar 1,75 s na het begin van de ronde; slot vanaf 16,3 s)
  "vs": (20.0, [
    (0.20, 2.00, "Lay twah valay, versus Zermatt."),
    (2.20, 3.80, "Round one. Kilometres of runs."), (3.90, 5.60, "Point, France."),
    (5.75, 7.35, "Round two. Lifts."), (7.45, 9.15, "France again."),
    (9.30, 10.90, "Round three. Highest point."), (11.00, 12.70, "Zermatt strikes back."),
    (12.85, 14.45, "Final round. The day route."), (14.55, 16.25, "Zermatt! It's a tie."),
    (16.40, 20.00, "Two all. You decide. Comment your winner.")]),
  # blue: promo-blue.html (telefoon 2,1–5,9 s, de tocht 6,3–15,4 s, antwoord 15,6 s, slot 18 s)
  "blue": (20.0, [
    (0.15, 2.05, "Lay twah valay, on blue runs only?"),
    (2.25, 4.40, "Level: easy. No reds allowed."),
    (4.50, 6.20, "Courchevel, to Val Thorens."),
    (6.60, 9.20, "Green. Blue. Still no red."),
    (9.70, 12.20, "Three valleys. Six lifts."),
    (12.70, 15.30, "Almost there..."),
    (15.65, 17.95, "Yes! Eight runs. Zero reds."),
    (18.10, 20.00, "Which resort next?")]),
  # niseko: promo-niseko.html (zelfde tijdlijn als zermatt; naar Hanazono rond 7,8 s, terug rond 12,9 s)
  "niseko": (22.0, [
    (0.10, 2.60, "Can one tap plan a ski day in Japan?"),
    (3.90, 6.40, "Eight thirty, in Niseko. Let's see."),
    (6.55, 7.75, "First, Hirafu."),
    (7.85, 10.20, "Then over to Hanazono."),
    (10.40, 12.75, "Nineteen runs. Nineteen lifts."),
    (12.95, 17.25, "And back, just in time for lunch."),
    (17.35, 19.95, "Done by ten past one. Ramen time."),
    (20.05, 22.00, "Which resort next? Comment below.")]),
  # space: promo-space.html (de zoom 0–12,2 s, de landing op 12,4 s)
  "space": (16.0, [
    (0.05, 2.50, "Two thousand four hundred ski areas. Where do we land?"),
    (2.90, 4.50, "Europe."),
    (4.80, 6.00, "The Alps."),
    (6.20, 7.70, "Switzerland."),
    (8.00, 10.20, "Getting close..."),
    (12.45, 14.60, "Zermatt! The Matterhorn run."),
    (14.70, 16.00, "Where next?")]),
  # blue2: de korte versie voor Shorts (promo-blue2.html): geen titelbeeld vooraf, het antwoord is het laatste beeld
  "blue2": (16.6, [
    (0.05, 1.95, "Lay twah valay, on blue runs only?"),
    (2.00, 3.90, "Level: easy. No reds allowed."),
    (4.10, 6.60, "Courchevel, to Val Thorens."),
    (7.00, 9.40, "Green. Blue. Still no red."),
    (9.80, 12.00, "Three valleys. Six lifts."),
    (12.20, 13.60, "Almost there..."),
    (13.85, 15.40, "Yes! Zero reds."),
    (15.50, 16.60, "Which resort next?")]),
  # chat: promo-chat.html; een chat lees je, dus alleen de slotzin is gesproken. De plopjes staan op de tijden van MSGS.
  "chat": (22.5, [
    (19.85, 22.50, "Stop losing your friends. Ski pilot. It's free.")]),
  # sun: promo-sun.html (de dag 1–9,2 s, tussenzin 9,4 s, schakelaar om op 12,4 s, slot 15,4 s)
  "sun": (18.0, [
    (0.20, 2.20, "Skiing in the shade all day?"),
    (2.70, 5.60, "Watch the sun move across the mountain."),
    (6.00, 9.10, "Morning sun here. Afternoon sun there."),
    (9.50, 11.00, "Ski pilot knows where it is."),
    (11.20, 12.40, "So flip one switch."),
    (12.70, 15.20, "And your whole day chases the sun."),
    (15.60, 18.00, "Ski pilot. Chase the sun.")]),
  # arlberg: promo-arlberg.html (zelfde tijdlijn als zermatt; Zürs ±6,3 s, Zug ±7,8 s, de ring rond ±9 s, Stuben ±11,3 s)
  "arlberg": (22.0, [
    (0.10, 2.60, "Can one tap find the legendary White Ring?"),
    (3.90, 6.10, "Eight thirty, in Leck. Let's see."),
    (6.30, 8.80, "Zurs. Tsoog. Looking good."),
    (9.00, 11.10, "The White Ring: done. Before lunch."),
    (11.40, 14.30, "Then a bonus lap, to Stuben and Saint Anton."),
    (14.60, 17.25, "And back to Leck."),
    (17.35, 19.95, "Fifty-one kilometres. Twenty-five lifts. One tap."),
    (20.05, 22.00, "Which resort next? Comment below.")]),
}
# Geluidseffecten per video: (soort, tijdstip). Met code gemaakt, geen bestanden.
SFX = {"quiz": [("tick", 2.6 + i * 4 + k) for i in range(5) for k in range(3)] + [("ding", 2.6 + i * 4 + 3) for i in range(5)] + [("ding", 22.7)],
       "zermatt": [("tick", 1.12), ("whoosh", 2.55), ("tick", 7.3), ("tick", 7.46), ("tick", 7.62), ("tick", 8.3), ("tick", 8.46), ("tick", 8.62),
                   ("ding", 9.97), ("whoosh", 14.4), ("ding", 17.35), ("whoosh", 19.9)],
       "before": [("whoosh", 1.9)] + [("tick", 2.2 + i * 2.9 + 2.3) for i in range(6)] + [("ding", 19.65)],
       "pov": [("tick", 3.3), ("tick", 5.2), ("thud", 6.8), ("thud", 7.9), ("thud", 9.0), ("ding", 10.35)]}
SFX["tbar"] = SFX["pov"]
SFX["vs"] = [("whoosh", 1.85)] + [("thud", 2.1 + i * 3.55) for i in range(4)] + [("ding", 2.1 + i * 3.55 + 1.75) for i in range(4)] + [("ding", 16.35)]
SFX["blue"] = [("tick", 3.2), ("whoosh", 5.8), ("ding", 15.6), ("whoosh", 17.85)]
SFX["chat"] = [("pop", t) for t in (0.3, 1.4, 2.5, 3.6, 4.9, 6.3, 7.5, 8.7, 10.2, 11.4, 12.5, 13.8, 15.9, 17.3, 18.2)] + [("tick", 19.0), ("ding", 13.8), ("whoosh", 19.5)]
SFX["sun"] = [("whoosh", 0.9), ("tick", 12.4), ("ding", 12.9), ("whoosh", 15.2)]
SFX["arlberg"] = [("tick", 1.12), ("whoosh", 2.55), ("ding", 9.0), ("ding", 17.35), ("whoosh", 19.9)]
SFX["blue2"] = [("tick", 1.6), ("whoosh", 3.5), ("ding", 13.8)]
SFX["space"] = [("whoosh", 0.0), ("tick", 2.9), ("tick", 4.8), ("tick", 6.2), ("tick", 8.0), ("whoosh", 11.6), ("ding", 12.4)]
SFX["niseko"] = [("tick", 1.12), ("whoosh", 2.55), ("ding", 7.8), ("ding", 17.35), ("whoosh", 19.9)]
SFX["top5"] = [("whoosh", 1.9)] + [(k, 2.2 + i * 3.2 + d) for i in range(5) for k, d in (("tick", .25), ("tick", .65), ("thud", 1.1))] + [("ding", 16.1), ("ding", 18.2)]
WANT = args[1:] or list(SCRIPTS)
k = Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))

def trim(x, sr, thr=0.012):
    """Stilte aan begin en eind weghalen, met een heel korte in- en uitloop tegen tikken."""
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    a, b = max(0, idx[0] - int(.01 * sr)), min(len(x), idx[-1] + int(.04 * sr)); x = x[a:b].copy()
    n = int(.008 * sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x

def say(text, speed):
    x, sr = k.create(text, voice=VOICE, speed=speed, lang="en-us"); return trim(np.asarray(x, dtype=np.float32), sr), sr

run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)
bad = 0
for name in WANT:
    DUR, LINES = SCRIPTS[name]
    # Elke zin begint bij zijn scène (of direct na de vorige zin als die uitloopt). Past een zin niet voor de volgende scène,
    # dan gaat alleen die zin iets vlotter, tot hooguit MAXSPEED.
    clips, at, plan = [], 0.0, []
    for a, b, text in LINES:
        start = max(a, at); sp = 1.05; x, sr = say(text, sp)
        while start + len(x) / sr > b and sp < MAXSPEED: sp = round(sp + .05, 2); x, sr = say(text, sp)
        end = start + len(x) / sr; plan.append((start, end, a, b, sp, text)); clips.append((start, x)); at = end + GAP
    out = np.zeros(int(DUR * sr), dtype=np.float32)
    for start, x in clips:
        i = int(start * sr); x = x[:max(0, len(out) - i)]; out[i:i + len(x)] += x
    out = out / (float(np.max(np.abs(out))) or 1.0) * 0.82
    for kind, t0 in SFX.get(name, []):                                       # effecten onder de stem
        n = int({"tick": .12, "whoosh": .8, "thud": .35, "pop": .16}.get(kind, .9) * sr); tt = np.arange(n) / sr
        if kind == "whoosh":                                                 # ruis die aanzwelt en wegsterft, met een lowpass die meeloopt
            rng = np.random.default_rng(int(t0 * 100)); nz = rng.standard_normal(n); env = np.sin(np.pi * tt / tt[-1]) ** 2; fx = np.zeros(n); y = 0.0
            for j in range(n): a = .02 + .25 * env[j]; y += a * (nz[j] - y); fx[j] = y
            fx = fx / (np.max(np.abs(fx)) or 1) * env * .3
        elif kind == "pop": fx = np.sin(2 * np.pi * (420 + 500 * np.minimum(1, tt / .05)) * tt) * np.exp(-tt / .04) * .42   # het plopje van een bericht (toon die omhoog glijdt)
        elif kind == "thud": fx = (np.sin(2 * np.pi * (70 + 60 * np.exp(-tt / .03)) * tt) * np.exp(-tt / .07) + np.random.default_rng(7).standard_normal(n) * np.exp(-tt / .008) * .25) * .5   # doffe stempelklap
        elif kind == "tick": fx = (np.sin(2 * np.pi * 1500 * tt) * .6 + np.sin(2 * np.pi * 2300 * tt) * .3) * np.exp(-tt / .015) * .32
        else: fx = sum(np.sin(2 * np.pi * f * tt) * w for f, w in [(1318.5, .5), (1975.5, .3), (2637, .15)]) * np.exp(-tt / .28) * .34   # een heldere "ding" (E6, B6)
        i = int(t0 * sr); fx = fx[:max(0, len(out) - i)].astype(np.float32); out[i:i + len(fx)] += fx
    out = out / max(1.0, float(np.max(np.abs(out))) / 0.92)                 # luid maar zonder vervorming
    print(f"{name}: stem {VOICE}, {DUR:.0f} s")
    for start, end, a, b, sp, text in plan:
        late = end > b + .15 or end > DUR; bad += late
        print(f"  {start:5.2f}–{end:5.2f} s  (scène {a:5.2f}–{b:5.2f}, tempo {sp})  {text}" + ("   << LOOPT UIT" if late else ""))
    base = os.path.join(ROOT, "store/video", f"skipilot-promo-{name}-en")
    sf.write(base + "-voice.wav", out, sr)
    run("-i", base + "-voice.wav", "-ar", "44100", "-b:a", "192k", base + "-voice.mp3")
    if os.path.exists(base + ".mp4"):
        run("-i", base + ".mp4", "-i", base + "-voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", base + "-voiced.mp4")
print(f"{bad} zinnen lopen uit hun scène" if bad else "alle zinnen passen in hun scène")
