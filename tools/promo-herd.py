#!/usr/bin/env python3
"""Sketch "The herd": deel 2 van de nep-natuurdocumentaire. Vijf vrienden proberen samen te vertrekken, een marmot doet onderzoek. Bouwt op promo-wild.py. Blender (Cycles), alleen code.
  ~/bl/v/bin/python tools/promo-herd.py <map> stills ha:1.0 hc:2.5
  ha = klaar om te gaan, hb = veertig minuten later, hc = handschoen, hd = plassen, he = de kudde vertrekt, hf = vier meter, hg = uit elkaar, hh = de boom, hi = ontmoetingspunt, hj = samen, hk = slot; pp = proefopstelling
Stemmen en mondstanden: promo_herd_stem.py; tekst, geluid en montage: promo-herd.html, promo-herd-music.py en promo-night-mix.py (FILM=herd).
"""
import importlib.util, os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_s = importlib.util.spec_from_file_location("wild", os.path.join(_d, "promo-wild.py")); Wi = importlib.util.module_from_spec(_s); _s.loader.exec_module(Wi)
globals().update({k: v for k, v in vars(Wi).items() if not k.startswith("__")})
import promo_herd_stem as St
_hr = Wi.haren; Wi.haren = lambda vf, n, L, r, neer=.7, dik=.0021: _hr(vf, int(n * 1.6), L, r, neer, dik * .82)                # dichtere, zachtere vacht
Dg = lambda a, b, c: Matrix.Diagonal((a, b, c, 1)); Sc = lambda a: Matrix.Scale(a, 4)
# ---------------------------------------------------------------- de vijf vrienden
def stof2(nm, c1, c2, z0):                                  # jas in twee kleuren met een lichte bies; u = hoogte op de jas
    n = NT(nm); u = n.at("u"); k = n.n("MapRange", {0: u, 1: z0 - .002, 2: z0 + .002}).outputs[0]; b = n.n("MapRange", {0: n.ma("ABSOLUTE", n.ma("SUBTRACT", u, z0)), 1: .008, 2: .011, 3: 1., 4: 0.}).outputs[0]
    c = n.n("Mix", {0: k, 6: lin(c1), 7: lin(c2)}, data_type="RGBA").outputs[2]; c = n.n("Mix", {0: b, 6: c, 7: lin("#F4F5F7")}, data_type="RGBA").outputs[2]; g = n.n("TexCoord").outputs["Object"]; w = n.n("TexNoise", {"Vector": g, "Scale": 420., "Detail": 2.}).outputs[0]; p = n.n("TexNoise", {"Vector": g, "Scale": 22., "Detail": 4., "Distortion": 1.2}).outputs[0]
    bu = n.n("Bump", {"Height": n.ma("ADD", n.ma("MULTIPLY", w, .05), n.ma("MULTIPLY", p, .45)), "Strength": .35, "Distance": .012}).outputs[0]; return n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .62, "Sheen Weight": .25, "Coat Weight": .08, "Normal": bu}).outputs[0])
class Skr(Pop):
    """lang = beenlengte, wx = breedte, hz = hoogte romp, kop = hoofd; houdingen zijn voor iedereen gelijk en worden hier omgerekend."""
    def __init__(s, naam, jas, jas2, broek, helm, bril, huidk, lang=1., wx=1., hz=1., kop=1., muts=False, haar=None, kaal=None, **a):
        s.DB, s.SB, s.BA, s.OA = .37 * lang, .37 * lang, .27 * (.5 + .5 * lang), .25 * (.5 + .5 * lang); super().__init__(jas, broek, helm, bril, huidk, naam=naam, **a); s.lang, s.wx, s.hz, s.kopm = lang, wx, hz, kop; o = s.o
        def m(k, vf, mt, sm_=True, **q): s.o[k] = mesh(naam, *vf, mt, smooth=sm_, **q); return s.o[k]
        me = o["romp"].data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); f = np.array([tuple(q.vertices) for q in me.polygons]); f = f[c[f][:, :, 2].min(1) > -.075]; J2 = stof2(naam + "jas2", jas, jas2, .285); q_ = mesh("weg", c, f, J2, u=c[:, 2], v=0 * c[:, 2]); o["romp"].data = q_.data; bpy.data.objects.remove(q_)       # rechte zoom
        b = c[np.abs(c[:, 2] + .07) < .012]; a_ = np.linspace(0, tau, 65); rx, ry = np.abs(b[:, 0]).max(), np.abs(b[:, 1]).max(); m("zoom", tube(np.stack([rx * .97 * np.sign(np.cos(a_)) * np.abs(np.cos(a_)) ** .8, ry * .97 * np.sign(np.sin(a_)) * np.abs(np.sin(a_)) ** .9, -.078 + 0 * a_], 1), .021, 10), stof(naam + "zoom", jas2, .9, .4, 120.))
        zk = stof(naam + "zak", jas2, .7); [m("zak" + k, sdf_mesh([(P_((.150, .085 * q - .03, .085), (.150, .085 * q + .03, .085)), (.030, .030))], ((.09, .21), (-.16, .16), (.03, .14)), .006), zk) for q, k in ((1, "l"), (-1, "r"))]
        s.mv, mf = bolv((1., 1., 1.), k=32); o["mond"].data = mesh("weg", s.mv, mf, bpy.data.materials[naam + "mond"]).data; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name.split(".")[0] == "weg"]
        for q, k in ((1, "l"), (-1, "r")): m("blos" + k, bolv((.010, .030, .022)), huid(naam + "blos", "#DE7A62" if huidk != "#8A5A3C" else "#9A5640"))
        HK = {"#": None}
        if naam == "geel": hs_ = stof("geelhs", "#F0407F", .7); [o["ha" + k].data.materials.__setitem__(0, hs_) for k in "lr"]
        if kaal:                                            # blote hand met vingers
            D = [tube(np.array([[0, 0, -.06], [0, 0, .02], [0, 0, .060]]), [.030, .034, .036], 12), tube(np.array([[.02, 0, .01], [.055, 0, .045], [.066, 0, .085]]), [.016, .015, .012], 10)] + [tube(np.array([[q, 0, .05], [q * 1.15, .004, .095], [q * 1.25, .012, .130 - abs(q) * .5]]), [.0145, .0135, .010], 10) for q in (-.030, -.010, .011, .031)] + [bolv((.0125,) * 3, (q * 1.25, .012, .130 - abs(q) * .5), 12) for q in (-.030, -.010, .011, .031)] + [bolv((.040, .026, .040), (0, 0, .040), 18)]; q_ = mesh("weg", *merge(D), bpy.data.materials[naam + "huid"]); o["ha" + kaal].data = q_.data; bpy.data.objects.remove(q_)
        if muts:                                            # gebreide muts met pompon in plaats van een helm
            a_ = np.arange(72) * tau / 72; rows = []
            for p in np.linspace(90, -6, 26): p = math.radians(p); R_ = .190 * (1 + .018 * np.cos(a_ * 24)); rows.append(np.stack([R_ * cos(p) * np.cos(a_), R_ * cos(p) * np.sin(a_), .205 * sin(p) + 0 * a_], 1))
            hv = np.vstack(rows) @ np.array(Ry(-.50).to_3x3()).T + (-.018, 0, .030); i = np.arange(25)[:, None] * 72; j = np.arange(72)[None]; j2 = (j + 1) % 72; o["helm"].data = (q_ := mesh("weg", hv, np.stack([i + j, i + 72 + j, i + 72 + j2, i + j2], -1).reshape(-1, 4), stof(naam + "wol", helm, .95, .6, 90.))).data; bpy.data.objects.remove(q_)
            v, f = tube(np.stack([.190 * np.cos(np.linspace(0, tau, 49)), .190 * np.sin(np.linspace(0, tau, 49)), 0 * np.linspace(0, 1, 49)], 1), .030, 12); m("rand", (v @ np.array(Ry(-.50).to_3x3()).T + (-.018, 0, .030), f), stof(naam + "rand", bril, .95, .6, 90.)); r = np.random.default_rng(3); g = haren(bolv((.045,) * 3), 5200, .050, r, 0., .0016); m("pom", (g[0] + (-.115, 0, .225), g[1]), fl(naam + "pom", "#F4F1EA", .9)); [setattr(o[k], "hide_render", True) for k in ("bril", "brilr", "band")]
        if haar: HA = stof(naam + "haar2", haar[1], .6, .5, 120.)
        if haar and haar[0] == "vlecht":                    # twee vlechten onder de helm vandaan
            for q, k in ((1, "l"), (-1, "r")): z_ = np.linspace(0, 1, 60); m("vl" + k, tube(np.stack([.0 + .02 * z_, q * (.150 + .035 * z_), -.10 - .25 * z_], 1), .030 * (1 - .35 * z_) * (1 + .25 * np.abs(np.sin(z_ * 17))), 12), HA); m("st" + k, bolv((.026, .026, .014), (.02, q * .183, -.34)), zk)
        if haar and haar[0] == "baard":
            m("baard", sdf_mesh([(P_((.095, .095, -.085), (.135, .0, -.165), (.095, -.095, -.085)), (.052, .072, .052)), (P_((.05, .125, -.03), (.08, .105, -.09)), (.035, .045)), (P_((.05, -.125, -.03), (.08, -.105, -.09)), (.035, .045))], ((-.02, .25), (-.2, .2), (-.28, .05)), .007, .02, lambda G: .006 * (vnoise(G[..., 1] * 60, G[..., 2] * 25, 4) - .5)), HA); m("snor", tube(np.array([[.170, .068, -.084], [.196, .035, -.062], [.203, 0, -.058], [.196, -.035, -.062], [.170, -.068, -.084]]), [.006, .018, .015, .018, .006], 12), HA)
        if haar and haar[0] == "kuif":
            r = np.random.default_rng(8)
            for k in range(9): y = (k - 4) * .022; m(f"kf{k}", tube(np.array([[.120, y, .088], [.172, y * 1.15, .100 + .012 * r.random()], [.190, y * 1.4 + .012, .066 + .02 * r.random()]]), [.016, .012, .003], 8), HA)
    KP = ("kop", "helm", "rand", "pom", "vll", "vlr", "stl", "str", "baard", "snor") + tuple(f"kf{k}" for k in range(9))
    def zet(s, x, y, z, yaw=0., hip=.80, buk=0., rol=0., draai=0., voet=((0, .11, 0), (0, -.11, 0)), teen=(0., 0.), vyaw=(.12, -.12), hand=((.06, .30, -.02), (.06, -.30, -.02)), hoofd=(0., 0., 0.), kijk=(0., 0.), mond=0., breed=1., lid=.18, brauw=(0., 0.), hrol=(0., 0.), knie=0., scheel=0., val=0., bneer=0., rek=1., lach=0., nek=0., dz=0., leun=0.):
        o = s.o; L, wx, hz_ = s.lang, s.wx, s.hz * rek; br = wx / math.sqrt(rek); R_ = T_(x, y, z + dz) @ Rz(yaw) @ Ry(-val) @ Rx(leun); P = R_ @ T_(0, 0, hip * L); B = P @ Rz(draai) @ Rx(rol) @ Ry(buk); s.B = B; lid = cl(lid)
        for k in ("romp", "rits", "tas", "zakl", "zakr", "zoom"):
            if k in o: o[k].matrix_world = B @ Dg(br * 1.04, br, hz_)
        o["kraag"].matrix_world = B @ T_(0, 0, .46 * hz_ - .46) @ T_(0, 0, .46) @ Dg(1, 1, 1) @ T_(0, 0, -.46); o["heup"].matrix_world = P @ Rz(draai * .5) @ Ry(buk * .5) @ Dg(br * 1.02, br, 1.); s.H = []; dk = .5 + .5 * wx
        for i, (q, k) in enumerate(((1, "l"), (-1, "r"))):
            a = B @ V((0, .185 * q * br, .40 * hz_)); h = hand[i]; c = B @ V((h[0] * (.6 + .4 * wx) + (.05 * (wx - 1) if h[0] > .1 else 0), h[1] * (.35 + .65 * wx), h[2] * hz_)); e, c = knik(a, c, s.BA, s.OA, B.to_3x3() @ V((-.6, .7 * q, -.6))); o["ba" + k].matrix_world = naar_(a, e) @ Dg(dk, dk, s.BA / .27); M = naar_(e, c, pi / 2 * q + hrol[i]); o["oa" + k].matrix_world = M @ Dg(dk, dk, s.OA / .25); o["ha" + k].matrix_world = M @ T_(0, 0, s.OA - .01); s.H.append(M @ T_(0, 0, s.OA + .06))
            a = P @ V((0, .085 * q * wx, -.03)); v_ = voet[i]; F = R_ @ T_(v_[0], v_[1] * (.4 + .6 * wx), v_[2] - dz * 0) @ Rz(vyaw[i]) @ Ry(teen[i]); c = F @ V((0, 0, .13)); e, c = knik(a, c, s.DB, s.SB - .02, R_.to_3x3() @ V((1, .25 * q + knie * q, 0))); o["db" + k].matrix_world = naar_(a, e) @ Dg(dk, dk, s.DB / .37); o["sb" + k].matrix_world = naar_(e, c) @ Dg(dk, dk, s.SB / .37); F = Matrix.Translation(c - F @ V((0, 0, .13))) @ F; o["vo" + k].matrix_world = F
            if "ski" + k in o: o["ski" + k].matrix_world = F @ T_(.05, 0, -.014)
        K = B @ T_(.015, 0, .40 * hz_ + .265 - .012 + nek) @ Ry(-buk * .8) @ Rz(hoofd[0]) @ Ry(hoofd[1]) @ Rx(hoofd[2]) @ Sc(s.kopm); s.K = K
        for k in s.KP:
            if k in o: o[k].matrix_world = K
        for k in ("bril", "brilr", "band"): o[k].matrix_world = K @ T_(.012 * bneer, 0, -.012 * bneer) @ Ry(.74 * bneer)
        o["wang"].matrix_world = WEG
        for q, k in ((1, "l"), (-1, "r")):
            E_ = K @ T_(.118, .060 * q, .030); o["oog" + k].matrix_world = E_; G = E_ @ Rz(kijk[0] - scheel * q) @ Ry(kijk[1]); o["pup" + k].matrix_world = G; o["glim" + k].matrix_world = E_ @ Rz(kijk[0] * .6) @ Ry(kijk[1] * .6); o["lid" + k].matrix_world = E_ @ Ry(mix(-.75, 1.45, lid)); o["brauw" + k].matrix_world = K @ T_(.168, .060 * q, .092 + brauw[0]) @ Rx(-brauw[1] * q) @ Dg(1.15, 1.15 * 1., 1.15); o["blos" + k].matrix_world = K @ T_(.128 + .006 * max(0, lach), .098 * q, -.048 + .012 * max(0, lach)) @ Rz(.55 * q)
        w, h = .052 * breed * (1 + .25 * max(0, lach)), .0055 + .052 * mond; Mm = K @ T_(.152, 0, -.098 - .030 * mond) @ Ry(.10); o["mond"].matrix_world = Mm; v = s.mv; y_ = v[:, 1]; bo = lach * .026 * (y_ ** 2 - .35); X = np.stack([v[:, 0] * .022 - .020 * y_ ** 2 * abs(w / .052) ** 2, y_ * w, v[:, 2] * h + bo], 1); o["mond"].data.vertices.foreach_set("co", X.astype(np.float32).ravel()); o["mond"].data.update(); D2 = Mm @ Dg(.9, w * .86, h); o["tong"].matrix_world = D2 if mond > .25 else WEG; o["tand"].matrix_world = D2 if mond > .3 else WEG
        return s
