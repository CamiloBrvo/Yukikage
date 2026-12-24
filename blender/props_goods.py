"""Props, part 2: goods, vehicles, well, stall, camp, soft landing spots, small shrine things. Fronts look to -y, z up, metres."""
import math
import numpy as np
from props_kit import *
from props_street import chochin

STONE = 'stone_block'; MONO = 'stone_mono'; WD = 'wood_dark'; WL = 'wood_light'; TAU = 2 * math.pi


# ------------------------------------------------------------------------------------------------ containers
def crate_a():
    """plank crate, stackable every .8 m"""
    a, H = .43, .79
    for sx in (-1, 1):
        for sy in (-1, 1): beam((sx * (a - .035), sy * (a - .035), -.15), (sx * (a - .035), sy * (a - .035), H - .02), .085, .085, WL, up=(0, -1, 0), ch=.01, tint=.8, caps=(0, 1))
    for i in range(4):
        with at((0, 0, 0), rz=90 * i):
            n = 1 if S.lod else 4; h = (H - .04) / n
            for j in range(n): box(-a + .03, a - .03, -a + .012, -a + .04, j * h + .0015 - (.1 if j == 0 else 0), (j + 1) * h - .0015, WL, ch=0, tint=1.02, var=.2, segs=1)
            for z in (.1, H - .09): box(-a - .002, a + .002, -a - .012, -a + .02, z - .045, z + .045, WL, ch=.008, tint=.78, segs=1)
            if not S.lod:
                beam((-a + .07, -a - .002, .15), (a - .07, -a - .002, H - .14), .075, .024, WL, up=(0, -1, 0), ch=.007, tint=.84, caps=(1, 1), segs=1)
                for x in (-a + .035, a - .035):
                    for z in (.1, H - .09): box(x - .042, x + .042, -a - .018, -a - .008, z - .05, z + .05, 'metal_dark', ch=.003, tint=1.3); [ball('metal_dark', .009, (x + q, -a - .018, z + q), 5, 3, tint=2.) for q in (-.022, .022)]
    n = 1 if S.lod else 5; w = 2 * a / n
    for j in range(n): box(-a - .008, a + .008, -a + j * w + .003, -a + (j + 1) * w - .003, H - .03, H, WL, ch=.006, tint=1.0, var=.2, segs=1)
    pad(-a + .02, a - .02, -a + .05, a - .02, H - .004, .06, .008, .004, 3, step=.2, uneven=.35); cbox(-a - .01, a + .01, -a - .01, a + .01, -.15, .82)


def barrel_a():
    """komodaru: sake cask in its straw coat, corded, with a painted front"""
    prof = [(.3, -.1), (.335, .02), (.362, .2), (.37, .4), (.362, .6), (.335, .76)]; R = lambda z: float(np.interp(z, [q[1] for q in prof], [q[0] for q in prof]))
    lathe('straw', prof, n=24, sm=70, tint=1.18); lathe('straw', [(.335, .76), (.352, .79), (.33, .815), (.27, .8)], n=24, sm=70, tint=1.05); lathe(WL, [(.275, .785), (.001, .79)], n=16, tint=1.1)
    r = rnd('ko')
    if not S.lod:
        # straw fringe at the foot and at the shoulder
        for i in range(46): t = i / 46 * TAU + r.random() * .1; z = .8; c, s = math.cos(t), math.sin(t); l = .05 + .05 * r.random(); add('straw', [(c * .345 - s * .02, s * .345 + c * .02, z), (c * .345 + s * .02, s * .345 - c * .02, z), (c * (.375 + l * .2), s * (.375 + l * .2), z - l)], [(1, 0, 2)], sm=80, tint=.95 + .35 * r.random())
        for z in (.09, .7): hoop('straw', R(z) + .008, z, .017, 24, tint=.72)
        for k in range(8):      # crossed cords
            for d in (-1, 1): t0 = k * TAU / 8 + .39; zz = np.linspace(.1, .69, 7); tube('straw', [((R(z) + .006) * math.cos(t0 + d * (z - .1) * .62), (R(z) + .006) * math.sin(t0 + d * (z - .1) * .62), z) for z in zz], .0085, n=4, tint=.66, caps=False)
    # painted panel, slightly proud of the straw
    a = np.linspace(-.62, .62, 3 if S.lod else 11); zs = np.linspace(.17, .63, 2 if S.lod else 6); on = lambda x, z, d: ((R(z) + d) * math.sin(x), -(R(z) + d) * math.cos(x), z); grid(PLAIN, [[on(x, z, .013) for x in a] for z in zs], tint=(1.08, 1.04, .96), sm=80, ao=.4)
    if not S.lod:
        for z0, z1 in ((.17, .2), (.6, .63)): grid('fabric_red', [[on(x, z, .015) for x in a] for z in (z0, z1)], tint=1.2, sm=80, ao=.4)
        brush('sake', lambda u, v: on(u * .36, .4 + v * .155, .0165), .23)
        for s in (-1, 1): grid('fabric_indigo', [[on(s * .53 + q, z, .015) for q in (-.03, .03)] for z in (.22, .4, .58)], tint=1.4, sm=80, ao=.3)
    disk(.31, .79, .085, .03, .02, 4, n=22, wr=.06); hexcol([(.33, -.15), (.36, .4), (.33, .83)], n=8)


def bale(L=.84, r=.25, seed=0):
    """tawara rice bale lying along x, axis on z = 0"""
    p = [(.001, -L / 2 + .012), (r * .72, -L / 2), (r * .93, -L / 2 + .03), (r, -L / 2 + .1), (r * 1.02, 0), (r, L / 2 - .1), (r * .93, L / 2 - .03), (r * .72, L / 2), (.001, L / 2 - .012)]
    with at((0, 0, 0), ry=90):
        lathe('straw', p, n=18, sm=50, tint=1.12)
        if S.lod: return
        for z in (-.3, -.1, .1, .3): hoop('straw', r * 1.005, z * L / .84, .016, 18, tint=.68)
        for e in (-1, 1):       # sewn ends: a star of cords and a twisted knot
            for i in range(4): a = i * TAU / 8 + .2; tube('straw', [(r * .8 * math.cos(a), r * .8 * math.sin(a), e * (L / 2 + .004)), (-r * .8 * math.cos(a), -r * .8 * math.sin(a), e * (L / 2 + .004))], .009, n=4, tint=.7, caps=False)
            ball('straw', .035, (0, 0, e * (L / 2 + .012)), 8, 4, sq=(1, 1, .7), tint=.8)
        g = rnd('ba', seed)
        for i in range(26): e = (-1) ** i; a = g.random() * TAU; l = .012 + .02 * g.random(); c, s = math.cos(a), math.sin(a); q = r * .9; add('straw', [(c * q - s * .012, s * q + c * .012, e * (L / 2 - .02)), (c * q + s * .012, s * q - c * .012, e * (L / 2 - .02)), (c * (q + .02), s * (q + .02), e * (L / 2 + l))], [(0, 1, 2)], sm=80, tint=.9 + .4 * g.random())


def sacks_a():
    """three rice bales, two below and one on top"""
    r = .25
    for i, (y, z, rz) in enumerate(((-.235, r - .025, 1.5), (.245, r - .025, -2.), (.0, r * 2.62, 3.))):
        with at((0, y, z), rz=rz): bale(1.08, r, i); cbox(-.54, .54, -r * .8, r * .8, -r, r * .92)
    with at((0, 0, r * 2.62), rz=3.): t = np.linspace(-.75, .75, 3 if S.lod else 7); snow(-.475, .47, [(r * 1.02 * math.sin(a), r * 1.02 * math.cos(a) - .004) for a in t], .07, .02, .01, 5, step=.12, uneven=.5, edge=.38)
    for y, a0, a1, sd in ((-.235, -.95, .05, 7), (.245, -.05, .95, 8)): snow(-.5, .5, [(y + r * 1.02 * math.sin(a), r - .025 + r * 1.02 * math.cos(a) - .004) for a in np.linspace(a0, a1, 3 if S.lod else 5)], .042, .015, .008, sd, step=.12, uneven=.6, edge=.34)


# ------------------------------------------------------------------------------------------------ transport
def wheel(R=.56, w=.075):
    """spoked wheel in the xz plane around the origin, axle along y"""
    with at((0, 0, 0), rx=90):
        n = 24; lathe(WD, [(R - .085, -w / 2), (R - .012, -w / 2), (R, -w / 2 + .012), (R, w / 2 - .012), (R - .012, w / 2), (R - .085, w / 2), (R - .085, -w / 2)] if not S.lod else [(R - .085, -w / 2), (R, -w / 2), (R, w / 2), (R - .085, w / 2), (R - .085, -w / 2)], n=n, sm=40, tint=1.35); S.lod or lathe('metal_dark', [(R + .001, -w * .3), (R + .008, -w * .3), (R + .008, w * .3), (R + .001, w * .3)], n=n, sm=30, tint=1.5)
        lathe(WD, [(.001, -.11), (.055, -.11), (.075, -.07), (.085, 0), (.075, .07), (.055, .11), (.001, .11)] if not S.lod else [(.001, -.1), (.08, -.1), (.08, .1), (.001, .1)], n=12, tint=1.2); S.lod or [lathe('metal_dark', [(.066, z - .012), (.077, z - .012), (.077, z + .012), (.066, z + .012)], n=12, tint=1.6) for z in (-.085, .085)]
        for i in range(10 if not S.lod else 4): a = i * TAU / (10 if not S.lod else 4) + .2; c, s = math.cos(a), math.sin(a); beam((c * .07, s * .07, 0), (c * (R - .08), s * (R - .08), 0), .045, .04, WD, up=(0, 0, 1), ch=.008, tint=1.45, caps=(0, 0), segs=1)
    t = np.linspace(-.62, .5, 4 if S.lod else 11); P = np.array([(R * math.sin(a), 0, R * math.cos(a)) for a in t]); f = np.sin(np.linspace(.05, math.pi - .05, len(t))) ** .5; prof = [(-w * .55, -.01), (-w * .62, .02), (-w * .3, .055), (w * .3, .055), (w * .62, .02), (w * .55, -.01)]; sweep('snow_cap', P, prof[::-1], sm=80, scale=f, ao=.5)


