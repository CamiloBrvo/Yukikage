"""Japanese roofs: slopes with sori (concave curve) and lifted corners, tile rows with round eave tiles, rafters with whitened ends, fascia, ridges, gable boards, thick snow with rounded lips.
A slope lives in a front frame: eave along x at y = 0, d (= y) grows towards the ridge, z(x, d) is the tile surface."""
import math
import numpy as np
from arch_houses_kit import *

PITCH = .29; SOF = .085      # tile spacing; thickness of the tile bed above the soffit
TILE = (.92, .97, 1.05)


class Slope:
    """w half width at the eave, D horizontal run, ze eave height, H rise, k sori (0 straight .. .6), lift of the corners over the last `lr` metres.
    hip: the slope narrows by one metre per metre up to d = hip (then `wtop`). verge: rounded snow and free edges on the left/right."""
    def __init__(s, w, D, ze, H, k=.3, lift=.1, lr=2., hip=0., verge=(1, 1), seed=0, wd=None): s.w, s.D, s.ze, s.H, s.k, s.lift, s.lr, s.hip, s.verge, s.seed, s.wd = w, D, ze, H, k, lift, lr, hip, verge, seed, wd
    def prof(s, d): t = np.asarray(d, float) / s.D; return s.H * (t * (1 - s.k) + s.k * t * t)
    def half(s, d): return s.w - np.minimum(d, s.hip) if s.hip else s.w + np.zeros_like(np.asarray(d, float))
    def z(s, x, d):
        x, d = np.asarray(x, float), np.asarray(d, float); q = lambda e: np.clip(1 - e / s.lr, 0, 1) ** 2.2; L = s.lift * q(s.w - np.abs(x)) * np.clip(1 - d / max(s.lr, .01), 0, 1) ** 1.2 if s.hip else s.lift * q(s.w - np.abs(x)); return s.ze + s.prof(d) + L
    def pts(s, x, d, up=0.): x, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(d, float)); return np.stack([x, d, s.z(x, d) + up], -1)

    # ---- parts
    def tiles(s, dmax=None, snowline=None, d0=-.03, m_=10):
        """rows of round tiles over dished flat tiles, only as far up as they can be seen"""
        dmax = min(dmax or s.D, s.D); n = max(2, round(2 * s.w / PITCH)); p = 2 * s.w / n; xs = -s.w + p * (np.arange(n) + .5) if s.hip else -s.w + p * np.arange(n + 1)
        if not s.hip: xs = np.clip(xs, -s.w + .07, s.w - .07)
        sl = snowline or (lambda x: np.zeros_like(x) + dmax)
        if S.lod:
            flat_ = np.linspace(-1, 1, 7); d = np.array([d0, min(dmax, .5)]); X = flat_[None] * np.minimum(s.half(np.maximum(d, 0)), s.w)[:, None]; G = s.pts(X, d[:, None], .03); grid('tile_roof', G, np.stack([X, np.repeat(d[:, None], 7, 1)], -1), tint=TILE); lo = s.pts(X[0], d0, -SOF); grid('tile_roof', np.stack([lo, G[0]]), tint=.8); return
        m_ = 6 if S.mid else m_; cs = 1 if S.mid else 2; X = np.concatenate([-s.w + p * (i + np.arange(cs) / cs) for i in range(n)] + [[s.w]]); ph = (X + s.w) / p + (.5 if s.hip else 0.); dish = -.022 * np.sin(np.pi * (ph % 1)) ** 2; top = float(np.max(sl(X))) + .12; top = min(top, dmax); dd = np.unique(np.r_[d0, .12, np.linspace(.12, max(top, .2), max(2, round(top / .5) + 1))])
        XX = np.sign(X)[None] * np.minimum(np.abs(X)[None], s.half(np.maximum(dd, 0))[:, None]); G = s.pts(XX, dd[:, None], dish[None]); grid('tile_roof', G, np.stack([XX, np.repeat(dd[:, None], len(X), 1)], -1), tint=.86, sm=30); lip = s.pts(X, d0, dish - .05); lip[:, 1] += .012; grid('tile_roof', np.stack([lip, G[0]]), tint=.95, sm=30)
        a = np.linspace(0, math.pi, 4 if S.mid else 5); r0 = .062; st = .6 if S.mid else .3
        for i, x in enumerate(xs):
            r = rnd('t', x, s.seed); m = min(dmax, float(sl(np.array([x]))[0]) + .14, (s.w - abs(x)) if s.hip and s.w - abs(x) < s.hip else dmax)
            if m < .08: continue
            k = max(1, math.ceil((m - d0) / st)); e = d0 + st * np.arange(k + 1); e[-1] = max(m, e[-2] + .03); ds, rr = [], []
            for u, v in zip(e, e[1:]): ds += [u, v - .001]; rr += [r0 + .009, r0 - .004]
            ds, rr = np.array(ds), np.array(rr); c = s.pts(np.full(len(ds), x), ds, .0); G = np.stack([c + np.stack([rr * math.cos(t), np.zeros(len(ds)), rr * 1.05 * math.sin(t)], 1) for t in a], 1); uv = np.stack(np.meshgrid(ds, a * r0, indexing='ij')[::-1], -1); grid('tile_roof', G, uv, tint=shade(TILE, r, .13), sm=50, flip=True)
            # round eave tile: disc with a raised rim
            c = s.pts(x, d0, .008); R = .084; q = np.arange(m_) / m_ * 2 * math.pi; o = np.stack([np.cos(q), np.zeros(m_), np.sin(q)], 1); rings = [c + o * R + A(0, .04, 0), c + o * R + A(0, -.018, 0), c + o * R * .92 + A(0, -.026, 0), c + o * R * .76 + A(0, -.022, 0), c + o * R * .7 + A(0, -.008, 0)]
            if m_ < 12: rings = [rings[0], rings[1], rings[3] + A(0, .006, 0)]
            tn = np.multiply(TILE, 1.28 * (1 + .16 * (r.random() - .5))); grid('tile_roof', rings, wrap=True, sm=40, tint=tn); V = rings[-1] + A(0, .0 if m_ >= 12 else .012, 0); add('tile_roof', V, [(0, i, i + 1) for i in range(1, m_ - 1)], sm=0, tint=tn * (.62 if m_ >= 12 else .72))
            if m_ >= 12:      # tomoe: three raised commas
                for b in range(3):
                    t = np.linspace(0, 1, 6); an = b * 2.0944 + .3 + t * 2.3; rm = R * (.3 + .24 * t); wd = R * .17 * np.sqrt(np.clip(1 - t, 0, 1)) + .0015; g_ = np.stack([c + np.stack([np.cos(an), 0 * an, np.sin(an)], 1) * (rm + u * wd)[:, None] + A(0, -.018 if u else -.022, 0) for u in (1, 0, -1)]); grid('tile_roof', g_, sm=80, tint=tn * 1.12)

    def snow(s, line=.12, T=.2, dmax=None, slides=(), bump=.035, top_round=False, lip=.06, seed=None, cs=3):
        """thick snow: lumps over every tile row at the lower edge, calm above. slides: [(x, width, height)] bare tile patches. returns the snow line function"""
        seed = s.seed if seed is None else seed; dmax = dmax or s.D; n = max(2, round(2 * s.w / PITCH)); p = 2 * s.w / n; off = .5 if s.hip else 0.
        g_ = rnd('bite', s.w, s.ze, seed); bites = [(s.w * (2 * g_.random() - 1), .1 + .16 * g_.random(), .05 + .17 * g_.random() ** 2) for _ in range(int(s.w * 1.1))] if not S.lod else []      # where lumps have dropped off the edge
        cs = min(cs, 2) if S.mid else cs
        def sl(x):
            x = np.asarray(x, float); v = line * (1 + .55 * wob(x * 1.3, seed * 1.7, seed)) + .03 * wob(x * 6, 0, seed + 3); lump = np.abs(np.sin(np.pi * ((x + s.w) / p + off + .5))); v = v - bump * (lump - .5)
            for c, wd, h in slides: v = v + h * np.exp(-(np.abs(x - c) / wd) ** 3)
            for c, wd, h in bites: v = v + h * np.exp(-(np.abs(x - c) / wd) ** 4)
            return np.maximum(v, -.035)
        X = np.linspace(-s.w, s.w, n * cs + 1) if not S.lod else np.linspace(-s.w, s.w, max(4, round(s.w * 1.2)) + 1); rr = .2; vl, vr = s.verge
        for side, on in ((-1, vl), (1, vr)):
            if on and not S.lod: X = np.r_[X[np.abs(X - side * s.w) > rr * .8], side * (s.w - rr * A(0, .04, .16, .4, .75))]
        X = np.unique(np.round(X, 5)); e = np.r_[0, .04, .18, .5, 1.] * rr if not S.lod else np.r_[0, .3, 1] * rr; L0 = sl(X) if not S.lod else np.full(len(X), line); rows = []; nup = max(2, round((dmax - rr) / (.75 if not S.lod else 2.)))
        for v in e: rows.append(L0 + v)
        for i in range(1, nup + 1): t = i / nup; rows.append((L0 + rr) * (1 - t) + dmax * t)
        d = np.array(rows); ed = np.minimum(d - L0, (dmax - d) if top_round else 9); f = lambda q: np.sqrt(np.clip(1 - (1 - np.clip(q / rr, 0, 1)) ** 2, 0, 1)); fx = np.ones(len(X))
        for side, on in ((-1, vl), (1, vr)):
            if on: fx = fx * f(s.w - side * X)
        hw = s.half(np.clip(d, 0, s.D)); XX = X[None] * (hw / s.w) if s.hip and s.hip >= dmax - .4 else np.sign(X)[None] * np.minimum(np.abs(X)[None], hw)
        F = f(ed) * fx[None]; rowlump = np.abs(np.sin(np.pi * ((XX + s.w) / p + off + .5))) ; near = np.exp(-np.clip(d - L0, 0, 9) / .28); hf = 1 - np.exp(-np.maximum(hw - np.abs(XX), 0) / .5) if s.hip else 1.; h = T * (1 + (.28 * wob(XX * .9, d * .9 + seed, seed + 1) + .1 * wob(XX * 2.6, d * 2.6, seed + 2)) * hf) * (1 - near * .42 * (1 - rowlump) * (0 if S.lod else 1)) * F
        bul = np.sin(np.pi * np.clip(F, 0, 1)) * lip * (ed < rr); P = s.pts(XX, d, h - .012); P[..., 1] -= bul
        for side, on in ((-1, vl), (1, vr)):
            if on: P[..., 0] += side * np.sin(np.pi * fx)[None] * lip * .8 * (np.sign(X) == side)
        if S.lod: grid('snow_cap', P, P[..., :2], sm=80, ao=.6); return sl
        k = len(e); nc = len(X); keep = [0]                       # fine rows for the lip, then a coarse grid for the calm field, zipped together
        for j in range(1, nc - 1):
            if min(j, nc - 1 - j) < 5 and max(vl, vr) or j % (cs * 3) == 0 or (j % 3 == 0 and any(abs(X[j] - c) < 1.9 * wd for c, wd, _ in slides)): keep.append(j)
        keep = np.array(keep + [nc - 1]); F_, G_ = P[:k], P[k:][:, keep]; V = np.concatenate([F_.reshape(-1, 3), G_.reshape(-1, 3)]); a_ = lambda i, j: i * nc + j; b_ = lambda i, j: k * nc + i * len(keep) + j; T_ = [t for i in range(k - 1) for j in range(nc - 1) for t in ((a_(i, j), a_(i, j + 1), a_(i + 1, j + 1)), (a_(i, j), a_(i + 1, j + 1), a_(i + 1, j)))]
        for q, (u, v) in enumerate(zip(keep, keep[1:])): m = (u + v) // 2; T_ += [(a_(k - 1, j), a_(k - 1, j + 1), b_(0, q) if j < m else b_(0, q + 1)) for j in range(u, v)] + [(a_(k - 1, m), b_(0, q + 1), b_(0, q))]
        T_ += [t for i in range(len(G_) - 1) for j in range(len(keep) - 1) for t in ((b_(i, j), b_(i, j + 1), b_(i + 1, j + 1)), (b_(i, j), b_(i + 1, j + 1), b_(i + 1, j)))]; T_ = np.array(T_); add('snow_cap', V, T_, V[T_][..., :2], sm=80, ao=.6); return sl

    def icicles(s, n, lmax=.3, skip=(), seed=0, d=-.035):
        """clusters of ice under the lip of the eave tiles; skip: [(x0, x1)] where people walk"""
        if S.lod or S.mid: return
        r = rnd('ice', s.w, s.ze, seed)
        for _ in range(n):
            c = s.w * .96 * (2 * r.random() - 1); k = 1 + int(r.random() * 4)
            for q in range(k):
                x = c + (q - k / 2) * (.055 + .05 * r.random())
                if abs(x) > s.w - .05 or any(a < x < b for a, b in skip): continue
                L = lmax * (.22 + .78 * r.random() ** 2.2) * (1 - .25 * abs(q - k / 2)); R = .011 + .032 * L; p = s.pts(x, d, -.045); b = (r.random() - .5) * .02
                lathe('snow_cap', [(.0008, -L), (R * .32, -L * .62), (R * .62, -L * .3), (R * .85, -L * .12), (R * 1.25, .012)], p + A(b, b, 0), n=6, sm=80, tint=(.60, .80, 1.02), ao=.25)

    def gutter(s, side=1, chain=None, r=.052, y=-.085, drop=-.2):
        """half bamboo gutter on iron hooks; the water leaves on `side` through a chain of small cups (chain = height of its foot) or a slanting pipe"""
        if S.lod: return
        BAM = (.62, .66, .60); L = s.w - .02; X = np.linspace(-L, L, 5 if S.mid else 13); P = np.stack([X, np.full_like(X, y), s.z(np.clip(X, -s.w + s.lr * .5, s.w - s.lr * .5), 0) + drop - .035 * side * X / L], 1); t = np.linspace(math.pi, 2 * math.pi, 4 if S.mid else 8); o = [(r * math.cos(q), r * math.sin(q)) for q in t]; i_ = [((r - .009) * math.cos(q), (r - .009) * math.sin(q)) for q in t[::-1]]
        sweep('tatami', P, o + i_, sm=50, tint=BAM)
        if not S.mid:
            for x in np.linspace(-L + .25, L - .25, max(2, round(2 * L / .95))): z = float(np.interp(x, X, P[:, 2])); h = [(x, y + 1.15 * r * math.cos(q), z + 1.15 * r * math.sin(q)) for q in np.linspace(math.pi * .95, 2 * math.pi, 7)]; sweep('tile_roof', [*h, (x, y + r * 1.3, z + .06), (x, y + .16, float(s.z(x, .1)) - SOF)], [(-.009, -.003), (.009, -.003), (.009, .003), (-.009, .003)], sm=20, tint=.6)
            for x in np.arange(-L + .42, L, .62): z = float(np.interp(x, X, P[:, 2])); sweep('tatami', [(x + e, y, z) for e in (-.011, .011)], [(a * 1.07, b * 1.07) for a, b in o] + [(a * .96, b * .96) for a, b in i_], sm=20, tint=np.multiply(BAM, .72))
            loaf([(X[2], y, float(P[2, 2]) - .012), (X[8], y, float(P[8, 2]) - .012)], .075, .045, seed=s.seed, over=0, uneven=.5)
        e = P[-1] if side > 0 else P[0]; e = e - A(side * .06, 0, 0)
        if chain is not None:
            rod(e, (e[0], e[1], chain), .006, 'tile_roof', n=4, tint=.6, caps=False)
            if not S.mid:
                for z in np.arange(chain + .1, e[2] - .08, .125): lathe('tile_roof', [(.012, z - .035), (.034, z + .032), (.028, z + .03), (.008, z - .02)], (e[0], e[1], 0), n=7, tint=(1.25, .95, .72))
            box(e[0] - .17, e[0] + .17, e[1] - .17, e[1] + .17, chain - .4, chain, 'stone_block', ch=.03, tint=1.05); mound(e[0] - .15, e[0] + .15, e[1] - .15, e[1] + .15, chain, .05, 3, over=-.01)

    def soffit(s, dmax, d0=.0, mat='wood_dark', tint=1.5, up=-SOF):
        n = max(2, round(2 * s.w / .8)) if not S.lod else 4; d = np.linspace(d0, dmax, max(2, round((dmax - d0) / .6) + 1) if not S.lod else 2); X = np.linspace(-1, 1, n + 1)[None] * np.minimum(s.half(d), s.w)[:, None]; P = s.pts(X, d[:, None], up); grid(mat, P, np.stack([X, np.repeat(d[:, None], n + 1, 1)], -1), flip=True, tint=tint)

    def rafters(s, dmax, pitch=.3, w=.065, h=.085, d0=.07, mat='wood_dark', ends='plaster_white', tint=1.25, skip=()):
        if S.lod: return
        n = max(2, round((2 * s.w - .3) / pitch)); X = np.linspace(-s.w + .15, s.w - .15, n + 1)
        for x in X:
            m = min(dmax, s.w - abs(x) + .05) if s.hip else dmax
            if m < d0 + .12: continue
            ds = np.linspace(d0, m, max(2, round((m - d0) / .9) + 1)); P = s.pts(np.full(len(ds), x), ds, -SOF - h / 2 + .004); n_ = len(ds) - 1
            for i in range(n_): beam(P[i], P[i + 1], w, h, mat, ch=0, tint=tint, caps=(i == 0, i == n_ - 1 and dmax < 1.9), cap_mat=ends if i == 0 else None, sides='rbl', var=.12, segs=1)

    def fascia(s, h=.075, w=.05, d=.02, up=-SOF, mat='wood_dark', tint=.9):
        n = max(2, round(s.w * 2 / (.6 if s.hip or s.lift else 2))) if not S.lod else 5; X = np.linspace(-s.w, s.w, n + 1); P = s.pts(X, d, up + h / 2 - .02); sweep(mat, P, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], sm=20, tint=tint)

    def col(s, dmax=None, T=.17, d0=-.05, nx=6, nd=4, th=.3):
        dmax = dmax or s.D; d = np.linspace(0, dmax, nd + 1); d[0] = d0; X = np.sin(np.linspace(-1, 1, nx + 1) * math.pi / 2)[None] * np.minimum(s.half(np.maximum(d, 0)), s.w)[:, None]; cslab(s.pts(X, d[:, None], T * .92), th + T)


