"""Outside dressing of machiya_c 3-6 and storehouse_a 1-6. Also called with S.lod = 1: then only the large shapes."""
from interiors_c_kit import *
SN = 'snow_cap'


def paperboard(x, y, z, cell, lean=9):
    """board with a wet sheet stuck on it to dry, leaning on the lattice"""
    with at((x, y, z), 0, -lean): box(-.2, .2, -.012, .012, 0, 1.15, LW, ch=.004, tint=(1.1, 1., .85), segs=1); pic(cell, -.165, .165, .3, .8, -.0135)
def pack(x0, x1, y0, y1, z, h=.05, s=1): mound(x0, x1, y0, y1, z, h, s, n=5)
def signboard(cell, x, y, z, w=.62, h=.3, U=None, V=(.27, .71), tint=(.42, .34, .3)):
    with at((x, y, z)):
        box(-w / 2, w / 2, -.022, .022, -h / 2, h / 2, 'wood_dark', ch=.008, tint=tint, segs=1); s = h * .42; pic(cell, -s * 1.3, s * 1.3, -s, s, -.0245, U=U, V=V); pack(-w / 2, w / 2, -.03, .03, h / 2, .035, 2)
        if not S.lod: [rod((sx * w * .4, 0, h / 2), (sx * w * .4, 0, h / 2 + .16), .008, 'tile_roof', n=4) for sx in (-1, 1)]; [box(sx * w / 2 - .02, sx * w / 2 + .02, -.028, .028, sz * h / 2 - .02, sz * h / 2 + .02, 'metal_gold', ch=0, tint=.7) for sx in (-1, 1) for sz in (-1, 1)]
def bench(o, w=1.1, d=.34, h=.4, tint=(1.0, .9, .78)):
    with at(o): box(-w / 2, w / 2, -d / 2, d / 2, h - .04, h, FL, ch=.008, tint=tint, segs=1); [box(x - .03, x + .03, -d / 2 + .03, d / 2 - .03, 0, h - .04, FL, ch=.006, tint=tint, segs=1) for x in (-w / 2 + .12, w / 2 - .12)]; cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h)
def paperlamp(p, r=.13, h=.42, tint=(1, .55, .3), cell='l6'):
    """long lantern with a painted mark, lit"""
    x, y, z = p; n = 3 if S.lod else 7; pr, tn = [], []
    for i in range(n + 1): t = i / n; pr.append((r * (.6 + .4 * math.sin(math.pi * (.12 + .76 * t)) ** .7), z - h + h * t)); tn.append(np.multiply(tint, .55 + .45 * math.sin(math.pi * (t * .9 + .02))))
    lathe('glow_paper', pr, (x, y, 0), n=12, sm=65, tint=np.array(tn), ao=0); [lathe('wood_dark', [(.001, q), (r * .66, q), (r * .66, q + .03), (.001, q + .03)], (x, y, 0), n=10, tint=.45) for q in (z - h - .02, z - .01)]; S.lod or rod((x, y, z), (x, y, z + .15), .006, 'wood_dark', n=4, caps=False)
    if not S.lod: t = np.linspace(-.5, .5, 4); skin(cell, [[(x + r * 1.012 * math.sin(a), y - r * 1.012 * math.cos(a), q) for a in t] for q in (z - h * .66, z - h * .34)], ao=0, tint=1.1)
def pole_banner(cell, x, y, z0, h=3.7, w=.5, side=1, seed=0):
    bamboo((x, y, z0), (x, y, z0 + h), .028); rod((x, y, z0 + h - .1), (x + side * (w + .08), y, z0 + h - .1), .012, LW, n=5, tint=BAM); a, b = sorted((x + side * .06, x + side * (w + .06))); hang(cell, a, b, z0 + h - .12 - w * 4.2, z0 + h - .12, y, .05, 1.4, rod_=False, nx=6, nz=7, seed=seed); cbox(x - .08, x + .08, y - .08, y + .08, z0, z0 + 2); lathe('stone_block', [(.2, z0 - .1), (.18, z0 + .16), (.08, z0 + .18)], (x, y, 0), n=8, sm=20); S.lod or ball((x, y, z0 + h + .03), .035, 'metal_gold', 1., 7, 5)
