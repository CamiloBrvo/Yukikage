"""Reusable human toolbox, everything skinned on blender/rig.py: implicit head / body / hands (numpy distance fields), parametric cloth, position-based skin weights,
one painted atlas, mesh assembly. samurai.py is the reference example; bandits and villagers are meant to be built with the same calls.

Space = Blender: metres, z up, the character faces -Y, +X = his LEFT, rest A-pose of rig.py.  A character is a list of Parts:
    face  = H.Face(jaw=1.05, nose=1.1, ...)              shape parameters of the head (see Face.DEFAULT)
    body  = H.Body(belly=.03, chest=1., arm=1.)          torso + arms distance field, the reference that every garment is offset from
    parts = H.head_parts(face, body, paint) + [H.hand('R', paint), H.sheet(points, 'cloth_x', paint, th=.004), ...]
    H.paint_atlas(parts, 2048); ob = H.assemble('name', parts, rig_object, image)
Because the weights are functions of the position (w_torso, w_arm, w_leg, w_coat ...), layers that lie on top of each other move together and do not poke through."""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as RIG
F = np.float32; TAU = 2 * math.pi
BONES = RIG.bones(); BN = list(BONES); BI = {n: i for i, n in enumerate(BN)}
V = lambda *a: np.array(a, float)
SH, EL, WR, D = (np.array(v, float) for v in (RIG.SH, RIG.EL, RIG.WR, RIG.D))      # left arm: shoulder, elbow, wrist, direction
OUT = V(D[0], 0, D[0])                                                             # across the left arm, away from the body (up and out)
FRONT = V(0, -1, 0)
MIRROR = V(-1, 1, 1)
SWAP = np.array([BI[n[:-2] + ('_R' if n.endswith('_L') else '_L')] if n[-2:] in ('_L', '_R') and n != 'weapon_R' else BI[n] for n in BN])
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, m): m = np.asarray(m)[..., None]; return a + (b - a) * m
def bump(x, c, w): return np.exp(-((x - c) / w) ** 2)


