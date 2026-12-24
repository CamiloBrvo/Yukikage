"""Additions to props_kit.py for the things the hero takes, cuts, breaks and eats: moving parts as nodes, grips, shape keys, shards, splinters, slanted cuts, folded cloth, thin two-sided sheets.
Space: Blender, z up, front = -y. A held thing has its grip at the origin and its body along +z (= +Y in glTF, as the katana node); -y is the side of the fingers (= +Z, the cutting edge)."""
import math
import numpy as np
import props_kit as K
from props_kit import *

TAU = 2 * math.pi; WD, WL, IRON, GOLD, RED, BLUE = 'wood_dark', 'wood_light', 'metal_dark', 'metal_gold', 'fabric_red', 'fabric_indigo'
PAPER = (1.12, 1.07, .95); BLACK = (.05, .043, .045); VERMILION = (.80, .085, .045); CREAM = (1.02, .95, .82)


class P_:      # what one asset collects beside the kit's own state
    parts = []; anchors = []; shapes = []; extras = {}; cur = None; links = []


def begin(lod, seed): K.begin(lod, seed); S.damp = 0.; P_.parts, P_.anchors, P_.shapes, P_.extras, P_.cur, P_.links = [], [], [], {}, None, []


class part:
    """geometry written in the asset's own space that becomes a child node called `name`. o = its pivot (None: the centre of its box). alone: never shaded by, nor shading, the rest (one state among several, or a loose piece)"""
    def __init__(s, name, o=None, alone=False, **extras): s.name, s.o, s.alone, s.extras = name, o, alone, extras
    def __enter__(s): s.keep = S.ops; S.ops = []; s.up, P_.cur = P_.cur, s.name; s.p = None if s.o is None else world(s.o)
    def __exit__(s, *a):
        ops, S.ops = S.ops, s.keep; P_.cur = s.up
        if not ops: return
        if s.p is None: q = np.concatenate([o[1].reshape(-1, 3) for o in ops]); s.p = (q.min(0) + q.max(0)) / 2
        P_.parts.append(dict(name=s.name, o=np.array(s.p), alone=s.alone, ops=ops, extras=s.extras))


def mark(name, p=(0, 0, 0), y=(0, 0, 1), z=(0, -1, 0), **x):
    """empty node. y, z: directions of its +Y and +Z as glTF sees them"""
    if S.lod: return
    M = S.xf[-1][:3, :3]; y, z = unit(M @ A(*y)), unit(M @ A(*z)); P_.anchors.append(dict(name=name, p=world(p), y=y, z=z, part=P_.cur, extras=x))
def grip(p=(0, 0, 0), y=(0, 0, 1), z=(0, -1, 0), left=False): mark('anchor_grip_L' if left else 'anchor_grip', p, y, z)
def palm(p, left=False): grip(p, (1, 0, 0) if left else (-1, 0, 0), (0, -1, 0), left)      # open hand under a bowl
def about(**x): P_.extras.update(x)
def shape(name, f): P_.shapes.append((P_.cur, name, f))      # shape key of the part being built: f(points) -> points

def link(name, asset, **extras): S.lod or P_.links.append(dict(name=name, asset=asset, m=S.xf[-1].copy(), extras=extras))      # child node here that shows the mesh of another prop ('' = of a part of this one: '.part'), bytes paid once


# ------------------------------------------------------------------------------------------------ sheets and cloth
def both(mat, V, T, tint=1., tint2=None, gap=.0006, UV=None, sm=80, ao=.6):
    """thin sheet seen from both sides"""
    V = np.asarray(V, float); T = np.asarray(T, int); n = np.zeros_like(V); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for i in range(3): np.add.at(n, T[:, i], g)
    n = unit(n) * gap; add(mat, V + n, T, UV, sm=sm, tint=tint, ao=ao); add(mat, V - n, T[:, ::-1], None if UV is None else np.asarray(UV)[:, ::-1], sm=sm, tint=tint if tint2 is None else tint2, ao=ao)


def sheet(mat, P, tint=1., tint2=None, gap=.0006, uv=None, ao=.6, sm=80):
    """grid of points (rows, cols, 3) as a two-sided sheet; tint may be (rows, cols, 3)"""
    P = np.asarray(P, float); n = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))) * gap; grid(mat, P + n, uv, tint=tint, ao=ao, sm=sm); grid(mat, P - n, uv, flip=True, tint=tint if tint2 is None else tint2, ao=ao, sm=sm)


