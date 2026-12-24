"""Rooms of machiya_c 3 to 6 (narrow houses, inner x +-2.19, y -3.59..3.79; earth .18, step .33, boards .48). Lane: door_1 (1.0,-3.6) -> (0,.5) -> door_2 (-1.05, 3.8)."""
from interiors_c_kit import *
F, E_, ST_ = .48, .18, .33


def line(x0, x1, y, z, d=.05): rope(sag((x0, y, z), (x1, y, z), d, 7), .004, (1.1, 1., .85), 4)


def calligrapher():
    """Seiran and Fumi: black ink, white paper, one red seal. The great dragon screen, half painted, parts work room and sleeping corner"""
    fresh(); f = F
    # writing carpet with the huge wet character
    rug(-2.02, -.32, -1.52, .3, f, 'fabric_indigo', .8, (.45, .42, .4)); sheet('big', (-1.2, -.55, f + .014), 4, .92, 1.42, .05); [box(x - .1, x + .1, y - .014, y + .014, f + .02, f + .045, 'tile_roof', ch=.006, tint=IRON) for x, y in ((-1.24, .12), (-1.14, -1.22))]
    tub((-.52, -1.28, f + .012), .15, .15, (.55, .4, .32)); lathe(PLAIN, [(.13, 0), (.001, .001)][::1], (-.52, -1.28, f + .11), n=14, tint=.05); bigbrush((-.56, -1.24, f + .13), 40, 34, 1.1); sheet('p3', (-1.86, .52, f), 18, .26, .39); sheet('p1', (-1.75, .60, f + .006), -9, .26, .39)
    # writing desk under the side window, brushes above
    desk((1.9, -.62, f), -90, 1.05, .46, .3); brushes((2.02, -.95, f + .3), -90, 6, .4, .38); lampbox((1.88, -1.42, f), 0, .22, .44, 1, .9, ft=.35); cushion((1.42, -.62, f), 90, 'wave'); place('work', (1.4, -.62, f), 90, 'desk')
    for i, (c, y, z) in enumerate((('p0', -.06, 1.72), ('p4', .24, 1.66), ('p2', -.05, 1.24))):
        with at((2.145, y, z), -90, ry=(-1.5, 2, 1)[i]): pic(c, -.13, .13, -.195, .195, 0); lathe_disc((0, -.004, .18), .008, 'metal_gold')
    # ink corner at the left wall: the apprentice's bench
    low_table((-1.92, .98, f), 90, .72, .36, .27, (1., .62, .5)); inkset((-1.9, .84, f + .27), -90); [bowl((-2.0, 1.12 + .09 * k, f + .27), .035, t) for k, t in enumerate(((.12, .11, .1), (.8, .22, .15), (.25, .42, .62)))]; cushion((-1.45, .95, f), 90, 'stripe', .5); place('work', (-1.45, .95, f), -90, 'ink'); kake('s_moon', (-2.145, .98, 2.62), 90, .5, 1.42)
    # the big brushes on the wall, from the one of the street down to the one for doors
    with at((-2.145, -.72, 0), 90): pegs(-.62, .62, 0, 1.98, 5); [bigbrush((-.50 + .25 * k, -.075, 1.97 - L_), 20 * k, 0, L_) for k, L_ in enumerate((.95, .8, .66, .54, .44))]
    # brazier and meal places before the screen
    hibachi((1.32, .62, f), .23, .26, (.75, .78, .74)); seat((1.8, .3, f), -60, 'meal', 'stripe', .5); seat((.86, 1.12, f), 25, 'meal', 'stripe', .5); place('cook', (1.62, 1.02, f), -40, 'hearth'); tray((1.82, .84, f), .3, .22); cup((1.76, .84, f + .012)); cup((1.88, .87, f + .012), (.85, .82, .72)); place('sit', (-.95, 1.45, f), 60, 'reading')
    # THE screen: washed ink dragon, colour only on one half
    screen('scr_ink', (1.2, 1.68, f), 0, 6, .315, 1.5, 17, back='rings'); [(lathe(PLAIN, [(.02, 0), (.05, .022), (.045, .024), (.001, .008)], (.52 + .12 * k, 1.40 - .03 * (k % 2), f), n=9, tint=t)) for k, t in enumerate(((.12, .36, .3), (.85, .24, .14), (1.1, .8, .3), (.1, .1, .1)))]; rod((.98, 1.36, f + .012), (1.2, 1.42, f + .012), .007, LW, n=6, tint=BAM); candle((.36, 1.52, f), .1, .42, 2, .75, 5)
    # beds behind it
    bed((.68, 2.86, f), 0, .84, 1.72, 'wave', seed=1); bed((1.66, 2.86, f), 0, .84, 1.72, 'stripe', seed=5); [place('bed', (x, 2.86, f), 180, 'futon') for x in (.68, 1.66)]; kake('s_snow', (2.145, 2.72, 2.72), -90, .52, 1.42); lampbox((2.02, 1.93, f), 0, .16, .3, 3, .42, ft=.35)
    [sheet(('p5', 'p4', 'p1')[k], (.36 + .05 * k, 2.02 + .04 * k, f + .006 * k), 20 * k - 14, .22, .33, .02) for k in range(3)]       # what Fumi saves
    # paper cabinet at the left wall, paper stock under the street window
    pigeon((-1.84, 2.35, f), 90, 1.25, .3, 1.5, 6, 6, .8, 3, ((1.1, 1.05, .92), (1.0, .92, .75), (.55, .62, .7)), (1.0, .8, .68)); vase((-1.98, 2.0, f + 1.5), .2, .055, (.3, .36, .45), 2, 4, (1.05, .95, .95)); booklet((-1.98, 2.55, f + 1.5), 12, 5)
    with at((-1.24, -3.44, E_), 180): pigeon((0, -.34, 0), 0, 1.55, .32, .66, 7, 3, .85, 8, ((1.1, 1.05, .92), (1.0, .92, .75)), .95)
    rolls((-1.55, -3.24, E_ + .67), 3, 6, .62, .028, ((1.1, 1.05, .92),)); tub((-1.86, -2.52, E_), .25, .34, (1.0, .85, .68), True); tools((-2.15, -2.42, E_), 90, ('broom',)); geta((1.72, -1.97, ST_), 90); sandals((1.5, -1.98, ST_), 84); jar((2.0, -2.75, E_), .17, .42, (.3, .34, .38)); umbrella((1.9, -3.2, E_), -90, (.85, .8, .68))
    # written sheets drying on lines
    for y, cs, x0 in ((-1.15, ('p0', 'p2', 'p1', 'p3'), -1.95), (-.05, ('p4', 'p3', 'p0'), -1.6)): line(-2.16, 2.16, y, 3.08, .07); [hang(c, x0 + .42 * i, x0 + .42 * i + .33, 2.44, 2.94, y, .012, .6, seed=i * 2 + y, rod_=False, nx=4, nz=3) or [box(x0 + .42 * i + q - .012, x0 + .42 * i + q + .012, y - .014, y + .014, 2.92, 2.99, LW, ch=0, tint=1.1) for q in (.05, .28)] for i, c in enumerate(cs)]
    globe((-.7, .62, 3.26), .19, .42, (1, .9, .72), 4, .8); anchor('anchor_cat', (-1.0, 2.0, f), -40)


