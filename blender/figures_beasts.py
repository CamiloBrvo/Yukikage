"""The animals: one small rig, coat and set of loops per species, all in one file.
Blender -b --factory-startup -P blender/figures_beasts.py -- [item <species ...>] [show <out.jpg> <columns> <species[.coat]:view[:clip[:time]][:lod] ...>] [pack]      env YKP = tiles, OUT = folder of the GLB
Space: metres, z up, facing -Y, +X = the animal's left. The rest pose stands. A species = joints + volumes (distance fields) + coats + poses; the shapes are in figures_fauna.py"""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, hero_kit as K, figures_core as Q
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, noise, fbm, ell, chain, rcone, smin, smax, rotm, spline
from hero_kit import v2
from figures_core import gp, tp, KP, CL, SK
RX = lambda d: rotm(d); RY = lambda d: rotm(0, d); RZ = lambda d: rotm(0, 0, d)
def R3(p=0, y=0, r=0): return RZ(y) @ RX(-p) @ RY(r)                           # pitch up, yaw to the left, roll
def align(a, b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
MX = V(-1, 1, 1)


class Beast:
    """S: spine joints [pelvis, .., head, nose] with names; fore, hind: 5 joints of the left legs; tail: joints; r: radius per bone name (without side)"""
    def __init__(s, name, spine, names, fore, hind, tail, r, ear=None, eye=None, wing=None, soft=.03):
        s.name = name; s.J = {'root': (V(0, 0, 0), V(0, 0, .05), None)}; s.soft = soft; s.wing = wing; s.eye = eye; s.r = r; S = [np.array(p, float) for p in spine]; s.col = names
        for i, n in enumerate(names): s.J[n] = (S[i], S[i + 1], names[i - 1] if i else 'root')
        T = [np.array(p, float) for p in tail]; s.nt = len(T) - 1
        for i in range(s.nt): s.J[f'tail{i + 1}'] = (T[i], T[i + 1], f'tail{i}' if i else names[0])
        s.legs = []
        for k, L, par in (('f', fore, 'chest'), ('h', hind, names[0])):
            if L is None: continue
            s.legs.append(k); L = [np.array(p, float) for p in L]
            for d, m in (('L', V(1, 1, 1)), ('R', MX)):
                for i, n in enumerate('ulcf'): s.J[f'{k}{n}_{d}'] = (L[i] * m, L[i + 1] * m, f'{k}{"ulcf"[i - 1]}_{d}' if i else par)
        for d, m in (('L', V(1, 1, 1)), ('R', MX)):
            if ear: s.J['ear_' + d] = (np.array(ear[0]) * m, np.array(ear[1]) * m, 'head')
            if eye: s.J['lid_' + d] = (np.array(eye[0]) * m, np.array(eye[0]) * m + V(0, -.03, 0), 'head')
            if wing:
                s.J['fold_' + d] = (np.array(wing[0]) * m, np.array(wing[0]) * m + V(0, .05, 0), wing[4]); q = [np.array(p) * m for p in wing[:4]]
                for i in range(3): s.J[f'wing{i + 1}_{d}'] = (q[i], q[i + 1], f'wing{i}_{d}' if i else wing[4])
        g_ = [s.J[k][0] for k in ('fl_L', 'hl_L') if k in s.J]; hd_ = s.J['head'][0]; s.cut = (hd_[1] + .02 * float(np.linalg.norm(S[0] - hd_)), (S[0][1] + S[len(names) // 2 - 0][1]) / 2, min(p[2] for p in g_)) if 'fl_L' in s.J else (hd_[1] + .03, -9., g_[0][2], S[2][2])
        s.BN = list(s.J); s.BI = {n: i for i, n in enumerate(s.BN)}; s.rest = {}
        for n, (h, t, _) in s.J.items(): d = unit(t - h); x = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(0, 1, 0))); M = np.eye(4); M[:3, :3] = np.stack([x, d, np.cross(x, d)], 1); M[:3, 3] = h; s.rest[n] = M
    def use(s): H.BN, H.BI = s.BN, s.BI; H.SWAP = np.array([s.BI[n[:-2] + ('_R' if n[-1] == 'L' else '_L')] if n[-2:] in ('_L', '_R') else s.BI[n] for n in s.BN])
    def w(s, P):
        """smooth nearest-bone weights"""
        P = np.asarray(P, float); D = np.full((len(P), len(s.BN)), 9.)
        for n, (h, t, _) in s.J.items():
            b = n[:-2] if n[-2:] in ('_L', '_R') else n; b = 'tail' if b.startswith('tail') else b
            if b not in s.r: continue
            d = t - h; u = np.clip((P - h) @ d / (d @ d), 0, 1); D[:, s.BI[n]] = np.linalg.norm(P - h - u[:, None] * d, axis=1) - s.r[b]
            if n[-2:] == '_L': D[:, s.BI[n]] += np.maximum(0, s.soft * .4 - P[:, 0]) * 5
            if n[-2:] == '_R': D[:, s.BI[n]] += np.maximum(0, s.soft * .4 + P[:, 0]) * 5
        W = np.exp(-(D - D.min(1, keepdims=True)) / (s.soft * .32)); W[W < .01] = 0; return W / W.sum(1, keepdims=True)
    def one(s, n): return lambda P: H.one(P, n)

    # ---- pose
    def solve(s, q):
        g = lambda k, d=(0, 0, 0): q.get(k, d); J = s.J; M = {'root': (np.eye(3), np.zeros(3))}; SC = {}
        def fk(n, R): p = J[n][2]; Rp, hp = M[p]; M[n] = (R, hp + Rp @ (J[n][0] - J[p][0]))
        n0 = s.col[0]; M[n0] = (R3(*g('hr')), J[n0][0] + np.asarray(g('hp'), float)); R = M[n0][0]
        for n in s.col[1:-1]: R = R @ R3(*g(n)); fk(n, R)
        A = float(q.get('level', 1.)); Rw = R3(*g('head')); Rl = R @ Rw; Rh = np.array(Matrix(Rl.tolist()).to_quaternion().slerp(Matrix(Rw.tolist()).to_quaternion(), A).to_matrix()); fk('head', Rh); R = M[n0][0]; tl = q.get('tail', [(0, 0)] * s.nt)
        for i in range(s.nt): R = R @ RZ(tl[i][1]) @ RX(-tl[i][0]); fk(f'tail{i + 1}', R)
        for j, d in enumerate('LR'):
            m = 1 - 2 * j
            if 'ear_' + d in J: e = g('ear', (0, 0))[j]; fk('ear_' + d, Rh @ RY(e * m) @ RX(abs(e) * .5))
            if 'lid_' + d in J: fk('lid_' + d, Rh @ RX(float(q.get('lid', .1)) * 88))
            if s.wing:
                o = float(q.get('open', 0.)); SC['fold_' + d] = 1. if o < .5 else .001; k = 1. if o >= .5 else .001; p = J['wing1_' + d][2]; Rp = M[p][0] @ RX(float(q.get('wp', 0.))); a = g('flap', (0, 0, 0)); sw = g('sweep', (0, 0, 0)); fk('fold_' + d, Rp); SC['wing1_' + d] = k
                for i in range(3): Rp = Rp @ RZ(-sw[i] * m) @ RY(-a[i] * m); fk(f'wing{i + 1}_{d}', Rp)
            for k in s.legs:
                nm = [f'{k}{c}_{d}' for c in 'ulcf']; X = [J[n][0] for n in nm] + [J[nm[3]][1]]; tg = X[4] + np.asarray(g(k + d), float); i = j; pw = float(g(k + 'p', (0, 0))[i]); ck = float(g(k + 'c', (0, 0))[i]); Rf = RX(pw) @ (RZ(float(g(k + 'y', (0, 0))[i]))); Rc = RX(ck); D_ = tg + Rf @ (X[3] - X[4]); W_ = D_ + Rc @ (X[2] - X[3]); fk(nm[0], M[J[nm[0]][2]][0]); a = M[nm[0]][1]; Rb = M[J[nm[0]][2]][0]
                l1, l2 = np.linalg.norm(X[1] - X[0]), np.linalg.norm(X[2] - X[1]); v = W_ - a; L = np.linalg.norm(v); u = v / max(L, 1e-6); L2 = np.clip(L, abs(l1 - l2) * 1.05 + .15 * min(l1, l2), (l1 + l2) * .998); W_ = a + u * L2; x = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = math.sqrt(max(0, l1 * l1 - x * x)); r0 = unit(X[2] - X[0]); po = (X[1] - X[0]) - r0 * ((X[1] - X[0]) @ r0); po = Rb @ po + np.asarray(g(k + 'k'), float) * V(m, 1, 1) * np.linalg.norm(po); n_ = unit(po - u * (po @ u)); B_ = a + u * x + n_ * h
                Ru = align(Rb @ (X[1] - X[0]), B_ - a) @ Rb; M[nm[0]] = (Ru, a); M[nm[1]] = (align(Ru @ (X[2] - X[1]), W_ - B_) @ Ru, B_); M[nm[2]] = (Rc, W_); M[nm[3]] = (Rf, W_ - Rc @ (X[2] - X[3]))
        return M, SC
    def bake(s, fn, dur, fps=24):
        """-> times, {bone: quaternions}, {bone: translations}, {bone: scales}"""
        n = max(4, round(dur * fps)); rq, tr, sc = {b: [] for b in s.BN}, {b: [] for b in s.BN}, {}; root = s.col[0]
        for f in range(n + 1):
            M, SC = s.solve(fn(f / n * dur)); W = {}
            for b in s.BN: X = np.eye(4); X[:3, :3] = M[b][0] @ s.rest[b][:3, :3]; X[:3, 3] = M[b][1]; W[b] = X
            for b in s.BN:
                p = s.J[b][2]; L = np.linalg.inv(W[p]) @ W[b] if p else W[b]; q = Matrix(L[:3, :3].tolist()).to_quaternion(); q = np.array([q.x, q.y, q.z, q.w])
                if rq[b] and rq[b][-1] @ q < 0: q = -q
                rq[b].append(q); tr[b].append(L[:3, 3])
            for b, v in SC.items(): sc.setdefault(b, []).append([v] * 3)
        legs = [f'{k}{c}_{d}' for k in s.legs for c in 'ulcf' for d in 'LR']; return np.linspace(0, dur, n + 1), {b: np.array(v) for b, v in rq.items() if b != 'root'}, {root: np.array(tr[root])}, {b: np.array(v) for b, v in sc.items()}


# ---------------------------------------------------------------- volumes
def field(prims):
    """prims for x > 0 (mirrored): ('c', rows x y z r, blend) | ('e', centre, radii, rotation or None, blend) | ('-', centre, radii, rotation, blend) | (function(P, d) -> d)"""
    def f(P):
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); d = np.full(len(P), 9., F)
        for p in prims:
            if callable(p): d = p(P, d); continue
            k = p[-1]; e = chain(P, p[1]) if p[0] == 'c' else ell(P, p[1], p[2], None if p[3] is None else rotm(*p[3])); d = smax(d, -e, k) if p[0] == '-' else smin(d, e, k) if k else np.minimum(d, e)
        return d
    return f
def eyes(c, r, out, open_=(1.0, .82)):
    """lids around an eyeball (a separate part)"""
    c = np.array(c); o = unit(np.array(out)); sd = unit(np.cross(V(0, 0, 1), o)); up = np.cross(o, sd); R = np.stack([sd, o, up], 1)
    def f(P, d): e = np.linalg.norm(P - c.astype(F), axis=1) - r * 1.16; d = smin(d, e, r * .8); return smax(d, -ell(P, c + o * r * 1.1, (r * open_[0], r * 1.5, r * open_[1]), R), r * .2)
    return f


class Charts:
    """box projection with mirrored halves sharing texels (sym) ; the rectangles come from the finest mesh and serve all the levels"""
    def __init__(s, sym=True, cut=(-9, 0, 0)): s.eye = None; s.flat = False; s.sym, s.o, s.cut, s.zh = sym, None, cut[:3], (cut[3] if len(cut) > 3 else None)          # cut: y of the neck, y of the middle, z of the elbows
    def __call__(s, P, T):
        X = P[T]; n = unit(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])); c = X.mean(1); sg = np.where(c[:, 0] >= 0, 1., -1.); nx = n[:, 0] * sg; k0 = np.argmax(np.stack([nx * 1.15, -nx, n[:, 2] * .92, -n[:, 2] * .92, -n[:, 1] * .85, n[:, 1] * .85], 1), 1); nr0 = np.zeros(len(c), bool) if s.eye is None or not s.flat else np.linalg.norm(np.stack([c[:, 0] * sg, c[:, 1], c[:, 2]], 1) - s.eye[0], axis=1) < s.eye[1]; k = np.where(nr0, 4, k0); ax = X[..., 0] * sg[:, None]; y, z = X[..., 1], X[..., 2]; u = np.where((k < 2)[:, None], y, np.where((k < 4)[:, None], y, ax)); v = np.where((k < 2)[:, None], z, np.where((k < 4)[:, None], ax, z)); yh, ym, zl = s.cut; nr = np.zeros(len(c), bool) if s.eye is None else np.linalg.norm(c * V(1, 1, 1) * np.stack([sg, sg * 0 + 1, sg * 0 + 1], 1) - s.eye[0], axis=1) < s.eye[1]; q = k + 6 * np.where(nr, 4 + 0 * k, np.where(c[:, 1] < yh if s.zh is None else c[:, 2] > s.zh, 0, np.where(c[:, 2] < zl, 3, 1) + (c[:, 1] > ym))) + (0 if s.sym else 30) * (sg < 0)
        if s.o is None:
            s.o = {}; x = 0.; B = []
            for i in range(60):
                m = q == i
                if m.any(): B.append((i, u[m].min(), v[m].min(), u[m].max() - u[m].min(), v[m].max() - v[m].min()))
            B.sort(key=lambda b: -b[4]); g = .02 * max(b[3] for b in B); tot = sum(b[3] * b[4] for b in B); wd = max(max(b[3] for b in B), math.sqrt(tot) * 1.15); xs = np.linspace(0, wd, 200); sky = np.zeros(200)
            for i, a, b, w, h in B:
                best = None
                for j, x in enumerate(xs):
                    if x + w > wd + 1e-6: break
                    m = (xs >= x - g) & (xs <= x + w + g); y_ = sky[m].max()
                    if best is None or y_ < best[1] - 1e-6: best = (x, y_, m)
                x, y_, m = best; sky[m] = y_ + h + g; s.o[i] = (x - a, y_ - b)
        of = np.array([s.o.get(i, (0, 0)) for i in range(60)]); return np.stack([u + of[q, 0][:, None], v + of[q, 1][:, None]], -1)