def fold(w, d, h, mat, tint, o=(0, 0, 0), rz=0, n=3, seed=0, soft=.35, lining=None):
    """folded cloth: n thicknesses lying on each other, round folds to the front, loose edges behind"""
    g = rnd('fold', seed, w, d); t = h / n
    with at(o, rz=rz):
        for i in range(n):
            q = np.linspace(-1, 1, 3 if S.lod else 7); dx, dy = (g.random(2) - .5) * .025 * (i > 0); zz = t * (i + .5); a = np.linspace(-math.pi / 2, math.pi / 2, 3 if S.lod else 5); hh = t * .52
            sec = [(-d / 2 + dy - hh * soft * 2 * math.cos(b), -hh * math.sin(b)) for b in a] + [(d / 2 + dy - .006 * i, -hh * .92), (d / 2 + dy - .006 * i, hh * .92)]
            P = np.array([[(x * w / 2 * (1 - .012 * i) + dx + .004 * math.sin(3 * j + i), y + .006 * math.sin(x * 5 + i * 2 + seed), zz + z * (1 - .25 * abs(x) ** 6) + .10 * t * math.sin(x * 4.2 + i + y * 9)) for j, (y, z) in enumerate(sec)] for x in q]); m = len(sec); tt = np.multiply(tint, 1 + (g.random() - .5) * .14)
            grid(mat, P, np.stack(np.meshgrid(q * w / 2, np.arange(m + 1) * .05, indexing='ij'), -1), wrap=True, tint=tt, sm=55)
            for e, f in ((0, -1), (-1, 1)): T = np.array([(0, j, j + 1) for j in range(1, m - 1)])[:, ::f]; add(mat, P[e], T, sm=0, tint=np.multiply(tt, .8 if lining is None else lining))