def snowman(o, s=1.):
    with at(o, 10, sc=s): [lathe(SN, [(max(r * math.cos(a), .001), z + r * .92 * math.sin(a)) for a in np.linspace(-1.3, 1.57, 7)], (0, 0, 0), n=12, sm=80, ao=.8) for r, z in ((.24, .2), (.16, .52))]; [ball((x, -.145, .57), .015, PLAIN, .06, 5, 4) for x in (-.05, .05)]; S.lod or (rod((.2, -.05, .3), (.5, -.32, .62), .012, 'bark_a', n=5), rod((-.2, -.05, .3), (-.42, -.1, .42), .009, 'bark_a', n=5), lathe('straw', [(.19, .62), (.195, .632), (.09, .7), (.001, .74)], n=14, sm=35), beam((-.12, -.13, .43), (.13, -.12, .42), .05, .03, PLAIN, ch=0, tint=(.85, .15, .1), segs=1))


def fa_calligrapher():
    panel_noren('n0', .16, 1.84, 1.76, 2.38, -3.95); signboard('n0', -1.15, -4.35, 2.52, .7, .28)
    [paperboard(x, -4.18, .14, c) for x, c in ((-1.95, 'p0'), (-1.48, 'p2'), (-1.01, 'p3'))]
    cbox(-2.15, -.8, -4.3, -4.0, 0, 1.2)
    if S.lod: return
    tub((-.52, -4.22, .08), .17, .24, (1., .85, .7)); lathe(PLAIN, [(.155, 0), (.001, .001)], (-.52, -4.22, .26), n=12, tint=.05); rod((-.55, -4.2, .2), (-.36, -4.02, 1.25), .016, LW, n=6, tint=BAM); lathe(PLAIN, [(.001, .0), (.05, .1), (.04, .2)], (-.55, -4.2, .12), n=8, tint=.08); hang('p4', 1.98, 2.22, 1.35, 1.72, -3.93, .008, .5, nx=3, nz=2); vase((2.12, -4.12, .06), .3, .09, (.3, .36, .42), 3, 21, (1.05, .96, .95))


def fa_musician():
    panel_noren('n1', .16, 1.84, 1.76, 2.38, -3.95); [paperlamp((x, -4.5, 2.62), .12, .44, (1, .5, .28), 'l6') for x in (-1.75, -1.1)]
    bench((-1.3, -4.24, .06), 1.3, .36, .42); drum((-1.65, -4.24, .06 + .42 + .14), .2, .28, 0, 0, (1.0, .42, .28), 14, False) if not S.lod else lathe(FL, [(.2, .48), (.22, .62), (.2, .76), (.001, .76)], (-1.65, -4.24, 0), n=10, tint=(1., .42, .28)); cbox(-1.95, -.65, -4.42, -4.06, 0, .5)
    # sign: a great ivory plectrum
    with at((1.0, -4.32, 2.56)): V = [(-.05, .15), (-.26, -.15), (.26, -.15), (.05, .15)]; extrude(PLAIN, V[::-1], -.016, .016, sm=20, tint=(1.12, 1.05, .9)); S.lod or pic('l6', -.09, .09, -.13, .05, -.0175); pack(-.05, .05, -.02, .02, .15, .02)
    if S.lod: return
    [tsuzumi((-1.05 + .3 * k, -4.24, .48), 0, 0, .9, c) for k, c in enumerate(((1.1, .3, .12), (.45, .15, .5)))]; [rope([(-2.0 + .26 * k, -4.62, 2.72), (-2.0 + .26 * k, -4.62, 2.5 - .05 * (k % 3))], .004) or lathe('metal_gold', [(.03, 2.42 - .05 * (k % 3)), (.026, 2.48 - .05 * (k % 3)), (.001, 2.51 - .05 * (k % 3))], (-2.0 + .26 * k, -4.62, 0), n=8, sm=60) for k in range(3)]; geta((.15, -4.05, .08), 170, (.5, .12, .5)); vase((2.12, -4.12, .06), .32, .09, (.45, .14, .16), 4, 12, (1.05, .4, .48))


