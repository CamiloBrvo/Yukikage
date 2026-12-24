"""Outside dressing of the houses of interiors_b.py: curtains, signs, goods under the eaves. Called twice: S.lod 0 (near) and 1 (light). Street at -y, ground about z = 0."""
import math
import numpy as np
from interiors_b_kit import *

G0 = -.25       # feet go this deep: the ground slopes
SNOW = lambda x0, x1, y0, y1, z, h=.05, s=0: mound(x0, x1, y0, y1, z, h, s, over=.01, n=4)


def bench(x0, x1, y0, y1, z=.42, tint=OAK, mat=WL, snow=True, col=True):
    bx(x0, x1, y0, y1, z - .05, z, mat, tint, ch=.01); [bx(x, x + .06, y0 + .03, y1 - .03, G0, z - .05, mat, np.multiply(tint, .8)) for x in (x0 + .08, x1 - .14)]; snow and SNOW(x0 + .02, x1 - .02, y0, y0 + (y1 - y0) * .45, z, .035, x0); col and cbox(x0, x1, y0, y1, G0, z)


def shop_lantern(p, tint=(1., .85, .62), name=None, r=.15, h=.44):
    """paper lantern of the house, its mark on the belly"""
    x, y, z = p; chochin(p, r, h, tint, text=False, cord=.08); S.lod or not name or glyph(name, x, z - .08 - h / 2, y - r * 1.03, r * .5, .22)


def hanging_sign(x, y, z, w, h, mat=WL, tint=NUT):
    [rope([(x + q * w * .35, y, z), (x + q * w * .35, y, z + .14)], .006, IR, 1., 3) for q in (-1, 1)]; bx(x - w / 2, x + w / 2, y - .025, y + .025, z - h, z, mat, tint, ch=0 if S.lod else .012)


def fa_b1():
    curtain(-1.45, .25, 1.75, 2.4, -3.25, 3, 'tatami', (1.05, .62, .34), 'jar', WHITE); sign(1.95, -3.62, 3.32, 1.25, .46, names=('tsuchi',), tint=(.5, .34, .24), frame_=(.13, .2, .45), ink=WHITE)
    # a stepped rack of bowls under the big window, two water jars by the door
    for k in range(3): z = .22 + .3 * k; bx(1.0, 3.1, -3.62 + .16 * k, -3.42 + .16 * k, z - .035, z, WL, OAK); [bx(x, x + .05, -3.6 + .16 * k, -3.55 + .16 * k, G0, z - .035, WL, NUT) for x in (1.05, 3.0)]
    cbox(1.0, 3.1, -3.62, -3.1, G0, .8); C_ = [(BL := (1.12, 1.12, 1.1)), (.5, .66, .55), (.55, .26, .12), (.42, .55, .66), (.1, .08, .08)]
    if not S.lod:
        for k in range(3):
            for i in range(7 - k): x = 1.2 + .29 * i + .1 * k; y = -3.52 + .16 * k; z = .22 + .3 * k; c = C_[(i * 2 + k) % 5]; bowls((x, y, z), 2 + (i + k) % 3, .08, c, n=8) if (i + k) % 2 else pot((x, y, z), ('jar', 'bottle', 'vase')[(i + k) % 3], (.085, .05, .07)[(i + k) % 3], (.18, .22, .22)[(i + k) % 3], (.5, .35, .25), c, COBALT if c[0] > 1 else None, 8)
    for x, y, r, h, c in ((-1.95, -3.55, .3, .72, (.42, .25, .16)), (-2.55, -3.6, .22, .5, (.3, .42, .4)), (.62, -3.42, .2, .46, (.13, .2, .42))): pot((x, y, -.03), 'urn', r, h, (.4, .28, .2), c, None, 14); lathe('snow_cap', [(r * .78, h - .04), (r * .7, h + .02), (r * .3, h + .055), (.001, h + .06)], (x, y, 0), n=10, sm=80); cbox(x - r * .8, x + r * .8, y - r * .8, y + r * .8, G0, h)
    if not S.lod: logs((-3.75, -3.36, G0 + .22), 0, (7, 6), .055, .4); hanging_sign(-2.85, -3.75, 2.62, .5, .36, WL, (.13, .2, .45)); crest('jar', -2.85, 2.44, -3.782, .13); [rod((3.3, -3.35, z), (3.85, -3.35, z), .012, WL, n=5, tint=HONEY) for z in (2.2,)]