VR = dict(rood=dict(jas="#D3281E", jas2="#8F1712", broek="#262B34", helm="#F2F4F6", bril="#E8871E", huidk="#E2A07C"),
          geel=dict(jas="#F5B81E", jas2="#2F3A48", broek="#2F3A48", helm="#3C4756", bril="#D64B8A", huidk="#EDB893", haar=("kuif", "#D9A441"), lang=1.06, wx=.92),
          groen=dict(jas="#1FA86B", jas2="#0F6B45", broek="#1C1F25", helm="#E8EBEF", bril="#2F7FC2", huidk="#8A5A3C", haar=("baard", "#231813"), lang=.86, wx=1.30, hz=.98, kop=1.04),
          blauw=dict(jas="#2568C4", jas2="#F2F4F6", broek="#3A3F49", helm="#E0542E", bril="#F2F4F6", huidk="#E8B594", lang=1.26, wx=.88, hz=1.10, kop=.95, muts=True),
          roze=dict(jas="#E85C9A", jas2="#7B3FA0", broek="#F2F4F6", helm="#7B3FA0", bril="#3FC1C9", huidk="#D9986F", haar=("vlecht", "#6B3A1E"), lang=.76, wx=.90, hz=.88, kop=1.03))
def vriend(n, **a): return Skr(n, **{**VR[n], **a})
def kudde(**a): return {n: vriend(n, **a.get(n, {})) for n in VR}
class Onderz(Marmot):                                       # de marmot als onderzoeker: tropenhelm, klembord en potlood
    def __init__(s, bord=True):
        super().__init__(); kh, ld, pp = stof("khaki", "#C9B07C", .85, .3, 200.), fl("leer", "#5A3820", .6), fl("papier", "#F6F3EA", .8); a = np.arange(56) * tau / 56; pr = [(.0, .078), (.030, .076), (.056, .064), (.075, .038), (.081, .020), (.084, .0), (.100, -.008), (.122, -.022), (.120, -.026), (.080, -.008)]; v = np.vstack([np.stack([1.10 * r * np.cos(a) - .004, r * np.sin(a), z + 0 * a], 1) for r, z in pr]); i = np.arange(len(pr) - 1)[:, None] * 56; j = np.arange(56)[None]; j2 = (j + 1) % 56
        s.hm = [mesh("marmot", v, np.stack([i + j, i + 56 + j, i + 56 + j2, i + j2], -1).reshape(-1, 4), kh), mesh("marmot", *tube(np.stack([.0865 * 1.10 * np.cos(np.linspace(0, tau, 49)) - .004, .0865 * np.sin(np.linspace(0, tau, 49)), .006 + 0 * np.linspace(0, 1, 49)], 1), .006, 8), ld), mesh("marmot", *bolv((.012, .012, .007), (-.004, 0, .080), 14), ld)]
        s.kb = [mesh("marmot", *box(.006, .120, .160), fl("hout2", "#8A5A34", .6), smooth=False), mesh("marmot", *box(.003, .106, .138, (-.0045, 0, -.006)), pp, smooth=False), mesh("marmot", *box(.012, .040, .014, (-.006, 0, .074)), fl("klem", "#9AA3AC", .3), smooth=False)] + [mesh("marmot", *box(.002, .070 - .012 * (k % 3), .005, (-.0065, .008, .040 - .020 * k)), fl("inkt", "#3A4250", .8), smooth=False) for k in range(4)] if bord else []
        s.pl = mesh("marmot", *tube(np.array([[0, 0, -.045], [0, 0, .060], [0, 0, .075]]), [.0055, .0055, .001], 8), fl("potlood", "#E8871E", .5)) if bord else None
    def zet(s, M, schrijf=None, helm=True, **a):            # schrijf = tijd (krabbelt), anders klembord omlaag
        if schrijf is not None: a.setdefault("arm", ((1.25, -.25), (1.35 + .05 * sin(schrijf * 23), -.25 + .05 * sin(schrijf * 31))))
        super().zet(M, **a)
        for q in s.hm: q.matrix_world = s.K @ T_(-.004, 0, .052) @ Ry(-.10) if helm else WEG
        if s.kb:
            C = M @ T_(.160, .030, .315) @ Ry(.42) @ Rz(pi) if schrijf is not None else WEG
            for q in s.kb: q.matrix_world = C
            s.pl.matrix_world = T_(*s.H[1]) @ Ry(-.5) @ Rx(.35 + .15 * sin(schrijf * 23)) if schrijf is not None else WEG
        return s
