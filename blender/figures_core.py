"""Core of the people kit: parts with three levels of detail that share one texture tile, colour zones, tiles kept on disk between runs, the bodies (girth per bone) and the assembly of the final GLB.
An ITEM (a face, a hair style, an outfit, a tool) is a list of KP. build(name, parts, (w, h)) paints its tile and writes $TMPDIR/yk_people/<name>.npz ; figures_people.py packs the tiles into one atlas -> people.glb.
Space and painters: human_lib / hero_kit (metres, z up, facing -Y; painters are @v2 functions of q)."""
import bpy, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, rig as RIG, human_lib as H, hero_kit as K
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, noise, fbm
from hero_kit import v2
CL, SK = 'cloth_people', 'skin_people'
STORE = os.environ.get('YKP') or os.path.join(os.environ.get('TMPDIR', '/tmp'), 'yk_people'); os.makedirs(STORE, exist_ok=True)
# colour zones, multiplied by the game: 0 painted as it is, 1 main cloth, 2 second cloth, 3 accent (belt, collar, cords), 4 hair, 5 skin, 6 inner cloth / apron / lining
FREE, MAIN, SECOND, ACCENT, HAIR, SKIN, INNER, FACEZ, CROWN, NAPE = range(10)   # FACEZ: the painted face, white unless one wants another complexion; CROWN, NAPE: the scalp under the hair (front and back), darkened by the hair colour, white when shaved
head = lambda P: H.one(P, 'head')


class KP:
    """one part in up to three levels: lods[i] = human_lib.Part or None"""
    def __init__(s, lods, zone=0): s.lods = (list(lods) + [None] * 3)[:3]; s.zone = zone
    def mirror(s): return KP([p and p.mirror() for p in s.lods], s.zone)
    def each(s): return [p for p in s.lods if p is not None]


def lod2(p): return [p, p.mirror()]


def cum(G, closed, ax):
    if ax: Q = np.concatenate([G, G[:, :1]], 1) if closed else G; return np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).mean(0))]
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]


def gp(G, paint, rc, zone=MAIN, closed=False, th=0., hem=1, w=None, out=None, isl='g', dens=1., mat=CL, caps=(False, False), crease=180, cav=1., cavw=2, tint=1., occ=True, th1=False, cols=None):
    """dense grid G -> KP. rc: [(rows, cols)] per level (counts or index arrays). The texture coordinates are arc lengths of the dense grid, so all the levels read the same texels"""
    R, Kc = G.shape[:2]; U, Vv = cum(G, closed, 1), cum(G, closed, 0); L = []
    for k, q in enumerate(rc):
        if q is None: L.append(None); continue
        ri = K.pick(R, q[0]) if np.isscalar(q[0]) else np.asarray(q[0]); ci = K.pick(Kc, q[1], not closed) if np.isscalar(q[1]) else np.asarray(q[1])
        p = K.grid(G, mat, paint, ri, ci, closed=closed, cav=cav, cavw=cavw if k == 0 else 1, w=w, out=out, isl=isl, dens=dens, crease=crease, caps=caps, tint=tint, **(dict(th=th, hem=hem) if th and (k == 0 or (th1 and k == 1)) else {}))
        uu, vv, r_, c_, hn, *rest = p.hi; p.ST = np.stack([np.interp(p.ST[..., 0], uu, U[c_.astype(int)]), np.interp(p.ST[..., 1], vv, Vv[r_.astype(int)])], -1); p.hi = (U[c_.astype(int)], Vv[r_.astype(int)], r_, c_, hn, *rest)
        if k and len(p.P) == len(ri) * len(ci): p.N = hn[ri][:, ci].reshape(-1, 3)
        p.occ = occ; L.append(p)
    return KP(L, zone)


def fp(f, P, T, targets, paint, st, w, zone=0, keep=None, mat=CL, isl='f', dens=1., occ=True, tint=1.):
    """distance field mesh -> KP by edge collapse"""
    L = []
    for i, n in enumerate(targets):
        if not n: L.append(None); continue
        A, B = H.decimate(P, T, n, keep if i == 0 else None); A, B = H.decimate(A, B, n) if len(B) > n * 1.15 else (A, B); p = H.field_part(f, A, B, mat, paint, st, isl=isl, dens=dens, tint=tint); p.W = w(p.P); p.occ = occ; L.append(p)
    return KP(L, zone)