def fa_ronin():
    # half a rush blind instead of a curtain, papers over the broken lattice, the charcoal of the neighbours, the child's snow samurai
    P = np.array([[(.95 + .9 * u, -3.95 - .03 * math.sin(v * 3), 1.78 + .58 * v) for u in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 4)]); [grid('straw', P, P[..., [0, 2]], flip=k, sm=80, tint=(.95, .88, .68)) for k in (0, 1)]; bamboo((.1, -3.96, 2.38), (1.95, -3.96, 2.38), .018)
    snowman((-.55, -4.62, -.02), 1.1); [bamboo((-2.12 + .1 * k, -4.2 + .03 * (k % 2), .05), (-2.2 + .11 * k, -3.98, 2.3 + .14 * (k % 3)), .026, np.multiply(BAM, .8 + .08 * (k % 4))) for k in range(3 if S.lod else 7)]; cbox(-2.25, -1.4, -4.3, -3.95, 0, 1.6)
    if S.lod: return
    for x, z, w, h, a, c in ((-1.2, 1.75, .3, .22, 5, 'p1'), (-.72, 1.42, .22, .28, -7, 'p4'), (-.95, 2.1, .2, .16, 3, 'p5')):
        with at((x, -3.905, z), 0, 0, a): pic(c, -w / 2, w / 2, -h / 2, h / 2, 0, tint=.92)
    basket((2.12, -4.18, .06), .19, .24, .95, (.09, .085, .09)); pack(1.98, 2.26, -4.3, -4.06, .28, .05, 3); hanging((-1.75, -4.55, 2.78), 'persimmon', .6, 2); hanging((-1.5, -4.55, 2.78), 'daikon', .5, 3); sandals((.2, -4.05, .09), 172); ribs((-1.25, -4.2, .07), 8, 14, .7, .05)


def fa_umbrella():
    panel_noren('n2', .16, 1.84, 1.76, 2.38, -3.95); U = [((-1.6, -4.55, .62), 0, 62, 12, .56, 0), ((-.72, -4.68, .58), 0, 58, -14, .5, 1), ((2.2, -4.72, .62), 0, 60, -20, .5, 2)]
    cs = (((.95, .13, .07), (1.25, 1.15, .95)), ((.13, .22, .42), (1.25, 1.15, .95)), ((.95, .72, .3), (.95, .13, .07)))
    for o, rz, rx, ry, r, c in U: wagasa(o, rz, rx, ry, r, .17, .62, 'wagasa' if c == 0 else None, False, cs[c][0], cs[c][1], 24, zig=not S.lod, under=not S.lod)
    wagasa((-1.15, -4.42, 2.62), 0, 8, 0, .5, .16, .42, None, True, (.95, .13, .07), (1.25, 1.15, .95), 24, zig=not S.lod); S.lod or rope([(-1.15, -4.42, 2.62), (-1.15, -4.42, 2.8)], .008); cbox(-2.1, -.4, -4.8, -4.2, 0, .8)
    if S.lod: return
    anchor('anchor_lamp_1', (-1.15, -4.6, 2.3), radius=4.5, power=.5); box(1.98, 2.3, -4.12, -3.98, .05, .16, FL, ch=.008, tint=.9); [shut((2.04 + .1 * k, -4.05, .16), 0, 5, 0, .86, t) for k, t in enumerate(((.95, .13, .07), (.8, .76, .66), (.42, .12, .3)))]; signboard('n2', .98, -4.4, 2.58, .52, .24); ribs((-1.6, -4.1, .08), 0, 16, .8, .055); ribs((-1.55, -4.1, .19), 4, 14, .8, .05)