# ------------------------------------------------------------------------------------------------ ridges and gables
def onigawara(sc=1.):
    """ornamental end tile facing -y: a shouldered shield with a boss, in the local front frame, foot at z = 0"""
    p = np.array([(-.2, 0), (.2, 0), (.27, .05), (.25, .13), (.2, .17), (.17, .28), (.2, .37), (.13, .36), (.07, .43), (0, .46), (-.07, .43), (-.13, .36), (-.2, .37), (-.17, .28), (-.2, .17), (-.25, .13), (-.27, .05)]) * sc
    extrude('tile_roof', p, -.05, .05, tint=1.05, sm=50)
    if not S.lod:
        with at((0, -.05, .2 * sc), rx=90): lathe('tile_roof', [(.115 * sc, 0), (.115 * sc, .025), (.085 * sc, .035), (.08 * sc, .02), (.045 * sc, .035), (.001, .045)], n=10, tint=1.2)


def ridge(path, w=.26, h=.26, ends=(1, 1), snow=.15, seed=0, oni=1., layers=2):
    """stacked noshi tiles with a round cap, onigawara at the free ends and a loaf of snow. path = points on the roof surface"""
    path = np.asarray(path, float)
    if S.lod: pr = [(-w / 2, -.12), (w / 2, -.12), (w / 2 * .8, h), (-w / 2 * .8, h)]
    else:
        l = []; hh = h * .72 / layers
        for i in range(layers): a = w / 2 * (1 - .1 * i); l += [(a - .018, -.15 if i == 0 else i * hh), (a - .018, (i + 1) * hh - .018), (a, (i + 1) * hh - .018), (a, (i + 1) * hh)]
        q = np.linspace(0, math.pi, 6); r = w * .27; l += [(r * math.cos(t), h * .72 + (h * .28 + .02) * math.sin(t)) for t in q]; m = [(-x, y) for x, y in l[:-6][::-1]]; pr = l + m
    sweep('tile_roof', path, pr, sm=35, tint=(.95, 1, 1.06)); d = unit(np.gradient(path, axis=0))
    if snow: loaf(path + A(0, 0, h - .01), w * .8, snow, seed=seed, over=.05, step=.3)
    for e, on in enumerate(ends):
        if on: v = -d[0] if e == 0 else d[-1]; p = path[0 if e == 0 else -1] + v * .03; g = math.degrees(math.atan2(v[1], v[0])) + 90;  at_ = at(p + A(0, 0, -.06), rz=g); at_.__enter__(); onigawara(oni); S.lod or mound(-.2 * oni, .2 * oni, -.07, .06, .43 * oni, .1, seed=seed + e, over=.0, n=4); at_.__exit__()


