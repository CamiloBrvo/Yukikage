"""Geometry kit for the landmarks: a numpy mesh collector (beams, prisms, lathes, sweeps, grids), modelled snow, curved Japanese roofs and bracket sets.
Blender axes: +Z up, front = -Y. Everything is written straight into arrays, then finish() makes one multi-material object with AO in 'Color'."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import common as C

V = lambda *a: np.array(a, float)
UP = V(0, 0, 1)
def unit(v): return v / (np.linalg.norm(v) + 1e-12)
def rotz(deg, t=(0, 0, 0)):
    a = math.radians(deg); M = np.eye(4); M[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; M[:3, 3] = t; return M
def move(x=0, y=0, z=0): return rotz(0, (x, y, z))
def mirror(ax): M = np.eye(4); M[ax, ax] = -1; return M
def noise(x, y, s=1., seed=0.):
    """smooth, cheap, about -1..1"""
    x, y = np.asarray(x, float) / s + seed * 1.7, np.asarray(y, float) / s - seed * 2.3
    return (np.sin(x * 1.9 + 1.3 * np.sin(y * 1.1 + seed)) + np.sin(y * 2.3 + 1.1 * np.sin(x * 1.7 - seed)) + .6 * np.sin(x * 4.3 + y * 3.1 + seed) + .4 * np.sin(x * 7.1 - y * 5.7)) / 3
def paint(hexa, base='plaster_white', k=1.):
    """tint that turns the base material into this sRGB colour"""
    a, b = C.lin(hexa), C.lin(C.SHARED[base][0]); return np.array([min(1., k * x / y) for x, y in zip(a, b)])


class Kit:
    def __init__(s, q=0, seed=1): s.m = {}; s.q = q; s.rng = np.random.default_rng(seed); s.M = np.eye(4); s.jit = .07; s.noao = set()

    # ---- raw
    def add(s, mat, v, faces, uv, tint=None, closed=True, flip=False):
        v = np.asarray(v, float); faces = [tuple(f) for f in faces]; uv = np.asarray(uv, float)
        if closed:                                                   # outward normals whatever the construction order
            o = v.mean(0); vol = 0.
            for f in faces:
                a = v[f[0]] - o
                for i in range(1, len(f) - 1): vol += np.dot(a, np.cross(v[f[i]] - o, v[f[i + 1]] - o))
            flip = vol < 0
        if (np.linalg.det(s.M[:3, :3]) < 0): flip = not flip
        if flip:
            out, k = [], 0; idx = np.arange(len(uv))
            for f in faces: idx[k:k + len(f)] = idx[k:k + len(f)][::-1]; out.append(f[::-1]); k += len(f)
            faces, uv = out, uv[idx]
        v = v @ s.M[:3, :3].T + s.M[:3, 3]
        t = np.ones(3) if tint is None else np.asarray(tint, float); t = np.tile(t, (len(v), 1)) if t.ndim == 1 else t
        if mat != 'snow_cap' and s.jit: t = t * (1 + s.rng.uniform(-s.jit, s.jit * .6))
        d = s.m.setdefault(mat, dict(v=[], f=[], uv=[], c=[], n=0)); n = d['n']; d['v'].append(v); d['f'] += [tuple(i + n for i in f) for f in faces]; d['uv'].append(uv); d['c'].append(t); d['n'] += len(v)
    def merge(s, o, M=np.eye(4)):
        fl = np.linalg.det(M[:3, :3]) < 0
        for mat, d in o.m.items():
            if not d['v']: continue
            v = np.concatenate(d['v']) @ M[:3, :3].T + M[:3, 3]; e = s.m.setdefault(mat, dict(v=[], f=[], uv=[], c=[], n=0)); n = e['n']; uv = np.concatenate(d['uv']); fs = d['f']
            if fl:
                idx, k = np.arange(len(uv)), 0
                for f in fs: idx[k:k + len(f)] = idx[k:k + len(f)][::-1]; k += len(f)
                uv = uv[idx]; fs = [f[::-1] for f in fs]
            e['v'].append(v); e['f'] += [tuple(i + n for i in f) for f in fs]; e['uv'].append(uv); e['c'].append(np.concatenate(d['c'])); e['n'] += len(v)
    def sub(s): k = Kit(s.q, int(s.rng.integers(1e6))); k.jit = s.jit; return k
    def tris(s): return sum(sum(len(f) - 2 for f in d['f']) for d in s.m.values())
    def sc(s, mat): return C.SHARED.get(mat, ('', 1.))[1]

    # ---- primitives
    def prism(s, mat, poly, a, b, S, T, tint=None, cuts=0, caps=(1, 1), skip=()):
        """extrudes the polygon [(s, t)] (in the frame S, T) from a to b; the grain runs along the extrusion"""
        poly = np.asarray(poly, float); a, b, S, T = (np.asarray(x, float) for x in (a, b, S, T)); n, R = len(poly), cuts + 2; k = s.sc(mat); L = np.linalg.norm(b - a); ring = poly[:, :1] * S + poly[:, 1:] * T
        v = np.concatenate([a + (b - a) * (i / (R - 1)) + ring for i in range(R)]); per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(poly, -1, 0) - poly, axis=1))]); ou, ov = s.rng.random(2) * 3; F, uv = [], []
        for i in range(R - 1):
            u0, u1 = (ou + L * i / (R - 1)) / k, (ou + L * (i + 1) / (R - 1)) / k
            for j in range(n):
                if j in skip: continue
                l = (j + 1) % n; F.append((i * n + j, i * n + l, (i + 1) * n + l, (i + 1) * n + j)); w0, w1 = (ov + per[j]) / k, (ov + per[j + 1]) / k; uv += [(u0, w0), (u0, w1), (u1, w1), (u1, w0)]
        # orientation is fixed here because skipped faces break the volume test
        ar = .5 * sum(poly[j][0] * poly[(j + 1) % n][1] - poly[(j + 1) % n][0] * poly[j][1] for j in range(n)); fl = (np.dot(np.cross(S, T), b - a) * ar) < 0
        if caps[0]: F.append(tuple(range(n))[::-1]); uv += [((ou + p[0]) / k, (ov + p[1]) / k) for p in poly[::-1]]
        if caps[1]: F.append(tuple((R - 1) * n + j for j in range(n))); uv += [((ou + p[0]) / k, (ov + p[1]) / k) for p in poly]
        s.add(mat, v, F, uv, tint, closed=False, flip=fl)
    def beam(s, mat, a, b, w, h, bev=.012, up=UP, tint=None, cuts=0, caps=(1, 1), end=None, endt=None, top=True, endw=1.0):
        """squared timber from a to b (axis = centre), w wide, h high along up. end = material of thin caps on the b end (and a end when end is a pair)"""
        a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); S = np.cross(d, up); S = unit(S) if np.linalg.norm(S) > 1e-6 else V(1, 0, 0); T = np.cross(S, d); x, y = w / 2, h / 2
        if s.q: bev = 0
        poly = [(-x, -y), (x, -y), (x, y), (-x, y)] if not bev else [(-x + bev, -y), (x - bev, -y), (x, -y + bev), (x, y - bev), (x - bev, y), (-x + bev, y), (-x, y - bev), (-x, -y + bev)]
        s.prism(mat, poly, a, b, S, T, tint, cuts, caps, skip=() if top else ((2,) if not bev else (4,)))
        if end and not s.q:
            for m, p, q in ((end, b, d),) if isinstance(end, str) else ((end[0], a, -d), (end[1], b, d)):
                if m: s.prism(m, [(X * x * endw * 1.05, Y * y * endw * 1.05) for X, Y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], p - q * .03, p + q * .006, S, T, endt, caps=(0, 1))
    def plate(s, mat, c, n, w, h, up=UP, tint=None):
        """single quad facing n (painted ends)"""
        n = unit(np.asarray(n, float)); S = np.cross(up, n); S = unit(S) if np.linalg.norm(S) > 1e-6 else V(1, 0, 0); T = np.cross(n, S); c = np.asarray(c, float); k = s.sc(mat); o = s.rng.random(2)
        s.add(mat, [c - S * w / 2 - T * h / 2, c + S * w / 2 - T * h / 2, c + S * w / 2 + T * h / 2, c - S * w / 2 + T * h / 2], [(0, 1, 2, 3)], [(o[0], o[1]), (o[0] + w / k, o[1]), (o[0] + w / k, o[1] + h / k), (o[0], o[1] + h / k)], tint, closed=False)
    def box(s, mat, c, size, bev=0, sub=0, tint=None, rz=0, faces='xXyYzZ'):
        """axis-aligned box; bev = chamfer on every edge, sub = maximum face size in metres (for AO on big faces)"""
        c, h = np.asarray(c, float), np.asarray(size, float) / 2; R = rotz(rz)[:3, :3]; k = s.sc(mat); o = s.rng.random(3) * 3
        if s.q: bev = 0
        for name, ax, sg in (('x', 0, -1), ('X', 0, 1), ('y', 1, -1), ('Y', 1, 1), ('z', 2, -1), ('Z', 2, 1)):
            if name not in faces: continue
            i, j = [(1, 2), (0, 2), (0, 1)][ax]; ni, nj = (max(1, round(2 * h[i] / sub)), max(1, round(2 * h[j] / sub))) if sub and not s.q else (1, 1)
            A, B = np.meshgrid(np.linspace(-h[i] + bev, h[i] - bev, ni + 1), np.linspace(-h[j] + bev, h[j] - bev, nj + 1), indexing='ij'); P = np.zeros((*A.shape, 3)); P[..., i], P[..., j], P[..., ax] = A, B, sg * h[ax]
            gu, gv = (A, B) if h[i] >= h[j] else (B, A); fl = np.dot(np.cross(np.eye(3)[i], np.eye(3)[j]), np.eye(3)[ax] * sg) < 0; s.grid(mat, P @ R.T + c, np.stack([(gu + o[0]) / k, (gv + o[1]) / k], -1), tint, flip=fl)
        if bev:
            for ax in range(3):
                i, j = [(1, 2), (0, 2), (0, 1)][ax]
                for a in (-1, 1):
                    for b in (-1, 1):
                        P = np.zeros((4, 3)); P[:, i] = [a * h[i], a * (h[i] - bev), a * (h[i] - bev), a * h[i]]; P[:, j] = [b * (h[j] - bev), b * h[j], b * h[j], b * (h[j] - bev)]; P[:, ax] = np.array([-1, -1, 1, 1]) * (h[ax] - bev)
                        n = np.cross(P[1] - P[0], P[2] - P[1]); q = P @ R.T + c; s.add(mat, q, [(0, 1, 2, 3)], [((P[z][ax] + o[0]) / k, (P[z][i] + o[1]) / k) for z in range(4)], tint, closed=False, flip=n[i] * a < 0)
            for a in (-1, 1):
                for b in (-1, 1):
                    for d in (-1, 1): e = V(a, b, d); P = np.array([e * (h - bev * (1 - np.eye(3)[x])) for x in range(3)]); s.add(mat, P @ R.T + c, [(0, 1, 2)], P[:, :2] / k, tint, closed=False, flip=a * b * d < 0)
    def frustum(s, mat, c, w0, w1, h, tint=None, d0=None, d1=None, rz=0, foot=.45, open=False):
        """bearing block (masu): lower part flares, upper part straight. c = bottom centre"""
        d0, d1 = d0 or w0, d1 or w1; R = rotz(rz)[:3, :3]; lv = [(w0, d0, 0), (w1, d1, h * foot), (w1, d1, h)] if not s.q and foot else [(w0, d0, 0), (w1, d1, h)]; v = np.array([(x * w / 2, y * d / 2, z) for w, d, z in lv for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) @ R.T + np.asarray(c, float); n = len(lv); k = s.sc(mat); F, uv = [], []
        for i in range(n - 1):
            for j in range(4): l = (j + 1) % 4; F.append((i * 4 + j, i * 4 + l, i * 4 + 4 + l, i * 4 + 4 + j)); uv += [(0, lv[i][2] / k), (w1 / k, lv[i][2] / k), (w1 / k, lv[i + 1][2] / k), (0, lv[i + 1][2] / k)]
        F += [] if open else [(3, 2, 1, 0), tuple((n - 1) * 4 + j for j in range(4))]; uv += [] if open else [(0, 0), (w1 / k, 0), (w1 / k, w1 / k), (0, w1 / k)] * 2; s.add(mat, v, F, uv, tint, closed=False)
    def lathe(s, mat, prof, c=(0, 0, 0), seg=12, tint=None, ax=None, uvr=None, caps=(1, 1)):
        """prof = [(r, z)] bottom to top, revolved round Z (or round the axis ax) through c"""
        prof = np.asarray(prof, float); c = np.asarray(c, float); n = len(prof); a = np.arange(seg) * 2 * math.pi / seg; k = s.sc(mat)
        if ax is None: X, Y, Z = np.eye(3)
        else: Z = unit(np.asarray(ax, float)); X = unit(np.cross(Z, V(0, 0, 1) if abs(Z[2]) < .9 else V(1, 0, 0))); Y = np.cross(Z, X)
        v, st, per, F, uv = [], [], np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]), [], []; rm = uvr or max(prof[:, 0].max(), .05); o = s.rng.random() * 3; tip = prof[:, 0] < 1e-3
        for (r, z), e in zip(prof, tip): st.append(len(v)); v += [c + z * Z] if e else list(c + r * (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y) + z * Z)      # a zero radius is one single point
        ix = lambda i, j: st[i] + (0 if tip[i] else j % seg); C2 = lambda i, j: (per[i] / k + o, j / seg * 2 * math.pi * rm / k)
        for i in range(n - 1):
            for j in range(seg):
                q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                if tip[i] and tip[i + 1]: continue
                if tip[i]: q.pop(1)
                elif tip[i + 1]: q.pop(2)
                F.append(tuple(ix(*x) for x in q)); uv += [C2(*x) for x in q]
        for i, rv in ((0, True), (n - 1, False)):
            if not tip[i] and caps[0 if rv else 1]: f = tuple(st[i] + j for j in range(seg)); F.append(f[::-1] if rv else f); uv += [(math.cos(x) * prof[i][0] / k, math.sin(x) * prof[i][0] / k) for x in (a[::-1] if rv else a)]
        t = np.asarray(tint, float) if tint is not None else None
        if t is not None and t.ndim == 2: t = np.concatenate([np.tile(x, (1 if e else seg, 1)) for x, e in zip(t, tip)])
        s.add(mat, v, F, uv, t, closed=False, flip=False)
    def cyl(s, mat, a, b, r0, r1=None, seg=10, tint=None, cuts=0, bev=0, caps=(1, 1)):
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); r1 = r0 if r1 is None else r1; pr = [(r0 + (r1 - r0) * i / (cuts + 1), L * i / (cuts + 1)) for i in range(cuts + 2)]
        if bev and not s.q: pr = [(r0 - bev, 0), (r0, bev)] + pr[1:-1] + [(r1, L - bev), (r1 - bev, L)]
        s.lathe(mat, pr, a, seg, tint, ax=b - a, caps=caps)
    def grid(s, mat, P, uv=None, tint=None, flip=False):
        P = np.asarray(P, float); R, Q = P.shape[:2]; k = s.sc(mat)
        if uv is None: uv = P[..., :2] / k
        i, j = np.meshgrid(np.arange(R - 1), np.arange(Q - 1), indexing='ij'); a = (i * Q + j).ravel(); f = np.stack([a, a + Q, a + Q + 1, a + 1], 1); t = None if tint is None else (tint.reshape(-1, 3) if np.ndim(tint) == 3 else tint); s.add(mat, P.reshape(-1, 3), f.tolist(), np.asarray(uv).reshape(-1, 2)[f.ravel()], t, closed=False, flip=flip)
    def sweep(s, mat, pts, poly, tint=None, up=UP, caps=True):
        """polygon [(side, up)] swept along a polyline, kept upright"""
        pts, poly = np.asarray(pts, float), np.asarray(poly, float); n, R = len(poly), len(pts); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; S = np.cross(d, up); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; T = np.cross(S, d); k = s.sc(mat)
        v = (pts[:, None] + poly[None, :, :1] * S[:, None] + poly[None, :, 1:] * T[:, None]).reshape(-1, 3); al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]) + s.rng.random() * 3; per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(poly, -1, 0) - poly, axis=1))]); F, uv = [], []
        ar = .5 * sum(poly[j][0] * poly[(j + 1) % n][1] - poly[(j + 1) % n][0] * poly[j][1] for j in range(n))
        for i in range(R - 1):
            for j in range(n): l = (j + 1) % n; F.append((i * n + j, i * n + l, (i + 1) * n + l, (i + 1) * n + j)); uv += [(al[i] / k, per[j] / k), (al[i] / k, per[j + 1] / k), (al[i + 1] / k, per[j + 1] / k), (al[i + 1] / k, per[j] / k)]
        if caps: F += [tuple(range(n))[::-1], tuple((R - 1) * n + j for j in range(n))]; uv += [(p[0] / k, p[1] / k) for p in poly[::-1]] + [(p[0] / k, p[1] / k) for p in poly]
        s.add(mat, v, F, uv, tint, closed=False, flip=ar > 0)                # S x T = -d
    def bar(s, mat, pts, w, h, bev=.012, tint=None, off=0, **kw):
        x, y = w / 2, h / 2; bev = 0 if s.q else bev; p = [(-x, -y), (x, -y), (x, y), (-x, y)] if not bev else [(-x + bev, -y), (x - bev, -y), (x, -y + bev), (x, y - bev), (x - bev, y), (-x + bev, y), (-x, y - bev), (-x, -y + bev)]; s.sweep(mat, pts, [(a, b + off) for a, b in p], tint, **kw)
    def tube(s, mat, pts, r, seg=6, tint=None, up=UP): s.sweep(mat, pts, [(r * math.cos(a), r * math.sin(a)) for a in np.arange(seg) * 2 * math.pi / seg], tint, up)

    # ---- snow
    def snow(s, pts, w, t, step=.22, seg=6, var=.45, rnd=True, seed=None, over=1.08):
        """rounded snow lying on top of a bar: pts = centre line of the TOP face, w = width, t = mean thickness"""
        pts = np.asarray(pts, float); al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); L = al[-1]; n = max(2, round(L / (step if not s.q else step * 3))) + 1; seg = seg if not s.q else 4; e = min(t * 1.1, L * .3)
        a = np.linspace(0, L, n) if not rnd or s.q else np.unique(np.concatenate([[0, e * .12, e * .45], np.linspace(e, L - e, max(2, n)), [L - e * .45, L - e * .12, L]])); P = np.stack([np.interp(a, al, pts[:, i]) for i in range(3)], 1); sd = s.rng.random() * 50 if seed is None else seed
        k = np.minimum(a, L - a) / e; f = np.sqrt(np.clip(1 - (1 - np.clip(k, 0, 1)) ** 2, 0, 1)) if rnd else np.ones(len(a)); f = np.maximum(f, .06); th = t * f * (1 + var * noise(a, a * 0, .55, sd)); wd = w / 2 * over * (.72 + .28 * f) * (1 + .09 * noise(a, a * 0 + 3, .4, sd + 4))
        d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; S = np.cross(d, UP); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; ph = np.linspace(-.12 * math.pi, 1.12 * math.pi, seg + 1); cx, cz = np.cos(ph), np.sin(ph)
        cx = np.sign(cx) * np.abs(cx) ** .62; cz = np.sign(cz) * np.abs(cz) ** .8; G = P[:, None] + (wd[:, None] * cx)[..., None] * S[:, None] + (np.where(cz > 0, th[:, None] * cz, t * .5 * cz))[..., None] * UP
        s.grid('snow_cap', G, G[..., :2] / 4, flip=False)
        for r, fl in ((0, True), (-1, False)): q = G[r]; s.add('snow_cap', q, [tuple(range(len(q)))], q[:, :2] / 4, closed=False, flip=not fl)
    def snowpad(s, c, w, d, t, n=8, seed=None, rz=0, pw=4.):
        """rounded pillow of snow on a flat top (post caps, steps, chests). c = centre of the top face"""
        n = n if not s.q else 3; sd = s.rng.random() * 50 if seed is None else seed; a = np.linspace(-1, 1, n + 1); a = np.sign(a) * np.abs(a) ** .7; X, Y = np.meshgrid(a, a, indexing='ij'); h = np.clip((1 - np.abs(X) ** pw) * (1 - np.abs(Y) ** pw), 0, 1) ** .5; gx, gy = X * w / 2, Y * d / 2; R = rotz(rz)[:3, :3]; Z = t * h * (1 + .3 * noise(gx + c[0], gy + c[1], .5, sd)) - .012
        P = np.stack([gx * (1 + .03 * noise(gy, gx, .3, sd)), gy, Z], -1) @ R.T + np.asarray(c, float); s.grid('snow_cap', P, P[..., :2] / 4)

    # ---- finish
    def finish(s, name, ao=1.8, samples=20, strength=.85, floor=.3, ground=0., paintf=None, angle=34, occ=None):
        """one object, materials as slots, smooth by angle, AO baked into 'Color'. paintf(mat, co) -> multiplier. ground: z of an occluding ground plane or None"""
        vs, fs, uv, col, mi, mats, n = [], [], [], [], [], [], 0
        for i, (mat, d) in enumerate(sorted(s.m.items())):
            v = np.concatenate(d['v']); c = np.concatenate(d['c']); c = c * paintf(mat, v) if paintf else c; vs.append(v); fs += [tuple(j + n for j in f) for f in d['f']]; uv.append(np.concatenate(d['uv'])); col.append(c); mi += [i] * len(d['f']); mats.append(mat); n += len(v)
        me = bpy.data.meshes.new(name); co = np.concatenate(vs); me.from_pydata(co.tolist(), [], fs); me.polygons.foreach_set('material_index', mi)
        for m in mats: me.materials.append(C.mat(m))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(uv).ravel()); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle)); me.update()
        L = len(me.loops); li = np.empty(L, int); me.loops.foreach_get('vertex_index', li); nr = np.empty(L * 3); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); vc = np.concatenate(col)[li]; lm = np.repeat(mi, [len(f) for f in fs])
        if ao:
            V2, F2 = co.tolist(), list(fs)
            if occ: k = len(V2); V2 += occ[0]; F2 += [tuple(i + k for i in f) for f in occ[1]]
            if ground is not None: k = len(V2); V2 += [(x, y, ground) for x, y in ((-60, -60), (60, -60), (60, 60), (-60, 60))]; F2.append((k, k + 1, k + 2, k + 3))
            tree = BVHTree.FromPolygons(V2, F2); u = (np.arange(samples) + .5) / samples; ph = np.arange(samples) * 2.399963; r = np.sqrt(u); H = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - u)], 1)
            key = np.concatenate([li[:, None], np.round(nr * 8).astype(int)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); N, Pp = nr[first], co[li[first]] + nr[first] * .012
            h = np.where(np.abs(N[:, 2:]) < .9, V(0, 0, 1), V(1, 0, 0)); X = np.cross(N, h); X /= np.linalg.norm(X, axis=1)[:, None] + 1e-12; Y = np.cross(N, X); out = np.empty(len(N)); cast = tree.ray_cast
            D = H[None, :, 0, None] * X[:, None] + H[None, :, 1, None] * Y[:, None] + H[None, :, 2, None] * N[:, None]
            for i in range(len(N)):
                p, o = Pp[i].tolist(), 0.
                for d in D[i].tolist():
                    t = cast(p, d, ao)[3]
                    if t is not None: o += 1 - (t / ao) ** 1.3
                out[i] = max(floor, 1 - strength * o / samples)
            a = out[inv][:, None]; sn = np.array([m == 'snow_cap' for m in mats])[lm][:, None]; gl = np.array([m.startswith('glow') for m in mats])[lm][:, None]
            blue = np.array([.60, .76, 1.]); a3 = np.where(sn, a + (1 - a) * blue * .55, np.where(gl, 1., a)); vc = vc * a3
        att = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); att.data.foreach_set('color', np.concatenate([np.clip(vc, 0, 1), np.ones((L, 1))], 1).ravel()); me.color_attributes.active_color = att; me.color_attributes.render_color_index = 0
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); t = s.tris(); print(f'[built] {name} {t} tris, {len(mats)} materials', {m: sum(len(f) - 2 for f in d['f']) for m, d in s.m.items()}); return ob
    def finish_col(s, name):
        d = s.m['col']; me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(d['v']).tolist(), [], d['f']); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); print(f'[built] {name} {s.tris()} tris'); return ob


# ------------------------------------------------------------------ roofs
class Side:
    def __init__(s, ang, Ea, Et): s.ang, s.Ea, s.Et = ang, Ea, Et; s.R = rotz(ang)[:3, :3]

class Roof:
    """Curved roof made of slopes. A point of a slope = P(side, u -1..1 along the eave, d metres inwards from the eave (negative = outside), h metres above the tiles).
    kind 'poly' (n sides, Ex = apothem), 'irimoya' (hip and gable, ridge along X, Gv = half length of the ridge part), 'gable' (ridge along X, verges at +-Ex)."""
    def __init__(s, kind, Ex, Ey=None, ze=4, s0=.4, s1=.05, lift=.4, L=2.5, p=3., ext=.12, n=4, Gv=None, dmax=None, under=.3, ov=2., flare=0., th=.1, follow=False):
        s.kind, s.Ex, s.Ey, s.ze, s.s0, s.s1, s.lift, s.L, s.p, s.ext, s.n, s.Gv, s.under, s.ov, s.flare = kind, Ex, Ey or Ex, ze, s0, s1, lift, L, p, ext, n, Gv, under, ov, flare; s.tan = math.tan(math.pi / n); s.th = th; s.follow = follow
        if kind == 'poly': s.sides = [Side(360 / n * i, Ex, None) for i in range(n)]; s.dmax = dmax
        elif kind == 'irimoya': s.sides = [Side(0, s.Ey, Ex), Side(180, s.Ey, Ex), Side(90, Ex, s.Ey), Side(270, Ex, s.Ey)]; s.D = Ex - Gv; s.dmax = s.Ey
        else: s.sides = [Side(0, s.Ey, Ex), Side(180, s.Ey, Ex)]; s.dmax = s.Ey
    def g(s, d): return np.clip(1 - np.asarray(d, float) / s.L, 0, 1.08) ** 2
    def F(s, d): d = np.asarray(d, float); return s.ze + s.s0 * d + s.s1 * d * np.maximum(d, 0)
    def Lf(s, u, d): return s.lift * np.minimum(np.abs(u), 1.03) ** s.p * s.g(d)
    def end(s, sd): return s.dmax if s.kind == 'poly' or sd.ang in (0, 180) else s.D
    def hw(s, sd, d, e=0.):
        d = np.asarray(d, float)
        if s.kind == 'poly': return (s.Ex - d + e) * s.tan
        if s.kind == 'gable': return s.Ex + s.flare * np.clip(d / s.dmax, 0, 1)
        return np.maximum(sd.Et - d + e, s.Gv) if sd.ang in (0, 180) else sd.Et - d + e
    def P(s, sd, u, d, h=0., low=False):
        u, d, h = np.broadcast_arrays(np.asarray(u, float), np.asarray(d, float), np.asarray(h, float)); e = s.ext * np.abs(u) ** 3 * s.g(d) if s.kind != 'gable' else 0.
        z = (s.F(d) - .09 - s.th if s.follow else s.ze - .09 - s.th + s.under * d) if low else s.F(d); z = z + s.Lf(u, d) + h; return np.stack([u * s.hw(sd, d, e), -(sd.Ea - d + e), z], -1) @ sd.R.T
    def Px(s, sd, x, d, h=0., low=False): return s.P(sd, np.clip(np.asarray(x, float) / s.hw(sd, d), -1, 1), d, h, low)
    def hip(s, i): return [q for q in s.sides][i]

    def snow(s, k, T=.24, du=.3, rows=9, scallop=0., pitch=.3, seed=1., lip=1., dend=None, bare=0., hipbump=0.):
        """thick rounded snow on every slope, welded over the hips. bare = how far the edge withdraws up the slope here and there"""
        gs = []; q = k.q; pr = [(.03, -.03), (-.055 * lip, 0.), (-.095 * lip, .3), (-.075 * lip, .66), (.0, .9), (.13, 1.)] if not q else [(.03, -.03), (-.08 * lip, .3), (.0, 1.)]
        for sd in s.sides:
            D = min(dend or 99, s.end(sd)) - (0 if s.kind == 'poly' else .02); W = float(s.hw(sd, 0)); nu = max(4, round(2 * W / (du if not q else 1.1))); ug = np.linspace(-1, 1, nu + 1); rest = np.linspace(.13 if not q else 0, D, (rows if not q else max(2, rows // 3)) + 1)[1:]
            dd = np.array([a for a, _ in pr] + list(rest)); hh = np.array([b for _, b in pr] + [1.] * len(rest)); vf = np.ones(nu + 1); X = None
            if s.kind == 'gable':
                ed = [(.02, -.03), (.075, .05), (.1, .4), (.07, .75), (.0, .93), (-.14, 1.)] if not q else [(.06, 0.), (0, 1.)]; inner = np.linspace(-W + .3, W - .3, max(3, nu - 1)); X = np.concatenate([[-W - a for a, _ in ed], inner, [W + a for a, _ in ed[::-1]]]); vf = np.concatenate([[b for _, b in ed], np.ones(len(inner)), [b for _, b in ed[::-1]]])
            U = np.broadcast_to(ug if X is None else X / W, (len(dd), len(vf))); Dg = np.broadcast_to(dd[:, None], U.shape).copy(); B = s.P(sd, np.clip(U, -1, 1), Dg)
            nz = noise(B[..., 0], B[..., 1], 1.3, seed); nl = noise(B[..., 0], B[..., 1], .55, seed + 3); xm = U * W; sc = np.cos(xm / pitch * 2 * math.pi) * scallop; near = np.clip(1 - Dg / 2.2, 0, 1); ln = len(pr)
            wd = np.zeros_like(Dg); fade = np.clip(1 - np.arange(len(dd)) / (ln + 1), 0, 1)[:, None]; wd += fade * (bare * np.clip(nl + .25, 0, 1) - .05 * nl * lip - sc * .5); Dg = Dg + wd
            h = np.where(hh[:, None] > 0, hh[:, None] * T * (1 + .3 * nz + .16 * nl * near) + sc * near * np.clip(hh[:, None], 0, 1), hh[:, None]) * np.maximum(vf[None], .0) + np.where(vf[None] < 0, -.03, 0)
            if hipbump and s.kind == 'poly': h = h + hipbump * np.clip(Dg / 1.5 - .1, 0, 1) * np.exp(-(((1 - np.abs(U)) * s.hw(sd, Dg)) / .16) ** 2) * np.clip(hh[:, None], 0, 1)
            p = s.P(sd, np.clip(U, -1, 1), Dg, h)
            if s.kind == 'gable': p = p + ((xm - np.clip(xm, -W, W))[..., None] * (V(1, 0, 0) @ sd.R.T))
            gs.append(p)
        vs, fs, n = [], [], 0
        for p in gs: R, Q = p.shape[:2]; i, j = np.meshgrid(np.arange(R - 1), np.arange(Q - 1), indexing='ij'); a = (i * Q + j).ravel() + n; fs.append(np.stack([a, a + 1, a + Q + 1, a + Q], 1)); vs.append(p.reshape(-1, 3)); n += R * Q
        v, f = np.concatenate(vs), np.concatenate(fs); _, ix, inv = np.unique(np.round(v / .004).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); v = v[ix]; f = inv[f]; F = []
        for r in f.tolist():
            t = [r[i] for i in range(4) if r[i] != r[i - 1]]
            if len(set(t)) >= 3: F.append(t)
        uv = np.array([v[i, :2] / 4 for r in F for i in r]); k.add('snow_cap', v, F, uv, closed=False)
    def tiles(s, k, pitch=.3, r=.075, cap=None, dtop=.7, tint=None, rolls=True):
        """tile edge under the snow, with the round end tiles of every roll"""
        for sd in s.sides:
            W = float(s.hw(sd, 0)); nu = max(4, round(2 * W / (.6 if not k.q else 1.6))); u = np.linspace(-1, 1, nu + 1); rows = [(.22, -s.th), (.0, -s.th), (-.02, .01)] + [(x, .02) for x in np.linspace(0, dtop, 2 + int(dtop / .6))[1:]]; P = np.stack([s.P(sd, u, d, h) for d, h in rows]); sc = k.sc('tile_roof'); x = u * W
            k.grid('tile_roof', P, np.stack([np.stack([x / sc, np.full_like(x, c / sc)], -1) for c in [-.3, -.1, 0] + [x[0] for x in rows[3:]]]), tint, flip=True)
            if k.q or not rolls: continue
            n = max(1, int((2 * W - .1) / pitch))
            for i in range(n + 1):
                x = (i - n / 2) * pitch; a, b = s.Px(sd, x, -.065, .035), s.Px(sd, x, .32, .03); k.cyl('tile_roof', b, a, r, seg=6 if s.n != 4 or s.kind != 'poly' else 5, tint=tint, caps=(0, 1))
                if cap: k.cyl(cap[0], a, a + unit(a - b) * .014, r * .68, seg=6, tint=cap[1])
    def eave(s, k, mat, tint=None, h=.12, w=.09, d=.1, end=None):
        for sd in s.sides: u = np.linspace(-1, 1, max(4, round(2 * float(s.hw(sd, 0)) / (.7 if not k.q else 2.4))) + 1); k.bar(mat, s.P(sd, u, d, -s.th - h / 2), w, h, tint=tint, bev=0)
    def soffit(s, k, mat, tint=None, d1=None, nv=3):
        for sd in s.sides: u = np.linspace(-1, 1, max(4, round(2 * float(s.hw(sd, 0)) / (.8 if not k.q else 2))) + 1); D = np.linspace(.06, d1 or s.ov, nv + 1 if not k.q else 2); P = np.stack([s.P(sd, u, d, 0, low=True) for d in D]); x = np.stack([u * s.hw(sd, d) for d in D]); sc = k.sc(mat); k.grid(mat, P, np.stack([np.broadcast_to(D[:, None], x.shape) / sc, x / sc], -1), tint, flip=False)
    def rafters(s, k, mat, *,  pitch=.3, w=.085, h=.11, wall=None, cap=None, tint=None, tint2=None, capt=None, fly=.5, sides=None):
        """two tiers of parallel rafters under the eaves, with painted ends"""
        if k.q: return
        for sd in (s.sides if sides is None else [s.sides[i] for i in sides]):
            W = float(s.hw(sd, 0)); n = int((2 * W - .3) / pitch)
            for i in range(n + 1):
                x = (i - n / 2) * pitch; ends = s.ov if s.kind == 'gable' else min(s.ov, (W - abs(x)) / (s.tan if s.kind == 'poly' else 1) - .06)
                for d0, d1, off, t in ((.13, fly * s.ov, -h * .5, tint2 if tint2 is not None else tint), (fly * s.ov - .22, s.ov, -h * 1.55, tint)):
                    d1 = min(d1, ends)
                    if d1 - d0 < .15: continue
                    a, b = s.Px(sd, x, d0, off, True), s.Px(sd, x, d1, off, True); k.beam(mat, b, a, w, h, bev=0, tint=t, caps=(0, 1), top=False)
                    if cap: q = unit(a - b); k.plate(cap, a + q * .006, q, w * .96, h * .96, tint=capt)
            if s.kind != 'gable' and fly < .95: u = np.linspace(-1, 1, max(4, round(W / .5)) + 1) * (1 - (fly * s.ov - .16) / W * .0); k.bar(mat, s.P(sd, u, fly * s.ov - .2, -h - .012, True), .07, .05, tint=tint, bev=0)
    def hips(s, k, mat='tile_roof', w=.2, h=.3, dend=None, snow=.13, orn=True, tint=None, start=.12, base=-.02):
        """ridges that run down every hip, a proud end tile at the corner, snow on top"""
        for sd in (s.sides if s.kind == 'poly' else s.sides[:2]):
            D = dend or (s.D if s.kind == 'irimoya' else s.dmax)
            for sg in ((1,) if s.kind == 'poly' else (-1, 1)):
                d = np.linspace(start, D, 9 if not k.q else 4); P = s.P(sd, sg, d, base); r = [(-w / 2, 0), (w / 2, 0), (w / 2 * .8, h * .8), (w * .25, h), (-w * .25, h), (-w / 2 * .8, h * .8)] if not k.q else [(-w / 2, 0), (w / 2, 0), (w * .35, h), (-w * .35, h)]; k.sweep(mat, P, r, tint)
                if snow: k.snow(P + UP * (h - .015), w * .95, snow, seg=5, step=.4)
                if orn and not k.q: o = unit((P[0] - P[1]) * V(1, 1, 0)); c = P[0] + UP * h * .55 + o * .03; S = V(-o[1], o[0], 0); k.prism(mat, [(-w * .75, -h * .55), (w * .75, -h * .55), (w * .8, h * .1), (w * .45, h * .55), (0, h * .8), (-w * .45, h * .55), (-w * .8, h * .1)], c - o * .05, c + o * .05, S, UP, tint); k.cyl(mat, c - o * .02 - UP * h * .12, c + o * .1 - UP * h * .12, w * .33, seg=8, tint=tint)
    def hiprafters(s, k, mat, w=.16, h=.2, cap=None, tint=None, capt=None):
        for sd in (s.sides if s.kind == 'poly' else s.sides[:2]):
            for sg in ((1,) if s.kind == 'poly' else (-1, 1)):
                P = [s.P(sd, sg, d, -h * .75, True) for d in ((.05, s.ov * .5, s.ov) if not k.q else (.05, s.ov))]
                for a, b in zip(P[1:], P[:-1]): k.beam(mat, a, b, w, h, tint=tint)
                if cap and not k.q: q = unit(P[0] - P[1]); k.beam(cap, P[0] - q * .05, P[0] + q * .012, w * 1.08, h * 1.08, tint=capt)
    def ridge(s, k, mat='tile_roof', w=.34, h=.5, over=.12, rise=.25, snow=.2, half=None, tint=None, orn=1., accent=None):
        """main ridge along X with raised ends and end tiles"""
        H = (half or (s.Gv if s.kind == 'irimoya' else s.Ex + s.flare)) + over; n = 14 if not k.q else 4; x = np.linspace(-H, H, n + 1); z = float(s.F(s.dmax)) - .08 + rise * np.abs(x / H) ** 3; P = np.stack([x, x * 0, z], 1); a = w / 2
        k.sweep(mat, P, [(-a, 0), (a, 0), (a, h * .28), (a * .72, h * .32), (a * .72, h * .68), (a * .9, h * .72), (a * .9, h * .84), (a * .5, h), (-a * .5, h), (-a * .9, h * .84), (-a * .9, h * .72), (-a * .72, h * .68), (-a * .72, h * .32), (-a, h * .28)] if not k.q else [(-a, 0), (a, 0), (a * .7, h), (-a * .7, h)], tint)
        if snow: k.snow(P + UP * (h - .02), w * 1.0, snow, step=.35, seg=8, over=1.12)
        if orn and not k.q:
            for g in (-1, 1): c = V(g * H, 0, z[0] + h * .45); m = orn; k.prism(mat, [(-w * .8 * m, -h * .6), (w * .8 * m, -h * .6), (w * .95 * m, -h * .1), (w * .62 * m, h * .42), (w * .3 * m, h * .62), (0, h * .98), (-w * .3 * m, h * .62), (-w * .62 * m, h * .42), (-w * .95 * m, -h * .1)], c - V(g * .05, 0, 0), c + V(g * .08, 0, 0), V(0, 1, 0), UP, tint); k.cyl(accent or mat, c + V(g * .07, 0, 0), c + V(g * .15, 0, 0), w * .34, seg=10, tint=tint if not accent else None)
        return P
    def verge(s, k, mat, w=.08, h=.34, tint=None, inset=.1, drop=-.12, d0=0., both=True, cut=.0, n=9, grow=.25):
        """barge boards (hafu) that follow the curve of the gable ends"""
        X = (s.Gv if s.kind == 'irimoya' else s.Ex) - inset; n = n if not k.q else 4; out = []
        for g in (-1, 1):
            for sd in s.sides[:2]:
                d = np.linspace(d0, s.dmax + .02, n); hx = g * (X + s.flare * d / s.dmax); sx = 1 if sd.ang == 0 else -1; Pt = np.stack([hx, (-(sd.Ea - d)) * sx, s.F(d) + (s.lift * s.g(d) if s.kind == 'gable' else 0) + drop], 1); m = len(d); v, F = [], []
                for i in range(m): hh = h * (1 + grow * (1 - i / (m - 1))); v += [Pt[i] + V(-w / 2, 0, 0), Pt[i] + V(w / 2, 0, 0), Pt[i] + V(w / 2, 0, -hh), Pt[i] + V(-w / 2, 0, -hh)]
                for i in range(m - 1): F += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
                F += [(3, 2, 1, 0), tuple((m - 1) * 4 + j for j in range(4))]; sc = k.sc(mat); v = np.array(v); uv = [(v[i][1] / sc, v[i][2] / sc) for f in F for i in f]; k.add(mat, v, F, uv, tint); out.append(Pt)
        return out
    def col(s, k, T=.24, us=(-1, -.72, 0, .72, 1), ds=None, bottom=-.3, dend=None):
        """closed walkable slabs at the height of the snow"""
        for sd in s.sides:
            D = min(dend or 99, s.end(sd)); d = np.asarray(ds if ds is not None else (0, D * .5, D)); d = d[d <= D + 1e-6]; u = np.asarray(us, float); top = np.stack([s.P(sd, u, x - (.06 if i == 0 else 0), T * .95) for i, x in enumerate(d)]); R, Q = top.shape[:2]
            bot = np.stack([s.P(sd, u, d[0] - .06, -.08 - s.th), s.P(sd, u, d[-1], bottom)]); v = np.concatenate([top.reshape(-1, 3), bot.reshape(-1, 3)]); o = R * Q; F = [(i * Q + j, i * Q + j + 1, i * Q + Q + j + 1, i * Q + Q + j) for i in range(R - 1) for j in range(Q - 1)]
            F += [(o + j + 1, o + j, o + Q + j, o + Q + j + 1) for j in range(Q - 1)] + [(j + 1, j, o + j, o + j + 1) for j in range(Q - 1)] + [((R - 1) * Q + j, (R - 1) * Q + j + 1, o + Q + j + 1, o + Q + j) for j in range(Q - 1)]
            F += [tuple([i * Q for i in range(R)] + [o + Q, o]), tuple([i * Q + Q - 1 for i in range(R)][::-1] + [o + Q - 1, o + 2 * Q - 1])]; k.add('col', v, F, np.zeros((sum(len(f) for f in F), 2)), closed=True)


# ------------------------------------------------------------------ timber parts
def arm(k, mat, c, L, h, w, along, tint=None, end=None, endt=None, half=False, fine=True):
    """bracket arm: a beam whose lower ends are cut to a curve. c = bottom centre (or the inner end when half)"""
    along = np.asarray(along, float); S, a = along, 0 if half else -L / 2; b = L if half else L / 2; W = np.cross(UP, S); r = h * .85
    pl = [(a, h), (a, 0), (b - r, 0), (b - r * .3, h * .2), (b, h * .5), (b, h)] if half else [(a, h), (a, h * .5), (a + r * .3, h * .2), (a + r, 0), (b - r, 0), (b - r * .3, h * .2), (b, h * .5), (b, h)]
    if not fine: r = h * .6; pl = [(a, h), (a, 0), (b - r, 0), (b, h * .5), (b, h)] if half else [(a, h), (a, h * .5), (a + r, 0), (b - r, 0), (b, h * .5), (b, h)]
    if k.q: pl = [(a, h), (a, 0), (b, 0), (b, h)]
    c = np.asarray(c, float); k.prism(mat, pl, c - W * w / 2, c + W * w / 2, S, UP, tint, skip=(len(pl) - 1,))
    if end and not k.q:
        for g in ((1,) if half else (-1, 1)): e = c + S * (b if g > 0 else a) + UP * h * .75; k.plate(end, e + S * g * .006, S * g, w * .94, h * .48, tint=endt)

def bracket(k, mat, steps=2, s=1., tint=None, cap='metal_gold', capt=None, blockt=None, tail=True, lift=.3, reach=.34, tailmat=None, only=False, fine=True, lite=False):
    """bracket set at the origin: the wall runs along X, outside = -Y, z 0 = top of the column. Returns (height, reach) of the outer purlin's seat"""
    o = k.sub(); o.jit = .05; b, h, w = .2 * s, .15 * s, .115 * s; bt = blockt if blockt is not None else tint; X, O = V(1, 0, 0), V(0, -1, 0); z = 0.
    def blk(p): o.frustum(mat, p, b * (.66 if fine else .72), b, h * .62, bt, open=True, foot=.45 if fine else 0)
    o.frustum(mat, (0, 0, 0), .24 * s, .36 * s, .2 * s, bt, open=True); z = .2 * s; lv = h + h * .62
    if not only: arm(o, mat, (0, 0, z), 1.02 * s, h, w, X, tint, cap, capt, fine=fine); [blk((x * s, 0, z + h)) for x in ((-.42, 0, .42) if not lite else (-.42, .42))]
    for j in range(1, steps + 1):
        L = reach * s * j; arm(o, mat, (0, .1 * s, z), L + .1 * s + b * .5, h, w, O, tint, cap, capt, half=True, fine=fine); blk((0, -L, z + h)); z += lv
        if (j == steps or not lite) and not only: arm(o, mat, (0, -L, z), (.82 if j < steps else 1.02) * s, h, w, X, tint, cap, capt, fine=fine); [blk((x * s, -L, z + h)) for x in ((-.33, 0, .33) if j < steps else (-.42, 0, .42))]
        if not only and not lite and j < steps: arm(o, mat, (0, 0, z), 1.25 * s, h, w, X, tint, None, fine=fine); [blk((x * s, 0, z + h)) for x in (-.52, .52)]
    if tail and steps > 1: L = reach * s * steps; o.beam(tailmat or mat, (0, .15, z + .12 * s), (0, -L - .42 * s, z - .30 * s), w * 1.05, h * 1.15, bev=0, tint=tint, end=cap, endt=capt)
    o.H, o.R = z + lv, reach * s * steps; return o

