#!/usr/bin/env python3
"""Zet de donkere 3D-film in elkaar: afwerking, overgangen, teksten en geluid.

  ~/bl/v/bin/python tools/promo-night-mix.py <map met EXR> <map met tekst-PNG's> <uit.mp4> [muziek.wav]     Omgeving: FILM=night, lastlift, whiteout, unfold, friends, sun3d, paper, real, easy, follow, onemore, lunch, wild of herd, SIZE=1080, STEP=1 (3 = proef: elk derde beeld staat dan 3 keer)
"""
import json, os, subprocess, sys
import cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from promo_night_grade import daylight, grade, load, rays
ex, tx, out = sys.argv[1:4]; mus = sys.argv[4] if len(sys.argv) > 4 else None; FPS = 30; W = int(os.environ.get("SIZE", 1080)); H = W * 16 // 9; STEP = int(os.environ.get("STEP", 1)); cv2.setNumThreads(1)
FILM = os.environ.get("FILM", "night"); SH = dict(night=[("p0", 72), ("m1", 114), ("m2", 90), ("p1", 288), ("m3", 132)], lastlift=[("r0", 66), ("l1", 93), ("l2", 75), ("r1", 282), ("c1", 72), ("c2", 156)], whiteout=[("w1", 582), ("w2", 162)], unfold=[("u0", 90), ("u1", 225), ("u2", 240), ("u3", 165)], friends=[("f0", 90), ("f1", 225), ("f2", 240), ("f3", 165)], sun3d=[("g0", 90), ("g1", 225), ("g2", 240), ("g3", 165)], paper=[("w", 660)], real=[("r", 600)], easy=[("e1", 228), ("rw", 36), ("e2", 336)], follow=[("f1", 312), ("f2", 288)], herd=[("ha", 81), ("hb", 87), ("hc", 96), ("hd", 93), ("he", 78), ("hf", 75), ("hg", 60), ("hh", 138), ("hi", 114), ("hj", 90), ("hk", 150)], wild=[("wa", 90), ("wb", 96), ("wc", 108), ("wd", 102), ("we", 66), ("wf", 66), ("wg", 114), ("wh", 90), ("wi", 108)], lunch=[("h1", 216), ("hk", 36), ("h2", 162), ("h3", 186)], onemore=[("o1", 216), ("ok", 42), ("o2", 138), ("o3", 204)])[FILM]; F = [(g, i, n) for g, n in SH for i in range(n)]
if FILM == "whiteout": from promo_fog import fog
def zoomblur(x, k):                                         # naar voren schieten: uitgesmeerd vanuit het midden
    h, w = x.shape[:2]; o = 0; n = 14
    for j in range(n): s = 1 + k * j / n; M = np.float32([[s, 0, w / 2 * (1 - s)], [0, s, h * .45 * (1 - s)]]); o = o + cv2.warpAffine(x, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o / n
RUIS = {}
def lens(y, u):                                             # sneeuw op de cameralens: natte klodders met onscherpe rand
    h, w = y.shape[:2]
    if "a" not in RUIS:
        r = np.random.default_rng(6); q = lambda n: cv2.resize(r.random((n * 16 // 9, n)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); b = .50 * q(4) + .28 * q(10) + .14 * q(26) + .08 * q(80); b = (b - b.min()) / (b.max() - b.min()); s = np.sort(b[::9, ::9].ravel()); RUIS["d"] = b; RUIS["s"] = s; RUIS["t"] = .5 * q(60) + .5 * q(220)
        RUIS["a"] = 1
    b, s = RUIS["d"], RUIS["s"]; th = s[int((1 - min(u, .999)) * (len(s) - 1))]; a = np.clip((b - th) / .045, 0, 1); a = cv2.GaussianBlur(a, (0, 0), w * .006); dik = np.clip((b - th) / .30, 0, 1); c = (205 + 38 * dik + 22 * (RUIS["t"] - .5))[..., None] * np.array([.955, .985, 1.03], np.float32); a = (a * (.80 + .20 * dik))[..., None]
    return cv2.GaussianBlur(y, (0, 0), w * .004 * min(1, u * 2)) * (1 - a) + c * a
def band(y, k, u):                                          # terugspoelende videoband: schuivende lijnen, kleurranden en ruisstrepen
    h, w = y.shape[:2]; r = np.random.default_rng(k); m = 90; dx = (r.normal(0, 1, m) * (r.random(m) < .35)).astype(np.float32) * w * .030 * u; dx = np.interp(np.arange(h), np.linspace(0, h, m), dx).astype(np.float32); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X = X + dx[:, None] + w * .006 * np.sin(Y / h * 40 + k); o = np.stack([cv2.remap(y[..., c].astype(np.float32), X + (c - 1) * w * .007 * u, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for c in range(3)], -1)
    g = o.mean(-1, keepdims=True); o = g + (o - g) * (1 - .35 * u); o = o * (1 - .13 * u * (np.arange(h) // max(1, h // 480) % 2)[:, None, None])
    for j in range(3): c = ((k * .047 + j * .37) % 1.15 - .07) * h; d = np.exp(-((np.arange(h) - c) / (h * .013)) ** 2)[:, None]; n = cv2.resize(r.random((h // 4, w // 26)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST); o = o + (d * (n > .55) * 150 * u)[..., None]
    return o
def one(k):
    g, i, n = F[k]; rw = g == "rw"; j0 = i
    if rw: q = i / (n - 1); g, i, n = "e1", int(round(227 - 219 * (.35 * q + .65 * q * q * (3 - 2 * q)))), 228               # deel 1 achterstevoren
    if FILM == "lunch" and g == "hk": q = i / (n - 1); g, i, n = "h1", int(round(215 - 205 * (.35 * q + .65 * q * q * (3 - 2 * q)))), 216        # de dichte hut achterstevoren: de sneeuw schuift weer het dak op
    hk = FILM == "lunch" and g == "h1" and k >= 216
    if FILM == "paper": i = i * 12 // 30                    # stop-motion: 12 standen per seconde, elke stand blijft 2 of 3 beelden staan
    x = fog(f"{ex}/{g}-{i // STEP * STEP:04d}.exr", 1).astype(np.float32) if FILM == "whiteout" else load(f"{ex}/{g}-{i // STEP * STEP:04d}.exr"); e = n - 1 - i
    if g == "m2" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .9 * u) * (1 + 1.6 * u) + np.array([.55, .30, .05]) * u ** 2       # de route in duiken
    if g == "p1" and i < 8: u = (1 - i / 8) ** 2; x = zoomblur(x, .55 * u) + np.array([.9, .5, .1]) * u ** 2
    if g == "p1" and e < 8: u = (1 - e / 8) ** 2; x = x * (1 + 1.2 * u) + np.array([.9, .5, .16]) * u
    if g == "m3" and i < 12: u = (1 - i / 12) ** 2; x = zoomblur(x, .35 * u) + np.array([.9, .5, .16]) * u
    if g == "p0": x = x * min(1, (i + 3) / 8) * min(1, e / 5)
    if g == "m1": x = x * min(1, (i + 2) / 8)
    if g == "r0": x = x * min(1, (i + 4) / 7); x = zoomblur(x, .5 * (1 - e / 7) ** 2) if e < 7 else x
    if g == "l1" and i < 8: x = zoomblur(x, .35 * (1 - i / 8) ** 2)
    if g == "l2" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .9 * u) * (1 + 1.6 * u) + np.array([.55, .30, .05]) * u ** 2
    if g == "r1" and i < 8: u = (1 - i / 8) ** 2; x = zoomblur(x, .55 * u) + np.array([.9, .5, .1]) * u ** 2
    if g == "w1": x = x * min(1, (i + 3) / 8)
    if g == "w1" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .5 * u) * (1 + 1.2 * u) + np.array([.9, .55, .40]) * u ** 2
    if g == "w2" and i < 16: u = (1 - i / 16) ** 2; x = zoomblur(x, .25 * u) + np.array([.9, .55, .40]) * u
    if g == "c1" and e < 7: x = x * (e / 7) ** 1.5                                                                    # lampen uit, even donker
    if g == "c2": x = x * min(1, (i + 1) / 26) ** 1.4
    if FILM == "unfold":
        if g == "u0" and e < 6: x = zoomblur(x, .45 * (1 - e / 6) ** 2)
        if g == "u1" and i < 7: x = zoomblur(x, .35 * (1 - i / 7) ** 2)
        if g == "u1" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .9 * u) * (1 + 1.2 * u) + np.array([.9, .52, .12]) * u ** 2
        if g == "u2" and i < 8: u = (1 - i / 8) ** 2; x = zoomblur(x, .55 * u) + np.array([.9, .52, .12]) * u ** 2
        if g == "u2" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .5 * u) * (1 + 1.4 * u) + np.array([1.2, .85, .5]) * u ** 2
        if g == "u3" and i < 14: u = (1 - i / 14) ** 2; x = zoomblur(x, .3 * u) + np.array([1.2, .85, .5]) * u
        y = daylight(x.astype(np.float32), k, (W, H), json.load(open(f"{ex}/{g}-{i // STEP * STEP:04d}.json"))["sun"]).astype(np.float32)
    elif FILM == "friends":
        P = np.array([.9, .45, .55]); G = np.array([.95, .55, .12])
        if g == "f0" and i < 6: x = x * (i + 2) / 8
        if g == "f0" and e < 7: x = zoomblur(x, .45 * (1 - e / 7) ** 2)
        if g == "f1" and i < 8: x = zoomblur(x, .35 * (1 - i / 8) ** 2)
        if g == "f1" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .9 * u) * (1 + 1.1 * u) + G * u ** 2
        if g == "f2" and i < 8: u = (1 - i / 8) ** 2; x = zoomblur(x, .55 * u) + G * u ** 2
        if g == "f2" and e < 8: u = (1 - e / 8) ** 2; x = zoomblur(x, .5 * u) * (1 + .8 * u) + P * .7 * u ** 2
        if g == "f3" and i < 10: u = (1 - i / 10) ** 2; x = zoomblur(x, .3 * u) + P * .7 * u
        y = daylight(x.astype(np.float32), k, (W, H), None if g == "f3" else json.load(open(f"{ex}/{g}-{i // STEP * STEP:04d}.json"))["sun"]).astype(np.float32)     # f3: de zon staat buiten beeld
    elif FILM == "sun3d":
        A = np.array([.95, .60, .20]); I = np.array([.55, .70, 1.])
        cold = 1. if g == "g0" else np.clip(1 - (i - 44) / 8, 0, 1) if g == "g2" else 0.                               # in de schaduw kouder en iets donkerder, vanaf 12,0 s warm
        x = x * (1 + cold * (np.array([.80, .95, 1.12]) - 1)) * (1 + (1 - cold) * (g in ("g2", "g3")) * (np.array([1.06, 1., .93]) - 1))
        if g == "g0" and i < 6: x = x * (i + 2) / 8
        if g == "g0" and e < 7: x = zoomblur(x, .45 * (1 - e / 7) ** 2)
        if g == "g1" and i < 8: x = zoomblur(x, .35 * (1 - i / 8) ** 2)
        if g == "g1" and e < 9: u = (1 - e / 9) ** 2; x = zoomblur(x, .9 * u) * (1 + 1.1 * u) + A * u ** 2
        if g == "g2" and i < 8: u = (1 - i / 8) ** 2; x = zoomblur(x, .55 * u) + I * .5 * u ** 2
        if g == "g2" and 43 <= i < 66: u = (i - 42) / 3 if i < 45 else (1 - (i - 45) / 21) ** 2; x = zoomblur(x, .16 * u) * (1 + .55 * u) + A * .35 * u     # de zon breekt door
        if g == "g2" and e < 8: u = (1 - e / 8) ** 2; x = zoomblur(x, .5 * u) * (1 + .8 * u) + A * .7 * u ** 2
        if g == "g3" and i < 10: u = (1 - i / 10) ** 2; x = zoomblur(x, .3 * u) + A * .7 * u
        y = daylight(x.astype(np.float32), k, (W, H), json.load(open(f"{ex}/{g}-{i // STEP * STEP:04d}.json"))["sun"]).astype(np.float32)
    elif FILM in ("real", "easy", "follow", "onemore", "lunch", "wild", "herd"):                                    # helmcamera: licht bolle lens, natuurlijke kleur
        global LENS
        if "LENS" not in globals(): h, w = x.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u, v = (X - w / 2) / (h / 2), (Y - h / 2) / (h / 2); q = (1 + .09 * (u * u + v * v)) / (1 + .09 * (1 + (w / h) ** 2)); LENS = (u * q * h / 2 + w / 2, v * q * h / 2 + h / 2)
        y = grade(x if FILM in ("wild", "herd") else cv2.remap(x, *LENS, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), k, (W, H), 1.10, .28, .20, 1.03).astype(np.float32); y = y + (y - cv2.GaussianBlur(y, (0, 0), 1.1 * W / 1080)) * .35
        if g == "e1" and i >= 215: y = lens(y, .10 + .62 * min(1, (i - 214) / 4) + .28 * max(0, i - 218) / 9)
        if rw: y = band(y, k, min(1, (j0 + 1) / 3))
        if FILM == "onemore" and (g == "o2" and i < 8 or g == "ok" and e < 3): u = (1 - i / 8) ** 1.6 if g == "o2" else (3 - e) / 3 * .7; y = y + (np.array([255, 214, 140]) - y) * u * .8          # gouden flits naar de tweede kans
        if hk: y = band(y, k, .8 * min(1, (j0 + 1) / 3)); u = max(0, (j0 - 32) / 3) * .7; y = y + (np.array([255, 214, 140]) - y) * u * .8
        if FILM == "lunch" and g == "h2" and i < 9: y = y + (np.array([255, 214, 140]) - y) * (1 - i / 9) ** 1.6 * .8          # gouden flits naar de zon
        if FILM == "follow" and (g == "f2" and i < 9 or g == "f1" and e < 3): u = (1 - i / 9) ** 1.6 if g == "f2" else (3 - e) / 3 * .7; y = y + (np.array([255, 214, 140]) - y) * u * .8          # gouden flits naar deel twee
        if g == "e2" and i < 7: u = 1 - i / 7; y = band(y, k, u) + 95 * u * u
    elif FILM == "paper": y = grade(x, i, (W, H), 1.32, .42, .22, 1.08).astype(np.float32)
    else: y = grade(x, k, (W, H)).astype(np.float32)
    t = cv2.imread(f"{tx}/{k:04d}.png", cv2.IMREAD_UNCHANGED)
    if t is not None:
        if t.shape[1] != W: t = cv2.resize(t, (W, H), interpolation=cv2.INTER_AREA)
        a = t[:, :, 3:].astype(np.float32) / 255; y = y * (1 - a) + t[:, :, 2::-1] * a
    return np.clip(y + .5, 0, 255).astype(np.uint8).tobytes()
if __name__ == "__main__":
    c = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + (["-i", mus, "-c:a", "aac", "-b:a", "192k", "-shortest"] if mus else [])
    p = subprocess.Popen(c + ["-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "24M", "-bufsize", "48M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with (ProcessPoolExecutor if FILM == "whiteout" else ThreadPoolExecutor)(4) as q:
        for b in range(0, len(F), 24): [p.stdin.write(x) for x in q.map(one, range(b, min(b + 24, len(F))))]
    p.stdin.close(); sys.exit(p.wait())