def gable_board(s, x, side, d0=-.02, d1=None, h=.24, t=.05, mat='wood_dark', tint=.85, drop=-.035, pendant=True, mirror=True, metal=True):
    """hafu along the verge of slope s at |x|: a curved board from the eave to the ridge. Call once per slope; pendant (gegyo) is drawn by the slope with pendant=True"""
    d1 = s.D if d1 is None else d1; d = np.linspace(d0, d1, 3 if S.lod else 9); xx = np.full(len(d), side * x); top = s.pts(xx, d, drop); hh = h * (1.12 - .3 * (d - d0) / (d1 - d0))[:, None]; lo = top - Z * hh; o = A(side * t, 0, 0); f = side < 0
    uv = lambda a: np.stack([np.repeat(d[None], 2, 0), np.stack([np.zeros(len(d)), hh[:, 0]])], -1); grid(mat, np.stack([lo + o, top + o]), uv(0), flip=f, tint=tint); grid(mat, np.stack([lo, top]), uv(0), flip=not f, tint=tint); grid(mat, np.stack([lo, lo + o]), uv(0), flip=f, tint=tint * .8 if np.isscalar(tint) else tint); grid(mat, np.stack([lo[:1], lo[:1] + o, ]) if 0 else np.stack([np.stack([lo[0], lo[0] + o]), np.stack([top[0], top[0] + o])]), sm=0, flip=side < 0, tint=tint)
    if not S.lod: q = A(side * (t + .012), 0, 0); grid(mat, np.stack([top + q - Z * .055, top + q]), flip=f, tint=1.3); grid(mat, np.stack([top + o - Z * .055, top + q - Z * .055]), flip=f, tint=1.1)