# ---------------------------------------------------------------- acteren: aanloop, doorveren en vertraging
veer = lambda u: 0. if u <= 0 else 1 - math.exp(-6 * u) * (cos(8 * u) + .75 * sin(8 * u))                                     # zacht begin, schiet iets door en komt terug
def reeksv(t, *K):                                          # als reeks, maar ogen en hoofd gaan eerst en de handen komen na; voeten schieten niet door
    D_ = dict(kijk=.07, lid=.06, brauw=.05, hoofd=.03, hand=-.03, hrol=-.03); uit = {}
    P0 = meng(K[0][1], {k: v for _, h, *_d in K for k, v in h.items()}, 0.)                         # alle sleutels vanaf het begin aanwezig
    def q(tt, f):
        p = P0
        for (t1, h, d) in K[1:]:
            if tt > t1: p = meng(p, h, f((tt - t1) / d))
        return p
    G = {v: q(t + v, veer) for v in {0., *D_.values()}}; Z_ = q(t, lambda u: zs(cl(u)))
    for k in G[0.]: uit[k] = Z_[k] if k in ("voet", "vyaw", "teen", "mond", "val") else G[D_.get(k, 0.)][k]
    return uit
def leef(t, sd): r = np.random.default_rng(sd); a, b, c = r.uniform(0, 6, 3); return dict(rol=.018 * sin(t * 1.3 + a), draai=.03 * sin(t * .9 + b), rek=1 + .008 * sin(t * 2.6 + c))             # ademen en wiebelen
def zeg(w, t): m, b = St.mond(w, t); return dict(mond=min(1, m * .95), breed=b)
def tel(d, *a): return {**d, **{k: v for q in a for k, v in q.items()}}
DS = lambda y, a=.10: dict(hand=((.06, .30, a * 0 - .02), (.06, -.30, -.02)))
TB = dict(ha=(0., 2.7), hb=(2.7, 2.9), hc=(5.6, 3.2), hd=(8.8, 3.1), he=(11.9, 2.6), hf=(14.5, 2.5), hg=(17., 2.), hh=(19., 4.6), hi=(23.6, 3.8), hj=(27.4, 3.), hk=(30.4, 5.))
def pp():                                                   # proef: iedereen naast elkaar in verschillende houdingen
    buiten(); z = veld(); bos(np.random.default_rng(2), BOS); K = kudde(geel=dict(kaal="l")); Mm = Onderz(); donker(); N_ = ["blauw", "groen", "rood", "geel", "roze"]
    H_ = [dict(hoofd=(-.3, .1, 0.), lid=.35, brauw=(0, .2), lach=-.6), dict(lach=1., lid=.1, hand=((.25, .25, .1), (.25, -.25, .1))), dict(mond=.8, lid=0., brauw=(.03, .4), hand=((.24, .36, .5), (.24, -.36, .5))), dict(lach=-.9, brauw=(0, .6), lid=.3, hoofd=(.2, .15, .1)), dict(mond=.5, lach=.8, hand=((.1, .45, .8), (.06, -.3, 0)), brauw=(.02, .1), lid=.05)]
    def go(t):
        d = int(t)
        for i, n in enumerate(N_): K[n].zet(0, (2 - i) * .62, z(0, (2 - i) * .62), pi, **tel(leef(t, i), H_[(i + d) % 5]))
        Mm.zet(T_(-1.3, -.95, z(-1.3, -.95)) @ Rz(pi - .5), schrijf=t, lid=.3)
        if d < 2: kijkt((-7.5, 0, 1.2), (0, -.02, z(0, 0) + .85), 82, None, 5.6, 0, t)
        else: i = d - 2; y = (2 - i) * .62; kijkt((-3., y + .25, 1.5), K[N_[i]].K.translation - V((0, 0, .10)), 110, None, 5.6, 0, t)
    return go
# ---------------------------------------------------------------- decorstukken
NM = ("blauw", "groen", "rood", "geel", "roze"); KLR = dict(blauw="#2F7BE8", groen="#25C07A", rood="#E8392C", geel="#FFC42E", roze="#F062A6")
GP = dict(blauw=(.50, .36, -.05), groen=(.02, .66, -.16), rood=(-.04, .02, 0.), geel=(.50, -.30, .05), roze=(-.02, -.58, .14))       # de groep: x, y, draaiing
def groep(K, z, t, H, ** a):                                # zet de hele groep neer; H[n] = houding
    for i, n in enumerate(NM): x, y, d = GP[n]; h = tel(leef(t, i + 3), H[n]); K[n].zet(x, y, z(x, y), pi + d + h.pop("yaw", 0.), **h)
def vogel():                                                # alpenkauw: zwart met een gele snavel
    zw, ge, ro, wt = glans("v-zw", "#15161A", .35), fl("v-ge", "#F5B81E", .4), fl("v-ro", "#D8432B", .5), fl("v-wit", "#FFFFFF", .3); L = mesh("vogel", *merge([bolv((.095, .060, .062), (0, 0, .085)), bolv((.085, .034, .018), (-.120, 0, .080)), bolv((.085, .016, .045), (-.025, .052, .088)), bolv((.085, .016, .045), (-.025, -.052, .088))]), zw); B = mesh("vogel", *merge([tube(np.array([[0, .024 * q, .05], [.008, .026 * q, .0]]), .005, 6) for q in (1, -1)]), ro)
    K = [mesh("vogel", *bolv((.046, .042, .042)), zw), mesh("vogel", *merge([tube(np.array([[.036, 0, .002], [.068, 0, -.002], [.090, 0, -.012]]), [.014, .009, .001], 8)]), ge)] + [mesh("vogel", *bolv((.010,) * 3, (.026, .034 * q, .012), 12), wt) for q in (1, -1)] + [mesh("vogel", *bolv((.006,) * 3, (.030, .041 * q, .013), 12), zw) for q in (1, -1)]
    def zt(M, a=(0., 0., 0.)):
        for q in (L, B): q.matrix_world = M
        H_ = M @ T_(.082, 0, .145) @ Rz(a[0]) @ Ry(a[1]) @ Rx(a[2])
        for q in K: q.matrix_world = H_
    return zt
def vlokken(n, sd, a=.004, b=.010): return poef(n, sd, a, b)
def dwarrel(rn, sp, t, c=(0., 0., 1.4), g=(5., 3.2, 3.4), v=.75): x = c[0] + (rn[:, 0] - .5) * g[0] + .10 * np.sin(t * 1.7 + rn[:, 3] * 20); y = c[1] + (rn[:, 1] - .5) * g[1] + .12 * np.sin(t * 1.3 + rn[:, 4] * 20); sp(np.stack([x, y, c[2] + g[2] / 2 - ((rn[:, 2] * g[2] + t * v * (.7 + .6 * rn[:, 5])) % g[2])], 1))
def gespat(rn, sp, L_, t, v=1.5, op=1.9):                   # opspattende sneeuw op een lijst (tijd, x, y, z)
    k = len(rn) // max(1, len(L_)); W_ = np.full((len(rn), 3), -900.)
    for i, (t0, x, y, z0) in enumerate(L_):
        q = rn[i * k:(i + 1) * k]; d = t - t0
        if d < 0 or d > 1.4: continue
        a = q[:, 0] * tau; h = v * q[:, 1] ** .8 * d + .12; W = np.stack([x + h * np.cos(a), y + h * np.sin(a), z0 + .03 + (.25 + op * q[:, 2]) * d - 4.9 * d * d], 1); W[W[:, 2] < z0 - .02] = -900; W_[i * k:(i + 1) * k] = W
    sp(W_)
def mob(): return [mesh("tel", *box(.010, .066, .135), glans("telz", "#15171C", .2), smooth=False), mesh("tel", *box(.002, .058, .124, (-.006, 0, 0)), licht("telgl", "#BFE6FF", .9), smooth=False)]
def aan_oor(p, tl, kant):                                   # telefoon tegen het hoofd
    for q in tl: q.matrix_world = p.K @ T_(.03, (.196 if kant == 0 else -.196), -.035) @ Rz(pi / 2 * (-1 if kant == 0 else 1)) @ Rx(0.) @ Ry(.12)
