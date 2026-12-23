"""Leaf atlases of trees.glb: sprigs modelled in 3D (needles, fronds, twigs, blossoms, snow lumps), rendered orthographically under a soft dome.
Every cell shows a twig growing from the left edge to the right. Side cells: +y of the picture is world up, so the snow lies on top.
Both atlases: 2 x 4 cells of 1024 x 480 px, and a 128 px strip of opaque patches at the bottom.
  Blender -b --factory-startup -P blender/trees_tex.py -- [conifer] [winter]      writes blender/trees_tex/leaf_*.png"""
import bpy, os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'trees_tex'); N = 2048
CW, CH, SH = 1., 480 / 1024, 128 / 1024          # cell width, height and strip height in atlas units (2 units = full width)
CELLS = {'conifer': ('pine0', 'pine1', 'pine_flat', 'cedar0', 'cedar1', 'cedar_flat', 'bamboo0', 'bamboo1'), 'winter': ('bare0', 'bare1', 'bare_flat', 'maple0', 'maple1', 'plum0', 'plum1', 'maple_flat')}
STEM = {'cedar0': .66, 'cedar1': .66, 'bamboo0': .74, 'bamboo1': .74, 'bare0': .44, 'bare1': .44, 'plum0': .42, 'plum1': .42, 'maple0': .5, 'maple1': .5}     # height of the twig root inside the cell
PATCH = {'culm': (0, 1), 'needles': (1, 1.5), 'plain': (1.5, 2.)}                       # u ranges (atlas units) of the opaque strip
def cell_rect(name):
    """-> atlas name, u0, v0, u1, v1 in 0..1, v up"""
    for a, l in CELLS.items():
        if name in l: k = l.index(name); x, y = k % 2, SH + (k // 2) * CH; return a, x / 2, y / 2, (x + CW) / 2, (y + CH) / 2

lerp = lambda a, b, t: a + (b - a) * t
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def s2lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lin2s(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def hx(h): return s2lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
SNOW, SHADE = hx('f4f7fb'), hx('9db4d2')
A = np.array

class Soup:
    def __init__(s): s.v, s.f, s.c, s.n = [], [], [], 0
    def add(s, V, F, C):
        V = np.asarray(V, float); s.v.append(V); s.f += [tuple(i + s.n for i in f) for f in F]; s.c.append(np.broadcast_to(np.asarray(C, float), (len(V), 3))); s.n += len(V)

def ico(n=2):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=n, radius=1); V = A([v.co[:] for v in b.verts]); F = [tuple(v.index for v in f.verts) for f in b.faces]; b.free(); return V, F
ICO = None; CUR = [None]
def blob(S, p, rx, ry, rz, ang, rng, white=1.):
    """a lump of snow: rounded, flat below, blue where it faces down"""
    if CUR[0] is not None and p[0] - rx < CUR[0]: return
    global ICO; ICO = ICO or ico(3); V, F = ICO; k = rng.uniform(0, 9, 3); d = 1 + .13 * np.sin(V @ A([2.6, 1.4, 1.9]) + k[0]) + .09 * np.sin(V @ A([-2.2, 3.7, 2.8]) + k[1]); X = V * d[:, None] * A([rx, ry, rz]); X[:, 1] = np.where(X[:, 1] < 0, X[:, 1] * .55, X[:, 1])
    c, s = math.cos(ang), math.sin(ang); X = np.stack([X[:, 0] * c - X[:, 1] * s, X[:, 0] * s + X[:, 1] * c, X[:, 2]], -1) + p; t = sstep(-.55, .45, V[:, 1] + .25 * V[:, 2])[:, None]; S.add(X, F, lerp(SHADE, SNOW, t) * white)

def stem(S, pts, w0, w1, z, c0, c1):
    pts = A(pts, float); V, C, F = [], [], []; n = len(pts)
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]; d = (b - a) / (np.linalg.norm(b - a) + 1e-9); nn = A([d[1], -d[0]]); t = i / (n - 1); w = lerp(w0, w1, t)
        for k in (-1, -.5, .5, 1): V.append((*(p + nn * w * k), z + w * math.sqrt(max(0, 1 - k * k)))); C.append(lerp(c1, c0, (k + 1) / 2))
    for i in range(n - 1):
        for j in range(3): a = 4 * i + j; F.append((a, a + 1, a + 5, a + 4))
    S.add(V, F, C)
