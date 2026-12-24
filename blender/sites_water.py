"""Water places: the mill and its wheel, sluice, bridges, boardwalk, the rope bridge of the gorge, the hot spring and the fishermen's landing."""
from sites_kit import *

HI = (1.6, 1.32, 1.05); GREYW = (1.75, 1.7, 1.66); WET = (.8, .76, .74)


# ------------------------------------------------------------------------------------------------ mill
def wheel(r=2.3, w=.95, n=20, missing=(6,), rng=None):
    """water wheel turning about local x"""
    lo = S.lod or S.mid; k = n if not S.lod else 12; T_ = (1.25, 1.12, 1.0)
    for x in (-w / 2, w / 2):
        a = np.arange(k) / k * 2 * math.pi; R = lambda q, dx: np.stack([np.full(k, x + dx), q * np.cos(a), q * np.sin(a)], 1); s = 1 if x > 0 else -1
        G = [R(r - .34, -.035), R(r, -.035), R(r, .035), R(r - .34, .035), R(r - .34, -.035)]; grid(WD, G, wrap=True, sm=20, tint=T_, flip=True)
        for i in range(8 if not S.lod else 4): t = i * math.pi / (4 if not S.lod else 2) + .2; beam((x, .12 * math.cos(t), .12 * math.sin(t)), (x, (r - .2) * math.cos(t), (r - .2) * math.sin(t)), .09, .1, WD, up=(1, 0, 0), tint=1.2, segs=1)
    for i in range(k):
        if i in missing and not S.lod: continue
        t = i / k * 2 * math.pi; g = rnd('pd', i); c, s_ = math.cos(t), math.sin(t); a = A(0, (r - .3) * c, (r - .3) * s_); b = A(0, (r + .02) * math.cos(t + .16), (r + .02) * math.sin(t + .16)); G = [[a - A(w / 2, 0, 0), a + A(w / 2, 0, 0)], [b - A(w / 2, 0, 0), b + A(w / 2, 0, 0)]]; tn = np.multiply(T_, .75 + .45 * g.random()); grid(WD, G, sm=0, tint=tn); grid(WD, G, sm=0, tint=tn * .8, flip=True)
        if not lo and g.random() < .45: lathe(SN, [(.0008, -.16 - .2 * g.random()), (.018, -.05), (.03, .01)], b + A((g.random() - .5) * w * .8, 0, 0), n=5, sm=80, tint=ICE)
    rod((-w / 2 - 2.75, 0, 0), (w / 2 + .5, 0, 0), .13, WD, n=8, tint=1.3); S.lod or [lathe_x('metal_dark', x, .145, .06) for x in (-w / 2 - .25, w / 2 + .25)]
    # toothed wheel on the same shaft, inside
    if S.lod: return
    x = -2.3 - w / 2 + .35; a = np.arange(16) / 16 * 2 * math.pi; R = lambda q, dx: np.stack([np.full(16, x + dx), q * np.cos(a), q * np.sin(a)], 1); grid(WD, [R(.78, -.05), R(1.0, -.05), R(1.0, .05), R(.78, .05), R(.78, -.05)], wrap=True, sm=20, tint=1.35, flip=True); [beam((x, -.85 * math.cos(t), -.85 * math.sin(t)), (x, .85 * math.cos(t), .85 * math.sin(t)), .08, .09, WD, up=(1, 0, 0), tint=1.3) for t in (.3, 1.87)]
    [beam((x - .05, .92 * math.cos(t), .92 * math.sin(t)), (x - .22, .92 * math.cos(t), .92 * math.sin(t)), .06, .06, WL, up=(0, 0, 1), tint=1.0, ch=0) for t in a]
def lathe_x(mat, x, r, w):
    with at((x, 0, 0), ry=90): lathe(mat, [(r - .02, -w), (r, -w), (r, w), (r - .02, w)], n=9)


