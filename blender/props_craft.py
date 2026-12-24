"""Props, part 5: trades and arms: palanquin, millstone, loom, forge, drum, armour stand, weapon rack, food cart, tobacco and cloth shop displays. Fronts look to -y, z up, metres."""
import math
import numpy as np
from props_kit import *
from props_stone import knot, WHITE, RED

MONO = 'stone_mono'; WD = 'wood_dark'; WL = 'wood_light'; WR = 'wood_red'; TAU = 2 * math.pi; IRON = 'metal_dark'; GOLD = 'metal_gold'; STEEL = 'metal_dark'; GLAZE = 'ceramic_glaze'
LACQ = (.055, .012, .010); BLK = (.022, .02, .022); PAPER = (1.0, .92, .76)


def lacquer(x0, x1, y0, y1, z0, z1, t=LACQ, ch=.008): box(x0, x1, y0, y1, z0, z1, PLAIN, ch=ch, tint=t, segs=1)
def panel(f, mat, n=2, m=2, tint=1., **k): grid(mat, np.array([[f(u, v) for u in np.linspace(-1, 1, n)] for v in np.linspace(-1, 1, m)]), sm=70, tint=tint, **k)


def katana(o, d, L=.95, col=(.05, .012, .012), wrap=(.03, .05, .12), bend=.045):
    """sword in its scabbard from the hilt end o along d; curved, corded hilt, gold guard"""
    o, d = A(*o), unit(A(*d)); up = unit(np.cross(d, A(0, 1, 0))); up = up if up[2] > 0 else -up; t = np.linspace(0, 1, 4 if S.lod else 14); P = o + d * (t * L)[:, None] - up * (bend * 4 * t * (1 - t))[:, None]; k = 1 if S.lod else 3; h = t < .28
    a, b = P[:5 if not S.lod else 2], P[4 if not S.lod else 1:]; oval = [(.0095 * math.cos(q), .017 * math.sin(q)) for q in np.arange(5 if S.lod else 8) * TAU / (5 if S.lod else 8)]; sweep(PLAIN, a, oval, tint=wrap, sm=60); sweep(PLAIN, b, oval, tint=col, sm=60)
    if S.lod: return
    lathe_at(GOLD, b[0], d, [(.001, -.004), (.036, -.004), (.038, 0), (.036, .004), (.001, .004)], 14); lathe_at(GOLD, P[0] - d * .002, d, [(.001, -.004), (.013, -.003), (.014, .012)], 10); lathe_at(GOLD, P[-1] + d * .001, d, [(.012, -.03), (.0125, .002), (.001, .004)], 10)
    for i in range(6): q = a[0] + (a[-1] - a[0]) * (i + .7) / 7; n = np.cross(d, up); [add(PLAIN, [q + n * e * .0105 - up * .008, q + n * e * .0108 + d * .007, q + n * e * .0105 + up * .008, q + n * e * .0108 - d * .007], [(0, 1, 2), (0, 2, 3)] if e < 0 else [(0, 2, 1), (0, 3, 2)], sm=0, tint=(.8, .76, .66), ao=.4) for e in (-1, 1)]
    [tube(PLAIN, [b[2 + 0] + d * .03 * k0 + (np.cross(d, up) * math.cos(q) * .0125 + up * math.sin(q) * .02) for q in np.linspace(0, TAU, 9)], .0028, n=3, tint=wrap, caps=False) for k0 in (-.5, 0, .5, 1)]


def lathe_at(mat, o, d, prof, n=12, tint=1., sm=40):
    d = unit(A(*d)); u = unit(np.cross(d, A(0, 0, 1) if abs(d[2]) < .9 else A(1, 0, 0))); v = np.cross(d, u); a = np.arange(n) / n * TAU
    grid(mat, np.array([A(*o) + d * z + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) for r, z in prof]), wrap=True, sm=sm, tint=tint)


def nest(X, Y, seed=0):
    """snow pressed by a heavy thing of half size X, Y that stands on it: dark, shaded hollow, soft rim pushed up around it"""
    n = 12 if S.lod else 44; a = np.arange(n) / n * TAU; c, s = np.cos(a), np.sin(a); e = .28; ux, uy = np.sign(c) * np.abs(c) ** e, np.sign(s) * np.abs(s) ** e; w = wob(c * 2.2 + seed, s * 2.2, seed); w2 = wob(c * 5 + seed, s * 5, seed + 3)
    R = [(-.30, .012, .26, 0), (-.12, .012, .28, 0), (-.02, .014, .38, .2), (.03, .040, .72, .5), (.07, .072, 1.08, 1), (.12, .066, 1.2, 1.3), (.17, .022, 1.24, 1.5), (.22, -.05, 1.24, 1.5)] if not S.lod else [(-.2, .012, .28, 0), (0, .016, .42, 0), (.08, .055, 1.15, .6), (.2, -.04, 1.24, 0)]      # paler outside: sunk snow shades itself, the ground does not
    P = np.array([np.c_[ux * (X + d + k * .05 * w), uy * (Y + d + k * .05 * w), z + k * (.030 * w + .016 * w2)] for d, z, t, k in R]); T = np.array([np.outer(np.ones(n), A(t, t * (1 + .06 * (1 - t)), t * (1 + .16 * (1 - t)))) for d, z, t, k in R])
    grid('snow_cap', P, wrap=True, flip=True, sm=80, tint=T, ao=.25); c0 = P[0]; add('snow_cap', np.r_[[A(0, 0, .012)], c0], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], sm=80, tint=T[0][0], ao=.25)


# ------------------------------------------------------------------------------------------------ travel
def palanquin_a():
    """norimono: lacquered litter with gold fittings and reed blinds, hung from its carrying pole; pole runs along y"""
    X, Y, z0, z1 = .40, .60, .16, 1.02
    # glazed lacquer near the ground: the engine whitens the foot of wood and plaster, the feet would vanish in the snow. They stand 8 cm deep in a pressed, shaded nest
    for y in (-.42, .42): beam((-X - .05, y, .04), (X + .05, y, .04), .09, .24, GLAZE, ch=.016, tint=(.05, .017, .014), caps=(1, 1))
    for s in (-1, 1): beam((s * (X - .04), -Y + .02, .075), (s * (X - .04), Y - .02, .075), .06, .07, GLAZE, ch=.012, tint=(.05, .017, .014), caps=(1, 1))
    box(-X - .03, X + .03, -Y - .03, Y + .03, z0 - .02, z0 + .05, GLAZE, ch=.008, tint=(.06, .018, .015), segs=1)
    nest(X + .06, Y - .06, 3)
    for s in (-1, 1):
        for e in (-1, 1): beam((s * X, e * Y, z0), (s * X, e * Y, z1), .05, .05, PLAIN, up=(0, -1, 0), ch=.007, tint=LACQ); S.lod or [box(s * X - .03, s * X + .03, e * Y - .03, e * Y + .03, z, z + .06, GOLD, ch=.006, tint=.95) for z in (z0 + .06, z1 - .07)]
        # long sides: lower gold-flecked panel, blind above with a red border
        lacquer(s * X - .012, s * X + .012, -Y, Y, z0 + .05, .52); [lacquer(s * X - .022, s * X + .022, -Y, Y, z - .022, z + .022) for z in (.53, z1 - .02)]
        if not S.lod:
            [box(s * (X + .011) - .003, s * (X + .011) + .003, a, b, .24, .5, WL, ch=.002, tint=.35) for a, b in ((-.55, -.02), (.02, .55))]
            with at((s * (X + .016), 0, 0), rz=90 * s): [crest(lambda u, v, c=c: (c + u * .09, 0, .37 + v * .09), tint=(1.0, .62, .14)) for c in (-.28, .28)]
            z = np.linspace(.56, .99, 33)
            with at((s * (X - .002), 0, 0), rz=90 * s): grid(PLAIN, np.array([[(x, -.004 - .004 * (i % 2), q) for x in np.linspace(-.52, .52, 2)] for i, q in enumerate(z)]), sm=0, tint=np.multiply(CANEG, .8), ao=.6); [box(a - .022, a + .022, -.016, -.009, .55, 1.0, 'fabric_red', ch=.002, tint=1.) for a in (-.52, -.17, .17, .52)]; tube('fabric_red', [(0, -.02, .56), (.004, -.026, .48), (0, -.02, .42)], [.006, .011, .014], n=6, tint=1.2)
        else:
            with at((s * (X - .002), 0, 0), rz=90 * s): panel(lambda u, v: (u * .56, -.005, .77 + v * .23), PLAIN, tint=np.multiply(CANEG, .6))
    for e in (-1, 1): lacquer(-X, X, e * Y - .012, e * Y + .012, z0 + .05, z1); [lacquer(-X, X, e * Y - .02, e * Y + .02, z - .02, z + .02) for z in (.53, z1 - .02)]; S.lod or [box(-.3, .3, e * (Y + .012) - .003, e * (Y + .012) + .003, a, b, WL, ch=.002, tint=.35) for a, b in ((.24, .48), (.6, .94))]
    with at((0, -Y - .017, 0)): S.lod or crest(lambda u, v: (u * .12, 0, .77 + v * .12), tint=(1.0, .62, .14))
    # curved roof
    t = np.linspace(-1, 1, 5 if S.lod else 13); prof = [(X * 1.24 * a, 1.03 + .2 * (1 - abs(a) ** 2.2) - .015 * abs(a) ** 6) for a in t]
    for e in (-1, 1): extrude(PLAIN, [(-X, .98), (X, .98)] + [(y, z - .01) for y, z in prof[::-1] if abs(y) < X + .01], e * Y - .01, e * Y + .01, tint=LACQ)
    with at((0, 0, 0), rz=90): gable(-Y - .09, Y + .09, prof, .035, PLAIN, tint=LACQ); S.lod or [sweep(GOLD, [(e * (Y + .09), y, z - .015) for y, z in prof], [(-.006, -.026), (.006, -.026), (.006, .022), (-.006, .022)], sm=30, tint=.9) for e in (-1, 1)]; snow(-Y - .02, Y + .04, prof[1:-1], .085, .025, .02, 5, step=.12, uneven=.35)
    zp = 1.29; beam((0, -1.68, zp), (0, 1.68, zp), .085, .1, WD, ch=.018, tint=1.2, segs=3); [lathe_at(GOLD, (0, e * 1.66, zp), (0, e, 0), [(.066, -.05), (.068, .02), (.05, .035), (.001, .035)], 12) for e in (-1, 1)]
    for y in (-.45, .45): box(-.055, .055, y - .03, y + .03, 1.2, 1.36, GOLD, ch=.008, tint=.8)
    with at((0, 0, 0), rz=90): snow(-1.5, -.5, [(-.03, zp + .053), (.03, zp + .053)], .045, .008, .01, 2, step=.12, uneven=.5); snow(.55, 1.5, [(-.03, zp + .053), (.03, zp + .053)], .045, .008, .01, 3, step=.12, uneven=.5)
    cbox(-X - .04, X + .04, -Y - .04, Y + .04, 0, 1.06); cbox(-.45, .45, -Y - .09, Y + .09, 1.06, 1.24); cbox(-.05, .05, -1.68, 1.68, 1.24, 1.35)


