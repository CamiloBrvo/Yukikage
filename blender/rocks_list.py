"""The rocks themselves. Blender space: front = -Y, foot at z 0. Names, sizes and LODs: src/core/catalog.js and docs/WORLD2.md 9.1"""
import math, numpy as np
from rocks_sdf import *; from rocks_form import *
import rocks_look as LK
from rocks_extra import icicles, collar
T3 = (6800, 1300, 300); ALL = {}
def setup(g): globals().update({k: g[k] for k in ('finish', 'volume', 'carved', 'roughen', 'debris', 'save')}); import rocks_ice; rocks_ice.setup(globals()); ALL.update(rocks_ice.ALL)
def rock(f): ALL[f.__name__] = f; return f
def hide_back(c, n): return np.where((n[:, 1] > .45) & (c[:, 1] > 0), .3, 1.) * np.where(c[:, 2] < .05, .4, 1.)        # wall pieces: their back goes into the slope


def masses(r, items):
    """envelope made of leaning blocks: items = [(size, centre, rotation, corner cuts)]"""
    S = [stone(s, r, nc, .10, (.80, .96), rot, at) for s, at, rot, nc in items]
    def env(P): return np.min(np.stack([np.max(np.stack([P @ np.asarray(n, F4) - d for n, d in s], 0), 0) for s in S], 0), 0)
    return env


# ------------------------------------------------------------------ granite: core stones with rounded edges and a few joints
def core(name, seed, lo, hi, h, bodies, thick, tris=T3, k=1., joint=(1.5, .05, .06), rubble=(), sink=.25, wet=1., shape=.03, wetfoot=.35, **kw):
    """bodies: [(size, centre, rotation, corner cuts, rounding)]"""
    r = np.random.default_rng(seed); v = volume(lo, hi, h, k, thick)
    for s, at, rot, nc, rr in bodies: p = stone(s, r, nc, .13, (.78, .97), rot, at); put(v, lambda P, p=p, rr=rr: rounded(P, p, rr), (at, np.full(3, np.linalg.norm(s) / 2 + .1)), .02 * k)
    J = Joints([((1, .25, .12), joint[0], .3), ((-.2, 1, .25), joint[0] * 1.2, .3), ((.12, -.1, 1), joint[0] * .85, .35)], lo, hi, seed + 1, .06 * k, .5 / k)
    j, Q = v.band(-.5 * k, .12); e, i, _ = J.seams(Q, joint[2], .5); v.d[j] += (joint[1] * e + .5 * shape * k * (hash01(i, 3) - .5) + shape * k ** .5 * fbm(Q, .8 / k, seed + 2, 2)).astype(F4); debris(v, r, rubble); w = {a: kw.pop(a) for a in ('lich', 'moss', 'rust', 'streak') if a in kw}; finish(name, v, 'rock_granite', lambda S: LK.granite(S, J, seed, **w, wet=wet, foot=wetfoot), thick, seed, tris, k=k, sink=sink, **kw)


@rock
def rock_a(): core('rock_a', 1101, (-1.95, -1.6, -.3), (1.95, 1.6, 2.3), .021, [((2.5, 2.2, 2.5), (-.25, .15, .85), (.05, -.12, .25), 7, .42), ((1.55, 1.5, 1.45), (1.0, -.35, .40), (.1, .22, -.4), 6, .34), ((1.1, .95, .85), (-1.12, -.80, .22), (.1, -.15, .5), 5, .26)], .20, rubble=[(.12, -1.28, .40), (1.45, .75, .36), (-1.45, .6, .28)], col=420, share=.34, crumbs=.4)


@rock
def rock_c(): core('rock_c', 1303, (-1.02, -.88, -.3), (1.02, .88, 1.15), .0135, [((1.65, 1.35, 1.25), (-.1, .06, .36), (.04, -.10, .15), 7, .30), ((.85, .8, .6), (.6, -.34, .16), (.1, .15, -.4), 5, .20)], .13, k=.75, rubble=[(-.66, -.64, .24), (.12, -.74, .16)], col=240, crumbs=.16, share=.34)


