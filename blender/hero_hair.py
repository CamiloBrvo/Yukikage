"""The hero's hair: ribbons with strand alpha, combed from the hairline to the tie, clumped at the tips, in three overlapping layers over a painted scalp cap; bushy topknot leaning back; loose strands."""
import math
import numpy as np
import human_lib as H, hero_kit as K, hero_face as FA
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, project, noise, fbm
HA = 'hair_hero'; C0 = V(0, .014, 1.680); TIE = V(0, .080, 1.779); AX = unit(V(0, .74, .67))
INK, SHEEN = rgb('131318'), rgb('343947')
head = lambda P: H.one(P, 'head')


# ---------------------------------------------------------------- strand textures, shared by all the ribbons of a kind
KIND = {'a': (46, 3, .80, .40, 1), 'b': (40, 4, .70, .30, 2), 'c': (34, 2, .86, .50, 3), 'w': (11, 1, .55, .0, 4)}          # hairs, clumps at the tip, shortest hair, solid part, seed
def strands(kind):
    n, cl, short, solid, seed = KIND[kind]; g = np.random.default_rng(seed); u0 = np.sort(g.uniform(.05, .95, n)); u0[[0, -1]] = .06, .94; tc = np.linspace(.22, .78, cl) + g.uniform(-.05, .05, cl) if cl > 1 else np.array([.5]); k = np.argmin(np.abs(u0[:, None] - tc[None]), 1); u1 = tc[k] + (u0 - tc[k]) * .10 + g.normal(0, .012, n); ln = g.uniform(short, 1.0, n); ln = np.minimum(ln, 1 - .10 * np.abs(tc[k] - .5)); pw = g.uniform(1.3, 2.4, n); wd = g.uniform(.020, .040, n) * (1. if kind != 'w' else .8); dp = g.uniform(0, 1, n); br = g.uniform(.65, 1.5, n); wob = g.uniform(-.03, .03, n); ph = g.uniform(0, 6, n); st0 = g.uniform(0, .08, n) * (kind != 'w')
    @K.v2
    def paint(q):
        u, v = q.st[:, 0] / .05, q.st[:, 1] / .16; best = np.full(len(u), -1.); a = np.zeros(len(u)); c = np.repeat(INK[None], len(u), 0)
        for i in range(n):
            t = v / ln[i]; c_ = u0[i] + (u1[i] - u0[i]) * np.clip(t, 0, 1) ** pw[i] + wob[i] * np.sin(v * 5 + ph[i]); w = wd[i] * (1 if kind != 'w' else 1.9) * np.clip(1.02 - t, 0, 1) ** .55 * ss(st0[i] - .01, st0[i] + .09, v); d = np.abs(u - c_) / np.maximum(w, 1e-4); m = (d < 1) & (t < 1) & (v > st0[i]); p = np.where(m, dp[i] + 1.1 * np.sqrt(np.clip(1 - d * d, 0, 1)), -1); k = p > best; best = np.where(k, p, best); a = np.maximum(a, m * ss(1, .5, d)); c[k & m] = np.clip(INK * br[i] + (SHEEN - INK) * (.18 * (br[i] - .6)), 0, 1)
        if solid: s = (np.abs(u - .5) < .47 * (1 - ss(solid, solid + .5, v))) & (v > .09); a = np.maximum(a, s); best = np.where(s & (best < 0), 0, best)
        c = c * (.55 + .45 * np.clip(best, 0, 1.6) / 1.2)[:, None]; return dict(col=np.clip(c, 0, 1), a=np.clip(a * 1.5, 0, 1), h=.0007 * np.clip(best, 0, 2), rough=.36 + .12 * (br[0] * 0 + 1 - np.clip(best, 0, 1)), ao=.55 + .45 * np.clip(best, 0, 1))
    return paint