def cart_a():
    """two-wheeled hand cart, shafts to the front, loaded with a bale and a tub under snow"""
    R = .56; z = .66
    for s in (-1, 1):
        with at((s * .68, .35, R - .03), rz=90): wheel(R)
        beam((s * .4, 1.4, z), (s * .4, -.55, z), .075, .1, WL, ch=.014, tint=.85); beam((s * .4, -.5, z), (s * .36, -1.42, z + .1), .06, .07, WL, ch=.012, tint=.85); beam((s * .4, -.42, z - .02), (s * .42, -.5, -.05), .055, .055, WL, up=(0, -1, 0), ch=.01, tint=.8)
        box(s * .47 - .02, s * .47 + .02, -.5, 1.36, z + .12, z + .2, WL, ch=.01, tint=.9); [beam((s * .47, y, z - .02), (s * .47, y, z + .3), .045, .045, WL, up=(0, -1, 0), ch=.01, tint=.85) for y in (-.42, .43, 1.28)]
        cbox(s * .68 - .1, s * .68 + .1, .35 - .5, .35 + .5, -.03, .85); cbox(s * .68 - .1, s * .68 + .1, .35 - .25, .35 + .25, .8, 1.1)
    beam((-.42, -1.36, z + .1), (.42, -1.36, z + .1), .055, .055, WL, ch=.014, tint=1.); beam((-.8, .35, R - .03), (.8, .35, R - .03), .07, .07, WD, ch=.012, tint=1.2); beam((-.44, -.44, .22), (.44, -.44, .22), .045, .045, WL, ch=.01, tint=.85, segs=1)
    n = 3 if S.lod else 9
    for i in range(n): w = 1.9 / n; y = -.52 + i * w; box(-.5, .5, y + .006, y + w - .006, z + .05, z + .085, WL, ch=.008, tint=1.0, var=.22, segs=1)
    cbox(-.5, .5, -.55, 1.4, .5, z + .12); cbox(-.4, .4, -1.4, -.55, .62, .84)
    with at((0, .98, z + .085 + .245), rz=2): bale(.86, .25, 3); cbox(-.43, .43, -.2, .2, -.25, .25)
    with at((0, .98, z + .33), rz=2): t = np.linspace(-.8, .8, 3 if S.lod else 7); snow(-.4, .4, [(.255 * math.sin(a), .255 * math.cos(a) - .004) for a in t], .075, .015, .01, 5, step=.18, uneven=.35)
    with at((-.14, .32, z + .085)):       # tub with a lid
        lathe(WL, [(.25, 0), (.285, .36), (.265, .36), (.26, .33), (.001, .33)], n=18, sm=40, tint=1.1); lathe(WL, [(.001, .345), (.262, .345), (.262, .38), (.001, .38)], n=18, tint=.95); S.lod or [hoop('straw', r, h, .014, 18, tint=.7) for r, h in ((.256, .07), (.278, .28))]; disk(.25, .375, .07, .02, .015, 6, n=18); cbox(-.25, .25, -.25, .25, 0, .4)
    pad(-.46, .46, -.48, .0, z + .083, .05, .01, .004, 9, step=.2, uneven=.5); pad(.16, .46, .06, .64, z + .083, .055, .006, .004, 10, step=.2, uneven=.5)


def boat_a():
    """flat-bottomed lake boat, high raked stem to the front (-y), oar across the thwarts, snow inside"""
    m = 7 if S.lod else 19; t = np.linspace(0, 1, m); y = -2.42 + 4.84 * t; W = .7 * np.clip(1 - (1 - np.clip(t / .55, 0, 1)) ** 2.3, 0, 1) * (1 - .16 * np.clip((t - .6) / .4, 0, 1) ** 1.5) + .035; Bt = W * .72 * np.clip(t / .3, .0, 1) ** .6 + .0; top = .56 + .32 * (1 - np.clip(t / .55, 0, 1)) ** 2.2 + .06 * np.clip((t - .7) / .3, 0, 1) ** 2; bot = -.1 + .5 * (1 - np.clip(t / .3, 0, 1)) ** 2.2 + .05 * np.clip((t - .8) / .2, 0, 1) ** 2
    mid = lambda k: (Bt + (W - Bt) * k, bot + (top - bot) * k)
    rake = -.3 * np.clip(1 - t / .3, 0, 1) ** 2
    def side(s, d, flip, tint):       # two strakes per side
        for a, b in ((0, .52), (.52, 1)):
            o = .012 if b == 1 else 0; (x0, z0), (x1, z1) = mid(a), mid(b); P = np.stack([np.c_[s * (np.maximum(x0 + d + o, .012)), y + rake * a, z0 - (.02 if b == 1 else 0)], np.c_[s * np.maximum(x1 + d + o, .012), y + rake * b, z1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[1], axis=0), axis=1))]; grid(WL, P, np.stack([np.stack([L, L * 0 + a * .55], -1), np.stack([L, L * 0 + b * .55], -1)]), flip=(s < 0) != flip, tint=tint, sm=40)
    for s in (-1, 1): side(s, .0, False, .92); side(s, -.035, True, .78)
    for dz, fl, tn in ((0, True, .7), (.15, False, .95)): b = np.maximum(Bt + (W - Bt) * (.0 if fl else .15 / (top - bot)) - (.0 if fl else .025), .01); P = np.stack([np.c_[-b, y, bot + dz], np.c_[b * 0, y, bot + dz], np.c_[b, y, bot + dz]]); grid(WL, P, P[..., [1, 0]], flip=not fl, tint=tn)
    for s in (-1, 1): sweep(WD, np.c_[s * (W + .004), y + rake, top], [(-.032, -.035), (.032, -.035), (.032, .025), (.02, .035), (-.02, .035), (-.032, .025)] if not S.lod else [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)], sm=40, tint=1.45)
    e = -1; box(-W[e] + .01, W[e] - .01, y[e] - .05, y[e], bot[e], top[e] - .02, WL, ch=.01, tint=.85) if S.lod else add(WL, [(-Bt[e], y[e], bot[e]), (Bt[e], y[e], bot[e]), (W[e], y[e], top[e]), (-W[e], y[e], top[e])], [(1, 0, 3), (1, 3, 2)], sm=0, tint=.85); add(WL, [(-Bt[e], y[e] - .04, bot[e]), (Bt[e], y[e] - .04, bot[e]), (W[e], y[e] - .04, top[e]), (-W[e], y[e] - .04, top[e])], [(0, 1, 2), (0, 2, 3)], sm=0, tint=.75); beam((-W[e] - .06, y[e] - .02, top[e] + .01), (W[e] + .06, y[e] - .02, top[e] + .01), .08, .07, WD, ch=.014, tint=1.45)
    beam((0, y[0] + .02, bot[0] - .03), (0, y[0] - .37, top[0] + .12), .085, .1, WD, up=(0, -1, 0), ch=.014, tint=1.4)
    I = lambda q, a: float(np.interp(q, y, a))
    for q in (-1.15, .15, 1.45): z = I(q, top) - .16; f = (z - I(q, bot)) / (I(q, top) - I(q, bot)); w = I(q, Bt) + (I(q, W) - I(q, Bt)) * f - .03; box(-w, w, q - .13, q + .13, z - .04, z, WL, ch=.01, tint=1.05); pad(-w + .06, w - .06, q - .12, q + .12, z - .003, .055, .008, .004, int(q * 7) + 20, step=.2, uneven=.4)
    if not S.lod:
        for q in (-.5, .8): [beam((s * (I(q, Bt) - .055), q, I(q, bot) + .03), (s * (I(q, W) - .07), q, I(q, top) - .03), .045, .04, WL, up=(0, -1, 0), ch=.008, tint=.95, caps=(0, 0)) for s in (-1, 1)]; beam((-I(q, Bt) + .04, q, I(q, bot) + .05), (I(q, Bt) - .04, q, I(q, bot) + .05), .05, .04, WL, ch=.008, tint=.9)
    # snow gathered on the floor and along the gunwales
    b0 = np.maximum(Bt + (W - Bt) * .2 - .05, .02)
    for a, b, h, sd in ((-1.55, -1.3, .07, 1), (-.98, -.02, .1, 2), (.32, 1.28, .09, 3), (1.62, 2.34, .12, 4)): w = min(I(a, b0), I(b, b0)) - .02; pad(-w, w, a, b, I((a + b) / 2, bot) + .147, h, .0, .0, sd, step=.22, uneven=.4)
    for s in (-1, 1): k = slice(2, -1); n = len(y[k]); f = np.sin(np.linspace(.08, math.pi - .08, n)) ** .4; sweep('snow_cap', np.c_[s * (W + .004), y + rake, top + .033][k], [(.038, -.012), (.04, .012), (.022, .04), (-.022, .04), (-.04, .012), (-.038, -.012)], scale=f * (1 + .15 * np.sin(np.arange(n) * 1.9)), sm=80, ao=.5)
    p, q = A(.2, -1.75, .62), A(-.12, 2.25, .66); d = q - p; tube(WL, [p + d * a for a in (0, .3, .66)], .022, n=7, tint=1.2); beam(p + d * .62, q, .13, .026, WL, ch=.008, tint=1.15, up=(.35, 0, 1))
    # collision: floor, sides, ends (open inside)
    for a, b in ((-2.42, -1.6), (-1.6, -.6), (-.6, .8), (.8, 2.42)):
        w0, w1, g0, g1, z0, z1 = I(a, W) + .03, I(b, W) + .03, I(a, bot), I(b, bot), I(a, top) + .06, I(b, top) + .06; cprism([(-w0, a, g0 - .1), (w0, a, g0 - .1), (w1, b, g1 - .1), (-w1, b, g1 - .1)], [(-w0, a, g0 + .17), (w0, a, g0 + .17), (w1, b, g1 + .17), (-w1, b, g1 + .17)])
        for s in (-1, 1): o = sorted([(s * w0, a), (s * w1, b)], key=lambda v: v[1]); i = [(s * max(w1 - .14, .02), b), (s * max(w0 - .14, .02), a)]; f = o + i; f = f if s > 0 else f[::-1]; zz = {a: z0, b: z1}; bb = {a: g0, b: g1}; cprism([(u, v, bb[v] - .1) for u, v in f], [(u, v, zz[v]) for u, v in f])
    cbox(-.62, .62, 2.3, 2.44, -.1, .68)


# ------------------------------------------------------------------------------------------------ well, stall
def thatch_roof(x0, x1, E, z0, z1, th, seed, k=1.0, edge=.0):
    """small thick thatched gable with snow, ridge along x"""
    t = np.linspace(-1, 1, 5 if S.lod else 11); prof = [(E * a, z0 + (z1 - z0) * (1 - abs(a)) ** k) for a in t]; gable(x0, x1, prof, th, 'thatch', tint=1.1); return prof


