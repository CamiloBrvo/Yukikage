"""Building blocks of trees.glb: branches (swept tubes with collars and root flare), snow (smooth union of lumps, meshed with OpenVDB), leaf cards cut to
their picture, ray-traced occlusion, LODs and the GLB writer. Blender space, z up."""
import bpy, os, math, json, struct, numpy as np, openvdb
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import trees_tex as T
A = np.array; UP = A([0, 0, 1.]); lerp = T.lerp; sstep = T.sstep
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def pol(az, el=0.): return A([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
def vnoise(P, f, seed=0):
    q = P * f + seed * 17.31; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); o = 0
    for c in range(8): k = A([c & 1, c >> 1 & 1, c >> 2 & 1]); h = np.sin((i + k) @ A([127.1, 311.7, 74.7]) + seed) * 43758.5453; h = h - np.floor(h); o = o + (h * 2 - 1) * np.prod(np.where(k, t, 1 - t), 1)
    return o

class Buf:
    """indexed triangles: position, uv, normal, colour, wind"""
    def __init__(s): s.q = [[] for _ in range(6)]; s.n = 0
    def add(s, P, F, UV, N, C, W=0.):
        P = np.asarray(P, float); n = len(P)
        for l, a in zip(s.q, (P, np.asarray(F, int).reshape(-1, 3) + s.n, np.asarray(UV, float), N, np.broadcast_to(np.asarray(C, float), (n, 3)), np.broadcast_to(np.asarray(W, float), (n,)))): l.append(a)
        s.n += n
    def get(s): return [np.concatenate(a) for a in s.q]
    def tris(s): return sum(len(f) for f in s.q[1])

def path(p, az, el, L, n, rng, bend=0., wob=.12, tip=0.):
    """curved branch axis; bend = total change of elevation, tip = extra lift over the last third"""
    P = [A(p, float)]; a, e = az, el; da = rng.normal(0, wob)
    for i in range(n - 1): t = i / (n - 1); P.append(P[-1] + pol(a, e) * L / (n - 1)); da = .55 * da + rng.normal(0, wob); a += da; e += bend / (n - 1) + rng.normal(0, wob * .6) + (tip * 3 / (n - 1) if t > .66 else 0)
    return A(P)
def smooth(P, R, step):
    P, R = A(P, float), A(R, float); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(2, int(math.ceil(c[-1] / step)) + 1)
    if m < len(P): ix = np.unique([int(np.abs(c - x).argmin()) for x in np.linspace(0, c[-1], m)]); P, R = P[ix], R[ix]          # coarse LOD: fewer control points
    Pe = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); X, W = [], []
    for i in range(1, len(Pe) - 2):
        n = max(1, int(round(np.linalg.norm(Pe[i + 1] - Pe[i]) / step))); t = np.arange(n)[:, None] / n; a, b, c, d = Pe[i - 1:i + 3]
        X.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)); W.append(lerp(R[i - 1], R[i], t[:, 0]))
    return np.vstack(X + [P[-1:]]), np.concatenate(W + [R[-1:]])
def at(P, t): k = np.clip(t, 0, 1) * (len(P) - 1); j = min(int(k), len(P) - 2); return lerp(P[j], P[j + 1], k - j), unit(P[j + 1] - P[j])
def frames(P):
    d = np.diff(P, axis=0); t = unit(np.vstack([d[:1], d[:-1] + d[1:], d[-1:]])); n = [unit(np.cross(np.cross(t[0], UP if abs(t[0][2]) < .8 else A([1., 0, 0])), t[0]))]
    for i in range(1, len(P)): n.append(unit(n[-1] - t[i] * (n[-1] @ t[i])))
    return t, A(n), np.cross(t, A(n)), np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))])

class Branch:
    def __init__(s, P, r0, r1, level, collar=1.5, snow=1., pw=.8, tint=(1, 1, 1), lobes=0, flare=0., knob=.05, parent_r=0.):
        s.P, s.level, s.snow, s.tint, s.lobes, s.flare, s.knob = A(P, float), level, snow, tint, lobes, flare, knob; n = len(s.P); t = np.linspace(0, 1, n); L = np.linalg.norm(np.diff(s.P, axis=0), axis=1).sum(); s.R = lerp(r0, r1, t ** pw)
        if parent_r: s.R = s.R * (1 + (collar - 1) * np.exp(-(t * L / (parent_r * 1.1)) ** 2 * .7)); near = t * L < parent_r * 1.05; s.R = np.where(near, np.minimum(s.R, max(parent_r * .80, r1)), s.R)          # never pokes out on the other side of the parent
        s.seed = float(abs(s.P[0].sum() * 7.7 + s.P[-1].sum() * 3.1) % 97); s.L = L; s.pr = parent_r