def tp(path, n=8, paint=(1, 1, 1), lv=1, zone=0, w=head, isl='tube', n1=5, step=2, **kw):
    """swept tube. lv: number of levels in which it exists"""
    o = [H.tube(path, n, CL, paint, w=w, isl=isl, **kw)]
    if lv > 1: o.append(H.tube(np.asarray(path)[::step] if len(path) > 4 else path, n1, CL, paint, w=w, isl=isl, **kw))
    if lv > 2: q = np.asarray(path); o.append(H.tube(q[np.unique(np.r_[np.arange(0, len(q), 4), len(q) - 1])] if len(q) > 5 else q, 4, CL, paint, w=w, isl=isl, **kw))
    for p in o[1:]: a, b = o[0].ST.reshape(-1, 2).max(0), np.maximum(p.ST.reshape(-1, 2).max(0), 1e-9); p.ST = p.ST * a / b
    return KP(o, zone)


# ---------------------------------------------------------------- tiles
def pack(parts, W, Hh, pad=3):
    I = {}
    for p in parts:
        if p.shared: continue
        s = p.ST.reshape(-1, 2); lo, hi = s.min(0), s.max(0); q = I.get(p.isl); I[p.isl] = (np.minimum(lo, q[0]), np.maximum(hi, q[1]), p.dens) if q else (lo, hi, p.dens)
    def tryit(k):
        R = [(n, lo, np.ceil((hi - lo) * d * k).astype(int) + 2 * pad, d * k) for n, (lo, hi, d) in I.items()]; R = [(n, lo, wh, sc, wh[1] > wh[0] and wh[0] >= 8 and False) for n, lo, wh, sc in R]; R.sort(key=lambda r: -r[2][1]); o = {}; sky = np.zeros(W, int)
        for n, lo, (w, h), sc, _ in R:                                                      # skyline packing
            if w > W: return None
            best = None
            for x in range(0, W - w + 1, 4):
                y = sky[x:x + w].max()
                if y + h <= Hh and (best is None or y < best[1]): best = (x, y)
            if best is None: return None
            x, y = best; sky[x:x + w] = y + h; o[n] = (x + pad, y + pad, sc, lo, w - 2 * pad, h - 2 * pad)
        return o
    a, b = 60., 5000.
    for _ in range(13): k = (a + b) / 2; a, b = (k, b) if tryit(k) else (a, k)
    return tryit(a), a


def paint_tile(parts, W, Hh):
    """-> col RGBA, nrm, orm float arrays H x W ; sets p.UV (0..1 of the tile) on every level"""
    base = [k.lods[0] for k in parts]; O, k = pack(base, W, Hh); S = W; n = Hh * S; col = np.zeros((n, 4), F); nt = np.zeros((n, 2), F); hh = np.zeros(n, F); orm = np.tile(np.array([1, .85, 0], F), (n, 1)); done = np.zeros(n, np.int32); scl = np.zeros(n, F)
    for i, kp in enumerate(parts):
        for l, p in enumerate(kp.lods):
            if p is None: continue
            x, y, sc, lo, w, h = O[p.isl]; uv = np.clip((p.ST - lo) * sc, 0, [w, h]) + V(x, y); p.UV = uv / V(W, Hh)
            if l or p.shared: continue
            q = K._raster(p, uv, S)
            if q is None: continue
            u, B, Fi = q; m = u < n; u, B, Fi = u[m], B[m], Fi[m]; N = H.corner_normals(p); X = p.P[p.T]; ip = lambda A: (A[Fi] * B[..., None]).sum(1); PP, NN, ST = ip(X), unit(ip(N)), ip(p.ST); mx = np.maximum(p.ST.reshape(-1, 2).max(0), 1e-9); a = K.Q(P=PP, N=NN, st=ST, r=ST[:, 1] / mx[1], c=ST[:, 0] / mx[0], cav=np.zeros(len(u)), sc=sc, w=mx)
            if hasattr(p, 'hi'):
                uu, vv, ri, ci, hn, cv, closed, R, Kc = p.hi; c = np.interp(ST[:, 0], uu, ci); r = np.interp(ST[:, 1], vv, ri); a.cav = K._sample(cv, r, c, closed); a.r, a.c = r / (R - 1), c / (Kc if closed else Kc - 1); nh = unit(K._sample(hn, r, c, closed))
                d1, d2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; s1, s2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = s1[:, 0] * s2[:, 1] - s2[:, 0] * s1[:, 1]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]; T = ((d1 * s2[:, 1:] - d2 * s1[:, 1:]) / det)[Fi]; Bt = ((d2 * s1[:, :1] - d1 * s2[:, :1]) / det)[Fi]
                T = unit(T - NN * (T * NN).sum(1, keepdims=True)); Bs = np.cross(NN, T); Bs *= np.sign((Bs * Bt).sum(1, keepdims=True)); z = np.maximum((nh * NN).sum(1), .35); nt[u, 0] = np.clip((nh * T).sum(1) / z, -2, 2); nt[u, 1] = np.clip((nh * Bs).sum(1) / z, -2, 2)
            a.P = a.P.astype(np.float64); o = p.paint(a) if getattr(p.paint, 'v2', False) else p.paint(PP, NN, ST) if callable(p.paint) else np.broadcast_to(np.asarray(p.paint, float), (len(u), 3)); o = o if isinstance(o, dict) else dict(col=o)
            col[u, :3] = o['col']; col[u, 3] = o.get('a', 1.); hh[u] = o.get('h', 0.); orm[u] = np.stack(np.broadcast_arrays(np.clip(o.get('ao', 1.), 0, 1), np.clip(o.get('rough', .87 if p.mat == CL else .58), .05, 1), np.clip(o.get('metal', 0.), 0, 1), np.zeros(len(u)))[:3], 1); done[u] = i + 1; scl[u] = sc
    D = done.reshape(Hh, W); Z = hh.reshape(Hh, W); g = []
    for ax in (1, 0): a, b = np.roll(Z, -1, ax), np.roll(Z, 1, ax); ka, kb = np.roll(D, -1, ax) == D, np.roll(D, 1, ax) == D; g.append((np.where(ka, a, Z) - np.where(kb, b, Z)) / np.maximum(ka.astype(F) + kb, 1))
    nx, ny = nt[:, 0] - g[0].ravel() * scl, nt[:, 1] - g[1].ravel() * scl; l = np.sqrt(nx * nx + ny * ny + 1); nrm = np.stack([nx / l, ny / l, 1 / l], 1) * .5 + .5; ok = (done > 0).reshape(Hh, W); zn = np.array([0] + [0 if callable(k_.zone) else k_.zone for k_ in parts], F)[done] / 255; M = np.concatenate([col, nrm, orm, zn[:, None]], 1).reshape(Hh, W, -1); used = ok.mean()
    for _ in range(5):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(ok, s, ax); m = r & ~ok; M[m] = np.roll(M, s, ax)[m]; ok |= m
    M[~ok] = [*M[ok][:, :3].mean(0), 1, .5, .5, 1, 1, .85, 0, 0]; print(f'  [tile] {W}x{Hh} {used * 100:.0f} % used, {k:.0f} px/m', flush=True); return M