def musician():
    """Joichi and Otowa: wine red and gold. The hanging drum in its ring of flames before a red curtain, thirteen strings on the mats"""
    fresh(); tatami(-2.12, 2.12, -1.3, 3.7, F + .03, 'fabric_red', .5); f = F + .03; RED_ = (1.1, .72, .7)
    # koto along the left, its player on the lane side
    rug(-2.05, -.62, -1.18, .62, f, 'fabric_kotatsu', .8, (.95, .7, .32)); koto((-1.55, -.28, f + .012), 90); cushion((-.98, -.05, f + .014), 90, 'hemp'); place('sit', (-.95, -.05, f), -90, 'work'); lampbox((-1.86, .84, f), 0, .22, .5, 1, .85, (1, .82, .6), ft=(.5, .2, .16)); 
    with at((-1.95, -1.1, f), 100): box(-.16, .16, -.02, .02, 0, .02, 'wood_dark', tint=.5, ch=.004); beam((0, .0, .02), (0, .0, .34), .03, .02, 'wood_dark', tint=.5, segs=1); pic('p4', -.13, .13, .16, .5, -.03)
    # her stage robe on the wall above the koto, and the fan of the last evening in the capital
    robe((-2.075, -.66, 2.12), 90, .62, 1.28, (.17, .012, .035), (.85, .6, .25))
    with at((-2.146, .30, 1.72), 90, ry=-8): pic('fan', -.24, .24, -.135, .135, 0)
    # drum with flames in front of the curtain on the beam
    hang('hemp', .32, 1.22, f + .05, 2.98, 1.40, .045, 3.5, seed=1, nx=18, nz=5, tint=.85); hang('hemp', 1.26, 2.12, f + .05, 2.98, 1.40, .045, 3.5, seed=3, nx=18, nz=5, tint=.85)
    with at((1.28, 1.02, f)):
        LQ = (.17, .13, .13); [box(s * .46 - .028, s * .46 + .028, -.03, .03, .05, 1.42, 'wood_dark', ch=.008, tint=LQ) for s in (-1, 1)]; [box(s * .46 - .05, s * .46 + .05, -.26, .26, 0, .06, 'wood_dark', ch=.012, tint=LQ) for s in (-1, 1)]; box(-.5, .5, -.022, .022, .14, .2, 'wood_dark', ch=.006, tint=LQ); t = np.linspace(-1, 1, 11); sweep('wood_dark', [(.62 * q, 0, 1.44 + .07 * q * q) for q in t], [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)], tint=LQ, sm=30); [ball((s * .64, 0, 1.52), .035, 'metal_gold', 1., 8, 6) for s in (-1, 1)]
        c = A(0, 0, .82); R = .33; drum(tuple(c), R, .2, 0, 90, (.5, .12, .09), 22, False); lathe_ring(c - A(0, .02, 0), (0, 1, 0), R + .07, .022, 'metal_gold')
        for i in range(18):       # the flames
            a = i / 18 * 6.2832; u, v = A(math.cos(a), 0, math.sin(a)), A(-math.sin(a), 0, math.cos(a)); r0 = R + .085; h = .075 if i % 2 else .115; V = [c + u * r0 - v * .045, c + u * r0 + v * .045, c + u * (r0 + h * .55) + v * .045, c + u * (r0 + h) + v * .012, c + u * (r0 + h * .5) - v * .01]; V = [p + A(0, y, 0) for y in (-.012, .012) for p in V]; T = [(0, 1, 2), (0, 2, 4), (2, 3, 4)]; T = np.array(T); g = np.cross(V[1] - V[0], V[2] - V[0])[1]; T = T if g < 0 else T[:, ::-1]; add('metal_gold', V, np.r_[T, T[:, ::-1] + 5], sm=0, tint=1.1 if i % 2 else (1.2, .75, .5))
        for s in (-1, 1): rope([(s * .16, 0, .82 + R + .04), (s * .24, 0, 1.4)], .012, (.5, .12, .5), 5, PLAIN)
        beater((.30, -.3, .02), (.02, -.34, .03)); beater((.34, -.22, .02), (.08, -.24, .03)); cbox(-.55, .55, -.2, .2, 0, 1.5)
    seat((.55, .62, f), 60, 'work', 'wave'); biwa((.62, .98, f + .02), 30, -14); tsuzumi((1.98, 1.02, f))
    # brazier with drawers, tea, her uncle's place
    nagahibachi((1.92, .1, f), -90); seat((1.42, .1, f), 90, 'meal', 'rings'); seat((1.62, -.62, f), 160, 'meal', 'rings'); place('cook', (1.44, .5, f), 90, 'hearth'); place('sit', (1.0, .1, f), 90, 'tea'); kake('s_crane', (2.145, .55, 2.66), -90, .52, 1.42)
    tansu((1.78, -1.02, f), -90, .62, .36, .74, 3, (1.0, .55, .42)); picflat('fan', 1.80, 2.08, -1.2, -1.02, f + .745); booklet((1.94, -.84, f + .74), 80, 3)
    # wall of instruments
    box(-2.15, -2.11, .98, 2.96, 1.02, 1.09, 'wood_dark', ch=.008, tint=.6); box(-2.15, -2.11, .98, 2.96, 1.92, 1.99, 'wood_dark', ch=.008, tint=.6); [shamisen((-2.05, y, 1.02), 90, tl) for y, tl in ((1.16, 0), (1.52, 0))]; biwa((-1.95, 1.98, 1.03), 90); shamisen((-2.05, 2.42, 1.02), 90); [rod((-2.12, y, 1.90), (-2.02, y, 1.92), .011, 'wood_dark', n=6, tint=1.) for y in (1.1, 1.22, 1.46, 1.58, 2.36, 2.48)]
    with at((-2.14, 1.98, f), 90): cabinet((0, -.34, 0), 0, 1.9, .34, .42, 4, .06, (.75, .38, .3)); [tsuzumi((x, -.17, .42), 0, 0, sc, co) for x, sc, co in ((-.75, 1., (1.1, .3, .12)), (-.47, .85, (.45, .15, .5)), (.72, 1.1, (1.1, .3, .12)))]; vase((.3, -.17, .42), .26, .07, (.55, .2, .2), 3, 9, (1.05, .5, .55))
    # sleeping places behind the curtain, heads to the right wall
    bed((1.16, 2.2, f), -90, .82, 1.8, 'rings', seed=2); bed((1.16, 3.16, f), -90, .82, 1.8, 'hemp', seed=7); [place('bed', (1.16, y, f), 90, u) for y, u in ((2.2, 'futon'), (3.16, 'futon'), (2.2, 'nap'))]; lampbox((.08, 3.56, f), 0, .17, .34, 2, .5, (1, .8, .55), ft=(.5, .2, .16))
    # earth floor: practice drum, shoes, umbrellas
    rack_cradle((-1.35, -2.86, E_), 0, .3, .5); drum((-1.35, -2.86, E_ + .42), .27, .46, 180, 90); beater((-1.15, -2.55, E_ + .74), (-1.35, -2.9, E_ + .745)); beater((-1.02, -2.62, E_ + .7), (-1.28, -2.95, E_ + .735)) ; geta((1.7, -1.97, ST_), 88, (.5, .12, .5)); geta((1.45, -1.96, ST_), 95); [umbrella((1.9, -3.2 + .16 * k, E_), -90, t) for k, t in enumerate(((.4, .1, .14), (.75, .65, .4)))]; jar((-2.0, -2.5, E_), .16, .4, (.42, .2, .2))
    globe((1.5, -.35, 3.26), .15, .35, (1, .75, .5), 3, .7, 6); globe((1.85, -.55, 3.26), .11, .55, (1, .65, .42)); globe((-.4, 1.9, 3.26), .14, .4, (1, .75, .5), 4, .55, 5); anchor('anchor_cat', (.95, .32, f), -100)


