"""plants.glb: clipped azaleas under snow, bare and berry shrubs, winter grass, susuki, reeds, flowers, ferns. Three LODs each, attribute _WIND.
  Blender -b --factory-startup -P blender/plants.py -- [tex] [out=/tmp/x.glb]        tex: redraws the atlas (needed after any change of a near model)
Near models are thin coloured geometry (crisp with MSAA); their front views become the far cards. Blender space while modelling: z up, front = -y."""
import bpy, os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import trees_tex as T, trees_core as K, plants_tex as X
A = np.array; hx = X.hx; lerp = T.lerp; sstep = T.sstep; unit = K.unit; pol = K.pol; UP = A([0, 0, 1.]); TAU = 2 * math.pi; GA = 2.399963
WHITE = X.uv('white', .5, .5); SN = A([1., 1, 1])
def mix(cs, rng): c = hx(cs[rng.integers(len(cs))]); return c * rng.uniform(.82, 1.15)
def ramp(stops, t): t = np.asarray(t, float); return np.stack([np.interp(t, np.linspace(0, 1, len(stops)), [s[i] for s in stops]) for i in range(3)], -1)

# ---------------------------------------------------------------- pieces
def arc(p, az, e0, e1, L, n, pw=1., wob=0.):
    """axis leaving p at elevation e0 and ending at e1"""
    P = [A(p, float)]
    for i in range(n): t = (i + .5) / n; P.append(P[-1] + pol(az + wob * math.sin(t * 3) * t, lerp(e0, e1, t ** pw)) * L / n)
    return A(P)
def ribbon(b, P, w, cols, wind, side=None, prof=None, up=.28, twist=0.):
    """flat blade along P ending in a point; its front side looks outwards"""
    n = len(P); t = np.linspace(0, 1, n); T_ = unit(np.gradient(P, axis=0)); S = unit(np.cross(T_, UP + 1e-3)) if side is None else np.broadcast_to(unit(A(side, float)), P.shape); nn = unit(np.cross(S, T_))
    if twist: a = twist * t[:, None]; S = S * np.cos(a) + nn * np.sin(a); nn = unit(np.cross(S, T_))
    hw = w * (prof(t) if prof else np.minimum(1, .75 + t) * (1 - t ** 2.2)); V = np.vstack([P[:-1] - S[:-1] * hw[:-1, None], P[:-1] + S[:-1] * hw[:-1, None], P[-1:]]); m = n - 1; F = [f for i in range(m - 1) for f in ((i, m + i, m + i + 1), (i, m + i + 1, i + 1))] + [(m - 1, 2 * m - 1, 2 * m)]
    h = nn * A([1, 1, 0]); out = P[-1] - P[0]; out = out * A([1, 1, 0]); h = h if (h @ out).mean() >= 0 else -h; Nn = unit(h + unit(out + 1e-6) * .35) * math.sqrt(1 - up * up) + UP * up; F = A(F); f = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])
    if f @ Nn[0] < 0: F = F[:, ::-1]
    c = ramp(cols, t); wd = wind(t); j = lambda a: np.concatenate([a[:-1], a[:-1], a[-1:]]); b.add(V, F, np.tile(WHITE, (len(V), 1)), j(Nn), j(c), j(wd))
def stick(b, P, r0, r1, cols, wind, k=3):
    P = A(P, float); n = len(P); t = np.linspace(0, 1, n); _, nn, bb, _ = K.frames(P); th = np.arange(k) / k * TAU; D = nn[:, None] * np.cos(th)[None, :, None] + bb[:, None] * np.sin(th)[None, :, None]; V = (P[:, None] + D * lerp(r0, r1, t)[:, None, None]).reshape(-1, 3)
    F = [f for i in range(n - 1) for j in range(k) for f in ((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k), (i * k + j, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))]; b.add(V, F, np.tile(WHITE, (len(V), 1)), unit(D.reshape(-1, 3) * A([1, 1, .6])), np.repeat(ramp(cols, t), k, 0), np.repeat(wind(t), k))
def lance(b, p, d, up, L, w, col, wd, fold=.25, droop=.25, mid=1.25, quick=False):
    """leaflet: six triangles folded along the midrib"""
    d = unit(A(d, float)); s = unit(np.cross(d, up)); n = unit(np.cross(s, d)); q = [A(p), p + d * L * .42 - n * droop * L * .10, p + d * L * .76 - n * droop * L * .30, p + d * L - n * droop * L * .55]
    if quick:
        m = p + d * L * .5 - n * droop * L * .12; V = A([q[0], m - s * w + n * w * fold, m, m + s * w + n * w * fold, q[3]]); F = A([(0, 2, 1), (0, 3, 2), (1, 2, 4), (2, 3, 4)]); N = unit(n * .42 + unit(d * A([1, 1, 0]) + 1e-6) * .55 + s * A([0, -.4, 0, .4, 0])[:, None]); F = F if np.cross(V[2] - V[0], V[1] - V[0]) @ n > 0 else F[:, ::-1]; b.add(V, F, np.tile(WHITE, (5, 1)), N, np.outer(A([.70, .95, mid, 1.04, 1.12]), col), wd); return
    V = A([q[0], q[1] - s * w + n * w * fold, q[1], q[1] + s * w + n * w * fold, q[2] - s * w * .62 + n * w * fold * .6, q[2], q[2] + s * w * .62 + n * w * fold * .6, q[3]]); F = A([(0, 2, 1), (0, 3, 2), (1, 2, 5), (1, 5, 4), (2, 3, 6), (2, 6, 5), (4, 5, 7), (5, 6, 7)]); N = unit(n * .42 + unit(d * A([1, 1, 0]) + 1e-6) * .55 + s * A([0, -.35, 0, .35, -.35, 0, .35, 0])[:, None])
    if np.cross(V[2] - V[0], V[1] - V[0]) @ n < 0: F = F[:, ::-1]
    c = np.outer(A([.72, .95, mid, 1.02, 1.05, mid, 1.1, 1.12]), col); b.add(V, F, np.tile(WHITE, (8, 1)), N, c, wd)
