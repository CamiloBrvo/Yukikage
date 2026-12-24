"""What lies on open snow -> public/models/ground.glb : rice stubble, field dykes, animal tracks, fallen boughs. Placed by blender/level_fill.py.
OUTG=<folder> Blender -b --factory-startup -P blender/ground.py [-- show]      writes the GLB into OUTG (check and pack it there, then move it), renders with `show`"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, common as C
PI = math.pi; OUT = os.environ.get('OUTG', C.MODELS); C.MODELS = OUT


class Mesh:
    """triangles gathered per material: points in Blender axes (z up, front = -y), colour and uv per point"""
    def __init__(self): self.p = {}
    def add(self, mat, P, F, col, uv=None):
        d = self.p.setdefault(mat, [[], [], [], [], 0]); P = np.asarray(P, float); col = np.broadcast_to(np.asarray(col, float), (len(P), 3)); s = C.SHARED[mat][1]
        d[0].append(P); d[1].append(np.asarray(F, int) + d[4]); d[2].append(col); d[3].append(np.asarray(uv, float) if uv is not None else np.c_[P[:, 0], P[:, 1] + P[:, 2]] / s); d[4] += len(P)
    def obj(self, name, smooth=True):
        root = None; obs = []
        for m, (P, F, K, U, n) in self.p.items():
            P, F, K, U = map(np.concatenate, (P, F, K, U)); a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-7; F = F[ok]
            me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); me.materials.append(C.mat(m)); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', U[li].ravel()); at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.c_[K[li], np.ones(len(li))].ravel()); me.color_attributes.active_color = at
            me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); obs.append(o)
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        root = obs[0]; root.name = name; root.data.name = name; return root


def tube(g, mat, X, R, n, col, tip=True, jag=None):
    X = np.asarray(X, float); R = np.broadcast_to(R, len(X)); T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; ref = np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0]); u = np.cross(T, ref); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(T, u); a = np.arange(n) / n * 2 * PI
    P = (X[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None])).reshape(-1, 3); K = np.repeat(np.asarray(col, float).reshape(-1, 3) if np.ndim(col) > 1 else np.tile(col, (len(X), 1)), n, 0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; s = C.SHARED[mat][1]
    F = [f for i in range(len(X) - 1) for j in range(n) for f in ((i * n + j, (i + 1) * n + j, i * n + (j + 1) % n), (i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n))]; U = np.c_[np.repeat(L, n) / s, np.tile(np.arange(n) / n, len(X)) * .3]
    if tip: k = len(P); P = np.r_[P, [X[-1] + T[-1] * R[-1] * .4]]; K = np.r_[K, [K[-1] * 1.25]]; U = np.r_[U, [U[-1]]]; F += [((len(X) - 1) * n + j, k, (len(X) - 1) * n + (j + 1) % n) for j in range(n)]
    g.add(mat, P, F, K, U)


def dome(g, x, y, rx, ry, h, n=8, rings=((.62, .72), (1, -.05)), col=(1, 1, 1), mat='snow_cap', rng=None):
    P = [(x, y, h)]; F = []; w = 1 + (rng.uniform(-.14, .14, n) if rng is not None else np.zeros(n))
    for r, z in rings: P += [(x + rx * r * w[i] * math.cos(i / n * 2 * PI), y + ry * r * w[i] * math.sin(i / n * 2 * PI), h * z if z > 0 else z) for i in range(n)]
    F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(rings) - 1): a, b = 1 + k * n, 1 + (k + 1) * n; F += [f for i in range(n) for f in ((a + i, b + i, a + (i + 1) % n), (a + (i + 1) % n, b + i, b + (i + 1) % n))]
    g.add(mat, P, F, col)


STRAW = np.array([[1.02, .86, .58], [.86, .70, .46], [1.12, .98, .70], [.70, .58, .42]])
def stubble(seed, lod, miss):
    """four rows cut a hand above the ground; every tuft stands in a small cup of snow"""
    rng = np.random.default_rng(seed); g = Mesh()
    for r in range(4):
        y0 = -1.08 + r * .72; bow = rng.uniform(-.04, .04)
        for k in range(11):
            x, y = -1.36 + k * .272 + rng.uniform(-.035, .035), y0 + bow * math.sin(k * .6) + rng.uniform(-.03, .03); gone = rng.random() < miss; hh = rng.uniform(.13, .23); c = STRAW[rng.integers(4)] * rng.uniform(.8, 1.1); st = rng.uniform(0, 6.28, 9); ln = rng.uniform(.6, 1.1, 9); bent = rng.random(9)
            if gone: continue
            if lod == 0:
                dome(g, x, y, .20, .15, .045, 7, ((.55, .75), (1, -.05)), (.97, .98, 1), rng=rng)
                for i in range(6):
                    d = np.array([math.cos(st[i]), math.sin(st[i]), 0]); b = np.array([x, y, -.04]) + d * .034 * (.4 + (i % 3) * .4); lean = .30 if bent[i] > .22 else 1.5; q = b + d * .02 + np.array([0, 0, .04 + hh * ln[i] * (.62 if lean > 1 else 1)]) + d * hh * lean * .35 * ln[i]
                    X = [b, q] if lean < 1 else [b, (b + q) / 2 + np.array([0, 0, hh * .3]), q]; tube(g, 'straw', X, .0095, 3, np.array([c * .50, c * 1.05] if lean < 1 else [c * .5, c, c * .9]))
            else:
                w = .075 if lod == 1 else .10
                for a in ((.3, 1.9) if lod == 1 else (.3,)):
                    if lod == 2 and k % 2: continue
                    a += st[0]; d = np.array([math.cos(a), math.sin(a) * (1 if lod == 1 else .3), 0]) * w; P = [np.array([x, y, -.03]) - d * .6, np.array([x, y, -.03]) + d * .6, np.array([x, y, hh]) + d * 1.1, np.array([x, y, hh * .8]) - d * 1.1]; g.add('straw', P, [(0, 1, 2), (0, 2, 3)], [c * .5, c * .5, c, c])
                if lod == 1: dome(g, x, y, .20, .15, .045, 5, ((1, -.05),), (.97, .98, 1))
    return g


def fn(x, y, s=0):
    """a slow, smooth noise"""
    return (math.sin(x * 2.1 + s) * math.cos(y * 3.3 + s * 1.7) + .6 * math.sin(x * 4.7 + y * 2.9 + s * 2.3) + .35 * math.sin(x * 9.1 - y * 7.3 + s)) / 1.95
def dyke(lod, seed=5, ends=False):
    """earth bund between two paddies: snow on its back, brown earth and dead grass on the lee side. Chains every 3 m"""
    rng = np.random.default_rng(seed); g = Mesh(); nx, ny = ((30, 12) if lod == 0 else (8, 5)); L = 3.16
    def prof(x, t, r):                               # t -1 .. 1 across; the ends are the same, so that pieces join
        e = min(1, (L / 2 - abs(x)) * 2.4); wob = fn(x, t * .4, 2) * e; w = .74 + .10 * wob; hh = .27 + .07 * wob + .025 * fn(x * 2.3, t * 2, 7) * e; y = t * w + .10 * fn(x * .7, 0, 4) * e; z = hh * (.5 + .5 * math.cos(PI * min(1, abs(t)))) ** (.75 if t > 0 else 1.0); k = min(1, (L / 2 - abs(x)) / .85) if ends else 1; k = k * k * (3 - 2 * k); return y * (.35 + .65 * k), z * r * k - .06 * (1 - k)
    def sheet(mat, t0, t1, r, off, col, edge=None):
        P, K = [], []
        for i in range(nx + 1):
            x = -L / 2 + L * i / nx; e = min(1, (L / 2 - abs(x)) * 2.4); hi = t1 + (edge(x) * e if edge else 0)
            for j in range(ny + 1): t = t0 + (hi - t0) * j / ny; y, z = prof(x, t, r); lip = off * (1 if not edge or j < ny else -.6); P.append((x, y, z + lip - (.07 if abs(t) > .985 else 0))); K.append(np.array(col) * (.72 + .28 * min(1, z / .2)))
        F = [f for i in range(nx) for j in range(ny) for f in ((i * (ny + 1) + j, (i + 1) * (ny + 1) + j, i * (ny + 1) + j + 1), (i * (ny + 1) + j + 1, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1))]; g.add(mat, P, F, K)
    sheet('moss', -.1, .8, 1, 0, (.86, .66, .50)); sheet('snow_cap', -1, .30, 1.04, .03, (.98, .99, 1), lambda x: .34 * fn(x * 1.3, 0, 9) + .14 * fn(x * 4, 1, 3))
    if lod == 0:
        for i in range(46):
            x = rng.uniform(-1.5, 1.5); t = rng.uniform(.1, .75); y, z = prof(x, t, 1); c = STRAW[rng.integers(4)] * rng.uniform(.75, 1.05); a = rng.uniform(-1, 1); H = rng.uniform(.12, .34); d = np.array([math.sin(a) * .7, .55, .55]); b = np.array([x, y, z - .02])
            X = np.array([b, b + d * H * .55 + [0, 0, H * .28], b + d * H + [0, 0, -.02]]); w = np.array([.011, 0, 0]); g.add('straw', [X[0] - w, X[0] + w, X[1] - w * .8, X[1] + w * .8, X[2]], [(0, 1, 3), (0, 3, 2), (2, 3, 4)], [c * .5, c * .5, c * .9, c * .9, c])
    return g


PRINT = np.array([.40, .49, .66])
def dent(g, x, y, rx, ry, a, lod, deep=1.0):
    """a print: a blue hollow inside a low rim of pushed snow"""
    n = 8 if lod == 0 else 6; c, s = math.cos(a), math.sin(a); q = lambda r, i: (x + c * rx * r * math.cos(i / n * 2 * PI) - s * ry * r * math.sin(i / n * 2 * PI), y + s * rx * r * math.cos(i / n * 2 * PI) + c * ry * r * math.sin(i / n * 2 * PI))
    R = ((.62, .012, PRINT * (1.1 - .1 * deep)), (1.0, .034, np.array([.84, .89, .97])), (1.75, -.03, np.array([1, 1, 1]))) if lod == 0 else ((1.0, .022, PRINT * 1.25), (1.7, -.03, np.array([.95, .97, 1])))
    P = [(x, y, .008)]; K = [PRINT * .9]
    for r, z, k in R:
        for i in range(n): P.append((*q(r, i), z)); K.append(k)
    F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(len(R) - 1): o, p = 1 + k * n, 1 + (k + 1) * n; F += [f for i in range(n) for f in ((o + i, p + i, o + (i + 1) % n), (o + (i + 1) % n, p + i, p + (i + 1) % n))]
    g.add('snow_cap', P, F, K)
def tracks(kind, lod):
    """1.6 m of a trail that runs along y (z in the game); chain the pieces every 1.6 m"""
    g = Mesh(); rng = np.random.default_rng(len(kind)); j = lambda s: rng.uniform(-s, s)
    if kind == 'hare':                               # two small prints in a line, two long ones in front of them
        for y in (-.42, .40): dent(g, .02 + j(.02), y + .20, .032, .042, 0, lod); dent(g, -.03 + j(.02), y + .05, .032, .042, 0, lod); dent(g, -.085, y - .16 + j(.02), .038, .088, .08, lod); dent(g, .085, y - .18 + j(.02), .038, .088, -.08, lod)
    elif kind == 'fox':                              # one straight line, foot in front of foot
        for i in range(5): dent(g, (-1) ** i * .028 + j(.01), .64 - i * .32, .040, .052, j(.1), lod)
    else:                                            # deer: pairs of narrow halves, dragging a little
        for i in range(3):
            x, y = (-1) ** i * .085, .53 - i * .53
            for k in (-1, 1): dent(g, x + k * .025, y, .024, .058, k * -.12, lod)
            if lod == 0: dent(g, x, y + .15, .02, .075, 0, lod, .2)
    return g


def bough(lod, seed=3):
    """a branch the last storm broke off, half under the snow"""
    rng = np.random.default_rng(seed); g = Mesh(); n = 7 if lod == 0 else 4; c = np.array([.86, .78, .72])
    def limb(p, d, L, r, dep):
        k = 8 if lod == 0 and dep == 0 else 4; X = [np.array(p, float)]; d = np.array(d, float); d /= np.linalg.norm(d)
        for i in range(k): d = d + rng.normal(0, .16 if dep else .10, 3) * [1, 1, .6] + [0, 0, -.045 if dep == 0 else -.02]; d /= np.linalg.norm(d); X.append(X[-1] + d * L / k)
        X = np.array(X); R = r * (1 - .78 * np.linspace(0, 1, k + 1)); tube(g, 'bark_a', X, R, n if dep == 0 else max(3, n - 3), c)
        if R[0] > .018:                              # snow on its back
            top = X + np.c_[np.zeros((k + 1, 2)), R * .75]; w = np.sin(np.linspace(.25, PI - .1, k + 1)); s = np.cross(np.gradient(X, axis=0), [0, 0, 1]); s /= np.linalg.norm(s, axis=1)[:, None]; hh = (.012 + R * .42) * w; P, m = [], 5
            for i in range(k + 1): P += [top[i] + s[i] * R[i] * .86 * w[i] * math.cos(a) + np.array([0, 0, hh[i] * math.sin(a) - (R[i] * .35 if a in (0, PI) else 0)]) for a in np.linspace(0, PI, m)]
            g.add('snow_cap', P, [f for i in range(k) for q in range(m - 1) for f in ((i * m + q, i * m + q + 1, (i + 1) * m + q), (i * m + q + 1, (i + 1) * m + q + 1, (i + 1) * m + q))], (.98, .99, 1))
        if dep < (2 if lod == 0 else 1):
            for i in range(2, k, 1 if dep == 0 else 2):
                if rng.random() < .85: sg = (-1) ** i; e = np.array([d[0], d[1], 0]) + np.array([-d[1], d[0], 0]) * sg * rng.uniform(.7, 1.3) + [0, 0, rng.uniform(.05, .55)]; limb(X[i], e, L * rng.uniform(.26, .44), R[i] * .55, dep + 1)
    limb((-1.25, .1, .02), (1, -.1, .16), 2.5, .062, 0); dome(g, -1.12, .09, .42, .26, .085, 14 if lod == 0 else 6, ((.35, .88), (.7, .42), (1, -.05)), (.98, .99, 1), rng=rng); return g
def box(name, w, h, d):
    P = [(x * w / 2, y * d / 2, z) for x in (-1, 1) for y in (-1, 1) for z in (-.3, h)]; g = Mesh(); g.add('snow_cap', P, [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (1, 5, 7), (1, 7, 3), (0, 2, 6), (0, 6, 4)], (1, 1, 1)); return g.obj(name, False)


C.reset(); top = []
for nme, f in (('stubble_a', lambda l: stubble(1, l, .05)), ('stubble_b', lambda l: stubble(8, l, .30)), ('dyke_a', dyke), ('dyke_b', lambda l: dyke(l, 11, True)), ('tracks_hare_a', lambda l: tracks('hare', l)), ('tracks_fox_a', lambda l: tracks('fox', l)), ('tracks_deer_a', lambda l: tracks('deer', l)), ('bough_a', bough)):
    for l in range(3 if nme[:4] == 'stub' else 2): o = f(l).obj(nme + ('' if l == 0 else f'_lod{l}')); top.append(o); C.bake_ao([o], .5, 16, .6, .5) if nme in ('dyke_a', 'dyke_b', 'bough_a') and l == 0 else None
top += [box('dyke_a_col', 3.1, .22, .9), box('dyke_b_col', 2.2, .2, .8)]; C.export('ground', top)
if 'show' in sys.argv:
    C.RENDERS = OUT; C.textured_preview(); lod0 = [o for o in top if '_lod' not in o.name and '_col' not in o.name]
    for o in top: o.hide_render = '_lod' in o.name or '_col' in o.name
    me = bpy.data.meshes.new('fl'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new('fl', me); me.materials.append(C.mat('snow_cap')); C.set_color(fl); C.box_uv(fl); bpy.context.scene.collection.objects.link(fl)
    for o, (x, y) in zip(lod0, ((-1.6, 1.6), (1.6, 1.6), (0, -.6), (0, -3.6), (-2.2, -2.2), (-1.2, -2.2), (-.2, -2.2), (1.9, -2.2))): o.location = (x, y, 0)
    C.preview('ground', (0, 0, 0), 9, 20, 28, (1280, 800), 50)