class Hair:
    def __init__(s): s.parts = []; s.seen = set(); s.p = {k: strands(k) for k in KIND}
    def lock(s, path, w, N, kind='a', n=9, arch=.30, wfun=head, taper=.35, tint=1., roll=0., occ=False, tw=0.):
        """ribbon along path (points), half width w, outward normals N (one or one per point), arched cross-section"""
        p = spline(np.asarray(path, float), n); t = np.linspace(0, 1, n); T = unit(np.gradient(p, axis=0)); N = np.asarray(N, float); N = np.broadcast_to(N, p.shape) if N.ndim == 1 else spline(N, n); B = unit(np.cross(T, N)); N = np.cross(B, T); a = (roll + tw * t)[:, None]; B, N = B * np.cos(a) + N * np.sin(a), N * np.cos(a) - B * np.sin(a); ww = (w * (taper + (1 - taper) * ss(0, .25, t)) * (1 - .35 * ss(.55, 1, t)))[:, None]
        P = np.stack([p + B * ww * x + N * ww * arch * (1 - x * x) for x in (-1, -.36, .36, 1)], 1); q = H.sheet(P, HA, s.p[kind], out=lambda X: X - N[:, None] * .05, w=wfun, isl='lk' + kind, crease=180, dens=1.6 if kind != 'w' else 1.); q.ST = q.ST / np.maximum(q.ST.reshape(-1, 2).max(0), 1e-9) * V(.05, .16); q.shared = kind in s.seen; s.seen.add(kind); q.occ = occ; q.tint = tint; s.parts.append(q); return q


