"""The vermilion coat, round 3. One garment above and below the belt: the same dye, the same seams, the same stains, all computed from the position on the body.
Bodice: two halves cut close to the ribs, armholes ripped off on the point of the shoulder with flaps that stand up. Skirt: four broad torn panels, splits of unequal length, a few large folds from the hips."""
import math
import numpy as np
import human_lib as H, hero_kit as K, hero_shoulder as SH, hero_cloth as HC
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, noise, fbm
from hero_kit import v2, fray, weave, rug
CL = 'cloth_hero'
RED, DEEP, PALE, SOIL, THREAD = (rgb(c) for c in ('7f2c22', '3a0f0b', '9e503c', '36251c', '1d1412'))


def dye(q, seams=0., belt=1.):
    """colour of the coat at a point: saturated red, dark in the folds, under the scarf and at the belt; bleached in irregular patches where snow lies (ridge of the shoulders, crests). Same hue everywhere"""
    P, N = q.P, q.N; x, y, z = P.T; cav = q.cav * (1 - .40 * ss(1.0, .92, z)); b = fbm(P, 6.5, 2); m = fbm(P * V(1, 1, .5), 19, 5); f = noise(P, 95, 6); patch = ss(.02, .16, .75 * b + .65 * m + .12 * f); crest = np.clip(cav, 0, 1); deep = np.clip(-cav, 0, 1)
    ridge = ss(1.375, 1.46, z + .05 * b) * ss(-.15, .55, N[:, 2]); pale = np.clip(ridge * (.20 + .42 * patch) + crest * (.10 + .20 * patch), 0, .62); c = mix(np.repeat(RED[None], len(P), 0), PALE[None], pale)
    neck = np.exp(-(np.hypot(x, y - .01) / .098) ** 6) * ss(1.40, 1.45, z); waist = bump(z, 1.02, .075) * (.55 + .45 * patch); dark = np.clip(.10 + .80 * deep + .62 * neck + .42 * waist - .14 * b - .10 * m - .30 * ridge, 0, 1); c = mix(c, DEEP[None], dark * .64)
    # water has dried here many times: broad soft stains that run down, a trace of a tide line
    for sd_, sc_, lv, k_ in ((31, 7., .16, .15), (47, 12., .24, .13)):
        n = noise(P * V(1, 1, .45), sc_, sd_) + .22 * noise(P * V(1, 1, .7), sc_ * 4, sd_ + 1) + .05 * noise(P, sc_ * 16, sd_ + 2); c = c * (1 - k_ * ss(lv - .04, lv + .09, n) - .05 * ss(.040, .004, np.abs(n - lv)))[:, None]
    c = mix(c, (c.mean(1, keepdims=True) * V(1.22, .94, .82)), .09)                                              # dust of the road takes some of the colour away
    u, v = threads(q); p_ = .0040; w = np.sin(u / p_ * math.pi) * np.sin(v / p_ * math.pi); i_, j_ = np.floor(u / p_), np.floor(v / p_); A_ = noise(np.stack([i_ * 7.13, v * 9, u * 0], 1), 1, 7); B_ = noise(np.stack([j_ * 5.37, u * 9, u * 0 + 9], 1), 1, 8); sl = B_ + (A_ - B_) * ss(-.45, .45, w)                      # each thread has its own tone and thickness, warp and weft show in turn
    return c * (1 + .045 * np.abs(w) + .10 * sl + .03 * f)[:, None], .00012 * np.abs(w) + .00014 * sl, dict(rough=.96 - .02 * crest, ao=np.clip(1 - .40 * deep, 0, 1))


def threads(q):
    """coordinates of the cloth, metres (warp, weft): straight along each cut panel, warp hanging down, weft level; the direction changes only at the seams and over the ridge of the shoulder"""
    x, y, z = q.P.T
    if q.st[:, 0].max() > .8: return q.st[:, 0], (1.03 - z) * 1.04                         # skirt
    R_ = .085; h = np.arctan2(z - 1.40, -(y - .01)); s = np.where(z > 1.40, R_ * h, np.where(q.r < .5, z - 1.40, R_ * math.pi + 1.40 - z)); return np.abs(x) + (.10 - np.abs(y - .01)) * ss(.08, .125, np.abs(x)) * ss(1.42, 1.34, z), s


def seam(c, h, d, along, wd=.0011):
    """sewn seam at distance d: a pressed groove and small stitches beside it"""
    g = bump(d, 0, wd); st = bump(np.abs(d), .0042, .0007) * (np.sin(along * TAU / .0085) > -.1); return mix(c * (1 - .50 * g)[:, None], (PALE * .55)[None], .45 * st), h - .0007 * g + .0003 * st