def well_a():
    """round stone well under a thatched roof, with pulley, rope and bucket"""
    n = 9; r0, r1 = .62, .4
    if S.lod: loft(STONE, [(.62, -.2), (.62, .72), (.42, .72), (.42, .4)], n=8, ch=0, bev=0)
    else:
        for c in range(3):      # courses of wedge stones
            z0, z1 = [(-.2, .24), (.24, .5), (.5, .72)][c]; q = rnd('w', c); off = c * .35; cut = [off + (i + (q.random() - .5) * .3) * TAU / n for i in range(n)]; cut.append(cut[0] + TAU)
            for a, b in zip(cut, cut[1:]):
                j = .02 * q.random() + (.02 if c == 2 else 0); k = 4; g = .012; u = np.linspace(a + g, b - g, k); R = r0 + j; pr = [(r1, z0), (R, z0), (R, z1 - .03), (R - .03, z1 - .004), (r1 + .03, z1 - .004), (r1, z1 - .03), (r1, z0)]; P = np.array([[(p * math.cos(x), p * math.sin(x), z) for x in u] for p, z in pr]); grid(STONE, P, np.stack(np.meshgrid(u * R, np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))]), -1), sm=50, tint=.85 + .3 * q.random())
                for e, x in ((0, u[0]), (1, u[-1])): v = [(p * math.cos(x), p * math.sin(x), z) for p, z in pr[:-1]]; T = np.array([(0, i, i + 1) for i in range(1, 5)]); add(STONE, v, T if e == 0 else T[:, ::-1], sm=0, tint=.6)
    lathe('metal_dark', [(.42, .12), (.001, .12)][::-1], n=16, tint=.35)
    for i, (a, b) in enumerate(((.5, 2.2), (2.7, 3.7), (4.2, 5.9))):   # snow on the rim
        k = 3 if S.lod else 9; u = np.linspace(a, b, k); P = np.c_[.52 * np.cos(u), .52 * np.sin(u), u * 0 + .714]; f = np.sin(np.linspace(.12, math.pi - .12, k)) ** .5; sweep('snow_cap', P, [(-.105, -.012), (-.115, .02), (-.07, .06), (.07, .06), (.115, .02), (.105, -.012)][::-1], scale=f * (1 + .1 * np.sin(u * 7)), sm=80, ao=.5)
    for s in (-1, 1):
        x = s * .84; loft(STONE, [(.16, -.2), (.16, .08), (.13, .12), (.001, .12)], o=(x, 0, 0), bev=.02, tint=.95); loft(WD, [(.075, .1), (.07, 2.12)], ch=.014, bev=0, o=(x, 0, 0), tint=1.4); beam((x, -.62, 2.0), (x, .62, 2.0), .1, .11, WD, ch=.014, tint=1.35); [beam((x, m * .03, 1.6), (x, m * .48, 1.98), .06, .07, WD, ch=.01, tint=1.3, caps=(0, 0)) for m in (-1, 1)]; box(x - .035, x + .035, -.035, .035, 2.0, 2.44, WD, ch=.008, tint=1.3); cbox(x - .1, x + .1, -.1, .1, -.2, 2.1)
    beam((-1.0, 0, 1.94), (1.0, 0, 1.94), .1, .12, WD, ch=.014, tint=1.4); prof = thatch_roof(-1.0, 1.0, .92, 2.04, 2.62, .11, 1, k=.95); [beam((-.96, y, 2.02 + .02), (.96, y, 2.04), .06, .07, WD, ch=.01, tint=1.4) for y in (-.6, .6)]
    snow(-1, 1, prof, .15, .045, .05, 7, step=.2, uneven=.27); [icicles((-.92, m * .93, 2.02), (.92, m * .93, 2.02), 10, .18, .011, 3 + m) for m in (-1, 1)]; f = lambda a, z: [(-1.03, -a, z), (1.03, -a, z), (1.03, a, z), (-1.03, a, z)]; cprism(f(.95, 1.96), f(.95, 2.14)); cprism(f(.95, 2.14), f(.06, 2.76)); hexcol([(.63, -.2), (.62, .76)], n=8)
    # pulley, rope, bucket standing on the rim
    with at((0, 0, 1.72), rx=90): lathe(WD, [(.03, -.03), (.13, -.03), (.13, -.018), (.1, -.006), (.1, .006), (.13, .018), (.13, .03), (.03, .03)], n=16, tint=1.6, sm=30); lathe('metal_dark', [(.001, -.05), (.025, -.05), (.025, .05), (.001, .05)], n=8, tint=1.5)
    if not S.lod:
        for y in (-.045, .045): beam((0, y, 1.9), (0, y, 1.68), .035, .012, 'metal_dark', up=(0, -1, 0), ch=0, tint=1.5)
        tube('straw', [(-.102, 0, 1.72), (-.102, 0, 1.2), (-.1, 0, .5), (-.1, 0, .13)], .012, n=5, tint=.85); a = np.linspace(math.pi, 0, 7); tube('straw', [(.102 * math.cos(q), 0, 1.72 + .102 * math.sin(q)) for q in a], .012, n=5, tint=.85, caps=False); tube('straw', [(.102, 0, 1.72), (.12, -.02, 1.35), (.2, -.1, 1.12), (.3, -.22, 1.06)], .012, n=5, tint=.85)
    with at((.33, -.36, .715 + .035)):
        lathe(WL, [(.001, 0), (.125, 0), (.155, .24), (.14, .24), (.115, .04), (.001, .04)], n=14, sm=35, tint=1.15); S.lod or [lathe('metal_dark', [(r, z - .01), (r + .008, z - .01), (r + .008, z + .01), (r, z + .01)], n=14, tint=1.5) for r, z in ((.131, .05), (.149, .18))]
        for s in (-1, 1): box(s * .148 - .014, s * .148 + .014, -.03, .03, .1, .36, WL, ch=.005, tint=1.05)
        beam((-.17, 0, .33), (.17, 0, .33), .028, .028, WL, ch=.006, tint=1.05); disk(.12, .09, .05, .0, .0, 4, n=12)


def fruit(o, r, col): ball(PLAIN, r, o, 7, 4, sq=(1, 1, .88), tint=col)


