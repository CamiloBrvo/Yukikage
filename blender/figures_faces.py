"""Ten sculpted faces for the people kit, all on the skull of the hero (hero_face.py), so that every hair style and hat fits every face.   items face_<name>
Blender -b --factory-startup -P blender/figures_faces.py -- <name ...|all>"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H, hero_kit as K, hero_face as FA, figures_core as Q
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, smin, smax, ell, rcone, chain, rotm, noise, fbm, curve
from hero_kit import v2
OLD, KID = 1., 1.


class Face(FA.HeroFace):
    """the hero's sculpt through a soft warp of space (jaw, chin, nose, lips) plus flesh. Multipliers around 1, metres where noted (m)"""
    D = dict(jaw=1., chin=0., chinw=1., nose=1., nosew=1., nosel=0., mouth=1., fill=0., fat=0., jowl=0., brow_soft=0., bag=0., hump=0., open=.72, slant=9, eye=1.02, lips=1.05, neck=.95, age=0., cleft=0., short=0., smile=0.)
    def __init__(s, **k):
        q = {**s.D, **k}; s.k = q; super().__init__(open=q['open'], slant=q['slant'], eye=q['eye'], lips=q['lips'], neck=q['neck']); s.jawk = q['jaw']
    def warp(s, P):
        k = s.k; P = np.array(P, F); x, y, z = P.T; ax = np.abs(x); lo = ss(1.630, 1.585, z) * ss(1.46, 1.54, z); jx = 1 + (s.jawk - 1) * lo + (k['chinw'] - 1) * ss(1.575, 1.555, z) * ss(1.50, 1.54, z) * ss(-.02, -.05, y); m = ss(.045, .020, ax) * ss(-.03, -.06, y)
        nz = bump(z, 1.615, .026) * ss(.030, .014, ax) * ss(-.070, -.088, y); X = x / jx; X = X / (1 + (k['nosew'] - 1) * nz); Y = -.084 + (y + .084) / (1 + (k['nose'] - 1) * nz * .9); X = X / (1 + (k['mouth'] - 1) * bump(z, 1.582, .014) * m)
        Zc = z + k['chin'] * ss(1.572, 1.545, z) * ss(1.47, 1.53, z); Zc = Zc - k['smile'] * np.clip(ax / .024, 0, 1.5) ** 2 * bump(z, 1.583, .013) * m; Zc = Zc - k['short'] * .16 * (1.642 - z) * ss(1.642, 1.625, z) * ss(1.495, 1.545, z); Zc = Zc + k['nosel'] * bump(z, 1.606, .016) * nz; return np.stack([X, Y, Zc], 1).astype(F)
    def __call__(s, P):
        P = np.array(P, F); d = FA.HeroFace.__call__(s, s.warp(P)); P[:, 0] = np.abs(P[:, 0]); x, y, z = P.T; k = s.k; j = s.jawk
        if k['fill']: d = smin(d, ell(P, (.0455 * j, -.0400, 1.6120 + .003 * k['short']), np.array((.0120, .0215, .0200)) * (.82 + .22 * k['fill']), rotm(0, 0, 26)), .030); d = smin(d, ell(P, (.0530 * j, -.0100, 1.612), (.0070, .0200, .0260)), .022)
        if k['fill']: d = smin(d, rcone(P, (.0400 * j, -.0160, 1.6040), (.0140, -.0600, 1.5660 + .003 * k['short']), .0165, .0135), .024)
        if k['fat']: d = smin(d, ell(P, (.0420 * j, -.0480, 1.6050), np.array((.0200, .0220, .0220)) * (.8 + .35 * k['fat'])), .020); d = smin(d, ell(P, (0, -.040, 1.556), (.042 * j, .036, .016 + .006 * k['fat'])), .022)
        if k['jowl']: d = smin(d, ell(P, (.0370 * j, -.0450, 1.5700), np.array((.0125, .0190, .0135)) * (.8 + .3 * k['jowl'])), .014)
        if k['brow_soft']: d = smin(d, ell(P, (0, -.0400, 1.6880), (.0500, .0420, .0330)) - .0015 * k['brow_soft'], .016)
        if k['hump']: d = smin(d, chain(P, [(0, -.0880, 1.6480, .0045), (0, -.0985, 1.6330, .0052 + .001 * k['hump'])]), .008)
        if k['bag']: d = smin(d, ell(P, (.0310, -.0775, 1.6395), (.0125, .0050, .0040), rotm(0, -6, 0)), .005)
        if k['cleft']: d = d + .0016 * bump(x, 0, .0024) * bump(z, 1.553, .008) * (y < -.05)
        a = k['age']
        if a:
            fr = (y < -.03); d = d + a * .0021 * bump(x - (.0185 + np.clip(1.609 - z, 0, .1) * .62), 0, .0024) * ss(1.572, 1.588, z) * ss(1.616, 1.606, z) * fr; d = d + a * .0014 * bump(x - (.0245 + np.clip(1.578 - z, 0, .1) * .15), 0, .0020) * ss(1.552, 1.560, z) * ss(1.580, 1.574, z) * fr
            for zz in (1.6905, 1.7010, 1.7110): d = d + a * .0008 * bump(z - zz - .0025 * np.cos(x * 60) - .001 * np.sin(x * 210 + zz * 900), 0, .0011) * ss(.050, .030, x) * fr
            d = d + a * .0009 * bump(x, .0050, .0012) * bump(z, 1.672, .008) * fr
            for i in range(3): sl = (.35, .0, -.35)[i]; d = d + a * .0007 * bump((z - 1.652) - sl * (x - .049), 0, .0009) * ss(.049, .053, x) * ss(.066, .060, x) * fr
        return d
    def scalp(s, a): return FA.hairline(a)