def curve(p0, ang, L, bend, n=9, wob=0., rng=None):
    """ang 0 = +x, positive = up"""
    p = A(p0, float); out = [p.copy()]; w = rng.uniform(-wob, wob, n) if wob else np.zeros(n)
    for i in range(n - 1): a = ang + bend * i / (n - 1) + w[i]; p = p + A([math.cos(a), math.sin(a)]) * L / (n - 1); out.append(p.copy())
    return A(out)
def at(path, t): k = t * (len(path) - 1); j = min(int(k), len(path) - 2); d = path[j + 1] - path[j]; return lerp(path[j], path[j + 1], k - j), math.atan2(d[1], d[0])
class Lim:
    """keeps geometry inside its cell"""
    def __init__(s, x, y, m=.006): s.a = x + .0, y + m; s.b = x + CW - m, y + CH - m
    def ok(s, p): return s.a[0] <= p[0] < s.b[0] and s.a[1] < p[1] < s.b[1]
    def fit(s, p, a, L, f=.85, lo=.02):
        while L > lo and not s.ok((p[0] + math.cos(a) * L, p[1] + math.sin(a) * L)): L *= f
        return L
def path_fit(lim, p, a, L, bend, n, wob, rng):
    while L > .04:
        c = curve(p, a, L, bend, n, wob, rng)
        if all(lim.ok(q) for q in c[1:]): return c
        L *= .85
    return None
def snow_line(S, path, w, h, rng, cover=1., z=.05, step=.55, t0=0.):
    """lumps following the upper side of a twig; thinner where the twig is steep"""
    L = np.linalg.norm(np.diff(path, axis=0), axis=1).sum(); n = max(2, int(L / (w * step))); k = rng.uniform(0, 9)
    for i in range(n):
        t = lerp(t0, 1, (i + .5) / n); q, a = at(path, t); fl = abs(math.cos(a)); g = .5 + .5 * math.sin(t * L * 34 + k) * .6 + .5 * rng.random()
        if g < 1 - cover: continue
        m = lerp(.55, 1.15, np.clip(g, 0, 1)) * lerp(.55, 1, fl) * lerp(1, .7, t); aa = a if math.cos(a) > 0 else a + math.pi; blob(S, A([q[0], q[1] + h * m * .45, z + rng.uniform(0, .01)]), w * m, h * m, w * m * .7, aa * .8, rng)

NEEDLE = [hx(c) for c in ('16302f', '1d3b38', '254741', '31564b', '476c58')]; BARK = hx('2a201b'), hx('5b483b')
def tuft(S, lim, p, a, L, n, rng, z=.03, lt=1., spread=1.25, w=.0032):
    """starburst of long pine needles around the end of a twig"""
    for i in range(n):
        t = rng.random(); q = p - A([math.cos(a), math.sin(a)]) * t * L * .75; s = rng.choice((-1, 1)); aa = a + s * abs(rng.normal(0, .5)) * spread * lerp(.75, 1.25, t); l = L * rng.uniform(.72, 1.12); d = A([math.cos(aa), math.sin(aa)]); e = q + d * l
        if not lim.ok(e) or not lim.ok(q): continue
        nn = A([d[1], -d[0]]) * w; b = NEEDLE[rng.integers(5)] * lt * rng.uniform(.75, 1.25); zz = z + rng.uniform(0, .03); m = q + d * l * .6 + A([0, -.03 * l]); e = e + A([0, -.08 * l])
        S.add([(*(q - nn * .7), zz), (*(q + nn * .7), zz), (*(m + nn), zz + .004), (*(m - nn), zz + .004), (*(e + nn * .25), zz), (*(e - nn * .25), zz)], [(0, 1, 2, 3), (3, 2, 4, 5)], [b * .55, b * .55, b, b, b * 1.5, b * 1.5])

