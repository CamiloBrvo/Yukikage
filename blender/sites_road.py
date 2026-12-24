"""Places along the road: the checkpoint, graves, the altar of the cave, the fox shrine, the charcoal burner, the ruined tower, the lookout and a tea stand."""
from sites_kit import *
from sites_hamlet import chime
from sites_water import rice_bags, lantern_post, lantern_small, coil

BLK = (.72, .7, .72); BURN = (.3, .28, .3); VER = (1.0, .92, .9); GW = (1.75, 1.7, 1.66); OCH = 'plaster_ochre'; OT = (1.05, 1., .95)


# ------------------------------------------------------------------------------------------------ checkpoint
def checkpoint_gate_a():
    """black roofed gate: passage 4 m, tiled roof with a walkway of snow, crest and lanterns"""
    px, h = 2.0, 3.6
    for sg in (-1, 1):
        x = sg * (px + .2); box(x - .22, x + .22, -.24, .24, -.05, 4.7, WD, tint=BLK, ch=.03, col=True); box(x - .34, x + .34, -.36, .36, -.6, .14, 'stone_block', tint=.95, ch=.04, col=True); box(x - .15, x + .15, 1.05, 1.35, -.05, 4.2, WD, tint=BLK, ch=.02, col=True); box(x - .24, x + .24, .95, 1.45, -.6, .1, 'stone_block', ch=.03)
        for z in (1.2, 3.1): box(x - .07, x + .07, 0, 1.3, z - .1, z + .1, WD, tint=BLK)
        S.lod or [box(x - .235, x + .235, -.255, .255, z, z + .1, 'metal_dark', ch=.004) for z in (.4, 2.0, 3.4)]
        # wing walls of black boards with a white top
        a, b = sorted((sg * (px + .42), sg * 4.45)); box(a, b, -.1, .1, -.5, .3, ROCK, ch=.03, tint=GREY * .7); wall(a, b, .3, 3.0, -.09, .18, PWH, PWH, tint=CASTLE, tint_in=CASTLE); planks(a, b, .3, 1.9, -.09, .22, .035, tint=BLK, battens=True)
        with at((0, 0, 0), rz=180): planks(-b, -a, .3, 1.9, -.09, .22, .035, tint=BLK, battens=True)
        for x_ in (sg * 4.38, sg * 3.3): box(x_ - .1, x_ + .1, -.16, .16, -.1, 3.05, WD, tint=BLK, ch=.02, col=True)
        for q in (0, 1):
            with at(((a + b) / 2, 0, 0), rz=180 * q), at((0, -.62, 0)): s = Slope((b - a) / 2 + .1, .62, 2.98, .34, .1, .0, 1., verge=(1, 1), seed=q); sl = s.snow(.08, .15, cs=2); s.tiles(.62, sl, m_=6); s.soffit(.5, tint=.8); s.col(nx=1, nd=1, th=.2); s.icicles(2, .25, seed=q)
        P = [(x_, 0, 3.36) for x_ in np.linspace(a - .1, b + .1, 4)]; sweep('tile_roof', P, [(-.1, -.06), (.1, -.06), (.1, .1), (-.1, .1)], tint=TILE); loaf(np.array(P) + A(0, 0, .1), .2, .12, seed=sg, over=.02)
        # open leaf folded back
        with at((sg * (px - .02), .1, 0), rz=90 * sg): u, v = (0, 1.9) if sg > 0 else (-1.9, 0); planks(u, v, .1, 3.4, 0, .24, .06, tint=BLK); planks(u, v, .1, 3.4, 0, .24, .02, tint=BLK, back=True); S.lod or [box(u, v, -.085, -.06, z - .06, z + .06, 'metal_dark', ch=.004) for z in (.45, 1.7, 3.0)]; studs(np.linspace(u + .15, v - .15, 5), (.45, 1.7, 3.0), -.085, .035); cbox(u, v, -.09, .06, .1, 3.4)
        S.lod or chochin((sg * (px + .2), -.62, 3.15), .19, .54, (1, .8, .55), anchor_i=1 + (sg > 0))
    box(-3.1, 3.1, -.2, .2, h, h + .42, WD, tint=BLK, ch=.03, col=True); box(-2.9, 2.9, -.14, .14, 4.3, 4.55, WD, tint=BLK, col=True); S.lod or [box(x - .1, x + .1, -.9, .9, h + .42, h + .62, WD, tint=BLK, cap_mat=PWH) for x in np.linspace(-2.6, 2.6, 7)]; studs(np.linspace(-1.8, 1.8, 7), [h + .21], -.2, .06, 'metal_gold')
    if not S.lod:      # crest: white disc, three flakes
        with at((0, -.215, h + .21)): t = np.arange(20) / 20 * 6.283; [sweep(PWH, [(r * math.cos(q), 0, r * math.sin(q)) for q in np.linspace(0, 6.283, 19)], [(-.006, -.012), (.006, -.012), (.006, .012), (-.006, .012)], tint=1.1) for r in (.19,)]; [beam((-.14 * math.cos(q), -.004, -.14 * math.sin(q)), (.14 * math.cos(q), -.004, .14 * math.sin(q)), .012, .035, PWH, up=(-math.sin(q), 0, math.cos(q)), ch=0, tint=1.1) for q in (.52, 1.57, 2.62)]
    with pitch(.3): gable_roof((0, 0, 0), 0, 3.75, 1.72, 4.42, 1.35, over=.95, verge=.6, seed=17, wall='wood_dark', T=.22, tint_wall=.7, oni=.9)
    seat(1, (-2.9, -1.0, 0), 10, 'gate', 'stand'); seat(2, (2.9, -1.0, 0), -10, 'gate', 'stand')


def guard_hut_a():
    """barrier guards' hut, open to the front above a counter"""
    X, Y, fl, zt = 2.7, 1.95, .4, 2.95; dx = .7
    footing(-X - .06, X + .06, -Y - .06, Y + .06, .2, seed=6)
    shell(X, Y, .18, zt, holes={0: [(-2.4, .3, 1.15, 2.4), (dx, dx + 1.8, .22, 2.42)]}, wins={1: [(-.8, .8, 1.3, 2.1)], 3: [(-.7, .7, 1.3, 2.1)]}, tint=.85, skipin=S.mid)
    box(-2.45, .35, -Y - .32, -Y + .3, 1.1, 1.17, WD, tint=1.6, col=True); box(dx, dx + 1.8, -Y - .03, -Y + .2, .14, .22, WD, tint=1.6)
    with pitch(.3): gable_roof((0, 0, 0), 0, X + .65, Y + .85, 2.72, 1.55, over=.85, verge=.62, seed=23, wall='wood_dark', T=.2, zb=zt - .05, tint_wall=.8, oni=.8); 
    S.lod or [beam((x, -Y - .02, 2.35), (x, -Y - .7, 2.72), .08, .1, WD, tint=1.1) for x in (-2.5, .45, 2.6)]
    S.lod or (chochin((.5, -Y - .45, 2.5), .17, .48, (1, .8, .55), anchor_i=1), noren(-2.4, .3, 2.1, 2.42, -Y - .1, 5, 'fabric_indigo', False)); step_stone(dx + .9, -Y - .35, 1.7, .5, -.4, .12, .04, 5)
    with at((X + .1, .4, 0), rz=90): firewood(-.9, .8, -.55, 0, 0, .9, 3)
    [seat(i, p, r, 'barrier', 'stand') for i, p, r in ((1, (-3.6, -Y - 1.0, 0), 0), (2, (2.9, -Y - 1.1, 0), 0))]; anchor('anchor_smoke', (1.2, .8, 4.6))
    if S.lod or S.mid: return
    xi, yi = X - .14, Y - .14; cbox(-X, X, -Y, Y, -.2, .22); flat(PLAIN, .5, xi, -yi, yi, .22, tint=(.6, .52, .45)); boards(-xi, .5, -yi, yi, fl, 'x', .26, tint=1.25); cbox(-X, .5, -Y, Y, .1, fl); box(.46, .54, -yi, yi, .2, fl, WD, tint=1.6); flat(WD, -xi, xi, -yi, yi, zt - .02, down=True, tint=1.4); cbox(-X, X, -Y, Y, zt, zt + .08); log((.5, -yi, zt - .14), (.5, yi, zt - .14), .1, .0, 1.4)
    tatami(-2.5, -.75, -.3, 1.75, fl + .04); desk((-1.5, -1.35, fl), 0); seat(1, (-1.5, -.75, fl + .05), 0, 'desk', 'work'); zabuton((-1.5, -.75, fl), 0, .5, 'fabric_indigo'); [box(-1.75 + .2 * i, -1.6 + .2 * i, -1.42, -1.25, fl + .3, fl + .34, PWH, ch=.002, rz=0) if 0 else None for i in range(2)]
    [futon((-2.0 + .95 * i, .75, fl + .04), 180, .8, 1.75, 'fabric_indigo', 1.4 - .3 * i) for i in range(2)]; [anchor(f'anchor_bed_{i + 1}', (-2.0 + .95 * i, .75, fl + .1), 180, use='futon') for i in range(2)]
    irori((1.6, .7, .24), .7, .7, 2.3); [bench((1.6 + a, .7 + b, .22), r, .9, .32, .36) for a, b, r in ((0, .85, 0), (-.8, 0, 90))]; seat(1, (1.4, 1.52, .58), 0, 'meal'); seat(2, (1.85, 1.52, .58), 0, 'meal'); seat(3, (.82, .7, .58), -90 + 180, 'tea'); seat(1, (1.6, -.05, .22), 180, 'hearth', 'cook')
    with at((2.52, -.55, .22), -90): rack_poles()
    andon((-.4, -1.5, fl), i=2); shelf((-xi, .0, fl), 90, .9, .26, seed=6) if 0 else None; room((0, 0, 1.6), (X, Y, 1.35))
