"""The hero's hair: ribbons with strand alpha, combed from the hairline to the tie, clumped at the tips, in three overlapping layers over a painted scalp cap; topknot of broad solid locks; loose strands."""
import math
import numpy as np
import human_lib as H, hero_kit as K, hero_face as FA
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, project, noise, fbm
HA = 'hair_hero'; C0 = V(0, .014, 1.680); TIE = V(0, .080, 1.779); AX = unit(V(0, .74, .67))
INK, SHEEN = rgb('131318'), rgb('343947')
head = lambda P: H.one(P, 'head')


# ---------------------------------------------------------------- strand textures, shared by all the ribbons of a kind
FA_SK = [None]
KIND = {'a': (50, 3, .80, .45, 1), 'b': (40, 3, .72, .35, 2), 'c': (34, 2, .86, .50, 3), 'w': (7, 1, .60, .0, 4), 'r': (16, 2, .45, .0, 5), 't': (34, 1, .74, .52, 6), 'k': (20, 1, .78, .34, 7), 's': (22, 1, .70, .30, 8), 'n': (9, 2, .35, .0, 9), 'f': (4, 1, .80, .42, 10)}          # hairs, clumps at the tip, shortest hair, solid part, seed
def strands(kind):
    n, cl, short, solid, seed = KIND[kind]; g = np.random.default_rng(seed); u0 = np.sort(g.uniform(.05, .95, n)); u0[[0, -1]] = .06, .94; tc = np.linspace(.22, .78, cl) + g.uniform(-.05, .05, cl) if cl > 1 else np.array([.5]); k = np.argmin(np.abs(u0[:, None] - tc[None]), 1); u1 = tc[k] + (u0 - tc[k]) * .10 + g.normal(0, .012, n); ln = g.uniform(short, 1.0, n); ln = np.minimum(ln, 1 - .10 * np.abs(tc[k] - .5)); pw = g.uniform(1.3, 2.4, n); wd = g.uniform(.020, .040, n) * (1. if kind != 'w' else .8); dp = g.uniform(0, 1, n); br = g.uniform(.65, 1.5, n); wob = g.uniform(-.03, .03, n); ph = g.uniform(0, 6, n); st0 = g.uniform(0, {'w': .10, 'r': .20, 'a': .15, 'b': .17, 't': .02, 'k': .02, 's': .24, 'n': .12}.get(kind, .06), n)
    @K.v2
    def paint(q):
        u, v = q.st[:, 0] / .05, q.st[:, 1] / .16; best = np.full(len(u), -1.); a = np.zeros(len(u)); c = np.repeat(INK[None], len(u), 0)
        for i in range(n):
            t = v / ln[i]; c_ = u0[i] + (u1[i] - u0[i]) * np.clip(t, 0, 1) ** pw[i] + wob[i] * np.sin(v * 5 + ph[i]); w = wd[i] * (1 if kind != 'w' else 2.7) * np.clip(1.02 - t, 0, 1) ** .55 * ss(st0[i] - .02, st0[i] + (.09 if kind != 'r' else .03), v); d = np.abs(u - c_) / np.maximum(w, 1e-4); m = (d < 1) & (t < 1) & (v > st0[i]); p = np.where(m, dp[i] + 1.1 * np.sqrt(np.clip(1 - d * d, 0, 1)), -1); k = p > best; best = np.where(k, p, best); a = np.maximum(a, m * ss(1, .5, d)); c[k & m] = np.clip(INK * br[i] + (SHEEN - INK) * (.30 * (br[i] - .6)), 0, 1)
        if solid: v0 = {'a': .16, 'b': .20, 't': .0, 'k': .0, 's': .22}.get(kind, .10); s = (np.abs(u - .5) < .46 * (1 - ss(solid, solid + (.5 if kind != 't' else .46), v)) * ss(v0, v0 + .22, v + .035 * np.sin(u * 37 + seed) + .025 * np.sin(u * 91)) ** .7) & (v > v0); a = np.maximum(a, s); best = np.where(s & (best < 0), 0, best)
        c = c * (.55 + .45 * np.clip(best, 0, 1.6) / 1.2)[:, None]; return dict(col=np.clip(c, 0, 1), a=np.clip(a * 1.5, 0, 1), h=.0007 * np.clip(best, 0, 2), rough=.52 + .14 * (br[0] * 0 + 1 - np.clip(best, 0, 1)), ao=.55 + .45 * np.clip(best, 0, 1))
    return paint


