"""interiors_b.glb: the rooms and shop fronts of machiya_b 1-5 (ceramics, noodles, herbs, silk, fish), teahouse_a 1 and machiya_c 1-2 (swordsmith, masks and dolls).
Blender -b --factory-startup -P blender/interiors_b.py -- [--only in_machiya_b_1,fa_machiya_b_1] [--out <folder>]      people and places: docs/HOUSEHOLDS.md, frames and measures: docs/INTERIORS.md
Anchors: name says the kind, `use` what for (docs/HOUSEHOLDS.md), front = the way the person faces."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import numpy as np
from interiors_b_kit import *
from interiors_b_fronts import FRONTS
E, B, U = .2, .5, 3.62          # machiya_b: earth floor, boards, upper floor
BF, BB, BL = [(-1.5, .3, .2, 2.4), (-3.85, -1.85, .85, 2.5), (.7, 3.85, .95, 2.5)], [(-3., -1.2, .5, 2.7), (-.4, 3.2, 1.3, 2.6)], [(-1.3, -.08, 2.2, 2.95)]
UF, UB = [(-1.95, -.15, 3.62, 5.6), (-3.96, -2.19, 4.12, 5.5), (.04, 2.03, 4.12, 5.5), (2.17, 3.96, 4.12, 5.5)], [(-1.2, 1.2, 4.3, 5.2)]


def b_walls(mat, tint, z0=.2, z1=3.5, right=True):
    plan(3.94, -2.94, 3.14); skin('F', z0, z1, mat, tint, BF); skin('B', max(z0, B), z1, mat, tint, BB); skin('L', z0, z1, mat, tint, BL); right and skin('R', z0, 3.63, mat, tint); [bx(-3.94, 3.94, a, b, 3.37, 3.515, WD, .8, sides='trbl') for a, b in ((-2.95, -2.8), (2.98, 3.15))]      # wall plate: hides the snow of the shed roof behind the last ceiling board


def up_walls(mat, tint, z0=U, z1=5.9, sides='FBLR'):
    plan(3.94, -1.99, 2.94); [skin(s, z0, z1, mat, tint, dict(F=UF, B=UB).get(s, ())) for s in sides]


def sit(i, x, y, z, rz, use): anchor(f'anchor_sit_{i}', (x, y, z), rz, use=use)
def beds(ps, z, use='futon', i0=1): [anchor(f'anchor_bed_{i + i0}', (x, y, z), rz, use=use) for i, (x, y, rz) in enumerate(ps)]


# ================================================================================================ machiya_b_1: Rokuro, potter
RAW, GREY, CEL, TEN, IRONG, BLUEW = (.66, .43, .3), (.62, .6, .56), (.5, .66, .55), (.09, .07, .07), (.3, .17, .1), (1.12, 1.12, 1.1)


def kiln(o, rz=0):
    """small domed kiln: brick courses, arched mouth, flue into the ceiling"""
    with at(o, rz):
        r = .74; p = [(1.06, 0), (1.06, .1), (1., .12), (1., .3), (.99, .32), (.985, .52), (.97, .54), (.94, .74), (.92, .76), (.85, .95), (.82, .97), (.7, 1.16), (.66, 1.18), (.46, 1.34), (.42, 1.36), (.24, 1.44), (.2, 1.5), (.19, 3.12)]; c = [(.45, .33, .28)] * 2 + [((.7, .43, .32), (.8, .52, .38))[i // 2 % 2] for i in range(14)] + [(.5, .36, .3), (.4, .3, .27)]; lathe(PLAIN, [(a * r, z) for a, z in p], n=20, sm=25, tint=np.array(c)); cbox(-r * .9, r * .9, -r * .9, r * .9, 0, 1.4); cbox(-.16, .16, -.16, .16, 1.4, 3.1)
        a = np.linspace(-.15, math.pi + .15, 10); y = -r * 1.02
        for i in range(9): q, w = (a[i] + a[i + 1]) / 2, .3; c_ = A(math.cos(q) * .27, y, .38 + math.sin(q) * .27); d = A(math.cos(q), 0, math.sin(q)); beam(c_ - d * .055, c_ + d * .055, .3 * .3, .14, PLAIN, up=(0, -1, 0), ch=.01, segs=1, tint=(.85, .56, .42) if i % 2 else (.62, .4, .3))
        [bx(q * .27 - .055, q * .27 + .055, y - .07, y + .08, .06, .34, PLAIN, (.7, .45, .34), ch=.01) for q in (-1, 1)]; bx(-.4, .4, y - .28, y + .05, 0, .06, 'stone_block', .8, ch=.012)
        X = np.linspace(-.22, .22, 5); ZZ = [.07, .2, .36, .52, .6]; g = np.array([[.9, 1.5, 1.7, 1.4, .8], [.7, 1.3, 1.5, 1.2, .6], [.35, .8, 1., .7, .3], [.1, .3, .4, .25, .08], [.02, .1, .14, .08, .02]]); grid('glow_paper', np.array([[(x * (1 if z < .4 else .8 if z < .55 else .5), y - .005, z) for x in X] for z in ZZ]), sm=0, ao=0, tint=g[..., None] * A(1, .36, .1))
        for x, h_ in ((-.1, .14), (.02, .2), (.12, .12)): pot((x, y - .02, .1), 'vase', .045, h_, (1.2, .35, .1))
        [rod((x, y - .5, .09), (x * .6, y + .02, .13), .03, WD, n=6, tint=1.2) for x in (-.14, .05)]
        for k in range(5): q = math.pi * (.2 + .6 * k / 4) + math.pi; pot((.5 * r * math.cos(q) * 1.45, .5 * r * math.sin(q) * 1.45, .965), 'cup', .045, .07, RAW, n=7) if k % 2 == 0 else None


def wheel(o):
    with at(o):
        lathe(WL, [(.3, .02), (.32, .03), (.32, .1), (.3, .11), (.05, .115), (.045, .36), (.17, .37), (.175, .4), (.001, .4)], n=20, sm=25, tint=np.array([.7, 1, 1, .9, .6, .8, 1, 1.05, .9])[:, None] * np.array(OAK)); lathe(PLAIN, [(.1, .4), (.085, .43), (.1, .46), (.145, .52), (.16, .56), (.145, .56), (.12, .5), (.001, .47)], n=16, sm=60, tint=(.6, .42, .33))


def in_b1():
    plan(3.94, -2.94, 3.14)
    # earth floor: wheel and clay on the left, the kiln on the right
    wheel((-2.42, -1.5, E)); bx(-3.32, -2.96, -1.76, -1.24, E, E + .33, WL, OAK, ch=.012, col=True); cushion((-3.14, -1.5, E + .33), 0, .34, 'tatami', (.8, .78, .76), .05); pail((-2.68, -1.02 - .12, E), .11, .17, water=(.55, .5, .46)); anchor('anchor_work_1', (-3.12, -1.5, E), 90, use='wheel')
    table((-2.42, -2.62, E), w=1.15, d=.44, h=.72, style='trestle', tint=(.5, .4, .33)); 
    for i, (x, y, r_) in enumerate(((-2.7, -2.62, .12), (-2.45, -2.68, .07), (-2.12, -2.6, .09))): lathe(PLAIN, [(r_, 0), (r_ * 1.05, r_ * .5), (r_ * .75, r_ * 1.05), (.001, r_ * 1.2)], (x, y, E + .72), n=9, sm=70, tint=(.58, .42, .34))
    anchor('anchor_work_2', (-2.42, -2.02, E), 0, use='clay'); 
    for x, y, z, r_ in ((-3.6, -2.6, 0, .3), (-3.3, -2.72, 0, .2), (-3.62, -2.2, 0, .2), (-3.55, -2.5, .26, .2)): lathe(PLAIN, [(r_, 0), (r_ * 1.02, r_ * .5), (r_ * .7, r_ * 1.05), (.001, r_ * 1.15)], (x, y, E + z), n=9, sm=60, tint=(.5, .37, .31))
    kiln((3.0, -2.0, E), -90); anchor('anchor_fire', (2.12, -2.0, E + .3)); anchor('anchor_work_3', (1.55, -2.0, E), 90, use='kiln'); logs((1.28, -2.66, E), 0, (6, 4), .05, .36)
    stove((2.8, -1.0, E), -90, .5, .56, .5, (0,), (.6, .45, .36)); cauldron((2.8, -1.0, E + .5), .19, False); lathe(WL, [(.2, .1), (.2, .125), (.001, .13)], (2.8, -1.0, E + .52), n=14, sm=20, tint=HONEY); anchor('anchor_cook_1', (2.05, -1.0, E), 90, use='hearth')
    # four steps of pots against the left wall
    K = [('jar', .17, .34), ('vase', .12, .36), ('urn', .15, .26), ('bottle', .08, .3), ('lid', .12, .2), ('bowl', .1, .08), ('jar', .13, .28), ('dish', .13, .05)]; G = [(IRONG, TEN, None), (GREY, BLUEW, COBALT), (RAW, CEL, None), (RAW, (1.0, .8, .52), IRONG), (GREY, (.42, .55, .66), None), (RAW, BLUEW, COBALT), (IRONG, (.55, .26, .12), None)]; g = rnd('b1')
    for k in range(4):
        x1, z = -3.88 + .27 * (4 - k), B + .22 + .33 * k; bx(-3.88, x1, -.34, 2.78, z - .035, z, WL, np.multiply(OAK, 1.1), ch=.008); [bx(x1 - .05, x1 - .015, y, y + .05, B, z - .035, WL, NUT) for y in (-.3, 1.2, 2.68)]; plane_x(x1 - .03, -.34, 2.78, B if k == 0 else z - .33, z - .035, WL, NUT); y = -.22 + .05 * g.random()
        while y < 2.68:
            kd, r_, h_ = K[int(g.integers(0, 8))]; s = (.85, .95, 1.05, 1.15)[k] * (.9 + .2 * g.random()); r_, h_ = r_ * s, h_ * s; r_ = min(r_, .125 if k < 3 else .2); a, b, l = G[int(g.integers(0, 7))]
            if kd == 'bowl' and g.random() < .7: bowls((x1 - .14, y + r_, z), int(g.integers(2, 5)), r_, b)
            else: pot((x1 - .14 - (.06 if k == 3 else 0), y + r_, z), kd, r_, h_, a, b, l, n=9 if k < 3 else 11)
            y += 2 * r_ + .07 + .2 * g.random()
    cbox(-3.94, -3.35, -.34, 2.78, B, B + 1.2); cbox(-3.4, -2.84, -.34, 2.78, B, B + .5)
    with on('L', 0, 0, .05): big_dish(.62, 2.42, .33, -.03, 'wave'); big_dish(1.42, 2.36, .25, -.03, 'flower', (.75, .85, .72), (.2, .32, .24)); big_dish(2.16, 2.42, .31, -.03, 'carp')
    enza((-2.3, .55, B + .005), .24); bx(-2.72, -2.52, .33, .77, B, B + .22, WL, HONEY, ch=.008); [pot((-2.62, .42 + .12 * i, B + .22), 'dish', .045, .025, WHITE, inner=c) for i, c in enumerate((COBALT, (.6, .2, .1), INK))]; anchor('anchor_work_4', (-2.3, .55, B), -90, use='shelf')
    # the great jar, mended with gold: the first thing seen from the door
    with at((.42, -.36, B)):
        bx(-.27, .27, -.27, .27, 0, .1, WL, (.16, .09, .07), ch=.015); pj = [(.55, 0), (.62, .04), (.9, .3), (1, .55), (.97, .72), (.7, .87), (.5, .91), (.56, 1), (.44, 1), (.42, .9), (.001, .88)]; R_, H_ = .27, .72; lathe(PLAIN, [(a * R_, .1 + z * H_) for a, z in pj], n=24, sm=70, tint=np.array([GREY, (.34, .48, .5), (.38, .54, .56), (.42, .58, .6), (.5, .66, .66), (.6, .74, .72), (.62, .74, .72), (.8, .85, .8), (.3, .4, .4), INK, INK], float)); rad = lambda z: np.interp((z - .1) / H_, [q[1] for q in pj[:8]], [q[0] for q in pj[:8]]) * R_ + .003
        for pts in (((-2.3, .82), (-2.05, .7), (-1.9, .62), (-1.55, .55), (-1.3, .42), (-1.05, .3), (-1.0, .16)), ((-1.55, .55), (-1.75, .42), (-1.7, .3), (-2.0, .18)), ((-1.3, .42), (-.95, .48), (-.6, .6), (-.5, .74)), ((-1.9, .62), (-2.4, .5), (-2.8, .52)), ((-.95, .48), (-.4, .36), (-.1, .42))):
            q = np.linspace(0, len(pts) - 1, 4 * len(pts) - 3); pts = np.c_[np.interp(q, range(len(pts)), [c[0] for c in pts]), np.interp(q, range(len(pts)), [c[1] for c in pts])]; P = np.array([(rad(z) * math.cos(a), rad(z) * math.sin(a), z) for a, z in pts]); d = unit(np.gradient(P, axis=0)); nn = unit(P * A(1, 1, 0)); w = np.cross(nn, d) * .009; grid(GO, np.stack([P - w, P + w], 1)[:, ::-1], sm=80, tint=1.5, ao=0, flip=False)
        cbox(-.26, .26, -.26, .26, 0, .8)
    # counter, table
    bx(.86, 2.7, -.56, -.12, B + .38, B + .43, WL, HONEY, ch=.01); [bx(x, x + .06, -.54, -.14, B, B + .38, WL, OAK) for x in (.9, 1.75, 2.6)]; plane(WL, .9, 2.66, B, B + .38, -.5, seg=9, tint=NUT); cbox(.86, 2.7, -.56, -.12, B, B + .43); anchor('anchor_work_5', (1.8, .3, B), 0, use='counter')
    bowls((1.02, -.34, B + .43), 4, .075, CEL); bowls((1.22, -.36, B + .43), 3, .07, (.3, .4, .7)); pot((1.44, -.32, B + .43), 'lid', .09, .15, GREY, BLUEW, COBALT, 12); [pot((1.68 + .1 * i, -.4 + .05 * (i % 2), B + .43), 'cup', .036, .07, RAW, (TEN, CEL, BLUEW)[i % 3]) for i in range(3)]; sack((2.42, -.33, B + .43), .11, .2, ST, 1.1); pot((2.12, -.3, B + .43), 'bowl', .1, .08, (.5, .5, .5), BLUEW, COBALT, 12)
    top = table((1.35, 1.2, B), w=1.0, h=.32, style='round', tint=NUT); [bowls((1.35 + .27 * math.cos(a), 1.2 + .27 * math.sin(a), top), 1, .06, c) for a, c in ((-2.9, CEL), (-.2, (.3, .4, .7)), (1.6, IRONG))]; pot((1.33, 1.16, top), 'lid', .09, .13, IRONG, (.55, .26, .12), n=11); [enza((x, y, B + .004), .25) for x, y in ((.58, 1.2), (2.12, 1.2), (1.35, 1.95))]
    sit(1, .58, 1.2, B, 90, 'meal'); sit(2, 2.12, 1.2, B, -90, 'meal'); sit(3, 1.35, 1.95, B, 0, 'meal'); sit(4, .5, .55, B, 90, 'tea'); sit(5, 2.2, .5, B, -90, 'tea'); anchor('anchor_play_1', (-.05, 2.35, B), 90, use='floor')
    # drying planks under the joists
    for x in (-3.2, -1.9): rope([(x, -2.45, 2.62), (x, -2.45, 3.3)]); rope([(x, -2.0, 2.62), (x, -2.0, 3.3)]); rod((x, -2.5, 2.61), (x, -1.95, 2.61), .02, WL, n=6, tint=HONEY)
    for j, y in enumerate((-2.4, -2.08)): bx(-3.5, -1.6, y - .09, y + .09, 2.63, 2.655, WL, HONEY); [pot((-3.36 + .22 * i, y, 2.655), ('bowl', 'cup')[j], (.075, .05)[j], .075, RAW, (.72, .5, .38), n=7) for i in range(j, 8 - j)]
    hang_lamp((1.75, -.3, 3.3), 'hachiken', 1, .95, drop=.55); lamp((-3.45, 2.94, B), 'round', 2, .7, h=.55)
    with on('R', -1.0, 0, .05): bx(-.3, .3, -.02, 0, 1.75, 1.8, WL, OAK); [rod((x, -.03, 1.45 + .03 * (i % 2)), (x, -.03, 1.76), .008, WL, n=4, tint=HONEY) for i, x in enumerate(np.linspace(-.25, .25, 6))]
    # upstairs: three beds in a row, the family table of mended bowls
    for i, (x, t, st_) in enumerate(((-3.3, (.95, 1., 1.3), 'made'), (-2.2, (2., 1.2, .8), 'made'), (-1.15, (1.5, 1.7, 1.3), 'open'))): bed((x, 1.82, U), 0, 'fabric_indigo', np.multiply(t, 1.25), l=1.8 if i < 2 else 1.5, style=st_, seed=i)
    beds([(-3.3, 1.82, 0), (-2.2, 1.82, 0), (-1.15, 1.82, 0)], U + .1); chest((2.0, 2.88, U), 0, 1.3, .4, .5, 2, 3, (.6, .4, .28)); pot((1.55, 2.68, U + .5), 'vase', .09, .26, GREY, BLUEW, COBALT, 12); [clay_beast((1.95 + .19 * i, 2.66, U + .5), i) for i in range(4)]
    top = table((1.7, .9, U), 0, .8, .55, .3, 'cloud', tint=(.22, .1, .08))
    for i, (x, y, t) in enumerate(((1.45, .95, (.1, .09, .1)), (1.72, .82, CEL), (1.95, 1.0, (.6, .2, .12)))): pot((x, y, top), 'bowl', .075, .065, t, t, None, 12); stroke_ring((x, y, top), .075, .065)
    pot((1.6, .72, top), 'cup', .022, .04, GOLD); enza((1.7, .28, U + .004), .24); lamp((2.35, .5, U), 'candle', 3, .8, h=.55, r=.1); lamp((-3.6, -.1, U), 'andon', tint=(1, .8, .55)); hang_lamp((.2, .35, 6.4), 'hachiken', 4, .95, 8, 0.32, 0.22, (1, .85, .6))
    with on('L', .3, 0, .05): big_dish(-.1, 4.95, .28, -.03, 'flower', (.75, .85, .72), (.2, .32, .24)); big_dish(.62, 4.86, .2, -.03, 'wave')
    with on('R', -1.22, 5.35, .05): robe_flat((.16, .22, .36), None, (.5, .42, .3), motif='stripe', L=1.12, W=1.2, wood=OAK)      # Chiyo's work coat
    with on('B', 2.55, 0, .05): plane(PLAIN, -.17, .17, 4.62, 5.6, -.012, seg=.5, tint=(.4, .34, .26), ao=.4); plane(PLAIN, -.13, .13, 4.74, 5.48, -.015, seg=.5, tint=(1., .95, .82), ao=.4); disc(0, 5.18, .1, -.018, PLAIN, (.34, .5, .54), 14, .13); stroke([(-.05, 5.3), (0, 5.2), (-.02, 5.12), (.05, 5.06)], .012, -.02, GO, 1.4); scribble(0, 4.8, 4.98, -.018, .03, 5); [rod((-.2, -.02, z), (.2, -.02, z), .012, WL, n=6, tint=NUT) for z in (4.62, 5.6)]
    pot((1.95, -1.76, U), 'jar', .17, .36, IRONG, TEN, None, 12); pot((2.34, -1.72, U), 'urn', .14, .27, GREY, BLUEW, COBALT, 12); pot((2.66, -1.78, U), 'jar', .11, .22, RAW, CEL, None, 12); cbox(1.8, 2.77, -1.94, -1.6, U, U + .3)
    crate((-3.55, -1.5, U), 90, .6, .4, .3); crate((-3.5, -1.5, U + .3), 84, .45, .35, .22, fill=(1, .8, .5)); flat(ST, .9, 2.5, .1, 1.5, U + .006, tint=(1.15, .95, .7)); shelf_low((-3.94, -.95), 0)
    tidy(); b_walls(PLAIN, (.8, .66, .54)); panel('B', .56, 3.9, B, 1.22, WL, (.42, .3, .22)); up_walls(PLAIN, (.98, .9, .78)); panel('L', -1.9, 2.9, U, U + .72, WL, (.5, .36, .26), .3)


def plane_x(x, y0, y1, z0, z1, mat, tint):
    """vertical sheet facing +x"""
    add(mat, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], [(0, 1, 2), (0, 2, 3)], [[(y0, z0), (y1, z0), (y1, z1)], [(y0, z0), (y1, z1), (y0, z1)]], sm=0, tint=tint)


def clay_beast(o, k=0):
    """toy of baked clay: an ox, a dove, a dog ... all egg-shaped"""
    t = ((.75, .16, .1), WHITE, (.95, .7, .4), (.25, .3, .38))[k % 4]
    with at(o, -20 + 25 * k): lathe(PLAIN, [(.03, 0), (.045, .02), (.04, .06), (.02, .075), (.001, .078)], n=8, sm=80, tint=t); lathe(PLAIN, [(.001, -.028), (.026, -.01), (.026, .01), (.001, .028)], (0, -.035, .08), n=7, sm=80, tint=t); [lathe(PLAIN, [(.008, 0), (.001, .025)], (q * .015, -.03, .1), n=4, tint=np.multiply(t, .6)) for q in (-1, 1)]; disc(0, .035, .012, -.047, PLAIN, GOLD, 6)


def stroke_ring(o, r, h):
    """gold seams of a mended bowl"""
    for a0 in (-2.2, -1.2, .4): P = np.array([(r * k * math.cos(a0 + j), r * k * math.sin(a0 + j), h * z) for k, z, j in ((.86, .42, .0), (.96, .75, .2), (1.03, 1., .08))]) + A(*o); d = unit(np.gradient(P, axis=0)); n = unit((P - A(*o)) * A(1, 1, 0)); w = np.cross(n, d) * .0035; grid(GO, np.stack([P + w, P - w], 1), sm=80, tint=1.6, ao=0)


def shelf_low(p, k):
    x, y = p; bx(x + .05, x + .35, y - .02, y + .8, U + .3, U + .33, WL, OAK, ch=.006); [bx(x + .07, x + .33, q, q + .03, U, U + .3, WL, NUT) for q in (y, y + .75)]; [bowls((x + .2, y + .15 + .22 * i, U + .33), 2 + i % 3, .07, (CEL, BLUEW, IRONG)[i % 3]) for i in range(3)]


# ================================================================================================ machiya_b_2: Bunta, noodles
def noodles(x0, x1, y, z1, L, seed=0):
    """curtain of fresh noodles over a pole"""
    rod((x0 - .1, y, z1), (x1 + .1, y, z1), .014, WL, n=5, tint=HONEY); n = round((x1 - x0) / .018) // 2 * 2; g = rnd('nood', seed, x0); X = np.linspace(x0, x1, n + 1); dp = np.where(np.arange(n + 1) % 2, .012, -.004); e = L * (.95 + .08 * np.repeat(g.random(n // 2 + 1), 2)[:n + 1])
    for s in (1, -1): P = np.array([[(x + .006 * math.sin(3 * k + i), y + s * (.016 + d) * (1 if k else .3), z1 + .012 - q * k) for i, (x, d, q) in enumerate(zip(X, dp, e))] for k in (0, .06, 1)]); grid(PLAIN, P[::-1], sm=0, tint=np.where(np.arange(n + 1) % 2, 1.25, .8)[None, :, None] * A(1, .93, .74) * np.ones((3, 1, 1)), ao=.4, flip=s < 0)


def ramen(o, r=.085, tint=(.13, .19, .42)): pot(o, 'bowl', r, r * .85, tint, tint, WHITE, 11); lathe(PLAIN, [(r * .92, r * .72), (.001, r * .76)], o, n=9, tint=(.8, .52, .25)); [disc3((o[0] + a * r, o[1] + b * r, o[2] + r * .78), r * c, t) for a, b, c, t in ((-.3, .2, .3, WHITE), (.35, .25, .22, (.35, .55, .2)), (.1, -.35, .26, (.9, .45, .35)))]; [rod((o[0] - r * 1.1, o[1] - r * .5 + .012 * k, o[2] + r * .9), (o[0] + r * 1.2, o[1] - r * .2 + .012 * k, o[2] + r * .92), .003, WL, n=3, tint=(.7, .15, .1)) for k in (0, 1)]
def disc3(c, r, tint, n=7): t = np.arange(n) / n * 6.283; add(PLAIN, np.r_[[c], np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full(n, c[2] - .004)], 1)], [(0, i + 1, (i + 1) % n + 1) for i in range(n)], sm=0, tint=tint, ao=.3)


def in_b2():
    plan(3.94, -2.94, 3.14)
    # range along the street wall, cook between the range and the counter
    stove((2.25, -2.3, E), 180, 2.7, .74, .66, (-.85, 0, .85), (.7, .32, .22), (.3, .17, .13)); [cauldron((x, -2.3, E + .66), r, True, c) for x, r, c in ((1.4, .24, (.8, .6, .35)), (2.25, .29, (.62, .36, .16)), (3.1, .24, (1., .92, .75)))]
    [anchor(f'anchor_steam_{i + 1}' if i else 'anchor_steam', (x, -2.3, E + .95)) for i, x in enumerate((1.4, 2.25, 3.1))]; anchor('anchor_fire', (2.25, -1.75, E + .2)); anchor('anchor_cook_1', (2.25, -1.52, E), 0, use='stove'); anchor('anchor_cook_2', (3.25, -1.52, E), 0, use='hearth')
    for i in range(4): x = 1.85 + .19 * i; rod((x, -2.66, 1.62), (x, -2.64, 2.06), .009, WL, n=4, tint=HONEY); lathe('tatami', [(.02, 0), (.055, .06), (.065, .15), (.055, .15), (.012, .02)], (x, -2.66, 1.46), n=8, sm=40, tint=(.95, .75, .48))     # strainers on their hooks
    rod((1.7, -2.62, 2.07), (2.6, -2.62, 2.07), .014, WL, n=5, tint=NUT); rod((2.5, -2.2, E + .75), (2.75, -2.05, E + 1.3), .011, WL, n=5, tint=HONEY)
    # counter with stools of sacks, chopping board with leeks
    bx(.55, 3.88, -.98, -.5, 1.0, 1.06, WL, (.75, .5, .33), ch=.014); bx(.6, 3.84, -.92, -.86, E, 1.0, WL, NUT); cbox(.55, 3.88, -.98, -.5, E, 1.06)
    for i in range(11): x = .62 + .295 * i; bx(x, x + .28, -.62, -.6, B, 1.0, WL, (.6, .1, .07) if i % 2 else (.5, .09, .06), sides='trbl')
    bx(.72, 1.22, -.94, -.68, 1.06, 1.095, WL, HONEY, ch=.006); [rod((.78 + .03 * i, -.8 + .02 * (i % 3), 1.11), (1.05 + .02 * i, -.82 + .03 * (i % 3), 1.11), .012, PLAIN, n=5, tint=(1.1, 1.15, .95) if i % 2 else (.4, .62, .25)) for i in range(4)]; [disc3((1.12 + .025 * (i % 3), -.86 + .035 * (i // 3), 1.105), .012, (.5, .75, .35), 6) for i in range(9)]; bx(1.0, 1.2, -.72, -.66, 1.096, 1.1, IR, 1.6); anchor('anchor_work_2', (.98, -1.42, E), 180, use='counter')
    bowls((1.45, -.78, 1.06), 6, .085, (.13, .19, .42)); bowls((1.66, -.8, 1.06), 5, .085, (.55, .1, .07)); bowls((1.56, -.62, 1.06), 4, .08, (.13, .19, .42)); ramen((2.2, -.68, 1.06)); ramen((2.75, -.7, 1.06), .085, (.55, .1, .07)); pot((3.05, -.62, 1.06), 'bottle', .04, .16, TEN); pot((3.17, -.6, 1.06), 'cup', .04, .1, (.55, .1, .07)); [rod((3.17 + .012 * i, -.6 + .008 * (i % 3), 1.09), (3.165 + .022 * (i - 2), -.59 + .012 * (i % 3), 1.29), .003, WL, n=3, tint=HONEY) for i in range(6)]; pot((3.55, -.76, 1.06), 'jar', .12, .22, IRONG, TEN)
    # menu: painted slats from the beam
    rod((.45, -.62, 3.0), (3.75, -.62, 3.0), .014, WL, n=5, tint=NUT); g = rnd('menu')
    for i in range(12):
        x = .6 + .275 * i; h = .5 + .06 * (i % 3); off = i == 7; bx(x - .055, x + .055, -.635, -.615, 2.93 - h, 2.93, WL, (.62, .1, .07) if i in (2, 9) else HONEY, ch=.004); [rope([(x + q * .03, -.625, 2.93), (x + q * .03, -.62, 3.0)], .003, n=3) for q in (-1, 1)]
        for s, rz in ((-1, 0), (1, 180)):
            with at((x, -.625, 0), rz): (scribble(0, 2.95 - h, 2.9, -.012, .032, i, WHITE if i in (2, 9) else INK) if i % 4 else (glyph('so', 0, 2.8, -.012, .042, .24), glyph('ba', 0, 2.68, -.012, .042, .24)))
    # dough table and noodle curtains
    table((-3.5, -1.95, E), 90, 1.5, .62, .72, 'trestle', tint=(.8, .62, .44)); zt = E + .72; [lathe(PLAIN, [(.12, 0), (.13, .03), (.09, .075), (.001, .085)], (-3.45, y, zt), n=10, sm=75, tint=(1.15, 1.05, .85)) for y in (-2.5, -2.22)]; bx(-3.7, -3.3, -1.95, -1.5, zt, zt + .006, PLAIN, (1.15, 1.04, .82)); rod((-3.28, -2.0, zt + .03), (-3.3, -1.3, zt + .03), .022, WL, n=8, tint=HONEY); [bx(-3.62 + .05 * i, -3.6 + .05 * i, -1.88, -1.6, zt + .006, zt + .02, PLAIN, (1.2, 1.1, .85)) for i in range(5)]; bx(-3.6, -3.3, -1.42, -1.36, zt, zt + .14, IR, 1.5); anchor('anchor_work_1', (-2.82, -1.95, E), -90, use='board')
    [noodles(-3.7, -2.35, y, 3.12, .86, i) for i, y in enumerate((-2.72, -2.5))]; [rope([(x, y, 3.12), (x, y, 3.33)], .006) for x in (-3.75, -2.3) for y in (-2.72, -2.5)]; [sack((x, y, E), .2, .44, PLAIN, (1.05, .98, .85), mark=m) for x, y, m in ((-2.55, -2.62, None), (-2.1, -2.7, 'ba'))]
    # washing corner
    pail((-3.3, -.2, B), .32, .3, water=(.4, .52, .55), n=16); [ramen_wash((-3.3 + .12 * math.cos(a), -.2 + .12 * math.sin(a), B + .19)) for a in (0, 2.1, 4.2)]; bowls((-3.7, .28, B), 6, .085, (.13, .19, .42)); bowls((-3.55, .45, B), 7, .085, (.55, .1, .07)); anchor('anchor_work_3', (-2.65, -.2, B), -90, use='floor')
    # long red table on the boards, straw cushions; a second small one under the poems
    top = table((1.55, 1.05, B), 0, 1.95, .58, .32, 'legs', WR, (.62, .5, .5)); [ramen((x, y, top)) for x, y in ((.85, .95), (1.5, 1.18), (2.1, .92))]; pot((1.2, 1.1, top), 'bottle', .035, .14, TEN); pot((1.85, 1.15, top), 'cup', .035, .075, WHITE)
    [enza((x, y, B + .004),   .24, (.84, .74, .64)) for x, y in ((.95, .4), (1.95, .4), (.95, 1.72), (1.95, 1.72))]; [sit(i + 1, x, y, B, rz, 'meal') for i, (x, y, rz) in enumerate(((.95, .4, 180), (1.95, .4, 180), (.95, 1.72, 0), (1.95, 1.72, 0)))]
    top = table((-3.25, 1.75, B), 90, .8, .6, .3, 'slab', WR, (.5, .4, .4)); ramen((-3.2, 1.6, top)); pot((-3.35, 1.95, top), 'cup', .035, .075, WHITE); cushion((-3.3, 1.05, B), 0, .5, 'fabric_red', .9); cushion((-3.3, 2.45, B), 4, .5, 'fabric_red', .9); sit(5, -3.3, 1.05, B, 180, 'guest'); sit(6, -3.3, 2.45, B, 0, 'guest')
    anchor('anchor_work_4', (.1, -.25, B), 90, use='tray'); anchor('anchor_work_5', (-.1, 1.9, B), 90, use='tray'); anchor('anchor_pet_1', (3.35, -.2, B), -90, use='cat')
    with on('L', 1.75, 0, .045):      # the monk's poems and the great bowl sign
        [(plane('shoji', x - .09, x + .09, z, z + .62, -.004 - .002 * i, seg=9, tint=(1., .96, .85)), scribble(x - .03, z + .06, z + .56, -.008 - .002 * i, .026, i), scribble(x + .045, z + .2, z + .56, -.008 - .002 * i, .02, i + 9)) for i, (x, z) in enumerate(((-.62, 1.42), (-.36, 1.5), (.36, 1.46), (.64, 1.38), (.9, 1.52)))]; big_dish(0, 1.9, .3, -.03, 'wave', (.55, .1, .07), (1.15, 1., .8))
    fish((3.86, -1.3, 2.1), 90, .5, (.35, .2, .12), (.8, .55, .35), WL); [hang_lamp((x, .35, 3.33), 'ball', i + 1, .75, 6.5, .42, .19, (1, .62, .4)) for i, x in enumerate((.55, 2.45))]; hang_lamp((-3.1, .3, 3.33), 'ball', 3, .7, 6, .42, .17, (1, .62, .4))
    # upstairs: flour store and a bedroom behind it
    [bale((x, y, U + z), rz, .2, .66) for x, y, z, rz in ((-3.4, -1.55, 0, 3), (-3.4, -1.12, 0, -2), (-3.42, -1.33, .36, 1), (-2.68, -1.6, 0, 88))]; [sack((x, y, U), .21, .46, PLAIN, (1.05, .98, .85), mark=m) for x, y, m in ((.45, 2.62, None), (.9, 2.6, 'so'), (1.32, 2.66, None))]; sack((1.75, 2.6, U), .2, .4, PLAIN, (1., .92, .8), open_=(1.2, 1.12, .95))
    bed((-2.9, 1.0, U), 90, 'fabric_indigo', (2.2, .75, .5), seed=3); bed((-2.9, 2.2, U), 90, 'fabric_indigo', (1.6, 1.7, 1.7), seed=4, style='slept'); bed((2.45, 1.15, U), 0, 'fabric_indigo', (.9, 1.9, 1.35), w=.85, l=1.75, seed=5, style='open'); beds([(-2.9, 1.0, 90), (-2.9, 2.2, 90), (2.45, 1.15, 0)], U + .1)
    screen((-1.55, 1.6, U), 90, 2.3, 1.25); nz = 5.55; top = table((.2, 1.25, U), 0, .85, .55, .3, 'slab', tint=NUT); pot((.05, 1.2, top), 'lid', .08, .12, TEN); [pot((.3 + .1 * i, 1.3 - .1 * i, top), 'cup', .036, .065, (.55, .1, .07)) for i in range(2)]; cushion((.2, .65, U), 3, .52, 'fabric_red', .85); cushion((.25, 1.85, U), -3, .52, 'fabric_red', .85)
    lamp((-.45, 2.6, U), 'andon', 4, .8, tint=(1, .72, .45)); lamp((2.6, 2.5, U), 'dish', h=.42); hang_lamp((.2, .35, 6.4), 'ball', 5, .95, 8, 0.3, 0.18, (1, .66, .42))
    with on('L', 1.6, 0, .045): [(plane('shoji', x - .1, x + .1, 4.75, 5.4, -.004, seg=9, tint=(1., .96, .85)), scribble(x, 4.8, 5.34, -.008, .032, 30 + i)) for i, x in enumerate((-.3, 0, .3))]
    tidy(); b_walls(PLAIN, (.62, .36, .25)); panel('L', -.62, 3.1, B, 1.3, WL, (.3, .16, .11), .2); panel('B', .56, 3.9, B, 1.22, WL, (.3, .16, .11), .2); panel('F', .75, 3.9, E, .9, WL, (.3, .16, .11), .2); up_walls(PLAIN, (.86, .74, .6))


def ramen_wash(o): pot(o, 'bowl', .08, .07, (.13, .19, .42), n=8)
def screen(o, rz, w, h, paper=(1., .95, .84), wood=NUT, art=None):
    """standing single screen (tsuitate)"""
    with at(o, rz):
        a = w / 2; [bx(q * a - .025, q * a + .025, -.025, .025, 0, h, WL, wood, ch=.006) for q in (-1, 1)]; [bx(q * a - .03, q * a + .03, -.2, .2, 0, .05, WL, wood, ch=.008) for q in (-1, 1)]; [bx(-a, a, -.02, .02, z, z + .05, WL, wood) for z in (.1, h * .36, h - .05)]
        for bk in (False, True): plane('shoji', -a + .02, a - .02, h * .4, h - .05, .004 if bk else -.004, back=bk, seg=1, tint=paper, ao=.5); plane(WL, -a + .02, a - .02, .15, h * .37, .004 if bk else -.004, back=bk, seg=2, tint=np.multiply(wood, 1.4))
        for i in range(1, round(w / .3)): x = -a + i * w / round(w / .3); bx(x - .008, x + .008, -.012, .012, h * .4, h - .05, WL, wood, caps=(0, 0))
        cbox(-a, a, -.04, .04, 0, h)


# ================================================================================================ machiya_b_3: Shino, herbalist
def drawer_wall(side, s0, s1, z0, nc, nr, dz=.185, tint=(.5, .3, .19), depth=.42, open_at=(6, 3)):
    """a wall of small drawers with paper labels and brass rings"""
    with on(side, (s0 + s1) / 2, 0, .045):
        a = (s1 - s0) / 2; H = nr * dz; bx(-a, a, -depth + .03, 0, z0, z0 + .16, WL, np.multiply(tint, .6), ch=.01); bx(-a - .02, a + .02, -depth - .02, 0, z0 + .16 + H, z0 + .21 + H, WL, np.multiply(tint, .8), ch=.012); w = 2 * a / nc; plane(WL, -a, a, z0 + .16, z0 + .16 + H, -depth + .012, seg=9, tint=np.multiply(tint, .22)); [bx(q * a - .02, q * a + .02, -depth - .005, 0, z0, z0 + .17 + H, WL, np.multiply(tint, .7)) for q in (-1, 1)]; g = rnd('dr')
        for j in range(nr):
            for i in range(nc):
                x, z = -a + (i + .5) * w, z0 + .16 + (j + .5) * dz; o = .17 if (i, j) == open_at else .05 if g.random() < .05 else 0; y = -depth - o; t = np.multiply(tint, .85 + .4 * g.random()); u, v = w / 2 - .008, dz / 2 - .008; bx(x - u, x + u, y, -depth + .015, z - v, z + v, WL, t, sides='trbl')
                if o > .1: flat(PLAIN, x - u + .015, x + u - .015, y + .015, -depth, z + v + .002, seg=9, tint=(.45, .6, .3))
                plane(PLAIN, x - .045, x + .045, z + .005, z + .055, y - .002, seg=9, tint=(1.1, 1., .78), ao=.3); (i + j) % 2 or stroke([(x - .03, z + .038), (x + .03, z + .036)], .008, y - .004); stroke([(x - .025 + .01 * (i % 3), z + .022), (x + .028, z + .02)], .008, y - .004)
                lathe_y(x, z - .035, y, .013)
        cbox(-a, a, -depth, 0, z0, z0 + .2 + H)


def lathe_y(x, z, y, r, mat=GO, tint=1.2):
    """round knob on a front, four faces"""
    V = [(x - r, y, z), (x, y, z - r), (x + r, y, z), (x, y, z + r), (x, y - r * 1.3, z)]; add(mat, V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], sm=80, tint=tint, ao=0)


def birdcage(p, r=.17, h=.34, bird=True):
    x, y, z = p; rope([(x, y, z + h + .06), (x, y, z + h + .5)], .005)
    with at((x, y, z)):
        for zz in (0, h * .55, h * .82): lathe(WL, [(r * (1 if zz < h * .7 else .82) , zz - .008), (r * (1 if zz < h * .7 else .82) + .008, zz), (r * (1 if zz < h * .7 else .82), zz + .008)], n=14, tint=HONEY)
        lathe(WL, [(r, 0), (.001, .002)], n=14, tint=OAK); lathe(WL, [(.001, -.012), (r, -.01)], n=14, tint=OAK)
        for i in range(14): a = i / 14 * 6.283; c, s = math.cos(a), math.sin(a); sweep(WL, [(r * c, r * s, 0), (r * c, r * s, h * .55), (r * .82 * c, r * .82 * s, h * .82), (.01 * c, .01 * s, h)], ring(.0035, 3), caps=False, tint=HONEY)
        lathe(WL, [(.015, h - .01), (.02, h + .02), (.005, h + .06)], n=6, tint=NUT); rod((-r, 0, h * .3), (r, 0, h * .3), .006, WL, n=4, tint=OAK)
        if bird: lathe(PLAIN, [(.001, 0), (.022, .015), (.028, .04), (.018, .07), (.02, .085), (.001, .1)], (.02, 0, h * .3 + .003), n=8, sm=80, tint=np.array([(.9, .85, .3), (.95, .9, .35), (.85, .85, .3), (.6, .65, .2), (.15, .16, .1), (.12, .13, .1)])); beam((.03, .02, h * .3 + .03), (.03, .075, h * .3 - .01), .018, .006, PLAIN, ch=0, tint=(.3, .32, .12), segs=1); lathe(PLAIN, [(.005, 0), (.001, .014)], (.02, -.03, h * .3 + .082), n=4, tint=INK)


def grinder(o, rz=0):
    """yagen: iron boat with a wheel on a handle"""
    with at(o, rz):
        x = np.linspace(-.22, .22, 9); k = np.sqrt(np.clip(1 - (x / .235) ** 2, 0, 1)); f = lambda e, z: np.stack([x, e * .055 * k, .1 - .09 * k ** 2 * (1 - z) + .0 * x], 1); P = np.array([f(-1.4, 1), f(-1.1, .1), f(0, -.1), f(1.1, .1), f(1.4, 1)]); grid(IR, P, sm=70, tint=1.4, flip=True); P2 = np.array([f(-1.2, 1), f(0, .15), f(1.2, 1)]) + A(0, 0, .002); grid(IR, P2, sm=70, tint=1.1); bx(-.15, .15, -.07, .07, 0, .03, WL, NUT)
        with at((.03, 0, .15), rx=90): lathe(IR, [(.001, -.012), (.08, -.009), (.1, 0), (.08, .009), (.001, .012)], n=14, sm=40, tint=1.5)
        rod((.03, -.17, .15), (.03, .17, .15), .013, WL, n=6, tint=HONEY)


def medicine_jar(o, k=0, r=.075, h=.17):
    c = [(1.1, 1.08, 1.), (.32, .44, .3), (.13, .2, .42), (.55, .3, .18)][k % 4]; pot(o, 'jar', r, h, c, c, None, 9); lathe(PLAIN, [(r * .72, h * .93), (r * .74, h * 1.03), (r * .4, h * 1.07), (.001, h * 1.06)], o, n=8, sm=60, tint=[(.8, .16, .1), (1.1, 1., .8), (.5, .62, .35)][k % 3]); plane(PLAIN, o[0] - r * .4, o[0] + r * .4, o[2] + h * .3, o[2] + h * .68, o[1] - r * 1.03, seg=9, tint=(1.1, 1., .8), ao=.3); scribble(o[0], o[2] + h * .32, o[2] + h * .66, o[1] - r * 1.05, .016, k)


def in_b3():
    plan(3.94, -2.94, 3.14)
    drawer_wall('L', -.42, 2.72, B, 11, 10, open_at=(7, 4)); z = B + 2.05
    with on('L', 1.15, 0, .045): [medicine_jar((-1.4 + .235 * i, -.2, z + .01), i, .085, .2 + .03 * (i % 3)) for i in range(12)]
    for q in (0, 1): beam((-2.98, .98 + .46 * q, B), (-3.4, 1.0 + .42 * q, B + 2.1), .04, .06, WL, tint=HONEY, segs=1)      # ladder on the drawers
    for i in range(6): k = (i + .7) / 6.7; x = -2.98 - .42 * k; beam((x, .99, B + 2.1 * k), (x, 1.43, B + 2.1 * k), .06, .028, WL, tint=OAK, segs=1)
    anchor('anchor_work_2', (-2.55, .5, B), -90, use='drawers')
    # work table with scale, mortar on the floor, under the drying herbs
    top = table((1.55, -.18, B), 0, 1.9, .5, .4, 'cloud', tint=(.48, .32, .22)); [medicine_jar((.75 + .17 * i, -.1 + .05 * (i % 2), top), i + 1, .06, .13) for i in range(3)]; balance((1.45, -.16, top)); bx(1.72, 2.02, -.34, -.08, top, top + .008, PLAIN, (1.15, 1.08, .9)); [lathe(PLAIN, [(.03, 0), (.02, .015), (.001, .024)], (1.8 + .13 * (i % 2), -.27 + .12 * (i // 2), top + .008), n=6, sm=80, tint=c) for i, c in enumerate(((.55, .35, .15), (.4, .5, .2), (.75, .2, .12), (.8, .65, .3)))]; pot((2.28, -.2, top), 'bowl', .085, .09, WHITE, inner=(.4, .5, .2)); rod((2.26, -.2, top + .05), (2.4, -.14, top + .17), .013, PLAIN, n=6, tint=WHITE)
    cushion((1.5, .4, B), 0, .54, 'tatami', (.6, .72, .62), .07); sit(3, 1.5, .4, B, 0, 'work'); grinder((.42, .72, B), 90); cushion((.42, 1.3 - .02, B), 0, .5, 'tatami', (.6, .72, .62), .07); anchor('anchor_work_1', (.42, .98, B), 0, use='mortar')
    # patient's bed on green-edged mats, desk by the stairs
    tatami(.9, 2.85, 1.05, 2.12, B + .035); bed((1.75, 1.58, B + .035), 90, 'fabric_indigo', (1.5, 2.1, 1.35), .82, 1.7, seed=1); anchor('anchor_bed_3', (1.75, 1.58, B + .12), 90, use='patient'); anchor('anchor_work_3', (1.75, 2.35, B), 0, use='bed'); pail((.98, .86, B), .15, .13, water=(.5, .62, .62)); lamp((2.86, .55, B), 'andon', 1, .8, h=.62, tint=(1, .93, .7))
    sit(1, -.35, 1.0, B, 90, 'tea'); sit(2, -.35, 1.8, B, 90, 'tea'); [cushion((-.4, y, B), 2, .5, 'fabric_indigo', (1.3, 1.9, 1.), .07) for y in (1.9,)]
    # earth floor right: slow stove with clay kettles, big jars; left: waiting bench, racks of drying trays
    stove((3.05, -2.3, E), 180, 1.35, .62, .5, (-.3, .3), (.52, .58, .46), (.3, .34, .27)); [teapot((x, -2.3, E + .5), .13, c) for x, c in ((2.75, IRONG), (3.35, (.32, .44, .3)))]; anchor('anchor_fire', (2.75, -1.85, E + .2)); anchor('anchor_steam', (2.75, -2.3, E + .8)); anchor('anchor_cook_1', (2.9, -1.55, E), 0, use='hearth'); [pot((x, y, E), 'urn', r, h, (.4, .25, .17), c, n=13) or lathe(WL, [(r * .7, h), (r * .7, h + .03), (.001, h + .035)], (x, y, E), n=12, sm=20, tint=HONEY) for x, y, r, h, c in ((1.0, -2.55, .24, .55, (.3, .2, .14)), (1.52, -2.6, .19, .42, (.35, .42, .32)))]; [cbox(x - r, x + r, y - r, y + r, E, E + .5) for x, y, r in ((1.0, -2.55, .2), (1.52, -2.6, .17))]
    bx(-3.8, -2.2, -2.72, -2.36, E + .36, E + .42, WL, OAK, ch=.012); [bx(x, x + .06, -2.7, -2.38, E, E + .36, WL, NUT) for x in (-3.68, -2.4)]; cbox(-3.8, -2.2, -2.72, -2.36, E, E + .42); cushion((-3.4, -2.54, E + .42), 0, .34, 'fabric_indigo', (1.3, 1.9, 1.), .05); basket_((-2.55, -2.54, E + .42), .13, .12, (.45, .35, .2)); anchor('anchor_sit_6', (-3.0, -2.2, E), 180, use='wait')
    for q in (0, 1): [bx(x, x + .035, -1.98 + .5 * q, -1.945 + .5 * q, E, E + 1.62, WL, HONEY) for x in (-3.86, -3.16)]
    for j in range(5): zz = E + .25 + .3 * j; bx(-3.88, -3.12, -1.96, -1.46, zz, zz + .02, WL, HONEY); bx(-3.88, -3.12, -1.98, -1.955, zz, zz + .05, WL, OAK); flat(PLAIN, -3.84, -3.15, -1.94, -1.48, zz + .024, seg=.2, tint=[(.5, .42, .2), (.35, .5, .22), (.75, .3, .15), (.8, .7, .4), (.4, .35, .5)][j])
    cbox(-3.88, -3.12, -1.98, -1.44, E, E + 1.6)
    g = rnd('herbs'); C_ = [((.45, .6, .3), None), ((.6, .55, .3), (.95, .8, .2)), ((.4, .5, .35), (.6, .35, .7)), ((.7, .55, .32), None), ((.35, .55, .25), (1.1, .5, .3)), ((.5, .62, .45), WHITE)]
    for i in range(15): x = .45 + .215 * (i % 8) + .1 * (i // 8); y = (-.42, .12)[i // 8]; c, f = C_[(i * 5) % 6]; bundle((x, y, 3.2), .36 + .16 * g.random(), .085, c, 7, i, flowers=f)
    [rod((.3, y, 3.2), (2.55, y, 3.2), .016, WL, n=5, tint=HONEY) for y in (-.42, .12)]; [bundle((-3.0 + .28 * i, -1.6, 3.28), .42, .09, *[C_[i][0]], 7, i + 20, flowers=C_[i][1]) for i in range(4)]
    birdcage((2.82, -1.0 + .25, 2.12)); anchor('anchor_pet_1', (2.82, -.75, 2.2), 0, use='songbird')
    with on('R', -1.75, 0, .045): body_chart(0, 2.72)
    hang_lamp((-1.9, -1.9, 3.28), 'box', 2, .75, 6.5, .45, tint=(1, .93, .72)); anchor('anchor_work_4', (-.3, .3, B), 90, use='tray')
    # upstairs: quiet, writing desk under the window, two beds apart, the birth room behind a screen
    tatami(.75, 2.95, .25, 2.85, U + .035); bed((1.33, 1.75, U + .035), 0, 'fabric_indigo', (1.5, 2.1, 1.35), seed=2); bed((2.42, 1.8, U + .035), 0, 'fabric_indigo', (3., 2.2, .8), .85, 1.65, seed=8); beds([(1.33, 1.75, 0), (2.42, 1.8, 0)], U + .13); top = table((1.05, -1.5, U), 0, 1.1, .45, .32, 'cloud', tint=NUT); bx(.75, 1.05, -1.62, -1.4, top, top + .03, PLAIN, (.3, .42, .3)); bx(1.08, 1.36, -1.6, -1.38, top, top + .006, PLAIN, WHITE); pot((1.48, -1.5, top), 'cup', .035, .08, CEL); [rod((1.48, -1.5, top + .03), (1.46 + .03 * i, -1.5 + .02 * i, top + .2), .004, WL, n=4, tint=HONEY) for i in range(3)]; cushion((1.05, -.95, U), 0, .54, 'tatami', (.6, .72, .62), .07); anchor('anchor_work_5', (1.05, -.95, U), 0, use='desk'); lamp((1.85, -1.5, U), 'andon', 3, .85, tint=(1, .93, .7)); sit(4, -3.0, .75, U, 90, 'meal'); sit(5, -1.8, .75, U, -90, 'meal')
    top = table((-2.4, .75, U), 0, .6, .6, .3, 'legs', tint=OAK); teapot((-2.45, .8, top), .08, (.32, .44, .3)); [pot((-2.57 + .3 * i, .57, top), 'cup', .035, .065, CEL) for i in (0, 1)]; [cushion((x, .75, U), 0, .5, 'fabric_indigo', (1.3, 1.9, 1.), .07) for x in (-2.97, -1.83)]
    shelf_books((-2.6, 2.88, U)); 
    with on('L', 1.6, 0, .05): [(plane('shoji', x - .22, x + .22, 4.62, 5.3, -.004, seg=9, tint=(1., .97, .86)), leaf_print(x, 4.95, .24, -.008, k)) for k, x in enumerate((-.62, 0, .62))]
    vase_twig((-3.6, 1.9, U)); lamp((-.6, 2.55, U), 'dish', h=.4); hang_lamp((.2, .35, 6.4), 'box', 4, .95, 8, 0.3, 0.3, (1, .93, .7))
    tidy(); b_walls(PLAIN, (.52, .6, .44)); panel('F', .75, 3.9, E, .9, WL, (.42, .34, .24)); panel('B', .56, 3.9, B, 1.22, WL, (.42, .34, .24)); up_walls(PLAIN, (.8, .84, .66))


def basket_(o, r=.2, h=.2, fill=None, tint=(1., .78, .5)):
    lathe('tatami', [(r * .78, 0), (r * .95, h * .5), (r, h), (r * .9, h), (r * .85, h * .75)], o, n=12, sm=35, tint=np.array([.7, .95, 1.15, .9, .6])[:, None] * np.array(tint)); lathe(PLAIN, [(r * .87, h * .72), (r * .5, h * .95), (.001, h)], o, n=9, sm=60, tint=.2 if fill is None else fill)


def balance(o):
    """small brass scale"""
    with at(o): lathe(WL, [(.09, 0), (.09, .02), (.001, .025)], n=10, sm=20, tint=NUT); rod((0, 0, .02), (0, 0, .3), .008, GO, n=5); beam((-.14, 0, .295), (.14, 0, .305), .01, .012, GO, ch=0, segs=1); [(lathe(GO, [(.001, 0), (.045, .012), (.05, .022), (.001, .012)], (q * .135, 0, .1 + .012 * q), n=9, sm=40, tint=1.2), [rod((q * .135, 0, .298), (q * .135 + .045 * math.cos(a), .045 * math.sin(a), .122 + .012 * q), .0018, GO, n=3, caps=False) for a in (.5, 2.6, 4.7)]) for q in (-1, 1)]


def teapot(o, r=.11, tint=IRONG, handle=True):
    pot(o, 'lid', r, r * 1.35, tint, tint, None, 12)
    with at(o): sweep(PLAIN, [(r * .9, 0, r * .6), (r * 1.3, 0, r * .85), (r * 1.5, 0, r * 1.15)], ring(1, 6), scale=[r * .2, r * .14, r * .1], tint=tint); t = np.linspace(.2, math.pi - .2, 7); handle and sweep(ST, [(r * .8 * math.cos(a), 0, r * 1.1 + r * 1.1 * math.sin(a)) for a in t], ring(r * .07, 5), tint=(.7, .55, .35), caps=False)


def body_chart(x, top, w=.52, h=1.15):
    """the body and its points, painted for the apprentice"""
    a = w / 2; plane('shoji', x - a, x + a, top - h, top, -.006, seg=9, tint=(.98, .92, .76)); rod((x - a - .04, -.02, top - h), (x + a + .04, -.02, top - h), .015, WL, n=6, tint=NUT); rod((x - a, -.01, top), (x + a, -.01, top), .01, WL, n=5, tint=NUT); sk = (.85, .55, .4); y = -.011; cz = top - .2
    disc(x, cz, .055, y, PLAIN, sk, 10, .07); stroke([(x, cz - .06), (x, cz - .2), (x, cz - .36), (x, cz - .43)], [.06, .19, .14, .16], y, PLAIN, sk); [stroke([(x + q * .08, cz - .13), (x + q * .13, cz - .28), (x + q * .16, cz - .46)], [.055, .045, .03], y, PLAIN, sk) for q in (-1, 1)]; [stroke([(x + q * .045, cz - .4), (x + q * .06, cz - .62), (x + q * .065, cz - .86)], [.08, .06, .035], y, PLAIN, sk) for q in (-1, 1)]
    stroke([(x, cz - .08), (x, cz - .4)], .006, y - .003, PLAIN, (.8, .1, .08)); [disc(x + dx, cz + dz, .009, y - .003, PLAIN, (.8, .1, .08), 6) for dx, dz in ((0, .03), (-.06, -.16), (.06, -.16), (0, -.22), (0, -.3), (-.13, -.3), (.13, -.3), (-.055, -.55), (.055, -.55), (-.065, -.78), (.065, -.78))]; [scribble(x + q * .21, cz - .75, cz + .1, y, .022, q) for q in (-1, 1)]


def leaf_print(x, z, s, y, k=0):
    g = [(.2, .36, .16), (.42, .34, .12), (.25, .3, .4)][k]; stroke([(x, z - s), (x + .02, z), (x - .01, z + s)], [.012, .01, .004], y, PLAIN, g)
    for i in range(6): q = -1 if i % 2 else 1; zz = z - s * .5 + i * s * .24; stroke([(x, zz), (x + q * s * .3, zz + s * .16), (x + q * s * .55, zz + s * .3)], [.01, .07 if k != 1 else .035, .004], y - .001, PLAIN, np.multiply(g, .9 + .08 * i))


def shelf_books(o, w=1.3):
    with at(o):
        shelf_frame(-w / 2, w / 2, .3, (.05, .42, .78), 1.1, tint=OAK); g = rnd('books')
        for z in (.05, .42, .78):
            x = -w / 2 + .12
            while x < w / 2 - .2: n = int(g.integers(2, 5)); c = [(.25, .36, .28), (.18, .24, .42), (.5, .16, .12), (.6, .5, .32)]; [bx(x - .01 * (i % 2), x + .19, -.26, -.04, z + .035 * i, z + .035 * i + .031, PLAIN, c[int(g.integers(0, 4))]) for i in range(n)]; x += .27 + .1 * g.random()


def vase_twig(o, tint=CEL, r=.08, h=.26, col=(1.1, .5, .56), k=2):
    pot(o, 'vase', r, h, tint, tint, None, 12)
    with at(o): [twig((0, 0, h * .9), (math.cos(a) * .55, math.sin(a) * .3, 1), .5, i, col) for i, a in enumerate((.4, 2.7, 4.6)[:k])]


def twig(p, d, L, seed, col, r=.007, fl=6):
    g = rnd('tw', seed); d = unit(A(*d)); pts = [A(*p)]
    for i in range(4): d = unit(d + (g.random(3) - .5) * .5); pts.append(pts[-1] + d * L / 4)
    sweep(WD, pts, ring(1, 4), scale=np.linspace(r, r * .4, 5), sm=80, tint=.8, caps=False)
    for i in (1, 2, 3): e = unit(d + (g.random(3) - .5) * 1.8); q = pts[i] + e * L * .3; sweep(WD, [pts[i], (pts[i] + q) / 2 + A(0, 0, .015), q], ring(1, 3), scale=[r * .5, r * .4, r * .2], sm=80, tint=.8, caps=False); [flower(pts[i] + (q - pts[i]) * k + (g.random(3) - .5) * .02, .02, g, col) for k in (.45, .75, 1.)]
    flower(pts[-1], .022, g, col)


# ================================================================================================ machiya_b_4: Echigoya silks
SILKS = [(.62, .12, .2), (.2, .24, .5), (.9, .72, .35), (.35, .5, .42), (.75, .4, .5), (.3, .2, .42), (.95, .88, .76), (.12, .13, .18), (.55, .66, .78), (.8, .35, .16), (.5, .56, .3), (.86, .6, .62)]


def silk_shelf(side, s0, s1, z0, rows, cols, dz=.3, depth=.42, seed=0):
    with on(side, (s0 + s1) / 2, 0, .05):
        a = (s1 - s0) / 2; H = rows * dz; w = 2 * a / cols; g = rnd('silk', seed); lac = (.2, .1, .08); plane(WL, -a, a, z0, z0 + H, -.012, seg=9, tint=(.1, .06, .05)); [bx(-a + i * w - .015, -a + i * w + .015, -depth, 0, z0, z0 + H, WL, lac) for i in range(cols + 1)]; [bx(-a - .02, a + .02, -depth - .01, 0, z0 + j * dz - .015, z0 + j * dz + .015, WL, lac, ch=.004) for j in range(rows + 1)]
        for j in range(rows):
            for i in range(cols):
                x0 = -a + i * w + .02; k = int(g.integers(0, 12)); m = max(2, int(w / .098)); z = z0 + j * dz + .015
                for r_ in range(2 + (g.random() < .5)):
                    for c in range(m - (r_ % 2)): r = .043; e = .03 * g.random(); t = SILKS[(k + r_ * 3 + (c if g.random() < .4 else 0)) % 12]; bx_, by_, bz_ = x0 + r + .005 + c * .092 + (.045 if r_ % 2 else 0), -depth + .02 + e, z + r + r_ * .079; rod((bx_, by_, bz_), (bx_, by_ + .3, bz_), r, PLAIN, n=8, tint=t, caps=False); disc(bx_, bz_, r, by_ + .001, PLAIN, np.multiply(t, .85), 8); disc(bx_, bz_, r * .4, by_ - .002, WL, (1.05, .95, .8), 5)
        cbox(-a, a, -depth, 0, z0, z0 + H)


def abacus(o, rz=0, w=.3):
    with at(o, rz): [bx(-w / 2, w / 2, y - .006, y + .006, 0, .025, WL, NUT) for y in (-.055, .022, .055)]; [bx(q * w / 2 - .006, q * w / 2 + .006, -.06, .06, 0, .025, WL, NUT) for q in (-1, 1)]; [bx(-w / 2 + .02 + .026 * i - .009, -w / 2 + .02 + .026 * i + .009, y, y + .036, .008, .022, WL, HONEY) for i in range(11) for y in (-.05 + .008 * (i % 2),)]


def in_b4():
    plan(3.94, -2.94, 3.14)
    # a raised floor covers the right of the earth floor: the whole right half is one stage of mats
    bx(.72, 3.92, -2.76, -.76, E, B - .02, WL, (.2, .1, .08), ch=.01); cbox(.72, 3.94, -2.76, -.75, E, B); tatami(.76, 3.45, -2.7, -.8, B + .03, 'fabric_red', .8); tatami(.35, 2.95, -.68, 2.1, B + .03, 'fabric_red', .8)
    silk_shelf('R', -2.72, -.72, B + .02, 7, 4, .285, .42, 1)
    with on('F', 1.9 + .55, 0, .2): [bolt((-1.3 + .11 * i, -.12 - .02 * (i % 3), B + .08 + .0 * i), (0, -.36, 0), .046, SILKS[(i * 5) % 12]) for i in range(12)]; [bolt((-1.245 + .11 * i, -.14, B + .16), (0, -.34, 0), .046, SILKS[(i * 7 + 2) % 12]) for i in range(11)]
    # silk unrolled for a customer: three waves of colour over a low stand
    top = table((1.55, -1.45, B + .03), 0, 1.5, .5, .28, 'cloud', tint=(.2, .1, .08))
    for i, (x, t, t2, m) in enumerate(((1.02, (.7, .1, .16), GOLD, 'flower'), (1.52, (.24, .3, .62), WHITE, 'crane'), (2.02, (1.05, .86, .52), (.6, .3, .1), 'line'))):
        s = np.linspace(0, 1, 15); y = -1.62 + 1.95 * s; z = np.where(y < -1.2, top + .012, 0) + np.where(y >= -1.2, B + .04 + (top - B - .03) * np.exp(-((y + 1.2) / .09)) + .022 * np.abs(np.sin(y * 9 + i)), 0); X = np.array([-.17, -.06, .06, .17]); P = np.array([[(x + q + .05 * math.sin(yy * 2 + i), yy, zz + .004 * math.sin(q * 30)) for q in X] for yy, zz in zip(y, z)]); silk(P, t); bolt((x - .19, -1.66, top + .05), (.38, 0, 0), .05, t)
        e = P[:, [0, 3]] * 1.; e[:, 0, 0] = P[:, 0, 0]; e[:, 1, 0] = P[:, 0, 0] + .025; e[..., 2] += .003; silk(e, t2); e = e.copy(); e[:, 0, 0] = P[:, 3, 0] - .025; e[:, 1, 0] = P[:, 3, 0]; silk(e, t2)
        for k in (5, 7, 9, 11, 13): c = P[k].mean(0) + A(.05 * (-1) ** k, 0, .012); [disc3((c[0] + .032 * math.cos(b), c[1] + .032 * math.sin(b), c[2] + .004), .024, t2, 6) for b in np.arange(5) * 1.2566]
    anchor('anchor_work_1', (1.2, -2.15, B + .03), 180, use='counter'); anchor('anchor_work_2', (2.55, -1.45, B + .03), 90, use='counter'); cushion((2.7, -.15, B + .03), 0, .54, 'fabric_kotatsu', 1.2)
    # accounts behind a low lattice, at the foot of the stair chest
    top = table((2.55, .72, B + .03), 90, .95, .45, .3, 'legs', tint=(.36, .16, .11)); abacus((2.55, .5, top), 90); bx(2.42, 2.68, .74, .98, top, top + .035, PLAIN, (.14, .2, .4)); bx(2.44, 2.66, .76, .96, top + .035, top + .04, PLAIN, WHITE); pot((2.65, 1.1, top), 'cup', .03, .06, TEN); [bx(2.4 + .05 * i, 2.44 + .05 * i, 1.08, 1.11, top, top + .012, GO, 1.3) for i in range(3)]; cushion((2.05, .72, B + .03), 0, .54, 'fabric_kotatsu', 1.2); anchor('anchor_work_3', (2.05, .72, B + .03), 90, use='desk')
    for (x0, y0), (x1, y1) in (((1.72, .1), (2.95, .1)),): bx(x0, x1, y0 - .015, y0 + .015, B + .06, B + .1, WL, NUT); bx(x0, x1, y0 - .015, y0 + .015, B + .5, B + .54, WL, NUT); [bx(x0 + (x1 - x0) * i / 12 - .009, x0 + (x1 - x0) * i / 12 + .009, y0 - .009, y0 + .009, B + .03, B + .5, WL, NUT) for i in range(13)]; cbox(x0, x1, y0 - .03, y0 + .03, B, B + .54)
    # the wedding robe on the left wall, the dressed stand, a mirror
    with at((-3.72, 1.55, B + 1.72), 90): robe_flat((.3, .46, .58), (.62, .1, .1), motif='crane'); [bx(q * .8 - .02, q * .8 + .02, -.05, -.01, -1.72, .06, WL, (.12, .05, .04), ch=.006) for q in (-1, 1)]; [bx(q * .8 - .03, q * .8 + .03, -.22, .12, -1.72, -1.67, WL, (.12, .05, .04), ch=.008) for q in (-1, 1)]
    cbox(-3.94, -3.6, .75, 2.35, B, B + 1.8); dressed((-3.2, -.2, B), 70); anchor('anchor_stand_1', (-2.35, .2, B), 0, use='fitting'); anchor('anchor_work_4', (-2.95, .55, B), 60, use='fitting'); anchor('anchor_work_5', (-1.75, -.25, B), -90, use='fitting')
    with at((-3.62, 2.72, B), 60): bx(-.2, .2, -.12, .12, 0, .26, WL, (.36, .1, .08), ch=.01); [bx(q * .15 - .012, q * .15 + .012, -.01, .012, .26, .72, WL, (.36, .1, .08)) for q in (-1, 1)]; disc(0, .56, .17, -.02, GO, 1.1, 18); disc(0, .56, .15, -.024, IR, 5.5, 18); cbox(-.2, .2, -.12, .12, 0, .6)
    # brazier and tea for the customer; hearth corner behind a hanging cloth
    brazier((.75, .55, B + .03), .2, .28); kettle((.75, .55, B + .28), .1); [cushion((x, y, B + .03), rz, .54, 'fabric_kotatsu', 1.2) for x, y, rz in ((.75, 1.25, 4), (1.45, 1.3, -5))]; stove((-3.15, -2.35, E), 180, 1.2, .6, .52, (0,), (.86, .8, .7), (.45, .4, .35)); cauldron((-3.15, -2.35, E + .52), .2, True, (1, .9, .75)); anchor('anchor_fire', (-3.15, -1.95, E + .2)); anchor('anchor_cook_1', (-3.15, -1.6, E), 0, use='hearth'); pail((-2.35, -2.55, E), .18, .3, water=(.4, .52, .55), handle=True)
    [sit(i + 1, x, y, B + .03, rz, 'meal') for i, (x, y, rz) in enumerate(((.75, 1.25, 0), (1.45, 1.3, -45), (.0, .55, 90), (1.45, .5, -90)))]; sit(5, .75, 1.85, B + .03, 0, 'tea')
    [hang_lamp((x, y, 3.33), 'box', i + 1, .85, 7, .5, .3, (1, .86, .62), (.2, .08, .06)) for i, (x, y) in enumerate(((1.55, -.35), (-1.9, .9)))]; lamp((2.72, 1.72, B + .03), 'bonbori', 3, .7, h=.8, r=.14, wood=(.35, .08, .06)); 
    for i, x in enumerate((-3.2, -2.75, -2.3)): bolt((x - .16, -1.55, 3.12), (.32, 0, 0), .05, SILKS[(3, 9, 5)[i]]); s = np.linspace(0, 1, 6); silk(np.array([[(x + q, -1.6 + .02 * math.sin(k * 6 + q * 9), 3.12 - .95 * k) for q in (-.14, 0, .14)] for k in s[::-1]]), SILKS[(3, 9, 5)[i]], both=True)      # lengths hanging over the hearth corner
    rod((-3.6, -1.55, 3.12), (-1.95, -1.55, 3.12), .018, WL, n=6, tint=NUT)
    # upstairs: gold screen, bridal chest, sewing corner; four beds, the clerk's own behind the paper screen
    tatami(-3.8, -.2, .15, 2.85, U + .035, 'fabric_red', .8); byobu((-1.95, 2.68, U + .035), 0, 6, .56, 1.45, 16); bed((-3.25, 1.35, U + .035), 0, 'fabric_kotatsu', 1.3, seed=1); bed((-2.15, 1.35, U + .035), 0, 'fabric_indigo', (3., 2., 1.8), seed=2); bed((-.95, 1.35, U + .035), 0, 'fabric_indigo', (1.8, 2.3, 2.2), seed=3); bed((2.3, 2.35, U), 90, 'fabric_indigo', (1.2, 1.2, 1.1), .8, 1.7, seed=6, style='slept'); beds([(-3.25, 1.35, 0), (-2.15, 1.35, 0), (-.95, 1.35, 0), (2.3, 2.35, 90)], U + .13); screen((2.1, 1.7, U), 0, 1.5, 1.2)
    top = table((1.2, -1.35, U), 0, 1.2, .5, .28, 'cloud', tint=(.2, .1, .08)); bx(.8, 1.6, -1.52, -1.2, top, top + .03, PLAIN, (.9, .12, .12), ch=.012); [bolt((1.66, -1.5 + .1 * i, top + .035), (.12, 0, 0), .02, SILKS[i * 2]) for i in range(3)]; cushion((1.2, -.75, U), 0, .54, 'fabric_kotatsu', 1.2); anchor('anchor_sit_6', (1.2, -.75, U), 0, use='work'); hang_lamp((.2, .35, 6.4), 'box', 5, .95, 8, .3, .36, (1, .84, .62), (.35, .08, .06)); lamp((2.1, -1.4, U), 'bonbori', 4, .9, h=.75, r=.13, wood=(.35, .08, .06)); lamp((-3.6, -.15, U), 'bonbori', h=.75, r=.13, wood=(.35, .08, .06)); chest((-3.9, -1.05, U), 90, 1.1, .45, .72, 3, 2, (.5, .09, .06), metal=GO, knob=IR); vase_twig((-3.68, -1.25, U + .72), (.13, .2, .42), .07, .22, (1.1, .95, .9)); bx(-3.85, -3.6, -.9, -.6, U + .72, U + .84, WL, INK, ch=.008)
    tidy(); b_walls(PLAIN, (1.0, .84, .58)); panel('L', -.7, 3.1, B, 1.42, WL, (.36, .12, .09), .42); panel('B', .56, 3.9, B, 1.22, WL, (.36, .12, .09), .42); up_walls(PLAIN, (.86, .5, .4)); panel('R', -1.9, -.5, U, 5.2, WL, (.3, .14, .1), .3)


# ================================================================================================ machiya_b_5: O-Nami, fish
def net(f, nu, nv, w=.008, tint=(.42, .36, .27), mat=ST):
    """fishing net of flat cords over the surface f(u, v) -> point"""
    def cord(q): P = np.array([f(u, v) for u, v in q]); d = unit(np.gradient(P, axis=0)); s = np.cross(d, unit(np.cross(d, A(.3, .5, .81)))) * w / 2; V = np.stack([P - s, P + s], 1); grid(mat, V, sm=80, tint=tint, ao=.4); grid(mat, V, sm=80, tint=tint, ao=.4, flip=True)
    for i in range(-nv + 1, nu):
        for sg in (1, -1):
            q = [((i + k) / nu if sg > 0 else 1 - (i + k) / nu, k / nv) for k in range(nv + 1) if 0 <= i + k <= nu]
            if len(q) > 1: cord(q)


def boat(o, rz=0, L=3.2, w=.62, h=.3, tint=(.5, .36, .25)):
    """narrow lake boat hung keel up from the joists"""
    with at(o, rz):
        s = np.linspace(-1, 1, 11); k = np.sqrt(np.clip(1 - np.abs(s) ** 2.6, 0, 1)) * .97 + .03; lift = .1 * np.abs(s) ** 3; ring_ = lambda a, z: np.stack([s * L / 2 * (1 + .03 * (z < .1)), a * w / 2 * k, z * h * (.35 + .65 * k) - lift], 1); P = np.array([ring_(-1, 0), ring_(-.98, .45), ring_(-.55, 1.), ring_(.55, 1.), ring_(.98, .45), ring_(1, 0)]); tn = np.array([.7, 1, 1.05, 1.05, 1, .7])[:, None, None] * np.ones((6, 11, 1)) * np.array(tint); grid(WL, P, sm=30, tint=tn, flip=False); I = np.array([ring_(-.94, 0), ring_(-.5, .9), ring_(.5, .9), ring_(.94, 0)]); grid(WL, I, sm=30, tint=np.multiply(tint, .6), flip=True)
        for a in (-1, 1): beam_path(WL, ring_(a, 0), .04, .035, np.multiply(tint, 1.35))
        [bx(x - .06, x + .06, -w / 2 * .93, w / 2 * .93, .02, .05, WL, np.multiply(tint, 1.3)) for x in (-.75, .1, .85)]


def beam_path(mat, P, w, h, tint): sweep(mat, P, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], sm=20, tint=tint)


def fish_print(x, z, w, h, y, k=0):
    plane('shoji', x - w / 2, x + w / 2, z, z + h, y, seg=9, tint=(1., .97, .88)); g = (.16, .17, .2); s = np.linspace(0, 1, 10); wd = w * .42 * np.array([.05, .5, .85, 1, .95, .8, .55, .28, .3, .75]); q = h * .8; cx = x + .1 * w; stroke(np.stack([cx + .02 * np.sin(s * 5), z + h * .93 - q * s], 1), wd, y - .004, PLAIN, g); [stroke([(cx - wd[i] * .35, z + h * .93 - q * s[i]), (cx + wd[i] * .35, z + h * .92 - q * s[i])], .006, y - .007, PLAIN, (.7, .68, .62)) for i in range(2, 7)]; disc(cx - w * .06, z + h * .83, w * .035, y - .007, PLAIN, WHITE, 7); scribble(x - w * .36, z + .04, z + h * .55, y - .004, w * .07, k); bx(x - w * .42, x - w * .3, y - .006, y - .003, z + .02, z + .06, PLAIN, (.8, .08, .06))


def in_b5():
    plan(3.94, -2.94, 3.14)
    # stall: sloping ice tray towards the lane, O-Nami behind it
    with at((1.15, -1.75, E), -90):
        P = A(0, 0, 0); beam((-.95, -.42, .5), (.95, -.42, .5), .05, .08, WL, tint=OAK, segs=1); [bx(x, x + .06, y, y + .06, 0, z, WL, OAK) for x in (-.93, .87) for y, z in ((-.42, .52), (.32, .84))]
        with at((0, -.02, .69), rx=22): bx(-.98, .98, -.42, .42, -.04, 0, WL, (.6, .5, .42), ch=.01); [bx(-.98, .98, y - .015, y + .015, 0, .07, WL, OAK) for y in (-.42, .42)]; [bx(q * .97 - .015, q * .97 + .015, -.42, .42, 0, .07, WL, OAK) for q in (-1, 1)]; X, Y = np.meshgrid(np.linspace(-.95, .95, 12), np.linspace(-.4, .4, 6)); grid('snow_cap', np.stack([X, Y, .045 + .016 * wob(X * 7, Y * 9, 5)], -1), sm=80, ao=.8, tint=(.5, .58, .68)); FC = [((.1, .17, .25), (.62, .68, .72), .36), ((.62, .07, .05), (.95, .45, .36), .32), ((.2, .2, .12), (.75, .66, .4), .26), ((.07, .14, .24), (.6, .68, .76), .24)]; 
        with at((0, -.02, .69), rx=22):
            for i in range(17): r = i // 6; c = FC[(0, 1, 3)[r]]; fish_flatlay((-.8 + .32 * (i % 6) + .04 * (r % 2), -.27 + .27 * r, .085), 62 + 8 * ((i * 7) % 5 - 2), c)
        cbox(-.98, .98, -.44, .42, 0, .85)
    anchor('anchor_work_1', (2.05, -1.75, E), -90, use='counter')
    table((2.45, -2.6, E), 0, 1.0, .42, .74, 'trestle', tint=(.7, .6, .5)); bx(2.1, 2.72, -2.74, -2.48, E + .74, E + .785, WL, HONEY, ch=.008); fish_flatlay((2.4, -2.6, E + .81), 10, ((.75, .2, .14), (1.15, .75, .6), .42)); bx(2.62, 2.9, -2.5, -2.455, E + .785, E + .79, IR, 2.); anchor('anchor_work_2', (2.4, -2.02, E), 0, use='counter')
    [barrel((x, y, E), .25, .6, c, True, m) for x, y, c, m in ((3.6, -2.55, HONEY, 'sakana'), (3.62, -1.95, OAK, None), (3.58, -1.35, HONEY, None))]; barrel((3.6, -2.25, E + .6), .22, .5, OAK, True, 'sakana'); sack((3.6, -1.62, E + .6), .17, .34, ST, 1.1, open_=(1.2, 1.2, 1.2)); anchor('anchor_work_3', (2.95, -1.6, E), 90, use='barrels')
    # live fish in tubs under the net
    for (x, y, r_), n_ in (((-3.35, -2.35, .42), 3), ((-2.5, -2.55, .3), 2)): pail((x, y, E), r_, .34, water=(.2, .36, .42), n=18); [fish_flatlay((x + r_ * .45 * math.cos(a), y + r_ * .45 * math.sin(a), E + .285), math.degrees(a) + 90, (c, (1.1, .6, .4), .3)) for a, c in zip(np.arange(n_) * 6.283 / n_ + .4, ((.8, .16, .08), (.2, .24, .3), (1.1, .9, .7)))]
    net(lambda u, v: A(-3.86 + .1 * math.sin(u * 9) * v, -2.5 + 3.4 * u, 2.98 - 1.25 * v - .3 * math.sin(math.pi * u) * (1 - v * .4) + .06 * math.sin(u * 14)), 15, 5, .011)
    for i in range(7): u = i / 6; p = A(-3.8, -2.5 + 3.4 * u, 2.98 - .3 * math.sin(math.pi * u) + .06 * math.sin(u * 14)); lathe(WL, [(.001, -.05), (.04, -.03), (.045, 0), (.04, .03), (.001, .05)], p, n=7, sm=60, tint=[(.8, .2, .12), HONEY][i % 2])
    # hearth with a smoking rack above it, four mats round
    with at((1.35, 1.05, B)):
        a = .5; [bx(*q, 0, .1, 'stone_block', .9, ch=.012) for q in ((-a - .12, a + .12, -a - .12, -a), (-a - .12, a + .12, a, a + .12), (-a - .12, -a, -a, a), (a, a + .12, -a, a))]; X, Y = np.meshgrid(np.linspace(-a, a, 8), np.linspace(-a, a, 8)); grid(PLAIN, np.stack([X, Y, .03 + .03 * np.exp(-(X ** 2 + Y ** 2) * 9) + .008 * wob(X * 8, Y * 8, 2)], -1), sm=70, tint=(.56, .54, .51)); embers((0, 0, .075), .17, 12); [rod((math.cos(t) * .3, math.sin(t) * .3, .09), (math.cos(t) * .04, math.sin(t) * .04, .11), .03, WD, n=6, tint=.7) for t in (.4, 2.4, 4.4)]; cbox(-a - .1, a + .1, -a - .1, a + .1, -.1, .11)
        for i in range(4): t = -2.3 + .5 * i; x, y = .33 * math.cos(t), .33 * math.sin(t); rod((x, y, .04), (x * .55, y * .55, .42), .005, WL, n=4, tint=HONEY); fish((x * .72, y * .72, .28), math.degrees(t), .2, (.5, .36, .22), (.95, .75, .45), ry=62)
    anchor('anchor_fire', (1.35, 1.05, B + .12)); pot_on_hook((1.35, 1.05, 3.33), B + .42, .17); anchor('anchor_steam', (1.35, 1.05, B + .7)); anchor('anchor_cook_1', (2.02, .62, B), -50, use='hearth')
    for y in (.55, 1.05 + .5): rod((.45, y, 2.72), (2.3, y, 2.72), .02, WL, n=6, tint=SMOKE); [rope([(x, y, 2.72), (x, y, 3.33)], .008, tint=(.5, .4, .3)) for x in (.5, 2.25)]; [(fish((.62 + .19 * i, y, 2.5), 90, .32 if i % 3 else .4, (.42, .24, .12), (.85, .5, .24), ry=90), rope([(.62 + .19 * i, y, 2.64), (.62 + .19 * i, y, 2.72)], .003, n=3)) for i in range(9)]
    anchor('anchor_work_5', (.55, 1.95, B), 0, use='smoke'); [(cushion((x, y, B), rz, .52, 'fabric_indigo', c, .08)) for x, y, rz, c in ((.38, 1.05, 3, (2.8, 1.1, .75)), (2.32, 1.15, -4, (1.2, 1.5, 1.5)), (1.05, .1, 2, (1.2, 1.5, 1.5)), (1.75, .08, -3, (2.8, 1.1, .75)))]
    [sit(i + 1, x, y, B, rz, 'meal') for i, (x, y, rz) in enumerate(((.38, 1.05, 90), (2.32, 1.15, -90), (1.0, .1, 180), (1.75, .08, 180)))]; sit(5, 1.75, 1.98, B, 0, 'tea'); sit(6, .95, 2.0, B, 0, 'tea')
    # boat under the ceiling, oars, prints; the grandfather's mending corner
    boat((-3.15, 1.35, 2.82), 90); [rope([(x, y, 2.7), (x, y, 3.33)], .012) for x in (-3.42, -2.88) for y in (.3, 2.3)]
    with on('L', 2.1, 0, .05): [(rod((x, -.03, 2.55), (x + .06, -.03, 1.15), .018, WL, n=6, tint=HONEY), bx(x + .02, x + .12, -.04, -.025, B + .1, 1.2, WL, OAK)) for x in (.55, .75)]; [fish_print(x, 1.42, w, .8, -.006, i) for i, (x, w) in enumerate(((-.55, .42), (-.02, .36)))]
    heap((-3.3, .55, B), .42, .2); net(lambda u, v: A(-3.3 + .95 * (u - .5) * (1 + .3 * v), .1 + .9 * v, B + .2 * math.exp(-((u - .5) * 3) ** 2 - ((v - .5) * 2.4) ** 2) + .025), 9, 8, .009); enza((-2.72, .62, B + .004), .24); anchor('anchor_work_4', (-2.72, .62, B), -90, use='net'); basket_((-3.6, 1.35, B), .19, .24, (.8, .2, .12)); crate((-3.5, 1.95, B), 90, .55, .4, .28, fill=(1, 1.02, 1.05)); anchor('anchor_play_1', (-.3, 2.3, B), 0, use='floor'); anchor('anchor_cat', (2.6, 1.85, B), 200, use='cat'); lathe(PLAIN, [(.001, 0), (.05, .03), (.07, .07), (.05, .115), (.001, .14)], (-.05, 2.62, B), n=10, sm=80, tint=(.85, .2, .14))
    hang_lamp((-1.95, -1.6, 3.33), 'basket', 1, .85, 7, .5, .26); hang_lamp((2.6, -1.0 + .1, 3.05), 'basket', 2, .85, 7, .35, .26); lamp((2.8, 2.0 - .2, B), 'candle', 3, .5, h=.5, r=.09)
    # upstairs: hammock-blue room, beds head to head, a carp kite, the lamp in the lake window
    bed((-3.35, .55, U), 0, 'fabric_indigo', (1.1, 1.6, 1.7), l=1.8, seed=1); bed((-1.6, 2.4, U), 90, 'fabric_indigo', (3.6, 1.3, .9), .8, 1.5, seed=2, style='open'); bed((.7, 2.4, U), 90, 'fabric_indigo', (1., 2., 1.8), .85, 1.6, seed=3); beds([(-3.35, .55, 0), (-1.6, 2.4, 90), (.7, 2.4, 90)], U + .1); flat(ST, -2.7, 1.9, .1, 1.7, U + .006, tint=(1.0, .9, .72)); kite((-.4, 1.1, 5.72)); chest((-3.4, 2.88, U), 0, .8, .42, .62, 2, 1, (.36, .44, .46), lid=True)
    lamp((2.95, -1.7, U), 'round', 4, 1., 8, h=.62, tint=(1, .8, .5)); lamp((-2.6, 2.75, U), 'dish', h=.35); hang_lamp((1.3, -.2, 6.4), 'basket', 5, .9, 8, .4, .27); [clay_beast((-.3 + .16 * i, .9 + .1 * (i % 2), U), i) for i in range(3)]; pail((1.6, 1.3, U), .14, .16); 
    with on('L', -1.0, 0, .05): fish_print(0, 4.45, .55, 1.0, -.006, 9)
    [rod((2.6 + .05 * i, 2.9 - .02, U), (2.45 + .12 * i, 2.9, 5.6), .012, WL, n=5, tint=HONEY) for i in range(3)]; basket_((2.45, 2.55, U), .2, .3, (.3, .3, .25))
    tidy(); b_walls(PLAIN, (.6, .7, .76)); panel('F', .75, 3.9, E, .9, WL, (.36, .44, .46), .22, horiz=True); panel('L', -2.94, 3.1, E, 1.36, WL, (.36, .44, .46), .2, horiz=True); panel('B', .56, 3.9, B, 1.22, WL, (.36, .44, .46), .2, horiz=True); up_walls(PLAIN, (.68, .78, .84)); panel('L', -1.9, 2.9, U, U + .7, WL, (.36, .44, .46), .23, horiz=True)


def fish_flatlay(o, rz, c):
    """fish lying on its side on a board"""
    with at(o, rz), at((0, 0, 0), rx=90): fish((0, 0, 0), 0, c[2], c[0], c[1])


def heap(o, r, h, tint=(.4, .35, .27)): X = np.arange(12) / 12 * 6.283; lathe(ST, [(r, 0), (r * .92, h * .5), (r * .55, h * .9), (.001, h)], o, n=12, sm=80, tint=tint)


def kite(o):
    """carp streamer hung from the ceiling"""
    with at(o, 12):
        s = np.linspace(0, 1, 9); r = .17 * np.array([.8, 1, 1.05, 1., .9, .75, .58, .42, .5]); n = 10; a = np.arange(n) / n * 6.283; P = np.array([[(-.8 + 1.7 * q, w * .7 * math.cos(b) + .04 * math.sin(q * 6), w * math.sin(b) - .12 * math.sin(q * 3.1) + .02) for b in a] for q, w in zip(s, r)]); t = np.where(np.sin(a)[None, :, None] < -.35, np.array((1.15, 1.1, 1.)), np.array((.85, .16, .1))) * np.where((np.arange(9) % 2)[:, None, None] == 1, .82, 1.); grid(PLAIN, P, wrap=True, sm=80, tint=t, flip=True); grid(PLAIN, P[::-1], wrap=True, sm=80, tint=.35, flip=True)
        for q in (-1, 1):
            with at((-.62, q * .105, .03), 0 if q < 0 else 180): disc(0, 0, .055, -.012, PLAIN, WHITE, 10); disc(0, 0, .028, -.016, PLAIN, INK, 8)
        add(PLAIN, np.array([(.88, 0, .0), (1.15, .02, .2), (1.02, 0, 0), (1.15, .02, -.2)]), [(0, 2, 1), (0, 3, 2), (1, 2, 0), (2, 3, 0)], sm=0, tint=(.85, .16, .1)); rope([(-.78, 0, .1), (-.78, 0, .55)], .004); rope([(.5, 0, .05), (.5, 0, .5)], .004)


# ================================================================================================ teahouse_a_1: Hisa
def in_tea():
    F = .55; plan(2.75, -2.15, 2.75); T = F + .01
    kotatsu((-1.28, .3, T), 0, 1.05); top = T + .453; pot((-1.5, .12, top), 'cup', .05, .085, (.7, .62, .48), (.62, .7, .56), None, 12); lathe(WL, [(.001, 0), (.065, .004), (.07, .012), (.001, .01)], (-1.5, .12, top - .001), n=12, sm=30, tint=(.45, .12, .08)); lathe(WR, [(.06, 0), (.055, .02), (.11, .05), (.135, .095), (.125, .095), (.09, .05), (.001, .03)], (-1.08, .42, top), n=16, sm=50, tint=(.4, .3, .3)); [orange((-1.08 + dx, .42 + dy, top + dz)) for dx, dy, dz in ((-.055, -.02, .05), (.05, -.045, .05), (.03, .055, .05), (-.035, .06, .05), (0, 0, .105))]
    cushion((-1.28, -.78, T), 6, .58, 'fabric_kotatsu', 1.2, .1); cushion((-.22, .3, T), -8, .58, 'fabric_kotatsu', 1.2, .1); cushion((-1.3, 1.36, T), 2, .58, 'fabric_kotatsu', 1.2, .1); sit(1, -1.28, -.7, T, 180, 'meal'); sit(2, -.42, .3, T, -90, 'meal'); sit(3, -1.3, 1.26, T, 0, 'meal'); anchor('anchor_cat', (-.72, -.42, T), 35, use='cat')
    # alcove: one scroll, one branch
    with at((-1.75, 2.71, 2.62)): scroll_moon(0, 0, .56, 1.55)
    vase_twig((-2.3, 2.42, .7), (.36, .4, .34), .1, .3, (1.15, .32, .34), 3); bx(-1.35, -1.05, 2.3, 2.52, .69, .72, WL, (.14, .06, .05), ch=.008); lathe(IR, [(.03, 0), (.05, .02), (.045, .07), (.06, .085), (.001, .08)], (-1.2, 2.41, .72), n=10, sm=50, tint=2.); rope([(-1.2, 2.41, .8), (-1.195, 2.41, .93)], .002, WL, HONEY, 3)
    # tea: sunken fire with the iron kettle, tools set out on the mat
    with at((1.05, 1.32, T)):
        a = .2; [bx(*q, 0, .035, WL, (.12, .05, .04), ch=.006) for q in ((-a - .05, a + .05, -a - .05, -a), (-a - .05, a + .05, a, a + .05), (-a - .05, -a, -a, a), (a, a + .05, -a, a))]; flat(PLAIN, -a, a, -a, a, .008, seg=.1, tint=(.5, .48, .46)); embers((0, 0, .02), .13, 9); [rod((.15 * math.cos(t), .15 * math.sin(t), .0), (.12 * math.cos(t), .12 * math.sin(t), .1), .008, IR, n=4) for t in (.5, 2.6, 4.7)]; iron_kettle((0, 0, .1), .155); cbox(-a - .05, a + .05, -a - .05, a + .05, 0, .3)
    anchor('anchor_fire', (1.05, 1.32, T + .3)); anchor('anchor_steam', (1.05, 1.32, T + .4)); anchor('anchor_work_1', (1.05, 1.95, T), 0, use='tea'); cushion((1.05, 1.98, T), 0, .54, 'fabric_indigo', (2.4, 1., 1.6), .08); pot((.62, 1.6, T), 'lid', .075, .15, (.4, .5, .55), (.5, .62, .66), None, 14); pot((.72, 1.28, T), 'bowl', .065, .075, (.16, .1, .08), TEN, None, 12); lathe(WL, [(.014, 0), (.014, .045), (.03, .08), (.034, .1), (.001, .07)], (.58, 1.33, T), n=10, sm=40, tint=(1.1, .95, .65)); lathe(WR, [(.034, 0), (.036, .045), (.034, .05), (.001, .052)], (.66, 1.45, T), n=12, sm=30, tint=(.35, .25, .25)); rod((1.12, 1.1, T + .31), (.78, .92, T + .32), .006, WL, n=5, tint=HONEY)
    sit(4, .15, 1.2, T, 90, 'tea'); sit(5, 1.35, .38, T, 180, 'tea'); [cushion(p, r_, .54, 'fabric_indigo', (2.4, 1., 1.6), .08) for p, r_ in (((.1, 1.2, T), 5), ((1.35, .32, T), -3))]; anchor('anchor_cook_1', (1.72, 1.62, T), -115, use='hearth'); anchor('anchor_work_2', (.15, .45, T), 180, use='tray')
    # low cabinet of ref 13 with a berry branch, the floor lamp beside it
    with at((.35, 2.7, T)):
        t = (.55, .3, .18); a = .5; bx(-a, a, -.36, 0, .16, .66, WL, t, ch=.012); bx(-a - .04, a + .04, -.4, .0, .66, .7, WL, np.multiply(t, .8), ch=.012); [bx(q * .245 - .225, q * .245 + .225, -.374, -.36, .2, .62, WL, np.multiply(t, 1.15), ch=.006) for q in (-1, 1)]; [lathe_y(q * .06, .42, -.374, .017) for q in (-1, 1)]; [bx(x, x + .045, y, y + .045, 0, .16, WL, t) for x in (-a + .02, a - .065) for y in (-.34, -.05)]; bx(-a + .02, a - .02, -.33, -.02, .035, .06, WL, t); cbox(-a, a, -.38, 0, 0, .7)
    vase_twig((.18, 2.52, T + .7), (.34, .36, .28), .085, .24, (.95, .1, .08), 3); pot((.62, 2.5, T + .7), 'dish', .08, .04, (.7, .62, .48), (.62, .7, .56)); lamp((-.38, 2.36, T), 'andon', 1, .4, 7.5, .66, .135, (1, .9, .66), (.2, .09, .06))
    # shelf for the tools, the beds behind a half screen, writing desk by the window
    with on('R', 2.05, 0, .045):
        for x0, x1, z in ((-.55, .1, 1.55), (-.1, .55, 1.82)): bx(x0, x1, -.26, 0, z, z + .028, WL, (.5, .3, .19), ch=.006)
        bx(-.02, .02, -.24, -.02, 1.578, 1.82, WL, (.5, .3, .19)); pot((-.4, -.13, 1.578), 'bowl', .07, .08, IRONG, TEN, None, 10); pot((-.2, -.13, 1.578), 'bowl', .065, .075, (.7, .62, .48), (1.1, .98, .8), None, 10); pot((.12, -.13, 1.848), 'lid', .06, .11, CEL, CEL, None, 10); pot((.32, -.13, 1.848), 'bowl', .07, .075, GREY, BLUEW, COBALT, 10); pot((.47, -.13, 1.848), 'cup', .04, .1, HONEY, HONEY)
    bedroll((2.32, 2.42, T), 0, 3, .78, .5, ((1.8, .9, 1.4), (1., .95, .86), (1., 1.1, 1.3))); gold_screen((2.18, 1.62, T))
    top = table((-2.35, -1.02, T), 90, .75, .4, .29, 'cloud', tint=(.2, .09, .06)); bx(-2.45, -2.27, -1.14, -.88, top, top + .02, PLAIN, (.36, .3, .5)); bx(-2.44, -2.28, -1.13, -.89, top + .02, top + .024, PLAIN, WHITE); pot((-2.35, -.75, top), 'cup', .025, .05, TEN); rod((-2.35, -.75, top + .03), (-2.36, -.72, top + .19), .004, WL, n=4, tint=HONEY); anchor('anchor_work_3', (-1.82, -1.05, T), -90, use='desk')
    anchor('anchor_work_4', (1.55, -1.05, T), -90, use='straw'); basket_((2.2, -1.62, F), .2, .22, (1, .8, .45)); [sandal((1.35 + .24 * i, -1.86, F), -3 + 6 * i) for i in (0,)]
    anchor('anchor_bed_1', (-1.75, 1.3, T), 90, use='futon'); anchor('anchor_bed_2', (.1, -.75, T), 90, use='futon'); anchor('anchor_bed_3', (.2, .6, T), 90, use='futon')
    hang_lamp((.55, .1, 3.48), 'box', 2, .95, 7, .42, .3, (1, .9, .7), (.2, .09, .06))
    tidy(); plan(2.75, -2.15, 2.75); DC = (.42, .4, .36); skin('R', .55, 1.24, PLAIN, DC, [(-.5, 1.3, .5, 2.8)]); skin('L', .55, 1.24, PLAIN, DC, s1=2.06); [bx(x - .012, x + .012, a, b, 1.235, 1.262, WL, (.2, .1, .07)) for x, a, b in ((-2.735, -2.15, 2.06), (2.735, -2.15, -.6), (2.735, 1.4, 2.75))]


def orange(o): t = np.linspace(-1, 1, 5) * math.pi / 2; lathe(PLAIN, [(max(.036 * math.cos(a), .001), .031 * math.sin(a) + .031) for a in t], o, n=9, sm=80, tint=(1.3, .5, .08)); disc3((o[0], o[1], o[2] + .066), .009, (.25, .4, .12), 5)
def sandal(o, rz=0):
    with at(o, rz): [(bx(x - .045, x + .045, -.13, .13, .0, .02, ST, (1.1, .9, .6), ch=.006), [beam((x, -.07, .024), (x + q * .04, .03, .034), .014, .008, PLAIN, ch=0, segs=1, tint=(.7, .1, .08)) for q in (-1, 1)]) for x in (-.06, .06)]


def iron_kettle(o, r=.15):
    with at(o):
        lathe(IR, [(.001, -.0), (r * .75, .01), (r, .06), (r * .98, .1), (r * .8, .15), (r * .42, .175), (r * .4, .19), (.001, .19)], n=18, sm=50, tint=1.3); lathe(IR, [(r * .44, .188), (r * .4, .2), (.018, .21), (.024, .235), (.001, .24)], n=12, sm=40, tint=1.8); [lathe(IR, [(r * k, z), (r * k + .008, z + .006), (r * k, z + .012)], n=18, tint=1.7) for k, z in ((.985, .07), (.9, .12))]; t = np.linspace(.25, math.pi - .25, 9); sweep(IR, [(r * .85 * math.cos(a), 0, .13 + r * 1.35 * math.sin(a)) for a in t], ring(.007, 5), tint=1.5, caps=False)


def scroll_moon(x, z, w, h):
    """ink landscape: a pale moon, far hills, two birds"""
    a = w / 2; plane(PLAIN, -a, a, -h, 0, -.012, seg=9, tint=(.28, .3, .42)); plane(PLAIN, -a * .8, a * .8, -h * .86, -h * .14, -.016, seg=9, tint=(1.08, 1., .84)); rod((-a - .04, -.02, -h), (a + .04, -.02, -h), .018, WL, n=8, tint=(.14, .06, .05)); disc(a * .18, -h * .32, a * .3, -.019, PLAIN, (1.3, 1.25, 1.1), 18); q = np.linspace(-a * .78, a * .78, 9)
    for k, (b, am, t) in enumerate(((.58, .05, (.72, .7, .64)), (.68, .06, (.46, .47, .46)), (.77, .04, (.22, .24, .27)))): zz = -h * b + am * h * wob(q * 9, k * 5., 3 + k); grid(PLAIN, np.stack([np.stack([q, np.full(9, -.02 - .002 * k), np.full(9, -h * .855)], 1), np.stack([q, np.full(9, -.02 - .002 * k), zz], 1)]), tint=t, ao=0, sm=80)
    [stroke([(x - .035, z_ + .018), (x, z_), (x + .035, z_ + .02)], [.003, .012, .003], -.03, PLAIN, INK) for x, z_ in ((-.09, -h * .3), (-.03, -h * .36))]; stroke([(-a * .6, -h * .8), (-a * .45, -h * .68), (-a * .5, -h * .58), (-a * .3, -h * .5)], [.02, .015, .012, .004], -.03, PLAIN, INK); [stroke([(-a * .3 + dx - .05, -h * .5 + dz), (-a * .3 + dx, -h * .5 + dz + .012), (-a * .3 + dx + .05, -h * .5 + dz)], [.004, .028, .004], -.031, PLAIN, INK) for dx, dz in ((0, 0), (-.05, -.05), (.03, -.09), (-.07, -.13))]


def gold_screen(o):
    """three low leaves: gold leaf and a pine branch"""
    with at(o):
        x = -.62; W = .42
        for i in range(3):
            f = 14 * (-1) ** i; c, s = math.cos(math.radians(f)), math.sin(math.radians(f)); 
            with at((x, .05 * (i % 2), 0), f): bx(0, W, -.012, .012, .02, 1.12, WL, (.1, .04, .03)); plane(GO, .025, W - .025, .05, 1.09, -.014, seg=.35, tint=.9); plane(PLAIN, .025, W - .025, .05, 1.09, .014, back=True, seg=9, tint=(.5, .36, .28)); stroke([(0.03, .5 + .1 * i), (.2, .58 + .08 * i), (W - .03, .6 + .1 * i)], [.035, .03, .026], -.017, PLAIN, (.12, .08, .06)); [disc(.08 + .13 * k, .68 + .09 * ((k + i) % 3) + .06 * i, .085, -.0185 - .001 * k, PLAIN, ((.1, .22, .16), (.14, .3, .2))[k % 2], 9, .038) for k in range(3)]
            x += W * c
        cbox(-.62, .6, -.05, .1, 0, 1.1)


# ================================================================================================ machiya_c: narrow houses
CE, CB = .18, .48
CF, CK, CR, CL = [(.1, 1.9, .18, 2.38), (-2.16, -.14, .9, 2.5)], [(-1.95, -.15, .48, 2.68)], [(-1.3, -.3, 2.2, 2.95)], [(-1.4, -.35, 2.2, 2.95)]
def c_walls(mat, tint): plan(2.19, -3.59, 3.79); skin('F', CE, 3.42, mat, tint, CF); skin('B', CB, 3.42, mat, tint, CK); skin('L', CE, 3.42, mat, tint, CL); skin('R', CE, 3.42, mat, tint, CR); [bx(-2.19, 2.19, a, b, 3.27, 3.425, WD, .8, sides='trbl') for a, b in ((-3.6, -3.47), (3.67, 3.8))]




def forge(o):
    """raised clay hearth against the wall: charcoal bed, blade in the fire, smoke hood"""
    with at(o):      # local: front to -y, 1.0 wide
        q = lambda z, k: np.c_[superr(.55 * k, .4 * k, 24, 6), np.full(24, z)]; grid(PLAIN, np.array([q(0, 1.04), q(.06, 1.03), q(.42, 1.), q(.5, .97), q(.52, .9), q(.5, .8), q(.44, .72)]), wrap=True, sm=45, tint=np.array([.6, .8, 1, 1.1, 1, .7, .4])[:, None, None] * np.ones((7, 24, 1)) * A(.5, .33, .25)); disc3((0, 0, .45), .5, (.05, .045, .05), 14); embers((0, -.02, .47), .3, 26, seed=1); embers((.0, 0, .5), .16, 12, seed=2); cbox(-.55, .55, -.4, .4, 0, .5)
        bx(-.55, .55, .3, .42, .4, 1.15, PLAIN, (.4, .27, .21), ch=.03); grid('glow_paper', np.array([[(x, .292, z) for x in (-.4, -.15, .15, .4)] for z in (.5, .65, .85)]), sm=0, ao=0, tint=np.array([[.25, .7, .7, .25], [.1, .3, .3, .1], [.0, .02, .02, .0]])[..., None] * A(1, .3, .08))
        h = [(-.62, -.42, 1.75), (.62, -.42, 1.75), (.62, .42, 1.75), (-.62, .42, 1.75)]; t = [(-.2, .05, 2.75), (.2, .05, 2.75), (.2, .4, 2.75), (-.2, .4, 2.75)]; m = [(a[0], a[1], 1.62) for a in h]
        for a, b, tn in ((m, h, .9), (h, t, 1.)): grid(WL, np.array([a, b], float), wrap=True, sm=0, tint=np.multiply(SMOKE, tn))
        grid(WL, np.array([t, h], float), wrap=True, sm=0, tint=(.05, .04, .04)); bx(-.2, .2, .05, .4, 2.75, 3.2, WL, SMOKE)
        with at((.05, -.36, .56), ry=-8), at((0, 0, 0), rz=100): sword((0, 0, 0), 0, .6, hot=True, bare=True); rod((-.5, 0, -.0), (.02, 0, 0), .009, IR, n=5)


def anvil(o):
    with at(o): lathe(WL, [(.2, 0), (.21, .05), (.19, .4), (.18, .41), (.001, .41)], n=12, sm=30, tint=np.array([.5, .7, .8, 1., 1.1])[:, None] * np.array(OAK)); lathe(IR, [(.198, .3), (.2, .32), (.194, .34)], n=12, tint=1.2); bx(-.16, .16, -.085, .085, .41, .55, IR, 1.7, ch=.014); beam((-.08, 0, .562), (.1, .0, .562), .03, .016, 'glow_paper', ch=0, segs=1, tint=(1.1, .4, .1), ao=0); cbox(-.17, .17, -.17, .17, 0, .54)



def tongs(o, L=.5, k=0):
    """pair of iron tongs hanging on a wall, jaws down"""
    with at(o): [sweep(IR, [(q * .02, 0, 0), (q * .024, 0, -L * .55), (-q * .012, -.006 * q, -L * .72), (-q * (.03 + .008 * k), 0, -L * .86), (-q * .004, 0, -L)], ring(.0075, 5), tint=1.5, sm=80) for q in (-1, 1)]; lathe_y(0, -L * .66, -.014, .014)


def sickle(o, a=0.):
    with at(o, 0, 0, a): rod((0, 0, 0), (0, 0, -.36), .013, WL, n=6, tint=HONEY); t = np.linspace(0, 1, 7); stroke(np.stack([-.0 + .3 * np.sin(t * 1.9), .02 - .02 * t - .16 * (1 - np.cos(t * 1.9)) + .06 * t], 1), .045 * (1.05 - t) ** .6, -.012, IR, (1.9, 2., 2.2), .4)


def guard(x, z, k):
    """sword guard on the wall: iron or gilt, pierced"""
    n = 14 if k % 3 else 8; t = np.arange(n + 1) / n * 2 * math.pi; r = .046 * (1 + (.1 * np.cos(4 * t) if k % 3 == 1 else 0 * t)); c = (IR, 1.7) if k % 2 else (GO, 1.1); grid(c[0], np.array([[(x + b * q * math.cos(a), y, z + b * q * math.sin(a)) for a, q in zip(t, r)] for b, y in ((.3, -.014), (.34, -.02), (.92, -.02), (1., -.006))]), sm=30, tint=c[1], flip=True); disc(x, z, .3 * .046, -.008, PLAIN, INK, 8)


def scabbard(x, z, L, c):
    t = np.linspace(0, 1, 7); sweep(PLAIN, np.stack([x + L * t, -.055 + 0 * t, z + .028 * np.sin(np.pi * t)], 1), ring(1, 8) * A(1, .62), scale=.021 - .004 * t, sm=80, tint=c); [lathe_x2(x + L * q, z + .028 * math.sin(math.pi * q), .021, .03) for q in (.02, .3)]; bx(x + .29 * L, x + .33 * L, -.075, -.03, z + .0, z + .05, PLAIN, GOLD, ch=.004)
def lathe_x2(x, z, r, w):
    with at((x, -.055, z), ry=90): lathe(GO, [(.001, -w / 2), (r, -w / 2), (r, w / 2), (.001, w / 2)], n=8, sm=20, tint=1.2)


def in_c1():
    plan(2.19, -3.59, 3.79)
    F, K = CE, CB; g = rnd('forge')
    with at((-1.72, -2.42, F), 90): forge((0, 0, 0))
    anchor('anchor_fire', (-1.6, -2.42, F + .56)); 
    with at((-1.72, -1.28, K), 90): bx(-.5, .5, -.17, .17, .04, .52, WL, (.45, .3, .2), ch=.012); [bx(x - .02, x + .02, -.18, .18, .03, .53, IR, 1.) for x in (-.36, .36)]; rod((.5, 0, .3), (.72, 0, .3), .018, WL, n=6, tint=HONEY); rod((.72, -.13, .3), (.72, .13, .3), .018, WL, n=6, tint=HONEY); bx(-.52, .52, -.19, .19, .52, .55, WL, OAK); cbox(-.5, .5, -.18, .18, 0, .54)
    rod((-1.72, -1.78, K + .12), (-1.72, -2.05, F + .4), .04, PLAIN, n=8, tint=(.45, .3, .22)); anchor('anchor_work_3', (-1.72, -.18, K), 0, use='bellows')
    anvil((-.42, -2.75, F)); anchor('anchor_work_1', (-1.02, -2.8, F), 90, use='anvil'); anchor('anchor_work_2', (.2, -2.75, F), -90, use='anvil2')
    # trough under the window right, charcoal, hammers
    bx(1.66, 2.12, -2.85, -1.95, F, F + .42, 'stone_block', .75, ch=.03); flat(PLAIN, 1.72, 2.06, -2.78, -2.02, F + .424, seg=.3, tint=(.12, .19, .23)); bx(1.72, 2.06, -2.78, -2.77, F + .4, F + .43, 'stone_block', .5); cbox(1.66, 2.12, -2.85, -1.95, F, F + .42); rod((1.78, -2.75, F + .6), (1.95, -2.1, F + .34), .009, IR, n=5, tint=1.5); basket_((-.72, -3.3, F), .2, .25, (.06, .055, .06)); [bale((x, y, F + z), rz, .16, .5, (.75, .7, .65)) for x, y, z, rz in ((-1.85, -3.28, 0, 88), (-1.5, -3.26, 0, 90), (-1.68, -3.26, .3, 91))]
    with on('R', -1.95, 0, .05): [hammer((-.35 + .19 * i, -.06, 1.15 + .06 * (i % 2)), (-.35 + .19 * i, -.06, 1.62 + .05 * (i % 2)), .13 + .03 * (i % 3), .026 + .006 * (i % 2)) for i in range(4)]; bx(-.5, .5, -.05, 0, 1.5, 1.55, WL, SMOKE); [rod((.42 + .012 * q, -.05, 1.02), (.42 - .03 * q, -.05, 1.5), .007, IR, n=4, tint=1.6) for q in (-1, 1)]
    # wall of blades on the right, sword stand, sharpening place
    with on('R', .1, 0, .05):
        plane(PLAIN, -1.0, 1.0, 1.2, 2.12, -.006, seg=.5, tint=(.5, .09, .07)); [bx(*q, WL, (.12, .06, .05), ch=.006) for q in ((-1.03, 1.03, -.03, 0, 1.16, 1.2), (-1.03, 1.03, -.03, 0, 2.12, 2.16), (-1.03, -.99, -.03, 0, 1.16, 2.16), (.99, 1.03, -.03, 0, 1.16, 2.16))]
        peg = lambda x, z: bx(x - .018, x + .018, -.085, -.0, z - .05, z - .018, WL, (.12, .06, .05))
        [peg(x, 1.98) for x in (-.4, .6)]; sword((-.5, -.055, 1.975), 0, 1.42, 3., koshi=.075, hilt=(.1, .1, .14)); bx(-.93, -.76, -.069, -.041, 1.959, 1.991, PLAIN, (.1, .1, .14), ch=.005)      # the long field sword nobody can lift
        for i in range(3): z = 1.31 + .17 * i; [(peg(x, z), peg(x + .84, z)) for x in (-.52, -.14)]; sword((-.64, -.055, z), 0, .6, 3., bare='tang' if i == 1 else False, hilt=[(.5, .09, .07), 0, (.9, .86, .76)][i]); scabbard(.16, z - .002, .7, [(.45, .05, .04), (.06, .06, .08), (.09, .2, .16)][i])
        [guard(-.78 + .195 * i, 1.8, i) for i in range(9)]
    with on('L', -.72, 0, .05): bx(-.52, .52, -.05, 0, 1.98, 2.02, WL, SMOKE); [(tongs((-.42 + .17 * i, -.05, 2.), .42 + .05 * (i * 2 % 3), i % 3)) for i in range(6)]
    with on('L', .72, 0, .05): bx(-.5, .5, -.05, 0, 1.92, 1.96, WL, SMOKE); [sickle((-.42 + .24 * i, -.055, 1.93), 6 * (i % 2)) for i in range(4)]
    bx(1.72, 2.14, -.75, .95, K, K + .36, WL, (.3, .19, .13), ch=.012); bx(1.7, 2.16, -.77, .97, K + .36, K + .39, WL, (.4, .26, .18), ch=.008); [bx(1.708, 1.72, -.73 + .555 * i, -.2 + .555 * i, K + .03, K + .33, WL, (.38, .25, .17)) for i in range(3)]; cbox(1.72, 2.14, -.75, .95, K, K + .38); bx(1.8, 2.05, -.6, .1, K + .39, K + .42, PLAIN, (.9, .86, .78), ch=.01)
    with at((1.92, -.55, K + .425), 90), at((0, 0, 0), rx=90): sword((0, 0, 0), 0, .56, 3., bare='tang')
    [bx(1.84 + .05 * i, 1.875 + .05 * i, .3, .3 + .22, K + .39, K + .42, IR, 1.2 + .5 * i) for i in range(4)]; anchor('anchor_sit_1', (1.25, -.1, K), 90, use='work'); enza((1.2, -.1, K + .004), .22)
    pail((-1.8, .62, K), .24, .24, water=(.2, .3, .34), n=14); bx(-1.98, -1.62, .5, .74, K + .2, K + .25, WL, HONEY); bx(-1.9, -1.7, .57, .67, K + .25, K + .31, 'stone_block', 1.1, ch=.008); enza((-1.28, .62, K + .004), .22); anchor('anchor_work_4', (-1.28, .62, K), -90, use='stone')
    # altar of the forge high on the left wall
    with on('L', .7, 0, .05):
        bx(-.6, .6, -.28, 0, 2.2, 2.235, WL, HONEY, ch=.006); [beam((x, -.02, 2.0), (x, -.24, 2.2), .035, .04, WL, tint=HONEY, segs=1) for x in (-.5, .5)]; bx(-.17, .17, -.2, -.05, 2.27, 2.5, WL, (1.1, .86, .6)); [bx(-.035 + q * .06 - .028, -.035 + q * .06 + .035, -.207, -.2, 2.3, 2.46, WL, OAK) for q in (0, 1)]; [beam((-.24, -.125 + q * .07, 2.52), (.24, -.125 + q * .07, 2.52), .13, .02, WL, tint=OAK, segs=1) for q in (-1, 1)]; [pot((x, -.14, 2.235), 'vase', .032, .1, WHITE) for x in (-.32, .32)]; [twig((x, -.14, 2.33), (.0, -.1, 1), .16, k, (.25, .45, .2), .004) for k, x in enumerate((-.32, .32))]; pot((0, -.235, 2.235), 'dish', .035, .02, WHITE)
        t = np.linspace(0, 1, 9); sweep(ST, np.stack([-.56 + 1.12 * t, -.3 + 0 * t, 2.66 - .07 * np.sin(np.pi * t)], 1), ring(1, 6), scale=.018 + .022 * np.sin(np.pi * t), sm=70, tint=(1.15, .98, .7)); [stroke([(x, 2.6), (x + .035, 2.54), (x - .01, 2.51), (x + .03, 2.43)], [.05, .045, .04, .03], -.31, PLAIN, WHITE) for x in (-.36, -.12, .12, .36)]
    anchor('anchor_pray_1', (-1.35, 1.0, K), -110, use='altar')
    # the home behind a half partition: table, beds, stove for the meal
    wall_screen(.55, 2.17, 1.4, K, 2.25, (.34, .22, .16)); chest((1.75, 3.74, K), 0, .8, .4, .85, 3, 1, (.42, .24, .16)); top = table((1.15, 2.35, K), 0, .85, .6, .3, 'slab', tint=NUT); bowls((.95, 2.3, top), 2, .06, IRONG); bowls((1.35, 2.42, top), 1, .06, IRONG); pot((1.15, 2.3, top), 'lid', .08, .12, TEN); [sit(i + 2, x, y, K, rz, 'meal') for i, (x, y, rz) in enumerate(((.5, 2.35, 90), (1.85, 2.35, -90), (1.0, 2.95, 0), (1.35, 1.75, 180)))]; [enza((x, y, K + .004), .21) for x, y in ((.5, 2.35), (1.0, 2.95))]; sit(6, -.3, 2.3, K, -90, 'tea')
    stove((-1.85, 1.98, K), 90, .55, .52, .5, (0,), (.42, .3, .24)); cauldron((-1.85, 1.98, K + .5), .18, False); lathe(WL, [(.19, .1), (.19, .125), (.001, .13)], (-1.85, 1.98, K + .52), n=14, sm=20, tint=HONEY); anchor('anchor_cook_1', (-1.12, 1.98, K), -90, use='hearth'); bedroll((-1.85, 2.85, K), 90, 3, .85, .55, ((.6, .55, .55), (.9, .84, .74), (2., .7, .5))); beds([(-1.2, 2.7, 0), (-.25, 2.7, 0), (.65, 2.75, 0), (-.2, .9, 0)], K); anchor('anchor_play_1', (.0, 1.0, K), 0, use='floor'); anchor('anchor_work_5', (.75, -2.0 + .35, K), 0, use='door'); anchor('anchor_stand_1', (1.0, -2.3, F), 180, use='door')
    hang_lamp((.35, .35, 3.26), 'box', 1, .7, 6.5, .45, .26, (1, .74, .45), SMOKE); lamp((.42, 3.5, K), 'andon', 2, .75, 6, .55, .12, (1, .78, .5), SMOKE)
    # O-Ren's corner: braiding stool with its coloured threads, the sign of the house on paper
    with at((1.88, 3.02, K)):
        lathe(WL, [(.13, 0), (.14, .02), (.03, .04), (.03, .34), (.15, .36), (.15, .385), (.03, .39)], n=16, sm=25, tint=OAK); cbox(-.14, .14, -.14, .14, 0, .4); TH = ((.75, .1, .08), (.9, .65, .2), (.12, .25, .5), (.85, .8, .7))
        for i in range(12): a = i * math.pi / 6 + .1; c, s = math.cos(a), math.sin(a); rope([(.02 * c, .02 * s, .392), (.153 * c, .153 * s, .39), (.158 * c, .158 * s, .2 + .03 * (i % 3))], .006, PLAIN, TH[i % 4], 4); rod((.158 * c, .158 * s, .13 + .03 * (i % 3)), (.158 * c, .158 * s, .21 + .03 * (i % 3)), .014, PLAIN, n=5, tint=TH[i % 4])
    with on('R', 2.62, 0, .05): plane(PLAIN, -.2, .2, 1.3, 2.3, -.012, seg=.4, tint=(.3, .14, .11), ao=.4); plane(PLAIN, -.16, .16, 1.42, 2.18, -.015, seg=.4, tint=(1., .94, .8), ao=.4); glyph('katana', 0, 1.84, -.018, .115, .24); disc(.09, 1.5, .022, -.019, PLAIN, (.7, .1, .07), 8); [rod((-.24, -.02, z), (.24, -.02, z), .012, WL, n=6, tint=INK) for z in (1.3, 2.3)]
    tidy(); c_walls(PLAIN, (.36, .3, .27)); panel('L', -1.75, 3.7, K, 1.42, WL, (.22, .15, .12), .2); panel('R', -1.75, 3.7, K, 1.12, WL, (.22, .15, .12), .2)


def wall_screen(x0, x1, y, z0, z1, tint, mat='shoji', paper=(.8, .7, .55)):
    """fixed half partition below the beam: boards at the foot, paper above"""
    zm = z0 + .7; [bx(x - .035, x + .035, y - .035, y + .035, z0, z1, WL, tint, ch=.006) for x in (x0, x1)]; [bx(x0, x1, y - .025, y + .025, z - .03, z + .03, WL, tint) for z in (zm, z1)]
    for bk in (False, True):
        s = 1 if bk else -1; plane(mat, x0, x1, zm, z1, y + s * .006, back=bk, seg=1, tint=paper, ao=.5); n = round((x1 - x0) / .2); w = (x1 - x0) / n; [plane(WL, x0 + i * w + .004, x0 + (i + 1) * w - .004, z0, zm, y + s * .01, back=bk, seg=9, tint=np.multiply(tint, 1.1 + .3 * ((i * 7) % 3 - 1)), rot=True) for i in range(n)]
    n = round((x1 - x0) / .27); [bx(x0 + (x1 - x0) * i / n - .008, x0 + (x1 - x0) * i / n + .008, y - .012, y + .012, zm, z1, WL, tint, caps=(0, 0)) for i in range(1, n)]; k = 5; [bx(x0, x1, y - .011, y + .011, zm + (z1 - zm) * i / k - .008, zm + (z1 - zm) * i / k + .008, WL, tint, caps=(0, 0)) for i in range(1, k)]; cbox(x0, x1, y - .06, y + .06, z0, z1)


# ------------------------------------------------------------------------------------------------ machiya_c_2: masks and dolls
def in_c2():
    plan(2.19, -3.59, 3.79)
    F, K = CE, CB
    # partition of masks: meets the eye at the door
    x0, x1, y = .42, 2.17, 1.4; [bx(x - .035, x + .035, y - .04, y + .04, K, 3.03, WL, (.14, .08, .06), ch=.006) for x in (x0, x1)]; bx(x0, x1, y - .02, y + .02, K, 3.0, WL, (.3, .2, .14)); plane(PLAIN, x0 + .03, x1 - .03, K + .75, 2.96, y - .026, seg=.6, tint=(.55, .1, .08)); plane(PLAIN, x0 + .03, x1 - .03, K + .75, 2.96, y + .026, back=True, seg=.9, tint=(.66, .52, .42), ao=.4); cbox(x0, x1, y - .06, y + .06, K, 3.0); bx(x0, x1, y - .035, y - .02, K + .7, K + .76, WL, (.14, .08, .06))
    with at(((x0 + x1) / 2, y + .029, 0), 180):      # its other side: moon, hills and two cranes, painted for Nene's theatre
        disc(-.28, 2.45, .3, -.002, PLAIN, (1., .9, .66), 22, ao=.2); q = np.linspace(-.83, .83, 15)
        for k, (b, am, c) in enumerate(((1.95, .16, (.46, .5, .55)), (1.72, .12, (.28, .35, .42)), (1.48, .07, (.15, .21, .28)))): grid(PLAIN, np.stack([np.stack([q, np.full(15, -.003 - .001 * k), np.full(15, K + .77)], 1), np.stack([q, np.full(15, -.003 - .001 * k), b + am * wob(q * 3, k * 5., 3 + k)], 1)]), tint=c, ao=.25, sm=80)
        crane(.1, 2.3, .34, -.008, 1); crane(.5, 2.62, .2, -.008, 1, rot=.15)
    big = [('oni', 1.3, 2.02, .27)]; M1 = [('fox', .72, 2.62, .15), ('okame', 1.12, 2.68, .13), ('tengu', 1.52, 2.68, .14), ('hyottoko', 1.9, 2.6, .13), ('noh', .68, 2.14, .14), ('blue', 1.92, 2.12, .15), ('okina', .7, 1.62, .13), ('monkey', 1.92, 1.62, .13), ('black', 1.3, 1.5, .13)]
    for k, x, z, s in big + M1: mask((x, y - .035, z), k, s, ry=rnd('rk', x, z).random() * 6 - 3, hi=s > .125)
    # left wall: a crowd of faces
    KS = ['okame', 'fox', 'oni', 'noh', 'hyottoko', 'okina', 'black', 'tengu', 'monkey', 'blue', 'raw', 'fox', 'okame', 'noh']
    with on('L', 0, 0, .05):
        for j in range(3):
            zz = 1.32 + .39 * j; bx(-1.62, 1.72, -.03, 0, zz + .1, zz + .125, WL, (.14, .08, .06), sides='trbl')
            for i in range(8): x = -1.42 + .42 * i + .2 * (j % 2); g = rnd('lm', i, j); x < 1.7 and mask((x, -.03, zz + .02 * g.random()), KS[(i * 5 + j * 3) % 14], .115 + .02 * g.random(), rx=4, ry=g.random() * 10 - 5, hi=False)
        for i in range(3): mask((.35 + .52 * i, -.03, 2.62), ('oni', 'okina', 'fox')[i], .13, hi=False)
    # bench below, chisels, a half-born demon, chips
    top = table((-1.75, .05, K), 90, 1.75, .56, .34, 'legs', tint=OAK); 
    with at((-1.72, .1, top + .1), 90, rx=-52): mask((0, 0, .02), 'raw', .15)
    bx(-1.95, -1.72, -.62, -.4, top, top + .15, WL, HONEY, ch=.01); bx(-1.68, -1.55, -.6, -.42, top, top + .1, WL, HONEY, ch=.01); [(rod((-1.62, .35 + .055 * i, top + .012), (-1.76, .36 + .055 * i, top + .012), .009, WL, n=5, tint=HONEY), bx(-1.86, -1.76, .355 + .055 * i, .366 + .055 * i, top + .008, top + .016, IR, 2.)) for i in range(6)]; [pot((-1.92 + .1 * (i % 2), .72 + .06 * i, top), 'cup', .03, .045, WHITE, inner=c) for i, c in enumerate(((.8, .08, .06), INK, GOLD))]; g = rnd('chips')
    for i in range(22): a, r = g.random() * 6.28, .1 + .5 * g.random(); x, y_ = -1.35 + r * math.cos(a) * .6, .1 + r * math.sin(a); [bx(x - .02, x + .02, y_ - .008, y_ + .008, K + .002, K + .008, WL, (1.3, 1., .7))]
    enza((-1.12, .1, K + .004), .24, (1, .85, .6)); anchor('anchor_work_1', (-1.12, .1, K), -90, use='bench')
    # doll stairs on the right: red cloth, seven court dolls
    with at((2.14, -.3, K), -90):
        for k in range(4): d0 = -.17 * (4 - k); bx(-.72, .72, d0, 0 if k == 3 else -.17 * (3 - k), 0, .26 + .24 * k, 'fabric_red', 1.05, ch=.008); 
        bx(-.72, .72, -.695, -.68, .1, .27, 'fabric_red', .7); cbox(-.72, .72, -.68, 0, 0, .55); cbox(-.72, .72, -.35, 0, 0, 1.); zt = [.26, .5, .74, .98]; [doll((q * .2, -.085, zt[3]), 0, .34, c, GOLD, crown=True) for q, c in ((-1, (.12, .13, .32)), (1, (.8, .12, .16)))]; plane(GO, -.45, .45, zt[3], zt[3] + .42, -.004, seg=.5, tint=.9); [doll((x, -.25, zt[2]), 0, .27, (1.1, 1., .92), (.8, .1, .08)) for x in (-.42, 0, .42)]; [doll((x, -.42, zt[1]), 0, .24, c, GOLD) for x, c in ((-.5, (.2, .4, .3)), (-.17, (.75, .4, .16)), (.17, (.35, .2, .5)), (.5, (.2, .4, .3)))]; [(bx(x - .05, x + .05, -.65, -.55, .26, .34, WL, INK, ch=.005), bx(x - .055, x + .055, -.655, -.545, .34, .35, GO, 1.)) for x in (-.55, -.2, .2)]; mini_tree((.55, -.6, .26)); [lamp((q * .62, -.085, zt[3]), 'bonbori', None, h=.34, r=.05, wood=INK, col=False) for q in (-1, 1)]
    anchor('anchor_sit_1', (.85, .75, K), 90, use='work'); cushion((.85, .75, K), 0, .5, 'fabric_indigo', (1.9, 1.7, .8), .08); bx(1.45, 1.95, .62, .98, K, K + .24, WL, (.6, .14, .1), ch=.01); bx(1.52, 1.86, .68, .9, K + .24, K + .27, PLAIN, (.4, .6, .3), ch=.008); doll((1.62, .84, K + .27), -80, .2, (.95, .55, .6), WHITE, sleeves=False); cbox(1.45, 1.95, .62, .98, K, K + .25)
    # earth floor: blocks to carve, a stove, a great unpainted demon on its stump
    stove((-1.82, -2.75, F), 90, .95, .55, .5, (0,), (.5, .42, .48), (.3, .24, .27)); cauldron((-1.82, -2.95, F + .5), .18, True, (.85, .7, .5)); teapot((-1.82, -2.5, F + .5), .1, TEN); anchor('anchor_fire', (-1.45, -2.75, F + .2)); anchor('anchor_cook_1', (-1.12, -2.8, F), -90, use='hearth'); [bx(1.72, 2.1, y, y + .36, F + z, F + z + h, WL, c, ch=.02) for y, z, h, c in ((-2.95, 0, .3, HONEY), (-2.5, 0, .36, (.85, .66, .46)), (-2.72, .37, .26, HONEY))]; cbox(1.72, 2.1, -2.95, -2.14, F, F + .5)
    with at((1.93, -2.35, F + .36), -90, rx=-14): mask((0, 0, .24), 'raw', .22)
    # back room: puppet stage, play mat, folded beds
    flat('fabric_red', -.1, 2.05, 1.9, 3.6, K + .008, tint=.85); stage((1.75, 2.72, K)); anchor('anchor_play_1', (.55, 2.4, K), 90, use='floor'); anchor('anchor_play_2', (1.9, 3.35, K), -90, use='floor'); [doll((x, y, K + .01), rz, .2, c, WHITE, sleeves=False) for x, y, rz, c in ((.25, 3.1, 40, (.9, .5, .55)), (.05, 2.85, 70, (.35, .5, .3)))]; lathe(PLAIN, [(.001, 0), (.05, .03), (.065, .065), (.05, .1), (.001, .13)], (.55, 3.25, K + .01), n=10, sm=80, tint=(.85, .62, .15)); top = table((-1.75, 2.35, K), 90, .7, .5, .28, 'round', tint=(.45, .12, .09)); teapot((-1.8, 2.35, top), .07, TEN); pot((-1.6, 2.5, top), 'cup', .033, .06, CEL)
    [sit(i + 2, x, y_, K, rz, 'meal') for i, (x, y_, rz) in enumerate(((-1.15, 2.35, -90), (-1.75, 1.78, 180), (-1.75, 2.95, 0)))]; sit(5, -.35, 3.0, K, 90, 'tea'); bedroll((1.35, 3.5, K), 0, 3, .9, .5, ((2., .9, 1.2), (1., .95, .86), (1.5, 1.7, .9))); beds([(-1.15, 2.7, 0), (-.2, 2.7, 0), (.7, 2.7, 0)], K); anchor('anchor_bed_4', (.35, 2.75, K), 0, use='nap')
    [mask((-.0 + .42 * i + .45, 3.72, 2.1 + .12 * (i % 2)), kd, .14, hi=False) for i, kd in enumerate(('fox', 'hyottoko', 'okame', 'tengu'))]
    hang_lamp((.0, -.3, 3.26), 'ball', 1, .85, 7, .4, .2, (1, .8, .52)); hang_lamp((.35, 2.6, 3.26), 'ball', 2, .8, 6.5, .45, .17, (1, .68, .5)); hang_lamp((.2, -2.7, 3.26), 'ball', 3, .6, 5.5, .35, .15, (1, .8, .52))
    tidy(); c_walls(PLAIN, (.2, .24, .34)); panel('L', -1.75, 3.7, K, 1.12, WL, (.3, .19, .13), .26); panel('R', .1, 3.7, K, 1.12, WL, (.3, .19, .13), .26)


def mini_tree(o):
    with at(o): lathe(WL, [(.05, 0), (.05, .04), (.001, .045)], n=8, tint=INK); [twig((0, 0, .04), (a, 0, 1), .2, 9 + i, (1.2, .6, .66), .008) for i, a in enumerate((-.4, .5))]


def stage(o):
    """puppet theatre the size of a cupboard, facing -x"""
    with at(o, -90):
        c = (.6, .1, .08); [bx(q * .45 - .03, q * .45 + .03, -.03, .03, 0, 1.3, WL, c, ch=.006) for q in (-1, 1)]; bx(-.5, .5, -.05, .03, 1.18, 1.34, WL, c, ch=.01); plane('fabric_indigo', -.45, .45, .02, .62, -.0, seg=.3, tint=1.4); plane('fabric_indigo', -.45, .45, .02, .62, .004, back=True, seg=9, tint=1.); bx(-.5, .5, -.07, .05, .6, .65, WL, c, ch=.008); X = np.linspace(-.42, -.2, 6); [silk(np.array([[(x, .012 * math.sin(x * 60) - .01, z) for x in X] for k, z in enumerate((.65, .95, 1.18))]) if q > 0 else np.array([[(-x, .012 * math.sin(x * 60) - .01, z) for x in X[::-1]] for z in (.65, .95, 1.18)]), (.95, .7, .25), both=True) for q in (1, -1)]
        glyph('men', 0, 1.26, -.052, .055, .22, GOLD, PLAIN); [doll((q * .12, .02, .64), 12 * q, .3, t, GOLD) for q, t in ((-1, (.2, .35, .55)), (1, (.85, .5, .2)))]; cbox(-.48, .48, -.05, .05, 0, 1.3)


ROOMS = dict(in_machiya_b_1=in_b1, in_machiya_b_2=in_b2, in_machiya_b_3=in_b3, in_machiya_b_4=in_b4, in_machiya_b_5=in_b5, in_teahouse_a_1=in_tea, in_machiya_c_1=in_c1, in_machiya_c_2=in_c2, **FRONTS)
if __name__ == '__main__':
    import arch_houses_out as O, common as C
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; get = lambda k: a[a.index(k) + 1] if k in a else None; only = get('--only')
    if get('--out'): C.MODELS = get('--out'); os.makedirs(C.MODELS, exist_ok=True)
    O.dress('interiors_b', ROOMS, files=['interiors_b_kit', 'interiors_b_fronts', 'interiors_b'], only=only.split(',') if only else None)