# ------------------------------------------------------------------------------------------------ work
def millstone_a():
    """quern for soba: two grooved stones in a wooden tray on a stump, crank, basket of grain, spilled flour"""
    S.tess, S.moss, S.damp = .075, -.5, .1; loft('bark_a', [(.31, -.12), (.285, .02), (.27, .3)], n=14, ch=0, bev=0, tint=1.1); lathe(WL, [(.271, .3), (.001, .3)], n=14, tint=.9)
    lathe(WL, [(.001, .31), (.37, .31), (.385, .325), (.385, .385), (.365, .385), (.36, .335), (.001, .335)], n=12 if S.lod else 28, sm=30, tint=1.1); S.lod or lathe(IRON, [(.387, .345), (.39, .345), (.39, .362), (.387, .362)], n=28, sm=30, tint=1.5)
    lathe(PLAIN, [(.35, .337), (.27, .35), (.24, .37), (.001, .37)], n=10 if S.lod else 26, sm=80, tint=(.95, .88, .74), mod=None)
    loft(MONO, [(.235, .335), (.235, .45), (.225, .458), (.001, .458)], n=8 if S.lod else 18, ch=0, bev=.006, tint=1.25); loft(MONO, [(.225, .466), (.235, .474), (.235, .585), (.215, .61), (.19, .61), (.17, .585), (.001, .58)], n=8 if S.lod else 18, ch=0, bev=.006, tint=1.4)
    if not S.lod:
        for i in range(20): a = i * TAU / 20; c, s = math.cos(a), math.sin(a); box_ = [(c * .236, s * .236, .478), (c * .238, s * .238, .52), (c * .236, s * .236, .56)]; tube(PLAIN, box_, .005, n=3, tint=(.06, .065, .07))
        g = rnd('mi'); [ball(PLAIN, .0075, (.13 * math.sqrt(g.random()) * math.cos(a), .13 * math.sqrt(g.random()) * math.sin(a), .588), 5, 3, tint=(.22, .13, .07)) for a in g.random(46) * TAU]
    ball(PLAIN, .13, (0, 0, .578), 10, 4, sq=(1, 1, .22), tint=(.2, .12, .065)); beam((.14, .05, .6), (.40, .15, .6), .045, .045, WL, ch=.01, tint=.95); rod((.375, .14, .6), (.375, .14, .76), .0165, WL, n=8, tint=1.3); S.lod or [ball(WL, .026, (.375, .14, .765), 8, 5, tint=1.2), hoop('straw', .25, .55, .011, 24, tint=.7)]
    with at((-.36, -.30, 0)): lathe('straw', [(.001, .01), (.1, 0), (.135, .05), (.15, .14), (.14, .145), (.12, .06), (.001, .05)], n=8 if S.lod else 18, sm=50, tint=.95); lathe(PLAIN, [(.133, .115), (.08, .135), (.001, .145)], n=12, sm=80, tint=(.2, .12, .065)); S.lod or [hoop('straw', r, z, .012, 20, tint=.75) for r, z in ((.145, .14), (.126, .04), (.142, .09))]
    if not S.lod:       # hand brush on the tray
        with at((-.29, -.05, .345), rz=70): rod((-.05, 0, .01), (.06, 0, .02), .011, WL, n=7, tint=1.1); [tube('straw', [(.05, y * .4, .02), (.115, y, .006)], [.004, .002], n=3, tint=1.3) for y in np.linspace(-.03, .03, 9)]
    hexcol([(.31, -.12), (.28, .3), (.385, .32), (.385, .39)], n=8); hexcol([(.235, .39), (.235, .62)], n=8)


def loom_a():
    """floor loom with a half-woven indigo cloth, heddles, treadles, shuttle; weaver sits at the front (-y)"""
    X = .62
    for s in (-1, 1):
        beam((s * X, -.82, .06), (s * X, .82, .06), .08, .1, WD, ch=.012, tint=1.5)
        for y, h in ((-.62, .8), (.05, 1.5), (.7, .95)): beam((s * X, y, .1), (s * X, y, h), .065, .065, WD, up=(0, -1, 0), ch=.01, tint=1.6)
        beam((s * X, -.7, .7), (s * X, .78, .78), .05, .07, WD, ch=.01, tint=1.55); beam((s * X, .02, 1.46), (s * X, .72, .92), .04, .05, WD, ch=.008, tint=1.5)
        if not S.lod: [stud((s * (X + .034), y, z), .014, d=(s, 0, 0), mat=WL) for y, z in ((-.62, .7), (.05, .74), (.7, .76), (.05, 1.4))]
    for y, z in ((-.7, .3), (.7, .3), (.05, 1.47), (.5, 1.1)): beam((-X - .06, y, z), (X + .06, y, z), .055, .06, WD, ch=.01, tint=1.5)
    loft_ = lambda y, z, r, m, t, a=.5: tube(m, [(-a, y, z), (a, y, z)], r, n=6 if S.lod else 14, tint=t); [tube(WL, [(-X - .02, y, z), (X + .02, y, z)], .03, n=6 if S.lod else 10, tint=1.05) for y, z in ((-.6, .74), (.68, .82))]; loft_(-.6, .74, .05, 'fabric_indigo', 1.5, .4); loft_(.68, .82, .055, PLAIN, (.7, .66, .56), .42)
    # cloth woven so far, with white hail pattern, then the warp in two sheets
    C = lambda u, v: (u * .4, -.6 + .42 * (v + 1) / 2, .79 + .015 * (v + 1) / 2 + .002); panel(C, 'fabric_indigo', 3, 3, tint=1.7)
    if not S.lod:
        for i in range(9):
            for j in range(4): u, v = -.85 + i * .2125, -.75 + j * .5; k = .022; q = A(*C(u, v)) + Z * .0015; add(PLAIN, [q + A(-k, 0, 0), q + A(0, -k, 0), q + A(k, 0, 0), q + A(0, k, 0)], [(0, 1, 2), (0, 2, 3)], sm=80, tint=(.85, .85, .8), ao=0)
    beat, back = A(0, -.18, .81), A(0, .68, .875)
    for sgn in (-1, 1):
        mid = A(0, .14, .82 + sgn * .035)
        if S.lod:
            sgn > 0 and grid(PLAIN, np.array([[p + X_ * A(1, 0, 0) for X_ in (-.4, .4)] for p in (beat, mid, back)]), tint=(.62, .58, .48)); continue
        for x in np.linspace(-.39, .39, 30) + sgn * .0065: P = np.array([beat, mid, back]) + A(x, 0, 0); q = A(.0017, 0, 0); grid(PLAIN, np.array([P - q, P + q]), sm=80, tint=(.85, .8, .68), ao=.5)
    # reed beater, heddle frames, cords up to the top beam
    beam((-.5, -.2, .75), (.5, -.2, .75), .03, .05, WL, ch=.006, tint=1.2); beam((-.5, -.2, .9), (.5, -.2, .9), .03, .05, WL, ch=.006, tint=1.2); [beam((s * .48, -.2, .72), (s * .48, .0, 1.46), .03, .035, WL, ch=.005, tint=1.1) for s in (-1, 1)]; S.lod or [box(x - .0012, x + .0012, -.205, -.195, .77, .885, WL, ch=0, tint=1.3, sides='tb') for x in np.linspace(-.44, .44, 36)]
    for i, y in enumerate((.08, .16)):
        dz = .035 * (-1) ** i; [tube(WL, [(-.46, y, z + dz), (.46, y, z + dz)], .011, n=6, tint=1.2) for z in (.68, .98)]; [tube('straw', [(s * .3, y, .98 + dz), (s * .3, y + .02 - .08 * i, 1.45)], .005, n=3, tint=.9, caps=False) for s in (-1, 1)]; [tube('straw', [(s * .1, y, .68 + dz), (.12 * (-1) ** i, -.05, .12)], .005, n=3, tint=.9, caps=False) for s in (-1, 1)]
        S.lod or [grid(PLAIN, np.array([[(x + q, y, z + dz) for z in (.68, .98)] for q in (-.0012, .0012)]), sm=80, tint=(.8, .76, .66), ao=.4) for x in np.linspace(-.4, .4, 26)]
        beam((.12 * (-1) ** i, -.5, .13), (.12 * (-1) ** i, .3, .1), .09, .025, WL, ch=.006, tint=.9)
    box(-.56, .56, -.88, -.62, .44, .48, WL, ch=.009, tint=1.1); [beam((s * .5, -.75, .06), (s * .5, -.75, .44), .05, .2, WL, up=(0, -1, 0), ch=.008, tint=.9) for s in (-1, 1)]
    if not S.lod:       # shuttle on the cloth, basket of thread balls
        surf(WL, lambda p: smax(.004, ell(p, (.12, -.36, .815), (.13, .022, .016)), -ell(p, (.12, -.36, .83), (.055, .012, .014))), (-.02, -.39, .795), (.26, -.33, .835), .012, tint=1.4)
        with at((.40, .36, .01)): lathe('straw', [(.001, .01), (.13, 0), (.17, .12), (.16, .125), (.12, .02), (.001, .02)], n=16, sm=50, tint=.9); [hoop('straw', r, z, .011, 18, tint=.7) for r, z in ((.165, .12), (.147, .06))]; [ball(PLAIN, .062, (x, y, .1), 10, 6, tint=t, noise=.02) for x, y, t in ((-.06, -.04, (.06, .1, .3)), (.07, -.05, (.8, .75, .62)), (.0, .07, (.5, .05, .04)))]
    cbox(-X - .07, X + .07, -.88, .82, -.02, .95); cbox(-X - .07, X + .07, -.0, .12, .95, 1.52)