def shime(x0, x1, y, z):
    """sacred rope with paper lightning"""
    P = sag((x0, y, z), (x1, y, z), .07, 9); sweep('straw', P, ring(1, 5 if S.lod else 7), scale=.03 + .035 * np.sin(np.linspace(0, 3.14, 9)), tint=(1.1, 1., .75), sm=70)
    for k in (2, 4, 6): x, _, zz = P[k]; [plane(PLAIN, x - .04 + .03 * (j % 2), x + .02 + .03 * (j % 2), zz - .15 - .075 * j, zz - .06 - .075 * j, y - .012 - .006 * j, tint=1.15, back=b) for j in range(1 if S.lod else 3) for b in ((0,) if S.lod else (0, 1))]


def fa_rice():
    shime(-1.0, 1.0, -3.12, 2.66); H = .36
    for x, y, z in ((-1.62, -3.5, 0), (-1.62, -3.92, 0), (-1.6, -3.72, 1)): bale((x, y, .0 + z * H), 3, seed=x + y + z)
    pack(-1.98, -1.24, -3.92, -3.55, .74, .09, 4); cbox(-2.0, -1.2, -4.1, -3.3, 0, .72); signboard('n3', 0, -3.62, 2.52, .6, .26)
    # sledge for the weekly rice
    with at((1.72, -3.62, .0), 88): [sweep('wood_dark', [(-.62, y, .05), (.3, y, .05), (.55, y, .12), (.68, y, .27)], [(-.02, -.025), (.02, -.025), (.02, .025), (-.02, .025)], tint=1.1) for y in (-.2, .2)]; [box(x, x + .1, -.25, .25, .1, .13, LW, ch=0 if S.lod else .005, tint=.95, segs=1) for x in (-.55, -.3, -.05, .2)]; bale((-.15, 0, .13), 0, seed=9); cbox(-.6, .6, -.26, .26, 0, .5)
    if S.lod: return
    tools((1.02, -3.02, .1), 0, ('broom',)); lathe('straw', [(.001, 0), (.12, .0), (.05, .025), (.001, .03)], (-1.0, -3.55, .0), n=9, sm=60, tint=1.2)


def fa_guard():
    pole_banner('b_crest', -1.28, -4.12, -.05, 3.9, .52, -1, 1); pole_banner('b_guard', 1.28, -4.12, -.05, 3.9, .52, 1, 3)
    # notice board under its own small roof
    with at((2.02, -3.55, 0), -14): [box(s * .4 - .035, s * .4 + .035, -.035, .035, -.1, 1.75, 'wood_dark', ch=.006, tint=1.1, segs=1) for s in (-1, 1)]; box(-.44, .44, -.02, .02, .8, 1.55, FL, ch=.005, tint=1., segs=1); [beam((-.55, s * .12, 1.72), (.55, s * .12, 1.72), .3, .03, FL, up=(0, s * .45, 1), tint=.8, ch=0, segs=1) for s in (-1, 1)]; pack(-.55, .55, -.24, .24, 1.78, .09, 5); pic('p5', -.36, -.06, .92, 1.42, -.0215); pic('p6', .04, .32, 1.0, 1.44, -.0215); cbox(-.45, .45, -.08, .08, 0, 1.8)
    [yari((-2.0 + .17 * k, -3.45, .0), (-1.94 + .15 * k, -3.0, 2.0), tp) for k, tp in enumerate(('yari', 'fork', 'yari')[:1 if S.lod else 3])]
    if S.lod: return
    with at((1.05, -3.45, .02)): [rod((.16 * math.cos(a), .16 * math.sin(a), 0), (.10 * math.cos(a), .10 * math.sin(a), .66), .014, 'tile_roof', n=5) for a in (.5, 2.6, 4.7)]; lathe('tile_roof', [(.08, .6), (.17, .7), (.2, .86), (.18, .86), (.001, .72)], n=12, tint=IRON); embers((0, 0, .78), .1); anchor('anchor_lamp_1', (0, -.1, 1.05), radius=5, power=.55); cbox(-.16, .16, -.16, .16, 0, .85)
    signboard('b_crest', 0, -3.62, 2.54, .34, .3, V=(.72, .91), tint=(.2, .22, .3)); jingasa((-1.28, -3.05, 1.95), 0); bowl((.95, -3.1, .1), .09, (.4, .36, .34))