def watermill_a():
    X, Y, fl, zt = 4.1, 3.0, .42, 3.0; dx = -2.9; in_ = not S.mid
    footing(-X - .1, X + .1, -Y - .1, Y + .1, .22, seed=3)
    # stone pier under the shaft
    with at((X + .12, 0, 0), rz=90): b = Batter(1.0, .25); ishi(-1.5, 1.5, b, courses(1.0, 2, .5, .4), 3, w=(.4, .9), snow=0, moss=.9, below=1.6); cface(-1.5, 1.5, b, 1., .2, 1, below=1.6)
    shell(X, Y, .2, zt, holes={0: [(dx, dx + 1.8, .2, 2.4)], 2: [(-.9, .9, fl, fl + 2.2)]}, wins={0: [(.3, 2.3, 1.2, 2.2)], 1: [(-2.2, -.9, 1.3, 2.2)], 3: [(-1., 1., 1.3, 2.2)], 2: [(1.7, 3.1, 1.3, 2.2)]}, skipin=not in_, tint=1.25)
    doorway(1, dx, .2, -Y, 1.72, th=.14)
    with at((0, 0, 0), rz=180): doorway(2, -.9, fl, -Y, 1.72, th=.14); step_stone(0, -Y - .4, 1.7, .6, -.4, .2, .05, 4)
    thatch_roof((0, 0, 0), 0, X + 1.1, Y + 1.15, 2.95, 4.1, 2.35, over=1.15, seed=33, wall=WD); step_stone(dx + .9, -Y - .4, 1.8, .6, -.4, .12, .05, 2)
    # outer bearing on a trestle
    for y in (-.55, .55): post(6.3, y, -1.4, .35, .1, square=True)
    box(6.2, 6.4, -.75, .75, -.32, -.12, WD, tint=1.2, col=True); box(6.17, 6.43, -.75, .75, .28, .45, WD, tint=1.2); S.lod or mound(6.18, 6.42, -.72, .72, .45, .12, 4)
    with node('wheel_1', (5.4, 0, 0)): S.lod, S.mid = 0, False; wheel()
    if S.lod or S.mid:
        with at((5.4, 0, 0)): wheel()
    S.lod or [rod((X, y, z), (6.35, y, z), .05, WD, n=6, tint=1.3) for y, z in ((-.7, .37), (.7, .37))]
    chochin((dx + 2.15, -Y - .4, 2.35), .16, .44, (1, .78, .5), anchor_i=1); S.lod or (rice_bags((-.7, -Y - .5, 0), 3), tools((3.3, -Y - .02, .1), 0, ('broom', 'hoe')), umbrella((-3.6, -Y - .15, .1))); seat(1, (-.2, -Y - 1.3, 0), 0, 'yard', 'stand'); seat(2, (6.5, -2.4, 0), 200, 'wheel', 'stand'); anchor('anchor_smoke', (-1.4, .4, 7.6))
    if not in_ or S.lod: return
    xi, yi = X - .14, Y - .14; xs = -.9; cbox(-X, X, -Y, Y, -.2, .2); flat(PLAIN, -xi, xs, -yi, yi, .2, tint=(.66, .56, .47)); cbox(xs, X, -Y, Y, 0, fl)
    gx = (2.35, 2.8, -1.2, 1.2)          # slot in the floor for the gear
    for a, b, c, d in clip4((xs, xi, -yi, yi), gx): boards(a, b, c, d, fl, 'x', .26, tint=(1.15, 1.02, .88))
    box(xs - .04, xs + .04, -yi, yi, .18, fl + .005, WD, tint=1.5); flat(WD, *gx, -.5, tint=.2); [box(*q, fl - .3, fl + .3, WD, tint=1.25, col=True) for q in ((2.27, 2.35, -1.25, 1.25), (2.8, 2.88, -1.25, 1.25))]
    zc = 2.92; hole = (-2.66, -1.69, -.58, 2.35)
    for a, b, c, d in rects(-xi, xi, -yi, yi, hole): flat(WD, a, b, c, d, zc, down=True, tint=(1.2, 1.02, .86)); boards(a, b, c, d, zc + .2, 'x', .36, tint=1.1); cbox(a, b, c, d, zc, zc + .2)
    a, b, c, d = hole; [box(*q, zc - .05, zc + .24, WD, tint=1.3) for q in ((a, b, c - .05, c), (a, b, d, d + .05), (a - .05, a, c, d), (b, b + .05, c, d))]
    log((-xi, -1.6, zc - .13), (xi, -1.6, zc - .13), .13, .02, 1.25); log((-1.62, 1.6, zc - .13), (xi, 1.6, zc - .13), .13, .02, 1.25); log((-xi, 1.6, zc - .13), (-2.72, 1.6, zc - .13), .13, 0, 1.25)      # the beam makes way for the stairs
    with at((-1.75, 2.3, .2), -90): stairs_open((0, 0, 0), 2.9, .85, zc, 9)
    # millstones driven by the gear, hopper, sieve, flour
    with at((1.75, 0, fl)):
        lathe(WD, [(.62, 0), (.62, .34), (.001, .34)], n=14, tint=1.4, sm=20); lathe(ROCK, [(.5, .34), (.5, .52), (.001, .52)], n=16, tint=GREY, sm=25); lathe(ROCK, [(.49, .53), (.49, .74), (.12, .74), (.1, .66), (.001, .66)], n=16, tint=GREY * .9, sm=25); rod((0, 0, .7), (0, 0, 2.5), .06, WD, tint=1.5); lathe(PWH, [(.6, .345), (.52, .39), (.5, .36)], n=14, tint=1.15); cbox(-.6, .6, -.6, .6, 0, .75); [box(x - .035, x + .035, y - .035, y + .035, .34, 1.5, WD, tint=1.5) for x in (-.56, .56) for y in (-.3, .3)]; [box(-.6, .6, y - .03, y + .03, 1.38, 1.46, WD, tint=1.5) for y in (-.3, .3)]
        with at((0, 0, 1.35)): grid(WD, [[(-.32 * k, -.32 * k, z), (.32 * k, -.32 * k, z), (.32 * k, .32 * k, z), (-.32 * k, .32 * k, z)] for k, z in ((.3, -.35), (1, .1), (.9, .1), (.25, -.3))], wrap=True, sm=0, tint=1.7)
        lathe(WD, [(.34, 2.05), (.34, 2.2), (.001, 2.2)], n=12, tint=1.3, sm=20); [box(.34 * math.cos(t) - .03, .34 * math.cos(t) + .03, .34 * math.sin(t) - .03, .34 * math.sin(t) + .03, 2.0, 2.24, WL, ch=0, tint=1.1) for t in np.arange(8) / 8 * 6.283]
    seat(1, (.7, -.25, fl), -90 + 180, 'millstone', 'work'); tubbase = tub((.6, -2.1, fl), .42, .3); lathe(PWH, [(.38, .22), (.2, .3), (.001, .33)], (.6, -2.1, fl), n=12, tint=1.2); seat(2, (.0, -2.1, fl), 90 + 0, 'sieve', 'work'); rice_bags((3.2, -2.45, fl), 4); rice_bags((3.4, 2.2, fl), 3, 90)
    irori((.0 - .0 + .1, 1.75, fl), .8, .8, zc - fl - .1); [zabuton((.1 + a, 1.75 + b, fl), 0, .5, 'straw', (.95, .85, .66), .07) for a, b in ((-.75, 0), (.85, 0), (0, -.85))]; seat(3, (-.65, 1.75, fl + .06), -90 + 180, 'meal'); seat(4, (.95, 1.75, fl + .06), -90, 'meal'); seat(5, (.1, .9, fl + .06), 180, 'tea'); kamado((-3.4, -2.0 + .1, .2), 90, 1.2, .65) if 0 else None; shelf((-3.35, 2.8, .2), 0, 1.1, .3, seed=8); jar((-3.6, 2.2, .2), .22, .55); basket((-1.2, -2.5, .2), .24, .28); seat(1, (.1, 2.45, fl), 0, 'hearth', 'cook')
    andon((-.6, -2.6, fl), i=2); andon((3.6, 1.2, fl), i=3); room((0, 0, 1.55), (X, Y, 1.4), 1); chime((1.0, -Y - .5, 2.55), 1, 4)
    zl = zc + .2; [futon((.2 + 1.2 * i, .4, zl), 180, .9, 1.8, m, t) for i, (m, t) in enumerate((('fabric_indigo', 1.6), ('fabric_kotatsu', 1.)))]; [anchor(f'anchor_bed_{i + 1}', (.2 + 1.2 * i, .4, zl + .1), 180, use='futon') for i in range(2)]; andon((-.7, -.6, zl), i=4); [basket((-1.5, -.9 + .5 * i, zl), .2, .26) for i in range(2)]; room((0, 0, zl + 1.2), (2.9, 1.6, 1.2), 2)
from sites_hamlet import chime, clip as clip4