def gegyo(x, y, z, side, sc=1., mat='wood_dark', tint=1.1):
    """carved pendant under the apex of a gable"""
    p = np.array([(-.17, .3), (.17, .3), (.2, .16), (.3, .1), (.27, -.02), (.17, -.02), (.12, -.1), (.1, -.2), (0, -.32), (-.1, -.2), (-.12, -.1), (-.17, -.02), (-.27, -.02), (-.3, .1), (-.2, .16)]) * sc
    with at((x, y, z), rz=90 * side):
        extrude(mat, p, -.045, .0, tint=tint, sm=40)
        if not S.lod:
            with at((0, -.045, .08 * sc), rx=90): lathe('metal_dark' if mat == 'x' else 'tile_roof', [(.055, 0), (.055, .015), (.03, .03), (.001, .03)], n=6, sm=0)


def gable_wall(s, x, side, d0, zb, mat='plaster_white', inn=None, tint=1., posts=True, dmax=None, wood='wood_dark', purlins=True, x_out=None):
    """closed triangle under the two mirrored slopes (ridge at d = D) in the slope's frame, from height zb up to the soffit"""
    n = 3 if S.lod else 7; d = np.linspace(d0, s.D, n); d = np.r_[d, 2 * s.D - d[-2::-1]]; zt = s.ze + s.prof(np.minimum(d, 2 * s.D - d)) - SOF; m = len(d); xx = np.full(m, side * x); lo = np.stack([xx, d, np.full(m, zb)], 1); hi = np.stack([xx, d, np.maximum(zt, zb)], 1); k = 1 if S.lod else 3; G = np.stack([lo + (hi - lo) * i / k for i in range(k + 1)]); grid(mat, G, G[..., 1:], flip=side < 0, tint=tint)
    if inn: grid(inn, G - A(side * .14, 0, 0), G[..., 1:], flip=side > 0, tint=tint)
    if S.lod: return
    if posts:
        h = s.ze + s.H - SOF - zb; bx = side * (x + .02)
        for f in posts if isinstance(posts, (list, tuple)) else (0, .33, -.33, .62, -.62):
            y = s.D + f * (s.D - d0); q = float(s.ze + s.prof(min(y, 2 * s.D - y)) - SOF)
            if q - zb > .15: beam((bx, y, zb), (bx, y, q), .1 if f else .14, .07, wood)
        for t in (.0, .42):
            zz = zb + t * h; e = np.linspace(d0, s.D, 40); y0 = e[np.argmax(s.ze + s.prof(e) - SOF >= zz)]; beam((bx + side * .01, y0, zz), (bx + side * .01, 2 * s.D - y0, zz), .09, .12, wood)
    if purlins:
        for f in (0, .5, -.5, .97, -.97):
            y = s.D + f * (s.D - d0); q = float(s.ze + s.prof(min(y, 2 * s.D - y))) - SOF - .1; xo = x_out or x + .45; beam((side * (x - .05), y, q), (side * xo, y, q), .12, .15, wood, caps=(0, 1), cap_mat='plaster_white')