def fa_b2():
    curtain(-1.45, .25, 1.75, 2.42, -3.25, 4, 'fabric_indigo', 1.7, 'so', WHITE); [shop_lantern((x, -3.98, 2.86), (1., .42, .22), k, .17, .5) for x, k in ((-2.2, 'so'), (-2.72, 'ba'), (1.25, 'so'), (1.78, 'ba'))]
    # the giant bowl on the lower roof
    with at((2.0, -3.62, 3.34)):
        lathe(WL, [(.3, 0), (.32, .05), (.55, .2), (.68, .46), (.62, .45)], n=20, sm=60, tint=np.array([(.12, .04, .03), (.6, .09, .06), (.65, .1, .07), (.72, .12, .08), (.2, .05, .04)])); lathe('snow_cap', [(.64, .42), (.55, .53), (.3, .6), (.001, .62)], n=16, sm=80); [beam((-.75, -.12 + .1 * q, .56 + .02 * q), (.95, .12 + .07 * q, .82 + .02 * q), .045, .045, WL, tint=(.14, .05, .04), segs=1) for q in (0, 1)]
        if not S.lod: a = np.linspace(-2.5, -.65, 14); P = np.array([[(k * math.cos(b), k * math.sin(b), z + .02 * math.sin(b * 14)) for b in a] for k, z in ((.655, .3), (.69, .345))]); grid(PLAIN, P, sm=80, tint=GOLD)
    bench(.95, 2.75, -3.72, -3.36, .42, (.62, .1, .07)); bench(-3.7, -2.0, -3.66, -3.32, .4, OAK)
    if S.lod: return
    pail((3.15, -3.4, 0), .2, .32, water=(.5, .6, .62), handle=True); [bale((-3.3, -3.45, .4 + z), rz, .17, .55) for z, rz in ((0, 2),)]; bowls((-2.35, -3.42, .4), 5, .085, (.13, .19, .42)); sack((3.6, -3.4, -.02), .2, .42, PLAIN, (1.05, .98, .85), mark='so')
    [(bx(x - .05, x + .05, -3.16, -3.14, 2.5, 2.8, WL, HONEY), scribble(x, 2.52, 2.78, -3.165, .03, i)) for i, x in enumerate((.75, .95, 1.15, 1.35, 1.55))]


def fa_b3():
    curtain(-1.45, .25, 1.75, 2.4, -3.25, 3, 'tatami', (.42, .66, .3), 'leaf', WHITE); sign(1.9, -3.64, 3.32, .62, .95, names=('kusuri',), tint=HONEY, ink=INK, inkmat=WD, frame_=(.2, .3, .2), k=.4)
    with at((-2.55, -3.85, 2.42)): rope([(0, 0, .02), (0, 0, .42)], .008); lathe(PLAIN, [(.001, -.42), (.12, -.38), (.17, -.25), (.12, -.13), (.065, -.09), (.095, -.02), (.05, .04), (.001, .05)], n=14, sm=75, tint=np.array([(.75, .5, .22)] * 4 + [(.8, .12, .08)] + [(.85, .6, .28)] * 3))      # gourd, the druggist's sign
    bench(1.0, 2.9, -3.7, -3.34, .5, HONEY, snow=False); bench(-3.7, -2.0, -3.62, -3.34, .36, OAK)
    P = [((.35, .5, .25), None), ((.3, .45, .3), (.6, .35, .7)), ((.45, .5, .25), (.95, .8, .2)), ((.3, .5, .22), (1.1, .3, .25))]
    for i, x in enumerate((-3.45, -3.0, -2.55, -2.15)): lathe(PLAIN, [(.07, 0), (.1, .16), (.11, .165), (.1, .15), (.001, .15)], (x, -3.48, .36), n=9, sm=30, tint=((.62, .34, .22), (.5, .55, .5))[i % 2]); S.lod or potted((x, -3.48, .51), *P[i], i)
    if S.lod: return
    g = rnd('fb3'); [bundle((x, -3.98, 2.88), .4 + .1 * g.random(), .1, *[P[i % 4][0]], 7, i, 'tatami', P[i % 4][1]) for i, x in enumerate((.95, 1.3, 1.65, 2.05, 2.4, 2.75))]
    for i in range(3): x = 1.3 + .62 * i; lathe('tatami', [(.26, .02), (.27, .04), (.25, .03), (.001, .02)], (x, -3.52, .5), n=14, sm=40, tint=(.95, .75, .48)); lathe(PLAIN, [(.23, .035), (.12, .05), (.001, .06)], (x, -3.52, .5), n=10, sm=70, tint=((.62, .2, .1), (.45, .55, .22), (.75, .6, .3))[i])