def ripped(q_e, along, seed, lo=.004, hi=.05, n=9., wob=.004):
    """alpha of a border torn by hand: long calm stretches, then a rip whose depth goes from lo to hi, a few single threads. q_e: distance to the border"""
    L = along.max() + 1e-6; g = np.random.default_rng(seed); k = max(2, int(L * n)); x0 = g.uniform(0, L, k); dp = lo * (hi / lo) ** g.random(k); wd = np.clip(dp * g.uniform(.10, .30, k), .0025, .013); ln = g.uniform(-.35, .35, k); j = wob * (.6 + .9 * rug(along, 18, seed)) + .0016 * np.abs(rug(along, 210, seed + 1))
    for a, d, w, l in zip(x0, dp, wd, ln): t = np.clip(1 - q_e / d, 0, 1); j = np.maximum(j, np.where(np.abs(along - a - l * q_e) < w * t ** .7 * (1 + .25 * np.sin(q_e * 900 + a * 99)), q_e + .001, 0))
    a_ = (q_e > j).astype(float); m = max(3, int(L * n * 2.2)); X, Ls = g.uniform(0, L, m), g.uniform(.006, .020, m)
    for a, l in zip(X, Ls): a_ = np.maximum(a_, (np.abs(along - a - .0025 * np.sin(q_e * 160 + a * 50)) < .0009) & (q_e < l) & (q_e > .0008))
    return a_, np.where(a_ > 0, np.maximum(q_e - j, .0), 0)


# ---------------------------------------------------------------- bodice
FOLDS = [([(-.02, .12), (.17, .36), (.38, .58)], .009, .019, .008), ([(-.02, .42), (.10, .62), (.25, .96)], .009, .018, .008), ([(.455, .30), (.38, .55), (.31, .95)], .008, .016, .007), ([(1.02, .06), (.84, .26), (.62, .70)], .012, .023, .009),
         ([(1.02, .40), (.88, .62), (.72, .97)], .011, .020, .009), ([(.575, .10), (.67, .42), (.72, .93)], .009, .019, .008), ([(.62, .02), (.76, .10), (.93, .02)], .006, .018, .012)]


