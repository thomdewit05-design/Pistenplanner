#!/usr/bin/env python3
"""3D-film "Whiteout" (Instagram), deel 3 na promo-night.py en promo-lastlift.py: de mist slokt je op en alleen de gouden lijn wijst de weg.

  ~/bl/v/bin/python tools/promo-whiteout.py <map> stills w1:3.0 w2:2     zelfde opdrachten en omgeving als promo-night.py

Shots: w1 de hele afdaling in één keer (helder, mistmuur, stilstand, de lijn, onder de wolken uit), w2 de top boven de wolkenzee.
De beelden zelf zijn helder. Elk EXR bewaart ook de afstand (Mist) en het eigen licht (Emission) per punt, en een .json met de camera;
tools/promo_fog.py zet daar de bewegende mist in. Zo is de mist bij te stellen zonder opnieuw te renderen.
"""
import importlib.util, json, os
_s = importlib.util.spec_from_file_location("lastlift", os.path.join(os.path.dirname(os.path.abspath(__file__)), "promo-lastlift.py")); L_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(L_)
globals().update({k: v for k, v in vars(L_).items() if not k.startswith("__")})
N.SHOTS = SHOTS = dict(w1=19.4, w2=5.4); N.MOVE = N.MOVE + ("band",); BASE = 298.             # plek waar je onder de wolken uitkomt

def track():
    s = SS; ph = .16 * np.sin(s / 15.) * sig((s - 8) / 5) * (1 - sig((s - 95) / 6)) + .62 * sig((s - 150) / 5) - 1.20 * sig((s - 199) / 6) + .58 * sig((s - 250) / 5)
    sl = .24 + .05 * np.sin(s / 17.) - .15 * bell(s, 124, 14, 4) + .30 * bell(s, 305, 20, 4) + .06 * sig((s - 330) / 8); return np.stack([np.cumsum(np.cos(ph)) * ds, np.cumsum(np.sin(ph)) * ds, -np.cumsum(sl) * ds], 1), ph
