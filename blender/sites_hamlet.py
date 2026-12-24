"""The hamlet of steep thatched houses (gassho-zukuri) and its terraces."""
from sites_kit import *

OCH = 'plaster_ochre'; OT = (1.05, 1., .95); DW = (1.35, 1.16, 1.0)


def house(X, yf, yb, wl, W, ze, H, th, fl, zl, front, back, sides, wf, wb, seed, inn, enter=True, roofline=.55, doors=(None, None)):
    """walls, gables and thatch. Inner width X, front and back wall planes, roof half length wl about the middle, loft floor zl"""
    cy = (yf + yb) / 2; ztop = zl
    with at((0, cy, 0)): zi = gassho(wl, W, ze, H, th, seed, line=roofline, T=.3, slides=(((1.9, 1.5, .75), (-2.9, .8, .5)), ((-1.5, 1.3, .7), (2.8, .9, .45))))
    zs = min(ztop, float(zi(X)) - .02); footing(-X - .12, X + .12, yf - .1, yb + .1, .18, seed=seed)
    kw = dict(out=OCH, inn=inn and OCH, tplas=OT, tin=(1.05, .98, .9), rail=(1.05,), skipin=not inn)
    with at((0, cy, 0)): shell(X, (yb - yf) / 2, .16, zs, holes=front[0] and {0: front[0], 2: back[0]} or {}, wins={0: front[1], 2: back[1], 1: sides[0], 3: sides[1]}, **kw)
    for a, b in ((-X, -X), (X, X)): pass
    gtri(yf, zs, zi, X, wf, collars=(zl + 2.45,), inn=WD if inn else None)
    with at((0, 0, 0), rz=180): gtri(-yb, zs, zi, X, wb, collars=(zl + 2.45,), inn=WD if inn else None)
    if not S.lod:      # the great rafters show under the verge
        for y in (yf - .55, yb + .55):
            for sg in (-1, 1): log((sg * (W - .75), y, ze + .15), (sg * .06, y, float(zi(.0)) + .02), .085, .0, 1.25)
        for y in (yf - .35, yb + .35): log((-X - .2, y, zs + .02), (X + .2, y, zs + .02), .11, .02, 1.2)
        for y in np.linspace(yf - .5, yb + .5, 6): [rod((sg * (X - .1), y, zs - .12), (sg * (X + .85), y, zs - .12 - .0), .075, WD, n=7, tint=1.2) for sg in (-1, 1)]
    return zi