OOR = lambda kant, p=1.: dict(hand=(((.10, .27, .635 * p), (.10, -.30, .05)) if kant == 0 else ((.10, .30, .05), (.10, -.27, .635 * p))))
def pin():
    go_ = NT("pingoud"); go_ = go_.done(go_.n("BsdfPrincipled", {"Base Color": lin("#FFB01E"), "Roughness": .22, "Metallic": .25, "Coat Weight": .8, "Emission Color": lin("#FF9A10"), "Emission Strength": .55}).outputs[0]); a = np.linspace(-pi / 2 + .62, pi / 2, 26); pr = [(1e-4, 0.), (.05, .11), (.13, .28), (.215, .46)] + [(.30 * cos(q), .80 + .30 * sin(q)) for q in a]; pr = [(max(1e-4, r), z) for r, z in pr]
    return [mesh("pin", *lathe(pr, 48), go_), mesh("pin", *bolv((.05, .165, .165), (-.272, 0, .80), 32), fl("pinwit", "#FFFFFF", .3)), mesh("pin", *bolv((.05, .165, .165), (.272, 0, .80), 32), fl("pinwit", "#FFFFFF", .3))]
def stand(n, h=0.): return dict(hoofd=(0., 0., 0.), lid=.22, brauw=(0., .05), mond=.0, breed=.75, lach=.0)
# ---------------------------------------------------------------- a en b: klaar om te gaan, en veertig minuten later
def tafereel(later):
    buiten(); r = np.random.default_rng(2); z = veld(); bos(r, BOS); K = kudde(); Mm = Onderz(); sn = bpy.data.objects["grond"].data.materials[0]; Hn = {n: (x + (.0 if n != "roze" else 0), y) for n, (x, y, _) in GP.items()}
    if later:
        hp = lambda a, b, c, sd: (lambda vf: (vf[0] * (1 + .16 * (vnoise(vf[0][:, :1] * 14 + sd, vf[0][:, 1:2] * 14, sd) - .5)), vf[1]))(bolv((a, b, c), k=40)); kap = {n: [mesh("sneeuwval", *hp(.175, .17, .115, i), sn)] + [mesh("sneeuwval", *hp(.10, .095, .052, i + 9 * q), sn) for q in (1, 2)] for i, n in enumerate(NM)}; hoop = [mesh("sneeuwval", *hp(.34, .36, .20, i + 4), sn) for i in range(5)]; mk = mesh("sneeuwval", *hp(.085, .080, .055, 7), sn); mh = mesh("sneeuwval", *hp(.24, .24, .10, 8), sn); Vg = vogel(); ij = mesh("sneeuwval", *tube(np.array([[0, 0, .01], [.003, 0, -.05], [0, 0, -.095]]), [.011, .007, .0008], 8), glans("ijs", "#CFE8F7", .05)); rn, sp = vlokken(900, 31)
    donker()
    def go(t):
        if not later:
            H = {n: dict(stand(n), lid=.16 + .7 * knip(t, .5 + .37 * i, 2.1 + .1 * i)) for i, n in enumerate(NM)}; H["rood"].update(lach=.6); H["groen"].update(lach=.5); H["geel"].update(hoofd=(.10, -.05, 0.)); H["roze"].update(lach=.7, hoofd=(0., -.08, .06)); H["blauw"].update(hoofd=(0., -.04, 0.), lach=.3)
        else:
            kn = zs(seg(t, 1.55, 1.75)); H = {n: dict(hoofd=(.05 * sin(i), .10, .05 * cos(i * 2)), lid=.42 + .5 * knip(t, .9 + .2 * i), brauw=(0., .35), mond=.02, breed=.7, lach=-.5, kijk=(.0, .0), rol=.02 * sin(t * 30 + i) * (i % 2)) for i, n in enumerate(NM)}; H["blauw"].update(kijk=(0., -.55 * zs(seg(t, .5, .65)) * (1 - kn)), lid=.30); H["rood"].update(kijk=(.55 * kn, 0.), lid=.35); H["geel"].update(kijk=(.45 * zs(seg(t, .55, .7)), -.25)); H["groen"].update(kijk=(-.5 * kn, 0.)); H["roze"].update(kijk=(.45 * kn, -.15))
        groep(K, z, t, H); Mq = T_(-1.35, -.72, z(-1.35, -.72) - .02) @ Rz(pi - (.45 if not later else .30)); Mm.zet(Mq, schrijf=t if not (later and t > 1.7) else 0., hoofd=(mix(-.75, .25, zs(seg(t, 1.2, 1.4))) * (1 - later) + later * .25 * 1., .30 - .28 * zs(seg(t, 1.75, 1.95)) * later, 0.), lid=.34 + .6 * knip(t, .8, 2.3), adem=sin(t * 3))
        if later:
            for i, n in enumerate(NM):
                p = K[n]; kap[n][0].matrix_world = p.K @ T_(-.035, 0, .185 if n != "blauw" else .215); x, y, _ = GP[n]
                for q, o in ((1, kap[n][1]), (-1, kap[n][2])): o.matrix_world = p.B @ T_(-.01, .165 * q * p.wx, .505 * p.hz - .015)
                hoop[i].matrix_world = T_(x - .05, y, z(x, y) - .02)
            mk.matrix_world = Mm.K @ T_(-.01, 0, .135); mh.matrix_world = Mq @ T_(-.02, 0, .02); ij.matrix_world = K["rood"].K @ T_(.205, 0, -.045) @ K["rood"].K.to_3x3().inverted().to_4x4() @ Rz(pi); a = .9 * (-1 if int(t * 1.6) % 2 else 1); Vg(K["blauw"].K @ T_(-.06, 0, .315) @ Rz(.25), (a * .6, .9 * bol(t, 1.15, .07) + .9 * bol(t, 1.40, .07), .25 * sin(int(t * 2.2) * 2.))); dwarrel(rn, sp, t)
        u = (t + 2.7 * later) / 5.6; kijkt((-7.5, .05, 1.18), (0, -.04, z(0, 0) + .74), mix(98, 110, u), 7.1, 4.5, 0, t, .6)
    return go
def ha(): return tafereel(0)
def hb(): return tafereel(1)
# ---------------------------------------------------------------- c: de handschoen
def hc():
    buiten(); r = np.random.default_rng(4); z = veld(); bos(r, BOS); K = kudde(geel=dict(kaal="l")); q = K["geel"].o["har"]; gl_ = obj("hschoen", q.data); donker(); PL = dict(geel=(0., -.02, 0.), groen=(.48, .52, -.25), rood=(.60, -.52, .25), blauw=(1.0, .16, -.05), roze=(1.0, -.98, .2))
    def go(t):
        k0 = dict(hoofd=(.3, .30, 0.), kijk=(.2, .4), hand=((.17, .16, .08), (.17, -.16, .08)), lid=.02, brauw=(.020, .5), buk=.12); k1 = dict(hoofd=(-.45, -.10, .1), kijk=(-.4, -.1), hand=((.10, .20, .84), (.17, -.14, .30)), lid=.0, brauw=(.032, .5), buk=-.05); k2 = dict(hoofd=(.75, .15, -.1), kijk=(.4, .1), hand=((.12, .48, .46), (.05, .22, .34)), lid=.0, brauw=(.030, .5), buk=.05, draai=.25); k3 = dict(hoofd=(-.60, .25, .1), kijk=(-.4, .4), hand=((.16, .05, .10), (.02, -.20, .00)), lid=.05, brauw=(.022, .5), buk=.14, draai=-.3)
        k4 = dict(hoofd=(0., -.02, 0.), kijk=(0., 0.), hand=((.20, .30, .42), (.20, -.30, .42)), lid=.0, brauw=(.034, .25), buk=0., draai=0.); k5 = dict(k4, kijk=(0., .62), lid=.06, brauw=(.040, .05), scheel=.45); h = reeksv(t, (0, k0), (.38, k1, .22), (.82, k2, .22), (1.28, k3, .22), (1.72, k0, .2), (2.12, k4, .2), (2.58, k5, .16)); pat = .03 * sin(t * 42) * (1 - seg(t, 2.0, 2.15)); h["hand"] = tuple((a + pat * (-1) ** i, b, c + pat) for i, (a, b, c) in enumerate(h["hand"])); mo = St.mond("geel", 5.6 + t)[0]
        K["geel"].zet(*PL["geel"][:2], z(0, 0), pi, **tel(leef(t, 1), h, dict(mond=.10 + .10 * mo, breed=1.05, lach=-.2))); gl_.matrix_world = K["geel"].K @ T_(.168, .012, -.128) @ Rz(.25) @ Rx(.25 * sin(t * 9) * (1 - seg(t, 2.1, 2.3))) @ Ry(2.35 + .12 * mo)
        for i, (n, lk) in enumerate((("groen", -.55), ("rood", .60), ("blauw", .0), ("roze", .55))): x, y, d = PL[n]; w = zs(seg(t, .55 + .12 * i, .75 + .12 * i)); K[n].zet(x, y, z(x, y), pi + d, **tel(leef(t, i), dict(hoofd=(lk * w, .08, 0.), kijk=(lk * .7 * w, .1), lid=.42 + .5 * knip(t, 1.2 + .3 * i, 2.5), brauw=(0., -.05), lach=-.3, breed=.7)))
        kijkt((-4.4, .05, 1.30), (0, 0, z(0, 0) + 1.02), mix(104, 124, zs(seg(t, 1.9, 2.5))), None, 3.2, 0, t, .8)
    return go
