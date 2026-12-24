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
        super().__init__(**{**dict(open=.64, slant=9, eye=1.0, neck=1.), **k})
        s.E = V(.0312, -.0634, 1.6515)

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
        d = smin(d, rcone(P, (.0470, .004, 1.5895), (.0150, -.0690, 1.5550), .0098, .0108), .016)                        # body of the mandible
        d = smin(d, rcone(P, (.0470, .004, 1.5895), (.0600, .006, 1.6400), .0096, .0090), .020)                          # ramus
        d = smin(d, ell(P, (.0055, -.0785, 1.5535), (.0130, .0110, .0115)), .014)                                        # chin, two soft points
        d = smin(d, chain(P, [(.0388, -.0605, 1.6298, .0112), (.0545, -.0462, 1.6345, .0106), (.0656, -.0180, 1.6395, .0078)]), .016)                      # zygoma and its arch
        d = smin(d, ell(P, (.0502, -.0090, 1.6085), (.0085, .0190, .0230), rotm(-14)), .030)                              # masseter
        d = smin(d, ell(P, (.0440, -.0280, 1.6120), (.0100, .0230, .0185)), .028)                                       # buccal fill
        d = smin(d, rcone(P, (.0455, -.0290, 1.6200), (.0405, -.0360, 1.5960), .0092, .0085), .032)
        w_ = np.maximum(chain(P, [(.0590, -.0160, 1.6100, .0010), (.0510, -.0440, 1.6010, .0014), (.0380, -.0680, 1.5920, .0010)]), 0); d = d + .0058 * np.exp(-(w_ / .0205) ** 2) * ss(-.004, -.030, y)                       # hollow cheek
        d = smin(d, ell(P, (.0235, -.0660, 1.6170), (.0130, .0165, .0150), rotm(0, 24, 0)), .020)                        # front of the cheek
        # ---- brow ridge, orbit
        d = smin(d, chain(P, [(.0050, -.0812, 1.6625, .0080), (.0160, -.0828, 1.6632, .0083), (.0290, -.0806, 1.6672, .0086), (.0400, -.0716, 1.6696, .0077), (.0505, -.0560, 1.6680, .0056)]), .013)
        d = smax(d, -ell(P, (.0310, -.0945, 1.6505), (.0195, .0215, .0110), rotm(0, -10, 0)), .010)
        d = smax(d, -ell(P, (.0145, -.0905, 1.6505), (.0062, .0140, .0085)), .010)                                       # inner corner, deep beside the nose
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
        d = d + .0008 * bump(x, 0, .0036) * bump(z, 1.5962, .0050) * fr - .0002 * bump(x, .0056, .0026) * bump(z, 1.5965, .0060) * fr      # philtrum
        d = d + .0026 * bump(x, 0, .015) * bump(z, 1.5695, .0050) * fr                                                   # under the lip
        d = d + .0013 * bump(x - (.0185 + np.clip(1.609 - z, 0, .1) * .55), 0, .0032) * ss(1.580, 1.592, z) * ss(1.613, 1.604, z) * fr    # nasolabial fold, just a plane change
        # ---- lids
        a, b, c = s.eye_loc(P); al = np.maximum(b - s.lid_up(a), s.lid_lo(a) - b); al = np.maximum(al, np.abs(a + .0003 * s.eye) - .0150 * s.eye); d = np.where((c > 0) & (e < .02), smax(d, -al, .0014), d)
        w = (np.abs(a) < .019) * (c > 0); d = d + .0017 * bump(b - s.lid_up(a) - .0033 * s.eye, 0, .0010) * w * ss(.018, .010, np.abs(a)) - .0007 * bump(b - s.lid_up(a) - .0014, 0, .0011) * w * ss(.019, .012, np.abs(a)) + .0008 * bump(b - s.lid_lo(a) + .0050, 0, .0014) * w * ss(.017, .008, np.abs(a - .002))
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
        R = rotm(0, -8, 0) @ rotm(0, 0, 17) @ rotm(-12); c = V(.0735, .0160, 1.6380); q = (P - c.astype(F)) @ R.astype(F); u, v, w = q.T                      # u out, v back, w up
        r = np.sqrt((v / .0170) ** 2 + ((w - .002) / .0290) ** 2) ; plate = ell(q, (0, 0, .002), (.0038, .0160, .0282)); lobe = ell(q, (-.0015, -.0060, -.0255), (.0042, .0072, .0085)); d = smin(plate, lobe, .007)
        an = np.arctan2(w - .002, -v)                                                                                   # 0 in front, pi/2 up
        hel = np.sqrt(((r - .95) * .020) ** 2 + (u - .0026) ** 2) - .0027 * ss(-2.3, -1.2, np.where(an < -1.9, an + 0, an)); d = smin(d, hel, .0022)               # helix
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
HL = curve([(0, 1.7165), (.09, 1.7185), (.22, 1.7250), (.38, 1.7295), (.56, 1.7280), (.72, 1.7195), (.88, 1.7050), (1.02, 1.6830), (1.13, 1.6620), (1.26, 1.6360), (1.40, 1.6400), (1.55, 1.6740), (1.80, 1.6680), (2.05, 1.6250), (2.5, 1.5900), (3.1416, 1.5800)])
hairline = lambda a: HL(np.clip(np.abs(a), 0, math.pi))[..., 0]