class Hair:
    def __init__(s): s.parts = []; s.seen = set(); s.p = {k: strands(k) for k in KIND}
    def lock(s, path, w, N, kind='a', n=9, arch=.30, wfun=head, taper=.35, tint=1., roll=0., occ=False, tw=0., xs=(-1, -.36, .36, 1), tip=.65):
        """ribbon along path (points), half width w, outward normals N (one or one per point), arched cross-section"""
        p = spline(np.asarray(path, float), n); t = np.linspace(0, 1, n); T = unit(np.gradient(p, axis=0)); N = np.asarray(N, float); N = np.broadcast_to(N, p.shape) if N.ndim == 1 else spline(N, n); B = unit(np.cross(T, N)); N = np.cross(B, T); a = (roll + tw * t)[:, None]; B, N = B * np.cos(a) + N * np.sin(a), N * np.cos(a) - B * np.sin(a); ww = (w * (taper + (1 - taper) * ss(0, .25, t)) * (1 - (1 - tip) * ss(.45, 1, t)))[:, None]
        P = np.stack([p + B * ww * x + N * ww * arch * (1 - x * x) for x in xs], 1); q = H.sheet(P, HA, s.p[kind], out=lambda X: X - N[:, None] * .05, w=wfun, isl='lk' + kind, crease=180, dens=1.6 if kind not in 'wr' else 1.); q.ST = q.ST / np.maximum(q.ST.reshape(-1, 2).max(0), 1e-9) * V(.05, .16); q.shared = kind in s.seen; s.seen.add(kind); q.occ = occ; q.tint = tint; s.parts.append(q); return q