def bodice(body, side):
    I = [(.066, -.125, .985), (.068, -.12, 1.10), (.068, -.12, 1.24), (.072, -.10, 1.37), (.080, -.02, 1.475), (.055, .065, 1.490), (0, .095, 1.480), (0, .125, 1.36), (0, .11, 1.18), (0, .11, .985)]; O = [(.140, .0, .985), (.126, .0, 1.12), (.138, .004, 1.24), (.155, .006, 1.328)], [(.164, -.062, 1.392), (.183, .004, 1.470), (.166, .072, 1.418), (.160, .066, 1.372)]
    R, C_ = 128, 46; col = HC.Dummy(body).mesh(.0060, legs=False, h=.010, zlo=.90, extra=lambda P: HC._armcol(P)); fd = SH.field(body); wf = SH.follow(body); r = np.random.default_rng(15 + side)
    G = HC.even(HC.half(fd, I, O, R, C_, .011), fd, .011); t = np.linspace(0, 1, R)[:, None]; u = np.linspace(0, 1, C_)[None]; e = G[:, -1]; mid = R // 2; pit = np.array(O[0][-1]); af = np.argmin(np.linalg.norm(e[:mid] - pit, axis=1)) / (R - 1); ab = (mid + np.argmin(np.linalg.norm(e[mid:] - pit, axis=1))) / (R - 1)
    G = G + unit(H.grad(body, G.reshape(-1, 3))).reshape(G.shape) * (.0020 * np.sin(u * 11 + t * 25 + side) * ss(.02, .1, np.minimum(t, 1 - t)))[..., None]; pin = np.zeros((R, C_)); pin[:6] = pin[-6:] = 1; back = t[:, 0] > .60; pin[back, 0] = 1; pin[~back, 0] = .7; pin[:int(af * R), -1] = pin[int(ab * R):, -1] = 1
    S = K.simulate(G, pin, [col], frames=26, grow=.045, mass=.3, tension=16, bend=.30, gap=.0035, gravity=8.); S = K.smooth(S, 2); B_ = K.smooth(S, 14); S = S + (B_ - S) * (ss(.30, .38, t) * ss(.70, .62, t) * ss(.35, .65, u))[..., None]
    N = H._grid_normals(S, False); N = N * np.sign((N * (S - V(0, .01, 1.3))).sum()); g = fd(S.reshape(-1, 3).astype(F)).reshape(R, C_); need = .0125 + .0115 * ss(.42, .10, u) * ss(.50, .40, t) + .003 * ss(.40, .5, t) * ss(.6, .5, t); S = S + N * np.maximum(need - g, 0)[..., None]
    far = g - .0190; S = S - N * (np.maximum(far, 0) * .75 * ss(.45, .75, u) * ss(1.02, 1.06, S[..., 2]))[..., None]; z = S[..., 2]; S = S + N * (.0090 * bump(z, 1.110, .035) * (1 - .55 * ss(.4, .9, u)) * ss(1.055, 1.085, z))[..., None]                                # close to the ribs on the sides
    S = S + N * (.0165 * ss(1.315, 1.18, z) * ss(1.050, 1.090, z) * ss(.50, .44, t) * (1 - .75 * ss(.45, .95, u)) + .0055 * bump(z, 1.105 + .012 * np.sin(u * 9 + side), .022) * ss(.5, .44, t))[..., None]                 # in front the cloth hangs straight from the chest and folds over just above the belt
    j = 1 + .16 * r.uniform(-1, 1, len(FOLDS)); S = SH.ridges(S, N, [([(a_ + .012 * r.uniform(-1, 1), b_ + .05 * r.uniform(-1, 1) * (0 < b_ < .95)) for a_, b_ in q], A * k, wa, wb) for (q, A, wa, wb), k in zip(FOLDS, j)]); S = K.smooth(S, 1); S[back, 0, 0] = -.005; S[back, 1, 0] = np.minimum(S[back, 1, 0], .002)
    fq = np.clip(1 - np.arange(C_) / 9., 0, 1)[None, :, None] * (t < .58)[..., None]; Z = S.copy()
    for _ in range(60): Z[1:-1] = (Z[:-2] + Z[2:] + 2 * Z[1:-1]) / 4
    S = S + (Z - S) * fq * .8; g = fd(S.reshape(-1, 3).astype(F)).reshape(R, C_); S = S + N * np.maximum(need * .9 - g, 0)[..., None]
    # ripped armhole: irregular outline, notches on both sides of flaps that stand up from the shoulder
    ed = np.linspace(0, 1, R); am = ss(af - .015, af + .03, ed) * ss(ab + .015, ab - .03, ed); fl = [(.405, .060, .006), (.510, .042, .003), (.610, .050, .005)] if side > 0 else [(.395, .052, .005), (.495, .056, .006), (.600, .044, .004)]
    dp = am * (.002 + .009 * np.clip(.5 + rug(ed, 16, 31 + side), 0, 1.2) + .012 * np.clip(1 - np.abs(rug(ed, 7., 37 + side, 2)) * 6, 0, 1) ** 1.3); lift = np.zeros(R)
    for c, w, h in fl: b = np.clip(1 - np.abs(ed - c) / w, 0, 1); lift = np.maximum(lift, h * b); dp = dp * (1 - b) + am * (.014 * (b > 0) * (1 - b) + .018 * (bump(ed, c - w * 1.05, w * .20) + bump(ed, c + w * 1.05, w * .20)))
    S = SH.tear(S, dp); q = np.linspace(0, 1, C_)[None]; k = np.clip((q - .70) / .30, 0, 1); S = S + N * (lift[:, None] * k ** 1.6)[..., None] + V(0, 0, 1) * (lift[:, None] * .35 * k ** 2)[..., None]; S = S + N * (am[:, None] * .0025 * ss(.94, .985, q))[..., None]                                    # flaps, rolled lip
    arm = lambda q_: ss(af - .02, af + .02, q_.r) * ss(ab + .02, ab - .02, q_.r)
    @v2
    def paint(q_):
        c, h, o = dye(q_); u_, v_ = q_.st.T; e_ = np.minimum(u_.max() - u_ + .06 * (1 - arm(q_)), .1); c, h = seam(c, h, np.where(q_.r < .58, u_ - .034, 1.), v_); c, h = seam(c, h, np.where((q_.P[:, 1] > .03) & (q_.r > .5), np.abs(q_.P[:, 0]) - .004, 1.), v_); c, h = seam(c, h, np.where((q_.r < af) | (q_.r > ab), u_.max() - u_ - .0045, 1.), v_)
        w = ss(.011, 0, e_) * np.clip(.35 + .6 * rug(v_, 230, 9, 2), 0, 1); c = mix(c, (PALE * 1.12)[None], .60 * w); return dict(col=np.clip(c, 0, 1), h=h + .0006 * ss(.004, 0, e_), **o)
    ri = np.unique(np.r_[0, 3, 5 + K.pick(int(af * R) - 6, 13), np.arange(int(af * R), int(ab * R), 2), int(ab * R) + K.pick(R - 5 - int(ab * R), 15), R - 4, R - 1]); ci = np.unique(np.r_[K.pick(37, 11), 39, 41, 43, 44, 45]); M = V(side, 1, 1); g = K.grid(S * M, CL, paint, ri, ci, th=.0042, hem=1, w=wf, out=V(0, .01, 1.3), isl=f'haori{side}', crease=180, cavw=3, soft=.30)
    kk = np.flatnonzero(am > .8)[::2]; th_ = v2(lambda q_: dict(col=mix(PALE[None], RED[None], np.clip(.5 + rug(q_.st[:, 0], 400, 3), 0, 1)), a=((np.sin(q_.st[:, 0] * TAU / .0088 + 9 * rug(q_.st[:, 0], 60, 5) + 60 * q_.st[:, 1] * rug(q_.st[:, 0], 90, 8)) > .80) & (q_.st[:, 1] < .002 + .015 * np.clip(-.1 + 1.7 * rug(q_.st[:, 0], 90, 6), 0, 1))).astype(float), rough=.95))
    return [SH.solid_rim(g), SH.fringe(S[kk, -1] * M, (S[kk, -1] - S[kk, -3]) * M, N[kk, -1] * M, CL, th_, wf, np.full(len(kk), .018), f'thr{side}')]