def tube(buf, b, sides, step, wind, own=False):
    P, R = smooth(b.P, b.R, step); t, n, bn, s = frames(P); m = len(P); th = np.linspace(0, 2 * math.pi, sides + 1); circ = 2 * math.pi * max(R.max() * .8, .01); rep = (max(1, round(circ / 1.0)) if own else max(1, round(circ / 2))) if R.max() > .13 else circ / 2 * 1.5
    c, si = np.cos(th), np.sin(th); D = n[:, None] * c[None, :, None] + bn[:, None] * si[None, :, None]; rad = np.repeat(R[:, None], sides + 1, 1); z = s[:, None]
    if b.lobes: rad = rad * (1 + b.flare * np.exp(-np.maximum(z - .1, 0) / (R[0] * 1.5)) * (.45 + .55 * np.cos(b.lobes * th + 1.3 * np.sin(th + b.seed)))[None] + .10 * np.cos(2 * th + z * .8 + b.seed) + .05 * np.cos(5 * th - z * 1.1 + b.seed))
    elif sides > 5: rad = rad * (1 + .08 * np.cos(2 * th + z * 1.6 + b.seed))
    X = P[:, None] + D * rad[..., None]; kn = vnoise(X[:, :-1].reshape(-1, 3), 2.2, 3).reshape(m, sides) * b.knob * (sides > 5); kn = np.hstack([kn, kn[:, :1]]); X = X + D * (kn * (R[:, None] / .3) ** .5)[..., None]; X = X.reshape(-1, 3)
    F = [(i * (sides + 1) + j, i * (sides + 1) + j + 1, (i + 1) * (sides + 1) + j + 1, (i + 1) * (sides + 1) + j) for i in range(m - 1) for j in range(sides)]; F = A([(a, b_, c_) for a, b_, c_, d in F] + [(a, c_, d) for a, b_, c_, d in F]); N = vnormals(X, F); g = N.reshape(m, sides + 1, 3); e = unit(g[:, 0] + g[:, -1]); g[:, 0] = g[:, -1] = e
    UV = np.stack([np.tile(th / (2 * math.pi) * rep, (m, 1)), np.repeat(s[:, None] / 2, sides + 1, 1)], -1).reshape(-1, 2) + b.seed; C = b.tint(X) if callable(b.tint) else np.tile(A(b.tint, float), (len(X), 1)); buf.add(X, F, UV - np.floor(UV.min(0)), g.reshape(-1, 3), C, wind(X))
def vnormals(P, F):
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; n = np.cross(b - a, c - a); N = np.zeros_like(P)
    for j in range(3): np.add.at(N, F[:, j], n)
    return unit(N)
SNOWC = lambda N: lerp(A([.66, .76, .92]), A([1., 1, 1]), sstep(-.35, .55, N[:, 2])[:, None])
def ridge(buf, b, step, wind, prof=5, w=1.15, h0=.035, cover=1., minflat=.42):
    """snow lying along the upper side of a branch: rounded, a little wider than the wood, thinner where the branch is steep, broken by gaps"""
    P, R = smooth(b.P, b.R, step); t, _, _, s = frames(P); m = len(P)
    if m < 2: return
    fl = np.sqrt(np.clip(1 - t[:, 2] ** 2, 0, 1)); minflat = max(minflat, .72) if b.level == 0 else minflat; nz = vnoise(P + b.seed, 2.4, 5); k = sstep(minflat, minflat + .45, fl) * np.clip(1.0 + .75 * nz - (1 - cover) * 1.6, 0, 1.5) * b.snow; k *= sstep(b.pr * .55, b.pr * 1.9 + .02, s) if b.pr else 1.; k[-1] *= .15; w = w * (.86 if b.level > 1 else 1.); side = unit(np.cross(t, UP)); up = unit(np.cross(side, t)); th = np.linspace(0, math.pi, prof); hw = R * w + .012; H = (h0 + .55 * np.sqrt(R * .06)) * k; hw = hw * np.clip(k * 1.7, .12, 1)
    X = P[:, None] + side[:, None] * (np.cos(th)[None] * hw[:, None])[..., None] + up[:, None] * (R[:, None] * .35 * (1 - np.sin(th)[None] * .4) + np.sin(th)[None] ** .8 * (H + R * .75)[:, None])[..., None]; live = k > .03; X = X.reshape(-1, 3); F = []
    for i in range(m - 1):
        if live[i] or live[i + 1]:
            for j in range(prof - 1): a = i * prof + j; F += [(a, a + 1, a + prof + 1), (a, a + prof + 1, a + prof)]
    if not F: return
    F = A(F); vid, inv = np.unique(F, return_inverse=True); X = X[vid]; F = inv.reshape(-1, 3); N = vnormals(X, F)
    if (N[:, 2].mean() < 0): F = F[:, ::-1]; N = -N
    a = np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1) > 1e-7; F = F[a]; buf.add(X, F, X[:, :2] / 4 + X[:, 2:] * .1, unit(N + UP * .25), SNOWC(N), wind(X))

