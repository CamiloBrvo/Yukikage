"""How rock is built, on top of rocks_sdf.py: an envelope is cut by three families of parallel joints into blocks, whole blocks are kept or lost
(steps, ledges, overhangs with parallel faces), basalt grows as columns, granite as rounded core stones. Blender space, Z up, front -Y."""
import math
import numpy as np
from rocks_sdf import *


def unit(n): n = np.array(n, float); return n / np.linalg.norm(n)


def rotm(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def chunks(fn, P, n=400000):
    """runs fn on slices of the points and joins the tuples it returns"""
    out = [fn(P[a:a + n]) for a in range(0, len(P), n)]; return tuple(np.concatenate(q) for q in zip(*out)) if isinstance(out[0], tuple) else np.concatenate(out)


def fbm(P, f, seed, n=4, g=.55): return sum(g ** i * pnoise(P, np.asarray(f, float) * 2.03 ** i, seed + 11 * i) for i in range(n)) / sum(g ** (2 * i) for i in range(n)) ** .5


# ------------------------------------------------------------------ joints
class Joints:
    """three families of planes. sets: [(normal, mean spacing, irregularity 0..1)] ; the last one is the bedding. warp = how far the planes wander"""
    def __init__(s, sets, lo, hi, seed, warp=.05, wfreq=.35):
        s.N = np.array([unit(a[0]) for a in sets]); s.Ni = np.linalg.inv(s.N); s.seed, s.warp, s.wf, s.b = seed, warp, wfreq, []; r = np.random.default_rng(seed); c = np.array([[(lo, hi)[i >> k & 1][k] for k in range(3)] for i in range(8)], float)
        for n, sp, irr in sets:
            q = c @ unit(n); w = []; t = q.min() - sp * r.uniform(1., 2.)
            while t < q.max() + 2 * sp: w.append(t); t += sp * max(.3, 1 + irr * r.normal())
            s.b.append(np.array(w))
        s.n = [len(b) - 1 for b in s.b]; s.mid = [(b[1:] + b[:-1]) / 2 for b in s.b]; s.half = [(b[1:] - b[:-1]) / 2 for b in s.b]
    def coords(s, P):
        q = P @ s.N.T.astype(F4)
        if s.warp: q = q + np.stack([s.warp * pnoise(P, s.wf, s.seed + 40 + k) for k in range(3)], -1)
        return q.astype(F4)
    def cells(s, q): return [np.clip(np.searchsorted(s.b[k], q[:, k]) - 1, 0, s.n[k] - 1) for k in range(3)]
    def centres(s): g = np.meshgrid(*s.mid, indexing='ij'); return (np.stack([a.ravel() for a in g], -1) @ s.Ni.T)
    def carve(s, env, amp=.3, layer=0., lfreq=None, lonely=2, floating=False):
        """keeps the blocks whose centre is inside the envelope. layer: how far each bed stands out or is eaten back (m). lonely: blocks with fewer neighbours fall down"""
        c = s.centres(); e = env(c); rng = np.random.default_rng(s.seed + 7); h = rng.random(s.n)
        rec = rng.uniform(-1, 1, s.n[2]); rec = np.where(rng.random(s.n[2]) < .3, np.sign(rec) * 1., rec * .7)
        k = (e.reshape(s.n) + amp * (h * 2 - 1) + layer * rec[None, None]) < 0
        for _ in range(3):
            p = np.pad(k, 1, mode='edge').astype(int); nb = sum(np.roll(p, d, a) for a in range(3) for d in (-1, 1))[1:-1, 1:-1, 1:-1]; under = floating | (p[1:-1, 1:-1, :-2] > 0) | (c[:, 2].reshape(s.n) < 1.6); k = (k & (nb >= lonely) & (under | (nb >= 4))) | (nb >= 5)
        s.keep = k; return s
    def field(s, P, r0=.05, gap=.0, jit=.04, tilt=.03):
        """distance to the kept blocks, id of the nearest one"""
        K = np.pad(s.keep, 2, mode='edge'); H = [np.pad(h, 2, mode='edge') for h in s.half]; M = [np.concatenate([[m[0] - 1e3, m[0] - 1e3], m, [m[-1] + 1e3, m[-1] + 1e3]]) for m in s.mid]
        def f(P):
            q = s.coords(P); r = (r0 * np.clip(1 + .7 * pnoise(P, .9 / max(.3, r0 * 10), s.seed + 60), .35, 2.4)).astype(F4); I = [i + 2 for i in s.cells(q)]; best = np.full(len(P), 9., F4); bid = np.zeros(len(P), np.int64)
            for o in range(27):
                J = [I[0] + o % 3 - 1, I[1] + o // 3 % 3 - 1, I[2] + o // 9 - 1]; k = K[J[0], J[1], J[2]]; w = np.nonzero(k)[0]
                if not len(w): continue
                J = [j[w] for j in J]; idn = ihash(J[0], J[1], J[2], s.seed); rel = [q[w, a] - M[a][J[a]].astype(F4) for a in range(3)]; Q = []
                for a in range(3):
                    x = rel[a] + tilt * 2 * ((hash01(idn, 40 + a) - .5) * rel[(a + 1) % 3] + (hash01(idn, 43 + a) - .5) * rel[(a + 2) % 3]); hi, lo = [], []
                    for sg, out in ((1, hi), (-1, lo)):
                        j = [*J]; j[a] = J[a] + sg; nb = K[j[0], j[1], j[2]]; ext = np.where(nb, .85 * H[a][j[a]], -gap - jit * 2 * (hash01(idn, 50 + a * 2 + sg) - .3)); out.append(H[a][J[a]] + ext)
                    Q.append(np.maximum(x - hi[0], -x - lo[0]).astype(F4))
                rw = r[w]; Q = np.stack(Q, -1) + rw[:, None]; d = np.sqrt((np.maximum(Q, 0) ** 2).sum(-1)) - rw + np.minimum(Q.max(-1), 0); b = d < best[w]; best[w[b]] = d[b]; bid[w[b]] = idn[b]
            return best, bid
        return chunks(f, P, 300000)
    def seams(s, P, width, share=.7):
        """0..1 near the joints (own cell), id of the cell, bedding coordinate"""
        def f(P):
            q = s.coords(P); I = s.cells(q); e = np.zeros(len(P), F4)
            for a in range(3):
                x = q[:, a] - s.mid[a][I[a]]; g = s.half[a][I[a]] - np.abs(x); side = I[a] + (x > 0); w = width * (.5 + hash01(side * 131 + I[(a + 1) % 3] * 17 + I[(a + 2) % 3], s.seed + a)); on = hash01(side * 57 + I[(a + 1) % 3] * 7 + I[(a + 2) % 3] * 3, s.seed + 9 + a) < share; e = np.maximum(e, np.clip(1 - g / w, 0, 1) * on)
            return e.astype(F4), ihash(I[0], I[1], I[2], s.seed), q[:, 2]
        return chunks(f, P)


def rough_cells(J, P, off, seed, share=.6):
    """second scale: small blocks of the same families, each a little further in; faces stay parallel. returns depth, id"""
    e, i, _ = J.seams(P, .01, 0); h = hash01(i, seed); return off * np.clip((h - (1 - share)) / share, 0, 1).astype(F4), i


# ------------------------------------------------------------------ shapes as functions of points
def rounded(P, planes, r, p=3.):
    """convex body from planes [(n, d)] with edges rounded over r metres: core stones"""
    s = 0
    for n, d in planes: s = s + np.maximum(P @ np.asarray(n, F4) - d + r, 0) ** p
    m = np.max(np.stack([P @ np.asarray(n, F4) - d for n, d in planes], 0), 0); return np.where(s > 0, s ** (1 / p) - r, m).astype(F4)


def stone(size, r, ncut=8, jit=.12, depth=(.74, .95), rot=(0, 0, 0), at=(0, 0, 0)):
    """planes of a leaning box with corners taken off"""
    h = np.array(size) / 2; pl = []
    for ax in range(3):
        for sg in (-1, 1): n = np.zeros(3); n[ax] = sg; n = unit(n + r.uniform(-jit, jit, 3)); pl.append((n, h[ax] * r.uniform(.92, 1.)))
    for _ in range(ncut):
        while True:
            sg = r.integers(-1, 2, 3)
            if abs(sg).sum() >= 2: break
        w = sg * h * r.uniform(.6, 1.4, 3); n = unit(w / (h * h)); pl.append((n, np.sqrt(((n * h) ** 2).sum()) * r.uniform(*depth) * (1.18 if abs(sg).sum() == 3 else 1.12)))
    M = rotm(*rot); c = np.array(at, float); return [(M @ n, d + (M @ n) @ c) for n, d in pl]


def boxf(P, c, h, r=.0):
    q = np.abs(P - np.array(c, F4)) - np.array(h, F4) + r; return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r


def capsule(P, a, b, ra, rb):
    a, b = np.array(a, F4), np.array(b, F4); t = np.clip(((P - a) @ (b - a)) / max(1e-9, ((b - a) ** 2).sum()), 0, 1); return np.linalg.norm(P - a - t[:, None] * (b - a), axis=1) - (ra + (rb - ra) * t)


def fill(v, env, band=.9):
    """coarse pass: where is the envelope near? returns indices and points of the voxels within `band` of its surface; the rest is set to solid or empty"""
    s = 4; ax = [a[::s] for a in v.ax]; g = np.stack([q.ravel() for q in np.meshgrid(*ax, indexing='ij')], -1).astype(F4); e = chunks(env, g).reshape([len(a) for a in ax]); full = np.repeat(np.repeat(np.repeat(e, s, 0), s, 1), s, 2)[:v.n[0], :v.n[1], :v.n[2]]
    v.d = np.clip(full, -1, 1).astype(F4); idx = np.nonzero(np.abs(full) < band + 2 * s * v.h); return idx, np.stack([v.ax[k][idx[k]] for k in range(3)], -1)


def put(v, d, at=None, r=0.):
    """union of a function of points into the volume, evaluated only inside the box at = (centre, half size)"""
    sl = v.sub(*at) if at else (slice(None),) * 3; g = np.meshgrid(*[v.ax[k][sl[k]] for k in range(3)], indexing='ij'); P = np.stack([a.ravel() for a in g], -1); f = chunks(d, P).reshape(g[0].shape).astype(F4); v.d[sl] = smin(v.d[sl], f, r) if r else np.minimum(v.d[sl], f)


def columns(v, r, W, y0, y1, pitch, top, lean=(0, 0), seg=.8, gap=-.006, cham=.035, jit=.18, z0=-1.2, bow=None):
    """basalt: a jittered hexagonal grid seen from above; every cell is a prism that ends in a slanted break. top(x, y) = height there, None = column missing. returns [(x, y, top)]"""
    P = []; j = 0; y = y0 - pitch
    while y < y1 + pitch * 2:
        x = -W / 2 - pitch * (1.5 + .5 * (j % 2))
        while x < W / 2 + pitch * 1.6: P.append((x + r.uniform(-jit, jit) * pitch, y + r.uniform(-jit, jit) * pitch)); x += pitch
        y += pitch * .866; j += 1
    P = np.array(P); out = []; lx, ly = lean
    for i, c in enumerate(P):
        if not (-W / 2 < c[0] < W / 2 and y0 <= c[1] <= y1): continue
        t = top(*c)
        if t is None: continue
        d = P - c; L = np.linalg.norm(d, axis=1); nb = np.nonzero((L > 1e-6) & (L < pitch * 1.75))[0]; ax = unit((lx, ly, 1)); pl = []
        for k in nb: n = np.array([*(d[k] / L[k]), 0.]); n = n - ax * (n @ ax); n = n / np.linalg.norm(n); pl.append((n, n @ np.array([*c, 0.]) + L[k] / 2 - gap))
        cut = unit((r.normal() * .22, r.normal() * .22 - .05, 1)); tp = np.array([c[0] + lx * t, c[1] + ly * t, t]); pl.append((cut, cut @ tp))
        if r.random() < .55: a = r.uniform(0, 6.28); n = unit((math.cos(a), math.sin(a), r.uniform(.5, 1.1))); pl.append((n, n @ tp + pitch * r.uniform(.16, .34)))
        mid = np.array([c[0] + lx * t / 2, c[1] + ly * t / 2, (t + z0) / 2]); rad = np.array([pitch * .75 + abs(lx) * (t - z0) / 2, pitch * .75 + abs(ly) * (t - z0) / 2, (t - z0) / 2 + .5]); v.add(v.poly(pl, cham, .010, 300 + i, mid, rad, rfreq=1.2)); out.append((c[0], c[1], t))
    v.axis = unit((lx, ly, 1)); v.cols = P; return out


def column_id(v, P, lean):
    """nearest column of every point"""
    q = np.stack([P[:, 0] - lean[0] * P[:, 2], P[:, 1] - lean[1] * P[:, 2]], -1); C = v.cols
    def f(q): d = ((q[:, None] - C[None]) ** 2).sum(-1); o = np.argpartition(d, 1, 1)[:, :2]; a, b = np.take_along_axis(d, o, 1).T; return np.where(a < b, o[:, 0], o[:, 1])
    return np.concatenate([f(q[a:a + 60000]) for a in range(0, len(q), 60000)])