# ------------------------------------------------------------------ andesite: slabs and steep joints
@rock
def rock_b():
    r = np.random.default_rng(1208); lo, hi = (-2.6, -2.25, -.3), (2.6, 2.1, 3.1); v = volume(lo, hi, .025, 1.2, .24)
    env = masses(r, [((2.8, 2.6, 3.6), (-.65, .2, 1.05), (.03, .14, -.2), 4), ((2.3, 2.3, 2.3), (1.05, .15, .65), (.02, .16, .25), 4), ((1.7, 1.3, 1.3), (.2, -1.1, .25), (.14, .05, .2), 3)])
    J = Joints([((.92, .45, .30), .62, .6), ((-.55, 1, .15), .85, .5), ((-.32, .16, 1), .80, .7)], lo, hi, 21, .03).carve(env, .22, .14); K = Joints([((.92, .45, .30), .24, .6), ((-.55, 1, .15), .34, .6), ((-.32, .16, 1), .34, .7)], lo, hi, 22, .02)
    carved(v, env, J, .05, jit=.035, tilt=.04, seam=(.05, .045, .35), small=(K, .045)); debris(v, r, [(1.6, -1.3, .5), (2.05, -.7, .32), (-1.1, -1.55, .36), (-1.95, -.9, .45)]); finish('rock_b', v, 'rock_slate', lambda S: LK.slate(S, K, 1208, bands=.5), .24, 1208, T3, k=1.2, col=520, share=.36, crumbs=.3)


@rock
def rock_d():
    r = np.random.default_rng(1404); lo, hi = (-3.3, -2.65, -.5), (3.1, 2.5, 6.2); v = volume(lo, hi, .042, 1.7, .32)
    env = masses(r, [((3.3, 3.2, 7.2), (-.55, .35, 2.6), (.05, .07, -.15), 5), ((2.4, 2.8, 4.8), (1.4, .15, 1.6), (.02, .10, .2), 4), ((2.5, 1.9, 3.0), (.2, -1.35, .8), (.06, .03, .1), 4), ((1.7, 2.0, 1.9), (-2.1, -.8, .4), (.1, -.1, .5), 3)])
    J = Joints([((1, .5, .16), .95, .6), ((-.6, 1, .16), 1.1, .5), ((.24, -.18, 1), 1.6, .6)], lo, hi, 31, .06).carve(env, .35, .2); K = Joints([((1, .5, .16), .36, .6), ((-.6, 1, .16), .42, .6), ((.24, -.18, 1), .6, .7)], lo, hi, 32, .03)
    carved(v, env, J, .08, jit=.06, tilt=.035, seam=(.09, .08, .4), small=(K, .08)); debris(v, r, [(-1.0, -2.05, .6), (1.3, -2.15, .42), (2.65, .4, .5), (.4, -2.3, .34)]); finish('rock_d', v, 'rock_slate', lambda S: LK.slate(S, K, 1404, bands=.4), .30, 1404, T3, k=1.7, sink=.4, col=700, crumbs=.7, share=.36)


# ------------------------------------------------------------------ cliffs
def cliff(name, seed, lo, hi, env, main, minor, layer, thick, tris, bands, k=3., h=.066, foot=(), mat='slate', amp=.4, r=.17, col=3600, seam=(.15, .12, .40), jit=.09, smalld=.13, pal=None, warp=.30, wear=.07, hang=60, floating=False, post=None, **kw):
    rg = np.random.default_rng(seed); v = volume(lo, hi, h, k, thick); J = Joints(main, lo, hi, seed + 1, warp, .17).carve(env, amp, layer, floating=floating); K = Joints(minor, lo, hi, seed + 2, .12, .4); carved(v, env, J, r, jit=jit, tilt=.03, seam=seam, small=(K, smalld)); j, Q = v.band(-.5, .15); g = fbm(Q, .55, seed + 60, 2); v.d[j] += (wear * g + wear * .45 * fbm(Q, 2.1, seed + 61, 2) * smooth01(-.6, .8, g)).astype(F4); 
    if post: j, Q = v.band(-9, .3); v.d[j] = np.maximum(v.d[j], post(Q)).astype(F4)
    debris(v, rg, foot)
    kw.setdefault('extra', (icicles(hang, .21, 1.35, zmin=2., area=lambda P: P[:, 1] < 1.5),)) ; finish(name, v, 'rock_slate', lambda S: LK.slate(S, K, seed, pal, bands, foot=1.), thick, seed, tris, k=k, col=col, weight=kw.pop('weight', hide_back), sink=kw.pop('sink', .9), crumbs=kw.pop('crumbs', .5), share=kw.pop('share', .36), **kw)


