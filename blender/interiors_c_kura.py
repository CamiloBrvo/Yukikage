"""Rooms of storehouse_a 1 to 6 (kura, inner x +-1.90, y +-2.45, boards .32, loft 3.24 for y > -.5, open to the roof in front, stair on the right wall y -1.85..0.55). Lane x +-.45 from the door to y 1.2 and to (.6,-1.9)."""
from interiors_c_kit import *
F, L = .32, 3.24


def goza(x0, x1, y0, y1, z=L):
    """pale rush mat with dark hems: the loft floor can be read"""
    P = np.array([[(x, y, z + .012 + .003 * wob(x * 4, y * 4, 5)) for x in np.linspace(x0, x1, 7)] for y in np.linspace(y0, y1, 6)]); grid('straw', P, P[..., :2], sm=80, tint=(1.75, 1.75, 1.6), ao=.5); [box(x - .02, x + .02, y0, y1, z, z + .018, PLAIN, ch=0, tint=(.16, .2, .3)) for x in (x0, x1)]


def great_scales(o, rz=0):
    """rice scales as high as a man: footed post, iron-bound beam, a bale on the hanging board, stone weights on the other"""
    with at(o, rz):
        [box(*q, 0, .09, 'wood_dark', ch=.012, tint=1.1) for q in ((-.42, .42, -.05, .05), (-.05, .05, -.36, .36))]; box(-.05, .05, -.05, .05, .09, 1.66, 'wood_dark', ch=.012, tint=1.25); [beam((dx * .33, dy * .28, .08), (dx * .03, dy * .03, .55), .05, .05, 'wood_dark', ch=.006, tint=1.1, segs=1) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        a, b = A(-.78, -.09, 1.47), A(.78, -.09, 1.61); beam(a, b, .07, .10, LW, ch=.01, tint=(1.05, .85, .62)); [beam(a + (b - a) * (t - .025), a + (b - a) * (t + .025), .078, .108, 'metal_gold', ch=.004, tint=.8, segs=1) for t in (.02, .5, .98)]; rod((0, -.15, 1.54), (0, .07, 1.54), .022, 'tile_roof', n=8, tint=IRON)
        for x, zt, zb in ((-.74, 1.43, .30), (.74, 1.56, .44)):
            for dx in (-.25, .25):
                for dy in (-.20, .20): rope([(x, -.09, zt), (x + dx, -.09 + dy, zb + .02)], .009)
            box(x - .30, x + .30, -.33, .15, zb - .025, zb + .012, LW, ch=.006, tint=(1., .85, .65)); lathe_ring((x, -.09, zt - .01), (0, 1, 0), .035, .008, 'tile_roof')
        bale((-.74, -.09, .312), 0, L=.62, seed=9, lo=True)
        for x, y, h in ((.62, -.16, .16), (.84, -.16, .16), (.73, .02, .20)): lathe(PLAIN, [(.075, 0), (.092, .02), (.088, h - .02), (.07, h), (.001, h)], (x, y, .452), n=12, sm=40, tint=(.42, .44, .47)); lathe_ring((x, y, .452 + h + .018), (0, 1, 0), .026, .006, 'tile_roof')


def koji_rack(x, y0, y1, z=L, h=1.62, n=3, seed=0):
    """drying frame along y, its cloths face the stair"""
    for y in (y0, y1): box(x - .03, x + .03, y - .03, y + .03, z, z + h + .05, LW, ch=.008, tint=(1.05, .9, .7)); box(x - .22, x + .22, y - .035, y + .035, z, z + .06, LW, ch=.008, tint=(.95, .8, .62))
    [rod((x, y0 - .08, z + q), (x, y1 + .08, z + q), .017, LW, n=7, tint=BAM) for q in (h, .16)]; w = (y1 - y0 - .06) / n
    for k in range(n):
        g = rnd('koji', k, seed); d = .82 + .22 * g.random(); u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 7))
        for e in (-1, 1):       # folded over the pole, both falls hang
            q = d if e > 0 else d * .72; yy = y0 + .05 + k * w + u * (w - .05); xx = x + e * (.022 + .035 * (1 - v)) + .018 * np.sin(u * 15 + k * 2 + seed) * (1.1 - v); P = np.stack([xx, yy, z + h + .018 - q * (1 - v) + .012 * np.sin(u * 9 + k) * (1 - v)], -1)
            for f in (0, 1): grid(PLAIN, P, P[..., 1:], flip=f, sm=80, tint=(1.12, 1.08, .97))
            for b in (.10, .17): grid(PLAIN, P[:2] + A(e * .004, 0, q * b), sm=80, flip=e < 0, tint=(.16, .24, .42)) if e > 0 and k % 2 == 0 else None


def folded_screens(o, rz=0, n=5):
    """folding screens put away, one leaning on the other: painted gold in front, bare edges behind"""
    with at(o, rz):
        for k in range(n):
            with at((.10 * k - .1 * (k % 2), .155 * (n - 1 - k) + .10, 0), 0, -7 - k): h = 1.52 - .07 * ((k * 2) % 3); w = .92 - .05 * (k % 2); [box(-w / 2, w / 2, .022 * j, .022 * j + .018, 0, h, 'wood_dark', ch=.003, tint=((.75, .16, .1), (.22, .16, .15), (.5, .35, .2))[(k + j) % 3], segs=1) for j in range(4)]; pic(('scr_gold', 'scr_ink')[k % 2], -w / 2 + .035, w / 2 - .035, .035, h - .035, -.003, U=(.12 + .16 * (k % 3), .52 + .16 * (k % 3)), n=2); [box(sx * (w / 2 - .03) - .03, sx * (w / 2 - .03) + .03, -.008, -.002, b, b + .06, 'metal_gold', ch=0, tint=.95) for sx in (-1, 1) for b in (0, h - .06)]


def hammock(p, q, d=.42, w=.62):
    """boat hammock of old sail with a quilt thrown over it"""
    p, q = A(*p), A(*q); t = np.linspace(0, 1, 15); c = np.linspace(-1, 1, 9); e = unit(np.cross(q - p, Z)); W = .05 + (w / 2) * np.sin(np.pi * np.clip(t, .02, .98)) ** .55; M = sag(p, q, d, 15); P = np.array([[m + e * a * x + Z * (.22 * a * abs(x) ** 2.2 + .012 * math.sin(x * 9 + i)) for x in c] for i, (m, a) in enumerate(zip(M, W))])
    [grid(PLAIN, P, P[..., :2], flip=f, sm=80, tint=np.multiply((.62, .72, .66), 1 if f else .85)) for f in (0, 1)]; Q = P[4:10] + Z * .02; Q = np.concatenate([Q, (Q[:, -1] + e * .06 - Z * .05)[:, None], (Q[:, -1] + e * .08 - Z * .34)[:, None]], 1); skin('hemp', Q, both=True, tint=1.1)
    for a, b in ((p, -1), (q, 1)): r = unit(q - p) * b; [rope([a + e * x * .04, a + r * .22 + Z * .1], .008) for x in (-1, 0, 1)]
    return unit(q - p)


def hoist(x, y, drop, load=None):
    """pulley under the ridge"""
    z = 5.3; box(x - .06, x + .06, y - .5, y + .5, z + .1, z + .22, 'wood_dark', ch=.01, tint=1.2); lathe_disc((x, y - .02, z), .09, 'wood_dark', .8); lathe_disc((x, y + .012, z), .1, 'tile_roof', .7); rope([(x - .09, y, z), (x - .09, y, drop)], .013); rope([(x + .09, y, z), (x + .1, y, 3.9), (x + .3, y + .55, 3.6), (x + .32, y + .84, 3.95)], .013); coil((x + .32, y + 1.05, L), .13, 4, .02)