def body(b, prims, box, step, targets, paint, keep=None, sym=True, dens=1., isl='body', mat=CL, cut=None, eye=None):
    """box: (x0, x1, y0, y1, z0, z1)"""
    f = field(prims); P, T = H.surface_nets(f, *[H.axis(box[2 * i], box[2 * i + 1], step) for i in range(3)]); P, T = H.decimate(P, T, targets[0] * 3); ch = Charts(sym, cut or b.cut); ch.eye = eye; k = None if keep is None else np.clip(keep(P), 0, 1); k_ = Q.fp(f, P, T, targets, paint, ch, b.w, 0, k, isl=isl, dens=dens, mat=mat); b.f = f; return k_
def ear(b, p0, p1, wd, fw, col, inn, cup=.35, th=.004, pt=1.35, lv2=True):
    """cupped ear with a painted hollow. fw: direction in which it opens"""
    p0, p1 = np.array(p0, float), np.array(p1, float); up = p1 - p0; L = np.linalg.norm(up); sd = unit(np.cross(np.array(fw, float), up)); fw = unit(np.cross(up, sd)); t = np.linspace(0, 1, 26)[:, None]; u = np.linspace(-1, 1, 25)[None]; w = wd * (1 - t ** pt) * (1 + .25 * np.sin(math.pi * t)) + .0006; G = p0 + up * t[..., None] + sd * (w * np.sin(u * 1.25))[..., None] / .95 - fw * (w * cup * 2 * np.cos(u * 1.25) - w * cup * .6)[..., None]
    def wt(P): k = ss(.02, .35, (P - p0) @ up / L / L); return H.one(P, 'head') * (1 - k)[:, None] + H.one(P, 'ear_L') * k[:, None]
    @v2
    def p(q): o = (q.N @ fw) > .12; o = (o & ((q.P - p0) @ fw > -9)).astype(float) * ss(1., .72, np.abs(q.c * 2 - 1)) * ss(.0, .12, q.r) * ss(1., .8, q.r); return dict(col=mix(col(q.P, q.N), np.clip(inn(q.P) if callable(inn) else rgb(inn)[None] * (1 + .15 * noise(q.P * V(1, 1, .3), 300, 3))[:, None], 0, 1), o), rough=.9)
    k = gp(G, p, ((8, 9), (4, 5), (3, 3) if lv2 else None), 0, th=th, hem=None, th1=False, w=wt, out=p0 - fw * L + up * .5, isl='ear', dens=1.1, occ=False); return [k, k.mirror()]