def rack_poles(n=5):
    [box(-.55, .55, -.12, -.05, z, z + .06, WD, tint=1.3) for z in (.4, 1.5)]
    for i in range(n): x = -.45 + .9 * i / (n - 1); rod((x, -.15, 0), (x, -.13, 2.1), .017, WD, n=6, tint=1.5); (sweep('metal_dark', [(x, -.13, 2.1), (x, -.13, 2.2), (x, -.13, 2.4)], ring(1, 4), scale=[.018, .024, .002], sm=0, tint=1.7) if i % 2 else sweep('metal_dark', [(x - .1, -.13, 2.32), (x - .08, -.13, 2.16), (x, -.13, 2.1), (x + .08, -.13, 2.16), (x + .1, -.13, 2.32)], ring(.012, 5), tint=1.5))


def palisade_a():
    g = rnd('pal'); n = 15 if not S.lod else 6; w = 4 / n
    for i in range(n):
        x = -2 + w * (i + .5); h = 2.75 + .3 * g.random(); r = w * .52; m = 8 if not S.lod else 5; e = .02 * (g.random(4) - .5); P = [(x, 0, -.5), (x + e[0], e[1], h * .5), (x + e[2], e[3], h - .3), (x + e[2], e[3], h)]; sweep('bark_a' if i % 5 else WD, P, ring(1, m), scale=[r, r * .97, r * .92, .015], sm=45, tint=1.5 * (.75 + .4 * g.random())); S.lod or (g.random() < .7 and lathe(SN, [(r * .5, -.15), (r * .68, -.1), (r * .6, -.02), (r * .3, .045), (.001, .06)], (x + e[2], e[3] + .02, h), n=8, sm=80, ao=.6))
    for z in (.75, 2.05): beam((-2, .2, z), (2, .2, z), .13, .15, WD, tint=1.1, segs=2); S.lod or [sweep('straw', [(x - .07, .28, z - .05), (x - .08, -.15, z), (x + .08, -.15, z + .04), (x + .07, .28, z + .02)], ring(.018, 4), tint=.65) for x in np.arange(-1.7, 1.9, .8)]
    for x in (-1.5, 1.5): beam((x, .75, -.3), (x, .22, 1.95), .13, .13, WD, tint=1.1, segs=1)
    S.lod or loaf([(-1.95, .2, 2.12), (1.95, .2, 2.12)], .11, .07, seed=4); cbox(-2, 2, -.14, .27, -.5, 2.85)


# ------------------------------------------------------------------------------------------------ graves
def stupa_b():
    """hokyointo: stepped roof with four corner horns and a ringed spire"""
    G = np.array((1.05, 1.05, 1.02)); bx = lambda a, z0, z1, t=1., ch=.02, **k: box(-a, a, -a, a, z0, z1, ROCK, tint=G * t * 1.55, ch=ch, **k)
    bx(.52, -.4, .16, .85, .03); bx(.4, .16, .34); bx(.33, .34, .4, .9); bx(.27, .4, .86, 1.05); bx(.31, .86, .92); bx(.24, .92, 1.22, 1.08); bx(.3, 1.22, 1.28); bx(.36, 1.28, 1.34)
    if not S.lod:
        for q in range(4):
            with at((0, 0, 0), rz=90 * q): t = np.linspace(0, 6.283, 13); sweep('stone_block', [(.13 * math.cos(a), -.243, 1.07 + .13 * math.sin(a)) for a in t], [(-.006, -.01), (.006, -.01), (.006, .01), (-.006, .01)], tint=1.25); seated((0, -.245, 1.0), .085); box(-.2, .2, -.276, -.268, .47, .8, 'stone_block', tint=.7, ch=0)
    [bx(.36 - .065 * i, 1.34 + .06 * i, 1.4 + .06 * i, .95 + .05 * i, .008) for i in range(4)]
    for sx in (-1, 1):
        for sy in (-1, 1): c = A(sx * .3, sy * .3, 1.34); o = unit((sx, sy, 0)); u = A(-sy, sx, 0) / math.sqrt(2); grid(ROCK, [[c + o * a + u * k, c + o * a - u * k, c + o * b - u * k * .8, c + o * b + u * k * .8] for a, b, k in ((-.09, .07, .085), (-.075, .085, .08), (-.045, .1, .062), (.0, .115, .04), (.07, .13, .014))] , wrap=True, sm=50, tint=G * 1.6) if 0 else grid(ROCK, [[c + o * a + u * k + Z * h, c + o * a - u * k + Z * h, c + o * b - u * k * .8 + Z * h, c + o * b + u * k * .8 + Z * h] for a, b, k, h in ((-.09, .07, .085, .0), (-.075, .08, .078, .06), (-.03, .095, .058, .12), (.03, .112, .034, .165), (.1, .125, .012, .19))], wrap=True, sm=50, tint=G * 1.6)
    lathe(ROCK, [(.13, 1.58), (.14, 1.64), (.08, 1.68), *[(r, 1.68 + .055 * i + d) for i in range(9) for r, d in ((.085 - .003 * i, .01), (.085 - .003 * i, .035), (.06 - .003 * i, .045))], (.1, 2.2), (.11, 2.26), (.04, 2.3), (.085, 2.38), (.05, 2.47), (.001, 2.54)], n=12 if not S.lod else 6, sm=35, tint=G * 1.6)
    [mound(-a, a, -a, a, z, h, a * 9, over=.02) for a, z, h in ((.33, 1.4, .1),)]; S.lod or [mound(*q, z, h, 2) for q, z, h in (((-.5, .5, .42, .52), .16, .07), ((-.5, .1, -.52, -.42), .16, .05), ((.41, .52, -.5, .5), .16, .06))]; lathe(SN, [(.1, 2.24), (.1, 2.29), (.03, 2.34)], n=8, sm=80); cbox(-.42, .42, -.42, .42, -.4, .34); cbox(-.3, .3, -.3, .3, .34, 1.3); cbox(-.36, .36, -.36, .36, 1.28, 1.42); cbox(-.14, .14, -.14, .14, 1.42, 2.2)