def rice_store():
    """Kurando: straw gold. A mountain of bales to the beams, one bale in the air, the open rice bin, the tally of the missing three"""
    fresh(); f = F; H = .385
    for x, zi, ys in ((-1.66, 0, (-1.86, -1.08)), (-1.21, 0, (-.30, .48, 1.26, 2.04)), (-1.66, 1, (-1.47, -.69)), (-1.24, 1, (.09, .87, 1.65)), (-1.64, 2, (-.69, .09, .87, 1.65)), (-1.28, 2, (.48, 1.4)), (-1.6, 3, (.1, .9, 1.68)), (-1.45, 4, (.5, 1.3))):
        for y in ys: bale((x, y, f + zi * H * .93), 90, seed=x * 7 + y, lo=zi > 2)
    for x, z in ((-.62, 0), (.16, 0), (-.23, 1)): bale((x, 2.2, f + z * H * .93), 0, seed=x + 3)
    cbox(-1.9, -.98, -.72, 2.42, f, f + 1.4); cbox(-1.9, -1.42, -2.26, -.72, f, f + .8); cbox(-1.0, .56, 1.98, 2.42, f, f + .75)
    # open bin with the rice hill, measures and scoop
    with at((-1.1, -1.5, f)):
        a = .30; [box(*q, 0, .46, LW, ch=.008, tint=(1.0, .88, .7), segs=1) for q in ((-a, a, -a, -a + .025), (-a, a, a - .025, a), (-a, -a + .025, -a, a), (a - .025, a, -a, a))]; u = np.linspace(-1, 1, 12); X_, Y_ = np.meshgrid(u, u); q = np.hypot(X_, Y_ + .1); grid(PLAIN, np.stack([X_ * (a - .02), Y_ * (a - .02), .36 + .27 * np.clip(1 - q, 0, 1) ** 1.15 + .008 * wob(X_ * 9, Y_ * 9, 2)], -1), sm=70, tint=(1.18, 1.16, 1.08)); cbox(-a, a, -a, a, 0, .5); pic('l1', -.13, .13, .10, .36, -a - .003)
        with at((.05, -.1, .5), 20, 14): [box(*q, 0, .09, LW, ch=.004, tint=(1.15, .98, .75), segs=1) for q in ((-.08, .08, -.08, -.07), (-.08, .08, .07, .08), (-.08, -.07, -.08, .08), (.07, .08, -.08, .08))]; box(-.07, .07, -.07, .07, .0, .07, PLAIN, ch=0, tint=1.15)
    for k in range(3): 
        s = .1 - .02 * k; z = f + .001 + (.0, .11, .20)[k]
        with at((-.62, -1.95, z), 12 * k): [box(*q, 0, .1 - .012 * k, LW, ch=.004, tint=(1.15, .98, .75), segs=1) for q in ((-s, s, -s, -s + .01), (-s, s, s - .01, s), (-s, -s + .01, -s, s), (s - .01, s, -s, s))]; flat(LW, -s, s, -s, s, .012, tint=.9)
    # hoisted bale
    hoist(-.72, -1.35, 2.95); 
    with at((-.81, -1.35, 2.42)): bale((0, 0, 0), 14, seed=5); [rope([(x, -.22, .2), (x * .6, -.1, .43), (0, 0, .54)], .01) or rope([(x, .22, .2), (x * .6, .1, .43), (0, 0, .54)], .01) for x in (-.2, .2)]
    # counting corner on the right behind the stair: ledgers, beads, go board, brazier
    low_table((1.6, 1.42, f), 90, 1.0, .5, .32, (1., .66, .5)); abacus((1.52, 1.62, f + .32), 80); sheet('p6', (1.62, 1.2, f + .322), 95, .22, .33, .01); booklet((1.72, 1.74, f + .32), 85, 5); lampbox((1.72, .88, f), 0, .22, .5, 1, .95, (1, .88, .6), ft=.6); cushion((1.1, 1.42, f), 90, 'stripe', .5); place('work', (1.0, 1.42, f), 90, 'sacks'); seat((1.0, .72, f), 60, 'meal', None)
    pic('p6', .95, 1.29, 1.35, 1.86, 2.405, n=2); pic('p5', 1.34, 1.66, 1.42, 1.9, 2.405, n=2); [lathe_disc((x, 2.40, z), .009, 'tile_roof') for x, z in ((1.12, 1.83), (1.5, 1.87))]; hibachi((.86, 1.86, f), .18, .24, (.5, .3, .2)); place('cook', (.42, 1.62, f), 118, 'hearth')
    crate((1.62, 2.14, f), 0, .46, .4, .38, label='l1'); rolls((1.62, 2.14, f + .38), 20, 3, .3, .03, ((.9, .8, .6),))
    goban((1.5, -.02, f), 10); place('sit', (.95, .1, f), 80, 'crate')
    # steelyard hung from the loft edge, key ring, broom, ropes on the wall
    with at((.62, -.62, 2.96)): rope([(0, 0, 0), (0, 0, -.22)], .008); beam((-.38, 0, -.2), (.42, 0, -.24), .025, .025, 'wood_dark', tint=.8, segs=1); [rod((.42 + dx, 0, -.24), (.42 + dx, 0, -.4), .003, 'tile_roof', n=3) for dx in (0,)]; lathe('metal_gold', [(.001, -.42), (.09, -.41), (.1, -.39), (.001, -.405)], (.42, 0, 0), n=14); lathe('tile_roof', [(.001, -.36), (.03, -.34), (.03, -.28), (.008, -.26), (.008, -.2)], (-.3, 0, 0), n=8, tint=IRON)
    with at((1.86, 1.0, 1.5), -90): tools((0, 0, -1.18), 0, ('broom',)); pegs(-1.2, -.5, 0, .55, 3); rope([(-.95 + .14 * math.sin(a), -.1, .32 + .22 * math.cos(a)) for a in np.linspace(0, 6.3, 12)], .016); rope([(-.7 + .12 * math.sin(a), -.1, .36 + .18 * math.cos(a)) for a in np.linspace(0, 6.3, 12)], .014)
    globe((-.2, .6, 2.98), .15, .12, (1, .85, .55), 2, .75, 6); place('work', (.0, -1.75, f), 0, 'door')
    # the altar of the harvest, and over the door the families who get rice this week: three tags are turned
    kamidana((-.42, 2.425, 2.18)); plaques((0, -2.425, 3.12), 180, 13, turned=(2, 6, 7))
    with at((.35, 2.43, L), 0): pegs(-.35, .35, 0, 1.75, 3); tools((-.12, 0, .1), 0, ('hat', 'mino'))
    # loft: bales, a bed between them, the cat's place
    for x, y, z in ((-1.52, 2.2, 0), (-.76, 2.2, 0), (0, 2.2, 0), (-1.14, 2.2, 1), (-.38, 2.2, 1), (-.76, 2.2, 2)): bale((x, y, L + z * H * .93), 0, seed=x * 3 + 1, lo=True)
    great_scales((-.80, 1.36, L), 4); cbox(-1.9, .4, 1.96, 2.42, L, L + .8); cbox(-1.84, .18, 1.02, 1.56, L, L + .9); goza(-1.82, .75, -.40, .62)
    bed((-.94, .04, L + .01), 90, .80, 1.75, 'stripe', 1, seed=2); place('bed', (-.84, .04, L), 90, 'futon'); crate((.72, 2.1, L), 8, .5, .4, .34, label='l1'); lampbox((.72, 2.1, L + .34), 0, .2, .42, 3, .95, (1, .85, .58), ft=.6); jar((1.2, 2.16, L), .11, .24); basket((.46, .30, L), .16, .2); sheet('p6', (.98, 1.72, L + .01), 30, .22, .33, .02); abacus((.62, 1.70, L), 25); anchor('anchor_cat', (.60, -.12, L), 20); place('pet', (-.7, 1.6, f), 0, 'hunt')