def skin(face, tone='cf9f80', shadow='86503e', lip='ab6456', stubble=0., brow=dict(), blush=.5, paint_=None, spots=0., shave=.55, lash=0., seed=0, scar=()):
    """see hero_face.skin; brow: w thickness, c colour, lift (m, outer end), n hairs, up (m)"""
    tone, shadow, lip = (rgb(c) for c in (tone, shadow, lip)); warm = np.clip(tone * V(1.02, .70, .62), 0, 1); cool = tone * V(.82, .84, .90); a_ = face.k['age']; B = {**dict(w=1., c='2a1f1b', lift=0., n=260, up=0., a=1.), **brow}; bc = rgb(B['c'])
    bz = lambda t: FA.brow_z(t) + B['up'] + B['lift'] * np.asarray(t) ** 1.3
    @v2
    def paint(q):
        P, N = q.P, q.N; W = face.warp(P).astype(float); wz, wx = W[:, 2], np.abs(W[:, 0]); x, y, z = P.T; ax = np.abs(x); fr = ss(-.02, -.05, y); hd = ss(1.535, 1.55, z); n = fbm(P, 34, 3 + seed); h = np.zeros(len(P)); ro = np.full(len(P), .56)
        c = tone[None] * (1 + .04 * n + .06 * np.clip(N[:, 2], -1, 1))[:, None]; c = mix(c, warm[None], hd * .16 * np.clip(fbm(P, 95, 9), 0, 1))
        red = np.maximum.reduce([.75 * bump(ax, .043, .019) * bump(z, 1.622, .017) * fr, .80 * bump(ax, 0, .013) * bump(z, 1.6115, .011) * ss(-.085, -.10, y), .55 * ss(.071, .079, ax) * bump(z, 1.638, .034)]); c = mix(c, warm[None], hd * red * blush)
        c = mix(c, cool[None], hd * .22 * (.4 + a_) * bump(ax, .030, .013) * bump(z, 1.6385, .0065) * fr); c = mix(c, (tone * .62)[None], hd * ss(.35, -.75, N[:, 2]) * ss(1.60, 1.56, z) * .28)
        a, b, e = face.eye_loc(np.stack([ax, y, z], 1).astype(F)); up, lo = face.lid_up(a), face.lid_lo(a); r = np.hypot(a / 1.5, (b - .002)); c = mix(c, shadow[None], hd * fr * (.34 + .15 * a_) * ss(.0170, .0060, r) * (e > 0)); d = np.maximum(b - up, lo - b); ins = (np.abs(a) < .0158 * face.eye) & (e > 0); c = mix(c, (shadow * .42)[None], fr * ins * ss(.0022 + lash * .0008, .0002, d) * np.where(b > 0, .94, .45 + .3 * lash)); c = mix(c, warm[None] * .9, fr * ins * ss(.0030, .0012, d) * (b < 0) * .35)
        c = mix(c, (shadow * .55)[None], hd * fr * np.maximum(ss(.0034, .0010, np.hypot(wx - .0062, (wz - 1.6040) * 1.2)) * (N[:, 2] < .1) * .9, .42 * bump(wx - .0160, 0, .0016) * bump(wz, 1.6115, .006)))
        zc = face.zc(wx); w = np.clip(1 - (wx / .0240) ** 2, 0, 1); hi = zc + .0060 * w ** .6 * (1 - .22 * bump(wx, 0, .003)) * (1 - .3 * a_); lw = zc - .0072 * w ** .7 * (1 - .3 * a_); m = ss(-.0008, .0010, np.minimum(hi - wz, wz - lw)) * fr * (wx < .0245); c = mix(c, lip[None] * (1 + .08 * np.sin(ax * 2600 + 4 * n))[:, None], m * np.where(wz > zc, .72, .55) * (1 - .3 * a_)); c = mix(c, rgb('33160f')[None], fr * ss(.0011, .0002, np.abs(wz - zc)) * ss(.0258, .0215, wx) * .85); h += .00007 * np.sin(ax * 2600 + 4 * n) * m; ro = ro - .12 * m
        if a_:
            ln = bump(wx - (.0185 + np.clip(1.609 - wz, 0, .1) * .62), 0, .0017) * ss(1.572, 1.588, wz) * ss(1.616, 1.606, wz)
            for zz in (1.6905, 1.7010, 1.7110): ln = np.maximum(ln, .7 * bump(z - zz - .0025 * np.cos(ax * 60) - .001 * np.sin(ax * 210 + zz * 900), 0, .0010) * ss(.050, .030, ax))
            for sl in (.35, 0, -.35): ln = np.maximum(ln, .8 * bump((z - 1.652) - sl * (ax - .049), 0, .0008) * ss(.049, .053, ax) * ss(.066, .060, ax))
            for i in range(7): xx = -.018 + .006 * i; ln = np.maximum(ln, .35 * bump(x - xx, 0, .0006) * bump(wz, 1.5915, .0035)); 
            ln = np.maximum(ln, .5 * bump(b - lo + .0085 + .0015 * np.cos(a * 160), 0, .0009) * (np.abs(a) < .013)); fine = np.clip(noise(np.stack([x * 160 + 30 * z, y * 160, z * 420], 1), 1, 11), 0, 1); c = mix(c, (shadow * .85)[None], hd * fr * a_ * (.62 * ln + .10 * fine)); h -= a_ * (.00035 * ln + .00010 * fine) * hd
        if spots: s = ss(.42, .62, noise(P, 120, 21 + seed)) * ss(.05, .3, fbm(P, 24, 22)); c = mix(c, (tone * V(.72, .60, .52))[None], hd * spots * s * .7)
        if stubble:
            s = np.maximum.reduce([ss(1.582, 1.568, z) * ss(1.500, 1.545, z) * ss(.0, -.04, y), ss(.026, .040, ax) * ss(1.612, 1.586, z) * ss(1.53, 1.55, z) * ss(.03, 0, y), bump(z, 1.5945, .0048) * ss(.0290, .020, ax) * fr * (1 - .55 * bump(ax, 0, .003))]) * (1 - m); g = noise(np.stack([x * 1500, y * 1500, z * 700], 1), 1, 5); c = mix(c, (tone * .40 + V(.015, .025, .04))[None], stubble * np.clip(s, 0, 1) * np.clip(.55 + .6 * g, 0, 1))
        for sd in (1, -1):                                                               # brows, hair by hair
            g_ = np.random.default_rng(80 + sd + seed * 7); ix = np.flatnonzero((x * sd > .003) & (x * sd < .066) & (z > 1.648) & (z < 1.696) & (y < -.03))
            if not len(ix): continue
            X, Z = x[ix] * sd, z[ix]; t = np.clip((X - .0085) / .0440, 0, 1); TH = np.array([.0014, .0032, .0041, .0033, .0019, .0006]) * B['w']; tk = [0, .10, .30, .60, .85, 1]; th = np.interp(t, tk, TH); al = .42 * ss(1.25, .30, np.abs(Z - bz(t)) / th) * ss(.0065, .0150, X) * ss(.0550, .0440, X); nh = B['n']; s0 = g_.random(nh) ** .9; h0 = np.clip(g_.normal(0, .42, nh), -.95, .95) * np.interp(s0, tk, TH); an = np.radians(np.interp(s0, [0, .12, .40, .75, 1], [68, 42, 16, -4, -20]) + g_.normal(0, 8 + 14 * a_, nh)); ln = g_.uniform(.0036, .0066, nh) * (1 + .5 * a_); op = g_.uniform(.35, .85, nh)
            for q0, h_, an_, l_, o_ in zip(s0, h0, an, ln, op): dx, dz = X - (.0085 + .0440 * q0), Z - (bz(q0) + h_); f = (dx * math.cos(an_) + dz * math.sin(an_)) / l_; k = (f > 0) & (f < 1); d_ = np.abs(-dx * math.sin(an_) + dz * math.cos(an_) + .10 * l_ * f * f); al = 1 - (1 - al) * (1 - o_ * ss(.00036 * (1.1 - .7 * f), .00006, d_) * k)
            c[ix] = mix(c[ix], bc[None], np.clip(al * B['a'], 0, .93))
        for (x0, z0), (x1, z1), wd in scar: p0, p1 = V(x0, z0), V(x1, z1); L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; o = np.stack([x, z], 1) - p0; k_ = o @ u; k = np.abs(o[:, 0] * u[1] - o[:, 1] * u[0] + .0009 * np.sin(k_ * 190)); e_ = ss(-.001, .009, k_) * ss(L + .001, L - .012, k_) * fr; c = mix(c, np.clip(tone * V(1.08, 1.08, 1.10), 0, 1)[None], e_ * ss(wd * 1.7, wd * .3, k) * .7); c = mix(c, (tone * V(.78, .62, .60))[None], e_ * bump(k, wd * 1.9, wd * .6) * .35); h -= .0003 * e_ * ss(wd * 2.2, 0, k)
        # shaved scalp: bluish shadow of the roots, seen on monks, on shaved crowns and between the locks
        aa = np.arctan2(x, -(y - .01)); ed = z - FA.hairline(np.abs(aa)); st_ = noise(np.stack([aa * 120, z * 16, z * 0], 1), 1, 8); g = noise(P, 1100, 15); k = ss(-.002, .012, ed + .0045 * st_) * ss(1.55, 1.57, z); c = mix(c, (tone * .52 + V(.01, .025, .05))[None], k * shave * np.clip(.62 + .30 * g, 0, 1)); ro = ro + .12 * k
        if paint_: c = paint_(P, c, dict(ax=ax, z=z, y=y, a=a, b=b, e=e, up=up, lo=lo, fr=fr, m=m, zc=zc, wz=wz, wx=wx, hd=hd))
        h += (.00005 * noise(P, 900, 6) + .00003 * noise(P, 1700, 7)); return dict(col=np.clip(c, 0, 1), h=h, rough=np.clip(ro + .05 * n - .08 * bump(ax, 0, .012) * fr * (z > 1.6), .3, .9), ao=1 - .35 * ss(.004, .0, np.abs(wz - zc)) * fr * (wx < .023))
    return paint


