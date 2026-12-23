"""Modelling kit of the props (started from arch_houses_kit.py, kept separate so that both can evolve): numpy pieces (beams, walls, sweeps, lathes, snow loaves) with explicit UVs along the grain, soft bevel normals, tint and AO, plus collision boxes.
Space: Blender (Z up). Every facade is written in a local "front" frame: x to the right seen from outside, -y outwards, z up. `with at(o, rz)` moves it around."""
import math, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

A = lambda *v: np.array(v, float)
Z = A(0, 0, 1)


class State:
    lod = 0; ops = []; col = []; xf = [np.eye(4)]; anchors = []; doors = []; seed = 0; wind = None
S = State
CSCALE = 1.     # houses.py sets it for the export: the glTF exporter clips colours at 1
PROFILE = {} if 'PROFILE' in os.environ else None      # triangle counts per calling function


def begin(lod=0, seed=0): S.lod, S.ops, S.col, S.xf, S.anchors, S.doors, S.seed = lod, [], [], [np.eye(4)], [], [], seed


def rnd(*k): return np.random.default_rng(zlib.crc32(repr((S.seed, *[round(float(x), 3) if isinstance(x, (int, float, np.floating)) else x for x in k])).encode()))
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def wob(x, y, seed=0, f=1.):
    """calm 2D wobble in about -1..1"""
    r = np.random.default_rng(int(abs(seed) * 97) + 77); o = np.zeros(np.broadcast(x, y).shape)
    for i in range(6): a, k, p = r.random() * 6.283, f * (.7 + 1.1 * i * .55), r.random() * 6.283; o = o + np.sin((x * math.cos(a) + y * math.sin(a)) * k + p) / (1 + i * .5)
    return o / 2.6


class at:
    """local frame: origin, rotations in degrees, scale"""
    def __init__(s, o=(0, 0, 0), rz=0, rx=0, ry=0, sc=1):
        a, b, c = map(math.radians, (rx, ry, rz)); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); R = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
        s.m = np.eye(4); s.m[:3, :3] = R @ Y @ X * sc; s.m[:3, 3] = o
    def __enter__(s): S.xf.append(S.xf[-1] @ s.m)
    def __exit__(s, *a): S.xf.pop()


def world(p): p = np.asarray(p, float); M = S.xf[-1]; return p @ M[:3, :3].T + M[:3, 3]
def heading(): M = S.xf[-1]; return math.atan2(M[1, 0], M[0, 0])


def auto_normals(V, T, ang):
    e = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); u = unit(e); vi = T.ravel(); fi = np.repeat(np.arange(len(T)), 3)
    if ang <= 0: return np.repeat(u, 3, 0).reshape(-1, 3, 3)
    o = np.argsort(vi, kind='stable'); sv = vi[o]; st = np.searchsorted(sv, np.arange(len(V))); cnt = np.bincount(vi, minlength=len(V)); K = cnt.max(); tab = np.full((len(V), K), -1); tab[sv, np.arange(len(sv)) - st[sv]] = fi[o]
    cand = tab[vi]; ok = (cand >= 0) & (np.einsum('ijk,ik->ij', u[cand], u[fi]) > math.cos(math.radians(ang))); n = (e[cand] * ok[..., None]).sum(1); return unit(n).reshape(-1, 3, 3)


def add(mat, V, T, UV=None, N=None, sm=40, tint=1., ao=1.):
    """V (n,3), T (m,3) counter-clockwise from outside, UV (m,3,2) in METRES (None: box projection), N (m,3,3) or None, tint scalar | rgb | (n,3), ao strength 0..1"""
    if mat == 'stone_mono': mat, tint = 'plaster_white', np.asarray(tint, float) * A(.2, .226, .275)      # dressed stone without joints: the plaster grain, tinted
    V, T = np.asarray(V, float), np.asarray(T, int); ok = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 2e-8; T = T[ok]
    if UV is not None: UV = np.asarray(UV, float)[ok]
    if N is not None: N = np.asarray(N, float)[ok]
    if not len(T): return
    if N is None: N = auto_normals(V, T, sm)
    M = S.xf[-1]; W = V @ M[:3, :3].T + M[:3, 3]; N = N @ (M[:3, :3] / np.linalg.norm(M[:3, 0])).T
    if UV is None:
        f = np.abs(np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]])); ax = f.argmax(1); ab = np.array([[1, 2], [0, 2], [0, 1]])[ax]; UV = np.take_along_axis(W[T], np.repeat(ab[:, None], 3, 1), 2)
    sz = C.SHARED.get(mat, ('', 1))[1]; tn = np.ones((len(V), 3)) * np.asarray(tint, float)
    if PROFILE is not None:
        f = sys._getframe(1); q = []
        while f and len(q) < 5: q.append(f.f_code.co_name); f = f.f_back
        q = [x for x in q if x not in ('add', 'grid', 'beam', 'box', 'sweep', 'lathe', 'rod', 'plane', 'flat', '<listcomp>', 'extrude')]; PROFILE[q[0]] = PROFILE.get(q[0], 0) + len(T)
    S.ops.append((mat, W[T], N, UV / sz, tn[T], ao, np.zeros((len(T), 3)) if S.wind is None else np.clip(S.wind(W), 0, 1)[T]))