def bust(face, body, tris=5650, low=1.225, width=.13):
    f, P, T = bust_mesh(face, body, low=low, width=width); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; fr = ss(-.035, -.06, y); g = lambda cx, wx, cz, wz: np.exp(-(((x - cx) / wx) ** 2 + ((z - cz) / wz) ** 2) ** 2) * fr
    keep = np.clip(np.maximum.reduce([g(.031, .021, 1.652, .013), g(0, .029, 1.582, .011) * .92, g(0, .019, 1.608, .013) * .9, ss(.069, .076, x) * (np.abs(z - 1.638) < .036) * .72, fr * (z > 1.535) * (z < 1.72) * .55, .25 * (z > 1.53) * (z < 1.70), .08 * (z > 1.47)]), 0, 1)
    P, T = H.decimate(P, T, tris, keep); T = T[(P[T][:, :, 2].min(1) > low) & (np.abs(P[T][:, :, 0]).max(1) < width - .008)]; p = H.field_part(f, P, T, 'skin_hero', skin(face), H.head_st, isl='bust', dens=2.3); p.W = H.w_arm(p.P); z, y = p.P[:, 2], p.P[:, 1]
    k = np.maximum(ss(1.53, 1.565, z), ss(-.03, -.055, y) * ss(1.52, 1.545, z))[:, None]; p.W = p.W * (1 - k) + H.one(p.P, 'head') * k; p.f = f; return p