OCT = A([(1., 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]); OF = A([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
ICO = T.ico(1)
def berry(b, p, r, col, wd, hi=False):
    V, F = ICO if hi else (OCT, OF); V = A(V); c = np.outer(.62 + .38 * V[:, 2], col) + np.outer(np.clip(V[:, 2] * .8 - V[:, 1] * .5 - .55, 0, 1), A([.5, .25, .2])); b.add(V * r + p, F, np.tile(WHITE, (len(V), 1)), V * A([1, 1, .55]), c, wd)
SV, SF = T.ico(1); SV = A(SV); SF = A(SF)
SV2, SF2 = T.ico(2); SV2 = A(SV2); SF2 = A(SF2)
def clump(sn, p, rx, ry, rz, rng, wd, hi=False, yaw=0.):
    """lump of snow, flat below"""
    V, F = (SV2, SF2) if hi else (SV, SF); k = rng.uniform(0, 9, 2); d = 1 + .14 * np.sin(V @ A([2.6, 1.4, 1.9]) + k[0]) + .10 * np.sin(V @ A([-2.2, 3.7, 2.8]) + k[1]); W = V * d[:, None] * A([rx, ry, rz]); W[:, 2] = np.where(W[:, 2] < 0, W[:, 2] * .45, W[:, 2]); c, s = math.cos(yaw), math.sin(yaw); R = A([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); W = W @ R.T; N = unit((V / A([rx, ry, rz])) @ R.T); W = W + p; sn.add(W, F, W[:, :2] / 4 + W[:, 2:] * .1, N, K.SNOWC(N), wd)
def mound(sn, r, h, rng, n=9, c=(0, 0)):
    """low drift the plant grows out of"""
    n = max(n, 7) * 2 if n > 8 else n; h = h * .8; th = np.arange(n) / n * TAU; k = 1 + .16 * np.cos(2 * th + rng.uniform(0, 6)) + .12 * np.cos(3 * th + rng.uniform(0, 6)) + .08 * np.cos(5 * th + r * 40); R = [(1., -.06), (.74, h * .22), (.36, h * .62)]; V = np.vstack([np.stack([np.cos(th) * r * a * k, np.sin(th) * r * a * k, np.full(n, z)], -1) for a, z in R] + [[[0, 0, h * .7]]]) + A([*c, 0])
    F = [f for i in range(2) for j in range(n) for f in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [(2 * n + j, 2 * n + (j + 1) % n, 3 * n) for j in range(n)]; N = K.vnormals(V, A(F)); sn.add(V, F, V[:, :2] / 4, unit(N + UP * .4), np.tile(SN, (len(V), 1)), 0.)
def card(b, cell, c, d, L, W, out, rows=2, bend=.25, tint=SN, w0=.2, w1=.6, ymax=.45, flip=False, both=False, v0=0., v1=1., ymin=.05, dark=.72):
    """picture standing on c, growing along d; front side towards `out`"""
    d = unit(A(d, float)); out = unit(A(out, float)); s = unit(np.cross(d, out)); n = unit(np.cross(s, d)); n = n if n @ out > 0 else -n; t = np.linspace(0, 1, rows + 1); ax = A(c) + d * (t * L)[:, None] - n * (bend * L * t ** 2)[:, None]; V = np.vstack([ax - s * W / 2, ax + s * W / 2]); m = rows + 1; F = A([f for i in range(rows) for f in ((i, m + i, m + i + 1), (i, m + i + 1, i + 1))]); u = np.repeat([1., 0] if flip else [0., 1], m); uv = X.uv(cell, u, np.tile(lerp(v0, v1, t), 2))
    h = n * A([1, 1, 0]) + d * A([1, 1, 0]) * .3 + np.concatenate([-s[None].repeat(m, 0), s[None].repeat(m, 0)]) * .30; y = np.clip(n[2] * .5 + .18, ymin, ymax); Nn = unit(h) * math.sqrt(1 - y * y) + UP * y
    if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ n < 0: F = F[:, ::-1]
    col = np.tile(A(tint) * lerp(dark, 1., t)[:, None], (2, 1)); wd = np.tile(lerp(w0, w1, t), 2); b.add(V + n * (.006 if both else 0), F, uv, Nn, col, wd)
    if both: Nb = unit(-h + 0) * math.sqrt(1 - y * y) + UP * y; b.add(V - n * .006, F[:, ::-1], uv, Nb, col, wd)

# ---------------------------------------------------------------- clipped azalea
def full(D): D = np.array(D, float); z = D[..., 2:]; q = np.linalg.norm(D[..., :2], axis=-1, keepdims=True) + 1e-9; D[..., :2] *= np.where(z < 0, (1 - .16 * z * z) / q, 1.); return D          # the skirt stays wide down to the ground
def bush(lobes, lod, seed):
    """lobes: [(x, y, rx, ry, height)]: smooth domes that merge"""
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf(); cen = [A([x, y, h * .34]) for x, y, rx, ry, h in lobes]; rad = [A([rx, ry, h * .66]) for x, y, rx, ry, h in lobes]
    def inside(p, k=.93): return [i for i in range(len(lobes)) if np.linalg.norm((p - cen[i]) / rad[i]) < k]
    nu, nv = ((12, 6), (10, 4), (7, 3))[lod]                                                # dark leafy inside
    for i, (c, r) in enumerate(zip(cen, rad)):
        th = np.linspace(0, TAU, nu + 1); ph = np.linspace(-.85, 1.45, nv + 1); D = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.repeat(np.sin(ph)[:, None], nu + 1, 1)], -1).reshape(-1, 3); k = .90 if lod < 2 else .97; V = c + full(D) * r * (k + .05 * np.sin(D @ A([5, 3, 4.]) + seed))[:, None]; V[:, 2] = np.maximum(V[:, 2], -.15); u = np.tile(np.abs((np.arange(nu + 1) * (.5 if lod else .5)) % 2 - 1), nv + 1); v = np.repeat(np.linspace(0, 1, nv + 1), nu + 1)
        F = [f for a in range(nv) for j in range(nu) for f in ((a * (nu + 1) + j, a * (nu + 1) + j + 1, (a + 1) * (nu + 1) + j + 1), (a * (nu + 1) + j, (a + 1) * (nu + 1) + j + 1, (a + 1) * (nu + 1) + j))]; N = unit(D / r); y = np.clip(N[:, 2], -.3, .42); N = unit(N * A([1, 1, 0]) + 1e-6) * np.sqrt(1 - y * y)[:, None] + UP * y[:, None]; h = np.clip(V[:, 2] / (c[2] + r[2]), 0, 1); g.add(V, F, X.uv('leafy', u * .96 + .02, v * .96 + .02), N, np.outer(lerp(.50, 1.15, h) * (1.25 if lod == 2 else 1), SN), h * .25)
    n = (200, 52, 10)[lod]; size = (.34, .54, .80)[lod]                                    # sprigs, like shingles
    for i, (c, r) in enumerate(zip(cen, rad)):
        m = int(n * (r[0] * r[2]) / sum(q[0] * q[2] for q in rad)); 
        for k in range(m):
            z = lerp(-.42, .93, (k + .5) / m); a = k * GA + rng.uniform(-.2, .2); q = math.sqrt(1 - z * z); D = A([q * math.cos(a), q * math.sin(a), z]); P = c + full(D) * r * rng.uniform(.93, 1.0)
            if [j for j in inside(P) if j != i]: continue
            N = unit(D / r); up_ = unit(UP - N * N[2] + pol(rng.uniform(0, TAU)) * .25); tilt = rng.uniform(.30, .75) if k % 4 else 1.15; d = unit(up_ * math.cos(tilt) + N * math.sin(tilt)); face = unit(N * math.cos(tilt) - up_ * math.sin(tilt) + UP * .15); s = size * rng.uniform(.85, 1.15); hh = np.clip(P[2] / (c[2] + r[2]), 0, 1); lvl = np.clip(hh * 4.2 - .95 + rng.uniform(-.6, .6), 0, 3); cell = f'azalea{int(round(lvl))}'
            card(g, cell, P - d * s * .52, d, s, s, face, 2 if lod < 2 else 1, rng.uniform(.05, .25), A([1, 1, 1]) * lerp(.62, 1.12, sstep(-.05, .65, hh)) * rng.uniform(.88, 1.1), .12 + .25 * hh, .25 + .45 * hh, .40, rng.random() < .5)
    if lod == 2:
        for i, (c, r) in enumerate(zip(cen, rad)): K.dome(sn, c + UP * r[2] * .62, r[0] * .84, r[1] * .84, r[2] * .47, 0, 0, lambda V: np.clip(V[:, 2], 0, 1.5) * .18, 9 if i == 0 else 7, i * 1.3)
        return {'leaf_plants': g, 'snow_cap': sn}
    S = snow_of(tuple(lobes), seed); P, F = S.lod((1250, 330, 78)[lod]); N = K.vnormals(P, F); sn.add(P, F, P[:, :2] / 4 + P[:, 2:] * .1, unit(N + UP * .12), K.SNOWC(N), np.clip(P[:, 2], 0, 1.5) * .18)
    if lod < 2: K.occlude([sn], [g.get(), sn.get()], .30, 14, .55, .55)
    return {'leaf_plants': g, 'snow_cap': sn}
CACHE = {}
def snow_of(lobes, seed):
    """cap that has slipped a little and breaks into cushions at its edge"""
    if (lobes, seed) in CACHE: return CACHE[lobes, seed]
    rng = np.random.default_rng(seed + 50); S = K.Snow(); cen = [A([x, y, h * .34]) for x, y, rx, ry, h in lobes]; rad = [A([rx, ry, h * .66]) for x, y, rx, ry, h in lobes]
    for i, (c, r) in enumerate(zip(cen, rad)):
        m = 46
        for k in range(m):
            z = 1 - (k + .5) / m * .66; a = k * GA + rng.uniform(-.25, .25); q = math.sqrt(1 - z * z); D = A([q * math.cos(a), q * math.sin(a), z]); lim = .60 + .13 * math.sin(a * 3 + seed) + .10 * math.sin(a * 7 + 1)
            if z < lim: continue
            P = c + D * r * 1.0; e = sstep(lim, lim + .22, z); s = lerp(.085, .20, e) * rng.uniform(.85, 1.15) * (r[0] / .8) ** .5; N = unit(D / r); S.lump(P - N * .010, s * 1.08, s, s * lerp(.52, .56, e), a, -math.asin(np.clip(q * .75, 0, .9)))
        for k in range(26):                                                            # single cushions on the flanks
            z = rng.uniform(.20, .72); a = rng.uniform(0, TAU); q = math.sqrt(1 - z * z); D = A([q * math.cos(a), q * math.sin(a), z]); P = c + D * r * 1.03; s = rng.uniform(.045, .10)
            if any(np.linalg.norm((P - cen[j]) / rad[j]) < 1 for j in range(len(lobes)) if j != i): continue
            S.lump(P, s * 1.25, s, s * .6, a + math.pi / 2, 0)
    S.mesh(.032, .020, .022, 6.); CACHE[lobes, seed] = S; return S

# ---------------------------------------------------------------- shrubs
def shrub(lod, seed=11):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf(); brs = []; tips = []; wd = lambda V: np.clip(V[:, 2] / 1.6, 0, 1) ** 1.6 * .5
    for k in range(9):
        a = k * GA; e = rng.uniform(.95, 1.35); L = rng.uniform(.75, 1.02); P = K.path(pol(a) * .05 - UP * .1, a, e, L, 7, rng, rng.uniform(-.25, .1), .13); brs.append(K.Branch(P, .020, .009, 0, tint=hx('a08878') / hx('7a6a5c'))); tips.append((P[-1], P[-1] - P[-3], .52))
        for t, s in ((.45, 1), (.7, -1)): q, d = K.at(P, t); a2 = a + s * rng.uniform(.6, 1.1); P2 = K.path(q, a2, rng.uniform(.6, 1.05), L * rng.uniform(.40, .58), 5, rng, .1, .13); brs.append(K.Branch(P2, .012, .006, 1, parent_r=.013)); tips.append((P2[-1], P2[-1] - P2[-3], .46)); tips.append((P2[2], P2[3] - P2[1] + UP * .1, .40))
        q, d = K.at(P, .80); tips.append((q, d + pol(a + 1.5) * .4, .5))
    b2 = hx('8f7360')
    for br in brs[::(1, 1, 3)[lod]]:
        if lod == 2: continue
        stick(g, K.smooth(br.P, br.R, .16 if lod == 0 else .4)[0], br.R[0], br.R[-1], [b2 * .45, b2 * .8, b2], lambda t, z=br.P[:, 2].max(): t * z * .25, 5 if lod == 0 else 3)
        if lod == 0 and br.level == 0: K.ridge(sn, br, .09, wd, 5, 1.25, .02, .85, .12)
    st = (1, 2, 5)[lod]; big = (1., 1.45, 2.0)[lod]
    for i, (p, d, L) in enumerate(tips[::st]):
        d = unit(unit(A(d)) + UP * .30); out = unit(p * A([1, 1, 0]) + pol(rng.uniform(0, TAU)) * .5); s = L * big * rng.uniform(.9, 1.15); h = np.clip(p[2] / 1.3, 0, 1)
        for j in range(2 if lod < 2 else 1): o = pol(math.atan2(out[1], out[0]) + j * 1.5); card(g, f'twig{(i + j) % 3}', p - d * s * .10, d, s, s, o, 2 if lod == 0 else 1, .06, A([1, 1, 1]) * rng.uniform(.85, 1.1), .2 + .25 * h, .45 + .4 * h, .30, rng.random() < .5)
    mound(sn, .42, .10, rng, (16, 9, 6)[lod]) if lod < 2 else None
    if lod == 0:
        for k in range(12): p, d, L = tips[rng.integers(len(tips))]; r = rng.uniform(.028, .05); clump(sn, p + UP * r * .4, r * 1.3, r, r * .8, rng, .3)
    if lod == 2:
        for k in range(4): card(g, f'twig{k % 3}', pol(k * GA) * .12 - UP * .02, UP + pol(k * GA) * .45, 1.35, 1.35, pol(k * GA + 1.2), 1, .0, SN * .95, 0, .5, .3)
    return {'leaf_plants': g, 'snow_cap': sn}
NAN = ['3f5c3c', '54693f', '6f4a38', '8a3a30', 'a2402f', '4a6147']
def berries(lod, seed=21):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf(); red = hx('c9241c'); wf = lambda z: np.clip(z / 1.35, 0, 1) ** 1.5 * .8
    if lod == 2: far(g, 'berries_a', 3); mound(sn, .40, .08, rng, 6); return {'leaf_plants': g, 'snow_cap': sn}
    n = 8 if lod == 0 else 7
    for k in range(n):
        a = k * GA + .4; o = .06 + .04 * k / n; P = K.path(pol(a) * o - UP * .1, a, rng.uniform(1.10, 1.42), (1.12, .84, 1.0, .68, .90, .76, .62, .8)[k], 7, rng, -.10, .07); stick(g, P if lod == 0 else P[::3], .011, .006, [hx('3a2a24'), hx('6b4a3a'), hx('7d5a45')], lambda t, z=P[-1][2]: wf(t * z), 4 if lod == 0 else 3)
        for i in range(7 if lod == 0 else 4):
            t = lerp(.26, 1., i / (6 if lod == 0 else 3)); p, _ = K.at(P, t); aa = a + i * GA; fr = arc(p, aa, lerp(.35, .9, t), -.45, rng.uniform(.30, .42), 5); w = wf(p[2]); c0 = hx(NAN[rng.integers(6)]); lod == 0 and stick(g, fr[[0, -1]], .0035, .002, [hx('6a3a30')] * 2, lambda t: w + .1 * t, 3)
            for s_, sg in ([(.38, 1), (.38, -1), (.60, 1), (.60, -1), (.82, 1), (.82, -1), (1, 0)] if lod == 0 else [(.55, 1), (.6, -1), (1, 0)]):
                q, d = K.at(fr, s_); sd = unit(np.cross(d, UP)); dd = unit(d * (.75 if sg else 1) + sd * sg * .85 + UP * rng.uniform(-.25, .15)); L = rng.uniform(.105, .145) * (1 if lod == 0 else 1.8); lance(g, q, dd, UP, L, L * .19, c0 * rng.uniform(.8, 1.2), w + .15, droop=rng.uniform(.2, .6), quick=True)
            if rng.random() < (.42 if lod == 0 else .35): q, d = K.at(fr, .62); r = rng.uniform(.045, .07); clump(sn, q + UP * .012, r * 1.35, r * .85, r * .42, rng, w + .1, False, aa)
        if k < 6:                                                                      # hanging panicle
            p = P[-1]; ax = arc(p, a + .5, 1.1, -1.0, .30, 6); w = wf(p[2]); stick(g, ax[::2], .004, .0025, [hx('7a4a38')] * 2, lambda t: w + .15 * t); m = 13 if lod == 0 else 6
            for j in range(m): t = lerp(.35, 1, j / (m - 1)); q, _ = K.at(ax, t); rr = .052 * (1 - .55 * abs(t - .55) * 1.6); berry(g, q + pol(j * GA, rng.uniform(-.6, .5)) * rr, (.0155 if lod == 0 else .025) * rng.uniform(.85, 1.12), red * rng.uniform(.8, 1.15), w + .15, lod == 0)
            clump(sn, ax[3] + UP * .035, .055, .042, .030, rng, w + .12, lod == 0 and k < 2)
    mound(sn, .40, .08, rng, 11 if lod == 0 else 7); return {'leaf_plants': g, 'snow_cap': sn}

# ---------------------------------------------------------------- grasses
def far(g, name, n=3, both=True, tint=SN * 1.3):
    """crossed front views of the near model"""
    hw, h = VIEWS[name]; W = SIZE[name]; r = np.random.default_rng(3)
    for k in range(n): a = k * math.pi / n + .35; o = pol(a); card(g, name, o * r.uniform(-.05, .05), UP, W, W, o, 2, .0, tint, 0., .75, .45, k % 2 == 1, both, ymin=.42, dark=.95)
DRY = ['b59a68', 'a08a60', 'c4ac7a', '8f7c5a', 'b8a684', '9a8468', 'a7a08e']
def grass_a(lod, seed=31):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf()
    if lod == 2: far(g, 'grass_a', 3); return {'leaf_plants': g}
    for k in range(200 if lod == 0 else 84):
        a = rng.uniform(0, TAU); o = .15 * math.sqrt(rng.random()); L = rng.uniform(.30, .64); e0 = rng.uniform(1.05, 1.5); e1 = rng.uniform(-.9, .75) if k % 3 else rng.uniform(.7, 1.3); P = arc(pol(a) * o - UP * .04, a + rng.uniform(-.7, .7), e0, e1, L, 4 if lod == 0 else 2, 1.5); c = mix(DRY, rng); ribbon(g, P, .0050 if lod == 0 else .0085, [c * .42, c * .9, c * 1.15], lambda t: t ** 1.5 * L * 1.4, twist=rng.uniform(-.8, .8))
    mound(sn, .30, .075, rng, 12 if lod == 0 else 8)
    for k in range(5 if lod == 0 else 2): a = k * GA; r = rng.uniform(.030, .055); clump(sn, pol(a) * rng.uniform(.10, .24) + UP * rng.uniform(.09, .20), r * 1.3, r, r * .7, rng, .15)
    return {'leaf_plants': g, 'snow_cap': sn}
def plume(g, p, az, L, rng, w, lod, cols, n=None, spread=1., w0=.0068):
    """silky susuki head: strands leaving a nodding axis"""
    ax = arc(p, az, 1.25, .15, L, 6); n = n or (20 if lod == 0 else 9)
    for j in range(n):
        t = lerp(0, .95, j / (n - 1)); q, d = K.at(ax, t); sd = az + (1 if j % 2 else -1) * rng.uniform(.2, .95) * spread; l = L * lerp(.55, .28, t) * rng.uniform(.85, 1.15); P = arc(q, sd, 1.0 - .5 * t, -.35 - .4 * t, l, 3 if lod == 0 else 2); c = mix(cols, rng); ribbon(g, P, (w0 if lod == 0 else w0 * 2), [c * .72, c, c * 1.18], lambda t_: w + .2 * t_, prof=lambda t_: np.sin(np.clip(t_ * .85 + .15, 0, 1) * math.pi) ** .6 + .05, twist=rng.uniform(-.6, .6))
    stick(g, ax[::3], .003, .0015, [hx('a89068')] * 2, lambda t: w + .1 * t)
SILK = ['f0e6d0', 'e2d3b2', 'f6efe0', 'd9c6a2']
def grass_b(lod, seed=41):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf()
    if lod == 2: far(g, 'grass_b', 3); return {'leaf_plants': g}
    for k in range(120 if lod == 0 else 52):
        a = k * GA + rng.uniform(-.4, .4); o = .14 * math.sqrt(rng.random()); L = rng.uniform(.55, 1.05); e1 = rng.uniform(-1.1, .1) if k % 4 else rng.uniform(.6, 1.2); P = arc(pol(a) * o - UP * .05, a, rng.uniform(1.15, 1.50), e1, L, 5 if lod == 0 else 3, 1.9); c = mix(DRY, rng); ribbon(g, P, .0068 if lod == 0 else .0115, [c * .38, c * .85, c, c * 1.15], lambda t: t ** 1.6 * L * .95, twist=rng.uniform(-.7, .7))
    for k in range(9 if lod == 0 else 7):
        a = k * GA + 1; H = rng.uniform(.62, .86); P = arc(pol(a) * .06 - UP * .05, a, 1.48, 1.12, H, 4); stick(g, P if lod == 0 else P[::4], .0042, .003, [hx('8a7650') * .5, hx('b59a68'), hx('c2a878')], lambda t: t ** 1.6 * .6); plume(g, P[-1], a + rng.uniform(-.5, .5), rng.uniform(.28, .37), rng, .6, lod, SILK, 24 if lod == 0 else 9, 1., .0092)
    mound(sn, .34, .07, rng, 16 if lod == 0 else 8)
    for k in range(4 if lod == 0 else 2): a = k * GA + 2; r = rng.uniform(.035, .06); clump(sn, pol(a) * rng.uniform(.14, .28) + UP * rng.uniform(.12, .28), r * 1.3, r, r * .7, rng, .2)
    return {'leaf_plants': g, 'snow_cap': sn}
REED = ['a48b62', '8d7855', 'b7a17a', '7b694e', '9a917f']
def reeds(lod, seed=51):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf()
    if lod == 2: far(g, 'reeds_a', 3); return {'leaf_plants': g}
    for k in range(30 if lod == 0 else 17):
        a = k * GA; o = .52 * math.sqrt((k + .5) / 30 if lod == 0 else (k + .5) / 17); b = pol(a) * o; H = rng.uniform(1.05, 1.72); la = rng.uniform(0, TAU); e = rng.uniform(1.34, 1.56); P = arc(b - UP * .15, la, e + .05, e - .14, H, 5); c = mix(REED, rng); broken = k % 6 == 4; w = lambda t: (t * H / 1.8) ** 1.7 * .85
        if broken: i = 3; P = np.vstack([P[:i + 1], P[i] + pol(la, -.55) * H * .25, P[i] + pol(la + .1, -.85) * H * .42])
        stick(g, P if lod == 0 else P[[0, 3, -1]], .0075 if lod == 0 else .009, .0042, [c * .40, c * .85, c], w, 3); wt = w(1.)
        for j in range(3 if lod == 0 else 3):
            t = lerp(.28, .80, j / 3) + rng.uniform(-.05, .05); q, _ = K.at(P, t); aa = la + rng.uniform(-1.2, 1.2) + (j % 2) * math.pi; L = rng.uniform(.30, .52); R = arc(q, aa, rng.uniform(.75, 1.25), rng.uniform(-1.35, -.3), L, 4 if lod == 0 else 3, 1.2); c2 = mix(REED, rng); ribbon(g, R, .0105 if lod == 0 else .015, [c2 * .75, c2, c2 * 1.1], lambda s, w0=w(t): w0 + .28 * s, twist=rng.uniform(-1.2, 1.2))
            if lod == 0 and rng.random() < .20: r = rng.uniform(.018, .030); clump(sn, R[2] + UP * .008, r * 1.8, r * .8, r * .7, rng, w(t) + .1, False, aa)
        if not broken and k % 3: plume(g, P[-1], la + rng.uniform(-.6, .6), rng.uniform(.17, .24), rng, wt, lod, ['7d6650', '9a8064', '6b5646', 'ab9478'], 11 if lod == 0 else 6, .7); (lod == 0 and k % 4 == 1) and clump(sn, P[-1] + UP * .10 + pol(la) * .04, .035, .025, .02, rng, wt)
    return {'leaf_plants': g, 'snow_cap': sn}

# ---------------------------------------------------------------- flowers
VIO = ['7a66c8', '9a78d4', '6a62bc', 'b080cc', '8a68c4', '6674c8', 'be8ccc']
def cosmos(g, p, face, r, col, rng, w, lod):
    """eight broad notched petals around a golden heart"""
    f = unit(face); s = unit(np.cross(f, UP)); u = np.cross(s, f); m = 8 if lod == 0 else 5; a0 = rng.uniform(0, TAU); NB = unit(f * A([1, 1, 0]) + 1e-6) * .93 + UP * .30
    for k in range(m):
        a = a0 + k * TAU / m; d = s * math.cos(a) + u * math.sin(a); t = -s * math.sin(a) + u * math.cos(a); hw = r * math.tan(math.pi / m) * 1.12; cup = rng.uniform(.10, .26); c = col * rng.uniform(.88, 1.14); lift = .003 * (k % 2)
        if lod: V = A([p, p + d * r * .7 - t * hw + f * r * cup, p + d * r + f * r * cup, p + d * r * .7 + t * hw + f * r * cup]); F = [(0, 1, 2), (0, 2, 3)]; C = [c * .55, c, c * 1.2, c]
        else: V = A([p + d * r * .1, p + d * r * .50 - t * hw * .78 + f * r * cup * .5, p + d * r * .52 + f * r * cup * .35, p + d * r * .50 + t * hw * .78 + f * r * cup * .5, p + d * r * .90 - t * hw * .72 + f * r * cup, p + d * r * .93 + f * r * cup * .75, p + d * r * .90 + t * hw * .72 + f * r * cup, p + d * r * 1.02 - t * hw * .30 + f * r * cup, p + d * r * 1.02 + t * hw * .30 + f * r * cup]) + f * lift; F = [(0, 2, 1), (0, 3, 2), (1, 2, 5), (1, 5, 4), (2, 3, 6), (2, 6, 5), (4, 5, 7), (5, 6, 8)]; C = [c * .42, c * .92, c * .66, c * .92, c * 1.2, c * .95, c * 1.2, c * 1.28, c * 1.28]
        F = A(F); F = F if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ f > 0 else F[:, ::-1]; g.add(V, F, np.tile(WHITE, (len(V), 1)), NB + (V - p) / r * .30, A(C), w)
    n = 6; th = np.arange(n) / n * TAU; V = np.vstack([p + (s * np.cos(th)[:, None] + u * np.sin(th)[:, None]) * r * .20 + f * r * .08, [p + f * r * .22]]); g.add(V, [(i, (i + 1) % n, n) for i in range(n)], np.tile(WHITE, (n + 1, 1)), np.tile(NB, (n + 1, 1)), np.vstack([np.tile(hx('c77a1e'), (n, 1)), [hx('ffd257')]]), w)
STEM = [hx('2f3a2c'), hx('4c5a3c'), hx('66704a')]
def violet(lod, seed=61):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf()
    if lod == 2: far(g, 'flower_violet_a', 3); return {'leaf_plants': g}
    n = 32 if lod == 0 else 21
    for k in range(n):
        a = k * GA; o = .30 * math.sqrt((k + .5) / n); H = rng.uniform(.34, .66) * (1.05 - .25 * o / .3); P = arc(pol(a) * o - UP * .04, a, 1.5, rng.uniform(1.0, 1.35), H, 4); w = lambda t: (t * H / .7) ** 1.6 * .8; stick(g, P if lod == 0 else P[::2], .0034, .0020, STEM, w)
        small = k % 5 == 3; col = hx(('e2503a', 'd63c5c')[k % 2]) if small else hx(VIO[k % 7]); f = unit(pol(a + rng.uniform(-.9, .9), 0) + UP * rng.uniform(.15, .75)); cosmos(g, P[-1], f, rng.uniform(.026, .032) if small else rng.uniform(.046, .068), col, rng, w(1.), lod)
        if lod == 0:
            for t in (.35, .6):                                                       # thread leaves
                q, _ = K.at(P, t)
                for s in (-1, 1):
                    R = arc(q, a + s * rng.uniform(.8, 1.8), .9, .1, rng.uniform(.08, .15), 2); ribbon(g, R, .0030, [STEM[1], STEM[2] * 1.1], lambda x, w0=w(t): w0 + .1 * x)
            if k % 3 == 0: q, _ = K.at(P, .7); R = arc(q, a + 2.2, 1.2, .9, .12, 2); stick(g, R[[0, -1]], .0022, .0016, STEM[1:], lambda x: w(.8) + 0 * x); berry(g, R[-1], .012, hx('5a4690'), w(.9))
    for k in range(80 if lod == 0 else 40): a = rng.uniform(0, TAU); L = rng.uniform(.14, .34); c = mix(['4f5a40', '6b6a48', '8a7c58', '3f4c3a'], rng); ribbon(g, arc(pol(a) * .32 * math.sqrt(rng.random()) - UP * .03, rng.uniform(0, TAU), 1.4, rng.uniform(-.3, .9), L, 3 if lod == 0 else 2), .0045 if lod == 0 else .008, [c * .5, c, c * 1.1], lambda t: t ** 1.5 * L)
    for k in range(4 if lod == 0 else 2): a = k * GA + .8; mound(sn, rng.uniform(.10, .17), rng.uniform(.03, .05), rng, 8, pol(a)[:2] * .2)
    return {'leaf_plants': g, 'snow_cap': sn}
def redspike(lod, seed=71):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf()
    if lod == 2: far(g, 'flower_red_a', 3); return {'leaf_plants': g}
    n = 13; dk, md, hi = hx('6e1a1c'), hx('b3261e'), hx('f0532a')
    for k in range(n):
        a = k * GA; o = .26 * math.sqrt((k + .5) / n); H = rng.uniform(.34, .64); P = arc(pol(a) * o - UP * .04, a, 1.52, rng.uniform(1.15, 1.45), H, 4); w = lambda t: (t * H / .75) ** 1.6 * .8; stick(g, P if lod == 0 else P[::4], .0036, .0026, [hx('3a3a30'), hx('6a6650'), hx('7a6a50')], w); L = rng.uniform(.085, .13); d = unit(P[-1] - P[-2]); q0 = P[-1]; rings = 6 if lod == 0 else 3; m = 6 if lod == 0 else 4
        for i in range(rings):
            t = i / (rings - 1); r = .021 * math.sin(math.pi * lerp(.28, .93, t)) * (1 if lod == 0 else 1.3)
            for j in range(m):                                                        # overlapping bracts
                aa = (j + .5 * (i % 2)) / m * TAU + k; s = pol(aa); e = np.cross(d, s); b0 = q0 + d * L * t + s * r * .30; tip = q0 + d * (L * t + L * (.30 if lod == 0 else .5)) + s * r * 1.25; c = lerp(dk, md, t) * rng.uniform(.8, 1.2); hw = r * .72; V = A([b0, (b0 + tip) / 2 - e * hw + s * r * .3, tip, (b0 + tip) / 2 + e * hw + s * r * .3]); F = A([(0, 1, 2), (0, 2, 3)]); F = F if np.cross(V[1] - V[0], V[2] - V[0]) @ s > 0 else F[:, ::-1]; g.add(V, F, np.tile(WHITE, (4, 1)), unit(s * .9 + UP * .3) + (V - b0) * 4, A([c * .5, c, lerp(md, hi, .4 + .6 * t), c]), w(1.) + .05 * t)
        for j in range(4 if lod == 0 else 2): s = pol(j * 1.6 + k); ribbon(g, A([q0 + d * L * .95, q0 + d * L * 1.15 + s * .006, q0 + d * (L * 1.32 + .01) + s * .010]), .0055 if lod == 0 else .009, [md, hi, hx('ff8a4a')], lambda t: w(1.) + .1 * t)
        if lod == 0 and k % 4 == 1: clump(sn, q0 + d * L * .75 + pol(k) * .010, .018, .015, .014, rng, w(1.))
    SG = ['7d8a74', '93a088', '66745f', 'a39c7c']
    for k in range(80 if lod == 0 else 36): a = rng.uniform(0, TAU); L = rng.uniform(.13, .32); c = mix(SG, rng); ribbon(g, arc(pol(a) * .27 * math.sqrt(rng.random()) - UP * .03, a + rng.uniform(-1, 1), 1.45, rng.uniform(.1, 1.1), L, 3 if lod == 0 else 2), .0052 if lod == 0 else .0085, [c * .45, c * .9, c * 1.1], lambda t: t ** 1.5 * L)
    for k in range(4 if lod == 0 else 2): a = k * GA + .3; mound(sn, rng.uniform(.10, .16), rng.uniform(.03, .05), rng, 8, pol(a)[:2] * .19)
    return {'leaf_plants': g, 'snow_cap': sn}
FERN = ['3c5a3a', '4a6a40', '5f7646', '34503a', '74703f']
def fern(lod, seed=81):
    rng = np.random.default_rng(seed); g, sn = K.Buf(), K.Buf()
    if lod == 2: far(g, 'fern_a', 3); return {'leaf_plants': g}
    n = 15 if lod == 0 else 11
    for k in range(n):
        a = k * GA + rng.uniform(-.2, .2); inner = k >= n - 4; L = rng.uniform(.40, .50) if inner else rng.uniform(.62, .80); e0 = rng.uniform(1.35, 1.5) if inner else rng.uniform(1.02, 1.32); P = arc(pol(a) * .03 - UP * .03, a, e0, -.05 if inner else rng.uniform(-.85, -.45), L, 12, 1.5, rng.uniform(-.3, .3)); c0 = mix(FERN, rng); w = lambda t: t ** 1.6 * .55; stick(g, P[::2] if lod == 0 else P[::4], .0052, .0018, [hx('4a3426'), hx('6b5a3a'), c0 * .8], w)
        m = 13 if lod == 0 else 5; HW = .125 * L / .65
        for i in range(m):
            t = lerp(.16, .97, i / (m - 1)); q, d = K.at(P, t); s = unit(np.cross(d, UP)); nn = unit(np.cross(s, d)); l = HW * math.sin(math.pi * min(1, .16 + .92 * (t - .1)) ** .72) * 1.0 + .014; 
            for sg in (-1, 1):
                lance(g, q, s * sg + d * .42 + nn * rng.uniform(.0, .22), nn, l * rng.uniform(.92, 1.08), l * (.155 if lod == 0 else .30) + .003, c0 * lerp(.62, 1.15, t) * rng.uniform(.88, 1.12), w(t) + .06, droop=rng.uniform(.3, .8), mid=1.12, quick=k % 2 or lod > 0)
        if not inner or k % 2:                                                          # snow lying on the arch of the frond
            r0 = int(12 * rng.uniform(.28, .40)); r1 = int(12 * rng.uniform(.72, .92)); Q = P[r0:r1 + 1] + UP * .010; wd = lambda V: np.clip(np.linalg.norm(V[:, :2], axis=1) / .7, 0, 1) ** 1.6 * .55
            br = K.Branch(Q, .034, .022, 0); br.R = (.021 * np.sin(np.linspace(.35, 2.9, len(Q))) + .004) * rng.uniform(.8, 1.15) * (1 + .55 * np.sin(np.arange(len(Q)) * 1.7 + k)); br.pr = 0
            flat_ridge(sn, Q, br.R, wd, 5 if lod == 0 else 3, 1 if lod == 0 else 2)
    mound(sn, .20, .06, rng, 10 if lod == 0 else 7); return {'leaf_plants': g, 'snow_cap': sn}
def flat_ridge(sn, P, R, wind, prof, st):
    P, R = P[::st], R[::st]; n = len(P); t = unit(np.gradient(P, axis=0)); s = unit(np.cross(t, UP)); th = np.linspace(0, math.pi, prof); V = (P[:, None] + s[:, None] * (np.cos(th)[None] * R[:, None])[..., None] + UP * (np.sin(th)[None] * R[:, None] * .75)[..., None]).reshape(-1, 3); F = A([f for i in range(n - 1) for j in range(prof - 1) for f in ((i * prof + j, i * prof + j + 1, (i + 1) * prof + j + 1), (i * prof + j, (i + 1) * prof + j + 1, (i + 1) * prof + j))]); N = K.vnormals(V, F)
    if N[:, 2].mean() < 0: F = F[:, ::-1]; N = -N
    sn.add(V, F, V[:, :2] / 4, unit(N + UP * .2), K.SNOWC(N), wind(V))

# ---------------------------------------------------------------- assembly
MODELS = dict(
    bush_round_a=lambda l: bush([(0, 0, .84, .82, 1.22)], l, 3), bush_round_b=lambda l: bush([(-.38, .06, .82, .80, 1.46), (.62, -.12, .64, .66, 1.08), (.12, .52, .60, .56, 1.0)], l, 5), shrub_bare_a=shrub, berries_a=berries,
    grass_a=grass_a, grass_b=grass_b, reeds_a=reeds, flower_violet_a=violet, flower_red_a=redspike, fern_a=fern)
CARDS = [n for n in MODELS if n in X.CELLS]; VIEWS, SIZE = {}, {}
SNOW1, STRAW1 = A([.90, .945, 1.]), hx('b89a5e') * 1.05
def merge(parts, l, white):
    """far LODs: everything in one material (one draw call), snow and straw as plain colours"""
    main = next(m for m in parts if m.startswith('leaf_')); b = K.Buf()
    for m, q in parts.items():
        if not q.n: continue
        if m.startswith('leaf_') and m != main: return parts
        p, f, uv, N, c, w = q.get(); k = m.startswith('leaf_'); K.Buf.add(b, p, f, uv if k else np.tile(white[main], (len(p), 1)), N, c * (1. if k else SNOW1 if m == 'snow_cap' else STRAW1), w)
    return {main: b}
def main():
    """also: only=<a,b> (a few models, for tests), leaves (repaints the leaves of the garden atlas)"""
    import plants_garden as GD, plants_garden_tex as GX
    av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = dict(a.split('=') for a in av if '=' in a); only = opt['only'].split(',') if 'only' in opt else None; use = lambda d: {n: f for n, f in d.items() if not only or n in only}
    A1, A2 = use(MODELS) if not only else {}, use(GD.MODELS); GD.LOD[0] = 0; near = {n: f(0) for n, f in {**A1, **A2}.items()}; soups, views = {}, {}; white = {'leaf_plants': WHITE, 'leaf_garden': GD.W0}
    for n in ([] if only else CARDS):
        P, F, C, k = [], [], [], 0
        for m, b in near[n].items():
            if not b.n: continue
            p, f, _, N, c, _ = b.get(); P.append(p); F.append(f + k); k += len(p); C.append(np.clip(c, 0, 1) * (T.SNOW if m == 'snow_cap' else 1.))
        P = np.concatenate(P); hw = np.abs(P[:, 0]).max() + .01; h = P[:, 2].max() + .01; VIEWS[n] = hw, h; SIZE[n] = max(2 * hw, h) * .5 / (.5 - .016); F = np.concatenate(F); keep = (P[F][:, :, 2] > -.005).all(1); soups[n] = (P, F[keep], np.concatenate(C), hw, h)
    if soups and ('tex' in av or not os.path.exists(os.path.join(X.OUT, 'leaf_plants.png'))): X.build(soups)
    for n in GD.CARDS:
        if n not in near: continue
        p, f, uv, N, c, w = merge(near[n], 1, white)['leaf_garden'].get(); hw = np.abs(p[:, 0]).max() + .01; h = p[:, 2].max() + .01; GD.VIEWS[n] = hw, h; ny = np.clip(.80 + .28 * N[:, 2] - .10 * N[:, 1], .6, 1.08)[:, None]; keep = (p[f][:, :, 2] > -.004).all(1); views[n] = (p, f[keep], uv, np.clip(c * ny * GD.GAIN.get(n, 1.05), 0, 1), hw, h)
    if views: GX.build(views, 'leaves' in av)
    nodes, sizes = [], []
    for n, fn in {**A1, **A2}.items():
        for l in range(2 if n in GD.TWO else 3):
            GD.LOD[0] = l; parts = near[n] if l == 0 else merge(fn(l), l, white); d = {}; tot = 0
            for m, b in parts.items():
                if not b.n: continue
                P, F, UV, N, C, W = b.get(); ok = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) > 2e-8; F = F[ok]; d[m] = (P, F, UV, unit(N), np.clip(C, 0, 1), np.clip(W, 0, 1)); tot += len(F)
            nodes.append((n + ('' if l == 0 else f'_lod{l}'), d)); lo, hi = [np.concatenate([f(q[0], 0)[None] for q in d.values()]) for f in (np.min, np.max)]; e = hi.max(0) - lo.min(0); sizes.append(f'{nodes[-1][0]} {tot} {e[0]:.2f} {e[2]:.2f} {e[1]:.2f}'); print(f'{nodes[-1][0]:26s} {tot:5d} tris  {e[0]:.2f} x {e[2]:.2f} x {e[1]:.2f}')
        if n in GD.COL: V, F = GD.boxcol(*GD.COL[n]); z = np.zeros((len(V), 3)); nodes.append((n + '_col', {'col': (V, F, z[:, :2], z, z, z[:, 0])}))
    open(os.path.join(HERE, 'plants_tex', 'sizes.txt'), 'w').write('\n'.join(sizes)); imgs = {'leaf_garden': GX.webp()}
    if not only: imgs['leaf_plants'] = X.webp()
    K.write_glb(opt.get('out', os.path.join(os.path.dirname(HERE), 'public', 'models', 'plants.glb')), nodes, imgs)
if __name__ == '__main__': main()