def guard_post():
    """Captain Torakichi's post: navy and red. Three armours in a row, the founder's in the middle; pole arms, hats, banners from the loft"""
    fresh(); f = F
    # dais with the armours
    box(-1.88, .98, 1.72, 2.42, f, f + .16, FL, ch=.012, tint=(.95, .72, .58)); cbox(-1.88, .98, 1.72, 2.42, f, f + .16); g = f + .16; armour((-1.32, 2.08, g), 6, 'lame_b', 'ox', .98); armour((-.42, 2.02, g), 0, 'lame_r', 'sun', 1.12, True, (.16, .13, .13), (.75, .14, .08)); armour((.50, 2.08, g), -6, 'lame_k', 'hoe', .98, True, (.2, .19, .22), (.3, .26, .24))
    pic('b_tomoe', -1.72, -1.02, 1.35, 2.93, 2.405, n=2, V=(.24, 1)); pic('b_tomoe', .16, .86, 1.35, 2.93, 2.405, n=2, V=(.24, 1)); pic('b_guard', -.80, -.05, 1.5, 2.93, 2.402, n=2, V=(.3, .95))
    # rack of pole arms along the left wall
    [box(-1.88, -1.66, -2.1, .08, z, z + .06, 'wood_dark', ch=.01, tint=.7) for z in (f, 1.35)]; [box(-1.86, -1.68, y, y + .07, f, 1.4, 'wood_dark', ch=.01, tint=.7) for y in (-2.1, -.02)]; cbox(-1.9, -1.62, -2.12, .1, f, 1.6)
    for k, (tp, tn) in enumerate((('yari', (.55, .2, .14)), ('yari', (.55, .2, .14)), ('nagi', (.3, .2, .16)), ('yari', (.55, .2, .14)), ('fork', (.5, .4, .3)), ('nagi', (.3, .2, .16)), ('yari', (.55, .2, .14)), ('yari', (.55, .2, .14)))): y = -1.96 + .25 * k; yari((-1.74, y, f + .06), (-1.80, y + .02 * math.sin(k * 3), 2.35 + .16 * (k % 3)), tp, tn, ax=(1, 0, 0))
    # the captain's desk with report 214
    desk((-1.55, .78, f), 90, .98, .46, .3); [sheet(c, (-1.86 + .05 * k, .30 - .02 * k, f + .012 * k), 12 * k - 10, .22, .33, .02) for k, c in enumerate(('p5', 'p6', 'p5', 'p4', 'p5'))]; booklet((-1.62, .42, f + .3), 95, 6); cushion((-1.02, .78, f), -90, 'wave'); place('work', (-1.0, .78, f), -90, 'desk'); lampbox((-1.7, 1.42, f), 0, .22, .52, 1, .9, (1, .86, .62), ft=.4)
    # brazier circle in the right corner, dice, kettle, clappers
    hibachi((1.42, 1.72, f), .24, .28, (.2, .3, .5)); [seat(p, r, 'meal', c, .48) for p, r, c in (((.95, 1.18, f), 40, 'wave'), ((1.5, 1.12, f), -5, 'hemp'))]; place('sit', (.62, 1.1, f), 60, 'meal'); place('sit', (.2, 1.0, f), 20, 'meal'); place('sit', (1.45, .85, f), 10, 'tea'); place('sit', (.85, .75, f), 40, 'tea'); place('cook', (1.0, 1.52, f), 70, 'hearth'); [dice((1.18 + .05 * k, 1.36 + .02 * k, f), 30 * k, k) for k in range(3)]; bowl((1.32, 1.34, f), .05, (.15, .13, .13)); cup((1.72, 1.4, f)); jar((1.72, 2.2, f), .16, .4, (.25, .3, .4)); sakekeg((1.35, 2.2, f), .2, .36)
    # the right wall climbs with hats
    [jingasa((1.87, -1.75 + .52 * k, 2.05 + .6 * k), -90) for k in range(4)]; [jingasa((1.87, .95 + .5 * k, 2.25), -90, 78, .2, (.5, .12, .08)) for k in range(3)]; pegs_ = [rod((1.9, .95 + .5 * k, 2.2), (1.8, .95 + .5 * k, 2.24), .01, 'wood_dark', n=5) for k in range(3)]
    # under the stair: arrows, straw target, dog
    crate((1.55, .12, f), 90, .55, .42, .36, (.7, .62, .55), 'l5'); lathe('wood_dark', [(.09, 0), (.1, .5), (.09, .52), (.08, .5), (.001, .46)], (1.4, -.42, f), n=10, tint=(.6, .2, .14)); [rod((1.4 + .045 * math.cos(k * 2.4), -.42 + .045 * math.sin(k * 2.4), f + .3), (1.4 + .07 * math.cos(k * 2.4), -.42 + .07 * math.sin(k * 2.4), f + .82), .005, LW, n=4, tint=1.2) or [beam((1.4 + .068 * math.cos(k * 2.4), -.42 + .068 * math.sin(k * 2.4), f + .7), (1.4 + .072 * math.cos(k * 2.4), -.42 + .072 * math.sin(k * 2.4), f + .81), .035, .003, PLAIN, ch=0, segs=1, tint=(1.1, 1.05, .95) if k % 2 else (.8, .2, .12))] for k in range(9)]; place('pet', (.9, -.35, f), -60, 'sleep'); place('work', (-1.1, -.95, f), -90, 'rack'); place('work', (.0, 1.25, f), 180, 'rack')
    # banners over the entrance, hung from the loft rail
    hang('b_crest', -1.62, -1.02, 2.3, 4.12, -.62, .03, 1.2, seed=1); hang('b_guard', -.72, -.12, 2.3, 4.12, -.62, .03, 1.2, seed=3); hang('b_crest', .18, .78, 2.3, 4.12, -.62, .03, 1.2, seed=5)
    globe((-.25, -1.35, 5.3), .24, 1.85, (1, .85, .6), 2, .95, 7.5); [box(-.3, -.2, -1.8, -.9, 5.3, 5.42, 'wood_dark', ch=.01, tint=1.1)]
    with at((0, 2.43, L)): pic('b_guard', -.68, -.24, .42, 2.05, 0, n=2, V=(.12, 1)); rod((-.74, -.01, 2.06), (-.18, -.01, 2.06), .013, LW, n=6, tint=BAM); [jingasa((x, -.03, 1.3), 0) for x in (-1.2, .3)]
    # loft: three made beds in a row, chests, a drying coat
    [bed((x, 1.42, L), 0, .8, 1.8, c, 1, seed=k) or place('bed', (x, 1.42, L), 180, 'futon') for k, (x, c) in enumerate(((-1.4, 'wave'), (-.48, 'stripe'), (.44, 'wave')))]; nagamochi((-1.3, -.12, L), 0, .9, .42, .42, (.8, .7, .6)); [sword((-1.3, -.12 + .1 * k, L + .45), 4 * k) for k in range(2)]; lampbox((-.02, .32, L), 0, .19, .38, 3, .8, (1, .88, .64), ft=.4); robe((-1.86, 1.4, L + 1.55), 90, .6, 1.0, (.16, .22, .38), (.9, .88, .8)); [jingasa((1.0, 2.3 - .02 * k, L + .02 + .05 * k), 10 * k, 0) for k in range(3)]


def dice(o, rz=0, n=0, s=.022):
    with at(o, rz): box(-s / 2, s / 2, -s / 2, s / 2, 0, s, PLAIN, ch=0, tint=1.1, segs=1); picflat(f'd{n % 6}', -s / 2, s / 2, -s / 2, s / 2, s + .0006); pic(f'd{(n + 2) % 6}', -s / 2, s / 2, 0, s, -s / 2 - .0006)


