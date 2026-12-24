"""Second atlas of plants.glb (leaf_garden, 2048 px, 8 x 8 cells of 256 px). Rows 0-3: single leaves, sprigs, petals and small surfaces PAINTED with numpy (root at the bottom
of the cell, tip at the top); rows 4-7: front views of the near models, rendered flat with those same leaves, used as far cards. Called by plants.py."""
import bpy, os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'plants_tex'); N, Q = 2048, 256; SS = 3; M = Q * SS
sys.path.insert(0, HERE); import trees_tex as T
A = np.array; hx = T.hx; lerp = T.lerp; ss = T.sstep; TAU = 2 * math.pi
LEAVES = ('sasa0 sasa1 camellia camsprig0 camsprig1 aoki yatsude ivy0 ivy1 nandina0 nandina1 tuft0 tuft1 bracken floret petal narcissus adonis mum0 lobed maple oak ginkgo lotus moss inner blossom bamboo glaze0 glaze1 cone white').split()
CELLS = list(LEAVES)
def rect(name, m=.0022): k = CELLS.index(name); x, y = (k % 8) / 8, (k // 8) / 8; return x + m, y + m, x + .125 - m, y + .125 - m
def uv(name, u, v): a, b, c, d = rect(name); return np.stack([a + (c - a) * np.asarray(u, float), b + (d - b) * np.asarray(v, float)], -1)
g_ = (np.arange(M) + .5) / M; X, Y = np.meshgrid(g_, g_)                                  # canvas 0..1, y up
def vn(x, y, s=0):
    i, j = np.floor(x), np.floor(y); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); h = lambda p, q: (lambda v: v - np.floor(v))(np.sin(p * 127.1 + q * 311.7 + s * 17.7) * 43758.5453)
    return lerp(lerp(h(i, j), h(i + 1, j), a), lerp(h(i, j + 1), h(i + 1, j + 1), a), b)
def fbm(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 3) * .3 + vn(x * 4.3, y * 4.3, s + 5) * .15
class Can:
    def __init__(s): s.c = np.zeros((M, M, 3)); s.a = np.zeros((M, M))
    def over(s, box, m, col): j, i = box; m = np.clip(m, 0, 1); a = s.a[j, i]; s.c[j, i] = s.c[j, i] * (1 - m[..., None]) + col * m[..., None]; s.a[j, i] = a + (1 - a) * m
    def out(s):
        a = s.a.reshape(Q, SS, Q, SS).mean((1, 3)); c = (s.c).reshape(Q, SS, Q, SS, 3).mean((1, 3)) / np.maximum(a, 1e-4)[..., None]; return np.clip(c, 0, 1), a
def leaf(C, p, ang, L, W, prof, paint, bend=0., shadow=.35):
    """stamps a leaf: p root, ang direction, L long, W half width; prof(t) outline 0..1; paint(t, u, x, y) -> linear colour. A soft shadow separates it from what lies below"""
    r = L * 1.1 + W; i0, i1 = [int(np.clip(v * M, 0, M)) for v in (p[0] - r, p[0] + r)]; j0, j1 = [int(np.clip(v * M, 0, M)) for v in (p[1] - r, p[1] + r)]; b = slice(j0, j1), slice(i0, i1); x, y = X[b] - p[0], Y[b] - p[1]
    if x.size == 0: return
    c, s = math.cos(ang), math.sin(ang); t = (x * c + y * s) / L; u = (-x * s + y * c) / W - bend * t * t; ok = (t > 0) & (t < 1); w = np.maximum(prof(np.clip(t, 0, 1)), 1e-4); d = (w - np.abs(u)) * W * M; e = np.minimum(np.clip(t, 0, None), np.clip(1 - t, 0, None)) * L * M; d = np.minimum(d, e * 1.2)
    if shadow: k = np.clip(1 + d / (M * .018), 0, 1) * ((t > -.05) & (t < 1.05)); C.c[b] *= 1 - shadow * (k * (C.a[b] > 0))[..., None]
    C.over(b, np.where(ok, d / 1.5 + .5, 0), paint(np.clip(t, 0, 1), np.clip(u / w, -1.2, 1.2), x, y))