BED = [(0, '3b3e43'), (.28, '575b60'), (.5, '70726f'), (.72, '8c8880'), (1, 'a8a296')]


def gullies(env, r, W, n, depth, width):
    """erosion channels that run down the face and widen the joints; they also break the ridge line"""
    g = [(r.uniform(-W / 2, W / 2), r.uniform(.6, 1.) * depth, r.uniform(.7, 1.3) * width, r.uniform(-.12, .12), r.uniform(0, 6)) for _ in range(n)]
    def f(P): return env(P) + sum(d * np.exp(-((P[:, 0] - x - s * P[:, 2] - .5 * np.sin(P[:, 2] * .45 + a)) / w) ** 2) for x, d, w, s, a in g)
    return f


@rock
def cliff_a():
    r = np.random.default_rng(711); f = [(r.uniform(-7.2, 7.2), r.uniform(-3.7, -2.9), r.uniform(.5, 1.3)) for _ in range(9)]
    env = masses(r, [((6.4, 5.5, 13.), (-3.6, 1.6, 5.2), (.06, .05, .08), 3), ((5.6, 5., 11.4), (1.2, 1.9, 4.8), (.05, .06, -.12), 3), ((5., 4.8, 8.), (5.4, 1.6, 3.), (.07, .10, .10), 3), ((3.4, 3.2, 7.4), (-5.9, -.4, 2.6), (.05, .02, .3), 2), ((4.2, 3.4, 5.6), (-.6, -1.2, 1.8), (.08, .05, -.2), 3), ((4.4, 3.0, 4.2), (4.0, -1.6, 1.2), (.08, .05, .15), 3), ((3.4, 2.4, 2.4), (-3.8, -2.4, .6), (.1, .05, .25), 2)])
    cliff('cliff_a', 711, (-7.9, -3.9, -1.), (7.9, 3.9, 12.), gullies(env, r, 14, 4, 1.1, .7), [((1, .62, .16), 1.7, .75), ((-.18, 1, .16), 1.3, .6), ((.17, -.06, 1), .80, .85)], [((1, .62, .16), .7, .6), ((-.18, 1, .16), .6, .6), ((.17, -.06, 1), .27, .8)], .50, .42, (14000, 2800, 600), 1., foot=f, pal=BED)


# ------------------------------------------------------------------ basalt columns
def steps(seed, W, rows, ranges):
    """columns fall in groups: each group of neighbours is broken at one height per row, so that there are ledges to stand on, not needles"""
    r = np.random.default_rng(seed); G = []
    for lo, hi in ranges:
        e = [-W / 2]; n = 0
        while e[-1] < W / 2: e.append(e[-1] + r.uniform(2.0, 4.4))
        u = (np.arange(len(e)) * .618 + r.random()) % 1; G.append((np.array(e), lo + (hi - lo) * u))
    def f(x, y): e, z = G[int(sum(y > q for q in rows))]; return float(z[max(0, np.searchsorted(e, x) - 1)])
    return f


def basalt(name, seed, lo, hi, W, y0, y1, pitch, top, lean, h, thick, tris, k=2., col=2400, foot=(), core_y=None, icic=None, **kw):
    r = np.random.default_rng(seed); v = volume(lo, hi, h, k, thick); columns(v, r, W, y0, y1, pitch, lambda x, y: top(x, y, r), lean, jit=.23, cham=max(.05, h * .9))
    if core_y: core_y(v)
    o = v.blur(v.blur(v.occ(), .11), .11); v.d = np.minimum(v.d, (.80 - o) * .5).astype(F4)                               # the hollow seams between columns are closed, only their mouths stay
    A = v.axis.astype(F4); j, Q = v.band(-.35, .1); i = column_id(v, Q, lean); a, b = hash01(i, 1), hash01(i, 2); sg = .75 * (.75 + .5 * b); q = (Q @ A + a * 3 + .10 * pnoise(Q, 1.2, seed)) / sg; n = np.floor(q).astype(int); f = q - n; hs = hash01(i * 31 + n, 4); v.d[j] += (.035 * (hs - .3) + .05 * np.clip(1 - np.minimum(f, 1 - f) * sg / max(.05, h), 0, 1) * (hash01(i * 97 + n + (f > .5), 3) < .8)).astype(F4)
    debris(v, r, foot); w = {q: kw.pop(q) for q in ('lich', 'moss', 'rust') if q in kw}; finish(name, v, 'rock_basalt', lambda S: LK.basalt(S, v, lean, seed, **w), thick, seed, tris, k=k, col=col, weight=kw.pop('weight', None), sink=kw.pop('sink', .9), crumbs=kw.pop('crumbs', .15), share=kw.pop('share', .26), minslope=.5, **kw)