# ---------------------------------------------------------------- skirt
A0, A1 = 36, 324                                                                     # opening in front: from 36 degrees on his left round the back to 324 (0 front, 90 his left, 180 back)
CUTS = [(188, .30)]                                                                  # the slit of the back: angle, start 0..1
#        crest angle, fullness, drift of the crest towards the hem (degrees), height where the fold is born
FOLD = [(40, .55, -3, .10), (64, 1.05, 5, .00), (97, .80, -4, .22), (121, 1.10, 3, .00), (150, .80, 7, .26), (172, 1.15, 3, .00), (204, 1.10, -3, .00), (229, 1.20, -6, .00), (252, .65, 4, .28), (280, 1.10, -3, .00), (305, .75, 4, .18), (321, .55, 3, .06)]
LEN = [(36, .545), (56, .488), (84, .548), (110, .505), (138, .560), (165, .585), (186, .540), (191, .615), (214, .590), (236, .515), (262, .565), (290, .500), (324, .555)]      # length of the cloth: the hem goes up and down
RIPS = [(-.235, .150, .016), (-.105, .085, .010), (.115, .165, .019), (.262, .110, .012), (.345, .060, .010)]      # deep V tears: place along the hem from the slit (m, + towards his right), depth, half width at the hem


def crest(P):
    """0 in the valleys .. 1 on the crests of the folds, for any point of the skirt (at rest)"""
    C = np.array(FOLD); deg = np.degrees(np.arctan2(P[:, 0], -(P[:, 1] - .008))) % 360; t = np.clip((1.030 - P[:, 2]) / np.interp(deg, *np.array(LEN).T), 0, 1); q = np.interp(deg - np.interp(deg, C[:, 0], C[:, 2]) * t, np.r_[C[0, 0] - 26, C[:, 0], C[-1, 0] + 26], np.arange(-1, len(C) + 1)); return np.cos(math.pi * (q - np.round(q))) ** 2 * ss(.10, .45, t)


SAG = (.03, .03)                                                                     # crests follow the thigh less than the valleys (share taken away / given): when he sits or lunges the pleats sink and lean on each other, and the valleys stay outside the leg
def w_skirt(P):
    """thigh share as a function of the angle around the body, constant from the hip down: each fold stays one straight fall of cloth whatever the leg does. On the hip the cloth moves exactly as the trousers under it. The rest goes to the spring chains"""
    x, y, z = P.T; r = np.hypot(x, y - .008) + 1e-6; c, s = -(y - .008) / r, x / r; an = np.degrees(np.arctan2(np.abs(s), c)); B = H.w_leg(P * V(1, 1, 0) + V(0, 0, 1) * np.maximum(z, .62)[:, None], knee=.095, hip=(1.0, .78), split=.05); k = ss(.93, .74, z); f = 1 - k * (1 - np.interp(an, *SH_ANG)); cr = crest(P); sg = ss(28, 60, an) * ss(170, 135, an) * k; f = np.clip(f - sg * (SAG[0] * cr - SAG[1] * (1 - cr)), 0, 1); lo = LOW[2] * ss(LOW[0], LOW[1], z) * ss(100, 150, an); wd = np.interp(an, [0, 90, 180], [.05, .05, BACKW]) * (1 - lo) + SPLIT * lo; L = ss(-wd, wd, x + .139 * r * lo);                    # under the start of the slit each back panel belongs to its own leg
    th = B[:, H.BI['thigh_L']] + B[:, H.BI['thigh_R']]; W = np.zeros_like(B)
    W[:, H.BI['thigh_L']] = th * f * L; W[:, H.BI['thigh_R']] = th * f * (1 - L); rest = th * (1 - f); W[:, H.BI['hips']] = 1 - th; l2 = ss(.84, .62, z); side = np.where(an < 90, ss(40, 78, an), ss(152, 108, an))
    for b, q in ((('coatF1', 'coatF2'), (1 - side) * (an < 90)), (('coatB1', 'coatB2'), (1 - side) * (an >= 90)), (('coatS1_L', 'coatS2_L'), side * (x > 0)), (('coatS1_R', 'coatS2_R'), side * (x <= 0))): W[:, H.BI[b[0]]] += rest * q * (1 - l2); W[:, H.BI[b[1]]] += rest * q * l2
    return four(W)