def eyeball(b, c, r, out, iris='5a3a20', pupil='round', white='14100e', lid=None, glow=1.):
    """glossy ball with iris and highlight, and the upper lid that turns with lid_L"""
    c = np.array(c, float); o = unit(np.array(out, float)); sd = unit(np.cross(V(0, 0, 1), o)); up = np.cross(o, sd); el, az = np.meshgrid(np.linspace(-1.25, 1.25, 24), np.linspace(-1.3, 1.3, 25), indexing='ij'); sp = lambda k: c + r * k * ((np.cos(el) * np.sin(az))[..., None] * sd + np.sin(el)[..., None] * up + (np.cos(el) * np.cos(az))[..., None] * o)
    @v2
    def p(q):
        d = (q.P - c) / r; a, b_ = d @ sd, d @ up; h = np.hypot(a, b_); x = mix(rgb(iris)[None] * 1.25, rgb(iris)[None] * .55, ss(.2, .75, h)) * (1 + .12 * np.sin(np.arctan2(b_, a) * 23))[:, None]; x = mix(x, rgb(white)[None], ss(.74, .82, h)); pu = np.hypot(a / .36, b_ / .36) if pupil == 'round' else np.hypot(a / .16, b_ / .55) if pupil == 'slit' else np.hypot(a / .62, b_ / .30); x = mix(x, rgb('070606')[None], ss(1.08, .92, pu)); x = x * (1 - .45 * ss(.1, .8, b_))[:, None]; hl = np.maximum(ss(.17, .11, np.hypot(a + .22, b_ - .34)), .5 * ss(.09, .05, np.hypot(a - .26, b_ + .3))); return dict(col=mix(x, np.ones((1, 3)), hl * glow), rough=.12)
    ball = gp(sp(1.), p, ((6, 7), (4, 4), None), 0, w=b.one('head'), out=c, isl='eye', dens=5., mat=SK, occ=False); L = [ball, ball.mirror()]
    if lid is not None:
        t2, a2 = np.meshgrid(np.linspace(.42, 2.2, 18), np.linspace(-1.4, 1.4, 21), indexing='ij'); G = c + r * 1.07 * (np.sin(a2)[..., None] * sd + (np.cos(a2) * np.sin(t2))[..., None] * up + (np.cos(a2) * np.cos(t2))[..., None] * o)
        @v2
        def pl(q): return dict(col=mix(lid(q.P + up * r * 1.2, q.N) * .92, rgb('120d0b')[None], ss(.10, .03, q.r)), rough=.85)
        k = gp(G, pl, ((5, 6), None, None), 0, w=b.one('lid_L'), out=c, isl='lid', dens=1.6, occ=False); L += [k, k.mirror()]
    return L