def stall_a():
    """market stall: counter with fruit, daikon and pots, striped awning loaded with snow, split curtain, one lantern"""
    X, Y0, Y1 = 1.42, -.78, .9
    for s in (-1, 1):
        loft(WD, [(.05, -.16), (.05, 2.3)], ch=.01, bev=0, o=(s * X, Y0, 0), tint=1.45); loft(WD, [(.05, -.16), (.05, 2.72)], ch=.01, bev=0, o=(s * X, Y1, 0), tint=1.45); beam((s * X, -1.08, 2.18), (s * X, 1.0, 2.68), .07, .08, WD, ch=.012, tint=1.4); beam((s * X, Y0, .72), (s * X, Y1, .72), .055, .08, WD, tint=1.4); cbox(s * X - .1, s * X + .1, Y0 - .08, Y0 + .1, -.16, 2.3); cbox(s * X - .1, s * X + .1, Y1 - .1, Y1 + .1, -.16, 2.7)
    for y, z in ((Y0, 2.21), (Y1, 2.6)): beam((-1.55, y, z), (1.55, y, z), .07, .09, WD, ch=.012, tint=1.4)
    # back: boards and a shelf
    n = 1 if S.lod else 12; w = 2 * X / n; [box(-X + i * w + .003, -X + (i + 1) * w - .003, Y1 - .03, Y1, .1, 1.75, WD, ch=.005, tint=1.35, var=.2, segs=1) for i in range(n)]; S.lod or [plane(WD, -X + i * w + .004, -X + (i + 1) * w - .004, .12, 1.74, Y1 + .012, back=True, rot=True, tint=1.05 + .3 * rnd('bk', i).random()) for i in range(n)]; S.lod or box(-X, X, Y1 + .001, Y1 + .008, .13, 1.73, WD, ch=0, tint=.35); S.lod or [box(-X, X, Y1 + .01, Y1 + .04, z - .04, z + .04, WD, ch=.008, tint=1.35) for z in (.4, 1.5)]; box(-X, X, Y1 - .3, Y1 - .02, 1.3, 1.335, WL, ch=.008, tint=1.); cbox(-X, X, Y1 - .12, Y1 + .06, 0, 1.75)
    # counter: slanted display boxes on a planked front
    n = 1 if S.lod else 14; w = 2 * X / n; [box(-X + i * w + .003, -X + (i + 1) * w - .003, Y0 - .02, Y0 + .012, -.05, .74, WL, ch=.005, tint=.95, var=.22, segs=1) for i in range(n)]; box(-X - .06, X + .06, Y0 - .1, .18, .74, .8, WL, ch=.012, tint=1.08); box(-X - .02, X + .02, Y0 - .045, Y0 + .0, .1, .16, WD, tint=1.4); cbox(-X - .05, X + .05, Y0 - .1, .18, -.1, .8)
    cols = [(1.15, .42, .06), (1.0, .2, .08), (.92, .88, .8), (.75, .62, .3)]
    for i in range(4):
        cx = -1.06 + i * .7
        with at((cx, -.38, .83), rx=14):
            a, b = .31, .3
            for q in (-1, 1): box(q * a - .012, q * a + .012, -b, b, -.02, .1, WL, ch=.004, tint=.9); box(-a, a, q * b - .012, q * b + .012, -.02, .1, WL, ch=.004, tint=.9)
            flat(WL, -a, a, -b, b, .0, tint=.7); g = rnd('fr', i)
            if S.lod:      # rows of goods: steep ridges, so that no snow is dusted on them
                y = np.linspace(-b + .02, b - .02, 9); grid(PLAIN, np.array([np.c_[y * 0 + x, y, .05 + .085 * (np.arange(9) % 2)] for x in (-a + .02, a - .02)]), sm=10, tint=np.multiply(cols[i], .9)); continue
            if i in (0, 1): [fruit((-.24 + u * .098 + .02 * (v % 2), -.23 + v * .094, .05 + .008 * g.random()), .048, np.multiply(cols[i], .85 + .3 * g.random())) for u in range(6) for v in range(6) if u in (0, 5) or v in (0, 1, 5)]; [fruit((-.17 + u * .1, -.12 + v * .1, .125), .048, np.multiply(cols[i], .9 + .3 * g.random())) for u in range(4) for v in range(3)]
            elif i == 2:      # daikon radishes with their leaves
                for u in range(6): x = -.25 + u * .1; tube(PLAIN, [(x, -.26, .05), (x + .005, -.2, .055), (x, .02, .06), (x, .12, .06)], [.008, .03, .042, .03], n=8, tint=cols[2]); [tube('tatami', [(x, .11, .065), (x + q * .02, .19, .1 + .02 * abs(q)), (x + q * .045, .27, .09)], [.012, .014, .004], n=4, tint=(.35, .62, .22)) for q in (-1, 0, 1)]
            else:
                for u in range(3):
                    for v in range(3): ball('straw', .085, (-.19 + u * .19, -.18 + v * .18, .05), 9, 5, sq=(1, 1, .7), tint=(1.0, .72, .45)) if (u + v) % 2 else ball(PLAIN, .08, (-.19 + u * .19, -.18 + v * .18, .06), 9, 5, sq=(1, 1, .75), tint=(.32, .42, .2))
    for i in range(7 if not S.lod else 0):   # pots and bowls on the shelf
        g = rnd('po', i); x = -1.2 + i * .4; r, h = .075 + .05 * g.random(), .14 + .16 * g.random(); c = [(.3, .36, .42), (.62, .3, .2), (.85, .82, .74), (.28, .2, .16)][i % 4]; lathe(PLAIN, [(r * .6, 0), (r * .8, .02), (r, h * .55), (r * .7, h * .88), (r * .78, h), (r * .6, h), (.001, h * .7)], (x, Y1 - .16, 1.335), n=16, sm=60, tint=np.array([c] * 4 + [np.multiply(c, 1.5)] * 2 + [np.multiply(c, .2)]))
    # awning: striped cloth sagging between the poles, with snow in the hollows
    nx = 4 if S.lod else 16; ny = 2 if S.lod else 7; L = 1.6; zr = lambda x, v: 2.235 + .5 * v - .07 * np.sin(np.pi * v) * (1 - .5 * np.abs(np.sin(np.pi * (x + L) / (2 * L) * 2))) - .0
    for i in range(8):
        x = np.linspace(-L + i * .4, -L + (i + 1) * .4, 2 if S.lod else 4); v = np.linspace(0, 1, ny); XX, VV = np.meshgrid(x, v); P = np.stack([XX, -1.12 + 2.14 * VV, zr(XX, VV)], -1); m = 'fabric_red' if i % 2 == 0 else PLAIN; tn = 1.25 if i % 2 == 0 else (1.02, .98, .9); grid(m, P, np.stack([XX, VV * 2.2], -1), tint=tn, sm=80, ao=.8); k = 2 if S.lod else 7; u = np.linspace(0, 1, k); xx = x[0] + .4 * u; zz = zr(xx, 0); h = .17 + .06 * np.sin(u * math.pi); grid(m, np.stack([np.c_[xx, -1.125 - .012 * np.sin(u * 9 + i), zz - h], np.c_[xx, xx * 0 - 1.12, zz + .003]]), np.stack([np.c_[xx, h], np.c_[xx, h * 0]]), tint=np.multiply(tn, .92), sm=80, ao=.6)
    v = np.linspace(0, 1, 3 if S.lod else 7); snow(-L + .03, L - .03, [(-1.12 + 2.14 * q, float(zr(L / 2, q)) + .02) for q in np.interp(v, (0, 1), (.09, .99))], .13, .02, .01, 12, step=.24, uneven=.42, edge=.16); cprism([(-L, -1.14, 2.12), (L, -1.14, 2.12), (L, 1.03, 2.62), (-L, 1.03, 2.62)], [(-L, -1.14, 2.36), (L, -1.14, 2.36), (L, 1.03, 2.86), (-L, 1.03, 2.86)])
    # hanging lantern, dried fish and garlic under the beam
    with at((-1.12, -.95, 1.62)):
        chochin(.6, .135, .4, 2.6, (1.0, .82, .7), 'sake', 'glow_red', ribs=9); S.lod or tube('straw', [(0, 0, .6), (0, .08, .61), (0, .17, .6)], .006, n=4, tint=.6)
    anchor('anchor_lamp_1', (-1.12, -.95, 1.84), color='red', radius=6.5, power=.9)
    if not S.lod:
        for i in range(5): x = .35 + i * .16; g = rnd('fi', i); l = .27 + .05 * g.random(); tube('straw', [(x, Y0, 2.17), (x, Y0, 2.1)], .005, n=4); ball(PLAIN, .05, (x, Y0, 2.1 - l / 2), 7, 6, sq=(.42, .8, l / .1), tint=(.62, .5, .36)); add(PLAIN, [(x, Y0, 2.1 - l * .95), (x, Y0 - .05, 2.1 - l * 1.22), (x, Y0 + .05, 2.1 - l * 1.22)], [(0, 1, 2)], tint=(.5, .4, .3))
    pad(-X - .04, X + .04, Y0 - .095, Y0 - .02, .798, .025, .004, .004, 3, step=.2, uneven=.8); barrel = at((1.0, .5, 0))
    with barrel: lathe(WL, [(.2, -.05), (.24, .5), (.22, .5), (.21, .44), (.001, .44)], n=16, sm=40, tint=1.05); S.lod or [hoop('straw', r, z, .014, 16, tint=.7) for r, z in ((.212, .1), (.234, .38))]