def pine(S, x, y, rng, snow=1., flat=False):
    lim = Lim(x, y); main = curve((x, y + CH * .5), rng.uniform(-.05, .08), .84, rng.uniform(-.1, .1), 16, .05, rng); stem(S, main, .010, .004, .0, *BARK); tips = [(main, 1., 1.)]; n = 11 if flat else 9
    for i in range(n):
        t = lerp(.08, .9, i / (n - 1)) + rng.uniform(-.03, .03); q, a = at(main, t)
        for s in (-1, 1):
            if rng.random() < .12: continue
            c = path_fit(lim, q, a + s * rng.uniform(.6, 1.05), CH * rng.uniform(.28, .42), -s * rng.uniform(.2, .6), 8, .06, rng)
            if c is not None: stem(S, c, .006, .003, .0, *BARK); tips.append((c, .9, s))
    for c, k, s in tips:
        L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
        for t in ([.3, .5, .68, .85, 1.] if k == 1. else [.45, .75, 1.]): q, a = at(c, t); tuft(S, lim, q, a, .105, 70 if t == 1. else 46, rng, lt=1. if not flat else .85)
    if snow:
        for c, k, s in tips:
            for t in ([.2, .36, .52, .68, .84, .97] if k == 1. else [.55, .92]):
                q, a = at(c, t); r = rng.uniform(.042, .062) * (1.15 if k == 1. else 1.)
                if rng.random() < .16 or not lim.ok((q[0] + r, q[1] + r)) or (s < 0 and k != 1. and rng.random() < .35): continue
                for j in range(3): blob(S, A([q[0] + rng.uniform(-.5, .5) * r, q[1] + r * .32 + rng.uniform(-.1, .2) * r, .09 + rng.uniform(0, .02)]), r * rng.uniform(.6, 1.), r * rng.uniform(.38, .55), r * .6, rng.uniform(-.35, .35), rng)

CEDAR = [hx(c) for c in ('17312f', '1e3e3a', '274c43', '35604f', '4f775d')]
def cord(S, lim, path, w, rng, z, lt=1.):
    """rope of short sugi needles hugging a branchlet"""
    L = np.linalg.norm(np.diff(path, axis=0), axis=1).sum(); n = int(L / .0032)
    for i in range(n):
        t = i / n; q, a = at(path, t); ww = w * (1 - .55 * t ** 2)
        for s in (-1, 1, 0):
            aa = a + s * rng.uniform(.35, .75) + rng.uniform(-.15, .15); d = A([math.cos(aa), math.sin(aa)]); l = ww * rng.uniform(1.1, 1.7); e = q + d * l
            if not lim.ok(e) or not lim.ok(q): continue
            nn = A([d[1], -d[0]]) * .0030; b = CEDAR[rng.integers(5)] * lt * rng.uniform(.8, 1.2) * lerp(.8, 1.35, t); zz = z + (.012 if s == 0 else .004) + rng.uniform(0, .005); S.add([(*(q - nn), zz), (*(q + nn), zz), (*e, zz + .006)], [(0, 1, 2)], [b * .5, b * .5, b * 1.4])