def potted(o, tint, flowers, seed):
    g = rnd('pp', seed)
    for i in range(8): a = i * .785 + g.random(); d = A(math.cos(a), math.sin(a), 0); h = .2 + .14 * g.random(); s = np.cross(d, Z) * .028; o_ = A(*o); V = np.array([o_, o_ + d * .06 - s + Z * h * .6, o_ + d * .06 + s + Z * h * .6, o_ + d * .13 + Z * h]); add(PLAIN, V, [(0, 1, 2), (1, 3, 2), (2, 1, 0), (2, 3, 1)], sm=0, tint=np.multiply(tint, .8 + .4 * g.random())); flowers is not None and i % 2 == 0 and lathe(PLAIN, [(.001, 0), (.022, .014), (.001, .034)], V[3], n=6, sm=80, tint=flowers)


def fa_b4():
    curtain(-1.5, .3, 1.75, 2.45, -3.27, 3, 'fabric_indigo', (2.4, .9, 1.9), 'flower', GOLD, band=GOLD); sign(1.95, -3.64, 3.34, 1.3, .52, names=('koromo',), tint=(.07, .06, .07), ink=(1.1, 1.1, 1.1), inkmat=GO, frame_=(.6, .1, .07), k=.42)
    # long lengths of dyed silk drying from the balcony rail, a low red fence, umbrellas for the guests
    for x, t, t2 in ((-3.3, (.62, .12, .2), GOLD), (-2.75, (.24, .3, .62), WHITE), (3.0, (.35, .5, .42), GOLD), (3.5, (.86, .55, .6), WHITE)):
        n = 2 if S.lod else 7; s = np.linspace(0, 1, n); X = np.array([-.19, 0, .19]); f = lambda e: np.array([[(x + q, -3.28 - .04 * math.sin(k * 5 + q * 6) * k - e, 4.42 - .72 * k) for q in X] for k in s[::-1]]); silk(f(0), t, both=True); S.lod or [disc(x, 4.42 - .72 * k, .06, -3.31 - .04 * math.sin(k * 5) * k, PLAIN, t2, 8) for k in (.25, .5, .75)]
    for x0, x1 in ((.85, 3.2), (-3.6, -1.9)): [bx(x0, x1, -3.62, -3.585, z, z + .035, WL, (.55, .1, .07)) for z in (.12, .52)]; n = 5 if S.lod else round((x1 - x0) / .13); [bx(x0 + (x1 - x0) * i / n - .013, x0 + (x1 - x0) * i / n + .013, -3.615, -3.59, G0 if i % 5 == 0 else .12, .52, WL, (.55, .1, .07)) for i in range(n + 1)]; SNOW(x0, x1, -3.63, -3.575, .555, .035, x0); cbox(x0, x1, -3.63, -3.57, G0, .56)
    [shop_lantern((x, -3.95, 2.86), (1., .8, .55), 'koromo', .16, .5) for x in (-2.0, 1.4)]
    if S.lod: return
    pot((.75, -3.4, 0), 'urn', .17, .5, (.13, .2, .42), (.13, .2, .42), GOLD, 14); [closed_umbrella((.75 + .06 * i, -3.4 + .03 * i, .1), 8 - 9 * i, c) for i, c in enumerate(((.8, .13, .09), (.3, .2, .5), (1.05, .95, .75)))]; 
    with at((-2.0, -3.4, .0)): lathe(PLAIN, [(.12, 0), (.15, .18), (.16, .2), (.14, .19), (.001, .18)], n=10, sm=30, tint=(.3, .42, .4)); pine((0, 0, .18))


def closed_umbrella(o, lean, tint, L=.95):
    with at(o, 0, 0, lean): lathe(PLAIN, [(.012, .1), (.03, .3), (.05, .62), (.03, .8), (.012, .84)], n=10, sm=20, tint=tint); rod((0, 0, 0), (0, 0, L), .011, WL, n=5, tint=HONEY); lathe(PLAIN, [(.032, .76), (.036, .79), (.026, .82)], n=8, tint=INK)