# snelheid: volle vaart, remmen in de mist, stilstaan, en dan achter de lijn aan
TT = np.linspace(0, 20, 4001); VV = np.interp(TT, [0, 2.3, 3.4, 4.7, 5.3, 8.55, 9.7, 12, 16, 17.4, 20], [27, 27, 22, 7, 0, 0, 20, 25, 28, 33, 33]); PS = 16 + np.r_[0, np.cumsum(VV[:-1] * np.diff(TT))]
def w1():
    G = {}
    def mk(): G["sky"] = sky((1, .10, -.03)); return ("#2B3352", 1 / 260., 1.25)
    def extra(field, at, hd, wd, HZ):
        G.update(at=at, hd=hd); G["sk"] = [(skier(i, c), l) for i, (c, l) in enumerate((("#2F86FF", 2.6), ("#F0409A", -2.6)))]; G["zon"] = sun((-1, -.10, -.13), 2.4, "#FF9A55", 3)
        G["band"] = mesh("band", *lathe([(.069, .118), (.076, .122), (.076, .146), (.069, .150)], 28), flat("band", "#FFB02E", .4, 0., key="band"))
        r = np.random.default_rng(12); m = 1500; c = r.integers(0, 7, m); X = np.array([900, 1150, 1000, 1500, 1350, 820, 1900])[c] + r.normal(0, 1, m) * np.array([70, 110, 60, 150, 90, 45, 160])[c]; Y = np.array([-60, 210, -330, -120, 520, 300, 60])[c] + r.normal(0, 1, m) * np.array([60, 90, 80, 170, 120, 50, 260])[c]; q = lathe([(.001, -1), (1, 0), (.001, 1)], 5); scatter("dorp2", mesh("licht2", *q, flat("dorpslicht2", "#FFB45E", .5, 26.)), np.stack([X, Y, np.full(m, -181.)], 1), r.uniform(.6, 1.9, m), np.zeros(m))
    marks = (("r", RED, 4, 108, 14.), ("m", RED, 112, 292, 5.), ("w", "#FFC070", 300, 400, 9.))
    cfg = dict(track=track, sky=mk, extra=extra, hut=False, gold=500, lift=(66, 1.15), marks=marks, rock=lambda s: bell(s, 205, 20, 8), wd=lambda s: 7.6 - 3.0 * bell(s, 200, 95, 8) + 5 * sig((s - 306) / 6) + 4 * bell(s, 5, 22, 4), trees=lambda s, A: ~((s < 46) & (s > -40)) & ~((s > 316) & (A < 26 + (s - 316) * .35)))
    rider, spray, at = close(True, cfg); hands = [o for o in bpy.data.objects if o.name.split(".")[0] == "cuff"]
    def go(t):
        s = float(np.interp(t, TT, PS)); v = float(np.interp(t, TT, VV)); setsk = mix(.05, .35, seg(t, 0, 5)) + .5 * sm(seg(t, 12, 17)); G["sky"](setsk); G["zon"].data.energy = 2.4 * (1 - setsk) ** 1.5
        still = sm(seg(t, 4.4, 5.3)) * (1 - sm(seg(t, 8.5, 9.4))); brake = sm(seg(t, 3.3, 4.2)) * (1 - sm(seg(t, 5.0, 5.6))); out = sm(seg(t, 16.3, 17.6))
        head = 118 + 420 * ei(seg(t, 8.05, 10.2)) if t > 8.05 else -12; setv("goud", 0. if t <= 8.05 else (1.1 if t >= 10.2 else (head + 12) / 512)); pu = max(math.exp(-((t - 7.72) / .10) ** 2), math.exp(-((t - 8.0) / .13) ** 2)); setv("band", 30 * pu + 1.1 * sm(seg(t, 8, 8.3)))
        B, b = rider(s, t * (1 - .75 * still) if t < 5 else 5 * .25 + (t - 5) * mix(.25, 1, sm(seg(t, 8.5, 9.4))), 0., pitch=mix(-.13, -.06, still) - .02 * out, look=mix(12, 15, out), crouch=.16 + .22 * brake - .10 * still, lens=mix(17, 18.5, out), vel=v, roll=.16 * brake * sin(t * 2.2), arms_=.12 * still)
        yaw = .16 * sm(seg(t, 7.3, 7.65)) * (1 - sm(seg(t, 8.15, 8.6))) + still * (.30 * sin((t - 5.0) * 2.3) * (1 - sm(seg(t, 7.1, 7.7)))); CAM.matrix_world = CAM.matrix_world @ Ry(yaw) @ Rx(.035 * still * sin(t * 2.1)); G["band"].matrix_world = hands[0].matrix_world.copy(); spray(B, b if brake < .3 else .5, t, cl(v / 20) * (1 + brake))
        for (e, l), (s0, v0, t0) in zip(G["sk"], ((52, 13, 0), (178, 9, 10))): q = s0 + v0 * (t - t0); w = l + .6 * sin(q * .22); a = .16 * cos(q * .22); c = G["at"](q); h = G["hd"](q); e.matrix_world = Matrix.Translation((c[0] - sin(h) * w, c[1] + cos(h) * w, c[2] + .06)) @ Rz(h + a) @ Rx(-a * 1.2)
    return go
def w2():
    D = berg(.62)
    def go(t):
        D["up"](t + 7); D["sky"](.62); [(setv(k, 1.2), setv(k + "_dim", .30)) for k in RUNS]; setv("g", 1.1); [setv("ll%d" % i, 2.5) for i in range(7)]; e = t / 5.4; cam(ORB(mix(-.30, .10, e), mix(9.6, 11.6, eo(e)), mix(3.75, 4.35, e)), (.05, -.6, mix(3.15, 3.0, e)), 29)
    return go
# diepte en eigen licht meeschrijven
FAR = dict(w1=2500., w2=60.); _f = N.frame; VL = S.view_layers[0]; VL.use_pass_mist = VL.use_pass_emit = True; IS = S.render.image_settings
if hasattr(IS, "media_type"): IS.media_type = "MULTI_LAYER_IMAGE"
IS.file_format = "OPEN_EXR_MULTILAYER"; IS.color_depth = "16"; IS.exr_codec = "ZIP"
def frame(go, t, path):
    g = os.path.basename(path).split("-")[0]; m = S.world.mist_settings; m.start = 0; m.depth = FAR[g]; m.falloff = "LINEAR"; _f(go, t, path)
    json.dump(dict(shot=g, t=t, M=[list(r) for r in CAM.matrix_world], lens=CAM.data.lens, sensor=CAM.data.sensor_width, far=FAR[g]), open(path.replace(".tmp.exr", "").replace(".exr", "") + ".json", "w"))
N.frame = frame; N.FN = dict(w1=w1, w2=w2)
if __name__ == "__main__": N.main()