@rock
def basalt_wall_a():
    lo, hi = (-6., -1.3, -1.), (6., 4.8, 24.)
    bay = lambda x: .62 * math.sin(2 * math.pi * x / 10.5 + .4) + .38 * math.sin(4 * math.pi * x / 10.5 + 1.3)
    step = steps(5, 12., (-.55, .10, .80, 1.5), ((.8, 4.2), (4.8, 11.), (10., 17.), (16., 21.), (19.5, 23.4)))
    def top(x, y, r):
        y -= bay(x)
        if y < -1.15 or y < -.75 and r.random() < .15: return None
        m = 21.5 + 1.6 * math.sin(x * .7 + 1) + (y - .3) * .75; z = np.interp(y, [-1.3, -.7, -.1, .6, 1.5], [6., 13., 19.5, 22.5, 23.4]) + r.normal() * 1.5
        z = step(x, y) + r.uniform(-.16, .16) + (r.uniform(.6, 2.) if r.random() < .10 else 0)
        return float(min(z, m + 1.2, 23.6))
    f = [(-4.6, -1.0, .8), (2.2, -1.05, .7), (4.9, -1.0, .6)]; basalt('basalt_wall_a', 1601, lo, hi, 12.2, -1.3, 3.4, .84, top, (.0, .025), .062, .30, (14000, 2200, 500), foot=f, extra=(icicles(36, .17, 1., zmin=2.5, area=lambda P: P[:, 1] < .8),), core_y=lambda v: put(v, lambda P: boxf(P, (0, 3.6, 8.5), (5.9, 1.2, 11.2), .3)), weight=hide_back)


@rock
def basalt_wall_b():
    lo, hi = (-4., -1.2, -1.), (4., 3.8, 17.)
    step = steps(8, 8., (-.75, -.05, .60), ((.8, 3.6), (4., 8.4), (8., 12.6), (12., 15.)))
    def top(x, y, r):
        z = np.interp(x, [-4, -1.5, 1, 4], [15.2, 13.5, 9.5, 5.]) + (y + .3) * 1.2 + r.normal() * 1.1
        if y < -.65 and r.random() < .15: return None
        if y < 1.3: z = step(x, y) * np.interp(x, [-4, 4], [1.05, .55]) + r.uniform(-.16, .16) + (r.uniform(.5, 1.6) if r.random() < .10 else 0)
        return float(min(z, 16.6))
    basalt('basalt_wall_b', 1702, lo, hi, 8.2, -1.2, 1.9, .80, top, (.13, .03), .055, .28, (9000, 1500, 350), extra=(icicles(20, .17, 1., zmin=2., area=lambda P: P[:, 1] < .8),), foot=[(-3., -.95, .7), (1.6, -1., .6), (3.2, -.9, .8)], core_y=lambda v: put(v, lambda P: np.maximum(boxf(P, (0, 2.8, 6.), (3.6, 1.2, 7.4), .3), P[:, 2] - 13.6 + (P[:, 0] + 4) * 1.15)), weight=hide_back)


@rock
def basalt_stub_a():
    def top(x, y, r):
        d = math.hypot(x / 2., (y - .3) / 1.6)
        return None if d > 1.02 or r.random() < .10 else float(np.clip(2.45 - 1.5 * d ** 1.6 + .35 * y + r.normal() * .42, .28, 2.5))
    basalt('basalt_stub_a', 1803, (-2.05, -1.75, -.5), (2.05, 1.75, 2.6), 4.2, -1.75, 1.75, .58, top, (.05, .04), .024, .17, (3000, 700, 200), k=1.2, col=800, sink=.4, foot=[(-1.5, -1.35, .42), (1.2, -1.45, .5), (.2, -1.6, .3)], crumbs=.05)