def brewery():
    """Zenbei: pale cedar and white steam. Two great open vats, the steamer, the green cedar ball in the high dark"""
    fresh(); f = F
    staves((-1.2, -1.42, f), .60, .66, 1.32); staves((-1.2, .10, f), .60, .66, 1.32, tint=(.95, .82, .66), fill=.74, brew=(1.12, 1.08, .92)); paddle((-1.32, -1.3, f + 1.06), (-.75, -1.72, f + 2.35)); paddle((-1.15, .3, f + .95), (-1.72, -.1, f + 2.3))
    beam((-1.86, -.62, f + 1.36), (-.62, -.70, f + 1.36), .22, .045, LW, tint=(1., .9, .75)); tub((-1.42, -.66, f + 1.385), .15, .2, (1.1, .98, .8)); [place('work', p, r, 'vat') for p, r in (((-.36, -1.35, f), -90), ((-.36, .15, f), -90), ((-.72, 1.02, f), -150))]; anchor('anchor_steam', (-1.2, -1.42, f + 1.5))
    # third vat resting under its straw lid
    staves((-1.38, 1.55, f), .44, .48, .95, n=22, hoops=(.15, .55, .85), fill=.7); lathe('straw', [(.52, .93), (.54, .97), (.3, 1.03), (.05, 1.09), (.001, 1.1)], (-1.38, 1.55, f), n=20, sm=35, tint=(1.05, .95, .75)); rope([(-1.86, 1.55, f + .98), (-1.6, 1.4, f + 1.07), (-1.38, 1.52, f + 1.11), (-1.1, 1.7, f + 1.05), (-.9, 1.62, f + .97)], .016, .8); pic('l5', -1.5, -1.26, f + .5, f + .74, 1.055)
    # clay stove with the rice steamer
    with at((-.16, 2.04, f)): q = lambda z, k: np.c_[superring(.44 * k, .36 * k, 28, 3.5), np.full(28, z)]; grid(PLAIN, np.array([q(0, 1.03), q(.05, 1.03), q(.3, 1.), q(.46, .95), q(.5, .9), q(.5, .05)]), wrap=True, sm=60, tint=(.78, .6, .46)); extrude('wood_dark', [(-.14, .05), (.14, .05), (.14, .2), (.08, .29), (-.08, .29), (-.14, .2)], -.375, -.2, tint=.15); embers((0, -.33, .07), .07, 6); [rod((-.08 + .08 * k, -.62, .04), (-.05 + .05 * k, -.26, .08), .024, 'bark_a', n=6, tint=1.2) for k in range(3)]; steamer((0, 0, .47)); cbox(-.44, .44, -.36, .36, 0, 1.2); anchor('anchor_fire', (0, -.36, .1))
    place('cook', (-.05, 1.42, f), 180, 'hearth'); lampbox((.52, 2.2, f), 0, .22, .5, 1, .9, (1, .9, .72), ft=.7)
    # casks with their marks, the small one says vinegar
    [keg((x, y, f + z), .235, .43, c, r) for x, y, z, c, r in ((1.22, 2.12, 0, 'l0', 0), (1.68, 2.14, 0, 'l0', -15), (1.64, 1.64, 0, 'l0', -70), (1.45, 2.13, .43, 'l0', -8))]; keg((1.62, 1.62, f + .43), .16, .28, 'l2', -70); cbox(.98, 1.9, 1.9, 2.38, f, f + .85); cbox(1.42, 1.9, 1.4, 1.9, f, f + .7)
    # mortar and pestle, trays of koji, ladles
    lathe(LW, [(.17, 0), (.19, .1), (.15, .2), (.24, .4), (.24, .43), (.2, .43), (.12, .3), (.001, .27)], (1.42, .84, f), n=16, sm=35, tint=(.95, .82, .66)); ball((1.42, .84, f + .3), .15, PLAIN, 1.15, 10, 6, .5); cbox(1.22, 1.62, .64, 1.04, f, f + .43); rod((1.36, .78, f + .36), (1.66, .98, f + 1.25), .035, LW, n=8, tint=1.05); place('work', (.88, .86, f), 90, 'rice'); kojitray((1.52, .12, f), 90, 5, .6, .36)
    low_table((.92, 1.42, f), 0, .4, .3, .24, (1.05, .9, .7)); [cup((.82 + .1 * k, 1.42, f + .24), (1., 1., .98) if k else (.5, .65, .75), .035, .05, False) for k in range(3)]; bottle((.98, 1.52, f + .24), .22, .045, (.95, .93, .88)); seat((.55, 1.25, f), 60, 'meal', 'stripe', .46); place('sit', (.5, .8, f), 40, 'tea'); place('sit', (.2, 1.25, f), 70, 'tea')
    # high front: cedar ball from the ridge, filter bags on a line, ladles on the wall
    box(-.36, -.24, -1.75, -.95, 5.3, 5.42, 'wood_dark', ch=.01, tint=1.1); cedar_ball((-.3, -1.35, 5.3), .44, cord=.95, n=220); globe((.62, -1.05, 5.0), .15, 1.5, (1, .9, .72), 2, .95, 7.5); rod((.62, -1.05, 5.0), (.62, -1.05, 5.5), .006, 'wood_dark', n=4); line = sag((-1.88, -.62, 4.2), (1.05, -.62, 4.15), .1, 9); rope(line, .008)
    for k in range(5): x = -1.55 + .46 * k; P = np.array([[(x + .15 * u, -.66 - .02 * math.sin(v * 3) * (1 - abs(u)), 3.28 + .82 * v) for u in np.linspace(-1, 1, 5)] for v in np.linspace(0, 1, 4)]); [grid(PLAIN, P, P[..., [0, 2]], flip=q, sm=80, tint=(1.05, 1.0, .88)) for q in (0, 1)]
    with at((-1.87, -.66, 0), 90): pegs(-1.3, 1.5, 0, 2.45, 7); [(rod((-1.1 + .4 * k, -.08, 2.42), (-1.1 + .4 * k, -.08, 2.0 - .06 * (k % 2)), .009, LW, n=5, tint=1.1), lathe(LW, [(.05, 1.86 - .06 * (k % 2)), (.055, 2.0 - .06 * (k % 2)), (.045, 2.0 - .06 * (k % 2)), (.001, 1.9 - .06 * (k % 2))], (-1.1 + .4 * k, -.08, 0), n=9, tint=(1.05, .95, .75))) for k in (0, 1, 3, 5, 6)]
    # the house mark over the stove, the brewers' altar over the door, sieves upstairs
    board('l0', (-.16, 2.40, 2.42), 0, .66, .66, (.36, .26, .22)); kamidana((0, -2.425, 2.86), 180); [sieve((-1.05 + .5 * k, 2.44, L + 1.35 + .13 * (k % 2)), (.22, .19, .23, .17)[k]) for k in range(4)]
    # loft: koji room, bed beside the oldest cask, seed rice
    goza(-1.80, .72, -.40, 1.50); koji_rack(-.62, -.22, 1.42, seed=1); koji_rack(-1.34, -.22, 1.42, h=1.46, seed=4); cbox(-.72, -.52, -.25, 1.45, L, L + 1.6); [kojitray((-.98, y, L + .015), 90, k, .60, .36) for y, k in ((.02, 3), (.68, 5))]
    bed((-.90, 2.0, L), -90, .78, 1.75, 'rings', 1, seed=4); place('bed', (-.90, 2.0, L), 270, 'futon'); place('bed', (-.90, 2.0, L), 270, 'nap'); lampbox((.22, 1.72, L), 0, .2, .42, 3, .95, (1, .9, .7), ft=.7); [keg((x, y, L + z), .22, .4, 'l0', r) for x, y, z, r in ((.62, 2.14, 0, 0), (1.10, 2.14, 0, -20), (.86, 2.14, .4, -8))]; [sack((1.62, 2.12 - .44 * k, L), .19, .4, label='l1', seed=k) for k in range(2)]; [sandals((.10, 1.30, L), 60)]