oval = lambda k=.8, r=.12: lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** k) ** (.75) * (1 - r) + r * (1 - t) * (t > .02)
lanc = lambda t: np.minimum(1, (t / .22 + .02) ** .6) * (1 - t ** 2.6) ** .9
def green(base, vein=1.45, nv=8, slant=.35, fold=.16, seed=0, edge=None, ew=.12, gloss=.0, spots=None, par=False, dark=.75):
    """leaf blade: pale midrib, side veins, two halves lit differently, optional dry edge or spots"""
    base = hx(base) if isinstance(base, str) else base
    def f(t, u, x, y):
        a = np.abs(u); k = (1 + fold * np.sign(u) * np.minimum(1, a * 4)) * lerp(dark, 1.08, ss(0, .7, t)) * (.86 + .28 * fbm(x * 38, y * 38, seed))
        v = np.sin(u * 26) * .06 if par else np.maximum(0, 1 - np.abs(((t - slant * a) * nv) % 1 - .5) * 9) * .22 * (1 - a); k = k * (1 + v) ; c = base * k[..., None]
        if gloss: c = c + (np.exp(-((u - .42) / .16) ** 2) * ss(.1, .35, t) * (1 - ss(.7, .95, t)) * gloss * (.6 + .4 * fbm(x * 60, y * 60, 9)))[..., None] * A([.75, .9, 1.])
        if spots is not None: n = fbm(x * 44, y * 44, seed + 4); c = lerp(c, hx(spots) * k[..., None], (ss(.60, .65, n) * .85)[..., None])
        mr = np.clip(1 - a / lerp(.10, .035, t), 0, 1)[..., None]; c = lerp(c, base * vein + .02, mr * .8)
        if edge is not None:
            n = fbm(x * 22, y * 22, seed + 7); e = ss(1 - ew * 1.6 - .10, 1 - ew * .55, np.maximum(a, ss(1 - ew * .9, 1.02, t)) + (n - .5) * ew * .9)[..., None]; c = lerp(c, hx(edge) * (.80 + .35 * n)[..., None], e)
        return c
    return f
def stem(C, p, q, w0, w1, c0, bend=0.):
    d = A(q) - A(p); L = math.hypot(*d); leaf(C, p, math.atan2(d[1], d[0]), L, w0, lambda t: lerp(1, w1 / w0, t), lambda t, u, x, y: hx(c0) * (1 - .35 * u)[..., None], bend, 0)
def polar(C, f, paint, c=(.5, .5)):
    x, y = X - c[0], Y - c[1]; r = np.hypot(x, y); th = np.arctan2(y, x); d = (f(th) - r) * M; C.over((slice(0, M), slice(0, M)), d / 1.6 + .5, paint(r, th, x, y))

