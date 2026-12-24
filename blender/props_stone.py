"""Props, part 4: garden and shrine: water basin, stone steps, bamboo fences, wayside shrine, plaques and fortunes, foxes, lion dogs, stupa, notice board, banners, nets, pier, planks, snow figures. Fronts look to -y, z up, metres."""
import math
import numpy as np
from props_kit import *

MONO = 'stone_mono'; WD = 'wood_dark'; WL = 'wood_light'; WR = 'wood_red'; TAU = 2 * math.pi; IRON = 'metal_dark'
WHITE = (1.08, 1.05, .98); RED = (.62, .035, .025)


def sway(p, k=.006, f=9): return k * (n3(p, f, 3) - .5) * 2


# ------------------------------------------------------------------------------------------------ garden
def tsukubai_a():
    """squatting basin: hollowed boulder, bamboo spout, ladle on two canes, front stone, pebbles, moss, ice at the rim"""
    S.moss, S.tess, S.rough = .56, .07, .005; c = (0, .1, .24)
    f = lambda p: smax(.035, smin(.12, ell(p, c, (.40, .36, .34)), rbox(p, (.03, .1, .16), (.3, .27, .2), .12)) + sway(p, .022, 4.5), -ell(p, (0, .08, .60), (.25, .22, .22)))
    surf(MONO, lambda p: smax(.02, f(p), p[..., 2] - .5), (-.45, -.3, -.1), (.47, .5, .54), .05, tint=1.0, col=lambda P, N: (.55 + .5 * smooth(.38, .5, np.maximum(P[:, 2], (np.hypot(P[:, 0], P[:, 1] - .08) > .24) * .5)))[:, None] * np.ones(3))
    if S.lod: lathe(PLAIN, [(.21, .47), (.001, .47)], (0, .08, 0), n=8, tint=(.05, .09, .12))
    else: lathe(PLAIN, [(.235, .465), (.001, .465)], (0, .08, 0), n=18, tint=(.03, .06, .08)); lathe('glass_ice', [(.238, .474), (.12, .476), (.001, .475)], (0, .08, 0), n=18, sm=80, ao=0); [tube('glass_ice', [(r * math.cos(a), .08 + r * math.sin(a) * .9, .476) for a in np.linspace(0, TAU, 15)], .0025, n=3, caps=False, ao=0) for r in (.05, .10)]
    # spout: a cut cane on a forked post, water falling
    cane((.3, .62, .05), (.3, .62, .92), .03, CANEG); cane((.36, .68, .80), (.02, .20, .69), .021, CANEG, gap=.22); S.lod or [rope([(.3 + .036 * math.cos(q), .62 + .036 * math.sin(q), .765 + .035 * q / 20) for q in np.linspace(0, 20, 34)], .0065, PLAIN, CORD)]
    S.lod or [tube('glass_ice', [(.02, .20, .70), (.0, .17, .68), (-.005, .16, .6), (-.005, .16, .475)], [.007, .009, .008, .012], n=6, ao=0), icicles((.04, .24, .69), (.16, .40, .725), 4, .08, .006)]
    # ladle across the mouth
    [cane((s * .1 - .1, -.21, .512), (s * .1 - .1, .36, .508), .011, CANEG) for s in (-.6, .6)]
    lathe(PLAIN, [(.001, .515), (.042, .515), (.046, .525), (.046, .585), (.041, .585), (.038, .53), (.001, .527)], (-.03, -.05, 0), n=14, sm=35, tint=CANE); cane((-.07, -.05, .57), (-.42, -.02, .55), .0075, gap=.2, n=6)
    # stones around
    g = rnd('ts')
    for i, (x, y, rx, ry, rz) in enumerate(((0, -.48, .34, .2, .12), (-.56, -.12, .2, .24, .19), (.58, -.1, .19, .23, .15), (-.5, .42, .2, .18, .26), (.62, .38, .17, .16, .2))): surf(MONO, lambda p: smax(.03, ell(p, (x, y, .0), (rx, ry, rz)) + sway(p, .02, 6), p[..., 2] - rz * .72), (x - rx, y - ry, -.1), (x + rx, y + ry, rz), .06, tint=.85 + .3 * g.random(), lodk=2.8); i and snow_on(x, y, rx * .7, ry * .7, rz * .7, .05, i)
    for i in range(0 if S.lod else 46): a = g.random() * TAU; q = .3 + .25 * g.random(); ball('rock_a', .022 + .022 * g.random(), (q * math.cos(a) * 1.35, -.12 + q * math.sin(a) * .8 - .05, .01), 6, 4, sq=(1.2, 1, .7), tint=(1.2 + g.random()) * A(1.05, 1, .95))
    # a rim of snow at the back of the basin
    a = np.linspace(.15, 2.75, 4 if S.lod else 15); sweep('snow_cap', np.c_[.31 * np.cos(a), .09 + .285 * np.sin(a), a * 0 + .492], [(-.065, -.012), (-.075, .02), (-.045, .06), (.045, .06), (.075, .02), (.065, -.012)][::-1], scale=np.sin(np.linspace(.12, math.pi - .12, len(a))) ** .5 * (1 + .12 * np.sin(a * 6)), sm=80, ao=.5)
    hexcol([(.36, -.1), (.38, .3), (.33, .5)], n=8, o=(0, .1, 0))


def snow_on(x, y, rx, ry, z, h, seed): disk(rx, z, h, .015, .03, seed, n=16, o=(x, y), sq=(1, ry / rx), wr=.1)


def steps_b():
    """old stairway of rough field stones, trodden hollow in the middle; same rise and collision as steps_a"""
    S.moss, S.tess, S.rough = .62, .2, .008; g = rnd('sb')
    for i in range(5):
        z, y = .2 * (i + 1), -1.2 + .48 * i; cuts = [-1.6, *sorted((-.62 + (i % 2) * .5 + (g.random() - .5) * .3, .3 + (i % 2) * .45 + (g.random() - .5) * .3)), 1.6]
        if S.lod: box(-1.6, 1.6, y - .03, y + .55, z - .4, z, MONO, tint=1.1, ch=0)
        else:
            for a, b in zip(cuts, cuts[1:]):
                w = (b - a) / 2 - .008; k = g.random(); sd = g.random() * 50; surf(MONO, lambda p: rbox(p, ((a + b) / 2, y + .26, z - .21), (w, .30 + .02 * k, .21), .05) + .02 * (n3(p, 3.2, int(sd)) - .5) + .014 * np.exp(-(p[..., 0] / .45) ** 2) * (p[..., 2] > z - .1), (a, y - .08, z - .3), (b, y + .5, z + .02), .12, tint=.8 + .5 * g.random())
        cbox(-1.6, 1.6, y - .02, y + .5, z - .6, z)
        x = np.linspace(-1.58, 1.58, 5 if S.lod else 25); n = wob(x * 3.1, x * 0 + i * 3., i + 12); d = np.clip(.05 + .4 * smooth(.42, 1.35, np.abs(x - .1 * math.sin(i * 1.7))) + .06 * n, .02, .46); h = .02 + .075 * smooth(.35, 1.4, np.abs(x)) + .01 * n; yb = y + .475
        V = ((1.0, -.01), (.985, .4), (.9, .72), (.6, .96), (0, 1.02)) if not S.lod else ((1., 0), (.8, .9), (0, 1)); grid('snow_cap', [np.c_[x, yb - d * f, z - .004 + (h * q if q > 0 else h * 0 + q)] for f, q in V], [np.c_[x, yb - d * f] for f, q in V], sm=80, ao=.6)
    for i, (s, y, r) in enumerate(((-1, -1.15, .26), (1, -.9, .22), (-1, -.2, .2), (1, .25, .25), (-1, .85, .24), (1, 1.05, .2))): z = max(0, (y + 1.2) / 2.4); surf(MONO, lambda p: ell(p, (s * 1.62, y, z), (r * .8, r, r * 1.1)) + sway(p, .025, 5), (s * 1.62 - r, y - r, z - .25), (s * 1.62 + r, y + r, z + r * 1.1), .085, tint=.9 + .2 * g.random(), lodk=2.6); snow_on(s * 1.62, y, r * .62, r * .75, z + r * .78, .07, i)


def steps_c():
    """hill path steps: round logs held by stakes, earth behind them; same rise as steps_a, 2.4 m wide"""
    g = rnd('sc')
    for i in range(5):
        z, y = .2 * (i + 1), -1.2 + .48 * i; r = .095
        for k, dz in enumerate((-.105, -.29)): o = .02 * (g.random() - .5); P = [(-1.24 + .06 * g.random(), y + .07 + o, z + dz), (-.4, y + .075, z + dz + .008 * g.random()), (.4, y + .065, z + dz), (1.24 - .06 * g.random(), y + .07 - o, z + dz)]; tube('bark_a', P, r, n=10, tint=1.15 if k == 0 else .8, caps=False); [lathe_x(P[e], r * .98, s) for e, s in ((0, -1), (-1, 1))]
        for x in (-1.05, .95) if i % 2 else (-.95, 1.05): beam((x, y - .045, z - .5), (x, y - .035, z + .03), .07, .07, WL, up=(0, -1, 0), ch=.016, tint=.8)
        x = np.linspace(-1.2, 1.2, 3 if S.lod else 11); v = np.linspace(y + .1, y + .56, 2 if S.lod else 4); X, Y = np.meshgrid(x, v); grid('stone_dressed', np.stack([X, Y, z - .018 + (0 if S.lod else .014) * wob(X * 5, Y * 5, i)], -1), np.stack([X, Y], -1) * 2.2, sm=60, tint=(.42, .31, .22)); cbox(-1.2, 1.2, y - .02, y + .5, z - .6, z)
        n = 5 if S.lod else 23; x = np.linspace(-1.19, 1.19, n); q = wob(x * 3.1, x * 0 + i * 3., i + 22); d = np.clip(.06 + .4 * smooth(.3, .95, np.abs(x + .1 * math.sin(i * 2.1))) + .06 * q, .03, .4); h = .02 + .07 * smooth(.3, 1.1, np.abs(x)) + .01 * q; yb = y + .47; V = ((1.0, -.01), (.985, .4), (.9, .72), (.6, .96), (0, 1.02)) if not S.lod else ((1., 0), (.8, .9), (0, 1)); grid('snow_cap', [np.c_[x, yb - d * f, z - .016 + (h * e if e > 0 else h * 0 + e)] for f, e in V], [np.c_[x, yb - d * f] for f, e in V], sm=80, ao=.6)
        for a, b in ((-1.18, -.6), (.55, 1.18)): snow(a, b, [(y + .03, z - .012), (y + .11, z - .012)], .035, .01, .01, i * 3 + (a > 0), step=.14, uneven=.5)