class Snow:
    """smooth union of flattened lumps (centre, radii along/across/up, yaw, pitch)"""
    def __init__(s, B=None): s.B = [] if B is None else list(B)
    def lump(s, c, a, b, h, yaw=0., pitch=0.): s.B.append((A(c, float), a, b, h, yaw, pitch))
    def mesh(s, h=.07, k=.055, amp=.035, freq=2.6):
        lo = np.min([b[0] - max(b[1:4]) * 1.15 for b in s.B], 0) - 4 * h; hi = np.max([b[0] + max(b[1:4]) * 1.15 for b in s.B], 0) + 4 * h; n = np.ceil((hi - lo) / h).astype(int) + 1; acc = np.zeros(n, np.float32)
        for c, a, b, z, yaw, pit in s.B:
            r = max(a, b, z) * 1.1 + 3 * h; i0 = np.clip(np.floor((c - r - lo) / h).astype(int), 0, n - 1); i1 = np.clip(np.ceil((c + r - lo) / h).astype(int) + 1, 1, n); G = np.stack(np.meshgrid(*[lo[j] + h * np.arange(i0[j], i1[j]) for j in range(3)], indexing='ij'), -1) - c
            cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pit), math.sin(pit); X = A([cy * cp, sy * cp, sp]); Y = A([-sy, cy, 0]); Z = np.cross(X, Y); q = np.stack([G @ X, G @ Y, G @ Z], -1); q[..., 2] = np.where(q[..., 2] < 0, q[..., 2] * 1.9, q[..., 2]); rr = A([a, b, z]); k0 = np.linalg.norm(q / rr, axis=-1); k1 = np.linalg.norm(q / rr ** 2, axis=-1) + 1e-9; d = k0 * (k0 - 1) / k1
            sl = tuple(slice(i0[j], i1[j]) for j in range(3)); acc[sl] += np.exp(np.clip(-d / k, -60, 40))
        sd = np.where(acc > 1e-9, -k * np.log(np.maximum(acc, 1e-9)), 4 * h); I = np.argwhere(sd < 3 * h); Q = lo + I * h; J = tuple(I.T); sd[J] += amp * vnoise(Q, freq, 2) + amp * .4 * vnoise(Q, freq * 2.3, 4)
        g = openvdb.FloatGrid(4 * h); g.copyFromArray(np.clip(sd, -4 * h, 4 * h).astype(np.float32), tolerance=0.); P, q = g.convertToQuads(isovalue=0.); P = lo + np.asarray(P, float) * h; q = np.asarray(q); F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        vol = np.einsum('ij,ij->i', P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]])).sum(); s.hi = (P, F[:, ::-1]) if vol < 0 else (P, F); return s.hi
    def lod(s, target):
        P, F = s.hi; out = decimate(P, F, target); return out
    def soft(s, P):
        """normals of the fine mesh at the points of a reduced one: few triangles, still round"""
        if not hasattr(s, 'kd'):
            X, F = s.hi; s.nh = vnormals(X, F); s.kd = KDTree(len(X))
            for i, x in enumerate(X): s.kd.insert(x, i)
            s.kd.balance()
        return unit(A([np.mean([s.nh[i] for _, i, _ in s.kd.find_n(p, 4)], 0) for p in P]))