def gassho_a():
    X, yf, yb, fl, zl = 4.1, -4.9, 4.9, .5, 3.12; dx = 1.35; hs = (-2.3, -.6)
    wf = [(-1.9, 1.9, 4.05, 5.35), (-.95, .95, 6.35, 7.35)]; wb = [(-1.7, 1.7, 4.05, 5.2)]
    zi = house(X, yf, yb, 6.0, 5.25, 2.62, 9.2, .72, fl, zl, ([(dx, dx + 1.8, .2, 2.4)], [(-3.7, -1.4, .95, 2.15), (-1.05, .75, .95, 2.15)]), ([(-.9, .9, .5, 2.7)], [(1.6, 3.1, 1.2, 2.1)]), ([(-3.2, -1.6, 1.1, 2.1)], [(-1., 1., 1.1, 2.1)]), wf, wb, 41, not S.mid)
    doorway(1, dx, .2, yf, -1.72, th=.14)
    with at((0, 0, 0), rz=180): doorway(2, -.9, .5, -yb, 1.65 * 0 - 1.7, th=.14); deck(-1.3, 1.3, -yb - .85, -yb + .02, .48, 'x', .2, .05, 1.35); cbox(-1.3, 1.3, -yb - .85, -yb, -.3, .48); step_stone(0, -yb - 1.15, 1.4, .45, -.4, .24, .05, 4)
    # front: pent roof of bark over the door and a veranda on the living side
    rustic_shed((0, yf - 1.55, 0), 0, 4.75, 1.6, 2.55, .62, over=.7, seed=5, tint=(1.35, 1.2, 1.1), mat='bark_a', props=(-3.9, 3.9), ice=6, poles=(.55,))
    for x in (-4.0, -1.35, 1.05, 3.5): post(x, yf - 1.2, -.1, 2.55, .085, foot=True)
    deck(-4.0, 1.0, yf - .95, yf + .02, fl, 'x', .19, .05, 1.4); cbox(-4., 1., yf - .95, yf, -.3, fl); step_stone(-1.2, yf - 1.2, 1.4, .42, -.4, .24, .04, 3); step_stone(dx + .9, yf - .45, 1.9, .7, -.4, .12, .04, 5)
    firewood(3.45, 4.35, yf - 1.05, yf - .1, .0, 1.25, 4, snow=False)
    for i, x in enumerate((-3.4, -2.8, -2.2, -1.6)): hanging((x, yf - .8, 2.45), 'persimmon' if i % 2 else 'daikon', .75, i)
    chochin((.9, yf - .7, 2.45), .16, .44, (1, .78, .5), anchor_i=1); umbrella((3.2, yf - .22, .1)); S.lod or basket((-3.6, yf - .5, fl), .2, .24); seat(1, (-.3, yf - .55, fl), 0, 'tea'); [seat(i, p, r, 'yard', 'stand') for i, p, r in ((1, (-5.6, -6.2, 0), 20), (2, (3.6, -7.4, 0), -20))]
    anchor('anchor_smoke', (0, 0, 12.2))
    if S.lod or S.mid: return
    # ---- ground floor
    xi, y0, y1 = X - .14, yf + .14, yb - .14; xs = .95; cbox(-X, X, yf, yb, -.2, .2); cbox(-X, xs, yf, yb, .1, fl); cbox(xs, xs + .36, y0, y1, 0, .35); flat(PLAIN, xs, xi, y0, y1, .2, tint=(.62, .52, .44)); box(xs, xs + .36, y0, y1, .28, .35, FLOOR, tint=1.35); box(xs + .28, xs + .31, y0, y1, .2, .29, FLOOR, tint=.7); box(xs - .16, xs + .03, y0, y1, .3, fl + .004, WD, tint=1.6)
    boards(-xi, xs - .16, y0, y1, fl, tint=(.86, .8, .74)); hole = (2.0, 2.98, .3, 3.9); hh = (hs[0] - .75, hs[0] + .75, hs[1] - .75, hs[1] + .75)
    for a, b, c, d in [q for r_ in rects(-xi, xi, y0, y1, hole) for q in clip(r_, hh)]: flat(WD, a, b, c, d, zl - .22, down=True, tint=(1.1, .95, .8)); boards(a, b, c, d, zl, 'x', .34, tint=(1.0, .88, .76)); cbox(a, b, c, d, zl - .22, zl)
    for a, b, c, d in (hole, hh): [box(*q, zl - .28, zl + .06, WD, tint=1.2, ch=.01) for q in ((a, b, c - .06, c), (a, b, d, d + .06), (a - .06, a, c - .06, d + .06), (b, b + .06, c - .06, d + .06))]
    a, b, c, d = hh; [rod((a, y, zl + .02), (b, y, zl + .02), .022, 'tatami', n=5, tint=.7) for y in np.linspace(c + .1, d - .1, 9)]; cbox(a, b, c, d, zl - .1, zl)
    for y in (-3.0, -1.6, .55, 2.5): log((-xi, y, zl - .4), (xi, y, zl - .4), .15, .03, 1.1)
    for x, y in ((xs - .05, -1.6), (xs - .05, 2.5), (-xi + .1, -1.6)): box(x - .11, x + .11, y - .11, y + .11, .2, zl - .24, WD, tint=1.25, ch=.025, col=True)
    irori((*hs, fl), 1.2, 1.2, zl - .5 - fl); beam((hs[0] - .8, hs[1], 2.5), (hs[0] + .8, hs[1], 2.5), .08, .08, tint=.9); [rod((hs[0] + sx * .72, hs[1] + sy * .62, 2.1), (hs[0] + sx * .72, hs[1] + sy * .62, zl - .3), .012, 'straw', n=4) for sx in (-1, 1) for sy in (-1, 1)]; [rod((hs[0] - .8, hs[1] + q, 2.1), (hs[0] + .8, hs[1] + q, 2.1), .02, 'tatami', n=5, tint=.6) for q in np.linspace(-.62, .62, 7)]; [hanging((hs[0] - .5 + .33 * i, hs[1] + (-.3, .3)[i % 2], 2.08), 'garlic' if i % 2 else 'herbs', .3, i) for i in range(4)]
    for i, (dx_, dy, r, u) in enumerate(((0, -1.1, 180, 'hearth'), (1.15, -.1, 90, 'hearth'), (0, 1.1, 0, 'meal'), (-1.1, 0, -90, 'meal'))): zabuton((hs[0] + dx_, hs[1] + dy, fl), 0, .52, 'straw', (.95, .85, .66), .07); seat(i + 2, (hs[0] + dx_, hs[1] + dy, fl + .06), r, u)
    [zenbu((hs[0] + a, hs[1] + b, fl)) for a, b in ((.95, 1.0), (-.98, 1.02))]
    kamado((3.35, -1.6, .2), -90, 1.6, .75); seat(1, (2.35, -1.6, .2), 90, 'hearth', 'cook'); shelf((3.88, .0, .2), -90, 1.3, .3, seed=5); [jar((3.7, -3.1 + .55 * i, .2), .2 - .02 * i, .55 - .06 * i) for i in range(3)]; tub((2.9, -3.9, .2), .28, .34, water=True); tools((1.35, y0 + .03, .2), 180, ('hoe', 'broom')); basket((3.6, 4.4, .2), .26, .3); [sheaf((2.6 + .35 * i, 4.55, 1.12), 1.0, .14, tilt=-6) for i in range(3)]
    with at((2.98, .55, .2), 90): stairs_open((0, .98, 0), 3.1, .9, zl - .2, 9)
    # sleeping corner behind a screen, altar
    tatami(-xi, xs - .5, 2.65, y1, fl + .05); [futon((-3.1 + 1.15 * i, 3.6, fl + .05), 180, mat=m, tint=t) for i, (m, t) in enumerate((('fabric_indigo', 1.6), ('fabric_kotatsu', 1.)))]; [anchor(f'anchor_bed_{i + 1}', (-3.1 + 1.15 * i, 3.6, fl + .12), 180, use='futon') for i in range(2)]; byobu((-1.35, 2.62, fl), 0, 3, .6, 1.4)
    tansu((-3.7, 1.75, fl), 90); cabinet((-.2, 4.5, fl), 0) if 0 else None; box(-1.0 - .0, -.98, 2.7, 2.72, fl, fl + .01, WD) if 0 else None; scroll((-3.94, .5, 1.95), 90, .4, 1.1, 'enso'); low_table((-2.4, -3.6, fl), 0, 1.3, .7); [zabuton((-2.4, -3.6 + q, fl), 0, .5) for q in (-.65, .65)]; seat(6, (-2.4, -2.95, fl + .06), 0, 'meal'); seat(7, (-2.4, -4.25, fl + .06), 180, 'meal'); [bowl((-2.6 + .25 * i, -3.6, fl + .34), .06) for i in range(3)]
    andon((-.4, -4.3, fl), i=2); andon((-3.7, 2.75, fl + .05), i=3); room((0, 0, 1.75), (X, yb, 1.5), 1)
    # ---- loft: silkworms, loom, straw
    for q in (-1, 1):
        for y in np.linspace(yf + .5, yb - .5, 5): log((q * 4.0, y, float(zi(4.)) - .05), (0, y, float(zi(0.)) - .1), .09, .0, 1.15)
        for x in np.linspace(.7, 3.6, 5): rod((q * x, yf, float(zi(x)) - .06), (q * x, yb, float(zi(x)) - .06), .03, 'tatami', n=5, tint=.6)
        P = [[(q * x, y, float(zi(x)) - .01) for y in (yf, 0, yb)] for x in (4.08, 0)]; grid('thatch', P, flip=q > 0, tint=(.62, .55, .46))
    for y in (-3.4, 0., 3.4): log((-1.95, y, zl + 3.55), (1.95, y, zl + 3.55), .11, .02, 1.2)
    rk = lambda x, y, r: silk((x, y, zl), r)
    rk(-2.5, -2.2, 90); rk(-2.5, .3, 90); rk(-2.5, 2.6, 90); loom((.9, -3.3, zl), 180); seat(8, (.9, -4.15 + .15, zl + .0), 180, 'work') if 0 else seat(8, (.9, -2.35, zl), 0, 'work')
    futon((.2, 3.2, zl), 180, .85, 1.7, 'fabric_kotatsu', 1.1); anchor('anchor_bed_3', (.2, 3.2, zl + .1), 180, use='nap'); anchor('anchor_play_1', (0., .6, zl), 180, use='floor'); [sheaf((3.0 - .4 * (i % 2), -1.4 + .45 * i, zl + 1.0), .95, .15) for i in range(3)]; [basket((-.9 + .4 * i, 1.7, zl), .18, .16) for i in range(2)]; andon((-1., -4.2, zl), i=4); andon((1.5, 2.2, zl), i=5); chime((0, -4.2, zl + 3.3), 1, 8); room((0, 0, zl + 1.75), (3.4, yb, 1.75), 2)
    railing([(1.98, .25, zl), (1.98, 3.95, zl)], .8, snow=False)
    railing([(1.98, .25, zl), (3.0, .25, zl)], .8, snow=False)