def pine(o, s=1.):
    """small trained pine in a pot"""
    with at(o, sc=s):
        sweep(WD, [(0, 0, 0), (.07, 0, .14), (-.04, .01, .3), (.05, 0, .44), (.02, 0, .54)], ring(1, 6), scale=[.03, .026, .021, .015, .008], sm=80, tint=1.2, caps=False)
        for x, y, z, r in ((.2, 0, .24, .14), (-.17, .02, .38, .13), (.15, -.02, .5, .11), (.0, 0, .62, .1)): lathe(PLAIN, [(r * .7, -.015), (r, .005), (r * .75, .045), (r * .3, .07), (.001, .075)], (x, y, z), n=9, sm=60, tint=(.13, .24, .13)); lathe('snow_cap', [(r * .8, .04), (r * .6, .075), (.001, .09)], (x, y, z), n=8, sm=80); rod((x * .25, 0, z - .06), (x, y, z), .008, WD, n=4, caps=False)


def fa_b5():
    curtain(-1.45, .25, 1.8, 2.4, -3.25, 3, 'fabric_indigo', (1.1, 2.0, 2.0), 'fish', WHITE)
    # the great wooden carp above the lower roof
    with at((2.0, -3.66, 3.78)): fish((0, 0, 0), 0, 1.7, (.62, .12, .08), (1.1, .75, .4), WL, .16, .3); [rod((x, .06, -.45), (x, .06, 0), .03, WL, n=5, tint=NUT) for x in (-.4, .35)]; loaf([(-.55, 0, .2), (0, 0, .25), (.4, 0, .19)], .16, .07, 3, over=0)
    if not S.lod: [stroke(np.stack([2.0 - .3 + .2 * i + .05 * np.cos(a), 3.78 + .13 * np.sin(a)], 1), .016, -3.8, PLAIN, (.25, .05, .04)) for i in range(4) for a in (np.linspace(-1.3, 1.3, 7),)]
    rod((.75, -3.92, 2.78), (3.2, -3.92, 2.78), .02, WL, n=6, tint=NUT); rod((-3.3, -3.92, 2.78), (-1.75, -3.92, 2.78), .02, WL, n=6, tint=NUT)
    for i in range(9 if not S.lod else 5): x = .9 + (.27 if not S.lod else .54) * i; fish((x, -3.92, 2.5), 80 + 20 * (i % 3), .42 if i % 3 else .54, ((.3, .38, .42), (.62, .3, .18))[i % 2], ((1.1, 1.08, 1.), (1., .66, .4))[i % 2], ry=90, eye=not S.lod)
    if not S.lod: [fish((-3.15 + .24 * i, -3.92, 2.55), 95, .32, (.4, .24, .13), (.85, .52, .28), ry=90, eye=False) for i in range(6)]
    # stall in the snow, tubs, floats
    bench(1.0, 3.0, -3.82, -3.36, .55, (.6, .5, .42), snow=False); grid('snow_cap', np.stack([*np.meshgrid(np.linspace(1.03, 2.97, 3 if S.lod else 8), np.linspace(-3.8, -3.38, 2 if S.lod else 3)), np.full((2, 3), .6) if S.lod else .59 + .02 * wob(*np.meshgrid(np.linspace(0, 7, 8), np.linspace(0, 3, 3)))], -1), sm=80)
    if S.lod: barrel((-2.5, -3.5, -.05), .26, .6, HONEY); return
    for i in range(9): 
        with at((1.2 + .2 * i, -3.6, .625), 75 + 9 * (i % 3)), at((0, 0, 0), rx=90): c = [((.3, .4, .46), (1.12, 1.1, 1.06)), ((.75, .2, .14), (1.15, .75, .6))][i % 3 == 1]; fish((0, 0, 0), 0, .33, *c)
    barrel((-2.5, -3.5, -.05), .26, .6, HONEY, True, 'sakana'); SNOW(-2.68, -2.32, -3.68, -3.32, .53, .06, 3); pail((-3.05, -3.46, -.05), .24, .32, water=(.25, .4, .46), n=14); [rod((x, -3.2, -.1), (x + .08, -3.14, 2.45), .018, WL, n=6, tint=HONEY) for x in (-3.7, -3.58)]; bx(-3.66, -3.54, -3.24, -3.21, -.1, .5, WL, OAK)
    [lathe(WL, [(.001, -.06), (.05, -.04), (.06, 0), (.05, .04), (.001, .06)], (-1.95 + .02 * i, -3.2, 2.3 - .13 * i), n=8, sm=60, tint=[(.8, .2, .12), HONEY][i % 2]) for i in range(5)]