# ------------------------------------------------------------------------------------------------ cuts and breaks
def slant(r, z0, k0, z1, k1, mat, tint=1., cap0=None, cap1=None, n=12, o=(0, 0, 0), rows=2, sm=60, uvl=None, hollow=0.):
    """round piece between two slanted planes z = z0 + k0 x and z = z1 + k1 x; cap = (material, tint). r: number or f(z). hollow: share of the radius that is a dark hole on the caps"""
    n = max(6, n // 2) if S.lod else n; a = np.arange(n) / n * TAU; R = r if callable(r) else (lambda z: r); P = []
    for q in np.linspace(0, 1, rows): zc = z0 + (z1 - z0) * q; rr = R(zc); P.append([(rr * math.cos(b), rr * math.sin(b), zc + (k0 + (k1 - k0) * q) * rr * math.cos(b)) for b in a])
    P = np.array(P) + A(*o); uv = np.stack(np.meshgrid(P[:, :, 2].mean(1) if uvl is None else np.linspace(0, uvl, rows), np.r_[a, TAU] * R(z0), indexing='ij'), -1); tn = np.asarray(tint, float); grid(mat, P, uv, wrap=True, tint=tn, sm=sm)
    for c, e, zc, f in ((cap0, 0, z0, -1), (cap1, -1, z1, 1)):
        if c is None: continue
        ctr = A(o[0], o[1], o[2] + zc); m, t = c; ring_ = P[e]
        if hollow: i_ = ctr + (ring_ - ctr) * hollow; grid(m, np.stack([ring_, i_])[::f], wrap=True, sm=0, tint=t); d = i_ - A(0, 0, f * R(zc) * 1.4); grid(m, np.stack([i_, d])[::f], wrap=True, sm=60, tint=np.array([np.multiply(t, .5), np.multiply(t, .08)])[::f][:, None] * np.ones((2, n, 1))); T = np.array([(i, (i + 1) % n, n) for i in range(n)])[:, ::f]; add(m, np.r_[d, d.mean(0)[None]], T, sm=0, tint=np.multiply(t, .08))
        else: T = np.array([(i, (i + 1) % n, n) for i in range(n)])[:, ::f]; add(m, np.r_[ring_, ctr[None]], T, sm=0, tint=t)


def cell(sites, i, lo, hi, period=0.):
    """convex Voronoi cell of site i in the rectangle lo..hi of a plane (first axis periodic when period > 0)"""
    c = A(*sites[i]); P = [A(lo[0] - period, lo[1]), A(hi[0] + period, lo[1]), A(hi[0] + period, hi[1]), A(lo[0] - period, hi[1])]
    for j, s in enumerate(sites):
        for sh in ((-period, 0, period) if period else (0,)):
            q = A(s[0] + sh, s[1])
            if j == i and sh == 0: continue
            n = q - c; m = (q + c) / 2; out = []
            for a, b in zip(P, P[1:] + P[:1]):
                da, db = (a - m) @ n, (b - m) @ n
                if da <= 0: out.append(a)
                if da * db < 0: out.append(a + (b - a) * da / (da - db))
            P = out
    return np.array(P)


def shard(poly, f, th, mats, e=.05, rim=None, rough=0., seed=0, sm=60):
    """piece of a shell: a convex polygon of the parameter plane, f(uv (n,2), depth) -> points, thickness th. mats = ((outside, tint), (inside, tint)), rim = (material, tint). Counter-clockwise seen from outside"""
    q = np.asarray(poly, float); keep = np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-4; q = q[keep]; ar = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); q = q if ar > 0 else q[::-1]
    e = e * 2.2 if S.lod else e; o = []
    for a, b in zip(q, np.roll(q, -1, 0)):      # broken edges are not straight; two neighbours draw the same break: the seed is the place of the edge
        l = np.linalg.norm(b - a); k = max(1, round(l / e + 1e-4)); E = f(np.array([a, b, (a + b) / 2]), 0.); back = tuple(np.round(E[0], 3)) > tuple(np.round(E[1], 3)); s, t = (b, a) if back else (a, b); d = unit(t - s); m = A(d[1], -d[0]); g = rnd('edge', *[int(v) for v in np.round(E[2] * 500)]); w = [s + (t - s) * j / k + m * (g.random() - .5) * 2 * rough for j in range(1, k)]; o += [a, *(w[::-1] if back else w)]
    q = np.array(o); from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector
    lo, hi = q.min(0), q.max(0); P = np.array([(x + (r % 2) * e / 2, y) for r, y in enumerate(np.arange(lo[1] + e / 3, hi[1], e * .87)) for x in np.arange(lo[0] - e / 2, hi[0], e)]).reshape(-1, 2); a, b = q, np.roll(q, -1, 0)
    c = ((a[:, 1] > P[:, None, 1]) != (b[:, 1] > P[:, None, 1])); xx = a[:, 0] + (P[:, None, 1] - a[:, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]); inside = np.sum(c & (P[:, None, 0] < xx), 1) % 2 == 1; far = np.min(np.linalg.norm(P[:, None] - q, axis=-1), axis=1) > e * .55; P = P[inside & far]
    v, _, F, *_ = delaunay_2d_cdt([Vector(x) for x in np.r_[q, P].tolist()], [], [list(range(len(q)))], 1, 1e-6); uv = np.array([x[:] for x in v]); T = np.array([x[:] for x in F]); X = uv[T]; g = (X[:, 1, 0] - X[:, 0, 0]) * (X[:, 2, 1] - X[:, 0, 1]) - (X[:, 1, 1] - X[:, 0, 1]) * (X[:, 2, 0] - X[:, 0, 0]); T[g < 0] = T[g < 0][:, ::-1]; T = T[np.abs(g) > 1e-9]; O, I = f(uv, 0.), f(uv, th)
    tn = lambda t: t(uv) if callable(t) else t
    h = 1e-4; du, dv = (f(uv + A(h, 0), 0.) - f(uv - A(h, 0), 0.)), (f(uv + A(0, h), 0.) - f(uv - A(0, h), 0.)); N = unit(np.cross(du, dv))
    add(mats[0][0], O, T, uv[T], N[T], tint=tn(mats[0][1])); add(mats[1][0], I, T[:, ::-1], uv[T[:, ::-1]], -N[T[:, ::-1]], tint=tn(mats[1][1])); ed = {}
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): ed[(a, b)] = 1
    r = rim or mats[0]; b = np.array([(a, c) for a, c in ed if (c, a) not in ed]); n = len(O); V = np.r_[O, I]; add(r[0], V, np.r_[np.c_[b[:, 0], b[:, 0] + n, b[:, 1] + n], np.c_[b[:, 0], b[:, 1] + n, b[:, 1]]], sm=30, tint=r[1])


