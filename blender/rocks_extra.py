"""What hangs on or lies against the finished rocks: icicles under ledges and snow lips, collar of ice at the waterline. Each returns [(P, T, N corner, uv corner, colour corner, material)] for one LOD."""
import math, numpy as np
from rocks_sdf import *; from rocks_snow import *


def spots(v, solid, r, n, space, free=.7, front=.8, zmin=1.2, area=None):
    """places under an overhang: rock or snow above, air below and in front. clusters, never one by one"""
    o = solid < 0; d = max(1, int(free / v.h)); f = max(1, int(front / v.h)); ok = np.zeros_like(o); ok[:, :, 1:] = o[:, :, 1:] & ~o[:, :, :-1]
    for i in range(1, d + 1): q = np.ones_like(o); q[:, :, i + 1:] = ~o[:, :, :-i - 1]; q[:, :, :i + 1] = False; ok &= q
    below = np.zeros_like(o); below[:, :, 1:] = o[:, :, :-1]
    for i in range(1, f + 1): q = np.zeros_like(o); q[:, i:] = below[:, :-i]; q[:, i:, 2:] |= o[:, :-i, :-2]; ok &= ~q
    I = np.argwhere(ok); P = v.lo + I * v.h; m = P[:, 2] > zmin; m &= area(P) if area else True; I, P = I[m], P[m]; out = []
    if not len(P): return out
    while len(out) < n and r.random() > .002:
        c = P[r.integers(len(P))]; w = r.uniform(.5, 1.5) * space * 7; near = np.nonzero(np.linalg.norm(P - c, axis=1) < w)[0]; big = r.uniform(.4, 1.)
        for j in r.permutation(near)[:60]:
            if len(out) >= n or r.random() < .12: break
            if any(np.hypot(*(P[j] - q[0])[:2]) < space * .62 and abs(P[j][2] - q[0][2]) < 1. for q in out): continue
            col = o[I[j][0], I[j][1], :I[j][2]]; room = (I[j][2] - (np.nonzero(col)[0].max() if col.any() else 0)) * v.h; e = 1 - np.linalg.norm(P[j] - c) / w; out.append((P[j], min(room * .8, (.25 + 1.5 * r.random() ** 2.2 * big + .5 * e) * space * 6)))
    return out


def icicles(n, space=.17, thick=1., **kw):
    """n thin cones with a swollen root; LOD1 keeps the longest third, LOD2 none"""
    def f(v, solid, seed, lod, k):
        if lod > 1: return []
        if not hasattr(v, 'hang'): v.hang = sorted(spots(v, solid, np.random.default_rng(seed + 500), n, space, **kw), key=lambda q: -q[1])
        H = v.hang if not lod else v.hang[:len(v.hang) // 3]; r = np.random.default_rng(seed + 501); s = 5 if not lod else 3; P, T, C = [], [], []
        for p, L in H:
            a0 = r.uniform(0, 6.28); w = r.uniform(.8, 1.2) * thick * (.018 + .036 * L ** .75) * (1.25 if lod else 1); b = r.uniform(-.03, .03, 2) * L; rings = ((.09, 1.35), (-.05, 1.), (-.42 * L, .62)) if not lod else ((.09, 1.2),); i0 = len(P)
            for z, q in rings:
                for i in range(s): a = a0 + 6.2832 * i / s; t = max(0, -z / L); P.append(p + [math.cos(a) * w * q + b[0] * t, math.sin(a) * w * q + b[1] * t, z]); C.append(.90 + .1 * t)
            tip = len(P); P.append(p + [b[0], b[1], -L]); C.append(1.)
            for g in range(len(rings) - 1):
                for i in range(s): A, B = i0 + g * s + i, i0 + g * s + (i + 1) % s; T += [(A, A + s, B + s), (A, B + s, B)]
            g = i0 + (len(rings) - 1) * s; T += [(g + i, tip, g + (i + 1) % s) for i in range(s)]
        if not P: return []
        P, T, C = np.array(P), np.array(T), np.array(C); c = np.array([.95, .985, 1.]) * C[:, None]; return [(P, T, smooth_normals(P, T, 100), P[T][:, :, [0, 2]] / 2, c[T].reshape(-1, 3), 'ice')]
    return f


def collar(z=.30, w=.20, thick=.06, tris=(420, 120)):
    """plate of ice frozen to the stone at the waterline, scalloped edge"""
    def f(v, solid, seed, lod, k):
        if lod > 1: return []
        X, Y = np.meshgrid(v.ax[0], v.ax[1], indexing='ij'); Q = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size, F4)], 1); e = (w * (1 + .45 * pnoise(Q, 1.6, seed) + .2 * pnoise(Q, 4.5, seed + 1))).reshape(X.shape)[:, :, None]; k0 = int((z - v.lo[2]) / v.h); g = v.blur(np.clip(v.d, -.5, 1.), .03)[:, :, k0:k0 + 1]
        a = g - e; b = np.abs(v.z - z) - thick * .5; d = np.maximum(a + thick * .5, 0) ** 2 + np.maximum(b + thick * .3, 0) ** 2; d = np.sqrt(d) - thick * .5 + np.minimum(np.maximum(a, b), 0); d = np.maximum(d, -g - .10); p, t = grid_mesh(v, np.broadcast_to(d, v.n).astype(F4)); p, t = decimate(p, t, tris[lod], eps=.003); n = vnormals(p, t); c = np.clip(.72 + .3 * n[:, 2:], .4, 1) * [.84, .93, .98]
        return [(p, t, smooth_normals(p, t, 70), p[t][:, :, :2] / 2, c[t].reshape(-1, 3), 'ice')]
    return f