def decimate(P, F, target):
    me = bpy.data.meshes.new('d'); me.from_pydata(P.tolist(), [], F.tolist()); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, target / len(F)); md.use_collapse_triangulate = True; bpy.context.view_layer.update()
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); X = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', X); t = np.empty(len(e.loops), np.int32); e.loops.foreach_get('vertex_index', t); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); X, t = X.reshape(-1, 3), t.reshape(-1, 3); a = np.linalg.norm(np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]), axis=1) > 1e-6; return X, t[a]

def hat(buf, c, a, b, h, yaw, pitch, wind, n=6, seed=0.):
    """far LOD of a snow lump: a low dome, open below"""
    th = np.arange(n) / n * 2 * math.pi + seed; k = 1 + .16 * np.cos(2 * th + seed * 3); X = np.stack([np.cos(th) * a * k, np.sin(th) * b * k, np.full(n, -h * .25)], -1); X = np.vstack([X, [[a * .08, 0, h]]]); X[:, 2] += X[:, 0] * math.tan(pitch); cy, sy = math.cos(yaw), math.sin(yaw); R = A([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1.]]); N = unit(np.vstack([np.stack([np.cos(th) * .8, np.sin(th) * .8, np.full(n, .5)], -1), [[0, 0, 1.]]])) @ R.T; W = X @ R.T + c
    C = np.vstack([np.tile(A([[.78, .86, .97]]), (n, 1)), [[1, 1, 1.]]]); buf.add(W, [(i, (i + 1) % n, n) for i in range(n)], W[:, :2] / 4, N, C, wind(W))
def dome(buf, c, a, b, h, yaw, pitch, wind, n=5, seed=0.):
    """rounder far lump for wide cushions: rim, shoulder ring and flat top (3n - 2 triangles)"""
    th = np.arange(n) / n * 2 * math.pi + seed; k = 1 + .14 * np.cos(2 * th + seed * 3); r1 = np.stack([np.cos(th) * a * k, np.sin(th) * b * k, np.full(n, -h * .2)], -1); t2 = th + math.pi / n; r2 = np.stack([np.cos(t2) * a * .52, np.sin(t2) * b * .52, h * (.84 + .15 * np.cos(t2 * 2 + seed))], -1); X = np.vstack([r1, r2]); X[:, 2] += X[:, 0] * math.tan(pitch); cy, sy = math.cos(yaw), math.sin(yaw); R = A([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1.]]); N = unit(np.vstack([np.stack([np.cos(th), np.sin(th), np.full(n, .45)], -1), np.stack([np.cos(t2) * .4, np.sin(t2) * .4, np.ones(n)], -1)])) @ R.T; W = X @ R.T + c
    F = [f for i in range(n) for f in ((i, (i + 1) % n, n + i), ((i + 1) % n, n + (i + 1) % n, n + i))] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]; buf.add(W, F, W[:, :2] / 4, N, np.vstack([np.tile(A([[.72, .82, .96]]), (n, 1)), np.ones((n, 3))]), wind(W))
PROF = {}
def profile(cell, segs):
    """lower and upper limit of the picture at segs+1 stations, so that cards carry little empty area"""
    if (cell, segs) not in PROF:
        a, u0, v0, u1, v1 = T.cell_rect(cell); im = PROF.setdefault(a, np.load(os.path.join(T.OUT, f'leaf_{a}_a.npy'))); n = im.shape[0]; c = im[int(round(v0 * n)):int(round(v1 * n)), int(round(u0 * n)):int(round(u1 * n))] > 60; h, w = c.shape; lo, hi = np.full(w, .5), np.full(w, .5)
        for x in range(w): y = np.nonzero(c[:, x])[0]; lo[x], hi[x] = (y[0] / h, (y[-1] + 1) / h) if len(y) else (.5, .5)
        cols = np.nonzero(c.any(0))[0]; end = min(1, (cols[-1] + 2) / w); st = np.linspace(0, end, segs + 1); L, H = [], []
        for i in range(segs + 1): x0, x1 = int(max(0, st[i] - end / segs) * w), int(min(1, st[i] + end / segs) * w); ok = slice(x0, max(x1, x0 + 1)); L.append(lo[ok].min()); H.append(hi[ok].max())
        PROF[(cell, segs)] = st, np.clip(A(L) - .008, 0, 1), np.clip(A(H) + .008, 0, 1)
    return PROF[(cell, segs)]
