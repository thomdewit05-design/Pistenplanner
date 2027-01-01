#!/usr/bin/env python3
"""Stemmen van de sketch "The herd": wie zegt wat en wanneer. Verzonnen brabbeltaal, uitgesproken door het gratis stemmodel Kokoro (Apache 2.0; model staat niet in het project).
  python3 tools/promo_herd_stem.py <map met kokoro-v1.0.onnx en voices-v1.0.bin> <uitmap> [verteller-stem]     schrijft per zin een wav en tools/promo_herd_mond.json
De poppen lezen alleen het json-bestand (mondstand per beeld, uit het echte geluid), zodat de rendercomputers het stemmodel niet nodig hebben: mond(wie, t) -> (opening, breedte).
"""
import json, os
import numpy as np
_J = os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo_herd_mond.json"); DUR = 35.4
# (wie, begin, eind, klanken in IPA, ondertitel)
LIJN = [
 ("verteller", .20, 2.45, "ðə ˈmɜːbəl, vɪz ˈɹɛdəlɪ tə ˈluːv.", "The herd is ready to leave."),
 ("verteller", 2.90, 5.30, "ɪt ɐz bɪn ˈɹɛdəl, fɔː ˈfɔːbli ˈmɪnɒks.", "It has been ready for forty minutes."),
 ("geel", 5.68, 6.22, "mˈʌmf! mˈʌmf!", ""),
 ("verteller", 6.30, 7.95, "wˈɒn ɐ ˈlɒbst hɪz ˈɡlʌmf.", "One has lost his glove."),
 ("geel", 8.10, 8.52, "mˈʌmf?", ""),
 ("rood", 8.85, 9.35, "ˈʌːm…", ""),
 ("verteller", 9.45, 11.20, "wˈɒn tə ˈpuːb. ɐˈɡuːn.", "One needs to pee. Again."),
 ("blauw", 11.22, 11.75, "ˈoʊːːh nˈoʊː.", ""), ("roze", 11.26, 11.75, "ˈʌːːɡh.", ""), ("groen", 11.3, 11.8, "ˈɔːːh.", ""),
 ("verteller", 12.10, 14.35, "æt ˈlɑːsk. ðə ˈmɜːbəl, ˈmuːbz!", "At last. The herd moves."),
 ("verteller", 14.65, 15.80, "ˈfɔː ˈmiːbəz.", "Four metres."),
 ("rood", 15.95, 16.25, "ˈoʊ!", ""), ("geel", 16.13, 16.43, "ˈʌmf!", ""), ("groen", 16.31, 16.63, "ˈaʊ!", ""), ("roze", 16.47, 16.77, "ˈiːp!", ""), ("blauw", 16.63, 17.00, "nˈoʊ!", ""),
 ("verteller", 17.20, 18.85, "ˈstɑːtəl. ɪt ˈskæbəz.", "Startled, it scatters."),
 ("blauw", 19.05, 19.92, "wˈɛə ˈɑː ˈjuːbi?!", "“Where are you?!”"),
 ("roze", 20.00, 20.88, "aɪm æt ðə ˈtɹuːb!", "“At the tree!”"),
 ("geel", 20.94, 21.58, "wˈɪbʃ ˈtɹuːb?!", "“Which tree?!”"),
 ("rood", 21.64, 22.38, "ðˈə ˈtɹuːːb!", "“THE TREE!”"),
 ("marmot", 23.15, 23.55, "ˈhʌm.", ""),
 ("marmot", 23.82, 24.40, "ˈhʌːːf.", ""),
 ("verteller", 24.70, 26.85, "wˈɒn ˈtæbz, ɐ ˈmiːbɪŋ ˈpɔɪb.", "One taps a meeting point."),
 ("roze", 27.55, 28.35, "wˈuː ˈhuːː!", ""), ("geel", 27.80, 28.50, "ˈheɪː!", ""), ("groen", 28.02, 28.7, "ˈjɛɪː!", ""),
 ("verteller", 28.75, 30.50, "ɹiːˈjuːbəl. ˈbjuːbəfəl.", "Reunited. Beautiful."),
 ("rood", 31.25, 31.75, "ˈʌːm…", ""), ("rood", 31.80, 32.55, "aɪ ˈniːb tə ˈpuːb.", "“I need to pee.”"),
 ("blauw", 32.60, 33.45, "nˈoʊːːː!", ""), ("geel", 32.64, 33.4, "ˈʌːːːɡh!", ""), ("groen", 32.68, 33.5, "ˈɔːːːh!", ""), ("roze", 32.63, 33.4, "ˈoʊːːː!", "")]