def curve(keys):
    """smooth interpolation (monotone where it can) of rows (x, a, b, ...): returns f(x) -> (..., k)"""
    K = np.array(sorted(keys), float); x, y = K[:, 0], K[:, 1:]; d = np.diff(y, axis=0) / np.diff(x)[:, None]; m = np.vstack([d[:1], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), d[-1:]])
    def f(t):
        t = np.clip(np.asarray(t, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2); h = (x[i + 1] - x[i])[..., None]; u = ((t - x[i]) / (x[i + 1] - x[i]))[..., None]
        return (2 * u ** 3 - 3 * u ** 2 + 1) * y[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (3 * u ** 2 - 2 * u ** 3) * y[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]
    return f


def spline(P, n):
    """n points evenly spread along a centripetal-like Catmull-Rom through P (extra columns, e.g. radii, are interpolated too)"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, 24, endpoint=False)[:, None]; o = []
    for i in range(1, len(Q) - 2): a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [P[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o[:, :3], axis=0), axis=1))]; u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, o[:, j]) for j in range(P.shape[1])], 1)


# ---------------------------------------------------------------- noise
_T = np.random.default_rng(11).uniform(-1, 1, 64 ** 3).astype(F)
def noise(P, f, seed=0):
    x = np.asarray(P, F) * np.asarray(f, F) + F(17.3 + seed * 5.7); i = np.floor(x).astype(np.int32); t = x - i; t = t * t * (3 - 2 * t); a, b = i & 63, (i + 1) & 63; l = lambda p, q, w: p + (q - p) * w
    g = lambda u, v, w: _T[(a if u else b)[..., 0] * 4096 + (a if v else b)[..., 1] * 64 + (a if w else b)[..., 2]]
    return l(l(l(g(1, 1, 1), g(0, 1, 1), t[..., 0]), l(g(1, 0, 1), g(0, 0, 1), t[..., 0]), t[..., 1]), l(l(g(1, 1, 0), g(0, 1, 0), t[..., 0]), l(g(1, 0, 0), g(0, 0, 0), t[..., 0]), t[..., 1]), t[..., 2])
def fbm(P, f, seed=0, o=3): return sum(noise(P, np.asarray(f) * 2 ** i, seed + i) * .5 ** i for i in range(o)) / 1.5


# ---------------------------------------------------------------- distance fields (P: n x 3)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)


def ell(P, c, r, rot=None):
    q = P - np.array(c, F)
    if rot is not None: q = q @ rot.astype(F)
    r = np.array(r, F); k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / r ** 2) ** 2).sum(-1)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def rcone(P, a, b, ra, rb):
    a, b = np.array(a, F), np.array(b, F); ab = b - a; q = P - a; t = np.clip(q @ ab / max(float(ab @ ab), 1e-9), 0, 1); return np.linalg.norm(q - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)


def chain(P, pts):
    """tube through rows (x, y, z, r)"""
    pts = np.asarray(pts, float); d = None
    for a, b in zip(pts[:-1], pts[1:]): e = rcone(P, a[:3], b[:3], a[3], b[3]); d = e if d is None else np.minimum(d, e)
    return d


def rotm(x=0, y=0, z=0):
    """rotation matrix, degrees, applied x then y then z"""
    x, y, z = (math.radians(a) for a in (x, y, z)); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return V([cz, -sz, 0], [sz, cz, 0], [0, 0, 1]) @ V([cy, 0, sy], [0, 1, 0], [-sy, 0, cy]) @ V([1, 0, 0], [0, cx, -sx], [0, sx, cx])


def grad(f, P, e=.001):
    P = np.asarray(P, F); I = np.eye(3, dtype=F) * F(e); return np.stack([f(P + I[i]) - f(P - I[i]) for i in range(3)], -1) / (2 * e)


def project(f, P, off=0., it=6):
    """moves points to the iso-surface f = off (off may be an array)"""
    sh = P.shape; P = np.array(P, float).reshape(-1, 3); off = np.broadcast_to(np.asarray(off, float), sh[:-1]).reshape(-1)
    for _ in range(it): g = grad(f, P); P -= np.clip(f(P.astype(F)) - off, -.03, .03)[:, None] * g / np.maximum((g * g).sum(1), .3)[:, None]
    return P.reshape(sh)


class Body:
    """torso, shoulders, arms and neck (no head, no legs)"""
    def __init__(s, chest=1., belly=0., shoulder=1., arm=1., neck=1., waist=1., bust=0.):
        s.a, s.n, s.sh, s.bust, s.belly = arm, neck, shoulder, bust, belly; c, w = chest, waist
        # z, half width, half depth, centre y
        s.prof = curve([(.80, .150, .105, .015), (.90, .160, .112, .016), (.98, .152 * w, .106 * w, .010), (1.07, .136 * w, .096 * w, .003), (1.16, .138 * w, .098 * w, .004), (1.27, .158 * c, .112 * c, .008), (1.36, .168 * c, .114 * c, .012), (1.43, .150 * c, .092 * c, .018), (1.49, .085, .066, .022), (1.55, .055, .055, .020)])
        s.arm = [(*SH, .055 * arm), (*(SH + (EL - SH) * .45 + V(0, -.004, 0)), .0475 * arm), (*EL, .0385 * arm), (*(EL + (WR - EL) * .28 + V(0, .002, 0)), .042 * arm), (*(EL + (WR - EL) * .75), .031 * arm), (*WR, .0255 * arm), (*(WR + D * .03), .024 * arm)]

    def __call__(s, P, arms=True):
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); x, y, z = P.T; r = s.prof(z); rx, ry, cy = r.T; q = np.stack([x, y - cy], 1); k0 = np.sqrt((q[:, 0] / rx) ** 2 + (q[:, 1] / ry) ** 2); k1 = np.sqrt((q[:, 0] / rx ** 2) ** 2 + (q[:, 1] / ry ** 2) ** 2)
        d = np.maximum(np.where(k1 < 1e-4, -np.minimum(rx, ry), k0 * (k0 - 1) / np.maximum(k1, 1e-6)), np.maximum(z - 1.53, .80 - z))
        d = smin(d, rcone(P, (0, .030, 1.42), (0, .008, 1.575), .058 * s.n, .054 * s.n), .05)
        d = smin(d, rcone(P, (.035, .030, 1.505), (.155 * s.sh, .016, 1.452), .030, .040), .05)
        d = smin(d, ell(P, (.072, -.062, 1.345), (.072, .046 + .02 * s.bust, .055), rotm(0, 12, 0)), .04)               # chest
        if s.belly: d = smin(d, ell(P, (0, -.045, 1.08), (.12, .05 + s.belly, .11)), .08)
        if arms: d = smin(d, chain(P, s.arm), .045); d = smin(d, ell(P, SH + V(.008, 0, -.006), (.056 * s.a, .058 * s.a, .060 * s.a)), .03)
        return d


class Face:
    """head distance field. Parameters: multipliers around 1 (or offsets in metres where noted). The rig fixes the scale: chin z 1.541, top of the skull 1.775"""
    DEFAULT = dict(jaw=1., chin=1., cheek=1., nose=1., nose_len=0., lips=1., brow=1., eye=1., open=1., slant=7., fat=0., neck=1., age=0., ear=1., gaunt=0)
    def __init__(s, **k):
        s.__dict__.update(s.DEFAULT); s.__dict__.update(k); s.E = V(.0318, -.0672, 1.6515); s.er = .0122 * s.eye; a = math.radians(5); s.ef = V(math.sin(a), -math.cos(a), -.03); s.ef /= np.linalg.norm(s.ef)
        sl = math.radians(s.slant); u = V(0, 0, 1); u = unit(u - s.ef * (u @ s.ef)); sd = np.cross(s.ef, u); sd = sd if sd[0] > 0 else -sd; s.ea = sd * math.cos(sl) + u * math.sin(sl); s.eu = unit(u - s.ea * (u @ s.ea))

    # eye opening in the eye frame: a = towards the temple, b = up (metres)
    def lid_up(s, a): t = np.clip((a / s.eye + .0005) / .0148, -1, 1); return (.0060 * s.open * (1 - np.abs(t) ** 2.3) ** .75 * (1 - .10 * t) - .0004) * s.eye
    def lid_lo(s, a): t = np.clip((a / s.eye + .0005) / .0148, -1, 1); return (-.0036 * (.5 + .5 * s.open) * (1 - np.abs(t) ** 2.4) ** .8 * (1 + .28 * t) - .0004) * s.eye
    def eye_loc(s, P): q = P - s.E.astype(F); return q @ s.ea.astype(F), q @ s.eu.astype(F), q @ s.ef.astype(F)

    def skull(s, P):
        """smooth head without face details, for hair and hats"""
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); d = ell(P, (0, .012, 1.684), (.0755, .0965, .0905)); d = smin(d, ell(P, (0, -.022, 1.682), (.066, .067, .074)), .03); return smin(d, ell(P, (0, .02, 1.63), (.062, .075, .065)), .04)

    def __call__(s, P):
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); j, x, y, z = s.jaw, *P.T
        d = s.skull(P)
        d = smin(d, ell(P, (0, -.030, 1.628), (.0585 * (.5 + .5 * j) + s.fat, .0535, .060)), .03)
        d = smin(d, rcone(P, (.0500 * j + s.fat, .004, 1.592), (.0165 * j, -.068, 1.5555), .0130 + s.fat * .5, .0125), .022)          # jaw line
        d = smin(d, ell(P, (0, -.030, 1.590), (.045 * j, .055, .036)), .03)
        d = smin(d, ell(P, (0, -.0785, 1.5555), (.0175 * s.chin, .0125, .0130)), .016)                                   # chin
        d = smin(d, ell(P, (.0455 * (.6 + .4 * s.cheek), -.0465, 1.6280), (.0205, .0225, .0145), rotm(0, 20, 0)), .030)       # cheekbone
        d = smin(d, ell(P, (.0370 * (.5 + .5 * j) + s.fat, -.0400, 1.6010), (.0165, .0250, .0250)), .032)                       # cheek
        if s.gaunt: d = smax(d, -ell(P, (.0615, -.062, 1.590), np.array((.012, .020, .020)) * s.gaunt, rotm(0, 0, 30)), .040)                    # hollow under the cheekbone
        # brow ridge and eye socket
        d = smax(d, -ell(P, (.0330, -.0935, 1.6520), (.0215, .0165, .0125)), .013)
        d = smin(d, chain(P, [(.010, -.0800, 1.6660, .0085 * s.brow), (.030, -.0790, 1.6715, .0090 * s.brow), (.050, -.0640, 1.6700, .0075 * s.brow)]), .012)
        # eyelids: a shell around the eyeball with an almond cut out
        e = np.linalg.norm(P - s.E.astype(F), axis=1) - s.er * 1.135; d = smin(d, e, .008)
        # nose
        n, nl = s.nose, s.nose_len; d = smin(d, chain(P, [(0, -.0800, 1.6640, .0060), (0, -.0915, 1.6450, .0056 * n), (0, -.1025, 1.6220 - nl * .5, .0062 * n), (0, -.1070, 1.6120 - nl, .0076 * n)]), .012); d = smin(d, chain(P, [(0, -.0800, 1.6500, .0050), (0, -.0915, 1.6220, .0060 * n), (0, -.0940, 1.6100 - nl, .0072 * n)]), .008)
        d = smin(d, ell(P, (.0105 * n, -.0960, 1.6085 - nl), (.0064 * n, .0092, .0066 * n)), .007)
        d = smin(d, ell(P, (0, -.0985, 1.6055 - nl), (.0042, .0080, .0050)), .006)
        d = smax(d, -ell(P, (.0056 * n, -.0990, 1.5998 - nl), (.0026 * n, .0050, .0030)), .003)
        # mouth: muzzle, lips, parting line
        d = smin(d, ell(P, (0, -.0720, 1.5815), (.0290, .0205, .0210)), .018)
        L = s.lips; zc = 1.5793 + .0014 * (x / .024) ** 2 + .0009 * bump(x, .009, .006)
        d = smin(d, chain(P, [(0, -.0890, 1.5822, .0032 * L), (.0065, -.0888, 1.5836, .0036 * L), (.0150, -.0845, 1.5820, .0026 * L), (.0230, -.0780, 1.5800, .0010)]), .0045)
        d = smin(d, chain(P, [(0, -.0882, 1.5752, .0042 * L), (.0085, -.0870, 1.5754, .0038 * L), (.0195, -.0800, 1.5784, .0014)]), .0045)
        d = d + .0017 * np.exp(-((z - zc) / .0013) ** 2) * ss(.0245, .0190, x) * (y < -.06)
        d = d + .0011 * bump(x, 0, .0032) * bump(z, 1.5945 - nl * .4, .0055) * (y < -.06)                                       # philtrum
        d = d + .0016 * bump(x, 0, .012) * bump(z, 1.5665, .0045) * (y < -.05)
        if s.age: d = d + .0014 * s.age * bump(x - (.017 + (1.612 - z) * .42), 0, .0026) * ss(1.578, 1.590, z) * ss(1.616, 1.606, z) * (y < -.05)
        a, b, c = s.eye_loc(P); al = np.maximum(b - s.lid_up(a), s.lid_lo(a) - b); al = np.maximum(al, np.abs(a + .0005 * s.eye) - .0149 * s.eye); d = np.where((c > 0) & (e < .02), smax(d, -al, .0016), d)
        d = d + .0009 * bump(b - s.lid_up(a) - .0034 * s.eye, 0, .0008) * (np.abs(a) < .016) * (c > 0) * ss(.018, .011, np.abs(a))          # lid crease
        # ear
        if s.ear:
            R = rotm(0, -10, 0) @ rotm(0, 0, 24) @ rotm(-10); c = V(.0775, .014, 1.6400); k = s.ear; ear = ell(P, c, (.0075 * k, .0185 * k, .0310 * k), R); lobe = ell(P, c + V(-.003, -.006, -.026), (.0055, .009, .010), R); ear = smin(ear, lobe, .008)
            dish = ell(P, c + V(.0075, -.002, .003), (.0066 * k, .0125 * k, .0215 * k), R); ear = smax(ear, -dish, .004); ear = smin(ear, ell(P, c + V(.0010, .0015, .001), (.0055, .0060, .0145), R), .005); ear = smin(ear, ell(P, c + V(0, -.0145, -.004), (.004, .004, .006)), .005)
            d = smin(d, ear, .006)
        return smin(d, rcone(P, (0, .030, 1.45), (0, .010, 1.60), .0575 * s.neck, .0530 * s.neck), .022)


# ---------------------------------------------------------------- meshing of a field
def axis(lo, hi, h, bands=()):
    x = [lo]
    while x[-1] < hi: x.append(x[-1] + min([h] + [q for a, b, q in bands if a <= x[-1] < b]))
    return np.array(x, F)


def surface_nets(f, X, Y, Z, band=.02):
    """triangles of f = 0 on a rectilinear grid (outward orientation)"""
    n = [len(X), len(Y), len(Z)]; ax = (X, Y, Z); q = 4; ci = [np.unique(np.r_[np.arange(0, m, q), m - 1]) for m in n]; D_ = f(np.stack(np.meshgrid(*[a[c] for a, c in zip(ax, ci)], indexing='ij'), -1).reshape(-1, 3)).reshape([len(c) for c in ci])
    for k, a in enumerate(ci): i = np.clip(np.searchsorted(a, np.arange(n[k]), 'right') - 1, 0, len(a) - 2); t = ((np.arange(n[k]) - a[i]) / (a[i + 1] - a[i])).astype(F); sh = [1, 1, 1]; sh[k] = n[k]; D_ = np.take(D_, i, k) * (1 - t.reshape(sh)) + np.take(D_, i + 1, k) * t.reshape(sh)
    I = np.argwhere(np.abs(D_) < band)
    for c in np.array_split(I, max(1, len(I) // 400000)): D_[tuple(c.T)] = f(np.stack([ax[k][c[:, k]] for k in range(3)], 1))
    s = D_ < 0; m = [slice(0, -1), slice(1, None)]; cnt = sum(s[a, b, c].astype(np.int8) for a in m for b in m for c in m); act = (cnt > 0) & (cnt < 8); idx = np.full(act.shape, -1, np.int32); cells = np.argwhere(act); idx[act] = np.arange(len(cells)); acc = np.zeros((len(cells), 3)); w = np.zeros(len(cells))
    for a in range(3):
        b, c = [i for i in range(3) if i != a]
        for u in (0, 1):
            for v in (0, 1):
                o = [0, 0, 0]; o[b] = u; o[c] = v; i0 = cells + o; o[a] = 1; i1 = cells + o; d0, d1 = D_[tuple(i0.T)], D_[tuple(i1.T)]; k = (d0 < 0) != (d1 < 0); t = d0[k] / (d0[k] - d1[k]); p0, p1 = (np.stack([ax[j][i[k, j]] for j in range(3)], 1) for i in (i0, i1)); acc[k] += p0 + (p1 - p0) * t[:, None]; w[k] += 1
    P = acc / w[:, None]; T = []
    for a in range(3):
        b, c = [(1, 2), (2, 0), (0, 1)][a]; s0 = [slice(None)] * 3; s1 = list(s0); s0[a] = slice(0, -1); s1[a] = slice(1, None); e = np.argwhere(s[tuple(s0)] != s[tuple(s1)]); e = e[(e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < n[b] - 1) & (e[:, c] < n[c] - 1)]; ins = s[tuple(e.T)]
        def g(db, dc): k = e.copy(); k[:, b] -= db; k[:, c] -= dc; return idx[tuple(k.T)]
        Q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1); Q[~ins] = Q[~ins][:, ::-1]; T += [Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]
    return P, np.concatenate(T)


def decimate(P, T, target, keep=None):
    """edge-collapse to about target triangles. keep: per-vertex importance 0..1 (1 = keep dense)"""
    me = bpy.data.meshes.new('_d'); me.from_pydata(P.tolist(), [], T.tolist()); ob = bpy.data.objects.new('_d', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, target / len(T))
    if keep is not None:
        g = ob.vertex_groups.new(name='k'); q = np.round(np.clip(1 - keep, 0, 1) * 10).astype(int)
        for lv in range(11):
            i = np.flatnonzero(q == lv)
            if len(i): g.add(i.tolist(), lv / 10, 'REPLACE')
        m.vertex_group = 'k'; m.vertex_group_factor = 1.
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P2 = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', P2); T2 = np.empty(len(e.loop_triangles) * 3, int); e.loop_triangles.foreach_get('vertices', T2)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return P2.reshape(-1, 3), T2.reshape(-1, 3)


# ---------------------------------------------------------------- skin weights: functions of the rest position
def one(P, bone): W = np.zeros((len(P), len(BN))); W[:, BI[bone]] = 1; return W


def ladder(P, coord, bones, cuts, half):
    """bones[0] before cuts[0], bones[1] between cuts[0] and cuts[1] ... along coord, with smooth blends of half width"""
    W = np.zeros((len(P), len(BN))); half = np.broadcast_to(half, len(cuts)); c = [np.ones(len(P))] + [ss(k - h, k + h, coord) for k, h in zip(cuts, half)] + [np.zeros(len(P))]
    for i in range(1, len(c)): c[i] = np.minimum(c[i], c[i - 1])
    for i, b in enumerate(bones): W[:, BI[b]] += c[i] - c[i + 1]
    return W


def w_torso(P): return ladder(P, P[:, 2] + .25 * (P[:, 1] - .01) * ss(1.42, 1.5, P[:, 2]), ['hips', 'spine1', 'spine2', 'chest', 'neck', 'head'], [1.06, 1.18, 1.30, 1.485, 1.560], [.05, .055, .055, .035, .025])


def arm_s(P): A = np.array(P, float); A[:, 0] = np.abs(A[:, 0]); q = A - SH; return q @ D, q @ OUT                 # distance along the arm (elbow .275, wrist .53), distance away from its axis


def w_arm(P, force=False, elbow=.045, shoulder=(-.065, .075)):
    """torso + clavicle + arm. force = True: the points belong to a sleeve / arm; False: the arm influence fades away from the arm axis (bodices)"""
    W = w_torso(P); s, o = arm_s(P); m = 1. if force else 1 - ss(.06, .14, -o) ; a = m * ss(*shoulder, s); side = P[:, 0] > 0; cl = (1 - a) * ss(.03, .15, np.abs(P[:, 0])) * ss(1.27, 1.42, P[:, 2]) * .8 * (1 - ss(1.50, 1.56, P[:, 2])); k = (1 - a) * (1 - cl / np.maximum(1 - a, 1e-6)); W *= k[:, None]
    b, h = ss(.275 - elbow, .275 + elbow, s), ss(.505, .548, s)
    for S, sel in (('L', side), ('R', ~side)): W[:, BI['clavicle_' + S]] += cl * sel; W[:, BI['upperarm_' + S]] += a * (1 - b) * sel; W[:, BI['forearm_' + S]] += a * b * (1 - h) * sel; W[:, BI['hand_' + S]] += a * b * h * sel
    return W


def w_leg(P, knee=.055, hip=(1.0, .80), split=.035):
    x, y, z = P.T; W = np.zeros((len(P), len(BN))); t = ss(*hip, z); k = ss(.505 + knee, .505 - knee, z); f = ss(.115, .070, z + .35 * np.maximum(-y - .02, 0) * 0); toe = ss(-.092, -.122, y) * f; L = ss(-split, split, x); W[:, BI['hips']] = 1 - t
    for S, q in (('L', L), ('R', 1 - L)): W[:, BI['thigh_' + S]] = t * q * (1 - k); W[:, BI['shin_' + S]] = t * q * k * (1 - f); W[:, BI['foot_' + S]] = t * q * k * (f - toe); W[:, BI['toe_' + S]] = t * q * k * toe
    return W


def w_coat(P, follow=.78):
    """skirt of a coat: spring bones coatF / coatB / coatS by angle. follow = overall share given to the thighs (nearly all of it in front, little behind), so that the cloth yields to the legs even before the springs react"""
    x, y, z = P.T; r = np.hypot(x, y - .01) + 1e-6; c, s = -(y - .01) / r, x / r; T = w_torso(P); l1, l2 = ss(1.0, .90, z), ss(.80, .66, z); W = T * (1 - l1)[:, None]; f = follow * l1 * ss(.98, .78, z) * np.interp(c, [-1, -.6, -.1, .3, 1], [.05, .32, .95, 1.05, 1.05])
    for b, k in (('coatF', np.maximum(c, 0) ** 2), ('coatB', np.maximum(-c, 0) ** 2), ('coatSL', np.maximum(s, 0) ** 2), ('coatSR', np.maximum(-s, 0) ** 2)):
        n = (lambda i: f'{b[:-1]}{i}_{b[-1]}') if 'S' in b[4:] else (lambda i: f'{b}{i}'); W[:, BI[n(1)]] += k * (l1 - f) * (1 - l2); W[:, BI[n(2)]] += k * (l1 - f) * l2
    L = ss(-.06, .06, x); W[:, BI['thigh_L']] += f * L; W[:, BI['thigh_R']] += f * (1 - L); return W


def w_hand(P, thumb):
    """thumb: mask 0..1 of the vertices that belong to the thumb"""
    s, _ = arm_s(P); S = 'L' if P[:, 0].mean() > 0 else 'R'; W = ladder(P, s, [f'{b}_{S}' for b in ('forearm', 'hand', 'fingers1', 'fingers2')], [.527, .620, .661], [.020, .010, .007]); W *= (1 - thumb)[:, None]; W[:, BI['thumb_' + S]] += thumb; return W


# ---------------------------------------------------------------- parts
class Part:
    """P n x 3, T m x 3, ST m x 3 x 2 (metres, per corner: atlas position and paint coordinates), mat, paint(P, N, st) -> sRGB n x 3 or an sRGB triple, W n x bones.
    isl: parts with the same island name share texels (mirrored limbs). skip: triangles that reuse the texels of others (undersides). uv: 'atlas' or metres per tile of a shared material"""
    def __init__(s, P, T, ST, mat, paint=(1, 1, 1), W=None, N=None, isl=None, crease=50, dens=1., skip=None, tint=1.):
        s.P, s.T, s.ST, s.mat, s.paint, s.W, s.N, s.crease, s.dens, s.tint = np.asarray(P, float), np.asarray(T, int), np.asarray(ST, float), mat, paint, W, N, crease, dens, tint; s.isl = isl or f'i{id(s)}'; s.skip = np.zeros(len(T), bool) if skip is None else skip; s.shared = False; s.occ = True          # occ: casts ambient occlusion

    def skin(s, w): s.W = w(s.P) if callable(w) else one(s.P, w) if isinstance(w, str) else w; return s
    def mirror(s):
        o = Part(s.P * MIRROR, s.T[:, ::-1], s.ST[:, ::-1], s.mat, s.paint, None if s.W is None else s.W[:, SWAP], None if s.N is None else s.N * MIRROR, s.isl, s.crease, s.dens, s.skip.copy(), s.tint); o.shared = True; return o
    def cull(s, keep):
        """keep: mask of triangles; drops unused vertices"""
        s.T, s.ST, s.skip = s.T[keep], s.ST[keep], s.skip[keep]; u, i = np.unique(s.T, return_inverse=True); s.T = i.reshape(-1, 3); s.P = s.P[u]; s.W = None if s.W is None else s.W[u]; s.N = None if s.N is None else s.N[u]; return s


def _grid_normals(P, closed):
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1) if closed else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); return unit(np.cross(du, dv))


def sheet(P, mat, paint=(1, 1, 1), closed=False, th=0., hem=None, w=None, out=None, isl=None, crease=50, dens=1., caps=(False, False), disp=None, uvscale=1., tint=1.):
    """cloth or tube from a grid of points P[rows, cols, 3]. closed: columns wrap around. th: thickness; the underside is built only within `hem` cells of an open edge (None = everywhere).
    out: a point or function(P) -> points; the surface is oriented away from it (default: the centroid of each row for closed grids). disp: rows x cols displacement along the normal, applied first.
    st = arc length (u around, v along). caps: close the first / last row with a fan. w: weight function."""
    P = np.asarray(P, float); R, C_ = P.shape[:2]; N = _grid_normals(P, closed); ref = P.mean(1, keepdims=True) if out is None else out(P) if callable(out) else np.asarray(out, float); flip = ((P - ref) * N).sum() < 0
    if flip: N = -N
    if disp is not None: P = P + N * np.asarray(disp)[..., None]; N = _grid_normals(P, closed) * (-1 if flip else 1)
    Q = np.concatenate([P, P[:, :1]], 1) if closed else P; u = np.linalg.norm(np.diff(Q, axis=1), axis=2).mean(0); u = np.r_[0, np.cumsum(u)] * uvscale; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))] * uvscale
    cs = C_ if closed else C_ - 1; r, c = (a.ravel() for a in np.meshgrid(np.arange(R - 1), np.arange(cs), indexing='ij')); c1 = (c + 1) % C_; a, b, d, e = r * C_ + c, r * C_ + c1, (r + 1) * C_ + c1, (r + 1) * C_ + c; st = lambda i, j: np.stack([u[j], v[i]], 1)
    # split each quad along its shorter diagonal
    X = P.reshape(-1, 3); alt = np.linalg.norm(X[a] - X[d], axis=1) <= np.linalg.norm(X[b] - X[e], axis=1); T1 = np.where(alt[:, None], np.stack([a, b, d], 1), np.stack([a, b, e], 1)); T2 = np.where(alt[:, None], np.stack([a, d, e], 1), np.stack([b, d, e], 1)); sa, sb, sd, se = st(r, c), st(r, c + 1), st(r + 1, c + 1), st(r + 1, c); m = alt[:, None, None]
    S1 = np.where(m, np.stack([sa, sb, sd], 1), np.stack([sa, sb, se], 1)); S2 = np.where(m, np.stack([sa, sd, se], 1), np.stack([sb, sd, se], 1)); T = np.vstack([T1, T2]); S = np.vstack([S1, S2]); W = w(X) if w else None; X0 = X; skip = np.zeros(len(T), bool)
    if th:
        near = np.minimum(r, R - 2 - r); near = near if closed else np.minimum(near, np.minimum(c, cs - 1 - c)); k = np.ones(len(r), bool) if hem is None else near < hem; kk = np.r_[k, k]; n = len(X); X = np.vstack([X, X - N.reshape(-1, 3) * (np.asarray(th).reshape(-1, 1) if np.ndim(th) else th)]); T = np.vstack([T, T[kk][:, ::-1] + n]); S = np.vstack([S, S[kk][:, ::-1]])
        E = [(np.arange(cs), (np.arange(cs) + 1) % C_, 0, np.arange(cs)), ((np.arange(cs) + 1) % C_ + (R - 1) * C_, np.arange(cs) + (R - 1) * C_, R - 1, np.arange(cs))]
        RT, RS = [], []
        for i0, i1, row, col in E: s0 = st(np.full(cs, row), col); RT += [np.stack([i1, i0, i0 + n], 1), np.stack([i1, i0 + n, i1 + n], 1)]; RS += [np.repeat(s0[:, None], 3, 1)] * 2
        if not closed:
            q = np.arange(R - 1)
            for i0, i1, j in ((q * C_ + C_, q * C_, 0), (q * C_ + C_ - 1, q * C_ + 2 * C_ - 1, C_ - 1)): s0 = st(q, np.full(R - 1, j)); RT += [np.stack([i1, i0, i0 + n], 1), np.stack([i1, i0 + n, i1 + n], 1)]; RS += [np.repeat(s0[:, None], 3, 1)] * 2
        T = np.vstack([T] + RT); S = np.vstack([S] + RS); W = None if W is None else np.vstack([W, W]); skip = np.zeros(len(T), bool); skip[len(T1) * 2:] = True
    for q, row in zip(caps, (0, R - 1)):
        if not q: continue
        n = len(X); X = np.vstack([X, X0[row * C_:(row + 1) * C_].mean(0)]); i = np.arange(cs) + row * C_; k = (np.arange(cs) + 1) % C_ + row * C_; t = np.stack([k, i, np.full(cs, n)], 1) if row == 0 else np.stack([i, k, np.full(cs, n)], 1); T = np.vstack([T, t]); S = np.vstack([S, np.repeat(st(np.full(cs, row), np.arange(cs))[:, None], 3, 1)]); skip = np.r_[skip, np.ones(cs, bool)]; W = None if W is None else np.vstack([W, W[row * C_:(row + 1) * C_].mean(0)])
    if flip: T = T[:, ::-1]; S = S[:, ::-1]
    p = Part(X, T, S, mat, paint, W, None, isl, crease, dens, skip, tint).cull(np.ones(len(T), bool)); return p


def tube(path, n=8, mat='cloth_x', paint=(1, 1, 1), up=(0, 0, 1), rad=None, twist=0., phase=0., **kw):
    """swept tube. path: rows (x, y, z, ra[, rb]); ra across `side`, rb along `up`. rad(t rows x 1, angle cols) -> multiplier or, if it returns a tuple, (multiplier, metres)"""
    k = max(len(q) for q in path); p = np.array([[*q, *[q[-1]] * (k - len(q))] for q in path], float); c = p[:, :3]; ra = p[:, 3:4]; rb = p[:, 4:5] if p.shape[1] > 4 else ra; t = unit(np.gradient(c, axis=0)); up = np.asarray(up, float) if np.ndim(up) == 1 else up; b = unit(np.cross(np.broadcast_to(up, t.shape), t)); nn = np.cross(t, b); a = np.arange(n) / n * TAU + phase + twist * np.linspace(0, 1, len(c))[:, None]
    m, ad = 1., 0.
    if rad is not None: q = rad(np.linspace(0, 1, len(c))[:, None], a); m, ad = q if isinstance(q, tuple) else (q, 0.)
    P = c[:, None] + b[:, None] * ((ra * m + ad) * np.cos(a))[..., None] + nn[:, None] * ((rb * m + ad) * np.sin(a))[..., None]; return sheet(P, mat, paint, closed=True, **kw)


def field_part(f, P, T, mat, paint, st, **kw):
    """decimated field mesh -> Part with exact gradient normals. st(P, T) -> m x 3 x 2"""
    return Part(P, T, st(P, T), mat, paint, N=unit(grad(f, P, .0008)), **kw)


# ---------------------------------------------------------------- head
def head_st(P, T):
    """cylindrical, front stretched, throat and chest compressed; seam at the back"""
    a = np.arctan2(P[:, 0], -(P[:, 1] + .01)); A = a[T]; A = np.where((A.max(1) - A.min(1))[:, None] > math.pi, np.where(A < 0, A + TAU, A), A); z = P[:, 2][T]; g = lambda q: .105 * (np.tanh(q * .75) * .9 + q * .32); return np.stack([g(A) + .5, np.where(z > 1.53, z - 1.53, (z - 1.53) * .45)], -1)


def bust(face, body, paint, tris=6200, mat='skin_x', h=.0022, fine=.0013, low=1.24, isl='bust', width=.13):
    """head, neck and the chest down to `low` in one mesh"""
    def f(P):
        d = np.full(len(P), 9, F); m = P[:, 2] > 1.47; d[m] = face(P[m]); k = P[:, 2] < 1.60
        if k.any(): d[k] = smin(d[k], body(P[k], arms=False), .012)
        return d
    X = axis(-width, width, h, [(-.052, .052, fine)]); Y = axis(-.135, .135, h * 1.2, [(-.118, -.052, fine)]); Z = axis(low - .02, 1.80, h * 1.3, [(1.54, 1.69, fine)]); P, T = surface_nets(f, X, Y, Z)
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; front = ss(-.035, -.06, y); eye = np.exp(-(((x - .032) / .020) ** 2 + ((z - 1.652) / .013) ** 2) ** 2) * front; mouth = np.exp(-((x / .028) ** 2 + ((z - 1.579) / .009) ** 2) ** 2) * front; nose = np.exp(-((x / .018) ** 2 + ((z - 1.608) / .013) ** 2) ** 2) * front; ear = ss(.071, .078, x) * (np.abs(z - 1.64) < .04) * .55
    keep = np.clip(np.maximum.reduce([eye, mouth * .92, nose * .85, ear, front * (z > 1.535) * .5, .10 * (z > 1.5)]), 0, 1); P, T = decimate(P, T, tris, keep); T = T[(P[T][:, :, 2].min(1) > low) & (np.abs(P[T][:, :, 0]).max(1) < width - .008)]
    p = field_part(f, P, T, mat, paint, head_st, isl=isl, dens=2.1); p.W = w_arm(p.P); q = ss(1.525, 1.575, p.P[:, 2]) * (np.arange(1) == 0); h_ = one(p.P, 'head'); k = np.maximum(ss(1.53, 1.56, p.P[:, 2]), ss(-.03, -.055, p.P[:, 1]) * ss(1.52, 1.545, p.P[:, 2]))[:, None]; p.W = p.W * (1 - k) + h_ * k; p.f = f; return p


def eyes(face, mat='skin_x', iris='4a2c1a', lash='17110f', isl='eye', n=(17, 11)):
    """eyeball patches with painted iris and highlight, and upper lash strips"""
    r = face.er; az, el = np.meshgrid(np.linspace(-1.35, 1.35, n[0]), np.linspace(-.75, .75, n[1])); q = np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], -1); P = face.E + r * (q[..., :1] * face.ea + q[..., 1:2] * face.eu + q[..., 2:] * face.ef); A = r * q[..., 0]; B = r * q[..., 1]; col = rgb(iris)
    p = sheet(P, mat, None, w=lambda X: one(X, 'head'), out=face.E, isl=isl, dens=6.)
    def paint(Q, N, st):
        a, b, _ = face.eye_loc(Q.astype(F)); s = r / .0122; a, b = a / s, b / s; b0 = .0010; d = np.hypot(a, b - b0); R = .0060; an = np.arctan2(b - b0, a); c = mix(rgb('e9e3da')[None], rgb('b98f82')[None], ss(.008, .0145, np.abs(a)) * .7); i = mix(col[None] * .75, (col * 1.9 + .05)[None], ss(.002, -.0052, b - b0) * ss(R, R * .45, d)); i = i * (1 + .10 * np.sin(an * 23) * ss(.002, .004, d))[:, None]
        i = mix(i, rgb('120b08')[None], np.maximum(ss(.0029, .0024, d), ss(R * .80, R * .97, d) * .85)); c = mix(c, i, ss(R * 1.05, R * .97, d)); c = c * (1 - .55 * ss(-.0015, .0055, b - face.lid_up(a * s) / s + .004))[:, None]        # shadow of the lid
        c = mix(c, np.ones((1, 3)), np.maximum(ss(.0016, .0011, np.hypot(a + .0020, b - .0030)), .55 * ss(.0009, .0005, np.hypot(a - .0022, b + .0014)))); return c
    p.paint = paint; a = np.linspace(-.0142, .0168, 13) * face.eye; w = np.interp(a / face.eye, [-.0142, -.008, .004, .013, .0168], [.0006, .0015, .0024, .0026, .0004]); b = face.lid_up(a) + np.where(a > .0135 * face.eye, (a - .0135 * face.eye) * .5, 0); rows = []
    for k, off in ((-.25, .0016), (.35, .0014), (1., .0003)): Q = face.E + np.outer(a, face.ea) + np.outer(b + w * k, face.eu) + face.ef * r * .9; Q = project(face, Q, .0, 3) if False else _drop(face, Q, face.ef, off); rows.append(Q)
    l = sheet(np.array(rows), mat, rgb(lash), w=lambda X: one(X, 'head'), out=face.E, isl=isl + 'lash', dens=1.); return [p, p.mirror(), l, l.mirror()]


def _drop(f, Q, d, off):
    """slides points along -d from outside until they touch f = off"""
    Q = np.array(Q, float) + d * .012
    for _ in range(24): Q -= d * np.clip(f(Q.astype(F)) - off, -.004, .004)[:, None] * .8
    return Q


def skin_paint(face, tone='c98e69', shadow='8f4f3c', lip='a85f50', brow='1a1412', brow_w=1., stubble=.5, scar=True, blush=.5, hair_line=None, hair='14131a'):
    """painter for bust() / hand(): skin tone with warm planes, brows, lips, stubble, optional scar"""
    tone, shadow, lip, brow, hair = (rgb(c) for c in (tone, shadow, lip, brow, hair)); warm = np.clip(tone * V(1.06, .74, .66), 0, 1)
    def paint(P, N, st):
        x, y, z = P.T; ax = np.abs(x); front = ss(-.02, -.05, y); hd = ss(1.535, 1.55, z); n = fbm(P, 38, 3); c = np.repeat(tone[None], len(P), 0) * (1 + .035 * n + .05 * np.clip(N[:, 2], -1, 1))[:, None]
        c = mix(c, warm[None], hd * front * blush * np.clip(bump(ax, .045, .018) * bump(z, 1.628, .016) * .55 + bump(ax, 0, .014) * bump(z, 1.612, .012) * .7 + bump(ax, .078, .01) * .4, 0, 1)); c = mix(c, warm[None], ss(.068, .078, ax) * hd * .35)
        a, b, e = face.eye_loc(np.stack([ax, y, z], 1).astype(F)); r = np.hypot(a / 1.45, b * 1.15 - .001); c = mix(c, shadow[None], hd * front * .42 * ss(.0165, .007, r) * (e > 0)); up, lo = face.lid_up(a), face.lid_lo(a); inside = (np.abs(a) < .0150 * face.eye) & (e > 0); c = mix(c, shadow[None] * .55, front * inside * ss(.0024, .0002, np.maximum(b - up, lo - b)) * np.where(b > 0, .9, .55))
        c = mix(c, shadow[None], hd * front * .5 * np.maximum(ss(1.6060, 1.6010, z) * ss(1.5955, 1.5995, z) * ss(.016, .010, ax), .5 * bump(ax - .0165, 0, .0022) * bump(z, 1.6085, .006)))        # under the nose
        # lips
        zc = 1.5793 + .0014 * (ax / .024) ** 2 + .0009 * bump(ax, .009, .006); w = np.clip(1 - (ax / .0238) ** 2, 0, 1); hi = zc + .0056 * w ** .6 * (1 - .18 * bump(ax, 0, .003)); lo_ = zc - .0070 * w ** .7; m = ss(-.0006, .0010, np.minimum(hi - z, z - lo_)) * front * (ax < .0240); c = mix(c, (lip * (1.0))[None], m * .5 * np.where(z > zc, 1., .7)); c = mix(c, rgb('3c1a18')[None], front * ss(.0011, .0003, np.abs(z - zc)) * ss(.0250, .0215, ax) * .85)
        # stubble: jaw, chin, moustache
        if stubble:
            s = np.maximum.reduce([ss(1.578, 1.566, z) * ss(1.525, 1.545, z) * front, ss(.028, .040, ax) * ss(1.612, 1.588, z) * ss(1.53, 1.55, z) * ss(.03, 0, y), bump(z, 1.5915, .0045) * ss(.0285, .020, ax) * front * (1 - .6 * bump(ax, 0, .003)), ss(.066, .072, ax) * ss(-.03, -.018, y) * ss(.004, -.006, y) * ss(1.60, 1.62, z)]) * (1 - m); g = noise(P, 1500, 5); c = mix(c, (tone * .42 + V(.02, .03, .05))[None], stubble * s * np.clip(.62 + .55 * g, 0, 1))
        # brows: tapered blades, low near the nose
        t = np.clip((ax - .0085) / .0445, 0, 1); bz = 1.6668 + .0098 * t ** .75 - .0060 * ss(.62, 1, t); th = .0038 * brow_w * (1 - ss(.45, 1.05, t)) * (.35 + .65 * ss(-.05, .22, (ax - .0085) / .0445)) + .0003; j = .0007 * noise(np.stack([ax * 700, z * 90, z * 0], 1), 1, 7); m = ss(.0010, -.0006, np.abs(z - bz + j) - th) * front * (ax > .0070) * (ax < .0545); c = mix(c, brow[None], m * .93)
        if scar:
            for (x0, z0), (x1, z1), wd in (((.0545, 1.6360), (.0270, 1.5920), .0011), ((.0170, 1.6900), (.0230, 1.6620), .0008)): p, q = V(x0, z0), V(x1, z1); L = np.linalg.norm(q - p); u = (q - p) / L; o = np.stack([x, z], 1) - p; s = o @ u; k = np.abs(o[:, 0] * u[1] - o[:, 1] * u[0] + .0012 * np.sin(s * 160)); e_ = ss(-.001, .006, s) * ss(L + .001, L - .008, s) * front; c = mix(c, (tone * V(.86, .56, .50))[None], e_ * ss(wd * 2.6, wd * 1.2, k) * .8); c = mix(c, np.clip(tone * V(1.16, 1.10, 1.08), 0, 1)[None], e_ * ss(wd, wd * .3, k) * .9)
        if hair_line is not None: aa = np.arctan2(x, -(y - .01)); c = mix(c, hair[None], ss(-.008, .003, z - hair_line(np.abs(aa)) + .0055 * noise(np.stack([aa * 95, z * 12, z * 0], 1), 1, 8)) * ss(1.55, 1.57, z) * .95)
        return np.clip(c, 0, 1)
    return paint


# ---------------------------------------------------------------- hands
def hand_field(size=1., lift=.009, iron=False):
    """left hand in hand coordinates (s along the arm from the wrist, f towards the front = thumb side, o = back of the hand). lift: the hand sits this much behind the bone line so that a grip fits in the palm"""
    L = [(.0235, .088, .034, .024, .020, .0078), (.0080, .092, .038, .027, .022, .0082), (-.0080, .089, .035, .025, .021, .0078), (-.0225, .083, .028, .020, .018, .0068)]
    def prims(q):
        P = q; k = .010; d = ell(P, (.046, .001, lift), (.050, .0365 * size, .0140)); d = smin(d, rcone(P, (-.03, 0, .001), (.012, 0, lift * .7), .0245, .0225), .022); d = smin(d, ell(P, (.028, .020, lift - .009), (.026, .016, .012)), .014); d = smin(d, ell(P, (.040, -.020, lift - .008), (.034, .012, .010)), .012); fing = np.full(len(P), 9, F)
        for i, (f, k0, a, b, c, r) in enumerate(L):
            sp = 1 + .12 * (1.5 - abs(i - 1.5)); f0, f1 = f, f * 1.16; z0 = lift + .0015; pts = [(k0 - .012, f0, z0, r * 1.12), (k0 + a * .5, f0 + (f1 - f0) * .4, z0, r * .97), (k0 + a, f0 + (f1 - f0) * .6, z0 - .0008, r * 1.02), (k0 + a + b, f0 + (f1 - f0) * .85, z0 - .0035, r * .93), (k0 + a + b + c * .8, f1, z0 - .0085, r * .80)]; e = chain(P, pts)
            if iron: s = P[:, 0] - k0; e = e - .0016 * np.maximum.reduce([bump(s, a * u, .0045) for u in (0., .55, 1.05, 1.6)]) + .0010
            fing = smin(fing, e, .0016); d = smin(d, ell(P, (k0 - .003, f0, lift + .009), (.0085, .0065, .0055)), .007)
        d = smin(d, fing, .006); th = chain(P, [(.018, .018, lift - .006, .0135), (.040, .035, lift - .010, .0110), (.066, .050, lift - .012, .0092), (.086, .058, lift - .013, .0076)]); return d, th
    return prims


def _hand_xf(side):
    A = np.stack([D, FRONT, OUT], 1); return (lambda P: (np.asarray(P, float) * (V(1, 1, 1) if side == 'L' else MIRROR) - WR) @ A), (lambda q: (q @ A.T + WR) * (V(1, 1, 1) if side == 'L' else MIRROR))


def hand(side, paint, tris=1500, mat='skin_x', size=1., grow=0., iron=False, start=-.02, isl=None, h=.0021):
    """skinned hand from the wrist to the fingertips. grow: thickness added (gloves). iron: segmented gauntlet fingers"""
    pr = hand_field(size, iron=iron); g = lambda q: (lambda a: smin(a[0], a[1], .010) - grow)(pr(q)); P, T = surface_nets(g, axis(-.04, .20, h), axis(-.055, .085, h), axis(-.035, .045, h)); P, T = decimate(P, T, tris, .15 + .55 * ss(.08, .13, P[:, 0])); T = T[P[T][:, :, 0].min(1) > start]; d, t = pr(P.astype(F)); N = unit(grad(g, P.astype(F), .0006)); th = ss(.004, -.004, t - d) * ss(.022, .042, P[:, 0]); back = N[T][:, :, 2].mean(1) > -.05
    st = P[T][:, :, [1, 0]].copy(); st[~back, :, 0] = .15 - st[~back, :, 0]; _, inv = _hand_xf(side); W3 = inv(P); Nw = inv(N + 0) - inv(N * 0)
    if side == 'R': T, st = T[:, ::-1], st[:, ::-1]
    # the hand frame (D, FRONT, OUT) is left-handed or right-handed depending on the side: check the orientation once
    fn = np.cross(W3[T[:, 1]] - W3[T[:, 0]], W3[T[:, 2]] - W3[T[:, 0]])
    if (fn * Nw[T].mean(1)).sum() < 0: T, st = T[:, ::-1], st[:, ::-1]
    p = Part(W3, T, st, mat, paint, None, Nw, isl or f'hand{side}{mat}', dens=1.1); p.W = w_hand(p.P, th); return p.cull(np.ones(len(T), bool))


def hand_paint(tone='c98e69', nail='d8a58c'):
    t0, nl = rgb(tone), rgb(nail)
    def paint(P, N, st):
        s, o = arm_s(P); s = s - .53; n = fbm(P, 45, 2); c = t0[None] * (1 + .04 * n)[:, None]; dors = N @ OUT * np.sign(1) if P[:, 0].mean() > 0 else N @ (OUT * MIRROR); red = np.maximum.reduce([bump(s, k, .006) for k in (.088, .124, .150)]) * .5 + ss(.12, .17, s) * .35; return np.clip(mix(c, (t0 * V(1.02, .74, .66))[None], red + .18 * ss(.2, -.6, dors)), 0, 1)
    return paint


# ---------------------------------------------------------------- hair
def lock(path, w, h, n, mat, paint, normal, wfun, ridge=True, isl='lock', tint=1., occ=True):
    """one tapered lock of hair. path: points; w, h: half width and thickness along it (functions of t 0..1); normal: outward directions at the path points (or one vector). ridge: open strip lying on the skull; False: closed spike"""
    p = spline(np.asarray(path), n); t = np.linspace(0, 1, n); T = unit(np.gradient(p, axis=0)); N = np.asarray(normal, float); N = np.broadcast_to(N, p.shape) if N.ndim == 1 else spline(N, n) if len(N) != n else N; B = unit(np.cross(T, N)); N = np.cross(B, T); ww, hh = w(t)[:, None], h(t)[:, None]
    prof = [(-1, -.5), (-.62, .55), (0, 1.), (.62, .55), (1, -.5)] if ridge else [(-1, 0), (0, 1), (1, 0), (0, -1)]
    P = np.stack([p + B * ww * a + N * hh * b for a, b in prof], 1); q = sheet(P, mat, paint, closed=not ridge, out=lambda X: np.broadcast_to((p - N * .05)[:, None], X.shape) if ridge else X.mean(1, keepdims=True), w=wfun, isl=isl, crease=75, dens=.55, tint=tint)
    q.ST = q.ST / np.maximum(q.ST.reshape(-1, 2).max(0), 1e-9) * V(.05, .16); q.occ = occ; return q


def hair_paint(c0='15141b', c1='39404f'):
    a, b = rgb(c0), rgb(c1)
    def paint(P, N, st):
        u, v = st.T; s = noise(np.stack([u * 420, v * 6, u * 0], 1), 1, 3) * .6 + noise(np.stack([u * 900, v * 9, u * 0], 1), 1, 4) * .4; g = bump(v, .085, .035); return np.clip(mix(a[None] * (1 + .35 * s)[:, None], b[None], np.clip(g * (.45 + .8 * s), 0, 1) * .8), 0, 1)
    return paint


def hair_cap(face, line, mat, paint, th=.007, cols=36, rows=9, wfun=lambda P: one(P, 'head')):
    """close-fitting mass of hair above line(angle) (0 = front, pi = back) on the skull. Returns the Part; use on_skull() to place locks on it"""
    a = (np.arange(cols) / cols - .5) * TAU; R = []
    for t in np.linspace(0, 1, rows): z = line(np.abs(a)); el = np.arcsin(np.clip((z - 1.684) / .095, -.95, .95)); el = el + (math.pi / 2 - .02 - el) * t; Q = V(0, .012, 1.684) + .10 * np.stack([np.sin(a) * np.cos(el), -np.cos(a) * np.cos(el), np.sin(el)], 1); R.append(project(face.skull, Q, .0005 + (th - .0005) * ss(0, .22, t)))
    return sheet(np.array(R), mat, paint, closed=True, out=V(0, .012, 1.67), w=wfun, caps=(False, True), isl='haircap', dens=.6)


# ---------------------------------------------------------------- cloth helpers
def jag(n, rng, amp, deep=.18, closed=False):
    """torn edge: one value 0..amp per column"""
    a = rng.random(n) ** 1.6 * amp * .75; a[rng.random(n) < deep] += amp * .6; a[::2] *= .45; return np.minimum(a, amp * 1.3)


def folds(u, k, seed=0, sharp=1.6):
    """broad rounded folds with crisp valleys, -1..1. u: 0..1 periodic, k: number of folds"""
    r = np.random.default_rng(seed); u = u + .35 / k * np.sin(TAU * (u * 2 + r.random())) + .2 / k * np.sin(TAU * (u * 3 + r.random())); s = np.abs(np.sin(math.pi * k * u + r.random() * 3)); return 2 * s ** (1 / sharp) - 1


def arm_tube(rows, n, mat, paint, side='L', fn=None, body=None, w=None, **kw):
    """tube around an arm. rows: (s, radius) s = metres from the shoulder along the arm; fn(s, angle) -> extra radius (angle 0 = outside / back of the hand, pi/2 = front)"""
    R = np.asarray(rows, float); C_ = np.array([_arm_c(s) for s in R[:, 0]]); a = np.arange(n) / n * TAU; r = R[:, 1:2] + (fn(R[:, 0:1], a) if fn else 0); T = unit(np.gradient(C_, axis=0)); O = unit(OUT - T * (T @ OUT)[:, None]); Fd = np.cross(O, T); Fd *= np.sign((Fd @ FRONT).mean())
    P = C_[:, None] + O[:, None] * (r * np.cos(a))[..., None] + Fd[:, None] * (r * np.sin(a))[..., None]; p = sheet(P, mat, paint, closed=True, w=w or (lambda X: w_arm(X, True)), **kw); 
    if side == 'R': p = p.mirror(); p.shared = False
    return p


def _arm_c(s):
    a, b = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL); h = .035
    line = lambda q: SH + (EL - SH) * q / a if q < a else EL + (WR - EL) * (q - a) / b
    return (line(s - h) + line(s) + line(s + h)) / 3 if s > h else line(s)


def smooth_grid(P, it=1, closed=False, lock_rows=()):
    P = P.copy()
    for _ in range(it):
        Q = P.copy(); L = np.roll(P, 1, 1) + np.roll(P, -1, 1) if closed else None
        if closed: Q[1:-1] = (P[1:-1] * 2 + P[:-2] + P[2:] + L[1:-1]) / 6
        else: Q[1:-1, 1:-1] = (P[1:-1, 1:-1] * 2 + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 6
        for r in lock_rows: Q[r] = P[r]
        P = Q
    return P


# ---------------------------------------------------------------- atlas and assembly
def corner_normals(p):
    X = p.P[p.T]; fn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); fu = unit(fn)
    if p.N is not None: return p.N[p.T]
    m = len(p.T); vi = p.T.ravel(); fi = np.repeat(np.arange(m), 3); o = np.argsort(vi, kind='stable'); cnt = np.bincount(vi, minlength=len(p.P)); st = np.r_[0, np.cumsum(cnt)[:-1]]; N = np.zeros((m * 3, 3)); c = math.cos(math.radians(p.crease)); fo = fi[o]
    for k in range(cnt.max()): ok = k < cnt[vi]; j = fo[np.minimum(st[vi] + k, len(fo) - 1)]; g = ok & ((fu[fi] * fu[j]).sum(1) > c); N[g] += fn[j[g]]
    return unit(N).reshape(m, 3, 3)


def pack(parts, size, pad=4):
    """shelf packing of one rectangle per island; returns name -> (x, y, scale px/m, st min)"""
    I = {}
    for p in parts:
        if p.shared or not own(p.mat): continue
        s = p.ST.reshape(-1, 2); lo, hi = s.min(0), s.max(0); q = I.get(p.isl); I[p.isl] = (np.minimum(lo, q[0]), np.maximum(hi, q[1]), p.dens) if q else (lo, hi, p.dens)
    def tryit(k):
        R = sorted(((n, lo, np.ceil((hi - lo) * d * k).astype(int) + 2 * pad, d * k) for n, (lo, hi, d) in I.items()), key=lambda r: -r[2][1]); x = y = row = 0; o = {}
        for n, lo, (w, h), sc in R:
            if w > size: return None
            if x + w > size: x = 0; y += row; row = 0
            if y + h > size: return None
            o[n] = (x + pad, y + pad, sc, lo, w, h); x += w; row = max(row, h)
        return o
    a, b = 100., 6000.
    for _ in range(22): k = (a + b) / 2; a, b = (k, b) if tryit(k) else (a, k)
    print('[atlas]', len(I), 'islands', round(a), 'px/m'); return tryit(a)


def own(mat): return mat.split('_')[0] in ('cloth', 'skin', 'hair', 'fur')


def paint_atlas(parts, size=2048, name='atlas'):
    """packs, evaluates every painter at its texels, sets p.UV; returns a packed Blender image"""
    O = pack(parts, size); img = np.zeros((size, size, 3), F); done = np.zeros((size, size), bool)
    for p in parts:
        if not own(p.mat): continue
        x, y, sc, lo, *_ = O[p.isl]; uv = (p.ST - lo) * sc + V(x, y); p.UV = uv / size
        if p.shared: continue
        N = corner_normals(p); X = p.P[p.T]; I_, B_, F_ = [], [], []
        for i in np.flatnonzero(~p.skip):
            a, b, c = uv[i]; x0, y0 = np.floor(uv[i].min(0) - 1).astype(int); x1, y1 = np.ceil(uv[i].max(0) + 1).astype(int); gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, size - 1) + 1), np.arange(max(y0, 0), min(y1, size - 1) + 1)); px, py = gx.ravel() + .5, gy.ravel() + .5; det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9: continue
            l1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / det; l2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / det; e = 1.2 / math.sqrt(abs(det)); k = (l1 > -e) & (l2 > -e) & (l1 + l2 < 1 + e)
            if k.any(): l1, l2 = l1[k], l2[k]; I_.append(gy.ravel()[k] * size + gx.ravel()[k]); B_.append(np.stack([1 - l1 - l2, l1, l2], 1)); F_.append(np.full(k.sum(), i))
        if not I_: continue
        I_, B_, F_ = np.concatenate(I_), np.concatenate(B_), np.concatenate(F_); order = np.argsort(-np.minimum(B_.min(1), 0), kind='stable')[::-1]; I_, B_, F_ = I_[order], B_[order], F_[order]; u, k = np.unique(I_[::-1], return_index=True); k = len(I_) - 1 - k; B, Fi = B_[k], F_[k]
        ip = lambda A: (A[Fi] * B[..., None]).sum(1); col = p.paint(ip(X), unit(ip(N)), ip(p.ST)) if callable(p.paint) else np.broadcast_to(np.asarray(p.paint, float), (len(u), 3)); img.reshape(-1, 3)[u] = col; done.reshape(-1)[u] = True
    for _ in range(6):                                                                      # bleed
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(done, s, ax); m = r & ~done; img[m] = np.roll(img, s, ax)[m]; done |= m
    img[~done] = img[done].mean(0); im = bpy.data.images.new(name, size, size); im.colorspace_settings.name = 'sRGB'; px = np.ones((size, size, 4), F); px[..., :3] = np.clip(img, 0, 1); im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im


def material(name, image=None, color=None, rough=.85, metal=0.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if color: import common as C; b.inputs['Base Color'].default_value = (*C.lin(color), 1); m.diffuse_color = (*C.lin(color), 1)
    if image: t = nt.nodes.new('ShaderNodeTexImage'); t.image = image; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m


def _tint(p):
    t = np.asarray(p.tint, float); t = np.full((len(p.P), 3), t) if t.ndim == 0 else np.repeat(t[:, None], 3, 1) if t.ndim == 1 and len(t) == len(p.P) else np.repeat(t[None], len(p.P), 0) if t.ndim == 1 else t; return t[p.T]


def bake_ao(parts, dist=.2, samples=28, strength=.9, floor=.3, seed=1):
    """ambient occlusion of the rest pose multiplied into every part's tint, one value per vertex, lightly smoothed"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    oc = [p for p in parts if p.occ]; k = np.cumsum([0] + [len(p.P) for p in oc]); tree = BVHTree.FromPolygons(np.concatenate([p.P for p in oc]).tolist(), np.concatenate([p.T + i for p, i in zip(oc, k)]).tolist()); g = np.random.default_rng(seed); r, t = np.sqrt((np.arange(samples) + g.random(samples)) / samples), TAU * ((np.arange(samples) * .618034) % 1); L = np.stack([r * np.cos(t), r * np.sin(t), np.sqrt(1 - r * r)], 1)
    for p in parts:
        cn = corner_normals(p); N = np.zeros_like(p.P); [np.add.at(N, p.T[:, j], cn[:, j]) for j in range(3)]; N = unit(N); a = unit(np.cross(N, np.where(np.abs(N[:, 2:]) < .9, V(0, 0, 1), V(1, 0, 0)))); b = np.cross(N, a); O = p.P + N * .0025; occ = np.zeros(len(p.P))
        for l in L:
            R = a * l[0] + b * l[1] + N * l[2]; occ += [0. if (h := tree.ray_cast(Vector(o), Vector(q), dist))[0] is None else 1 - (h[3] / dist) ** 1.3 for o, q in zip(O, R)]
        occ /= samples; E = np.vstack([p.T[:, [0, 1]], p.T[:, [1, 2]], p.T[:, [2, 0]]]); d = np.bincount(E.ravel(), minlength=len(occ))
        for _ in range(2): s = np.zeros(len(occ)); np.add.at(s, E[:, 0], occ[E[:, 1]]); np.add.at(s, E[:, 1], occ[E[:, 0]]); occ = .5 * occ + .5 * s / np.maximum(d, 1)
        ao = np.maximum(floor, 1 - strength * occ)[:, None]; t_ = np.asarray(p.tint, float); t_ = np.full((len(p.P), 3), t_) if t_.ndim == 0 else np.repeat(t_[:, None], 3, 1) if t_.ndim == 1 and len(t_) == len(p.P) else np.repeat(t_[None], len(p.P), 0) if t_.ndim == 1 else t_; p.tint = t_ * ao


def share_normals(parts, tol=1e-4):
    """smooth shading across separate parts whose borders coincide"""
    P = np.concatenate([p.P for p in parts]); k = np.unique(np.round(P / tol).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); o = np.cumsum([0] + [len(p.P) for p in parts]); A = np.zeros((k.max() + 1, 3))
    for p, i in zip(parts, o): X = p.P[p.T]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); [np.add.at(A, k[p.T[:, j] + i], n) for j in range(3)]
    for p, i in zip(parts, o): p.N = unit(A[k[i:i + len(p.P)]])
    return parts


def assemble(name, parts, arm=None, mats=None, limit=4):
    """joins the parts into one mesh object (one material slot per name) with UVs, custom normals, COLOR_0 = tint and, with arm, skin weights and an Armature modifier. mats: name -> bpy material"""
    import common as C
    parts = [p for p in parts if p is not None and len(p.T)]; P = np.concatenate([p.P for p in parts]); o = np.cumsum([0] + [len(p.P) for p in parts]); T = np.concatenate([p.T + k for p, k in zip(parts, o)]); N = np.concatenate([corner_normals(p) for p in parts]); X = P[T]; ok = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) > 2e-9; names = list(dict.fromkeys(p.mat for p in parts)); mi = np.concatenate([np.full(len(p.T), names.index(p.mat)) for p in parts])
    UV = np.concatenate([p.UV if own(p.mat) else p.ST / C.SHARED.get(p.mat, ('', 1))[1] for p in parts]); col = np.concatenate([_tint(p) for p in parts]); T, N, UV, mi, col = T[ok], N[ok], UV[ok], mi[ok], col[ok]
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], T.tolist()); [me.materials.append((mats or {}).get(n) or C.mat(n)) for n in names]; me.polygons.foreach_set('material_index', mi); me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV.reshape(-1)); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate([col.reshape(-1, 3), np.ones((len(T) * 3, 1))], 1).ravel()); me.color_attributes.active_color = a; me.update(); me.normals_split_custom_set(N.reshape(-1, 3).tolist())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if arm:
        W = np.concatenate([p.W for p in parts]); i = np.argsort(-W, 1)[:, limit:]; np.put_along_axis(W, i, 0, 1); W[W < .012] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        for b in np.flatnonzero(W.any(0)):
            g = ob.vertex_groups.new(name=BN[b]); ix = np.flatnonzero(W[:, b]); [g.add([int(k)], float(W[k, b]), 'REPLACE') for k in ix]
        ob.parent = arm; ob.modifiers.new('Armature', 'ARMATURE').object = arm
    print(f'[mesh] {name}: {len(T)} tris, {len(P)} verts, {len(names)} materials'); return ob


# ---------------------------------------------------------------- posing, for deformation tests
def pose(arm, rots, hips=(0, 0, 0)):
    """rots: bone -> (x, y, z) degrees about the ARMATURE axes at rest, inherited down the hierarchy. +X on a limb hanging down swings it BACK; -X forward (the character faces -Y)."""
    from mathutils import Matrix
    for b in arm.pose.bones:
        r = rots.get(b.name); q = Matrix(rotm(*r).tolist()) if r else Matrix.Identity(3); B = b.bone.matrix_local.to_3x3(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (B.inverted() @ q @ B).to_quaternion(); b.location = (B.inverted() @ __import__('mathutils').Vector(hips)) if b.name == 'hips' else (0, 0, 0)
    bpy.context.view_layer.update()