def hip_ridge(s, w=.17, h=.15, snow=.12, seed=0, sx=1, dtop=None, oni=.62):
    """descending ridge along the hip on the side sx of slope s, with an upturned tip"""
    d = np.linspace(-.02, dtop or s.hip, 4 if S.lod else 7); x = sx * (s.w - d); P = s.pts(x, np.maximum(d, 0), .03); P[:, 1] = d; P[0, 2] += .05; P[1, 2] += .012; ridge(P, w, h, ends=(1, 0), snow=snow, seed=seed, oni=oni, layers=2)


# ------------------------------------------------------------------------------------------------ complete roofs
def gable_roof(o, rz, w, D, ze, H, over=.9, verge=.45, k=.22, lift=.14, T=.2, line=.13, slides=((), ()), seed=0, wall='plaster_white', zb=None, inn=None, open_=False, oni=1., posts=True, tint_wall=1., snow_ridge=.16, col_th=.3):
    """kirizuma: two slopes, ridge along the local x axis. over/verge = overhangs beyond the walls. o = centre on the ground plane"""
    with at(o, rz):
        for q in (0, 1):
            with at((0, 0, 0), rz=180 * q), at((0, -D, 0)):
                s = Slope(w, D, ze, H, k, lift, 1.6, seed=seed + q); sl = s.snow(line, T, slides=slides[q], cs=2 if q else 3); s.tiles(D, sl, m_=8); s.soffit(D); s.rafters(D if open_ else over + .1); s.fascia(); s.col(th=col_th); s.icicles(int(w * 1.6), .34, seed=q)
                for side in (-1, 1): gable_board(s, w - .09, side)
                if not q:
                    for side in (-1, 1): gable_wall(s, w - verge, side, over, zb if zb is not None else float(s.ze + s.prof(over)) - SOF - .05, wall, inn, tint_wall, posts=posts, x_out=w - .05); gegyo(side * (w - .02), D, ze + H - .32, side, .72)
        x = np.linspace(-w + .06, w - .06, 3 if S.lod else 9); z = s.ze + s.H + s.lift * np.clip(1 - (w - np.abs(x)) / s.lr, 0, 1) ** 2.2; P = np.stack([x, 0 * x, z + .03], 1); ridge(P, .3, .3, oni=oni, seed=seed, snow=snow_ridge); hz = z.max(); cslab(np.stack([P + A(0, -.15, .36), P + A(0, .15, .36)]), .6)