def ball(b, c, r, col, bone='head', isl='nose', rough=.3, rc=((6, 9), (4, 5), None), mirror=False, dens=2., mat=SK, w=None):
    a, e = np.linspace(0, TAU, 28, endpoint=False), np.linspace(-1.56, 1.56, 17); c = np.array(c, float); G = c + np.stack([np.cos(e)[:, None] * np.cos(a), np.cos(e)[:, None] * np.sin(a), np.sin(e)[:, None] + 0 * a], -1) * np.array(r); pt = col if callable(col) else v2(lambda q: dict(col=rgb(col)[None] * (1 + .2 * noise(q.P, 400, 2))[:, None], rough=rough)); k = gp(G, pt, rc, 0, True, w=w or b.one(bone), out=c, isl=isl, dens=dens, mat=mat, occ=False); return [k, k.mirror()] if mirror else [k]


# ---------------------------------------------------------------- coats
def coat(col, ln=220., amp=.16, dirt=0., rough=.92, h=.0008, flow=(1, .22, .35)):
    """col(P, N) -> colour ; adds strands and relief"""
    @v2
    def p(q): P = q.P; s = noise(P * V(*flow), ln, 5) * .55 + noise(P * V(*flow), ln * .45, 8) * .45; cl = noise(P * V(1, .5, .7), ln * .12, 3); return dict(col=np.clip(col(P, q.N) * (1 + amp * s + amp * .6 * cl)[:, None], 0, 1), rough=rough, h=h * s + h * 2 * cl)
    return p