def clip(r, h):
    """rectangle r without the rectangle h"""
    a, b, c, d = r; u, v = max(a, h[0]), min(b, h[1]); w, x = max(c, h[2]), min(d, h[3])
    if u >= v or w >= x: return [r]
    return [q for q in ((a, u, c, d), (v, b, c, d), (u, v, c, w), (u, v, x, d)) if q[1] - q[0] > .01 and q[3] - q[2] > .01]


def chime(p, i=1, note=1):
    """bronze wind bell with its paper strip"""
    anchor(f'anchor_chime_{i}', p, 0, use='chime', note=note)
    if S.lod: return
    with at(p): rod((0, 0, 0), (0, 0, .3), .004, 'straw', n=3); lathe('metal_dark', [(.075, -.09), (.07, -.03), (.055, .0), (.001, .02)], n=9, tint=(1.1, 1.3, 1.1)); rod((0, 0, -.02), (0, 0, -.2), .003, 'straw', n=3); V = A((-.035, 0, -.2), (.035, 0, -.2), (.035, 0, -.42), (-.035, 0, -.42)); [add(PWH, V + A(0, .002 * k, 0), t, sm=0, tint=(1.1, .5, .4)) for k, t in ((0, [(0, 2, 1), (0, 3, 2)]), (1, [(0, 1, 2), (0, 2, 3)]))]