class Card:
    """a picture of a twig: root o, direction d, roll around it, L metres long. centre = middle of its cushion for the soft normals"""
    __slots__ = 'cell o d roll L droop centre tint w0 w1 pr flip kind drop'.split()
    def __init__(s, cell, o, d, L, roll=0., droop=.0, centre=None, tint=(1, 1, 1), w=(0., .25), pr=0., flip=False, kind='card', drop=.4): s.kind, s.drop = kind, drop; s.cell, s.o, s.d, s.L, s.roll, s.droop, s.centre, s.tint, s.w0, s.w1, s.pr, s.flip = cell, A(o, float), unit(A(d, float)), L, roll, droop, centre, A(tint, float), w[0], w[1], pr, flip
def put_card(buf, c, segs, wind, scale=1., root=.62, soft=.75):
    st, lo, hi = profile(c.cell, segs); _, u0, v0, u1, v1 = T.cell_rect(c.cell); L = c.L * scale; H = L * T.aspect(c.cell); vs = T.STEM.get(c.cell, .5); side = unit(np.cross(c.d, UP)) if abs(c.d[2]) < .97 else A([1., 0, 0]); up = unit(np.cross(side, c.d)); cu = up * math.cos(c.roll) + side * math.sin(c.roll)
    o = c.o - c.d * L * (1 - 1 / scale) * .5; ax = o + c.d * (st * L)[:, None] - UP * (c.droop * L * st ** 2)[:, None]; k = segs + 1; sg = -1 if c.flip else 1; X = np.vstack([ax + cu * ((lo - vs) * H * sg)[:, None], ax + cu * ((hi - vs) * H * sg)[:, None]]); uv = np.vstack([np.stack([u0 + (u1 - u0) * st, v0 + (v1 - v0) * v], -1) for v in (lo, hi)])
    F = A([(i, i + 1, k + i + 1) for i in range(segs)] + [(i, k + i + 1, k + i) for i in range(segs)])
    # soft crown normals: outwards, never steeper than 30 degrees, or the engine's snow dusting would bleach whole cards. Front side = the outer / upper side
    q = X - (c.centre if c.centre is not None else c.o - UP * .5); h = q * A([1, 1, 0]) + A([c.d[0], c.d[1], 0]) * L * .35; y = np.clip(.24 + .26 * unit(q)[:, 2:] * soft / .75, .02, .48); N = unit(h) * np.sqrt(1 - y * y) + UP * y
    if (np.cross(X[1] - X[0], X[k] - X[0]) + 0) @ (N.mean(0) + UP * .5) < 0: F = F[:, ::-1]
    f = lerp(root, 1., np.clip(np.concatenate([st, st]) * 1.3, 0, 1)); buf.add(X, F, uv, N, c.tint * f[:, None], np.clip(wind(X) + lerp(c.w0, c.w1, np.concatenate([st, st])), 0, 1))
def soft_normal(X, mid, out, up=.24):
    q = X - mid; h = q * A([1, 1, 0]) + out; y = np.clip(up + .26 * unit(q)[:, 2:], .02, .48); return unit(h) * np.sqrt(1 - y * y) + UP * y
def put_fold(buf, c, segs, wind, scale=1., root=.62):
    """a frond seen from above, folded along its rib like a low roof: it keeps a width from every side"""
    st, lo, hi = profile(c.cell, segs); _, u0, v0, u1, v1 = T.cell_rect(c.cell); L = c.L * scale; H = L * T.aspect(c.cell); side = unit(np.cross(c.d, UP)) if abs(c.d[2]) < .97 else A([1., 0, 0]); up = unit(np.cross(side, c.d)); side, up = side * math.cos(c.roll) + up * math.sin(c.roll), up * math.cos(c.roll) - side * math.sin(c.roll)
    ax = c.o + c.d * (st * L)[:, None] - UP * (c.droop * L * st ** 2)[:, None]; k = segs + 1; P, U = [], []
    for v in (lo, np.full(k, .5), hi): w = (v - .5) * H; P.append(ax - side * w[:, None] - up * (np.abs(w) * c.drop)[:, None]); U.append(np.stack([u0 + (u1 - u0) * st, v0 + (v1 - v0) * v], -1))
    X = np.vstack(P); F = A([f for j in (0, 1) for i in range(segs) for f in ((j * k + i, j * k + i + 1, (j + 1) * k + i + 1), (j * k + i, (j + 1) * k + i + 1, (j + 1) * k + i))]); mid = c.centre if c.centre is not None else c.o - UP * .5; N = soft_normal(X, mid, A([c.d[0], c.d[1], 0]) * L * .35, .30)
    if np.cross(X[F[0][1]] - X[F[0][0]], X[F[0][2]] - X[F[0][0]]) @ up < 0: F = F[:, ::-1]
    t = np.tile(st, 3); buf.add(X, F, np.vstack(U), N, c.tint * lerp(root, 1., np.clip(t * 1.3, 0, 1))[:, None], np.clip(wind(X) + lerp(c.w0, c.w1, t), 0, 1))