def locks(name, b, n, length, width, flow, where=None, lift=.35, seed=1, lods=(1., .22), tip=1.25, root=.72):
    """after the build: flat tufts that borrow the texel under their root, so every coat colours them. length(P), flow(P, N): arrays"""
    fn = os.path.join(Q.STORE, name + '.npz'); A = dict(np.load(fn)); r = np.random.default_rng(seed); P, T, N, U = A['P0'], A['T0'], A['N0'], A['U0']; ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); m = A['T0'].max(1) < A['nb'] if 'nb' in A else np.ones(len(T), bool); ar = ar * m; c0 = P[T].mean(1)
    if where is not None: ar = ar * np.clip(where(c0), 0, None)
    E = [i for i, n in enumerate(b.BN) if n.startswith(('ear', 'lid'))]; er_ = (A['W0'] * np.isin(A['I0'], E)).sum(1) > .02; ar = ar * ~er_[T].any(1) * (A['M0'] == 0)          # none on the ears, lids, eyes
    for l, k in enumerate(lods):
        i = r.choice(len(T), int(n * k), p=ar / ar.sum()); a = r.random((len(i), 2)); a = np.where(a.sum(1, keepdims=True) > 1, 1 - a, a); B = np.stack([1 - a.sum(1), a[:, 0], a[:, 1]], 1); ip = lambda X: (X * B[..., None]).sum(1); p, nn, uv = ip(P[T[i]]), unit(ip(N[i])), ip(U[i]); d = flow(p, nn); d = unit(d - nn * (d * nn).sum(1, keepdims=True) + 1e-6); L = length(p) * r.uniform(.7, 1.3, len(i)) * (1 if not l else 1.5); w = width * r.uniform(.7, 1.3, len(i)) * (1 if not l else 1.9); d = unit(d + r.normal(0, .16, d.shape)); s = unit(np.cross(nn, d)); d1 = unit(d + nn * lift)
        q = np.stack([p - nn * .004 - s * w[:, None] * .5, p - nn * .004 + s * w[:, None] * .5, p + d1 * L[:, None] * .5 - s * w[:, None] * .42, p + d1 * L[:, None] * .5 + s * w[:, None] * .42, p + d1 * L[:, None] * .6 + (d - nn * .1) * L[:, None] * .45], 1); o = len(A[f'P{l}']); I = np.arange(len(i))[:, None] * 5 + o; t = np.concatenate([I + [0, 3, 1], I + [0, 2, 3], I + [2, 4, 3]]); vn = np.repeat(unit(nn + d * .15)[:, None], 5, 1).reshape(-1, 3); vu = np.repeat(uv[:, None], 5, 1).reshape(-1, 2); near = T[i][:, 0]; ao = np.repeat(A['C0'][i].mean(1)[:, None], 5, 1) * (np.array([root, root, 1., 1., tip])[None, :, None]) * r.uniform(.88, 1.12, (len(i), 1, 1)); vc = np.minimum(ao, 1).reshape(-1, 3); e = t - o
        A[f'P{l}'] = np.concatenate([A[f'P{l}'], q.reshape(-1, 3)]); A[f'T{l}'] = np.concatenate([A[f'T{l}'], t]); A[f'N{l}'] = np.concatenate([A[f'N{l}'], vn[e]]); A[f'U{l}'] = np.concatenate([A[f'U{l}'], vu[e]]); A[f'C{l}'] = np.concatenate([A[f'C{l}'], vc[e]]); A[f'Z{l}'] = np.concatenate([A[f'Z{l}'], np.zeros(len(vn))]); A[f'M{l}'] = np.concatenate([A[f'M{l}'], np.zeros(len(t), int)])
        for k_ in 'WI': X = np.repeat(A[f'{k_}0'][near][:, None], 5, 1).reshape(-1, A[f'{k_}0'].shape[1]); Y = A[f'{k_}{l}']; m_ = max(X.shape[1], Y.shape[1]); X, Y = [np.pad(z, ((0, 0), (0, m_ - z.shape[1]))) for z in (X, Y)]; A[f'{k_}{l}'] = np.concatenate([Y, X])
    np.savez(fn, **A); print(f'  [locks] {name} +{n}: {[len(A[f"T{l}"]) for l in range(3)]}', flush=True)