def cedar(S, x, y, rng, snow=1., flat=False):
    lim = Lim(x, y); v0 = .5 if flat else .66; main = curve((x, y + CH * v0), .12 if not flat else 0, .9, -.45 if not flat else .06, 18, .03, rng); stem(S, main, .010, .004, 0, *BARK); cord(S, lim, main[6:], .022, rng, .02); subs = []; n = 15 if not flat else 16
    for i in range(n):
        t = lerp(.05, .95, i / (n - 1)); q, a = at(main, t)
        for s in ((-1, 1) if flat else (-1, -1, 1) if i % 2 else (-1, 1)):
            if rng.random() < .08: continue
            L = CH * ((.44 if flat else .5 if s < 0 else .24) * (1 - .55 * t)) * rng.uniform(.75, 1.1); aa = a + s * rng.uniform(.55, 1.0); c = path_fit(lim, q, aa, L, (-s * .35 if flat else -rng.uniform(.25, .75)), 9, .05, rng)
            if c is None: continue
            z = rng.uniform(.01, .05); cord(S, lim, c, .021, rng, z, rng.uniform(.75, 1.1)); subs.append((c, s))
            for k in range(3):
                q2, a2 = at(c, rng.uniform(.25, .75)); c2 = path_fit(lim, q2, a2 + rng.choice((-1, 1)) * rng.uniform(.4, .8), L * rng.uniform(.3, .5), -.3 if not flat else 0, 6, .05, rng)
                if c2 is not None: cord(S, lim, c2, .017, rng, z + .01, rng.uniform(.8, 1.2))
    if snow:
        snow_line(S, main, .042, .026, rng, .92, .10, .45)
        for c, s in subs:
            if s > 0 or rng.random() < .62: snow_line(S, c[:7], .026, .017, rng, .8, .09, .6)

BLEAF = [hx(c) for c in ('2f5143', '3e6650', '527c5c', '6b9268', '8b9b68')]
def lance(S, lim, p, a, L, W, z, col, rng):
    """narrow bamboo leaf with a midrib fold"""
    L = lim.fit(p, a, L); 
    if L < .05 or not lim.ok(p): return
    V, C = [], []; bend = rng.uniform(-.25, .25); q = A(p, float); prof = [.15, .8, 1, .9, .62, .3, .02]
    for i, w in enumerate(prof):
        aa = a + bend * i / 6; d = A([math.cos(aa), math.sin(aa)]); n = A([-d[1], d[0]]) * W * w
        V += [(*(q - n), z), (*q, z + .006), (*(q + n), z)]; k = lerp(.75, 1.2, i / 6); C += [col * k * .75, col * k * 1.2, col * k]; q = q + d * L / 6
    F = [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(6) for j in (0, 1)]; S.add(V, F, C)
def bamboo(S, x, y, rng):
    lim = Lim(x, y); main = curve((x, y + CH * .74), .10, .86, -.75, 16, .04, rng); g0, g1 = hx('33452c'), hx('6d7d4c'); stem(S, main, .006, .0025, 0, g0, g1); twigs = [main]
    for i in range(7):
        q, a = at(main, lerp(.06, .8, i / 6)); s = -1 if i % 3 else 1; c = path_fit(lim, q, a + s * rng.uniform(.4, .8), CH * rng.uniform(.28, .5), -.5, 8, .05, rng)
        if c is not None: stem(S, c, .004, .002, .004, g0, g1); twigs.append(c)
    for c in twigs:
        for t in ((.2, .35, .5, .65, .8, .92, 1.) if c is main else (.4, .7, 1.)):
            q, a = at(c, t)
            for j in range(rng.integers(3, 6)): aa = lerp(a, -1.3, rng.uniform(.15, .6)) + rng.uniform(-.65, .5); lance(S, lim, q, aa, rng.uniform(.14, .235), rng.uniform(.011, .016), .02 + rng.uniform(0, .05), BLEAF[rng.integers(5)] * rng.uniform(.75, 1.15), rng)
    for c in twigs:
        for t in ((.12, .27, .42, .57, .72, .87) if c is main else (.35, .75)):
            q, a = at(c, t); r = rng.uniform(.035, .055)
            if rng.random() < .15 or not lim.ok((q[0] + r, q[1] + r)): continue
            for j in range(3): blob(S, A([q[0] + rng.uniform(-.6, .6) * r, q[1] + r * .2 - abs(rng.uniform(-.1, .3)) * r, .10]), r * rng.uniform(.6, 1.05), r * rng.uniform(.35, .5), r * .6, a * .7 + rng.uniform(-.2, .2), rng)