@rock
def cliff_b():
    r = np.random.default_rng(823); f = [(r.uniform(-5.4, 5.4), r.uniform(-3.7, -2.9), r.uniform(.5, 1.2)) for _ in range(7)]
    env = masses(r, [((5., 5.4, 17.8), (.9, 1.7, 7.6), (.05, -.05, .1), 3), ((4.6, 5., 13.6), (-3.2, 1.7, 5.6), (.05, -.06, -.12), 3), ((3.6, 4.6, 11.), (4.2, 1.5, 4.4), (.06, -.05, .15), 2), ((3.6, 3.2, 10.), (-.8, -.9, 3.6), (.07, -.06, .2), 3), ((3., 2.8, 6.2), (2.9, -1.4, 2.), (.08, -.05, -.2), 2), ((3.4, 2.6, 4.2), (-3.9, -1.6, 1.2), (.08, -.08, .1), 2)])
    cliff('cliff_b', 823, (-5.9, -3.9, -1.), (5.9, 3.9, 17.), gullies(env, r, 10, 3, 1.2, .7), [((1, .70, -.20), 1.15, .75), ((-.10, 1, .20), 1.2, .6), ((-.24, -.14, 1), 2.0, .8)], [((1, .70, -.20), .42, .7), ((-.10, 1, .20), .5, .6), ((-.24, -.14, 1), .8, .7)], .25, .40, (14000, 2800, 600), .45, foot=f, amp=.45)


@rock
def cliff_c():
    r = np.random.default_rng(931); f = [(r.uniform(-9.4, 9.4), r.uniform(-4.2, -3.4), r.uniform(.5, 1.4)) for _ in range(10)]
    env = masses(r, [((12., 6., 6.4), (-3.4, -.4, 2.), (.02, .03, .04), 2), ((10., 5.6, 5.2), (5., -.2, 1.6), (.03, .05, -.06), 2), ((11., 5., 11.4), (-2.6, .9, 4.4), (.03, .03, .05), 2), ((8.6, 4.6, 9.8), (5., 1.1, 4.), (.03, .06, -.08), 2), ((8.8, 4.4, 16.4), (-1.6, 2.3, 6.6), (.02, .03, .06), 3), ((5.6, 4., 13.), (4.6, 2.5, 5.4), (.03, .05, -.1), 3), ((4.6, 3.8, 11.), (-7.6, 2.4, 4.4), (.03, .02, .12), 3)])
    cliff('cliff_c', 931, (-9.9, -4.4, -1.), (9.9, 4.4, 15.), gullies(env, r, 18, 5, 1.1, .8), [((1, .55, .14), 2.1, .8), ((-.12, 1, .18), 1.4, .6), ((.11, -.04, 1), .74, .9)], [((1, .55, .14), .8, .7), ((-.12, 1, .18), .6, .6), ((.11, -.04, 1), .25, .8)], .55, .46, (14000, 2800, 600), 1.1, foot=f, pal=BED, h=.075, amp=.3)


@rock
def cliff_d():
    r = np.random.default_rng(1033); f = [(r.uniform(-5.6, 5.6), r.uniform(-4.2, -3.4), r.uniform(.5, 1.3)) for _ in range(6)]
    env = masses(r, [((4.6, 4.8, 25.), (.4, 1.2, 10.8), (.03, .05, .2), 5), ((4.4, 4.6, 19.), (-2.4, 1.0, 8.), (.03, .07, -.1), 5), ((4., 4.4, 15.4), (3.2, .8, 6.2), (.04, -.07, .15), 4), ((3.4, 3.6, 11.6), (-.4, -1.6, 4.4), (.08, .03, .1), 4), ((3.8, 3.4, 8.), (-4.4, -.6, 2.6), (.06, .08, .3), 3), ((3.6, 3.2, 6.2), (3.6, -1.9, 1.8), (.08, -.05, -.2), 3)])
    cliff('cliff_d', 1033, (-6.4, -4.4, -1.), (6.4, 4.4, 24.), env, [((1, .72, -.16), 1.2, .75), ((-.05, 1, .20), 1.15, .6), ((.22, -.16, 1), 2.1, .85)], [((1, .72, -.16), .45, .7), ((-.05, 1, .20), .5, .6), ((.22, -.16, 1), .8, .7)], .3, .42, (14000, 2800, 600), .4, foot=f, h=.078, amp=.5)