# ------------------------------------------------------------------------------------------------ soft landings
def dome(mat, rx, ry, h, seed, lumps, n, k, rough, edge=2.1, tint=1., tv=.0, o=(0, 0), z0=-.15, ao=1.):
    """soft heap: polar height field. Returns height(x, y)"""
    a = np.arange(n) / n * TAU; u = np.linspace(0, 1, k + 1)[1:] ** .9; f = lambda x, y: (lambda q: h * np.clip(1 - q ** edge, 0, 1) ** .85 * (1 + lumps * wob(x * 1.5, y * 1.5, seed)) + rough * wob(x * 6, y * 6, seed + 3) * np.clip((1 - q) * 5, 0, 1))(np.hypot(x / rx, y / ry))
    R = 1 + .07 * wob(np.cos(a) * 2, np.sin(a) * 2, seed + 7); X, Y = (u[:, None] * np.cos(a) * rx * R), (u[:, None] * np.sin(a) * ry * R); Q = u[:, None] * np.ones(n); H = h * np.clip(1 - Q ** edge, 0, 1) ** .85 * (1 + lumps * wob(X * 1.5, Y * 1.5, seed)) + rough * wob(X * 6, Y * 6, seed + 3) * np.clip((1 - Q) * 5, 0, 1); H[-1] = z0
    P = np.stack([X + o[0], Y + o[1], H], -1)[::-1]; P = np.concatenate([P, np.broadcast_to(A(o[0], o[1], h * (1 + lumps * float(wob(np.array(0.), np.array(0.), seed)))), (1, n, 3))]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; uv = np.stack(np.meshgrid(np.r_[a, TAU] * max(rx, ry) * .8, L), -1); tn = np.ones((*P.shape[:2], 3)) * tint * (1 + tv * wob(P[..., 0] * 9, P[..., 1] * 9, seed + 11))[..., None]; grid(mat, P, uv[..., ::-1] if mat != 'snow_cap' else np.concatenate([P[..., :2], P[:, :1, :2]], 1), wrap=True, sm=80, tint=tn, ao=ao)
    rings = [(q, h * max(0, 1 - q ** edge) ** .85) for q in (1, .82, .5, .2)]; el = lambda q, z: [(o[0] + math.cos(i * TAU / 10) * rx * q, o[1] + math.sin(i * TAU / 10) * ry * q, z) for i in range(10)]
    for (q0, h0), (q1, h1) in zip([(1., z0)] + rings[1:], rings[1:]): cprism(el(q0, h0 if q0 < 1 else z0), el(q1, h1))
    return f


def haypile_a():
    """heap of rice straw: combed clumps, loose stalks round the foot, snow on the crown, a wooden fork"""
    f = dome('straw', 1.22, 1.2, 1.42, 3, .1, 12 if S.lod else 40, 4 if S.lod else 13, .06, edge=1.9, tint=1.12, tv=.18); g = rnd('hay'); T0 = 0 if S.lod else 620
    for i in range(T0):     # stalks laid down the slope, longer at the foot
        a, q = g.random() * TAU, .25 + .78 * g.random() ** .8; c, s = math.cos(a), math.sin(a); d = .3 + .3 * g.random(); w = .009 + .012 * g.random(); j = (g.random() - .5) * .9; p = []
        for m in (0, .5, 1): qq = min(q + d * m / 1.2, 1.12); x, y = qq * 1.22 * math.cos(a + j * m * .4), qq * 1.2 * math.sin(a + j * m * .4); p.append(A(x, y, max(float(f(np.array(x), np.array(y))), -.03) + .012 + .04 * m * g.random()))
        e = unit(np.cross(p[2] - p[0], Z)) * w; add('straw', [p[0] - e, p[0] + e, p[1] - e, p[1] + e, p[2]], [(1, 0, 2), (1, 2, 3), (3, 2, 4)], sm=80, tint=(1.0 + .5 * g.random()) * A(1, .96 + .06 * g.random(), .9), ao=.5)
    # snow: an uneven bonnet following the straw
    n, k = (10, 3) if S.lod else (36, 8); a = np.arange(n) / n * TAU; m = .5 + .13 * wob(np.cos(a) * 2.6, np.sin(a) * 2.6, 21) + .06 * np.sin(a * 5 + 1); u = np.linspace(1, 0, k); X, Y = u[:, None] * m * 1.22 * np.cos(a) - .05, u[:, None] * m * 1.2 * np.sin(a) + .06; H = f(X, Y) + .115 * np.sqrt(np.clip(1 - u[:, None] ** 3, 0, 1)) - .012 * (u[:, None] > .99); lipX, lipY = X[:1] * 1.03, Y[:1] * 1.03; P = np.stack([X, Y, H], -1); P = np.concatenate([P[:1] * A(.97, .97, 1) - A(0, 0, .05), np.stack([lipX, lipY, H[:1] + .03], -1), P[1:]]); grid('snow_cap', P, wrap=True, sm=80, ao=.4)
    with at((.62, -.62, .15), rz=-38, rx=-24): tube(WL, [(0, 0, -.1), (0, 0, 1.35)], .02, n=7, tint=1.1); [tube(WL, [(q * .02, 0, 1.33), (q * .09, 0, 1.45), (q * .1, -.02, 1.72)], [.016, .014, .006], n=5, tint=1.1) for q in (-1, 0, 1)] if not S.lod else None


def snowpile_a():
    """shovelled heap: three merged drifts, a few broken lumps and the shovel left in it"""
    n, k = (14, 5) if S.lod else (44, 15); a = np.arange(n) / n * TAU; u = np.linspace(1, 0, k + 1); R = 1 + .08 * wob(np.cos(a) * 1.8, np.sin(a) * 1.8, 5); X, Y = u[:, None] * np.cos(a) * 1.45 * R, u[:, None] * np.sin(a) * 1.15 * R
    b = lambda x, y, cx, cy, rx, ry, h: h * np.clip(1 - np.hypot((x - cx) / rx, (y - cy) / ry) ** 2, 0, 1) ** 1.15
    F = lambda x, y: (b(x, y, -.32, .05, 1.1, 1.0, .82) ** 3 + b(x, y, .55, .12, .9, .85, .62) ** 3 + b(x, y, .1, -.35, 1.0, .75, .5) ** 3) ** (1 / 3) + .04 * wob(x * 3.4, y * 3.4, 2) * np.clip(2.4 - 2 * np.hypot(x / 1.45, y / 1.15), 0, 1) + .012
    H = F(X, Y); H[0] = -.15; P = np.stack([X, Y, H], -1); P[-1] = (0, 0, float(F(np.array(0.), np.array(0.)))); grid('snow_cap', P, np.concatenate([P[..., :2], P[:, :1, :2]], 1), wrap=True, sm=80, ao=.7)
    g = rnd('lump')
    for i in range(0 if S.lod else 9): t = g.random() * TAU; q = .82 + .3 * g.random(); r = .07 + .08 * g.random(); x, y = 1.4 * q * math.cos(t), 1.12 * q * math.sin(t); ball('snow_cap', r, (x, y, max(float(F(np.array(x), np.array(y))), 0) + r * .3), 9, 6, sq=(1.1, .9, .7), noise=.16, seed=i)
    with at((-.62, -.42, .42), rz=22, rx=14):       # wooden snow shovel, blade in the snow
        tube(WL, [(0, 0, -.1), (0, 0, .88)], .019, n=7, tint=1.15); beam((-.09, 0, .88), (.09, 0, .88), .036, .036, WL, ch=.008, tint=1.1); box(-.15, .15, -.012, .012, -.42, -.06, WL, ch=.006, tint=1.05); box(-.05, .05, -.022, .022, -.14, .05, WL, ch=.008, tint=1.)
    el = lambda q, z, cx=-.05, cy=0.: [(cx + math.cos(i * TAU / 10) * 1.42 * q, cy + math.sin(i * TAU / 10) * 1.12 * q, z) for i in range(10)]; cprism(el(1, -.15), el(.93, .1)); cprism(el(.93, .1), el(.62, .5)); cprism(el(.62, .5), el(.2, .78, -.25))


# ------------------------------------------------------------------------------------------------ training, wood, fire, camp
def dummy_a():
    """training dummy: post, straw body bound with rope, old helmet"""
    loft(WD, [(.06, -.16), (.055, 1.55)], ch=.012, bev=0, tint=1.35); disk(.2, -.01, .08, .05, .02, 2, n=14, wr=.1); [beam((-s * .02, 0, .02), (s * .3, 0, -.12), .06, .06, WD, tint=1.3) for s in (-1, 1)]
    body = [(.05, .66), (.15, .68), (.175, .74), (.165, .88), (.17, 1.0), (.2, 1.16), (.215, 1.28), (.19, 1.36), (.1, 1.42), (.07, 1.44)]; R = lambda z: float(np.interp(z, [q[1] for q in body], [q[0] for q in body])); lathe('straw', body, n=16, sm=60, tint=1.1, uvk=1.)
    beam((-.4, .0, 1.27), (.4, 0, 1.27), .05, .05, WD, tint=1.4); g = rnd('du')
    for s in (-1, 1):
        with at((0, 0, 1.27), ry=90 * s): lathe('straw', [(.05, .17), (.085, .2), (.08, .28), (.086, .33), (.072, .36), (.001, .36)], n=12, sm=60, tint=1.1); S.lod or [hoop('straw', .083, z, .012, 12, tint=.65) for z in (.225, .315)]
    if not S.lod:
        for z in (.74, .77, .98, 1.01, 1.2): hoop('straw', R(z) + .006, z, .014, 18, tint=.62)
        for s in (-1, 1): tube('straw', [(s * R(z) * math.sin(t), -(R(z) + .012) * math.cos(t), z) for t, z in zip(np.linspace(.75, -.75, 8), np.linspace(1.33, 1.03, 8))], .012, n=5, tint=.62)
        for i in range(70): a = g.random() * TAU; c, s = math.cos(a), math.sin(a); l = .1 + .1 * g.random(); r = .15; w = .012; add('straw', [(c * r - s * w, s * r + c * w, .7), (c * r + s * w, s * r - c * w, .7), (c * (r + .05 + .04 * g.random()), s * (r + .05), .7 - l)], [(1, 0, 2)], sm=80, tint=1 + .5 * g.random())
        for i in range(36): e = (-1) ** i; a = g.random() * TAU; c, s = math.cos(a), math.sin(a); r = .06; l = .05 + .07 * g.random(); add('straw', [(e * .35, c * r - s * .01, 1.27 + s * r + c * .01), (e * .35, c * r + s * .01, 1.27 + s * r - c * .01), (e * (.35 + l), c * r * 1.3, 1.27 + s * r * 1.3)], [(0, 1, 2)], sm=80, tint=1 + .5 * g.random())
        t = np.linspace(-.5, .5, 5)       # a few old sword cuts showing dark straw
        for z, sl in ((1.13, .1), (.9, -.12)): p = np.array([((R(z + sl * q) + .004) * math.sin(q), -(R(z + sl * q) + .004) * math.cos(q), z + sl * q) for q in t]); h = np.array([0, .7, 1, .7, 0])[:, None] * A(0, 0, .012); grid('straw', np.stack([p - h, p + h]), tint=.22, sm=80, ao=0)
    ball('straw', .115, (0, 0, 1.555), 14, 8, sq=(.92, 1, 1.15), tint=1.05); S.lod or hoop('straw', .075, 1.445, .018, 14, tint=.62)
    # helmet: ribbed bowl, brim, neck guard of lames, crescent
    M = 'metal_dark'; zb = 1.61; t = np.linspace(0, math.pi / 2, 3 if S.lod else 7); lathe(M, [(.148 * math.cos(q) + .001, zb + .15 * math.sin(q)) for q in t], n=16, sm=70, tint=1.5)
    if not S.lod:
        for i in range(12): a = i * TAU / 12; tube(M, [(.15 * math.cos(q) * math.cos(a), .15 * math.cos(q) * math.sin(a), zb + .152 * math.sin(q)) for q in (0, .35, .75, 1.2)], .0045, n=4, tint=1.9, caps=False)
        lathe('metal_gold', [(.03, zb + .147), (.026, zb + .162), (.012, zb + .172), (.001, zb + .172)], n=10)
    u = np.linspace(-2.25, 2.25, 5 if S.lod else 17) + math.pi / 2      # opens at the front
    for j in range(3 if not S.lod else 1): r0, r1 = .15 + .03 * j, .185 + .032 * j if not S.lod else .245; z0, z1 = zb + .0 - .034 * j, zb - .042 - .034 * j if not S.lod else zb - .11; grid(M, [[(r * math.cos(a), r * math.sin(a), z) for a in u] for r, z in ((r1, z1), (r1 - .003, z1 + .012), (r0, z0))], sm=50, tint=1.35); S.lod or tube('fabric_red', [((r1 + .001) * math.cos(a), (r1 + .001) * math.sin(a), z1 + .004) for a in u], .005, n=4, tint=1.2)
    u = np.linspace(-1.0, 1.0, 9) - math.pi / 2; grid(M, [[(r * math.cos(a), r * math.sin(a) * k, zb + z) for a in u] for r, z, k in ((.205, -.028, 1.05), (.148, .012, 1))], sm=60, tint=1.6)
    a = np.linspace(-1.12, 1.12, 5 if S.lod else 13); w = .026 * np.cos(a * 1.25) ** .8 + .001; P = [[(.15 * math.sin(q), -.158 - .02 * abs(math.sin(q)), zb + .25 - .15 * math.cos(q) + s * ww) for q, ww in zip(a, w)] for s in (-1, 1)]; grid('metal_gold', P, sm=60, tint=1.2)
    cap((0, .01, zb), .15, (1, 1, 1), .035, 48, .012, 6, tilt=.2)
    for s in (-1, 1): snow(*sorted((s * .2, s * .37)), [(-.05, 1.335), (0, 1.352), (.05, 1.335)], .04, .012, .01, 3 + s, step=.08)
    cbox(-.18, .18, -.17, .17, .66, 1.42); cbox(-.1, .1, -.1, .1, -.16, .66); cbox(-.38, .38, -.1, .1, 1.18, 1.37); cbox(-.16, .16, -.16, .16, 1.42, 1.8)


def firewood_a():
    """split logs between stakes, under two boards of roof"""
    W, r0 = 1.08, .082; row = 0; z = r0 - .04; zt = 1.04
    if S.lod: box(-W, W, -.27, .27, -.1, zt, 'bark_a', ch=0); plane('wood_light', -W, W, -.02, zt, -.275, tint=.8); plane('wood_light', -W, W, -.02, zt, .275, back=True, tint=.8)
    else:
        box(-W, W, -.2, .2, -.12, zt - .05, 'bark_a', ch=0, tint=.45, segs=1); g = rnd('fw')
        while z < zt + .03:
            n = 13 - (row % 2); 
            for i in range(n):
                x = -W + .083 + (.083 if row % 2 else 0) + i * .1662; R = r0 * (.9 + .12 * g.random()); d = .285 + .03 * g.random(); a0 = g.random() * TAU; k = g.random(); b = (.95 + .35 * g.random()) * A(1, .93 + .07 * g.random(), .86)
                if k < .5: p = ring(R, 7, a0); bark = 'bark_a'
                else: p = np.r_[[(0, 0)], ring(R * 1.35, 9, 0)[:4 if k < .8 else 5]] ; c = p.mean(0); q = np.array([[math.cos(a0), -math.sin(a0)], [math.sin(a0), math.cos(a0)]]); p = (p - c) @ q.T; bark = 'bark_a' if k < .75 else WL
                for s in (-1, 1):     # one short log seen from each side
                    y1 = s * d; pts = [(x + (g.random() - .5) * .01, s * .16, z), (x, y1, z)]; sweep(bark, pts, p, sm=40, tint=1.1 if bark == 'bark_a' else .85, caps=False); e = np.c_[x + p[:, 0], np.full(len(p), y1), z + p[:, 1]]; T = np.array([(0, j, j + 1) for j in range(1, len(p) - 1)]); c_ = np.cross(e[T[0, 1]] - e[T[0, 0]], e[T[0, 2]] - e[T[0, 0]]); T = T if c_[1] * s > 0 else T[:, ::-1]; add(WL, e, T, sm=0, tint=b, ao=.7)
            row += 1; z += r0 * 1.76
    for s in (-1, 1):
        for y in (-.2, .2): loft(WD, [(.032, -.16), (.03, 1.12)], ch=.008, bev=0, o=(s * (W + .035), y, 0), tint=1.4)
        beam((s * (W + .035), -.3, 1.11), (s * (W + .035), .3, 1.16), .05, .05, WD, tint=1.4)
    for i in range(3): y = -.33 + i * .22; z = 1.135 + .083 * (y + .33) / .33 * .5; beam((-1.19, y + .11, z + .02), (1.19, y + .11, z + .02), .235, .026, WD, up=(0, -.12, 1), ch=.006, tint=1.4, var=.15)
    snow(-1.19, 1.19, [(-.34, 1.155), (.34, 1.24)], .1, .035, .03, 6, step=.22, uneven=.32); cbox(-1.15, 1.15, -.3, .3, -.16, 1.15); cprism([(-1.2, -.35, 1.12), (1.2, -.35, 1.12), (1.2, .35, 1.12), (-1.2, .35, 1.12)], [(-1.2, -.35, 1.24), (1.2, -.35, 1.24), (1.2, .35, 1.33), (-1.2, .35, 1.33)])


def campfire_a():
    """ring of stones, charred logs leaning together, bed of embers"""
    n = 11; g = rnd('cf')
    for i in range(n): a = i * TAU / n + (g.random() - .5) * .15; r = .1 + .035 * g.random(); c = (.47 * math.cos(a), .47 * math.sin(a), .035); ball('rock_a', r, c, 9, 6, sq=(1.1, .95, .85), noise=.13, seed=i + 3, tint=1.05 + .3 * g.random()); i % 3 and disk(r * .62, c[2] + r * .66, .04, .02, .02, i, n=16, o=(c[0] * 1.09, c[1] * 1.09), wr=.08)
    loft(PLAIN, [(.42, -.05), (.4, .015), (.22, .045), (.001, .055)], n=16, ch=0, bev=0, sm=80, noise=(.05, .012, 3), tint=(.16, .155, .165)); loft('glow_fire', [(.2, .035), (.17, .062), (.08, .078), (.001, .08)], n=12, ch=0, bev=0, sm=80, noise=(.12, .012, 5), tint=(.75, .42, .3), ao=0)
    for i in range(0 if S.lod else 34): a = g.random() * TAU; q = .27 * math.sqrt(g.random()); r = .018 + .022 * g.random(); k = g.random(); ball('glow_fire' if k < .62 else PLAIN, r, (q * math.cos(a), q * math.sin(a), .075 - q * .1 + r * .4), 6, 4, sq=(1, 1.2, .8), noise=.2, seed=i, tint=np.multiply((1, .62, .45), .5 + .7 * g.random()) if k < .62 else (.07, .065, .065), ao=0 if k < .62 else 1)
    for i in range(3 if S.lod else 6):     # logs leaning to the centre: bark outside, charred and glowing inside
        a = i * TAU / (3 if S.lod else 6) + .3 + (g.random() - .5) * .3; c, s = math.cos(a), math.sin(a); L = .36 + .06 * g.random(); p0, p1 = A(c * L, s * L, .05), A(-c * .03 + s * .03, -s * .03 - c * .03, .36 + .1 * g.random()); r = .04 + .013 * g.random(); m = p0 + (p1 - p0) * .45; tube('bark_a', [p0, p0 + (p1 - p0) * .25, m], [r, r * 1.02, r], n=8, tint=1.0); tube('bark_a', [m, m + (p1 - m) * .5, p1], [r * 1.0, r * .9, r * .62], n=8, tint=.2); S.lod or tube(WL, [p0 - (p1 - p0) * .004, p0 + (p1 - p0) * .004], r * .92, n=8, tint=1.1)
        if not S.lod: d = unit(p1 - p0); q = unit(np.cross(d, A(-s, c, 0))); q = q if q[2] < 0 else -q; [tube('glow_fire', [m + d * b + q * r * .86, m + d * (b + .05) + q * r * .8], .012, n=5, tint=(1, .5, .3), ao=0) for b in (.0, .08)]
    hexcol([(.56, -.1), (.5, .14)], n=8); anchor('anchor_fire', (0, 0, .24))


def blanket(f, v0, v1, lo, hi, h, seed=0, m=22, rag=.05, thin=.35):
    """snow left on tent cloth f(u, v): from the edge u = lo(v) down to the thick lower lip u = hi(v); a negative u is the other slope, the snow then saddles the ridge. thin = thickness at the upper edge"""
    m = 9 if S.lod else m; q = np.linspace(0, 1, m); v = v0 + (v1 - v0) * (.5 - .5 * np.cos(q * np.pi)) if m > 9 else v0 + (v1 - v0) * q; end = np.sqrt(np.clip(1 - np.abs(2 * q - 1) ** 5, 0, 1)); n0, n1 = (rag * (wob(v * 9 + k, v * 0, seed + k) + .6 * wob(v * 31, v * 0 + k, seed + 3 + k)) for k in (0, 1)); a, b = lo(v) + n0, hi(v) + n1; c = (a + b) / 2; a, b = c + (a - c) * (.25 + .75 * end), c + (b - c) * (.25 + .75 * end); saddle = float(np.mean(a)) < 0
    T = [(0, -.006), (-.004, .42), (.03, .82), (.10, 1.), (.3, 1.), (.5, 1.05), (.7, 1.), (.90, 1.), (.97, .82), (1.004, .42), (1., -.006)] if not S.lod else [(0, -.03), (.06, .85), (.5, 1.05), (.94, .85), (1., -.03)]; P = []
    for t, z in T:
        u = np.clip(np.where(t < .5, a * (1 - 2 * t), b * (2 * t - 1)) if saddle else a + (b - a) * t, -1.02, 1.02); s = np.where(u < 0, -1, 1); p = np.array([f(e, abs(x), y) for e, x, y in zip(s, u, v)]); k = np.clip(u / .12, -1, 1) if saddle else np.sign(p[:, 0]); p[:, 2] += .045 * saddle * end * np.clip(1 - np.abs(u) / .09, 0, 1); nn = unit(np.stack([k * .8, 0 * k, 1.15 - .45 * np.abs(k)], -1)); w = 1 if saddle else thin + (1 - thin) * max(t, 0) ** .7
        P.append(p + nn * ((z * h * w if z > 0 else z) * (.35 + .65 * end) * (1 + .22 * wob(u * 8, v * 9, seed + 2)))[:, None])
    P = np.array(P); d = np.cross(P[len(T) // 2, m // 2 + 1] - P[len(T) // 2, m // 2], P[len(T) // 2 + 1, m // 2] - P[len(T) // 2, m // 2]); grid('snow_cap', P, sm=80, flip=bool(d[2] < 0), ao=.55)


def heap(x, y, rx, ry, h, seed=0, n=18):
    """slid snow lying on the ground"""
    n = 8 if S.lod else n; a = np.arange(n) / n * TAU; w = 1 + .16 * wob(np.cos(a) * 2.4 + seed, np.sin(a) * 2.4, seed); R = [(1.12, -.05), (1., .02), (.86, .36), (.66, .72), (.4, .95), (.001, 1.)] if not S.lod else [(1.1, -.05), (.75, .6), (.001, 1.)]
    grid('snow_cap', np.array([np.c_[x + rx * k * w * np.cos(a), y + ry * k * w * np.sin(a), (z * h if z > 0 else z) * (1 + .2 * wob(np.cos(a) * 3 * k, np.sin(a) * 3 * k, seed + 1) * (z > .1))] for k, z in R]), wrap=True, sm=80, ao=.4)


def tent_a():
    """field tent of a band that has wintered in it: heavy patched canvas sagging between bent poles, guy ropes and pegs, one door flap rolled up, bedding inside; the snow has slid off in slabs and lies at the foot"""
    H, X, Y = 2.12, 1.62, 1.55; nx, ny = (4, 3) if S.lod else (10, 19); CL = 'cloth_canvas'; WARM = A(1.04, .98, .87)
    ridge = lambda v: H - .085 * np.sin(np.pi * v)           # the ridge pole bends under the winter
    def sh(s, u, v):       # u 0 ridge .. 1 ground, v 0 front .. 1 back; pegs at v 0, 1/3, 2/3, 1 pull the hem down and out, the cloth hangs between
        u, v = np.asarray(u, float), np.asarray(v, float); b = np.sin(np.pi * np.clip(u, 0, 1)); m = .5 - .5 * np.cos(6 * np.pi * v); x = X * u - .05 * m * u ** 2 + .012 * b * np.sin(v * 17 + s)
        z = ridge(v) * (1 - u) - b * (.075 + .085 * np.sin(np.pi * v) + .035 * m) + .075 * m * np.clip(u, 0, 1) ** 5 + .010 * np.sin(v * 23 + u * 5 + s) * b; return np.stack(np.broadcast_arrays(s * x, -Y + 2 * Y * v, z), -1)
    def dye(U, V, k=1.):   # sun-bleached ridge, smoke by the door, damp hem, streaks
        q = k * (1.02 + .10 * (1 - U) - .30 * smooth(.62, 1., U + .10 * wob(V * 14, U * 3, 4)) + .07 * wob(V * 11, U * 2.2, 7) - .16 * smooth(.16, .0, V) * (1 - U)); return q[..., None] * (WARM + A(-.02, .0, .05) * (1 - U)[..., None])
    for s in (-1, 1):
        f = lambda u, v, s=s: sh(s, u, v); out = A(s * .79, 0, .61)
        for u0, u1, m, k, tn in ((0., .88, CL, nx, None), (.88, 1., 'fabric_indigo', 2 if S.lod else 3, 1.7)): U, V = np.meshgrid(np.linspace(u0, u1, k), np.linspace(0, 1, ny)); grid(m, f(U, V), np.stack([V * 3.1, U * 2.7], -1), flip=s > 0, tint=dye(U, V) if tn is None else tn, sm=80)
        if not S.lod:
            for v in (.25, .5, .75): tube(CL, f(np.linspace(.02, .88, 9), v) + out * .003, .0075, n=3, tint=WARM * .74, caps=False)       # seams
            tube('straw', f(np.full(19, .88), np.linspace(0, 1, 19)) + out * .004, .008, n=4, tint=.8)
            for i, (u, v, a, b, col) in enumerate(((.62, .15, .11, .075, (.10, .15, .27)), (.36, .42, .10, .06, (.36, .23, .14)), (.40, .88, .10, .055, (.62, .55, .42))) if s > 0 else ((.55, .62, .12, .075, (.42, .13, .09)), (.46, .13, .085, .05, (.62, .55, .42)), (.40, .42, .10, .055, (.10, .15, .27)))):
                g = lambda p, q, u=u, v=v, a=a, b=b, i=i: f(u + a * p + .10 * a * q, v + b * q - .12 * b * p) + out * .008; U, V = np.meshgrid(np.linspace(-1, 1, 4), np.linspace(-1, 1, 4)); grid(CL, g(U, V), np.stack([U * b * 2.2, V * a * 2.2], -1), flip=s > 0, tint=np.multiply(col, (1.75, 1.95, 2.6)), sm=80, ao=.6)
                for t in np.linspace(-.82, .82, 5):      # stitches over the edge
                    for w in ((t, -1), (t, 1), (-1, t), (1, t)): w = A(*w); d = np.where(np.abs(w) > .99, np.sign(w), 0); p, q = g(*(w - d * .11)) + out * .003, g(*(w + d * .11)) + out * .003; c = unit(np.cross(q - p, out)) * .0042; add(CL, [p - c, q - c, q + c, p + c], [(0, 1, 2), (0, 2, 3)], sm=0, tint=(1.7, 1.75, 1.8), ao=0)
        for v in (0., 1 / 3, 2 / 3, 1.):      # hem pegs with their loops
            if S.lod: break
            g = f(.985, v); e = A(s * (X + .19), g[1], .03); tube('straw', [g + A(0, 0, .035), (g + e) / 2 + A(0, 0, .012), e], .008, n=4, tint=.9); beam(e + A(s * .035, 0, .12), e + A(-s * .03, 0, -.14), .036, .036, WL, up=(0, -1, 0), ch=.007, tint=.95, segs=1); hoop('straw', .024, 0, .007, 7, o=tuple(e + A(s * .008, 0, .03)), tint=.8)
        for v in (.26, .76):                  # guy ropes from the middle of the slope
            g = f(.40, v); e = A(s * (X + .42), g[1] + (.12 if v > .5 else -.12), .04); tube('straw', sag(g + out * .01, e, .035, 2 if S.lod else 7), .010, n=4, tint=.95); beam(e + A(s * .05, 0, .16), e + A(-s * .04, 0, -.16), .042, .042, WL, up=(0, -1, 0), ch=.008, tint=.95, segs=1)
            if not S.lod: ball(CL, .034, g + out * .012, 7, 4, sq=(1, 1, .8), tint=WARM * .7); [ball('snow_cap', .022, sag(g, e, .035, 9)[k] + A(0, 0, .012), 5, 3, sq=(1.5, .8, .8), ao=.3) for k in (3, 6)]
        cslab([[sh(s, q, v) + A(0, 0, .045) for q in ((0, .3, .6, 1) if s < 0 else (1, .6, .3, 0))] for v in (0, .5, 1)], .22)
    # door: the left flap is rolled up along its edge and tied, the right one is drawn half aside
    u = np.linspace(.05, .90, 3 if S.lod else 15); e = sh(-1, u, 0.) + A(.035, -.045, -.05); tube(CL, e, .058 + .010 * np.sin(np.arange(len(u)) * 1.9), n=9, tint=WARM * .92)
    if not S.lod:
        d = unit(e[-1] - e[0]); q = unit(np.cross(d, A(0, 1, 0))); [tube(CL, [e[-1] + d * .004 + (q * math.cos(a) + A(0, 1, 0) * math.sin(a)) * .058 * (1 - a / 14) for a in np.linspace(0, 11, 18)], .0065, n=3, tint=WARM * .6)]
        for k in (2, 6, 11): c = e[k]; tube('straw', [c + (q * math.cos(a) + A(0, 1, 0) * math.sin(a)) * .068 for a in np.linspace(0, TAU, 9)], .009, n=4, tint=.7, caps=False); tube('straw', [c + A(0, -.068, 0), c + A(.02, -.085, -.09), c + A(.035, -.075, -.20)], .007, n=3, tint=.75); tube('straw', [c + A(0, -.068, 0), c + A(-.015, -.09, -.07), c + A(-.03, -.08, -.15)], .007, n=3, tint=.75)
    k = 3 if S.lod else 9; u = np.linspace(.0, 1, k); a = sh(1, u, 0.); wd = (.10 + .36 * np.sin(np.pi * u) ** .8 * (u > .02) + .28 * u); m = 3 if S.lod else 9; F = np.array([a - np.c_[np.minimum(wd, a[:, 0]) * t, .045 * t + .035 * math.sin(t * 11) * u + .05 * math.sin(math.pi * t) * u, .06 * t * u] for t in np.linspace(0, 1, m)]); grid(CL, F, np.array([np.c_[u * 0 + t * .5, u * 2.7] for t in np.linspace(0, 1, m)]), tint=WARM * .92, sm=80)
    # back panel, bulging a little, with a middle seam
    for u0, u1, m, tn in ((0., .88, CL, .94), (.88, 1., 'fabric_indigo', 1.6)):
        U, V = np.meshgrid(np.linspace(-1, 1, 3 if S.lod else 13), np.linspace(u0, u1, 2 if S.lod else (9 if u0 == 0 else 3))); l, r = sh(-1, V, 1.), sh(1, V, 1.); P = l + (r - l) * (U[..., None] + 1) / 2; P[..., 1] += .06 * (1 - U ** 2) * np.sin(np.pi * np.clip(V, 0, 1)) + .014 * np.cos(U * 9) * V; grid(m, P, P[..., [0, 2]], tint=dye(V, U * 0 + .5, tn) if m == CL else tn, sm=80)
    S.lod or tube(CL, [A(0, Y + .062 * math.sin(math.pi * v) + .004, sh(1, v, 1.)[2]) for v in np.linspace(.02, .98, 9)], .009, n=4, tint=.7)
    cprism([(-X, Y - .12, -.1), (X, Y - .12, -.1), (X, Y + .08, -.1), (-X, Y + .08, -.1)], [(-.06, Y - .12, H + .04), (.06, Y - .12, H + .04), (.06, Y + .08, H + .04), (-.06, Y + .08, H + .04)])
    # poles, lashing, guy ropes of the ridge ends
    for y in (-Y + .06, Y - .1): loft(WL, [(.04, -.16), (.036, H - .05)], ch=.01, bev=0, o=(0, y, 0), tint=1.); cbox(-.1, .1, y - .1, y + .1, -.16, H)
    t = np.linspace(-.08, 1.07, 3 if S.lod else 9); tube(WL, np.c_[t * 0, -Y + 2 * Y * t, ridge(np.clip(t, 0, 1)) - .028], .036, n=7, tint=1.)
    if not S.lod: [hoop('straw', .042, 0, .011, 9, o=(0, -Y + .06, H - .10 - .022 * k), tint=.8) for k in range(3)]
    for e, x in ((-1, -.95), (-1, .95), (1, -.8), (1, .8)): p = A(0, e * (Y + .10), H - .02); q = A(x, e * (Y + .62), .04); tube('straw', sag(p, q, .03, 2 if S.lod else 8), .010, n=4, tint=.95); beam(q + A(0, e * .05, .16), q + A(0, -e * .04, -.16), .042, .042, WL, up=(1, 0, 0), ch=.008, tint=.95, segs=1)
    # snow: broken along the ridge, a few slabs that have not let go yet, the rest on the ground
    hump = lambda v, c, w: np.exp(-((v - c) / w) ** 4)
    blanket(sh, .015, .47, lambda v: -.13 - .13 * hump(v, .33, .12), lambda v: .13 + .15 * hump(v, .13, .10) + .04 * hump(v, .36, .06), .085, 3); blanket(sh, .50, .985, lambda v: -.12 - .19 * hump(v, .83, .12), lambda v: .12 + .06 * hump(v, .90, .09) + .13 * hump(v, .63, .08), .095, 8, m=24)
    R_, L_ = (lambda e, u, v: sh(1, u, v)), (lambda e, u, v: sh(-1, u, v))      # slabs that stopped at the hem
    blanket(R_, .38, .94, lambda v: .78 - .17 * hump(v, .55, .13), lambda v: .94 + 0 * v, .115, 11); blanket(L_, .10, .52, lambda v: .80 - .15 * hump(v, .22, .10), lambda v: .95 + 0 * v, .10, 21, m=18); blanket(L_, .70, .96, lambda v: .62 - .06 * hump(v, .86, .07), lambda v: .80 + .06 * hump(v, .82, .08), .07, 25, m=12)
    heap(X + .10, .30, .34, .95, .24, 1); S.lod or heap(X + .16, -1.05, .20, .34, .11, 2, 14); heap(-X - .10, -.55, .30, .72, .21, 5); S.lod or heap(-X - .14, .95, .24, .42, .14, 6, 12); S.lod or [ball('snow_cap', r, (x, y, r * .5), 7, 5, sq=(1.1, 1, .8), noise=.2, seed=i, ao=.3) for i, (x, y, r) in enumerate(((X + .52, -.42, .07), (X + .44, .52, .05), (-X - .50, .05, .06), (X + .50, -1.0, .045)))]
    pad(-.028, .028, -Y - .19, -Y - .06, H + .010, .04, .012, .008, 3, step=.1)
    # inside: straw floor, bedding, small chest
    loft('straw', [(1.3, -.03), (1.28, .02), (1.1, .035), (.001, .04)], n=4, ch=.1, bev=0, tint=.9, sm=60, sq=(1.0, 1.05), noise=(.02, .008, 2)); box(-1.0, -.32, -.75, 1.05, .03, .12, 'fabric_indigo', ch=.035, tint=1.8); box(-1.02, -.3, -.3, 1.06, .1, .17, 'fabric_kotatsu', ch=.035, tint=1.); box(-.88, -.44, -.72, -.5, .1, .2, 'straw', ch=.05, tint=1.2) if not S.lod else None
    box(.42, .95, .45, .95, .03, .4, WL, ch=.012, tint=.95); S.lod or [box(x, x + .04, .444, .956, .03, .405, 'metal_dark', ch=.003, tint=1.4) for x in (.5, .83)]; cbox(.42, .95, .45, .95, 0, .4)


# ------------------------------------------------------------------------------------------------ shrine things, bench
def jizo_a():
    """small stone monk with a red bib, hands joined, snow on his head"""
    T = 1.6; loft(MONO, [(.22, -.16), (.22, .07), (.2, .1), (.001, .1)], bev=.018, ch=.025, tint=1.35); pad(-.2, .2, -.2, .2, .095, .035, .008, .006, 5, step=.2); lathe(MONO, [(.13, .1), (.185, .125), (.195, .15), (.165, .185), (.14, .195)], n=18, sm=60, tint=1.5)
    if not S.lod: [ball(MONO, .05, (.168 * math.cos(i * TAU / 12), .168 * math.sin(i * TAU / 12), .155), 7, 5, sq=(1, 1, .75), tint=1.55) for i in range(12)]
    loft(MONO, [(.135, .19), (.142, .22), (.13, .36), (.132, .5), (.142, .585), (.125, .65), (.07, .69), (.05, .705)], n=18 if not S.lod else 8, ch=0, bev=0, sq=(1.08, .86), sm=70, tint=T)      # robe
    for s in (-1, 1): tube(MONO, [(s * .125, .0, .62), (s * .152, -.006, .57), (s * .166, -.024, .51), (s * .155, -.06, .462), (s * .12, -.1, .445), (s * .07, -.13, .458), (s * .015, -.143, .488)], [.036, .05, .056, .056, .053, .045, .034], n=10, tint=T)      # sleeves
    S.lod or [tube(MONO, [(s * .1, -.09, .4), (s * .115, -.08, .28), (s * .105, -.09, .2)], [.02, .03, .024], n=7, tint=T * .96) for s in (-1, 1)]
    with at((0, -.145, .5), rx=12): ball(MONO, .034, (0, 0, .015), 8, 6, sq=(.75, .7, 1.75), tint=T * 1.05)      # joined hands
    zc = .815; ball(MONO, .125, (0, -.008, zc), 18, 12, sq=(.94, .95, 1.06), tint=T * 1.03)
    if not S.lod:
        on = lambda x, z, d=.0: (x, -.008 - .125 * .95 * math.sqrt(max(1 - (x / (.125 * .94)) ** 2 - ((z - zc) / (.125 * 1.06)) ** 2, 0)) - d, z)
        for s in (-1, 1):
            tube(PLAIN, [on(s * (.022 + .036 * t), zc + .006 - .011 * math.sin(math.pi * t), .0) for t in np.linspace(0, 1, 6)], .0032, n=4, tint=.12); tube(MONO, [on(s * (.016 + .046 * t), zc + .036 + .009 * math.sin(math.pi * t), -.001) for t in np.linspace(0, 1, 5)], .0045, n=4, tint=T * .8); ball(MONO, .024, (s * .118, .0, zc - .012), 7, 6, sq=(.5, .7, 1.75), tint=T)
        ball(MONO, .014, on(0, zc - .014, -.003), 7, 5, sq=(.8, .9, 1.4), tint=T * 1.05); tube(PLAIN, [on(x, zc - .05 + .3 * abs(x) ** 1.2, .0) for x in (-.02, -.008, .008, .02)], .003, n=4, tint=.14); ball(MONO, .0075, on(0, zc + .06, 0), 6, 4, tint=T * 1.15)
    # bib: cloth lying on the chest, tied round the neck
    k = 3 if S.lod else 13; u = np.linspace(-1, 1, k); m = 3 if S.lod else 7; P = []
    for v in np.linspace(1, 0, m): w = .062 + .085 * v ** .7; z = .705 - .215 * v * (1 - .22 * np.abs(u) ** 2.5); x = u * w; y = -.085 - .078 * v ** .5 * (1 - (u * .7) ** 2) + .035 * np.abs(u) ** 2 * (1 - v) - .008 * np.sin(u * 9) * v; P.append(np.c_[x, y, z])
    grid('fabric_red', P, tint=1.35, sm=80, ao=.6); S.lod or tube(PLAIN, np.array(P[0]) + A(0, -.003, 0), .006, n=4, tint=(1.05, 1, .93)); lathe('fabric_red', [(.075, .688), (.082, .7), (.078, .716), (.06, .72)], n=16, sm=80, tint=1.3)
    cap((0, .0, zc), .125, (.94, .95, 1.06), .042, 58, .014, 7, tilt=.16); [disk(.034, .612, .03, .006, .006, 9 + s, n=10, o=(s * .125, .02)) for s in (-1, 1)] if not S.lod else None
    hexcol([(.2, -.16), (.2, .19)], n=8); hexcol([(.16, .19), (.14, .68)], n=8); hexcol([(.12, .68), (.12, .96)], n=6)


def offering_a():
    """saisen-bako: slatted offering box with iron corners and the house mark"""
    W, D, H = .62, .32, .82
    for s in (-1, 1): box(s * .46 - .07, s * .46 + .07, -D - .02, D + .02, -.15, .12, WD, ch=.014, tint=1.3)
    for i, (hw, hd) in enumerate(((W, D), (D, W), (W, D), (D, W))):
        with at((0, 0, 0), rz=90 * i):
            n = 1 if S.lod else 3; h = (H - .16) / n; [box(-hw, hw, -hd, -hd + .035, .1 + j * h + .003, .1 + (j + 1) * h - .003, WD, ch=.007, tint=1.55, var=.12) for j in range(n)]; box(-hw - .025, hw + .025, -hd - .03, -hd + .05, H - .08, H + .01, WD, ch=.014, tint=1.35); box(-hw - .015, hw + .015, -hd - .018, -hd + .03, .08, .16, WD, ch=.01, tint=1.35)
            if not S.lod:
                for x in (-hw, hw): s = 1 if x > 0 else -1; [box(min(x + s * .02, x - s * .1), max(x + s * .02, x - s * .1), -hd - .024, -hd, z - .05, z + .05, 'metal_dark', ch=.004, tint=1.6) for z in (.2,)]; [ball('metal_gold', .012, (x - s * q, -hd - .026, .2), 6, 4) for q in (.02, .07)]; box(min(x + s * .03, x - s * .09), max(x + s * .03, x - s * .09), -hd - .036, -hd - .02, H - .085, H + .014, 'metal_gold', ch=.003, tint=.9)
    crest(lambda u, v: (u * .17, -D - .004, .43 + v * .17), tint=(1.5, 1.1, .45), mat=PLAIN)
    flat(WD, -W + .03, W - .03, -D + .03, D - .03, H - .2, tint=.25); n = 4 if S.lod else 11
    for i in range(n): x = -W + .09 + (2 * W - .18) * i / (n - 1); beam((x, -D + .02, H - .012), (x, D - .02, H - .012), .042, .05, WD, up=(.0, 0, 1), ch=.012, tint=1.6, caps=(0, 0))
    for y0, y1, x0, x1, sd in ((-D - .02, -D + .05, -W, -.12, 1), (D - .05, D + .02, -W, W, 2), (-D - .02, -D + .05, .2, W, 3)): pad(x0, x1, y0, y1, H + .006, .04, .012, .008, sd, step=.16, uneven=.5)
    pad(W - .2, W - .0, -.2, .24, H + .008, .05, .01, .01, 8, step=.14, uneven=.4); cbox(-W - .03, W + .03, -D - .03, D + .03, -.15, H + .02)


def bench_a():
    """tea house bench: plank seat, red felt over two thirds, snow on the free end. Seat .45 high"""
    X, D, H = .88, .26, .43
    for i in range(2): y = -D + i * D; box(-X, X, y + .003, y + D - .003, H - .05, H, WL, ch=.012, tint=.95, var=.14)
    for s in (-1, 1):
        for y in (-.18, .18): beam((s * .72, y * 1.12, -.15), (s * .7, y, H - .04), .07, .07, WL, up=(0, -1, 0), ch=.012, tint=.85, caps=(0, 0))
        box(s * .71 - .03, s * .71 + .03, -.2, .2, .13, .2, WL, ch=.01, tint=.85)
    box(-.7, .7, -.025, .025, .135, .195, WL, ch=.01, tint=.85)
    # felt: one sheet over the seat, hanging a little on both long sides
    x0, x1 = -.8, .36; sec = [(-D - .012, .27), (-D - .014, .36), (-D - .012, H - .008), (-D + .012, H + .009), (-.1, H + .01), (.1, H + .01), (D - .012, H + .009), (D + .012, H - .008), (D + .014, .36), (D + .012, .27)] if not S.lod else [(-D - .012, .28), (-D - .012, H + .009), (D + .012, H + .009), (D + .012, .28)]; k = 2 if S.lod else 14; x = np.linspace(x0, x1, k); L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(sec), axis=0).T))]
    P = np.array([[(u, y + (np.sign(y) * .012 * math.sin(u * 17 + (y > 0)) if z < H - .02 else 0), z + (.012 * math.sin(u * 5) if z < .3 else 0)) for u in x] for y, z in sec]); grid('fabric_red', P, np.stack(np.meshgrid(x, L), -1), tint=1.3, sm=70, ao=.8); S.lod or [grid('fabric_red', [[(e + d, y, z + .0015) for d in ((-.012, .012))] for y, z in sec], tint=.7, sm=70) for e in (x0 + .012, x1 - .012)]
    if not S.lod:       # a tray somebody left: iron pot, two cups, one tipped over
        with at((-.02, .06, H + .011), rz=-9):
            box(-.17, .17, -.11, .11, 0, .008, PLAIN, ch=.002, tint=(.05, .012, .010)); [box(-.17, .17, s * .108 - .004, s * .108 + .004, .004, .02, PLAIN, ch=.002, tint=(.09, .02, .015)) for s in (-1, 1)]; [box(s * .168 - .004, s * .168 + .004, -.11, .11, .004, .02, PLAIN, ch=.002, tint=(.09, .02, .015)) for s in (-1, 1)]
            pot_ = [(.03, .009), (.058, .02), (.066, .045), (.05, .075), (.028, .084), (.026, .09), (.008, .094), (.009, .106), (.001, .109)]; lathe('metal_dark', pot_, (.06, .015, 0), n=14, sm=60, tint=1.7); tube('metal_dark', [(.115, .015, .05), (.145, .015, .065), (.155, .015, .085)], [.012, .009, .006], n=6, tint=1.7); tube(WL, [(.06 + .05 * math.cos(q), .015, .08 + .062 * math.sin(q)) for q in np.linspace(.15, math.pi - .15, 9)], .005, n=5, tint=.8)
            cup = [(.016, .009), (.024, .018), (.028, .05), (.025, .05), (.021, .025), (.001, .022)]; lathe(PLAIN, cup, (-.07, -.045, 0), n=12, sm=50, tint=(.42, .56, .46)); lathe(PLAIN, [(.0235, .04), (.001, .041)], (-.07, -.045, 0), n=10, tint=(.2, .26, .05))
            with at((-.11, .05, .036), rz=35, ry=94): lathe(PLAIN, [(r, z - .02) for r, z in cup], n=12, sm=50, tint=(.42, .56, .46))
    pad(.42, X - .01, -D + .02, D - .01, H - .003, .075, .012, .006, 4, step=.14, uneven=.35); cbox(-X, X, -D - .01, D + .01, -.15, H + .02); anchor('anchor_sit_1', (-.2, -.25, 0))