def railing(k, mat, pts, z, h=.62, post=1.1, tint=None, cap=None, closed=False, proj=.22, s=1., snow=.05, panel=None, capt=None, corner=True, ptint=None, bev=True):
    """kouran: three rails on short posts, ends crossing at the corners. pts = 2D polyline"""
    pts = [V(p[0], p[1], z) for p in pts]; segs = list(zip(pts, pts[1:] + pts[:1])) if closed else list(zip(pts[:-1], pts[1:])); N = len(segs)
    for i, (a, b) in enumerate(segs):
        d = unit(b - a); L = np.linalg.norm(b - a); e0, e1 = (proj if closed or i > 0 else .0), (proj if closed or i < N - 1 else .0)
        for zz, w, hh, pr in ((.06, .11, .11, .6), (h * .58, .07, .06, .8), (h, .09, .085, 1.)):
            A, B = a - d * e0 * pr + UP * zz, b + d * e1 * pr + UP * zz; k.beam(mat, A, B, w * s, hh * s, bev=.008 if hh > .07 and bev else 0, tint=tint, end=(cap if e0 else None, cap if e1 else None) if cap else None, endt=capt)
            if zz == h and snow: k.snow([A + d * .04 + UP * hh * s * .48, B - d * .04 + UP * hh * s * .48], w * s * .95, snow, step=.4 if bev else .7, seg=4)
        n = max(1, round(L / post))
        for j in range(0 if corner or closed else 0, n + (0 if closed or i < N - 1 else 1)):
            p = a + d * L * j / n; big = j == 0 or j == n; k.beam(mat, p, p + UP * (h * (.99 if not big else 1.0)), (.075 if not big else .1) * s, (.075 if not big else .1) * s, bev=0, up=d, caps=(0, 0), tint=ptint if ptint is not None else tint)
        if panel: panel(a, b, d, L)