def build(face):
    s = Hair(); r = np.random.default_rng(3); hl = FA.hairline; out = s.parts
    @K.v2
    def cap_p(q): u, v = q.st.T; n = noise(np.stack([u * 500, v * 7, u * 0], 1), 1, 3) + .6 * noise(np.stack([u * 1100, v * 12, u * 0], 1), 1, 4); return dict(col=np.clip(INK[None] * (.8 + .35 * n)[:, None], 0, 1), h=.0004 * n, rough=.45)
    cap = H.hair_cap(face, lambda a: hl(a) + .004, HA, cap_p, th=.007, cols=40, rows=10); out.append(cap)
    def on(a, z): return V(0, .014, 1.688) + .1 * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]) if (e := math.asin(np.clip((z - 1.688) / .092, -.96, .96))) is not None else None
    def swept(a0, dz, lift, w, kind, wav=.0, end=None, stop=1., tint=1., fly=None, n=9):
        """from the hairline (angle a0, dz further in) over the skull to the tie"""
        z = float(hl(np.array([a0]))[0]) + dz; A = on(a0, z); B = TIE + V(math.sin(a0) * .013, -math.cos(a0) * .012, -.004); t = np.linspace(0, 1, 10)[:, None]; X = A + (B - A) * t; X = X + V(0, 0, 1) * np.sin(t * math.pi) * .030; X[1:-1] += (X[1:-1] - C0) * .15; side = unit(np.cross(B - A, A - C0)); X += side * (wav * np.sin(t * math.pi * 1.6 + a0 * 3)) * np.sin(t * math.pi)
        off = .0010 + lift * np.sin(np.clip(t[:, 0] * 1.12, 0, 1) * math.pi) ** .75; off[-1] = .012; Q = X.copy(); Q[:-1] = project(face.skull, X[:-1], off[:-1]); Q[0] = project(face, Q[:1], .0002)[0]
        if stop < 1: m = max(4, round(10 * stop)); Q = Q[:m]
        N = unit(Q - C0)
        if fly is not None: Q = np.vstack([Q, Q[-1] + unit(Q[-1] - Q[-2]) * fly[0] * .45 + N[-1] * fly[1] * .4, Q[-1] + unit(Q[-1] - Q[-2]) * fly[0] + N[-1] * fly[1] + V(0, 0, fly[2])]); N = np.vstack([N, N[-1:], N[-1:]])
        s.lock(Q, w, N, kind, n, tint=tint)
    A = lambda n, j: np.linspace(-math.pi, math.pi, n + 1)[:-1] + r.uniform(-j, j, n)
    for a in A(38, .05): swept(a, r.uniform(-.003, .002), .0075 + r.uniform(0, .002), .0125, 'a', .002, tint=.82, n=7)
    for a in A(32, .09): swept(a, r.uniform(.001, .010), .0125 + r.uniform(-.002, .004), .0120, 'b' if r.random() < .5 else 'c', r.uniform(-.006, .006), tint=.95)
    for a in A(26, .12): swept(a, r.uniform(.010, .030), .0170 + r.uniform(-.002, .005), .0105, 'b', r.uniform(-.009, .009), tint=1.1)
    # locks that escape: behind the ears, at the back and the crown, pointing back and out
    for a, dz, st, f in [(sg * a, dz, st, f) for sg in (1, -1) for a, dz, st, f in ((1.75, .012, .55, (.040, .010, -.004)), (2.05, .030, .5, (.045, .014, -.010)), (2.45, .025, .5, (.040, .012, -.004)), (1.50, .040, .62, (.040, .010, .004)), (2.80, .050, .5, (.036, .014, .0)), (.95, .035, .75, (.034, .008, .006)))]: swept(a + r.uniform(-.08, .08), dz, .016, .0085, 'c', r.uniform(-.004, .004), stop=st, fly=[q * r.uniform(.7, 1.2) for q in f])
    # nape and temples: short pieces that were too short for the knot
    def free(P, w, kind='c', n=8, tw=0., N=None): P = np.array(P, float); s.lock(P, w, unit(P - C0) if N is None else N, kind, n, tw=tw, taper=.5)
    lay = lambda P, o: project(face, np.array(P, float), np.array(o), 8); mir = lambda P, j: np.array(P) * V(-1, 1, 1) + np.vstack([[0, 0, 0], r.uniform(-j, j, (len(P) - 1, 3))])
    side = lay([(.066, -.030, 1.706), (.074, -.034, 1.680), (.076, -.030, 1.650), (.073, -.031, 1.622), (.069, -.036, 1.600)], [.001, .004, .005, .005, .007]); free(side, .0085); free(mir(side, .003), .0085)
    s2 = lay([(.062, -.045, 1.712), (.071, -.050, 1.690), (.074, -.048, 1.660), (.071, -.050, 1.628)], [.001, .005, .008, .012]); free(s2, .0060, 'w', tw=.6); free(mir(s2, .004), .0065, 'w', tw=-.4)
    f1 = lay([(.030, -.060, 1.733), (.041, -.082, 1.728), (.055, -.090, 1.703), (.061, -.082, 1.668), (.060, -.078, 1.634)], [.001, .010, .012, .012, .015]); free(f1, .0062, 'c', 9, .5); f2 = lay([(.012, -.068, 1.735), (.015, -.092, 1.734), (.024, -.105, 1.712), (.033, -.103, 1.684)], [.001, .012, .013, .013]); free(f2, .0046, 'c', 8, .8)
    f3 = lay([(-.022, -.064, 1.734), (-.031, -.088, 1.731), (-.045, -.098, 1.708), (-.054, -.090, 1.676), (-.057, -.084, 1.648), (-.054, -.084, 1.622)], [.001, .011, .013, .013, .014, .017]); free(f3, .0070, 'c', 10, -.5); f4 = lay([(-.036, -.056, 1.731), (-.052, -.074, 1.722), (-.064, -.074, 1.694), (-.069, -.064, 1.660)], [.001, .009, .010, .012]); free(f4, .0050, 'c', 8, -.5)
    for x in (-.052, -.043, -.024, -.017, .004, .012, .034, .049): L = r.uniform(.035, .085); y = math.sqrt(max(0, 1 - (x / .07) ** 2)) * .080 + .014; q_ = r.uniform(-.010, .010); P = [(x * .95, y - .010, 1.616), (x, y + .004, 1.596), (x * 1.05 + q_ * .5, y + .010, 1.596 - L * .45), (x * 1.1 + q_, y + .016 + r.uniform(-.004, .008), 1.598 - L)]; free(P, r.uniform(.0040, .0085), 'c' if L > .055 else 'w', 7, r.uniform(-.6, .6))
    for k in range(16): a = r.uniform(-2.9, 2.9); z = r.uniform(1.735, 1.768); p = project(face.skull, on(a, z)[None], .017)[0]; nn = unit(p - C0); tg = unit(TIE - p + nn * .02); sd = np.cross(nn, tg); free([p - tg * .010 - nn * .004, p + tg * .014 + nn * .005, p + tg * .032 + nn * .011 + sd * r.uniform(-.01, .01), p + tg * .046 + nn * r.uniform(.012, .026) + sd * r.uniform(-.02, .02)], .0035, 'w', 6, r.uniform(-.8, .8), nn)
    return out, s