# ---------------------------------------------------------------- movement
sn = lambda x: math.sin(TAU * x)
def blink(t, at, w=.10): return max([0.] + [max(0., 1 - abs(t - a) / w) for a in at]) ** .6
def mixp(a, b, t):
    o = {}
    for k in {**a, **b}:
        x, y = a.get(k), b.get(k); z = x if y is None else y; d = np.zeros(np.shape(np.asarray(z, float))) + (1. if k == 'level' else .1 if k == 'lid' else 0.); x = d if x is None else np.asarray(x, float); y = d if y is None else np.asarray(y, float); o[k] = x * (1 - t) + y * t
    return o
def keys(K_, t):
    for (a, p), (b, q) in zip(K_[:-1], K_[1:]):
        if t <= b: return mixp(p, q, float(ss(a, b, t)))
    return mixp(K_[-1][1], K_[-1][1], 0.)
def add(q, **k):
    q = dict(q)
    for n, v in k.items(): q[n] = np.asarray(q.get(n, np.zeros(np.shape(v))), float) + np.asarray(v, float)
    return q
def stp(ph, D, L, lift):
    ph %= 1.
    if ph < D: return L * (.5 - ph / D), 0., 0., ph / D
    k = (ph - D) / (1 - D); e = k * k * (3 - 2 * k); return L * (e - .5), lift * math.sin(math.pi * k) ** .85, math.sin(math.pi * k), k
def gait(b, t, T, D, L, lift, offs, inset=0., foldf=60, foldh=35, toe=45, base=None, push=22, hl=1., fy=0., hy=0.):
    """offs: phase of (front left, front right, hind left, hind right)"""
    u = t / T; q = dict(base or {})
    for k in b.legs:
        P_, C_ = [], []
        for j, d in enumerate('LR'):
            a, h, s, r = stp(u + offs['fh'.index(k) * 2 + j], D, L, lift * (1 if k == 'f' else hl)); st = s == 0 and h == 0; q[k + d] = V(-inset * (1 - 2 * j), -a + (fy if k == 'f' else hy), h); C_.append((-26 * a / L if st else -26 * a / L + (foldf if k == 'f' else foldh) * s)); P_.append(push * float(ss(.72, 1., r)) if st else push * (1 - r) ** 2 + toe * s)
        q[k + 'p'], q[k + 'c'] = P_, C_
    return q


# ---------------------------------------------------------------- items, preview, pack
def fauna(): import figures_fauna as FA; FA.add_cat(); return FA.SPECIES
def make(n):
    S = fauna()[n]; b = S.beast; b.use(); t0 = time.time(); coats = list(S.coats)
    if hasattr(S, 'make'): S.make(n); print(f'[item] {n} {time.time() - t0:.1f}s', flush=True); return
    for i, c in enumerate(coats):
        parts = S.build(c); nm = f'an_{n}' + (f'.{c}' if i else '')
        if i == 0: Q.build(nm, parts, S.size, ao=S.ao, strength=.8, floor=.4); S.after and S.after(nm); shapes = parts
        else:                                                                       # other coats: the same shape and layout, only the picture
            M = Q.paint_tile(parts, *S.size); np.savez(os.path.join(Q.STORE, nm + '.npz'), img=np.round(np.clip(M, 0, 1) * 255).astype(np.uint8), size=np.array(S.size))
    for e, fn in S.extra.items(): L = fn(); rigid = e in S.rigid; Q.build(f'an_{n}_{e}', L, S.xsize.get(e, (256, 256)), ao=S.ao, strength=.7, floor=.4, rigid=rigid)
    print(f'[item] {n} {time.time() - t0:.1f}s', flush=True)