SH_ANG = ([0, 45, 80, 110, 140, 165, 180], [1., 1., .97, .92, .82, .70, .60])             # version 6: the panels ride on the thigh, so that it no longer comes out at the back in a lunge


BACKW = .10
SPLIT, LOW = .03, (.86, .72, 1.)                                                     # half width of the change from one leg to the other beside the slit; heights where it narrows, and how much


def four(W):
    """no more than four influences, faded out instead of cut: what lies under the fifth weight is taken away from all"""
    q = np.sort(W, 1)[:, ::-1][:, 4:5]; W = np.maximum(W - q, 0); return W / W.sum(1, keepdims=True)


def folds(deg, t):
    """radius added by the folds (0 valley .. 1 crest, times the fullness) and the sideways lean of each crest. deg: n angles, t: m x 1"""
    C = np.array(FOLD); m, n = len(t), len(deg); out = np.zeros((m, n)); lean = np.zeros((m, n))
    for i, u in enumerate(t[:, 0]):
        c = C[:, 0] + C[:, 2] * u; am = C[:, 1] * ss(C[:, 3] - .12, C[:, 3] + .30, np.full(len(C), u)); q = np.interp(deg, np.r_[c[0] - 26, c, c[-1] + 26], np.arange(-1, len(C) + 1)); f = q - np.round(q); k = np.interp(deg, c, am); h = np.cos(math.pi * f) ** 2; out[i] = k * h ** .72; lean[i] = k * np.sin(TAU * f) * np.interp(deg, c, np.where(np.arange(len(C)) % 3 == 1, -1., .7))
    return out, lean