def quads(q): q = np.asarray(q); return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def grid(mat, P, uv=None, wrap=False, flip=False, sm=40, tint=1., ao=1.):
    """P (rows, cols, 3): surface whose normal is d(col) x d(row). uv (rows, cols, 2) metres (with wrap: cols+1)"""
    P = np.asarray(P, float); r, c = P.shape[:2]; i, j = np.meshgrid(np.arange(r - 1), np.arange(c if wrap else c - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % c; q = np.stack([i * c + j, i * c + k, (i + 1) * c + k, (i + 1) * c + j], 1)
    w = None
    if uv is not None: uv = np.asarray(uv, float); w = np.stack([uv[i, j], uv[i, j + 1], uv[i + 1, j + 1], uv[i + 1, j]], 1)
    if flip: q = q[:, ::-1]; w = None if w is None else w[:, ::-1]
    tn = np.asarray(tint, float); tn = tn.reshape(-1, 3) if tn.ndim == 3 else tn
    add(mat, P.reshape(-1, 3), quads(q), None if w is None else np.concatenate([w[:, [0, 1, 2]], w[:, [0, 2, 3]]]), None, sm, tn, ao)


def shade(tint, r, var=.07): return np.asarray(1. if tint is None else tint, float) * (1 + (r.random() * 2 - 1) * var)


def beam(p0, p1, w, h, mat='wood_dark', up=None, ch=.012, tint=None, caps=(1, 1), segs=None, cap_mat=None, sides='trbl', var=.07, ao=1.):
    """sawn timber from p0 to p1. h is measured along `up`, w across. Soft bevels on the long edges, grain along the length. sides: which of top right bottom left exist"""
    p0, p1 = A(*p0), A(*p1); L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L
    if up is None: up = Z if abs(d[2]) < .9 else A(0, -1, 0)
    R = unit(np.cross(d, up)); U = np.cross(R, d); r = rnd(*p0, *p1, w, h); tn = shade(tint, r, var); ch = min(ch, w * .3, h * .3)
    if S.lod or ch < .004: prof, nn = [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)], [(0, 1), (-1, 0), (0, -1), (1, 0)]; keys = 'tlbr'; fa = [(a, a, k) for a, k in enumerate(keys)]
    else:
        a, b = w / 2, h / 2; prof = [(a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch), (-a + ch, -b), (a - ch, -b), (a, -b + ch), (a, b - ch)]; nn = [(0, 1), (-1, 0), (0, -1), (1, 0)]; fa = [(0, 0, 't'), (0, 1, 'tl'), (1, 1, 'l'), (1, 2, 'lb'), (2, 2, 'b'), (2, 3, 'br'), (3, 3, 'r'), (3, 0, 'rt')]
    n = len(prof); k = 1 if S.lod else segs or max(1, round(L / 1.6)); t = np.linspace(0, L, k + 1); V = np.concatenate([p0 + d * x + np.array([R * a + U * b for a, b in prof]) for x in t])
    per = np.r_[0, np.cumsum([math.dist(prof[i], prof[(i + 1) % n]) for i in range(n)])] + r.random() * 2; ou = r.random() * 2; T, UV, NN = [], [], []
    for i in range(n):
        na, nb, key = fa[i]
        if not all(c in sides for c in key) and not any(c in sides for c in key): continue
        j = (i + 1) % n; na, nb = (R * nn[q][0] + U * nn[q][1] for q in (na, nb))
        for s in range(k):
            a, b, c, e = s * n + i, s * n + j, (s + 1) * n + j, (s + 1) * n + i; q = [(a, ou + t[s], per[i], na), (e, ou + t[s + 1], per[i], na), (c, ou + t[s + 1], per[i + 1], nb), (b, ou + t[s], per[i + 1], nb)]
            for tr in ((q[0], q[1], q[2]), (q[0], q[2], q[3])): T.append([v[0] for v in tr]); UV.append([v[1:3] for v in tr]); NN.append([v[3] for v in tr])
    # winding: make it match the normals
    T, UV, NN = np.array(T), np.array(UV), np.array(NN); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); bad = (g * NN.mean(1)).sum(1) < 0; T[bad], UV[bad], NN[bad] = T[bad][:, ::-1], UV[bad][:, ::-1], NN[bad][:, ::-1]
    add(mat, V, T, UV, NN, tint=tn, ao=ao)
    for e, on in enumerate(caps):
        if not on: continue
        f = np.array([(0, i, i + 1) for i in range(1, n - 1)]); f = f if e else f[:, ::-1]; v = V[-n:] if e else V[:n]; cu = np.array(prof)[f] + r.random(); g = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])
        if g @ d * (1 if e else -1) < 0: f, cu = f[:, ::-1], cu[:, ::-1]
        add(cap_mat or mat, v, f, cu, sm=0, tint=(1, 1, 1) if cap_mat else tn * .92, ao=ao)


def box(x0, x1, y0, y1, z0, z1, mat='wood_dark', col=False, **k):
    """axis-aligned block, grain along its longest side"""
    c = A((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); s = A(x1 - x0, y1 - y0, z1 - z0); a = int(np.argmax(s)); d = np.zeros(3); d[a] = s[a] / 2; up = A(0, 1, 0) if a == 2 else Z
    beam(c - d, c + d, *([(s[1], s[2]), (s[0], s[2]), (s[0], s[1])][a]), mat, up=up, **k)
    if col: cbox(x0, x1, y0, y1, z0, z1)


def plane(mat, x0, x1, z0, z1, y, back=False, seg=.8, tint=1., ao=1., rot=False):
    """vertical rectangle facing -y (or +y with back)"""
    nx, nz = (1, 1) if S.lod else (max(1, round((x1 - x0) / seg)), max(1, round((z1 - z0) / seg))); X, ZZ = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1)); P = np.stack([X, np.full_like(X, y), ZZ], -1); grid(mat, P, np.stack([ZZ, X] if rot else [X, ZZ], -1), flip=back, tint=tint, ao=ao)


def flat(mat, x0, x1, y0, y1, z, down=False, seg=.8, tint=1., ao=1., rot=False):
    nx, ny = (1, 1) if S.lod else (max(1, round((x1 - x0) / seg)), max(1, round((y1 - y0) / seg))); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)); grid(mat, np.stack([X, Y, np.full_like(X, z)], -1), np.stack([Y, X] if rot else [X, Y], -1), flip=down, tint=tint, ao=ao)