def skin(face, tone='bf8f72', shadow='74443a', lip='9d584a', stubble=.42):
    """weathered skin: painted planes, blood under nose, cheeks and ears (cold), stubble, two old scars, pores in the height"""
    tone, shadow, lip = (rgb(c) for c in (tone, shadow, lip)); warm = np.clip(tone * V(1.02, .70, .62), 0, 1); cool = tone * V(.80, .84, .92)
    def paint(q):
        P, N = q.P, q.N; x, y, z = P.T; ax = np.abs(x); fr = ss(-.02, -.05, y); hd = ss(1.535, 1.55, z); n = fbm(P, 34, 3); h = np.zeros(len(P)); ro = np.full(len(P), .56)
        c = tone[None] * (1 + .045 * n + .06 * np.clip(N[:, 2], -1, 1))[:, None]; c = mix(c, warm[None], hd * .13 * np.clip(fbm(P, 95, 9), 0, 1))
        red = np.maximum.reduce([.30 * bump(ax, .045, .019) * bump(z, 1.624, .014) * fr, .34 * bump(ax, 0, .016) * bump(z, 1.6125, .013) * ss(-.082, -.098, y), .50 * ss(.071, .079, ax) * bump(z, 1.638, .034)]); c = mix(c, warm[None], hd * red * .60)
        c = mix(c, cool[None], hd * .30 * np.maximum(ss(1.60, 1.575, z) * fr * (1 - ss(.026, .018, ax) * ss(1.569, 1.575, z)), bump(ax, .030, .013) * bump(z, 1.6385, .0065) * fr))              # jaw and rings under the eyes
        a, b, e = face.eye_loc(np.stack([ax, y, z], 1).astype(F)); up, lo = face.lid_up(a), face.lid_lo(a); r = np.hypot(a / 1.5, (b - .002) * 1.0); c = mix(c, shadow[None], hd * fr * .52 * ss(.0170, .0060, r) * (e > 0)); d = np.maximum(b - up, lo - b); ins = (np.abs(a) < .0158 * face.eye) & (e > 0); c = mix(c, (shadow * .45)[None], fr * ins * ss(.0020, .0002, d) * np.where(b > 0, .62, .34)); c = mix(c, warm[None] * .9, fr * ins * ss(.0030, .0012, d) * (b < 0) * .35)
        c = mix(c, (shadow * .55)[None], hd * fr * np.maximum(ss(.0034, .0010, np.hypot(ax - .0062, (z - 1.6040) * 1.2)) * (N[:, 2] < .1) * .9, .45 * bump(ax - .0160, 0, .0016) * bump(z, 1.6115, .006)))      # nostrils, wing crease
        # lips: dry, only slightly darker than the skin
        lipn = 1.4 * noise(np.stack([x * 900, z * 120, y * 0], 1), 1, 14); zc = face.zc(ax); w = np.clip(1 - (ax / .0240) ** 2, 0, 1); hi = zc + .0060 * w ** .6 * (1 - .22 * bump(ax, 0, .003)); lw = zc - .0072 * w ** .7; m = ss(-.0008, .0010, np.minimum(hi - z, z - lw)) * fr * (ax < .0245); c = mix(c, lip[None] * (1 + .10 * lipn)[:, None], m * np.where(z > zc, .66, .46)); c = mix(c, rgb('33160f')[None], fr * ss(.0011, .0002, np.abs(z - zc)) * ss(.0258, .0215, ax) * .88); h += .00003 * lipn * m; ro = ro + .10 * m
        c = c * (1 + .06 * bump(ax, .052, .014) * bump(z, 1.606, .016) * hd * ss(.0, -.02, y))[:, None]                      # the hollow under the cheekbone is modelled, nothing is painted there
        # stubble: jaw, chin, moustache, throat; short dark dots stretched downwards
        s = np.maximum.reduce([ss(1.582, 1.568, z) * ss(1.500, 1.545, z) * ss(.0, -.04, y), ss(.026, .040, ax) * ss(1.598, 1.574, z) * ss(1.53, 1.55, z) * ss(.03, 0, y), bump(z, 1.5945, .0048) * ss(.0290, .020, ax) * fr * (1 - .55 * bump(ax, 0, .003)), .8 * ss(.062, .067, ax) * ss(-.021, -.012, y) * ss(.006, -.004, y) * ss(1.612, 1.64, z)]) * (1 - m) * (.92 + .2 * fbm(P, 60, 5)); g = noise(np.stack([x * 1500, y * 1500, z * 700], 1), 1, 5); c = mix(c, (tone * .40 + V(.015, .025, .04))[None], stubble * np.clip(s, 0, 1)  * np.clip(.52 + .75 * g, 0, 1)); h += .00010 * np.clip(g, 0, 1) * np.clip(s, 0, 1)
        # brows: single short hairs that lie on the bone, thinning at both ends; brown-black, never a solid shape
        for sd in (1, -1):
            g_ = np.random.default_rng(8 + sd); ix = np.flatnonzero((x * sd > .004) & (x * sd < .062) & (z > 1.652) & (z < 1.688) & (y < -.03)); X, Z = x[ix] * sd, z[ix]; t = np.clip((X - .0085) / .0440, 0, 1); th = np.interp(t, [0, .10, .30, .60, .85, 1], [.0022, .0048, .0060, .0050, .0030, .0010]); bed = ss(1.25, .30, np.abs(Z - brow_z(t)) / th) * ss(.0065, .0150, X) * ss(.0545, .0440, X); cut = 1 - bump(t, .705, .035) * (sd > 0); al = .34 * bed * cut * np.clip(.55 + 1.5 * noise(np.stack([X * 900 - Z * 500, Z * 260 + X * 200, X * 0 + sd], 1), 1, 12), 0, 1.4); nh = 400
            s0 = g_.random(nh) ** .9; h0 = np.clip(g_.normal(0, .42, nh), -.95, .95) * np.interp(s0, [0, .10, .30, .60, .85, 1], [.0022, .0048, .0060, .0050, .0030, .0010]); an = np.radians(np.interp(s0, [0, .12, .40, .75, 1], [68, 42, 16, -4, -20]) + g_.normal(0, 13, nh)) - h0 / .0060 * .35; ln = g_.uniform(.0040, .0088, nh) * np.interp(s0, [0, .2, 1], [.70, 1, .80]); op = g_.uniform(.35, .80, nh) * np.interp(s0, [0, .12, .8, 1], [.55, 1, .9, .6]); hh = np.zeros(len(ix))
            for a_, h_, an_, l_, o_ in zip(s0, h0, an, ln, op):
                if sd > 0 and abs(a_ - .705) < .03: continue
                dx, dz = X - (.0085 + .0440 * a_), Z - (brow_z(a_) + h_); f = (dx * math.cos(an_) + dz * math.sin(an_)) / l_; k = (f > 0) & (f < 1); d = np.abs(-dx * math.sin(an_) + dz * math.cos(an_) + .10 * l_ * f * f); m_ = o_ * ss(.00040 * (1.1 - .7 * f), .00006, d) * k; al = 1 - (1 - al) * (1 - m_); hh = np.maximum(hh, m_)
            c[ix] = mix(c[ix], rgb('2a1f1b')[None], np.clip(al, 0, .93)); h[ix] += .00010 * hh; ro[ix] += .1 * al
        # scars: pale sunken lines, a little pink on the borders
        for (x0, z0), (x1, z1), wd in SCARS: p0, p1 = V(x0, z0), V(x1, z1); L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; o = np.stack([x, z], 1) - p0; k_ = o @ u; k = np.abs(o[:, 0] * u[1] - o[:, 1] * u[0] + .0009 * np.sin(k_ * 190) + .0004 * np.sin(k_ * 610)); e_ = ss(-.001, .009, k_) * ss(L + .001, L - .012, k_) * fr; wv = wd * (.8 + .25 * np.sin(k_ * 330)); pale = np.clip(tone * V(1.10, 1.16, 1.24) + .03, 0, 1); c = mix(c, pale[None], e_ * ss(wv * 1.7, wv * .3, k) * .62); c = mix(c, (tone * V(.80, .76, .78))[None], e_ * bump(k, wv * 1.9, wv * .6) * .22); h -= .00022 * e_ * ss(wv * 2.2, 0, k)
        # scalp seen between the locks; the hairline dissolves into short strokes
        aa = np.arctan2(x, -(y - .01)); ed = z - hairline(np.abs(aa)); st_ = noise(np.stack([aa * 120, z * 16, z * 0], 1), 1, 8) + .5 * noise(np.stack([aa * 260, z * 26, z * 0], 1), 1, 9); fz = ss(1.35, 1.0, np.abs(aa)); ear_ = ss(.0005, .0035, face.ear_d(np.stack([ax, y, z], 1).astype(F))) * (1 - ss(.0765, .0785, ax) * (z < 1.672)); k = np.maximum(ss(.0005 + .0100 * fz, .0065 + .0140 * fz, ed + (.0055 + .0060 * fz) * st_), (.5 - .18 * fz) * ss(-.010, .004 + .008 * fz, ed + .0105 * st_)) * ss(1.55, 1.57, z) * ear_; c = mix(c, rgb('121216')[None], k * .97); ro = ro + .36 * k; h += .0002 * k * st_
        near = np.flatnonzero((np.abs(ed) < .022) & (np.abs(aa) < 1.30) & (z > 1.66)); g_ = np.random.default_rng(77); A_, E_ = aa[near], ed[near]; al = np.zeros(len(near))
        for i in range(620):
            a0 = g_.uniform(-1.22, 1.22); e0 = -.0085 * g_.random() ** 1.7 + .004 * g_.random(); l_ = g_.uniform(.007, .016); ln_ = g_.uniform(-.10, .10) - .22 * math.sin(a0 * 1.2); f_ = (E_ - e0) / l_; k_ = (f_ > 0) & (f_ < 1); al = np.maximum(al, k_ * ss(.0068 * (.60 + .40 * f_), .0010, np.abs(A_ - a0 - ln_ * f_ * l_ / .09 * 1.)) * np.clip(.10 + .9 * f_, 0, .72))
        c[near] = mix(c[near], rgb('1a1719')[None], al * (1 - k[near])); h[near] += .00008 * al
        pore = ss(.50, .80, noise(P, 760, 6)); oily = np.maximum(bump(ax, 0, .014) * bump(z, 1.622, .022), .6 * bump(ax, .034, .014) * bump(z, 1.618, .014)) * fr; h -= .00013 * pore * (1 - k) * (.35 + .15 * oily + .35 * ss(1.60, 1.58, z)) * hd; c = c * (1 - .07 * pore * (1 - k) * (.4 + .3 * oily) * hd)[:, None]; h += .00005 * noise(np.stack([x * 260, y * 260, z * 1500], 1), 1, 15) * ss(1.672, 1.690, z) * fr * (1 - k)      # pores, fine lines of the forehead
        ro = ro + .10 * ss(1.668, 1.690, z) * fr * (1 - k) - .02 * oily - .15 * m * (z < zc) + .05 * pore + .05 * fbm(P, 70, 21)
        h += (.00006 * noise(P, 900, 6) + .00004 * noise(P, 1700, 7)) * (1 - k) * (1 - .6 * m); return dict(col=np.clip(c, 0, 1), h=h, rough=np.clip(ro + .05 * n + .03 * bump(ax, 0, .016) * fr * (z > 1.605) + .25 * bump(z, 1.5965, .009) * fr * ss(.02, .01, ax), .3, .9), ao=1 - .35 * ss(.004, .0, np.abs(z - zc)) * fr * (ax < .023))
    paint.v2 = True; return paint