def irimoya_roof(o, rz, W, D, ze, H, hd, over=1., verge=.4, k=.32, lift=.3, T=.2, line=.13, slides=((), (), (), ()), seed=0, wall='plaster_white', oni=.85, lr=2.4, raf=.27, soffit_all=False, tint_wall=1., col_th=.3, gz=.25):
    """hip-and-gable: W, D half sizes at the eaves, hd depth of the hipped skirt"""
    with at(o, rz):
        for q in range(4):
            w, d = (W, D) if q % 2 == 0 else (D, W)
            with at((0, 0, 0), rz=90 * q), at((0, -d, 0)):
                s = Slope(w, D, ze, H, k, lift, lr, hip=hd if q % 2 else D, verge=(0, 0), seed=seed + q); s.hip = hd; m = hd + (.0 if q % 2 else .02); sl = s.snow(line, T, dmax=m, slides=slides[q], cs=2 if q else 3); s.tiles(m, sl, m_=8); s.soffit(min(over + .15, hd) if not soffit_all else hd); s.rafters(over + .1, raf); s.fascia(); s.col(hd, nx=8, nd=3, th=col_th); s.icicles(int(w * 1.3), .34, seed=q)
                if q % 2 == 0:
                    for sx in (-1, 1): hip_ridge(s, seed=seed + q * 2 + sx, sx=sx); c = s.pts(sx * np.array([w + .04, w - over * .5, w - over - .1]), np.array([-.04, over * .5, over + .1]), -SOF - .09); beam(c[0], c[1], .13, .17, tint=1.1, cap_mat='plaster_white', caps=(1, 0)); beam(c[1], c[2], .13, .17, tint=1.1, caps=(0, 0))
                    d1 = hd - .3; e = D - d1; a, b = H * (1 - k) / D + 2 * H * k * d1 / D ** 2, H * k / D ** 2; h2 = a * e + b * e * e; wt = W - hd + verge
                    with at((0, d1, 0)):
                        u = Slope(wt, e, ze + float(s.prof(d1)) + .08, h2, b * e * e / h2, .05, 1., seed=seed + 9 + q); u.snow(-.02, T * .95, seed=seed + 5 + q, bump=0, cs=1); u.soffit(e, .3); u.col(nx=4, nd=3, th=col_th)
                        for side in (-1, 1): gable_board(u, wt - .08, side, d0=.02, h=.2)
                        if q == 0:
                            for side in (-1, 1): gable_wall(u, wt - verge, side, .28, u.ze - gz, wall, None, tint_wall, posts=(0, .4, -.4), purlins=False); gegyo(side * (wt - .015), e, u.ze + u.H - .27, side, .58)
                        for side in (-1, 1): r = np.linspace(.0, e - .15, 3 if S.lod else 7); ridge(u.pts(side * (wt - .28), r, .04), .16, .13, ends=(1, 0), snow=.1, seed=seed + q + side, oni=.55, layers=2)
        x = np.linspace(-wt + .05, wt - .05, 3 if S.lod else 7); z = u.ze + u.H + .06 + .1 * np.clip(1 - (wt - np.abs(x)) / 1.2, 0, 1) ** 2; P = np.stack([x, 0 * x, z], 1); ridge(P, .3, .32, oni=oni, seed=seed, snow=.16); cslab(np.stack([P + A(0, -.15, .4), P + A(0, .15, .4)]), .7)


