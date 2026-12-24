"""Held tools (rigid, origin at the grip, shaft along +Z = +Y in glTF, front -Y) and carried things (skinned) of the people kit; one common tile.
Things that hang (lantern, bucket, basket) have their origin at the handle and hang towards -Z: the game keeps them upright."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H, hero_kit as K, figures_core as Q, figures_wear as W, figures_kit as FK
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, noise, fbm, curve
from hero_kit import v2
from figures_core import gp, tp, KP, FREE, MAIN, SECOND, ACCENT, INNER, HAIR, CL, SK
O_ = lambda P: H.one(P, 'chest')


def wood(tone='8a6640', f=(300, 14), rough=.62):
    @v2
    def p(q): u, v = q.st.T; n = noise(np.stack([u * f[0], v * f[1], u * 0], 1), 1, 2); m = noise(np.stack([u * f[0] * .3, v * f[1] * .5, u * 0], 1), 1, 4); return dict(col=np.clip(rgb(tone)[None] * (.92 + .20 * n + .18 * m)[:, None], 0, 1), h=.0003 * n, rough=rough)
    return p
def steel(tone='8d949c', rough=.32, rust=.4):
    @v2
    def p(q): n = fbm(q.P, 60, 3); k = rust * ss(.1, .6, n); return dict(col=np.clip(mix(rgb(tone)[None] * (1 + .2 * n)[:, None], rgb('4a2d1e')[None], k), 0, 1), rough=rough + .4 * k, metal=.9 * (1 - k), h=.0003 * n)
    return p
def bamboo(tone='b79a55'):
    @v2
    def p(q): u, v = q.st.T; k = np.abs(v / .16 % 1 - .5) * 2; n = noise(np.stack([u * 400, v * 8, u * 0], 1), 1, 2); return dict(col=np.clip(mix(rgb(tone)[None] * (.95 + .14 * n)[:, None], rgb('5a4420')[None], ss(.94, .99, k) * .8), 0, 1), h=.0014 * bump(k, .97, .02), rough=.42)
    return p
def lathe(rows, p, n=40, rc=((9, 18), (5, 10), (3, 6)), zone=FREE, c=(0, 0, 0), isl='lathe', caps=(True, True), w=None, dens=1., sq=1., out=None):
    r = spline(np.array([(a, b, 0) for a, b in rows], float), 50); a = np.arange(n) / n * TAU; G = np.array([np.stack([c[0] + x * np.sin(a), c[1] - x * sq * np.cos(a), np.full(n, c[2] + z)], 1) for x, z, _ in r]); return gp(G, p, rc, zone, True, w=w, isl=isl, dens=dens, caps=caps, crease=60, out=out)
def rod(z0, z1, r, p, n=8, zone=FREE, lv=3, w=None, isl='rod', m=7, r1=None, c=(0, 0)): return tp(np.stack([np.full(m, c[0]), np.full(m, c[1]), np.linspace(z0, z1, m), np.linspace(r, r1 or r, m)], 1), n, p, lv, zone, w, isl, up=(0, 1, 0), step=3, caps=(True, True))
def slab(G, p, th, rc, zone=FREE, isl='slab', w=None, out=None): return gp(G, p, rc, zone, th=th, hem=None, th1=True, isl=isl, w=w, out=G.mean((0, 1)) + V(0, .5, 0) if out is None else out, crease=40)
def ropet(P, r=.006, lv=1, w=None, tone='b39458', zone=FREE, n=9): return tp(np.c_[spline(P, n), np.full(n, r)], 5, W.ropep(tone), lv, zone, w, 'trope')


def broom():
    o = [rod(-.55, .75, .0115, bamboo())]; s = W.strawp('a88750', frayd=.35, dens=300); G = lambda k, z: np.array([[(x * wd * k, d * k * math.cos(x * 1.3), zz) for x in np.linspace(-1, 1, 30)] for zz, wd, d in zip(np.linspace(-.42, -.95, 36), np.interp(np.linspace(0, 1, 36), [0, .15, 1], [.030, .042, .150]), np.interp(np.linspace(0, 1, 36), [0, .2, 1], [.022, .030, .042]))])
    for sg in (1, -1): o.append(gp(G(1, 0) * V(1, sg, 1), s, ((8, 8), (4, 5), (2, 3)), FREE, isl='brs', out=V(0, 0, -.7), dens=.8))
    return o + [ropet([(.044 * math.sin(a), .032 * math.cos(a), z) for a in np.linspace(0, TAU, 9)], .006, 2, tone='7a2a20') for z in (-.47, -.52)]
def spear():
    o = [rod(-1.05, 1.02, .0135, wood('3a2420', rough=.35)), rod(.99, 1.06, .019, steel('9a7c42', .4)), lathe([(.012, 1.05), (.020, 1.07), (.006, 1.09)], steel(), 24, ((4, 8), (3, 5), None))]; t = np.linspace(0, 1, 20)[:, None]; x = np.linspace(-1, 1, 9); wd = np.interp(t[:, 0], [0, .1, .7, 1], [.010, .017, .013, .0005]); G = np.stack([wd[:, None] * x, -.0045 * (1 - np.abs(x))[None] * (1 - t) ** .3, np.broadcast_to(1.08 + .24 * t, (20, 9))], -1); o += [gp(G * V(1, s, 1), steel('b9c0c6', .22, .1), ((6, 3), (3, 3), (2, 3)), FREE, isl='blade', out=V(0, .2 * s, 1.2), crease=30) for s in (1, -1)]; o.append(W.blob((0, 0, 1.0), (.034, .034, .038), W.strawp('a83a2c', '5a1712', frayd=.4, dens=160), ACCENT, None, 'tuft', 1., ((6, 9), (3, 5), None), .002)); return o
def staff(): return [rod(-.95, .75, .015, wood('7a5a38'), 8), lathe([(.012, .74), (.022, .765), (.020, .79), (.004, .805)], wood('5d4128'), 24, ((5, 8), (3, 5), None))]
def axe():
    o = [tp(np.array([(0, 0, -.18, .016), (0, .004, -.05, .013), (0, 0, .20, .013), (0, -.012, .42, .016), (0, -.012, .52, .015)]), 8, wood('a67c4b'), 3, FREE, None, 'haft', up=(1, 0, 0), step=2, caps=(True, True))]; t = np.linspace(0, 1, 14)[:, None]; k = np.linspace(-1, 1, 12); h = np.interp(t[:, 0], [0, .3, 1], [.030, .032, .062]); d = np.interp(t[:, 0], [0, .25, 1], [.017, .016, .0006]); y = .022 - .150 * t
    for s in (1, -1): G = np.stack([np.broadcast_to(s * d[:, None], (14, 12)), y + .012 * k[None] ** 2 * t, .455 + h[:, None] * k - .010 * t * (k < 0)], -1); o.append(gp(G, steel('7c838a', .35, .5), ((5, 4), (3, 3), (2, 2)), FREE, isl='axeh', out=V(0, 0, .455), crease=40))
    return o + [lathe([(.001, .018), (.030, .018), (.030, -.002), (.001, -.002)], steel('5a5f64'), 16, ((4, 8), None, None), c=(0, .012, .447), isl='axb')]
def hammer(): return [rod(-.16, .24, .012, wood('a67c4b')), W.blob((0, 0, .245), (.026, .062, .026), steel('5c6268', .45, .5), FREE, None, 'hhead', .35, ((7, 12), (4, 8), (3, 4)), 0)]
def umbrella():
    """oiled paper on bamboo ribs"""
    @v2
    def p(q): a = q.c * TAU; ribs = np.abs(np.sin(a * 16)); r = q.r; c = rgb('dcdcdc')[None] * (1 + .06 * fbm(q.P, 24, 3))[:, None]; c = c * (1 - .45 * ss(.12, .02, ribs))[:, None]; c = mix(c, rgb('f8f8f8')[None], ss(.50, .515, r) * ss(.74, .725, r) * .9); c = mix(c, rgb('303030')[None], ss(.965, .975, r) + ss(.09, .08, r)); return dict(col=np.clip(c, 0, 1), h=-.0016 * ss(.25, 0, ribs), rough=.45)
    a = np.arange(64) / 64 * TAU; G = np.array([np.stack([r * np.sin(a) * (1 - .012 * np.sin(a * 16) ** 2 * (i > 4)), -r * np.cos(a) * (1 - .012 * np.sin(a * 16) ** 2 * (i > 4)), np.full(64, z)], 1) for i, (r, z, _) in enumerate(spline(np.array([(.008, 1.02, 0), (.18, .985, 0), (.38, .905, 0), (.56, .795, 0)]), 24))]); o = [gp(G, p, ((5, 32), (3, 16), (2, 8)), MAIN, True, isl='wag', dens=.8, caps=(True, False)), rod(-.22, 1.04, .0095, bamboo('8d6b3c'))]
    for i in range(16): b = i / 16 * TAU + .1; d = V(math.sin(b), -math.cos(b), 0); o.append(tp(np.c_[[d * .012 + V(0, 0, .62), d * .30 + V(0, 0, .925)], [.0028, .0024]], 3, rgb('9c7a45'), 1, FREE, None, 'rib'))
    return o + [rod(.60, .645, .017, wood('5b3d22'), 8, lv=1), lathe([(.012, 1.01), (.022, 1.02), (.014, 1.05), (.003, 1.06)], wood('2c211c'), 20, ((4, 8), None, None))]
def lantern():
    @v2
    def p(q): v = q.r * 13; k = np.abs(v % 1 - .5) * 2; c = rgb('ffe2ac')[None] * (.98 + .05 * fbm(q.P, 30, 2))[:, None]; g = 1 - .30 * np.abs(q.r - .5) * 2; m = ss(.040, .037, np.hypot(q.P[:, 0], q.P[:, 2] + .245)) * ss(.028, .031, np.hypot(q.P[:, 0], q.P[:, 2] + .245)) * (q.P[:, 1] < 0); c = mix(c * g[:, None], rgb('8a2a1a')[None], m * .9); return dict(col=np.clip(c * (1 - .22 * ss(.8, 1, k))[:, None], 0, 1), h=.0022 * (1 - k ** 3), rough=.7)
    o = [lathe([(.045, -.125), (.078, -.15), (.098, -.20), (.102, -.245), (.098, -.29), (.078, -.34), (.045, -.365)], p, 48, ((9, 18), (5, 10), (3, 6)), isl='paper', caps=(False, False))]
    for z in (-.118, -.372): o.append(lathe([(.001, .010), (.050, .010), (.053, 0), (.050, -.012), (.001, -.012)], wood('1f1a1a', rough=.35), 24, ((5, 14), (3, 8), (2, 5)), c=(0, 0, z), isl='lcap'))
    o += [ropet([(-.046, 0, -.112), (-.040, 0, -.05), (0, 0, -.012), (.040, 0, -.05), (.046, 0, -.112)], .0028, 1, tone='3c3430'), rod(-.02, .02, .008, wood('5b3d22'), 6, lv=2)]; return o
def bucketp(tone='a98455'):
    @v2
    def p(q): u, v = q.st.T; k = np.abs(q.c * 14 % 1 - .5) * 2; n = noise(np.stack([u * 260, v * 12, u * 0], 1), 1, 2); c = rgb(tone)[None] * (.95 + .18 * n + .16 * np.sin(np.floor(q.c * 14) * 2.4))[:, None]; c = c * (1 - .55 * ss(.93, 1, k))[:, None]; b = np.maximum(bump(q.r, .22, .05), bump(q.r, .82, .05)) > .5; c = np.where(b[:, None], rgb('b99652')[None] * (.8 + .3 * np.sin(u * 700 + v * 900))[:, None], c); return dict(col=np.clip(c, 0, 1), h=.003 * b - .001 * ss(.93, 1, k) * ~b, rough=.75)
    return p
def bucket(c=(0, 0, 0), w=None, water=True, k=1.):
    z = c[2]; q = lambda *r: [(a * k, b * k) for a, b in r]; o = [lathe(q((.112, -.42), (.130, -.30), (.138, -.17)), bucketp(), 56, ((5, 18), (3, 10), (2, 6)), c=c, isl='buck', caps=(True, False), w=w), lathe(q((.137, -.17), (.124, -.17), (.120, -.21)), wood('8f6d44'), 40, ((3, 18), None, None), c=c, isl='rimb', caps=(False, False), w=w, out=lambda P: P * V(0, 0, 1) + V(c[0], c[1], -9))]
    o.append(lathe(q((.121, -.205), (.06, -.204), (.002, -.204)), v2(lambda s: dict(col=np.repeat(rgb('2b4148')[None], len(s.P), 0) * (1 + .3 * ss(.6, 1, s.r)[:, None]), rough=.08)), 32, ((2, 14), (2, 8), None), c=c, isl='wat', caps=(False, False), w=w, out=V(*c) + V(0, 0, -.6 * k))); return o
def handle(c=(0, 0, 0), w=None, k=1.): return tp(np.c_[np.array([(s * .134 * k + c[0], c[1], c[2] + z * k) for s, z in ((-1, -.19), (-.99, -.08), (-.6, -.012), (0, 0), (.6, -.012), (.99, -.08), (1, -.19))]), np.full(7, .008 * k)], 6, wood('b08a55'), 2, FREE, w, 'hdl', step=2)
def basketp(tone='b18c52', s=.012, dark='4a3418'):
    @v2
    def p(q): u, v = q.st.T; i, j = np.floor(u / s), np.floor(v / s); a = ((i + j) % 2) > 0; x, y = u / s % 1 - .5, v / s % 1 - .5; t = np.where(a, np.abs(y), np.abs(x)); r = np.where(a, np.cos(x * math.pi), np.cos(y * math.pi)); c = rgb(tone)[None] * (.78 + .24 * r + .10 * noise(np.stack([i * 3.1, j * 2.7, i * 0], 1), 1, 1))[:, None]; g = ss(.36, .47, t); return dict(col=np.clip(mix(c, rgb(dark)[None], g * .9), 0, 1), h=.0016 * r - .002 * g, rough=.8)
    return p
def basket():
    o = [lathe([(.10, -.40), (.145, -.36), (.165, -.27), (.170, -.20)], basketp(), 64, ((6, 20), (4, 10), (2, 6)), isl='bskt', caps=(True, False)), tp(np.c_[np.array([(.171 * math.sin(a), -.171 * math.cos(a), -.20) for a in np.linspace(0, TAU, 25)]), np.full(25, .008)], 5, W.ropep('a07c44'), 2, FREE, None, 'brim2'), tp(np.c_[np.array([(s * .168, 0, z) for s, z in ((-1, -.2), (-.95, -.08), (-.55, -.012), (0, 0), (.55, -.012), (.95, -.08), (1, -.2))]), np.full(7, .009)], 6, W.ropep('a07c44'), 2, FREE, None, 'bhdl', step=2)]; r = np.random.default_rng(4)
    for i in range(9): a = i * 2.4; d = .10 * math.sqrt(i / 9); o.append(W.blob((d * math.sin(a), d * math.cos(a), -.205 + .02 * (i < 4) + r.uniform(-.01, .01)), (.040, .040, .036), v2(lambda q: dict(col=np.clip(mix(rgb('c65a24')[None], rgb('e09a3c')[None], .5 + .5 * fbm(q.P, 40, 2)), 0, 1), rough=.35)), FREE, None, 'kaki', 1., ((5, 8), (3, 5) if i < 5 else None, None), 0))
    return o
def pipe(): return [tp(np.array([(0, .02, -.10, .0035), (0, .015, -.07, .0055), (0, .006, -.03, .0055)]), 6, steel('b08d4a', .3, .1), 2, FREE, None, 'kis', up=(1, 0, 0), step=1, caps=(True, False)), tp(np.array([(0, .006, -.03, .0050), (0, .0, .06, .0050), (0, -.004, .13, .0050)]), 6, wood('6e3e22'), 2, FREE, None, 'kis2', up=(1, 0, 0), step=1), tp(np.array([(0, -.004, .13, .0055), (0, -.008, .165, .0055), (0, -.022, .180, .0060), (0, -.034, .181, .010), (0, -.040, .181, .0105)]), 7, steel('b08d4a', .3, .1), 2, FREE, None, 'kis3', up=(1, 0, 0), step=2, caps=(False, True))]
def tray():
    lq = v2(lambda q: dict(col=np.repeat(rgb('5a1a16')[None], len(q.P), 0) * (1 + .2 * fbm(q.P, 20, 2))[:, None], rough=.25)); cel = v2(lambda q: dict(col=np.clip(mix(rgb('7f9a8a')[None], rgb('4a6458')[None], np.clip(.4 + fbm(q.P, 40, 2), 0, 1)), 0, 1), rough=.25)); iron = v2(lambda q: dict(col=np.repeat(rgb('2a2b2e')[None], len(q.P), 0), h=.0012 * ss(.5, .2, np.hypot(np.sin(q.c * TAU * 22), np.sin(q.r * 60))), rough=.45)); o = [lathe([(.001, .0), (.15, .0), (.172, .006), (.180, .030), (.174, .030), (.164, .010), (.001, .008)], lq, 48, ((9, 24), (5, 12), (3, 7)), isl='tray'), lathe([(.030, .010), (.058, .030), (.064, .055), (.050, .082), (.020, .090), (.018, .094), (.008, .102), (.001, .104)], iron, 40, ((10, 16), (5, 9), (3, 5)), c=(-.05, .02, 0), isl='pot'), tp(np.array([(-.012 + .0, .02, .050, .010), (.014, .02, .062, .008), (.028, .02, .080, .006)]), 6, rgb('2a2b2e'), 1, FREE, None, 'spout', step=1), tp(np.array([(-.095, .02, .078, .003), (-.085, .02, .125, .0035), (-.05, .02, .142, .0035), (-.015, .02, .125, .0035), (-.005, .02, .078, .003)]), 5, rgb('2a2b2e'), 1, FREE, None, 'poth')]
    for x, y in ((.075, -.055), (.085, .055), (.0, -.095)): o.append(lathe([(.014, .010), (.027, .022), (.031, .052), (.027, .051), (.022, .026), (.001, .022)], cel, 24, ((6, 10), (3, 6), None), c=(x, y, 0), isl='cup'))
    return o
def fan():
    @v2
    def p(q): x, z = q.P[:, 0], q.P[:, 2]; a = np.arctan2(x, z + .02); r = np.hypot(x, z + .02); rib = np.abs(np.sin(a * 21)); c = rgb('f0e8d8')[None] * (1 - .16 * ss(.25, 0, rib))[:, None]; s = np.hypot(x - .02, z - .165); c = mix(c, rgb('c2382a')[None], ss(.036, .034, s) * .95); w = np.sin(x * 60 + 2) * .012; c = mix(c, rgb('34507a')[None], ss(.004, -.002, z - .125 - w) * .85); return dict(col=np.clip(c, 0, 1), rough=.75, h=-.0004 * ss(.3, 0, rib))
    t = np.linspace(0, 1, 26)[:, None]; k = np.linspace(-1, 1, 30); z = .055 + .20 * t; wd = .112 * np.sin(np.clip(.22 + .74 * t, 0, 1) * math.pi) ** .55; G = np.stack([wd * k, .008 * k[None] ** 2 + 0 * t, np.broadcast_to(z, (26, 30)) - .012 * k[None] ** 2], -1); return [gp(G, p, ((8, 9), (5, 6), (3, 4)), FREE, isl='uchi', out=V(0, 1, .15), th=.002, hem=None), rod(-.09, .10, .006, bamboo(), 6, lv=2, r1=.004)]
def fishrod(): return [rod(-.25, 1.6, .012, bamboo(), 7, r1=.003, m=9), ropet([(0, 0, 1.6), (0, -.12, 1.35), (0, -.16, .9), (0, -.17, .35)], .0008, 1, tone='d8d8d0', n=6)]
def shamisen():
    """three strings: square body of skin on wood, long neck. grip = middle of the neck"""
    sk_ = v2(lambda q: dict(col=np.clip(mix(rgb('efe6d2')[None] * (1 + .05 * fbm(q.P, 30, 2))[:, None], rgb('4a2a1c')[None], ss(.068, .072, np.maximum(np.abs(q.P[:, 0]), np.abs(q.P[:, 2] + .52)))), 0, 1), rough=.6)); o = [W.blob((0, .02, -.52), (.088, .036, .098), wood('4a2a1c', rough=.3), FREE, None, 'dobd', .30, ((9, 16), (5, 10), (3, 6)), 0)]; x = np.linspace(-.078, .078, 16); G = np.array([[(a, -.018 - .0015 * (1 - (a / .078) ** 2), z) for a in x] for z in np.linspace(-.435, -.605, 16)]); o += [gp(G, sk_, ((3, 3), (2, 2), None), FREE, isl='skn', out=V(0, .2, -.52)), rod(-.45, .34, .0125, wood('3a2018', rough=.28), 8), tp(np.array([(0, 0, .33, .012), (0, .010, .37, .014), (0, .032, .42, .012), (0, .062, .44, .009)]), 6, wood('3a2018', rough=.28), 2, FREE, None, 'neckh', up=(1, 0, 0), step=2, caps=(False, True))]
    for i, zz in enumerate((.355, .385, .41)): s = 1 if i % 2 else -1; o.append(tp(np.array([(0, .012 + i * .008, zz, .0035), (s * .05, .014 + i * .008, zz, .0045), (s * .062, .014 + i * .008, zz, .007)]), 5, rgb('e8dcc0'), 1, FREE, None, 'peg', caps=(False, True)))
    return o + [tp(np.array([(d, -.0145, .34, .0006), (d * 1.2, -.024, -.55, .0006)]), 3, rgb('f2ead0'), 1, FREE, None, 'stg') for d in (-.005, 0, .005)]


def wh(P): return H.one(P, 'chest')
def yoke():
    """pole across the shoulders, two buckets on ropes"""
    y, z = .075, 1.515; o = [tp(np.array([(x, y, z + .030 - .10 * (abs(x) / .85) ** 2, .017 - .005 * abs(x) / .85) for x in np.linspace(-.85, .85, 13)]), 8, bamboo('a5813f'), 3, FREE, wh, 'pole', up=(0, 1, 0), step=3, caps=(True, True))]
    for s in (1, -1): c = (s * .80, y, .78); o += bucket(c, wh, k=1.12); o += [ropet([(s * .80, y, z - .045), (s * .80 + d * .06, y + e, 1.0), (s * .80 + d * .150, y + e * 1.5, .60)], .0045, 1, wh, n=5) for d, e in ((1, 0), (-1, 0))]
    return o
def backbasket():
    """wood carrier with a load of branches"""
    c = V(0, .27, 1.20); o = [tp(np.array([(s * .15, .150, .86, .013), (s * .145, .165, 1.2, .012), (s * .13, .175, 1.56, .011)]), 6, wood('7d5c38'), 2, FREE, wh, 'ladd', step=1, caps=(True, True)) for s in (1, -1)]; r = np.random.default_rng(7)
    for i in range(26): a, b = divmod(i, 5); x = (b - 2) * .066 + .03 * (a % 2) + r.uniform(-.01, .01); y = .20 + (b * 0) + r.uniform(-.01, .015) + .062 * (a % 3); z = .98 + .075 * a + r.uniform(-.015, .015); L = r.uniform(.24, .31); R = r.uniform(.020, .032); t = r.uniform(-.04, .04); o.append(tp(np.array([(x * .3 - L, y, z - t, R), (x * .3, y + r.uniform(-.008, .008), z, R * 1.05), (x * .3 + L, y, z + t, R * .9)]), 7, wood('6a5038', (120, 30), .9), 2 if i % 2 else 3, FREE, wh, 'log', step=1, caps=(True, True)))
    for s in (1, -1): o.append(tp(np.c_[spline([(s * .13, .165, 1.45), (s * .115, .09, 1.51), (s * .10, -.01, 1.52), (s * .115, -.10, 1.42), (s * .15, -.06, 1.25), (s * .16, .10, 1.10)], 12), np.full(12, .010)], 6, W.ropep('a58a55'), 2, FREE, lambda P: H.w_arm(P, shoulder=(.05, .2)), 'bstr'))
    for z in (1.08, 1.32): o.append(ropet([(-.10, .150, z), (-.12, .36, z), (.12, .36, z), (.10, .150, z)], .007, 2, wh))
    return o
def babyparts(c, R, w, sling=True):
    """bundle with a small sleeping head"""
    A = lambda p: (np.asarray(p, float) @ R.T) + c; sk_ = v2(lambda q: (lambda p: dict(col=np.clip(mix(mix(np.repeat(rgb('e6b599')[None], len(p), 0), rgb('d8806c')[None], .55 * np.exp(-((np.abs(p[:, 0]) - .036) / .016) ** 2 - ((p[:, 2] - .115) / .015) ** 2) * (p[:, 1] < -.02)), rgb('3a2420')[None], (p[:, 1] < -.03) * np.maximum(bump(p[:, 2] - .008 * np.cos((np.abs(p[:, 0]) - .024) * 110), .1235, .0018) * (np.abs(np.abs(p[:, 0]) - .024) < .013), .7 * bump(p[:, 2], .0905, .0018) * (np.abs(p[:, 0]) < .010))), 0, 1), rough=.55))((q.P - c) @ R)); u, v = np.meshgrid(np.arange(48) / 48 * TAU, np.linspace(-1.5, 1.5, 40)); r = np.stack([.066 * np.cos(v) * np.sin(u) * (1 + .10 * np.sin(-v)), -.068 * np.cos(v) * np.cos(u), .072 * -np.sin(v)], -1); r[..., 1] -= .012 * np.exp(-(r[..., 0] / .010) ** 2 - ((r[..., 2] + .012) / .010) ** 2) * (r[..., 1] < 0); r[..., 1] -= .006 * np.exp(-((np.abs(r[..., 0]) - .034) / .018) ** 2 - ((r[..., 2] + .022) / .018) ** 2) * (r[..., 1] < 0); head_ = gp(A(r + V(0, 0, .125)), sk_, ((12, 16), (6, 9), (4, 5)), FREE, True, w=w, isl='bhead', dens=.8, caps=(True, True), out=A(V(0, 0, .125)))
    b = np.stack([.098 * np.cos(v) ** .8 * np.sin(u), -.082 * np.cos(v) ** .8 * np.cos(u), .135 * -np.sin(v) - .055], -1); f = W.fab('dcdcdc', '787878', pat=W.both(W.quilt(.034))); o = [head_, gp(W.crumple(A(b), True, A(V(0, 0, -.05)), .006, (16, 16), 3), f, ((10, 16), (6, 9), (3, 5)), SECOND, True, w=w, isl='bbody', dens=.7, caps=(True, True), out=A(V(0, 0, -.05)))]; k = np.arange(40) / 40 * TAU; hd = np.array([np.stack([(.072 + d) * np.sin(k), -.004 - (.074 + d) * np.cos(k) * np.where(np.cos(k) > 0, .92, 1.0), .125 + h + .050 * np.cos(k) * a], 1) for d, h, a in ((-.006, .005, .0), (.004, .012, -.1), (.004, .030, -.3), (-.006, .050, -.4), (-.030, .072, -.3), (-.066, .080, 0))]); hd[:3, :, 2] += .0; o.append(gp(W.crumple(W.dense(A(hd), 30, 48, True), True, A(V(0, 0, .12)), .002, (30, 30), 5), W.fab('e8e8e8', '9a9a9a'), ((6, 14), (4, 8), None), ACCENT, True, w=w, isl='bcap', dens=.7, caps=(False, True), out=A(V(0, 0, .12)))); return o
def baby_back():
    c = V(0, .205, 1.335); w = wh; o = babyparts(c + V(0, 0, .02), H.rotm(-10, 0, 0) @ np.diag([1., 1, 1]), w); f = W.fab('d0d0d0', '606060', pat=W.stripes(.024, .35, .6))
    o.append(gp(W.crumple(W.dense(np.array([[(x * wd, .195 + .105 * math.cos(x * 1.45) - .105 * (1 - math.cos(x * 1.45)) * .5, z) for x in np.linspace(-1, 1, 12)] for z, wd in ((1.36, .140), (1.30, .150), (1.22, .145), (1.15, .13))]), 50, 60), False, V(0, .1, 1.25), .004, (14, 14), 3), f, ((6, 12), (4, 7), (2, 4)), ACCENT, th=.004, w=w, isl='slng', out=V(0, .1, 1.25)))
    for s in (1, -1): o.append(tp(np.c_[spline([(s * .135, .20, 1.36), (s * .115, .10, 1.50), (s * .10, .0, 1.520), (s * .085, -.11, 1.43), (s * -.02, -.158, 1.28), (s * -.13, -.09, 1.15), (s * -.155, .03, 1.13), (s * -.13, .17, 1.17)], 18), np.full(18, .020), np.full(18, .008)], 6, f, 2, ACCENT, lambda P: H.w_arm(P, shoulder=(.05, .2)), 'bstrap', up=(0, 0, 1)))
    return o
def baby(): return babyparts(V(0, 0, 0), H.rotm(0, 0, 0), None)


TOOLS = dict(broom=broom, spear=spear, staff=staff, axe=axe, hammer=hammer, umbrella=umbrella, lantern=lantern, bucket=lambda: bucket() + [handle()], basket=basket, pipe=pipe, tray=tray, fan=fan, rod=fishrod, shamisen=shamisen, baby=baby)
WORN = dict(yoke=yoke, wood=backbasket, baby=baby_back)


def build(names):
    P = {'tool_' + k: [q for q in f() if q] for k, f in TOOLS.items()}; P |= {'add_' + k: [q for q in f() if q] for k, f in WORN.items()}; seen = {}
    for k, L in P.items():
        for q in L:
            p = q.lods[0]
            if p is None: continue
            if p.isl in seen and seen[p.isl][0] != k: p.isl = p.isl if seen[p.isl][1] == round(float(p.ST.max()), 1) else p.isl + k
            p.shared = p.isl in seen; seen.setdefault(p.isl, (k, round(float(p.ST.max()), 1)))
            for l in q.each(): l.isl = p.isl
    A = [q for L in P.values() for q in L]; M = Q.paint_tile(A, 1024, 768)
    for k, L in P.items(): Q.finish(k, L, M, (1024, 768), ao=.12, strength=.75, rigid=k.startswith('tool_'))