def festival_store():
    """Yosaku: vermilion, purple and gold. The portable shrine under its phoenix, the paper dragon flying overhead, the lion that eats bowls"""
    fresh(); f = F
    mikoshi((-.62, 1.62, f), 0, .92, 2.0)
    # the dragon winds from the loft rail through the high front
    t = np.linspace(0, 1, 22); P = np.stack([1.35 - 2.75 * t + .12 * np.sin(t * 9), -1.35 + .55 * np.sin(t * 7.5 + 2.4), 4.05 + .42 * np.sin(t * 8.5 + .6) - .45 * t], 1); P[-1] = P[-2] + unit(P[-2] - P[-3]) * .08 + A(.02, -.07, 0); P[-1] = P[-2] + A(-.03, -.09, -.01); dragon(P, .17, 1.25); [rod((p[0], p[1], p[2] + .1), (p[0], p[1], 5.2 - .55 * abs(p[0])), .004, 'straw', n=3, caps=False, tint=.7) for p in P[2:-1:5]]
    # great drum on its cradle, facing the lane
    rack_cradle((-1.36, -1.28, f), 90, .46, .8); drum((-1.36, -1.28, f + .74), .44, .72, 90, 90, (1.0, .42, .28), 22); cbox(-1.78, -.95, -1.7, -.86, f, f + 1.2); beater((-.92, -1.72, f + .02), (-.86, -1.3, f + .03)); beater((-.84, -1.74, f + .02), (-.78, -1.34, f + .03)); place('work', (-.42, -1.28, f), -90, 'drum')
    # lion on its chest, jaw being mended
    coffer((-1.5, -.12, f), 90, .8, .52, .5, (.5, .1, .07), legs=.04); lion((-1.42, -.12, f + .5), 90, 0, 1.18); P2 = np.array([[(-1.72 + .30 * v + .04 * math.sin(u * 9), -.12 + .34 * u, f + .52 + .16 * (1 - v) * (1 - .5 * u * u)) for u in np.linspace(-1, 1, 9)] for v in (0, .4, .8)]); skin('scale', P2, both=True, tint=.8); place('work', (-.72, -.12, f), -90, 'chests'); [lathe(PLAIN, [(.001, 0), (.035, .012), (.03, .016), (.001, .006)], (-1.02 + .06 * k, .18 + .05 * (k % 2), f), n=5, tint=(.2, .38, .75)) for k in range(3)]; tub((-1.05, .42, f), .09, .11, (.9, .75, .6))
    # hats with paper flowers, fans and masks on the left wall
    for k in range(3):
        with at((-1.86, -1.75 + .62 * k, 2.12), 90, 78): lathe('straw', [(.2, 0), (.205, .012), (.1, .07), (.001, .1)], n=16, sm=35, tint=1.05); [ball((.13 * math.cos(q), .13 * math.sin(q), .06), .034, PLAIN, ((1.1, .5, .55), (1.1, 1.05, .95), (1.1, .8, .25))[k], 7, 4) for q in np.arange(5) * 1.2566]
    for k, (y, col) in enumerate(((.32, (1.1, 1.05, .95)), (.68, (.85, .16, .1)))): mask((-1.86, y, 2.1), 90, col, k)
    # right corner: paper lanterns on poles, work bench, brazier
    for k in range(4):
        x, y = 1.72 - .02 * k, 2.25 - .30 * k; rod((x, y, f), (x + .06, y, 2.72), .016, LW, n=6, tint=(.5, .15, .1)); pr = [(.05, 0), (.115, .05), (.13, .16), (.115, .27), (.05, .32)]; lathe(PLAIN, pr, (x - .13, y, 2.32), n=12, sm=60, tint=(1.15, 1.05, .9)); [lathe('wood_dark', [(.001, q), (.056, q), (.056, q + .02), (.001, q + .02)], (x - .13, y, 2.32), n=9, tint=.4) for q in (-.02, .32)]; tt = np.linspace(-2.4, -.7, 5) + 0; rod((x + .05, y, 2.68), (x - .13, y, 2.67), .008, 'wood_dark', n=5)
    low_table((1.32, 1.22, f), 90, .75, .42, .3, (1., .62, .48)); [sheet(c, (1.3, 1.05 + .3 * k, f + .302), 80 + 10 * k, .2, .24, .02, t) for k, (c, t) in enumerate((('wagasa', 1.), ('scale', 1.)))]; jar((1.42, 1.5, f + .3), .05, .1, (.9, .85, .7), False); [rod((1.42, 1.5, f + .33), (1.45 + .02 * k, 1.52, f + .52), .005, LW, n=4) for k in range(3)]; seat((.82, 1.22, f), 90, 'meal', 'hemp', .5); place('sit', (.72, .55, f), 60, 'tea'); hibachi((1.45, .55, f), .2, .25, (.55, .16, .1)); place('cook', (1.02, .75, f), 90, 'hearth'); [drum((1.55, -.12, f + .13 + .26 * k), .2, .24, 0, 0, ((1., .42, .28), (.4, .2, .16))[k % 2], 14, False) for k in range(2)]; [tsuzumi((1.35, -.42, f), 20)]; cbox(1.32, 1.8, -.35, .12, f, f + .6)
    hang('b_fest', .92, 1.42, .95, 2.9, 2.38, .03, 1.2, seed=2); pic('b_tomoe', -1.75, -1.2, 1.2, 2.93, 2.408, n=2, V=(.2, 1))
    globe((.42, -.75, 3.0), .17, .16, (1, .75, .45), 1, .95, 7); globe((.12, .55, 2.98), .13, .14, (1, .6, .4), 2, .7, 6); lampbox((.32, 2.22, f), 0, .2, .42, 3, .7, (1, .82, .58), 'wood_red', 1.)
    for k in range(3): kite(('l4', 'wagasa', 'l4')[k], (-.66 + .66 * k, -2.42, 3.12 + .08 * (k == 1)), 180, .44, .44, .3)       # kites over the door, the great one upstairs
    kite('big', (-.62, 2.42, L + 1.42), 0, .62, .99, .5)
    # loft: he sleeps beside the old things
    bed((-.35, 1.35, L), 0, .85, 1.75, 'hemp', 1, seed=6); place('bed', (-.35, 1.35, L), 180, 'futon'); [coffer((-1.45, y, L), 90, .85, .55, .5, t, seed=k) for k, (y, t) in enumerate(((1.9, (.5, .1, .07)), (.95, (.2, .15, .15))))]; lion((-1.42, 1.92, L + .5), 60, 0, .85); [wagasa((-1.35, .1, L + .5), 30, -100, 0, .45, .16, .6, 'wagasa', ribs=20)]; lampbox((.28, 1.9, L), 0, .19, .4, 4, .75, (1, .82, .58), 'wood_red', 1.); crate((.72, 1.45, L), 10, .55, .4, .36, label='l4'); drum((.75, 2.15, L + .22), .2, .3, 30, 90, (1., .42, .28), 14); [shut((-1.86, .0 + .1 * k, L), 0, 0, 6, .85, t) for k, t in enumerate(((.95, .13, .07), (.45, .15, .5)))]


def mask(p, rz=0, tint=1., kind=0):
    """fox (0) or red long-nosed goblin (1), front to -y"""
    with at(p, rz):
        w = lambda z: .085 * math.sqrt(max(0, 1 - (z / .125) ** 2)) * (1 + .12 * (z > 0)) + .004; P = np.array([[(w(z) * u, -.05 * (1 - u * u) ** .7 * (1 - (z / .14) ** 2) - .008, z) for u in np.linspace(-1, 1, 9)] for z in np.linspace(-.12, .12, 9)]); grid(PLAIN, P, P[..., [0, 2]], sm=80, tint=tint)
        for s in (-1, 1):
            if kind == 0: grid(PLAIN, [[(s * .03, -.03, .09), (s * .085, -.02, .07)][::s], [(s * .066, -.02, .19), (s * .068, -.018, .19)][::s]], sm=30, tint=tint); beam((s * .025, -.058, .02), (s * .062, -.042, .04), .014, .004, PLAIN, up=(0, -1, 0), ch=0, segs=1, tint=.08); beam((s * .04, -.05, -.03), (s * .075, -.03, -.015), .007, .004, PLAIN, up=(0, -1, 0), ch=0, segs=1, tint=(.85, .15, .1))
            else: ball((s * .034, -.05, .03), .014, 'metal_gold', 1., 7, 5); beam((s * .015, -.058, .055), (s * .066, -.04, .075), .02, .008, PLAIN, up=(0, -1, 0), ch=0, segs=1, tint=.1)
        if kind: rod((0, -.05, .0), (0, -.17, .015), .015, PLAIN, n=8, tint=tint, r1=.011)
        else: ball((0, -.068, -.03), .012, PLAIN, .1, 6, 4)
        beam((-.03, -.05, -.065), (.03, -.05, -.065), .009, .004, PLAIN, up=(0, -1, 0), ch=0, segs=1, tint=(.7, .1, .08))