def fa_brewer():
    cedar_ball((0, -3.52, 2.76), .26, (.30, .33, .15), cord=.06, n=170); ks = ((-1.75, -3.45, 0), (-1.27, -3.5, 0), (-1.52, -3.46, .42))
    [keg((x, y, .02 + z), .23, .42, 'l0') if not S.lod else lathe('straw', [(.21, z), (.235, z + .2), (.21, z + .44), (.001, z + .44)], (x, y, 0), n=9, tint=(1.12, 1.04, .86)) for x, y, z in ks]; pack(-1.7, -1.34, -3.62, -3.3, .86, .08, 2); cbox(-2.0, -1.03, -3.72, -3.22, 0, .84); [paddle((1.35 + .22 * k, -3.2, 2.35), (1.3 + .26 * k, -3.5, .0)) for k in range(2)]
    tub((1.78, -3.5, 0), .3, .42, (1.05, .92, .75))
    if S.lod: return
    [tub((1.32 - .02 * k, -3.72, .24 * k), .15 - .005 * k, .22, (1.05, .92, .75)) for k in range(2)]; lathe(SN, [(.27, .3), (.2, .4), (.001, .44)], (1.78, -3.5, 0), n=12, sm=80); signboard('l0', .95, -3.62, 2.52, .34, .28, V=(0, 1)) ; tools((-.98, -3.02, .1), 0, ('broom',)); [geta((.6 + .22 * k, -3.05, .1), 178 - 6 * k) for k in range(1)]


def fa_festival():
    P = sag((-2.1, -3.62, 2.72), (2.1, -3.62, 2.72), .06, 9); rope(P, .01)
    for k in range(7):
        x = -1.8 + .6 * k
        if S.lod: lathe('glow_paper', [(.05, 2.34), (.1, 2.46), (.05, 2.6)], (x, -3.62, 0), n=8, tint=(1, .45, .22), ao=0)
        else: paperlamp((x, -3.62, 2.64), .1, .3, (1, .5, .26) if k % 2 else (1, .85, .6), 'l4')
    pole_banner('b_fest', 1.45, -4.2, -.05, 3.9, .5, 1, 2); S.lod or anchor('anchor_lamp_1', (0, -3.8, 2.3), radius=5, power=.6)
    rack_cradle((-1.62, -3.6, .0), 0, .34, .6) if not S.lod else None; drum((-1.62, -3.6, .56), .3, .5, 0, 90, (1.0, .42, .28), 18 if not S.lod else 10, False); pack(-1.85, -1.4, -3.82, -3.38, .86, .07, 6); cbox(-1.95, -1.28, -3.9, -3.3, 0, .86)
    if S.lod: return
    [lathe_ring((1.6 + .06 * k, -3.08 - .05 * k, .36), (.15, 1, .1), .32 - .05 * k, .016, FL) for k in range(3)]; mask((1.1, -3.0, 2.0), 0, (1.1, 1.05, .95), 0)


def mask(*a):
    import interiors_c_kura as Q
    Q.mask(*a)


def fa_treasury():
    signboard('n4', 0, -3.62, 2.52, .66, .28, tint=(.25, .2, .2)); [rod((x, -3.2, .02), (x, -3.2, 1.0), .03, 'tile_roof', n=7, tint=.8) for x in (-1.15, 1.15)]; [ball((x, -3.2, 1.03), .045, 'metal_gold', .9, 8, 5) for x in (-1.15, 1.15)]
    # strong bar resting beside the door, the dog's place, a full basket of snowed-in firewood
    rod((1.42, -3.45, 0), (1.62, -3.02, 2.1), .045, 'wood_dark', n=8, tint=.8); P = np.array([[(-1.62 + .42 * r * math.cos(a), -3.55 + .34 * r * math.sin(a), .02 + .06 * (r > .8) * (r < 1.05)) for a in np.arange(13) / 12 * 6.2832] for r in (.01, .7, .88, 1.0, 1.08)]); grid('straw', P[::-1], P[::-1][..., :2], sm=70, tint=(.9, .8, .6)); lathe('tile_roof', [(.1, .02), (.14, .1), (.12, .1), (.001, .05)], (-1.05, -3.6, 0), n=12, tint=IRON)
    if S.lod: return
    place('pet', (-1.62, -3.55, .04), 0, 'sleep'); rope([(-1.15, -3.2, .7), (-1.2, -3.28, .2), (-1.35, -3.4, .06), (-1.6, -3.45, .07)], .008, .6, 5, 'tile_roof'); [ball((-.95 + .03 * k, -3.6, .06), .02, PLAIN, .9, 5, 4) for k in range(2)]; [lathe_ring((x, -3.2, .55), (0, 1, 0), .05, .008, 'tile_roof') for x in (-1.15, 1.15)]; tools((1.98, -3.02, .1), 0, ('broom',))