def put_tuft(buf, c, n, fans, wind, scale=1.):
    """needles around the end of a shoot: a cupped star of n triangles along c.d plus `fans` pictures of the same shoot from the side"""
    L = c.L * scale; t = unit(np.cross(c.d, A([.31, .77, .55]))); b = np.cross(c.d, t); th = np.arange(n) / n * 2 * math.pi + c.roll; mid = c.centre if c.centre is not None else c.o - UP * .5; out = A([c.d[0], c.d[1], 0]) * L * .6; w = c.w1
    _, u0, v0, u1, v1 = T.cell_rect(c.cell); D = np.cos(th)[:, None] * t + np.sin(th)[:, None] * b; X = np.vstack([c.o + D * L * .5 + c.d * L * .17, [c.o - c.d * L * .02]]); uv = np.vstack([np.stack([(u0 + u1) / 2 + np.cos(th) * (u1 - u0) * .497, (v0 + v1) / 2 + np.sin(th) * (v1 - v0) * .497], -1), [((u0 + u1) / 2, (v0 + v1) / 2)]])
    F = [(i, (i + 1) % n, n) for i in range(n)]; f = np.append(np.ones(n), .80); buf.add(X, F, uv, soft_normal(X, mid, out, .30), c.tint * f[:, None], np.clip(wind(X) + w * np.append(np.ones(n), .5), 0, 1))
    for i in range(fans):
        cell = f'tuft{(int(c.pr * 997) + i) % 2}'; _, u0, v0, u1, v1 = T.cell_rect(cell); a = c.roll + 1.1 + i * math.pi / 2; e = t * math.cos(a) + b * math.sin(a); o = c.o - c.d * L * .26; l = L * .98; X = A([o - e * l / 2, o + c.d * l - e * l / 2, o + c.d * l + e * l / 2, o + e * l / 2]); F = A([(0, 1, 2), (0, 2, 3)]); N = soft_normal(X, mid, out, .24)
        if np.cross(X[1] - X[0], X[2] - X[0]) @ N.mean(0) < 0: F = F[:, ::-1]
        buf.add(X, F, A([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), N, np.outer((.68, 1.05, 1.05, .68), c.tint), np.clip(wind(X) + w * A([.3, 1, 1, .3]), 0, 1))
def disc(buf, c, d, r, wind, cols, n=14, wob=.08, seed=0.):
    """cut end of a stem: growth rings painted with COLOR_0 on the plain patch"""
    t = unit(np.cross(d, A([.31, .77, .55]))); b = np.cross(d, t); th = np.arange(n) / n * 2 * math.pi; k = 1 + wob * np.cos(3 * th + seed); m = len(cols); X = [A(c, float)[None]]; C = [A(cols[0])[None]]
    for j in range(1, m): X.append(c + (np.cos(th)[:, None] * t + np.sin(th)[:, None] * b) * (r * k * j / (m - 1))[:, None]); C.append(np.tile(A(cols[j]), (n, 1)))
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [f for j in range(m - 2) for i in range(n) for f in ((1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n), (1 + j * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n))]; X = np.vstack(X); buf.add(X, F, np.tile(A([.875, T.SH / 4]), (len(X), 1)), np.tile(d, (len(X), 1)), np.vstack(C), wind(X))
def lumpmesh(buf, c, rx, ry, rz, yaw, wind, tint, nu=8, nv=4, patch='needles', seed=0., pitch=0.):
    """opaque dark cushion that fills a pad behind the cards"""
    th = np.linspace(0, 2 * math.pi, nu + 1); ph = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); X = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.repeat(np.sin(ph)[:, None], nu + 1, 1)], -1).reshape(-1, 3); k = 1 + .22 * np.cos(3 * np.tile(th, nv + 1) + seed) * np.cos(np.repeat(ph, nu + 1)); V = X * A([rx, ry, rz]) * k[:, None]; V[:, 2] += V[:, 0] * math.tan(pitch); cy, sy = math.cos(yaw), math.sin(yaw); R = A([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1.]])
    F = [(i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1) for i in range(1, nv) for j in range(nu)] + [(i * (nu + 1) + j, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j) for i in range(nv - 1) for j in range(nu)]; W = V @ R.T + c; a, b = T.PATCH[patch]; u = np.tile(th / (2 * math.pi), nv + 1); v = np.repeat(np.linspace(0, 1, nv + 1), nu + 1); uv = np.stack([(a + (b - a) * (.04 + .92 * u)) / 2, T.SH / 2 * (.06 + .88 * v)], -1); N = unit((X / A([rx, ry, rz])) @ R.T); buf.add(W, F, uv, unit(N * A([1, 1, .6])), np.outer(np.clip(.80 + .20 * N[:, 2], .5, 1), tint), wind(W))