def silk(o, rz):
    """rack with round trays of silkworms"""
    with at(o, rz):
        for x in (-.8, .8):
            for y in (-.35, .35): box(x - .025, x + .025, y - .025, y + .025, 0, 1.7, WD, tint=1.3, ch=0)
        for z in (.3, .75, 1.2, 1.62):
            for y in (-.35, .35): rod((-.85, y, z), (.85, y, z), .018, 'tatami', n=5, tint=.7)
            for x in (-.4, .4): lathe('straw', [(.38, z + .02), (.41, z + .06), (.38, z + .055), (.001, z + .035)], (x, 0, 0), n=12, tint=(.85, .74, .55)); lathe(PLAIN, [(.31, z + .042), (.2, z + .07), (.001, z + .08)], (x, 0, 0), n=9, tint=(.42, .55, .3)) if z < 1.5 else None
        cbox(-.85, .85, -.4, .4, 0, 1.7)


def loom(o, rz):
    with at(o, rz):
        for x in (-.55, .55): [box(x - .04, x + .04, y - .04, y + .04, 0, h, WD, tint=1.4, ch=.006) for y, h in ((-.7, 1.45), (.7, 1.0))]; [beam((x, -.8, z), (x, .8, z), .06, .07, tint=1.4) for z in (.35, .95)]
        [rod((-.6, y, z), (.6, y, z), .045, WL, n=8, tint=1.2) for y, z in ((-.62, 1.0), (.62, .98), (-.2, 1.42), (.1, 1.42))]; grid('fabric_indigo', [[(-.42, .6, 1.02), (.42, .6, 1.02)], [(-.42, .05, 1.0), (.42, .05, 1.0)]], flip=True, tint=1.6); grid(PWH, [[(-.42, .05, 1.0), (.42, .05, 1.0)], [(-.42, -.6, 1.04), (.42, -.6, 1.04)]], flip=True, tint=1.1); [box(-.45, .45, y - .01, y + .01, .8, 1.38, WL, tint=1.1, ch=0) for y in (-.2, .1)]; box(-.5, .5, .95, 1.2, .4, .45, WD, tint=1.5); cbox(-.6, .6, -.8, .8, 0, 1.)