def lathe_x(p, r, s):
    """cut end of a log: rings"""
    n = 6 if S.lod else 12; a = np.arange(n) / n * TAU; P = np.array([np.stack([a * 0 + p[0], p[1] + k * r * np.cos(a), p[2] + k * r * np.sin(a)], -1) for k in ((1, .001) if S.lod else (1, .8, .55, .3, .001))]); grid(WL, P, wrap=True, flip=s < 0, sm=60, tint=np.array([.9, 1.25] if S.lod else [.7, 1.3, 1.05, 1.35, .8])[:, None, None] * np.ones((1, n, 3)))


# ------------------------------------------------------------------------------------------------ fences
def knot(o, w=.03, col=CORD):
    """black cord crossed over a joint and tied in front, two tails"""
    if S.lod: return
    x, y, z = o; [tube(PLAIN, [(x - w, y + .012, z - s * w), (x, y - .012, z), (x + w, y + .012, z + s * w)], .0048, n=4, tint=col, caps=False) for s in (-1, 1)]; ball(PLAIN, .0095, (x, y - .017, z), 6, 4, tint=col); [tube(PLAIN, [(x, y - .018, z), (x + s * .016, y - .026, z - .02), (x + s * .024, y - .024, z - .065)], [.004, .0036, .002], n=3, tint=col) for s in (-1, 1)]


def fence_kennin_a():
    """kenninji-gaki: a wall of split bamboo held by rails, black cord ties, snow along the cap; chains every 3 m"""
    H = 1.62; n = 50; g = rnd('kf'); w = 3 / n
    if S.lod: plane(PLAIN, -1.5, 1.5, -.1, H, -.012, tint=np.multiply(CANE, .8)); plane(PLAIN, -1.5, 1.5, -.1, H, .012, back=True, tint=np.multiply(CANE, .7))
    else:
        a = np.linspace(0, math.pi, 4)
        for i in range(n):     # half canes, round side out, with two or three rings
            x = -1.5 + (i + .5) * w; t = np.multiply(CANE, (.62 + .55 * g.random()) * A(1, .98 + .1 * g.random(), .9)); z1 = .35 + .3 * g.random(); z = np.array([-.12, z1, z1 + .02, z1 + .62, z1 + .64, H - .012 * g.random()]); k = np.array([1, 1.0, 1.0, 1., 1., 1.]); c = np.array([.62, 1.05, .5, 1.1, .5, 1.]); P = np.array([np.stack([x - np.cos(a) * w * .5 * q, -np.sin(a) * w * .42 * q - .004, a * 0 + h], -1) for h, q in zip(z, k)]); grid(PLAIN, P, sm=70, tint=c[:, None, None] * np.ones((1, 4, 3)) * t)
        plane(PLAIN, -1.5, 1.5, -.1, H, .008, back=True, seg=.5, tint=np.multiply(CANE, .45))
    for j, z in enumerate((.22, .62, 1.02, 1.42)):
        if S.lod and j % 2: continue
        for y in (-.042, .03): cane((-1.5, y, z), (1.5, y, z), .023, gap=.42, n=7, off=.05 * j)
        [knot((-1.5 + .3 + i * .6 + .3 * (j % 2) - .15, -.067, z), .032) for i in range(5)]
    for x in (-1.5,): loft('bark_a', [(.06, -.16), (.056, H + .1), (.04, H + .12), (.001, H + .12)], n=8, ch=0, bev=0, o=(x + .06, 0, 0), tint=1.1); disk(.06, H + .11, .07, .012, .015, 3, n=14, o=(x + .06, 0))
    cane((-1.5, 0, H + .02), (1.5, 0, H + .02), .034, gap=.5, n=8); snow(-1.4, 1.5, [(-.032, H + .042), (.032, H + .042)], .075, .018, .02, 4, step=.13, uneven=.45); [snow(a, b, [(-.062, z + .016), (-.028, z + .016)], .025, .004, .004, i, step=.13, uneven=.8) for i, (a, b, z) in enumerate(((-1.3, -.7, 1.02), (-.2, .9, 1.42), (.5, 1.3, .62)))]
    snow(-1.5, 1.5, [(-.16, -.02), (0, .06), (.16, -.02)], .05, .03, .01, 7, step=.2, uneven=.7); cbox(-1.5, 1.5, -.1, .1, -.16, H + .08)


def fence_yotsume_a():
    """yotsume-gaki: open lattice of round canes, vertical ones in front and behind in turn, black ties; chains every 3 m"""
    for i in range(3): x = -1.5 + .06 + i * 1.; loft('bark_a', [(.048, -.16), (.044, .92), (.03, .94), (.001, .94)], n=8, ch=0, bev=0, o=(x, 0, 0), tint=1.2); disk(.047, .93, .06, .01, .012, i, n=12, o=(x, 0))
    for z in (.2, .47, .74): cane((-1.5, 0, z), (1.5, 0, z), .0165, CANEG, gap=.36, n=6)
    k = 0
    for i in range(3):
        for j in range(3):
            x = -1.5 + i + .06 + .25 * (j + 1); y = -.03 if j != 1 else .03; h = .9 + .03 * math.sin(i * 3 + j * 2); cane((x, y, -.1), (x, y, h), .0155, np.multiply(CANEG, 1.15), gap=.3, n=6); [knot((x, -.048 if y < 0 else -.02, z), .026) for z in (.2, .47, .74)]; disk(.017, h, .03, .008, .004, k, n=8, o=(x, y)); k += 1
    [snow(a, b, [(-.012, z + .013), (.012, z + .013)], .03, .006, .005, i, step=.12, uneven=.6) for i, (a, b, z) in enumerate(((-1.38, -.5, .74), (-.4, .5, .74), (.6, 1.48, .74), (-1.3, -.9, .47), (.7, 1.1, .47)))]; cbox(-1.5, 1.5, -.08, .08, -.16, .93)


def stakes_a():
    """row of stakes with a sagging twisted rope and paper streamers; chains every 3 m"""
    P = [(-1.5 + .1, 0), (-.4, .02), (.6, -.02)]; g = rnd('sk'); tops = []
    for i, (x, y) in enumerate(P): h = .72 + .03 * math.sin(i * 2.3); t = .02 * math.sin(i * 3.1); tube('bark_a', [(x - t, y, -.15), (x, y, .35), (x + t, y, h)], [.045, .043, .04], n=9, tint=1.1, caps=False); lathe(WL, [(.041, h - .004), (.03, h + .015), (.001, h + .022)], (x + t, y, 0), n=9, sm=30, tint=1.2); disk(.04, h + .012, .055, .012, .014, i, n=12, o=(x + t, y)); disk(.1, -.01, .045, .03, 0, i + 4, n=16, o=(x, y), wr=.14); tops.append((x + t * .7, y - .0, h - .12)); S.lod or [hoop('straw', .049, h - .12 + d, .013, o=(x + t * .7, y, 0), tint=.85) for d in (-.02, .0)]
    tops.append((1.6, 0, tops[0][2]))
    for a, b in zip(tops, tops[1:]):
        rope(sag(a, b, .11), .0125, tint=1.05)
        for q in (.25, .5, .75): p = A(*a) + (A(*b) - A(*a)) * q - Z * (.11 * 4 * q * (1 - q) + .01); shide(p, .05)


def shide(p, w=.05, k=3):
    """zigzag paper streamer"""
    if S.lod: add(PLAIN, [p + A(-w * .3, 0, 0), p + A(w * .5, 0, 0), p + A(w * .4, 0, -w * 3.6)], [(0, 1, 2)], sm=80, tint=WHITE); return
    y = 0
    for i in range(k): x = (-.35 + .5 * (i % 2)) * w + i * w * .22; z = -i * w * .95; q = [(x, 0, z), (x + w * .72, .004, z - w * .12), (x + w * .72, .008 * (-1) ** i, z - w * 1.35), (x, .012 * (-1) ** i, z - w * 1.22)]; add(PLAIN, [p + A(*v) for v in q], [(0, 2, 1), (0, 3, 2)], sm=80, tint=np.multiply(WHITE, 1. - .08 * (i % 2)), ao=.3)


# ------------------------------------------------------------------------------------------------ shrine
def shimenawa(a, b, d=.05, r=.03, n=4):
    """sacred straw rope, thicker in the middle, with streamers"""
    P = sag(a, b, d, 5 if S.lod else 34); L = np.linspace(0, 1, len(P)); strand(P, r * (.55 + .5 * np.sin(L * math.pi)), 'straw', 1.15) if not S.lod else tube('straw', P, r * .9, n=4, tint=.95)
    for i in range(n): q = (i + .5) / n; p = np.array([np.interp(q, L, P[:, k]) for k in range(3)]) - Z * r * .7; shide(p - A(0, r * .4, 0), .045)