def forge_a():
    """smith's corner: clay hearth with glowing coals, box bellows, anvil on a stump, hammers, tongs, quench trough, bars"""
    S.moss, S.damp = -.5, .15
    with at((-.55, .28, 0)):     # hearth
        surf(MONO, lambda p: smax(.03, rbox(p, (0, 0, .28), (.52, .38, .40), .06) + .02 * (n3(p, 4, 2) - .5), -rbox(p, (0, -.04, .74), (.34, .24, .17), .05)), (-.56, -.42, -.12), (.56, .42, .72), .075, tint=A(1.5, 1.1, .8), lodk=2.6)
        g = rnd('fo'); lathe('glow_fire', [(.27, .585), (.16, .625), (.001, .64)], (0, -.04, 0), n=12, sm=0, tint=(.42, .22, .16), ao=0); S.lod or [ball(PLAIN, .035 + .02 * g.random(), (.27 * q * math.cos(a), -.04 + .2 * q * math.sin(a), .62 + .02 * (1 - q)), 6, 4, noise=.25, seed=i, tint=np.multiply((.035, .03, .03), 1 + g.random())) for i, (q, a) in enumerate(zip(np.sqrt(g.random(34)), g.random(34) * TAU))]; S.lod or [ball('glow_fire', .026, (.2 * q * math.cos(a), -.04 + .15 * q * math.sin(a), .645), 6, 4, noise=.25, seed=i, tint=(.95, .5, .35), ao=0) for i, (q, a) in enumerate(zip(np.sqrt(g.random(9)), g.random(9) * TAU))]
        rod((.12, -.55, .72), (-.02, -.05, .64), .012, IRON, n=6, tint=2.0); S.lod or rod((-.005, -.10, .648), (-.02, -.04, .638), .0135, 'glow_fire', n=6, tint=(1., .55, .35)); anchor('anchor_fire', (0, -.04, .66), radius=6, power=1.)
        for i, (x, l) in enumerate(((-.43, .38), (.42, .26))): S.lod or box(x - .05, x + .05, -.36, -.36 + l, .685, .70, IRON, ch=.003, tint=1.6)
    with at((-.55, .50, 0)): box(.62, 1.42, -.17, .17, .1, .52, WL, ch=.01, tint=.8, var=.15) if S.lod else ([box(.62, 1.42, -.17, .17, .1 + i * .14 + .002, .1 + (i + 1) * .14 - .002, WL, ch=.006, tint=.85, var=.25) for i in range(3)], [box(q - .025, q + .025, -.18, .18, .09, .53, IRON, ch=.004, tint=1.5) for q in (.68, 1.36)]); beam((1.42, 0, .32), (1.68, 0, .32), .028, .028, WL, ch=.006, tint=1.3); beam((1.68, 0, .22), (1.68, 0, .42), .035, .035, WL, up=(0, -1, 0), ch=.008, tint=1.3); rod((.5, 0, .22), (.63, 0, .22), .035, WL, n=8, tint=.6); [box(q - .05, q + .05, -.15, .15, 0, .1, WL, ch=.008, tint=.6) for q in (.74, 1.3)]
    with at((.42, -.32, 0)):    # anvil
        loft('bark_a', [(.25, -.1), (.235, .05), (.22, .44)], n=12, ch=0, bev=0, tint=1.0); lathe(WL, [(.221, .44), (.001, .44)], n=12, tint=.7); S.lod or [lathe(IRON, [(.232 - .02 * k, z), (.239 - .02 * k, z), (.239 - .02 * k, z + .035), (.232 - .02 * k, z + .035)], n=20, sm=30, tint=1.6) for k, z in ((0, .1), (.5, .36))]
        extrude(IRON, [(-.17, .44), (.15, .44), (.12, .50), (.10, .56), (.14, .60), (.32, .635), (.33, .655), (.32, .665), (-.19, .67), (-.19, .60), (-.13, .57), (-.12, .50)], -.065, .065, tint=1.9, sm=20); box(-.188, .2, -.062, .062, .669, .673, STEEL, ch=0, tint=4.5); box(-.05, .17, -.012, .012, .672, .688, 'glow_fire', ch=.003, tint=(.95, .4, .25), ao=0)
        with at((-.05, .02, .672), rz=24): beam((-.06, -.035, .03), (.06, -.035, .03), .05, .055, IRON, ch=.008, tint=2.2); rod((0, -.03, .035), (.02, .38, .045), .0125, WL, n=8, tint=1.2, r1=.015)
        if not S.lod:           # tongs gripping the blade
            for s in (-1, 1): tube(IRON, curve([(.15, s * .014, .68), (.21, s * .02, .685), (.26, -s * .01, .69), (.36, -s * .02, .67), (.52, -s * .035, .6)], 5), .0072, n=5, tint=2.)
            ball(IRON, .013, (.245, 0, .696), 7, 5, tint=2.4); r = rnd('sc'); [ball(IRON, .006, (.35 * (r.random() - .5) + .1, -.3 * r.random() - .1, .004), 4, 3, tint=1.3) for _ in range(14)]
    # quench trough, leaning bars and tools
    with at((1.0, .02, 0), rz=8):
        [box(-.13, .13, e * .36 - .016, e * .36 + .016, 0, .3, WL, ch=.007, tint=.8) for e in (-1, 1)]; [box(s * .13 - .016, s * .13 + .016, -.4, .4, 0, .29, WL, ch=.007, tint=.9) for s in (-1, 1)]; box(-.12, .12, -.35, .35, .22, .235, PLAIN, ch=0, tint=(.03, .055, .07)); S.lod or [box(-.155, .155, y - .018, y + .018, z, z + .012, IRON, ch=.002, tint=1.5) for y in (-.25, .25) for z in (.0,)]
        rod((.05, -.2, .1), (-.09, -.3, .62), .009, IRON, n=6, tint=2.)
    for i, (x, l) in enumerate(((-1.14, .95), (-1.18, 1.1), (-1.10, .8))): rod((x, -.12 + .1 * i, 0), (x + .03, .36 + .02 * i, l), .011, IRON, n=6, tint=1.8 + .3 * i)
    with at((-.2, -.42, 0), rz=-20): lathe('straw', [(.001, .01), (.17, 0), (.22, .17), (.205, .175), (.16, .03), (.001, .03)], n=8 if S.lod else 18, sm=50, tint=.8); g = rnd('ch'); S.lod or [hoop('straw', r, z, .014, 20, tint=.65) for r, z in ((.213, .17), (.19, .08))]; ball(PLAIN, .18, (0, 0, .13), 8, 4, sq=(1, 1, .35), tint=BLK); S.lod or [ball(PLAIN, .035 + .02 * g.random(), (.13 * math.cos(a), .13 * math.sin(a) * q, .175), 6, 4, noise=.28, seed=i, tint=np.multiply(BLK, 1.5)) for i, (a, q) in enumerate(zip(g.random(14) * TAU, g.random(14)))]
    cbox(-1.09, -.01, -.12, .68, -.1, .72); cbox(.05, .9, .32, .68, 0, .54); hexcol([(.25, -.1), (.22, .67)], n=6, o=(.42, -.32, 0)); cbox(.84, 1.17, -.38, .42, 0, .3)