def giboshi(k, p, r=.085, mat='metal_dark', tint=None, snow=.05):
    """onion-shaped bronze cap of a railing post; p = top of the post"""
    k.lathe(mat, [(r * 1.06, -.12), (r * 1.06, 0), (r * .98, .02), (r * .62, .045), (r * .62, .075), (r * .98, .12), (r * 1.04, .16), (r * .82, .21), (r * .34, .255), (0, .285)] if not k.q else [(r, -.1), (r * .8, .1), (0, .28)], p, 10 if not k.q else 5, tint)
    if snow and not k.q: k.lathe('snow_cap', [(r * .99, .15), (r * 1.0, .19), (r * .8, .25), (r * .4, .30), (0, .315)], p, 8)

def lantern(k, c, r=.17, h=.42, mat='glow_paper', tint=None, frame='wood_dark', cord=.4):
    """hanging paper lantern, c = centre"""
    c = np.asarray(c, float); n = 7 if not k.q else 2; pr = [(r * (.62 + .38 * math.sin(math.pi * (i / n * .84 + .08))), -h / 2 + h * i / n) for i in range(n + 1)]; pr2 = []
    for i, (a, z) in enumerate(pr): pr2 += [(a, z)] + ([(a * .965 + .0, z + h / n * .5)] if i < n and not k.q else [])
    k.lathe(mat, pr2, c, 12 if not k.q else 6, tint); [k.lathe(frame, [(r * .66, -.018), (r * .7, 0), (r * .66, .018)], c + UP * z, 10 if not k.q else 5) for z in (-h / 2, h / 2)]
    if cord: k.beam(frame, c + UP * h / 2, c + UP * (h / 2 + cord), .015, .015, bev=0, up=V(0, 1, 0))

