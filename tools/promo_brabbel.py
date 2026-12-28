"""Wie zegt wat en wanneer in de sketch "The lost skier": gedeeld door de poppen (mondstand), de ondertitels en de stemmen, zodat alles gelijk loopt. Verzonnen brabbeltaal."""
import re
import numpy as np
LIJN = [("verteller", .30, 1.55, "Here we see the lost skier."), ("verteller", 1.85, 2.75, "In the wild."), ("verteller", 3.30, 4.70, "He has passed this tree"), ("verteller", 4.85, 5.65, "four times."), ("verteller", 6.40, 7.45, "He studies the map."), ("rood", 7.50, 8.05, "hmm hm hmm"), ("verteller", 8.10, 9.15, "It is upside down."), ("rood", 9.32, 9.75, "MMFF"), ("rood", 10.12, 10.42, "HUH"), ("verteller", 10.55, 11.30, "When threatened,"), ("verteller", 11.40, 12.25, "he makes himself big."), ("rood", 11.0, 12.35, "RAAAH AAAH"), ("rood", 12.42, 12.62, "oh"), ("verteller", 13.30, 14.25, "He calls for his herd."), ("rood", 14.32, 15.15, "HELLOOO"), ("verteller", 16.05, 17.25, "The herd is having lunch."), ("marmot", 17.85, 18.35, "hmpf"), ("rood", 19.25, 19.55, "ooh"), ("verteller", 19.75, 20.15, "And then…"), ("verteller", 20.55, 21.25, "evolution."), ("rood", 22.0, 22.5, "WOOHOO"), ("verteller", 22.85, 23.75, "Magnificent."), ("marmot", 25.0, 25.35, "hm")]
KL = "aeiou"
def lettergrepen(w, a, b, tx):                              # (begin, eind, klinker, medeklinker, nadruk) per lettergreep
    q = re.findall(r"([bcdfghjklmnpqrstvwxz]*)([aeiouy]+|mm+|m+(?=\b|f|p))", tx.lower()); r = np.random.default_rng(len(tx) * 7 + int(a * 100)); n = max(1, len(q)); g = np.array([1.5 if len(v) > 2 else 1. for _, v in q] or [1.]) * r.uniform(.8, 1.25, n); g[-1] *= 1.45; e = a + np.r_[0, np.cumsum(g) / g.sum()] * (b - a)
    return [(e[i], e[i + 1], ("m" if q[i][1][0] == "m" else q[i][1][0].replace("y", "i")) if q else "a", (q[i][0][-1:] if q else ""), float(r.uniform(.6, 1.))) for i in range(n)]
OPEN = dict(a=.95, e=.55, i=.35, o=.80, u=.45, m=.04); WIJD = dict(a=1.1, e=1.25, i=1.35, o=.70, u=.55, m=.9)
def mond(w, t):                                             # opening en breedte van de mond
    for v, a, b, tx in LIJN:
        if v == w and a - .05 <= t <= b + .08:
            for p, q, k, c, s in lettergrepen(v, a, b, tx):
                if p - .03 <= t <= q + .03: x = min(1, max(0, (t - p + .03) / .06)) * min(1, max(0, (q + .03 - t) / .07)); lang = tx.isupper(); return OPEN[k] * x * (1.15 if lang else .75), WIJD[k]
    return 0., 1.