def hokora_a():
    """wayside shrine: stone base, little cypress house with doors, curved copper-dark roof, sacred rope, offerings"""
    S.moss = .55; loft(MONO, [(.52, -.16), (.52, .14), (.49, .17), (.001, .17)], bev=.02, ch=.03, sq=(1, .95), tint=.95); loft(MONO, [(.38, .16), (.38, .42), (.35, .45), (.001, .45)], bev=.018, ch=.025, sq=(1, .92), tint=1.1); pad(-.5, .5, -.48, -.36, .165, .05, .015, .015, 3, step=.12); [pad(a, b, -.34, .48, .165, .06, .015, .015, 4 + i, step=.12) for i, (a, b) in enumerate(((-.5, -.4), (.4, .5)))]
    X, Y0, Y1, z0, z1 = .29, -.16, .27, .5, 1.06
    box(-X - .08, X + .08, Y0 - .16, Y1 + .06, .45, .5, WL, ch=.01, tint=1.05)
    for s in (-1, 1):
        for y in (Y0, Y1): beam((s * X, y, .5), (s * X, y, z1 + .02), .055, .055, WL, up=(0, -1, 0), ch=.009, tint=1.0)
        box(s * (X - .005) - .01, s * (X - .005) + .01, Y0, Y1, z0, z1, WL, ch=0, tint=.9); S.lod or [box(s * X - .018, s * X + .018, Y0 + .02, Y1 - .02, z - .014, z + .014, WL, ch=.004, tint=1.1) for z in (.6, .82)]
        # door leaf with lattice above and panel below, slightly open
        with at((s * .255, Y0 + .005, 0), rz=s * -9 if s > 0 else 4):
            a, b = sorted((0, -s * .245)); box(a, b, -.009, .009, z0 + .01, 1.0, WL, ch=.003, tint=.85) if S.lod else None
            if not S.lod:
                [box(q - .012, q + .012, -.013, .013, z0 + .01, 1.0, WL, ch=.003, tint=1.15) for q in (a + .012, b - .012)]; [box(a, b, -.012, .012, z - .013, z + .013, WL, ch=.003, tint=1.15) for z in (z0 + .025, .7, .985)]; box(a, b, -.004, .006, z0 + .02, .7, WL, ch=0, tint=.95); grid(PLAIN, [[(x, .005, z) for x in (a, b)] for z in (.7, .985)], tint=(.95, .88, .72)); [box(a + (b - a) * k / 6 - .003, a + (b - a) * k / 6 + .003, -.008, .004, .71, .975, WL, ch=0, tint=.8) for k in range(1, 6)]; [box(a, b, -.006, .003, z - .003, z + .003, WL, ch=0, tint=.8) for z in (.77, .84, .91)]
                q = (b - .03) if s < 0 else (a + .03); [ball('metal_gold', .009, (q, -.016, .68), 6, 4), tube(IRON, [(q + .014 * math.cos(t), -.018, .662 + .014 * math.sin(t)) for t in np.linspace(0, TAU, 9)], .0028, n=4, tint=1.8, caps=False)]
    box(-X, X, Y1 - .01, Y1 + .01, z0, z1, WL, ch=0, tint=.85); box(-X, X, -.02, .0, z0, z1, PLAIN, ch=0, tint=(.03, .025, .02)) if S.lod else ball('metal_gold', .055, (0, .12, .74), 12, 8, sq=(1, .25, 1), tint=.8)
    box(-X - .03, X + .03, Y0 - .02, Y0 + .02, 1.0, 1.07, WL, ch=.008, tint=1.1); S.lod or box(-.1, .1, Y0 - .032, Y0 - .02, 1.075, 1.15, WL, ch=.003, tint=.7)
    for s in (-1, 1):       # porch posts in red with brackets
        beam((s * .3, Y0 - .13, .5), (s * .3, Y0 - .13, 1.1), .045, .045, WR, up=(0, -1, 0), ch=.007, tint=1.1); S.lod or [box(s * .3 - .055, s * .3 + .055, Y0 - .155, Y0 - .105, 1.08, 1.11, WL, ch=.006, tint=1.15), ball('metal_gold', .012, (s * .3, Y0 - .155, 1.05), 6, 4)]
    box(-.39, .39, Y0 - .155, Y0 - .105, 1.11, 1.155, WR, ch=.007, tint=1.15); [box(-.4, .4, y - .025, y + .025, 1.06, 1.11, WL, ch=.007, tint=1.) for y in (Y0 + .02, Y1 - .02)]
    t = np.linspace(0, 1, 4 if S.lod else 9); front = [(-.52 + .57 * q, 1.14 + .34 * q ** 1.7) for q in t]; back = [(.05 + .37 * q, 1.48 - .27 * q ** .8) for q in t[1:]]; prof = front + back; gable(-.5, .5, prof, .045, WD, tint=1.3); gable(-.515, .515, [(y * 1.0, z + .022) for y, z in prof], .018, 'tile_roof', tint=1.4); beam((-.53, .05, 1.52), (.53, .05, 1.52), .09, .075, WD, ch=.012, tint=1.4)
    for s in (-1, 1):
        for e in (-1, 1): beam((s * .47, .05 - e * .02, 1.5), (s * .47, .05 + e * .16, 1.74), .03, .045, WD, ch=.006, tint=1.35); S.lod or ball('metal_gold', .012, (s * .47, .05 + e * .155, 1.745), 6, 4)
        with at((s * .33, .05, 1.1), rz=90 * s): extrude(WL, [(-.3, 0), (.24, .0), (0, .33)], -.008, .008, tint=.95)
        S.lod or sweep(WR, [(s * .505, y, z - .03) for y, z in prof], [(-.009, -.035), (.009, -.035), (.009, .03), (-.009, .03)], sm=30, tint=1.15)
    for x in (-.24, 0, .24): S.lod or tube(WD, [(x, -.06, 1.575), (x, .16, 1.575)], .028, n=8, tint=1.3)
    if not S.lod: [beam((x, -.49, 1.115), (x, -.2, 1.2), .022, .026, WL, ch=0, segs=1, tint=1.1) for x in np.linspace(-.44, .44, 11)]
    snow(-.5, .5, [(y, z + .024) for y, z in prof], .13, .035, .035, 5, step=.12, uneven=.3); icicles((-.46, -.53, 1.115), (.46, -.53, 1.115), 13, .12, .008); shimenawa((-.3, Y0 - .165, 1.05), (.3, Y0 - .165, 1.05), .05, .025, 4)
    # offerings on the stone: rice cakes, sake flasks, sprigs, an orange
    with at((0, -.39, .17)): box(-.15, .15, -.09, .06, .0, .025, WL, ch=.005, tint=1.25); [lathe(PLAIN, [(.018, .025), (.027, .04), (.026, .075), (.009, .1), (.009, .115), (.013, .122)], (s * .115, -.02, 0), n=12, sm=60, tint=WHITE) for s in (-1, 1)]; [ball(PLAIN, r, (0, -.02, z), 12, 6, sq=(1, 1, .5), tint=WHITE) for r, z in ((.05, .05), (.038, .088))]; ball(PLAIN, .02, (0, -.02, .12), 8, 6, tint=(1., .33, .04)); S.lod or [sprig((s * .115, -.02, .115), .15, int(3 + s)) for s in (-1, 1)]
    cbox(-.52, .52, -.5, .5, -.16, .17); cbox(-.38, .38, -.35, .35, .17, .45); cbox(-.34, .34, -.34, .34, .45, 1.1); f = lambda a, b, z: [(-.52, a, z), (.52, a, z), (.52, b, z), (-.52, b, z)]; cprism(f(-.54, .44, 1.08), f(-.54, .44, 1.28)); cprism(f(-.54, .44, 1.28), f(-.06, .14, 1.64))


def sprig(o, h=.15, seed=0, n=16):
    """evergreen twig"""
    g = rnd('sp', seed); o = A(*o); tube('bark_a', [o - Z * .03, o + Z * h * .8], .003, n=3, tint=.9); V, T = [], []
    for i in range(n): a = i * 2.4; z = h * (.15 + .8 * i / n); d = A(math.cos(a), math.sin(a), .8); s = A(-math.sin(a), math.cos(a), 0) * h * .1; p = o + Z * z; L = h * .34 * (1.1 - .5 * i / n); k = len(V); V += [p, p + d * L * .5 + s, p + d * L, p + d * L * .5 - s]; T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    add(PLAIN, V, T, sm=60, tint=np.repeat(((.08, .2, .06) * (.7 + .7 * g.random((n, 1)))), 4, 0))


def ema_a():
    """roofed rack hung with votive plaques"""
    for s in (-1, 1): x = s * .95; loft(MONO, [(.13, -.16), (.13, .06), (.11, .09), (.001, .09)], bev=.012, ch=.015, o=(x, 0, 0)); loft(WR, [(.05, .08), (.048, 1.8)], ch=.01, bev=0, o=(x, 0, 0), tint=1.15); S.lod or loft(IRON, [(.054, .09), (.054, .16)], ch=.01, bev=.003, o=(x, 0, 0), tint=1.4); beam((x, -.3, 1.74), (x, .3, 1.74), .06, .07, WR, ch=.01, tint=1.2); S.lod or [box(x - .032, x + .032, e * .3 - .006, e * .3 + .006, 1.705, 1.775, PLAIN, ch=0, tint=WHITE) for e in (-1, 1)]; [beam((x, e * .03, 1.5), (x, e * .24, 1.71), .035, .04, WR, ch=.006, tint=1.1, caps=(0, 0)) for e in (-1, 1)]
    for z in (.55, .95, 1.36): beam((-1.0, 0, z), (1.0, 0, z), .045, .055, WR, ch=.009, tint=1.15)
    beam((-1.08, 0, 1.8), (1.08, 0, 1.8), .07, .08, WR, ch=.01, tint=1.15); t = np.linspace(-1, 1, 5 if S.lod else 9); prof = [(.42 * a, 1.79 + .24 * (1 - abs(a)) ** 1.2) for a in t]; gable(-1.12, 1.12, prof, .04, WD, tint=1.4); g = rnd('em')
    if not S.lod:
        for m in (-1, 1): [beam((x, m * .4, 1.755), (x, m * .06, 1.96), .026, .032, WR, ch=0, segs=1, tint=1.1) for x in np.linspace(-1.04, 1.04, 13)]
        for s in (-1, 1): [sweep(WR, [(s * 1.1, y * m, z - .035) for y, z in prof[:5]], [(-.014, -.035), (.014, -.035), (.014, .03), (-.014, .03)], sm=30, tint=1.2) for m in (1, -1)]
    snow(-1.12, 1.12, prof, .13, .04, .035, 6, step=.15, uneven=.3); icicles((-1.05, -.43, 1.75), (1.05, -.43, 1.75), 16, .11, .008)
    for side in (-1, 1):
        for r, z in enumerate((.95, 1.36, .55)):
            for i in range(9):
                if g.random() < (.10 if side < 0 else .35) + .25 * (r == 2): continue
                x = -.82 + i * .205 + (g.random() - .5) * .05; k = 0
                for layer in range(1 if S.lod or g.random() < .5 else 2):
                    with at((x + layer * .04 * (-1) ** i, side * (.032 + .016 * layer), z - .035 - .03 * layer), rz=0 if side < 0 else 180, ry=(g.random() - .5) * 16, rx=-side * 3): plaque(g, i + layer)
    cbox(-1.03, 1.03, -.08, .08, .5, 1.75); [cbox(s * .95 - .12, s * .95 + .12, -.12, .12, -.16, 1.75) for s in (-1, 1)]; f = lambda a, z: [(-1.14, -a, z), (1.14, -a, z), (1.14, a, z), (-1.14, a, z)]; cprism(f(.44, 1.72), f(.42, 1.9)); cprism(f(.42, 1.9), f(.05, 2.12))