TW = hx('2b201c'), hx('66503f')
def spray(S, x, y, rng, v0, n=9, up=.10, flat=False, col=TW, bend=.0, fine=True, w=1.):
    """fine branching twigs of a winter tree -> list of (path, level)"""
    lim = Lim(x, y, .012); main = curve((x, y + CH * v0), up, .92, bend, 20, .10, rng); stem(S, main, .0085 * w, .0028, .01, *col); out = [(main, 0)]
    for i in range(n):
        t = lerp(.06, .9, i / (n - 1)) + rng.uniform(-.03, .03); q, a = at(main, t); s = 1 if i % 2 else -1; L = CH * lerp(.62, .34, t) * rng.uniform(.75, 1.1); c = path_fit(lim, q, a + s * rng.uniform(.45, .9), L, -s * rng.uniform(.1, .5), 11, .13, rng)
        if c is None: continue
        stem(S, c, .0052 * w, .0024, .008, *col); out.append((c, 1)); m = 5 if fine else 3
        for j in range(m):
            q2, a2 = at(c, lerp(.18, .88, j / (m - 1))); s2 = 1 if j % 2 else -1; c2 = path_fit(lim, q2, a2 + s2 * rng.uniform(.4, .85), L * rng.uniform(.28, .5), -s2 * rng.uniform(0, .4), 7, .14, rng)
            if c2 is None: continue
            stem(S, c2, .0034 * w, .0021, .006, *col); out.append((c2, 2))
            if fine:
                for t3 in (.4, .75): q3, a3 = at(c2, t3); c3 = path_fit(lim, q3, a3 + rng.choice((-1, 1)) * rng.uniform(.4, .8), L * .15, 0, 4, .1, rng); c3 is not None and stem(S, c3, .0026, .0018, .005, *col)
    return lim, out
def forked(S, x, y, rng, v0, col=TW, L0=.31, depth=5, up=.05, w=1., keep=.70, cw=.0088):
    """irregular forking twig, thinner at every fork -> list of (path, level)"""
    lim = Lim(x, y, .010); out = []
    def grow(p, a, L, ww, d):
        c = path_fit(lim, p, a, L, rng.uniform(-.35, .35) - a * .25, max(5, int(L / .022)), .15, rng)
        if c is None: return
        stem(S, c, ww, max(ww * .68, .0021), .004 + .002 * (depth - d), *col); out.append((c, d))
        if d >= depth: return
        n = 3 if rng.random() < .35 else 2; base = rng.choice((-1, 1)); _, a1 = at(c, 1.)
        for i in range(n): s = base * (1, -1, .1)[i]; grow(c[-1], a1 + s * rng.uniform(.18, .62) * (1.25 if i else .7), L * keep * rng.uniform(.75, 1.12), max(ww * (.72 if i == 0 else .56), .0021), d + 1)
        for t in ((.35, .68) if d < 2 else (.55,)): q, a2 = at(c, t + rng.uniform(-.1, .1)); rng.random() < .8 and grow(q, a2 + rng.choice((-1, 1)) * rng.uniform(.5, 1.05), L * keep * rng.uniform(.5, .85), max(ww * .5, .0021), d + 2)
    grow(A([x, y + CH * v0]), up, L0, cw * w, 0); return lim, out
def bare(S, x, y, rng, flat=False):
    lim, tw = forked(S, x, y, rng, .5 if flat else .44)
    for c, l in tw: l = min(l, 5); snow_line(S, c + A([0, .0045 - .0006 * l]), lerp(.018, .009, l / 5), lerp(.014, .0065, l / 5) * (1.3 if flat else 1.), rng, lerp(.88, .42, l / 5), .03, .6)
    if not flat:
        for c, l in tw:
            if l in (1, 2, 3) and rng.random() < .30: r = rng.uniform(.020, .034); lim.ok((c[0][0] + r, c[0][1] + r)) and blob(S, A([c[0][0], c[0][1] + r * .4, .05]), r, r * .6, r * .6, rng.uniform(-.3, .3), rng)