def topknot(s):
    """bushy, spiky, leaning back; its own node because the hat hides it"""
    k0 = len(s.parts); r = np.random.default_rng(12); s1, s2 = unit(np.cross(AX, V(1, 0, 0))), V(1, 0, 0); s1 = s1 if s1[2] > 0 else -s1; s.seen = set(s.seen)
    def w(P): d = (P - TIE) @ AX; k = ss(-.004, .024, d); q = ss(.050, .10, d); W = np.zeros((len(P), len(H.BN))); W[:, H.BI['head']] = 1 - k; W[:, H.BI['hair1']] = k * (1 - q); W[:, H.BI['hair2']] = k * q; return W
    @K.v2
    def solid(q): u, v = q.st.T; n = noise(np.stack([u * 700, v * 9, u * 0], 1), 1, 3); return dict(col=np.clip(INK[None] * (.75 + .4 * n)[:, None], 0, 1), h=.0005 * n, rough=.42)
    at = lambda d: TIE + AX * d; s.parts.append(H.tube([(*at(-.018), .026), (*at(-.006), .0185), (*at(.006), .0160), (*at(.020), .0185), (*at(.034), .022), (*at(.048), .021), (*at(.060), .014), (*at(.066), .005)], 12, HA, solid, up=(1, 0, 0), w=w, isl='knot', dens=.7, caps=(False, True)))
    cord = K.v2(lambda q: dict(col=rgb('6f211b')[None] * (.8 + .3 * np.sin(q.st[:, 0] * 1900 + q.st[:, 1] * 900))[:, None], h=.0002 * np.sin(q.st[:, 0] * 1900 + q.st[:, 1] * 900), rough=.85))
    for i in range(4): s.parts.append(H.tube([(*(at(.0005 + .0052 * i) + (s2 * math.cos(a) + s1 * math.sin(a)) * .0180), .0032) for a in np.linspace(0, TAU, 17)], 5, HA, cord, up=AX, w=w, isl='cord', dens=.8))
    for i in range(70):
        a = i * 2.39996; q = math.sqrt((i + .5) / 70); d0 = s2 * math.cos(a) + s1 * math.sin(a); up = s1 @ d0; L = r.uniform(.080, .125) * (1.12 - .30 * q); sp = q * r.uniform(.85, 1.30); b = at(.012) + d0 * .012 * q; fall = V(0, .012, -.030) * r.uniform(.2, 1.3) + s2 * r.uniform(-.012, .012); dr = unit(AX + d0 * sp)
        P = [b, b + (AX + d0 * sp * 1.25) * L * .30, b + (AX * .95 + d0 * sp * 1.25) * L * .62 + fall * .30, b + (AX * .80 + d0 * sp * 1.15) * L * .92 + fall]; s.lock(P, r.uniform(.0095, .0145), unit(d0 + AX * .10), ('b', 'c', 'c', 'a')[i % 4], 6, .35, w, taper=.45, roll=r.uniform(-.5, .5), tw=r.uniform(-.7, .7), tint=.70 + .42 * q)
    o = s.parts[k0:]; del s.parts[k0:]; return o