@rock
def gorge_wall_a():
    def around(P, f): t = np.clip(P[:, 0] / 11 + .5, 0, 1); return (1 - t) * f(P) + t * f(P - np.array([11, 0, 0], F4))      # the same at both ends: the wall is chained every 11 m
    r = np.random.default_rng(1134); f = [(r.uniform(-5.4, 5.4), -1.25, r.uniform(.5, 1.1)) for _ in range(5)]
    def env(P): x, y, z = P[:, 0], P[:, 1], P[:, 2]; face = -.55 + .050 * z + .60 * np.sin(x * .5712 + .5 + z * .10) * np.sin(z * .23 + .6) + .45 * around(P, lambda Q: pnoise(Q, (.20, .2, .13), 5)); return -1.1 * smooth01(3., 5., np.abs(x)) * smooth01(11.5, 14.5, z) + np.max(np.stack([face - y, y - 4.6, np.abs(x) - 5.95, z - 19.2 - .5 * np.sin(x * .8), -1.6 - z], 0), 0)
    cliff('gorge_wall_a', 1134, (-6., -1.6, -1.), (6., 4.7, 20.), gullies(env, r, 7, 3, .8, .6), [((1, .60, .16), 1.9, .85), ((-.14, 1, .14), 1.1, .6), ((.09, -.08, 1), .95, .9)], [((1, .60, .16), .65, .7), ((-.14, 1, .14), .5, .6), ((.09, -.08, 1), .30, .8)], .60, .38, (10000, 2300, 550), .9, foot=f, h=.07, amp=.35)


@rock
def arch_a():
    r = np.random.default_rng(1235)
    base = masses(r, [((5.0, 4.6, 7.), (-4., 0, 2.8), (.02, .06, .1), 3), ((4.6, 4.4, 6.4), (4.1, .1, 2.4), (.03, -.08, -.1), 3), ((11.4, 3.9, 4.2), (0, .1, 6.5), (.02, .03, .03), 4)])
    def hole(P, s=0.): q = np.sqrt((np.abs(P[:, 0] + .35 + .10 * P[:, 2]) / 2.7) ** 2.2 + (np.maximum(P[:, 2] + .2, 0) / 5.2) ** 2.2) - 1 + .10 * pnoise(P, .45, 9); return -q * 2.7 - s
    def env(P): return np.maximum(base(P), hole(P))
    cliff('arch_a', 1235, (-6., -2.4, -.8), (6., 2.4, 8.5), env, [((1, .55, .16), 1.05, .7), ((-.15, 1, .12), 1.1, .6), ((.14, -.06, 1), .60, .8)], [((1, .55, .16), .45, .6), ((-.15, 1, .12), .5, .6), ((.14, -.06, 1), .22, .8)], .12, .30, (9000, 2200, 500), .9, foot=[(-1.6, -1.7, .7), (2.2, 1.6, .6), (.8, -1.2, .4), (-4.6, -2., .8)], k=2., h=.05, amp=.12, floating=True, post=lambda Q: hole(Q, .22), warp=.22, wear=.05, hang=26, sink=.7, pal=BED, weight=None, col=2400, crumbs=.3)