# ---------------------------------------------------------------- d: plassen
def hd():
    buiten(); r = np.random.default_rng(2); z = veld(); bos(r, BOS); K = kudde(); donker()
    def go(t):
        w = sin(t * 15) * (.5 + .5 * seg(t, 0, 1.)); k0 = dict(hoofd=(.35, .1, 0.), kijk=(.5, .1), lid=.15, brauw=(.012, .4), lach=-.3, hand=((.18, .10, -.02), (.18, -.10, -.02))); k1 = dict(hoofd=(.0, .0, .06), kijk=(0., 0.), lid=.05, brauw=(.022, .55), lach=.5, hand=((.16, .30, .80), (.20, -.06, -.04))); k2 = dict(k1, lid=.0, brauw=(.036, .6), lach=.9)
        h = reeksv(t, (0, k0), (.45, k1, .55), (1.9, k2, .2)); K["rood"].zet(*GP["rood"][:2], z(0, 0), pi, **tel(h, dict(hip=.735 + .018 * abs(w), voet=((0., .065, .03 * max(0, w)), (0., -.065, .03 * max(0, -w))), vyaw=(-.55, .55), knie=-.95, rol=.05 * w, buk=.16, draai=.06 * w, mond=max(.02, zeg("rood", 8.8 + t)["mond"]), breed=1.0)))
        for i, (n, lk) in enumerate((("blauw", -.35), ("groen", -.55), ("geel", .35), ("roze", .55))):
            x, y, d = GP[n]; T1 = 2.40 + .04 * i; a0 = dict(hoofd=(0., 0., 0.), lid=.2, lach=.2); a1 = dict(hoofd=(lk, .05, 0.), kijk=(lk * .8, .1), lid=.12, brauw=(.01, -.05), lach=-.2); a2 = dict(hoofd=(lk * .2, .62, .15 * (-1) ** i), lid=.95, brauw=(-.004, .5), lach=-.9, buk=.34, hip=.70, hand=((.14, .22, -.12), (.14, -.22, -.12)), knie=.3); h = reeksv(t, (0, a0), (.70 + .1 * i, a1, .3), (T1, a2, .30)); m_ = zeg(n, 8.8 + t); K[n].zet(x, y, z(x, y), pi + d, **tel(leef(t, i), h, m_ if m_["mond"] > .03 else {}))
        kijkt((-7.0, .10, 1.20), (0, .02, z(0, 0) + .80), mix(116, 124, t / 3.1), None, 4.0, 0, t, .7)
    return go
# ---------------------------------------------------------------- e: de kudde vertrekt, als in een heldenfilm
def he():
    buiten(150, 20, "#FFD9A8", 4.6, .11); r = np.random.default_rng(6); z = veld(); bos(r, BOS + [(7, -1.2, 1.1), (8, 6.5, 1.2)]); K = kudde(); rn, sp = vlokken(1500, 33, .004, .013); rn2, sp2 = poef(1600, 34, .004, .016); donker(); PL = dict(blauw=(1.3, .62), groen=(.55, 1.02), rood=(.0, .05), geel=(1.25, -.50), roze=(.55, -.92))
    def go(t):
        s = .55 * t + .30; ST = []
        for i, n in enumerate(NM):
            x, y = PL[n]; f = (.0, .5, .1, .55, .05)[i]; pad = lambda q, x=x, y=y: (x - q, y, pi); w = (s + f) * tau / .74; loop(K[n], pad, s + f * .74, z, C=.74, sjok=.45, buk=-.06, hip=.775 + .02 * cos(2 * w), lid=.34, brauw=(-.010, -.40), hoofd=(.06 * sin(w), -.10, .03 * sin(w)), lach=.55 if n != "blauw" else .2, breed=.9, rek=1 + .015 * cos(2 * w), hand=((.10 + .17 * sin(w), .34, .06 + .05 * sin(w)), (.10 - .17 * sin(w), -.34, .06 - .05 * sin(w))))
            for k in range(6): xx = x - (k - .2) * .37; ST.append((.2 * k - .35 + .1 * (i % 3), xx, y + .1 * (-1) ** k, z(xx, y)))
        dwarrel(rn, sp, t * .45, (-1.5, 0, 1.2), (7., 4., 3.6), .8); gespat(rn2, sp2, ST, t, .55, .9); kijkt((-7.6, .25, .42), (-.4, .02, z(0, 0) + mix(.74, .80, t / 2.6)), mix(88, 96, t / 2.6), None, 3.2, .025, t, .5)
    return go
# ---------------------------------------------------------------- f: vier meter, en dan dominostenen
def hf():
    buiten(); r = np.random.default_rng(7); z = veld(); bos(r, BOS); K = kudde(); Mm = Onderz(); RJ = ("rood", "geel", "groen", "roze", "blauw"); Y0 = (-1.42, -.90, -.32, .28, .84); TH = (.86, .90, .92, 1.02, 1.50); rn, sp = poef(3000, 41, .005, .035); ge, zw = fl("lint-geel", "#FFC21E", .5), fl("lint-zw", "#17181B", .6); yl = np.linspace(0, 1, 80); YA, YB, XL = -1.45, 1.30, -1.25
    def strip(y0, y1, h0, h1, dx, m): u = np.linspace(y0, y1, max(2, int(abs(y1 - y0) / .03))); return mesh("lint2", np.vstack([np.stack([0 * u + XL - dx, u, [z(XL, q) + h for q in u]], 1) for h in (h0, h1)]), np.stack([np.arange(len(u) - 1), np.arange(len(u) - 1) + 1, np.arange(len(u) - 1) + len(u) + 1, np.arange(len(u) - 1) + len(u)], 1), m)
    strip(YA, YB, .0, .115, 0., ge); [strip(q, q + .018, .115 - (.045 if i % 5 else .085), .115, .004, zw) for i, q in enumerate(np.linspace(YA + .05, YB - .05, 26))]; BX = (XL, YB + .10); wit = fl("bordwit", "#F7F7F4", .6); mesh("bordje", *tube(np.array([[0, 0, -.2], [0, 0, .62]]), .016, 10, (1, 0, 0)), fl("paal", "#8A5A34", .7)).matrix_world = T_(*BX, z(*BX)); pmesh("bordje", *box(.02, .40, .25), wit, T_(BX[0] - .02, BX[1], z(*BX) + .60)); text("4 m", .19, zw, T_(BX[0] - .036, BX[1], z(*BX) + .60) @ Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); donker()
    def go(t):
        TF = [1.42 + .165 * i for i in range(5)]
        for i, n in enumerate(RJ):
            u = seg(t, TF[i], TF[i] + .34); v = TH[i] * (u ** 2) - .05 * bol(t, TF[i] + .42, .05) * (u >= 1); s = .30 * min(t, 1.3) + .2 * i; y = Y0[i] + .30 * (min(t, 1.3) - 1.3); pad = lambda q, y=y, s=s: (0., y + q - s, pi / 2); m_ = zeg(n, 14.5 + t); schr = zs(seg(t, TF[i] - .14, TF[i] - .02))
            if t < 1.3: loop(K[n], pad, s, z, C=.42, sjok=.5, lach=.5, lid=.3, hoofd=(-.45 * (n == "rood") * 0, -.05, 0.), breed=.8)
            else: f = .22 * sin(t * 30 + i) * (u > 0) * (t < TF[i] + .5); K[n].zet(0, y, z(0, y) + .02 * i * u, pi / 2, **tel(dict(lid=mix(.3, .0, schr), brauw=(.034 * schr, .4 * schr), hoofd=(.25 * schr, -.55 * u, 0.), hand=((mix(.06, .36, schr), .34, mix(0., .60, schr) + f), (mix(.06, .36, schr), -.34, mix(0., .60, schr) - f)), lach=.5 - 1.3 * schr, hip=.78, val=-v, breed=.8), m_ if m_["mond"] > .03 else {}))
        gespat(rn, sp, [(TF[4] + .34, 0, 1.6, z(0, 1.6)), (TF[4] + .34, -.1, 2.1, z(0, 2.1)), (TF[3] + .36, 0, 1.2, z(0, 1.2)), (TF[2] + .36, 0, .5, z(0, .5))], t, 2.0, 2.6); kp = zs(seg(t, 2.05, 2.25)); hy = mix(-1.15 * zs(seg(t, .15, .4)), .1, kp); Mm.zet(T_(XL - .25, -1.12, z(XL - .25, -1.12) - .02) @ Rz(pi - .55), schrijf=t if t > 2.05 else None, hoofd=(hy, .30 - .28 * kp, 0.), lid=.34 + .6 * knip(t, .9), arm=((1.2, -.1), (1.2, -.1)) if t <= 2.05 else ((1.25, -.25), (1.35 + .05 * sin(t * 23), -.25)), adem=sin(t * 3))
        kijkt((-9.5, .10, 1.25), (0, .06 + .44 * zs(seg(t, 1.4, 2.1)), z(0, 0) + .66), mix(80, 74, zs(seg(t, 1.4, 2.1))), None, 5.0, 0, t, .6 + 1.6 * math.exp(-max(0, t - 2.42) * 9) * (t > 2.42))
    return go