def seated(p, s):
    """tiny seated figure in relief"""
    with at(p): lathe('stone_block', [(s * .9, 0), (s * .95, s * .3), (s * .5, s * .55), (s * .55, s * .9), (s * .2, s * 1.2), (s * .33, s * 1.45), (s * .3, s * 1.8), (.001, s * 2)], n=8, sm=70, tint=1.2)
def grave_a():
    """family grave: two steps, tall stone with a pointed head, vases, incense, wooden tablets behind"""
    box(-.36, .36, -.34, .34, -.3, .12, ROCK, tint=GREY * .78, ch=.025); box(-.25, .25, -.2, .24, .12, .3, ROCK, tint=GREY * .9, ch=.02); w, d = .155, .13
    V = lambda z, a, b: [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; grid(ROCK, [V(.3, w, d), V(.6, w * .99, d * .99), V(.92, w * .97, d * .97), V(.99, .002, .002)], wrap=True, sm=20, tint=[[GREY * k * (MOSS if k < .8 else 1)] * 4 for k in (.72, .98, 1.05, 1.05)]); cbox(-.36, .36, -.34, .34, -.3, .12); cbox(-.2, .2, -.17, .2, .12, .98); mound(-.15, .15, -.12, .12, .93, .12, 3, over=.012, n=9) if S.lod else cap(.155, .135, .945, .115, 3); mound(-.34, .34, .24, .34, .12, .06, 5, over=.01)
    if S.lod: return
    [sweep(WD, [(dx * .05 - .0, -d - .003, z), (dx * .05 + ex, -d - .003, z + ez)], [(-.003, -.008), (.003, -.008), (.003, .008), (-.003, .008)], tint=.25) for z, dx, ex, ez in ((.8, -1, .1, .01), (.77, 0, 0, -.1), (.66, -1.2, .11, .0), (.6, 0, .0, -.12), (.56, -1, .1, 0), (.42, -1, .1, .01))]
    for x in (-.24, .24): lathe('tile_roof', [(.035, .12), (.05, .2), (.03, .26), (.04, .29)], (x, -.24, 0), n=8, tint=.9); [beam((x, -.24, .27), (x + .07 * math.cos(q), -.24 + .05 * math.sin(q), .48), .025, .006, 'straw', ch=0, caps=(0, 0), tint=(.35, .6, .25)) for q in (0, 1.4, 2.6, 4.2)]
    lathe('metal_dark', [(.03, .12), (.06, .18), (.05, .19), (.001, .17)], (0, -.26, 0), n=9); [rod((x, -.26, .17), (x * 1.3, -.26, .27), .003, WD, n=3, tint=1.4) for x in (-.015, .01, .02)]; [box(x - .035, x + .035, .28, .292, .0, 1.1 + .08 * i, WL, tint=(1.1, 1.05, 1.), ch=0) for i, x in enumerate((-.14, -.04, .07))]
def cap(rx, ry, z, h, seed=0, n=14):
    """soft snow cap on a small stone: a rounded cushion, lower on the wind side"""
    a = np.arange(n) / n * 2 * math.pi; g = rnd('cap', rx, ry, z, seed); ph = g.random(3) * 6.28; q = (np.abs(np.cos(a)) ** 3.2 + np.abs(np.sin(a)) ** 3.2) ** (-1 / 3.2); w = 1 + .05 * np.sin(a * 2 + ph[0]) + .035 * np.sin(a * 3 + ph[1])
    grid(SN, [np.stack([rx * q * w * f * np.cos(a), ry * q * w * f * np.sin(a), z + h * k * (1 + .14 * np.cos(a + ph[2]) * f)], 1) for f, k in ((.96, -.2), (1.1, -.1), (1.15, .16), (1.06, .5), (.8, .83), (.42, .98), (.02, 1.02))], wrap=True, sm=80, ao=.8)
def grave_b():
    """old round-headed stone with a figure in relief, leaning, mossy"""
    M = np.array((.98, 1.06, .9)); rock((-.02, .05, -.2), .36, (1, .85, .52), 4, M * 1.3, n=9)
    with at((0, .02, .06), ry=5, rx=-4):
        t = np.linspace(0, math.pi, 9 if not S.lod else 5); p = [(-.2, 0), (.2, 0)] + [(.21 * math.cos(q), .56 + .23 * math.sin(q)) for q in t]; extrude(ROCK, p, -.09, .1, tint=M * 1.7)
        if not S.lod: sweep('stone_block', [(.15 * math.cos(q), -.095, .5 + .19 * math.sin(q)) for q in np.linspace(-.5, math.pi + .5, 11)], [(-.012, -.012), (.012, -.012), (.012, .012), (-.012, .012)], tint=M * 1.3); seated((0, -.09, .26), .15); lathe('fabric_red', [(.075, .44), (.1, .36), (.12, .3)], (0, -.09, 0), n=9, tint=.9)
        ctx = at((0, .01, 0)); ctx.__enter__(); cap(.175, .1, .75, .1, 4); ctx.__exit__()
    cbox(-.32, .32, -.28, .3, -.2, .16); cbox(-.2, .2, -.08, .13, .1, .85)
    if not S.lod: box(-.16, .12, -.42, -.26, -.05, .08, 'stone_block', tint=M * .8); cup((-.04, -.34, .08), r=.03, h=.045, saucer=False); mandarins((.06, -.33, .08), .035) if 0 else None; grass_tuft((.28, -.12, 0), .3, 6)


# ------------------------------------------------------------------------------------------------ shrines
def altar_cave_a():
    """altar of the cave: stepped stone, a coiled dragon carved from one dark trunk, twelve candles, offerings"""
    for w, d, z0, z1, y in ((2.4, 1.4, -.4, .3, .0), (2.1, 1.0, .3, .62, .3), (1.75, .65, .62, 1.0, .55)):
        if S.lod: box(-w, w, y - d, y + d, z0, z1, 'stone_block', tint=.75, ch=0)
        else:
            x = -w; g = rnd('al', w)
            while x < w - .02: q = .6 + .6 * g.random(); q = w - x if w - x - q < .45 else q; box(x + .006, x + q - .006, y - d - .03 * g.random(), y + d, z0, z1 - .015 * g.random(), 'stone_block', tint=.72 + .25 * g.random(), ch=.03); x += q
        cbox(-w, w, y - d, y + d, z0, z1)
    # dragon: a rising coil
    n = 56 if not S.lod else 20; t = np.linspace(0, 1, n); a = t * 2 * math.pi * 2.15 + 1.2; R = 1.0 * (1 - .52 * t) * (1 + .06 * np.sin(a * 2)); P = np.stack([R * np.cos(a) * 1.15, .62 + .52 * R * np.sin(a), 1.12 + 1.5 * t ** 1.25 + .07 * np.sin(a * 3)], 1); r = np.interp(t, [0, .12, .5, .85, 1], [.03, .14, .23, .19, .17]); DR = (.95, .72, .58)
    sweep(WD, P, ring(1, 10 if not S.lod else 6), scale=r, sm=60, tint=DR); hd = P[-1]; f = unit(A(.0 + P[-1][0] * .0, -1., .12)); hd = hd + f * .1
    if not S.lod:
        for i in range(4, n - 2, 1):    # crest along the back
            u = unit(P[i + 1] - P[i - 1]); up = unit(Z - u * float(u @ Z)); c = P[i] + up * r[i] * .92; add(WD, [c - u * .07, c + u * .06, c + up * .13 - u * .06], [(0, 1, 2), (2, 1, 0)], sm=0, tint=(1.2, .8, .6))
        for i, sd in ((14, 1), (22, -1), (33, 1), (42, -1)):      # clawed feet
            u = unit(P[i + 1] - P[i - 1]); s = unit(np.cross(u, Z)) * sd; c = P[i] + s * r[i] * .8; k = c + s * .2 - Z * .1; e = k + s * .06 - Z * .2; sweep(WD, [c, k, e], ring(1, 6), scale=[.09, .065, .05], sm=60, tint=DR); [sweep('metal_gold', [e, e + (s * .1 + u * q) - Z * .05, e + (s * .13 + u * q * 1.3) - Z * .13], ring(1, 4), scale=[.028, .02, .002], tint=.8) for q in (-.07, 0, .07)]
    sweep(WD, [P[-1], hd + f * .08 + A(0, 0, .06), hd + f * .3 + A(0, 0, .03), hd + f * .5 - A(0, 0, .02), hd + f * .56 - A(0, 0, .03)], [(math.cos(q), .8 * math.sin(q)) for q in np.arange(8) / 8 * 6.283], scale=[.17, .22, .16, .13, .05], sm=60, tint=DR)
    if not S.lod:
        sweep(WD, [hd + A(0, 0, -.1), hd + f * .22 - A(0, 0, .17), hd + f * .44 - A(0, 0, .2)], ring(1, 6), scale=[.12, .09, .04], sm=60, tint=DR)
        for sg in (-1, 1):
            q = hd + f * .14 + A(sg * .12, 0, .16); lathe('glow_fire', [(.001, -.03), (.03, 0), (.001, .03)], q, n=7, sm=80, ao=0, tint=.9); sweep('metal_gold', [hd + A(sg * .08, .0, .18), hd + A(sg * .14, .18, .36), hd + A(sg * .12, .36, .46), hd + A(sg * .2, .46, .62)], ring(1, 5), scale=[.035, .028, .02, .004], sm=60, tint=.85); sweep('metal_gold', [hd + f * .5 + A(sg * .08, 0, 0), hd + f * .62 + A(sg * .24, 0, .08), hd + f * .5 + A(sg * .42, 0, -.06), hd + f * .5 + A(sg * .5, 0, -.24)], ring(1, 4), scale=[.014, .012, .009, .003], sm=60, tint=.9)
            for k in range(4): m = hd + A(sg * .14, .06, .05 - .08 * k); add(WD, [m, m + A(sg * .06, .28, .06 - .05 * k), m + A(sg * .02, .05, -.09)], [(0, 1, 2), (2, 1, 0)], sm=0, tint=(1.3, .8, .55))
            [lathe(PWH, [(.014, .0), (.001, -.07)], hd + f * d + A(sg * .06, 0, -.09), n=4, tint=1.1) for d in (.3, .4, .48)]
        lathe('metal_gold', [(.001, -.13), (.09, -.09), (.13, 0), (.09, .09), (.001, .13)], hd + f * .62 + A(.0, -.02, -.32), n=14, sm=80, tint=1.3)      # the pearl
    # candles on the three steps
    k = 0; cs = [(-2.2, -1.1, .3), (-1.75, -1.2, .3), (1.8, -1.15, .3), (2.2, -1.05, .3), (-1.9, -.45, .62), (-1.45, -.5, .62), (1.5, -.5, .62), (1.95, -.42, .62), (-1.6, .1, 1.), (-1.25, .05, 1.), (1.3, .05, 1.), (1.62, .12, 1.)]
    for i, p in enumerate(cs): h = .14 + .13 * ((i * 7) % 5) / 4; S.lod or (candle(p, h, (1.05, .95, .82)), lathe(PWH, [(.06, .0), (.04, .02), (.001, .025)], p, n=7, tint=(1., .9, .75))); anchor(f'anchor_lamp_{i + 1}', A(*p) + A(0, -.05, h + .06), radius=3.2, power=.12, color='ffb066')
    if not S.lod:
        sakekeg((-.45, -.95, .3), .16, .28); lathe('metal_dark', [(.1, .3), (.16, .42), (.15, .47), (.001, .43)], (.25, -1.05, 0), n=12); [rod((.25 + x, -1.05, .43), (.25 + x * 1.5, -1.05, .66), .004, WD, n=3, tint=1.5) for x in (-.03, 0, .035)]; tray((.8, -1.1, .3)); mandarins((.8, -1.1, .32), .05); bottle((-.0, -.85, .3), .2); rope((-1.5, -.02, 1.75), (1.5, -.02, 1.75), .16, .045) if 0 else None; coins(-.05, -1.15, .3)
    anchor('anchor_pray_1', (0, -2.05, 0), 180, use='pray'); chime((0, -1.6, 2.95), 1, 7) if 0 else anchor('anchor_chime_1', (0, .5, 2.9), 0, use='chime', note=7)
def coins(x, y, z):
    g = rnd('coin'); [lathe('metal_gold', [(.018, 0), (.018, .004), (.001, .004)], (x + .22 * (g.random() - .5), y + .12 * (g.random() - .5), z + .002), n=6, tint=.8) for _ in range(9)]


def fox(p, rz=0, s=1., red=True):
    """seated messenger fox in white stone with a red bib"""
    W_ = (1.28, 1.26, 1.22)
    with at(p, rz=rz, sc=s):
        sweep(PWH, [(0, .2, .02), (0, .19, .2), (0, .06, .42), (0, -.05, .58), (0, -.1, .7)], ring(1, 8 if not S.lod else 5), scale=[.16, .19, .14, .1, .07], sm=60, tint=W_); sweep(PWH, [(0, -.02, .74), (0, -.14, .76), (0, -.26, .71), (0, -.33, .68)], ring(1, 7 if not S.lod else 5), scale=[.08, .095, .05, .018], sm=60, tint=W_)
        for sg in (-1, 1):
            c = A(sg * .055, -.06, .82); add(PWH, [c + A(-.035, 0, 0), c + A(.035, 0, 0), c + A(sg * .015, .01, .16), c + A(0, .045, 0)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], sm=0, tint=W_); sweep(PWH, [(sg * .07, -.07, .5), (sg * .075, -.14, .25), (sg * .075, -.16, .02)], ring(1, 5), scale=[.055, .04, .04], sm=60, tint=W_); S.lod or box(sg * .05 - .012, sg * .05 + .012, -.225, -.215, .765, .78, WD, ch=0, tint=.2)
        sweep(PWH, [(0, .34, .05), (.02, .46, .3), (0, .4, .62), (0, .3, .88)], ring(1, 7 if not S.lod else 4), scale=[.05, .1, .12, .01], sm=60, tint=W_)
        if red: lathe('fabric_red', [(.09, .62), (.13, .55), (.165, .44)], (0, -.06, 0), n=9, tint=1.1)
def inari_a():
    """red fox shrine on a stone base, straw rope, two foxes"""
    b = Batter(.7, .12); zs = courses(.7, 4, .4, .32); X, Y = 1.35, 1.0; yb = .35
    for q, w, d in four(1.75, 1.45):
        with at((0, -d + (.0), 0)): ishi(-w, w, b, zs, 60 + q, True, True, w=(.4, .8), snow=.05)
        with at((w, -d, 0)): quoins(b, zs, seed=q)
    flat('stone_paving', -1.75, 1.75, -1.45, 1.45, .69); cbox(-1.78, 1.78, -1.48, 1.48, -.6, .7)
    [box(-.8, .8, -1.45 - .3 * (i + 1), -1.4 - .3 * i, -.4, .7 - .23 * (i + 1), 'stone_block', ch=.03, tint=1.0, col=True) for i in range(2)]
    with at((0, yb, .7)):
        for x in (-X + .12, X - .12):
            for y in (-Y + .12, Y - .12): box(x - .1, x + .1, y - .1, y + .1, 0, 2.0, WR, tint=VER, ch=.02); box(x - .14, x + .14, y - .14, y + .14, 0, .08, 'metal_dark' if 0 else 'stone_block', ch=.02)
        for q, w, d in four(X, Y): box(-w - .06, w + .06, -d + .04, -d + .18, 1.82, 2.0, WR, tint=VER); box(-w - .06, w + .06, -d + .04, -d + .18, .28, .42, WR, tint=VER); q and (planks(-w + .2, w - .2, .4, 1.84, -d + .12, .2, .03, WR, tint=.72), S.lod or planks(-w + .2, w - .2, .4, 1.84, -d + .12, .2, .02, WR, tint=.8, back=True))
        box(-X, X, -Y + .05, Y, .3, .42, WR, tint=.9); cbox(-X, X, -Y, Y, 0, .42); [cbox(*q, 0, 2.2) for q in ((-X, X, Y - .2, Y), (-X, -X + .2, -Y, Y), (X - .2, X, -Y, Y))]
        flat(WR, -X, X, -Y, Y, 1.98, down=True, tint=.6)
        # altar with doors, mirror, foxes
        box(-.55, .55, .25, .7, .42, .75, WD, tint=.8); box(-.42, .42, .3, .7, .75, 1.5, WD, tint=1.5); S.lod or [box(x0, x1, .27, .3, .8, 1.45, WL, tint=1.1) for x0, x1 in ((-.4, -.01), (.01, .4))]; lathe('metal_gold', [(.1, -.01), (.1, .015), (.001, .015)], (0, .24, .9), n=14) if 0 else None
        if not S.lod:
            with at((0, .2, .92), rx=90): lathe('metal_gold', [(.12, -.012), (.12, .012), (.001, .014)], n=16, tint=1.5)
            [candle((x, .32, .75), .15, (1.05, .3, .22)) for x in (-.48, .48)]; tray((0, -.15, .42)); mandarins((0, -.15, .44), .05); [bottle((x, -.1, .42), .2) for x in (-.32, .32)]; box(-.5, .5, -.62, -.3, .42, .72, WD, tint=1.3); [box(-.48 + .08 * i, -.45 + .08 * i, -.6, -.32, .72, .74, WD, ch=0, tint=1.5) for i in range(13)]
            t = np.linspace(-1, 1, 11); sweep('straw', np.stack([t * 1.1, 0 * t - Y - .02, 1.78 - .16 * (1 - t * t)], 1), ring(1, 7), scale=.04 + .05 * (1 - t * t), sm=60, tint=(.95, .85, .66)); [shide((x, -Y - .06, 1.62), .24) for x in (-.7, -.25, .25, .7)]
            [chochin((x, -Y - .3, 1.85), .13, .36, (1, .5, .36), anchor_i=i + 1) for i, x in enumerate((-1.15, 1.15))]
    with pitch(.26): gable_roof((0, yb, 0), 0, X + .55, Y + .75, 2.72, 1.1, over=.75, verge=.4, seed=29, wall=WR, T=.2, oni=.7)
    [box(x - .04, x + .04, yb - .6, yb - .5, 3.8, 4.4, WR, ch=.01) for x in ()]
    for sg in (-1, 1): box(sg * 1.42 - .22, sg * 1.42 + .22, -1.4, -.86, .7, .95, 'stone_block', tint=1.1, ch=.03, col=True); fox((sg * 1.42, -1.1, .95), sg * 12, .92); mound(sg * 1.42 - .2, sg * 1.42 + .2, -.96, -.86, .95, .06, sg)
    anchor('anchor_pray_1', (0, -2.75, 0), 180, use='pray'); anchor('anchor_chime_1', (0, -.9, 2.45), 0, use='chime', note=9)


# ------------------------------------------------------------------------------------------------ charcoal
def charcoal_kiln_a():
    k = 40 if not S.lod else 12; a = np.arange(k) / k * 2 * math.pi; CLAY = np.array((.46, .32, .25)); R = lambda r, z: np.stack([r * np.cos(a) * (1 + .03 * np.sin(a * 5)), r * np.sin(a) * (1 + .03 * np.sin(a * 5)), np.full(k, z) + .04 * np.sin(a * 3 + r * 4) * (z > .4)], 1)
    prof = [(2.1, -.4), (2.05, .4), (1.95, .85), (1.72, 1.35), (1.3, 1.78), (.75, 2.02), (.3, 2.1)]; prof = prof if S.lod else [(float(np.interp(q, range(7), [p[0] for p in prof])) + .03 * math.sin(q * math.pi) ** 2 * (q > 1), float(np.interp(q, range(7), [p[1] for p in prof])) + .03 * math.sin(q * math.pi) ** 2) for q in np.linspace(0, 6, 13)]; G = np.array([R(*p) for p in prof]); tn = np.array([[CLAY * (.7 + .1 * i * 6 / (len(prof) - 1)) * (1 - .62 * math.exp(-((i * 6 / (len(prof) - 1) - 6) ** 2) / 2.4)) * (.88 + .2 * float(wob(np.array([j * .9]), i * 1.1, 3)[0])) for j in range(k)] for i in range(len(prof))]); grid(PLAIN, G, wrap=True, sm=60, tint=tn)
    b = Batter(.75, .0); [rock((2.1 * math.cos(t), 2.1 * math.sin(t), -.15), .3, (1, .8, .85), i, GREY * .7, n=7, snow=.05 if i % 3 == 0 else 0, rz=t) for i, t in enumerate(np.arange(20 if not S.lod else 0) / 20 * 6.283 + .1) if abs((t + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) > .42]
    lathe(PLAIN, [(.3, 2.0), (.32, 2.42), (.22, 2.44), (.2, 2.1), (.001, 2.08)], n=12 if not S.lod else 6, tint=(.3, .27, .25), sm=40)
    # mouth, blocked with clay and glowing at the cracks
    box(-.62, -.42, -2.35, -1.7, -.3, 1.15, ROCK, ch=.05, tint=GREY * .6); box(.42, .62, -2.35, -1.7, -.3, 1.15, ROCK, ch=.05, tint=GREY * .55); box(-.75, .75, -2.4, -1.65, 1.1, 1.38, ROCK, ch=.06, tint=GREY * .6); box(-.42, .42, -2.1, -1.8, -.1, 1.12, PLAIN, tint=CLAY * .6, ch=.03); cbox(-.65, .65, -2.38, -1.6, -.3, 1.38)
    if not S.lod:
        for P in ([(-.42, .75), (-.2, .82), (.0, .72), (.18, .86), (.42, .8)], [(-.3, 1.1), (-.25, .82)], [(.05, .72), (.0, .45), (.1, .2)], [(-.42, .3), (-.1, .34), (.02, .42)], [(-.4, .05), (.4, .06)]): sweep('glow_fire', [(x, -2.104, z) for x, z in P], [(-.004, -.014), (.004, -.014), (.004, .014), (-.004, .014)], tint=(1., .62, .4), ao=0)
        box(-.12, .12, -2.12, -2.08, .03, .16, 'glow_fire', ch=0, tint=.9, ao=0); [rod((x, -2.5 - .05 * i, .06 + .02 * i), (x + .5, -2.75 + .1 * i, .06), .05, WD, tint=.3, n=6) for i, x in enumerate((-.9, -1.2, .5))]; tools((1.0, -2.2, 0), 0, ('hoe', 'broom')) if 0 else None
    anchor('anchor_smoke', (0, 0, 2.5)); anchor('anchor_lamp_1', (0, -2.5, .5), radius=5.5, power=.8, color='ff7a30'); seat(1, (0, -3.15, 0), 180, 'kiln', 'work')
    m = 10; aa = np.arange(m) / m * 2 * math.pi
    for (r0, z0), (r1, z1) in zip(((2.15, -.4), (1.98, .85), (1.38, 1.76)), ((1.98, .85), (1.38, 1.76), (.4, 2.12))): cprism([(r0 * math.cos(q), r0 * math.sin(q), z0) for q in aa], [(r1 * math.cos(q), r1 * math.sin(q), z1) for q in aa])
    cbox(-.27, .27, -.27, .27, 2.0, 2.44)


def charcoal_hut_a():
    X, Y, zt = 2.65, 1.95, 2.8; dx = -.4; T_ = (.95, .85, .8)
    footing(-X - .06, X + .06, -Y - .06, Y + .06, .14, seed=31); shell(X, Y, .12, zt, holes={0: [(dx, dx + 1.8, .16, 2.36)]}, wins={0: [(-2.2, -1.1, 1.25, 1.95)], 1: [(-.6, .6, 1.3, 1.95)]}, skipin=S.mid, tint=T_, rail=(1.0,), tin=(1.0, .85, .75))
    plankdoor(1, dx, .16, -Y, 1.74, h=2.2, th=.14, iron=False, tint=1.0)
    if not S.lod:         # tallies cut beside the door
        for i in range(17): x = 1.62 + .055 * (i % 8) + .02 * (i // 8); z = 1.62 - .2 * (i // 8); (i % 5 == 4 and beam((x - .22, -Y - .05, z - .02), (x + .02, -Y - .05, z + .1), .006, .014, PWH, ch=0, tint=.9)) or beam((x, -Y - .05, z), (x + .008, -Y - .05, z + .12), .012, .006, PWH, up=(0, 1, 0), ch=0, tint=.9)
    rustic_gable((0, 0, 0), 0, X + .55, Y + .72, 2.55, 1.15, over=.72, verge=.52, seed=37, mat='bark_a', tint=(1.15, 1.05, 1.), T=.2, line=(.16, .22), slides=(((-1.2, .6, .5),), ()), zb=zt - .05, stones=.7, poles=(.2, .55), ice=6, walltint=T_)
    with at((X + .1, 0, 0), rz=90): firewood(-1.7, 1.5, -.62, 0, 0, 1.2, 7)
    if not S.lod: [charbag((-2.5 + .5 * i, -Y - .42, 0), i) for i in range(3)]; charbag((-2.25, -Y - .42, .62), 5, 80); chochin((1.75, -Y - .42, 2.3), .14, .38, (1, .72, .44), anchor_i=1); [charbag((1.75 + .0, -Y - .5, 0), 9)]
    step_stone(dx + .9, -Y - .35, 1.6, .5, -.4, .08, .04, 1); anchor('anchor_smoke', (-1.1, .3, 4.1))
    if S.lod or S.mid: return
    xi, yi = X - .14, Y - .14; cbox(-X, X, -Y, Y, -.2, .16); flat(PLAIN, -xi, xi, -yi, yi, .16, tint=(.42, .36, .32)); flat(WD, -xi, xi, -yi, yi, zt - .02, down=True, tint=.8); cbox(-X, X, -Y, Y, zt, zt + .08); [log((x, -yi, zt - .13), (x, yi, zt - .13), .1, .02, .9) for x in (-1.3, .4)]
    F_ = .5; boards(-xi, -.65, -yi, yi, F_, 'y', .24, tint=1.0); box(-.72, -.62, -yi, yi, .16, F_, WD, tint=1.2); cbox(-X, -.62, -Y, Y, .1, F_); irori((-1.45, -.55, F_), .7, .7, 2.1); [zabuton((-1.45, -.55 + q, F_), 0, .46, 'straw', (.8, .72, .56), .06) for q in (-.75, .75)]; seat(1, (-1.45, -1.3, F_ + .05), 180, 'hearth'); seat(2, (-1.45, .2, F_ + .05), 0, 'meal'); futon((-1.75, .95, F_), 180, .8, 1.6, 'fabric_indigo', 1.1); anchor('anchor_bed_1', (-1.75, .95, F_ + .08), 180, use='futon')
    [charbag((1.0 + .48 * i, 1.4, .16), i + 3) for i in range(3)]; [charbag((1.2 + .5 * i, 1.4, .8), i + 7, 85) for i in range(2)]; bench((2.2, .2, .16), 90, 1.1, .36, .42); tools((.2, yi - .03, .16), 0, ('hoe', 'sickle')); jar((2.1, -1.4, .16), .2, .48); umbrella((-.2, 1.6, .16)) if 0 else None; hanging((-.3, -.4, 2.6), 'herbs', .4, 2); andon((-2.2, -1.5, F_), 0, .22, .5, i=2); room((0, 0, 1.5), (X, Y, 1.35)); seat(1, (1.2, .3, .16), 180, 'wood', 'work')
def charbag(o, i=0, tip=0):
    """straw sack of charcoal, the sticks showing at the top"""
    if S.lod: return
    with at(o, rz=i * 37, rx=0):
        if tip: ctx = at((0, -.3, .2), rx=-90); ctx.__enter__()
        lathe('straw', [(.19, 0), (.22, .1), (.225, .4), (.2, .58), (.16, .6), (.001, .58)], n=10, tint=(.75, .66, .52)); [lathe('straw', [(.226, z), (.24, z + .02), (.226, z + .04)], n=10, tint=.5) for z in (.14, .4)]; [rod((.09 * math.cos(q), .09 * math.sin(q), .52), (.1 * math.cos(q + .3), .1 * math.sin(q + .3), .7), .035, WD, n=6, tint=.22) for q in np.arange(5) * 1.256]
        if tip: ctx.__exit__()
    cbox(o[0] - .2, o[0] + .2, o[1] - .2, o[1] + .2, o[2], o[2] + (.6 if not tip else .4))


def log_stack_a():
    """logs of the woodcutter between stakes, a climbable pile"""
    g = rnd('ls'); rows = [5, 4, 3, 2]; r = .21; ztop = []
    for j, n in enumerate(rows):
        for i in range(n):
            y = (i - (n - 1) / 2) * r * 2.02; z = r + j * r * 1.72; L = 1.45 + .08 * g.random(); q = r * (.93 + .1 * g.random()); o = .1 * (g.random() - .5); m = 9 if not S.lod else 6; P = [(-L + o, y, z), (o, y + .012, z + .01), (L + o, y, z)]; sweep('bark_a', P, ring(1, m), scale=[q * 1.03, q, q * .96], sm=60, tint=1.35 * (.8 + .4 * g.random()))
            for s, x in ((-1, -L + o - .004), (1, L + o + .004)): a = np.arange(m) / m * 6.283; V = np.stack([np.full(m, x), y + q * .96 * np.cos(a), z + q * .96 * np.sin(a)], 1); T = np.array([(0, k, k + 1) for k in range(1, m - 1)]); e = np.cross(V[1] - V[0], V[2] - V[0]); add(WL, V, T if e[0] * s > 0 else T[:, ::-1], sm=0, tint=np.array((1.2, 1.02, .85)) * (.8 + .3 * g.random()))
        w = (n - .1) * r; zt = r * 2 + j * r * 1.72; cbox(-1.5, 1.5, -w, w, zt - .4 if j else -.2, zt - .03)
    for x in (-1.0, 1.0):
        for s in (-1, 1): post(x, s * 1.0, -.3, .95, .055, 1.3, col=False)
    [loaf([(-1.42, s * .2, 1.44), (0, s * .19, 1.46), (1.4, s * .2, 1.44)], .36, .13, seed=5 + s, over=.02, uneven=.5) for s in (-1, 1)]; S.lod or [loaf([(u, s * (.45 + .21 * k), 1.13 - .36 * k), ((u + v) / 2, s * (.47 + .21 * k), 1.12 - .36 * k), (v, s * (.45 + .21 * k), 1.13 - .36 * k)], .24, .09, seed=k + s + u, over=.02, uneven=.7) for k in (0, 1) for s in (-1, 1) for u, v in ((-1.35, .1 * s), (.35 + .1 * s, 1.3))]


# ------------------------------------------------------------------------------------------------ towers
def watchtower_ruin_a():
    """burnt watchtower: charred posts, broken boards, a platform at 10.4, a ladder; the last quarter of the roof is gone"""
    w = lambda z: 2.35 - .085 * z; zp = 10.4; g = rnd('wt')
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        zt = (12.7, 12.9, 11.3, 12.6)[i]; n = 6 if not S.lod else 2; t = np.linspace(-.6, zt, n); P = np.stack([sx * w(t), sy * w(t), t], 1); sweep(WD, P, [(-.15, -.15), (.15, -.15), (.15, .15), (-.15, .15)], scale=np.r_[np.ones(n - 1), .72], sm=15, tint=np.array([[np.array((1.05, .95, .9)) * (1 - f) + np.array(BURN) * f] * 5 for f in np.clip((t - 2) / 6, 0, 1)])[:, :4] if 0 else BURN if i == 2 else (.62, .56, .54)); rock((sx * 2.4, sy * 2.4, -.25), .5, (1, 1, .6), i, GREY * .8, snow=.06)
        for a, b in zip(np.linspace(-.5, zt, 5), np.linspace(-.5, zt, 5)[1:]): cprism([(sx * w(a) + p * .16, sy * w(a) + q * .16, a) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(sx * w(b) + p * .16, sy * w(b) + q * .16, b) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for q in range(4):
        with at((0, 0, 0), rz=90 * q):
            for z in (2.6, 5.4, 8.2):
                if (q, z) in ((2, 5.4),): continue
                a = w(z); e = -.05 if (q, z) == (0, 2.6) else a + .3      # the lowest front beam is broken off beside the ladder: room for a climber
                beam((-a - .3, -a, z), (e, -a, z), .15, .22, WD, tint=(.7, .64, .6) if z < 6 else BURN, segs=2); cbox(-a, min(a, e), -a - .08, -a + .08, z - .11, z + .11); S.lod or mound(-a + .2, min(a, e) - .2, -a - .07, -a + .07, z + .11, .07, z + q)
            for z0, z1 in ((.2, 2.6), (2.8, 5.4), (5.6, 8.2)):
                if (q, z0) in ((0, .2), (2, 5.6)): continue
                beam((-w(z0), -w(z0) - .02, z0), (w(z1), -w(z1) - .02, z1), .1, .15, WD, tint=.55, segs=1); (q % 2 or z0 > 3) and beam((w(z0), -w(z0) + .1, z0), (-w(z1), -w(z1) + .1, z1), .1, .15, WD, tint=.5, segs=1)
    # platform
    a = w(zp) + .75; n = 15 if not S.lod else 5; hole = (.35, 1.35, -1.62, -.36)
    for x in (-1.3, 0, 1.3) if not S.lod else (): beam((x, -a, zp - .2), (x, a, zp - .2), .14, .2, WD, tint=.5)
    for i in range(n):
        x0, x1 = -a + 2 * a * i / n, -a + 2 * a * (i + 1) / n; b1 = a - (.9 * g.random() if x1 > .4 else .12 * g.random()); b0 = -a + .1 * g.random()
        for c, d in ([(b0, b1)] if x1 < hole[0] or x0 > hole[1] else [(b0, hole[2]), (hole[3], b1)]): box(x0 + .012, x1 - .012, c, d, zp - .1, zp - .01 * g.random(), WD, tint=np.multiply((1.2, 1.1, 1.05), .5 + .5 * g.random()), ch=.01)
    for q in ((-a, hole[0], -a, a), (hole[1], a, -a, a - .5), (hole[0], hole[1], -a, hole[2]), (hole[0], hole[1], hole[3], a - .5)): cbox(*q, zp - .3, zp)
    for k, (p, q) in enumerate((((-a, -a), (a, -a)), ((-a, a), (-a, -a)), ((a, -a), (a, .2)))):
        p, q = A(*p, 0), A(*q, 0); e = (q - p) / np.linalg.norm(q - p); L = float(np.linalg.norm(q - p)); [box((p + e * s)[0] - .05, (p + e * s)[0] + .05, (p + e * s)[1] - .05, (p + e * s)[1] + .05, zp - .3, zp + 1.0 - (.3 * (i == 2)), WD, tint=.6) for i, s in enumerate(np.linspace(.05, L - .05, 4))]; [beam(p + Z * (zp + h), q + Z * (zp + h - .06 * (k == 2)), .07, .09, WD, tint=.62) for h in (.5, .95)]; m = [(p + e * s) for s in (0, L)]; cbox(min(m[0][0], m[1][0]) - .05, max(m[0][0], m[1][0]) + .05, min(m[0][1], m[1][1]) - .05, max(m[0][1], m[1][1]) + .05, zp - .2, zp + 1.0); S.lod or loaf([p + e * .2 + Z * (zp + .99), p + e * L * .6 + Z * (zp + .99)], .09, .07, seed=k)
    mound(-a + .1, .2, .5, a - .2, zp, .14, 3); S.lod or mound(-a + .1, -a + .7, -a + .1, .4, zp, .12, 4)
    # what is left of the roof
    with at((-.35, -.2, 0), rz=90): s = Slope(1.75, 2.1, 12.35, .95, .05, 0, 1.); 
    with at((-.2, -2.1 + .1, 0), rx=0): s = Slope(2.0, 2.0, 12.5, .8, .05, 0, 1., seed=6); rustic(s, .4, tint=(.8, .74, .7), T=.16, line=.3, slides=((1.0, .5, .6),), stones=0, poles=(.5,), ice=4, soffit=True)
    [beam((x, -2.2, 12.35), (x + .15, 1.5 - .5 * (x > 0), 13.1 - .5 * (x > 0) + .1), .1, .13, WD, tint=.4) for x in (-1.6, .2, 1.4)]
    # ladder inside, up through the hatch
    for x in (.45, 1.25): beam((x, -1.75, -.2), (x, -.35, zp + 1.0), .07, .1, WD, tint=1.1, segs=1)
    zz = np.arange(.35, zp + .7, .42); S.lod or [rod((.42, -1.75 + 1.4 * (z + .2) / (zp + 1.2), z), (1.28, -1.75 + 1.4 * (z + .2) / (zp + 1.2), z), .03, WD, n=6, tint=1.4) for z in zz]
    yl = lambda z: -1.75 + 1.4 * (z + .2) / (zp + 1.2); [cprism([(.42, yl(a_) - .05, a_), (1.28, yl(a_) - .05, a_), (1.28, yl(a_) + .05, a_), (.42, yl(a_) + .05, a_)], [(.42, yl(b_) - .05, b_), (1.28, yl(b_) - .05, b_), (1.28, yl(b_) + .05, b_), (.42, yl(b_) + .05, b_)]) for a_, b_ in ((-.2, 5.), (5., zp))]
    # fallen beams, brazier for the beacon
    if not S.lod: [beam(p, q, .16, .2, WD, tint=BURN) for p, q in (((-2.9, -.6, .1), (-.4, -1.9, .32)), ((.4, 2.9, .1), (2.6, 1.0, .9)), ((-1.6, 1.4, .08), (-.2, 2.7, .1)))]; lathe('metal_dark', [(.1, 0), (.32, .3), (.36, .42), (.32, .42), (.08, .16), (.001, .16)], (-.8, .3, zp + .35), n=12); [rod((-.8 + .3 * math.cos(q), .3 + .3 * math.sin(q), zp), (-.8, .3, zp + .5), .025, 'metal_dark', n=5) for q in (0, 2.1, 4.2)]; [rod((-.95 + .1 * i, .15, zp + .6), (-.65 - .05 * i, .5, zp + .78), .04, WD, n=6, tint=.25) for i in range(4)]
    cbox(-1.1, -.5, 0, .6, zp, zp + .75); anchor('anchor_fire', (-.8, .3, zp + .75), lit=0, off=1); seat(1, (-.4, -1.6, zp), 0, 'lookout', 'stand')


def lookout_a():
    """open shelter on the ridge: four posts, bench round three sides, a bell to strike"""
    X, Y = 1.75, 1.6; footing(-X - .25, X + .25, -Y - .25, Y + .25, .22, seed=44); flat('stone_paving', -X - .2, X + .2, -Y - .2, Y + .2, .2) if S.lod else box(-X - .15, X + .15, -Y - .15, Y + .15, -.2, .21, 'stone_paving', ch=.02)
    for x in (-X, X):
        for y in (-Y, Y): box(x - .1, x + .1, y - .1, y + .1, .2, 2.75, WD, tint=1.2, ch=.02, col=True); box(x - .17, x + .17, y - .17, y + .17, .18, .3, 'stone_block', ch=.03); [beam((x, y, 2.1), (x + sx * .5 * -np.sign(x) * (sx != 0), y + sy * .5 * -np.sign(y) * (sy != 0), 2.6), .07, .09, tint=1.15) for sx, sy in ((1, 0), (0, 1))]
    for q, w, d in four(X, Y): box(-w - .35, w + .35, -d - .08, -d + .08, 2.6, 2.8, WD, tint=1.15)
    [log((-X, y, 2.78), (X, y, 2.78), .09, 0, 1.2) for y in ()]
    thatch_like = rustic_gable((0, 0, 0), 0, X + .75, Y + .75, 2.62, 1.2, over=.75, verge=.7, seed=51, mat='bark_a', tint=(1.3, 1.16, 1.06), T=.24, line=(.2, .2), stones=.7, poles=(.2, .6), ice=6, zb=2.8, slides=(((.8, .6, .4),), ()))
    bench((0, Y - .28, .21), 0, 2 * X - .3, .42, .44, 1.5); [bench((s * (X - .28), -.2, .21), 90, 2.2, .42, .44, 1.5) for s in (-1, 1)]
    [box(-w, w, -d - .02, -d + .05, z, z + .1, WD, tint=1.25, col=True) for q, w, d in four(X, Y) if q for z in (.95,)]; S.lod or [box(x - .02, x + .02, -d, -d + .03, .3, .95, WD, tint=1.3, ch=0) for q, w, d in four(X, Y) if q for x in np.linspace(-w + .2, w - .2, 10)]
    seat(1, (-.7, Y - .3, .65), 0, 'tea'); seat(2, (.7, Y - .3, .65), 0, 'tea'); seat(3, (X - .3, -.2, .65), -90, 'rest'); chime((-1.0, -Y + .02, 2.55), 1, 12); S.lod or chochin((.9, -Y - .1, 2.55), .15, .42, (1, .78, .5), anchor_i=1); seat(1, (0, -Y - .5, 0), 0, 'view', 'stand')


def teastand_a():
    """roadside tea stand: counter with a stove under a lean roof, red benches, a big paper umbrella"""
    X = 2.0; [post(x, y, -.2, z, .075, 1.3, foot=True) for x in (-X, X) for y, z in ((-.3, 2.75), (1.5, 2.3))]
    with at((0, 0, 0)): s = rustic_shed((0, 1.95, 0), 180, X + .45, 2.75, 2.28, .72, over=.45, seed=61, mat='thatch', tint=(1.15, 1.08, .98), T=.2, line=.2, stones=0, poles=(.3, .65), ice=0)
    box(-X - .1, X + .1, -.36, -.22, 2.66, 2.82, WD, tint=1.2)
    planks(-X, X, 0, 2.2, 1.42, .24, .04, tint=1.2); S.lod or planks(-X, X, 0, 2.2, 1.44, .24, .02, tint=1.35, back=True) if 0 else None
    with at((0, 0, 0), rz=180): planks(-X, X, 0, 2.2, -1.5, .24, .04, tint=1.15, battens=True)
    cbox(-X, X, 1.38, 1.54, 0, 2.3)
    box(-1.9, .5, -.1, .35, .78, .86, WD, tint=1.7, col=False); planks(-1.85, .45, 0, .8, -.04, .22, .03, tint=1.3); box(-1.85, -1.8, -.04, .33, 0, .8, WD, tint=1.2); box(.42, .47, -.04, .33, 0, .8, WD, tint=1.2); cbox(-1.9, .5, -.1, .35, 0, .86)
    if not S.lod:
        kamado((1.2, .55, 0), 0, 1.2, .66); noren(-X + .1, X - .1, 2.2, 2.68, -.42, 7, 'fabric_indigo'); [cup((-1.6 + .16 * i, .05, .86)) for i in range(5)]; tray((-.6, .1, .86)); mandarins((-.6, .1, .88), .06); [bottle((.0 + .14 * i, .12, .86), .24) for i in range(3)]; lathe(PWH, [(.045, .0), (.05, .05), (.001, .1)], (-.25, .05, .86), n=8); shelf((-1.0, 1.4, .0), 0, 1.6, .28, (.5, .95, 1.4), 1.75, seed=9); [chochin((x, -.55, 2.6), .16, .46, (1, .62, .42), anchor_i=i + 1) for i, x in enumerate((-1.75, 1.75))]; jar((-1.8, .9, 0), .2, .5)
        # large oiled paper umbrella over a bench
        c = A(1.15, -1.75, 2.35); rod((1.15, -1.75, -.1), c + Z * .12, .028, WD, n=6, tint=1.3); k = 20; a = np.arange(k) / k * 6.283; R = lambda r, z: np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), np.full(k, c[2] + z)], 1); tn = (.95, .16, .12); G = [R(1.15, -.42), R(.62, -.14), R(.03, .1)]; grid(PWH, G, wrap=True, sm=20, tint=tn); grid(PWH, G, wrap=True, sm=20, tint=np.multiply(tn, .7), flip=True); [beam(R(.05, .07)[i], R(1.15, -.44)[i], .012, .014, WD, ch=0, tint=1.2) for i in range(0, k, 2)]; box(.95, 1.35, -1.95, -1.55, -.2, .12, ROCK, tint=GREY * .8, ch=.05); grid(SN, [R(1.0, -.33), R(.95, -.22), R(.5, -.0), R(.03, .2)], wrap=True, sm=80, ao=.6)
    else: grid(PWH, [[(1.15 + r * math.cos(q), -1.75 + r * math.sin(q), z) for q in np.arange(8) / 8 * 6.283] for r, z in ((1.15, 1.93), (.03, 2.45))], wrap=True, sm=20, tint=(.95, .16, .12))
    bench((.9, -1.35 - .15, 0), 0, 1.7, .5, .42, 1.4, cloth='fabric_red'); bench((-1.2, -1.5, 0), 0, 1.7, .5, .42, 1.4, cloth='fabric_red'); S.lod or (tray((-.85, -1.5, .435)), cup((-.9, -1.5, .455)), lathe(PWH, [(.02, 0), (.022, .02), (.001, .03)], (-.78, -1.5, .455), n=6, tint=(.8, 1., .7)))
    [seat(i + 1, (x, -1.55, .43), 0, 'tea') for i, x in enumerate((-1.6, -.6 + .2, .5))]; seat(1, (-.4, .85, 0), 0, 'counter', 'work'); seat(1, (1.2, -.35, 0), 180, 'stove', 'cook') if 0 else seat(1, (-1.3, -.75, 0), 180, 'counter', 'stand'); anchor('anchor_fire', (1.45, .2, .2)); anchor('anchor_smoke', (1.2, .55, 3.2))


ASSETS = {'checkpoint_gate_a': (checkpoint_gate_a, 2), 'guard_hut_a': (guard_hut_a, 2), 'palisade_a': (palisade_a, 2), 'stupa_b': (stupa_b, 2), 'grave_a': (grave_a, 2), 'grave_b': (grave_b, 2), 'altar_cave_a': (altar_cave_a, 2), 'inari_a': (inari_a, 2), 'charcoal_kiln_a': (charcoal_kiln_a, 2), 'charcoal_hut_a': (charcoal_hut_a, 2), 'log_stack_a': (log_stack_a, 2), 'watchtower_ruin_a': (watchtower_ruin_a, 2), 'lookout_a': (lookout_a, 2), 'teastand_a': (teastand_a, 2)}