def plaque(g, i, w=.075, h=.115):
    """ema: five-sided wooden tablet, picture on one face, red cord"""
    p = [(-w, -h), (w, -h), (w, -.028), (0, .0), (-w, -.028)]; t = 1.15 + .4 * g.random(); extrude(WL, p, -.004, .004, tint=t)
    if S.lod: return
    tube(PLAIN, [(-.006, 0, -.012), (0, .004, .032), (.006, 0, -.012)], .0028, n=3, tint=(.65, .05, .04), caps=False); y = -.0048; k = i % 4; f = lambda u, v: (u * w * .8, y, -.07 + v * h * .33)
    if k == 0: script(f, 5, 5, seed=i)
    elif k == 1: add(PLAIN, [f(.45 * math.cos(a) * 1.0, .45 * 1.4 * math.sin(a)) for a in np.arange(10) * TAU / 10], [(0, j, j + 1) for j in range(1, 9)], sm=80, tint=(.75, .06, .04), ao=0)
    elif k == 2: brush(('kichi', 'yama', 'dai')[int(g.random() * 3)], lambda u, v: f(u * .55, v), .2)
    else: add(PLAIN, [f(-.8, -.7), f(-.2, .6), f(.1, .0), f(.4, .35), f(.85, -.7)], [(0, 4, 2), (0, 2, 1), (2, 4, 3)], sm=80, tint=(.12, .2, .42), ao=0); add(PLAIN, [f(-.36, .24), f(-.2, .6), f(-.04, .28)], [(0, 2, 1)], sm=80, tint=WHITE, ao=0); script(lambda u, v: f(.3 + u * .5, .65 + v * .3), 4, 2, seed=i)


def omikuji_a():
    """two posts with strings on which paper fortunes are knotted, thick as blossom"""
    for s in (-1, 1): x = s * 1.0; loft(WL, [(.045, -.16), (.042, 1.62), (.03, 1.64), (.001, 1.64)], ch=.01, bev=0, o=(x, 0, 0), tint=1.); disk(.044, 1.63, .06, .012, .014, 3 + s, n=12, o=(x, 0)); disk(.11, -.01, .05, .03, 0, 5 + s, n=16, o=(x, 0), wr=.14); cbox(x - .1, x + .1, -.1, .1, -.16, 1.65)
    beam((-1.1, 0, 1.52), (1.1, 0, 1.52), .05, .06, WL, ch=.01, tint=1.05); snow(-.94, .94, [(-.025, 1.55), (.025, 1.55)], .055, .012, .012, 4, step=.12, uneven=.4); beam((-1.05, 0, .42), (1.05, 0, .42), .035, .04, WL, ch=.008, tint=.95); g = rnd('om')
    for j, z in enumerate((1.36, 1.16, .96, .76, .58)):
        P = sag((-.96, 0, z), (.96, 0, z), .03 + .012 * j); tube('straw', P, .004, n=3, tint=.8, caps=False); n = (10 if j < 4 else 4) if S.lod else (38 - 5 * j)
        if S.lod: grid(PLAIN, np.array([[(x, 0, z - .03 - .11 * k) for x in np.linspace(-.85, .85, 5)] for k in (1, 0)]), tint=np.multiply(WHITE, .85)); continue
        V, T, C_ = [], [], []
        for i in range(n):      # each: a knot and two hanging tails
            q = .05 + .9 * g.random(); p = np.array([np.interp(q, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)]); y = .012 * (g.random() - .5); w = .010 + .004 * g.random(); c = np.multiply(WHITE, .86 + .16 * g.random()) if g.random() > .07 else A(.95, .6, .6)
            for s in (-1, 1): l = .05 + .05 * g.random(); dx = s * (.012 + .018 * g.random()); k = len(V); V += [p + A(-w * .5, y - .008, .012), p + A(w * .5, y - .008, .012), p + A(dx * .5 - w, y - .014 * s, -.02), p + A(dx * .5 + w, y - .014 * s, -.022), p + A(dx - w, y - .006 * s, -l), p + A(dx + w, y - .006 * s, -l - .006)]; T += [(k, k + 3, k + 1), (k, k + 2, k + 3), (k + 2, k + 5, k + 3), (k + 2, k + 4, k + 5)]; C_ += [c * .8, c * .8, c, c, c, c]
        add(PLAIN, V, T, sm=50, tint=np.array(C_), ao=.5)


def pedestal(w, d, h, seed=0):
    """moulded stone base with a carved panel and a lotus band"""
    t0, S.tess = S.tess, .13; k = dict(bev=.012, ch=.02, sq=(1, d / w)); loft(MONO, [(w, -.16), (w, .1), (w - .02, .12), (.001, .12)], **k); loft(MONO, [(w * .84, .11), (w * .84, h - .1), (w * .9, h - .08), (w * .95, h - .02), (w * .93, h), (.001, h)], **k, tint=1.08)
    if not S.lod:
        S.tess = 9; z0, z1 = .16, h - .14; q = w * .84
        for i, (hw, hd) in enumerate(((q, q * d / w), (q * d / w, q), (q, q * d / w), (q * d / w, q))):
            with at((0, 0, 0), rz=90 * i): [box(-hw + .05, hw - .05, -hd - .008, -hd + .01, a, b, MONO, ch=.004, tint=1.15) for a, b in ((z0, z0 + .02), (z1 - .02, z1))]; [box(s * (hw - .06) - .01, s * (hw - .06) + .01, -hd - .008, -hd + .01, z0, z1, MONO, ch=.004, tint=1.15) for s in (-1, 1)]
        crest(lambda u, v: (u * .09, -q * d / w - .003, (z0 + z1) / 2 + v * .09), tint=(.10, .11, .12)) if h > .4 else None
    S.tess = t0
    cbox(-w, w, -d, d, -.16, .12); cbox(-w * .92, w * .92, -d * .92, d * .92, .12, h)


def fox(s=1):
    """sitting stone fox with a red bib; s mirrors the turn of the head. s=1 holds a jewel, s=-1 a key/scroll"""
    S.moss, S.tess, S.rough = .42, .06, .0015; pedestal(.27, .37, .52); T = 1.5
    with at((0, .04, .52)):
        hd = A(s * .02, -.185, .70)
        def body(p):
            m = mirror(p); d = smin(.13, ell(p, (0, .1, .16), (.12, .17, .16)), caps(p, (0, .07, .22), (0, -.1, .47), .115, .078), caps(p, (0, -.1, .46), hd + A(0, .06, -.02), .07, .055)); d = smin(.05, d, ell(m, (.095, .07, .1), (.05, .125, .11))); d = smin(.03, d, caps(m, (.062, -.13, .36), (.056, -.185, .03), .038, .024), ell(m, (.056, -.21, .022), (.03, .052, .026)), ell(m, (.1, -.06, .022), (.032, .085, .026)))
            q = p - hd; q = turn(q, s * -16, 0); mq = mirror(q); h = smin(.04, ell(q, (0, .01, 0), (.07, .078, .064)), caps(q, (0, -.03, -.008), (0, -.135, -.028), .044, .016)); return smin(.025, d, h)
        surf(MONO, body, (-.17, -.36, 0), (.17, .3, .88), .034, tint=T, lodk=2.3)
        # tail: a tall flame behind the back
        surf(MONO, lambda p: smin(.09, caps(p, (0, .2, .06), (s * .02, .29, .28), .05, .085), caps(p, (s * .02, .29, .28), (s * .03, .24, .55), .085, .014)) + (0 if S.lod else .005 * np.sin(p[..., 0] * 95 + p[..., 2] * 14)), (-.13, .1, 0), (.15, .4, .6), .045, tint=T)
        if not S.lod:
            with at(hd, rz=s * -16):
                S.tess = 9; [(add(MONO, [(e * .012, .0, .045), (e * .066, .006, .03), (e * .042, .045, .04), (e * .058, .012, .15)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)][::1] if e > 0 else [(1, 0, 3), (2, 1, 3), (0, 2, 3)], sm=20, tint=T * 1.05), add(PLAIN, [(e * .021, -.0025, .058), (e * .056, .0015, .05), (e * .055, .008, .128)], [(0, 1, 2)], sm=0, tint=(.35, .06, .04))) for e in (-1, 1)]; S.tess = .06
                for e in (-1, 1): tube(PLAIN, curve([(e * .026, -.068, .012), (e * .042, -.058, .021), (e * .058, -.036, .026)], 4), [.0025, .0045, .005, .005, .005, .0045, .004, .003, .002], n=4, tint=(.05, .05, .05)); [tube(PLAIN, [(e * .03, -.07 - .02 * k, -.012 - .003 * k), (e * .058, -.05 - .015 * k, -.004 - .012 * k)], .0018, n=3, tint=(.6, .06, .04)) for k in range(2)]
                ball(PLAIN, .0095, (0, -.148, -.022), 7, 5, tint=(.05, .045, .045)); tube(PLAIN, [(.022, -.09, -.043), (.0, -.14, -.038), (-.022, -.09, -.043)], .002, n=3, tint=(.08, .07, .07))
                if s > 0: ball('metal_gold', .024, (0, -.14, -.052), 10, 7, tint=.9)
                else: tube('metal_gold', [(-.07, -.128, -.048), (.07, -.128, -.048)], .009, n=8, tint=.9); [ball('metal_gold', .014, (e * .07, -.128, -.048), 8, 5) for e in (-1, 1)]
        # bib with a white edge, tied behind the neck
        k = 5 if S.lod else 13; u = np.linspace(-1, 1, k); P = np.array([np.c_[u * w, -.13 - dd - .03 * (1 - u ** 2) + .085 * u ** 2, z + .05 * u ** 2] for w, dd, z in ((.118, .065, .33), (.115, .068, .40), (.105, .066, .48), (.092, .056, .555))]); P[:, :, 1] -= .012; grid('fabric_red', P, sm=80, tint=1.3, ao=.6); S.lod or [tube(PLAIN, P[0], .005, n=4, tint=WHITE), tube('fabric_red', [(.096 * math.cos(a), -.108 + .098 * math.sin(a), .575 + .03 * math.sin(a)) for a in np.linspace(0, TAU, 17)], .011, n=5, tint=1.1, caps=False)]
        cap(hd + A(0, .03, .0), .064, (.75, 1.05, .95), .02, 34, .004, 5)
    pad(-.25, -.12, -.35, .35, .515, .045, .01, .012, 2, step=.1); pad(.13, .25, -.35, .35, .515, .05, .01, .012, 3, step=.1); cprism([(-.13, -.22, .52), (.13, -.22, .52), (.13, .32, .52), (-.13, .32, .52)], [(-.09, -.24, 1.3), (.09, -.24, 1.3), (.09, .06, 1.3), (-.09, .06, 1.3)])