def near_tint(p, q):
    """ambient occlusion of a lighter level = that of the closest vertices of the full one"""
    from mathutils.kdtree import KDTree
    t = KDTree(len(q.P)); [t.insert(v, i) for i, v in enumerate(q.P)]; t.balance(); a = np.asarray(q.tint, float)
    if a.ndim < 2 or len(a) != len(q.P): return
    o = np.empty((len(p.P), 3))
    for i, v in enumerate(p.P): n = t.find_n(v, 3); w = np.array([1 / (d + .002) for *_, d in n]); o[i] = (a[[j for _, j, _ in n]] * w[:, None]).sum(0) / w.sum()
    p.tint = o


def build(name, parts, size=(512, 512), ao=.18, strength=.9, floor=.32, samples=24, extra=(), rigid=False, post=None):
    """parts: [KP]. extra: Parts that only cast occlusion. rigid: a tool without skin. post(parts): moves the points once they are painted"""
    parts = [k for k in parts if k is not None]; M = paint_tile(parts, *size); post and post(parts); return finish(name, parts, M, size, ao, strength, floor, samples, extra, rigid)


def finish(name, parts, M, size, ao=.18, strength=.9, floor=.32, samples=24, extra=(), rigid=False):
    t0 = time.time(); P0 = [k.lods[0] for k in parts]; H.bake_ao(P0 + list(extra), dist=ao, samples=samples, strength=strength, floor=floor); out = dict(size=np.array(size), rigid=rigid, img=np.round(np.clip(M, 0, 1) * 255).astype(np.uint8)); rep = []
    for l in range(3):
        A = {k: [] for k in 'PTNUCZWMI'}; o = 0
        for k in parts:
            p = k.lods[l]
            if p is None: continue
            if l: near_tint(p, k.lods[0])
            X = p.P[p.T]; ok = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) > 2e-9; A['P'].append(p.P); A['T'].append(p.T[ok] + o); A['N'].append(H.corner_normals(p)[ok]); A['U'].append(p.UV[ok]); A['C'].append(H._tint(p)[ok]); A['Z'].append(k.zone(p.P) if callable(k.zone) else np.full(len(p.P), k.zone)); A['M'].append(np.full(ok.sum(), 0 if p.mat == CL else 1)); o += len(p.P)
            if not rigid: W = p.W.copy(); i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w[w < .012] = 0; A['I'].append(i); A['W'].append(w / np.maximum(w.sum(1, keepdims=True), 1e-9))
        if not A['P']: rep.append(0); continue
        for k, v in A.items():
            if v: out[f'{k}{l}'] = np.concatenate(v)
        rep.append(len(out[f'T{l}']))
    np.savez(os.path.join(STORE, name + '.npz'), **out); print(f'[item] {name}: {rep} tris  {time.time() - t0:.1f}s', flush=True); return rep