def oshiroi(P, c, k):
    """white powder, red in the corners of the eyes, small red mouth: musicians on duty"""
    w = rgb('efe3dc'); m = k['hd'] * ss(1.50, 1.56, k['z']) * ss(.074, .060, k['ax']) * ss(.0, -.03, k['y']); eye = ss(.0022, .0004, np.maximum(k['b'] - k['up'], k['lo'] - k['b'])) * (np.abs(k['a']) < .0165) * (k['e'] > 0); c = mix(c, w[None], m * .80 * (1 - eye * .9)); r = ss(.012, .004, np.hypot((k['a'] - .0165) / 1.4, k['b'] - .002)) * (k['e'] > 0) * k['fr']; c = mix(c, rgb('b03a34')[None], .55 * r); w_ = np.clip(1 - (k['wx'] / .0165) ** 2, 0, 1); lp = ss(-.0006, .0008, np.minimum(k['zc'] + .0056 * w_ ** .6 - k['wz'], k['wz'] - k['zc'] + .0066 * w_ ** .7)) * k['fr'] * (k['wx'] < .017); c = mix(c, w[None], k['m'] * .6 * (1 - lp)); return mix(mix(c, rgb('a51f1f')[None], lp * .92), rgb('3a0f0f')[None], k['fr'] * ss(.0010, .0002, np.abs(k['wz'] - k['zc'])) * ss(.021, .017, k['wx']) * .8)