def shed_roof(o, rz, w, D, ze, H, over, T=.18, line=.12, slides=(), seed=0, lift=.05, k=.12, verge=(1, 1), brackets=(), hafu=True, raf=.3, top=True, ice=0, ice_skip=(), gutter=None, tile_n=14):
    """lower roof leaning on a wall (hisashi). o = middle of its eave line on the ground plane"""
    with at(o, rz):
        s = Slope(w, D, ze, H, k, lift, 1.2, verge=verge, seed=seed); sl = s.snow(line, T, slides=slides); s.tiles(D, sl, m_=tile_n); s.soffit(D); s.rafters(over + .06, raf); s.fascia(); s.col(nx=6, nd=2, th=.2); s.icicles(ice, .26, ice_skip, seed)
        if gutter: s.gutter(*gutter)
        if hafu: [gable_board(s, w - .07, sd, h=.15, t=.035) for sd, v in ((-1, verge[0]), (1, verge[1])) if v]
        if top: P = s.pts(np.linspace(-w + .1, w - .1, 4), D - .05, .0); S.lod or sweep('tile_roof', P + A(0, 0, .02), [(-.09, -.05), (.09, -.05), (.09, .1), (-.09, .1)], tint=.9); loaf(P + A(0, -.03, .04), .22, .2, seed=seed, over=.06, uneven=.12)
        for x in brackets:      # carrying arms from the wall
            zz = ze + float(s.prof(.32)) - SOF - .16; beam((x, over + .05, zz), (x, .16, zz), .09, .13, tint=1.1, ch=0, cap_mat='plaster_white', caps=(0, 1)); beam((x, over, zz - .5), (x, .42, zz - .04), .07, .08, tint=1., ch=0)      # no soft top edge: it would catch snow as a white hairline
        if brackets: zz = ze + float(s.prof(.32)) - SOF - .085; beam((-w + .06, .34, zz), (w - .06, .34, zz), .1, .11, tint=1.1, ch=0, sides='rbl', cap_mat='plaster_white')
        return s