# ---------------------------------------------------------------- g: geschrokken stuift de kudde uiteen
def hg():
    buiten(); r = np.random.default_rng(8); z = veld(); bos(r, BOS); K = kudde(geel=dict(kaal="l")); Mm = Onderz(False); gl_ = obj("hschoen", K["geel"].o["har"].data); rn, sp = poef(4200, 51, .005, .030); donker(); HD = dict(rood=2.52, geel=-2.45, groen=1.45, roze=-1.35, blauw=.35); T0 = .42
    def go(t):
        ST = []
        for i, n in enumerate(NM):
            a = HD[n]; d = max(0, t - T0 - .03 * i); s = 4.6 * d * d / (d + .22) * 1.35; x0, y0 = .36 * cos(a) + .15, .36 * sin(a); pad = lambda q, a=a, x0=x0, y0=y0: (x0 + q * cos(a), y0 + q * sin(a), a); sch = zs(seg(t, .05, .16)); ho = .12 * bol(t, .20, .07)
            if d <= 0: aa = a + (pi - a if a > 0 else -pi - a) * .55; K[n].zet(x0, y0, z(x0, y0), aa, dz=ho, lid=.3 * (1 - sch), brauw=(.036 * sch, .5 * sch), mond=.75 * sch, breed=.8, lach=-.5 * sch, hand=((.20 * sch + .05, .32 + .1 * sch, .62 * sch), (.20 * sch + .05, -.32 - .1 * sch, .62 * sch)), hip=.80 - .12 * zs(seg(t, .28, .40)), rek=1 + .10 * bol(t, .2, .06) - .08 * zs(seg(t, .28, .40)), voet=((0, .13, ho * .9), (0, -.13, ho * .9)))
            else: w = s / 1.15 * tau; loop(K[n], pad, s, z, C=1.15, sjok=1.7, lid=0., brauw=(.036, .55), mond=.85, breed=.9, hoofd=(0., -.15, .1 * sin(w)), hand=((.16 + .1 * sin(w), .42, .78 + .1 * sin(w * 2)), (.16 - .1 * sin(w), -.42, .78 - .1 * sin(w * 2))), hip=.74 + .04 * cos(2 * w))
            ST += [(T0 + .03 * i + .09 * k, x0 + .9 * k * .5 * cos(a), y0 + .9 * k * .5 * sin(a), z(x0, y0)) for k in range(4)]
        gespat(rn, sp, ST, t, 1.3, 2.2); u = seg(t, .45, 1.38); gz_ = z(-.95, .18); gl_.matrix_world = T_(mix(-.1, -.95, u), mix(0, .18, u), gz_ + .045 + 1.1 * (1 - u) + 2.5 * u * (1 - u) + .05 * bol(t, 1.46, .04)) @ Rz(2.2 + 5 * (1 - u)) @ Ry(pi / 2 * 1. + 13 * (1 - u)) if t > .45 else WEG
        hy = -.15 + .95 * zs(seg(t, .50, .66)) - 1.75 * zs(seg(t, .85, 1.02)) + 1.45 * zs(seg(t, 1.30, 1.46)); Mm.zet(T_(-1.0, -.36, z(-1.0, -.36) - .02) @ Rz(pi - .05), hoofd=(hy, .42 * zs(seg(t, 1.34, 1.5)), 0.), lid=.30 + .6 * knip(t, .76, 1.72), arm=((.9, -.2), (.9, -.2)), adem=sin(t * 3)); kijkt((-6.2, .05, 1.02), (0, 0, z(0, 0) + mix(.66, .42, zs(seg(t, .8, 1.6)))), mix(74, 108, zs(seg(t, .75, 1.6))), 5.2, 5., 0, t, .8)
    return go
# ---------------------------------------------------------------- h: bij de boom
def boom(r, z):
    a = np.arange(40) * tau / 40; zz_ = np.linspace(-.3, 4.4, 60); R_ = (.20 - .018 * zz_)[:, None] * (1 + .05 * np.cos(a * 5 + 1) + .05 * (vnoise(np.cos(a)[None] * 4 + 9, np.sin(a)[None] * 4 + zz_[:, None] * 3, 6) - .5) * 2) + .10 * np.exp(-np.maximum(0, zz_ - .0) / .12)[:, None]; v = np.stack([R_ * np.cos(a), R_ * np.sin(a), np.repeat(zz_[:, None], 40, 1)], -1).reshape(-1, 3); i = np.arange(59)[:, None] * 40; j = np.arange(40)[None]; j2 = (j + 1) % 40
    n = NT("bast"); g = n.n("TexCoord").outputs["Object"]; q = n.n("Mapping", {0: g, 3: (9., 9., 1.6)}).outputs[0]; w = n.n("TexNoise", {"Vector": q, "Scale": 3.2, "Detail": 8., "Roughness": .65}).outputs[0]; c = n.n("Mix", {0: w, 6: lin("#2E1F15"), 7: lin("#8A6242")}, data_type="RGBA").outputs[2]; M = n.done(n.n("BsdfPrincipled", {"Base Color": c, "Roughness": .9, "Normal": n.n("Bump", {"Height": w, "Strength": .9, "Distance": .03}).outputs[0]}).outputs[0]); o = mesh("boom", v, np.stack([i + j, i + j2, i + 40 + j2, i + 40 + j], -1).reshape(-1, 4), M); o.matrix_world = T_(0, 0, z(0, 0))
    G = den(r, 4.2, 9); [setattr(q, "matrix_world", T_(0, 0, z(0, 0) + 2.55)) for q in G]
def hh():
    buiten(); r = np.random.default_rng(9); z = veld(); bos(r, BOS); K = kudde(); Mm = Onderz(False); boom(r, z); T5 = {n: mob() for n in NM if n != "groen"}; br = mesh("hschoen", *merge([bolv((.055, .030, .030), (0, 0, .0), 20), bolv((.050, .034, .008), (0, 0, .004), 20)]), fl("brood2", "#D9A55A", .8)); donker(); CUT = (0., .92, 1.91, 2.61, 3.42); WIE_ = ("blauw", "roze", "geel", "rood"); RG = dict(rood=0., groen=1.22, roze=-1.22, blauw=2.35, geel=-2.35); KT = dict(blauw=0, roze=1, geel=1, rood=0)
    def go(t):
        k = sum(NU[0] >= c - 1e-6 for c in CUT) - 1; tt = t - CUT[k]; T0_ = 19. + t
        for n in NM:
            m_ = zeg(n, T0_) if n != "groen" else dict(mond=.2 + .2 * sin(t * 17), breed=.9); R_ = .66
            if k < 4:
                if WIE_[k] != n: K[n].zet(0, 0, -900, 0); [setattr(q, "matrix_world", WEG) for q in T5.get(n, ())]; continue
                sg = (-1) ** k; x, y, a = -.42, .0, pi; h = dict(hoofd=(.22 * sg - .5 * sg * zs(seg(tt, .30, .46)), -.06 * m_["mond"], .10 * sg), kijk=(.35 * sg - .8 * sg * zs(seg(tt, .26, .36)), 0.), lid=.0, brauw=(.020 + .016 * m_["mond"], (.45, .5, -.15, -.55)[k]), buk=.05 + .10 * m_["mond"] * (k in (0, 3)), rek=1 + .03 * m_["mond"])
            else: a = pi + RG[n]; x, y = R_ * cos(a), R_ * sin(a); i = NM.index(n); h = dict(hoofd=(.35 * sin(t * 4.2 + i * 2), -.05, .08), kijk=(.4 * sin(t * 4.2 + i * 2 + .5), 0.), lid=.05, brauw=(.026, .45), mond=.35 + .35 * sin(t * 15 + i * 2), lach=-.3); m_ = dict(breed=.9) if n != "groen" else m_
            if n == "groen": h.update(lid=.55, brauw=(0., 0.), lach=.4, hoofd=(.15, .1, 0.), kijk=(0., .1), hand=((.06, .30, .0), (.25, -.06, .52))); hd_ = True
            else: h.update(hand=OOR(KT[n])["hand"]); h["hand"] = tuple((a_, b_, c_ + (.06 * sin(t * 13 + i_) * .6 + .28 * (k in (0, 3)) if c_ < .2 else 0)) for i_, (a_, b_, c_) in enumerate(h["hand"]))
            K[n].zet(x, y, z(x, y), a, **tel(leef(t, NM.index(n)), h, m_))
            if n == "groen": br.matrix_world = K[n].K @ T_(.205, -.01, -.115)
            else: aan_oor(K[n], T5[n], KT[n])
        if k < 4: br.matrix_world = WEG if k < 4 else br.matrix_world; Mm.zet(WEG); hm = K[WIE_[k]].K.translation; kijkt((-4.2, .16 * (-1) ** k, hm.z + .02), (-.42, 0, hm.z - .13), 122 + 10 * tt, None, 3.0, .05 * (-1) ** k, t, .9)
        else: f = zs(seg(tt, .50, .68)); Mm.zet(T_(-1.75, -.62, z(-1.75, -.62) - .02) @ Rz(pi + .15), hoofd=(mix(-.55, .05, f), .28 * zs(seg(tt, .8, .95)), .10 * sin(tt * 22) * seg(tt, .72, .8)), lid=.34 + .62 * zs(seg(tt, .78, .92)), arm=((.9, -.2), (.9, -.2)), adem=sin(t * 3)); u = eo(seg(tt, 0, 1.18)); kijkt((-8.2, .0, mix(2.3, 2.5, u)), (-.1, -.02, z(0, 0) + mix(.84, .92, u)), mix(112, 92, u), None, 5., 0, t, .6)
    return go