def treasury():
    """Den'emon's treasure behind bars, watched by Ganpei who knits: black lacquer and gold, and the biggest chest is empty"""
    fresh(); f = F
    # red carpet, the great empty chest before the golden screen
    rug(-.92, .92, .1, 1.98, f, 'fabric_red', .75, (.95, .7, .3)) ; screen('scr_gold', (-.1, 2.22, f), 0, 6, .40, 1.62, 14, back='wave'); coffer((-.25, 1.66, f + .012), 0, 1.02, .56, .62, BLACK, open_=62)
    # cage of black bars along the left: chests stacked to the shelf, celadon, silk
    x = -.98; [box(x - .03, x + .03, y - .03, y + .03, f, 2.98, 'wood_dark', ch=.008, tint=.5) for y in (-.5, .5, 1.5)]; [box(x - .022, x + .022, -.5, 1.5, z, z + .05, 'wood_dark', ch=.005, tint=.5) for z in (f, 1.25, 2.2, 2.92)]; [beam((x, -.5 + .1 * k, f), (x, -.5 + .1 * k, 2.95), .026, .026, 'wood_dark', ch=0, caps=(0, 0), segs=1, tint=.32) for k in range(1, 20) if k % 10]; [beam((-1.88 + .1 * k, 1.5, f), (-1.88 + .1 * k, 1.5, 2.95), .026, .026, 'wood_dark', ch=0, caps=(0, 0), segs=1, tint=.32) for k in range(9)]; [beam((-1.88 + .1 * k, -.5, f), (-1.88 + .1 * k, -.5, 2.95), .026, .026, 'wood_dark', ch=0, caps=(0, 0), segs=1, tint=.32) for k in range(9)]; [box(-1.9, x, y - .022, y + .022, z, z + .05, 'wood_dark', ch=.005, tint=.5) for y in (-.5, 1.5) for z in (f, 1.25, 2.2, 2.92)]; box(x + .01, x + .06, .42, .58, 1.18, 1.36, 'metal_gold', ch=.01, tint=.9); cbox(-1.9, x + .03, -.53, 1.53, f, 2.9)
    [coffer((-1.55, y, f + z), 90, w, .48, h, t, legs=.03, col=False) for y, z, w, h, t in ((-.05, 0, .72, .44, (.42, .08, .06)), (.98, 0, .82, .5, BLACK), (-.05, .44, .62, .36, BLACK), (1.0, .5, .68, .4, (.42, .08, .06)))]; box(-1.88, -1.16, -.46, 1.46, 1.42, 1.46, FL, ch=.006, tint=.9); [pot_fine((-1.52, y, 1.46), h, r, t, b) for y, h, r, t, b in ((-.2, .4, .14, (.72, .86, .8), (.3, .5, .42)), (.2, .5, .15, (.95, .97, 1.), (.14, .25, .55)), (1.2, .36, .15, (.35, .5, .66), (.8, .6, .25)))]; [silkroll((-1.52 + .02 * k, .55 + .12 * k, 1.46), 0, .055, .5, c) for k, c in enumerate(('wave', 'hemp', 'rings'))]; silkroll((-1.52, .61, 1.555), 0, .055, .5, 'stripe'); silkroll((-1.52, .73, 1.555), 3, .055, .5, 'hemp'); [coins((-1.28 + .04 * (k % 3), .28 + .045 * (k // 3), 1.46), 3 + k % 4) for k in range(8)]; lampbox((-1.5, .47, f), 0, .15, .3, 1, .8, (1, .85, .5), ft=.3)
    # counting desk behind the stair
    cabinet((1.52, 2.0, f), 0, .74, .38, .62, 2, .06, (.9, .5, .38)); scales((1.42, 2.18, f + .62), -10); [coins((1.66 + .042 * (k % 3), 2.1 + .045 * (k // 3), f + .62), 2 + (k * 3) % 6) for k in range(7)]; [box(1.60 + .075 * k, 1.665 + .075 * k, 2.26, 2.3, f + .62, f + .632, 'metal_gold', ch=.003, tint=1.1) for k in range(3)]; booklet((1.3, 2.06, f + .62), 10, 3); lampbox((1.74, 1.72, f), 0, .22, .52, 2, .95, (1, .86, .55), 'metal_gold', .5); place('work', (.65, 1.25, f), 170, 'chests'); pic('p5', 1.24, 1.5, 1.55, 1.94, 2.406, n=2); pic('p6', 1.54, 1.8, 1.5, 1.89, 2.406, n=2)
    # the watchman's corner by the door: crate, knitting, mittens on a string, dog, brazier
    crate((-1.52, -1.28, f), 90, .52, .42, .4, (.75, .66, .56)); cushion((-1.5, -1.28, f + .4), 90, 'patch', .42, .07); place('sit', (-1.22, -1.28, f), 90, 'crate'); basket((-1.55, -.82, f), .17, .18, 1.); [ball((-1.55 + .08 * math.cos(q), -.82 + .08 * math.sin(q), f + .2), .065, PLAIN, c, 9, 7) for q, c in ((0, (.85, .2, .14)), (2.1, (.95, .75, .35)), (4.2, (.3, .45, .7)))]; [rod((-1.6 + .05 * k, -.85, f + .18), (-1.4 + .06 * k, -.72, f + .42), .004, LW, n=4, tint=1.2) for k in range(2)]; line = sag((-1.87, -2.2, 2.02), (-1.87, -.62, 2.02), .1, 9); rope(line, .005); 
    for k in range(6): 
        c = ((.85, .2, .14), (.3, .45, .7), (.95, .75, .35), (.35, .55, .35), (.95, .92, .85), (.6, .3, .55))[k]; p = line[1] * (1 - k / 5) + line[7] * (k / 5) - A(-.02, 0, .08 + .06 * math.sin(k / 5 * 3.1))
        with at(p, 90): lathe(PLAIN, [(.001, -.12), (.035, -.10), (.044, -.05), (.034, 0), (.036, .04), (.001, .04)], n=8, sm=70, tint=c); ball((.045, 0, -.045), .018, PLAIN, c, 6, 5, 1.5); lathe(PLAIN, [(.037, .015), (.039, .03), (.037, .045)], n=8, tint=(1.1, 1.05, .95))
    hibachi((-.98, -1.86, f), .19, .24, (.2, .17, .17), True); place('cook', (-.52, -1.72, f), -70, 'hearth'); seat((-.62, -1.35, f), -35, 'meal', 'patch', .46); P = np.array([[(1.12 + .36 * r * math.cos(a), -.42 + .33 * r * math.sin(a), f + .012 + .07 * (r > .8) * (r < 1.05)) for a in np.arange(17) / 16 * 6.2832] for r in (.01, .7, .88, 1.0, 1.08)]); grid(PLAIN, P[::-1], P[::-1][..., :2], sm=70, tint=(.5, .42, .4)); place('pet', (1.12, -.42, f), -90, 'sleep'); bowl((.72, -.18, f), .1, (.55, .5, .45)); place('work', (.0, -1.75, f), 0, 'door'); rod((-1.7, -1.75, f), (-1.86, -1.75, 1.7), .024, 'wood_dark', n=8, tint=.7, r1=.042)
    globe((-.3, -1.2, 5.3), .2, 2.1, (1, .82, .5), 3, .9, 7.5, hoop=.3); box(-.36, -.24, -1.6, -.8, 5.3, 5.42, 'wood_dark', ch=.01, tint=1.1)
    board('n4', (0, -2.40, 3.04), 180, .66, .46, (.2, .16, .16), V=(.27, .71)); kake('s_crane', (.18, 2.43, L + 2.22), 0, .52, 1.42)
    # loft: wrapped pictures, the great gold screen standing, five more put away
    goza(-1.0, .86, -.42, .50); folded_screens((-1.22, 1.46, L), 38, 5); cbox(-1.9, -.7, 1.5, 2.42, L, L + 1.4); screen('scr_gold', (-1.62, .42, L), 90, 4, .44, 1.5, 16, back='wave', frame_=(.16, .12, .12)); [silkroll((.98 + .13 * (k % 4), 2.18, L + .10 * (k // 4)), 90, .055, .42, ('wave', 'hemp', 'rings', 'stripe')[k % 4]) for k in range(8)]; coffer((.18, 2.12, L), 0, .8, .48, .5, BLACK); pot_fine((.18, 2.12, L + .5), .34, .12, (.85, .75, .5), (.5, .2, .12)); bed((-.12, .04, L + .01), -90, .80, 1.7, 'patch', .6, seed=2); place('bed', (-.12, .04, L), 270, 'futon'); lampbox((-.62, 1.02, L), 0, .2, .42, 4, .95, (1, .85, .5), 'metal_gold', .5); anchor('anchor_cat', (.62, 1.2, L), 0)


def smugglers():
    """Roku and O-Shima: from the door, old crates and a rag of sail; behind it a map, dice, one candle, a trap door. Beds under the roof"""
    fresh(); f = F; SAIL = (.24, .40, .40)
    # the heap everybody sees: broken crates, straw
    for x, y, z, r, w, d, h, t in ((-1.5, -1.95, 0, 8, .6, .42, .42, .7), (-1.52, -1.38, 0, -6, .62, .5, .45, .78), (-1.45, -1.9, .42, -14, .55, .4, .38, .85), (-.92, -.95, 0, 20, .5, .4, .36, .65), (-1.5, -1.36, .45, 12, .5, .4, .36, .72)): crate((x, y, f + z), r, w, d, h, np.multiply((1.0, .92, .8), t))
    u, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 9)); q = np.clip(1 - np.hypot(u, v), 0, 1); grid('straw', np.stack([-1.42 + .46 * u, -.86 + .34 * v, f + .005 + .40 * q ** .8 * (1 + .16 * wob(u * 5, v * 5, 3))], -1), sm=50, tint=(1.0, .9, .68)); [beam((-1.4 + .5 * (r.random() - .5), -.85 + .4 * (r.random() - .5), f + .3 * r.random()), (-1.4 + .9 * (r.random() - .5), -.85 + .8 * (r.random() - .5), f + .1 + .3 * r.random()), .008, .004, 'straw', ch=0, segs=1, tint=1.2) for r in [rnd('st', k) for k in range(36)]]
    # sail across the beam, patched, half drawn
    u, v = np.meshgrid(np.linspace(0, 1, 19), np.linspace(0, 1, 7)); P = np.stack([-1.88 + 1.36 * u, -.52 + .05 * np.sin(u * 19) * (1.1 - v) + .02 * np.sin(v * 5 + u * 3), f + .06 + 2.62 * v - .10 * np.sin(u * 3.14) * v ** 4], -1); [grid(PLAIN, P, P[..., [0, 2]], flip=k, sm=80, tint=SAIL if not k else np.multiply(SAIL, .85)) for k in (0, 1)]; rod((-1.9, -.52, 2.98), (-.46, -.52, 2.98), .02, LW, n=6, tint=BAM); [lathe_ring((-1.8 + .16 * k, -.52, 2.97), (1, 0, 0), .03, .004, 'tile_roof') for k in range(9)]; pic('patch', -1.35, -1.0, .95, 1.3, -.60, tint=.8, U=(.5, .8), V=(.4, .7)); pic('patch', -.98, -.74, 1.75, 2.02, -.60, tint=.8, U=(.1, .4), V=(.6, .9)); cbox(-1.9, -.52, -.58, -.46, f, 2.9)
    # table on two kegs: map, dice, cards, coins, knife
    [keg((-1.3 + .0 * k, .22 + .66 * k, f), .2, .38, 'l3', 60 * k) for k in range(2)]; box(-1.72, -.86, -.06, 1.14, f + .38, f + .42, LW, ch=.008, tint=(.8, .7, .6)); z = f + .42; cbox(-1.72, -.86, -.06, 1.14, f, z); u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7)); 
    with at((-1.3, .5, z), 84): skin('map', np.stack([u * .46, v * .37, .004 + .045 * np.clip(np.abs(u) - .82, 0, 1) * 3 * (1 + v)], -1), ao=.4)
    beam((-1.18, .30, z + .1), (-1.18, .30, z + .005), .022, .004, 'tile_roof', ch=0, segs=1, tint=1.8); rod((-1.18, .30, z + .1), (-1.19, .30, z + .21), .011, 'wood_dark', n=6, tint=.5); candle((-1.56, .02, z), .1, .12, 1, 1.0, 6.5); candle((-.96, 1.04, z), .05, .06, None); [dice((-1.02 + .05 * k, .12 + .035 * (k % 2), z), 37 * k, 3 * k + 1) for k in range(3)]; bowl((-.98, .24, z), .045, (.14, .12, .12)); [sheet(f'c{k % 4}', (-1.1 + .055 * k, .92 + .01 * k, z + .001 * k), 12 * k - 20, .045, .068, .003) for k in range(5)]; [coins((-1.5 + .042 * (k % 3), .95 + .04 * (k // 3), z), 2 + k % 4) for k in range(6)]; bottle((-1.6, .78, z), .2, .045, (.3, .4, .38)); cup((-.95, .72, z), (.45, .5, .45), .036, .05, False)
    [crate((x, y, f), r, .4, .36, .3, (.8, .7, .6), col=False) or place('sit', (px, py, f), pr, u_) for x, y, r, px, py, pr, u_ in ((-1.3, 1.52, 4, -.92, 1.42, -30, 'crate'), (-.52, .5, 88, -.5, .5, -90, 'crate'))]; [place('sit', p, r, 'meal') for p, r in (((-.62, 1.15, f), -60), ((-.4, .05, f), -110))]
    # the wall map with threads, notes; salt under straw
    with at((0, 2.405, 0)): pic('map', -.62, .38, 1.42, 2.25, 0, n=2, tint=.92); pic('p5', .48, .74, 1.7, 2.08, 0); pic('p4', -.96, -.70, 1.55, 1.93, 0); K = ((-.45, 2.0), (.2, 1.63), (.6, 1.95), (-.82, 1.86), (-.45, 1.68)); [rope([(a[0], -.012, a[1]), (b[0], -.012, b[1])], .0035, (1., .14, .08), 3, PLAIN) for a, b in zip(K, K[1:])]; [lathe_disc((a[0], -.012, a[1]), .014, 'metal_gold') for a in K]
    [sack((x, y, f + zz), .2, .42, (.95, .9, .8), label='l3' if i % 2 == 0 else None, seed=i) for i, (x, y, zz) in enumerate(((-.72, 2.15, 0), (-.28, 2.18, 0), (.16, 2.16, 0), (-.5, 2.18, .34), (-.05, 2.2, .34)))]; cbox(-.95, .38, 1.95, 2.4, f, f + .7); candle((.42, 2.2, f), .08, .3, 2, .6, 4.5)
    # trap door: black hole, ladder, raised lid
    x0, x1, y0, y1 = 1.05, 1.72, 1.42, 2.02; flat('wood_dark', x0, x1, y0, y1, f + .004, tint=.03, ao=0); [box(*q, f, f + .05, 'wood_dark', ch=.008, tint=.8) for q in ((x0 - .06, x1 + .06, y0 - .06, y0), (x0 - .06, x1 + .06, y1, y1 + .06), (x0 - .06, x0, y0, y1), (x1, x1 + .06, y0, y1))]; [rod((x, 1.9, f + .0), (x + .02, 2.02, f + .62), .022, LW, n=6, tint=.8) for x in (1.2, 1.55)]; [rod((1.2, 1.91 + .06 * k, f + .08 + .3 * k), (1.56, 1.91 + .06 * k, f + .08 + .3 * k), .016, LW, n=6, tint=.8) for k in range(2)]
    with at((1.86, 1.72, f + .03), -90, 8): planks(-.34, .34, 0, .74, 0, .17, .03, FL, .8); [box(-.34, .34, -.06, -.03, z, z + .06, 'wood_dark', ch=.004, tint=.7) for z in (.12, .56)]; lathe_ring((0, -.06, .66), (0, 1, 0), .04, .006, 'tile_roof')
    place('work', (.72, 1.7, f), 90, 'hatch'); lantern_hood((.86, 2.2, f), 3)
    # under the stair: goods half under straw matting, a boat oar, ropes
    crate((1.52, .02, f), 90, .56, .44, .4, (.85, .75, .62), 'l3'); crate((1.5, .02, f + .4), 84, .46, .38, .3, (.7, .62, .55), 'l5'); place('work', (.78, .1, f), 90, 'crates'); rolls((1.5, .72, f), 90, 3, .55, .07, ((.24, .4, .4), (.7, .62, .45))); rod((1.78, .95, f), (1.86, 1.12, 2.5), .02, LW, n=7, tint=.8); beam((1.775, .94, f + .02), (1.80, .98, f + .55), .13, .02, LW, tint=.8, segs=1); coil((.95, .62, f), .15, 5, .02); hibachi((.62, 1.22, f), .16, .2, (.3, .26, .24)); place('cook', (.2, 1.42, f), 110, 'hearth')
    # high front: rope ladder to the gable, disguises on a pole from the rail
    rod((-1.88, -.72, 4.3), (.98, -.72, 4.3), .018, LW, n=6, tint=BAM); [robe((x, -.72, 4.27), 0, .5, .98, t, c, cell=ce) for x, t, c, ce in ((-1.38, (.4, .33, .25), (.8, .7, .5), None), (-.42, 1., (.9, .85, .75), 'stripe'), (.52, (.75, .33, .12), (.9, .6, .3), None))]; 
    with at((-.9, -.76, 3.85), 0, 78): lathe('straw', [(.24, 0), (.245, .012), (.12, .1), (.001, .15)], n=18, sm=35, tint=.95)
    globe((-.15, -1.45, 5.3), .13, 1.55, (.9, .75, .5), 4, .5, 6, hoop=.3)
    # bells on a thread over the door: nobody comes in unheard
    P = sag((-1.3, -2.40, 2.98), (1.3, -2.40, 3.02), .14, 9); rope(P, .005, (.6, .5, .4)); [rope([P[k], P[k] - A(0, 0, .06 + .02 * (k % 3))], .003, .7, 3) or lathe('metal_gold', [(.03, -.075), (.027, -.035), (.014, -.008), (.001, 0)], P[k] - A(0, 0, .06 + .02 * (k % 3)), n=9, sm=60, tint=.85) for k in range(1, 8)]
    robe((-1.2, 2.39, L + 1.52), 0, .5, .98, (.13, .12, .13), (.75, .7, .6))
    # loft: quilts on straw, the hammock across the rail, the great map, lookout stool by the gable, lantern for signals
    u, v = np.meshgrid(np.linspace(-1.88, .02, 7), np.linspace(.78, 2.42, 7)); grid('straw', np.stack([u, v, L + .02 + .02 * wob(u * 2, v * 2, 3)], -1), sm=70, tint=(1.15, 1.05, .85)); [bed((-.93, y, L + .02), r, .72, 1.7, c, 1, (.5, .42, .36), .85, seed=k) or place('bed', (-.85, y, L), 90, 'futon') for k, (y, r, c) in enumerate(((2.02, 91, 'patch'), (1.18, 88, 'stripe')))]
    goza(-1.15, .92, -.42, .66)
    hammock((-1.62, -.10, L + 1.16), (.60, .12, L + 1.24), .50, .60); rope([(.815, .143, L + 1.335), (.90, .147, L + 1.74), (.985, .15, 5.44)], .011); [rope([(.90, y, 5.44), (.90, y, 5.61), (1.07, y, 5.61), (1.07, y, 5.44), (.90, y, 5.44)], .011) for y in (.135, .165)];      # up to the purlin, two turns round it rod((-1.88, -.12, L + 1.27), (-1.80, -.12, L + 1.27), .02, 'tile_roof', n=6, tint=IRON)
    # the coast at full size on the wall over the pillows, where the stair looks, routes in red thread; tide table and orders beside it
    with at((-1.875, 1.58, L), 90): pic('map', -.62, .62, .50, 1.53, 0, n=2, tint=1.05); [rod((-.68, -.012, z), (.68, -.012, z), .016, LW, n=6, tint=BAM) for z in (.49, 1.54)]; K = ((-.42, 1.32), (.12, 1.04), (.46, 1.26), (.28, .68), (-.28, .78)); [rope([(a[0], -.014, a[1]), (b[0], -.014, b[1])], .004, (1., .14, .08), 3, PLAIN) for a, b in zip(K, K[1:])]; [lathe_disc((a[0], -.016, a[1]), .017, 'metal_gold') for a in K]; pic('p5', -.96, -.74, .98, 1.31, 0); pic('p4', -1.24, -1.02, .86, 1.19, 0)
    crate((.52, 2.06, L), -8, .55, .42, .38, (.8, .7, .6), 'l3'); lampbox((.40, 2.06, L + .38), 6, .19, .38, 6, 1.0, (1, .85, .58), ft=.5); mask((.68, 1.96, L + .5), 0, (1.1, 1.05, .95), 0); lantern_hood((.42, 1.22, L), 5); [sack((1.18, 2.12 - .42 * k, L), .18, .38, (.95, .9, .8), label='l3', seed=k + 3) for k in range(2)]; mask((1.02, 2.41, L + 1.62), 0, (.85, .16, .1), 1); coil((-1.5, .42, L), .17, 5, .022); lathe(LW, [(.15, 0), (.15, .28), (.001, .28)], (.28, -.18, L), n=10, tint=.8); place('work', (.66, -.1, L), 0, 'hatch'); anchor('anchor_cat', (.52, .62, L), 30)


def lantern_hood(o, i):
    """shuttered lantern: iron cage, three sides closed, light through one"""
    with at(o):
        a = .085; [box(*q, 0, .26, 'tile_roof', ch=.004, tint=.5, segs=1) for q in ((-a, a, a - .008, a), (-a, -a + .008, -a, a), (a - .008, a, -a, a))]; [box(-a - .01, a + .01, -a - .01, a + .01, z, z + .02, 'tile_roof', ch=.004, tint=.6) for z in (0, .26)]; glowpane(-a + .008, a - .008, .02, .26, -a + .01, (1, .6, .3)); [beam((x, -a, .02), (x, -a, .26), .006, .006, 'tile_roof', ch=0, segs=1, tint=.5) for x in (-.03, .03)]; t = np.linspace(0, 3.14, 7); rope([(.07 * math.cos(q), 0, .28 + .1 * math.sin(q)) for q in t], .005, .6, 4, 'tile_roof'); anchor(f'anchor_lamp_{i}', (0, -.28, .22), radius=5, power=.6)


ROOMS = folded(dict(in_storehouse_a_1=rice_store, in_storehouse_a_2=guard_post, in_storehouse_a_3=brewery, in_storehouse_a_4=festival_store, in_storehouse_a_5=treasury, in_storehouse_a_6=smugglers), (1.895, -2.44, 2.445), dict(in_storehouse_a_1=.45, in_storehouse_a_2=.5, in_storehouse_a_3=.42, in_storehouse_a_4=.42, in_storehouse_a_5=.38, in_storehouse_a_6=.4))