def rouge(P, c, k): return mix(c, rgb('a8433c')[None], k['m'] * .45)


WOMAN = dict(fill=.45, smile=.0012, brow_soft=1., jaw=.92, chinw=.98, chin=.0015, nose=.86, nosew=.88, lips=1.22, mouth=.92, open=.86, slant=7, eye=1.10, neck=.84)
FACES = {
    'youth': (dict(smile=.0015, jaw=.95, fill=.25, open=.84, eye=1.06, slant=7, nose=.95, brow_soft=.4, chin=.001), dict(tone='d3a587', stubble=.0, blush=.5, brow=dict(w=1.05, lift=-.003, up=.0015))),
    'man': (dict(jaw=1.07, chinw=1.12, chin=-.002, nosew=1.12, nose=1.04, open=.74, slant=5, cleft=.6), dict(tone='c39272', stubble=.40, blush=.5, brow=dict(w=1.25))),
    'round': (dict(jaw=1.08, smile=.0028, fill=.8, fat=1., jowl=.6, nose=.96, nosew=1.22, open=.66, slant=3, lips=1.1, neck=1.08, brow_soft=.6), dict(tone='d2a081', stubble=.12, blush=.85, brow=dict(w=1.1, up=.003, lift=-.005))),
    'rough': (dict(jaw=1.12, chinw=1.2, chin=-.003, nose=1.12, nosew=1.18, hump=1., open=.60, slant=8, neck=1.10, age=.35, lips=.95), dict(tone='ad7a5c', stubble=.75, blush=.6, brow=dict(w=1.55, up=-.0015), scar=(((-.052, 1.640), (-.030, 1.585), .0012),))),
    'elder': (dict(jaw=.98, chinw=.95, chin=-.003, nose=1.10, nosew=1.10, hump=.5, open=.58, slant=-1, bag=1., age=1., lips=.80, neck=.88, jowl=.2, smile=.0012), dict(tone='bf9173', stubble=.0, blush=.55, spots=.8, brow=dict(w=1.35, c='b9b4ac', lift=-.003, up=.001, a=.9))),
    'maid': (dict(WOMAN), dict(tone='e0b79c', lip='b4574f', blush=.42, lash=.9, brow=dict(w=.62, lift=-.0035, up=.003, n=200), paint_=rouge)),
    'mother': (dict(WOMAN, jaw=.97, smile=.0024, fill=.7, fat=.15, chinw=.95, chin=.0005, nosew=1.02, open=.78, slant=4, age=.12), dict(tone='d3a488', lip='a95a50', blush=.65, lash=.5, brow=dict(w=.80, lift=-.005, up=.0035, n=220))),
    'granny': (dict(WOMAN, smile=.003, jaw=.98, fill=.2, jowl=.45, chin=.002, nosew=1.12, nose=.98, open=.54, slant=-2, bag=.9, age=.95, lips=.78, eye=1.02), dict(tone='c89b7e', lip='9c5f53', blush=.7, spots=.7, brow=dict(w=.7, c='a8a29b', lift=-.002, up=.002, a=.8, n=170))),
    'boy': (dict(jaw=.96, short=1., smile=.0025, fill=.8, fat=.25, brow_soft=1.4, chinw=1., chin=.001, nose=.70, nosew=.98, nosel=.002, lips=1.12, mouth=.84, open=1.08, slant=3, eye=1.26, neck=.78), dict(tone='d9a98a', lip='b8645a', blush=1.0, brow=dict(w=.85, up=.006, lift=-.007, n=200), shave=.35)),
    'girl': (dict(jaw=.93, short=1., smile=.0025, fill=.8, fat=.2, brow_soft=1.4, chinw=.95, chin=.002, nose=.66, nosew=.90, nosel=.002, lips=1.18, mouth=.80, open=1.12, slant=5, eye=1.30, neck=.76), dict(tone='e2b699', lip='c0615a', blush=1.0, lash=.8, brow=dict(w=.6, up=.007, lift=-.007, n=170), shave=.35)),
    'geisha': (dict(WOMAN, jaw=.88, open=.80, slant=9), dict(tone='e2bca4', lip='a51f1f', blush=.3, lash=1.3, brow=dict(w=.55, up=.003, lift=.001, n=200, c='3a2320'), paint_=oshiroi)),
}
IRIS = {'elder': '4a3a30', 'granny': '46362c', 'rough': '34200f', 'boy': '452a16', 'girl': '4a2b17'}