# ---------------------------------------------------------------- i: het ontmoetingspunt
PLK = dict(blauw=(3.3, 1.05), groen=(.55, 1.70), rood=(-2.1, .95), geel=(2.5, -1.25), roze=(-1.0, -1.55))
def hi():
    buiten(118, 24, "#FFE2BC", 4.1, .09); r = np.random.default_rng(10); z = veld(); bos(r, [(7, 3.8, 1.), (9, -3.9, 1.1), (12, .9, 1.), (15, 6.5, 1.3), (16, -9, 1.2), (20, -3.5, 1.3), (21, 11, 1.3)]); K = kudde(); Mm = Onderz(False); Pn = pin(); pc = (.35, .05); rn, sp = poef(3600, 61, .005, .035); St_ = {}
    for i, n in enumerate(NM): x, y = PLK[n]; d = V((pc[0] - x, pc[1] - y)); L_ = d.length; q = np.linspace(.22 / L_, 1 - .30 / L_, 70); nx, ny = -d.y / L_, d.x / L_; w = .22 * np.sin(q * tau) * (-1) ** i; St_[n] = lint("lr" + n, np.stack([x + d.x * q + nx * w, y + d.y * q + ny * w], 1), z, .085)
    bl = {n: [mesh("pin", *bolv((.135,) * 3, k=28), licht("stip" + n, KLR[n], 1.15)), mesh("pin", *tube(np.stack([.165 * np.cos(np.linspace(0, tau, 41)), .165 * np.sin(np.linspace(0, tau, 41)), 0 * np.linspace(0, 1, 41)], 1), .022, 8), licht("stipw", "#FFFFFF", 1.1))] for n in NM}
    # het telefoontje met een eigen kaartje
    Ph = [pmesh("tel", *extrude([(q * .082 + .030 * cos(w), p * .182 + .030 * sin(w)) for q, p, w0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for w in np.linspace(w0, w0 + pi / 2, 6)], .016), glans("telz", "#15171C", .2), WEG)]; e_ = lambda nm, c, s_=1.: licht("k-" + nm, c, s_); Ph.append(mesh("tel", *box(.001, .186, .386, (-.0090, 0, 0)), e_("bg", "#DCE9F5", .95), smooth=False)); yz = lambda P, br, d: (lambda P: (lambda D: (np.vstack([np.c_[0 * P[:, 0] - d, P - D * br], np.c_[0 * P[:, 0] - d, P + D * br]]), np.stack([np.arange(len(P) - 1), np.arange(len(P) - 1) + 1, np.arange(len(P) - 1) + len(P) + 1, np.arange(len(P) - 1) + len(P)], 1)))(np.stack([-np.gradient(P[:, 1]), np.gradient(P[:, 0])], 1) / (np.linalg.norm(np.gradient(P, axis=0), axis=1)[:, None] + 1e-9)))(np.array(P, float))
    Ph += [mesh("tel", *merge([box(.001, .046, .013, (-.0150, 0, .176)), bolv((.0006, .0065, .0065), (-.0150, .023, .176), 16), bolv((.0006, .0065, .0065), (-.0150, -.023, .176), 16), box(.001, .060, .004, (-.0150, 0, -.180))]), fl("eiland", "#101215", .3), smooth=False)]
    u = np.linspace(0, 1, 40)
    for nm, c, P in (("berg", "#FFFFFF", None), ("bl", "#2F7FC2", np.stack([-.055 + .09 * np.sin(u * 2.6), .17 - .33 * u], 1)), ("rd", "#D3281E", np.stack([.06 - .09 * np.sin(u * 2.9), .15 - .30 * u], 1)), ("zw", "#3A4250", np.stack([-.08 + .165 * u, -.03 + .04 * np.sin(u * 6)], 1))):
        if P is not None: Ph.append(mesh("tel", *yz(P, .0035, .0100), e_(nm, c, .9), smooth=False))
    sch = lambda R_, d: (lambda a: (np.vstack([[[-d, 0, 0]], np.stack([0 * a - d, R_ * np.cos(a), R_ * np.sin(a)], 1)]), np.array([(0, 1 + k, 1 + (k + 1) % 28) for k in range(28)])))(np.arange(28) * tau / 28); SP = dict(blauw=(.055, .125), groen=(-.060, .060), rood=(-.050, -.120), geel=(.062, .015), roze=(.050, -.105)); Dp = {n: [mesh("tel", *sch(.0150, .0112), e_("w", "#FFFFFF", 1.1), smooth=False), mesh("tel", *sch(.0115, .0120), e_("d" + n, KLR[n], 1.1), smooth=False)] for n in NM}; a = np.linspace(-.55, pi + .55, 24); dv = np.vstack([[[-.0135, 0, 0.]], np.stack([0 * a - .0135, .021 * np.cos(a), .046 + .021 * np.sin(a)], 1)]); Gp = [mesh("tel", dv, np.array([(0, 1 + k, 2 + k) for k in range(23)]), e_("pin", "#FF9A10", 1.3), smooth=False), mesh("tel", sch(.0085, .0145)[0] + (0, 0, .046), sch(.0085, .0145)[1], e_("w", "#FFFFFF", 1.1), smooth=False)]; donker(); TC = 1.72; TL = 2.02; MP = (-30., 0.)
    def go(t):
        dicht = NU[0] < TC - 1e-6; tp = zs(seg(t, 1.08, 1.22)) - zs(seg(t, 1.34, 1.5))
        if dicht:
            g = z(0, 0); zu = bol(t, .40, .22); M = T_(-1.5, -.15, g - .02) @ Rz(pi - .62); Q = T_(-1.72, .15, g + .33) @ Rz(.10) @ Ry(.06); Mm.zet(M, buk=.10 * zu + .05 * tp, hoofd=(mix(.45, -.25, zs(seg(t, .55, .75))) * 1., .22 * zu + .05 + .10 * tp, 0), lid=mix(.34, .9, zu) + .5 * knip(t, 1.55), arm=((1.1, -.2), (mix(1.0, 1.85, tp), mix(-.2, -.30, tp))), mond=.6 * St.mond("marmot", 23.6 + t)[0], adem=sin(t * 3))
            for q in Ph: q.matrix_world = Q
            for i, n in enumerate(NM): p_ = 1 + .18 * sin(t * 7 + i); [setattr(q, "matrix_world", Q @ T_(0, SP[n][0] + .004 * sin(t * 2 + i * 2), SP[n][1]) @ Sc(p_)) for q in Dp[n]]
            na = t - 1.24; v_ = veer(na / .30) if na > 0 else 0.
            for q in Gp: q.matrix_world = Q @ T_(0, 0, -.015 + .10 * (1 - min(1, v_))) @ Sc(max(.001, v_)) if na > 0 else WEG
            for n in NM: K[n].zet(0, 0, -900, 0); [setattr(q, "matrix_world", WEG) for q in bl[n]]; setv("lr" + n, 0.)
            for q in Pn: q.matrix_world = WEG
            sp(np.full((len(rn), 3), -900.)); kijkt((-4.6, .06, g + .62), (-1.6, .02, g + .34), mix(112, 150, zs(seg(t, .5, 1.1))), None, 4., 0, t, .7); return
        for q in Ph + Gp + [o for L_ in Dp.values() for o in L_]: q.matrix_world = WEG
        Mm.zet(T_(.05, -1.0, z(.05, -1.0) - .02) @ Rz(pi * .62), hoofd=(0., -.15, 0.), lid=.3, arm=((.9, -.2), (.9, -.2))); g = z(*pc); u = seg(t, TC, TL); na = t - TL; rk = 1 - .28 * math.exp(-na * 9) * cos(na * 24) * (na > 0); hg_ = 3.4 * (1 - u ** 2); sc_ = 1.05
        for q in Pn: q.matrix_world = T_(*pc, g - .06 + hg_) @ Rz(.0 + 2.2 * (1 - eo(seg(t, TC, TL + .5)))) @ Dg(sc_ / math.sqrt(rk), sc_ / math.sqrt(rk), sc_ * rk)
        wolk(rn, sp, na, (*pc, g), (.25, .25), 2.2, 3.4, g)
        for i, n in enumerate(NM):
            x, y = PLK[n]; nr = math.atan2(pc[1] - y, pc[0] - x); T1 = TL + .10 + .05 * i; w = zs(seg(t, T1, T1 + .28)); a0 = nr + pi * .75 * (-1) ** i; sc2 = zs(seg(t, TL, TL + .10)); ho = .14 * bol(t, TL + .10 + .03 * i, .06); K[n].zet(x, y, z(x, y), mix(a0, nr, w), dz=ho, voet=((0, .11, ho), (0, -.11, ho)), **tel(leef(t, i), dict(lid=.0 if t > TL else .3, brauw=(.03 * sc2, .3), mond=.5 * sc2, lach=.9 * w, hand=((.06 + .15 * w, .30 + .12 * w, .0 + .80 * w * (i % 2)), (.06 + .15 * w, -.30 - .12 * w, .80 * w * (1 - i % 2))))))
            v_ = veer((t - T1 - .05) / .35) if t > T1 + .05 else 0.; top = z(x, y) + (1.34 + .22) * (.55 + .45 * K[n].lang) + .40; B_ = T_(x, y, top + .04 * sin(t * 5 + i))
            bl[n][0].matrix_world = B_ @ Sc(max(.001, v_)); bl[n][1].matrix_world = B_ @ Rz(0.) @ Ry(pi / 2 - .30) @ Sc(max(.001, v_)); setv("lr" + n, (St_[n] + .5) * zs(seg(t, T1 + .12, T1 + 1.05)))
        kijkt((-12.5, .0, 6.9), (.15, .05, g + .55), mix(108, 100, eo(seg(t, TC, 3.8))), None, 8., 0, t, .5 + 3 * math.exp(-max(0, na) * 8) * (na > 0))
    return go