def fa_smugglers():
    # a leaning wall of old planks, an overturned boat under snow, a heap of straw: nobody looks twice
    for k in range(3 if S.lod else 6): beam((-2.12 + .17 * k, -3.42 + .02 * (k % 2), .0), (-1.92 + .12 * k + .05 * (k % 3), -3.0, 1.9 + .13 * ((k * 2) % 3)), .15, .025, LW, up=(0, -1, .2), ch=0 if S.lod else .005, tint=.7 + .07 * (k % 4), segs=1)
    with at((1.72, -3.75, 0), 86):
        xs = np.linspace(-.95, .95, 11 if not S.lod else 6); w = lambda x: .34 * (1 - abs(x / .98) ** 2.6) + .02; H = lambda x: .34 + .10 * (x / .95) ** 2; t = np.linspace(0, math.pi, 8 if not S.lod else 5); G = np.array([[(x, w(x) * math.cos(a), H(x) * math.sin(a) ** .8 - .02) for a in t] for x in xs]); grid('wood_dark', G, np.stack([G[..., 0], np.repeat(np.linspace(0, 1, len(t))[None], len(xs), 0)], -1), flip=True, sm=50, tint=1.5); grid(SN, np.array([[(x, w(x) * .62 * math.cos(a), H(x) + .0 + .055 * math.sin(a) - .015) for a in np.linspace(0, math.pi, 5)] for x in np.linspace(-.7, .75, 7)]), flip=True, sm=80, ao=.7); cbox(-.9, .9, -.3, .3, 0, .4)
        S.lod or [box(x - .02, x + .02, -w(x) - .005, -w(x) + .03, .0, .09, 'wood_dark', ch=0) for x in (-.5, .5)]
    u, v = np.meshgrid(np.linspace(-1, 1, 5 if S.lod else 9), np.linspace(-1, 1, 5 if S.lod else 9)); q = np.clip(1 - np.hypot(u, v), 0, 1); grid('straw', np.stack([-1.35 + .5 * u, -3.75 + .4 * v, -.02 + .34 * q ** .8 * (1 + .15 * wob(u * 5, v * 5, 3))], -1), sm=50, tint=(.95, .85, .65)); cbox(-2.2, -1.2, -3.55, -3.0, 0, 1.6)
    if S.lod: return
    crate((-1.12, -3.52, .0), 14, .42, .34, .3, (.75, .68, .6), 'l3'); coil((1.05, -3.2, .06), .14, 4, .018); rope([(-.95, -3.1, 1.3), (-1.4, -3.42, 1.22), (-2.05, -3.4, 1.3)], .01); sandals((.55, -3.08, .1), 0)


ROOMS = folded(dict(fa_machiya_c_3=fa_calligrapher, fa_machiya_c_4=fa_musician, fa_machiya_c_5=fa_ronin, fa_machiya_c_6=fa_umbrella, fa_storehouse_a_1=fa_rice, fa_storehouse_a_2=fa_guard, fa_storehouse_a_3=fa_brewer, fa_storehouse_a_4=fa_festival, fa_storehouse_a_5=fa_treasury, fa_storehouse_a_6=fa_smugglers))