def zone(P):
    """the scalp behind the hairline: CROWN in front, NAPE behind"""
    a = np.abs(np.arctan2(P[:, 0], -(P[:, 1] - .01))); e = P[:, 2] - FA.hairline(a); s = (e > .004) & (P[:, 2] > 1.55) & ~((np.abs(P[:, 0]) > .077) & (P[:, 2] < 1.665) & (P[:, 1] < .03)); return np.where(s, np.where(a > 1.10, Q.NAPE, Q.CROWN), Q.FACEZ)
def tuck(p):
    """the chest hides under the collars instead of touching them"""
    x, y, z = p.P.T; c = np.stack([x * 0, x * 0 + .008, z], 1); k = ss(1.480, 1.445, z) * np.maximum(ss(.030, .075, np.abs(x)), ss(-.045, -.01, y)) + .3 * ss(1.40, 1.33, z); p.P = p.P - unit(p.P - c) * (.0085 * np.clip(k, 0, 1))[:, None]
def parts(name, tris=(3300, 950, 180), low=1.31):
    kf, kp = FACES[name]; f_ = Face(**kf); f, P, T = FA.bust_mesh(f_, H.Body(neck=.80), h=.0024, fine=.0013, low=low); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; fr = ss(-.035, -.06, y); g = lambda cx, wx, cz, wz: np.exp(-(((x - cx) / wx) ** 2 + ((z - cz) / wz) ** 2) ** 2) * fr
    keep = np.clip(np.maximum.reduce([g(.031, .021, 1.652, .013), g(0, .029, 1.582, .011) * .92, g(0, .019, 1.608, .013) * .9, ss(.069, .076, x) * (np.abs(z - 1.638) < .036) * .60, fr * (z > 1.535) * (z < 1.72) * .52, .22 * (z > 1.53) * (z < 1.70), .05 * (z > 1.47)]), 0, 1); m = (P[T][:, :, 2].min(1) > low) & (np.abs(P[T][:, :, 0]).max(1) < .122)
    def w(X): W = H.w_arm(X); z, y = X[:, 2], X[:, 1]; k = np.maximum(ss(1.53, 1.565, z), ss(-.03, -.055, y) * ss(1.52, 1.545, z))[:, None]; return W * (1 - k) + H.one(X, 'head') * k
    p = Q.fp(f, P, T[m], tris, skin(f_, **kp), H.head_st, w, zone, keep, Q.SK, 'bust', 2.2); [tuck(l) for l in p.each()]; iris = IRIS.get(name, '3a2313'); e0, e1 = FA.eyes(f_, iris, (13, 9)), FA.eyes(f_, iris, (6, 4)); sk = [Q.KP([a, b]) for a, b in zip(e0, e1)]
    for k in sk:
        for q in k.each(): q.mat = Q.SK; q.occ = False
    for i in (0, 1): a, b = sk[i].lods[:2]; b.ST = b.ST * a.ST.reshape(-1, 2).max(0) / b.ST.reshape(-1, 2).max(0)
    sk[2].lods[1] = sk[3].lods[1] = None; return [p] + sk


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]
    for n in (FACES if A[0] == 'all' else A): Q.build('face_' + n, parts(n), (512, 512), ao=.12, strength=.7)