REDS = [hx(c) for c in ('b42022', 'c92a22', '981a22', 'd93f29', '7a1520', 'e36432')]
def maple_leaf(S, lim, p, a, r, z, col, rng):
    if not all(lim.ok((p[0] + dx * r, p[1] + dy * r)) for dx in (-1, 1) for dy in (-1, 1)): return
    V = [(*p, z + .01)]; C = [col * .7]; lob = [(-2.25, .45), (-1.5, .72), (-.75, .95), (0, 1.1), (.75, .95), (1.5, .72), (2.25, .45)]; n = 1
    for i, (b, l) in enumerate(lob):
        for db, k in ((-.20, .42), (-.10, .72), (0, 1), (.10, .72), (.20, .42)): aa = a + b + db; V.append((p[0] + math.cos(aa) * r * l * k, p[1] + math.sin(aa) * r * l * k, z + rng.uniform(-.002, .004))); C.append(col * (1.25 if db == 0 else .95))
        if i < 6: aa = a + b + .375; V.append((p[0] + math.cos(aa) * r * .27, p[1] + math.sin(aa) * r * .27, z)); C.append(col * .8)
    S.add(V, [(0, i, i + 1) for i in range(1, len(V) - 1)], C)
def maple(S, x, y, rng, flat=False):
    lim, tw = spray(S, x, y, rng, .5, 10, 0, flat, bend=-.06, fine=False)
    for c, l in tw:
        for t in np.linspace(.12, 1, (13, 7, 4)[l]):
            q, a = at(c, t)
            for j in range(3 if t < 1 else 4): aa = (a + rng.uniform(-1.6, 1.6)) if flat else lerp(a, -1.4, rng.uniform(0, .6)) + rng.uniform(-1.1, 1.1); d = rng.uniform(.010, .042); maple_leaf(S, lim, q + A([math.cos(aa), math.sin(aa)]) * d, aa, rng.uniform(.026, .042), .02 + rng.uniform(0, .05), REDS[rng.choice(6, p=[.27, .27, .18, .14, .08, .06])] * rng.uniform(.8, 1.2), rng)
    if not flat:
        for c, l in tw:
            for t in ((.3, .62, .9) if l == 0 else (.8,) if l == 1 else ()):
                q, a = at(c, t); r = rng.uniform(.045, .068)
                if rng.random() < (.15 if l == 0 else .55) or not lim.ok((q[0] + r, q[1] + r)): continue
                for j in range(3): blob(S, A([q[0] + rng.uniform(-.6, .6) * r, q[1] + r * .32, .095]), r * rng.uniform(.6, 1.), r * rng.uniform(.36, .52), r * .55, rng.uniform(-.3, .3), rng)

PINK = [hx(c) for c in ('c23350', 'd44a66', 'a92440', 'e0708a', 'cf3c4a')]
def blossom(S, lim, p, r, z, col, rng):
    if not all(lim.ok((p[0] + dx * r, p[1] + dy * r)) for dx in (-1, 1) for dy in (-1, 1)): return
    a0 = rng.uniform(0, 6.28); sq = rng.uniform(.6, 1.); rot = rng.uniform(0, 3.14); cr, sr = math.cos(rot), math.sin(rot); T = lambda v: np.stack([(v[:, 0] * cr - v[:, 1] * sq * sr) * r + p[0], (v[:, 0] * sr + v[:, 1] * sq * cr) * r + p[1], v[:, 2] * r + z], -1)
    for k in range(5):
        a = a0 + k * 1.2566; c = A([math.cos(a) * .56, math.sin(a) * .56]); th = np.linspace(0, 6.283, 11)[:-1]; V = np.vstack([[(*c, .10)], np.stack([c[0] + .46 * np.cos(th), c[1] + .46 * np.sin(th), .22 + .1 * np.sin(th + k)], -1)]); S.add(T(V), [(0, i, i % 10 + 1) for i in range(1, 11)], np.vstack([[col * .8], np.tile(col * rng.uniform(.9, 1.25), (10, 1))]))
    for k in range(7): a = rng.uniform(0, 6.28); q = A([[0, 0, .3], [math.cos(a) * .4 - .05, math.sin(a) * .4, .45], [math.cos(a) * .4 + .05, math.sin(a) * .4 + .06, .45]]); S.add(T(q), [(0, 1, 2)], hx('f0c65a'))