def kitsune_a(): fox(1)
def kitsune_b(): fox(-1)


def lion(op, s):
    """komainu: guardian lion dog, op = mouth open (a) or closed (un), s = side it turns to"""
    S.moss, S.tess, S.rough = .5, .07, .003; pedestal(.36, .5, .66); T = 1.3
    with at((0, .06, .66)):
        hd = A(s * .03, -.27, .69)
        def body(p):
            m = mirror(p); d = smin(.16, ell(p, (0, .16, .2), (.17, .22, .19)), caps(p, (0, .1, .27), (0, -.16, .47), .165, .15)); d = smin(.05, d, ell(m, (.15, .15, .14), (.07, .17, .15)), ell(m, (.17, .0, .04), (.055, .13, .045))); d = smin(.045, d, caps(m, (.105, -.2, .42), (.115, -.27, .07), .062, .048), ell(m, (.115, -.32, .04), (.062, .085, .045)))
            for k in (-1, 0, 1): d = smin(.012, d, ell(m, (.115 + k * .034, -.385, .032), (.02, .032, .028)))
            return d
        surf(MONO, body, (-.27, -.47, 0), (.27, .42, .66), .05, tint=T, lodk=2.2)
        with at(hd, rz=s * -14):
            def head(p):
                m = mirror(p); h = smin(.05, ell(p, (0, .02, .03), (.155, .15, .135)), rbox(p, (0, -.13, -.035), (.085, .075, .055), .04), ell(p, (0, -.03, .11), (.1, .09, .05))); h = smin(.018, h, ell(p, (0, -.2, .0), (.042, .03, .028)), ell(m, (.06, -.115, .058), (.042, .03, .022)), ell(m, (.075, -.135, -.03), (.038, .055, .04)))
                j = rbox(p, (0, -.095, -.13 if op else -.098), (.07, .07, .026), .024); h = smin(.02, h, j); h = smax(.01, h, -rbox(p, (0, -.15, -.088), (.058, .085, .02), .015)) if op else h; h = smin(.02, h, ell(m, (.15, .03, .06), (.028, .05, .06), rz=-20)); return h
            surf(MONO, head, (-.2, -.26, -.2), (.2, .2, .19), .033, tint=T * 1.04, lodk=2.4)
            if not S.lod:
                for e in (-1, 1): ball(MONO, .023, (e * .06, -.143, .034), 9, 6, tint=T * 1.15); ball(PLAIN, .009, (e * .062, -.163, .033), 6, 5, tint=(.06, .06, .06)); S.tess = 9; [ball(PLAIN, .009, (e * (.018 + .02 * i), -.205 + .006 * i, -.075), 5, 4, sq=(.8, .7, 1.7 if i == 1 else 1), tint=(.75, .74, .7)) for i in range(3) if op]; ball(PLAIN, .006, (e * .018, -.227, -.005), 5, 4, tint=(.05, .05, .05)); S.tess = .07
                op and ball(PLAIN, .035, (0, -.125, -.107), 8, 5, sq=(1, 1.5, .4), tint=(.42, .12, .1))
            # mane: rows of snail curls
            S.tess = 9 if S.lod else .05
            for r, (n, R, z, y, q) in enumerate(((7, .165, .06, .06, .05), (9, .19, -.03, .07, .055), (9, .185, -.13, .06, .052))):
                for i in range(n):
                    a = math.radians(-32 + (244) * i / (n - 1)); c = A(math.cos(a) * R, y + math.sin(a) * R * .8, z)
                    if S.lod: i % 2 or ball(MONO, q, c, tint=T); continue
                    ball(MONO, q, c, 9, 6, sq=(1, 1, .9), tint=T * .92); o = unit(A(math.cos(a), math.sin(a) * .8, .1)); u = unit(np.cross(o, Z)); v = np.cross(u, o); t = np.linspace(0, 9.5, 12); k = .82 * q * (1 - t / 11.5); tube(MONO, c + o * q * (.62 + .045 * t)[:, None] + (u * np.cos(t)[:, None] + v * np.sin(t)[:, None]) * k[:, None], q * .16, n=3, tint=T * 1.2, caps=False)
            cap((0, .03, .045), .15, (1, .95, .92), .045, 44, .01, 4 + s)
        # tail: three flames
        S.tess = .07; surf(MONO, lambda p: smin(.03, *[smin(.05, caps(p, (x * .4, .36, .12), (x, .40, .30), .055, .07), caps(p, (x, .40, .30), (x * 1.7, .35, h), .07, .012)) for x, h in ((-.08, .52), (0, .62), (.08, .52))]), (-.2, .25, .05), (.2, .5, .64), .055, tint=T)
        S.lod or [tube(MONO, curve([(x * 1.0, .47, .24), (x * 1.3, .465, .34), (x * 1.6, .41, .46)], 4), .009, n=4, tint=T * 1.15) for x in (-.09, 0, .09)]
        ball(MONO, .075, (s * .125, -.36, .075), 12, 8, tint=T * 1.1) if op else None
    pad(-.34, -.2, -.47, .47, .655, .05, .01, .014, 2, step=.12); pad(.2, .34, -.47, .47, .655, .055, .01, .014, 3, step=.12); cprism([(-.2, -.36, .66), (.2, -.36, .66), (.2, .46, .66), (-.2, .46, .66)], [(-.17, -.44, 1.5), (.17, -.44, 1.5), (.17, .1, 1.5), (-.17, .1, 1.5)])


def komainu_a(): lion(True, 1)
def komainu_b(): lion(False, -1)


def stupa_a():
    """hokyointo: stepped stone stupa with corner ears, ringed spire and carved seed signs"""
    S.moss = .6; S.tess = .125; k = dict(bev=0, ch=0) if S.lod else dict(bev=.012, ch=.02); loft(MONO, [(.5, -.16), (.5, .1), (.48, .12), (.001, .12)], **k, tint=.95); loft(MONO, [(.36, .11), (.36, .42), (.32, .46), (.32, .5), (.28, .5), (.28, .55), (.001, .55)], **k, tint=1.05)
    loft(MONO, [(.21, .54), (.21, .95), (.001, .95)], **k, tint=1.12)
    for i in range(4):
        with at((0, 0, 0), rz=90 * i):
            S.lod or lathe_ring((0, -.212, .745), .145, MONO); brush(('dai', 'mizu', 'hi', 'ten')[i], lambda u, v: (u * .075, -.216, .745 + v * .085), .2, tint=(.10, .11, .12))
            S.lod or [box(x - .115, x + .115, -.366, -.35, .17, .37, MONO, ch=.006, tint=1.2) for x in (-.15, .15)]
    st = [(.24, .94), (.24, .99), (.30, .99), (.30, 1.04), (.37, 1.04), (.37, 1.13), (.31, 1.13), (.31, 1.19), (.25, 1.19), (.25, 1.25), (.19, 1.25), (.19, 1.31), (.13, 1.31), (.13, 1.36), (.001, 1.36)]; loft(MONO, st if not S.lod else [(.24, .94), (.37, 1.04), (.37, 1.13), (.13, 1.36), (.001, 1.36)], **(k if S.lod else dict(bev=.006, ch=.012)), tint=1.08)
    for i in range(4):        # curled ears at the corners
        with at((0, 0, 0), rz=90 * i + 45): extrude(MONO, [(.36, 1.13), (.515, 1.13), (.53, 1.22), (.545, 1.34), (.49, 1.31), (.445, 1.24), (.40, 1.2)], -.035, .035, tint=1.12)
    sp = [(.11, 1.36), (.11, 1.42), (.13, 1.44), (.125, 1.5), (.08, 1.53)] + [q for j in range(8) for q in ((.082 - .004 * j, 1.545 + .075 * j), (.082 - .004 * j, 1.59 + .075 * j), (.058 - .0035 * j, 1.6 + .075 * j), (.058 - .0035 * j, 1.612 + .075 * j))] + [(.07, 2.16), (.095, 2.22), (.06, 2.27), (.05, 2.29), (.075, 2.34), (.07, 2.4), (.025, 2.47), (.001, 2.49)]; lathe(MONO, sp if not S.lod else [(.12, 1.36), (.12, 1.5), (.08, 1.55), (.05, 2.12), (.09, 2.22), (.07, 2.38), (.001, 2.48)], n=5 if S.lod else 14, sm=35, tint=1.12)
    for i in range(4):
        with at((0, 0, 0), rz=90 * i): [pad(-a + .02, a - .02, -a + .0, -b, z - .004, h, .012, .014, i + int(z * 10), step=.24, uneven=.5) for a, b, z, h in ((.48, .37, .12, .055), (.37, .20, 1.13, .09))] if S.lod else [pad(-a + .02, a - .02, -a + .0, -b, z - .004, h, .012, .014, i + int(z * 10), step=.24, uneven=.5) for a, b, z, h in ((.48, .37, .12, .055), (.37, .31, 1.13, .05), (.31, .25, 1.19, .045), (.25, .19, 1.25, .035))]
    disk(.066, 2.40, .06, .012, .012, 4, n=14, wr=.05); hexcol([(.5, -.16), (.5, .12)], n=4); hexcol([(.36, .12), (.36, .45), (.28, .55)], n=4); hexcol([(.21, .55), (.21, .95)], n=4); hexcol([(.37, .95), (.37, 1.18), (.16, 1.4)], n=4); hexcol([(.12, 1.4), (.07, 2.48)], n=6)


def lathe_ring(o, r, mat):
    a = np.linspace(0, TAU, 25); tube(mat, np.c_[o[0] + r * np.cos(a), a * 0 + o[1], o[2] + r * np.sin(a)], .009, n=5, tint=1.25, caps=False)