def build(face):
    FA_SK[0] = face.skull; s = Hair(); r = np.random.default_rng(3); hl = FA.hairline; out = s.parts
    @K.v2
    def cap_p(q):
        """combed hair, not a flat black skin: clumps, strands and single light hairs, running up to the tie"""
        u, v = q.st.T; w_ = u + .004 * np.sin(v * 40 + u * 60); cl = noise(np.stack([w_ * 95, v * 5, u * 0], 1), 1, 2); n = noise(np.stack([w_ * 420, v * 9, u * 0], 1), 1, 3) + .7 * noise(np.stack([w_ * 900, v * 14, u * 0], 1), 1, 4); g = np.clip(.62 + .30 * cl + .38 * n, .18, 1.7); c = INK[None] * g[:, None] + (SHEEN - INK)[None] * (.22 * ss(.75, 1.5, g))[:, None]; return dict(col=np.clip(c, 0, 1), h=.0008 * cl + .0006 * n, rough=.70, ao=np.clip(.55 + .4 * g, 0, 1))
    cap = H.hair_cap(face, lambda a: hl(a) + .016 + .030 * np.exp(-((np.abs(a) - 1.27) / .20) ** 2), HA, cap_p, th=.0055, cols=36, rows=9); out.append(cap)
    def on(a, z): return V(0, .014, 1.688) + .1 * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]) if (e := math.asin(np.clip((z - 1.688) / .092, -.96, .96))) is not None else None
    def swept(a0, dz, lift, w, kind, wav=.0, end=None, stop=1., tint=1., fly=None, n=8, tap=.35, xs=(-1, -.36, .36, 1), arch=.30):
        """from the hairline (angle a0, dz further in) over the skull to the tie"""
        z = float(hl(np.array([a0]))[0]) + dz + (.0035 * math.sin(a0 * 5.3 + .8) + .0022 * math.sin(a0 * 12.1)) * (abs(a0) < 1.75) + r.uniform(-.010, .016) * (abs(a0) > 1.75); A = on(a0, z); B = TIE + V(math.sin(a0) * .013, -math.cos(a0) * .012, -.004); t = np.linspace(0, 1, 10)[:, None]; X = A + (B - A) * t; X = X + V(0, 0, 1) * np.sin(t * math.pi) * .030; X[1:-1] += (X[1:-1] - C0) * .15; side = unit(np.cross(B - A, A - C0)); X += side * (wav * np.sin(t * math.pi * 1.6 + a0 * 3)) * np.sin(t * math.pi)
        off = .0012 + lift * np.minimum(1, .30 * (t[:, 0] > 0) + 1.15 * ss(0, .45, t[:, 0])) * np.sin(np.clip(.5 + .62 * (t[:, 0] - .45) * (t[:, 0] > .45), 0, 1) * math.pi) ** .75; off[-1] = .012; Q = X.copy(); Q[:-1] = project(face.skull, X[:-1], off[:-1]); Q[0] = project(face, Q[:1], .0002)[0]
        if stop < 1: m = max(4, round(10 * stop)); Q = Q[:m]
        N = unit(Q - C0)
        if fly is not None: Q = np.vstack([Q, Q[-1] + unit(Q[-1] - Q[-2]) * fly[0] * .45 + N[-1] * fly[1] * .4, Q[-1] + unit(Q[-1] - Q[-2]) * fly[0] + N[-1] * fly[1] + V(0, 0, fly[2])]); N = np.vstack([N, N[-1:], N[-1:]])
        s.lock(Q, w, N, kind, n, tint=tint, taper=tap, xs=xs, arch=arch)
    A = lambda n, j: np.linspace(-math.pi, math.pi, n + 1)[:-1] + r.uniform(-j, j, n)
    # every lock runs unbroken from the hairline to the tie; the layers differ in lift and in how far in they are planted, never in where they stop
    fr = lambda a: .0130 * float(ss(1.25, .95, np.array(abs(a))))                       # the broad locks start further in, behind the front line
    for a in A(30, .05): swept(a, fr(a) + r.uniform(-.001, .006), .0070 + r.uniform(0, .002), .0130, 'a', .002, tint=.80, n=5)
    for a in A(28, .11): swept(a, fr(a) + r.uniform(-.004, .009), .0115 + r.uniform(-.002, .004), .0120, 'b' if r.random() < .5 else 'a', r.uniform(-.006, .006), tint=.93, n=6)
    for a in A(22, .10):                                                              # at the back broad locks lie on top of each other like shingles, each with its own bow, and rise to the tie
        if abs(a) > 1.45: swept(a, r.uniform(.006, .034), .0160 + r.uniform(-.005, .002), r.uniform(.0085, .0150), 'c', r.uniform(-.026, .026), tint=r.uniform(.70, 1.55), n=8, tap=.20, xs=(-1, -.4, .4, 1), arch=.62)
    # temples: the corner behind the brow is closed by locks swept back over the ear
    for sg in (1, -1):
        for a, dz, w_, l_ in ((.80, .001, .0085, .0085), (.93, .003, .0095, .0105), (1.05, .004, .0100, .0095), (1.16, .010, .0105, .0120), (1.27, .020, .0110, .0105), (1.38, .024, .0110, .0125), (1.50, .012, .0100, .0110)): swept(sg * a + r.uniform(-.02, .02), dz, l_, w_, 's', sg * r.uniform(.004, .012), tint=r.uniform(.82, 1.10), n=7, tap=.12, arch=.42)
    for a in A(18, .16): swept(a, fr(a) + r.uniform(-.003, .010), .0160 + r.uniform(-.003, .005), .0100, 'b', r.uniform(-.010, .010), tint=r.uniform(1., 1.16), n=8, tap=.18)
    # the front line: thin pointed locks planted one behind the other over two centimetres, so that no edge can be followed with the eye
    for i, a in enumerate(np.linspace(-1.12, 1.12, 46)): swept(a + r.uniform(-.03, .03), (.0005, .0090, .0045, .0135)[i % 4] + r.uniform(-.002, .002), .0085 + .0012 * (i % 4) + r.uniform(-.001, .002), r.uniform(.0050, .0082), 's', .015 * math.sin(a * 13 + 1) + r.uniform(-.004, .004), tint=r.uniform(.72, 1.05), n=5, tap=.10, xs=(-1, 0, 1))
    # baby hairs on the forehead and the temples: single fine strands, some in front of the line, all ending in a point under the longer locks
    for i in range(44): a = r.uniform(-1.05, 1.05) if i < 34 else (1 if i % 2 else -1) * r.uniform(1.05, 1.9); swept(a, r.uniform(-.0085, .0020), .0060 + r.uniform(-.001, .003), r.uniform(.0028, .0060), 'r' if i % 3 else 'w', r.uniform(-.010, .010), stop=r.uniform(.40, .62), tint=r.uniform(.75, 1.05), n=4, tap=.35)
    # locks that escape: behind the ears, at the back and the crown, pointing back and out
    for a, dz, st, f in [(sg * a, dz, st, f) for sg in (1, -1) for a, dz, st, f in ((1.75, .012, .55, (.040, .010, -.004)), (2.05, .030, .5, (.045, .014, -.010)), (2.45, .025, .5, (.040, .012, -.004)), (1.50, .040, .62, (.040, .010, .004)), (2.80, .050, .5, (.036, .014, .0)), (.95, .035, .75, (.034, .008, .006)))]: swept(a + r.uniform(-.08, .08), dz, .016, .0085, 'c', r.uniform(-.004, .004), stop=st, fly=[q * r.uniform(.7, 1.2) for q in f])
    # nape and temples: short pieces that were too short for the knot
    def free(P, w, kind='c', n=8, tw=0., N=None): P = np.array(P, float); s.lock(P, w, unit(P - C0) if N is None else N, kind, n, tw=tw, taper=.5)
    lay = lambda P, o: project(face, np.array(P, float), np.array(o), 8); mir = lambda P, j: np.array(P) * V(-1, 1, 1) + np.vstack([[0, 0, 0], r.uniform(-j, j, (len(P) - 1, 3))])
    side = lay([(.066, -.030, 1.706), (.074, -.034, 1.680), (.076, -.030, 1.650), (.073, -.031, 1.622), (.070, -.037, 1.610)], [.001, .004, .005, .005, .007]); free(side, .0085); free(mir(side, .003), .0085)
    def bundle(P, off, k, sp, w=.0027):
        """one forehead lock = a few fine strands from the same root, each with its own length and bow"""
        P = np.array(P, float); P[0] += V(0, .012, .009); t = np.linspace(0, 1, len(P))[:, None]; sd = unit(np.cross(P[-1] - P[0], P[len(P) // 2] - C0))
        for i in range(k): e = (i - (k - 1) / 2) / max(k - 1, 1) * 2; Q = P + sd * (e * sp * t ** 1.3 + r.uniform(-.0016, .0016) * np.sin(t * math.pi)); Q = spline(Q, 8)[:max(5, round(8 * r.uniform(.66, 1.02)))]; o = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(off)), off) + r.uniform(0, .003) * np.linspace(0, 1, len(Q)); free(lay(Q, o), w * r.uniform(.30, .52), 'f', 9, r.uniform(-.5, .5))
    for m_ in (1, -1): bundle([(m_ * x_, y_, z_) for x_, y_, z_ in ((.062, -.045, 1.712), (.071, -.050, 1.690), (.074, -.048, 1.660), (.072, -.050, 1.632))], [.001, .005, .007, .009], 4, .0034, .0024)
    bundle([(.030, -.060, 1.733), (.041, -.082, 1.728), (.055, -.090, 1.703), (.061, -.082, 1.668), (.060, -.078, 1.634)], [.001, .007, .008, .008, .010], 4, .0050); bundle([(.012, -.068, 1.735), (.016, -.092, 1.732), (.025, -.105, 1.710), (.034, -.103, 1.682)], [.001, .007, .008, .008], 3, .0038, .0022)
    bundle([(-.022, -.064, 1.734), (-.031, -.088, 1.731), (-.045, -.098, 1.708), (-.054, -.090, 1.676), (-.057, -.084, 1.648), (-.054, -.084, 1.622)], [.001, .007, .009, .009, .010, .012], 4, .0055); bundle([(-.036, -.056, 1.731), (-.052, -.074, 1.722), (-.064, -.074, 1.694), (-.069, -.064, 1.660)], [.001, .006, .007, .008], 3, .0040, .0024)
    # nape: overlapping locks of different lengths that taper into the neck
    for i in range(34):
        a = (1 if i % 2 else -1) * (math.pi - (i // 2 + r.uniform(-.4, .4)) * .082); q = i // 2 / 16; z0 = float(hl(np.array([abs(a)]))[0]) + r.uniform(.004, .022); L = (.014 + .062 * r.random() ** 1.8) * (1 - .30 * q); m = 5; zz = np.linspace(z0, z0 - L, m); dr = r.uniform(-.22, .22); P = np.stack([.085 * np.sin(a + dr * np.linspace(0, 1, m) ** 2), .014 - .085 * np.cos(a + dr * np.linspace(0, 1, m) ** 2), zz], 1); lift = np.linspace(.0045, .0030, m) + np.r_[0, 0, .001, .003, .007] * r.uniform(0, 1.6); free(lay(P, lift), r.uniform(.0030, .0070), ('n', 'w', 'r', 'n')[i % 4], 5, r.uniform(-.5, .5))
    for k in range(16): a = r.uniform(-2.9, 2.9); z = r.uniform(1.735, 1.768); p = project(face.skull, on(a, z)[None], .017)[0]; nn = unit(p - C0); tg = unit(TIE - p + nn * .02); sd = np.cross(nn, tg); free([p - tg * .010 - nn * .004, p + tg * .014 + nn * .005, p + tg * .032 + nn * .011 + sd * r.uniform(-.01, .01), p + tg * .046 + nn * r.uniform(.012, .026) + sd * r.uniform(-.02, .02)], .0035, 'w', 6, r.uniform(-.8, .8), nn)
    return out, s


def topknot(s):
    """bushy, spiky, leaning back; its own node because the hat hides it"""
    k0 = len(s.parts); r = np.random.default_rng(12); s1, s2 = unit(np.cross(AX, V(1, 0, 0))), V(1, 0, 0); s1 = s1 if s1[2] > 0 else -s1; s.seen = set(s.seen)
    def w(P): d = (P - TIE) @ AX; k = ss(-.004, .024, d); q = ss(.050, .10, d); W = np.zeros((len(P), len(H.BN))); W[:, H.BI['head']] = 1 - k; W[:, H.BI['hair1']] = k * (1 - q); W[:, H.BI['hair2']] = k * q; return W
    @K.v2
    def solid(q): u, v = q.st.T; n = noise(np.stack([u * 700, v * 9, u * 0], 1), 1, 3); return dict(col=np.clip(INK[None] * (.75 + .4 * n)[:, None], 0, 1), h=.0005 * n, rough=.55)
    at = lambda d: TIE + AX * d; s.parts.append(H.tube([(*at(-.018), .026), (*at(-.006), .0185), (*at(.006), .0160), (*at(.018), .0165), (*at(.028), .0130), (*at(.036), .004)], 12, HA, solid, up=(1, 0, 0), w=w, isl='knot', dens=.7, caps=(False, True)))
    cord = K.v2(lambda q: dict(col=rgb('8a261c')[None] * (.8 + .3 * np.sin(q.st[:, 0] * 1900 + q.st[:, 1] * 900))[:, None], h=.0002 * np.sin(q.st[:, 0] * 1900 + q.st[:, 1] * 900), rough=.85))
    for i in range(4): s.parts.append(H.tube([(*(at(-.0040 + .0062 * i) + (s2 * math.cos(a) + s1 * math.sin(a)) * (.0205 - .0004 * i)), .0039) for a in np.linspace(0, TAU, 13)], 4, HA, cord, up=AX, w=w, isl='cord', dens=.8))
    # fourteen broad locks with a solid core: they leave the tie along its axis, then bow upwards and back, so that the red cord stays free from behind. Each splits into two or three points, never into loose hairs
    @K.v2
    def lockp(q):
        """solid lock: strands as grooves that run to the point, no alpha"""
        u, v = q.st[:, 0] / .05, q.st[:, 1] / .16; c_ = np.stack([np.cos(u * TAU) * 1.9, np.sin(u * TAU) * 1.9, v * .55], 1); a_ = noise(c_, 1, 21); b_ = noise(c_ * V(2.7, 2.7, 1.3), 1, 22); f_ = noise(c_ * V(6, 6, 2), 1, 23); g = np.clip(.72 + .60 * a_ + .75 * b_ + .45 * f_, .10, 1.8); c = INK[None] * (.60 + .60 * g)[:, None] + (SHEEN - INK)[None] * (.48 * ss(.7, 1.5, g) * (1 - .5 * v))[:, None]; return dict(col=np.clip(c, 0, 1), h=.0013 * a_ + .0012 * b_ + .0005 * f_, rough=.66 + .08 * (1 - np.clip(g, 0, 1)), ao=np.clip(.45 + .5 * g, 0, 1) * (.62 + .38 * ss(.0, .30, v)))
    seen = [False]
    def solidlock(path, ra, flat, nrm, n=10, m=6, tip=.55, tint=1.):
        """closed lock: flattened section, fullest at a third of the length, drawn out to a point"""
        p = spline(np.asarray(path, float), n); t = np.linspace(0, 1, n); f = np.interp(t, [0, .12, .38, .70, .90, 1], [.60, .90, 1., .66 * tip / .55, .30 * tip / .55, .02]); q = H.tube(np.c_[p, ra * f, ra * flat * f], m, HA, lockp, up=nrm, w=w, isl='tklock', crease=180, dens=1.5, twist=r.uniform(-.5, .5), phase=r.uniform(0, 6)); q.ST = q.ST / np.maximum(q.ST.reshape(-1, 2).max(0), 1e-9) * V(.05, .16); q.shared = seen[0]; seen[0] = True; q.tint = tint; s.parts.append(q)
    #       direction round the knot (0 his left, 90 up and forward, 270 down and back), opening, length, fall of the tip, half width
    LOCK = ((95, .50, .128, .30, .0125), (55, .62, .122, .42, .0118), (132, .60, .126, .44, .0120), (12, .86, .120, .46, .0115), (170, .90, .122, .42, .0118), (338, .80, .116, .22, .0112), (203, .84, .118, .26, .0112), (306, .56, .122, -.05, .0112), (238, .60, .124, -.02, .0112), (272, .42, .134, -.10, .0125),
            (78, .22, .148, .36, .0120), (190, .34, .144, .40, .0115), (322, .36, .140, .16, .0112), (100, .05, .152, .26, .0115), (260, .12, .150, .12, .0128), (30, .30, .150, .24, .0120), (150, .30, .146, .20, .0120))
    for j, (dg, op, L0, fall, ra) in enumerate(LOCK):
        a0 = math.radians(dg + r.uniform(-9, 9)); c0 = s2 * math.cos(a0) + s1 * math.sin(a0); L = L0 * 1.08 * r.uniform(.92, 1.06); b0 = at(.004) + c0 * .0085; D0 = unit(AX + c0 * op * .80 + V(0, .03, .16)); sd = unit(np.cross(D0, c0)); bw = r.uniform(-.16, .16); G_ = V(0, .20, -1) * fall + c0 * .10 + sd * bw
        def path(k, sw, f, out=0.): t = np.linspace(0, 1, 9)[:, None] * k; e = ss(0, .22, t); return b0 + (AX * (1 - e) + D0 * e) * L * t + (G_ + V(0, 0, -1) * f + c0 * out) * L * t ** 2.2 + sd * sw * t ** 1.7      # one even bow from the tie to the point
        solidlock(path(1., 0, 0), ra * .84, .74, c0, 8, 5, .60, .85 + .30 * (j % 3) / 2)
        for e, k in ((1, r.uniform(.84, 1.02)), (-1, r.uniform(.66, .88)))[:2 if j < 8 else 1]: solidlock(path(k, e * r.uniform(.013, .024), r.uniform(-.06, .20), r.uniform(-.05, .16)), ra * r.uniform(.46, .60), .74, c0, 7, 4, .50, r.uniform(.75, 1.25))
    for dg, op, L, fall in ((22, 1.0, .118, .55), (158, 1.05, .114, .5), (75, .75, .140, .5), (292, .80, .125, .05), (232, .95, .118, .15), (112, .85, .134, .55), (340, .75, .140, .30)):                       # seven fine strands at the edge, still solid
        a0 = math.radians(dg); c0 = s2 * math.cos(a0) + s1 * math.sin(a0); D0 = unit(AX + c0 * op); t = np.linspace(0, 1, 8)[:, None]; solidlock(at(.008) + c0 * .010 + D0 * L * t + V(0, .1, -1) * fall * L * t ** 2.2, .0021, .8, c0, 8, 3, .55, .9)
    for sx, L in ((-.010, .052), (.007, .040)):                                         # the two short ends of the cord hang behind, over the hair
        p0 = at(.004) - s1 * .0190 + V(sx * .4, 0, 0); q = project(FA_SK[0], np.array([p0 + V(sx * .5, .010, -.010), p0 + V(sx * 1.1, .012, -.55 * L), p0 + V(sx * 1.6, .010, -L)]), .024, 3); s.parts.append(H.tube(np.c_[spline(np.vstack([p0, q]), 7), np.r_[.0030, np.full(5, .0032), .0042]], 5, HA, cord, up=(1, 0, 0), w=lambda P: H.one(P, 'head'), isl='cordend', dens=.8, caps=(True, True)))
    o = s.parts[k0:]; del s.parts[k0:]; return o
