"""The undergrowth of a Japanese winter for plants.glb: sasa, sazanka, nandina, yatsude, aoki, azalea rows, dwarf pine, moss, ivy, hydrangea, chrysanthemum, fukujuso, narcissus,
cattails, lotus, susuki, bracken, litter, sprouts, potted plants, kadomatsu, komomaki, yukitsuri. Most are clumps of 1.5 to 3 m, so that density comes at a low instance count.
Leaves are cards cut from the painted atlas (plants_garden_tex.py), folded and drooping; stems, berries and blades are geometry. Built by plants.py; Blender space, front = -y."""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trees_tex as T, trees_core as K, plants_garden_tex as X, plants as P
A = np.array; hx = T.hx; lerp = T.lerp; ss = T.sstep; unit = K.unit; pol = K.pol; UP = P.UP; TAU = P.TAU; GA = P.GA; SN = P.SN; arc = P.arc; mix = P.mix
STRAW = A([.86, .80, .86])                                                                 # takes the lemon out of the shared straw
MAT = 'leaf_garden'; W0 = X.uv('white', .5, .5); XY = A([1, 1, 0.])
LOD = [0]                                                                                 # LOD being built, set by plants.py
YMAX = .40                                                                                # the engine dusts what faces the sky with snow: leaves and petals must not turn white
class G(K.Buf):
    """buffer whose plain coloured parts (helpers of plants.py) are sent to the white cell of this atlas"""
    def __init__(s, ym=YMAX): super().__init__(); s.ym = ym
    def add(s, V, F, UV, N, C, W=0.): UV = np.asarray(UV, float); s_ = np.abs(UV - P.WHITE).max() < 1e-6; N = np.array(np.broadcast_to(N, (len(V), 3)), float); y = np.minimum(N[:, 2], s.ym); h = N * XY; h = unit(h + 1e-6 * A([.3, -1, 0])); N = h * np.sqrt(np.clip(1 - y * y, 0, 1))[:, None] + UP * y[:, None]; K.Buf.add(s, V, F, np.tile(W0, (len(V), 1)) if s_ else UV, N, C, W)

# ---------------------------------------------------------------- pieces
def blade(b, cell, p, d, L, W, tint, wd, up=UP, droop=.3, fold=.14, seg=2, dark=.62, soft=.42, v0=0., v1=1., out=None):
    """painted leaf: root p, growing along d, folded along its midrib and bending down. seg 0: 2 triangles, 1: 4, 2: 8"""
    d = unit(A(d, float)); s = np.cross(d, up); s = unit(s) if s @ s > 1e-6 else A([1., 0, 0]); n = unit(np.cross(s, d)); t = A([0, 1.]) if seg == 0 else A([0, .5, 1.]); ax = A(p) + d * (t * L)[:, None] - (n * .5 + UP * .5) * (droop * L * t ** 2)[:, None]; k = len(t); o = d * XY if out is None else A(out) * XY
    cols = (-1, 0, 1) if seg == 2 else (-1, 1); V = np.vstack([ax + s * W * .5 * c + n * fold * W * abs(c) for c in cols]); uv = np.vstack([X.uv(cell, np.full(k, .5 + c * .5), lerp(v0, v1, t)) for c in cols]); F = A([f for j in range(len(cols) - 1) for i in range(k - 1) for f in ((j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1), (j * k + i, (j + 1) * k + i + 1, j * k + i + 1))])
    N = unit(n * soft + unit(o + 1e-6) * .55 + np.repeat(A(cols), k)[:, None] * s * -.30); N = N * np.where(N[:, 2:] < 0, A([1, 1, .3]), 1.); N[:, 2] = np.minimum(N[:, 2], .62); b.add(V, F, uv, unit(N), np.tile(np.outer(lerp(dark, 1.1, t), tint), (len(cols), 1)), wd)