def load(name): return dict(np.load(os.path.join(STORE, name + '.npz')))


# ---------------------------------------------------------------- bodies: girth across each bone, applied to rest positions with the skin weights (the game does exactly the same)
AX = {n: (np.array(h), unit(np.array(t) - np.array(h))) for n, (h, t, *_) in H.BONES.items()}
def girth(P, I, W, b):
    """b: {arm, leg, torso, hips, neck, hand, foot, belly, bust, back}: multipliers around 1, metres for belly, bust, back"""
    G = {}; one = lambda k: b.get(k, 1.)
    for n in H.BN: G[n] = one('leg') if n[:5] in ('thigh', 'shin_') else one('arm') if n.startswith(('upperarm', 'forearm')) else one('torso') if n in ('spine1', 'spine2', 'chest') or n.startswith('clavicle') else one('hips') if n == 'hips' or n.startswith('coat') else one('neck') if n == 'neck' else 1.
    g = np.array([G[n] for n in H.BN]) - 1; A = np.array([AX[n][0] for n in H.BN]); D = np.array([AX[n][1] if n[:4] not in ('coat', 'clav') else V(0, 0, 1) for n in H.BN]); D[[H.BI[k] for k in ('hips', 'spine1', 'spine2', 'chest')]] = V(0, 0, 1); A[[i for i, n in enumerate(H.BN) if n.startswith(('coat', 'clav'))]] = V(0, .008, 1)
    o = P.copy()
    for k in range(4): i = I[:, k]; d = P - A[i]; d = d - D[i] * (d * D[i]).sum(1, keepdims=True); o += d * (g[i] * W[:, k])[:, None]
    x, y, z = P.T; tw = sum(W[:, k] * np.isin(I[:, k], [H.BI[n] for n in ('hips', 'spine1', 'spine2', 'chest', 'coatF1', 'coatF2')]) for k in range(4)); fr = ss(.02, -.09, y)
    o[:, 1] -= tw * fr * (b.get('belly', 0) * np.exp(-((z - 1.07) / .13) ** 2 - (x / .13) ** 2) + b.get('bust', 0) * np.exp(-((z - 1.315) / .055) ** 2) * (np.exp(-((np.abs(x) - .068) / .048) ** 2)))
    o[:, 1] += tw * ss(.02, .10, y) * b.get('back', 0) * np.exp(-((z - 1.38) / .13) ** 2); return o
BODIES = {'fine': dict(arm=.90, leg=.93, torso=.92, hips=.94, neck=.92), 'usual': {}, 'strong': dict(arm=1.17, leg=1.08, torso=1.09, hips=1.05, neck=1.14), 'heavy': dict(arm=1.16, leg=1.12, torso=1.13, hips=1.14, neck=1.12, belly=.075), 'woman': dict(arm=.86, leg=.95, torso=.89, hips=.98, neck=.84, bust=.016), 'matron': dict(arm=1.0, leg=1.05, torso=1.0, hips=1.09, neck=.92, bust=.03, belly=.03), 'old': dict(arm=.88, leg=.92, torso=.93, hips=.97, neck=.90, back=.028, belly=.012), 'child': dict(arm=1.02, leg=1.05, torso=.88, hips=1.0, neck=.80, belly=.012)}

# ---------------------------------------------------------------- colours (the game does the same, tools/people-kit.js)
def tone(face): import figures_faces as FF; return FF.FACES[face][1]['tone']
ZONES = {'main': MAIN, 'second': SECOND, 'accent': ACCENT, 'hair': HAIR, 'skin': SKIN, 'inner': INNER}
def colours(t):
    """zone -> linear multiplier. t: {zone name: 'rrggbb', shave: '' | 'crown' (shaved front) | 'monk'}"""
    c = np.ones((10, 3))
    for k, v in t.items():
        if k in ZONES: c[ZONES[k]] = C.lin(v)
    d = np.minimum(1, .75 * np.array(C.lin(t.get('hair', '1c181a'))) / np.array(C.lin(t.get('skin', 'd3a488')))); s = t.get('shave', ''); c[NAPE] = 1 if s == 'monk' else d; c[CROWN] = 1 if s else d; return c