VIEW = {'q': (38, 10), 'ql': (-40, 10), 'side': (90, 4), 'front': (0, 6), 'back': (150, 16), 'face': (28, 6), 'faces': (88, 3), 'top': (60, 40), 'game': (140, 22)}
def show(out, cols, specs):
    import figures_show as SW
    C.reset(); sc = bpy.context.scene; PX = int(os.environ.get('PX', 420)); S_ = fauna(); T = []
    def sun(n, rot, e, col): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); sc.collection.objects.link(l); l.rotation_euler = [math.radians(a) for a in rot]; l.data.energy = e; l.data.color = col
    sun('_fill', (65, 0, -60), .7, (.7, .82, 1)); sun('_rim', (-60, 0, 20), 1.4, (.75, .85, 1)); me = bpy.data.meshes.new('g'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); m = bpy.data.materials.new('g'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.55, .58, .62, 1); me.materials.append(m)
    for sp in specs:
        who, view, clip, tm, lod = (sp.split(':') + [''] * 5)[:5]; lod = int(lod or 0); who, *ex = who.split('+'); n, *co = who.split('.'); S = S_[n]; b = S.beast; b.use(); obs = []; M, SC = b.solve(S.clips[clip][1](float(tm or 0) * S.clips[clip][0]) if clip else S.pose)
        for it in [f'an_{n}'] + [f'an_{n}_{e}' for e in ex]:
            A = Q.load(it)
            if f'P{lod}' not in A: continue
            nm = it + ('.' + co[0] if co and it == f'an_{n}' and co[0] != list(S.coats)[0] else ''); mt = bpy.data.materials.get('m_' + nm) or SW.tile_material(nm, Q.load(nm)); P = A[f'P{lod}']; X = P.copy() if A['rigid'] else np.zeros_like(P)
            if not A['rigid']:
                I, W = A[f'I{lod}'], A[f'W{lod}']; J0 = np.array([b.J[k][0] for k in b.BN]); R = np.array([M[k][0] * SC.get(k, 1.) for k in b.BN]); par = [b.J[k][2] for k in b.BN]; ch = {}
                for i, k in enumerate(b.BN): p = par[i]; ch[k] = SC.get(k, 1.) * (ch[p] if p else 1.); R[i] = M[k][0] * ch[k]
                h = np.array([M[k][1] if ch[k] > .5 else J0[i] * 0 + M[par[i]][1] for i, k in enumerate(b.BN)])
                for k in range(I.shape[1]): i = I[:, k]; X += W[:, k:k + 1] * (np.einsum('nij,nj->ni', R[i], P - J0[i]) + h[i])
            t = A[f'T{lod}']; me = bpy.data.meshes.new(it); me.from_pydata(X.tolist(), [], t.tolist()); me.materials.append(mt); me.uv_layers.new(name='UVMap').data.foreach_set('uv', A[f'U{lod}'].astype(np.float32).ravel()); c = np.ones((len(t) * 3, 4)); c[:, :3] = A[f'C{lod}'].reshape(-1, 3); me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', c.ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); me.update()
            if not clip: me.normals_split_custom_set(A[f'N{lod}'].reshape(-1, 3).tolist())
            o = bpy.data.objects.new(it, me); sc.collection.objects.link(o); obs.append(o)
        az, el = VIEW[view]; hd = M['head'][1] + M['head'][0] @ ((b.J['head'][1] - b.J['head'][0]) * .45); s = S.height; k = dict(target=tuple(hd), dist=S.face * 5.2, lens=85) if view.startswith('face') else dict(target=(0, S.mid, s * .47), dist=S.span * 2.35, lens=60); C.preview(SW.TMP, size=(PX, PX), samples=12, sun=3.2, sky=('8fa9c9', .75), az=az, el=el, **k); T.append(SW.load(os.path.join(C.RENDERS, SW.TMP + '.jpg'))); [bpy.data.objects.remove(o) for o in obs]; print('[show]', sp, flush=True)
    c = int(cols); rows = -(-len(T) // c); o = np.ones((rows * PX, c * PX, 4), np.float32)
    for i, a in enumerate(T): y, x = i // c * PX, i % c * PX; o[y:y + PX, x:x + PX] = a
    os.remove(os.path.join(C.RENDERS, SW.TMP + '.jpg')); im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o[::-1].ravel()); im.file_format = 'JPEG'; im.filepath_raw = out; im.save(quality=90)


