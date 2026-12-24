"""Snow on the rocks: a thick layer on what the sky sees, rounded lip, broken edge; and the mesh helpers it needs."""
import numpy as np, openvdb
from mathutils.kdtree import KDTree
from rocks_sdf import *


def snow_field(v, thick, seed, minslope=.45, ragged=.5, bare=None):
    """a layer over the smoothed top surface, thinning out with the slope, then rounded in 3D and swollen a little so that it ends in a soft overhanging lip. ragged: how much the edge is eaten; bare(X, Y, zs) = factor 0..1"""
    soft = max(thick * .30, v.h); B = 1.5 * thick + 4 * v.h; base = v.blur(np.clip(v.d, -2 * B, 2 * B), soft); inside = base < 0; hit = inside.any(2); k = v.n[2] - 1 - inside[:, :, ::-1].argmax(2); k = np.clip(k, 0, v.n[2] - 2); a, b = (np.take_along_axis(base, q[:, :, None], 2)[:, :, 0] for q in (k, k + 1))
    zs = np.where(hit, v.lo[2] + (k + np.clip(a / (a - b - 1e-6), 0, 1)) * v.h, v.lo[2] - 1).astype(F4); gx, gy = np.gradient(zs, v.h); nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); T = smooth01(minslope, minslope + .25, nz) * hit * (zs > .12 * v.kk); f2 = lambda q, r: v.blur(v.blur(q[:, :, None].astype(F4), r), r)[:, :, 0]; T = f2(T, thick * .22)
    n1, n2, n3 = (v.noise(f / max(thick * 2.2, .5), seed + 70 + i)[:, :, 0] for i, f in enumerate((.55, 1.6, 3.4))); T = T - ragged * (.16 * np.maximum(n2, 0) + .12 * np.maximum(n3, 0) + .20 * np.maximum(n1 - .4, 0)) * (1.15 - T)
    if bare: X, Y = np.meshgrid(v.ax[0], v.ax[1], indexing='ij'); T = T * bare(X, Y, zs)
    m = .42 + .58 * smooth01(.1, .55 * v.kk, zs)                                                    # thinner on the small blocks at the foot, or it would swallow them
    top = zs + m * thick * np.clip(T, 0, 1) * (.72 + n1 * .16 + n2 * .08)
    s = np.maximum(np.maximum(v.z - top[:, :, None], (zs - .75 * m * thick)[:, :, None] - v.z), ((.50 - T) * thick * 1.3)[:, :, None]); s = v.blur(v.blur(np.clip(s, -B, B), thick * .22), thick * .22) - .26 * thick; return np.maximum(s, v.zmin - v.z).astype(F4)


def drop_small(P, T, area):
    """removes little crumbs of snow and plates stuck on a wall"""
    lab = np.arange(len(P)); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
    for _ in range(600):
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); new = lab.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); new = new[new]
        if (new == lab).all(): break
        lab = new
    n, ar = fnormals(P, T); l = lab[T[:, 0]]; m = len(P); a = np.bincount(l, ar, minlength=m); up = np.bincount(l, ar * np.clip(n[:, 2], 0, 1), minlength=m); z0, z1 = np.full(m, 9e9), np.full(m, -9e9); np.minimum.at(z0, lab, P[:, 2]); np.maximum.at(z1, lab, P[:, 2])
    ok = (a[l] > area) & (up[l] > .16 * (z1 - z0)[l] ** 2); return T[ok], P[np.unique(T[~ok])]


def nearest(A, Q):
    if not len(A): return np.full(len(Q), 9e9)
    t = KDTree(len(A)); [t.insert(c, i) for i, c in enumerate(A.tolist())]; t.balance(); return np.array([t.find(q)[2] for q in Q.tolist()])


def compact(P, T): k, inv = np.unique(T, return_inverse=True); return P[k], inv.reshape(-1, 3)


def grid_mesh(v, d):
    """surface of any field on the grid of v (all pieces kept)"""
    d = d.copy(); B = 3 * v.h
    for ax in range(3):
        for e in (0, -1): ix = [slice(None)] * 3; ix[ax] = e; d[tuple(ix)] = np.maximum(d[tuple(ix)], v.h)
    g = openvdb.FloatGrid(B); g.copyFromArray(np.clip(d, -B, B).astype(F4), tolerance=0); p, t, q = g.convertToPolygons(isovalue=0, adaptivity=0)
    if q.ndim != 2 or q.shape[1] != 4: t, q = q, t
    p = p.astype(float) * v.h + v.lo; q = q.astype(np.int64); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); a, b, c = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]
    return p, (T[:, ::-1] if (a * np.cross(b, c)).sum() < 0 else T)


def shade_snow(P, n, v, solid, k):
    o = np.clip(.5 - solid / v.h, 0, 1).astype(F4); A = 0
    for r in (.12, .4): r = max(r * k ** .5, v.h * 1.5); A = A + np.clip((v.sample(v.blur(v.blur(o, r * .6), r * .6), P + n * v.h) - .5) / .45, 0, 1) * .5
    d = np.clip(.75 * A + .30 * np.clip(-n[:, 2] + .1, 0, 1), 0, .8); return np.stack([1 - .72 * d, 1 - .58 * d, 1 - .42 * d], 1)