def wall(x0, x1, z0, z1, y, th=.16, out='plaster_white', inn='plaster_white', holes=(), solid=(), seg=.7, tint=1., tint_in=1., col=True, reveal='wood_dark'):
    """wall in the local front frame, outer face at y, thickness inwards. holes: (x0,x1,z0,z1) open for the player; solid: holes in the visible wall that stay closed in the collision mesh"""
    H = [*holes, *solid]; bx = sorted({x0, x1, *[v for h in H for v in h[:2]]}); bz = sorted({z0, z1, *[v for h in H for v in h[2:]]})
    sub = lambda b: np.array(sorted({v for a, c in zip(b, b[1:]) for v in np.linspace(a, c, (1 if S.lod else max(1, round((c - a) / seg))) + 1)})); X, ZZ = sub(bx), sub(bz)
    for mat, yy, fl, tn in ((out, y, False, tint), (inn, y + th, True, tint_in)):
        if not mat or (S.lod and fl): continue
        Vx, Vz = np.meshgrid(X, ZZ); V = np.stack([Vx, np.full_like(Vx, yy), Vz], -1).reshape(-1, 3); q = []; n = len(X)
        for j in range(len(ZZ) - 1):
            for i in range(n - 1):
                cx, cz = (X[i] + X[i + 1]) / 2, (ZZ[j] + ZZ[j + 1]) / 2
                if not any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in H): q.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
        if q: T = quads(np.array(q)[:, ::-1] if fl else q); add(mat, V, T, V[T][..., [0, 2]], tint=tn)
    for a, b, c, d in H:
        e = [(A(a, y, c), A(a, y, d), A(1, 0, 0)), (A(b, y, d), A(b, y, c), A(-1, 0, 0)), (A(b, y, c), A(a, y, c), A(0, 0, 1)), (A(a, y, d), A(b, y, d), A(0, 0, -1))]
        for p, q, n in e:
            V = np.array([p, q, q + A(0, th, 0), p + A(0, th, 0)]); T = np.array([(0, 1, 2), (0, 2, 3)]); g = np.cross(V[1] - V[0], V[2] - V[0])
            if g @ n < 0: T = T[:, ::-1]
            add(reveal, V, T, sm=0)
    if col:   # rectangles between the walkable holes
        xs = sorted({x0, x1, *[v for h in holes for v in h[:2]]})
        for a, b in zip(xs, xs[1:]):
            m = (a + b) / 2; hs = sorted((h[2], h[3]) for h in holes if h[0] < m < h[1]); z = z0
            for c, d in hs: (c - z > .02) and cbox(a, b, y, y + max(th, .2), z, c); z = d
            if z1 - z > .02: cbox(a, b, y, y + max(th, .2), z, z1)


# ------------------------------------------------------------------------------------------------ collision
BOXF = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
def cbox(x0, x1, y0, y1, z0, z1):
    if not S.lod: S.col.append((world([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]), BOXF))
def cprism(bottom, top):
    """closed prism between two matching convex rings (counter-clockwise from above)"""
    n = len(bottom); T = [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)] + [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))]
    if not S.lod: S.col.append((world([*bottom, *top]), np.array(T)))