SCARS = (((.0545, 1.6400), (.0270, 1.5990), .0010), ((.0370, 1.6930), (.0425, 1.6605), .0008))
brow_z = lambda t: 1.6612 + .0135 * np.asarray(t) ** .85 - .0070 * ss(.60, 1.05, t)


def eyes(face, iris='3d2415', n=(19, 13)):
    """eyeball patches (wet, painted iris) and upper lash line"""
    r = face.er; az, el = np.meshgrid(np.linspace(-1.35, 1.35, n[0]), np.linspace(-.75, .75, n[1])); q = np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], -1); P = face.E + r * (q[..., :1] * face.ea + q[..., 1:2] * face.eu + q[..., 2:] * face.ef); col = rgb(iris)
    def paint(k):
        a, b, _ = face.eye_loc((k.P * V(1, 1, 1)).astype(F)); s = r / .0122; a, b = a / s, b / s; b0 = .0014; d = np.hypot(a, b - b0); R = .0059; an = np.arctan2(b - b0, a); c = mix(rgb('c3bab0')[None], rgb('a5776a')[None], ss(.0075, .0145, np.abs(a)) * .75); i = mix(col[None] * .7, (col * 1.9 + .04)[None], ss(.002, -.0052, b - b0) * ss(R, R * .45, d)); i = i * (1 + .14 * np.sin(an * 23 + 3 * np.sin(an * 7)) * ss(.002, .004, d))[:, None]
        i = mix(i, rgb('0d0806')[None], np.maximum(ss(.0029, .0024, d), ss(R * .78, R * .97, d) * .9)); c = mix(c, i, ss(R * 1.06, R * .95, d)); c = c * (1 - .82 * ss(-.0052, .0016, b * s - face.lid_up(a * s)))[:, None]; c = c * (1 - .30 * ss(.0012, .0, b * s - face.lid_lo(a * s)))[:, None]
        c = mix(c, np.ones((1, 3)), .92 * ss(.0011, .0007, np.hypot(a + .0019, b - .0030))); return dict(col=c, rough=.10)
    paint.v2 = True; p = H.sheet(P, 'skin_hero', paint, w=lambda X: H.one(X, 'head'), out=face.E, isl='eye', dens=5.)
    a = np.linspace(-.0146, .0170, 15) * face.eye; w = np.interp(a / face.eye, [-.0146, -.008, .004, .013, .0170], [.0003, .0006, .0009, .0011, .0003]); b = face.lid_up(a) + np.where(a > .0140 * face.eye, (a - .0140 * face.eye) * .35, 0); rows = []
    for k, off in ((-.35, .0015), (.30, .0014), (1., .0002)): rows.append(H._drop(face, face.E + np.outer(a, face.ea) + np.outer(b + w * k, face.eu) + face.ef * r * .9, face.ef, off))
    l = H.sheet(np.array(rows), 'skin_hero', rgb('21150f'), w=lambda X: H.one(X, 'head'), out=face.E, isl='lash', dens=.8); return [p, p.mirror(), l, l.mirror()]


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