def ronin():
    """Sakon and Chika: almost nothing, all of it in order. A sword on its rack, one red camellia, the pale trace of a scroll sold long ago, a patched blanket"""
    fresh(); f = F; GREY = (.62, .6, .56)
    tatami(-2.1, 2.1, 1.52, 3.72, f + .03, 'fabric_indigo', .5); g = f + .03
    # the empty alcove on the back wall
    box(.12, 2.12, 3.28, 3.76, g - .02, g + .13, FL, ch=.012, tint=(.95, .8, .68)); cbox(.12, 2.12, 3.3, 3.76, f, g + .13); box(.10, .2, 3.36, 3.46, g + .12, 3.05, 'bark_a', ch=.03, tint=1.3); box(.1, 2.16, 3.4, 3.48, 2.56, 2.64, 'wood_dark', ch=.01, tint=1.3); pic('p3', .96, 1.44, 1.05, 2.3, 3.785, tint=(.98, .97, .95), U=(.05, .12), V=(.92, .97)); [box(.95, 1.45, 3.782, 3.786, z, z + .012, PLAIN, ch=0, tint=.62) for z in (1.04, 2.3)]; rod((1.2, 3.785, 2.36), (1.2, 3.74, 2.37), .006, 'tile_roof', n=5, tint=.6)
    swordrack((1.12, 3.55, g + .13), 0, 2, .52, .55); sword((1.14, 3.52, g + .37), 0, (.12, .11, .13), (.62, .58, .5)); sword((1.12, 3.52, g + .26), 0, (.12, .11, .13), (.62, .58, .5), .62)
    bamboo((1.78, 3.56, g + .13), (1.78, 3.56, g + .42), .034, (.95, .95, .6), 10, .15); q = [(1.78, 3.56, g + .4), (1.76, 3.54, g + .56), (1.80, 3.5, g + .7), (1.77, 3.46, g + .79)]; sweep('wood_dark', q, ring(1, 5), scale=[.007, .006, .005, .004], tint=.8); camellia((1.77, 3.44, g + .8), .055); [leaf(p, d, .1, .032) for p, d in (((1.76, 3.54, g + .56), (-1, -.4, .5)), ((1.80, 3.5, g + .69), (.9, -.5, .3)), ((1.78, 3.47, g + .74), (-.8, -.3, .2)), ((1.77, 3.53, g + .6), (.7, .2, .6)))]; leaf((1.62, 3.42, g + .135), (1, .3, .05), .06, .03, (.95, .1, .08))
    lampbox((.42, 3.5, g + .13), 0, .2, .4, 1, .85, (1, .92, .78), ft=.6)
    # the child's bed under the patched blanket, his own thin one by the wall
    bed((-1.62, 1.05, f), 0, .8, 1.75, 'stripe', 1, (.6, .55, .48), .8, seed=3); bed((1.62, 2.3, g), 0, .74, 1.4, 'patch', .5, (.7, .62, .5), 1.1, seed=4); place('bed', (-1.62, 1.05, f), 180, 'futon'); place('bed', (1.62, 2.3, g), 180, 'futon')
    with at((-2.13, 1.05, 1.42), 90): robe((0, 0, .55), 0, .6, .95, (.17, .165, .18), (.6, .57, .5)); lathe_disc((0, -.034, .28), .028, PLAIN, .55)     # the kimono whose crest was cut out
    # hearth, one bowl, one candle: dinner at the castle
    hearth((1.02, .3, f), .5, .5, 2.78); seat((1.72, .3, f), -90, 'meal', None); seat((1.02, 1.0, f), 0, 'meal', 'patch', .5); place('cook', (1.62, .3, f), -90, 'hearth'); place('sit', (.42, .95, f), 40, 'tea'); place('sit', (1.0, -.42, f), 180, 'tea'); zenbu((1.42, .92, f), -20); [lathe('straw', [(.001, .0), (.2, .0), (.21, .014), (.001, .018)], (1.72, .3, f), n=16, sm=30, tint=.9)]
    # bamboo work by the front: block, ribs, knife, shavings on a straw mat
    P = np.array([[(x, y, f + .008) for x in np.linspace(-2.0, -.42, 6)] for y in np.linspace(-1.55, -.3, 5)]); grid('straw', P, P[..., :2], sm=80, tint=(.95, .88, .7)); lathe('bark_a', [(.15, 0), (.155, .25), (.13, .28), (.001, .28)], (-1.25, -.95, f), n=12, sm=30, tint=1.3); lathe(LW, [(.135, .281), (.001, .2815)], (-1.25, -.95, f), n=12, sm=10); cbox(-1.38, -1.12, -1.08, -.82, f, f + .28); beam((-1.3, -.98, f + .3), (-1.16, -.9, f + .3), .028, .008, 'tile_roof', ch=0, segs=1, tint=1.6); beam((-1.16, -.9, f + .3), (-1.07, -.85, f + .3), .02, .02, FL, segs=1, tint=.8); [ribs((-1.72, -1.3 + .16 * k, f + .01), 8 * k - 5, 13, .68, .048) for k in range(3)]; ribs((-1.68, -1.2, f + .1), -14, 13, .66, .046); [bamboo((-2.08, -.5 + .09 * k, f), (-2.13, -.52 + .1 * k, 2.02 + .1 * (k % 2)), .025, np.multiply(BAM, .85 + .1 * k)) for k in range(4)]
    for k in range(26): r = rnd('sh', k); x, y, a = -1.0 + .8 * (r.random() - .5), -.85 + .8 * (r.random() - .5), r.random() * 6.28; t = np.linspace(0, 2.6 + 2 * r.random(), 5); sweep(LW, [(x + .02 * math.cos(a) * q + .014 * math.sin(q * 2), y + .02 * math.sin(a) * q, f + .02 + .008 * math.sin(q * 2.4)) for q in t], [(-.006, 0), (.006, 0), (.006, .001), (-.006, .001)], tint=(1.25, 1.2, .85), sm=80)
    place('work', (-.72, -.92, f), -90, 'bamboo'); basket((-.55, -.35, f), .13, .16, .9)
    # the child's corner under the high window
    crate((1.86, -.85, f), -90, .62, .4, .27, (.9, .8, .68)); sheet('p7', (1.84, -.8, f + .275), -90, .22, .33, .012); inkset((1.86, -1.05, f + .275), -90); cushion((1.42, -.85, f), 90, 'patch', .42, .07); place('sit', (1.42, -.85, f), 90, 'reading'); booklet((1.93, -.58, f + .27), 80, 2, ((.45, .4, .35), (.6, .5, .4))); candle((1.98, -1.32, f), .07, .26, 2, .62, 4.5)
    with at((2.146, -.62, 1.62), -90, ry=2): pic('kid', -.18, .18, -.135, .135, 0)
    with at((2.146, -1.02, 1.48), -90, ry=-3): pic('p0', -.1, .1, -.15, .15, 0)
    # draughts: paper patches, straw in a crack
    for x, y, z, w, h, a, rz in ((-2.147, 2.6, 1.7, .34, .22, 6, 90), (-2.147, 2.42, 1.62, .2, .26, -8, 90), (2.147, 1.2, 1.9, .26, .3, 5, -90), (-2.147, -.1, 1.3, .24, .2, -4, 90)):
        with at((x, y, z), rz, ry=a): pic('p1', -w / 2, w / 2, -h / 2, h / 2, 0, tint=.9, U=(.02, .12), V=(.02, .1)) if h < .25 else pic('p4', -w / 2, w / 2, -h / 2, h / 2, 0, tint=.9)
    t = np.linspace(0, 1, 7); rope([(-2.15, 2.95 + .05 * math.sin(k * 9), .7 + 1.2 * k) for k in t], .02, (.95, .85, .6), 5)
    # earth floor: charcoal the neighbours forgot, water, hat and cape, the dog's mat
    basket((2.0, -2.45, E_), .19, .26, .95, (.09, .085, .09)); jar((-2.0, -2.45, E_), .17, .42, (.4, .3, .24))
    with at((-2.147, -2.9, 0), 90): pegs(-.45, .45, 0, 1.95, 3); tools((-.3, 0, .28), 0, ('hat', 'mino'))
    P = np.array([[(x, y, E_ + .012) for x in np.linspace(-1.55, -.55, 5)] for y in np.linspace(-3.3, -2.5, 4)]); grid('straw', P, P[..., :2], sm=80, tint=.75); bowl((-.48, -3.1, E_), .09, (.5, .42, .36)); place('pet', (-1.05, -2.9, E_), 150, 'sleep'); sandals((1.6, -1.98, ST_), 88); sandals((1.38, -1.97, ST_), 94); hanging((-1.7, -.6, 3.26), 'daikon', .5, 2); anchor('anchor_cat', (.1, 2.2, g), 20)