# ------------------------------------------------------------------------------------------------ public things
def noticeboard_a():
    """kosatsu: official notice board on a stone footing under its roof: edicts, a wanted sheet, a map of the valley"""
    S.tess = .14
    for y, z, w in ((0, .0, 1.02), (0, .22, .9)): box(-w, w, y - .3 + .06 * (z > 0), y + .3 - .06 * (z > 0), z - .16, z + .2, MONO, ch=.02, tint=1.0 + z * .5)
    pad(-.88, .88, -.235, -.08, .415, .045, .012, .012, 4, step=.12, uneven=.5); pad(-1.0, 1.0, -.29, -.24, .195, .04, .012, .012, 5, step=.12, uneven=.6)
    for s in (-1, 1): x = s * .82; loft(WD, [(.055, .4), (.052, 2.12)], ch=.012, bev=0, o=(x, 0, 0), tint=1.5); S.lod or loft(IRON, [(.059, .43), (.059, .5)], ch=.012, bev=.003, o=(x, 0, 0), tint=1.5); [beam((x, e * .03, 1.85), (x, e * .3, 2.12), .04, .045, WD, ch=.007, tint=1.4, caps=(0, 0)) for e in (-1, 1)]; beam((x, -.36, 2.1), (x, .36, 2.1), .06, .07, WD, ch=.01, tint=1.5)
    n = 1 if S.lod else 7; h = .98 / n; [box(-.8, .8, -.018, .018, .86 + i * h + .002, .86 + (i + 1) * h - .002, WD, ch=.005, tint=1.7, var=.2) for i in range(n)]; [box(-.92, .92, -.035, .035, z - .035, z + .035, WD, ch=.009, tint=1.5) for z in (.84, 1.87)]
    # papers: curled sheets nailed at the corners
    def sheet(x0, x1, z0, z1, k, tint=(1.0, .92, .74), curl=.02, rot=0):
        with at(((x0 + x1) / 2, -.0215 - .003 * k, (z0 + z1) / 2), ry=rot):
            a, b = (x1 - x0) / 2, (z1 - z0) / 2; m = 2 if S.lod else 7; f = lambda u, v, d=0: (u * a, -.002 - d - (0 if S.lod else curl * max(0, -v - .55) ** 1.5 * 2.2 * (1 + .6 * math.sin(u * 3 + k)) + curl * .5 * max(0, abs(u) - .8) * (v > .5)), v * b); grid(PLAIN, [[f(u, v) for u in np.linspace(-1, 1, m)] for v in np.linspace(-1, 1, m)], sm=80, tint=tint, ao=.4); [stud(f(q, .9), .007) for q in (-.86, .86)]; return f
    with at((0, 0, 0)):
        for (x0, x1, z0, z1, k, t, c, r_, rot) in ((-.72, -.27, 1.02, 1.78, 0, (1., .92, .74), 9, 13, 0), (.33, .72, 1.3, 1.8, 1, (1.05, 1., .88), 6, 8, 1.5), (.38, .68, .94, 1.28, 2, (.95, .84, .62), 6, 7, -3)):
            f = sheet(x0, x1, z0, z1, k, t, rot=rot); g = (x0 + x1) / 2, (z0 + z1) / 2
            with at((g[0], -.0215 - .003 * k, g[1]), ry=rot): script(lambda u, v: f(u * .84, .02 + v * .8, .0012), c, r_, seed=k); S.lod or add(PLAIN, [f(-.72 + q[0] * .12, -.66 + q[1] * .09, .0014) for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2), (0, 2, 3)], sm=80, tint=RED, ao=0)
        # wanted man: face under a straw hat, name and price beneath
        f = sheet(-.2, .26, 1.0, 1.74, 3, (1.0, .9, .7), rot=-1.2)
        with at((.03, -.0305, 1.37), ry=-1.2):
            if not S.lod:
                L = lambda pts, w=.03: tube(PLAIN, [f(u, v, .001) for u, v in pts], w * .11, n=3, tint=INK, caps=False); el = lambda cu, cv, ru, rv, a0=0, a1=TAU, n=16: [(cu + ru * math.cos(a), cv + rv * math.sin(a)) for a in np.linspace(a0, a1, n)]
                add(PLAIN, [f(u, v, .0008) for u, v in [(-.72, .42), (0, .86), (.72, .42)]], [(0, 2, 1)], sm=80, tint=(.3, .24, .15), ao=0); L([(-.72, .42), (0, .86), (.72, .42), (-.72, .42)]); L(el(0, .3, .42, .36, math.pi * 1.05, TAU - .15)); L([(-.28, .3), (-.1, .26)], .05); L([(.1, .26), (.28, .3)], .05); L([(-.02, .24), (.04, .12), (-.03, .11)]); L([(-.12, .02), (.12, .03)], .04); L([(.14, .36), (.3, .06)], .025); [L([(-.1 + .05 * i, -.05), (-.08 + .045 * i, -.13)], .02) for i in range(5)]
                brush('kichi', lambda u, v: f(-.42 + u * .22, -.38 + v * .12, .0014), .2); brush('dai', lambda u, v: f(.1 + u * .22, -.38 + v * .12, .0014), .2); script(lambda u, v: f(u * .7, -.72 + v * .13, .0014), 9, 2, seed=8); add(PLAIN, [f(.62 + a * .12, -.4 + b * .1, .0014) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2), (0, 2, 3)], sm=80, tint=RED, ao=0)
    t = np.linspace(-1, 1, 5 if S.lod else 9); prof = [(.44 * a, 2.12 + .25 * (1 - abs(a)) ** 1.2) for a in t]; gable(-1.06, 1.06, prof, .045, WD, tint=1.5); S.lod or [beam((-1.06, m * (.44 * q), 2.12 + .25 * (1 - q) ** 1.2 + .012), (1.06, m * (.44 * q), 2.12 + .25 * (1 - q) ** 1.2 + .012), .025, .03, WD, ch=.005, tint=1.6) for m in (-1, 1) for q in (.98,)]
    if not S.lod: [beam((x, m * .4, 2.085), (x, m * .06, 2.3), .03, .034, WD, ch=0, segs=1, tint=1.4) for m in (-1, 1) for x in np.linspace(-.98, .98, 11)]
    snow(-1.06, 1.06, prof, .14, .04, .04, 7, step=.15, uneven=.3); icicles((-1., -.45, 2.08), (1., -.45, 2.08), 16, .13, .009); cbox(-1.02, 1.02, -.3, .3, -.16, .2); cbox(-.9, .9, -.24, .24, .2, .42); cbox(-.9, .9, -.1, .1, .42, 2.1); f = lambda a, z: [(-1.08, -a, z), (1.08, -a, z), (1.08, a, z), (-1.08, a, z)]; cprism(f(.46, 2.05), f(.44, 2.24)); cprism(f(.44, 2.24), f(.05, 2.48))


def banner_stand_a():
    """three war banners in a timber stand; the cloth has _WIND"""
    for y in (-.2, .2): beam((-.95, y, .07), (.95, y, .07), .09, .1, WD, ch=.014, tint=1.5)
    for x in (-.8, 0, .8): beam((x, -.26, .16), (x, .26, .16), .08, .08, WD, ch=.012, tint=1.4); [beam((x + e * .08, 0, .18), (x + e * .025, 0, .62), .04, .05, WD, ch=.007, tint=1.4) for e in (-1, 1)]
    beam((-.95, 0, .62), (.95, 0, .62), .07, .07, WD, ch=.012, tint=1.5); [snow(a, b, [(-.03, .655), (.03, .655)], .045, .01, .01, i, step=.1, uneven=.5) for i, (a, b) in enumerate(((-.76, -.05), (.05, .76)))]; snow(-.92, .92, [(-.24, .12), (-.16, .12)], .05, .01, .012, 6, step=.14, uneven=.6)
    for j, (x, mat, tn, sign) in enumerate(((-.72, 'fabric_indigo', 1.6, 'yuki'), (.02, 'fabric_red', 1.25, None), (.76, PLAIN, (.95, .92, .84), 'dai'))):
        cane((x - .2, 0, .1), (x - .2, 0, 2.58), .015, gap=.3); cane((x - .23, 0, 2.52), (x + .24, 0, 2.52), .009, gap=.2, n=6); ball('metal_gold', .022, (x - .2, 0, 2.6), 8, 6); S.lod or [hoop('straw', .0185, z, .006, 9, o=(x - .2, 0, 0), tint=.6) for z in (.62, 2.51)]
        x0, x1, z0, z1 = x - .185, x + .235, .92, 2.51; nx, nz = (2, 4) if S.lod else (7, 15); sh = lambda u, v, x=x, x0=x0, x1=x1, j=j: np.stack([x0 + (x1 - x0) * u - .012 * np.sin(v * 7 + j) * u, (.03 * np.sin(v * 8 + u * 2.4 + j * 2) * (1 - v * .6) + .016 * np.sin(u * 5 + v * 4 + j)) * u, z0 + (z1 - z0) * v - .02 * u * (1 - v)], -1); S.wind = lambda W, x0=x0, x1=x1: np.clip((W[:, 0] - x0) / (x1 - x0), 0, 1) ** 1.1 * (.15 + .7 * np.clip((z1 - W[:, 2]) / (z1 - z0), 0, 1))
        U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); P = sh(U, V); grid(mat, P, np.stack([P[..., 0], P[..., 2]], -1), tint=np.where((V > .97)[..., None] | (V < .04)[..., None], .6, 1.) * np.ones(3) * tn, sm=80, ao=.7); ink = INK if mat == PLAIN else (1.05, 1.02, .95); on = lambda cz, r, d: (lambda a, b: sh(np.array(.5 + a * r / (x1 - x0)), np.array((cz + b * r - z0) / (z1 - z0))) + A(0, d, 0))
        for d in (-.005, .005):
            crest(on(2.22, .15, d), tint=ink, far=True); sign and brush(sign, (lambda f, d=d: (lambda u, v: f(u * (1 if d < 0 else -1), v)))(on(1.72, .15, d)), .22, tint=ink)
            [grid(PLAIN, np.array([[on(z, .2, d)(a, b) for a in np.linspace(-1.03, 1.03, 3 if S.lod else 7)] for b in (-h, h)]), sm=80, tint=ink, ao=.3) for z, h in ((1.12, .16), (1.22, .04), (2.42, .06))]
        S.wind = None; S.lod or [box(x - .205, x - .18, -.004, .004, z - .014, z + .014, mat, ch=0, tint=np.multiply(tn, .7)) for z in np.linspace(.96, 2.46, 8)]
    cbox(-.97, .97, -.26, .26, -.05, .2); cbox(-.95, .95, -.08, .08, .2, .68)