def paint(name, rng):
    C = Can(); U = math.pi / 2
    if name in ('sasa0', 'sasa1'):
        o = name == 'sasa1'; leaf(C, (.5, .0), U, 1., .49, lanc, green('5d7a3c' if o else '456e38', 1.5, 0, 0, .13, 3 + o, 'ddd2ae' if o else 'efe9d2', .36 if o else .20, par=True), 0, 0)
    elif name == 'camellia': leaf(C, (.5, .0), U, 1., .48, oval(.86), green('2c5736', 1.7, 7, .3, .18, 1, gloss=.18), 0, 0)
    elif name == 'aoki': leaf(C, (.5, .0), U, 1., .46, oval(.95), green('356a35', 1.4, 6, .4, .15, 2, gloss=.20, spots='c9b85c'), 0, 0)
    elif name.startswith('camsprig'):
        k = int(name[-1]); stem(C, (.5, 0), (.52, .8), .012, .006, '5a4a34'); g = ['24492f', '2c5736', '366340', '45703f', '1f4030']
        for i in range(15 + 2 * k): t = i / 15; s = 1 if i % 2 else -1; a = U + s * rng.uniform(.45, 1.75) * (1.15 - .80 * t); L = rng.uniform(.34, .46) * (1 - .15 * t); q = (.5 + s * .01, lerp(.03, .66, t)); leaf(C, q, a, L, L * .24, oval(.86), green(g[rng.integers(5)], 1.8, 6, .3, .2, i, gloss=.20), rng.uniform(-.1, .1), .5)
    elif name == 'yatsude':
        c = (.5, .30); an = [U + d for d in (-2.25, 2.25, -1.62, 1.62, -1.02, 1.02, -.50, .50, 0)]
        for i, a in enumerate(an): L = min((.68, .70)[i == 8] * (1 - .12 * abs(a - U)), .97 * min((1 - c[0]) / max(abs(math.cos(a)), 1e-3), ((1 - c[1]) if math.sin(a) > 0 else c[1]) / max(abs(math.sin(a)), 1e-3))); leaf(C, (c[0] - .06 * math.cos(a), c[1] - .06 * math.sin(a)), a, L, .098, lambda t: np.minimum(1, .55 + t * 1.1) * (1 - ss(.45, 1, t) ** 1.2) * (1 + .05 * np.sin(t * 60)), green('2f6238', 1.75, 8, .3, .16, i, gloss=.22), 0, .25)
        leaf(C, (.5, .16), U, .3, .10, oval(1), green('2f6238', 1.4, 0, 0, .1, 3), 0, 0); stem(C, (.5, 0), (.5, .3), .014, .010, '7d8a4a')
    elif name in ('ivy0', 'ivy1'):
        base = ('335f38', '7a3a2c')[int(name[-1])]; vein = hx(('b9c79a', 'd09a78')[int(name[-1])]); lob = [(U, .62), (U - .95, .47), (U + .95, .47), (U - 2.0, .32), (U + 2.0, .32)]; c = (.5, .34)
        for i, (a, L) in enumerate(lob[::-1]): leaf(C, (c[0] - .12 * math.cos(a), c[1] - .12 * math.sin(a)), a, L + .12, .21 * (L + .2) / .7, lambda t: np.minimum(1, .75 + t) * (1 - t ** 1.6), green(base, 1.1, 0, 0, .12, i), 0, .10)
        for a, L in lob: stem(C, c, (c[0] + math.cos(a) * L * .8, c[1] + math.sin(a) * L * .8), .010, .002, 'b9c79a' if name == 'ivy0' else 'd09a78')
        stem(C, (.5, 0), c, .012, .010, '8a6a4a')
    elif name in ('nandina0', 'nandina1'):
        g = (['3e6236', '55753c', '6f6a38', '8a4a34'], ['a8322a', 'bf4030', '8a2a2c', 'c9603a'])[int(name[-1])]; stem(C, (.5, 0), (.5, .9), .010, .004, '8a4a38')
        def tri(p, a, L, n, d=0):
            q = (p[0] + math.cos(a) * L, p[1] + math.sin(a) * L); stem(C, p, q, .0045, .002, '8a4a38')
            if d == 0: [tri((lerp(p[0], q[0], t), lerp(p[1], q[1], t)), a + s * .95, L * k, 1, 1) for t, k in ((.38, .52), (.70, .40)) for s in (-1, 1)]
            for i in range(n):
                for s in (-1, 1): t = lerp(.55, .95, i / max(1, n - 1)); leaf(C, (lerp(p[0], q[0], t), lerp(p[1], q[1], t)), a + s * rng.uniform(.55, .9), .115 * rng.uniform(.85, 1.15), .023, lanc, green(g[rng.integers(4)], 1.5, 0, 0, .22, i), 0, .3)
            leaf(C, q, a + rng.uniform(-.15, .15), .125, .025, lanc, green(g[rng.integers(4)], 1.5, 0, 0, .22, 5), 0, .3)
        for t, L in ((.13, .36), (.38, .32), (.60, .22)):
            for s in (-1, 1): tri((.5, t), U - s * rng.uniform(.85, 1.05), L, 2)
        tri((.5, .66), U, .20, 2)
    elif name in ('tuft0', 'tuft1'):
        k = int(name[-1]); stem(C, (.5, 0), (.5, .55), .020, .012, '6a4c36')
        for i in range(300):
            t = rng.random(); q = (.5 + rng.uniform(-.012, .012), lerp(.10, .58, t)); a = U + rng.normal(0, 1) * lerp(.85, .42, t); a = np.clip(a, -.25, math.pi + .25); L = rng.uniform(.26, .40); L = min(L, .97 * (.5 / max(abs(math.cos(a)), .01)), (.985 - q[1]) / max(math.sin(a), .01)); d = rng.random(); c = hx(['24483a', '2f5a42', '3d6b48', '54804f', '7c9258'][min(4, int(d * 5))]) * lerp(.55, 1.15, i / 300); leaf(C, q, a, L, .0055, lambda t: 1 - .7 * t ** 3, lambda t, u, x, y, c=c: c * (lerp(.6, 1.3, t) * (1 + .25 * u))[..., None], rng.uniform(-2, 2), .12)
        if k: leaf(C, (.5, .50), U, .26, .022, oval(.7), lambda t, u, x, y: hx('c9b48a') * (.75 + .3 * u + .2 * np.sin(t * 60))[..., None])
    elif name == 'bracken':
        for i in range(15):
            t = i / 14
            for s in (-1, 1): L = .46 * (1 - t) ** .75 + .05; c = ['7e5a3a', '94694a', '6a4a32', 'a8845a'][rng.integers(4)]; leaf(C, (.5, lerp(.02, .93, t)), U - s * rng.uniform(.95, 1.15), min(L, .47), .036 * (1.15 - .5 * t), lambda q: (1 - q ** 2) ** .8 * (.72 + .28 * np.abs(np.sin(q * 26))), green(c, 1.35, 9, .2, .2, i), rng.uniform(-.6, .6), .3)
        stem(C, (.5, 0), (.5, .97), .012, .004, '5e3a22')
    elif name == 'floret':
        for i in range(4):
            a = U / 2 + i * U; leaf(C, (.5 - .03 * math.cos(a), .5 - .03 * math.sin(a)), a, .50, .27, lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** .62) ** .55, lambda t, u, x, y: hx('d9d2c0') * (lerp(.62, 1.05, t) * (1 + .10 * u) * (.80 + .35 * fbm(x * 30, y * 30, 2)) * (1 - .22 * np.maximum(0, 1 - np.abs(np.sin(u * 7 + t)) * 5)))[..., None], 0, .3)
        polar(C, lambda th: .035 + 0 * th, lambda r, th, x, y: np.broadcast_to(hx('8a8468'), (*r.shape, 3)))
    elif name == 'petal': leaf(C, (.5, 0), U, 1., .49, lambda t: np.minimum(1, .30 + t * 1.35) * np.clip((1 - t ** 5), 0, 1) ** .5 * (1 - .10 * np.exp(-((t - 1) / .06) ** 2)), lambda t, u, x, y: hx('ffffff') * (lerp(.60, 1., ss(0, .55, t)) * (1 - .10 * np.abs(np.sin(u * 13 + fbm(x * 12, y * 12) * 3)) * (1 - t * .5)) * (1 + .05 * u))[..., None], 0, 0)
    elif name == 'narcissus':
        for i in range(6): a = U + i * TAU / 6; leaf(C, (.5, .5), a, .49, .165, lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** .72) ** .7, lambda t, u, x, y: hx('fbfaf0') * (lerp(.72, 1, t) * (1 - .10 * np.exp(-(u / .12) ** 2)) * (1 + .07 * u))[..., None], 0, .22)
        polar(C, lambda th: .135 + .010 * np.sin(th * 12), lambda r, th, x, y: hx('f4b63a') * (lerp(.55, 1.12, ss(.02, .13, r)))[..., None])
    elif name == 'adonis':
        for ring, (n, L) in enumerate(((13, .49), (11, .40), (8, .29))):
            for i in range(n): a = (i + .5 * ring) / n * TAU + rng.uniform(-.06, .06); leaf(C, (.5, .5), a, L * rng.uniform(.93, 1), .082, lambda t: np.minimum(1, .3 + t * 1.2) * (1 - t ** 6) ** .5, lambda t, u, x, y, r=ring: hx(('ffbe1c', 'ffc926', 'ffd640')[r]) * (lerp(.74, 1.08, t) * (1 + .10 * u) * (1 - .10 * np.abs(np.sin(u * 9))))[..., None], 0, .25)
        polar(C, lambda th: .085 + .008 * np.sin(th * 17), lambda r, th, x, y: lerp(hx('8aa03a'), hx('f2c428'), ss(.02, .06, r)[..., None]) * (.75 + .4 * vn(x * 90, y * 90))[..., None])
    elif name == 'mum0':
        for ring in range(6):
            n = (24, 22, 19, 16, 12, 8)[ring]; L = (.495, .43, .36, .28, .20, .13)[ring]
            for i in range(n): a = (i + .5 * (ring % 2)) / n * TAU + rng.uniform(-.05, .05); leaf(C, (.5, .5), a, L * rng.uniform(.93, 1), .040, lambda t: np.minimum(1, .3 + t) * (1 - t ** 7) ** .5, lambda t, u, x, y, r=ring: hx('ffffff') * (lerp(.42, 1.0, t ** 1.3) * (.80 + .05 * r) * (1 - .22 * np.exp(-(u / .3) ** 2)) * (1 + .10 * u))[..., None], rng.uniform(-.25, .25), .32)
    elif name == 'lobed':
        leaf(C, (.5, .0), U, 1., .46, lambda t: (np.sin(np.pi * np.clip(t, 0, 1) ** .8) ** .7) * (.62 + .38 * np.abs(np.sin(t * 11 + .3)) ** .7), green('48683f', 1.6, 7, .4, .15, 1), 0, 0)
    elif name == 'maple':
        for a, L in ((-2.35, .30), (2.35, .30), (-1.5, .44), (1.5, .44), (-.75, .53), (.75, .53), (0, .60)): a += U; leaf(C, (.5 - .04 * math.cos(a), .36 - .04 * math.sin(a)), a, L * .98, .098, lambda t: np.minimum(1, .45 + t * 1.6) * (1 - t ** 1.7) * (1 + .10 * np.sin(t * 50)), green(('b0261f', 'c23a22', '9a1f20')[rng.integers(3)], 1.7, 9, .3, .16, 2), 0, .12)
        stem(C, (.5, 0), (.5, .38), .009, .007, '7a2a20')
    elif name == 'oak': leaf(C, (.5, 0), U, 1., .46, lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** 1.25) ** .8 * (.80 + .20 * np.abs(np.sin(t * 17))) + .02, green('7d5c40', 1.5, 9, .4, .18, 4, '5e4430', .08), 0, 0)
    elif name == 'ginkgo':
        c = (.5, .22); polar(C, lambda th: np.where(np.abs(th - U) < 1.25, .60 * (1 + .03 * np.sin(th * 21) - .30 * np.exp(-((th - U) / .06) ** 2)) * (1 - .28 * np.abs((th - U) / 1.25) ** 3), 0), lambda r, th, x, y: hx('d9a52c') * (lerp(.75, 1.1, ss(0, .5, r)) * (1 - .14 * np.abs(np.sin(th * 34))) * (.85 + .3 * fbm(x * 12, y * 12)))[..., None], c); stem(C, (.5, 0), (.5, .26), .010, .012, 'b08a34')
    elif name == 'lotus':
        polar(C, lambda th: .47 * (1 + .035 * np.sin(th * 9) + .03 * np.sin(th * 5 + 1)), lambda r, th, x, y: lerp(hx('57483a'), hx('8c7a60'), (fbm(x * 9 + 5, y * 9, 3))[..., None]) * (lerp(1.1, .72, r / .48) * (1 - .34 * np.maximum(0, 1 - np.abs(np.sin(th * 9)) * 6)) * (.75 + .5 * fbm(x * 50, y * 50)))[..., None])
        for k in range(16): a = rng.uniform(0, TAU); r = rng.uniform(.30, .5); q = (.5 + r * math.cos(a), .5 + r * math.sin(a)); s = rng.uniform(.012, .05); m = np.hypot(X - q[0], Y - q[1]) < s * (.7 + .6 * vn(X * 40, Y * 40, k)); C.a[m] = 0; C.c[m] = 0
    elif name in ('moss', 'inner'):
        C.a[:] = 1; C.c[:] = hx('1c2f1c' if name == 'moss' else '101d16')
        if name == 'moss':
            for i in range(2600): p = rng.random(2); r = rng.uniform(.010, .022); c = hx(['4a6a2a', '5c7c30', '6f8e38', '3a5626', '86a046'][rng.integers(5)]) * lerp(.5, 1.12, i / 2600); a0 = rng.uniform(0, 6); [leaf(C, p, a0 + j * TAU / 5, r, r * .30, oval(.8), lambda t, u, x, y, c=c: c * lerp(.7, 1.35, t)[..., None], 0, .06) for j in range(5)]
        else:
            for i in range(260): p = rng.random(2); L = rng.uniform(.13, .19); leaf(C, p, rng.uniform(0, TAU), L, L * .24, oval(.86), green(hx(['1c3a26', '234630', '2c5236'][rng.integers(3)]) * rng.uniform(.5, .95), 1.5, 0, 0, .2, i), 0, .45)
    elif name == 'blossom':
        for ring, (n, L, k) in enumerate(((5, .48, 1.), (5, .36, 1.12))):
            for i in range(n): a = U + (i + .5 * ring) / n * TAU; leaf(C, (.5, .5), a, L, .30 * L / .48, lambda t: np.minimum(1, .35 + t * 1.3) * (1 - t ** 5) ** .5, lambda t, u, x, y, k=k: hx('ffffff') * (k * lerp(.50, .92, t ** .8) * (1 + .06 * u))[..., None], 0, .25)
        for i in range(26): a = rng.uniform(0, TAU); L = rng.uniform(.10, .19); q = (.5 + L * math.cos(a), .5 + L * math.sin(a)); stem(C, (.5, .5), q, .003, .003, 'f6d9b0'); leaf(C, (q[0] - .012, q[1]), 0, .026, .013, oval(1), lambda t, u, x, y: np.broadcast_to(hx('f4c23c'), (*t.shape, 3)), 0, 0)
        polar(C, lambda th: .035 + 0 * th, lambda r, th, x, y: np.broadcast_to(hx('b8c060'), (*r.shape, 3)))
    elif name == 'bamboo':
        stem(C, (.5, 0), (.5, .5), .008, .004, '7a8a48')
        for i in range(8): t = i / 7; s = 1 if i % 2 else -1; a = U + s * lerp(1.25, .12, t); L = min(rng.uniform(.46, .60), .47 / max(abs(math.cos(a)), .3)); leaf(C, (.5, lerp(.06, .46, t)), a, L, .040, lanc, green(['4c7a38', '5d8a40', '3f6a34'][rng.integers(3)], 1.4, 0, 0, .18, i), -s * rng.uniform(0, .8), .35)
    elif name == 'glaze0':                                                              # blue and white porcelain: a band of waves (seigaiha) between two lines
        C.a[:] = 1; n = fbm(X * 7, Y * 7, 1)[..., None]; C.c[:] = hx('dfe4e2') * (.94 + .08 * n); ink = hx('28467e'); row = np.floor(Y * 9); m = np.zeros((M, M))
        for r in (0, 1): yy = Y * 9 - (np.floor(Y * 9) - r); xx = (X * 6 + .5 * ((row - r) % 2)) % 1 - .5; d = np.hypot(xx * 1.5, yy); k = (np.abs(d % .27 - .135) < .035) & (d < .80); m = np.where(d < .80, k, m) if r else np.where(k, 1., 0.)
        band = ss(.30, .31, Y) * (1 - ss(.72, .73, Y)); m = m * band + (np.abs(Y - .29) < .008) + (np.abs(Y - .74) < .008) + (np.abs(Y - .94) < .016); C.c = lerp(C.c, ink * (.8 + .5 * n), np.clip(m, 0, 1)[..., None] * .88)
    elif name == 'glaze1':                                                              # stoneware: dark tenmoku glaze running over a bare clay foot
        C.a[:] = 1; n = fbm(X * 12, Y * 6, 2); e = .20 + .07 * np.sin(X * TAU * 3) + .05 * np.sin(X * TAU * 7 + 1); g = ss(-.012, .012, Y - e)[..., None]; C.c = lerp(hx('8a6a4c') * (.8 + .35 * n)[..., None], lerp(hx('1f2a30'), hx('4c6a6c'), (ss(.45, .8, n + (1 - Y) * .15))[..., None]) * (.85 + .3 * vn(X * 90, Y * 90))[..., None], g); C.c += (np.exp(-((Y - e - .02) / .012) ** 2) * .10)[..., None]
    elif name == 'cone':
        C.a[:] = 1; C.c[:] = hx('2c1c12')
        for r in range(9, -1, -1):
            for i in range(6): p = ((i + .5 * (r % 2)) / 5 - .1, r / 9 - .10); leaf(C, p, U, .22, .115, lambda t: np.minimum(1, .5 + t) * (1 - t ** 4) ** .6, lambda t, u, x, y: lerp(hx('5a3c26'), hx('a8845c'), ss(.45, .95, t)[..., None]) * (1 + .15 * u)[..., None] * (.8 + .3 * fbm(x * 40, y * 40))[..., None], 0, .5)
    else: C.a[:] = 1; C.c[:] = 1
    return C.out()