def cslab(P, th=.3):
    """closed slab under a grid of points (rows, cols, 3)"""
    if S.lod: return
    P = np.asarray(P, float); r, c = P.shape[:2]; q = np.array([(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]); T = quads(q); n = r * c; lo = P - A(0, 0, th)
    ring = [*range(c), *[i * c + c - 1 for i in range(1, r)], *[(r - 1) * c + j for j in range(c - 2, -1, -1)], *[i * c for i in range(r - 2, 0, -1)]]; T = np.concatenate([T, T[:, ::-1] + n, np.array([t for a, b in zip(ring, ring[1:] + ring[:1]) for t in ((a, a + n, b + n), (a, b + n, b))])]); S.col.append((world(np.concatenate([P.reshape(-1, 3), lo.reshape(-1, 3)])), T))


# ------------------------------------------------------------------------------------------------ sweeps, lathes, snow
def frames(P):
    P = np.asarray(P, float); d = unit(np.gradient(P, axis=0)); R = unit(np.cross(d, np.where(np.abs(d[:, 2:]) > .95, A(0, 1, 0), Z))); return d, R, np.cross(R, d)


def sweep(mat, path, prof, sm=40, tint=1., caps=True, closed=True, ao=1., scale=None, dz=None):
    """profile [(across, up)] counter-clockwise seen from the start looking forward... swept along a polyline"""
    path = np.asarray(path, float); prof = np.asarray(prof, float); d, R, U = frames(path); sc = np.ones(len(path)) if scale is None else np.asarray(scale); n = len(prof); P = np.stack([path[i] + (R[i] * prof[:, :1] + U[i] * prof[:, 1:]) * sc[i] for i in range(len(path))])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; pr = np.r_[prof, prof[:1]] if closed else prof; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; uv = np.stack(np.meshgrid(s, v * float(np.mean(sc)), indexing='ij'), -1); ar = np.sum(pr[:-1, 0] * pr[1:, 1] - pr[1:, 0] * pr[:-1, 1]); grid(mat, P, uv, wrap=closed, flip=ar > 0, sm=sm, tint=tint, ao=ao)
    if caps and closed:
        for e in (0, -1):
            f = np.array([(0, i, i + 1) for i in range(1, n - 1)]); f = f if (e == 0) == (ar < 0) else f[:, ::-1]; add(mat, P[e], f[:, ::-1], prof[f[:, ::-1]] * sc[e], sm=0, tint=tint, ao=ao)


def ring(r, n, a0=0.): t = np.arange(n) / n * 2 * math.pi + a0; return np.stack([np.cos(t) * r, np.sin(t) * r], 1)
def rod(p0, p1, r, mat='wood_dark', n=8, tint=1., caps=True, r1=None):
    sweep(mat, [p0, p1], ring(1, 5 if S.lod else n), tint=tint, caps=caps, scale=[r, r if r1 is None else r1], sm=60)


def lathe(mat, prof, o=(0, 0, 0), n=16, sm=50, tint=1., ao=1., uvk=1., mod=None):
    """profile [(radius, z)] from bottom to top, revolved about z. tint may be per ring (rows, 3)"""
    if S.lod: n = min(8, max(6, n // 2))
    prof = rdp(prof, .014) if S.lod and np.ndim(tint) != 2 else np.asarray(prof, float); t = np.arange(n + 1) / n * 2 * math.pi; r = prof[:, :1]; P = np.stack([r * np.cos(t[:-1]), r * np.sin(t[:-1]), np.repeat(prof[:, 1:], n, 1)], -1) + A(*o); s = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; uv = np.stack(np.meshgrid(s * uvk, t * max(prof[:, 0].max(), .05) * uvk, indexing='ij')[::-1], -1); uv = uv[..., ::-1] if (mat.startswith('wood') and np.ptp(prof[:, 1]) > .15 and prof[:, 0].max() < .32) or mat == 'straw' else uv
    tn = np.asarray(tint, float); tn = np.repeat(tn[:, None], n, 1) if tn.ndim == 2 else tn; grid(mat, P, uv, wrap=True, sm=sm, tint=tn, ao=ao)


def extrude(mat, poly, y0, y1, sm=30, tint=1., ao=1.):
    """polygon in the xz plane (counter-clockwise seen from -y), thickness from y0 (front) to y1"""
    from mathutils.geometry import tessellate_polygon
    p = np.asarray(poly, float); ar = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p if ar > 0 else p[::-1]; n = len(p); f = np.array(tessellate_polygon([[(*q, 0) for q in p]])); g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); f[g < 0] = f[g < 0][:, ::-1]
    F = np.c_[p[:, 0], np.full(n, y0), p[:, 1]]; B = F.copy(); B[:, 1] = y1; add(mat, F, f, p[f], sm=0, tint=tint, ao=ao); add(mat, B, f[:, ::-1], p[f[:, ::-1]], sm=0, tint=tint, ao=ao); grid(mat, np.stack([np.r_[B, B[:1]], np.r_[F, F[:1]]])[::-1], sm=sm, tint=tint, ao=ao, flip=True)


# long rounded cushion of snow lying on a path (points on the supporting surface)
def loaf(path, w, h, seed=0, over=.03, step=.36, uneven=.22, ends=True, n=7, taper=.14):
    if w < .12: n, step = (3, step * 1.5) if w < .06 else (4, step * 1.2)
    path = np.asarray(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; L = s[-1]
    if S.lod: step, n = max(step * 2.5, L / 6), 4
    m = max(2, round(L / step)); taper = min(taper, L * .3); q = np.linspace(0, L, m + 1)
    if ends and not S.lod: q = np.unique(np.r_[q[(q > taper) & (q < L - taper)], taper * A(0, .12, .5, 1), L - taper * A(0, .12, .5, 1)])
    P = np.stack([np.interp(q, s, path[:, i]) for i in range(3)], 1); _, R, U = frames(P); e = np.minimum(q, L - q); f = np.sqrt(np.clip(1 - (1 - np.clip(e / taper, 0, 1)) ** 2, 0, 1)) if ends else np.ones(len(q)); f = np.maximum(f, .03)
    nz = wob(q * 2.2, seed * 3.1, seed); hh = h * (1 + uneven * nz) * f; ww = (w / 2 + over * (1 + .8 * wob(q * 3, seed, seed + 5))) * (.72 + .28 * f); t = np.linspace(0, math.pi, n + 1); cx, cz = np.cos(t), np.sin(t) ** .72; cx = np.sign(cx) * np.abs(cx) ** .85
    cx, cz = np.r_[cx[0] * .86, cx, cx[-1] * .86], np.r_[-.1, cz + .06, -.1]; G = P[:, None] + R[:, None] * (ww[:, None] * cx)[..., None] + Z * (hh[:, None] * cz)[..., None]; uv = np.stack(np.meshgrid(q, np.linspace(0, w + h, len(cx)), indexing='ij'), -1); grid('snow_cap', G, uv, sm=80, ao=.7, flip=True)


def mound(x0, x1, y0, y1, z, h=.08, seed=0, over=.02, n=5, sm=80):
    """rounded snow pad on a flat rectangle"""
    if S.lod: n = 2
    e = np.r_[0, .04, .3] if not S.lod else np.r_[0, .3]; n = min(n, 9); u = np.unique(np.r_[e, np.linspace(.3, .7, n)[1:-1] if n > 4 else [], 1 - e]); v = np.unique(np.r_[e, 1 - e]); X, Y = np.meshgrid(x0 - over + (u if x1 - x0 > y1 - y0 else v) * (x1 - x0 + 2 * over), y0 - over + (v if x1 - x0 > y1 - y0 else u) * (y1 - y0 + 2 * over)); m = min(x1 - x0, y1 - y0) * .3; f = np.ones_like(X)
    for q in (np.minimum(X - x0 + over, x1 + over - X), np.minimum(Y - y0 + over, y1 + over - Y)): f = f * np.sqrt(np.clip(1 - (1 - np.clip(q / m, 0, 1)) ** 2, 0, 1))
    grid('snow_cap', np.stack([X, Y, z - .01 + h * f * (1 + .25 * wob(X * 4, Y * 4, seed))], -1), np.stack([X, Y], -1), sm=sm, ao=.7)


# ------------------------------------------------------------------------------------------------ anchors, doors
def anchor(name, p, rz=0, half=None, **x): S.lod or S.anchors.append((name, world(p).tolist(), heading() + math.radians(rz), half, x))


class door:
    """with door(1, (x, y, z), slide): geometry around the origin becomes a separate sliding node"""
    def __init__(s, i, o, slide): s.i, s.o, s.slide = i, o, slide
    def __enter__(s): s.keep = (S.ops, S.xf, S.col); s.p = world(s.o); s.rz = heading(); S.ops, S.xf, S.col = [], [np.eye(4)], []
    def __exit__(s, *a): S.doors.append((f'door_{s.i}', s.p, s.rz, s.slide, S.ops)); S.ops, S.xf, S.col = s.keep


# ------------------------------------------------------------------------------------------------ baking and meshes
def stack(ops):
    """-> dict of flat arrays: pos (n,3,3) nor uv col mat(index) names"""
    names = sorted({o[0] for o in ops}); return dict(names=names, mat=np.concatenate([np.full(len(o[1]), names.index(o[0])) for o in ops]), pos=np.concatenate([o[1] for o in ops]), nor=np.concatenate([o[2] for o in ops]), uv=np.concatenate([o[3] for o in ops]), col=np.concatenate([o[4] for o in ops]), ao=np.concatenate([np.full(len(o[1]), o[5]) for o in ops]), wind=np.concatenate([o[6] for o in ops]))


def bake(m, others=(), dist=1.1, n=20, strength=.8, floor=.33, ground=-.02):
    """ambient occlusion into m['col']; samples are pulled a little towards the faces so that buried ends do not blacken a whole timber"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    allp = np.concatenate([m['pos'].reshape(-1, 3), *[o['pos'].reshape(-1, 3) for o in others], A((-60, -60, ground), (60, -60, ground), (60, 60, ground), (-60, -60, ground), (60, 60, ground), (-60, 60, ground)).reshape(-1, 3)]); tree = BVHTree.FromPolygons(allp.tolist(), np.arange(len(allp)).reshape(-1, 3).tolist())
    P, N = m['pos'].reshape(-1, 3), m['nor'].reshape(-1, 3); cen = np.repeat(m['pos'].mean(1), 3, 0); key = np.c_[np.round(P * 500), np.round(N * 6)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); k = len(first); w = np.bincount(inv, minlength=k); c = np.stack([np.bincount(inv, cen[:, i], k) / w for i in range(3)], 1); p = P[first]; v = c - p; l = np.linalg.norm(v, axis=1, keepdims=True); p = p + v * np.minimum(.22, .14 / (l + 1e-9)); nn = N[first]; str_ = np.repeat(m['ao'], 3)[first]
    g = (np.arange(n) + .5) / n; ph = np.arange(n) * 2.399963; loc = np.stack([np.sqrt(g) * np.cos(ph), np.sqrt(g) * np.sin(ph), np.sqrt(1 - g)], 1); a = np.where(np.abs(nn[:, 2:]) > .9, A(1, 0, 0), Z); t = unit(np.cross(a, nn)); b = np.cross(nn, t); D = loc[None, :, :1] * t[:, None] + loc[None, :, 1:2] * b[:, None] + loc[None, :, 2:] * nn[:, None]; O = (p + nn * .012).tolist(); D = D.tolist(); val = np.ones(k); cast = tree.ray_cast
    for i in range(k):
        if str_[i] <= 0: continue
        o = Vector(O[i]); s = 0.
        for q in D[i]:
            h = cast(o, Vector(q), dist)[3]
            if h is not None: s += 1 - (h / dist) ** 1.3
        val[i] = max(floor, 1 - strength * str_[i] * s / n)
    m['col'] = m['col'] * val[inv].reshape(-1, 3)[..., None]; return m


def to_mesh(name, m):
    import bpy
    P = m['pos'].reshape(-1, 3); N = m['nor'].reshape(-1, 3); _, first, inv = np.unique(np.c_[np.round(P, 5), np.round(N, 1) + 0.], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv.reshape(-1, 3); ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); _, u = np.unique(np.sort(F, 1), axis=0, return_index=True); k = np.zeros(len(F), bool); k[u] = True; ok &= k; F = F[ok]; pick = lambda a: a[ok].reshape(-1, a.shape[-1])
    me = bpy.data.meshes.new(name); nl = F.size; me.vertices.add(len(first)); me.vertices.foreach_set('co', P[first].ravel()); me.loops.add(nl); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, nl, 3))
    for x in m['names']: me.materials.append(C.mat(x))
    me.polygons.foreach_set('material_index', m['mat'][ok].astype(int)); me.update(calc_edges=True); me.uv_layers.new(name='UVMap').data.foreach_set('uv', pick(m['uv']).ravel()); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.c_[pick(m['col']) / CSCALE, np.ones(nl)].ravel()); me.color_attributes.active_color = a
    if m['wind'].any(): w = np.zeros(len(first)); w[F.ravel()] = m['wind'][ok].ravel(); me.attributes.new('_WIND', 'FLOAT', 'POINT').data.foreach_set('value', w)
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set(unit(pick(m['nor'])).tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def col_object(name, col):
    import bpy
    V, F, k = [], [], 0
    for v, f in col: V.append(v); F.append(np.asarray(f) + k); k += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist()); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# ------------------------------------------------------------------------------------------------ props: lofts, snow, ink
C.SHARED['cloth_canvas'] = ('b3a68c', 1)      # tent cloth: plain colour, no texture (an own material for the engine)
PLAIN = 'plaster_white'; INK = (.045, .04, .045); GREEN = (.1, .36, .24)


def chamfer(prof, c, ang=30):
    """cuts the sharp corners of an open (r, z) profile"""
    p = [A(*q) for q in prof]; out = [p[0]]
    for a, b, d in zip(p, p[1:], p[2:]):
        u, v = b - a, d - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-6 or lv < 1e-6 or u @ v / (lu * lv) > math.cos(math.radians(ang)): out.append(b)
        else: out += [b - u * min(c / lu, .4), b + v * min(c / lv, .4)]
    return np.array(out + [p[-1]])


def rdp(p, e):
    p = np.asarray(p, float); a, b = p[0], p[-1]; d = b - a; l = np.linalg.norm(d); h = np.abs(d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])) / l if l > 1e-9 else np.linalg.norm(p - a, axis=1); i = int(h.argmax())
    return np.concatenate([rdp(p[:i + 1], e)[:-1], rdp(p[i:], e)]) if h[i] > e and len(p) > 2 else p[[0, -1]]


def loft(mat, prof, n=4, ch=.02, bev=.012, o=(0, 0, 0), a0=None, sub=0, lift=0., lp=2., sm=52, tint=1., ao=1., noise=None, sq=(1, 1)):
    """regular n-gon tower: prof [(apothem, z)] bottom to top, bevelled corners and edges, corners raised by lift at the largest radius. noise = (radial, vertical, seed)"""
    prof = rdp(prof, .016) if S.lod else chamfer(prof, bev) if bev else np.array(prof, float); a0 = math.pi / n if a0 is None else a0; wd = mat.startswith('wood') and np.ptp(prof[:, 1]) > .2; cs = [np.array([math.cos(a0 + 2 * math.pi * i / n), math.sin(a0 + 2 * math.pi * i / n)]) / math.cos(math.pi / n) for i in range(n)]; rm = prof[:, 0].max(); P = []
    sub = (1 if lift else 0) if S.lod else sub; n = min(n, 8) if S.lod else n; a0 = a0 if n < 9 else a0
    for r, z in prof:
        row = []
        for i in range(n):
            a, b = cs[i] * r, cs[(i + 1) % n] * r; L = np.linalg.norm(b - a); c = 0 if S.lod else min(ch / max(L, 1e-9), .3); row += [a + (b - a) * t for t in ([0] if S.lod else [c]) + [c + (1 - 2 * c) * (k + 1) / (sub + 1) for k in range(sub)] + ([] if S.lod else [1 - c])]
        q = np.array(row); k = (np.linalg.norm(q, axis=1) / max(r, 1e-9) - 1) / (1 / math.cos(math.pi / n) - 1) if n < 12 else np.zeros(len(q)); zz = z + lift * np.clip(k, 0, 1) ** lp * (r / rm) ** 2
        if noise is not None: w = unit(q) if r > .01 else q * 0; f = 1 + noise[0] * wob(w[:, 0] * 2.4, w[:, 1] * 2.4 + z * 3, noise[2]); q = q * f[:, None]; zz = zz + noise[1] * wob(q[:, 0] * 5, q[:, 1] * 5, noise[2] + 1)
        P.append(np.c_[q * A(*sq), zz])
    P = np.array(P) + A(*o); m = P.shape[1]; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P[prof[:, 0].argmax()], P[prof[:, 0].argmax()][:1]], axis=0), axis=1))]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; uv = np.stack(np.meshgrid(per, s), -1); grid(mat, P, uv[..., ::-1] if wd else uv, wrap=True, sm=sm, tint=tint, ao=ao)


def hexcol(prof, n=6, o=(0, 0, 0), a0=None):
    a0 = math.pi / n if a0 is None else a0
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): f = lambda r, z: [(o[0] + math.cos(a0 + 2 * math.pi * i / n) * r / math.cos(math.pi / n), o[1] + math.sin(a0 + 2 * math.pi * i / n) * r / math.cos(math.pi / n), o[2] + z) for i in range(n)]; cprism(f(r0, z0), f(r1, z1))


def _edge(L, over, m, step):
    """stations across a snow pad: (position, outward sign, outward factor, height factor)"""
    m = min(m, L * .33)
    if S.lod: e = [(0, .8, -1), (0, 1, .35), (m, 0, 1)]; k = max(0, min(1, round((L - 2 * m) / 1.4) - 1))
    else: e = [(.04, 0, -1), (0, .55, -1), (0, 1, .1), (0, .88, .5), (0, .3, .84), (m, 0, 1)]; k = max(0, round((L - 2 * m) / step) - 1)
    a = [(p, -1, o, h) for p, o, h in e]; b = [(L - p, 1, o, h) for p, o, h in e[::-1]]; return np.array(a + [(m + (L - 2 * m) * (i + 1) / (k + 1), 0, 0, 1) for i in range(k)] + b)


def snow(x0, x1, prof, h=.1, over=.035, lip=.03, seed=0, step=.26, uneven=.22, tile=False, edge=0., ao=.6, tint=1.):
    """thick snow lying on a surface that runs along x with the section prof [(y, z)] from the front edge to the back one: round shoulders, uneven overhanging lips. tile: flat closed ends that match the next module"""
    prof = np.asarray(prof, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; m = h * .95; V = _edge(s[-1], over, m, step)
    if S.lod and len(prof) > 2: i = int(prof[:, 1].argmax()); V = np.array(sorted([*V[V[:, 1] != 0], (s[i], 0, 0, 1)], key=lambda q: (q[0], q[3] if q[0] < s[-1] / 2 else -q[3])))
    if tile: k = max(2, round((x1 - x0) / (step * (4 if S.lod else 1)))); U_ = np.array([(q, 0, 0, 1) for q in np.linspace(0, x1 - x0, k + 1)])
    else: U_ = _edge(x1 - x0, over, m, step)
    u, v = U_[:, None], V[None]; X = np.broadcast_to(x0 + u[..., 0], (len(U_), len(V))).copy(); Q = np.broadcast_to(v[..., 0], X.shape).copy(); L = x1 - x0
    nz = (lambda a, b, k: (np.sin(a * 2 * math.pi / L * 2 + b * 2 + k) + .7 * np.sin(a * 2 * math.pi / L * 5 + b * 3 + 2 * k) + .5 * np.sin(a * 2 * math.pi / L * 9 + 3 * k)) / 1.7) if tile else (lambda a, b, k: wob(a * 3.2 / max(1, h * 8), b * 3.2 / max(1, h * 8), k))
    r = 1 + .55 * nz(X, Q * 1.5, seed + 1); X = X + u[..., 1] * u[..., 2] * over * r; Q = Q + v[..., 1] * v[..., 2] * over * r; hu, hv = u[..., 3], v[..., 3]; hf = np.where((hu < 0) | (hv < 0), np.minimum(hu, hv), hu * hv) * np.ones_like(X)
    if edge: Q = s[-1] / 2 + (Q - s[-1] / 2) * (1 - edge * (.5 + .5 * np.clip(wob(X * 1.5 + 9, (Q > s[-1] / 2) * 5., seed + 6) * 1.6, -1, 1)))
    d0, d1 = (prof[1] - prof[0]) / max(s[1], 1e-9), (prof[-1] - prof[-2]) / max(s[-1] - s[-2], 1e-9); Y = np.interp(Q, s, prof[:, 0]) + np.minimum(Q, 0) * d0[0] + np.maximum(Q - s[-1], 0) * d1[0]; Zz = np.interp(Q, s, prof[:, 1]) + np.minimum(Q, 0) * d0[1] + np.maximum(Q - s[-1], 0) * d1[1]
    dz = np.where(hf < 0, -lip * (1 + .8 * nz(X, Q, seed + 2)), h * hf * (1 + uneven * nz(X, Q, seed)))
    P = np.stack([X, Y, Zz + dz], -1); grid('snow_cap', P.transpose(1, 0, 2), np.stack([X, Q], -1).transpose(1, 0, 2), sm=80, ao=ao, tint=tint)
    if tile:
        for e, f in ((0, 1), (-1, -1)): c = P[e]; n = len(c); b = np.array([(0, i, i + 1) for i in range(1, n - 1)])[:, ::f]; add('snow_cap', c, b, c[b][..., 1:], sm=0, ao=ao, tint=tint)


def pad(x0, x1, y0, y1, z, h=.06, over=.02, lip=.015, seed=0, **k): snow(x0, x1, [(y0, z), (y1, z)], h, over, lip, seed, **k)


def disk(r, z, h=.06, over=.02, lip=.015, seed=0, n=18, o=(0, 0), wr=.05, dome=0., sq=(1, 1), ao=.6):
    """round snow cushion"""
    m = min(h, r * .45); e = [(r - .03, -lip), (r + over * .55, -lip), (r + over, h * .12), (r + over * .88, h * .52), (r + over * .3, h * .85), (r - m, h)] if not S.lod else [(r + over, -lip), (r + over, h * .4), (r - m, h)]
    e += [((r - m) * .5, h + dome * .7), (.001, h + dome)]; loft('snow_cap', [(a, z + b) for a, b in e], n=n if not S.lod else 8, ch=0, bev=0, o=(*o, 0), noise=(wr, h * .18, seed), sm=80, ao=ao, sq=sq)


def ball(mat, r, o, n=12, k=7, sq=(1, 1, 1), tint=1., ao=1., noise=0, seed=0):
    if S.lod: n, k = (5, 2) if mat == 'rock_a' and r < .15 else (6, 3)
    t = np.linspace(-1, 1, k + 1) * math.pi / 2; a = np.arange(n) / n * 2 * math.pi; P = np.stack([np.cos(t)[:, None] * np.cos(a), np.cos(t)[:, None] * np.sin(a), np.repeat(np.sin(t)[:, None], n, 1)], -1); P[0], P[-1] = (0, 0, -1), (0, 0, 1)
    if noise: P = P * (1 + noise * wob(P[..., 0] * 2.2 + seed, P[..., 1] * 2.2 + P[..., 2] * 1.7, seed))[..., None]
    grid(mat, P * r * A(*sq) + A(*o), np.stack(np.meshgrid(np.r_[a, 2 * math.pi] * r, t * r), -1), wrap=True, sm=80 if noise < .18 else 45, tint=tint, ao=ao)


def tube(mat, pts, r, n=6, tint=1., caps=True, ao=1., sm=70):
    """rope or bent stick; r scalar or per point"""
    if S.lod: n = min(n, 4)
    sweep(mat, pts, ring(1, n), scale=np.broadcast_to(r, len(pts)), tint=tint, caps=caps, ao=ao, sm=sm)


def hoop(mat, r, z, w=.018, n=18, o=(0, 0, 0), tint=1., k=5, sq=(1, 1)):
    """rope round a barrel"""
    if S.lod: return
    a = np.arange(n) / n * 2 * math.pi; q = np.arange(k) / k * 2 * math.pi + .3; P = np.stack([(r + w * np.cos(q)[:, None]) * np.cos(a) * sq[0], (r + w * np.cos(q)[:, None]) * np.sin(a) * sq[1], z + np.repeat((w * np.sin(q))[:, None], n, 1)], -1) + A(*o); P = np.concatenate([P, P[:1]]); grid(mat, P, np.stack(np.meshgrid(np.r_[a, 2 * math.pi] * r, np.arange(k + 1) * w), -1), wrap=True, sm=80, tint=tint)


STROKES = {'yama': [(0, .9, 0, -.7), (-.8, .25, -.8, -.7), (-.8, -.7, .8, -.7), (.8, .3, .8, -.8)], 'tsuki': [(-.45, .9, -.5, -.2), (-.5, -.2, -.8, -.9), (-.45, .88, .5, .88), (.5, .9, .5, -.85), (.5, -.85, .3, -.7), (-.42, .4, .45, .4), (-.45, -.08, .45, -.08)],
           'yuki': [(-.6, .92, .6, .92), (-.85, .66, .85, .66), (-.85, .66, -.94, .4), (.85, .66, .76, .42), (0, .92, 0, .2), (-.55, .47, -.25, .43), (-.55, .28, -.25, .24), (.25, .47, .55, .43), (.25, .28, .55, .24), (-.62, 0, .62, 0), (.62, 0, .62, -.85), (-.55, -.42, .62, -.42), (-.68, -.85, .62, -.85)],
           'sake': [(-.85, .82, -.62, .62), (-.95, .32, -.72, .14), (-.95, -.88, -.6, -.12), (-.42, .8, .95, .8), (-.3, .42, -.3, -.88), (-.3, .42, .85, .42), (.85, .42, .85, -.88), (-.3, -.85, .85, -.85), (.12, .8, .08, -.02), (.46, .8, .46, .02), (.46, .0, .72, .02), (-.3, -.42, .85, -.42)],
           'cha': [(-.9, .66, .9, .66), (-.35, .9, -.35, .46), (.35, .9, .35, .46), (0, .46, -.9, -.06), (0, .46, .9, -.06), (-.5, -.14, .5, -.14), (0, .12, 0, -.92), (-.3, -.38, -.6, -.76), (.3, -.38, .6, -.76)],
           'mizu': [(0, .9, 0, -.85), (0, -.85, -.25, -.65), (-.8, .4, -.2, .4), (-.2, .4, -.85, -.6), (.75, .62, .18, .2), (.08, .32, .92, -.65)]}


def brush(name, f, w=.2, tint=INK, mat=PLAIN):
    """a character in brush strokes; f(u, v) maps the unit square (-1..1) onto a surface"""
    if S.lod: return
    for i, (a, b, c, d) in enumerate(STROKES[name]):
        t = np.linspace(0, 1, 4)[:, None]; p = A(a, b) + (A(c, d) - A(a, b)) * t; q = unit(A(c, d) - A(a, b)); nn = A(-q[1], q[0]); p[0] -= q * w * .3; p[-1] += q * w * .3; k = w * (1 if abs(q[1]) > abs(q[0]) else .74) * A(.42, .52, .46, .34)[:, None]
        L, R = p + nn * k, p - nn * k; grid(mat, np.array([[f(*x) for x in R], [f(*x) for x in L]]), sm=80, tint=tint, ao=0)


def crest(f, tint=(1.05, 1.02, .95), mat=PLAIN, far=False):
    """house mark: a ring round a six-petalled snow flower"""
    if S.lod and not far: return
    t = np.linspace(0, 2 * math.pi, 9 if S.lod else 25); grid(mat, np.array([[f(r * math.cos(a), r * math.sin(a)) for a in t] for r in (1., .84)]), sm=80, tint=tint, ao=.3)
    for i in range(6): a = i * math.pi / 3 + math.pi / 6; q = [(r * math.cos(a + b), r * math.sin(a + b)) for r, b in ((.1, 0), (.42, -.32), (.72, 0), (.42, .32))]; add(mat, [f(*x) for x in q], [(0, 1, 2), (0, 2, 3)], sm=80, tint=tint, ao=.3)


def gable(x0, x1, prof, th=.05, mat='tile_roof', tint=1.):
    """roof skin: closed slab along x whose section follows prof [(y, z)]"""
    p = np.asarray(prof, float); lo = p - A(0, th); sec = np.concatenate([p, lo[::-1]]); X = [x0, x1] if S.lod else np.linspace(x0, x1, max(2, round((x1 - x0) / .6) + 1)); P = np.array([np.c_[np.full(len(sec), x), sec] for x in X]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[sec, sec[:1]], axis=0).T))]; grid(mat, P, np.stack(np.meshgrid(l, X)[::-1], -1), wrap=True, sm=30, tint=tint)
    n = len(sec); m = len(p)
    for x, f in ((x0, -1), (x1, 1)): c = np.c_[np.full(n, x), sec]; T = np.array([t for i in range(m - 1) for t in ((i, i + 1, n - 2 - i), (i, n - 2 - i, n - 1 - i))])[:, ::f]; add(mat, c, T, c[T][..., 1:], sm=0, tint=tint)


def tiles(x0, x1, prof, pitch=.22, r=.045, mat='tile_roof', tint=1.):
    """rows of round cover tiles on both slopes (prof symmetrical), with their end discs at the eaves"""
    p = np.asarray(prof, float); m = len(p) // 2; n = max(1, round((x1 - x0) / pitch)); w = (x1 - x0) / n
    if S.lod: return
    for side in (p[:m + 1], p[::-1][:m + 1]):
        for i in range(n):
            x = x0 + (i + .5) * w; pts = np.c_[np.full(len(side), x), side + A(0, .008)]; e = unit(pts[0] - pts[1]); pts[0] = pts[0] + e * .035; tube(mat, pts, r, n=6, tint=tint); c = pts[0] + e * .006; tube(mat, [c - e * .012, c + e * .012], r * 1.22, n=8, tint=np.multiply(tint, 1.25))


def finish(path):
    """plain names for children (Blender numbers them), normals as int16, colours as float RGB so that tints above 1 survive the exporter's clipping (they were divided by CSCALE)"""
    import json, re, struct
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); blob = b[28 + n:]
    for q in [*j['nodes'], *j['meshes']]: q['name'] = re.sub(r'\.\d{3}$', '', q['name'])
    prims = [p for m in j['meshes'] for p in m['primitives']]; NO, CO = ({p['attributes'][k] for p in prims if k in p['attributes']} for k in ('NORMAL', 'COLOR_0')); out, views = bytearray(), []
    for i, a in enumerate(j['accessors']):
        v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); d = blob[o:o + v['byteLength']]; w = {'buffer': 0, 'byteOffset': len(out), **({'target': v['target']} if 'target' in v else {})}; cnt = a['count']
        if i in NO: q = np.frombuffer(d, '<f4', cnt * 3).reshape(-1, 3); r = np.zeros((cnt, 4), '<i2'); r[:, :3] = np.round(np.clip(q, -1, 1) * 32767); d = r.tobytes(); a.update(componentType=5122, normalized=True); w['byteStride'] = 8; a.pop('min', 0); a.pop('max', 0)
        elif i in CO: assert a['componentType'] == 5123; q = np.frombuffer(d, '<u2', cnt * 4).reshape(-1, 4)[:, :3] / 65535 * CSCALE; d = q.astype('<f4').tobytes(); a.update(componentType=5126, type='VEC3'); a.pop('normalized', 0); a.pop('min', 0); a.pop('max', 0)
        a.pop('byteOffset', 0); a['bufferView'] = len(views); w['byteLength'] = len(d); views.append(w); out += d; out += b'\0' * (-len(out) % 4)
    j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]
    for k in ('extensionsUsed', 'extensionsRequired'): j[k] = sorted({*j.get(k, []), 'KHR_mesh_quantization'})
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + bytes(out)); print(f'[final] {os.path.getsize(path) / 1e6:.2f} MB')


def cap(o, r, sq=(1, 1, 1), th=.04, deg=62, over=.012, seed=0, n=18, tilt=0.):
    """snow bonnet hugging an ellipsoid (heads, helmets, knobs), deg = how far down it reaches"""
    if S.lod: n = 7
    a = np.arange(n) / n * TAU_; D = math.radians(deg) * (1 + .13 * wob(np.cos(a) * 2, np.sin(a) * 2, seed) + tilt * np.sin(a)); rows = [(1.0, -.006), (1.03, over * .8), (.97, th * .55), (.8, th * .85), (.5, th), (.22, th * 1.05), (0, th * 1.06)] if not S.lod else [(1, 0), (.8, th * .8), (0, th)]
    P = np.array([np.stack([np.sin(D * f) * np.cos(a) * (r * sq[0] + d), np.sin(D * f) * np.sin(a) * (r * sq[1] + d), np.cos(D * f) * (r * sq[2] + d)], -1) for f, d in rows]) + A(*o); grid('snow_cap', P, wrap=True, sm=80, ao=.5)


TAU_ = 2 * math.pi