def fa_tea():
    """lived in, hardly touched: half-rolled blinds, a small pale curtain, bonsai, sandals"""
    for x0, x1, z in ((-3.7, -1.35, 2.05), (1.35, 3.7, 2.3)):       # blinds between the veranda posts
        y = -3.62; n = 1 if S.lod else round((2.82 - z) / .035); [bx(x0, x1, y - .006, y + .006, 2.82 - (i + 1) * (2.82 - z) / n + .004, 2.82 - i * (2.82 - z) / n - .004, 'tatami', np.multiply((.8, .66, .4), 1 + .12 * (i % 3)), caps=(0, 0)) for i in range(n)]; rod((x0, y, z - .05), (x1, y, z - .05), .06, 'tatami', n=7, tint=(.75, .6, .36)); S.lod or [rope([(x, y - .02, 2.85), (x, y - .075, z - .05), (x, y - .03, z - .12), (x, y - .03, z - .25)], .008, PLAIN, (.6, .1, .08), 4) for x in (x0 + .4, x1 - .4)]
    if S.lod: return
    with at((-2.6, -3.35, .55)): bx(-.3, .3, -.17, .17, 0, .3, WL, NUT, ch=.01); lathe(PLAIN, [(.15, .3), (.19, .4), (.2, .405), (.18, .39), (.001, .39)], n=12, sm=30, tint=(.3, .42, .4)); pine((0, 0, .39), 1.)
    with at((3.45, -3.3, .55)): lathe(PLAIN, [(.12, 0), (.15, .14), (.16, .145), (.14, .13), (.001, .13)], n=12, sm=30, tint=(.55, .3, .2)); pine((0, 0, .13), .72)
    [bx(-.32 + .3 * i + s, -.24 + .3 * i + s, -3.7, -3.45, .56, .58, ST, (1.1, .9, .6), ch=.005) for i in range(2) for s in (0, .1)]; pot((1.75, -3.2, .56), 'cup', .045, .08, (.62, .7, .56)); closed_umbrella((1.05, -2.36, .56), -4, (.8, .13, .09)); enza((1.3, -3.33 + .0, .555), .23)
    with at((0, -3.6, 2.8)): rope([(0, 0, 0), (0, 0, -.14)], .004); lathe(IR, [(.065, -.27), (.06, -.2), (.04, -.15), (.001, -.14)], n=10, sm=50, tint=2.); rope([(0, 0, -.2), (0, 0, -.38)], .003); bx(-.025, .025, -.002, .002, -.56, -.38, PLAIN, WHITE)      # wind bell
    with at((-3.2, -2.36, .55)): [rod((x, -.12, 0), (x + .04, -.01, 1.35 + .1 * i), .012, WL, n=5, tint=HONEY) for i, x in enumerate((0, .14))]


def fa_c1():
    """narrow front of the smith: iron, charcoal, red light behind the lattice"""
    curtain(.15, 1.85, 1.75, 2.36, -3.9, 3, 'fabric_indigo', (.75, .55, .6), 'katana', (1.15, .5, .25))
    with at((-1.15, -4.42, 3.72)):        # sign: an iron sword guard as big as a wheel
        with at((0, 0, 0), rx=90): lathe(IR, [(.13, -.03), (.42, -.03), (.45, 0), (.42, .03), (.13, .03), (.13, -.03)], n=20, sm=20, tint=1.5)
        [stroke(np.stack([.3 * np.cos(b + np.linspace(0, .7, 5)), .3 * np.sin(b + np.linspace(0, .7, 5))], 1), .07, -.034, GO, 1.1) for b in (.3, 2.4, 4.5)]; [rod((x, 0, -.75), (x, 0, -.1), .025, IR, n=5) for x in (-.3, .3)]; loaf([(-.3, 0, .36), (0, 0, .46), (.3, 0, .36)], .06, .06, 2, over=.01)
    bench(-2.1, -.35, -4.3, -3.98, .42, NUT, snow=False)
    if not S.lod: [(bx(-1.95 + .3 * i, -1.75 + .3 * i, -4.2, -4.05, .42, .435, IR, 1.6), beam((-1.85 + .3 * i, -4.12, .44), (-1.85 + .3 * i, -4.0, .8), .1, .012, IR, tint=1.7, segs=1)) for i in range(3)]; pail((-.55, -4.14, .42), .12, .17, water=(.2, .3, .34), n=10)
    [bale((-1.9 + .55 * i, -4.15, -.03), 88, .15, .4, (.62, .58, .54)) for i in range(1 if S.lod else 3)]
    for i, x in enumerate(np.linspace(-2.0, -1.0, 2 if S.lod else 5)): rod((x, -3.86, 2.62), (x, -3.92, 1.45 + .06 * (i % 2)), .014, WL, n=5, tint=HONEY); beam((x, -3.93, 1.5), (x + .02, -4.12 if i % 2 else -3.98, 1.38), .14 if i % 2 else .1, .012, IR, tint=1.6, segs=1)      # hoes and sickles for sale
    if S.lod: return
    with at((2.12, -3.98, G0)): lathe(WL, [(.17, 0), (.18, .6), (.001, .6)], n=10, sm=30, tint=OAK); bx(-.12, .12, -.07, .07, .6, .7, IR, 1.6, ch=.01); hammer((-.02, -.02, .73), (.2, .0, .73)); cbox(-.17, .17, -.17, .17, 0, .7)