@rock
def cave_a():
    r = np.random.default_rng(1336)
    crag = masses(r, [((15.8, 19., 11.), (0, 2., 4.6), (.02, .02, .03), 3), ((10., 15., 16.4), (-2.6, 3.4, 7.), (.03, .04, .1), 4), ((7., 12., 13.), (4.2, 4., 5.6), (.03, -.05, -.1), 4), ((5., 6., 9.4), (-6.6, -7.6, 3.4), (.05, .06, .2), 3), ((4.6, 5., 7.4), (6.9, -8., 2.6), (.06, -.05, -.2), 3), ((14., 4.4, 5.4), (0, -8.4, 7.9), (.10, .02, .0), 3)])
    def tunnel(P): x, y, z = P[:, 0], P[:, 1], P[:, 2]; w = 4.6 + .5 * np.sin(y * .5 + 1) + .7 * smooth01(-8, -12.5, y); hh = 5.2 + .5 * np.sin(y * .7) + .8 * smooth01(-8, -12.5, y) - 1.5 * smooth01(2, 6, y); q = (np.abs(x - .25 * np.sin(y * .4)) / w) ** 2.6 + (np.abs(z + .4) / hh) ** 2.6; return np.maximum((q ** (1 / 2.6) - 1) * 4., y - 6.2)
    def env(P): return np.maximum(crag(P), -tunnel(P))
    def floor(P): x, y, z = P[:, 0], P[:, 1], P[:, 2]; top = .06 - .5 * smooth01(-9.6, -11.8, y) - .05 * smooth01(-.4, 1, pnoise(P, .5, 3)); ch = np.abs(x - 4. - .3 * np.sin(y * .45)) - 1.45; bed = -.62 + .1 * pnoise(P, .8, 4); t = np.where(ch < 0, bed, np.minimum(top, bed + np.maximum(ch, 0) * 2.2 + .2)); return np.maximum(z - t, np.maximum(np.abs(x) - 7.5, np.abs(y + 2.5) - 9.8))
    lo, hi = (-9., -12., -1.6), (9., 12., 15.); v = volume(lo, hi, .098, 3., .34); S3 = [((1, .58, .14), 1.7, .8), ((-.15, 1, .16), 1.6, .6), ((.11, -.07, 1), .95, .85)]; m = [((1, .5, .08), .65, .6), ((-.5, 1, .10), .7, .6), ((.11, -.07, 1), .36, .7)]
    J = Joints(S3, lo, hi, 41, .30, .17).carve(env, .4, .4, floating=True); K = Joints(m, lo, hi, 42, .05, .4); carved(v, env, J, .18, jit=.09, tilt=.03, seam=(.16, .14, .6), small=(K, .13)); put(v, lambda P: np.maximum(crag(P) + .8, .9 - tunnel(P))); [put(v, lambda P, s=s: np.maximum(boxf(P, (s * 6.9, -6.6, 2.4), (1.2, 3.2, 3.), .5), .5 - tunnel(P)), r=.2) for s in (-1, 1)]; put(v, floor, ((0, -2.5, -.6), (7.8, 10., 1.6)), .06); debris(v, r, [(-7.6, -10.6, 1.2), (7.9, -10.8, 1.), (-3.9, -9.6, .6), (-3.8, 1.5, .8), (-3.4, 4.9, 1.1), (1.8, 5.2, .7)])
    j, Q = v.band(-.5, .15); v.d[j] += (.06 * fbm(Q, .6, 63, 3)).astype(F4) * (Q[:, 2] > .15)
    dark = lambda S: LK.slate(S, K, 1336, None, .6, moss=.3, lich=.5, foot=0)
    finish('cave_a', v, 'rock_slate', dark, .40, 1336, (22000, 3500), k=3., col=5200, least=(.5, 1.6, 4.), crumbs=.6, share=.20, sink=1.4, weight=lambda c, n: np.where((np.abs(c[:, 0]) < 5.6) & (c[:, 1] < 6.6) & (c[:, 2] < 6.4), 1.25, np.where((c[:, 1] > 2) & (n[:, 1] > .3), .35, .8)), nosnow=lambda P: (tunnel(P) < .45) & (P[:, 1] > -8.6), extra=(icicles(70, .22, 1.4, zmin=2.6, area=lambda P: P[:, 1] < -7.),), anchors=[dict(name='anchor_room', pos=[0, 2.4, 3.], half=[4.4, 2.6, 9.2]), dict(name='anchor_echo', pos=[0, 2., -3.])])


# ------------------------------------------------------------------ loose stones
@rock
def boulder_giant_a(): core('boulder_giant_a', 1407, (-4., -3.6, -.7), (4.5, 3.7, 6.5), .05, [((5.4, 5.2, 7.2), (-1., .5, 2.6), (.05, -.10, .3), 7, 1.15), ((3.9, 4.2, 4.6), (2.1, -.2, 1.5), (.06, .16, -.35), 6, .85), ((3.6, 2.4, 2.6), (-.4, -2.2, .7), (.10, .06, .1), 5, .6), ((2.2, 2.4, 1.7), (-2.9, -1.7, .4), (.15, -.12, .6), 5, .45)], .30, (9000, 2100, 480), k=2.2, joint=(2.7, .085, .10), sink=.55, rubble=[(1.7, -3., .7), (3.3, -2.3, .55), (-3.4, .9, .6), (.6, -3.1, .4)], col=900, share=.24, crumbs=.3, shape=.05)