def patch_uv(name, u, v): a, b = T.PATCH[name]; return np.stack([(a + (b - a) * u) / 2, T.SH / 2 * v], -1)

def fib(n): i = np.arange(n) + .5; z = np.sqrt(1 - i / n); ph = i * 2.399963; r = np.sqrt(1 - z * z); return np.stack([r * np.cos(ph), r * np.sin(ph), z], -1)
def occlude(bufs, occ, dist=1.1, n=20, strength=.8, floor=.34):
    """multiplies ray-traced occlusion into the colours of the given buffers"""
    P, F, k = [], [], 0
    for b in occ: X, f = b[0], b[1]; P.append(X); F.append(f + k); k += len(X)
    P.append(A([[-40, -40, 0], [40, -40, 0], [40, 40, 0], [-40, 40, 0.]])); F.append(A([[k, k + 1, k + 2], [k, k + 2, k + 3]])); tree = BVHTree.FromPolygons(np.concatenate(P).tolist(), np.concatenate(F).tolist()); H = fib(n)
    for b in bufs:
        if not b.n: continue
        X, _, _, N, C, _ = b.get(); t = unit(np.cross(N, np.where(np.abs(N[:, 2:]) < .9, UP, A([1., 0, 0])))); bi = np.cross(N, t); o = np.ones(len(X))
        for i in range(len(X)):
            if X[i, 2] < -.02: o[i] = .6; continue
            s = 0.; p = Vector(X[i] + N[i] * .025)
            for d in H @ np.stack([t[i], bi[i], N[i]]): h = tree.ray_cast(p, Vector(d), dist); s += 0 if h[0] is None else 1 - (h[3] / dist) ** 1.3
            o[i] = max(floor, 1 - strength * s / n)
        b.q[4] = [C * o[:, None]]

def solid(P, R, sides=5):
    """closed prism chain for the collision mesh"""
    t, n, b, _ = frames(A(P)); th = np.arange(sides) / sides * 2 * math.pi; X = np.vstack([p + (nn * np.cos(th)[:, None] + bb * np.sin(th)[:, None]) * r for p, nn, bb, r in zip(P, n, b, R)] + [P[:1], P[-1:]]); m = len(P); F = []
    for i in range(m - 1):
        for j in range(sides): a, c = i * sides + j, i * sides + (j + 1) % sides; F += [(a, c, c + sides), (a, c + sides, a + sides)]
    for j in range(sides): F += [(m * sides, (j + 1) % sides, j), (m * sides + 1, (m - 1) * sides + j, (m - 1) * sides + (j + 1) % sides)]
    return X, A(F)