def rice_bags(o, n=3, rz=0):
    if S.lod: return
    with at(o, rz):
        for i in range(n):
            with at(((i % 2) * .05, .46 * (i % 2) + .23 * (i // 2) * 1., .36 * (i // 2)), rz=4 * (i % 3 - 1)): sweep('straw', [(-.4, 0, .19), (-.35, 0, .19), (0, 0, .2), (.35, 0, .19), (.4, 0, .19)], ring(1, 9), scale=[.1, .19, .21, .19, .1], tint=(.95, .86, .72)); [sweep('straw', [(a, .212 * math.cos(q), .2 + .212 * math.sin(q)) for q in np.linspace(0, 6.283, 9)], ring(.014, 4), tint=.55) for a in (-.2, .2)]
        cbox(-.42, .45, -.2, .68, 0, .38 + .34 * (n > 2))


def sluice_a():
    """plank flume on trestles, 6 m along local x, spout at +x"""
    z0, z1 = 1.2, 1.02
    for y, w, h, zz in ((0, .62, .05, -.24), (-.33, .05, .34, -.08), (.33, .05, .34, -.08)): beam((-3, y, z0 + zz), (3, y, z1 + zz), w, h, WD, tint=1.35 if h > .1 else .7, segs=1)
    cprism([(-3, -.36, z0 - .3), (3, -.36, z1 - .3), (3, .36, z1 - .3), (-3, .36, z0 - .3)], [(-3, -.36, z0 + .06), (3, -.36, z1 + .06), (3, .36, z1 + .06), (-3, .36, z0 + .06)])
    t = np.linspace(-3, 3, 9 if not S.lod else 2); zz = z0 + (z1 - z0) * (t + 3) / 6 - .07; G = [np.stack([t, np.full(len(t), y), zz + .012 * np.sin(t * 5 + y * 9)], 1) for y in (-.3, 0, .3)]; G = np.stack(G); P = np.array([(3.0, z1 - .07), (3.06, z1 - .08), (3.13, z1 - .12), (3.19, z1 - .19), (3.23, z1 - .28)])      # a short lip: the pieces are laid in a chain, a long fall hung under every joint as a blue board
    grid('glass_water_run', np.stack([np.stack([P[:, 0], np.full(5, y), P[:, 1]], 1) for y in (-.27, 0, .27)]), np.stack([np.stack([P[:, 0] * 0 + np.r_[0, .06, .13, .22, .32] + 6, np.full(5, y)], 1) for y in (-.27, 0, .27)]), sm=80, tint=1.3, ao=0); grid('glass_water_run', G, np.stack([G[..., 0] + 3, G[..., 1]], -1), sm=80, tint=1.1, ao=0)
    for x in (-2.4, 0, 2.4):
        z = z0 + (z1 - z0) * (x + 3) / 6 - .3; [beam((x, s * .5, -.15), (x, s * .3, z + .55), .1, .1, WD, tint=1.25, segs=1) for s in (-1, 1)]; box(x - .06, x + .06, -.55, .55, z - .1, z, WD, tint=1.2); S.lod or box(x - .05, x + .05, -.42, .42, z + .36, z + .44, WD, tint=1.2); cbox(x - .08, x + .08, -.45, .45, -.1, z); S.lod or mound(x - .05, x + .05, -.4, .4, z + .44, .05, x)
    if S.lod: return
    for y in (-.33, .33):
        g = rnd('sl', y); loaf([(-2.9, y, z0 + .09), (-.4, y, z0 + .02)], .1, .07, seed=y); loaf([(.6, y, z0 - .02), (2.8, y, z1 + .1)], .1, .06, seed=y + 1)
        for x in np.arange(-2.8, 2.9, .3): L = .1 + .3 * g.random() ** 2; lathe(SN, [(.0008, -L), (.02, -L * .4), (.03, .01)], (x + .1 * g.random(), y * 1.05, z0 + (z1 - z0) * (x + 3) / 6 - .27), n=5, sm=80, tint=ICE)


# ------------------------------------------------------------------------------------------------ bridges (deck = 0)
def bridge_wood_a():
    """arched trestle bridge, 14 m along y, posts standing in the stream"""
    L = 7.; z = lambda y: .55 * (1 - (np.asarray(y) / L) ** 2) + .0
    for x in (-1.05, 0, 1.05):
        y = np.linspace(-L, L, 13 if not S.lod else 5); sweep(WD, np.stack([np.full(len(y), x), y, z(y) - .24], 1), [(-.13, -.16), (.13, -.16), (.13, .16), (-.13, .16)], sm=15, tint=1.1)
    n = 46 if not S.lod else 8
    for i in range(n):
        a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n; g = rnd('bw', i); m = (a + b) / 2; al = math.degrees(math.atan2(float(z(b) - z(a)), b - a)); tn = np.multiply((1.5, 1.36, 1.24), .75 + .45 * g.random())
        with at((0, m, float(z(m))), rx=al): box(-1.38 - .04 * g.random(), 1.38 + .04 * g.random(), -(b - a) / 2 + .006, (b - a) / 2 - .006, -.075, 0, WD, tint=tn, ch=.012, sides='trbl')
    yy = np.linspace(-L, L, 7); cslab(np.array([[(s * 1.4, y, float(z(y))) for y in yy] for s in (1, -1)]), .4)
    for y in (-4.5, 0, 4.5):
        zz = float(z(y)) - .4; box(-1.6, 1.6, y - .15, y + .15, zz - .28, zz, WD, tint=1.05, col=True)
        for sg in (-1, 1): beam((sg * 1.45, y, -3.4), (sg * 1.1, y, zz - .2), .26, .26, WD, up=(0, 1, 0), tint=1.0, segs=2); cbox(sg * 1.3 - .16, sg * 1.3 + .16, y - .14, y + .14, -3.4, zz - .2); S.lod or lathe(SN, [(.24, -1.75), (.3, -1.66), (.22, -1.58)], (sg * 1.29, y, 0), n=8, sm=80, tint=(.85, .95, 1.05))
        S.lod or [beam((-1.4, y + .05, -2.6 if s > 0 else -.8), (1.4, y + .05, -.8 if s > 0 else -2.6), .1, .16, WD, tint=1.0, segs=1) for s in (-1, 1)]
    for sg in (-1, 1):
        ps = np.linspace(-L + .15, L - .15, 7)
        for i, y in enumerate(ps):
            zz = float(z(y)); h = 1.0 if i not in (0, 6) else 1.15; box(sg * 1.26 - .075, sg * 1.26 + .075, y - .075, y + .075, zz - .35, zz + h, WD, tint=1.2, col=False)
            if i in (0, 3, 6): finial((sg * 1.26, y, zz + h - .02))
            else: S.lod or mound(sg * 1.26 - .07, sg * 1.26 + .07, y - .07, y + .07, zz + h, .07, y)
        y = np.linspace(-L + .1, L - .1, 9 if not S.lod else 4)
        for h, t in ((.86, .055), (.5, .045)): sweep(WD, np.stack([np.full(len(y), sg * 1.26), y, z(y) + h], 1), [(-t * .9, -t), (t * .9, -t), (t * .9, t), (-t * .9, t)], sm=20, tint=1.3)
        P = np.stack([np.full(len(y), sg * 1.26), y, z(y) + .91], 1); loaf(P[: len(y) // 2 + 1], .12, .07, seed=sg); loaf(P[len(y) // 2 + 1:], .12, .06, seed=sg + 3) if len(P[len(y) // 2 + 1:]) > 1 else None
        for a, b in zip(yy, yy[1:]): cprism([(sg * 1.26 - .06, a, float(z(a)) - .1), (sg * 1.26 + .06, a, float(z(a)) - .1), (sg * 1.26 + .06, b, float(z(b)) - .1), (sg * 1.26 - .06, b, float(z(b)) - .1)], [(sg * 1.26 - .06, a, float(z(a)) + .94), (sg * 1.26 + .06, a, float(z(a)) + .94), (sg * 1.26 + .06, b, float(z(b)) + .94), (sg * 1.26 - .06, b, float(z(b)) + .94)])
        S.lod or snowlane(sg * .78, sg * 1.2, yy, z, sg)
def snowlane(x0, x1, yy, z, seed, h=.09):
    """snow left along the sides of a deck, trodden away in the middle"""
    x0, x1 = min(x0, x1), max(x0, x1); y = np.linspace(yy[0] + .1, yy[-1] - .1, max(6, round((yy[-1] - yy[0]) / .5))); inner = .22 * wob(y * 1.3, seed, seed); a = x0 + inner * (seed < 0) * 0 + (inner if x0 > 0 else 0); b = x1 + (inner if x1 < 0 else 0); s = [(0, -.01), (.12, .75), (.5, 1), (.88, .75), (1, -.01)]; hh = h * (1 + .4 * wob(y * .9, 3, seed + 4)); grid(SN, [np.stack([a + (b - a) * u, y, z(y) + hh * k], 1) for u, k in s], sm=80, ao=.6, flip=False) if 0 else grid(SN, np.stack([np.stack([a + (b - a) * u, y, z(y) + hh * k], 1) for u, k in s], 1), sm=80, ao=.6)


def bridge_log_a():
    for i, x in enumerate((-.62, -.2, .22, .63)):
        g = rnd('bl', i); r = .2 + .03 * g.random(); y = np.linspace(-5 + .3 * g.random(), 5 - .3 * g.random(), 6 if not S.lod else 3); P = np.stack([x + .05 * np.sin(y * .7 + i), y, -r - .03 * g.random() + .03 * np.sin(y * .5 + i)], 1); sweep('bark_a', P, ring(1, 8 if not S.lod else 5), scale=np.linspace(r * 1.08, r * .92, len(y)), sm=60, tint=1.35, cap=WL) if 0 else (sweep('bark_a', P, ring(1, 8 if not S.lod else 5), scale=np.linspace(r * 1.08, r * .92, len(y)), sm=60, tint=1.4))
        for q, s in ((P[0], -1), (P[-1], 1)): S.lod or _disc(WL, q + A(0, s * .012, 0), r * .92, s)
    cslab(np.array([[(.84, y, 0) for y in (-5, 0, 5)], [(-.84, y, 0) for y in (-5, 0, 5)]]), .4)
    for y in (-4., 0., 4.): S.lod or [sweep('straw', [(-.86, y + q, -.2), (-.6, y + q, .03), (0, y + q, .035), (.6, y + q, .03), (.88, y + q, -.2), (.6, y + q, -.44), (-.6, y + q, -.44), (-.86, y + q, -.2)], ring(.022, 5), tint=.7) for q in (-.05, 0, .05)]
    for sg in (-1, 1): [post(sg * .82, y, -1.0, .75 if y else .72, .05, 1.3, col=False) for y in (-4.6, 4.6)]; 
    post(-.84, 0, -.4, .74, .045, 1.3, col=False); rod((-.84, -4.6, .68), (-.84, 4.6, .68), .035, WD, n=6, tint=1.6); cbox(-.9, -.8, -4.6, 4.6, .62, .72); S.lod or [snowlane(a, b, (-4.8, 4.8), lambda y: 0 * np.asarray(y) - .03, s, .12) for a, b, s in ((.4, .82, 1), (-.82, -.55, -1))]
def _disc(mat, c, r, s, n=8):
    a = np.arange(n) / n * 2 * math.pi; V = np.stack([c[0] + r * np.cos(a), np.full(n, c[1]), c[2] + r * np.sin(a)], 1); T = np.array([(0, i, i + 1) for i in range(1, n - 1)]); e = np.cross(V[1] - V[0], V[2] - V[0]); add(mat, V, T if e[1] * s > 0 else T[:, ::-1], sm=0, tint=(1.2, 1.05, .9))


def plk(i, n, L, w, t=.055, tint=(1.6, 1.5, 1.42), sag=lambda y: 0., gap=.025, seed='pk', lash=False):
    """one plank of a walkway along y"""
    a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n; g = rnd(seed, i); m = (a + b) / 2; al = math.degrees(math.atan2(float(sag(b)) - float(sag(a)), b - a)); q = .07 * (g.random(4) - .5)
    with at((q[0], m, float(sag(m))), rz=q[1] * 40, rx=al + q[2] * 25, ry=q[3] * 18): box(-w + q[1], w + q[2], -(b - a) / 2 + gap / 2, (b - a) / 2 - gap / 2, -t, 0, WD, tint=np.multiply(tint, .7 + .5 * g.random()), ch=.01); (lash and not S.lod and not S.mid) and [box(s * (w - .1) - .02, s * (w - .1) + .02, -(b - a) / 2, (b - a) / 2, -t - .01, .012, 'straw', tint=.7, ch=0) for s in (-1, 1)]


def bridge_plank_a():
    """narrow gangway of the narrows, 20 m, one gap (gap_1 = the three planks laid by the player)"""
    n = 60 if not S.lod else 20; miss = {31, 32, 33, 34} if not S.lod else {10, 11}
    for i in range(n): i in miss or plk(i, n, 10., .72)
    k = 60; 
    with node('gap_1', (0, 0, 0)): S.lod, S.mid = 0, False; [plk(i, k, 10., .74, tint=(1.5, 1.2, .9), seed='new') for i in (31, 32, 33, 34)]
    ya, yb = -10 + 20 * 31 / 60, -10 + 20 * 35 / 60
    for sg in (-1, 1): sweep(WD, [(sg * .5, y, -.13) for y in (-10, -3.4, ya + .05)], ring(.075, 6), sm=60, tint=1.3); sweep(WD, [(sg * .5, y, -.13) for y in (yb - .05, 5, 10)], ring(.075, 6), sm=60, tint=1.3)
    cbox(-.72, .72, -10, ya, -.2, 0); cbox(-.72, .72, yb, 10, -.2, 0)
    for y in (-8.5, -5, -1.8, 3, 6, 9): [post(sg * .62, y, -2.6, .1 + (.85 if (sg > 0) == (y > 0) or abs(y) > 8 else 0), .065, 1.2) for sg in (-1, 1)]; box(-.75, .75, y - .05, y + .05, -.3, -.19, WD, tint=1.1)
    for sg, a, b in ((-1, -8.5, -1.8), (1, 3, 9)): rope((sg * .62, a, .88), (sg * .62, b, .88), .12); S.lod or [shide((sg * .62, a + (b - a) * t, .88 - .12 * 4 * t * (1 - t)), .16, 90) for t in (.3, .7)]
    S.lod or [snowlane(a, b, q, lambda y: 0 * np.asarray(y), s, .08) for a, b, q, s in ((.35, .7, (-9.8, -3), 1), (-.7, -.42, (3, 9.6), -1), (.4, .7, (5.5, 9.7), 2))]


def boardwalk_a():
    n = 20 if not S.lod else 5; [plk(i, n, 3., .82, seed='bdw', gap=.035) for i in range(n)]; cbox(-.84, .84, -3, 3, -.22, 0)
    for sg in (-1, 1): sweep(WD, [(sg * .6, -3, -.13), (sg * .6, 3, -.13)], ring(.07, 6), sm=60, tint=1.2); [post(sg * .7, y, -1.2, .02 + .16 * (y < 0), .06, 1.2, col=False) for y in (-2.3, 1.2)]
    S.lod or (snowlane(.42, .82, (-2.9, 2.9), lambda y: 0 * np.asarray(y), 1, .08), snowlane(-.8, -.6, (-1.4, 2.9), lambda y: 0 * np.asarray(y), -1, .06), [grass_tuft((sg * .95, y, -.4), .6, 7) for sg, y in ((-1, -1.), (1, .4), (-1, 2.2))])


def rope_bridge_a():
    """36 m hanging bridge: ends at height 0, sag 1.4, two planks missing, straw rope with paper streamers at the two gates"""
    L = 17.6; sag = lambda y: -1.4 * (1 - (np.asarray(y, float) / L) ** 2); n = 118 if not S.lod else 44; miss = {40, 77} if not S.lod else set()
    for i in range(n): i in miss or plk(i, n, L, .8, .05, sag=sag, gap=.06, lash=True)
    yy = np.linspace(-L, L, 15 if not S.lod else 9)
    for sg in (-1, 1):
        for x, dz, r in ((sg * .62, -.09, .045), (sg * .9, 1.02, .05)): h = 0; sweep('straw', np.stack([np.full(len(yy), x), yy, sag(yy) + dz + h], 1), ring(r, 6 if not S.lod else 4), sm=60, tint=(.62, .6, .57))
        [sweep('straw', [(sg * .9, e * (L - .02), 1.02), (sg * .93, e * (L + .16), 1.06), (sg * 1.0, e * (L + .35), 1.12)], ring(.05, 6), sm=60, tint=(.62, .6, .57)) for e in (-1, 1)]; S.lod or [sweep('straw', [(sg * .87, e * (L - .02), .52), (sg * 1.0, e * (L + .35), .6)], ring(.026, 5), sm=60, tint=(.62, .6, .57)) for e in (-1, 1)]
        S.lod or sweep('straw', np.stack([np.full(len(yy), sg * .87), yy, sag(yy) + .52], 1), ring(.026, 5), sm=60, tint=(.62, .6, .57))
        for i, y in enumerate(np.linspace(-L + .6, L - .6, 41 if not S.lod else 13)): z = float(sag(y)); rod((sg * .66, y, z - .08), (sg * .9, y, z + 1.04), .016 if not S.lod else .02, 'straw', n=4, tint=.75, caps=False)
        S.lod or [loaf([(sg * .9, a, float(sag(a)) + 1.06), (sg * .9, (a + b) / 2, float(sag((a + b) / 2)) + 1.06), (sg * .9, b, float(sag(b)) + 1.06)], .09, .06, seed=a) for a, b in ((-14, -10.5), (-6, -3), (2, 5.5), (9, 13))]
    q = np.linspace(-L, L, 13); cslab(np.array([[(.82, y, float(sag(y))) for y in q], [(-.82, y, float(sag(y))) for y in q]]), .16)
    for sg in (-1, 1):
        for a, b in zip(q, q[1:]): za, zb = float(sag(a)), float(sag(b)); cprism([(sg * .9 - .05, a, za - .1), (sg * .9 + .05, a, za - .1), (sg * .9 + .05, b, zb - .1), (sg * .9 - .05, b, zb - .1)], [(sg * .9 - .05, a, za + 1.05), (sg * .9 + .05, a, za + 1.05), (sg * .9 + .05, b, zb + 1.05), (sg * .9 - .05, b, zb + 1.05)])
    for e in (-1, 1):
        with at((0, e * (L + .35), 0), rz=0 if e < 0 else 180):
            box(-1.2, 1.2, -.55, .5, -1.0, 0, ROCK, ch=.06, tint=GREY * .8, col=True)
            for sg in (-1, 1):
                sweep(WD, [(sg * 1.05, 0, -1.3), (sg * 1.02, 0, .5), (sg * 1.0, 0, 2.2)], ring(1, 8), scale=[.17, .155, .13], sm=60, tint=1.2); cbox(sg * 1.03 - .15, sg * 1.03 + .15, -.15, .15, -1, 2.2); S.lod or [lathe('straw', [(.16, z), (.2, z + .05), (.2, z + .22), (.155, z + .27)], (sg * 1.03, 0, 0), n=9, tint=.7) for z in (.95,)]; mound(sg * 1.0 - .12, sg * 1.0 + .12, -.12, .12, 2.2, .1, sg)
                rod((sg * 1.05, 0, 1.12), (sg * 1.25, -.9 + .0, -.4), .05, 'straw', n=6, tint=(.62, .6, .57)); S.lod or (rod((sg * 1.26, -.93, -.6), (sg * 1.24, -.86, .02), .07, WD, n=6, tint=1.1), loaf([(sg * 1.02, -.5, 0), (sg * 1.02, .4, 0)], .22, .1, seed=sg * 3 + e))
            beam((-1.35, 0, 1.98), (1.35, 0, 1.98), .13, .16, WD, tint=1.25); loaf([(-1.3, 0, 2.05), (1.3, 0, 2.05)], .15, .1, seed=e, over=.02)
            t = np.linspace(-1, 1, 11 if not S.lod else 4); sweep('straw', np.stack([t * 1.02, 0 * t - .14, 1.86 - .2 * (1 - t * t)], 1), ring(1, 7), scale=.045 + .045 * (1 - t * t), sm=60, tint=(.95, .85, .66)); [shide((x, -.18, 1.68 - .02 * abs(x)), .24) for x in (-.66, -.22, .22, .66)]; S.lod or [sheaf((x, -.14, 1.72), .36, .04) for x in (-.44, 0, .44)]


# ------------------------------------------------------------------------------------------------ hot spring
TOP = -.12        # the water, almost at the brim: a bather on the step (-.63) has it at the chest
# The land is dug on a grid of one metre and its snowy slopes reach into the corners of the pools: heights around each pool (m from the brim; rows = z, columns = x, one per metre), after public/field.bin.
# The bed of the pool rises over them. If a pool moves, or its hollow is dug wider, read them again (or drop them).
LAND = {'a': (.3, ((0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, -.15, -1.20, -1.20, -1.20, -1.20, -.99, 0, 0), (0, 0, -.77, -1.20, -1.20, -1.20, -1.20, -1.20, -1.20, -.43, 0), (0, -.18, -1.20, -1.20, -1.20, -1.20, -1.20, -1.20, -1.20, -.18, 0), (0, -.43, -1.20, -1.20, -1.20, -1.20, -1.20, -1.20, -.77, 0, 0), (0, 0, -.99, -1.20, -1.20, -1.20, -1.20, -.15, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))),
        'b': (0, ((0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, -1.20, -1.20, -1.20, 0, 0, 0), (0, 0, -1.06, -1.20, -1.20, -1.20, -1.06, 0, 0), (0, 0, 0, -1.20, -1.20, -1.20, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0)))}
def _land(k, P):
    yaw, h = LAND[k]; h = np.array(h); r = len(h) // 2; x, z = P[..., 0], -P[..., 1]; c, s = math.cos(yaw), math.sin(yaw); u, v = np.clip(c * x + s * z + r, 0, 2 * r - .001), np.clip(-s * x + c * z + r, 0, 2 * r - .001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    A_, B_, C_, D_ = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]      # the ground is two triangles per cell, folded along either diagonal: take the higher of the two
    return np.maximum(np.where(a > b, A_ + (B_ - A_) * a + (D_ - B_) * b, A_ + (C_ - A_) * b + (D_ - C_) * a), np.where(a + b < 1, A_ + (B_ - A_) * a + (C_ - A_) * b, D_ + (C_ - D_) * (1 - a) + (B_ - D_) * (1 - b)))
def _pool(rx, ry, seed, n, rim=.42, step=None, depth=1.15, land=None):
    """hollow of wet rock; the terrain is lower than the bottom here (the pool brings its own bed)"""
    k = n if not S.lod else 28; a = np.arange(k) / k * 2 * math.pi; w = 1 + .07 * np.sin(a * 3 + seed) + .05 * np.sin(a * 5 + seed * 2); ex = 2.6; q = (np.abs(np.cos(a)) ** ex + np.abs(np.sin(a)) ** ex) ** (-1 / ex); R = lambda f, z: np.stack([rx * q * w * f * np.cos(a), ry * q * w * f * np.sin(a), np.full(k, z)], 1)
    F = lambda d: (min(rx, ry) - d) / min(rx, ry); bed = np.stack([R(F(d), z) for d, z in ((1.2, -depth), (.95, -depth + .02), (.92, -.9), (.9, -.7), (.84, -.63), (.73, -.6), (.62, -.61), (.52, -.6), (.42, -.62), (.37, -.46), (.32, -.3), (.26, -.19), (.2, -.09), (.11, .07))]); bed[1:-1, :, 2] = np.maximum(bed[1:-1, :, 2], np.minimum(_land(land, bed[1:-1]) + .09, .07))
    sh = .30 + .13 * np.sin(bed[..., 0] * 5.3 + seed) * np.sin(bed[..., 1] * 6.1 + 2) + .09 * np.sin(bed[..., 0] * 13 + bed[..., 1] * 11); sh = sh * np.where(bed[..., 2] > TOP, .5, 1.)      # black where the water laps, above the line
    grid(WSTONE, bed, wrap=True, sm=50, tint=sh[..., None] * A(1., 1.03, .98), flip=True); r_ = R(F(1.2), -depth); water(WSTONE, r_[:, :2], -depth); 
    # Open water. The engine dusts every opaque upward face with snow, 'water_hot' included: a pool in the open air is made of clear sheets instead (glass_*: no dusting, sky and lamps mirrored),
    # one above the other, so that whatever stands in it sinks into dark green with depth. Upper sheet rippled.
    for i, z in enumerate((TOP, TOP - .07, TOP - .17, TOP - .30)[:4 - S.lod]):
        e = F(.11 + .21 * (.07 - z) / .37 + .012 if z > -.3 else .32 + .1 * (-.3 - z) / .32 + .012); us = np.linspace(.02, 1, 2 if i or S.lod else 15); P = np.stack([R(e * u, z) for u in us])
        if not i: x, y = P[..., 0], P[..., 1]; P[..., 2] += .008 * np.sin(x * 9.1 + 1.6 * np.sin(y * 3.3 + seed)) * np.sin(y * 7.7 + 1.3 * np.sin(x * 2.9)) + .005 * np.sin(x * 15 - y * 11 + 2 * np.sin(x * 4.1 + y * 2.)) if len(us) > 2 else 0
        grid('glass_water_hot', P, wrap=True, sm=80, ao=0, flip=True)
    grid(ROCK, [R(1.02, -.3), R(1.0, .04), R(F(.1), .07)], wrap=True, sm=30, tint=GREY * .5)
    # collision: bed, seat step, rim
    m = 12; aa = np.arange(m) / m * 2 * math.pi; qq = (np.abs(np.cos(aa)) ** ex + np.abs(np.sin(aa)) ** ex) ** (-1 / ex); ww = 1 + .07 * np.sin(aa * 3 + seed) + .05 * np.sin(aa * 5 + seed * 2); P = lambda f, z, i: (rx * qq[i % m] * ww[i % m] * f * math.cos(aa[i % m]), ry * qq[i % m] * ww[i % m] * f * math.sin(aa[i % m]), z)
    cprism([P(F(.9), -depth - .3, i) for i in range(m)], [P(F(.9), -depth, i) for i in range(m)])
    for i in range(m): j = i + 1; f = lambda c, d, z0, z1: cprism([P(c, z0, i), P(d, z0, i), P(d, z0, j), P(c, z0, j)], [P(c, z1, i), P(d, z1, i), P(d, z1, j), P(c, z1, j)]); f(F(.95), F(.35), -depth - .3, -.64); f(F(.34), 1.0, -depth - .3, .1 if not (step and abs((aa[i] + math.pi / m - step + math.pi) % (2 * math.pi) - math.pi) < .5) else .02)
    g = np.random.default_rng(seed); L = 2 * math.pi * math.sqrt((rx * rx + ry * ry) / 2); t = 0.
    while t < 2 * math.pi - .12:       # rim of boulders, wet towards the water, snow on their backs
        r = (.2 + .24 * g.random()) if not S.lod else .5; st = r * 1.7 * 2 * math.pi / L; c = t + st / 2; t += st; i = c / (2 * math.pi) * k; i0 = int(i) % k; u = i - int(i); p = R(F(.08), 0)[i0] * (1 - u) + R(F(.08), 0)[(i0 + 1) % k] * u
        if step is not None and abs((c - step + math.pi) % (2 * math.pi) - math.pi) < .42: continue
        rock((p[0], p[1], -.22), r, (1.15, .95, .62 + .25 * g.random()), int(g.random() * 999), GREY * (.62 + .25 * g.random()), n=8 if not S.lod else 5, snow=.06 if g.random() < .22 and r > .3 else 0, rz=c)
    if step is not None:       # flat stones to go in
        for d, z, s in ((-.25, .1, 1.), (.38, -.06, .85), (.85, -.34, .8)):
            p = R(F(d), z)[int(round(step / (2 * math.pi) * k)) % k]; box(p[0] - .55 * s, p[0] + .55 * s, p[1] - .3, p[1] + .3, z - .25, z, ROCK if z > 0 else WSTONE, ch=.05, tint=GREY * (.75 if z > 0 else .4), col=True)
def _steam(at_):
    """vapour: the engine raises a plume of smoke, pale as mist, over every anchor_smoke*; anchor_steam stays for whoever draws better steam"""
    for i, (x, y) in enumerate(at_): anchor(f'anchor_smoke_{i + 1}', (x, y, TOP - .05))
    anchor('anchor_steam', (0, 0, TOP))
def lantern_small(x, y, i, z=0, h=.9):
    """low stone lantern"""
    with at((x, y, z)):
        for q, r, z0, z1 in ((4, .24, -.2, .12), (6, .1, .1, h * .55), (6, .2, h * .55, h * .63)): lathe('stone_block', [(r * 1.05, z0), (r, z1), (.001, z1)], n=q if q > 4 else 8, sm=15, tint=1.05)
        [box(a - .025, a + .025, b - .025, b + .025, h * .62, h * .86, 'stone_block', ch=0) for a in (-.12, .12) for b in (-.12, .12)]; box(-.085, .085, -.085, .085, h * .63, h * .85, 'glow_paper', ch=0, tint=(1, .72, .42), ao=0); lathe('stone_block', [(.28, h * .85), (.27, h * .9), (.08, h * 1.06), (.001, h * 1.07)], n=6, sm=15); mound(-.2, .2, -.2, .2, h * .97, .1, x); cbox(-.18, .18, -.18, .18, -.2, h); lamp(i, (0, -.25, h * .75), 5.5, .7)
def onsen_pool_a():
    st = -math.pi / 2; _pool(4.4, 2.95, 3, 72, step=st, land='a'); [anchor(f'anchor_sit_{i + 1}', p, r, use='bath', water=.51) for i, (p, r) in enumerate((((-2.6, 1.75, -.63), 0), ((.3, 2.2, -.63), 0), ((2.9, .9, -.63), -60)))]; _steam([(-2.7, -.9), (-1.6, 1.1), (-.3, -.4), (.9, 1.3), (1.7, -1.2), (2.9, .3)]); seat(1, (1.6, -3.7, 0), 180, 'pool', 'stand')
    # bamboo spout
    if not S.lod: post(3.7, 2.1, -.2, .95, .06, 1.2, col=False); rod((4.1, 2.35, .92), (3.05, 1.7, .72), .05, 'tatami', n=7, tint=(.6, .66, .5)); P = np.array([(3.05, 1.7, .71), (2.93, 1.63, .64), (2.86, 1.58, .4), (2.82, 1.56, TOP)]); sweep('glass_water_run', P, ring(1, 5), scale=[.03, .032, .03, .045], sm=80, tint=1.7, ao=0); tub((-1.4, -3.1, .08), .17, .16); tray((1.5, .5, TOP + .005)); bottle((1.45, .5, TOP + .03), .2, .04); cup((1.6, .52, TOP + .03))
    lantern_small(-3.9, -2.75, 1) if 0 else lantern_small(3.9, -2.6, 1, 0, 1.0)
def onsen_pool_b():
    _pool(2.4, 1.9, 8, 48, step=-math.pi / 2, land='b'); anchor('anchor_sit_1', (-.9, .75, -.63), -20, use='bath', water=.42); _steam([(-1.1, -.3), (.2, .7), (1.1, -.5)]); S.lod or tub((.9, -2.0, .08), .16, .15)


def bathhouse_a():
    X, Y, zt = 6.0, 3.6, 3.05; fl = .5; xm = -.4; I = not S.mid
    footing(-X - .1, X + .1, -Y - .1, Y + .1, .3, seed=9)
    d1, d2 = -4.2, 2.1
    shell(X, Y, .28, zt, holes={0: [(d1, d1 + 1.8, fl, fl + 2.2), (d2, d2 + 1.8, fl, fl + 2.2)]}, wins={0: [(-1.6, 1.3, 1.5, 2.4)], 1: [(-2.2, 2.2, 1.6, 2.4)], 3: [(-1.6, 1.4, 1.4, 2.4)], 2: [(-4.6, -1.6, 1.6, 2.4), (1.6, 3.2, 1.4, 2.4)]}, skipin=not I, tint=1.3, tin=(2.1, 1.7, 1.32))
    doorway(1, d1, fl, -Y, 1.72, th=.14); doorway(2, d2, fl, -Y, 1.72, th=.14); noren(d1 - .02, d1 + 1.82, 1.72, 2.72, -Y - .14, 4, 'fabric_indigo'); noren(d2 - .02, d2 + 1.82, 1.72, 2.72, -Y - .14, 4, 'fabric_red')
    rustic_gable((0, 0, 0), 0, X + .9, Y + 1.75, 2.72, 3.35, over=1.75, verge=.85, seed=21, tint=(1.3, 1.16, 1.06), mat='bark_a', T=.28, line=(.35, .3), slides=(((2.6, .8, .55),), ((-2.8, .9, .6),)), zb=zt - .05, inn=None, poles=(.16, .4, .62), ice=16)
    # veranda with posts, benches, big lanterns
    deck(-X, X, -Y - 1.25, -Y + .02, fl, 'x', .2, .05, 1.4); cbox(-X, X, -Y - 1.25, -Y, -.3, fl); box(-X, X, -Y - 1.22, -Y - 1.12, fl - .24, fl - .05, WD, tint=1.1); [post(x, -Y - 1.15, -.1, 2.78, .1, 1.25, square=True) for x in (-X + .1, -2., 1.6, X - .1)]; box(-X - .3, X + .3, -Y - 1.25, -Y - 1.05, 2.66, 2.86, WD, tint=1.2)
    for x in (d1 + .9, d2 + .9): step_stone(x, -Y - 1.6, 1.9, .65, -.4, .22, .05, x)
    bench((-.5, -Y - .35, fl), 0, 2.2, .45, .42, 1.5, cloth='fabric_red'); seat(1, (-1.0, -Y - .4, fl + .42), 0, 'tea'); seat(2, (.2, -Y - .4, fl + .42), 0, 'tea'); S.lod or [chochin((x, -Y - 1.0, 2.5), .19, .54, (1, .78, .5), anchor_i=i + 1) for i, x in enumerate((-2.35, 1.9))]; S.lod or [tub((4.6 + .42 * i, -Y - .4, fl), .18, .2) for i in range(3)]; S.lod or kanji_board((-.15, -Y - .1, 2.62)); chime((X - .5, -Y - .9, 2.45), 1, 6); lamp(9, (-3.3, -Y + .5, 1.9), 4, .4) if 0 else None
    # smoke and steam vent on the ridge
    with at((2.4, 0, 6.0)): shell_vent()
    anchor('anchor_steam', (2.4, 0, 6.6)); anchor('anchor_smoke', (-4.3, 1.5, 5.6))
    if S.lod or not I: return
    xi, yi = X - .14, Y - .14; cbox(-X, X, -Y, Y, -.2, fl); boards(-xi, xm, -yi, yi, fl, 'x', .26, tint=(1.35, 1.18, 1.0)); flat('stone_paving', xm, xi, -yi, yi, fl, tint=(1.5, 1.32, 1.16))
    zc = zt - .06; flat(WD, -xi, xi, -yi, yi, zc, down=True, tint=(2.1, 1.72, 1.36)); cbox(-X, X, -Y, Y, zc, zc + .15); [log((x, -yi, zc - .14), (x, yi, zc - .14), .12, .01, 1.4) for x in (-4.2, -2.3, 1.2, 2.9, 4.6)]
    # partition with a noren between the changing room and the baths
    with at((0, 0, 0), rz=90):
        wall(-yi, yi, fl, zc, -xm - .07, .14, 'plaster_white', WD, holes=[(-1.9, -.1, fl, fl + 2.2)], tint=OT_, tint_in=(2.1, 1.7, 1.32)); [box(y - .07, y + .07, -xm - .11, -xm + .11, fl, zc, WD, tint=1.3) for y in (-yi + .07, -1.97, -.03, 1.7, yi - .07)]; box(-1.97, -.03, -xm - .1, -xm + .1, fl + 2.2, fl + 2.34, WD, tint=1.3); noren(-1.9, -.1, 1.9, 2.7, -xm - .13, 3, 'fabric_indigo', False)
    # changing room: baskets on shelves, counter, hearth, keeper's futon
    shelf((-xi + .02, .8, fl), 90, 2.4, .42, (.05, .5, .95), 1.4, fill=False, seed=2); [basket((-xi + .28, .0 + .75 * i, fl + z), .19, .16) for i in range(3) for z in (.08, .53, .98)]; tatami(-4.7, -1.0, .5, yi, fl + .05); kotatsu((-2.2, 1.55, fl + .05), 0, 1.0) if 0 else irori((-3.4, 1.6, fl + .06), .8, .8, zc - fl - .2); [zabuton((-3.4 + a, 1.6 + b, fl + .05), 0, .5) for a, b in ((0, -.85), (.85, 0))]; seat(3, (-3.4, .75, fl + .1), 180, 'meal'); seat(4, (-2.55, 1.6, fl + .1), 90, 'tea'); seat(1, (-3.4, 2.5, fl + .1), 0, 'hearth', 'cook'); futon((-1.45, 2.4, fl + .05), 180, .85, 1.75, 'fabric_indigo', 1.5); anchor('anchor_bed_1', (-1.45, 2.4, fl + .12), 180, use='futon')
    box(-1.75, -.6, -yi + .75, -yi + 1.2, fl, fl + .8, WD, tint=1.5, ch=.02, col=True); [bottle((-1.6 + .16 * i, -yi + .95, fl + .8), .22) for i in range(3)]; seat(1, (-1.15, -yi + .4, fl), 180, 'counter', 'work') if 0 else seat(1, (-1.15, -yi + 1.65, fl), 0, 'counter', 'work'); scroll((-3.6, yi - .03, 2.5), 0, .5, 1.2, 'sun'); andon((-1.0, -yi + .95, fl + .8), 0, .2, .4, i=3); andon((-5.4, -2.9, fl), i=4); room((-3.2, 0, 1.8), (2.75, Y, 1.4), 1)
    # baths
    tubbig((2.0, 1.9, fl), 2.3, 1.5, .62); tubbig((4.75, 1.9, fl), 1.7, 1.5, .62); [anchor(f'anchor_steam_{i + 2}', (x, 1.9, fl + .6)) for i, x in enumerate((2., 4.75))]; seat(5, (1.5, 2.2, fl + .15), 0, 'bath'); seat(6, (4.75, 2.2, fl + .15), 0, 'bath')
    [box(1.0 + .19 * i, 1.16 + .19 * i, .15, 1.1, fl + .03, fl + .06, WL, tint=HI, ch=.006) for i in range(24)]; [box(1.0, 5.55, y, y + .05, fl, fl + .03, WL, ch=0) for y in (.3, .9)]
    [box(x - .16, x + .16, -.75, -.5, fl + .2, fl + .24, WL, tint=HI, ch=.01) or [box(x + s * .13 - .015, x + s * .13 + .015, -.74, -.51, fl, fl + .2, WL, ch=0) for s in (-1, 1)] for x in (4.0, 4.8)]; [tub((x, -.95, fl), .15, .15) for x in (3.7, 4.5, 5.3)]; tub((.35, -2.8, fl), .3, .5, water=True); 
    for i in range(3): z = fl + .02 * i; box(5.2 - .02 * i, 5.75, -2.9 + .3 * i, -2.65 + .3 * i, fl, fl + .16, WL, tint=HI)
    [box(x, x + .5, yi - .04, yi - .005, 1.75, 1.95, PWH, tint=1.05) for x in (3.2,)]; andon((.2, 3.0, fl), i=5); andon((5.4, -3.1, fl), i=6); room((2.75, 0, 1.8), (3.2, Y, 1.4), 2)
OT_ = (1.05, 1., .95)
def kanji_board(p):
    x, y, z = p; box(x - .75, x + .75, y - .05, y, z - .2, z + .2, WL, tint=(1.2, .95, .72), ch=.012)
    for i in range(3): c = x - .3 + .3 * i; [sweep(WD, [(c + a * .09, y - .056, z + b * .1), (c + (a + d) * .09, y - .056, z + (b + e) * .1)], [(-.004, -.012), (.004, -.012), (.004, .012), (-.004, .012)], tint=.2) for a, b, d, e in ((-1, .6, 2, 0), (0, 1, 0, -2), (-.8, -.2, 1.6, .1), (-.9, -1, 1.8, .15))[: 3 + i % 2]]
def shell_vent():
    if S.lod: box(-.8, .8, -.45, .45, -.2, .5, WD, tint=1.1, ch=0)
    else: box(-.8, .8, -.42, .42, -.2, .5, WD, tint=.35, ch=0); [box(-.82, .82, s * .44 - .02, s * .44 + .02, z, z + .07, WD, tint=1.3) for s in (-1, 1) for z in (.02, .16, .3)]; [box(x - .05, x + .05, -.47, .47, -.2, .5, WD, tint=1.2) for x in (-.8, .8)]
    rustic_gable((0, 0, 0), 0, 1.05, .85, .42, .42, over=.35, verge=.2, wall=False, seed=2, mat='bark_a', tint=1.2, T=.14, line=(.05, .05), stones=0, poles=(), ice=0); cbox(-.8, .8, -.45, .45, -.2, .5)


# ------------------------------------------------------------------------------------------------ landing
def jetty_a():
    """deck = 0, shore end at y = 0, runs 14 m to the front"""
    with at((0, -7, 0)):
        n = 52 if not S.lod else 14; [plk(i, n, 7., .98, .06, seed='jt', gap=.02) for i in range(n)]; cbox(-1., 1., -7, 7, -.3, 0)
        for x in (-.8, .8): sweep(WD, [(x, -7, -.16), (x, 7, -.16)], [(-.07, -.1), (.07, -.1), (.07, .1), (-.07, .1)], sm=10, tint=1.05)
        for y in (-6.6, -3.4, -.2, 3.0, 6.0):
            for sg in (-1, 1): hi = .55 if (sg > 0) ^ (y > -4) else .12; post(sg * 1.02, y, -3.2, hi, .11, 1.15); S.lod or (mound(sg * 1.02 - .09, sg * 1.02 + .09, y - .09, y + .09, hi, .09, y), lathe(SN, [(.12, -1.05), (.2, -.98), (.12, -.92)], (sg * 1.02, y, 0), n=8, sm=80, tint=(.8, .92, 1.02)))
            box(-1.1, 1.1, y - .07, y + .07, -.42, -.26, WD, tint=1.05)
        S.lod or (snowlane(.55, .96, (-3.5, 6.8), lambda y: 0 * np.asarray(y), 1, .09), snowlane(-.95, -.7, (-6.5, 2), lambda y: 0 * np.asarray(y), -1, .07)); [rope((1.02, a, .4), (1.02, b, .4), .16, .025) for a, b in ((-3.4, -.2), (-.2, 3.), (3., 6.))]
        if not S.lod: coil((-.72, 1.6, .0)); basket((-.7, 4.6, 0), .24, .3); tub((-.68, 5.3, 0), .2, .26); sweep(WD, [(.85, -6.2, .3), (.4, -6.6, .9), (-.2, -7.4, 1.35), (-1.0, -8.4, 1.6)], ring(1, 5), scale=[.02, .017, .012, .006], sm=60, tint=1.5); lantern_post(-.95, -6.6, 1)
        anchor('anchor_sit_1', (.1, -6.75, 0), 0, use='fish'); seat(1, (.0, -5.2, 0), 0, 'pier', 'stand')
def coil(o):
    with at(o): [sweep('straw', [(r * math.cos(q), r * math.sin(q), z + .03) for q in np.linspace(0, 6.283, 13)], ring(.028, 5), tint=.85 + .1 * i) for i, (r, z) in enumerate(((.26, 0), (.2, 0), (.24, .05), (.17, .06)))]
def lantern_post(x, y, i, h=1.9, z=0):
    post(x, y, z - .3, z + h, .05, 1.3); beam((x, y, z + h - .1), (x, y - .42, z + h - .04), .05, .05, tint=1.3); chochin((x, y - .36, z + h - .16), .13, .34, (1, .76, .48), anchor_i=i); S.lod or mound(x - .05, x + .05, y - .4, y + .05, z + h, .05, x)


def fisher_hut_a():
    X, Y, fl, zt = 2.4, 2.0, .3, 2.85; dx = .3
    footing(-X - .06, X + .06, -Y - .06, Y + .06, .16, seed=12); shell(X, Y, .14, zt, holes={0: [(dx, dx + 1.8, .16, 2.36)]}, wins={0: [(-2., -.7, 1.2, 2.0)], 3: [(-.7, .7, 1.2, 1.95)], 2: [(-.6, .8, 1.3, 2.)]}, skipin=S.mid, tint=GREYW, rail=(1.0,)); doorway(1, dx, .16, -Y, -1.72, th=.14, h=2.2)
    rustic_gable((0, 0, 0), 0, X + .62, Y + .75, 2.58, 1.25, over=.75, verge=.6, seed=14, tint=GREYW, T=.2, line=(.2, .3), slides=(((1.0, .6, .5),), ((-1., .7, .6),)), zb=zt - .05, stones=.62, poles=(.14, .5, .84), ice=7); step_stone(dx + .9, -Y - .35, 1.6, .5, -.4, .08, .04, 3)
    if not S.lod: net((-2.45, -Y - .16, 2.35), (-.6, -Y - .16, 2.35), 1.5); chochin((dx - .25, -Y - .42, 2.3), .14, .38, (1, .76, .48), anchor_i=1); basket((-1.9, -Y - .4, 0), .26, .34); tub((-1.3, -Y - .35, 0), .24, .3); [rod((x, -Y - .2, .02), (x + .25, -Y - .08, 2.5), .02, WD, n=5, tint=1.6) for x in (2.2, 2.32)]; [fish((-.3 + .0, -Y - .42, 2.35 - .0))]; coil((2.75, -1.2, .02))
    anchor('anchor_smoke', (-.9, .3, 4.2)); seat(1, (-1.5, -Y - .9, .0), 0, 'net', 'work')
    if S.lod or S.mid: return
    xi, yi = X - .14, Y - .14; cbox(-X, X, -Y, Y, -.2, .16); flat(PLAIN, -xi, xi, -yi, yi, .16, tint=(.6, .52, .45)); boards(-xi, -.1, -yi, yi, fl + .1, 'x', .24, tint=1.2); cbox(-X, -.1, -Y, Y, .1, fl + .1); box(-.14, -.06, -yi, yi, .16, fl + .1, WD, tint=1.5); F_ = fl + .1; irori((-1.0, -.1, F_), .75, .75, 2.2); [zabuton((-1. + a, -.1 + b, F_), 0, .48, 'straw', (.95, .85, .66), .06) for a, b in ((0, -.85), (0, .85))]; seat(1, (-1., -.95, F_ + .05), 180, 'hearth'); seat(2, (-1., .75, F_ + .05), 0, 'meal'); seat(3, (-.3, -.1, F_ + .05), 90, 'tea'); seat(1, (-1.75, -.1, F_), -90, 'hearth', 'cook')
    futon((-1.6, .95, F_), 180, .8, 1.6, 'fabric_indigo', 1.4); anchor('anchor_bed_1', (-1.6, .95, F_ + .08), 180, use='futon'); shelf((1.0, yi, .16), 0, 1.5, .32, seed=7); jar((2.0, .9, .16), .2, .5); [rope((-xi, y, 2.62), (xi, y, 2.62), .1, .012) for y in (-.7, .7)]; [fish((x, y, 2.5)) for x in (-1.6, -.6, .4, 1.3) for y in (-.7, .7)]; andon((-2.05, -1.55, F_), 0, .22, .5, i=2); basket((1.9, -1.4, .16), .25, .3); [log((x, -yi, zt - .1), (x, yi, zt - .1), .09, .0, 1.3) for x in (-1.2, .9)]; room((0, 0, 1.5), (X, Y, 1.35))
    flat(WD, -xi, xi, -yi, yi, zt - .01, down=True, tint=1.3); cbox(-X, X, -Y, Y, zt, zt + .08)
def fish(p, L=.36):
    """dried fish on a string"""
    if S.lod: return
    with at(p): rod((0, 0, 0), (0, 0, .12), .004, 'straw', n=3); sweep(PWH, [(0, 0, .02), (0, 0, -.06), (0, 0, -L * .45), (0, 0, -L * .82), (0, 0, -L)], [(math.cos(q) * .28, math.sin(q)) for q in np.arange(6) / 6 * 6.283], scale=[.012, .045, .058, .014, .05], sm=50, tint=(.95, .72, .5))
def net(p, q, h, d=.05, n=None):
    """hanging fishing net: bundles of diagonal cords with cork floats"""
    if S.lod: return
    p, q = A(*p), A(*q); L = float(np.linalg.norm(q - p)); k = max(6, round(L / .085)); e = (q - p) / L; sag = lambda t: .16 * math.sin(math.pi * t) ** 2
    for s in (-1, 1):
        for i in range(-1, k + 2):
            a, b = i / k, (i + s * h / L * k * .5) / k
            if not (-.01 < a < 1.01): continue
            bb = min(max(b, 0), 1); f = (bb - a) / (b - a); P = [p + e * L * a - Z * sag(a), p + e * L * (a + bb) / 2 - Z * (h * f * .5 + sag((a + bb) / 2)) + A(0, -d, 0), p + e * L * bb - Z * (h * f + sag(bb) * .4)]; sweep('straw', P, ring(.0055, 3), tint=(.42, .46, .38), sm=60, caps=False)
    rope(p, q, .16, .014, 7, tint=(.6, .55, .45)); [rod(p + e * L * t - Z * (sag(t) + .05), p + e * L * t - Z * (sag(t) - .06), .035, WL, n=6, tint=1.2) for t in np.linspace(.06, .94, max(3, round(L / .3)))]
def net_rack_a():
    for x in (-1.85, 0, 1.85): post(x, 0, -.2, 1.95, .06, 1.35); S.lod or [beam((x, s * .38, -.1), (x, s * .03, 1.2), .05, .06, tint=1.3, segs=1) for s in (-1, 1)]
    rod((-2., 0, 1.86), (2., 0, 1.86), .045, WD, n=6, tint=1.6); cbox(-2, 2, -.05, .05, 1.8, 1.92); loaf([(-1.9, 0, 1.9), (0, 0, 1.9), (1.9, 0, 1.9)], .09, .06, seed=4)
    if S.lod: grid('straw', [[(-1.75, .02, 1.8), (-.1, .02, 1.8)], [(-1.6, 0, .5), (-.3, 0, .6)]], flip=True, tint=(.4, .42, .36)); grid('straw', [[(-1.75, .0, 1.8), (-.1, .0, 1.8)], [(-1.6, -.02, .5), (-.3, -.02, .6)]], tint=(.4, .42, .36)); return
    net((-1.75, -.04, 1.84), (-.12, -.04, 1.84), 1.35); net((.15, -.04, 1.84), (1.7, -.04, 1.84), 1.0); [fish((x, .08, 1.74)) for x in np.arange(.3, 1.7, .22)]; basket((-1.1, .1, 0), .2, .24); coil((.8, -.12, 0))


ASSETS = {'watermill_a': (watermill_a, 2), 'sluice_a': (sluice_a, 2), 'bridge_wood_a': (bridge_wood_a, 2), 'bridge_log_a': (bridge_log_a, 2), 'bridge_plank_a': (bridge_plank_a, 2), 'boardwalk_a': (boardwalk_a, 2), 'rope_bridge_a': (rope_bridge_a, 2), 'bathhouse_a': (bathhouse_a, 2), 'onsen_pool_a': (onsen_pool_a, 2), 'onsen_pool_b': (onsen_pool_b, 2), 'jetty_a': (jetty_a, 2), 'fisher_hut_a': (fisher_hut_a, 2), 'net_rack_a': (net_rack_a, 2)}