def skirt(body, clear, under):
    n, m = 252, 64; deg = np.linspace(A0, A1, n); t = np.linspace(0, 1, m)[:, None]; cc = [int(np.searchsorted(deg, a)) - 1 for a, _ in CUTS]; L = np.interp(deg, *np.array(LEN).T); L = np.convolve(np.pad(L, 4, 'edge'), np.ones(9) / 9, 'valid')
    h, lean = folds(deg, t); side_ = np.maximum(bump(deg, 90, 34), bump(deg, 270, 34))[None]; amp = (.013 + .036 * ss(.0, .75, t)) * (1 - .60 * side_); fine = .0030 * np.sin(np.radians(deg) * 31 + 3 * np.sin(np.radians(deg) * 5) + 2.2 * t) * (.4 + .6 * np.sin(np.radians(deg) * 4 + 1) ** 2) * ss(.0, .25, t); d = np.repeat(deg[None], m, 0) + 3.6 * lean * ss(.1, .9, t); r_ = h * amp + fine
    for (a, s), c in zip(CUTS, cc): o = deg - (deg[c] + deg[c + 1]) / 2; k = np.exp(-np.abs(o) / 10) * ss(s, 1., t); d = d + np.sign(o) * 2.6 * k; r_ = r_ + .010 * k * (o > 0)
    a = np.radians(d); fw = np.maximum(ss(78, 52, deg), ss(282, 308, deg))[None]; rx, ry = .139 + .034 * t ** .9 + fw * (.015 + .023 * t), .117 + .072 * t ** .8 + fw * .013 * t; G = np.stack([(rx + r_) * np.sin(a), .008 - (ry + r_) * np.cos(a), 1.030 - t * L], -1)
    # what lies below, as one calm surface: never narrower on the way down, so that the cloth falls straight from the widest point of the hip; the folds ride on it
    base = np.stack([rx * np.sin(a), .008 - ry * np.cos(a), G[..., 2]], -1); rb = np.hypot(base[..., 0], base[..., 1] - .008); room = .009 + .004 * ss(.10, .32, t) * np.maximum(ss(42, 62, deg) * ss(168, 145, deg), ss(318, 298, deg) * ss(192, 215, deg))[None]; q = HC.outside(base, under, room); R0 = np.hypot(q[..., 0], q[..., 1] - .008); R1 = np.maximum.accumulate(R0, 0)
    for i in range(40): R1[1:-1] = (R1[:-2] + R1[2:] + 2 * R1[1:-1]) / 4; R1[:, 1:-1] = (R1[:, :-2] + R1[:, 2:] + 2 * R1[:, 1:-1]) / 4; R1 = np.maximum(R1, R0) if i < 34 else R1
    en = ss(30, 6, np.minimum(deg - A0, A1 - deg)); q = R0.copy()                       # the two front edges lie on the thighs, so that they do not stand up like boards when he sits
    for _ in range(12): q[1:-1] = (q[:-2] + q[2:] + 2 * q[1:-1]) / 4
    R1 = R1 + (q + .003 - R1) * .8 * en; r_ = r_ * (1 - .55 * en); R1 = R1 + (rb - R1) * ss(.085, .0, t); dirn = np.stack([base[..., 0] / rb, (base[..., 1] - .008) / rb], -1); S = np.stack([dirn[..., 0] * (R1 + r_), .008 + dirn[..., 1] * (R1 + r_), G[..., 2]], -1)
    print('    half width of the skirt (mean of the two sides, cm) at 0, 10, .. 100 % of the length', [round(float(np.sqrt((S[int(k * (m - 1)), [np.searchsorted(deg, 90), np.searchsorted(deg, 270)], 0] ** 2).mean()) * 100), 1) for k in np.linspace(0, 1, 11)])
    # gathers right under the belt: short pinched pleats between the large folds, dead after a hand's breadth
    ga = np.cos(np.radians(deg) * 47 + 2.4 * np.sin(np.radians(deg) * 6)) * (.45 + .55 * np.sin(np.radians(deg) * 9 + 2)); S[..., :2] += dirn * (.0042 * ga * ss(.05, .13, t) * ss(.46, .16, t + .10 * np.sin(np.radians(deg) * 13)))[..., None]
    # slack: slight dents where one fold leans on the next
    dn = fbm(np.stack([a * .21, t * .16 + 0 * a, a * 0], -1).reshape(-1, 3), 17, 5, 2).reshape(m, n); S[..., :2] += dirn * (.0060 * dn * ss(.15, .5, t))[..., None]
    st = [int(round(s * (m - 1))) for _, s in CUTS]
    S = clear(HC.outside(S, under, room), .029); q_ = 1 - .11 * ss(.20, .10, t); S[..., 0] *= q_; S[..., 1] = .008 + (S[..., 1] - .008) * q_; O = HC.outside(S, under, .010); S = S + (O - S) * ss(.985, .955, S[..., 2])[..., None]
    ri = np.unique(np.r_[0, 2, K.pick(m, 21)[1:], st]); ci = np.unique(np.r_[K.pick(n, 80), cc, np.array(cc) + 1]); uu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[ri][:, ci], axis=1), axis=2).mean(0))]; vv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[ri][:, ci], axis=0), axis=2).mean(1))]; cu = [(uu[np.searchsorted(ci, c)], uu[np.searchsorted(ci, c + 1)], vv[np.searchsorted(ri, s)]) for c, s in zip(cc, st)]; us = (cu[0][0] + cu[0][1]) / 2
    @v2
    def paint(q):
        u, v = q.st.T; W = u.max(); e = v.max() - v; c, h, o = dye(q); al, ed = ripped(e, u, 15, .006, .034, 9., .009); a2, e2 = ripped(np.minimum(u, W - u), v, 7, .002, .012, 5., .002); al, ed = np.minimum(al, a2), np.minimum(ed, e2)
        for i, (x0, dp, wd) in enumerate(RIPS):                                       # V tears that lean and end in a point
            k = np.clip(1 - e / dp, 0, 1); x = u - us - x0 - .22 * e * (-1) ** i - .004 * np.sin(e * 70 + i); w_ = wd * k ** .85 * (1 + .18 * np.sin(e * 300 + i)); a3 = np.abs(x) > w_; al = np.minimum(al, np.where(e < dp, a3, 1)); ed = np.minimum(ed, np.where(e < dp, np.maximum(np.abs(x) - w_, 0), .1))
        for i, (u0, u1, v0) in enumerate(cu): x = np.where(u > (u0 + u1) / 2, u - u1, u0 - u); a3, e3 = ripped(np.maximum(x, 0) + .05 * (v < v0 + .004), v, 30 + i, .003, .014, 8., .0012); al, ed = np.minimum(al, a3), np.minimum(ed, np.where(v > v0, e3, .1)); c, h = seam(c, h, np.where(v < v0, u - (u0 + u1) / 2, 1.), v)
        g_ = np.random.default_rng(5); X = g_.uniform(0, W, 90); Ls = g_.uniform(.008, .034, 90)       # hanging threads, single, of very different lengths
        for x0, l in zip(X, Ls): al = np.maximum(al, (np.abs(u - x0 - .003 * np.sin(e * 130 + x0 * 50)) < .0010) & (e < l) & (e > .001))
        c, h = seam(c, h, np.minimum(u, W - u) - .030, v); deg_ = A0 + (A1 - A0) * q.c; F_ = np.array(FOLD); cr = np.full(len(u), 9.); born = np.zeros(len(u))
        for fc, fa, fd_, fh in F_: x = np.abs(deg_ - fc - fd_ * q.r); cl = x < cr; cr = np.where(cl, x, cr); born = np.where(cl, ss(fh + .02, fh + .25, q.r) * min(fa, 1), born)
        rb = born * ss(1.15, .25, cr + .8 * rug(v, 30, 4) * 1. + .25 * noise(q.P, 200, 6)) * np.clip(.35 + 1.5 * fbm(q.P * V(1, 1, .4), 22, 11), 0, 1); c = mix(c, (PALE * 1.10)[None], .80 * rb)                             # the dye is rubbed off along the edge of each fold
        zb = .955 - q.P[:, 2]; c = mix(c, (PALE * 1.02)[None], .55 * bump(zb, .0, .010) * np.clip(.15 + 1.6 * fbm(np.stack([u * 60, v * 14, u * 0], 1), 1, 13), 0, 1))                     # and where the belt chafes
        # damp climbs from the hem: 5 to 25 cm, higher in the valleys of the folds, along the slit and above the tears; it fades out over a hand's breadth and has no border
        near = np.zeros(len(u))
        for x0, dp, wd in (*RIPS, (0, .16, .02)): near = np.maximum(near, dp * np.exp(-((u - us - x0) / (.030 + wd)) ** 2))
        band = np.clip(.115 + .085 * rug(u, 5.5, 41) + .050 * rug(u, 15, 42) + .030 * rug(u, 47, 43) + .55 * near - .035 * np.clip(q.cav, -1, 1) + .030 * fbm(q.P * V(1, 1, .5), 30, 44), .045, .26); wet = ss(band + .050, band - .055, e + .018 * fbm(q.P * V(1, 1, .35), 60, 45)); wet = wet * (.80 + .20 * ss(.10, .0, e)); c = mix(c, (c * V(.40, .32, .33) + DEEP * V(.28, .20, .20)), .92 * wet)
        mud = ss(.035, .0, e) * np.clip(.35 + .9 * fbm(q.P, 24, 6), 0, 1); c = mix(c, (SOIL * .5 + DEEP * .5)[None], .42 * mud); sp = ss(.66, .76, noise(q.P, 120, 17)) * ss(.34, .16, e) * ss(.10, .16, e) * ss(.0, .3, noise(q.P, 14, 18)); c = mix(c, (c * V(.55, .48, .48)), .75 * sp); o['rough'] = np.clip(o['rough'] - .10 * wet, 0, 1)
        w = ss(.010, 0, ed) * np.clip(.3 + .6 * rug(u + v, 230, 9, 2), 0, 1); c = mix(c, (PALE * .85)[None], .5 * w)
        # one clumsy repair: a darker patch and big stitches, right side of the back
        x, y = u - us - .168, v - v.max() * .44; px, py = x + .12 * y, y - .10 * x; ins = np.maximum(np.abs(px) - .036, np.abs(py) - .044); pat = ss(.0012, -.0004, ins + .002 * rug(px + py, 60, 3)); c = mix(c, mix(rgb('5d2622')[None], rgb('3d1a1b')[None], np.clip(.5 + .8 * fbm(q.P, 40, 3), 0, 1)), pat * .85); an = np.where(np.abs(px) * 44 > np.abs(py) * 36, py, px); s = (np.abs(ins + .003) < .0045) * (np.sin(an * TAU / .0115 + 1.5 * np.sin(an * 90)) > .55); c = mix(c, THREAD[None], s * .9)
        # second repair, his left side of the back: a piece of old indigo cloth held by rows of pale running stitches, and below it a tear pulled together with thick thread
        x, y = u - us + .205, v - v.max() * .60; px, py = x - .16 * y, y + .16 * x; i2 = np.maximum(np.abs(px) - .030, np.abs(py) - .056) + .0025 * rug(px * 1.3 - py, 50, 8); p2 = ss(.0012, -.0004, i2); c = mix(c, mix(rgb('2c3547')[None], rgb('1b2130')[None], np.clip(.5 + .9 * fbm(q.P, 34, 5), 0, 1)) * (1 + .10 * noise(np.stack([u * 60, v * 400, u * 0], 1), 1, 7))[:, None], p2 * .95); s2 = p2 * (np.abs((px / .0098 + .06 * np.sin(py * 70)) % 1 - .5) < .10) * (np.sin(py * TAU / .0105 + 2.2 * np.floor(px / .0098)) > -.05); c = mix(c, rgb('a89c86')[None], .85 * s2)
        yy = v - v.max() * .60 - .062; xx = u - us + .216 + .30 * yy + .003 * np.sin(yy * 120); on = (yy > 0) & (yy < .075); t2 = on * ss(.0022, .0010, np.abs(xx)); s3 = on * (np.abs(xx + .35 * ((yy / .0125) % 1 - .5) * .0125) < .0085) * (np.abs((yy / .0125) % 1 - .5) < .11); c = mix(c, (DEEP * .5)[None], .9 * t2); c = mix(c, rgb('a08f78')[None], .85 * s3)
        return dict(col=np.clip(c, 0, 1), h=h + .0007 * pat + .0008 * s + .0007 * p2 + .0006 * s2 + .0008 * s3 - .0006 * t2, a=al, **o)
    g = K.grid(S, CL, paint, ri, ci, th=.0030, hem=1, w=w_skirt, out=lambda P: P * V(0, 0, 1), isl='skirt', crease=180, dens=.95, soft=.42); g.occ = False; s = g.ST; keep = np.ones(len(g.T), bool)
    for u0, u1, v0 in cu: keep &= ~((s[..., 0].min(1) > u0 - 1e-5) & (s[..., 0].max(1) < u1 + 1e-5) & (s[..., 1].min(1) > v0 - 1e-5))
    g.cull(keep); return [g]