def fan(b, cell, p, n, r, tint, wd, cup=.25, m=8, rot=0., up=.30, dark=.8, rag=0., rng=None):
    """round picture (flower seen from above, lotus leaf) as a shallow cone. cup > 0: the rim comes forward"""
    n = unit(A(n, float)); s = unit(np.cross(n, UP) + A([1e-4, 0, 0])); u = np.cross(s, n); th = np.arange(m) / m * TAU + rot; rr = r * (1 + (rng.uniform(-rag, rag, m) if rag else 0)); V = np.vstack([[p], p + (s * np.cos(th)[:, None] + u * np.sin(th)[:, None]) * np.reshape(rr, (-1, 1)) + n * (r * cup * (1 + (rng.uniform(-1, 1, m) * rag * 3 if rag else np.zeros(m))))[:, None]]); q = 1.0; uv = X.uv(cell, np.concatenate([[.5], .5 + .5 * q * np.cos(th - rot)]), np.concatenate([[.5], .5 + .5 * q * np.sin(th - rot)])); F = A([(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]); N = unit(n * A([1, 1, .4]) + UP * up + (V - p) / r * .35); b.add(V, F, uv, N, np.vstack([[A(tint) * dark], np.tile(A(tint), (m, 1))]), wd)
def pat(sn, p, r, rng, wd, k=.45, n=7):
    """a pat of snow lying on something: rounded and slightly overhanging near the eye (5n triangles), a simple dome further away"""
    if LOD[0] == 0:
        a, b, h = r * rng.uniform(1.0, 1.3), r * rng.uniform(.75, 1.), r * k * 1.05; th = np.arange(n) / n * TAU + rng.uniform(0, 6); q = 1 + .13 * np.cos(2 * th + rng.uniform(0, 6)) + .09 * np.cos(3 * th + rng.uniform(0, 6)); V = np.vstack([np.stack([np.cos(th) * a * f * q, np.sin(th) * b * f * q, np.full(n, z * h)], -1) for f, z in ((.80, -.30), (1., .10), (.70, .74))] + [[[0, 0, h]]]); V[:, 2] += V[:, 0] * rng.uniform(-.12, .12); y = rng.uniform(0, TAU); c, s = math.cos(y), math.sin(y); V = V @ A([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); F = A([f for i in range(2) for j in range(n) for f in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [(2 * n + j, 2 * n + (j + 1) % n, 3 * n) for j in range(n)]); N = K.vnormals(V, F); sn.add(V + A(p), F, (V + A(p))[:, :2] / 4, unit(N + UP * .15), K.SNOWC(N), wd); return
    K.dome(sn, A(p), r * rng.uniform(1.05, 1.35), r * rng.uniform(.75, 1.), r * k, rng.uniform(0, TAU), rng.uniform(-.12, .12), lambda V: np.full(len(V), wd), n, rng.uniform(0, 6))
def drift(sn, r, h, rng, n=14, c=(0, 0), ry=None):
    n = 26 if n > 11 else 12; r *= .62; h *= .6
    """thin ground snow without a visible rim: it leaves the ground at a very low angle"""
    ry = ry or r; th = np.arange(n) / n * TAU; q = rng.uniform(0, 6, 3); k = 1 + .15 * np.cos(2 * th + q[0]) + .13 * np.cos(3 * th + q[1]) + .10 * np.cos(5 * th + q[2]) + .05 * np.cos(8 * th + q[0] * 3); R = [(1.02, -.06), (.78, h * .22), (.52, h * .72), (.24, h * 1.)]; V = np.vstack([np.stack([np.cos(th) * r * a * k, np.sin(th) * ry * a * k, z + h * .25 * np.cos(th * 3 + q[1] + a * 5) * (a < .9)], -1) for a, z in R] + [[[0, 0, h]]]) + A([*c, 0])
    m = len(R); F = [f for i in range(m - 1) for j in range(n) for f in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [((m - 1) * n + j, (m - 1) * n + (j + 1) % n, m * n) for j in range(n)]; N = K.vnormals(V, A(F)); sn.add(V, F, V[:, :2] / 4, unit(N + UP * 1.2), np.tile(SN, (len(V), 1)), 0.)
def dome(b, cell, p, rx, ry, h, tint, wd=0., nu=10, nv=4, yaw=0., bump=.10, seed=0., lo=-.15, rep=.9, dark=.45, up=.35, tile=0.):
    """opaque cushion with a picture laid over it from above"""
    th = np.arange(nu + 1) / nu * TAU; ph = np.linspace(lo, math.pi / 2, nv + 1); D = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.repeat(np.sin(ph)[:, None], nu + 1, 1)], -1).reshape(-1, 3); k = 1 + bump * np.sin(D @ A([3.1, 2.2, 2.7]) + seed) + bump * .6 * np.sin(D @ A([-4.2, 5.1, 1.9]) + seed * 2); V = D * k[:, None] * A([rx, ry, h]); c, s = math.cos(yaw), math.sin(yaw); R = A([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); w = nu + 1
    F = A([f for i in range(nv) for j in range(nu) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); F = F[[(i // (2 * nu) < nv - 1) or i % 2 == 0 for i in range(len(F))]]; rr = (1 - .97 * (ph - lo) / (math.pi / 2 - lo)); uv = X.uv(cell, .5 + .5 * rep * (rr[:, None] * np.cos(th)).ravel(), .5 + .5 * rep * (rr[:, None] * np.sin(th)).ravel()); N = unit(D / A([rx, ry, h])); y = np.clip(N[:, 2], -.2, up + .3); N = unit(N * XY + 1e-6) * np.sqrt(1 - y * y)[:, None] + UP * y[:, None]; t = np.clip(D[:, 2] * 1.4, 0, 1); C = np.outer(lerp(dark, 1.08, t), tint); V, N = V @ R.T + p, N @ R.T
    if tile:                                                                              # every facet shows its own piece of the picture, about `tile` metres across the cell
        rg = np.random.default_rng(int(seed * 7) + 5); Q = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(nv) for j in range(nu)]; ix = A(Q).ravel(); k4 = len(Q); uvq = []
        for q in Q: a_, b_ = np.linalg.norm(V[q[1]] - V[q[0]]) / tile, np.linalg.norm(V[q[3]] - V[q[0]]) / tile; a_, b_ = min(a_, .96), min(b_, .96); u0, v0 = rg.uniform(.02, .98 - a_), rg.uniform(.02, .98 - b_); uvq += [(u0, v0), (u0 + a_, v0), (u0 + a_, v0 + b_), (u0, v0 + b_)]
        uvq = A(uvq); F = A([f for i in range(k4) for f in ((4 * i, 4 * i + 1, 4 * i + 2), (4 * i, 4 * i + 2, 4 * i + 3))]); b.add(V[ix], F, X.uv(cell, uvq[:, 0], uvq[:, 1]), N[ix], C[ix], wd); return
    b.add(V, F, uv, N, C, wd)
def lathe(b, cell, prof, n, tint=SN, rep=2, p=(0, 0, 0), inner=True):
    """turned pot: prof = [(r, z)] outside from the foot to the rim; the painted wall runs around it"""
    R = A(prof, float); th = np.arange(n + 1) / n * TAU; m = len(R); V = np.stack([np.outer(R[:, 0], np.cos(th)), np.outer(R[:, 0], np.sin(th)), np.repeat(R[:, 1:], n + 1, 1)], -1).reshape(-1, 3); w = n + 1; F = A([f for i in range(m - 1) for j in range(n) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); z = (R[:, 1] - R[0, 1]) / (R[-1, 1] - R[0, 1]); u = np.abs((np.arange(n + 1) / n * rep * 2) % 2 - 1); d = np.gradient(R, axis=0); nr = unit(np.stack([d[:, 1], -d[:, 0]], -1)); N = np.stack([np.outer(nr[:, 0], np.cos(th)), np.outer(nr[:, 0], np.sin(th)), np.repeat(nr[:, 1:], n + 1, 1)], -1).reshape(-1, 3)
    b.add(V + A(p), F, X.uv(cell, np.tile(u, m), np.repeat(np.clip(z, .01, .99), n + 1)), N, np.outer(np.repeat(lerp(.62, 1.05, ss(0, .5, z)), n + 1), tint), 0.)
    if inner: rim = R[-1, 0]; ring = [(rim, R[-1, 1]), (rim * .88, R[-1, 1] + .004), (rim * .86, R[-1, 1] - .035)]; S = G(); c = A([.75, .8, .82]) if cell == 'glaze0' else A([.10, .13, .14]); V = np.stack([np.outer([a for a, _ in ring], np.cos(th)), np.outer([a for a, _ in ring], np.sin(th)), np.repeat(A([[z] for _, z in ring]), n + 1, 1)], -1).reshape(-1, 3); F = A([f for i in range(2) for j in range(n) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); b.add(V + A(p), F, np.tile(P.WHITE, (len(V), 1)), np.vstack([np.tile(UP, (2 * w, 1)), np.tile(UP * .5, (w, 1)) - V[2 * w:] * XY]), np.outer(np.repeat([1, 1, .4], w), c), 0.)
def far(g, name, n=3, tint=SN * 1.08, spread=0., both=True):
    """crossed front views, cut to the height of the picture"""
    hw, h = VIEWS[name]; w = 2 * hw; e = .125 - .006; k = min(e / w, e / h); cw, ch = w * k / .125, h * k / .125; r = np.random.default_rng(3)
    for i in range(n):
        a = i * math.pi / n + .35; o = pol(a); s = unit(np.cross(UP, o)); c = o * (r.uniform(-.06, .06) + spread * hw * (i - (n - 1) / 2)); H = h; V = A([c - s * hw, c + s * hw, c - s * hw + UP * H, c + s * hw + UP * H]) - UP * .02; f = 1 if i % 2 else -1; u = .5 + A([-1, 1, -1, 1]) * f * cw * .5; v = .016 + A([0, 0, 1, 1]) * ch
        x0, y0 = (X.CELLS.index(name) % 8) / 8, (X.CELLS.index(name) // 8) / 8; uv = np.stack([x0 + u * .125, y0 + v * .125], -1); F = A([(0, 1, 3), (0, 3, 2)])
        for sg in ((1, -1) if both else (1,)): N = unit(o * sg * .8 + A([-1, 1, -1, 1])[:, None] * s * .35) * math.sqrt(1 - .16) + UP * .40; g.add(V + o * sg * .004, F if sg > 0 else F[:, ::-1], uv, N, np.outer(A([.85, .85, 1, 1]), tint), A([0, 0, .6, .6]))
VIEWS = {}
def out(g, sn, st=None): d = {MAT: g, 'snow_cap': sn}; st and d.update(straw=st); return d
def lodfar(name, n=3, spread=0., k=1.08): g = G(); far(g, name, n, SN * k, spread); return {MAT: g}
sway = lambda H, k=.6: (lambda z: float(np.clip(z / H, 0, 1) ** 1.6 * k))
def disc(rng, r, k, n): a = k * GA + rng.uniform(-.3, .3); return a, r * math.sqrt((k + .5) / n) * rng.uniform(.9, 1.08)

# ---------------------------------------------------------------- broad-leaved evergreens
def sasa(lod, R=1.08, H=(.26, .52), n=88, seed=101, name='grass_sasa_a', LL=.225):
    """kumazasa: fans of broad leaves whose edges die back white in winter"""
    if lod == 2: return lodfar(name, 3, .25)
    rng = np.random.default_rng(seed); g, sn = G(.34), K.Buf(); n = n if lod == 0 else int(n * .62); big = 1. if lod == 0 else 1.32
    for k in range(n):
        a, o = disc(rng, R, k, n); h = rng.uniform(*H) * (1.1 - .35 * o / R); az = a + rng.uniform(-.8, .8); q = arc(pol(a) * o - UP * .04, az, 1.5, 1.15, h, 3); w = sway(1., .55)(h); lod == 0 and P.stick(g, q[::3] if h < .4 else q, .0042, .0026, [hx('4a4a26'), hx('8a8a4a')], lambda t: w * t)
        m = 6 if lod == 0 else 4; a0 = rng.uniform(0, TAU)
        for i in range(m):
            up_ = i == m - 1; aa = a0 + i * TAU / (m - 1) + rng.uniform(-.25, .25); e = rng.uniform(.95, 1.25) if up_ else rng.uniform(.05, .55); L = LL * rng.uniform(.8, 1.15) * big * (.85 if up_ else 1); wt = rng.uniform(.80, 1.18) * lerp(.72, 1.06, min(1, h / H[1])); blade(g, 'sasa1' if rng.random() < .28 else 'sasa0', q[-1] - UP * .03 * (i % 3) * (h > .3), pol(aa, e), L, L * .27, SN * wt, w + .12, droop=rng.uniform(.25, .6), fold=.10, seg=1 if lod == 0 else 0, out=pol(a) * .5 + pol(aa) * .7)
        if lod == 0:
            for t in (.45,): p, _ = K.at(q, t); aa = rng.uniform(0, TAU); blade(g, 'sasa1', p, pol(aa, .35), LL * .8, LL * .21, SN * .62, w * .4, droop=.5, seg=0)
        if k % (4 if lod == 0 else 6) == 1: pat(sn, q[-1] + UP * .035, rng.uniform(.05, .095), rng, w + .10)
    drift(sn, R * .95, .035, rng, 14 if lod == 0 else 8)
    for k in range(5 if lod == 0 else 2): a, o = disc(rng, R * .9, k * 2 + 1, 10); pat(sn, pol(a) * o + UP * .05, rng.uniform(.10, .18), rng, .02, .35, 8)
    return out(g, sn)
def shell(rng, n, r, zlo=-.35, zhi=.97, jit=.22):
    """points spread over an ellipsoid (centre at the origin): position, outward normal, height 0..1"""
    for k in range(n): z = lerp(zlo, zhi, (k + .5) / n); a = k * GA + rng.uniform(-jit, jit); q = math.sqrt(1 - z * z); D = A([q * math.cos(a), q * math.sin(a), z]); yield k, D * r, unit(D / r), (z - zlo) / (zhi - zlo), a
def flower5(g, p, n, r, col, rng, wd, lod, petals=6):
    """sazanka: open cup of broad petals around a tuft of gold"""
    n = unit(A(n, float)); s = unit(np.cross(n, UP) + 1e-4); u = np.cross(s, n); a0 = rng.uniform(0, 6)
    if lod: fan(g, 'blossom', p, n, r * 1.05, col, wd, .25, 5, a0); return
    for i in range(petals): a = a0 + i * TAU / petals; d = s * math.cos(a) + u * math.sin(a); blade(g, 'petal', p - d * r * .05 + n * .002 * (i % 2), unit(d + n * rng.uniform(.25, .60)), r * rng.uniform(.95, 1.1), r * .98, col * rng.uniform(.88, 1.1), wd, up=n, droop=.12, fold=-.12, seg=1, dark=.80, out=n)
    fan(g, 'adonis', p + n * r * .20, n, r * .30, SN * 1.1, wd, -.5, 6, a0, dark=.75)
def camellia(lod, seed=111):
    """sazanka in bloom: dark glossy dome, pink-red flowers, fallen petals on the snow"""
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); lobes = [(A([0, 0, .98]), A([.80, .76, .92])), (A([.42, -.18, .62]), A([.52, .5, .60])), (A([-.44, .10, .70]), A([.50, .52, .66]))]; w = sway(1.9, .45); dome_ = [(330, 110, 36), (150, 54, 16), (150, 54, 16)]
    inside = lambda p, i: any(np.linalg.norm((p - c) / r) < .92 for j, (c, r) in enumerate(lobes) if j != i)
    for i, (c, r) in enumerate(lobes):
        dome(g, 'inner', c, r[0] * .86, r[1] * .86, r[2] * .88, SN * 1.1, .2, (12, 9, 7)[lod], (6, 4, 3)[lod], bump=.06, seed=i * 2., lo=-1.1, rep=.96, tile=.62, up=.02, dark=.45)
        extra = list(shell(rng, (70, 26, 0)[lod], r, .25, .98)) if i == 0 else []
        for k, p, n, h, a in list(shell(rng, dome_[i][lod], r, -.72)) + extra:
            q = c + p * rng.uniform(.86, .98)
            if inside(q, i) or q[2] < .10: continue
            hh = np.clip(q[2] / 1.8, 0, 1); s = (.25, .38, .62)[lod] * rng.uniform(.85, 1.2); t = SN * lerp(.62, 1.12, hh) * rng.uniform(.85, 1.15); d = unit(n * rng.uniform(.55, 1.0) + UP * rng.uniform(.3, .75) + pol(rng.uniform(0, TAU)) * .35); blade(g, 'camsprig%d' % (k % 2), q - d * s * .35, d, s, s * .95, t, w(q[2]), droop=rng.uniform(.0, .25), fold=.12, seg=(1, 0, 0)[lod], up=unit(UP + n * 1.2), out=n)
            if lod == 0 and k % 3 == 0: aa = a + rng.uniform(-1, 1); blade(g, 'camellia', q + n * .05, unit(pol(aa, .3) + n * .6), .10, .048, t * 1.15, w(q[2]) + .1, droop=.3, seg=1)
    pink = [hx(c) for c in ('d63a5e', 'e2587a', 'c42a48', 'ec7f9a')]; m = (58, 34, 22)[lod]; tot = 0
    for k in range(m * 3):
        i = (0, 0, 1, 2)[k % 4]; c, r = lobes[i]; z = rng.uniform(-.35, .85); a = rng.uniform(0, TAU); qq = math.sqrt(1 - z * z); D = A([qq * math.cos(a), qq * math.sin(a), z]); p = c + D * r * 1.0; n = unit(D / r)
        if inside(p, i) or p[2] < .25 or tot >= m: continue
        tot += 1; flower5(g, p + n * .02, unit(n + UP * .15 + pol(rng.uniform(0, 6)) * .25), (.058, .070, .076)[lod] * rng.uniform(.85, 1.15), pink[rng.integers(4)] * 1.1, rng, w(p[2]) + .1, lod)
        if lod == 0 and k % 3 == 0: q = p + pol(rng.uniform(0, 6)) * .10 + n * .02; P.berry(g, q, .017, pink[2] * .9, w(p[2]) + .1)
    top = lobes[0]
    for k in range((22, 12, 5)[lod]): a, o = disc(rng, .62, k, (22, 12, 5)[lod]); zz = top[0][2] + top[1][2] * math.sqrt(max(0, 1 - (o / .80) ** 2)); pat(sn, pol(a) * o + UP * (zz + .0), rng.uniform(.09, .17) * (1, 1.2, 1.9)[lod], rng, w(1.8), .50, (11, 8, 7)[lod])
    for i in (1, 2): c, r = lobes[i]; [pat(sn, c + A([.30 * r[0] * math.cos(j * 2.1) * (2 if i == 1 else -2) * .6, .4 * r[1] * math.sin(j * 2.1), r[2] * .92]), rng.uniform(.10, .16), rng, .3, .42) for j in range((5, 3, 1)[lod])]
    if lod < 2: P.stick(g, [[0, 0, -.1], [.03, 0, .5]], .045, .03, [hx('4a3a2c')] * 2, lambda t: 0 * t, 6); drift(sn, .75, .03, rng, 14)
    if lod == 0:
        for k in range(46): a, o = disc(rng, 1.05, k + 6, 52); p = pol(a) * o + UP * (.02 + .03 * max(0, 1 - o)); blade(g, 'petal', p, pol(rng.uniform(0, 6), rng.uniform(-.05, .3)), .045, .042, pink[rng.integers(4)], 0., droop=-.2, seg=0, dark=.9)
    return out(g, sn)
def nandina(lod, seed=121):
    """nanten: canes with airy red and green sprays and hanging bunches of berries"""
    if lod == 2: return lodfar('shrub_nandina_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(1.6, .7); red = hx('cf2018'); n = (13, 10)[lod]
    for k in range(n):
        a, o = disc(rng, .30, k, n); h = rng.uniform(.75, 1.42) * (1.08 - .3 * o / .26); q = K.path(pol(a) * o - UP * .08, a, rng.uniform(1.25, 1.48), h, 6, rng, -.08, .05); P.stick(g, q[::(1, 3)[lod]], .012, .007, [hx('3a2a22'), hx('6a4c3a'), hx('86604a')], lambda t, z=q[-1][2]: t * w(z), (4, 3)[lod]); rd = rng.random() < .4
        for i in range((11, 6)[lod]):
            t = lerp(.42, 1., i / (10, 5)[lod]); p, _ = K.at(q, t); aa = a + i * GA; s = rng.uniform(.34, .46) * (1, 1.38)[lod] * lerp(1, .8, t); top = i > 7; blade(g, 'nandina1' if (rng.random() < (.75 if rd else .30)) else 'nandina0', p, pol(aa, rng.uniform(.5, .95) if not top else 1.1), s, s * .95, SN * lerp(.70, 1.15, t) * rng.uniform(.9, 1.12), w(p[2]) + .12, droop=rng.uniform(.35, .75), fold=.10, seg=(2, 1)[lod], dark=.7)
            if rng.random() < .22: pat(sn, p + pol(aa, .5) * s * .55 + UP * .0, rng.uniform(.04, .07), rng, w(p[2]) + .1, .40, 6)
        if k % 2 == 0:
            ax = arc(q[-1], a + .6, 1.0, -1.0, rng.uniform(.30, .38), 6); P.stick(g, ax[::2], .004, .002, [hx('7a4a38')] * 2, lambda t: w(q[-1][2]) + .1 * t); m = (34, 11)[lod]
            for j in range(m): t = lerp(.22, 1, j / (m - 1)); p, _ = K.at(ax, t); rr = .075 * math.sin(math.pi * lerp(.25, .95, t)); P.berry(g, p + pol(j * GA, rng.uniform(-.7, .5)) * rr * rng.uniform(.6, 1.1), (.0135, .026)[lod] * rng.uniform(.9, 1.15), red * rng.uniform(.8, 1.2), w(q[-1][2]) + .12)
            pat(sn, ax[2] + UP * .035, .060, rng, w(q[-1][2]) + .1, .5)
    for k in range((9, 0)[lod]): a, o = disc(rng, .3, k, 9); blade(g, 'nandina0', pol(a) * o, pol(a + rng.uniform(-.6, .6), .8), .30, .28, SN * .72, .1, droop=.5, seg=1)
    drift(sn, .55, .045, rng, (14, 9)[lod]); return out(g, sn)
def yatsude(lod, seed=131):
    """fatsia: great nine-fingered leaves on long stalks, creamy winter flowers in balls, a pillow of snow on the upper leaves"""
    if lod == 2: return lodfar('bush_yatsude_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(1.6, .6); n = 5
    for k in range(n):
        a = k * GA; h = (1.02, .78, .88, .62, .70)[k]; b0 = pol(a) * .16 * (k > 0); q = K.path(b0 - UP * .1, a, 1.32 if k else 1.5, h, 5, rng, .1, .05); P.stick(g, q[::(1, 2)[lod]], .020, .014, [hx('3a3024'), hx('6b6148'), hx('7c7a4c')], lambda t, z=q[-1][2]: t * w(z) * .6, (5, 3)[lod]); m = (17, 11)[lod]
        for i in range(m):
            t = i / (m - 1); p, _ = K.at(q, lerp(.40, 1, t ** .7)); aa = a + i * GA; e = lerp(-.05, 1.15, t ** 1.4); L = lerp(.40, .16, t ** 1.5) * rng.uniform(.9, 1.1); f = p + pol(aa, e) * L; ww = w(f[2]); P.stick(g, [p, f], .0055, .0045, [hx('6a7a40'), hx('8a9a54')], lambda s: ww * (.6 + .4 * s)); s = lerp(.38, .24, t) * rng.uniform(.88, 1.1) * (1, 1.12)[lod]; tilt = lerp(-.35, .35, t) + rng.uniform(-.15, .15)
            blade(g, 'yatsude', f - pol(aa, tilt) * s * .28, pol(aa, tilt), s, s, SN * lerp(.66, 1.15, t) * rng.uniform(.88, 1.12), ww + .12, droop=rng.uniform(.22, .42), fold=-.10, seg=(2, 1)[lod], dark=.85)
            if i % 3 == 2 and t > .3: pat(sn, f + pol(aa, tilt) * s * .15 + UP * .008, s * rng.uniform(.22, .32), rng, ww + .12, .34, (9, 7)[lod])
        if k in (0, 2, 4) :
            ax = q[-1]; cream = hx('ece6c8'); st = [(0, 0, .30)] + [(j * TAU / 5, .75, .17) for j in range(5)] + [(j * TAU / 4 + .5, .3, .13) for j in range(4)]
            for j, (b, e, L) in enumerate(st[:: (1, 2)[lod]]):
                c = ax + UP * (.05 + .10 * (e > .5)) + (UP * L if j == 0 else pol(b, e) * L); P.stick(g, [ax + UP * .04, c], .005, .003, [hx('b8b88a'), cream * .8], lambda t: np.full_like(t, w(1.2))); 
                for i in range((16, 1)[lod]): D = K.fib(8)[i % 8] * (1 if i < 8 else -1) if lod == 0 else UP * 0; P.berry(g, c + D * .030, (.0105, .038)[lod], cream * rng.uniform(.8, 1.08), w(1.2) + .05)
    drift(sn, .6, .04, rng, (14, 9)[lod]); return out(g, sn)
def aoki(lod, seed=141):
    """aucuba: gold-dusted laurel leaves in whorls, red berries"""
    if lod == 2: return lodfar('bush_aoki_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(1.4, .5); n = (17, 12)[lod]
    for k in range(n):
        a, o = disc(rng, .46, k, n); h = rng.uniform(.62, 1.10) * (1.05 - .40 * (o / .46) ** 2); q = K.path(pol(a) * o * .5 - UP * .06, a, 1.35 - .35 * o / .46, h, 5, rng, .05, .05); P.stick(g, q[::(1, 4)[lod]], .010, .007, [hx('4a4a2c'), hx('5e7a3c'), hx('6f9048')], lambda t, z=q[-1][2]: t * w(z) * .8, (4, 3)[lod])
        for ring, (t, m, e, L) in enumerate(((1., 6, .72, .165), (.86, 7, .25, .20), (.66, 6, .02, .20), (.44, 5, -.1, .18))[:(4, 3)[lod]]):
            p, _ = K.at(q, t)
            for i in range(m - lod * 2): aa = i * TAU / (m - lod * 2) + ring * .5 + k; l = L * rng.uniform(.85, 1.15) * (1, 1.48)[lod]; blade(g, 'aoki' if (k + i) % 5 else 'camellia', p, pol(aa, e + rng.uniform(-.15, .15)), l, l * .42, SN * lerp(.55, 1.12, t) * rng.uniform(.88, 1.12), w(p[2]) + .1, droop=rng.uniform(.25, .5), fold=.12, seg=(2 if ring < 2 else 1, 1 if ring == 0 else 0)[lod], out=pol(a) * .4 + pol(aa))
        if k % 3 == 0:
            for j in range((9, 4)[lod]): P.berry(g, q[-1] + pol(j * GA, .2) * .034 + UP * rng.uniform(-.035, .015), (.013, .02)[lod], hx('d02a1c') * rng.uniform(.8, 1.15), w(q[-1][2]) + .06, lod == 0)
        if k % 2: pat(sn, q[-1] + UP * .045 + pol(a) * .03, rng.uniform(.08, .125), rng, w(q[-1][2]) + .08, .42, 8)
    drift(sn, .65, .04, rng, (14, 9)[lod]); return out(g, sn)
def hedge(lod): return P.bush([(-1.02, .02, .60, .47, .84), (-.34, -.02, .60, .50, .88), (.36, .02, .60, .48, .85), (1.03, -.01, .58, .46, .82)], lod, 7)
def dwarfpine(lod, seed=151):
    """haimatsu: a low sea of upright candles over creeping branches"""
    if lod == 2: return lodfar('bush_pine_a', 3, .2)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(1.2, .35); pads = [(0, 0, .74, .62, .74), (.72, .10, .50, .46, .52), (-.74, -.08, .52, .48, .56), (.28, -.50, .50, .40, .42), (-.30, .52, .52, .40, .48), (-.42, -.52, .36, .30, .32), (.62, .56, .34, .30, .34)]
    for i, (x, y, rx, ry, h) in enumerate(pads):
        dome(g, 'inner', A([x, y, h * .30]), rx * .82, ry * .82, h * .42, A([.55, .8, .62]), .1, (9, 7)[lod], (3, 2)[lod], seed=i, rep=.9, tile=.62, up=.02, dark=.35)
        if i and lod == 0: q = K.path(A([0, 0, .02]), math.atan2(y, x), .35, math.hypot(x, y) * 1.05, 5, rng, -.2, .1); P.stick(g, q, .038, .016, [hx('5a4030'), hx('7a5840')], lambda t: 0 * t, 5)
        m = int((58, 30)[lod] * (rx * ry / .46) ** .8) + 3
        for k in range(m):
            t = (k + .5) / m; a = k * GA; o = math.sqrt(t); c = A([x + math.cos(a) * o * rx, y + math.sin(a) * o * ry, 0]); z = h * (.36 + .52 * math.sqrt(max(0, 1 - o * o * .96))); s = rng.uniform(.24, .33) * (1, 1.28)[lod]; d = unit(UP * lerp(1.3, .55, o ** 2) + pol(a) * lerp(.1, 1., o) + pol(rng.uniform(0, 6)) * .3); p = c + UP * (z - s * .42); r0 = rng.uniform(0, 3); T_ = SN * lerp(1.12, .72, o) * rng.uniform(.85, 1.15)
            for j in range((2, 1)[lod] if k % 3 else (2, 2)[lod]): sd = pol(r0 + j * 1.57); up_ = unit(np.cross(sd, d)); blade(g, 'tuft%d' % (k % 5 == 0), p, d, s, s * .98, T_, w(p[2] + .2) + .08, up=up_, droop=.05, fold=.0, seg=(1, 0)[lod], dark=.55, out=pol(a), soft=.2)
            if k % (4, 6)[lod] == 1: pat(sn, p + d * s * .60, rng.uniform(.05, .13), rng, w(p[2] + .2) + .06, .42)
        pat(sn, A([x, y, h * .90]), rx * .38, rng, .1, .34, 9)
    drift(sn, 1.2, .04, rng, (16, 10)[lod], ry=1.0); return out(g, sn)
GX_uv = X.uv
MOUNDS = [((-.24, .06), .74, .62, .185, .4), ((.46, -.22), .54, .46, .150, 1.9), ((.12, .54), .46, .38, .115, 2.8)]          # centre, radii, height, yaw
def moss(lod, seed=161):
    """three low mounds that run into one another and leave the ground at a flat angle. Snow covers them but for the flank towards the low sun, where the moss comes through in ragged patches"""
    rng = np.random.default_rng(seed); g, sn = G(.30), K.Buf(); n = (42, 18, 9)[lod]; ax = np.linspace(-1.06, 1.06, n); X, Y = np.meshgrid(ax, ax); jit = (ax[1] - ax[0]) * .26; X = X + rng.uniform(-jit, jit, X.shape); Y = Y + rng.uniform(-jit, jit, Y.shape)
    nz = lambda x, y, f, s_: K.vnoise(np.stack([x, y, x * 0], -1).reshape(-1, 3), f, s_).reshape(x.shape)
    def height(x, y):
        e = 0.
        for (cx, cy), a, b, z, w in MOUNDS: u, v = x - cx, y - cy; p, q = (u * math.cos(w) + v * math.sin(w)) / a, (v * math.cos(w) - u * math.sin(w)) / b; t = np.arctan2(q, p); r = np.sqrt(p * p + q * q) / (1 + .10 * np.sin(3 * t + w * 5) + .07 * np.sin(5 * t + w * 9)); e = e + (z * np.clip(1 - r * r, 0, 1) ** 1.5) ** 3
        return e ** (1 / 3)
    base = height(X, Y); h = .03; lee = ((height(X + h, Y) - height(X - h, Y)) * .35 - (height(X, Y + h) - height(X, Y - h)) * .95) / (2 * h)          # slope away from the front (-y, a little -x)
    lump = .5 + .5 * nz(X, Y, 8., 3); show = T.sstep(-.02, .22, -lee * .42 + .30 * nz(X, Y, 2.1, 8) + .42 * nz(X, Y, 5.5, 9) + .22 * nz(X, Y, 11., 10) - .10) * T.sstep(.028, .055, base)
    Zm = base + .022 * lump - .016; Zs = base + .010 + .010 * nz(X, Y, 3., 4) * (base > .02) - .046 * show; Zs = np.where(base < .004, -.035, Zs - .030 * T.sstep(.03, .0, base))
    def sheet(Z, keep, up):
        V = np.stack([X, Y, Z], -1).reshape(-1, 3); q = np.arange(n * n).reshape(n, n); a, b, c, d = (q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel()); F = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); N = unit(K.vnormals(V, F) + UP * up); F = F[keep.ravel()[F].any(1)]; vid, inv = np.unique(F, return_inverse=True); return V[vid], inv.reshape(-1, 3), N[vid], vid
    V, F, N, vid = sheet(Zm, show > .12, 0.); tone = lerp(A([.84, .80, .74]), A([1.36, 1.22, 1.02]), np.clip(lump.ravel()[vid], 0, 1)[:, None]); tri = lambda x: .03 + .94 * np.abs((x / .62) % 2 - 1); rim = 1 - T.sstep(.45, .97, show.ravel()[vid]); y = lerp(.30, .97, rim)[:, None]; N = unit(N * XY + 1e-6 * A([.3, -1, 0])) * np.sqrt(1 - y * y) + UP * y; K.Buf.add(g, V, F, GX_uv('moss', tri(V[:, 0] + 3), tri(V[:, 1] + 3)), N, tone, 0.)          # the rim looks at the sky: the engine frosts it, so that the green dissolves into the snow
    V, F, N, vid = sheet(Zs, (base > .003) & (show < .97), .9); sn.add(V, F, V[:, :2] / 4, N, lerp(A([.86, .91, .98]), SN, T.sstep(.7, .95, N[:, 2])[:, None]), 0.)
    if lod == 0:
        bare = np.argwhere(show > .8)
        def spot(): i, j = bare[rng.integers(len(bare))]; return A([X[i, j], Y[i, j], Zm[i, j]])
        for j in range(60): p = spot(); a = rng.uniform(0, TAU); L = rng.uniform(.025, .055); red = j % 3 == 0; P.stick(g, [p, p + unit(UP + pol(a) * .3) * L], .0012, .0009, [hx('6a7a2c'), hx('a85a2c' if red else '9ab04a')], lambda t: t * .1); red and P.berry(g, p + unit(UP + pol(a) * .3) * L, .0042, hx('b8703a'), .1)
        for j in range(4):
            p = spot()
            for i in range(5): blade(g, 'bracken', p, pol(j * 2. + i * 1.25, .7), .13, .08, A([.42, .95, .40]) * rng.uniform(.8, 1.1), .1, droop=.6, seg=1)
    return out(g, sn)

# ---------------------------------------------------------------- walls
def ivy(lod, seed=171, W=1.18, H=2.1):
    """tsuta climbing a wall: the wall plane is y = 0 of the asset (z = 0 in the game), leaves on the front side"""
    if lod == 2:
        g = G(); hw, h = VIEWS['fern_ivy_wall_a']; e = .125 - .006; k = min(e / (2 * hw), e / h); x0, y0 = (X.CELLS.index('fern_ivy_wall_a') % 8) / 8, (X.CELLS.index('fern_ivy_wall_a') // 8) / 8; u = .5 + A([-1, 1, -1, 1]) * 2 * hw * k / .25; v = .016 + A([0, 0, 1, 1]) * h * k / .125; g.add(A([[-hw, -.05, 0], [hw, -.05, 0], [-hw, -.07, h], [hw, -.07, h]]), [(0, 1, 3), (0, 3, 2)], np.stack([x0 + u * .125, y0 + v * .125], -1), unit(A([[-.3, -1, .4], [.3, -1, .4]] * 2)), np.tile(SN * 1.1, (4, 1)), .1); return {MAT: g}
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); vines = []
    def grow(p, a, L, r, d):
        n = max(4, int(L / .12)); q = [A(p, float)]; aa = a
        for i in range(n): aa = lerp(aa, math.pi / 2, .10) + rng.normal(0, .22); s = L / n; e = q[-1] + A([math.cos(aa) * s, 0, math.sin(aa) * s]); e[0] = np.clip(e[0], -W + .08, W - .08); e[2] = min(e[2], H - .1); e[1] = -.018 - .010 * math.sin(i * 1.3 + p[0] * 9); q.append(e)
        q = A(q); vines.append((q, r)); P.stick(g, q[::(1, 3)[lod] if d == 0 else (2, 3)[lod]], r, r * .45, [hx('4a3a30'), hx('6a5444')], lambda t: .03 * t, 3)
        if d < 2:
            for i in range(2, n, 2): s = 1 if (i // 2) % 2 else -1; grow(q[i], a + s * rng.uniform(.5, 1.1), L * rng.uniform(.35, .6) * (1 - .3 * i / n), r * .6, d + 1)
    for x in (-.95, -.55, -.12, .30, .66, 1.0): grow([x, -.02, -.12], math.pi / 2 + rng.uniform(-.25, .25), rng.uniform(1.7, 2.1), .015, 0)
    pts = [K.at(q, t)[0] for q, r in vines for t in np.arange(.08, 1.01, .034 / max(.2, np.linalg.norm(np.diff(q, axis=0), axis=1).sum()) * (1, 2.2)[lod])]; rng.shuffle(pts); used = []
    for p in pts[:(600, 240)[lod]]:
        p = p + A([rng.normal(0, .07), 0, rng.normal(0, .06)]); h = np.clip(p[2] / H, 0, 1); 
        if p[2] < .04: continue
        s = rng.uniform(.085, .145) * (1, 1.42)[lod] * lerp(1.1, .8, h); red = fbm1(p) > .52; a = -math.pi / 2 + rng.uniform(-.75, .75); d = A([math.cos(a), -rng.uniform(.25, .55), math.sin(a)]); q = p + A([0, -rng.uniform(.015, .065), .05 * s]); blade(g, 'ivy1' if red or rng.random() < .1 else 'ivy0', q - unit(d) * s * .25 * A([1, 0, 1]), d, s, s, SN * rng.uniform(.72, 1.2) * (1.15 if red else 1.05), .10 + .15 * h, up=A([0, -1., .4]), droop=.12, fold=-.10, seg=(1, 0)[lod], dark=.85, out=A([0, -1., 0]))
        if rng.random() < .085: pat(sn, q + A([0, -.03, .01]), rng.uniform(.030, .055), rng, .12, .5, 6)
    drift(sn, W * .9, .05, rng, (14, 9)[lod], (0, -.05), .22); return out(g, sn)
fbm1 = lambda p: float(X.fbm(A([p[0] * 2.3 + 7]), A([p[2] * 1.9 + 3]), 5)[0])

# ---------------------------------------------------------------- flowers and dry heads
def hydrangea(lod, seed=181):
    """dried ajisai: papery heads in faded blue, rose and tea, each under its cap of snow"""
    if lod == 2: return lodfar('flower_hydrangea_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(1.2, .7); n = (21, 19)[lod]; HC = ['9fb0c4', 'c9a8a4', 'cdbb94', 'b39c7c', 'a8a6bc', 'd4c6a8', '8f9fae']
    for k in range(n):
        a, o = disc(rng, .55, k, n); h = rng.uniform(.62, 1.02) * (1.08 - .38 * (o / .55) ** 2); q = K.path(pol(a) * o * .42 - UP * .05, a, 1.42 - .42 * o / .55, h, 5, rng, -.05, .05); W = w(q[-1][2]); P.stick(g, q[::(1, 4)[lod]], .0075, .0045, [hx('4a3a2a'), hx('8a6e4e'), hx('9c8260')], lambda t, W=W: t ** 1.5 * W, (4, 3)[lod]); r = rng.uniform(.075, .115); c = q[-1] + UP * r * .25; col = hx(HC[rng.integers(7)]) / hx('d9d2c0')
        P.berry(g, c, r * .80, hx('5c4a34'), W); m = (44, 11)[lod]
        for i in range(m): z = lerp(-.45, .99, (i + .5) / m); aa = i * GA; s_ = math.sqrt(1 - z * z); D = A([s_ * math.cos(aa), s_ * math.sin(aa), z * .82]); f = r * (.60, 1.15)[lod] * rng.uniform(.85, 1.15); nn = unit(D); sd = unit(np.cross(nn, UP) + 1e-4) * math.cos(i) + np.cross(nn, unit(np.cross(nn, UP) + 1e-4)) * math.sin(i); blade(g, 'floret', c + D * r - sd * f * .5, sd, f, f, col * lerp(.66, 1.05, (z + .45) / 1.4) * rng.uniform(.92, 1.08), W + .03, up=nn, droop=rng.uniform(-.05, .2), fold=.10, seg=0, dark=1., out=nn)
        pat(sn, c + UP * r * .72, r * .80, rng, W + .03, .55, (10, 7)[lod])
        for i in range((5, 2)[lod]): p, _ = K.at(q, rng.uniform(.25, .85)); aa = rng.uniform(0, TAU); L = rng.uniform(.10, .16); blade(g, 'oak', p, pol(aa, rng.uniform(-.9, .1)), L, L * .62, A([.80, .82, .9]) * rng.uniform(.6, 1.0), w(p[2]) + .1, droop=.6, fold=.30, seg=1)
    drift(sn, .6, .045, rng, (14, 9)[lod]); return out(g, sn)
def mums(lod, seed=191):
    """winter chrysanthemums: a low cushion of white, yellow, old rose and bronze"""
    if lod == 2: return lodfar('flower_chrysanthemum_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(.8, .5); CC = [hx(c) for c in ('fbf6ea', 'f2c02e', 'c9607e', 'd98a3a', 'b04a86', 'fdf0c0')]; clumps = [(k * GA, .52 * math.sqrt(k / 6), k % 6) for k in range(7)]; f = (12, 9)[lod]
    for j, (a0, o0, ci) in enumerate(clumps):
        c0 = pol(a0) * o0; H = rng.uniform(.36, .52) * (1.1 - .25 * o0)
        for k in range(f):
            a, o = disc(rng, .24, k, f); h = H * (1.05 - .4 * (o / .24) ** 2) * rng.uniform(.9, 1.1); q = arc(c0 + pol(a) * o * .35 - UP * .03, a, 1.45, 1.45 - 1.0 * o / .24, h, 3); W = w(h); lod == 0 and P.stick(g, q, .0036, .0026, [hx('2f3a22'), hx('5a7040')], lambda t, W=W: t * W); n = unit(pol(a) * (.25 + .9 * o / .24) + UP * .9 + A([0, -.25, 0])); r = rng.uniform(.040, .058) * (1, 1.25)[lod]; c = CC[ci] * rng.uniform(.9, 1.08); rt = rng.uniform(0, 3)
            if lod == 0: fan(g, 'mum0', q[-1] - n * .008, n, r * 1.12, c * .80, W, -.18, 8, rt)
            fan(g, 'mum0', q[-1], n, r * (.86, 1.05)[lod], c * 1.12, W, .32 if lod == 0 else .1, (7, 6)[lod], rt + .4, dark=.62)
            for i in range((6, 2)[lod]): p, _ = K.at(q, lerp(.15, .88, i / 5)); aa = a + i * GA; L = rng.uniform(.07, .11) * (1, 1.5)[lod]; blade(g, 'lobed', p, pol(aa, rng.uniform(.0, .5)), L, L * .62, SN * rng.uniform(.55, 1.05), w(p[2]) + .05, droop=.4, seg=(1, 0)[lod])
        pat(sn, c0 + UP * H * 1.02 + pol(a0) * .05, rng.uniform(.05, .08), rng, w(H), .4); 
    drift(sn, .85, .04, rng, (14, 9)[lod]); return out(g, sn)
def fukujuso(lod, seed=201):
    """adonis, the flower of the new year: gold cups that melt their way through the snow"""
    if lod == 2: return lodfar('flower_fukujuso_a', 2)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); n = (11, 9)[lod]
    for k in range(n):
        a, o = disc(rng, .72, k, n); c = pol(a) * o; m = rng.integers(3, 6)
        dome(g, 'moss', c - UP * .03, .15, .13, .055, A([.55, .42, .34]), 0., 8, 2, a, seed=k, dark=.5)
        for i in range(m):
            b = i * GA + k; p = c + pol(b) * .055 * math.sqrt(i); h = rng.uniform(.07, .14); q = arc(p - UP * .02, b, 1.45, 1.15, h, 2); P.stick(g, q, .0060, .0048, [hx('5a5a34'), hx('8a9a4a')], lambda t: t * .12, (4, 3)[lod]); nn = unit(UP + pol(b) * .35 + A([0, -.45, 0]) * rng.uniform(.4, 1.2)); r = rng.uniform(.040, .054); fan(g, 'adonis', q[-1], nn, r, A([1., .88, .8]), .15, .42, (9, 6)[lod], b, dark=.9); lod == 0 and fan(g, 'adonis', q[-1] + nn * .008, nn, r * .62, A([1., .92, .8]), .15, .5, 7, b + .3, dark=.85)
            for j in range((8, 3)[lod]): aa = b + j * GA; L = rng.uniform(.05, .085); blade(g, 'bracken', q[1] - UP * .01, pol(aa, rng.uniform(.0, .7)), L, L * .85, A([.40, 1.05, .30]) * rng.uniform(.8, 1.2), .1, droop=.3, seg=(1, 0)[lod])
    for k in range((9, 5)[lod]): a, o = disc(rng, .85, k * 1.6 + 1.5, 15); pat(sn, pol(a + .6) * o + UP * .005, rng.uniform(.08, .16), rng, 0., .30, 9)
    return out(g, sn)
def narcissus(lod, seed=211):
    if lod == 2: return lodfar('flower_narcissus_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); w = sway(.6, .6); n = (13, 11)[lod]; LC = [hx('2f4a38'), hx('4f7650'), hx('7f9f68')]
    for k in range(n):
        a, o = disc(rng, .66, k, n); c = pol(a) * o
        for i in range((11, 5)[lod]): b = i * GA; L = rng.uniform(.24, .40); q = arc(c + pol(b) * .03 - UP * .03, b, rng.uniform(1.2, 1.5), rng.uniform(.2, 1.1), L, (4, 2)[lod], 1.6); P.ribbon(g, q, (.0085, .014)[lod], [LC[0], LC[1], LC[2]], lambda t, L=L: t ** 1.5 * L * .9, twist=rng.uniform(-.8, .8), prof=lambda t: (1 - t ** 5) ** .8)
        for i in range((3, 2)[lod]):
            b = rng.uniform(0, TAU); h = rng.uniform(.30, .44); q = arc(c + pol(b) * .02 - UP * .03, b, 1.5, 1.3, h, 3); W = w(h); P.stick(g, q[::(1, 3)[lod]], .0042, .0034, LC, lambda t, W=W: t ** 1.5 * W)
            for j in range((3, 1)[lod]): f = b + (j - 1) * 1.3 + rng.uniform(-.3, .3) - .3 * math.sin(b); e = q[-1] + pol(f, .5) * .035; P.stick(g, [q[-1], e], .002, .0018, LC[1:], lambda t: W + 0 * t); nn = unit(pol(f, .15) + A([0, -.35, 0])); r = rng.uniform(.030, .037) * (1, 1.6)[lod]; fan(g, 'narcissus', e, nn, r, SN * 1.06, W, .12, 6, j, dark=1.); lod == 0 and cup(g, e, nn, r * .30, W)
        if k % 2: pat(sn, c + pol(k) * .07 + UP * .03, rng.uniform(.05, .09), rng, 0., .4, 8)
    drift(sn, .8, .03, rng, (14, 9)[lod]); return out(g, sn)
def cup(g, p, n, r, wd):
    s = unit(np.cross(n, UP) + 1e-4); u = np.cross(s, n); th = np.arange(6) / 6 * TAU; d = s * np.cos(th)[:, None] + u * np.sin(th)[:, None]; V = np.vstack([p + d * r * .7 + n * .002, p + d * r + n * r * 1.1]); F = [f for i in range(6) for f in ((i, (i + 1) % 6, 6 + (i + 1) % 6), (i, 6 + (i + 1) % 6, 6 + i))]; g.add(V, F, np.tile(P.WHITE, (12, 1)), unit(np.vstack([d, d]) + n * .5), np.vstack([np.tile(hx('d9861e'), (6, 1)), np.tile(hx('ffcf3a'), (6, 1))]), wd)
def peony(lod, seed=221):
    """winter peony under its warabocchi, the little straw coat of the gardens of Edo"""
    if lod == 2: return lodfar('flower_peony_a', 3)
    rng = np.random.default_rng(seed); g, sn, st = G(), K.Buf(), K.Buf(); H = 1.02; n = (64, 30)[lod]; SC = ['cdb68c', 'b8a078', 'dcc8a0', 'a08a66']
    m = (26, 12)[lod]; ta = math.pi / 2 + np.linspace(-2.45, 2.45, m + 1); th = np.linspace(0, 1, 6); w = m + 1
    for sg, ro in ((1, 0.), (-1, -.022)):                                                 # the mat of straw, outside and inside
        V = np.vstack([np.stack([np.cos(ta) * (lerp(.40, .035, t) + ro + .02 * math.sin(t * 3)) * (1 + .03 * np.sin(ta * 9 + t * 4)), np.sin(ta) * (lerp(.40, .035, t) + ro + .02 * math.sin(t * 3)) * (1 + .03 * np.sin(ta * 9 + t * 4)) + .02 * t, np.full(w, lerp(-.03, H + .03, t))], -1) for t in th]); F = A([f for i in range(5) for j in range(m) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); D = np.tile(np.stack([np.cos(ta), np.sin(ta), 0 * ta + .3], -1), (6, 1)); st.add(V, F if sg > 0 else F[:, ::-1], np.stack([np.repeat(th, w), np.tile(ta * .28, 6)], -1), unit(D * A([sg, sg, 1])), np.outer(np.repeat(lerp(.62, 1.05, th), w) * (1. if sg > 0 else .38) * (1 + .12 * np.sin(np.tile(ta, 6) * 31)), STRAW), 0.)
    for k in range(n):                                                                    # loose straws
        a = math.pi / 2 + lerp(-2.45, 2.45, k / (n - 1)); b = pol(a) * .40 * rng.uniform(.95, 1.05); top = A([0, .02, H]) + pol(a) * .025; q = [b - UP * .03, lerp(b, top, .5) + pol(a) * .035, top, top + pol(a) * rng.uniform(.03, .09) + UP * rng.uniform(.08, .18)]; c = mix(SC, rng); P.ribbon(g, A(q), (.007, .016)[lod], [c * .55, c, c * 1.1, c], lambda t: 0 * t, side=pol(a + math.pi / 2), prof=lambda t: np.array([1, .8, .35, .5])[:len(t)])
    rope(g, [pol(t) * .052 + A([0, .02, H]) for t in np.linspace(0, TAU, 9)], .011, lod); rope(g, [pol(math.pi / 2 + t) * .255 + A([0, .01, .42]) for t in np.linspace(-2.42, 2.42, 12)], .007, lod)
    for k in range((22, 12)[lod]): a = math.pi / 2 + lerp(-2.0, 2.0, rng.random()); t = rng.uniform(.25, .92); p = lerp(pol(a) * .40, A([0, .02, H]), t) - pol(a) * .005; pat(sn, p, rng.uniform(.04, .075) * lerp(1.1, .8, t), rng, 0., .45, 8)
    pat(sn, [0, .02, H + .12], .085, rng, 0., .7, 9)
    for k, (x, y, h, r, c) in enumerate(((-.06, -.16, .50, .115, 'e8567e'), (.13, -.12, .34, .095, 'f0a0b8'), (-.17, -.05, .28, .080, 'd23a66'))):
        q = arc([x * .4, y * .3, -.03], math.atan2(y, x), 1.5, 1.2, h, 4); q[:, :2] += (A([x, y]) - q[-1, :2]) * np.linspace(0, 1, 5)[:, None]; P.stick(g, q, .008, .005, [hx('5a4a34'), hx('6a7a40')], lambda t: t * .1, 4); nn = unit(A([x * .8, -1.1, .75])); col = hx(c)
        for ring, (m, e, s) in enumerate(((7, .15, 1.), (7, .55, .85), (6, .95, .68), (5, 1.25, .5))[:(4, 2)[lod]]):
            sd = unit(np.cross(nn, UP)); u = np.cross(sd, nn)
            for i in range(m): a = (i + .5 * ring) / m * TAU; d = sd * math.cos(a) + u * math.sin(a); blade(g, 'petal', q[-1] + nn * .006 * ring, unit(d * math.cos(e) + nn * math.sin(e)), r * s, r * s * .95, col * rng.uniform(.85, 1.12) * lerp(1., 1.1, ring / 3), .12, up=nn, droop=-.25, fold=-.18, seg=1, dark=.55, out=nn)
        fan(g, 'adonis', q[-1] + nn * r * .35, nn, r * .22, SN, .12, .2, 6)
        for i in range((9, 5)[lod]): p, _ = K.at(q, rng.uniform(.3, .9)); L = rng.uniform(.11, .16); blade(g, 'ivy0', p, pol(i * GA, rng.uniform(-.1, .5)), L, L * .9, A([1.1, 1.25, .95]) * rng.uniform(.7, 1.1), .1, droop=.4, seg=1)
    drift(sn, .55, .05, rng, (14, 9)[lod]); return out(g, sn, st)

# ---------------------------------------------------------------- water's edge and tall grass
def cattail(lod, seed=231):
    if lod == 2: return lodfar('reeds_cattail_a', 3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); n = (24, 16)[lod]; w = lambda z: float(np.clip(z / 1.9, 0, 1) ** 1.7 * .8); LC = ['a0906c', '887a5c', 'b0a07c', '7c765a']
    for k in range(n):
        a, o = disc(rng, .62, k, n); c = pol(a) * o; h = rng.uniform(1.15, 1.85); la = rng.uniform(0, TAU); q = arc(c - UP * .3, la, 1.54, 1.42, h + .3, 5); W = w(h); col = mix(LC, rng); P.stick(g, q[::(1, 5)[lod]], .0075, .0045, [col * .4, col * .9, col], lambda t, W=W: t ** 1.7 * W, (4, 3)[lod])
        if k % 3 != 2:
            d = unit(q[-1] - q[-2]); L = rng.uniform(.13, .19); r = .0165; m = (8, 5)[lod]; t = A([0, .06, .5, .93, 1.]); R = r * A([.35, .95, 1.05, .95, .3]); Q = q[-1] + d * (t * L)[:, None]; sd = unit(np.cross(d, A([1., 0, 0]))); u = np.cross(sd, d); th = np.arange(m) / m * TAU; D = sd * np.cos(th)[:, None] + u * np.sin(th)[:, None]; V = (Q[:, None] + D[None] * R[:, None, None]).reshape(-1, 3); F = [f for i in range(4) for j in range(m) for f in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))]
            g.add(V, F, np.tile(P.WHITE, (len(V), 1)), unit(np.tile(D, (5, 1)) + UP * .1), np.repeat(np.outer([.6, .9, 1.05, 1.1, .8], hx('6b3f22')), m, 0) * rng.uniform(.8, 1.2), W); P.stick(g, [q[-1] + d * L, q[-1] + d * (L + .10)], .0028, .0015, [hx('8a7040')] * 2, lambda t: W + 0 * t); pat(sn, q[-1] + d * L + UP * .004, .020, rng, W, .9, 6)
            if k % 6 == 1:                                                                # a head going to seed
                for i in range((26, 8)[lod]): b = i * GA; p = q[-1] + d * L * rng.uniform(.2, .95); P.ribbon(g, arc(p, b, .3, -.9, rng.uniform(.03, .06), 2), (.006, .014)[lod], [hx('c8b088'), hx('efe2c4')], lambda t: W + .1 * t)
        for i in range((4, 2)[lod]):
            b = rng.uniform(0, TAU); L = rng.uniform(.8, 1.55); e1 = rng.uniform(-.9, 1.2); R = arc(c + pol(b) * .03 - UP * .25, b, rng.uniform(1.35, 1.53), e1, L, (6, 3)[lod], 2.6); c2 = mix(LC, rng); P.ribbon(g, R, (.0105, .017)[lod], [c2 * .4, c2 * .85, c2, c2 * 1.12], lambda t, L=L: (t * L / 1.6) ** 1.7 * .8, twist=rng.uniform(-1.2, 1.2), prof=lambda t: (1 - t ** 4))
    for k in range((9, 5)[lod]): a, o = disc(rng, .55, k, 9); pat(sn, pol(a) * o + UP * .01, rng.uniform(.10, .17), rng, 0., .22, 9)
    return out(g, sn)
def lotus(lod, seed=241):
    """winter lotus: broken stalks, hanging umbrella leaves and seed heads standing in the ice. y = 0 is the water"""
    if lod == 2: return lodfar('reeds_lotus_a', 3, .3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); n = (30, 25)[lod]; BR = ['5a4028', '6e5030', '4a3626', '7e6440']
    for k in range(n):
        a, o = disc(rng, 1.25, k, n); c = pol(a) * o; h = rng.uniform(.30, .85); la = rng.uniform(0, TAU); col = mix(BR, rng); q = arc(c - UP * .35, la, 1.52, rng.uniform(1.1, 1.45), h + .35, 4); kind = k % 4; w = .25
        if kind == 3: P.stick(g, q[::(1, 4)[lod]], .0095, .007, [col * .5, col], lambda t: t * w, (4, 3)[lod]); e, d = q[-1], unit(q[-1] - q[-2])
        else: b = q[-1] + pol(la, -.35) * .07; e = b + pol(la + rng.uniform(-.3, .3), rng.uniform(-1.4, -.8)) * h * rng.uniform(.35, .75); P.stick(g, np.vstack([q[::(1, 4)[lod]], [b, e]]), .0095, .006, [col * .5, col, col * 1.1], lambda t: t * w, (4, 3)[lod]); d = unit(e - b)
        if kind in (0, 1):                                                              # withered leaf folded like an umbrella
            m = (11, 7)[lod]; r = rng.uniform(.16, .26); nn = unit(d * .3 - UP); s = unit(np.cross(nn, A([1., .2, 0]))); u = np.cross(s, nn); th = np.arange(m) / m * TAU; z = 1 + .35 * np.cos(th * (2 + k % 3) + k) * rng.uniform(.8, 1.5) + .12 * np.cos(th * 5 + k * 2); D = s * np.cos(th)[:, None] + u * np.sin(th)[:, None]; V = np.vstack([[e], e + D * (r * .30 * z)[:, None] + nn * r * .22, e + D * (r * .46 * (.6 + .5 * z))[:, None] + nn * (r * 1.05 * (1 + .38 * np.sin(th * 3 + k)))[:, None]]); uv = X.uv('lotus', np.concatenate([[.5], .5 + .26 * np.cos(th), .5 + .49 * np.cos(th)]), np.concatenate([[.5], .5 + .26 * np.sin(th), .5 + .49 * np.sin(th)])); F = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [f for i in range(m) for f in ((1 + i, 1 + m + i, 1 + m + (i + 1) % m), (1 + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m))]
            g.add(V, F, uv, unit(np.vstack([[UP], D + UP * .4, D + UP * .1])), np.outer(np.concatenate([[1.1], .95 * z, .8 * (2 - z)]), SN * rng.uniform(.65, 1.05)), w + .1); pat(sn, e + UP * .006, r * .26, rng, w + .05, .5, (9, 7)[lod])
        elif kind in (2, 3):                                                            # seed head
            r = rng.uniform(.040, .055); dd = d if kind == 3 else unit(d + UP * .2); s = unit(np.cross(dd, A([1., .2, 0]))); u = np.cross(s, dd); m = (10, 6)[lod]; th = np.arange(m) / m * TAU; D = s * np.cos(th)[:, None] + u * np.sin(th)[:, None]; V = np.vstack([e + D * .010, e + D * r * .75 + dd * r * .7, e + D * r + dd * r * 1.25, [e + dd * r * 1.20]]); F = [f for i in range(2) for j in range(m) for f in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))] + [(2 * m + j, 2 * m + (j + 1) % m, 3 * m) for j in range(m)]; g.add(V, F, np.tile(P.WHITE, (len(V), 1)), unit(np.vstack([D, D, D + dd, [dd]])), np.vstack([np.tile(hx('4a3420'), (m, 1)), np.tile(hx('7a5c3c'), (m, 1)), np.tile(hx('a08058'), (m, 1)), [hx('6a4e32')]]) * rng.uniform(.8, 1.15), w + .05)
            if lod == 0: [P.berry(g, e + dd * r * 1.23 + (s * math.cos(j) + u * math.sin(j)) * r * (.58 if j < 5 else .2), r * .13, hx('2c1e14'), w + .05) for j in np.arange(0, 7) * 1.05]
            kind == 3 and pat(sn, e + dd * r * 1.25 + UP * .004, r * .80, rng, w + .05, .55, 8)
        pat(sn, c + UP * .004, rng.uniform(.045, .10), rng, 0., .16, (9, 6)[lod])            # collar of ice and snow around the stalk
    for k in range((5, 2)[lod]): a, o = disc(rng, 1.15, k * 2 + 1.4, 11); r = rng.uniform(.16, .24); fan(g, 'lotus', pol(a) * o + UP * .012, UP, r, SN * .8, 0., .06, 11, k, .2, 1., .10, rng); pat(sn, pol(a + .06) * o + UP * .02, r * .5, rng, 0., .22, 9)
    return out(g, sn)
def susuki(lod, seed=251):
    """a great stand of pampas grass: silver plumes above a fountain of straw"""
    if lod == 2: return lodfar('grass_susuki_a', 3, .12, 1.3)
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); heart = [(0, 0, 1.), (.50, .16, .86), (-.46, .26, .80), (-.12, -.50, .84), (.34, -.40, .70)]; SILK = ['fff8ea', 'f0e4cc', 'fffdf4', 'e4d4b4']
    for j, (x, y, s) in enumerate(heart):
        c = A([x, y, 0]); n = (44, 17)[lod]
        for k in range(n): a = k * GA + rng.uniform(-.4, .4); L = rng.uniform(.75, 1.45) * s; e1 = rng.uniform(-1.15, -.1) if k % 4 else rng.uniform(.5, 1.2); q = arc(c + pol(a) * .13 * math.sqrt(rng.random()) - UP * .05, a, rng.uniform(1.18, 1.50), e1, L, (5, 3)[lod], 1.9); cc = mix(P.DRY, rng); P.ribbon(g, q, (.0082, .017)[lod], [cc * .34, cc * .80, cc, cc * 1.15], lambda t, L=L: t ** 1.6 * L * .7, twist=rng.uniform(-.7, .7))
        m = ((9, 6)[lod] if j == 0 else (6, 4)[lod])
        for k in range(m): a = k * GA + j; H = rng.uniform(1.25, 1.75) * s; q = arc(c + pol(a) * .07 - UP * .05, a, 1.50, 1.18, H, 5); P.stick(g, q[::(1, 5)[lod]], .0055, .0036, [hx('8a7650') * .5, hx('b59a68'), hx('cdb484')], lambda t, H=H: (t * H / 1.8) ** 1.6 * .9); P.plume(g, q[-1], a + rng.uniform(-.4, .4), rng.uniform(.32, .44), rng, (H / 1.8) ** 1.6 * .9, lod, SILK, (24, 8)[lod], .85, (.0088, .013)[lod])
        for k in range((5, 2)[lod]): a = rng.uniform(0, TAU); pat(sn, c + pol(a) * rng.uniform(.15, .38) + UP * rng.uniform(.25, .62) * s, rng.uniform(.04, .075), rng, .25, .42, 7)
    drift(sn, .95, .07, rng, (16, 10)[lod]); return out(g, sn)
def bracken(lod, seed=261):
    """last autumn's bracken: rust-coloured fronds bowed under the snow"""
    if lod == 2: return lodfar('fern_bracken_a', 3, .15)
    rng = np.random.default_rng(seed); g, sn = G(.30), K.Buf(); n = (21, 15)[lod]
    for k in range(n):
        a, o = disc(rng, .62, k, n); az = a + rng.uniform(-.7, .7) + (math.pi if k % 3 == 0 else 0); L = rng.uniform(.75, 1.15); q = arc(pol(a) * o - UP * .04, az, rng.uniform(1.25, 1.45), rng.uniform(-.55, .1), L, 9, 1.35, rng.uniform(-.4, .4)); c = SN * rng.uniform(.75, 1.2) * (A([1., 1.05, .8]) if k % 4 else A([.72, 1.1, .7])); w = lambda t: float(t ** 1.6 * .5); P.stick(g, q[::(1, 3)[lod]], .0062, .002, [hx('4a2e1c'), hx('7a4e2c')], lambda t: t ** 1.6 * .5, (4, 3)[lod]); m = (9, 6)[lod]
        for i in range(m):
            t = lerp(.34, .95, i / (m - 1)); p, d = K.at(q, t); s = unit(np.cross(d, UP)); l = (L * .40 * (1 - (t - .34) / .70) ** .8 + .06) * (1, 1.2)[lod]
            for sg in (-1, 1): blade(g, 'bracken', p, unit(s * sg + d * .45 + UP * rng.uniform(-.12, .12)), l, l * .52, c * rng.uniform(.82, 1.15), w(t) + .06, droop=rng.uniform(.15, .45), fold=.10, seg=(1, 0)[lod], dark=.75, out=pol(az) + s * sg)
        blade(g, 'bracken', q[-2], q[-1] - q[-2], .16, .10, c, .5, droop=.4, seg=0)
        for t in ((.52, .72) if lod == 0 else (.6,)): p, _ = K.at(q, t + rng.uniform(-.06, .06)); rng.random() < .75 and pat(sn, p + UP * .012, rng.uniform(.055, .10), rng, w(t), .34, 7)
    drift(sn, .8, .05, rng, (14, 9)[lod]); return out(g, sn)

# ---------------------------------------------------------------- on the ground
def litter_a(lod, seed=271):
    """leaves of maple, oak and ginkgo blown over the snow"""
    rng = np.random.default_rng(seed); g, sn = G(.26), K.Buf(); n = (190, 90, 36)[lod]
    for k in range(n):
        a = k * GA + rng.uniform(-.6, .6); o = 1.18 * math.sqrt((k + .5) / n) * rng.uniform(.8, 1.1); c = rng.choice(['maple', 'maple', 'oak', 'oak', 'ginkgo', 'ivy1']); s = {'maple': .095, 'oak': .11, 'ginkgo': .08, 'ivy1': .08}[c] * rng.uniform(.75, 1.2) * (1, 1.15, 1.7)[lod]; p = pol(a) * o + UP * rng.uniform(.012, .035); t = mix(['ffffff', 'e8d8c0', 'c8b098'], rng); blade(g, c, p, pol(rng.uniform(0, TAU), rng.uniform(-.06, .30)), s, s * (.65 if c == 'oak' else 1.), t, 0., droop=rng.uniform(-.25, .30), fold=rng.uniform(-.12, .30), seg=(2 if k % 2 else 1, 0, 0)[lod], dark=.9, soft=.55)
    if lod == 0: [pat(sn, pol(k * GA) * 1. * math.sqrt((k + .5) / 12) + UP * .012, rng.uniform(.03, .06), rng, 0., .35, 7) for k in range(12)]
    return out(g, sn)
def pinecone(g, p, d, L, lod, rng):
    d = unit(A(d, float)); s = unit(np.cross(d, UP) + 1e-4); u = np.cross(s, d); m = (9, 5)[min(lod, 1)]; t = A([0, .12, .35, .65, .88, 1.]) if lod == 0 else A([0, .3, .75, 1]); R = L * .36 * np.sin(np.pi * np.clip(t * .86 + .09, 0, 1)) ** .75; th = np.arange(m + 1) / m * TAU; D = s * np.cos(th)[:, None] + u * np.sin(th)[:, None]; V = (A(p) + d * (t * L)[:, None])[:, None] + D[None] * R[:, None, None]; w = m + 1; k = len(t); F = [f for i in range(k - 1) for j in range(m) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]; N = np.tile(D, (k, 1)) + UP * .25; g.add(V.reshape(-1, 3), F, X.uv('cone', np.tile(np.linspace(.03, .97, w), k), np.repeat(t * .94 + .03, w)), unit(N), np.tile(np.outer(.75 + .35 * D[:, 2], SN), (k, 1)), 0.)
def litter_b(lod, seed=281):
    """under the pines: cones, twigs and fallen tufts of needles"""
    rng = np.random.default_rng(seed); g, sn = G(.26), K.Buf()
    for k in range((17, 11, 0)[lod]): a, o = disc(rng, .92, k, 17); q = K.path(pol(a) * o + UP * .018, rng.uniform(0, TAU), .04, rng.uniform(.22, .62), 5, rng, -.03, .16); q[:, 2] = np.clip(q[:, 2], .008, .05); r = rng.uniform(.005, .011); P.stick(g, q[::(1, 2)[lod]], r, r * .4, [hx('4a382c'), hx('7a6250')], lambda t: 0 * t, (4, 3)[lod]); lod == 0 and [P.stick(g, [K.at(q, t)[0], K.at(q, t)[0] + pol(rng.uniform(0, 6), .3) * .10], r * .5, r * .2, [hx('5a4636'), hx('7a6250')], lambda s: 0 * s) for t in (.45, .75)]
    for k in range((13, 9, 5)[lod]): a, o = disc(rng, .88, k, 13); c = pol(a + 1) * o; L = rng.uniform(.065, .095) * (1, 1, 1.6)[lod]; pinecone(g, c + UP * L * .30, pol(rng.uniform(0, 6), rng.uniform(-.15, .5)), L, lod, rng); k % 3 == 0 and lod < 2 and pat(sn, c + UP * L * .62, L * .35, rng, 0., .5, 6)
    for k in range((130, 60, 0)[lod]):                                                    # brown needles, in pairs
        a = rng.uniform(0, TAU); q = pol(a) * 1.05 * math.sqrt(rng.random()) + UP * rng.uniform(.006, .02); b = rng.uniform(0, TAU); c = mix(['8a6444', 'a07a54', '6e4e36'], rng)
        for sg in (-1, 1)[:2 - lod]: P.ribbon(g, A([q, q + pol(b + sg * .12) * .06 + UP * .006, q + pol(b + sg * .16) * .12]), (.0022, .005)[lod], [c * .8, c, c * 1.1], lambda t: 0 * t)
    for k in range((11, 9, 8)[lod]): a, o = disc(rng, 1.0, k, 11); s = rng.uniform(.16, .26) * (1, 1.1, 1.5)[lod]; blade(g, 'tuft0', pol(a) * o + UP * rng.uniform(.012, .03), pol(rng.uniform(0, 6), .04), s, s, mix(['ffffff', 'e8b070', 'd09050', 'c8d8a0'], rng) * 1.1, 0., droop=.0, fold=.04, seg=(1, 0, 0)[lod], soft=.6, dark=.8)
    return out(g, sn)
def sprouts(lod, seed=291):
    """fukinoto (butterbur buds) and first shoots of grass around melted earth"""
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf()
    if lod == 2: return lodfar('grass_sprouts_a', 2)
    n = (13, 9)[lod]
    for k in range(n):
        a, o = disc(rng, .66, k, n); c = pol(a) * o; r = rng.uniform(.030, .050); h = r * rng.uniform(1.6, 2.4); dome(g, 'moss', c - UP * .03, .14, .12, .05, A([.60, .45, .36]), 0., 8, 2, a, seed=k, dark=.5); dome(g, 'moss', c, r * .62, r * .62, h * .8, A([2.0, 1.8, 1.2]), 0., (7, 5)[lod], 2, dark=.8)
        for ring in range((3, 2)[lod]):
            for i in range(5): b = i * TAU / 5 + ring * .6 + k; L = h * (1.05 - .1 * ring); blade(g, 'petal', c + pol(b) * r * .45 - UP * .01, pol(b, 1.0 + .15 * ring), L, r * 1.35, hx(['8fae4a', 'a8c25c', 'c0d078'][ring]) * rng.uniform(.8, 1.15), .03, droop=-.35 + .22 * (2 - ring), fold=-.18, seg=(2, 1)[lod], dark=.55)
    for k in range((130, 50)[lod]): a = rng.uniform(0, TAU); o = .78 * math.sqrt(rng.random()); L = rng.uniform(.05, .13); c = mix(['7fa03c', '98b84c', '5f8034', 'b0a860'], rng); P.ribbon(g, arc(pol(a) * o - UP * .01, rng.uniform(0, 6), 1.45, rng.uniform(.3, 1.2), L, 2), (.0036, .007)[lod], [c * .6, c, c * 1.2], lambda t: t * .15)
    for k in range((9, 5)[lod]): a, o = disc(rng, .8, k * 1.7 + 1, 15); pat(sn, pol(a + .5) * o, rng.uniform(.07, .14), rng, 0., .26, 9)
    return out(g, sn)

# ---------------------------------------------------------------- pots and gate pines
def soil(g, sn, r, z, rng, lod, moss_=True): dome(g, 'moss', A([0, 0, z]), r, r, .035, SN if moss_ else A([.5, .38, .3]), 0., (14, 8)[lod], (3, 2)[lod], seed=1, lo=0., dark=.55); [pat(sn, pol(a) * r * .60 + UP * (z + .018), r * s, rng, 0., .34, 9) for a, s in ((2.2, .42), (-.6, .30))]
def rope(g, q, r, lod, col='a89068'): c = hx(col); n = len(q); P.stick(g, A(q), r, r, [c * (.75 + .4 * (i % 2)) for i in range(max(2, n if lod == 0 else 2))], lambda t: 0 * t, (6, 4)[min(lod, 1)])
def padcloud(g, sn, c, rx, ry, rng, lod, wd, n=22, s=.12):
    dome(g, 'inner', A(c), rx * .8, ry * .8, rx * .28, A([.6, .85, .65]), wd, (8, 6)[lod], 2, lo=-.5, tile=.62, up=.02, dark=.4)
    for k in range(n if lod == 0 else n // 2):
        t = (k + .5) / (n if lod == 0 else n // 2); a = k * GA; o = math.sqrt(t); p = A(c) + pol(a) * A([rx, ry, 0]) * o + UP * rx * .25 * (1 - o * o); d = unit(UP * lerp(1.2, .35, o) + pol(a) * o * 1.1); l = s * rng.uniform(.85, 1.15) * (1, 1.25)[lod]
        for j in range(2 if k % 2 == 0 and lod == 0 else 1): blade(g, 'tuft0', p - d * l * .35, d, l, l, SN * lerp(1.15, .8, o) * rng.uniform(.88, 1.12), wd, up=unit(np.cross(pol(a + 1.57 + j * 1.57), d)), droop=.05, fold=0, seg=0, out=pol(a), soft=.2, dark=.6)
    pat(sn, A(c) + UP * (rx * .25 + s * .42), rx * .55, rng, wd, .36, (10, 7)[lod]); pat(sn, A(c) + A([rx * .45, -ry * .3, rx * .16 + s * .38]), rx * .28, rng, wd, .4, 7)
def pot_bonsai(lod, seed=301):
    """a very old small pine in tray of dark glaze"""
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); L = min(lod, 1); n = (20, 12)[L]; lathe(g, 'glaze1', [(.17, -.02), (.175, .03), (.205, .05), (.235, .13), (.25, .19), (.262, .20), (.262, .222)], n, rep=2); [P.berry(g, pol(a) * .16 + UP * .0, .035, hx('8a6a4c'), 0.) for a in (.8, 2.4, 3.9, 5.5)]; soil(g, sn, .225, .195, rng, L)
    q = K.smooth(A([[-.07, .02, .18], [-.05, .02, .28], [.04, .0, .38], [.07, -.02, .48], [-.02, .0, .58], [-.05, .01, .70], [.0, 0, .80]]), np.ones(7), .04 if L == 0 else .15)[0]; P.stick(g, q, .046, .013, [hx('3e342e'), hx('62544a'), hx('70625a')], lambda t: t * .05, (9, 5)[L]); lod == 0 and [P.stick(g, [[-.07 + .02 * math.cos(a), .02 + .02 * math.sin(a), .24], [-.07 + .13 * math.cos(a), .02 + .13 * math.sin(a), .19]], .022, .008, [hx('4a3e38')] * 2, lambda t: 0 * t, 5) for a in (.3, 2., 3.6, 5.)]
    for t, a, l, rx in ((.38, .1, .22, .15), (.55, math.pi + .3, .22, .15), (.66, -1.0, .13, .12), (.78, .5, .16, .12), (.86, math.pi - .5, .13, .10), (1., 0, 0, .13)): p, _ = K.at(q, t); e = p + pol(a, .12) * l; l and P.stick(g, [p, lerp(p, e, .5) - UP * .012, e], .014, .007, [hx('5a4c44')] * 2, lambda s: .05 + 0 * s, (5, 3)[L]); padcloud(g, sn, e + UP * .015, rx, rx * .85, rng, L, .10, 20, .105)
    return out(g, sn)
def branchwork(g, sn, base, rng, lod, H, bloom, wd):
    tips = []
    def grow(p, a, e, L, r, d):
        q = K.path(p, a, e, L, 5, rng, .1, .16); P.stick(g, q[::(1, 2)[min(lod, 1)]], r, r * .6, [hx('3a2a26'), hx('5e463c')], lambda t: wd + 0 * t, (5, 3)[min(lod, 1)] if r > .006 else 3); tips.append(q)
        if d < 3: [grow(K.at(q, t)[0], a + s * rng.uniform(1.0, 1.8), rng.uniform(.25, .95) if s != .3 else 1.15, L * rng.uniform(.60, .80), r * .62, d + 1) for t, s in ((.60, 1), (.95, -1), (.98, .3))[:3 if d < 2 else 2]]
    grow(base, 2.6, 1.25, H * .42, .026, 0); C = [hx('c9284e'), hx('de5a80'), hx('f0a0b8')]
    for i, q in enumerate(tips):
        for t in np.linspace(.35, 1, (3, 2)[min(lod, 1)]):
            if rng.random() < .80: p, d = K.at(q, t); nn = unit(pol(rng.uniform(0, 6)) + A([0, -.5, .3])); r = rng.uniform(.022, .030) * (1, 1.5)[min(lod, 1)]; fan(g, 'blossom', p + nn * .006, nn, r, C[i % 3 if i % 5 else 1] * 1.25, wd + .05, .30, (5, 5)[min(lod, 1)], rng.uniform(0, 6))
            if lod == 0 and rng.random() < .5: P.berry(g, K.at(q, t * .8)[0] + UP * .006, .0065, C[0] * .8, wd)
        if i % 5 == 1: pat(sn, K.at(q, .5)[0] + UP * .010, .026, rng, wd, .5, 6)
def pot_plum(lod, seed=311):
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); L = min(lod, 1); lathe(g, 'glaze0', [(.115, -.02), (.12, .02), (.155, .07), (.19, .15), (.205, .23), (.20, .29), (.215, .305), (.215, .325)], (20, 12)[L], rep=2); soil(g, sn, .185, .295, rng, L); branchwork(g, sn, A([.03, 0, .30]), rng, lod, 1.0, 1, .15); return out(g, sn)
def pot_bamboo(lod, seed=321):
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); L = min(lod, 1); lathe(g, 'glaze1', [(.13, -.02), (.135, .02), (.16, .10), (.185, .24), (.19, .34), (.205, .36), (.205, .385)], (20, 12)[L], rep=2); soil(g, sn, .175, .355, rng, L)
    for k in range(6):
        a, o = disc(rng, .10, k, 6); h = rng.uniform(.65, 1.05); q = arc(pol(a) * o + UP * .34, a, 1.52, 1.35, h, 7); c = hx('6f8a3e') * rng.uniform(.8, 1.2); P.stick(g, q[::(1, 7)[L]], .0095, .005, [c * (.8 if i % 2 else 1.1) for i in range((8, 2)[L])], lambda t: t ** 1.5 * .4, (5, 3)[L])
        for i in range((9, 5)[L]): t = lerp(.35, 1, i / (8, 4)[L]); p, _ = K.at(q, t); b = i * GA + k; s = rng.uniform(.17, .25) * (1, 1.25)[L]; blade(g, 'bamboo', p, pol(b, rng.uniform(.1, .7)), s, s, SN * rng.uniform(.8, 1.2), t ** 1.5 * .4 + .12, droop=rng.uniform(.3, .7), seg=(2, 0)[L]); i % 5 == 2 and pat(sn, p + pol(b, .3) * s * .5, .035, rng, t * .4 + .1, .35, 6)
    return out(g, sn)
def kadomatsu(lod, seed=331):
    """the gate pines of the new year: three bamboo cut on the slant, pine, plum and nanten in a straw jacket"""
    rng = np.random.default_rng(seed); g, sn, st = G(), K.Buf(), K.Buf(); L = min(lod, 1); n = (18, 10)[L]
    th = np.arange(n + 1) / n * TAU; R = [(.235, -.02), (.25, .10), (.245, .24), (.25, .42), (.262, .50), (.20, .505)]; V = np.stack([np.outer([r for r, _ in R], np.cos(th)), np.outer([r for r, _ in R], np.sin(th)), np.repeat(A([[z] for _, z in R]), n + 1, 1)], -1).reshape(-1, 3); w = n + 1; F = A([f for i in range(5) for j in range(n) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); D = np.stack([np.cos(th), np.sin(th), 0 * th], -1); N = np.vstack([D, D, D, D, unit(D + UP * .3), np.tile(UP, (w, 1))]); st.add(V, F, np.stack([np.repeat([z for _, z in R], w), np.tile(th * .25, 6)], -1), N, np.outer(np.repeat([.45, .8, 1, .95, 1.05, .35], w), STRAW), 0.)
    for z in (.115, .15, .33, .365): rope(g, [pol(t) * .258 + UP * z for t in np.linspace(0, TAU, (17, 9)[L])], .013, L)
    for s in (-1, 1): rope(g, [A([0, -.265, .35]), A([s * .06, -.30, .39]), A([s * .10, -.29, .34]), A([.01 * s, -.275, .335]), A([s * .07, -.29, .22])], .010, L)
    if lod == 0: [P.ribbon(g, arc(pol(k * GA) * .255 + UP * .0, k * GA, -.2, -.8, .07, 2), .008, [hx('b8a078'), hx('cdb68c')], lambda t: 0 * t) for k in range(26)]
    for x, y, h in ((0, .05, 1.62), (-.085, -.045, 1.36), (.085, -.045, 1.16)):
        r = .056; m = (14, 8)[L]; tt = np.arange(m + 1) / m * TAU; zs = [.40]; z = .40
        while z + .30 < h - .22: z += .30; zs += [z - .012, z, z + .012]
        zs += [h - .16]; rs = [r] + [r * k for i in range((len(zs) - 2) // 3) for k in (1., 1.10, 1.)] + [r]; ring = [np.stack([x + np.cos(tt) * rr, y + np.sin(tt) * rr, np.full(m + 1, zz)], -1) for zz, rr in zip(zs, rs)]; cut = lambda q, d=0.: h - .16 - np.sin(tt) * 0 + (np.sin(tt) * .5 + .5) * .20 + d; ring.append(np.stack([x + np.cos(tt) * r, y + np.sin(tt) * r, cut(0)], -1)); V = np.vstack(ring); k = len(ring); w = m + 1; F = A([f for i in range(k - 1) for j in range(m) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); D = np.stack([np.cos(tt), np.sin(tt), 0 * tt], -1); gr = hx('5f7a3e') * rng.uniform(.9, 1.1); C = np.vstack([np.tile(gr * (1.35 if 0 < i < k - 2 and i % 3 == 2 else .62 if 0 < i < k - 2 and i % 3 == 1 else .85 if i == 0 else 1.), (w, 1)) for i in range(k)]); g.add(V, F, np.tile(P.WHITE, (len(V), 1)), np.tile(D, (k, 1)), C * lerp(.45, 1., ss(.4, .75, V[:, 2]))[:, None], 0.)
        nc = unit(A([0, -.20, .112])); o_ = np.stack([x + np.cos(tt) * r, y + np.sin(tt) * r, cut(0)], -1); i_ = np.stack([x + np.cos(tt) * r * .70, y + np.sin(tt) * r * .70, h - .16 + (np.sin(tt) * .70 * .5 + .5) * .20], -1); dn = i_ - UP * .06; V = np.vstack([o_, i_, i_, dn, [[x, y, h - .10]]]); F = [f for a, b in ((0, 1), (2, 3)) for j in range(m) for f in ((a * w + j, a * w + j + 1, b * w + j + 1), (a * w + j, b * w + j + 1, b * w + j))] + [(3 * w + j, 3 * w + j + 1, 4 * w) for j in range(m)]; g.add(V, F, np.tile(P.WHITE, (len(V), 1)), unit(np.vstack([np.tile(nc, (2 * w, 1)), -D + UP * .1, -D + UP * .1, [UP]])), np.vstack([np.tile(hx('e8dcae'), (2 * w, 1)), np.tile(hx('b8a870'), (w, 1)), np.tile(hx('4a4022'), (w + 1, 1))]), 0.); pat(sn, [x, y + .040, h + .022], .026, rng, 0., .6, 7)
    for k in range((40, 20)[L]): a = k * GA; o = rng.uniform(.10, .20); s = rng.uniform(.26, .40) * (1 if a % TAU > math.pi else 1.15); d = unit(pol(a) * rng.uniform(.5, 1.0) + UP * rng.uniform(.6, 1.2)); [blade(g, 'tuft%d' % (k % 4 == 0), pol(a) * o + UP * .46, d, s, s, SN * rng.uniform(.8, 1.2), .08, up=unit(np.cross(pol(a + 1.57 + j * 1.5), d)), droop=.05, fold=0, seg=0, out=pol(a), soft=.2) for j in range(2 if lod == 0 else 1)]
    for k in range(5): a = -math.pi / 2 + (k - 2) * .55; blade(g, 'nandina%d' % (k % 2), pol(a) * .16 + UP * .46, pol(a, .75), .30, .28, SN * 1.1, .1, droop=.5, seg=1)
    for b in (-2.0, -1.0):
        for j in range((20, 8)[L]): P.berry(g, pol(b) * .25 + UP * .56 + pol(j * GA, rng.uniform(-.6, .8)) * .045, (.0125, .02)[L], hx('cf2018') * rng.uniform(.8, 1.2), .08, lod == 0)
    q = K.path(A([.12, -.06, .45]), -.5, 1.05, .62, 6, rng, .15, .12); P.stick(g, q, .009, .004, [hx('3a2a26'), hx('5e463c')], lambda t: t * .1, 4); [fan(g, 'blossom', K.at(q, t)[0] + pol(i * 2.2) * .012, unit(pol(i * 2.2) + A([0, -.8, .3])), .024, (SN * 1.05, hx('de5a80') * 1.3)[i % 2], .1, .3, 5, i) for i, t in enumerate(np.linspace(.3, 1, 9))]
    for k in range((9, 6)[L]): a = k * GA + 1; pat(sn, pol(a) * .22 + UP * rng.uniform(.56, .66), rng.uniform(.05, .08), rng, .06, .42, 8)
    drift(sn, .40, .05, rng, 12); return out(g, sn, st)

# ---------------------------------------------------------------- winter care of the garden trees
def komomaki(lod, seed=341):
    """belt of woven straw around a pine trunk (inner radius .36 at a height of .85 to 1.4 m): fits pine_a, shift it by the lean of the trunk"""
    rng = np.random.default_rng(seed); g, sn, st = G(), K.Buf(), K.Buf(); L = min(lod, 1); n = (26, 12)[L]; th = np.arange(n + 1) / n * TAU; w = n + 1; R = [(.375, .84), (.395, .90), (.385, 1.02), (.40, 1.14), (.385, 1.27), (.40, 1.36), (.41, 1.42), (.36, 1.42)]; wob = lambda i: 1 + .025 * np.sin(th * 3 + i) + .018 * np.sin(th * 7 + i * 2); V = np.vstack([np.stack([np.cos(th) * r * wob(i), np.sin(th) * r * wob(i), np.full(w, z)], -1) for i, (r, z) in enumerate(R)]); F = A([f for i in range(len(R) - 1) for j in range(n) for f in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]); D = np.stack([np.cos(th), np.sin(th), 0 * th], -1); st.add(V, F, np.stack([np.repeat([z for _, z in R], w) * 1., np.tile(th * .39, len(R))], -1), np.vstack([unit(D + UP * k) for k in (-.3, .1, .1, 0, 0, .1, .4, 1.)]), np.outer(np.repeat([.6, .85, .72, 1, .74, .95, 1.05, .5], w) * (.92 + .08 * np.sin(np.tile(th, len(R)) * 26)), STRAW), 0.)
    for z, r in ((1.02, .394), (1.045, .398), (1.265, .394), (1.29, .398)): rope(g, [pol(t) * r + UP * (z + .006 * math.sin(t * 3)) for t in np.linspace(0, TAU, (22, 10)[L])], .0125, L, '927a54')
    for z in (1.03, 1.275):
        for s in (-1, 1): rope(g, [A([0, -.40, z]), A([s * .055, -.445, z + .035]), A([s * .09, -.43, z - .02]), A([s * .015, -.415, z - .008]), A([s * .05, -.43, z - .13])], .0095, L, '927a54')
    for k in range((110, 34)[L]): a = k * GA; lo = k % 2; c = mix(['cdb68c', 'b8a078', 'a08a66'], rng); P.ribbon(g, arc(pol(a) * .385 + UP * (.86 if lo else 1.40), a, -1.2 if lo else 1.25, -1.5 if lo else rng.uniform(.6, 1.2), rng.uniform(.05, .12), 2), (.006, .014)[L], [c * .7, c, c * 1.1], lambda t: t * .06)
    for k in range((9, 5)[L]): a = k * TAU / 9 + rng.uniform(-.2, .2); pat(sn, pol(a) * .395 + UP * 1.425, rng.uniform(.05, .085), rng, 0., .5, 8)
    return out(g, sn, st)
def tent(g, sn, top, R, z0, n, lod, r, rng, sag=.03, yring=True):
    """ropes from the head of a pole down to a ring"""
    H = A([0, 0, top]); ends = []
    for k in range(n): a = k / n * TAU + .1; e = pol(a) * R * rng.uniform(.97, 1.03) + UP * (z0 + rng.uniform(-.05, .05)); ends.append(e); q = [H, lerp(H, e, .5) - UP * sag * R, e] if lod < 2 else [H, e]; P.stick(g, q, r, r, [hx('b8a078'), hx('a08a66')], lambda t: np.sin(t * math.pi) * .05, 3)
    if yring: P.stick(g, A(ends + ends[:1]), r * 1.5, r * 1.5, [hx('a08a66')] * 2, lambda t: 0 * t, (4, 3)[min(lod, 1)])
    P.stick(g, [H - UP * .10, H + UP * .06], .055 * (r / .009) ** .5, .05 * (r / .009) ** .5, [hx('a08a66'), hx('b8a078')], lambda t: 0 * t, (8, 5)[min(lod, 1)])
    for k in range((30, 12, 6)[lod]): a = k * GA; c = mix(['cdb68c', 'b8a078', 'dcc8a0'], rng); P.ribbon(g, arc(H + UP * .03, a, 1.45, rng.uniform(.6, 1.35), rng.uniform(.16, .30) * (r / .009) ** .4, 2), (.008, .018, .03)[lod], [c * .7, c, c * 1.1], lambda t: t * .05)
    pat(sn, H + UP * .08, .07 * (r / .009) ** .5, rng, 0., .8, 8)
def yukitsuri(lod, seed=351):
    """cone of ropes that holds the branches of a whole pine under the snow: stand it on a pine_b (centre on its crown)"""
    rng = np.random.default_rng(seed); g, sn = G(), K.Buf(); P.stick(g, [[0, 0, -.2], [.02, 0, 4], [0, 0, 8.5]], .060, .040, [hx('8a7a50') * .7, hx('a8965c'), hx('b8a86c')], lambda t: 0 * t, (8, 5, 4)[lod]); tent(g, sn, 8.35, 3.05, 2.0, (36, 26, 18)[lod], lod, (.0095, .013, .019)[lod], rng)
    if lod < 2: [pat(sn, pol(k * TAU / 14) * 3.05 + UP * 2.03, .05, rng, 0., .5, 6) for k in range(14)]
    return out(g, sn)
def yukitsuri_s(lod, seed=361):
    """small one: a clipped azalea under its own tent"""
    rng = np.random.default_rng(seed); b = P.bush([(0, 0, .74, .72, .98)], lod, 9); g, sn = G(), b['snow_cap']; P.stick(g, [[0, 0, .6], [0, 0, 2.40]], .026, .020, [hx('a8965c'), hx('b8a86c')], lambda t: 0 * t, (7, 5, 4)[lod]); tent(g, sn, 2.32, .98, .05, (20, 16, 12)[lod], lod, (.0065, .009, .014)[lod], rng, .015); return {'leaf_plants': b['leaf_plants'], MAT: g, 'snow_cap': sn}

MODELS = dict(grass_sasa_a=sasa, grass_sasa_b=lambda l: sasa(l, .72, (.55, 1.05), 62, 105, 'grass_sasa_b', .26), bush_camellia_a=camellia, shrub_nandina_a=nandina, bush_yatsude_a=yatsude, bush_aoki_a=aoki, bush_row_a=hedge, bush_pine_a=dwarfpine, grass_moss_a=moss, fern_ivy_wall_a=ivy,
              flower_hydrangea_a=hydrangea, flower_chrysanthemum_a=mums, flower_fukujuso_a=fukujuso, flower_narcissus_a=narcissus, flower_peony_a=peony, reeds_cattail_a=cattail, reeds_lotus_a=lotus, grass_susuki_a=susuki, fern_bracken_a=bracken, grass_litter_a=litter_a, grass_litter_b=litter_b, grass_sprouts_a=sprouts,
              shrub_pot_bonsai_a=pot_bonsai, shrub_pot_plum_a=pot_plum, shrub_pot_bamboo_a=pot_bamboo, shrub_kadomatsu_a=kadomatsu, shrub_komomaki_a=komomaki, shrub_yukitsuri_a=yukitsuri, bush_yukitsuri_a=yukitsuri_s)
CARDS = 'grass_sasa_a grass_sasa_b shrub_nandina_a bush_yatsude_a bush_aoki_a bush_pine_a fern_ivy_wall_a flower_hydrangea_a flower_chrysanthemum_a flower_fukujuso_a flower_narcissus_a flower_peony_a reeds_cattail_a reeds_lotus_a grass_susuki_a fern_bracken_a grass_sprouts_a'.split()
X.CELLS += CARDS
def boxcol(r, z1, n=8): th = np.arange(n) / n * TAU; V = np.vstack([np.stack([np.cos(th) * r, np.sin(th) * r, np.full(n, z)], -1) for z in (-.1, z1)] + [[[0, 0, -.1], [0, 0, z1]]]); F = [f for i in range(n) for f in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i), ((i + 1) % n, i, 2 * n), (n + i, n + (i + 1) % n, 2 * n + 1))]; return V, A(F)
COL = dict(shrub_pot_bonsai_a=(.26, .24), shrub_pot_plum_a=(.21, .33), shrub_pot_bamboo_a=(.2, .39), shrub_kadomatsu_a=(.27, 1.3))
GAIN = {'grass_susuki_a': 1.45, 'reeds_cattail_a': 1.25, 'reeds_lotus_a': 1.2}                 # far pictures of thin dark-based plants, brightened to match the near models
TWO = {'shrub_pot_bonsai_a', 'shrub_pot_plum_a', 'shrub_pot_bamboo_a', 'shrub_kadomatsu_a', 'shrub_komomaki_a'}          # small things: two LODs are enough