def compact_glb(path):
    """rewrites a GLB in place: normals as int8, COLOR_0 as uint8, identical vertices merged. Positions and UVs stay float, so any loader code keeps working"""
    import json, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1', 5120: 'i1', 5122: 'i2'}; W = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; out, views, acc = bytearray(), [], []
    def rd(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); w = W[a['type']]; x = np.frombuffer(B, '<' + T[a['componentType']], a['count'] * w, o); return x.reshape(-1, w) if w > 1 else x
    def wr(x, ct, ty, target, norm=False, pad=0):
        while len(out) % 4: out.append(0)
        y = np.concatenate([x, np.zeros((len(x), pad), x.dtype)], 1) if pad else x; v = dict(buffer=0, byteOffset=len(out), byteLength=y.nbytes, target=target)
        if target == 34962: v['byteStride'] = y.shape[1] * y.itemsize
        out.extend(y.tobytes()); views.append(v); a = dict(bufferView=len(views) - 1, componentType=ct, count=len(x), type=ty)
        if norm: a['normalized'] = True
        acc.append(a); return len(acc) - 1
    for m in J['meshes']:
        for p in m['primitives']:
            A = p['attributes']; P, N = rd(A['POSITION']).astype('<f4'), None; key = [np.round(P * 1e4)]; I = rd(p['indices']).astype(np.int64)
            if 'NORMAL' in A: N = np.clip(np.round(rd(A['NORMAL']) * 127), -127, 127).astype('i1'); key.append(N)
            U = rd(A['TEXCOORD_0']).astype('<f4') if 'TEXCOORD_0' in A else None; K = None
            if U is not None: key.append(np.round(U * 4096))
            if 'COLOR_0' in A: a = J['accessors'][A['COLOR_0']]; K = rd(A['COLOR_0']).astype('f8') / {5126: 1, 5123: 65535, 5121: 255}[a['componentType']]; K = np.clip(np.round(np.concatenate([K[:, :3], np.ones((len(K), 1))], 1) * 255), 0, 255).astype('u1'); key.append(K)
            _, f, inv = np.unique(np.concatenate(key, 1).astype(np.int64), axis=0, return_index=True, return_inverse=True); I = inv.ravel()[I]; order = np.full(len(f), -1); u, fi = np.unique(I, return_index=True); u = u[np.argsort(fi)]; order[u] = np.arange(len(u)); I = order[I]; f = f[u]
            i = wr(P[f], 5126, 'VEC3', 34962); acc[i]['min'], acc[i]['max'] = P[f].min(0).tolist(), P[f].max(0).tolist(); p['attributes'] = {'POSITION': i}
            if N is not None: p['attributes']['NORMAL'] = wr(N[f], 5120, 'VEC3', 34962, True, 1)
            if U is not None: p['attributes']['TEXCOORD_0'] = wr(U[f], 5126, 'VEC2', 34962)
            if K is not None: p['attributes']['COLOR_0'] = wr(K[f], 5121, 'VEC4', 34962, True)
            p['indices'] = wr(I.astype('<u2' if len(f) < 65535 else '<u4'), 5123 if len(f) < 65535 else 5125, 'SCALAR', 34963)
    while len(out) % 4: out.append(0)
    J['accessors'], J['bufferViews'], J['buffers'] = acc, views, [dict(byteLength=len(out))]
    for k in ('extensionsUsed', 'extensionsRequired'): J[k] = sorted(set(J.get(k, [])) | {'KHR_mesh_quantization'})
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(out)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(out), 0x004E4942) + bytes(out)); print(f'[compact] {path} {(28 + len(j) + len(out)) / 1e6:.2f} MB')