def gassho_b():
    X, yf, yb, zl = 3.3, -4.0, 4.0, 2.75; S_ = S.mid
    zi = house(X, yf, yb, 4.95, 4.35, 2.3, 7.7, .62, .4, zl, ([], [(-2.7, -.6, .85, 2.0), (.5, 2.5, .3, 2.2)]), ([], [(-1.6, 0., 1.1, 2.)]), ([(-2.2, -.6, 1.1, 2.), (.8, 2., 1.1, 2.)], [(-1.8, .2, 1.1, 2.)]), [(-1.5, 1.5, 3.55, 4.7), (-.7, .7, 5.5, 6.3)], [(-1.3, 1.3, 3.5, 4.5)], 57, None); cbox(-X, X, yf, yb, .1, zl + .3)
    for x in (.5, 1.5): shoji(x, x + 1.02, .3, 2.2, yf - .035 + .03 * (x > 1), 2, 5, .6, both=False, glow=True, tint=1.3)
    rustic_shed((-.0, yf - 1.25, 0), 0, 3.9, 1.3, 2.25, .5, over=.6, seed=9, tint=(1.35, 1.2, 1.1), mat='bark_a', props=(-3., 3.), ice=5, poles=(.5,)); [post(x, yf - 1.0, -.1, 2.3, .08, foot=True) for x in (-3.4, 3.4)]
    deck(-3.1, .3, yf - .75, yf + .02, .42, 'x', .19, .05, 1.35); cbox(-3.1, .3, yf - .75, yf, -.3, .42); step_stone(1.5, yf - .5, 1.7, .6, -.4, .16, .05, 8); firewood(X + .15, X + .75, -2.6, 2.4, 0, 1.3, 5) if 0 else None
    with at((X + .12, 0, 0), rz=90): firewood(-3.2, 1.6, -.75, -.05, 0, 1.35, 6)
    [hanging((-2.7 + .55 * i, yf - .65, 2.2), ('daikon', 'persimmon')[i % 2], .65, i) for i in range(4)]; chochin((.42, yf - .6, 2.2), .15, .42, (1, .78, .5), anchor_i=1); tools((-3.5, yf - .02, .1), 0, ('hoe', 'broom')); S.lod or (basket((-2.6, yf - .4, .42), .19, .24), tub((2.9, yf - .5, .1), .26, .34)); anchor('anchor_smoke', (0, 0, 10.4)); seat(1, (-1.4, yf - .4, .42), 0, 'tea')


def terrace_wall_a():
    b = Batter(2.05, .3, 1.2); z = courses(2.05, 3, .55, .38)
    with at((0, 0, 0)): ishi(-3., 3., b, z, 8, w=(.5, 1.1), snow=.1, moss=.5); cface(-3., 3., b, 2.05, .45, 1)
    flat(ROCK, -3, 3, 0, .45, 2.03, tint=GREY * .7); mound(-3., 3., .05, .45, 2.03, .14, 2, over=0, n=8)
    if not S.lod:
        with at((0, 0, 0), rz=180): plane(ROCK, -3, 3, -.5, 2.03, -.45, tint=.6)
        [grass_tuft((x, .02, 2.05), .34, 8) for x in (-2.6, -1.1, .4, 1.9)]


def hasagake_a():
    [post(x, y, -.15, z, .05, 1.35, col=False) for x, y, z in ()]
    for x in (-2.8, -.95, .95, 2.8):
        for sg in (-1, 1): beam((x + sg * .02, sg * .48, -.15), (x - sg * .03, -sg * .1, 2.25), .07, .07, WD, tint=1.5, segs=1)
        cbox(x - .08, x + .08, -.12, .12, -.1, 2.0)
    for z in (1.35, 2.0): sweep(WD, [(-3., 0, z), (-1., .01, z - .03), (1., -.01, z - .02), (3., 0, z + .01)], ring(.045, 6), sm=60, tint=1.6)
    cbox(-3, 3, -.05, .05, 1.95, 2.06); loaf([(-2.95, 0, 2.03), (0, 0, 2.0), (2.95, 0, 2.03)], .1, .08, seed=3)
    if S.lod: [box(x0, x1, -.12, .12, 1.15, 2.0, 'straw', tint=(.8, .7, .5), ch=0) for x0, x1 in ((-2.5, -1.2), (.9, 2.2))]; return
    g = rnd('hs')
    for x in np.r_[np.arange(-2.55, -1.2, .16), np.arange(.75, 2.3, .16), -.4, .1]:
        for sg in (-1, 1): sheaf((x, sg * .06, 2.06), .72 + .12 * g.random(), .095, tilt=sg * -9)


ASSETS = {'gassho_a': (gassho_a, 3), 'gassho_b': (gassho_b, 2), 'terrace_wall_a': (terrace_wall_a, 2), 'hasagake_a': (hasagake_a, 2)}
