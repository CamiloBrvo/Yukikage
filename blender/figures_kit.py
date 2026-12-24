"""Wardrobe for the people of the village and the bandits: garments, hair, armour and weapons with free colours and proportions, all laid on a human_lib Body / Face and skinned on rig.py.
Used by figures.py. Call use(face, body, arm) first, then every function returns a list of human_lib Parts."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H
from human_lib import V, ss, mix, bump, rgb, unit, TAU, sheet, tube, curve, spline, project, fbm, noise
CL, SK, HA, ST = 'cloth_fig', 'skin_fig', 'hair_fig', 'metal_steel'
FACE = BODY = ARM = None
def use(face, body, arm):
    global FACE, BODY, ARM; FACE, BODY, ARM = face, body, arm


# ---------------------------------------------------------------- painters
def cloth(base, dark=None, weave=.05, blotch=.10, edge=None, light=1.18, scale=9, extra=None, dirt=0., dirt_z=.7):
    """woven cloth. edge(P, st) -> 0..1 wear near hems; dirt: snow-wet and mud towards the ground (below dirt_z)"""
    base = rgb(base) if isinstance(base, str) else np.asarray(base, float); dark = base * .55 if dark is None else rgb(dark) if isinstance(dark, str) else np.asarray(dark, float)
    def paint(P, N, st):
        u, v = st.T; b = fbm(P, scale, 2); b = .55 * b + .75 * fbm(P * V(1, 1, .16), 34, 12, 2); c = mix(base[None], dark[None], np.clip(.25 + .55 * b, 0, 1) * blotch * 4.6); c = c * (1 + weave * .5 * (np.sin(u * TAU * 330) + np.sin(v * TAU * 330)) * .22 + weave * noise(np.stack([u * 900, v * 60, u * 0], 1), 1, 2) * .7)[:, None]; c = c * (1 + .10 * np.clip(N[:, 2], -.6, 1))[:, None]
        if extra is not None: c = extra(P, N, st, c)
        if edge is not None: e = np.clip(edge(P, st), 0, 1); c = mix(c, np.clip(c * light + .02, 0, 1), e * (.55 + .45 * noise(P, 160, 4)))
        if dirt: c = mix(c, c * V(.50, .46, .44) + .01, dirt * ss(dirt_z, dirt_z - .30, P[:, 2] + .06 * fbm(P, 12, 9)) * np.clip(.7 + .7 * fbm(P, 20, 8), 0, 1))
        return np.clip(c, 0, 1)
    return paint
def stripes(col, n, w=.75, amt=.5, axis=0): c_ = rgb(col); return lambda P, N, st, c: mix(c, c_[None], amt * ss(w, min(w + .12, .995), np.sin(st[:, axis] * TAU * n)))
def patches(col, seed=0, thr=.42):
    """sewn repair patches with visible stitches"""
    c_ = rgb(col)
    def f(P, N, st, c):
        q = st / .075 + seed * 3.7; i = np.floor(q); r = np.abs(noise(np.c_[i * 7.31, i[:, :1] * 0], 1., seed)); k = q - i; e = np.minimum(k, 1 - k).min(1); m = (r > thr) * ss(.06, .09, e); c = mix(c, c_[None] * (1 + .12 * fbm(P, 50, seed + 3))[:, None], m * .8); return mix(c, rgb('b9ae97')[None], (r > thr) * bump(e, .115, .014) * (np.sin(st.sum(1) * TAU * 95) > 0) * .75)
    return f
def wraps(pitch, slant=.12, base='b5a37f', dark='7a6a4d'):
    base, dark = rgb(base), rgb(dark)
    def paint(P, N, st):
        u, v = st.T; t = (v + slant * .25 * np.sin(u * TAU / max(u.max(), 1e-3)) * pitch * 3) / pitch; f = t - np.floor(t); k = np.floor(t); c = base[None] * (1 + .06 * np.sin(k * 7.1) + .05 * fbm(P, 60, 2) + .035 * np.sin(u * TAU * 420) * np.sin(v * TAU * 420))[:, None]; c = mix(c, dark[None] * .62, ss(.16, .0, f) * .85); return np.clip(mix(c, dark[None], ss(.75, 1, f) * .25 + .25 * np.clip(fbm(P, 22, 5), 0, 1)), 0, 1)
    return paint
def lacquer(col, gold='a98238', lace='7c2320', cells=8, seed=0, wave=.0):
    """one lame of armour: worn lacquer, thin gold lip, vertical lacing"""
    A, G, L = rgb(col), rgb(gold), rgb(lace)
    def paint(P, N, st):
        u, v = st.T; vm, um = v.max(), u.max(); s = v / vm; c = A[None] * (.80 + .25 * fbm(P, 30, seed) + .30 * s)[:, None]; c = mix(c, np.clip(A * 2.2 + .10, 0, 1)[None], ss(.0045, .001, np.abs(v - vm * .10)) * .6); c = mix(c, G[None], .85 * ss(.0034, .0016, np.abs(v - vm * .93))); c = mix(c, c * .45 + .01, .6 * ss(.35, .75, noise(P, 42, seed + 2)) * ss(.5, .8, noise(P, 130, seed + 3)))
        q = (u / um * cells) % 1; m = np.maximum(ss(.13, .09, np.abs(q - .38)), ss(.13, .09, np.abs(q - .62))) * ss(.30, .34, s) * ss(.88, .84, s); return np.clip(mix(c, L[None] * (1.0 + .35 * np.sin(v * TAU * 190))[:, None], m), 0, 1)
    return paint


# ---------------------------------------------------------------- head, hands
def head(sk, tris=3300, low=1.30, iris='3a2417'): return [H.bust(FACE, BODY, sk, tris=tris, mat=SK, low=low)] + H.eyes(FACE, SK, iris, n=(13, 9))
def hands(tone='c08a66', tris=640, grow=0., nail='d8a58c', wrist=.40):
    p = H.hand_paint(tone, nail); out = []
    for s in 'LR':
        out.append(H.hand(s, p, tris=tris, mat=SK, start=-.02, grow=grow, h=.0026, isl='hand' + s))
        if wrist: k = BODY.a; out.append(H.arm_tube([(wrist, .037 * k), (.46, .0315 * k), (.505, .0275 * k + grow), (.530, .0265 * k + grow), (.545, .026 * k + grow)], 10, SK, p, s, isl='wrist', dens=.6))
    return out


# ---------------------------------------------------------------- hair
C0 = V(0, .012, 1.675); wh = lambda P: H.one(P, 'head')
def spike(P, w, hp, n=6, th=None, wf=wh, root=.35, nrm=None, occ=False, mat=HA, isl='lock', p=1.5):
    """tapered lock with a raised middle: 3 columns, one point at the tip (two-sided material)"""
    q = spline(np.array(P, float), n); th = th or w * .5; t = np.linspace(0, 1, n)[:, None]; T = unit(np.gradient(q, axis=0)); N = unit(q - C0) if nrm is None else np.broadcast_to(np.asarray(nrm, float), q.shape); B = unit(np.cross(T, N)); N = np.cross(B, T); ww = w * (1 - t ** p) * (root + (1 - root) * ss(0, .3, t)); hh = th * (1 - t ** (p + .2))
    G = np.stack([q - B * ww - N * hh * .35, q + N * hh * .75, q + B * ww - N * hh * .35], 1)[:-1]; X = np.vstack([G.reshape(-1, 3), q[-1:]]); F_, S_ = [], []; m = n - 1; st = lambda r, c: ((c - 1) * .025 + .025, r / m * .16)
    for r in range(m - 1):
        for c in (0, 1): a, b, d, e = (r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c); F_ += [[a, d, b], [a, e, d]] if c == 0 else [[a, e, b], [b, e, d]]
    F_ += [[(m - 1, 0), (m, 0), (m - 1, 1)], [(m - 1, 1), (m, 0), (m - 1, 2)]]; ix = lambda rc: rc[0] * 3 + rc[1]; Ti = np.array([[ix(v) for v in f] for f in F_]); S_ = np.array([[st(*v) if v[0] < m else (.025, .16) for v in f] for f in F_]); f = np.cross(X[Ti[:, 1]] - X[Ti[:, 0]], X[Ti[:, 2]] - X[Ti[:, 0]])
    if (f * N[np.minimum(Ti[:, 0] // 3, n - 1)]).sum() < 0: Ti, S_ = Ti[:, ::-1], S_[:, ::-1]
    o = H.Part(X, Ti, S_, mat, hp, wf(X), None, isl, 75, .55); o.occ = occ; return o
def swept(line, a0, lift, w, tie, hp, dz=0., n=7, th=.0055, tip=.18, spread=.013, arch=.03):
    """ridge lock lying on the skull from the hairline to the tie"""
    z = line(np.array([abs(a0)]))[0] + dz; d = V(math.sin(a0), -math.cos(a0), 0); el = math.asin(np.clip((z - 1.684) / .092, -.95, .95)); A = V(0, .012, 1.684) + .1 * V(d[0] * math.cos(el), d[1] * math.cos(el), math.sin(el)); B = tie + V(math.sin(a0) * spread, -math.cos(a0) * spread * .8, -.004); t = np.linspace(0, 1, 9)[:, None]; Q = A + (B - A) * t + V(0, 0, 1) * (np.sin(t * math.pi) * arch); Q[1:-1] += (Q[1:-1] - C0) * .15
    off = -.0015 + (lift + .003) * np.sin(np.clip(t[:, 0] * 1.15, 0, 1) * math.pi) ** .7; off[-1] = .010; Q[:-1] = project(FACE.skull, Q[:-1], off[:-1]); return H.lock(Q, lambda t: w * (.12 + .88 * ss(0, tip, t)) * (1 - .55 * ss(.35, 1, t)), lambda t: th * (.35 + .65 * np.sin(np.clip(t + .05, 0, 1) * math.pi)), n, HA, hp, unit(Q - C0), wh)
def on_skull(a, z, off=.004): el = math.asin(np.clip((z - 1.684) / .092, -.97, .97)); return project(FACE.skull, V(0, .012, 1.684) + .1 * V(math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)), off)
def shag(line, hp, rows, seed=1, wf=wh, stiff=1.):
    """untidy layered hair: each lock runs down the skull, lifts off it and falls. rows: (height, count, length, width, lift at the tip, angle limit measured from the back)"""
    r = np.random.default_rng(seed); out = []; f32 = np.float32
    for z, n, L, w, li, lim in rows:
        for i in range(n):
            a = (i + .5 + r.uniform(-.38, .38)) / n * TAU - math.pi
            if math.pi - abs(a) > lim: continue
            z0 = max(z + r.uniform(-.008, .008), float(line(np.array([abs(a)]))[0]) + .004); k = L * r.uniform(.72, 1.22); dr = r.uniform(-.45, .45); P = [on_skull(a, z0, -.002)]; m = 5; d = None
            for j in range(1, m + 1):
                t = j / m; q = P[-1]; o = unit(q - C0); down = V(0, 0, -1) + .30 * V(math.cos(a), math.sin(a), 0) * dr; d1 = unit(down - o * (down @ o)) if t < .75 else unit(down + o * .15); d = d1 if d is None else unit(d * .55 + d1); q = q + d * k / m; off = .006 + li * stiff * (.30 + .70 * t ** 1.4) * r.uniform(.8, 1.2); g = float(FACE(np.array([q], f32))[0]); o2 = unit(q - V(0, .012, q[2])) if t > .5 else o; q = q + o2 * np.clip(off - g, -.012, .05); P.append(q)
            P[-1] = P[-1] + unit(P[-1] - V(0, .01, P[-1][2])) * r.uniform(-.004, .016); out.append(spike(P, w * r.uniform(.8, 1.25), hp, 6, w * .34, wf, root=.6, p=2.0))
    return out
def ball(c, r, mat=HA, paint=(1, 1, 1), n=10, m=6, scale=(1, 1, 1), w=wh, isl='ball', tint=1., dens=.5):
    a = np.arange(n) / n * TAU; e = np.linspace(-1.35, 1.35, m); P = np.array([[c + r * V(*scale) * V(math.sin(b) * math.cos(q), -math.cos(b) * math.cos(q), math.sin(q)) for b in a] for q in e]); return sheet(P, mat, paint, closed=True, caps=(True, True), w=w, isl=isl, dens=dens, tint=tint)


# ---------------------------------------------------------------- around the head
def head_ring(rows, n=30, smooth=2, tent=0.):
    """rows: (f(angle) -> z, offset). Ring of points on the head surface (ears and nose are bridged by smoothing)"""
    a = np.arange(n) / n * TAU; G = []
    for fz, off in rows:
        z = np.broadcast_to(fz(a), a.shape); d = np.stack([np.sin(a), -np.cos(a), a * 0], 1); c = np.stack([a * 0, np.full(n, .010), z], 1); t = np.full(n, .17)
        for _ in range(30): t -= np.clip(FACE((c + d * t[:, None]).astype(np.float32)) - off, -.01, .01) * .85
        G.append(t)
    G = np.array(G); T0 = G.copy()
    for _ in range(smooth): G = np.maximum(T0 if tent == 0 else G, (np.roll(G, 1, 1) + np.roll(G, -1, 1) + 2 * G) / 4)
    return np.array([np.stack([np.sin(a) * t, .010 - np.cos(a) * t, np.broadcast_to(fz(a), a.shape)], 1) for t, (fz, _) in zip(G, rows)])


# ---------------------------------------------------------------- upper clothes
def half(inner, outer, rows, cols, off, ease=1.):
    a = max(3, round(rows * .22)); si = spline(outer[0], a); ov = spline([outer[0][-1], *outer[1], outer[0][-1]], rows - 2 * a + 2)[1:-1]; I, O = spline(inner, rows), np.vstack([si, ov, si[::-1]]); u = np.linspace(0, 1, cols) ** ease; P = I[:, None] + (O - I)[:, None] * u[None, :, None]; t = np.linspace(0, 1, rows)[:, None]; return project(BODY, P, off(t, u[None]), 10)
def band(path, off, wd, col, isl, n=20, prof=.003, mat=CL):
    """flat collar band laid on the body along path"""
    c = project(BODY, spline(path, n), off); N = unit(H.grad(BODY, c.astype(np.float32))); T = unit(np.gradient(c, axis=0)); B = unit(np.cross(T, N)); k = np.linspace(-1, 1, 5); pr = np.array([-.006, prof * .5, prof, prof * .5, -.006]); P = project(BODY, c[:, None] + B[:, None] * (wd * k)[None, :, None], off, 3) + N[:, None] * pr[None, :, None]; return sheet(P, mat, col, w=lambda X: H.w_arm(X), out=V(0, .01, 1.36), isl=isl, crease=70)
COLLAR = [(0, .085, 1.488), (.050, .062, 1.490), (.068, .010, 1.478), (.064, -.045, 1.440), (.038, -.092, 1.345), (.002, -.11, 1.245), (-.045, -.11, 1.12), (-.070, -.10, 1.00)]
CLOSED = ([(0, -.105, .99), (0, -.105, 1.12), (.001, -.11, 1.26), (.004, -.105, 1.36), (.018, -.090, 1.425), (.058, -.02, 1.482), (.045, .07, 1.497), (0, .09, 1.492), (0, .12, 1.35), (0, .10, 1.15), (0, .10, .99)],
          [(0, .085, 1.498), (.050, .062, 1.500), (.064, .010, 1.492), (.052, -.050, 1.466), (.020, -.090, 1.418), (-.014, -.108, 1.350), (-.048, -.112, 1.200), (-.068, -.105, 1.09), (-.074, -.10, 1.00)])          # children and people who are cold: crossed right under the throat
mir = lambda q: [(-x, y, z) for x, y, z in q]; lift = lambda q, d: [(x * (1 - d * 4), y, z + d * .9) for x, y, z in q]
def bodice(p, eri, under=None, off=.007, rows=22, cols=7, cull=None, fold=.004, line=None, wd=.019):
    """crossed kimono top without sleeves. eri: collar painter, under: collar of the layer below. cull: hide what an outer layer covers"""
    I = [(0, -.105, .99), (0, -.105, 1.12), (.006, -.11, 1.235), (.040, -.09, 1.36), (.066, -.02, 1.475), (.045, .07, 1.495), (0, .09, 1.49), (0, .12, 1.35), (0, .10, 1.15), (0, .10, .99)]; O = [(.15, .0, .99), (.145, .0, 1.12), (.168, .005, 1.29)], [(.172, -.060, 1.36), (.190, .010, 1.475), (.174, .065, 1.41), (.170, .072, 1.35)]
    I = line[0] if line else I; COL = line[1] if line else COLLAR          # another neckline: (inner edge, path of the collar)
    f = lambda t, u: off + fold * (np.sin(u * 8 + t * 17) + .6 * np.sin(u * 5 - t * 31)) * .5 * ss(0, .3, u) * (1 - u ** 4) - (off + .006) * ss(.70, 1, u) * ss(.20, .30, t) * ss(.80, .70, t); b = sheet(half(I, O, rows, cols, f), CL, p, w=H.w_arm, out=V(0, .01, 1.3), isl='bodice', dens=.8); X = b.P[b.T].mean(1)
    if cull is not None: b.cull(~cull(X))
    d = off - .007; out = [b, b.mirror()]
    if under is not None: out += [band(mir(lift(COL, .015)), .013 + d, .014, under, 'under'), band(lift(COL, .015), .0165 + d, .014, under, 'under2')]
    e = band(mir(COL), .013 + d, wd, eri, 'eri', 18)
    return out + [e, band(COL, .018 + d, wd, eri, 'eri2')]
def sleeves(p, kind='long', grow=0., th=.006, n=16, sides='LR', seed=0, end=.50, isl='sleeve'):
    """'short' above the elbow, 'long' working sleeve, 'wide' kimono sleeve with a hanging pocket"""
    k = BODY.a; base = [(-.055, .040), (-.030, .0540), (.0, .0615), (.03, .0640), (.07, .0635), (.12, .063), (.17, .0620)]
    if kind == 'short': R = base + [(.205, .0635), (.225, .065), (.236, .0625)]; pk = 0
    elif kind == 'long': R = base + [(.22, .0615), (.275, .0600), (.32, .0605), (.37, .0615), (.42, .0610), (.46, .0610), (end - .01, .0620), (end, .0600)]; pk = .010
    elif kind == 'tight': R = base[:-1] + [(.18, .056), (.23, .053), (.275, .0525), (.32, .052), (.37, .049), (.42, .043), (.46, .038), (end, .034)]; pk = 0
    else: R = base + [(.22, .0640), (.275, .0660), (.32, .0690), (.37, .0730), (.42, .0770), (.455, .0790), (end - .01, .0800), (end, .0780)]; pk = .052
    R = [(s, (r - .046) * (1 + (k - 1) * 1.6) + .046 * k + grow * ss(-.060, -.02, s)) for s, r in R]
    fo = lambda s, a: (.0036 * np.sin(a * 3 + s * 34 + seed) * ss(.03, .1, s) + .0026 * np.sin(a * 5 - s * 60 + seed) + .009 * bump(s, .135, .05) * np.maximum(-np.cos(a), 0) + .0042 * np.sin(s * 95 + a) * bump(s, .285, .055) + pk * ss(.24, .42, s) * np.maximum(-np.cos(a - .25), 0) ** 1.5)
    return [H.arm_tube(R, n, CL, p, s, fn=fo, th=th, hem=2, isl=isl, dens=.8 if s == 'R' else .8) for s in sides]


def saya_line():
    M = np.array(ARM.data.bones['saya'].matrix_local); return M[:3, 3] - M[:3, 1] * .06, M[:3, 1]
def clear_saya(P, gap):
    a, d = saya_line(); t = np.clip((P - a) @ d, 0, .8); c = a + t[..., None] * d; o = V(0, .008, 0); r = np.linalg.norm((P - o)[..., :2], axis=-1); rc = np.linalg.norm((c - o)[..., :2], axis=-1); dz = (P - c)[..., 2]; k = np.where(dz > 0, ss(.085, .040, dz), ss(.24, .03, -dz)) * ss(.10, .04, np.abs((P - c)[..., 1])); n = r + np.minimum(rc - gap - r, 0) * k; Q = P.copy(); Q[..., :2] = o[:2] + (P - o)[..., :2] * (n / np.maximum(r, 1e-6))[..., None]; return Q


def coat_top(p, off=.010, front=.088, th=.0055, tear=.03, rows=30, cols=9, seed=5, arm_out=.010, isl='coat'):
    """open front bodice worn over the kimono. front: half width of the opening at the waist"""
    f = front; I = [(f, -.125, .99), (f + .002, -.12, 1.10), (f, -.12, 1.24), (max(f - .006, .045), -.10, 1.37), (.080, -.02, 1.475), (.055, .065, 1.490), (0, .095, 1.480), (0, .125, 1.36), (0, .11, 1.18), (0, .11, .99)]; O = [(.155, .0, .99), (.150, .0, 1.12), (.176, .005, 1.265)], [(.190, -.070, 1.350), (.236, .008, 1.470), (.196, .082, 1.385), (.184, .080, 1.325)]; R, K = rows, cols
    g = half(I, O, R, K, lambda t, u: off + .009 * ss(.02, .16, np.minimum(t, 1 - t)) + (.0045 * np.sin(u * 9 + t * 21) * ss(0, .3, u) + .003 * np.sin(t * 40 + u * 6)) * (1 - u ** 3) * ss(.02, .10, np.minimum(t, 1 - t))); r = np.random.default_rng(seed); arm = ss(.20, .32, np.linspace(0, 1, R)) * ss(.80, .68, np.linspace(0, 1, R)); d = unit(V(1, 0, .25)); te = arm * (.010 - (H.jag(R, r, tear) if tear else 0)); g[:, -1] += np.outer(te, d) + np.outer(arm * arm_out, V(.3, 0, 1)); g[:, -2] += np.outer(arm * .004, V(0, 0, 1))
    b = sheet(g, CL, p, th=th, hem=1, w=H.w_arm, out=V(0, .01, 1.3), isl=isl); return [b, b.mirror()]
def coat_skirt(p, a0=39, a1=321, hem=.515, rise=.075, torn=.06, n=49, m=12, seed=9, wide=1., grow=0., saya=True, k=13, notches=((11, .13), (27, .10), (38, .12)), th=.0055, z0=1.03, isl='skirt', follow=.78, fold=1.):
    a = np.radians(np.linspace(a0, a1, n)); t = np.linspace(0, 1, m)[:, None]; r = np.random.default_rng(seed); h = hem - rise * ss(.3, 1, -np.cos(a)) + (H.jag(n, r, torn, .22) if torn else .004 * np.sin(a * 6))
    if torn: h[[0, -1]] += .02; [h.__setitem__(slice(i - 1, i + 2), h[i - 1:i + 2] + V(.03, d, .03)) for i, d in notches]
    L = z0 - h; tt = t * L / .55; z = z0 - t * L; f = H.folds((a - a[0]) / (a[-1] - a[0]), k, 4, 1.8)[None]; amp = (.004 + .021 * ss(.05, .9, tt)) * fold; rx = .166 + grow + .108 * wide * tt ** .62 + .016 * bump(tt, .18, .15); ry = .124 + grow + .124 * wide * tt ** .8; q = f * amp * (1 - .3 * np.abs(np.cos(a))) + .006 * np.sin(a * 5 + tt * 7) * tt; e = np.minimum(np.arange(n), n - 1 - np.arange(n)); q = q + .016 * tt * np.exp(-e / 1.4)
    P = np.stack([(rx + q) * np.sin(a), .006 - (ry + q) * np.cos(a), np.broadcast_to(z, (m, n))], -1); P = clear_saya(P, .031) if saya else P
    s = sheet(P, CL, p, th=th, hem=1, w=lambda X: H.w_coat(X, follow), out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), isl=isl); s.occ = False; return [s]
hem_edge = lambda P, st: np.maximum(ss(.016, .001, st[:, 1].max() - st[:, 1]), .5 * ss(.006, .001, np.minimum(st[:, 0], st[:, 0].max() - st[:, 0])))


def ring(z, off, n=36):
    a = np.arange(n) / n * TAU; P = np.array([[(.16 * math.sin(b), .008 - .11 * math.cos(b), h) for b in a] for h in z]); o = np.asarray(off, float); o = o[:, None] if o.ndim == 1 else o
    for _ in range(3): P = project(lambda Q: BODY(Q, arms=False), P, o, 5); P[..., 2] = np.asarray(z, float)[:, None]
    return P
def obi(p, z0=.950, z1=1.072, off=.0365, rows=9, n=32, turns=3, tilt=.006, isl='obi'):
    z = np.linspace(z0, z1, rows); k = np.linspace(0, turns, rows); o = off + .0035 * np.abs(np.sin(k * math.pi)) ** .6; o[0] = o[-1] = off - .012; P = ring(z, o, n); a = np.arange(n) / n * TAU; P[..., 2] += tilt * np.sin(a - .6); return [sheet(P, CL, p, closed=True, w=H.w_torso, isl=isl)]
def sash(p, z=1.007, off=.044, h=.015, knot=(-.066, -.158), ends=((-.030, .15), (.012, .19)), n=32, mat=CL, tint=1., rope=False):
    """thin belt or rope with a knot and two hanging ends"""
    a = np.arange(n) / n * TAU; out = []; w = lambda X: H.w_coat(X, .15)
    if rope:
        for dz in (-.009, .009): q = ring(np.array([z + dz]), np.array([off]), n)[0]; q[:, 2] += .010 * np.sin(a + .9); q = np.vstack([q, q[:1]]); out.append(tube(np.c_[q, np.full(n + 1, .0085)], 5, mat, p, w=H.w_torso, isl='rope', tint=tint, twist=20))
    else: P = ring(np.linspace(z - h, z + h, 5), np.array([off - .008, off, off + .0015, off, off - .008]), n); P[..., 2] += .012 * np.sin(a + .9); out.append(sheet(P, mat, p, closed=True, w=H.w_torso, isl='sash', tint=tint))
    if knot:
        c0 = np.r_[knot, z - .004]; c0 = project(lambda Q: BODY(Q, arms=False), c0, off + .008); c0[2] = z - .004; out.append(tube([(*(c0 + V(-.017, .004, .004)), .004), (*(c0 + V(-.010, -.004, .002)), .013, .014), (*(c0 + V(0, -.007, 0)), .015, .016), (*(c0 + V(.010, -.004, -.002)), .013, .014), (*(c0 + V(.017, .004, -.003)), .004)], 8, mat, p, w=lambda X: H.one(X, 'hips'), isl='knot2', tint=tint))
        for e, (sx, L) in enumerate(ends):
            q = spline([c0 + V(0, -.004, -.004), c0 + V(sx * .4, -.016, -L * .3), c0 + V(sx * .8, -.024, -L * .65), c0 + V(sx, -.030 - .004 * e, -L)], 7)
            if rope: out.append(tube(np.c_[q, np.r_[np.full(6, .0075), .011]], 5, mat, p, up=(0, 1, 0), w=w, isl=f'end{e}', tint=tint, caps=(False, True))); continue
            k = np.linspace(-1, 1, 4); wd = np.interp(np.linspace(0, 1, 7), [0, .3, 1], [.007, .015, .019]); P = q[:, None] + wd[:, None, None] * (k[None, :, None] * V(1, .12, .08)) + V(0, -1, 0) * (.004 * np.cos(k * 4 + e))[None, :, None]; P[-1, :, 2] += [.0, .012, -.004, .009]; out.append(sheet(P, mat, p, th=.003, w=w, out=V(0, .05, .9), isl=f'end{e}', tint=tint))
    return out


# ---------------------------------------------------------------- legs
BALLOON = ([(.735, .094, .008, .108, .125), (.68, .099, .006, .110, .126), (.60, .105, .002, .115, .127), (.52, .108, .000, .121, .129), (.46, .108, .004, .115, .124), (.415, .107, .010, .098, .109), (.385, .106, .013, .080, .090), (.365, .105, .014, .064, .072), (.345, .105, .015, .055, .063)], (.700, .65, .60, .55, .50, .46, .43, .405, .385, .368, .352))
LEAN = ([(.735, .094, .008, .102, .116), (.68, .098, .005, .098, .110), (.60, .102, .000, .095, .104), (.52, .104, -.004, .094, .102), (.46, .105, .000, .090, .098), (.415, .105, .008, .080, .090), (.385, .105, .012, .070, .079), (.365, .105, .014, .060, .068), (.345, .105, .015, .053, .061)], (.700, .65, .60, .55, .50, .46, .43, .405, .385, .368, .352))
STRAIGHT = ([(.735, .094, .008, .102, .116), (.68, .098, .004, .094, .106), (.60, .101, -.002, .086, .095), (.505, .101, -.006, .077, .083), (.42, .102, .003, .070, .077), (.33, .103, .010, .066, .072), (.24, .104, .012, .061, .066), (.16, .105, .016, .057, .063), (.115, .105, .018, .054, .062)], (.690, .63, .57, .52, .48, .44, .38, .31, .25, .20, .16, .13, .115))
def trousers(p, shape=BALLOON, M=28, IN=7, saya=True, amp=1., grow=0.):
    L_, zs = shape; zs = np.array(zs); end = zs[-1]; pi_ = math.radians(50); leg = curve(L_); hip = curve([(1.01, .146, .108, .010), (.94, .160, .120, .012), (.86, .178, .130, .010), (.80, .190, .135, .009), (.735, .202, .138, .008)]); slim = float(leg(.52)[2]) / .121
    ph = np.linspace(-pi_, math.pi + pi_, M + 1); q = np.linspace(0, 1, M + 1); f1 = H.folds(q, 8, 21, 1.9); f2 = H.folds(q, 13, 22, 1.4); f3 = H.folds(q, 11, 25, 1.2)
    def disp(z, u): a = ss(1.0, .80, z) * ss(end + .05, end + .15, z); return amp * ((.005 + .011 * a * slim) * np.interp(u + .035 * math.sin((1 - z) * 9), q, f1) * ss(end + .02, end + .08, z) + .0055 * ss(.80, .55, z) * ss(end + .03, end + .10, z) * np.interp(u, q, f3) + .0050 * bump(z, .53, .06) * np.sin(z * 260 + u * 9) + .0060 * ss(end + .12, end + .05, z) * ss(end, end + .025, z) * np.interp(u, q, f2))
    def outer(z):
        k = ss(.93, .735, z); hx, hy, hc = hip(z) + V(grow, grow, 0) - V(.022, .012, 0) * (1 - slim) * 3 * ss(.93, .75, z); cx, cy, rx, ry = leg(min(z, .735)); a = math.pi * q; d = disp(z, q) * np.minimum(1, 5 * np.minimum(q, 1 - q) + .25); E = np.stack([(hx + d) * np.sin(a), hc - (hy + d) * np.cos(a), np.full(M + 1, z)], 1); G = np.stack([cx + (rx + d) * np.sin(ph), cy - (ry + d) * np.cos(ph), np.full(M + 1, z)], 1); P = E * (1 - k) + G * k; P[[0, -1], 0] = 0; return P
    up = np.array([outer(z) for z in (1.01, .96, .91, .86, .81, .77, .735)]); right = up[:, 1:-1][:, ::-1] * V(-1, 1, 1); pel = np.concatenate([up, right], 1); pel = clear_saya(pel, .037) if saya else pel; t = np.arange(1, IN) / IN; F, B = up[-1, 0], up[-1, -1]; inn = B + (F - B) * t[:, None]; inn[:, 2] -= .025 * np.sin(t * math.pi) ** .7; rows = [np.concatenate([up[-1], inn])]
    pin = math.pi + pi_ + (TAU - math.pi - 2 * pi_) * t; allp = np.r_[ph, pin]; uq = np.r_[q, 1 - t]
    for z in zs: cx, cy, rx, ry = leg(z); d = disp(z, uq); d[M + 1:] *= .5; b = ss(.735, .64, z); P = np.stack([cx + (rx + d) * np.sin(allp), cy - (ry + d) * np.cos(allp), np.full(len(allp), z)], 1); P[M + 1:, 2] -= .025 * (1 - b) * np.sin(t * math.pi) ** .7 * .8; P[:, 0] = np.maximum(P[:, 0], .004); P[:, 2] -= .016 * bump(z, end + .078, .05) * (1 + np.cos(allp)) * .5 * (end > .2); rows.append(P)
    w = lambda X: H.w_leg(np.c_[X[:, :2], np.maximum(X[:, 2], .118)], knee=.085, hip=(1.0, .78), split=.05); pv = sheet(pel, CL, p, closed=True, w=w, isl='hakP', dens=.7); L = sheet(np.array(rows), CL, p, closed=True, w=w, isl='hakL', dens=.7); return H.share_normals([pv, L, L.mirror()])


def w_robe(X, split=.10, knee=.11):
    """ankle-length kimono: a single tube that follows both legs, softly shared between them, and the shins below the knee"""
    P = np.c_[X[:, :2], np.maximum(X[:, 2], .125)]; r = np.abs(P[:, 0]); s = split * (1 - .45 * ss(.09, .17, r)); W = H.w_leg(P, knee=knee, hip=(1.0, .76), split=s); T = H.w_torso(P); k = ss(.97, 1.03, P[:, 2])[:, None]; return W * (1 - k) + T * k
def robe(p, hem=.085, top=1.02, n=46, m=22, a0=-32, over=48, rx=(.166, .200, .178, .172), ry=(.124, .150, .148, .150), grow=0., th=.006, fold=1., isl='robe', k=9, z_keys=(1.02, .80, .45, .08), slit=.012, w=w_robe):
    """wrapped skirt, left side over right, real overlapping edge in front"""
    a = np.radians(np.linspace(a0, 360 + a0 + over, n)); u = np.linspace(0, 1, n); z = np.linspace(top, hem, m)[:, None]; kx = curve([(q, x, y) for q, x, y in zip(z_keys, rx, ry)])(z[:, 0]); X, Y = kx[:, :1] + grow, kx[:, 1:] + grow; t = (top - z) / (top - hem); f = H.folds(u * .87 % 1, k, 14, 2.0)[None] * (.003 + .012 * ss(.15, 1, t)) * fold + .004 * np.sin(a * 4 + t * 9) * t; layer = .009 * ss(.78, .90, u)[None] - .004 * ss(.12, .0, u)[None]; q = f * ss(0, .12, np.minimum(u, 1 - u) + .02)[None] + layer + .010 * t * np.exp(-(1 - u) * 22)
    zz = np.broadcast_to(z, (m, n)) + slit * t * ss(.75, 1, u)[None] * 2 + .006 * t * np.sin(a * 3); P = np.stack([(X + q) * np.sin(a), .008 - (Y + q) * np.cos(a), zz], -1); s = sheet(P, CL, p, th=th, hem=1, w=w, out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), isl=isl, dens=.8); return [s]


KN, AN = V(.098, -.012, .505), V(.104, .022, .088)
CALF = curve([(.50, .052, .056, .0), (.42, .050, .054, .006), (.35, .0525, .058, .010), (.29, .050, .055, .010), (.22, .041, .045, .006), (.15, .034, .038, .001), (.105, .034, .040, -.004), (.07, .037, .046, -.008)])
def shins(base='b5a37f', dark='7a6a4d', garter='7a2a22', z0=.392, N_=18, n=12, pitch=.032, plain=None):
    out = []; z1 = .068; rows = []
    for z in np.linspace(z0, z1, N_): rx, ry, oy = CALF(z); a = np.arange(n) / n * TAU; c = KN + (AN - KN) * (KN[2] - z) / (KN[2] - AN[2]); s = ((z0 - z) + .010 * np.sin(a + 1)) / pitch; f = s - np.floor(s); d = .0045 + (.0034 * (1 - f) + .0012 * np.sin(np.floor(s) * 5 + a)) * (plain is None); rows.append(np.stack([c[0] + (rx + d) * np.sin(a), c[1] + oy - (ry + d) * np.cos(a), np.full(n, z)], 1))
    w = lambda X: H.w_leg(X, knee=.05); p = sheet(np.array(rows), CL, plain or wraps(pitch, base=base, dark=dark), closed=True, w=w, isl='shin', dens=.8); out += [p, p.mirror()]
    if garter:
        red = cloth(garter); a = np.arange(12) / 12 * TAU; b = sheet(np.array([np.stack([.105 + (.062 + d) * np.sin(a), .015 - (.070 + d) * np.cos(a), np.full(12, z) + .003 * np.sin(a * 2)], 1) for z, d in ((.383, -.004), (.380, .005), (.372, .0085), (.364, .005), (.361, -.006))]), CL, red, closed=True, w=w, isl='garter'); out += [b, b.mirror()]
    return out
def foot_field(P):
    x, y, z = P.T; d = H.rcone(P, (.104, .024, .135), (.104, .022, .060), .031, .034); d = H.smin(d, H.ell(P, (.104, .045, .048), (.031, .036, .040)), .02); d = H.smin(d, H.rcone(P, (.105, .005, .060), (.108, -.085, .036), .032, .020), .03); d = H.smin(d, H.ell(P, (.110, -.085, .036), (.043, .060, .021)), .025)
    t = H.ell(P, (.0905, -.158, .0335), (.0155, .038, .0155)); u = H.ell(P, (.1235, -.146, .0315), (.0265, .042, .0140), H.rotm(0, 0, 14)); return H.smax(H.smin(H.smin(d, t, .012), u, .012), .0195 - z, .008)
def feet(col='3b4152', straps='straw', tint=V(.52, .43, .34), sole=V(.62, .55, .46), tris=420, boots=False):
    f = foot_field; P, T = H.surface_nets(f, H.axis(.05, .17, .0045), H.axis(-.21, .10, .0045), H.axis(.0, .13, .004)); P, T = H.decimate(P, T, tris); T = T[P[T][:, :, 2].max(1) < .122]; wf = lambda X: H.w_leg(X); seam = rgb(col) * .5; tabi = cloth(col, extra=lambda P, N, st, c: mix(c, seam[None], .6 * bump(P[:, 0] - .1065, 0, .0016) * (P[:, 1] < -.10)))
    p = H.field_part(f, P, T, CL, tabi, lambda P, T: np.stack([P[T][:, :, 1] + 1, P[T][:, :, 2] + np.where(P[T][:, :, 0].mean(1) > .106, .2, 0)[:, None]], -1), isl='foot', dens=.6); p.W = wf(p.P); out = [p.cull(np.ones(len(T), bool))]
    n = 20; a = np.arange(n) / n * TAU; y = -.064 + .150 * np.cos(a); hw = curve([(-.214, .012), (-.200, .038), (-.150, .052), (-.09, .049), (-.02, .040), (.04, .037), (.075, .026), (.086, .008)]); cx = .1055 + .006 * ss(.0, -.12, y); x = cx + np.sign(np.sin(a)) * hw(y)[:, 0] * np.abs(np.sin(a)) ** .35; c = V(.108, -.064, 0); rows = []
    for k, z in ((.94, .000), (1.05, .0045), (1.075, .0105), (1.05, .0170), (.92, .0200)): rows.append(np.stack([c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * (1 + (k - 1) * .5), np.full(n, z)], 1))
    out.append(sheet(np.array(rows), 'straw', closed=True, w=wf, caps=(True, True), tint=sole))
    def rope_(pts, rr=.0052, off=.004, n=8): q = project(f, spline(pts, n), off, 6); out.append(tube(np.c_[q, np.full(n, rr)], 4, 'straw', up=(0, .3, 1), w=wf, tint=tint))
    if straps: rope_([(.1065, -.128, .040), (.098, -.095, .062), (.078, -.050, .060), (.066, -.022, .024)], n=6); rope_([(.1065, -.128, .040), (.118, -.095, .060), (.138, -.050, .055), (.146, -.030, .022)], n=6); rope_([(.143, .030, .024), (.140, .010, .075), (.120, -.022, .104), (.090, -.022, .104), (.069, .010, .078), (.070, .050, .070), (.104, .083, .068), (.138, .050, .072), (.140, .015, .080)], n=13)
    return out + [q.mirror() for q in out]


# ---------------------------------------------------------------- scarf, shawl
def drape(p, rim_z=1.430, front=.115, rx=.168, ry=.118, off=.034, n=36, m=15, amp=1., seed=31, top_r=(.074, .086), side_drop=0., isl='scarfA', w=None, notch=0.):
    """cloth lying on the shoulders and falling to a soft point on the chest"""
    c, s = np.cos, np.sin; fr = lambda a: .5 + .5 * np.cos(a); a = np.arange(n) / n * TAU; w = w or (lambda X: H.w_arm(X, shoulder=(-.02, .16))); top = np.stack([top_r[0] * s(a), .014 - top_r[1] * c(a), 1.500 - .030 * fr(a) ** 2 + .012 * s(a) - .020 * s(a) ** 2], -1); rim = np.stack([(rx - .030 * fr(a) ** 2) * s(a), .012 - (ry + .012 * fr(a)) * c(a), rim_z - front * fr(a) ** 2.2 - side_drop * np.abs(s(a)) ** 2 + .014 * s(a * 2 + 1) + .008 * s(a * 5)], -1); t = np.linspace(0, 1, m); g = top + (rim - top) * t[:, None, None]; g[..., 2] += (.024 * np.sin(t * math.pi) ** .8)[:, None]; o = off + .012 * np.sin(t * math.pi)[:, None] + 0 * a; g = project(BODY, g, o, 6); g = H.smooth_grid(g, 3, True)
    f_ = fr(a) ** .7; f = (.0135 * np.abs(np.sin(math.pi * (2.6 * t[:, None] ** .9 + .22 * s(a) + .10 * s(a * 2 + 1.2)))) ** .7 - .006) * (.45 + .55 * f_) + H.folds((a / TAU + .20 * t[:, None]) % 1, 6, seed, 1.5) * (.0065 - .0035 * f_); f = amp * f * (np.sin(np.clip(t * 1.06 + .05, 0, 1) * math.pi) ** .4)[:, None]; g[-1] = g[-2] + (g[-1] - g[-2]) * .25 - unit(H.grad(BODY, g[-1].astype(np.float32))) * .012
    return [sheet(g, CL, p, closed=True, disp=f, w=w, crease=85, isl=isl, dens=.8)]
def roll(p, h=1.522, r=(.026, .030), rad=(.082, .090), n=32, m=10, amp=1., isl='scarfB', tilt=.010):
    """thick roll of cloth around the neck"""
    c, s = np.cos, np.sin; fr = lambda a: .5 + .5 * np.cos(a); a = np.arange(n) / n * TAU; t = np.linspace(0, 1, m); b = t * 1.35 * math.pi - .15 * math.pi; hg = h - .030 * fr(a) + tilt * s(a - .5); R1, R2 = r[0], r[1] + .006 * fr(a); g = np.stack([np.stack([(rad[0] - R1 * math.cos(q)) * s(a), .010 - (rad[1] + .010 * fr(a) - R1 * math.cos(q)) * c(a), hg + R2 * math.sin(q) * np.where(math.sin(q) > 0, .85, 1.3)], -1) for q in b]); f = amp * (H.folds((a / TAU + .30 * t[:, None]) % 1, 5, 41, 1.8) * .0095 + H.folds((a / TAU + .12 * t[:, None]) % 1, 9, 43, 1.5) * .003) * (np.sin(np.clip(t + .08, 0, 1) * math.pi) ** .5)[:, None]
    def w(X): A, B, k = H.w_arm(X, shoulder=(-.02, .16)), H.one(X, 'neck'), .45 * ss(1.485, 1.535, X[:, 2]); return A * (1 - k)[:, None] + B * k[:, None]
    return [sheet(g, CL, p, closed=True, disp=f, w=w, crease=85, out=lambda P: np.stack([rad[0] * s(a), .010 - (rad[1] + .010 * fr(a)) * c(a), hg], -1)[None].repeat(m, 0), isl=isl, dens=.8)]
def w_tail(X): return H.ladder(X, -X[:, 2], ['chest', 'scarf1', 'scarf2', 'scarf3'], [-1.435, -1.27, -1.08], [.03, .06, .06])
def tail(p, path, wd, rows=12, cols=8, seed=2, isl='tail', th=.005, torn=.06, w=w_tail):
    r = np.random.default_rng(seed); q = spline(path, rows); t = np.linspace(0, 1, rows)[:, None]; k = np.linspace(-1, 1, cols)[None]; wv = wd * np.interp(t, [0, .12, .5, 1], [.55, .8, 1, 1.12]); x = q[:, 0:1] + wv * k * (1 - .06 * np.cos(k * 5)); y = q[:, 1:2] + .013 * np.sin(k * 4.4 + seed + t * 3.2) * (.5 + .7 * t) + .007 * np.sin(k * 9 + t * 5) * (1 - .3 * t); z = q[:, 2:3] + .02 * k * np.sin(seed); P = np.stack([x, y, np.broadcast_to(z, x.shape)], -1); P[-1, :, 2] += H.jag(cols, r, torn, .3); P[-2, :, 2] += .35 * (P[-1, :, 2] - z[-1]); return [sheet(P, CL, p, th=th, hem=1, w=w, out=lambda Q: Q - V(0, .1, 0), isl=isl, dens=.85)]


def mantle(p, reach=.17, zf=1.26, zb=1.24, yf=.150, yb=.160, off=.030, n=40, m=12, amp=1., mat=CL, isl='shawl', th=0, a0=0, a1=360, w=None, top=1.498, seed=5, tint=1., pw=3., folds=9):
    """short cape that really lies over the shoulders and the upper arms; reach: metres down the arm"""
    full = a1 - a0 >= 360; a = np.radians(np.linspace(a0, a1, n + 1)[:-1] if full else np.linspace(a0, a1, n)); s, c = np.sin(a), np.cos(a); w = w or H.w_arm; e = SHO + H.D * reach + H.OUT * .06; k = np.abs(s) ** pw; fr = np.maximum(c, 0)
    zc = np.where(c > 0, zf, zb); rim = np.stack([np.sign(s) * (np.abs(s) * .20 * (1 - k) + e[0] * k), .012 - np.sign(c) * np.abs(c) ** .8 * np.where(c > 0, yf, yb), zc * (1 - k) + e[2] * k], 1); tp = np.stack([.078 * s, .014 - .090 * c, top - .028 * fr ** 2 - .022 * np.abs(s) ** 2], 1); t = np.linspace(0, 1, m); g = tp + (rim - tp) * t[:, None, None]; g[..., 2] += (.035 * np.sin(t * math.pi))[:, None] * (.4 + .6 * np.abs(s)); g = project(BODY, g, off + .010 * np.sin(t * math.pi)[:, None], 7); g = H.smooth_grid(g, 5, full); g = project(BODY, g, np.maximum(BODY(g.reshape(-1, 3).astype(np.float32)).reshape(g.shape[:2]), off * .8), 3)
    f = amp * (H.folds((a / TAU + .06 * t[:, None]) % 1, folds, seed, 1.6) * .008 * t[:, None] ** .7 + .003 * np.sin(a * 5 + t[:, None] * 9)); return sheet(g, mat, p, closed=full, disp=f, w=w, crease=80, isl=isl, dens=.8, th=th, hem=1 if th else None, tint=tint, out=lambda P: np.stack([P[..., 0] * .55, P[..., 1] * 0, np.minimum(P[..., 2] - .08, 1.40)], -1)), g
SHO = H.SH
def kind_brows(base, face, col, pts=((.010, 1.6655), (.030, 1.6735), (.052, 1.6680)), th=.0026, smile=0., lips=None, lip=.8):
    """replaces the stern brows of skin_paint by softer ones, warps the mouth paint with the smile, optional rouge"""
    c_ = rgb(col); A = np.polyfit([p[0] for p in pts], [p[1] for p in pts], 2)
    def f(P, N, st):
        Q = unsmile(P, smile); c = base(Q, N, st); x, y, z = Q.T; ax = np.abs(x); t = np.clip((ax - pts[0][0]) / (pts[-1][0] - pts[0][0]), 0, 1); h = th * (.55 + .45 * ss(0, .2, t)) * (1 - ss(.45, 1.05, t)) + .0003; m = ss(.0011, -.0006, np.abs(z - np.polyval(A, ax) + .0005 * noise(np.stack([ax * 700, z * 90, z * 0], 1), 1, 7)) - h) * (ax > pts[0][0]) * (ax < pts[-1][0]) * (y < -.03); c = mix(c, c_[None], m * .85)
        if lips is not None: zc = 1.5793 + .0014 * (ax / .024) ** 2; k = np.clip(1 - (ax / .0225) ** 2, 0, 1); hi = zc + .0060 * k ** .6 * (1 - .2 * bump(ax, 0, .003)); lo = zc - .0074 * k ** .7; m = ss(-.0004, .0010, np.minimum(hi - z, z - lo)) * (y < -.05) * (ax < .0230); c = mix(c, rgb(lips)[None] * np.where(z > zc, .85, 1.05)[:, None], m * lip); c = mix(c, rgb('5a1c1e')[None], ss(.0009, .0002, np.abs(z - zc)) * (ax < .0225) * (y < -.05) * .8)
        return np.clip(c, 0, 1)
    return f
def unsmile(P, k): P = np.array(P); ax = np.abs(P[:, 0]); P[:, 2] = P[:, 2] - k * .0042 * ss(.006, .026, ax) * bump(P[:, 2], 1.583, .013) * (P[:, 1] < -.035); return P
class Kind(H.Face):
    """head with a slight smile"""
    def __init__(s, smile=.7, **k): super().__init__(**k); s.smile = smile
    def __call__(s, P): return H.Face.__call__(s, unsmile(P, s.smile))


# ---------------------------------------------------------------- arms
def forearm_wraps(base='b5a37f', dark='7a6a4d', sides='LR', s0=.315, s1=.548, N_=20, n=12, grow=0.):
    pitch = .028; k = BODY.a; prof = curve([(.31, .0455), (.35, .0480), (.40, .0440), (.46, .0360), (.52, .0290), (.545, .0290)]); fn = lambda s, a: .0032 * (1 - (((s - .31) + .008 * np.sin(a)) / pitch) % 1) + .0008 * np.sin(np.floor((s - .31) / pitch) * 5 + a); return [H.arm_tube([(s, prof(s)[0] * k + .002 + grow) for s in np.linspace(s0, s1, N_)], n, CL, wraps(pitch, base=base, dark=dark), s, fn=fn, isl='bandage', dens=.8) for s in sides]
def pauldron(col='1c1b1f', gold='a98238', lace='7c2320', K=5, R=.079, sides='LR', n=13):
    """sode: overlapping curved plates on the shoulder"""
    out = []; al = np.radians(np.linspace(-98, 98, n)); w = lambda X: H.w_arm(X, True, shoulder=(-.10, .03)); R = R + (BODY.a - 1) * .055
    for i in range(K):
        s0 = .018 + i * .0365; s1 = s0 + .0490; R0 = R + .0012 * i; rows = []
        for t, dr in ((0, -.0030), (.12, .0008), (.5, .0050), (.88, .0075), (1, .0090)): c = H._arm_c(s0 + (s1 - s0) * t); rows.append(c + (H.OUT[None] * np.cos(al)[:, None] + H.FRONT[None] * np.sin(al)[:, None]) * (R0 + dr) + H.D[None] * (.010 * (np.cos(al) * .5 + .2))[:, None])
        out.append(sheet(np.array(rows), CL, lacquer(col, gold, lace, seed=i), w=w, out=lambda P: np.array([H._arm_c(s0 + (s1 - s0) * .5)]), isl=f'sode{i % 2}', crease=38, dens=.9))
    return out + [q.mirror() for q in out]


def fur_locks(points, normals, dirs, L, w, paint, wf, seed=0, isl='lock', n=4, mat='fur_fig', jit=.4):
    """tufts: closed spikes from points along dirs, lifted along normals"""
    r = np.random.default_rng(seed); out = []
    for p, nn, d in zip(points, normals, dirs):
        k = L * r.uniform(.7, 1.25); j = r.uniform(-jit, jit, 3); d1 = unit(d + nn * .8 + j * .6); d2 = unit(d * 1.3 + nn * .05 + j + V(0, 0, -.25)); out.append(spike([p - nn * .008, p + d1 * k * .42, p + d1 * k * .55 + d2 * k * .52], w * r.uniform(.8, 1.2), paint, n, w * .5, wf, root=.6, nrm=nn, mat=mat, isl=isl, occ=False, p=1.7))
    return out


# ---------------------------------------------------------------- weapon: local glTF axes (x side, y along the blade, z edge)
_off = [0.]
bend = lambda y: -.026 * np.maximum(y + _off[0] - .05, 0) ** 2 / .6
def g2b(P): return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)
def loft(rows, mat, paint=(1, 1, 1), xf=g2b, **kw): return sheet(xf(np.array([[(x, y, z + bend(y)) for x, z in s] for y, s in rows])), mat, paint, closed=True, **kw)
def oval(a, b, n, ph=0.): t = np.arange(n) / n * TAU + ph; return [(a * math.sin(q), b * math.cos(q)) for q in t]
def katana(wrap='2a1f1a', skin='b9ac90', fit='metal_dark', fit_tint=.9, guard='round', k_=1., worn=.0):
    out = []; ys = np.r_[np.linspace(.118, .775, 12), .797, .815, .826, .830]; rows = []; tint = []; ink = rgb(wrap)
    for y in ys:
        k = (1 - .20 * (y - .11) / .72) * k_; e = np.clip((y - .785) / .045, 0, 1); top = .0145 * k; bot = -.0145 * k; edge = top - (top - bot) * e ** 1.9 * .96; th = .0034 * k * (1 - .75 * e); hm = edge - (.0085 + .0012 * math.sin(y * 95) + .0007 * math.sin(y * 211)) * (1 - e * .7) * k; sh = max(bot + .0085 * k * (1 - .6 * e), bot + .0004); hm = max(hm, sh + .0003); rows.append((y, [(0, edge), (th * .55, hm), (th, sh), (th * .7, bot), (-th * .7, bot), (-th, sh), (-th * .55, hm)])); tint += [q * (1 - worn * (.5 + .5 * math.sin(y * 61 + i))) for i, q in enumerate([1., .93, .50, .42, .42, .50, .93])]
    b = loft(rows, ST, crease=9, caps=(False, True), tint=1.); b.tint = np.r_[tint, .8][:len(b.P)] if len(b.P) == len(tint) + 1 else .8; out.append(b)
    out.append(loft([(y, [(x * k, z * k) for x, z in ((0, .0155), (.0036, .008), (.0043, -.007), (.0032, -.0150), (-.0032, -.0150), (-.0043, -.007), (-.0036, .008))]) for y, k in ((.112, 1.03), (.132, .98), (.1325, .85))], 'metal_gold', caps=(False, True), crease=30, tint=.7))
    N = 16; q4 = 4 if guard == 'round' else 2; am = .05 if guard == 'round' else .10; wav = lambda r: [(x * (1 + am * math.cos(q4 * i / N * TAU)), z * (1 + am * math.cos(q4 * i / N * TAU))) for i, (x, z) in enumerate(oval(r, r * 1.05, N))]; out.append(loft([(.1045, wav(.012)), (.1035, wav(.034)), (.1045, wav(.0385)), (.1095, wav(.0385)), (.1105, wav(.034)), (.1105, wav(.012))], 'metal_dark', crease=40, tint=.95))
    out.append(loft([(.084, oval(.0135, .0180, 10)), (.0855, oval(.0145, .0190, 10)), (.1020, oval(.0145, .0190, 10)), (.1035, oval(.0130, .0175, 10))], fit, crease=40, tint=fit_tint)); out.append(loft([(-.152, oval(.006, .010, 10)), (-.1500, oval(.0125, .0170, 10)), (-.142, oval(.0145, .0190, 10)), (-.132, oval(.0135, .0180, 10))], fit, caps=(True, False), crease=40, tint=fit_tint)); sk = rgb(skin)
    def grip(P, N, st): y = P[:, 2]; a = np.arctan2(P[:, 0], -P[:, 1]); s = np.abs((y / .026) % 1 - .5) * 2; c = np.abs(np.abs(a) / (math.pi / 2) - 1); hole = ss(.62, .50, s + c); w = ink[None] * (1.35 + .5 * np.sin((s - c) * 26))[:, None]; q = mix(w, sk[None] * (1 + .15 * noise(P, 900, 3))[:, None], hole); return np.clip(mix(q, ink[None] * .6, bump(s + c, .60, .06) * .8), 0, 1)
    out.append(loft([(y, oval(.0122 + .0008 * math.cos(y / .026 * TAU), .0168 + .0008 * math.cos(y / .026 * TAU) - .0014 * bump(y, -.02, .06), 10)) for y in np.linspace(-.134, .086, 14)], CL, grip, crease=80, isl='grip', dens=2.0)); return out
def saya(col='1b1614', cord='4b3c2c', fit='metal_dark', fit_tint=.9):
    M = np.array(ARM.data.bones['saya'].matrix_local); xf = lambda P: P @ M[:3, :3].T + M[:3, 3]; w = lambda X: H.one(X, 'saya'); _off[0] = .115; c_ = rgb(col); lac = lambda P, N, st: np.clip(mix(c_[None] * (1 + .25 * fbm(P, 30, 2))[:, None] + .05 * np.clip(N[:, 2:3], 0, 1), c_[None] * 2.2 + .03, .6 * ss(.35, .6, noise(P, 70, 5))), 0, 1); k = lambda y: 1 - .10 * y / .74; out = []; cd = cloth(cord, weave=.15)
    out.append(loft([(y, oval(.0135 * k(y), .0215 * k(y), 10)) for y in np.linspace(.012, .715, 9)], CL, lac, xf, w=w, isl='saya', dens=.7)); out.append(loft([(-.001, oval(.005, .012, 10)), (.000, oval(.0150, .0230, 10)), (.014, oval(.0155, .0235, 10)), (.016, oval(.0138, .0218, 10))], fit, xf=xf, w=w, crease=40, tint=fit_tint)); out.append(loft([(.700, oval(.0135, .0205, 10)), (.702, oval(.0142, .0212, 10)), (.736, oval(.0132, .0200, 10)), (.744, oval(.009, .014, 10))], fit, xf=xf, w=w, caps=(False, True), crease=40, tint=fit_tint))
    for i in range(3): y = .085 + i * .0085; out.append(loft([(y - .0036, oval(.0135, .0212, 8)), (y - .002, oval(.0170, .0250, 8)), (y + .002, oval(.0170, .0250, 8)), (y + .0036, oval(.0135, .0212, 8))], CL, cd, xf, w=w, isl='sageo'))
    _off[0] = 0.; return out


def kasa(n=32, cord='3a3550', tint=V(.88, .77, .60)):
    """wide straw hat (node 'hat')"""
    a = np.arange(n) / n * TAU; r = np.random.default_rng(4); c = V(0, .034, 0); prof = curve([(0, 1.925), (.02, 1.916), (.06, 1.888), (.14, 1.838), (.23, 1.788), (.31, 1.744), (.355, 1.716)]); rad = np.array([.012, .035, .060, .061, .11, .16, .161, .21, .26, .261, .31, .345, .356]); st = np.array([0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0]); rows = []; T = []
    for i, (q, s) in enumerate(zip(rad, st)): e = r.uniform(-.006, .008, n) * (i >= len(rad) - 1); rr = q + e; z = prof(q)[0] + .004 * s - .0015 * (np.arange(n) % 2) * (q > .03) + .004 * np.sin(a * 2 + 1) * q / .35; rows.append(np.stack([c[0] + rr * np.sin(a), c[1] - rr * np.cos(a), np.broadcast_to(z, a.shape)], 1)); T.append((.80 + .14 * (np.arange(n) % 2) + r.uniform(-.06, .06, n)) * (1 - .25 * (s == 0) * (i in (2, 5, 8))))
    w = lambda X: H.one(X, 'head'); p = sheet(np.array(rows), 'straw', closed=True, caps=(True, False), out=lambda P: P - V(0, 0, .3), w=w, th=.007, hem=1); X = p.P; k = np.linalg.norm(X[:, :2] - c[:2], axis=1); ang = np.arctan2(X[:, 0], -(X[:, 1] - c[1])); i = np.argmin(np.abs(k[:, None] - rad[None]), 1); j = np.round(ang / TAU * n).astype(int) % n; p.tint = np.array(T)[i, j][:, None] * tint
    u = ang[p.T]; u = np.where((u.max(1) - u.min(1))[:, None] > math.pi, np.where(u < 0, u + TAU, u), u); p.ST = np.stack([k[p.T], u * .30], -1); out = [p]; q = np.stack([.357 * np.sin(a), .034 - .357 * np.cos(a), np.full(n, prof(.356)[0] - .004) + .004 * np.sin(a * 2 + 1)], 1); q = np.vstack([q, q[:1]]); out.append(tube(np.c_[q, np.full(len(q), .0048)], 4, 'straw', w=w, tint=tint * .75)); q = np.array([(0, .034, 1.905, .020), (0, .034, 1.918, .018), (0, .034, 1.934, .011), (0, .034, 1.944, .003)]); out.append(tube(q, 8, 'straw', up=(0, 1, 0), w=w, caps=(False, True), tint=tint * .75))
    # a little settled snow on the crown and one side
    sn = []; b = np.arange(16) / 16 * TAU
    for q, h in ((.004, .009), (.035, .011), (.07, .010), (.095, .005), (.112, -.003)): rr = q * (1 + .30 * np.sin(b * 2 + 1) + .16 * np.sin(b * 3)); sn.append(np.stack([.02 + rr * np.sin(b), .05 - rr * np.cos(b), 1.0 * b * 0], 1)); d = np.linalg.norm(sn[-1][:, :2] - c[:2], axis=1); sn[-1][:, 2] = [prof(x)[0] + h for x in d]
    out.append(sheet(np.array(sn), 'snow_cap', closed=True, caps=(True, False), out=lambda P: P - V(0, 0, .3), w=w)); cd = cloth(cord)
    for s in (1, -1): out.append(tube(np.c_[spline([(s * .088, -.005, 1.752), (s * .089, -.018, 1.68), (s * .076, -.030, 1.590), (s * .035, -.054, 1.535), (0, -.068, 1.522)], 8), np.full(8, .003)], 4, CL, cd, up=(0, 1, 0), w=w, isl='chin'))
    return out