def snap(p0, p1, w, h, mat=WL, tint=1., ends=(0, 1), seed=0, up=None, l=.1):
    """board or stave from p0 to p1 with splintered ends"""
    p0, p1 = A(*p0), A(*p1); d = unit(p1 - p0); up = (Z if abs(d[2]) < .9 else A(0, -1, 0)) if up is None else A(*up); R = unit(np.cross(d, up)); U = np.cross(R, d); a, b = p0 + d * l * .5 * ends[0], p1 - d * l * .5 * ends[1]; beam(a, b, w, h, mat, up=up, ch=.005, tint=tint, segs=1); g = rnd('snap', seed, *p0)
    for on, c, s in ((ends[0], a, -1), (ends[1], b, 1)):
        if not on: continue
        k = 2 if S.lod else 4; x = np.r_[-w / 2, np.sort((np.arange(1, k) / k + (g.random(k - 1) - .5) * .5 / k) * w - w / 2), w / 2]
        for i in range(k):
            u0, u1 = x[i], x[i + 1]; L = l * (.35 + 1. * g.random()); t = (u0 + (u1 - u0) * g.random()); V = [c + R * u0 + U * h * .46, c + R * u1 + U * h * .46, c + R * u1 - U * h * .46, c + R * u0 - U * h * .46, c + R * t + U * h * (g.random() - .5) * .5 + d * s * L]; T = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); T = T if s < 0 else T[:, ::-1]; add(mat, V, T, sm=0, tint=np.multiply(tint, A(1.45, 1.36, 1.2)) * (.9 + .2 * g.random()))


def rings(o, r, d=1, n=16, mat=WL, tint=1.12, wob_=0.04, seed=0, k=(1., .76, .5, .25)):
    """sawn end of a log: pale wood, darker growth rings"""
    a = np.arange(n) / n * TAU; w = 1 + wob_ * wob(np.cos(a) * 2, np.sin(a) * 2, seed); t = [1.2, .82, 1.15, .84, 1.12, .8, .7]; q = [*k, .001] if not S.lod else [1., .001]; P = np.array([np.stack([r * i * w * np.cos(a), r * i * w * np.sin(a), a * 0], -1) for i in q]) + A(*o); grid(mat, P if d > 0 else P[::-1], wrap=True, sm=30, tint=(np.array(t[:len(q)])[::1 if d > 0 else -1, None, None] * np.ones((1, n, 1)) * np.multiply(tint, A(1.05, 1., .88))))




def limb(path, r, n=9, tint=1.1, lap=None):
    """branch or pole with its bark: the furrows run along it"""
    P = np.asarray(path, float); n = 6 if S.lod else n; d, R, U = frames(P); a = np.arange(n) / n * TAU; r = np.broadcast_to(np.asarray(r, float), len(P)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    grid('bark_a', P[:, None] + (R[:, None] * np.cos(a)[:, None] + U[:, None] * np.sin(a)[:, None]) * r[:, None, None], np.stack(np.meshgrid(np.r_[a, TAU] * max(r.max(), .02), s), -1), wrap=True, flip=True, sm=60, tint=tint)


def clean(ops):
    """painted things use plaster_white as plain white: keep them on a small quiet spot of that texture, away from its cracks"""
    return [(o[0], o[1], o[2], np.asarray(o[3]) * .012 + QUIET, *o[4:]) if o[0] == PLAIN else o for o in ops]
QUIET = A(.55, .62)


def cord(path, r, tint=.9):
    """laid rope for long runs, a third of the triangles of props_kit.rope: a three-lobed section that turns as it goes"""
    if S.lod: tube('straw', path, r, n=3, tint=np.multiply(tint, .85), caps=False); return
    P = K.resample(path, r * 3.8); d, R, U = frames(P); i = np.arange(len(P))[:, None]; a = np.arange(6) / 6 * TAU + i * 1.0; k = np.where(np.arange(6) % 2, .78, 1.2); Q = P[:, None] + (R[:, None] * np.cos(a)[..., None] + U[:, None] * np.sin(a)[..., None]) * (r * k)[None, :, None]
    grid('straw', Q, np.stack(np.meshgrid(i[:, 0] * r * 3.8, np.arange(7) * r, indexing='ij'), -1), wrap=True, flip=True, sm=50, tint=np.where(np.arange(6) % 2, .62, 1.12)[None, :, None] * np.ones((len(P), 1, 3)) * tint)