def write_glb(out, nodes, images):
    """nodes: [(name, {material: (P, F, UV, N, C, W)})], images: {material: webp bytes}. 8-bit normals and colours (KHR_mesh_quantization)"""
    B = bytearray(); js = dict(asset=dict(version='2.0', generator='yukikage trees.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071), dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], extensionsUsed=['EXT_texture_webp', 'KHR_mesh_quantization'], extensionsRequired=['EXT_texture_webp', 'KHR_mesh_quantization'])
    def view(b, target=None, stride=None):
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); B.extend(b); v.update({k: x for k, x in (('target', target), ('byteStride', stride)) if x}); js['bufferViews'].append(v); return len(js['bufferViews']) - 1
    def acc(a, ct, ty, target=34962, norm=False, mm=False, stride=None):
        d = dict(bufferView=view(a.tobytes(), target, stride), componentType=ct, count=len(a), type=ty); norm and d.update(normalized=True); mm and d.update(min=[float(x) for x in a.min(0)], max=[float(x) for x in a.max(0)]); js['accessors'].append(d); return len(js['accessors']) - 1
    mats = {}
    def material(m):
        if m not in mats:
            def tex(k): js['images'].append(dict(name=k, mimeType='image/webp', bufferView=view(images[k]))); js['textures'].append(dict(sampler=int(k.startswith('bark_')), name=k, extensions=dict(EXT_texture_webp=dict(source=len(js['images']) - 1)))); return dict(index=len(js['textures']) - 1)
            d = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.9))
            if m in images: d['pbrMetallicRoughness']['baseColorTexture'] = tex(m)
            if m + '_nrm' in images: d['normalTexture'] = tex(m + '_nrm')
            if m.startswith('leaf_'): d.update(alphaMode='MASK', alphaCutoff=.5, doubleSided=True)
            js['materials'].append(d); mats[m] = len(js['materials']) - 1
        return mats[m]
    gy = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], -1)
    for name, parts in nodes:
        kids = []
        for m, (P, F, UV, N, C, W) in parts.items():
            nv = len(P); at_ = dict(POSITION=acc(gy(P).astype('<f4'), 5126, 'VEC3', mm=True)); 
            if m != 'col': n8 = np.zeros((nv, 4), np.int8); n8[:, :3] = np.round(gy(N) * 127); c8 = np.full((nv, 4), 255, np.uint8); c8[:, :3] = np.round(np.clip(C, 0, 1) * 255); at_.update(NORMAL=acc(n8, 5120, 'VEC3', norm=True, stride=4), TEXCOORD_0=acc(np.round(np.clip(UV * A([1, -1]) + A([0, 1]), 0, 1) * 65535).astype('<u2'), 5123, 'VEC2', norm=True) if m.startswith('leaf_') else acc((UV * A([1, -1]) + A([0, 1])).astype('<f4'), 5126, 'VEC2'), COLOR_0=acc(c8, 5121, 'VEC4', norm=True), _WIND=acc(W.astype('<f4'), 5126, 'SCALAR'))
            pr = dict(attributes=at_, indices=acc(F.ravel().astype('<u2' if nv < 65535 else '<u4'), 5123 if nv < 65535 else 5125, 'SCALAR', 34963), mode=4)
            if m != 'col': pr['material'] = material(m)
            js['meshes'].append(dict(name=f'{name}_{m}', primitives=[pr])); js['nodes'].append(dict(name=f'{name}_{m}', mesh=len(js['meshes']) - 1)); kids.append(len(js['nodes']) - 1)
        js['nodes'].append(dict(name=name, children=kids)); js['scenes'][0]['nodes'].append(len(js['nodes']) - 1)
    while len(B) % 4: B.append(0)
    js['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); tmp = out + '.tmp'
    with open(tmp, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B)
    os.replace(tmp, out); print(f'[export] {out} {os.path.getsize(out) / 1e6:.2f} MB')
def webp(name, q=90, size=0):
    import tempfile; sc = bpy.context.scene; im = bpy.data.images.load(os.path.join(T.OUT, name + '.png')); size and im.scale(size, size); al = name.startswith('leaf_') and not name.endswith('_nrm'); st = sc.render.image_settings; st.file_format = 'WEBP'; st.color_mode = 'RGBA' if al else 'RGB'; st.quality = q; sc.view_settings.view_transform = 'Standard'; f = os.path.join(tempfile.gettempdir(), f'{name}_{os.getpid()}.webp'); im.save_render(f, scene=sc); b = open(f, 'rb').read(); os.remove(f); print(f'[texture] {name} {len(b) // 1024} KB'); return b
