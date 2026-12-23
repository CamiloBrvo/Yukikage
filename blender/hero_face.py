"""The hero's head as a signed distance sculpt: lean man of thirty. Bones first (cranium, orbit, zygoma, mandible), then muscles and fat, then the soft edges (lids, lips, nostrils, ears).
Clay preview:  Blender -b --factory-startup -P blender/hero_face.py -- <out.jpg>"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H
import hero_kit as K
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, smin, smax, ell, rcone, chain, rotm, noise, fbm, curve


class HeroFace(H.Face):
    def __init__(s, **k):
        super().__init__(**{**dict(open=.70, slant=10, eye=1.02, neck=1.), **k})
        s.E = V(.0312, -.0668, 1.6520)

    # narrow, slightly hooded almond; a = towards the temple, b = up
    def lid_up(s, a): t = np.clip((a / s.eye + .0003) / .0150, -1, 1); return (.0058 * s.open * (1 - np.abs(t) ** 2.4) ** .72 * (1 + .10 * t) - .0002) * s.eye
    def lid_lo(s, a): t = np.clip((a / s.eye + .0003) / .0150, -1, 1); return (-.0036 * (.5 + .5 * s.open) * (1 - np.abs(t) ** 2.2) ** .85 * (1 + .30 * t) - .0004) * s.eye

    def skull(s, P):
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); d = ell(P, (0, .016, 1.688), (.0735, .0940, .0870)); d = smin(d, ell(P, (0, -.020, 1.693), (.0605, .0660, .0690)), .03); return smin(d, ell(P, (0, .026, 1.636), (.058, .070, .060)), .04)

    def __call__(s, P):
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); x, y, z = P.T; fr = y < -.05
        d = s.skull(P)
        d = smax(d, -ell(P, (.0860, -.052, 1.690), (.0165, .030, .030)), .030)                                          # temple
        # ---- bones of the face
        d = smin(d, ell(P, (0, -.031, 1.632), (.0500, .0490, .0540)), .030)
        d = smin(d, ell(P, (0, -.030, 1.594), (.0380, .0510, .0360)), .026); d = smin(d, ell(P, (0, -.030, 1.5700), (.0330, .0400, .0200), rotm(14)), .026)
        d = smin(d, rcone(P, (.0470, .004, 1.5895), (.0150, -.0690, 1.5550), .0110, .0110), .016)                        # body of the mandible
        d = smin(d, rcone(P, (.0470, .004, 1.5895), (.0600, .006, 1.6400), .0105, .0090), .020)                          # ramus
        d = smin(d, ell(P, (.0055, -.0785, 1.5535), (.0130, .0110, .0115)), .014)                                        # chin, two soft points
        d = smin(d, rcone(P, (.0395, -.0565, 1.6320), (.0630, -.0160, 1.6400), .0110, .0070), .026)                      # zygoma and its arch
        d = smin(d, ell(P, (.0500, -.0080, 1.6090), (.0085, .0190, .0230), rotm(-14)), .026)                              # masseter
        d = smin(d, ell(P, (.0480, -.0300, 1.6150), (.0115, .0250, .0200)), .030)                                       # buccal fill
        d = smin(d, rcone(P, (.0490, -.0300, 1.6270), (.0450, -.0360, 1.5980), .0105, .0095), .034)
        d = smax(d, -ell(P, (.0625, -.0480, 1.5990), (.0140, .0210, .0190), rotm(0, 0, 28)), .036)                       # hollow cheek
        d = smin(d, ell(P, (.0235, -.0660, 1.6170), (.0130, .0165, .0150), rotm(0, 24, 0)), .020)                        # front of the cheek
        # ---- brow ridge, orbit
        d = smin(d, chain(P, [(.0050, -.0805, 1.6640, .0080), (.0160, -.0815, 1.6655, .0082), (.0290, -.0780, 1.6705, .0080), (.0400, -.0690, 1.6735, .0070), (.0505, -.0550, 1.6715, .0052)]), .014)
        d = smax(d, -ell(P, (.0310, -.0950, 1.6515), (.0190, .0190, .0105), rotm(0, -10, 0)), .012)
        d = smax(d, -ell(P, (.0140, -.0910, 1.6505), (.0060, .0110, .0080)), .012)                                       # inner corner, deep beside the nose
        e = np.linalg.norm(P - s.E.astype(F), axis=1) - s.er * 1.130; d = smin(d, e, .0070)
        # ---- nose: narrow straight bridge, small high wings
        d = smin(d, chain(P, [(0, -.0790, 1.6640, .0062), (0, -.0880, 1.6500, .0048), (0, -.0975, 1.6330, .0050), (0, -.1040, 1.6200, .0058)]), .013)
        d = smin(d, chain(P, [(.0030, -.0780, 1.6480, .0060), (.0060, -.0860, 1.6260, .0060), (.0060, -.0900, 1.6120, .0060)]), .010)
        d = smin(d, ell(P, (0, -.1040, 1.6135), (.0082, .0080, .0072)), .007)                                            # tip
        d = smin(d, ell(P, (.0110, -.0925, 1.6100), (.0056, .0098, .0062), rotm(-14)), .0050)                            # wing
        d = smin(d, chain(P, [(0, -.1040, 1.6085, .0036), (0, -.0925, 1.6035, .0040)]), .006)                            # columella
        d = d + .0011 * bump(x, .0155, .0022) * bump(z, 1.6125, .0060) * fr                                              # crease around the wing
        d = smax(d, -ell(P, (.0062, -.0960, 1.6030), (.0028, .0052, .0030), rotm(0, 0, -16)), .0030)                     # nostril
        # ---- mouth
        d = smin(d, ell(P, (0, -.0700, 1.5830), (.0265, .0215, .0200)), .016)
        zc = s.zc(x); L = s.lips
        d = smin(d, chain(P, [(0, -.0905, 1.5868, .0030 * L), (.0050, -.0905, 1.5878, .0033 * L), (.0140, -.0862, 1.5858, .0025 * L), (.0225, -.0790, 1.5832, .0012)]), .0050)
        d = smin(d, chain(P, [(0, -.0892, 1.5785, .0042 * L), (.0085, -.0880, 1.5788, .0038 * L), (.0190, -.0815, 1.5815, .0014)]), .0050)
        d = d + .0022 * np.exp(-((z - zc) / .0012) ** 2) * ss(.0255, .0190, x) * fr
        d = d + .0016 * bump(x, .0258, .0032) * bump(z, 1.5820, .0050) * fr                                              # corner of the mouth
        d = d + .0012 * bump(x, 0, .0030) * bump(z, 1.5965, .0052) * fr - .0005 * bump(x, .0050, .0022) * bump(z, 1.5965, .0060) * fr      # philtrum
        d = d + .0026 * bump(x, 0, .015) * bump(z, 1.5695, .0050) * fr                                                   # under the lip
        d = d + .0013 * bump(x - (.0185 + np.clip(1.609 - z, 0, .1) * .55), 0, .0032) * ss(1.580, 1.592, z) * ss(1.613, 1.604, z) * fr    # nasolabial fold, just a plane change
        # ---- lids
        a, b, c = s.eye_loc(P); al = np.maximum(b - s.lid_up(a), s.lid_lo(a) - b); al = np.maximum(al, np.abs(a + .0003 * s.eye) - .0150 * s.eye); d = np.where((c > 0) & (e < .02), smax(d, -al, .0014), d)
        w = (np.abs(a) < .019) * (c > 0); d = d + .0011 * bump(b - s.lid_up(a) - .0030 * s.eye, 0, .0009) * w * ss(.018, .010, np.abs(a)) + .0007 * bump(b - s.lid_lo(a) + .0050, 0, .0014) * w * ss(.017, .008, np.abs(a - .002))
        # ---- scars, slightly sunken
        d = d + .0006 * s.scar(P)
        d = smin(d, ell(P, (.0640, .0240, 1.6320), (.0085, .0130, .0230)), .012)
        d = smin(d, s.ear_d(P), .0055)
        # ---- neck: column, sternomastoid, larynx
        n = s.neck; d = smin(d, rcone(P, (0, .034, 1.45), (0, .022, 1.60), .0530 * n, .0470 * n), .018); d = smin(d, rcone(P, (.0540, .024, 1.612), (.015, -.026, 1.470), .0095, .0085), .014); return smin(d, ell(P, (0, -.0215, 1.520), (.0085, .0085, .0120)), .016)

    def zc(s, x): return 1.5826 - .0010 * (x / .024) ** 2 + .0008 * bump(x, .008, .006)
    def scar(s, P):
        """0..1 along two old cuts, on his left side only: cheek, brow"""
        return np.zeros(len(P), F)

    def ear_d(s, P):
        R = rotm(0, -12, 0) @ rotm(0, 0, 26) @ rotm(-12); c = V(.0745, .0160, 1.6380); q = (P - c.astype(F)) @ R.astype(F); u, v, w = q.T                      # u out, v back, w up
        r = np.sqrt((v / .0170) ** 2 + ((w - .002) / .0290) ** 2) ; plate = ell(q, (0, 0, .002), (.0052, .0165, .0290)); lobe = ell(q, (-.0015, -.0060, -.0255), (.0042, .0072, .0085)); d = smin(plate, lobe, .007)
        an = np.arctan2(w - .002, -v)                                                                                   # 0 in front, pi/2 up
        hel = np.sqrt(((r - .93) * .020) ** 2 + (u - .0040) ** 2) - .0024 * ss(-2.3, -1.2, np.where(an < -1.9, an + 0, an)); d = smin(d, hel, .0030)               # helix
        d = smax(d, -ell(q, (.0058, .0010, .0050), (.0038, .0118, .0215)), .0030)                                        # hollow
        d = smin(d, chain(q, [(.0020, .0060, -.0140, .0026), (.0030, .0072, .0000, .0027), (.0026, .0040, .0130, .0022)]), .0030)       # antihelix
        d = smax(d, -ell(q, (.0060, -.0030, -.0040), (.0060, .0068, .0088)), .0030)                                      # concha
        return smin(d, ell(q, (.0015, -.0120, -.0050), (.0035, .0036, .0056)), .0040)                                    # tragus


def bust_mesh(face, body, h=.0021, fine=.00115, low=1.24, width=.13):
    def f(P):
        d = np.full(len(P), 9, F); m = P[:, 2] > 1.44; d[m] = face(P[m]); k = P[:, 2] < 1.54
        if k.any(): d[k] = smin(d[k], np.maximum(body(P[k], arms=False), (P[k][:, 2] - 1.485)), .045)
        return d
    X = H.axis(-width, width, h, [(-.054, .054, fine)]); Y = H.axis(-.135, .135, h * 1.15, [(-.120, -.050, fine)]); Z = H.axis(low - .02, 1.80, h * 1.3, [(1.54, 1.69, fine)]); P, T = H.surface_nets(f, X, Y, Z); return f, P, T


# ---------------------------------------------------------------- parts
HL = curve([(0, 1.7290), (.30, 1.7300), (.58, 1.7230), (.80, 1.7130), (.98, 1.6930), (1.12, 1.6640), (1.26, 1.6360), (1.40, 1.6400), (1.55, 1.6740), (1.80, 1.6680), (2.05, 1.6250), (2.5, 1.5900), (3.1416, 1.5800)])
hairline = lambda a: HL(np.clip(np.abs(a), 0, math.pi))[..., 0]


def bust(face, body, tris=7900, low=1.29, width=.13):
    f, P, T = bust_mesh(face, body, low=low, width=width); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; fr = ss(-.035, -.06, y); g = lambda cx, wx, cz, wz: np.exp(-(((x - cx) / wx) ** 2 + ((z - cz) / wz) ** 2) ** 2) * fr
    keep = np.clip(np.maximum.reduce([g(.031, .021, 1.652, .013), g(0, .029, 1.582, .011) * .92, g(0, .019, 1.608, .013) * .9, ss(.069, .076, x) * (np.abs(z - 1.638) < .036) * .72, fr * (z > 1.535) * (z < 1.72) * .55, .25 * (z > 1.53) * (z < 1.70), .08 * (z > 1.47)]), 0, 1)
    P, T = H.decimate(P, T, tris, keep); T = T[(P[T][:, :, 2].min(1) > low) & (np.abs(P[T][:, :, 0]).max(1) < width - .008)]; p = H.field_part(f, P, T, 'skin_hero', skin(face), H.head_st, isl='bust', dens=2.3); p.W = H.w_arm(p.P); z, y = p.P[:, 2], p.P[:, 1]
    k = np.maximum(ss(1.53, 1.565, z), ss(-.03, -.055, y) * ss(1.52, 1.545, z))[:, None]; p.W = p.W * (1 - k) + H.one(p.P, 'head') * k; p.f = f; return p


def skin(face, tone='c08e70', shadow='7c4433', lip='9d584a', stubble=.42):
    """weathered skin: painted planes, blood under nose, cheeks and ears (cold), stubble, two old scars, pores in the height"""
    tone, shadow, lip = (rgb(c) for c in (tone, shadow, lip)); warm = np.clip(tone * V(1.02, .70, .62), 0, 1); cool = tone * V(.80, .84, .92)
    def paint(q):
        P, N = q.P, q.N; x, y, z = P.T; ax = np.abs(x); fr = ss(-.02, -.05, y); hd = ss(1.535, 1.55, z); n = fbm(P, 34, 3); h = np.zeros(len(P)); ro = np.full(len(P), .56)
        c = tone[None] * (1 + .045 * n + .06 * np.clip(N[:, 2], -1, 1))[:, None]; c = mix(c, warm[None], hd * .16 * np.clip(fbm(P, 95, 9), 0, 1))
        red = np.maximum.reduce([.60 * bump(ax, .043, .017) * bump(z, 1.625, .014) * fr, .85 * bump(ax, 0, .013) * bump(z, 1.6115, .011) * ss(-.085, -.10, y), .55 * ss(.071, .079, ax) * bump(z, 1.638, .034)]); c = mix(c, warm[None], hd * red * .60)
        c = mix(c, cool[None], hd * .30 * np.maximum(ss(1.60, 1.575, z) * fr * (1 - ss(.026, .018, ax) * ss(1.569, 1.575, z)), bump(ax, .030, .013) * bump(z, 1.6385, .0065) * fr))              # jaw and rings under the eyes
        a, b, e = face.eye_loc(np.stack([ax, y, z], 1).astype(F)); up, lo = face.lid_up(a), face.lid_lo(a); r = np.hypot(a / 1.5, (b - .002) * 1.0); c = mix(c, shadow[None], hd * fr * .46 * ss(.0170, .0060, r) * (e > 0)); d = np.maximum(b - up, lo - b); ins = (np.abs(a) < .0158 * face.eye) & (e > 0); c = mix(c, (shadow * .45)[None], fr * ins * ss(.0022, .0002, d) * np.where(b > 0, .92, .50)); c = mix(c, warm[None] * .9, fr * ins * ss(.0030, .0012, d) * (b < 0) * .35)
        c = mix(c, (shadow * .55)[None], hd * fr * np.maximum(ss(.0034, .0010, np.hypot(ax - .0062, (z - 1.6040) * 1.2)) * (N[:, 2] < .1) * .9, .45 * bump(ax - .0160, 0, .0016) * bump(z, 1.6115, .006)))      # nostrils, wing crease
        # lips: dry, only slightly darker than the skin
        zc = face.zc(ax); w = np.clip(1 - (ax / .0240) ** 2, 0, 1); hi = zc + .0060 * w ** .6 * (1 - .22 * bump(ax, 0, .003)); lw = zc - .0072 * w ** .7; m = ss(-.0008, .0010, np.minimum(hi - z, z - lw)) * fr * (ax < .0245); c = mix(c, lip[None] * (1 + .10 * np.sin(ax * 2600 + 4 * n))[:, None], m * np.where(z > zc, .66, .46)); c = mix(c, rgb('33160f')[None], fr * ss(.0011, .0002, np.abs(z - zc)) * ss(.0258, .0215, ax) * .88); h += .00007 * np.sin(ax * 2600 + 4 * n) * m; ro = ro - .12 * m
        # stubble: jaw, chin, moustache, throat; short dark dots stretched downwards
        s = np.maximum.reduce([ss(1.582, 1.568, z) * ss(1.500, 1.545, z) * ss(.0, -.04, y), ss(.026, .040, ax) * ss(1.612, 1.586, z) * ss(1.53, 1.55, z) * ss(.03, 0, y), bump(z, 1.5945, .0048) * ss(.0290, .020, ax) * fr * (1 - .55 * bump(ax, 0, .003)), ss(.062, .069, ax) * ss(-.036, -.020, y) * ss(.006, -.006, y) * ss(1.595, 1.62, z)]) * (1 - m) * (.92 + .2 * fbm(P, 60, 5)); g = noise(np.stack([x * 1500, y * 1500, z * 700], 1), 1, 5); c = mix(c, (tone * .40 + V(.015, .025, .04))[None], stubble * np.clip(s, 0, 1) * np.clip(.52 + .75 * g, 0, 1)); h += .00010 * np.clip(g, 0, 1) * np.clip(s, 0, 1)
        # brow bed under the brow cards
        t = np.clip((ax - .0085) / .0440, 0, 1); bz = brow_z(t); c = mix(c, rgb('241a18')[None], fr * hd * .38 * ss(.0036, .0006, np.abs(z - bz)) * ss(.0085, .0150, ax) * ss(.053, .046, ax))
        # scars: pale sunken lines, a little pink on the borders
        for (x0, z0), (x1, z1), wd in SCARS: p0, p1 = V(x0, z0), V(x1, z1); L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; o = np.stack([x, z], 1) - p0; k_ = o @ u; k = np.abs(o[:, 0] * u[1] - o[:, 1] * u[0] + .0009 * np.sin(k_ * 190) + .0004 * np.sin(k_ * 610)); e_ = ss(-.001, .007, k_) * ss(L + .001, L - .010, k_) * fr; wv = wd * (.75 + .35 * np.sin(k_ * 330)); c = mix(c, warm[None] * .92, e_ * ss(wv * 3.4, wv, k) * .42); c = mix(c, np.clip(tone * V(1.13, 1.09, 1.06), 0, 1)[None], e_ * ss(wv, wv * .5, k) * .72); h -= .00042 * e_ * ss(wv * 1.6, 0, k)
        # scalp seen between the locks; the hairline dissolves into short strokes
        aa = np.arctan2(x, -(y - .01)); ed = z - hairline(np.abs(aa)); st_ = noise(np.stack([aa * 120, z * 16, z * 0], 1), 1, 8) + .5 * noise(np.stack([aa * 260, z * 26, z * 0], 1), 1, 9); k = np.maximum(ss(.0005, .0065, ed + .0055 * st_), .5 * ss(-.010, .004, ed + .0085 * st_)) * ss(1.55, 1.57, z); c = mix(c, rgb('15151b')[None], k * .96); h += .0003 * k * st_
        h += (.00006 * noise(P, 900, 6) + .00004 * noise(P, 1700, 7)) * (1 - k) * (1 - .6 * m); return dict(col=np.clip(c, 0, 1), h=h, rough=np.clip(ro + .05 * n - .10 * bump(ax, 0, .012) * fr * (z > 1.6), .3, .9), ao=1 - .35 * ss(.004, .0, np.abs(z - zc)) * fr * (ax < .023))
    paint.v2 = True; return paint


SCARS = (((.0545, 1.6400), (.0270, 1.5990), .0010), ((.0370, 1.6930), (.0425, 1.6605), .0008))
brow_z = lambda t: 1.6630 + .0135 * np.asarray(t) ** .85 - .0070 * ss(.60, 1.05, t)


def brows(face):
    """two layers of short hairs on cards that hug the ridge; the left brow is cut by the scar"""
    out = []; g = np.random.default_rng(8)
    for side in (1, -1):
        for ly in (0, 1):
            t = np.linspace(-.10, 1.08, 14); u = np.linspace(-1, 1, 4); X = np.stack([np.repeat((.0085 + .0440 * t)[:, None], 4, 1), np.full((14, 4), -.08), brow_z(np.clip(t, 0, 1))[:, None] + .0060 * u * (1 - .25 * ly)], -1); X = H.project(face, X, .0005 + .0011 * ly + .0004 * (1 - u ** 2)[None], 8); n = 170 - 60 * ly
            s0 = g.random(n) * 1.0; h0 = g.normal(0, .40, n) * (1 - .55 * s0) * ss(-.02, .10, s0) * .9; an = np.radians(np.interp(s0, [0, .12, .5, 1], [52, 24, 4, -12]) + g.normal(0, 7, n) - 18 * h0); ln = g.uniform(.0036, .0066, n) * np.interp(s0, [0, .2, 1], [.75, 1, .85]); bend = g.uniform(-.25, .05, n); br = g.uniform(.6, 1.7, n)
            if side > 0: k = np.abs(s0 - .705) > .035; s0, h0, an, ln, bend, br = (q[k] for q in (s0, h0, an, ln, bend, br))
            def paint(q, s0=s0, h0=h0, an=an, ln=ln, bend=bend, br=br):
                v, w = (q.r * 1.18 - .10) * .0440, (q.c * 2 - 1) * .0060 * (1 - .25 * ly); a = np.zeros(len(v)); col = np.zeros((len(v), 3))
                for s, h_, a_, l, b, k in zip(s0 * .0440, h0 * np.interp(s0, [0, .3, 1], [.0026, .0034, .0024]), an, ln, bend, br): dx, dy = v - s, w - h_; f = np.clip((dx * math.cos(a_) + dy * math.sin(a_)) / l, 0, 1); d = np.abs(-dx * math.sin(a_) + dy * math.cos(a_) - b * l * f * f); o = np.hypot(dx, dy) * 0; along = (dx * math.cos(a_) + dy * math.sin(a_)); m = ss(.00040, .00014, d / np.maximum(1 - .6 * f, .3)) * (along > 0) * (along < l); col = np.where((m > .3)[:, None], rgb('1b1514')[None] * k, col); a = np.maximum(a, m)
                return dict(col=np.clip(np.where((a > .05)[:, None], col, rgb('1d1716')[None]), 0, 1), a=np.clip(a * 1.2, 0, 1), h=.0002 * a, rough=.6)
            paint.v2 = True; X = X * V(side, 1, 1); p = K.grid(X, 'hair_hero', paint, 14, 4, w=lambda P: H.one(P, 'head'), out=V(0, .05, 1.66), isl=f'brow{side}{ly}', dens=2.6); p.occ = False; out.append(p)
    return out


def eyes(face, iris='3d2415', n=(19, 13)):
    """eyeball patches (wet, painted iris) and upper lash line"""
    r = face.er; az, el = np.meshgrid(np.linspace(-1.35, 1.35, n[0]), np.linspace(-.75, .75, n[1])); q = np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], -1); P = face.E + r * (q[..., :1] * face.ea + q[..., 1:2] * face.eu + q[..., 2:] * face.ef); col = rgb(iris)
    def paint(k):
        a, b, _ = face.eye_loc((k.P * V(1, 1, 1)).astype(F)); s = r / .0122; a, b = a / s, b / s; b0 = .0014; d = np.hypot(a, b - b0); R = .0059; an = np.arctan2(b - b0, a); c = mix(rgb('d9d2c8')[None], rgb('a5776a')[None], ss(.0075, .0145, np.abs(a)) * .75); i = mix(col[None] * .7, (col * 1.9 + .04)[None], ss(.002, -.0052, b - b0) * ss(R, R * .45, d)); i = i * (1 + .14 * np.sin(an * 23 + 3 * np.sin(an * 7)) * ss(.002, .004, d))[:, None]
        i = mix(i, rgb('0d0806')[None], np.maximum(ss(.0029, .0024, d), ss(R * .78, R * .97, d) * .9)); c = mix(c, i, ss(R * 1.06, R * .95, d)); c = c * (1 - .72 * ss(-.0040, .0022, b * s - face.lid_up(a * s)))[:, None]; c = c * (1 - .30 * ss(.0012, .0, b * s - face.lid_lo(a * s)))[:, None]
        c = mix(c, np.ones((1, 3)), .92 * ss(.0011, .0007, np.hypot(a + .0019, b - .0030))); return dict(col=c, rough=.10)
    paint.v2 = True; p = H.sheet(P, 'skin_hero', paint, w=lambda X: H.one(X, 'head'), out=face.E, isl='eye', dens=5.)
    a = np.linspace(-.0146, .0170, 15) * face.eye; w = np.interp(a / face.eye, [-.0146, -.008, .004, .013, .0170], [.0004, .0011, .0017, .0020, .0004]); b = face.lid_up(a) + np.where(a > .0140 * face.eye, (a - .0140 * face.eye) * .35, 0); rows = []
    for k, off in ((-.35, .0015), (.30, .0014), (1., .0002)): rows.append(H._drop(face, face.E + np.outer(a, face.ea) + np.outer(b + w * k, face.eu) + face.ef * r * .9, face.ef, off))
    l = H.sheet(np.array(rows), 'skin_hero', rgb('120d0c'), w=lambda X: H.one(X, 'head'), out=face.E, isl='lash', dens=.8); return [p, p.mirror(), l, l.mirror()]


def clay(path, face=None):
    import bpy, common as C
    C.reset(); face = face or HeroFace(); f, P, T = bust_mesh(face, H.Body(neck=.80)); N = unit(H.grad(f, P, .0007)); ob = _mesh('b', P, T, N, 'c79a7c'); k = P[:, 2].min()
    r = face.er; az, el = np.meshgrid(np.linspace(0, TAU, 33), np.linspace(-1.5, 1.5, 17))
    for m in (1, -1): Q = (face.E * V(m, 1, 1) + r * np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], -1)).reshape(-1, 3); i = np.arange(16 * 33).reshape(16, 33)[:, :-1].ravel(); q = np.stack([i, i + 1, i + 34, i + 33], 1); _mesh('e', Q, np.vstack([q[:, :3], q[:, [0, 2, 3]]]), None, 'd8d4cc')
    fl = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN')); bpy.context.scene.collection.objects.link(fl); fl.rotation_euler = (math.radians(65), 0, math.radians(-60)); fl.data.energy = .7; A = []
    for az_, el_ in ((0, 0), (40, 3), (90, 1), (-30, -14)):
        C.preview('_clay', target=(0, -.02, 1.655), dist=1.0, az=az_, el=el_, lens=88, size=(480, 600), samples=12, sun=3.2, sky=('8fa9c9', .6)); p = os.path.join(C.RENDERS, '_clay.jpg'); im = bpy.data.images.load(p); a = np.empty(480 * 600 * 4, np.float32); im.pixels.foreach_get(a); A.append(a.reshape(600, 480, 4)); bpy.data.images.remove(im); os.remove(p)
    o = np.concatenate(A, 1); im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o.ravel()); im.file_format = 'JPEG'; im.filepath_raw = path; im.save()


def _mesh(n, P, T, N, col):
    import bpy, common as C
    me = bpy.data.meshes.new(n); me.from_pydata(P.tolist(), [], T.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*C.lin(col), 1); b.inputs['Roughness'].default_value = .6; me.materials.append(m)
    if N is not None: me.normals_split_custom_set_from_vertices(N.tolist())
    ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob); return ob


if __name__ == '__main__': clay(sys.argv[sys.argv.index('--') + 1])