# ---------------------------------------------------------------- j en k: weer samen, en dan
HP = dict(blauw=(.42, .34, -.10), groen=(.02, .60, -.30), rood=(.0, .04, 0.), geel=(.42, -.36, .10), roze=(-.02, -.50, .32))
KN = dict(blauw=dict(hand=((.10, .46, .20), (.14, -.44, .30))), groen=dict(hand=((.18, .30, .10), (.20, -.40, .42))), rood=dict(hand=((.22, .24, .10), (.22, -.24, .10))), geel=dict(hand=((.14, .44, .42), (.10, -.44, .28))), roze=dict(hand=((.20, .42, .56), (.16, -.30, .10))))
def samen(slot):
    buiten(118, 24, "#FFE2BC", 4.2, .09); r = np.random.default_rng(11); z = veld(); bos(r, BOS); K = kudde(); Mm = Onderz(False); Pn = pin(); px = (1.75, .02); [setattr(q, "matrix_world", T_(*px, z(*px) - .06) @ Sc(1.35)) for q in Pn]; VN = dict(blauw=(4.2, 2.3), groen=(1.2, 3.9), rood=(5.2, -.9), geel=(4.0, -2.5), roze=(.9, -3.7)); q = np.linspace(0, 1, 90)
    for i, n in enumerate(NM): (x0, y0), (x1, y1, _) = VN[n], HP[n]; f = 1.5; lint("ls" + n, np.stack([mix(x0 + (x0 - x1) * f, x1 + .15, q), mix(y0 + (y0 - y1) * f, y1, q)], 1), z, .085); setv("ls" + n, 99.)
    rn, sp = poef(3000, 71, .005, .028); donker(); TA = dict(groen=.72, roze=.82, blauw=.92, geel=1.00, rood=.62)
    def go(t):
        ST = []; kl_ = 0 if slot else 1.
        for i, n in enumerate(NM):
            x, y, d = HP[n]; ta = TA[n]; h = tel(dict(lach=1., lid=.45, brauw=(.012, .05), breed=1.), KN[n])
            if not slot:
                m_ = zeg(n, 27.4 + t); nb = [TA[k] for k in NM if TA[k] > ta]; st = sum(math.exp(-(t - q) * 7) * sin((t - q) * 26) * (t > q) for q in nb + [ta]); jx = .035 * st * (1 if y > 0 else -1)
                if t < ta:
                    (x0, y0) = VN[n]; a = math.atan2(y - y0, x - x0); L_ = math.hypot(x - x0, y - y0); s = L_ - 4.6 * (ta - t); pad = lambda q, a=a, x0=x0, y0=y0: (x0 + q * cos(a), y0 + q * sin(a), a); w = s / 1.1 * tau; loop(K[n], pad, s, z, C=1.1, sjok=1.3, lach=.9, lid=.05, mond=max(.5, m_["mond"]), breed=1.1, brauw=(.03, .2), hoofd=(0., -.1, .08 * sin(w)), hand=((.24, .46, .55 + .08 * sin(w)), (.24, -.46, .55 - .08 * sin(w))))
                    ST += [(ta, x + .1, y, z(x, y))]; continue
                na = t - ta; a = math.atan2(y - VN[n][1], x - VN[n][0]); dd = (pi + d - a + pi) % tau - pi; w = zs(seg(na, 0, .22)); ho = .16 * sin(pi * seg(na, 0, .26)) + .055 * abs(sin((t - 1.3) * 8.5 + .5 * i)) * seg(t, 1.3, 1.5) * (1 - seg(t, 2.35, 2.7)); ST += [(ta, x + .1, y, z(x, y))]
                h = tel(h, dict(rek=1 - .09 * st, rol=.10 * st, mond=max(.0, m_["mond"], .55 * (1 - seg(t, 1.9, 2.3))), lid=mix(.05, .55, zs(seg(t, 1.9, 2.2))), hoofd=(.0, -.05, .10 * (1 if y > .05 else -1 if y < -.05 else 0) * -1)))
                K[n].zet(x, y + jx, z(x, y), pi + d + (w - 1) * dd, dz=ho, voet=((0, .11, 0), (0, -.11, 0)), **h)
            else:
                lk = math.atan2(HP["rood"][1] - y, -.9) ; lk = {"blauw": -.50, "groen": -.75, "geel": .50, "roze": .75}.get(n, 0.); k0 = tel(h, dict(hoofd=(0., -.05, .08 * (-1 if y > .05 else 1 if y < -.05 else 0)), kijk=(0., 0.)))
                if n == "rood": k1 = dict(k0, lach=.1, lid=.10, brauw=(.018, .45), kijk=(.55, 0.)); k2 = dict(k1, hand=((.14, .25, .92), (.20, -.10, .0)), kijk=(0., 0.), lach=.3, lid=.04); k3 = dict(k2, lach=.9, brauw=(.034, .6), lid=0., hoofd=(0., .03, .10)); kk = reeksv(t, (0, k0), (.55, k1, .25), (.85, k2, .50), (2.25, k3, .25)); m_ = zeg(n, 30.4 + t); kk["mond"] = m_["mond"]; kk["breed"] = m_["breed"] if m_["mond"] > .05 else kk.get("breed", 1.); wb = .02 * sin(t * 15) * seg(t, .9, 1.2); kk.update(knie=-.8 * zs(seg(t, .7, 1.)), voet=((0, mix(.11, .07, zs(seg(t, .7, 1.))), 0), (0, -mix(.11, .07, zs(seg(t, .7, 1.))), 0)), hip=.80 - .05 * zs(seg(t, .7, 1.)), rol=wb)
                else: k1 = dict(k0, hoofd=(lk, .0, 0.), kijk=(lk * .6, .0), lach=.1, lid=.12, brauw=(.006, -.1)); k2 = dict(k1, hoofd=(lk * .3, -.50, .12), kijk=(0., -.5), lid=.5, brauw=(.01, .5), lach=-.6, buk=-.12); k3 = dict(k2, hoofd=(lk * .2, .55, .1), lid=.9, lach=-.9, buk=.26, hip=.72); kk = reeksv(t, (0, k0), (1.05 + .07 * i, k1, .28), (2.18, k2, .22), (3.0 + .05 * i, k3, .40)); m_ = zeg(n, 30.4 + t); kk.update(m_ if m_["mond"] > .03 else {})
                K[n].zet(x, y, z(x, y), pi + d, **tel(leef(t, i), kk))
        if not slot: gespat(rn, sp, ST, t, 1.6, 1.9)
        else: sp(np.full((len(rn), 3), -900.))
        g = z(-.3, 0); M0 = T_(-.345, -.20, g); na = t - 1.02
        if not slot: u = zs(seg(t, .58, .90)); hop = .30 * sin(pi * seg(t, .58, .95)); kn_ = (1 - .22 * math.exp(-max(0, na) * 8) * cos(max(0, na) * 25)) if na > 0 else 1.; Mm.zet(M0 @ T_(0, 0, -.02 + .46 * u + hop * .4) @ Rz(pi) @ Dg(1, kn_, 2 - kn_ if kn_ < 1 else 1), hoofd=(.9 * (1 - u) * sin(t * 7), -.05, .0), lid=mix(.0, .36, zs(seg(t, 1.5, 1.8))) if t > .55 else .3, arm=((mix(.9, 1.5, u), .9 * u - .2), (mix(.9, 1.5, u), .9 * u - .2)), mond=.5 * bol(t, 1.05, .15))
        else: f = zs(seg(t, 2.35, 2.6)); Mm.zet(M0 @ T_(0, 0, .44) @ Rz(pi), hoofd=(mix(0, -.55, zs(seg(t, 1.25, 1.45))) * (1 - f), .25 * f, 0.), lid=.36 + .6 * max(f * (1 - seg(t, 3.3, 3.4)), knip(t, .4)), arm=((1.5, .7), (1.5, .7)))
        if not slot: kijkt((-7.4, .05, 1.15), (0, .03, z(0, 0) + .80), mix(80, 112, zs(seg(t, .5, 2.6))), None, 4., 0, t, .7 + 1.5 * math.exp(-max(0, t - 1.) * 6) * (t > 1.))
        else: u = zs(seg(t, 2.0, 2.9)); kijkt((-7.4, .05, 1.15), (0, .03, z(0, 0) + mix(.84, 1.26, u)), mix(116, 100, u), None, 4., 0, t, .5)
    return go
def hj(): return samen(0)
def hk(): return samen(1)
NU = Lu.NU; N.SHOTS = {k: v[1] for k, v in TB.items()}; N.FN = {k: globals()[k] for k in list(TB) + ["pp"] if k in globals()}; N.MOVE = N.MOVE + tuple(VR) + ("vogel", "pin", "sneeuwval", "hschoen", "lint2", "boom")
if __name__ == "__main__": N.main()