# stem, toonhoogte (1 = zoals het model), volume, plaats links-rechts
WIE = dict(verteller=("bm_george", .95, 1., 0.), rood=("am_puck", 1.14, .85, -.1), geel=("am_eric", 1.20, .8, .25), groen=("am_onyx", .94, .8, .1), blauw=("am_fenrir", 1.02, .85, -.3), roze=("af_bella", 1.14, .8, .3), marmot=("bm_lewis", .92, .8, .2))
_M = None
def mond(w, t):                                             # 60 standen per seconde
    global _M
    if _M is None: _M = json.load(open(_J)) if os.path.exists(_J) else {}
    d = _M.get(w)
    if d is None or t < 0: return 0., 1.
    i = min(t * 60, len(d["o"]) - 1.001); a = int(i); u = i - a; return d["o"][a] * (1 - u) + d["o"][a + 1] * u, d["b"][a] * (1 - u) + d["b"][a + 1] * u
if __name__ == "__main__":
    import sys, soundfile as sf
    from scipy.signal import resample_poly, butter, sosfiltfilt
    from kokoro_onnx import Kokoro
    K = Kokoro(f"{sys.argv[1]}/kokoro-v1.0.onnx", f"{sys.argv[1]}/voices-v1.0.bin"); uit = sys.argv[2]; os.makedirs(uit, exist_ok=True); alt = sys.argv[3] if len(sys.argv) > 3 else None; M = {}
    def knip(x, sr): e = np.convolve(np.abs(x), np.ones(240) / 240, "same"); k = np.where(e > .02 * e.max())[0]; return x[max(0, k[0] - 240):k[-1] + 600]
    for n, (w, a, b, ipa, tx) in enumerate(LIJN):
        st, p, vol, pan = WIE[w]; st = alt if alt and w == "verteller" else st; f = lambda v: knip(K.create(ipa, voice=st, speed=float(v), lang="en-gb" if st[0] == "b" else "en-us", is_phonemes=True)[0], 24000)
        v = 1.
        for _ in range(3):
            x = f(v); d = len(x) / 24000 / p
            if abs(d - (b - a)) < .06: break
            v = float(np.clip(v * d / (b - a), .6, 1.7))
        x = resample_poly(x, int(2000 / p), 1000); x = x / np.abs(x).max() * .9; sf.write(f"{uit}/{n:02d}-{w}.wav", x.astype(np.float32), 48000); print(f"{n:02d} {w:10s} {a:5.2f} gevraagd {b - a:.2f} kreeg {len(x) / 48000:.2f} snelheid {v:.2f}  {tx}")
        e = sosfiltfilt(butter(2, 11, fs=48000, output="sos"), np.abs(x)); e = np.clip(e / np.percentile(e, 96), 0, 1); q = M.setdefault(w, dict(o=np.zeros(int(DUR * 60) + 2), b=np.ones(int(DUR * 60) + 2)))
        for i in range(int(len(x) / 800) + 1):
            s = x[max(0, i * 800 - 900):i * 800 + 900]; k = int(a * 60) + i
            if k >= len(q["o"]) or len(s) < 400: continue
            P = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; F = np.fft.rfftfreq(len(s), 1 / 48000); hi = P[(F > 1500) & (F < 3500)].sum() / (P[(F > 200) & (F < 3500)].sum() + 1e-9); q["o"][k] = max(q["o"][k], float(e[min(i * 800, len(e) - 1)]) ** .8); q["b"][k] = float(np.clip(.72 + 2.2 * hi, .7, 1.3))
    if not alt: json.dump({w: {k: [round(float(z), 3) for z in np.convolve(v, [.25, .5, .25], "same")] for k, v in d.items()} for w, d in M.items()}, open(_J, "w"), separators=(",", ":"))