@rock
def boulder_river_a(): core('boulder_river_a', 1508, (-1.3, -1.1, -.45), (1.3, 1.1, 1.2), .017, [((2.1, 1.8, 1.75), (-.15, .05, .20), (.05, -.14, .2), 6, .52), ((1.1, 1.15, .95), (.78, -.38, .02), (.1, .2, -.5), 5, .34)], .13, (2400, 600, 160), k=.8, joint=(1.1, .03, .04), sink=.42, rubble=[(-.95, -.72, .30), (.2, -.98, .20)], col=200, share=.3, crumbs=.05, wet=1.3, wetfoot=.55, extra=(collar(),))


def stones(name, seed, lo, hi, h, W, D, sizes, n, slope, round_, mat, tris, thick, k, minz=0., flat=.7, **kw):
    """many separate stones; the big ones are placed first, the small ones find the gaps. slope(x, y) = ground under them"""
    r = np.random.default_rng(seed); v = volume(lo, hi, h, k, thick or .05); S = []; tries = 0
    while len(S) < n and tries < n * 60:
        tries += 1; s = np.interp(len(S) / n, np.linspace(0, 1, len(sizes)), sizes) * r.uniform(.85, 1.18); x, y = r.uniform(-W / 2 + s * .6, W / 2 - s * .6), r.uniform(-D / 2 + s * .6, D / 2 - s * .6); e = (abs(2 * x / W) ** 2.5 + abs(2 * y / D) ** 2.5) ** .4
        if e > 1.02 - .25 * r.random() ** 2 or any(math.hypot(x - q[0], y - q[1]) < (s + q[2]) * .46 for q in S): continue
        S.append((x, y, s)); z = slope(x, y); p = stone((s * r.uniform(1., 1.45), s * r.uniform(.75, 1.05), s * r.uniform(.6, .9) * flat / .7), r, 6, .16, (.76, .96), (*r.uniform(-.38, .38, 2) * (1.2 - round_), r.uniform(0, 3.1)), (x, y, z + s * .14)); put(v, lambda P, p=p, s=s: rounded(P, p, s * (.07 + .26 * round_)), ((x, y, z + s * .14), (s * 1.15,) * 3))
    J = Joints([((1, .3, .2), .7, .4), ((-.3, 1, .1), .8, .4), ((.1, -.2, 1), .5, .5)], lo, hi, seed + 1, .04, .8); roughen(v, .010 * k, 1.6 / k, seed); f = (lambda S: LK.granite(S, J, seed, moss=.5)) if mat == 'rock_granite' else (lambda S: LK.slate(S, J, seed, None, .5, moss=.5)); finish(name, v, mat, f, thick, seed, tris, k=k, col=kw.pop('col', 0), **kw)


@rock
def scree_a(): stones('scree_a', 1609, (-3., -2., -.3), (3., 2., .95), .026, 6., 4., (.95, .55, .36, .24, .17), 74, lambda x, y: .10 + .10 * (y + 2) - .18 * (abs(x) / 3) ** 2, .12, 'rock_slate', (4600, 900), .12, .8, share=.42, crumbs=.03, sink=.2)
@rock
def scree_b(): stones('scree_b', 1710, (-6., -4., -.4), (6., 4., 1.7), .044, 12., 8., (1.7, 1.0, .66, .45, .32), 120, lambda x, y: .12 + .10 * (y + 4) - .3 * (abs(x) / 6) ** 2, .10, 'rock_slate', (8200, 1700), .18, 1.4, col=1300, share=.40, crumbs=.09, sink=.3)
@rock
def riverstones_a(): stones('riverstones_a', 1811, (-1.7, -1.3, -.12), (1.7, 1.3, .5), .015, 3.4, 2.6, (.62, .40, .27, .18, .13), 60, lambda x, y: .0, .95, 'rock_granite', (2000, 450), .055, .5, share=.24, crumbs=.012, sink=.08, flat=.6)
@rock
def pebbles_a(): stones('pebbles_a', 66, (-.85, -.85, -.10), (.85, .85, .34), .0095, 1.65, 1.65, (.36, .25, .17, .12, .09), 34, lambda x, y: .0, .8, 'rock_granite', (2000, 380), .032, .35, share=.30, crumbs=.004, sink=.06)