LOOP = ('idle', 'walk', 'run', 'sit', 'sleep', 'graze', 'soak', 'groom', 'chew', 'swim', 'fly')
def pack(outd):
    """animals.glb: per species a node <kind> = its bones <kind>_<bone> and the skinned meshes <kind>_body[_lod1|_lod2], <kind>_<extra>...; rigid: ox_cart, ox_wheel. One atlas; other coats = an offset of the UVs (animals.json)"""
    import json, figures_out as O, figures_pack as FP
    t0 = time.time(); S_ = fauna(); C.reset(); fauna_ = S_; S = O.Scene(os.path.join(outd, 'animals.glb')); W, Hh = 4096, 3072; at = FP.Atlas(W, Hh); place = {}; items = []
    for n, s in S_.items():
        for i, c in enumerate(s.coats): items.append((f'an_{n}' + (f'.{c}' if i else ''), s.size if n != 'cat' else (512, 512)))
        for e in s.extra: items.append((f'an_{n}_{e}', s.xsize.get(e, (256, 256))))
    items.sort(key=lambda q: (-q[1][1], -q[1][0])); used = np.zeros((Hh // 128, W // 128), bool)
    for n, (w, h) in items:
        a, b = -(-h // 128), -(-w // 128); st = min(a, b); ok = next(((y, x) for y in range(0, used.shape[0] - a + 1, min(a, 4)) for x in range(0, used.shape[1] - b + 1, min(b, 4)) if not used[y:y + a, x:x + b].any()), None)
        if ok is None: raise SystemExit('atlas full at ' + n)
        used[ok[0]:ok[0] + a, ok[1]:ok[1] + b] = True; place[n] = (ok[1] * 128, ok[0] * 128)
    xf = {n: at.add(Q.load(n)['img'], *place[n]) for n, _ in items}; im = at.images(S, 'animals', (2, 4)); mats = [S.material('fur_animals', **im), S.material('skin_animals', **im)]; J = {}
    for n, s in S_.items():
        b = s.beast; top = S.node(n); N = {}; WM = {k: O.CONV @ b.rest[k] for k in b.BN}; jn, ib = [], []
        for k in b.BN: p = b.J[k][2]; L = np.linalg.inv(WM[p]) @ WM[k] if p else WM[k]; q = Matrix(L[:3, :3].tolist()).to_quaternion(); N[k] = S.node(f'{n}_{k}', N[p] if p else top, L[:3, 3], (q.x, q.y, q.z, q.w)); jn.append(N[k]); ib.append((np.linalg.inv(WM[k]) @ np.diag([O.SCALE] * 3 + [1.])).T.ravel())
        S.S['skins'].append(dict(name=n, joints=jn, ibm=S.put(np.array(ib, np.float32)), top=top)); sk = len(S.S['skins']) - 1; tr = {}
        for it, nm in [(f'an_{n}', f'{n}_body')] + [(f'an_{n}_{e}', f'{n}_{e}') for e in s.extra]:
            A = Q.load(it); rigid = bool(A['rigid']); tr[nm[len(n) + 1:]] = []
            for l in range(3):
                if f'P{l}' not in A: continue
                w_, i_ = (None, None) if rigid else [np.pad(A[f'{k}{l}'], ((0, 0), (0, max(0, 4 - A[f'{k}{l}'].shape[1]))))[:, :4] for k in 'WI']; S.mesh(nm + (f'_lod{l}' if l else ''), A[f'P{l}'], A[f'T{l}'], A[f'N{l}'], xf[it](A[f'U{l}']), A[f'C{l}'], w_, i_, None, A[f'M{l}'].astype(int), mats, None if rigid else sk, None if rigid else top); tr[nm[len(n) + 1:]].append(len(A[f'T{l}']))
        cl = {}
        for c, (dur, fn, sp) in s.clips.items():
            t, rq, tl, sc = b.bake(fn, dur); T_ = []
            for k, v in rq.items(): v = v if np.ptp(v, 0).max() > 1e-4 else v[[0, -1]]; T_.append((k, 'rotation', v))
            root = s.beast.col[0]; T_.append((root, 'translation', tl[root])); T_ += [(k, 'scale', v) for k, v in sc.items()]; full = [(N[k], p, v if len(v) == len(t) else np.repeat(v[:1], len(t), 0)) for k, p, v in T_]; const = [q for q in full if np.ptp(q[2], 0).max() <= 1e-4]; var = [q for q in full if np.ptp(q[2], 0).max() > 1e-4]; S.anim2(f'{n}_{c}', [(k, p, v, t) for k, p, v in var] + [(k, p, v[:1], t[:1]) for k, p, v in const]); cl[c] = dict(duration=round(dur, 3), loop=c in LOOP, speed=round(float(sp), 3))
        w0, h0 = W, Hh; o0 = place[f'an_{n}']; J[n] = dict(coats={c: [(place[f'an_{n}' + (f'.{c}' if i else '')][0] - o0[0]) / W, (o0[1] - place[f'an_{n}' + (f'.{c}' if i else '')][1]) / Hh] for i, c in enumerate(s.coats)}, extras=list(s.extra), clips=cl, height=s.height, tris=tr); print('  ', n, tr, list(cl), flush=True)
    S.write(); J['ox']['cart'] = dict(node='ox_cart', wheel='ox_wheel', wheelRadius=.62, axle=[.62, .62, -1.95], wheels=[[-.66, .62, -1.95], [.66, .62, -1.95]], about='origin under the ox (same root as the ox); turn the wheels around x by distance / wheelRadius'); f = os.path.join(outd, 'animals.json'); json.dump(dict(file='animals', about='Node <kind> holds bones <kind>_<bone> and meshes <kind>_body, _lod1, _lod2 and extras; clips <kind>_<clip>; other coats: add the offset to the UVs. See makeBeast in tools/people-kit.js. speed = metres per second of the clip at rate 1.', lodDist=[8, 24], kinds=J), open(f + '.tmp', 'w'), separators=(',', ':')); os.replace(f + '.tmp', f); print(f'[pack] animals {time.time() - t0:.0f}s')


def main(A):
    i = 0
    while i < len(A):
        cmd = A[i]; j = next((k for k in range(i + 1, len(A)) if A[k] in ('item', 'show', 'pack')), len(A)); R = A[i + 1:j]; i = j
        if cmd == 'item':
            for n in R or list(fauna()):
                try: make(n)
                except Exception: import traceback; print('[fail]', n, *traceback.format_exc().splitlines()[-8:], sep='\n')
        elif cmd == 'show': show(R[0], R[1], R[2:])
        elif cmd == 'pack': pack(R[0] if R else os.environ.get('OUT') or C.MODELS)
if __name__ == '__main__': main(sys.argv[sys.argv.index('--') + 1:])