def nets_a():
    """fishing nets drying over poles, glass floats, cork line, coiled rope"""
    for s in (-1, 1): x = s * 1.12; tube('bark_a', [(x, 0, -.15), (x + .01, 0, .9), (x - .01 * s, 0, 1.72)], [.05, .046, .04], n=9, tint=1.1); S.lod or tube('bark_a', [(x, 0, 1.45), (x + s * .1, 0, 1.6), (x + s * .13, 0, 1.74)], [.03, .026, .02], n=7, tint=1.1); disk(.13, -.01, .06, .03, 0, 4 + s, n=16, o=(x, 0), wr=.14); cbox(x - .1, x + .1, -.1, .1, -.15, 1.7)
    cane((-1.35, 0, 1.58), (1.35, 0, 1.58), .028, gap=.4); W = lambda u, v, sd: np.stack([u * (1.02 - .1 * v ** 2) + .02 * np.sin(v * 9 + u * 5), sd * (.032 + .26 * v + .05 * np.sin(u * 7 + sd) * v), 1.6 - 1.32 * v + .10 * v * np.cos(u * 6 + sd) - .05 * v * (1 - np.abs(u))], -1); NET = (.30, .24, .16)
    for sd in (-1, 1):
        n, m = 21, 13
        if S.lod: U, V = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(1, 0, 3)); grid('straw', W(U, V, sd), flip=sd > 0, tint=.35); continue
        for i in range(n + m):       # mesh of crossed cords, each a flat ribbon of two triangles per step
            for dr in (-1, 1):
                k = np.arange(m + 1); u = -1 + 2 * ((i - m) + k) / n; v = k / m; ok = (u >= -1.001) & (u <= 1.001); u, v = u[ok] * dr, v[ok]
                if len(u) < 2: continue
                P = W(u, v, sd); d = unit(np.gradient(P, axis=0)); q = np.cross(d, A(0, 1, 0)) * .0042; grid(PLAIN, np.array([P - q, P + q]), sm=80, tint=NET, ao=.3)
        P = W(np.linspace(-1, 1, 26), np.ones(26), sd); rope(P, .009, tint=.8); [ball(WL, .035, P[i] + A(0, 0, -.01), 8, 5, sq=(1.4, .9, .9), tint=1.15) for i in range(1, 26, 4)]
    for i, (x, y, r, c) in enumerate(((-.55, -.34, .13, (.12, .3, .26)), (-.32, -.42, .1, (.1, .24, .32)), (.62, -.36, .115, (.12, .3, .26)))):         # glass floats in cord nets
        ball(PLAIN, r, (x, y, r * .95), 14, 9, tint=c)
        if not S.lod:
            for j in range(6): a = j * math.pi / 6; tube('straw', [(x + (r + .004) * math.sin(t) * math.cos(a + t * .5), y + (r + .004) * math.sin(t) * math.sin(a + t * .5), r * .95 + (r + .004) * math.cos(t)) for t in np.linspace(0, TAU, 15)], .0045, n=3, tint=.7, caps=False)
    [hoop('straw', .16 - .012 * i, .016 + .024 * i, .014, o=(.25, -.38, 0), tint=.9 + .06 * (i % 2)) for i in range(4)]; snow(-1.05, 1.05, [(-.03, 1.605), (.03, 1.605)], .05, .014, .02, 4, step=.12, uneven=.55); cbox(-1.1, 1.1, -.2, .2, .4, 1.62)


def pier_a():
    """landing stage on piles. Deck top at .5; land end at the back (+y), ladder and mooring post at the lake end"""
    g = rnd('pi'); H = .5
    for y in (-2.2, -.8, .7, 2.1):
        for s in (-1, 1): x = s * .92; t = .03 * (g.random() - .5); top = H + (.42 if y == -2.2 or (y == .7 and s > 0) else .02); tube('bark_a', [(x + t, y + t, -1.45), (x, y, 0), (x - t, y, top)], [.085, .08, .075], n=9, tint=1.0); S.lod or tube('bark_a', [(x, y, -.1), (x, y, .1)], .086, n=9, tint=(.42, .5, .3), caps=False); top > .8 and (disk(.075, top - .005, .08, .015, .015, int(y * 3) + s, n=14, o=(x - t, y)), [hoop('straw', .083, top - .16 + .028 * k, .014, o=(x, y, 0), tint=.85) for k in range(3)]); cbox(x - .1, x + .1, y - .1, y + .1, -1.4, top)
        beam((-1.05, y + .02, H - .16), (1.05, y + .02, H - .16), .11, .13, WD, ch=.014, tint=1.4)
        S.lod or beam((-.9, y - .06, -.5), (.9, y - .06, H - .24), .035, .1, WD, ch=.01, tint=1.1)
    for x in (-.72, 0, .72): beam((x, -2.45, H - .065), (x, 2.45, H - .065), .1, .09, WD, ch=.01, tint=1.2)
    n = 9 if S.lod else 25; w = 4.96 / n
    for i in range(n):
        y = -2.48 + i * w; a, b = -1.02 - .05 * g.random(), 1.02 + .05 * g.random(); dz = -.008 * g.random()
        if not S.lod and i == 9: b = .35         # one broken board
        box(a, b, y + .005, y + w - .005, H - .038 + dz, H + dz, WL, ch=.008, tint=.8, var=.4, segs=2); S.lod or [stud((x, y + w / 2 + q, H + dz), .008, d=(0, 0, 1), tint=1.2) for x in (-.72, .72) for q in (-.04, .04)]
    for i, (x0, x1, y0, y1) in enumerate(((-1.0, -.62, -2.1, -.2), (.6, 1.02, .9, 2.4), (-1.0, -.7, .5, 2.4), (.72, 1.0, -2.1, -.95))): pad(x0, x1, y0, y1, H - .006, .055, .008, .004, i, step=.2, uneven=.6)
    for s in (-1, 1): beam((s * .22, -2.53, -.75), (s * .22, -2.53, H + .1), .05, .06, WD, up=(0, -1, 0), ch=.01, tint=1.4)
    [beam((-.24, -2.54, z), (.24, -2.54, z), .045, .045, WL, ch=.01, tint=.8) for z in (-.45, -.15, .15, .42)]; rope(curve([(.92, -2.2, .78), (.8, -2.5, .56), (.55, -2.3, .52), (.4, -2.05, .52), (.6, -1.95, .52), (.7, -2.1, .53), (.5, -2.2, .53)], 7), .014, tint=.95)
    icicles((-.95, -2.5, H - .04), (.95, -2.5, H - .04), 14, .14, .009); cbox(-1.05, 1.05, -2.48, 2.48, H - .2, H)


def planks_a():
    """footbridge of three heavy planks over a ditch, tied to end logs"""
    g = rnd('pk')
    for y in (-1.42, 1.42): tube('bark_a', [(-.68, y, .05), (.0, y, .055), (.68, y, .045)], .085, n=10, tint=1.1, caps=False); [lathe_x((s * .68, y, .05), .084, s) for s in (-1, 1)]
    for i, x in enumerate((-.4, 0, .4)): o = .05 * (g.random() - .5); beam((x + o * .3, -1.6 + o, .165), (x - o * .3, 1.6 + o, .165), .375, .075, WL, ch=.013, tint=.8 + .12 * i, segs=5, var=.2); S.lod or [stud((x + q, y, .203), .011, d=(0, 0, 1), tint=1.3) for y in (-1.42, 1.42) for q in (-.12, .12)]
    if not S.lod:
        for y in (-1.33, 1.33): rope(curve([(-.62, y, .06), (-.62, y, .2), (-.4, y, .216), (0, y, .214), (.4, y, .216), (.62, y, .2), (.62, y, .06)], 5), .013, tint=.8)
    pad(-.58, -.3, -1.5, 1.45, .197, .05, .012, .012, 4, step=.18, uneven=.6); pad(.32, .58, -1.2, 1.5, .197, .055, .012, .012, 5, step=.18, uneven=.6); cbox(-.6, .6, -1.6, 1.6, .02, .205)