# ------------------------------------------------------------------------------------------------ shrine and arms
def drum_a():
    """nagado taiko on a crossed stand, brass tacks, painted heads, two sticks; heads look to -y and +y"""
    c = A(0, 0, .96); R, r, L = .43, .355, .43; n = 14 if S.lod else 30; t = np.linspace(-1, 1, 5 if S.lod else 11)
    with at(c, rx=90): lathe(WL, [(r + (R - r) * (1 - q * q), q * L) for q in t], n=n, sm=60, tint=A(.75, .38, .25), uvk=1.); [lathe(PLAIN, [(r + .012, e * (L - .05)), (r + .008, e * (L + .002)), (r - .02, e * (L + .012)), (.001, e * (L + .008))][::e], n=n, sm=50, tint=np.array([.55, .8, 1., 1.])[::e][:, None] * A(.92, .82, .62)) for e in (-1, 1)]
    if not S.lod:
        for e in (-1, 1):
            for z, k in ((L - .03, .016), (L - .062, .02)): [ball(GOLD, .0085, c + A(math.cos(a) * (r + k), e * z, math.sin(a) * (r + k)), 5, 3) for a in np.arange(34) * TAU / 34]
            for i in range(3):      # three commas turning
                a = i * TAU / 3; q = np.linspace(0, 1, 11); rad = .055 + .125 * q ** .8; th = a + 2.4 * q; w = .045 * (1 - q) ** .7 + .001; P = np.stack([rad * np.cos(th), rad * np.sin(th)], 1); nn = np.stack([-np.gradient(P[:, 1]), np.gradient(P[:, 0])], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; f = lambda s: [c + A(p[0] * -e, e * (L + .0135), p[1]) for p in P + nn * (w * s)[:, None]]; grid(PLAIN, [f(-1), f(1)], sm=80, tint=(.05, .045, .04), ao=.2)
            tube(PLAIN, [c + A(.225 * math.cos(a), e * (L + .012), .225 * math.sin(a)) for a in np.linspace(0, TAU, 31)], .005, n=4, tint=(.05, .045, .04), caps=False)
        for s in (-1, 1): lathe_at(GOLD, c + A(s * R, 0, 0), (s, 0, 0), [(.05, -.012), (.05, .004), (.02, .012), (.001, .013)], 14); tube(IRON, [c + A(s * (R + .02), .038 * math.cos(q), -.03 + .038 * math.sin(q)) for q in np.linspace(0, TAU, 13)], .0065, n=5, tint=1.8, caps=False)
    for y in (-.28, .28):
        for s in (-1, 1): beam((s * .52, y, .03), (-s * .36, y + s * .035, .80), .065, .075, WR, ch=.011, tint=.95); S.lod or box(s * .52 - .05, s * .52 + .05, y - .045, y + .045, -.02, .05, WR, ch=.01, tint=.7)
        S.lod or stud((.03, y - .075, .44), .02, mat=GOLD)
    for x, z in ((-.38, .2), (.38, .2)): beam((x, -.38, z), (x, .38, z), .05, .055, WR, ch=.009, tint=1.); S.lod or [ball(GOLD, .024, (x, e * .385, z), 8, 5, sq=(1, .5, 1)) for e in (-1, 1)]
    for q in (0, 1): rod((-.40 + .05 * q, -.42, .245 + .012 * q), (-.36 + .03 * q, .06, .245), .0135, WL, n=8, tint=1.6, r1=.0115)
    cbox(-.55, .55, -.42, .42, 0, .55); cprism([(-.3, -.44, .55), (.3, -.44, .55), (.3, .44, .55), (-.3, .44, .55)], [(-.43, -.44, .96), (.43, -.44, .96), (.43, .44, .96), (-.43, .44, .96)]); cprism([(-.43, -.44, .96), (.43, -.44, .96), (.43, .44, .96), (-.43, .44, .96)], [(-.2, -.44, 1.38), (.2, -.44, 1.38), (.2, .44, 1.38), (-.2, .44, 1.38)])


def lames(f, rows, n, tint, lace, th=.012):
    """rows of laced plates on surface f(u, row, v): u -1..1 across, v 0 top..1 bottom of the row"""
    u = np.linspace(-1, 1, n)
    for i in range(rows):
        grid(PLAIN, np.array([[f(a, i, v, d) for a in u] for v, d in ((1.0, 0), (1.0, th), (.55, th + .003), (0, .002))]), sm=35, tint=tint, ao=.8)
        if S.lod: continue
        for a in np.linspace(-.94, .94, max(3, n + 1)): P = [A(*f(a, i, v, th + .005)) for v in (.12, .82)]; w = (A(*f(a + .03, i, .5, 0)) - A(*f(a - .03, i, .5, 0))) * .55; add(PLAIN, [P[0] - w, P[0] + w, P[1] + w, P[1] - w], [(0, 2, 1), (0, 3, 2)], sm=0, tint=lace, ao=.5)


def armour_a():
    """o-yoroi on its chest: laced lamellar body, sleeves, skirts, horned helmet with neck guard, war mask"""
    S.damp = .05; lac = (.42, .03, .025); pl = (.03, .028, .032); box(-.29, .29, -.24, .24, 0, .36, PLAIN, ch=.012, tint=LACQ)
    if not S.lod:
        [box(x - .012, x + .012, -.248, .248, 0, .362, GOLD, ch=.003, tint=.85) for x in (-.2, .2)]; crest(lambda u, v: (u * .1, -.2425, .17 + v * .1), tint=(1.0, .62, .14)); [box(a, b, -.246, -.236, z, z + .02, GOLD, ch=.002, tint=.85) for a, b in ((-.285, -.21), (.21, .285)) for z in (.02, .3)]
    rod((0, .04, .36), (0, .04, 1.3), .022, WL, n=8, tint=1.); beam((-.26, .04, 1.17), (.26, .04, 1.17), .035, .045, WL, ch=.008, tint=1.)
    n = 7 if S.lod else 15; ZT = 1.12; wb = lambda z: .165 + .045 * smooth(.75, 1.1, z)
    def body(a, i, v, d): z = ZT - .062 * (i + v); w = wb(z) + d; q = a * math.pi * .98 - math.pi / 2; return (w * math.cos(q), .04 + (w * .74) * math.sin(q), z)
    lames(body, 6, n, pl, lac)
    # leather breast plate, waist sash
    q = np.linspace(-.52, .52, 3 if S.lod else 9); grid(PLAIN, np.array([[A(*body(a, 0, v, .02 + .006 * math.cos(a * 3))) for a in q] for v in (3.0, 1.6, -.1)]), sm=70, tint=(.24, .025, .02)); S.lod or crest(lambda u, v: A(*body(u * .125, 1.45 - v * 1.35, 0, .031)), tint=(1.0, .62, .14))
    tube(PLAIN, [((.177 + .012) * math.cos(a), .04 + .142 * math.sin(a), .745 + .008 * math.sin(3 * a)) for a in np.linspace(0, TAU, 9 if S.lod else 25)], .02, n=6, tint=(.85, .8, .68), caps=False); S.lod or [tube(PLAIN, curve([(-.02, -.115, .745), (-.02 + s * .05, -.15, .70), (-.02 + s * .035, -.155, .62)], 4), .009, n=5, tint=(.85, .8, .68)) for s in (-1, 1)]
    # skirt: four hanging panels
    for i in range(4):
        with at((0, .04, .735), rz=i * 90):
            y = .125 if i % 2 == 0 else .16; w0 = .13 if i % 2 == 0 else .105; lames(lambda a, r_, v, d, y=y, w0=w0: (a * (w0 + .014 * (r_ + v)), -y - d - .021 * (r_ + v), -.066 * (r_ + v)), 4, 4 if S.lod else 7, pl, lac)
    # great sleeves
    for s in (-1, 1):
        with at((s * .285, .03, 1.2), rz=s * 62, rx=8): lames(lambda a, r_, v, d: (a * (.125 + .003 * r_), -.02 - d - .03 * (1 - a * a), -.062 * (r_ + v)), 5, 3 if S.lod else 7, pl, lac); box(-.13, .13, -.058, -.008, -.004, .02, PLAIN, ch=.004, tint=(.42, .3, .08))
        S.lod or tube(PLAIN, [(s * .16, -.02, 1.13), (s * .2, .03, 1.185), (s * .16, .1, 1.13)], .016, n=6, tint=lac)
        rod((s * .1, -.12, .40), (s * .115, -.13, .56), .055, PLAIN, n=8, tint=pl, r1=.062); S.lod or [box(s * .107 + k - .01, s * .107 + k + .01, -.195 - .0, -.178, .39, .57, GOLD, ch=.003, tint=.7) for k in (-.028, .0, .028)]
    # mask and helmet
    with at((0, .02, 1.38)):
        if S.lod: ball(PLAIN, .088, (0, -.01, -.05), 8, 5, tint=(.2, .03, .025))
        else:
            surf(PLAIN, lambda p: smax(.006, smin(.012, ell(p, (0, .0, -.055), (.082, .1, .085)), ell(p, (0, -.102, -.028), (.016, .03, .026)), ell(mirror(p), (.045, -.078, -.05), (.024, .018, .016))), -smin(.004, rbox(p, (0, -.11, -.083), (.036, .045, .009), .008), ell(mirror(p), (.036, -.11, -.0), (.022, .05, .012)))), (-.1, -.15, -.16), (.1, .02, .03), .0165, tint=(.25, .025, .02)); [tube(PLAIN, curve([(s * .006, -.13, -.062), (s * .035, -.12, -.06), (s * .062, -.1, -.078)], 4), [.004, .005, .006, .006, .005, .004, .003, .002, .001], n=5, tint=(.7, .66, .58)) for s in (-1, 1)]; [ball(PLAIN, .0055, (x, -.099, -.078 + .001), 4, 3, tint=(.9, .74, .2)) for x in (-.021, -.007, .007, .021)]; ball(PLAIN, .06, (0, .02, -.02), 10, 6, tint=BLK)
        m = 10 if S.lod else 24; H = [(.128, -.0), (.126, .035), (.112, .078), (.08, .112), (.04, .13), (.02, .134), (.018, .145), (.001, .146)]; lathe(PLAIN, H, (0, .015, 0), n=m, sm=50, tint=pl)
        if not S.lod: [tube(PLAIN, [((r_ + .001) * math.cos(a), .015 + (r_ + .001) * math.sin(a), z) for r_, z in H[:5]], .0035, n=3, tint=(.09, .085, .09)) for a in np.arange(16) * TAU / 16]; lathe(GOLD, [(.03, .131), (.024, .14), (.015, .152), (.009, .153)], (0, .015, 0), n=12)
        # peak and neck guard
        a = np.linspace(-math.pi * .86, -math.pi * .14, 4 if S.lod else 11); grid(PLAIN, np.array([[(r_ * math.cos(q), .015 + r_ * math.sin(q) * k, z) for q in a] for r_, k, z in ((.168, 1.12, -.022), (.15, 1.05, -.006), (.127, 1, .008))]), sm=60, tint=lac); S.lod or tube(GOLD, [(.168 * math.cos(q), .015 + .188 * math.sin(q), -.022) for q in a], .0038, n=4)
        lames(lambda u, r_, v, d: ((.13 + .02 * (r_ + v) + d) * math.cos(math.pi / 2 - u * 2.15), .015 + (.13 + .018 * (r_ + v) + d) * math.sin(math.pi / 2 - u * 2.15), .005 - .04 * (r_ + v)), 4, 7 if S.lod else 13, pl, lac)
        for s in (-1, 1):       # turned back wings and the tall gold horns
            S.lod or grid(PLAIN, np.array([[(s * (.142 + .012 * v), -.085 + .0 + u * .03, .0 - .055 * v + .03 * u) for v in (0, 1)] for u in (-1, .2, 1)]), sm=60, tint=(.42, .3, .08))
            q = np.linspace(0, 1, 4 if S.lod else 12); mid = np.c_[s * (.022 + .125 * np.sin(q * 1.9)), -.128 - .03 * q, .03 + .235 * q ** .9]; w = (.02 * (1 - q) ** .55 + .002)[:, None]; tg = unit(np.gradient(mid, axis=0)); nr = unit(np.cross(tg, A(0, 1, 0))); fr = np.array([mid - nr * w, mid + A(0, -.006, 0), mid + nr * w]); grid(GOLD, fr, sm=30, flip=s < 0, tint=1.1)
        S.lod or (lathe_at(GOLD, (0, -.128, .045), (0, -1, -.0), [(.034, -.004), (.034, .004), (.02, .01), (.001, .011)], 16), crest(lambda u, v: (u * .026, -.1405, .045 + v * .026), tint=(.05, .02, .02)))
        S.lod or tube(PLAIN, curve([(.09, -.02, -.0), (.075, -.07, -.1), (0, -.085, -.155), (-.075, -.07, -.1), (-.09, -.02, 0)], 4), .0055, n=5, tint=lac)
    cbox(-.29, .29, -.24, .24, 0, .38); cbox(-.36, .36, -.18, .24, .38, 1.3); cbox(-.15, .15, -.16, .18, 1.3, 1.55)


def weaponrack_a():
    """standing rack: three swords across, spears, halberd and practice swords upright behind; bow with its quiver"""
    for s in (-1, 1): x = s * .72; beam((x, -.26, .05), (x, .26, .05), .09, .1, WD, ch=.014, tint=1.5); beam((x, .0, .08), (x, .0, 1.42), .075, .085, WD, up=(0, -1, 0), ch=.012, tint=1.6); S.lod or [beam((x, e * .2, .1), (x, e * .03, .38), .04, .05, WD, ch=.008, tint=1.5, caps=(0, 0)) for e in (-1, 1)]; S.lod or box(x - .044, x + .044, -.05, .05, 1.36, 1.43, GOLD, ch=.006, tint=.8)
    for z, h in ((.24, .08), (1.32, .07), (.72, .06)): beam((-.84 if z > 1 else -.72, .02, z), (.84 if z > 1 else .72, .02, z), .05, h, WD, ch=.01, tint=1.55)
    for i, (z, c, w) in enumerate(((.92, (.04, .010, .010), (.035, .04, .09)), (1.08, BLK, (.3, .03, .025)), (.56, (.03, .05, .11), (.06, .055, .05)))):
        for s in (-1, 1): beam((s * .3, -.0, z - .045), (s * .3, -.09, z - .045), .03, .035, WL, ch=.006, tint=1.05); S.lod or beam((s * .3, -.085, z - .05), (s * .3, -.09, z + .01), .03, .016, WL, up=(0, -1, 0), ch=.004, tint=1.1)
        katana((.5 - .03 * i, -.06, z), (-1, 0, .0), 1.0 if i < 2 else .7, c, w)
    # upright arms standing in the lower rail, leaning on the top one
    for i, (x, kind) in enumerate(((-.58, 'yari'), (-.36, 'naginata'), (.12, 'bokken'), (.24, 'bokken'), (.5, 'yari'))):
        y0, y1 = .15, .068; L = 1.42 if kind != 'bokken' else 1.05; d = unit(A(0, y1 - y0, 1.3)); o = A(x, y0, .02)
        if kind == 'bokken': tube(WL, [o + d * q + A(0, .0, 0) + A(.03 * (q / L) ** 2, 0, 0) for q in np.linspace(0, L, 6)], [.015, .015, .0145, .013, .012, .009], n=6 if S.lod else 8, tint=.9 + .3 * (i % 2)); S.lod or lathe_at(PLAIN, o + d * .26, d, [(.012, -.004), (.032, -.004), (.032, .004), (.012, .004)], 14, tint=(.12, .06, .03)); continue
        rod(o, o + d * L, .0145, PLAIN, n=6 if S.lod else 10, tint=LACQ if kind == 'yari' else (.03, .05, .04)); e = o + d * L; S.lod or [lathe_at(GOLD, o + d * q, d, [(.0155, -.02), (.0175, -.018), (.0175, .018), (.0155, .02)], 10, tint=.9) for q in (L - .02, L - .3, .12)]
        if kind == 'yari': add(STEEL, [e + A(.011, 0, 0), e + A(0, -.009, 0), e + A(-.011, 0, 0), e + A(0, .009, 0), e + d * .05 + A(.017, 0, 0), e + d * .05 + A(0, -.009, 0), e + d * .05 + A(-.017, 0, 0), e + d * .05 + A(0, .009, 0), e + d * .32], [f for k in range(4) for f in ((k, k + 4, (k + 1) % 4 + 4), (k, (k + 1) % 4 + 4, (k + 1) % 4), (k + 4, 8, (k + 1) % 4 + 4))], sm=0, tint=6.)
        else: q = np.linspace(0, 1, 4 if S.lod else 10); m = e + d * (q * .46)[:, None] + A(1, 0, 0) * (.07 * q ** 2.4)[:, None]; w = .018 + .012 * q - .03 * np.clip(q - .82, 0, 1) / .18; sweep(STEEL, m, [(-.017, 0), (0, -.0045), (.017, 0), (0, .0045)][::-1], sm=0, tint=6., scale=np.maximum(w / .017, .08)); S.lod or lathe_at(GOLD, e, d, [(.012, -.004), (.032, -.004), (.032, .004), (.012, .004)], 14)
        S.lod or kind == 'naginata' or fringe(e - d * .05, .016, .0, .09, 16, .012, 'fabric_red', .006, 1.2)
    # bow and quiver on the right post
    P = curve([(.80, -.09, .06), (.93, -.1, .45), (.86, -.1, .85), (.985, -.1, 1.45), (.90, -.09, 2.05), (.86, -.08, 2.16)], 3 if S.lod else 6); tube(PLAIN, P, .0105, n=5 if S.lod else 6, tint=(.06, .02, .015)); tube(PLAIN, [P[0], P[-1]], .0022, n=3, tint=(.8, .75, .62), caps=False)
    if not S.lod: [tube(PLAIN, P[i:i + 2] + 0, .0125, n=6, tint=(.62, .07, .05), caps=False) for i in range(1, len(P) - 2, 3)]
    with at((-.86, -.03, .55), ry=-6): lathe(PLAIN, [(.001, 0), (.05, 0), (.056, .02), (.05, .3), (.06, .42), (.052, .42), (.001, .38)], n=8 if S.lod else 14, sm=40, tint=(.1, .04, .025)); [(rod((x, y, .3), (x * 1.3, y * 1.3, .74), .0042, WL, n=4, tint=1.5), S.lod or [add(PLAIN, [(x * 1.27 + a * .004, y * 1.27 + b * .004, .62), (x * 1.27 + a * .02, y * 1.27 + b * .02, .63), (x * 1.3 + a * .02, y * 1.3 + b * .02, .72), (x * 1.3 + a * .004, y * 1.3 + b * .004, .73)], [(0, 1, 2), (0, 2, 3)], sm=80, tint=(.85, .82, .74)) for a, b in ((1, 0), (-.5, .87), (-.5, -.87))]) for x, y in ((0, 0), (.025, .01), (-.02, .02), (-.01, -.026), (.02, -.02))][:5]; S.lod or [hoop('fabric_red', r, z, .012, 14) for r, z in ((.055, .06), (.054, .33))]
    cbox(-.8, .8, -.13, .13, 0, 1.45); [cbox(s * .72 - .06, s * .72 + .06, -.27, .27, 0, .14) for s in (-1, 1)]


# ------------------------------------------------------------------------------------------------ shops
def shop_cloth(z1, z0, x0, x1, y, mat, tint, sign=None, parts=4, seed=0, ink=(1.05, 1.02, .95)):
    """noren curtain: slit panels with sewn loops on a cane; _WIND"""
    w = (x1 - x0) / parts; cane((x0 - .1, y, z1 + .02), (x1 + .1, y, z1 + .02), .015, gap=.35)
    for i in range(parts):
        a, b = x0 + i * w + .008, x0 + (i + 1) * w - .008; f = lambda u, v, d=0., a=a, b=b, i=i: np.stack(np.broadcast_arrays(a + (b - a) * u, y - .012 * np.sin(u * 4 + i * 1.7 + seed) * (1 - v) - .035 * (1 - v) ** 2 * math.sin(i * 2.3 + seed) + d, z0 + (z1 - z0) * v), -1)
        S.wind = lambda W, h=z1 - z0: np.clip((world((0, 0, z1))[2] - W[:, 2]) / h, 0, 1) ** 1.5 * .6; U, V = np.meshgrid(np.linspace(0, 1, 2 if S.lod else 5), np.linspace(0, 1, 2 if S.lod else 7)); P = f(U, V); grid(mat, P, np.stack([P[..., 0], P[..., 2]], -1), sm=80, tint=tint, ao=.6)
        if not S.lod: grid(mat, np.array([f(np.linspace(0, 1, 5), np.full(5, v), -.002) for v in (.0, .05)]), sm=80, tint=np.multiply(tint, .6)); S.wind = None; [box(q - .02, q + .02, y - .018, y + .018, z1 - .01, z1 + .04, mat, ch=.004, tint=np.multiply(tint, .8)) for q in (a + .04, b - .04)]
        if sign and i < len(sign) and sign[i]: S.wind = lambda W, h=z1 - z0: np.clip((world((0, 0, z1))[2] - W[:, 2]) / h, 0, 1) ** 1.5 * .6; brush(sign[i], lambda u, v, f=f: f(np.array(.5 + u * .33), np.array(.5 + v * .30), -.013), .22, tint=ink)
        S.wind = None


def bowl(o, r=.06, food=None, out=(.32, .03, .025), n=14):
    lathe(PLAIN, [(r * .5, 0), (r * .52, r * .14), (r * .85, r * .35), (r, r * .85), (r * .93, r * .85), (r * .8, r * .55), (.001, r * .5)], o, n=6 if S.lod else n, sm=50, tint=out)
    if food == 'soup' and not S.lod: x, y, z = o; lathe(PLAIN, [(r * .86, r * .66), (.001, r * .67)], o, n=n, tint=(.35, .17, .06)); g = rnd('bo', x, y); [tube(PLAIN, curve([(x + r * .7 * math.cos(a), y + r * .7 * math.sin(a), z + r * .66), (x + .02 * math.sin(a * 3), y + .02 * math.cos(a), z + r * .76), (x - r * .6 * math.cos(a + .5), y - r * .6 * math.sin(a + .5), z + r * .66)], 4), .0035, n=3, tint=(.95, .85, .6)) for a in g.random(6) * TAU]; ball(PLAIN, r * .3, (x + r * .3, y, z + r * .75), 8, 4, sq=(1, 1, .4), tint=(.95, .92, .86)); ball(PLAIN, r * .15, (x + r * .3, y, z + r * .83), 6, 4, sq=(1, 1, .5), tint=(1., .5, .06)); [ball(PLAIN, .006, (x - r * .3 + .01 * i, y + .014 * (i % 2), z + r * .74), 4, 3, tint=(.2, .5, .1)) for i in range(4)]
    if food == 'rice': ball(PLAIN, r * .8, A(*o) + A(0, 0, r * .72), 10 if not S.lod else 6, 5, sq=(1, 1, .6), tint=WHITE, noise=.05)


def stall_b():
    """yatai: wheeled noodle cart; counter with pots, bowls, red lanterns, split curtain, snowy roof, two stools"""
    X, Y = 1.05, .55; S.moss = .1
    for s in (-1, 1):
        for y in (-Y, Y): beam((s * X, y, .28), (s * X, y, 2.18), .065, .065, WD, up=(0, -1, 0), ch=.01, tint=1.6)
        beam((s * X, -Y - .3, 2.12), (s * X, Y + .3, 2.12), .06, .08, WD, ch=.01, tint=1.6)
        with at((s * (X + .1), .1, .36), rz=90):      # wheels
            q = 12 if S.lod else 24; W = [(.36, -.03), (.36, .03), (.30, .025), (.30, -.025), (.36, -.03)]
            with at((0, 0, 0), rx=90): lathe(WL, W[::-1], n=q, sm=30, tint=.75); S.lod or lathe(IRON, [(.362, .032), (.37, .032), (.37, -.032), (.362, -.032)][::-1], n=q, sm=30, tint=1.6); lathe(WL, [(.001, -.07), (.045, -.07), (.06, -.04), (.06, .04), (.045, .07), (.001, .07)], n=8 if S.lod else 14, sm=30, tint=.9)
            for i in range(4 if S.lod else 8): a = i * TAU / (4 if S.lod else 8) + .2; beam((.05 * math.cos(a), 0, .05 * math.sin(a)), (.31 * math.cos(a), 0, .31 * math.sin(a)), .035, .03, WL, up=(0, 1, 0), ch=.005, tint=.85, caps=(0, 0))
        S.lod or tube('snow_cap', [(s * (X + .1), .1 + .37 * math.cos(a), .36 + .37 * math.sin(a)) for a in np.linspace(.9, 2.3, 7)], [.006, .022, .026, .028, .025, .02, .005], n=6)
    # body: boards, drawers and a shelf below
    n = 1 if S.lod else 5
    for i in range(n): h = .54 / n; box(-X, X, -Y - .012, -Y + .012, .34 + i * h + .002, .34 + (i + 1) * h - .002, WL, ch=.005, tint=.9, var=.25)
    for s in (-1, 1): box(s * X - .012, s * X + .012, -Y, Y, .34, .88, WL, ch=0, tint=.85)
    box(-X, X, -Y, Y, .30, .34, WD, ch=.008, tint=1.5); [box(-X - .03, X + .03, y - .03, y + .03, z - .035, z + .035, WD, ch=.008, tint=1.6) for y, z in ((-Y, .34), (-Y, .86), (Y, .34), (Y, .86))]; S.lod or [stud((x, -Y - .03, z), .013) for x in np.linspace(-.95, .95, 7) for z in (.34, .86)]
    box(-X - .12, X + .12, -Y - .20, Y + .02, .9, .945, WL, ch=.012, tint=1.15, var=.1); [beam((s * .8, -Y - .15, .88), (s * .8, -Y - .02, .7), .035, .045, WL, ch=.006, tint=1.0) for s in (-1, 1)]
    box(.5, 1.0, -Y - .014, -Y - .006, .42, .78, WL, ch=.004, tint=.6) if not S.lod else None; S.lod or [box(.52, .98, -Y - .022, -Y - .012, z, z + .15, WL, ch=.004, tint=1.0) for z in (.44, .61)]; S.lod or [tube(IRON, [(.75 + .03 * math.cos(a), -Y - .03, z + .03 * math.sin(a)) for a in np.linspace(math.pi, TAU, 7)], .004, n=4, tint=1.8) for z in (.53, .70)]
    with at((-.35, -Y - .016, .61)): S.lod or [grid(PLAIN, np.array([[(u * .3, 0, v * .17) for u in (-1, 1)] for v in (-1, 1)]), tint=(.42, .03, .025)), brush('kome', lambda u, v: (u * .13, -.004, v * .13), .2, tint=(1.05, 1.0, .88))]
    # kitchen: two pots in a copper top, steam, noodle baskets, bowls, chopsticks, sauce jars
    box(-.05, .95, -.28, .42, .945, 1.0, GOLD, ch=.008, tint=(.75, .42, .28)); anchor('anchor_steam', (.25, .06, 1.12))
    for x, r in ((.23, .19), (.70, .15)):
        with at((x, .07, 1.0)): lathe(IRON, [(r, 0), (r + .012, .02), (r + .012, .1), (r + .022, .11), (r + .02, .125), (r - .01, .12), (r - .012, .06)], n=8 if S.lod else 22, sm=40, tint=1.9); lathe(PLAIN, [(r - .005, .085), (.001, .088)], n=8 if S.lod else 18, tint=(.42, .22, .08) if x < .5 else (.75, .7, .58)); S.lod or [ball(PLAIN, .02 + .012 * (i % 2), (.1 * math.cos(i * 2.2) * r / .19, .1 * math.sin(i * 2.2) * r / .19, .092), 7, 4, sq=(1, 1, .5), tint=((.55, .32, .12), (.92, .88, .78), (.75, .4, .1))[i % 3]) for i in range(8)]
    if not S.lod:
        with at((.7, .1, 1.1), rx=-24): lathe('straw', [(.05, 0), (.058, .09), (.054, .09), (.045, .005), (.001, .003)], n=14, sm=40, tint=1.1); cane((0, .05, .08), (0, .30, .16), .009, gap=.15, n=6)
        for i in range(4): [bowl((-.62 + .15 * (i % 2), .22 + .15 * (i // 2), .945 + .036 * k), .068, None, (.05, .09, .2) if i % 3 else (.75, .72, .66), 9) for k in range(5 - i)]
        for x, h, c in ((-.86, .16, (.12, .06, .03)), (-.84, .12, (.3, .28, .22))): lathe(PLAIN, [(.045, 0), (.055, .03), (.055, h * .7), (.03, h * .9), (.034, h), (.001, h)], (x, -.2 + (x > -.85) * .16, .945), n=14, sm=50, tint=c)
        with at((-.18, -.62, .945)): lathe(PLAIN, [(.03, 0), (.032, .1), (.027, .1), (.025, .02), (.001, .02)], n=10, sm=30, tint=CANEG); [rod((.01 * math.cos(i), .01 * math.sin(i), .02), (.024 * math.cos(i * 1.3), .024 * math.sin(i * 1.3), .19), .0028, WL, n=4, tint=1.4) for i in range(9)]
    for x, f in ((-.7, 'soup'), (.35, 'soup'), (.72, None)): bowl((x, -.63, .945), .078, f); f and not S.lod and [rod((x + .1 + .012 * k, -.69, .952), (x + .12 + .012 * k, -.52, .952), .003, WL, n=4, tint=1.3) for k in (0, 1)]
    # roof
    pr = [(-.98, 2.17), (-.5, 2.36), (0, 2.50), (.45, 2.36), (.80, 2.22)]; gable(-X - .22, X + .22, pr, .035, WL, tint=.9); [beam((-X - .2, y, z), (X + .2, y, z), .05, .06, WD, ch=.009, tint=1.5) for y, z in ((-Y - .28, 2.17), (Y + .2, 2.2), (0, 2.42))]; S.lod or [beam((x, -.96, 2.14), (x, 0, 2.465), .03, .035, WD, ch=0, segs=1, tint=1.5) for x in np.linspace(-1.2, 1.2, 9)]
    snow(-X - .22, X + .22, pr, .15, .05, .045, 9, step=.17, uneven=.3); icicles((-1.2, -1.0, 2.14), (1.2, -1.0, 2.14), 16, .14, .009); shop_cloth(2.06, 1.62, -.96, .96, -Y - .05, 'fabric_indigo', 1.6, ('kome', None, None, 'sake'), 4)
    for s in (-1, 1): lantern_mini((s * (X + .08), -Y - .28, 2.08), .1, .27)
    # stools, prop legs, handles
    for x in (-.5, .45):
        with at((x, -1.08 - .04 * (x > 0), 0), rz=x * 20): box(-.2, .2, -.13, .13, .40, .435, WL, ch=.009, tint=1.1); [beam((e * .14, 0, .4), (e * .17, 0, -.03), .035, .2, WL, up=(0, -1, 0), ch=.007, tint=.95) for e in (-1, 1)]; beam((-.15, 0, .16), (.15, 0, .16), .03, .04, WL, ch=.006, tint=.95); x < 0 and pad(-.18, .16, -.1, .1, .435, .03, .006, .006, 2, step=.1, uneven=.5)
    [beam((s * .8, Y - .02, .3), (s * .8, Y + .06, -.03), .05, .05, WD, up=(0, -1, 0), ch=.008, tint=1.4) for s in (-1, 1)]; [beam((s * .8, Y, .4), (s * .8, Y + .5, .46), .045, .05, WD, ch=.009, tint=1.5) for s in (-1, 1)]; beam((-.84, Y + .45, .455), (.84, Y + .45, .455), .035, .035, WL, ch=.009, tint=1.3)
    cbox(-X - .16, X + .16, -Y - .2, Y + .05, 0, .95); cbox(-X - .22, X + .22, -.98, .8, 2.2, 2.5); [cbox(s * X - .05, s * X + .05, y - .05, y + .05, .95, 2.2) for s in (-1, 1) for y in (-Y, Y)]; [cbox(x - .2, x + .2, -1.22, -.95, 0, .43) for x in (-.5, .45)]


def lantern_mini(o, r=.1, h=.27, col=(1., .5, .4), lamp=True):
    """small red paper lantern hanging from o"""
    x, y, z = o; k = 9 if not S.lod else 3; pr = [(.05, z - .04)]
    for i in range(k + 1): q = i / k; a = r * (.55 + .45 * math.sin(math.pi * (.08 + .84 * q)) ** .6); pr += [(a, z - .05 - h * q)] + ([(a * 1.0 - .006, z - .05 - h * (q + .5 / k))] if i < k and not S.lod else [])
    lathe('glow_red', pr + [(.05, z - .06 - h)], (x, y, 0), n=8 if S.lod else 18, sm=30, tint=np.multiply(col, .8), ao=.2); [lathe(PLAIN, [(.001, zz + .012), (r * .58, zz + .012), (r * .6, zz), (r * .58, zz - .012), (.001, zz - .012)], (x, y, 0), n=8 if S.lod else 16, sm=30, tint=BLK) for zz in (z - .045, z - .06 - h)]
    S.lod or (tube(IRON, [(x, y, z - .035), (x, y, z + .02)], .004, n=4), tube('fabric_red', [(x, y, z - .07 - h), (x, y, z - .16 - h)], [.004, .013], n=6, tint=1.1), brush('sake', lambda u, v: (x + u * .04, y - r * 1.02 + .016 * u * u, z - .05 - h / 2 + v * .05), .22, tint=BLK)); lamp and anchor('anchor_lamp_' + ('1' if x < 0 else '2'), (x, y, z - .05 - h / 2), color='red', radius=5, power=.7)


def tobacco_a():
    """tobacconist: tiered stand with hanging leaf, drawers, pipes, pouches, scales, sign board"""
    X = .74
    for s in (-1, 1): [beam((s * X, y, 0), (s * X, y, h), .05, .05, WD, up=(0, -1, 0), ch=.008, tint=1.6) for y, h in ((-.32, .62), (.28, 1.52))]; box(s * X - .012, s * X + .012, -.3, .28, .06, .6, WL, ch=0, tint=.8); beam((s * X, -.32, .62), (s * X, .28, 1.0), .035, .045, WD, ch=.007, tint=1.5)
    box(-X, X, .27, .29, .1, 1.0, WL, ch=0, tint=.75); box(-X - .03, X + .03, -.36, .02, .6, .635, WL, ch=.009, tint=1.2); box(-X - .02, X + .02, -.02, .3, .80, .83, WL, ch=.008, tint=1.15); box(-X, X, -.02, .0, .635, .80, WL, ch=0, tint=.9)
    # drawers
    if S.lod: box(-X, X, -.33, -.30, .06, .6, WL, ch=0, tint=1.0)
    else:
        box(-X, X, -.31, -.29, .05, .6, WL, ch=0, tint=.45)
        for i in range(5):
            for j in range(3): x, z = -X + .16 + i * .29, .15 + j * .172; box(x - .13, x + .13, -.335, -.31, z - .074, z + .074, WL, ch=.006, tint=1.0, var=.2); tube(IRON, [(x + .03 * math.cos(a), -.345 - .008 * abs(math.sin(a)), z - .015 + .024 * math.sin(a)) for a in np.linspace(math.pi, TAU, 7)], .0038, n=4, tint=1.8); grid(PLAIN, np.array([[(x + u * .035, -.3365, z + .038 + v * .018) for u in (-1, 1)] for v in (-1, 1)]), tint=PAPER, ao=.3)
    # top bar with leaves drying
    beam((-X - .06, .28, 1.5), (X + .06, .28, 1.5), .05, .055, WD, ch=.009, tint=1.6); beam((-X, .1, 1.42), (X, .1, 1.42), .022, .022, WL, ch=.005, tint=1.1); [beam((s * X, .28, 1.45), (s * X, .08, 1.42), .03, .035, WD, ch=.006, tint=1.5) for s in (-1, 1)]; g = rnd('tb')
    for i in range(6 if S.lod else 15):
        x = -.66 + i * (1.32 / (5 if S.lod else 14)); l = .34 + .08 * g.random(); w = (.05 + .015 * g.random()) * (2.2 if S.lod else 1); b = .05 * (g.random() - .5); c = np.multiply(((.30, .16, .04), (.22, .10, .03), (.34, .2, .05))[i % 3], .8 + .4 * g.random()); q = np.linspace(0, 1, 3 if S.lod else 7); W = w * np.sin(np.pi * (.06 + .9 * q)) ** .7; mid = np.c_[x + b * q, .1 - .03 * np.sin(q * 3 + i), 1.41 - l * q]; curlw = .35 * W; grid(PLAIN, np.array([mid + np.c_[-W, -curlw, W * 0 - .01 * q], mid, mid + np.c_[W, -curlw, W * 0 - .01 * q]]), sm=60, tint=np.array([1., .7, 1.])[:, None, None] * np.ones((1, len(q), 3)) * c); S.lod or hoop('straw', .014, 1.41, .007, 7, o=(x, .1, 0))
    if not S.lod:
        # counter: trays of cut tobacco, pipes on a rest, pouches, scale
        for i, x in enumerate((-.58, -.3)): [box(x - .11, x + .11, a, b, .635, .67, WL, ch=.003, tint=1.) for a, b in ((-.31, -.30), (-.11, -.1))]; [box(x + e * .11 - .005, x + e * .11 + .005, -.31, -.1, .635, .67, WL, ch=.003, tint=1.) for e in (-1, 1)]; surf(PLAIN, lambda p: ell(p, (x, -.205, .64), (.1, .09, .055)) + .02 * (n3(p, 38, i) - .5), (x - .1, -.3, .635), (x + .1, -.11, .71), .022, tint=((.34, .2, .06), (.25, .11, .04))[i])
        with at((-.0, -.2, .635)): [box(-.12, .12, y - .008, y + .008, 0, .04, PLAIN, ch=.004, tint=LACQ) for y in (-.07, .07)]
        for i in range(5): x = -.095 + i * .047; rod((x, -.29, .682), (x + .005, -.12, .682), .0048, PLAIN, n=6, tint=((.35, .2, .08), (.1, .03, .02), (.25, .2, .08))[i % 3]); rod((x, -.29, .682), (x, -.33, .682), .006, GOLD, n=6); lathe(GOLD, [(.005, 0), (.011, .016), (.009, .016), (.001, .008)], (x, -.33, .682), n=8); rod((x + .005, -.12, .682), (x + .0065, -.07, .682), .0042, GOLD, n=6)
        for i, (x, m, t) in enumerate(((.24, 'fabric_indigo', 1.7), (.38, 'fabric_kotatsu', 1.2), (.31, 'fabric_red', 1.1))): y = -.23 + .1 * (i == 2); surf(m, lambda p: rbox(p, (x, y, .665), (.055, .04, .03), .025), (x - .06, y - .045, .635), (x + .06, y + .045, .70), .028, tint=t); ball(PLAIN, .012, (x, y - .044, .672), 8, 5, tint=(.8, .74, .6))
        with at((.56, -.17, .635)): lathe(PLAIN, [(.06, 0), (.06, .015), (.012, .025), (.008, .26), (.014, .27), (.001, .275)], n=12, sm=30, tint=LACQ); beam((-.12, 0, .25), (.12, 0, .262), .008, .012, GOLD, ch=.002); [(tube(IRON, [(s * .115, 0, .256), (s * .115 + e * .04, 0, .1)], .0014, n=3, tint=1.5), 0) for s in (-1, 1) for e in (-1, 1)]; [lathe(GOLD, [(.05, .1), (.035, .088), (.001, .084)], (s * .115, 0, 0), n=12, sm=60) for s in (-1, 1)]
        # upper shelf: jars with paper lids and rope
        for i in range(7): x = -.6 + i * .2; r, h = .07 + .012 * (i % 2), .15 + .04 * ((i * 2) % 3); lathe(PLAIN, [(r * .75, 0), (r, h * .35), (r * .98, h * .7), (r * .7, h * .92), (r * .72, h)], (x, .14, .83), n=16, sm=60, tint=((.22, .1, .05), (.07, .1, .14), (.42, .36, .26))[i % 3]); lathe(PLAIN, [(r * .92, h * .93), (r * .78, h * 1.02), (.001, h * 1.05)], (x, .14, .83), n=14, sm=40, tint=PAPER); hoop('straw', r * .78, .83 + h * .97, .009, 12, o=(x, .14, 0)); grid(PLAIN, np.array([[(x + u * .035, .14 - r * 1.02, .83 + h * .5 + v * .035) for u in (-1, 1)] for v in (-1, 1)]), tint=PAPER, ao=.3)
    # hanging sign with a painted leaf
    snow(-X - .04, X + .04, [(.25, 1.53), (.31, 1.53)], .045, .01, .012, 3, step=.13, uneven=.5); cbox(-X - .04, X + .04, -.37, .3, 0, .66); cbox(-X - .04, X + .04, .0, .32, .66, 1.52)


def cloth_a():
    """draper: rolls on a stepped shelf, a kimono spread on its rack, folded stacks, measuring stick and shears"""
    X = .84; cols = (('fabric_indigo', 1.7), ('fabric_red', 1.2), ('fabric_kotatsu', 1.2), (PLAIN, (.92, .88, .78)), ('fabric_indigo', 1.1), (PLAIN, (.26, .36, .22)), (PLAIN, (.55, .36, .10)), (PLAIN, (.36, .22, .34)), ('fabric_red', .8))
    for k, (y0, y1, z) in enumerate(((-.44, -.1, .42), (-.1, .12, .64))): box(-X, X, y0, y1, z - .035, z, WL, ch=.008, tint=1.15); box(-X, X, y0 + .01, y0 + .03, (.05, .42)[k], z - .035, WL, ch=0, tint=.85)
    for s in (-1, 1): box(s * X - .015, s * X + .015, -.43, .12, 0, .40, WL, ch=.005, tint=.9); box(s * X - .015, s * X + .015, -.1, .12, .4, .62, WL, ch=.005, tint=.9)
    def roll(x, y, z, l, r, c, i):
        m, t = c; tube(m, [(x, y - l, z), (x, y + l, z)], r, n=7 if S.lod else 14, tint=t, caps=False)
        for e in (-1, 1): lathe_at(m, (x, y + e * l, z), (0, e, 0), [(r, 0), (r * .86, .002), (r * .3, -.004), (.001, -.004)], 7 if S.lod else 14, tint=np.multiply(t, .75))
        if S.lod: return
        a = np.linspace(0, 2.2 * TAU, 26); P = np.stack([x + r * (.25 + .7 * a / a[-1]) * np.cos(a), a * 0 + y - l - .003, z + r * (.25 + .7 * a / a[-1]) * np.sin(a)], 1); tube(m, P, .0022, n=3, tint=np.multiply(t, .4), caps=False); tube(PLAIN, [(x + (r + .002) * math.cos(q), y - l * .3, z + (r + .002) * math.sin(q)) for q in np.linspace(0, TAU, 13)], .0045, n=3, tint=PAPER, caps=False)
        if i % 3 == 0: [tube(PLAIN, [(x + (r + .0012) * math.cos(q), y + d, z + (r + .0012) * math.sin(q)) for q in np.linspace(0, TAU, 13)], .003, n=3, tint=(.9, .88, .8), caps=False) for d in (-l * .75, -l * .6, l * .5)]
    for i in range(9): roll(-.74 + i * .185, .01, .64 + .056, .10, .055, cols[i], i)
    for i in range(8): roll(-.65 + i * .185, .01, .64 + .15, .10, .053, cols[(i * 4 + 2) % 9], i + 1) if i not in (3, 7) else None
    for i, (x, y) in enumerate(((-.62, -.28), (-.28, -.27), (.55, -.27))):      # folded stacks
        with at((x, y, .42), rz=(-3, 4, -5)[i]): [box(-.13 + .004 * (k % 2), .13 - .005 * (k % 3), -.105, .105, k * .032 + .001, (k + 1) * .032 - .001, *((cols[(i * 3 + k) % 9][0],)), ch=.0135, tint=cols[(i * 3 + k) % 9][1], segs=1) for k in range((2, 4, 3)[i])]
    # a length of cloth unrolled over the counter edge
    roll(.14, -.18, .42 + .062, .10, .06, cols[7], 3)
    with at((.14, 0, 0)):
        q = [(-.12, .4225), (-.3, .424), (-.43, .4235), (-.452, .405), (-.458, .3), (-.47, .16), (-.462, .1)]; P = np.array([[(x + .008 * math.sin(i * 1.3) * (x / .1), y - (.012 * math.sin(x * 40 + 1) if i > 3 else 0), z) for x in np.linspace(-.1, .1, 3 if S.lod else 7)] for i, (y, z) in enumerate(q)]); grid(PLAIN, P[::-1], sm=60, tint=cols[7][1]); g = rnd('cl'); S.lod or [add(PLAIN, [A(x + .015 * math.cos(a), y - .0015 * (y < -.44), z + .0015) + (A(.014 * math.cos(a), .014 * math.sin(a), 0) if y > -.44 else A(.014 * math.cos(a), -.004, .014 * math.sin(a))) for a in np.arange(5) * TAU / 5], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], sm=80, tint=(.92, .8, .8), ao=0) for x, y, z in ((-.05, -.2, .424), (.03, -.27, .4245), (-.03, -.36, .4245), (.05, -.4, .4245))]
    # kimono on its rack
    for s in (-1, 1): beam((s * .72, .25, 0), (s * .72, .25, 1.52), .035, .035, PLAIN, up=(0, -1, 0), ch=.006, tint=LACQ); beam((s * .72, .08, .03), (s * .72, .42, .03), .05, .05, PLAIN, ch=.01, tint=LACQ); S.lod or box(s * .72 - .02, s * .72 + .02, .23, .27, 1.5, 1.54, GOLD, ch=.004)
    tube(PLAIN, [(-.80, .25, 1.48), (.80, .25, 1.48)], .016, n=8, tint=LACQ); S.lod or [ball(GOLD, .02, (s * .81, .25, 1.48), 8, 5) for s in (-1, 1)]; m, t = 'fabric_indigo', 1.9; nx = 5 if S.lod else 15
    F = lambda x, z, d=0: (x, .215 - d - .012 * math.sin(x * 26) * smooth(1.45, .8, z), z); xs = np.linspace(-.3, .3, nx); panelz = [.60, .8, 1.05, 1.3, 1.47, 1.5]; grid(m, np.array([[F(x, z) if z < 1.49 else (x, .245, 1.503) for x in xs] for z in panelz]), sm=70, tint=t)
    for s in (-1, 1): xx = np.linspace(.3, .68, 3 if S.lod else 7) * s; zz = [1.0, 1.15, 1.3, 1.47, 1.5]; G = np.array([[(x, .218 - .01 * math.sin(x * 20), z) if z < 1.49 else (x, .245, 1.503) for x in xx] for z in zz]); grid(m, G, sm=70, tint=t, flip=s < 0)
    if not S.lod:
        w = [(-.055, 1.50), (-.012, 1.18), (.02, 1.02)]; [sweep(PLAIN, [(s * x, .208 - .004 * (s > 0), z) for x, z in w], [(-.017, -.004), (.017, -.004), (.017, .004), (-.017, .004)], sm=30, tint=(.85, .82, .72)) for s in (-1, 1)]; g = rnd('km')
        for i in range(17):        # white cranes and snow wheels at the hem and the sleeves
            x = -.27 + .54 * g.random(); z = .64 + .42 * g.random() ** 1.6; k = .028 + .018 * g.random(); a0 = g.random(); [add(PLAIN, [F(x, z, .005), F(x + k * math.cos(a), z + k * math.sin(a), .006), F(x + k * .5 * math.cos(a + .35), z + k * .5 * math.sin(a + .35), .006)], [(0, 1, 2)], sm=80, tint=((.92, .88, .82), (.8, .25, .2))[i % 4 == 0], ao=0) for a in a0 + np.arange(6) * TAU / 6]
        for s in (-1, 1): [[add(PLAIN, [(s * x, .200, z), (s * x + k * math.cos(a), .199, z + k * math.sin(a)), (s * x + k * .5 * math.cos(a + .35), .199, z + k * .5 * math.sin(a + .35))], [(0, 1, 2)], sm=80, tint=(.92, .88, .82), ao=0) for a in np.arange(6) * TAU / 6] for x, z, k in ((.58, 1.08, .035), (.48, 1.14, .025), (.6, 1.2, .022))]
        beam((-.02, -.38, .427), (.42, -.30, .427), .02, .007, WL, ch=.002, tint=1.5); [tube(IRON, curve([(.38, -.2, .426), (.36 + s * .018, -.15, .426), (.35 + s * .008, -.1, .426), (.34 - s * .004, -.03 - .08, .426)], 4), .004, n=4, tint=2.4) for s in (-1, 1)]
    cbox(-X - .02, X + .02, -.45, .12, 0, .44); cbox(-X - .02, X + .02, -.1, .12, .44, .78); cbox(-.78, .78, .2, .3, 0, 1.52)