def leaves(force=False):
    """the painted half, cached as .npy"""
    f = os.path.join(OUT, 'garden_leaves.npy')
    if os.path.exists(f) and not force: return np.load(f)
    out = np.zeros((N, N, 4), np.float32)
    for k, n in enumerate(LEAVES):
        c, a = paint(n, np.random.default_rng(500 + k)); b = slice(k // 8 * Q, (k // 8 + 1) * Q), slice(k % 8 * Q, (k % 8 + 1) * Q); full = a.min() > .99; out[b][..., :3] = c if full else T.bleed(c.astype(np.float32), (a > .5) * a); out[b][..., 3] = 1 if full else np.clip((a - .5) * 1.4 + .5, 0, 1)
    np.save(f, out); return out
def save(px, name):
    out = px.copy(); out[..., :3] = T.lin2s(np.clip(px[..., :3], .003, 1)); im = bpy.data.images.new(name, N, N, alpha=True); im.pixels.foreach_set(out.astype(np.float32).ravel()); im.file_format = 'PNG'; im.filepath_raw = os.path.join(OUT, name + '.png'); im.save(); return im
def build(views, force=False):
    """views: {name: (P, F, UV, C, half width, height)} with UVs in this atlas"""
    os.makedirs(OUT, exist_ok=True); px = leaves(force); im = save(px, 'leaf_garden'); sc = bpy.data.scenes.new('garden'); S = [[], [], [], []]; k0 = 0
    for n, (P, F, UV, C, hw, h) in views.items():
        i = CELLS.index(n); x, y = (i % 8) / 8, (i // 8) / 8; w = .125 - .006; k = min(w / (2 * hw), w / h); S[0].append(np.stack([x + .0625 + P[:, 0] * k, y + .002 + P[:, 2] * k, -P[:, 1] * k * .9 - .3], -1)); S[1].append(F + k0); S[2].append(UV); S[3].append(C); k0 += len(P)
    V, F, UV, C = [np.concatenate(s) for s in S]; me = bpy.data.meshes.new('garden'); me.from_pydata(V.tolist(), [], F.tolist()); l = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', l); ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', UV[l].astype(np.float32).ravel()); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4), np.float32); c[:, :3] = C; ca.data.foreach_set('color', c.ravel())
    ob = bpy.data.objects.new('garden', me); sc.collection.objects.link(ob); m = bpy.data.materials.new('garden'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; lk = nt.links.new; vc = N_('ShaderNodeVertexColor'); vc.layer_name = 'Col'; tx = N_('ShaderNodeTexImage'); tx.image = im; mx = N_('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; em = N_('ShaderNodeEmission'); tr = N_('ShaderNodeBsdfTransparent'); ms = N_('ShaderNodeMixShader'); gt = N_('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .42; o = N_('ShaderNodeOutputMaterial')
    lk(vc.outputs[0], mx.inputs['A']); lk(tx.outputs[0], mx.inputs['B']); lk(mx.outputs['Result'], em.inputs[0]); lk(tx.outputs[1], gt.inputs[0]); lk(gt.outputs[0], ms.inputs[0]); lk(tr.outputs[0], ms.inputs[1]); lk(em.outputs[0], ms.inputs[2]); lk(ms.outputs[0], o.inputs[0]); me.materials.append(m)
    cam = bpy.data.objects.new('gc', bpy.data.cameras.new('gc')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1; cam.location = (.5, .5, 5); sc.collection.objects.link(cam); sc.camera = cam; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 24; sc.cycles.max_bounces = 1; r.film_transparent = True; r.resolution_x = r.resolution_y = N; r.filter_size = 1.0; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; sc.view_settings.view_transform = 'Standard'
    p = os.path.join(OUT, '_raw.png'); r.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name); ri = bpy.data.images.load(p); q = np.empty(N * N * 4, np.float32); ri.pixels.foreach_get(q); q = q.reshape(N, N, 4); bpy.data.images.remove(ri); os.remove(p); bpy.data.scenes.remove(sc)
    a = q[N // 2:, :, 3]; rgb = q[N // 2:, :, :3]; px[N // 2:, :, :3] = T.bleed(rgb.copy(), (a > .35) * a); px[N // 2:, :, 3] = np.clip(a * 1.35 - .08, 0, 1) * (a > .08); save(px, 'leaf_garden'); print('[garden atlas]', len(F), 'tris, coverage', round(float((a > .4).mean()), 3))
def webp(q=90):
    import tempfile; sc = bpy.context.scene; im = bpy.data.images.load(os.path.join(OUT, 'leaf_garden.png')); st = sc.render.image_settings; st.file_format = 'WEBP'; st.color_mode = 'RGBA'; st.quality = q; sc.view_settings.view_transform = 'Standard'; f = os.path.join(tempfile.gettempdir(), 'leaf_garden_yk.webp'); im.save_render(f, scene=sc); b = open(f, 'rb').read(); os.remove(f); print(f'[texture] garden {len(b) // 1024} KB'); return b
if __name__ == '__main__': os.makedirs(OUT, exist_ok=True); save(leaves(True), 'leaf_garden')