def fa_c2():
    """masks look into the street"""
    curtain(.15, 1.85, 1.75, 2.36, -3.9, 3, 'fabric_red', (.95, .75, .9), 'men', WHITE)
    mask((-1.2, -4.5, 3.72), 'oni', .44, hi=not S.lod); mask((-1.95, -4.35, 3.5), 'okame', .24, hi=False); mask((-.45, -4.35, 3.5), 'fox', .25, hi=False); [rod((x, -4.42, 3.1), (x, -4.45, 3.6), .025, WL, n=5, tint=NUT) for x in (-1.45, -.95)]; loaf([(-1.45, -4.55, 4.05), (-1.2, -4.58, 4.13), (-.95, -4.55, 4.05)], .16, .07, 2, over=.01)
    bench(-2.1, -.35, -4.3, -3.98, .46, (.45, .12, .09), snow=False)
    if S.lod: return
    for i, k in enumerate(('hyottoko', 'black', 'okina', 'monkey')): mask((-1.95 + .5 * i, -4.03, 2.72), k, .13, hi=False)
    [doll((-1.9 + .3 * i, -4.14, .46), 0, .26, c, GOLD) for i, c in enumerate(((.7, .1, .12), (.2, .35, .5), (.85, .55, .2), (.35, .5, .3)))]
    for i, x in enumerate((-.65, -.5, -.38)):       # paper windmills
        rod((x, -4.12, .46), (x + .02, -4.14, .82 + .1 * (i % 2)), .005, WL, n=4, tint=HONEY); c = A(x + .02, -4.17, .84 + .1 * (i % 2)); t = ((.9, .15, .1), (1.1, .9, .3), (.3, .5, .8))[i]
        for q in range(4): a = q * 1.571 + i; p = c + A(.085 * math.cos(a), 0, .085 * math.sin(a)); r = c + A(.07 * math.cos(a + .8), -.02, .07 * math.sin(a + .8)); add(PLAIN, np.array([c, p, r]), [(0, 1, 2), (2, 1, 0)], sm=0, tint=np.multiply(t, 1 if q % 2 else .7), ao=.2)
    with at((2.12, -4.12, G0)): lathe('snow_cap', [(.2, 0), (.24, .15), (.17, .32), (.001, .36)], n=12, sm=80); lathe('snow_cap', [(.1, .3), (.14, .42), (.1, .54), (.001, .57)], n=10, sm=80); mask((0, -.09, .43), 'okame', .11, hi=False); cbox(-.2, .2, -.2, .2, 0, .5)      # the doll of snow by the door


FRONTS = dict(fa_machiya_b_1=fa_b1, fa_machiya_b_2=fa_b2, fa_machiya_b_3=fa_b3, fa_machiya_b_4=fa_b4, fa_machiya_b_5=fa_b5, fa_teahouse_a_1=fa_tea, fa_machiya_c_1=fa_c1, fa_machiya_c_2=fa_c2)
for _k, _f in FRONTS.items(): FRONTS[_k] = (lambda f: lambda: (f(), tidy()))(_f)