# ------------------------------------------------------------------------------------------------ snow things
def yukidaruma_a():
    """two-ball snowman of the village children: charcoal face, bucket hat, red scarf, twig arms, mandarin in his bowl"""
    f = lambda p: smin(.05, ell(p, (0, .02, .33), (.42, .4, .38)), ell(p, (.01, -.01, .86), (.275, .265, .26))) + .014 * (n3(p, 7, 1) - .5) + .02 * (n3(p, 3, 2) - .5); surf('snow_cap', lambda p: smax(.02, f(p), -p[..., 2] - .06), (-.5, -.48, -.06), (.5, .48, 1.12), .06, ao=.7, lodk=2.2)
    disk(.5, -.012, .06, .05, 0, 6, n=22, wr=.12)
    fy = lambda x, z: (x, -.01 - .265 * math.sqrt(max(0, 1 - ((x - .01) / .275) ** 2 - ((z - .86) / .26) ** 2)), z); COAL = (.05, .05, .055)
    for s in (-1, 1): ball(PLAIN, .032, fy(.01 + s * .095, .92), 7, 5, noise=.2, seed=s + 2, tint=COAL); S.lod or tube('bark_a', [fy(.01 + s * .055, .995), fy(.01 + s * .1, 1.005), fy(.01 + s * .145, .975)], .011, n=5, tint=.6)
    S.lod or [ball(PLAIN, .014, fy(.01 + x, .775 + 3.5 * x * x), 6, 4, noise=.2, seed=i, tint=COAL) for i, x in enumerate((-.1, -.06, -.02, .02, .06, .1))]; tube(PLAIN, [fy(.01, .865), A(*fy(.01, .865)) + A(.015, -.13, -.02)], [.024, .003], n=8, tint=(1.0, .28, .05)); [ball(PLAIN, .026, (x, y, z), 7, 5, noise=.2, seed=i, tint=COAL) for i, (x, y, z) in enumerate(((.0, -.37, .5), (.0, -.385, .38), (0, -.375, .26)))]
    for s in (-1, 1): P = [(s * .33, .0, .45), (s * .5, -.06, .56), (s * .62, -.08, .7)]; tube('bark_a', P, [.014, .011, .007], n=5, tint=.9); S.lod or [tube('bark_a', [P[1], A(*P[1]) + A(s * .1, -.02, .0)], [.008, .004], n=4, tint=.9), tube('bark_a', [A(s * .58, -.07, .65), A(s * .66, -.1, .66)], [.007, .003], n=4, tint=.9)]
    # scarf
    m = 10 if S.lod else 30; a = np.linspace(0, TAU, m); sweep('fabric_red', np.c_[.235 * np.cos(a), -.005 + .225 * np.sin(a), .665 + .02 * np.sin(a * 2 + 1)], [(-.02, -.045), (.02, -.05), (.035, .0), (.022, .045), (-.015, .045)], tint=1.3, sm=70, scale=1 + .12 * np.sin(a * 5), caps=False)
    with at((.1, -.245, .65), rz=8): grid('fabric_red', np.array([[(x + .015 * math.sin(q * 6), -.012 - .05 * q + .012 * math.sin(x * 60) - .035 * math.sin(q * 3), -.33 * q) for x in np.linspace(-.05, .05, 2 if S.lod else 6)] for q in np.linspace(1, 0, 3 if S.lod else 8)]), sm=70, tint=1.25); S.lod or [tube('fabric_red', [(x + .005, -.07, -.325), (x + .007, -.072, -.375)], .005, n=3, tint=1.) for x in np.linspace(-.045, .045, 7)]
    # leaking old bucket as a hat
    with at((.02, .01, 1.07), ry=9, rx=-5):
        for i in range(1 if S.lod else 13):
            if S.lod: lathe(WL, [(.185, 0), (.15, .22), (.001, .22)], n=8, tint=.9); break
            u = np.linspace(i * TAU / 13 + .008, (i + 1) * TAU / 13 - .008, 3); grid(WL, np.array([[(r * math.cos(q), r * math.sin(q), z) for q in u] for r, z in ((.17, .0), (.188, -.002 - .008 * (i % 3)), (.152, .22), (.136, .222))]), np.array([[(z, q * .17 + i) for q in u] for z in (0, .02, .22, .24)]), sm=40, tint=.75 + .4 * rnd('bh', i).random())
        S.lod or [lathe(WL, [(.145, .205), (.001, .205)], n=14, tint=.9), *[lathe(IRON, [(.182 - z * .16, z - .012), (.187 - z * .16, z - .012), (.183 - z * .16, z + .012), (.178 - z * .16, z + .012)], n=26, sm=30, tint=1.6) for z in (.04, .17)]]
        disk(.135, .215, .055, .012, .015, 5, n=16)
    hexcol([(.42, -.05), (.4, .6)], n=8); hexcol([(.26, .6), (.26, 1.1), (.15, 1.3)], n=8)


def kamakura_a():
    """snow hut with a round door, tatami bench inside, low altar in the back wall, candle light"""
    door = lambda p: smax(.08, np.hypot(p[..., 0] / 1.0, np.maximum(p[..., 2] - .62, 0) * .95 + 0) - .47, p[..., 1] + .2)
    out = lambda p: ell(p, (0, .05, .1), (1.36, 1.32, 1.72)) + .03 * (n3(p, 2.6, 1) - .5) + .016 * (n3(p, 7, 2) - .5); inn = lambda p: smax(.1, ell(p, (0, .08, .1), (1.0, .98, 1.36)), .02 - p[..., 2])
    f = lambda p: smax(.06, smax(.13, smax(.07, out(p), -inn(p)), -door(p)), -ell(p, (0, 1.06, .62), (.24, .22, .22)))
    if S.lod:                 # from afar: a closed dome with the lit door laid on it
        rx, ry, rz_, cy, cz = 1.36, 1.32, 1.72, .05, .1; e = np.radians((-7, 14, 34, 54, 72, 90)); a = np.linspace(0, TAU, 15) - math.pi / 2 + TAU / 28; X, E = np.meshgrid(a, e)
        grid('snow_cap', np.stack([rx * np.cos(E) * np.cos(X), cy + ry * np.cos(E) * np.sin(X), cz + rz_ * np.sin(E)], -1), np.stack([X * 1.3, E * 1.6], -1), sm=80, ao=.85)
        arch = [(-.46, -.02), (-.47, .62), (-.33, .97), (0, 1.12), (.33, .97), (.47, .62), (.46, -.02)]; yf = lambda x, z: cy - ry * math.sqrt(max(0, 1 - (x / rx) ** 2 - ((z - cz) / rz_) ** 2)) - .035
        grid('snow_cap', np.array([[(x, yf(x, z), z) for x, z in arch], [(x * .5, yf(x * .5, z * .6) , z * .6) for x, z in arch]]), sm=80, tint=(.62, .60, .60), ao=.5)
        grid('glow_paper', np.array([[(x * .5, yf(x * .5, z * .6), z * .6) for x, z in arch], [(x * .02, yf(0, .05), z * .05) for x, z in arch]]), sm=80, tint=(.62, .56, .46), ao=0)
    else:
        surf('snow_cap', lambda p: smax(.03, f(p), -p[..., 2] - .1), (-1.42, -1.35, -.1), (1.42, 1.42, 1.88), .102, ao=.8, lodk=2.3)
        # trodden floor, straw mat, cushions
        loft('snow_cap', [(1.02, -.05), (1.0, .012), (.001, .02)], n=16, ch=0, bev=0, o=(0, .05, 0), ao=.8); box(-.62, .62, -.12, .78, .01, .055, 'straw', ch=.012, tint=1.05); S.lod or [box(-.63, .63, y - .03, y + .03, .012, .06, 'fabric_kotatsu', ch=.006, tint=.8) for y in (-.1, .76)]
        for x, rz, m, t in ((-.38, 12, 'fabric_kotatsu', 1.2), (.36, -8, 'fabric_kotatsu', .75)):
            with at((x, .38, .055), rz=rz): surf(m, lambda p: rbox(p, (0, 0, .035), (.19, .19, .035), .034) - .012 * np.exp(-(p[..., 0] ** 2 + p[..., 1] ** 2) / .02), (-.2, -.2, 0), (.2, .2, .09), .05, tint=t)
        # little brazier with rice cakes in the middle, candle in the niche
        with at((0, .1, .055)): lathe(PLAIN, [(.11, 0), (.13, .02), (.15, .13), (.14, .15), (.125, .14), (.12, .11), (.001, .115)], n=16, sm=50, tint=(.36, .2, .12)); lathe('glow_fire', [(.1, .118), (.001, .125)], n=10, tint=(.75, .42, .3), ao=0); S.lod or [tube(PLAIN, [(-.15, y, .16), (.15, y, .16)], .003, n=4, tint=.08) for y in np.linspace(-.1, .1, 6)]; S.lod or [ball(PLAIN, .032, (x, y, .176), 8, 5, sq=(1, 1, .5), tint=WHITE) for x, y in ((-.05, .03), (.045, .045), (.01, -.05))]
        with at((0, 1.02, .44)): box(-.1, .1, -.08, .06, -.01, .02, WL, ch=.004, tint=1.1); lathe(PLAIN, [(.018, .02), (.017, .1), (.001, .1)], n=8, tint=WHITE); lathe('glow_fire', [(.001, .1), (.011, .115), (.008, .135), (.001, .16)], n=7, sm=80, tint=(1.1, .8, .55), ao=0); [lathe(PLAIN, [(.02, .02), (.028, .03), (.024, .06), (.008, .08), (.012, .09)], (s * .07, .0, 0), n=10, sm=60, tint=WHITE) for s in (-1, 1)]
    # entrance: straw boots of the guests, a paper lantern on the snow, shovelled lumps
    lp = A(.62, -1.32, 0); loft(WL, [(.1, .02), (.1, .045), (.001, .045)], ch=.006, bev=.003, o=lp, tint=1.); [beam(lp + A(a * .085, b * .085, .03), lp + A(a * .085, b * .085, .33), .013, .013, WL, up=(0, -1, 0), ch=0, tint=.5) for a in (-1, 1) for b in (-1, 1)]
    loft('glow_paper', [(.078, .06), (.078, .18), (.078, .305)], ch=0, bev=0, o=lp, tint=(1., .92, .76), ao=0); loft(WL, [(.1, .315), (.1, .335), (.001, .345)], ch=.006, bev=.003, o=lp, tint=.5); S.lod or [box(lp[0] - .085, lp[0] + .085, lp[1] + s * .08 - .004, lp[1] + s * .08 + .004, z - .004, z + .004, WL, ch=0, tint=.45) for s in (-1, 1) for z in (.14, .23)]; disk(.09, .34, .04, .02, .012, 4, n=14, o=lp[:2])
    g = rnd('kl'); [ball('snow_cap', .06 + .09 * g.random(), (s * (.62 + .45 * g.random()), -1.15 - .25 * g.random(), .03), 9, 6, sq=(1.1, .9, .75), noise=.16, seed=i + s) for i in range(2 if S.lod else 5) for s in (-1, 1)]
    # collision: ring of wedges leaving the door open, and a dome
    R0, R1 = .98, 1.36; n = 12
    for i in range(n):
        a, b = math.radians(-90 + 24 + i * 312 / n), math.radians(-90 + 24 + (i + 1) * 312 / n); r = lambda q, h0, k: (q * math.cos(k), .05 + q * math.sin(k), h0)
        cprism([r(R0, -.1, a), r(R1, -.1, a), r(R1, -.1, b), r(R0, -.1, b)], [r(R0 * .9, .75, a), r(R1 * .93, .75, a), r(R1 * .93, .75, b), r(R0 * .9, .75, b)])
    for i in range(12): a, b = i * TAU / 12, (i + 1) * TAU / 12; r = lambda q, h0, k: (q * math.cos(k), .05 + q * math.sin(k), h0); [cprism([r(q1 - .32, h0, a), r(q0, h0, a), r(q0, h0, b), r(q1 - .32, h0, b)], [r(q1 - .4, h1, a), r(q1, h1, a), r(q1, h1, b), r(q1 - .4, h1, b)]) for q0, q1, h0, h1 in ((1.24, 1.02, 1.08, 1.42), (1.02, .62, 1.42, 1.74))]
    cbox(-.6, .6, -.55, .65, 1.6, 1.8); anchor('anchor_lamp_1', (0, .75, .72), radius=4.5, power=.8); anchor('anchor_lamp_2', tuple(lp + A(0, 0, .2)), radius=3.5, power=.5)