def umbrella_maker():
    """Kasuke, Yone and the twins: red paper everywhere. The great wedding umbrella, open like a sun, lit from both sides"""
    fresh(); f = F
    # THE wedding umbrella on its stand
    wagasa((1.12, 1.42, 1.62), 0, 76, 0, 1.0, .30, 1.3, 'wagasa', ribs=36, handle=True); [box(1.09, 1.15, 1.9, 1.96, f, 1.38, 'wood_dark', ch=.01, tint=.7)]; [beam((1.12 + s * .28, 1.93, f + .02), (1.12, 1.93, f + .5), .045, .045, 'wood_dark', tint=.7, segs=1) for s in (-1, 1)]; cbox(.4, 1.85, 1.35, 1.75, f, 1.9)
    # half finished one on the turning post, glue, paper, ribs
    rug(-2.05, -.45, -1.5, .5, f, 'straw', (.95, .88, .7), (.5, .16, .1)); box(-1.29, -1.21, -.64, -.56, f, f + .72, FL, ch=.01, tint=.9); lathe(FL, [(.2, 0), (.2, .04), (.05, .08)], (-1.25, -.6, f), n=14, sm=30, tint=.9); cbox(-1.4, -1.1, -.75, -.45, f, 1.3); wagasa((-1.25, -.6, 1.62), 20, 8, 0, .62, .2, .5, None, False, partial=.62, ribs=32, handle=False); place('work', (-.52, -.62, f), -90, 'frames'); place('work', (-1.3, .3, f), 0, 'frames'); [cushion(o, 0, c, .5) for o, c in (((-.52, -.62, f), 'stripe'), ((-1.3, .3, f), 'stripe'))]
    tub((-.72, -1.2, f + .014), .11, .13, (.9, .75, .6)); lathe(PLAIN, [(.1, 0), (.001, .002)], (-.72, -1.2, f + .12), n=10, tint=(1.15, 1.05, .8)); rod((-.76, -1.2, f + .1), (-.62, -1.14, f + .33), .009, LW, n=6, tint=BAM); [box(-1.93, -1.5, -1.36 - .01 * k, -.98 - .01 * k, f + .016 + .009 * k, f + .024 + .009 * k, PLAIN, ch=0, tint=(.95, .13 + .03 * (k % 2), .07)) for k in range(5)]; [ribs((-1.85, -.55 + .17 * k, f + .012), 90 + 5 * k, 14, .5, .045) for k in range(3)]; ribs((-1.0, -1.3, f + .012), 14, 12, .45, .04)
    wagasa((-1.72, 1.28, f + .56), 40, -118, 0, .5, .2, .7, None, rib_only=True, ribs=28, handle=False)         # bare skeleton
    # fence of closed umbrellas along the right wall
    box(2.02, 2.15, -1.62, -.3, f, f + .1, FL, ch=.008, tint=.9); box(2.08, 2.12, -1.62, -.3, f + .62, f + .67, FL, ch=.006, tint=.9); cbox(1.95, 2.15, -1.62, -.3, f, f + .9); K = ((.95, .13, .07), (.95, .13, .07), (.12, .2, .38), (.95, .13, .07), (.95, .72, .3), (.95, .13, .07), (.8, .76, .66), (.95, .13, .07), (.42, .12, .3), (.95, .13, .07)); [shut((2.02, -1.55 + .13 * k, f + .1), 0, 0, 5, .84 + .05 * (k % 3), t) for k, t in enumerate(K)]
    # colour samples of the oiled paper, pinned in two rows
    for k, t in enumerate(((.95, .13, .07), (.95, .72, .3), (.12, .2, .38), (.42, .12, .3), (.8, .76, .66), (.24, .42, .3), (.95, .32, .1), (.95, .13, .07))):
        with at((-2.146, -1.16 + .3 * (k % 4), (1.82, 1.42)[k // 4]), 90, ry=(3, -2, 1, -4, 2, -1, 4, -3)[k]): plane(PLAIN, -.12, .12, -.165, .165, 0, tint=t); plane(PLAIN, -.12, .12, -.05, -.02, -.0015, tint=(1.2, 1.1, .9)); lathe_disc((0, -.004, .145), .008, 'metal_gold')
    # low table, places of four, toys
    zt = low_table((1.2, .38, f), 0, .84, .66, .3, (1.0, .6, .45)); [bowl((1.2 + x, .38 + y, zt), .055, t) for x, y, t in ((-.26, .0, (.2, .3, .5)), (.26, .02, (.2, .3, .5)), (.0, .2, (.9, .3, .2)), (.0, -.2, (.9, .3, .2)))]; pot((1.2, .38, zt), .1); [seat((x, y, f), r, 'meal', c, .48) for x, y, r, c in ((1.86, .38, -90, 'hemp'), (.55, .5, 90, 'hemp'), (1.2, .96, 0, 'wave'), (1.2, -.2, 180, 'wave'))]; place('sit', (1.55, -.5, f), 90, 'tea'); place('sit', (-1.0, 1.0, f), 40, 'work'); [place('play', (x, y, f), r, 'floor') for x, y, r in ((.1, -.7, 90), (.55, -.95, -90))]
    lathe(FL, [(.004, 0), (.03, .035), (.032, .045), (.006, .05), (.004, .08)], (.3, 1.05, f), n=10, tint=(1.4, .4, .3)); ball((.02, 1.42, f + .05), .05, PLAIN, (1., .5, .15), 10, 8)
    # two double beds for the family
    bed((.6, 2.98, f), 0, .98, 1.55, 'hemp', seed=1, two=True); bed((1.64, 2.98, f), 0, .98, 1.55, 'wave', seed=3, two=True); [place('bed', (x, 2.98, f), 180, 'futon') for x in (.38, .82, 1.42, 1.86)]
    # shelves of red paper at the left wall
    pigeon((-1.82, 2.45, f), 90, 1.15, .32, 1.35, 5, 5, .85, 5, ((.95, .14, .08), (.95, .14, .08), (1.05, .95, .75), (.15, .22, .4)), .95); shut((-1.98, 1.82, f), 20, 0, 8, .9); [jar((-1.98, 2.1 + .26 * k, f + 1.35), .08, .17, t) for k, t in enumerate(((.7, .5, .2), (.3, .2, .16), (.8, .76, .66)))]; kake('s_bamboo', (2.145, 2.75, 2.7), -90, .5, 1.36)
    # cooking place on the earth floor
    kamado((-1.45, -3.0, E_), 180, 1.15, .62, .62); place('cook', (-1.3, -2.38, E_), 0, 'hearth'); anchor('anchor_fire', (-1.45, -2.62, E_ + .15)); jar((-.55, -3.12, E_), .17, .42, (.45, .3, .2)); [geta((1.88 - .22 * k, -1.97, ST_), 90 + 4 * k, t) for k, t in enumerate(((.7, .15, .12), (.15, .25, .5), (.7, .15, .12)))]; [shut((2.08, -3.3 + .17 * k, E_), 0, 0, 9, .86, t) for k, t in enumerate(((.95, .13, .07), (.12, .2, .38), (.95, .72, .3)))]
    # the ceiling of umbrellas
    for i, (x, y, r, c, rg) in enumerate(((-1.45, -1.1, .5, (.95, .13, .07), (1.25, 1.15, .95)), (-.45, -1.32, .42, (.95, .72, .3), (.95, .13, .07)), (1.55, -1.15, .5, (.95, .13, .07), (1.25, 1.15, .95)), (-1.62, .55, .46, (.13, .22, .42), (1.25, 1.15, .95)), (.55, -.5, .48, (.95, .13, .07), (1.25, 1.15, .95)), (-.75, 2.2, .5, (.95, .13, .07), (1.25, 1.15, .95)), (.35, 2.55, .44, (.8, .76, .66), (.95, .13, .07)), (1.55, 3.0, .5, (.95, .13, .07), (1.25, 1.15, .95)))): k = 7 * ((i * 5) % 5 - 2); wagasa((x, y, 3.24), 0, k, 5 * ((i * 3) % 5 - 2), r, .17, .34, None, i in (0, 5), c, rg, 16, zig=False, top=False, handle=False)
    lampbox((-1.9, .72, f), 0, .2, .46, 1, .9, (1, .8, .58), ft=.6); globe((.62, 1.02, 3.04), .15, .32, (1, .72, .45), 2, .85, 6.5); lampbox((.22, 2.12, f), 0, .17, .32, 3, .55, (1, .72, .45), ft=.6); globe((1.2, -.75, 3.26), .13, .5, (1, .72, .45), 4, .6, 5); place('pet', (-.6, 1.9, f), 0, 'sleep'); anchor('anchor_cat', (-.95, 1.6, f), 30)


ROOMS = folded(dict(in_machiya_c_3=calligrapher, in_machiya_c_4=musician, in_machiya_c_5=ronin, in_machiya_c_6=umbrella_maker), (2.18, -3.58, 3.785), dict(in_machiya_c_3=.4, in_machiya_c_4=.5, in_machiya_c_5=.85, in_machiya_c_6=.4))