def thatch_roof(o, rz, W, D, ze, H, hd, over=1.1, verge=.3, k=.12, th=.42, T=.3, seed=0, wall='plaster_ochre'):
    """kayabuki: thick thatch with rounded eaves, hipped below, small smoke gables above, straw ridge held by crossed timbers"""
    TH = (1.0, .95, .88)
    with at(o, rz):
        for q in range(4):
            w, d = (W, D) if q % 2 == 0 else (D, W); s = Slope(w, D, ze, H, k, .12, 2.2, hip=hd, verge=(0, 0), seed=seed + q); up = th * 1.32
            with at((0, 0, 0), rz=90 * q), at((0, -d, 0)):
                rows = [(over + .25, -up), (.5, -up), (.16, -up * 1.0), (.05, -up * .93), (.0, -up * .8), (-.015, -up * .55), (.0, -up * .28), (.05, -.05), (.14, 0), (.45, 0), (1.2, 0)] if not S.lod else [(over + .1, -up), (.05, -up), (0, -.05), (.4, 0)]
                n = max(4, round(2 * w / .3)) if not S.lod else 5; t = np.linspace(-1, 1, n + 1); G = []; run = 0; UV = []
                for i, (a, b) in enumerate(rows):
                    hw = np.minimum(s.half(max(a, 0)) + max(-a, 0), 99); x = t * hw; jit = (.018 * wob(x * 6, i * .5, seed + q) if 1 < i < 8 and not S.lod else 0) * (1 - np.abs(t) ** 8); p = s.pts(x, max(a, 0.), b); p[:, 1] = a + jit; G.append(p); run += 0 if not i else math.dist(rows[i], rows[i - 1]); UV.append(np.stack([x, np.full(n + 1, run)], -1))
                tn = np.array([np.multiply(TH, .62 if i < 3 else .8 + .08 * (i % 3)) for i in range(len(rows))]); grid('thatch', G, UV, sm=60, tint=np.repeat(tn[:, None], n + 1, 1))
                s.snow(.2, T, dmax=hd + (.02 if q % 2 == 0 else 0), bump=0, cs=2, lip=.09); s.col(hd, T=T, nx=6, nd=3, th=up)
                if not S.lod: # sheathing battens and poles under the eaves
                    for x in np.linspace(-w + .5, w - .5, max(3, round(2 * w / .62))): m = min(over + .1, w - abs(x)); a, b = s.pts(x, .2, -up - .03), s.pts(x, m, -up - .03); m > .5 and rod(a, b, .035, 'wood_dark', n=6, tint=1.3)
                if q % 2 == 0:
                    d1 = hd - .3; e = D - d1; a, b = H * (1 - k) / D + 2 * H * k * d1 / D ** 2, H * k / D ** 2; h2 = a * e + b * e * e; wt = W - hd + verge
                    with at((0, d1, 0)):
                        u = Slope(wt, e, ze + float(s.prof(d1)) + .1, h2, b * e * e / h2, .06, 1., seed=seed + 9 + q); u.snow(-.02, T, seed=seed + 5 + q, bump=0, cs=1, lip=.08); u.col(T=T, nx=4, nd=3, th=up)
                        for side in (-1, 1):   # thick verge
                            r = np.linspace(-.05, e, 3 if S.lod else 8); top = u.pts(np.full(len(r), side * (wt - .03)), r, .02); lo = top - Z * up * .8; inn = A(side * -(verge + .1), 0, 0); grid('thatch', np.stack([lo + inn, lo - A(side * .06, 0, 0), lo * .5 + top * .5 + A(side * .03, 0, 0), top]), flip=side < 0, sm=60, tint=.85)
                        if q == 0:
                            for side in (-1, 1): gable_wall(u, wt - verge - .06, side, .1, u.ze - .5, wall, None, .9, posts=(0, .5, -.5), purlins=False); S.lod or [box(*sorted((side * (wt - verge - .02), side * (wt - verge + .02))), e - .34 + .11 * i, e - .3 + .11 * i, u.ze + .25, u.ze + u.H - 1.05 + .02 * (3 - abs(i - 3)), tint=.8, ch=0) for i in range(7)]
        x = np.linspace(-wt - .06, wt + .06, 3 if S.lod else 7); z = ze + s.H + .1 + .08 * np.abs(x / wt) ** 3; P = np.stack([x, 0 * x, z], 1); sweep('thatch', P, [(.42 * math.cos(q) , .34 * math.sin(q) - .14) for q in np.linspace(-.2, math.pi + .2, 7)], sm=60, tint=.9); loaf(P + A(0, 0, .16), .5, .2, seed=seed, over=.06, step=.4); cslab(np.stack([P + A(0, -.3, .3), P + A(0, .3, .3)]), .8)
        for i in range(5):     # umanori: crossed timbers astride the ridge
            x = -wt + .4 + (2 * wt - .8) * i / 4; zz = ze + s.H
            for sg in (-1, 1): beam((x + .05 * sg, sg * .95, zz - .62), (x + .05 * sg, -sg * .28, zz + .66), .1, .11, tint=1.2, ch=.015)