def hidden(pants, sk, poses, skin, top4):
    """trouser faces that lie right under the coat in every frame of every clip: they are never seen, only cut through the pleats. Returns one mask per trouser part"""
    from mathutils.bvhtree import BVHTree
    P0 = np.concatenate([p.P for p in pants]); W0 = top4(np.concatenate([p.W for p in pants])); o = np.cumsum([0] + [len(p.P) for p in pants]); T = np.vstack([p.T + k for p, k in zip(pants, o)]); Ws = top4(sk.W); X = P0[T]; ct = X.mean(1); n0 = unit(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])); ax = np.stack([np.sign(ct[:, 0]) * .098, ct[:, 1] * 0 + .008, ct[:, 2]], 1); n0 *= np.where(((ct - ax) * n0).sum(1) < 0, -1, 1)[:, None]
    rd = unit((ct - V(0, .008, 0)) * V(1, 1, 0)); an = np.degrees(np.arctan2(np.abs(ct[:, 0]), -(ct[:, 1] - .008))); live = np.flatnonzero((X[:, :, 2].min(1) > .600) & (X[:, :, 2].max(1) < .985) & ((n0 * rd).sum(1) > .45) & (an > 58) & (an < 165));                   # outer side of the thighs only: the inner side is seen when he strides
    sg = np.where((np.cross(P0[T][:, 1] - P0[T][:, 0], P0[T][:, 2] - P0[T][:, 0]) * n0).sum(1) < 0, -1, 1)
    KEY = ('sprint', 'attack', 'sit', 'mantle', 'swim', 'jump', 'fall', 'roll', 'vault', 'climb'); allowed = np.zeros(len(T), int); nf = 0
    for clip in sorted(poses, key=lambda c: (not c.startswith(KEY), c)):
        for f in range(len(poses[clip])):
            if not len(live): break
            Q, _ = skin(P0, W0, poses[clip][f]); Y, _ = skin(sk.P, Ws, poses[clip][f]); b = BVHTree.FromPolygons(Y.tolist(), sk.T.tolist()); q = Q[T[live]]; c = q.mean(1); n = unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])) * sg[live][:, None]; e = unit(q[:, 1] - q[:, 0]); ok = np.ones(len(live), bool); nf += 1
            for d in (n, unit(n + .7 * e), unit(n - .7 * e)):
                for i in np.flatnonzero(ok): ok[i] = b.ray_cast((c[i] - n[i] * .035).tolist(), d[i].tolist(), .100)[0] is not None
            allowed[live[~ok]] += 1; live = live[allowed[live] <= 6]                         # a few frames out of a thousand may show the coat lifted right off
    m = np.zeros(len(T), bool); m[live] = True; k = m.copy()
    for _ in range(1): bad = np.zeros(len(P0), bool); bad[T[~k].ravel()] = True; k = k & (bad[T].sum(1) < 3)                                     # keep a border
    print(f'    trousers: {k.sum()} of {len(T)} faces always hidden ({nf} frames)'); j = np.cumsum([0] + [len(p.T) for p in pants]); return [k[a:b_] for a, b_ in zip(j[:-1], j[1:])]


def coat(body, clear, under): return bodice(body, 1) + bodice(body, -1) + skirt(body, clear, under)