def plum(S, x, y, rng):
    col = hx('17110f'), hx('43332c'); lim, tw = forked(S, x, y, rng, .42, col, .33, 3, .08, 1.15, .74)
    for c, l in tw: snow_line(S, c + A([0, .004]), lerp(.020, .011, l / 4), lerp(.017, .009, l / 4), rng, lerp(.85, .5, l / 4), .03, .6)
    for c, l in tw:
        L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); n = max(2, int(L / .026))
        for t in np.linspace(.1, 1, n):
            if rng.random() < .34: continue
            q, a = at(c, t); r = rng.uniform(.018, .027) if rng.random() < .76 else .009
            for k in range(1 if rng.random() < .6 else 2): blossom(S, lim, q + rng.uniform(-.018, .018, 2) * (1 + k), r, .055 + rng.uniform(0, .02), PINK[rng.integers(5)], rng)

def strip(S, kind, rng):
    """opaque patches: bamboo culm (nodes at the ends, u along the culm), dense dark needles, plain white (tinted by COLOR_0)"""
    if kind == 'conifer':
        xs = np.linspace(0, 1, 160); ys = np.linspace(0, SH, 24); V, C = [], []; g0, g1, pale = hx('75905c'), hx('a6b784'), hx('dcdfca')
        for x in xs:
            for y in ys:
                n = .5 + .5 * math.sin(y / SH * 6.283 * 3 + 2 * math.sin(x * 5)); c = lerp(g0, g1, .5 * n + .4 * x); e = min(x, 1 - x); c = lerp(c, pale, .8 * float(sstep(.055, .018, 1 - x))); c = c * lerp(.35, 1, float(sstep(.0, .016, e))); V.append((x, y, -.2)); C.append(c * lerp(.85, 1.08, .5 + .5 * math.sin(y / SH * 6.283 * 9 + 7 * math.sin(x * 3))))
        S.add(V, [(i * 24 + j, i * 24 + 24 + j, i * 24 + 25 + j, i * 24 + 1 + j) for i in range(159) for j in range(23)], C)
        S.add([(1, 0, -.2), (1.5, 0, -.2), (1.5, SH, -.2), (1, SH, -.2)], [(0, 1, 2, 3)], hx('1c3833'))
        for i in range(2600):
            p = A([rng.uniform(1.0, 1.5), rng.uniform(0, SH)]); a = rng.uniform(0, 6.28); e = p + A([math.cos(a), math.sin(a)]) * .045; n = A([math.sin(a), -math.cos(a)]) * .0028; z = rng.uniform(-.19, -.10)
            if 1.0 < e[0] < 1.5 and 0 < e[1] < SH: S.add([(*(p - n), z), (*(p + n), z), (*e, z + .01)], [(0, 1, 2)], NEEDLE[rng.integers(5)] * 1.25)
    else: S.add([(0, 0, -.2), (1.5, 0, -.2), (1.5, SH, -.2), (0, SH, -.2)], [(0, 1, 2, 3)], (.8, .8, .8))
    S.add([(1.5, 0, -.2), (2, 0, -.2), (2, SH, -.2), (1.5, SH, -.2)], [(0, 1, 2, 3)], (.8, .8, .8))

def bleed(rgb, a):
    lv = [(rgb * a[..., None], a.copy())]
    while lv[-1][1].shape[0] > 2: f = lambda x: (x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4; lv.append((f(lv[-1][0]), f(lv[-1][1])))
    c, w = lv[-1]; cur = c / np.maximum(w, 1e-6)[..., None]
    for c, w in reversed(lv[:-1]): up = cur.repeat(2, 0).repeat(2, 1); k = np.clip(w * 4, 0, 1)[..., None]; cur = lerp(up, c / np.maximum(w, 1e-6)[..., None], k)
    return cur

DRAW = dict(pine0=lambda *a: pine(*a), pine1=lambda *a: pine(*a), pine_flat=lambda *a: pine(*a, snow=0, flat=True), cedar0=lambda *a: cedar(*a), cedar1=lambda *a: cedar(*a), cedar_flat=lambda *a: cedar(*a, snow=0, flat=True), bamboo0=bamboo, bamboo1=bamboo,
            bare0=bare, bare1=bare, bare_flat=lambda *a: bare(*a, flat=True), maple0=maple, maple1=maple, maple_flat=lambda *a: maple(*a, flat=True), plum0=plum, plum1=plum)
def build(kind, seed=4):
    os.makedirs(OUT, exist_ok=True); S = Soup(); strip(S, kind, np.random.default_rng(1))
    for k, n in enumerate(CELLS[kind]): CUR[0] = float(k % 2); DRAW[n](S, float(k % 2), SH + (k // 2) * CH, np.random.default_rng(seed * 100 + k))
    sc = bpy.data.scenes.new('atlas'); me = bpy.data.meshes.new('atlas'); V = np.vstack(S.v); me.from_pydata(V.tolist(), [], S.f); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4), np.float32); c[:, :3] = np.vstack(S.c); ca.data.foreach_set('color', c.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); print('[atlas]', kind, len(me.polygons), 'faces')
    ob = bpy.data.objects.new('atlas', me); sc.collection.objects.link(ob); m = bpy.data.materials.new('atlas'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; df = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vc.outputs[0], df.inputs[0]); nt.links.new(df.outputs[0], o.inputs[0]); me.materials.append(m)
    w = bpy.data.worlds.new('atlas'); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.93, .97, 1, 1); bg.inputs[1].default_value = .72; sc.world = w
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 1.1; s.data.angle = .6; s.rotation_euler = (math.radians(-52), 0, 0); sc.collection.objects.link(s)          # soft light from the top of the picture
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2; cam.location = (1, 1, 5); sc.collection.objects.link(cam); sc.camera = cam; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2; r.film_transparent = True; r.resolution_x = r.resolution_y = N; r.filter_size = 1.1
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; sc.view_settings.view_transform = 'Standard'; p = os.path.join(OUT, '_raw.png'); r.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name)
    im = bpy.data.images.load(p); px = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(N, N, 4); bpy.data.images.remove(im); os.remove(p); bpy.data.scenes.remove(sc)
    a = px[..., 3]; rgb = px[..., :3]; rgb = bleed(rgb, (a > .6) * a); alpha = np.clip((a - .42) * 1.6 + .5, 0, 1) * (a > .02); alpha[:int(SH * 1024) - 1] = 1
    out = np.ones((N, N, 4), np.float32); out[..., :3] = lin2s(np.clip(rgb, .004, .92)); out[..., 3] = alpha; im = bpy.data.images.new('leaf_' + kind, N, N, alpha=True); im.pixels.foreach_set(out.ravel()); im.file_format = 'PNG'; im.filepath_raw = os.path.join(OUT, f'leaf_{kind}.png'); im.save(); np.save(os.path.join(OUT, f'leaf_{kind}_a.npy'), (alpha[::4, ::4] * 255).astype(np.uint8))
    print('[atlas]', kind, 'coverage', round(float((alpha > .5).mean()), 3))
def ensure():
    for k in CELLS:
        if not os.path.exists(os.path.join(OUT, f'leaf_{k}.png')): build(k)
if __name__ == '__main__':
    av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for k in av or CELLS: build(k)
