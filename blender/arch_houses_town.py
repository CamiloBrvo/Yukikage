"""The town shells (structure only, no movable furniture: see docs/INTERIORS.md): machiya_a, machiya_b (shop with noren and balcony), machiya_c (gable to the street), storehouse_a (kura with a loft)."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_roof import *
from arch_houses_props import *
from arch_houses_detail import *
from arch_houses_sides import *


def raised_floor(xi, y0, ys, y1, dm, fl, tint=WARM):
    """earth floor in front (y0..ys), a step, then boards (ys..y1); mats are laid by the interiors"""
    flat(PLAIN, -xi, xi, y0, ys, dm, tint=EARTH); box(-xi, xi, ys - .34, ys + .02, dm + .08, dm + .15, FLOOR, tint=tint); box(-xi, xi, ys - .3, ys - .27, dm, dm + .1, FLOOR, tint=.7); box(-xi, xi, ys - .06, ys + .1, dm + .1, fl + .004, 'wood_dark', tint=1.5)
    boards(-xi, xi, ys + .1, y1, fl, tint=tint)


def upper_side(l, z0, zm, zt, y, th, zr, seed, o):
    """side of the upper floor: short boards, then three plaster bays"""
    p = (-l, -l / 3, l / 3, l); wall(-l, l, z0, zt, y, th, out=None, tint_in=PLIN); frame(-l, l, z0, zt, y, p, (zr,), th=th, nails=False); weathered(-l, l, z0, zm, y, t=.025, foot=0, seed=seed, fresh=o.get('fresh', ())); bays(p, zm, zt, y, o['tones'], o.get('runs', ()), foot=.1); o['marks'](y)


def ua_left(y): mushiko(-.62, .5, 4.82, 5.32, y); crack([(-1.2, 5.6), (-1.75, 5.2), (-1.6, 4.9)], y)
def ua_right(y): mended(1.9, 5.05, .7, .42, y, 3); nailed(-1.35, -.35, (4.0, 4.2), y - .03, 5)
def ub_left(y): crack([(.2, 5.85), (-.15, 5.3), (.1, 5.0)], y); mended(-1.35, 5.2, .5, .6, y, 6)
def ub_right(y): mushiko(-.55, .55, 4.95, 5.45, y, 6); nailed(-1.3, -.6, (4.1,), y - .03, 8)
UP_A = dict(tones=(GREY, LIME, WARMP), runs=((-.62, 4.8, .06, .3, .3), (.5, 4.8, .06, .3, .3), (-2.6, 5.65, .16, .9, .3)), fresh=(5,), marks=ua_left), dict(tones=(WARMP, SMOKE, GREY), runs=((.2, 5.65, .2, 1., .3), (-2.4, 5.65, .1, .7, .3)), marks=ua_right)
UP_B = dict(tones=(SMOKE, WARMP, GREY), runs=((1.5, 5.8, .15, 1., .3),), marks=ub_left), dict(tones=(WARMP, GREY, LIME), runs=((-.55, 4.9, .06, .3, .3), (1.4, 5.8, .1, .8, .25)), fresh=(2, 9), marks=ub_right)


def side_a(rz, L, y, zf, zt, th):
    P = (-L / 2, -L / 4, 0, L / 4, L / 2); B = y - .03      # B = face of the boards
    if rz < 0:      # left, the street is at +x: blank before, now a shuttered window, fallen plaster and the downpipe of the back eave
        side(L, y, zf, 2.05, zt, th, P, rz, None, (WARMP, GREY, LIME, SMOKE), ((-2.35, 3.3, .14, 1.1, .4), (-.35, 3.3, .08, .8, .3), (.46, 2.3, .07, .24, .4), (1.4, 2.3, .07, .24, .4), (2.9, 3.3, .22, 1., .35)), (3, 17, 18))
        shuttered(.42, 1.12, 2.34, 2.94, y, .42, 1); fallen(-1.12, 2.5, .66, .5, y, 2); crack([(-.86, 2.68), (-.5, 2.95), (-.28, 3.28)], y); crack([(-1.42, 2.4), (-1.62, 2.2), (-1.7, 2.1)], y, .008); mended(2.55, 2.72, .62, .5, y, 4, (1.02, .98, .9)); nailed(-2.75, -1.95, (.62, .81, 1.02), B, 1); nailed(1.95, 2.5, (.42,), B, 2, OLD); downpipe(-3.22, zf + .05, 4.95, y - .02, (-.42, -.2)); pegs(1.9, 2.75, 1.62, B)
    else:       # right, the street is at -x
        side(L, y, zf, 2.05, zt, th, P, rz, (.18, 1.62, 2.2, 2.95), (SMOKE, WARMP, LIME, GREY), ((.24, 2.2, .06, .14, .4), (-1.5, 3.3, .12, .9, .35), (-.4, 3.3, .2, 1.1, .3), (3.2, 3.3, .2, 1.2, .4)), (9, 24))
        crack([(-1.75, 2.12), (-1.35, 2.45), (-1.2, 2.85), (-.8, 3.05)], y); fallen(2.75, 2.42, .5, .4, y, 7); crack([(2.95, 2.6), (3.1, 2.95), (3.4, 3.2)], y); mended(-2.7, 2.62, .8, .55, y, 9, (1.0, .95, .85)); ladder_on_hooks(-3.3, -.75, 1.38, B); nailed(2.05, 3.05, (.5, .7), B, 3)


def side_b(rz, L, y, zf, zt, th):
    P = (-L / 2, -L / 4, 0, L / 4, L / 2); B = y - .03
    if rz < 0:
        side(L, y, zf, 2.05, zt, th, P, rz + 1, (.18, 1.4, 2.2, 2.95), (GREY, WARMP, LIME, SMOKE), ((-2.7, 3.35, .2, 1.1, .4), (-.9, 3.35, .1, .9, .3), (2.2, 3.35, .15, 1.1, .3)), (6, 7, 20))
        mended(-.75, 2.55, .75, .6, y, 11, (1.1, 1.05, .95)); crack([(1.48, 2.98), (1.55, 3.15), (1.45, 3.33)], y); fallen(-2.45, 2.62, .5, .62, y, 12); crack([(-2.3, 2.92), (-1.95, 3.1), (-1.75, 3.3)], y); ladder_on_hooks(-2.75, -.3, 1.4, B); nailed(1.75, 2.6, (.55, .74, .95), B, 6)
    else:
        side(L, y, zf, 2.05, zt, th, P, rz + 1, None, (LIME, SMOKE, WARMP, GREY), ((-2.2, 3.35, .1, .9, .3), (-1.32, 2.32, .07, .24, .4), (.6, 3.35, .22, 1.2, .35), (2.4, 3.35, .12, 1., .3)), (4, 15))
        shuttered(-1.3, -.72, 2.34, 2.92, y, .3, 1); crack([(.25, 3.33), (.55, 2.9), (.45, 2.6), (.7, 2.3)], y); fallen(1.2, 2.36, .55, .4, y, 14); mended(2.4, 2.75, .7, .45, y, 15, (1., .97, .9)); nailed(-.5, .55, (.5, .69), B, 7); pegs(-2.7, -1.9, 1.62, B, ('hat', 'coil')); downpipe(2.86, zf + .05, 4.95, y - .02, (.42, -.2))


def side_c(rz, L, y, zf, zt, win):
    """the frame, the windows and the collision stay in machiya_c()"""
    P = (-L / 2, -L / 4, 0, L / 4, L / 2); B = y - .03; q = rz < 0; weathered(-L / 2, L / 2, zf, 2.05, y, seed=rz, fresh=(8, 9) if q else (22,))
    bays(P, 2.05, 3.3, y, (WARMP, SMOKE, LIME, GREY) if q else (GREY, LIME, WARMP, SMOKE), ((-2.8, 3.25, .16, 1., .35), (win[0] + .06, 2.2, .07, .14, .4), (-.5, 3.25, .1, .9, .3), (2.9, 3.25, .2, 1.1, .35)), win); bays(P, 3.3, zt, y, (LIME, WARMP, GREY, WARMP) if q else (WARMP, GREY, WARMP, LIME), ((.75, 3.95, .06, .5, .45), (1.85, 3.95, .06, .5, .45), (-1.4, zt, .2, 1.5, .3)), (.76, 1.84, 4.11, 4.69), foot=.1)
    if q: fallen(-1.05, 2.5, .6, .5, y, 21); crack([(-.85, 2.72), (-.55, 2.95), (-.4, 3.22)], y); mended(-2.75, 4.2, .7, .55, y, 22, (1.08, 1.03, .94)); mended(3.05, 2.75, .6, .45, y, 23, (1.02, .98, .9)); nailed(-3.2, -2.2, (.5, .7), B, 9); pegs(.5, 1.2, 1.62, B, ('sickle', 'coil')); crack([(-.3, 5.2), (-.6, 4.7), (-.35, 4.3), (-.7, 3.95)], y)
    else: ladder_on_hooks(-.3, 2.2, 1.36, B); fallen(2.85, 2.6, .5, .55, y, 24); crack([(2.7, 2.9), (2.45, 3.05), (2.3, 3.22)], y); mended(-2.4, 2.55, .85, .5, y, 25, (1.08, 1.03, .94)); crack([(-3.5, 3.4), (-3.1, 3.9), (-3.2, 4.4)], y); nailed(-2.6, -1.9, (.45, .64, .84), B, 10); downpipe(-3.5, zf + .05, 4.5, y - .02, (0, -.12))


def machiya_a():
    W, yf, yb, th = 3.3, -3.6, 3.7, .16; dm, fl, ce = .2, .5, 3.45; L, cy = yb - yf, (yf + yb) / 2; zu, zt = 3.62, 5.72
    plinth(-W - .12, W + .12, yf - .1, yb + .1, dm - .02); step_stone(1.5, yf - .42, 1.7, .5, -.4, .1, .04, 1); step_stone(-1.7, yb + .4, 1.7, .5, -.4, .1, .04, 2)
    # ---- ground floor, front
    dx = .6; win = (-3.02, .1, .95, 2.5)
    wall(-W, W, dm, ce, yf, th, tint=PL, tint_in=PLIN, holes=[(dx, dx + 1.8, dm, dm + 2.2)], solid=[win]); frame(-W, W, dm, ce, yf, (-W, W, .32), (2.66, 3.1), th=th); planks(-3.17, .25, dm, .95, yf, .2, .03, tint=1.); planks(2.6, 3.17, dm, 2.6, yf, .19, .03, tint=1.)
    lattice(-3.02, -1.46, .95, 2.5, yf - .13, pitch=.078, pane=.16, rails=(.3, .62)); lattice(-1.46, .1, .95, 2.5, yf - .13, pitch=.078, pane=.16, rails=(.3, .62), gt=(.86, .76, .62)); box(-3.12, .2, yf - .22, yf, .85, .96, tint=1.1); box(-3.12, .2, yf - .2, yf, 2.5, 2.6, tint=1.1); cbox(-3.12, .2, yf - .2, yf + .1, .85, 2.6); [box(x, x + .05, yf - .16, yf + .02, .95, 2.5) for x in (-3.02, .05)]; mound(-3.08, .16, yf - .235, yf - .165, .955, .045, 3, over=.01, n=9); inwin(*win, yf + th, 4); doorway(1, dx, dm, yf, -1.72)
    if not S.lod and not S.mid: [beam((x, yf - .2, .84), (x, yf - .02, .62), .06, .08, tint=1.05) for x in (-2.95, -2., -1., .03)]
    # ---- sides and back
    for rz in (90, -90):
        with at((0, cy, 0), rz): side_a(rz, L, -W, dm, ce + .02, th)
    with at((0, 0, 0), 180):
        wall(-W, W, dm, ce, -yb, th, tint=PL, tint_in=PLIN, holes=[(-2.6, -.8, fl, fl + 2.2)], solid=[(.6, 2.8, 1.3, 2.6)]); frame(-W, W, dm, ce, -yb, (-W, W, .47), (2.84, 3.2), th=th); planks(-.66, 3.17, dm, 1.2, -yb, .22, .03); planks(-3.17, -2.76, dm, 2.7, -yb, .2, .03); lattice(.6, 2.8, 1.3, 2.6, -yb - .02, rails=(.5,), pitch=.095); inwin(.6, 2.8, 1.3, 2.6, -yb + th, 3); box(.5, 2.9, -yb - .08, -yb, 1.21, 1.3, tint=1.1); doorway(2, -2.6, fl, -yb, 1.72, lattice_=False); box(-2.7, -.7, -yb - .5, -yb, fl - .2, fl - .02, tint=1.2, col=True)
        shed_roof((0, -yb - 1.0, 0), 0, W + .4, 1.34, 2.98, .58, 1.0, seed=31, brackets=(-3.1, .47, 3.1), tile_n=8, ice=4)
        bw = (-.95, .95, 4.25, 5.1); wall(-W, W, ce, zt, -yb + .3, th, tint=PL, tint_in=PLIN, solid=[bw]); frame(-W, W, ce, zt, -yb + .3, (-W, -1.1, 1.1, W), (3.75, 5.4), th=th, nails=False); upper_window(*bw, -yb + .3, 1); inwin(*bw, -yb + .3 + th, 2, 3)
    shed_roof((0, yf - 1.08, 0), 0, W + .42, 1.44, 2.95, .62, 1.08, seed=11, brackets=(-3.15, .3, 2.62, 3.15), slides=((2.6, .55, .5),), ice=9, ice_skip=((.7, 2.3),))
    # ---- upper floor
    yu = yf + .34; w1, w2 = (-2.6, -.1, 4.12, 5.14), (.1, 2.6, 4.12, 5.14); wall(-W, W, ce, zt, yu, th, tint=PL, tint_in=PLIN, solid=[w1, w2]); frame(-W, W, ce, zt, yu, (-W, -2.75, 0, 2.75, W), (3.72, 5.4), th=th); upper_window(*w1, yu, 2); upper_window(*w2, yu, 2, gt=(.8, .66, .5)); inwin(*w1, yu + th, 3, 3); inwin(*w2, yu + th, 3, 3)
    for rz in (90, -90):
        with at((0, cy, 0), rz): l = L / 2 - .3; upper_side(l, ce + .02, 4.45, zt - .05, -W, th, 4.5, rz, UP_A[rz > 0])
    gable_roof((0, cy, 0), 0, W + .45, L / 2 + .55, 5.42, 2.15, over=.9, seed=3, lift=.12, slides=(((-1.9, .5, .75),), ((1., .7, .6),)), posts=(0, .36, -.36), col_th=.2)
    chochin((.33, yf - .7, 2.86), .17, .46, (1, .45, .22), anchor_i=1)
    if S.lod: return
    # ---- ground room: earth floor, step, boards, mats; stairs along the left wall
    xi, y0, y1 = W - th, yf + th, yb - th; ys = -1.55; cbox(-W, W, yf, yb, -.1, dm); cbox(-W, W, ys, yb, 0, fl); cbox(-W, W, ys - .34, ys, 0, .35)
    raised_floor(xi, y0, ys, y1, dm, fl, tint=(1.12, 1.03, .9)); well = (-xi, -2.27, -.35, 1.92); ceiling(-xi, xi, y0, y1, ce, 6, hole=well); box(-xi, xi, ys - .1, ys + .1, 3.08, 3.3, tint=1.2)
    for x in (-xi, xi): box(x - .09, x + .09, ys - .09, ys + .09, dm, ce, tint=1.2)
    with at((-xi, 0, 0), 90): stairs_chest((-.8, 0, fl), 2.7, .85, zu - fl, 9)
    # ---- room under the roof
    u0, u1 = yu + th, yb - .3 - th; upper_floor(-xi, xi, u0, u1, ce, zu, well); cove(-xi, xi, u0, u1, 5.6, 6.36, 1.1, 1.65); railing([(-2.21, 1.86, zu), (-2.21, -.41, zu), (-xi, -.41, zu)], h=.8, tint=1.3, snow=False)
    anchor('anchor_room', (0, cy, (dm + ce) / 2), half=(xi + .1, L / 2 - th + .1, (ce - dm) / 2 + .05)); anchor('anchor_room_2', (0, (u0 + u1) / 2, (zu + 6.36) / 2), half=(xi + .1, (u1 - u0) / 2 + .1, (6.36 - zu) / 2 + .05)); anchor('anchor_smoke', (-2.4, -1.5, 6.9))


def machiya_b():
    W, yf, yb, th = 4.1, -3.1, 3.3, .16; dm, fl, ce = .2, .5, 3.5; L, cy = yb - yf, (yf + yb) / 2; zt = 5.98
    plinth(-W - .12, W + .12, yf - .1, yb + .1, dm - .02, seed=2); step_stone(-.6, yf - .42, 2.0, .5, -.4, .1, .04, 1); step_stone(-2.1, yb + .4, 1.7, .5, -.4, .1, .04, 2)
    dx = -1.5; WL, WR = (-3.85, -1.85, .85, 2.5), (.7, 3.85, .95, 2.5)
    wall(-W, W, dm, ce, yf, th, tint=PL, tint_in=PLIN, holes=[(dx, dx + 1.8, dm, dm + 2.2)], solid=[WL, WR]); frame(-W, W, dm, ce, yf, (-W, W, .5), (2.68, 3.12), th=th); planks(-3.97, -1.66, dm, .85, yf, .2, .03); planks(.56, 3.97, dm, .95, yf, .2, .03)
    lattice(*WL, yf - .03, pitch=.1, bar=.045, rails=(.5,)); lattice(.7, 2.27, .95, 2.5, yf - .03, pitch=.075, rails=(.33, .67)); lattice(2.27, 3.85, .95, 2.5, yf - .03, pitch=.075, rails=(.33, .67), gt=(.85, .74, .6)); [box(a - .06, b + .06, yf - .1, yf, z - .09, z, tint=1.1, col=True) for a, b, z in ((-3.85, -1.85, .85), (.7, 3.85, .95))]; [inwin(*q, yf + th, n) for q, n in ((WL, 3), (WR, 4))]; doorway(1, dx, dm, yf, 1.72)
    for rz in (90, -90):
        with at((0, cy, 0), rz): side_b(rz, L, -W, dm, ce + .02, th)
    with at((0, 0, 0), 180):
        wall(-W, W, dm, ce, -yb, th, tint=PL, tint_in=PLIN, holes=[(1.2, 3.0, fl, fl + 2.2)], solid=[(-3.2, .4, 1.3, 2.6)]); frame(-W, W, dm, ce, -yb, (-W, W, .8), (2.84, 3.2), th=th); planks(-3.97, .7, dm, 1.2, -yb, .22, .03); planks(3.16, 3.97, dm, 2.7, -yb, .2, .03); lattice(-3.2, -1.4, 1.3, 2.6, -yb, pitch=.095); lattice(-1.4, .4, 1.3, 2.6, -yb, pitch=.095); inwin(-3.2, .4, 1.3, 2.6, -yb + th, 5); box(-3.3, .5, -yb - .08, -yb, 1.21, 1.3, tint=1.1); doorway(2, 1.2, fl, -yb, -1.72, lattice_=False); box(1.1, 3.1, -yb - .5, -yb, fl - .2, fl - .02, tint=1.2, col=True)
        shed_roof((0, -yb - .95, 0), 0, W + .4, 1.2, 3.02, .52, .95, seed=32, brackets=(-3.9, .8, 3.9), tile_n=8, ice=4)
        bw = (-1.2, 1.2, 4.3, 5.2); wall(-W, W, ce, zt, -yb + .2, th, tint=PL, tint_in=PLIN, solid=[bw]); frame(-W, W, ce, zt, -yb + .2, (-W, -1.4, 1.4, W), (3.75, 5.6), th=th, nails=False); upper_window(*bw, -yb + .2, 2); inwin(*bw, -yb + .2 + th, 3, 3)
    shed_roof((0, yf - 1.12, 0), 0, W + .42, 1.2, 2.96, .56, 1.12, seed=12, brackets=(-3.95, -1.75, .5, 3.95), slides=((3.2, .6, .45),), ice=8, ice_skip=((-1.5, .3),), gutter=(1, .05))
    # ---- balcony and upper floor: the second bay of the shoji is a door
    yu = yf + .95; zb = 3.62; deck(-W, W, yf - .06, yu, zb, 'x', .15, tint=1.1); cbox(-W, W, yf - .06, yu + .1, ce, zb); box(-W - .03, W + .03, yf - .12, yf - .02, zb - .22, zb + .02, tint=1.); mound(-W + .05, W - .05, yf - .06, yf + .22, zb, .05, 7, over=0, n=14)
    railing([(-W + .03, yu, zb), (-W + .03, yf + .02, zb), (W - .03, yf + .02, zb), (W - .03, yu, zb)], h=.82, n=9)
    G = [(-3.98, -2.17, GLOW), (.02, 2.05, GLOW), (2.15, 3.98, (.6, .48, .36))]; ub = [(a + .02, b - .02, zb + .5, 5.5) for a, b, _ in G]; hu = 1.98
    wall(-W, W, zb, zt, yu, th, tint=PL, tint_in=PLIN, holes=[(-1.95, -.15, zb, zb + hu)], solid=ub); frame(-W, W, zb, zt, yu, (-W, 2.1, W), (5.8,), th=th)
    for a, b, g in G: shoji(a + .06, a + (b - a) / 2 + .02, zb + .03, 5.6, yu - .02, 3, 5, .45, glow=True, both=False, gt=g); shoji(a + (b - a) / 2 - .02, b - .06, zb + .03, 5.6, yu - .035, 3, 5, .45, glow=True, both=False, gt=np.array(g) * .86)
    [inwin(*q, yu + th, 2, 4) for q in ub]; doorway(3, -1.95, zb, yu, 1.72, lattice_=False, h=hu)
    yc = (yu + yb - .2) / 2; l = (yb - .2 - yu) / 2
    for rz in (90, -90):
        with at((0, yc, 0), rz): upper_side(l, ce + .02, 4.55, zt - .08, -W, th, 4.6, rz + 1, UP_B[rz > 0])
    for x in (-W + .1, W - .1): box(x - .07, x + .07, yf + .04, yf + .18, zb, 5.8, tint=1.05)
    box(-W, W, yf + .05, yf + .17, 5.65, 5.81, tint=1.1)
    irimoya_roof((0, yc, 0), 0, W + .62, l + 1.2, 5.78, 2.05, 1.35, over=1.0, k=.3, lift=.22, seed=5, slides=(((1.6, .6, .5),), (), (), ()), lr=2., col_th=.2, gz=.03)
    # ---- frame of the shop sign on the lower roof (the board itself belongs to fa_machiya_b_n)
    chochin((.52, yf - .72, 2.86), .17, .46, (1, .45, .22), anchor_i=1)
    if S.lod: return
    # ---- shop floor and living room; stairs along the right wall, climbing towards the street
    xi, y0, y1 = W - th, yf + th, yb - th; ys = -.75; cbox(-W, W, yf, yb, -.1, dm); cbox(-W, W, ys, yb, 0, fl); cbox(-W, W, ys - .34, ys, 0, .35)
    raised_floor(xi, y0, ys, y1, dm, fl, tint=(.82, .78, .74)); well = (3.07, xi, -.42, 1.7); ceiling(-xi, xi, y0, y1, ce, 8, hole=well); box(-xi, 3.07, ys - .1, ys + .1, 3.1, 3.33, tint=1.2)
    for x in (-xi, xi): box(x - .09, x + .09, ys - .09, ys + .09, dm, ce, tint=1.2)
    with at((xi, 0, 0), -90): stairs_chest((-2.3, 0, fl), 2.7, .85, zb - fl, 9)
    u0, u1 = yu + th, yb - .2 - th; upper_floor(-xi, xi, u0, u1, ce, zb, well, tint=(.84, .8, .76)); cove(-xi, xi, u0, u1, 5.9, 6.42, 1.1, 1.1); railing([(3.01, -.36, zb), (3.01, 1.76, zb), (xi, 1.76, zb)], h=.8, tint=1.3, snow=False)
    anchor('anchor_room', (0, cy, (dm + ce) / 2), half=(xi + .1, L / 2 - th + .1, (ce - dm) / 2 + .05)); anchor('anchor_room_2', (0, (u0 + u1) / 2, (zb + 6.42) / 2), half=(xi + .1, (u1 - u0) / 2 + .1, (6.42 - zb) / 2 + .05)); anchor('anchor_smoke', (2.4, 1.5, 7.3))


def machiya_c():
    W, yf, yb, th = 2.35, -3.75, 3.95, .16; dm, fl, ce = .18, .48, 3.42; L, cy = yb - yf, (yf + yb) / 2; dx = .1; win = (-2.16, -.14, .9, 2.5)
    plinth(-W - .1, W + .1, yf - .08, yb + .1, dm - .02, seed=3); step_stone(1.0, yf - .4, 1.7, .5, -.4, .1, .05, 1); step_stone(-1.05, yb + .45, 1.6, .5, -.4, .22, .05, 2)
    wall(-W, W, dm, ce, yf, th, tint=PL, tint_in=PLIN, holes=[(dx, dx + 1.8, dm, dm + 2.2)], solid=[win]); frame(-W, W, dm, ce, yf, (-W, W), (2.64, 3.05), th=th); planks(-2.22, -.08, dm, .9, yf, .19, .03); planks(2.05, 2.25, dm, 2.5, yf, .1, .03)
    lattice(-2.2, -.12, .9, 2.52, yf - .12, pitch=.075, pane=.1, rails=(.33, .67)); box(-2.3, -.04, yf - .2, yf, .81, .91, tint=1.1, col=True); box(-2.3, -.04, yf - .18, yf, 2.52, 2.6, tint=1.1); [box(x, x + .05, yf - .15, yf + .02, .9, 2.52) for x in (-2.22, -.17)]; mound(-2.26, -.08, yf - .215, yf - .155, .91, .045, 2, over=.01, n=7); inwin(*win, yf + th, 3); doorway(1, dx, dm, yf, -1.72)
    shed_roof((0, yf - 1.05, 0), 0, W + .38, 1.2, 2.88, .52, 1.05, seed=13, brackets=(-2.25, 0, 2.25), slides=((-1.4, .5, .55),), ice=7, ice_skip=((.2, 1.8),), gutter=(1, .02))
    zt = 5.0; wall(-W, W, ce, zt + .1, yf + .06, .1, inn=None, tint=PL, col=False); frame(-W, W, ce, zt + .1, yf + .06, (-W, -1.5, 1.5, W), (3.72, zt), both=False); upper_window(-1.4, 1.4, 3.95, 4.88, yf + .06, 2)
    for rz in (90, -90):
        with at((0, cy, 0), rz):
            sw = (-1.4, -.4, 2.2, 2.95) if rz > 0 else (.45, 1.5, 2.2, 2.95); wall(-L / 2, L / 2, dm, zt + .3, -W, th, out=None, tint_in=PLIN, solid=[sw], col=False); cbox(-L / 2, L / 2, -W, -W + .2, dm, ce); side_c(rz, L, -W, dm, zt + .3, sw); frame(-L / 2, L / 2, dm, zt + .3, -W, (-L / 2, -L / 4, 0, L / 4, L / 2), (2.07, 3.3), th=th, nails=False); lattice(*sw, -W + .02, rails=(.5,)); inwin(*sw, -W + th, 2, 2); upper_window(.7, 1.9, 4.05, 4.75, -W, 1); loaf([(-L / 2 + .1, -W - .045, 2.125), (L / 2 - .1, -W - .045, 2.125)], .05, .05, seed=rz, over=.012)
    with at((0, 0, 0), 180): wall(-W, W, dm, ce, -yb, th, tint=PL, tint_in=PLIN, holes=[(.15, 1.95, fl, fl + 2.2)]); wall(-W, W, ce, zt + .1, -yb, th, inn=None, tint=PL, col=False); planks(-W + .07, 0, dm, 2.05, -yb, .22, .03, battens=True); frame(-W, W, dm, zt + .1, -yb, (-W, W), (2.95, 3.8, zt), th=th); lattice(-1.5, -.4, 3.95, 4.7, -yb - .055); doorway(2, .15, fl, -yb, -1.72, lattice_=False); box(.05, 2.05, -yb - .5, -yb, fl - .2, fl - .02, tint=1.2, col=True); shed_roof((1.05, -yb - .8, 0), 0, 1.25, .84, 2.86, .3, .8, seed=33, brackets=(-1.05, 1.05), tile_n=8, T=.14)
    cbox(-W, W, yf, yb, ce, zt + .5)
    gable_roof((0, cy, 0), 90, L / 2 + .55, W + .55, 4.82, 1.75, over=.55, verge=.55, seed=4, lift=.1, zb=zt, posts=(0, .45, -.45), slides=(((1.5, .6, .7),), ()))
    chochin((-.02, yf - .68, 2.8), .17, .46, (1, .45, .22), anchor_i=1)
    if S.lod: return
    xi, y0, y1 = W - th, yf + th, yb - th; ys = -1.8; cbox(-W, W, yf, yb, -.1, dm); cbox(-W, W, ys, yb, 0, fl); cbox(-W, W, ys - .34, ys, 0, dm + .15)
    raised_floor(xi, y0, ys, y1, dm, fl, tint=(1.0, .99, .95)); ceiling(-xi, xi, y0, y1, ce, 6, .16, along='x'); [box(-xi, xi, y - .11, y + .11, 3.04, 3.27, tint=1.25) for y in (ys, 1.4)]
    for x in (-xi, xi): [box(x - .08, x + .08, y - .08, y + .08, dm, ce, tint=1.2) for y in (ys, 1.4)]
    anchor('anchor_room', (0, cy, (dm + ce) / 2), half=(xi + .1, L / 2 - th + .1, (ce - dm) / 2 + .05)); anchor('anchor_smoke', (.8, 1.2, 6.7))


def side_kura(rz, a, y, z0, z1):
    """lime over clay: no timber breaks it up, so the water, the cracks and the mason's repairs do"""
    R = {90: ((-1.9, 2.55, .06, .9, .3), (.7, 2.55, .05, .7, .3), (-.36, 3.6, .07, .9, .3), (.38, 3.6, .07, .7, .3), (1.6, z1, .3, 1.6, .22)), -90: ((-.7, 2.55, .06, .9, .3), (1.9, 2.55, .05, .7, .3), (.36, 3.6, .07, 1., .3), (-1.7, z1, .3, 1.8, .22)), 180: ((-1.2, z1, .25, 2., .25), (.9, z1, .15, 1.4, .25))}[rz]
    bay(-a, a, z0, z1, y, (1.04, 1.03, 1.01), PLAIN, R, foot=.2, cell=.2)
    if rz == 90: crack([(-.42, 3.62), (-.75, 3.3), (-.95, 2.85), (-1.35, 2.6)], y, .013); crack([(-.95, 2.85), (-.85, 2.5), (-1., 2.2)], y, .008); mended(1.35, 2.15, .95, .5, y, 31, (.93, .88, .78)); fallen(-1.75, 1.98, .5, .3, y, 32, (1., .97, .92))
    elif rz == -90: crack([(.42, 4.4), (.8, 4.6), (1.2, 4.55)], y, .012); crack([(.42, 3.62), (.6, 3.2), (.5, 2.8), (.8, 2.35)], y, .013); mended(-1.4, 3.3, .8, .7, y, 33, (.93, .88, .78)); fallen(1.35, 2.0, .42, .34, y, 34, (1., .97, .92))
    else: crack([(-.6, 1.8), (-.2, 2.4), (-.35, 3.), (.1, 3.6)], y, .013); mended(1.1, 2.6, .9, .7, y, 35, (.93, .88, .78))


def storehouse_a():
    """kura: thick white plaster, namako tiles below, plaster vault leaves folded back, a pair of iron-bound sliding doors, one tall room with a loft"""
    W, D, th = 2.2, 2.75, .3; dm = .3; fl = .32; zt = 4.95; NAM = 1.35; w = .85; hd = 2.52; zl = 3.24
    plinth(-W - .22, W + .22, -D - .22, D + .22, dm, seed=5); step_stone(0, -D - .72, 1.9, .55, -.4, .14, .05, 1)
    def namako(a, y):
        """diagonal dark tiles with fat raised white joints"""
        plane('tile_roof', -a, a, dm, dm + NAM, y - .012, tint=1.25)
        if S.lod: return
        s = .36; k = -20
        while k < 40:     # diagonal joints clipped to the band
            for sg in (1, -1):
                c = -a + k * s; x0, z0, x1, z1 = c, 0., c + sg * NAM, NAM
                def cut(xa, za, xb, zb):
                    t0, t1 = 0., 1.; dx = xb - xa
                    for lo in ((-a - xa) / dx, (a - xa) / dx): t0, t1 = (max(t0, lo), t1) if (dx > 0) == (lo == (-a - xa) / dx) else (t0, min(t1, lo))
                    return (t0, t1) if t1 - t0 > .03 else None
                r = cut(x0, z0, x1, z1)
                if r: p, q = (A(x0 + (x1 - x0) * t, y - .014, dm + NAM * t) for t in r); sweep(PLAIN, np.linspace(p, q, max(2, round(np.linalg.norm(q - p) / .3))), [(.034, 0), (.029, .013), (.012, .024), (-.012, .024), (-.029, .013), (-.034, 0)] if not S.mid else [(.034, 0), (0, .022), (-.034, 0)], closed=False, caps=False, tint=1.06, sm=70)
            k += 1
    for rz, hw, hy in ((0, W, D), (90, D, W), (180, W, D), (-90, D, W)):
        with at((0, 0, 0), rz):
            dr = rz == 0; h = [(-w, w, dm, hd)] if dr else []; top = zt + (.28 if rz in (90, -90) else .1); wall(-hw, hw, dm, top, -hy, th, out=PLAIN if dr else None, tint=1.05, tint_in=(1., .95, .87), holes=h, reveal=PLAIN); dr or side_kura(rz, hw, -hy, dm + NAM, top)
            if dr:
                for s in (-1, 1):
                    with at((s * (w + .1 + hw) / 2, 0, 0)): namako((hw - w - .1) / 2, -hy)
            else: namako(hw, -hy)
            for a, b in (((-hw - .02, -w - .1), (w + .1, hw + .02)) if dr else ((-hw - .02, hw + .02),)): box(a, b, -hy - .055, -hy + .05, dm + NAM - .02, dm + NAM + .08, PLAIN, ch=.025, tint=1.08); loaf([(a, -hy - .022, dm + NAM + .078), (b, -hy - .022, dm + NAM + .078)], .06, .055, seed=rz + a, over=.01)
            for i, z in enumerate((zt - .28, zt - .12)): box(-hw - .04 - .05 * i, hw + .04 + .05 * i, -hy - .05 - .05 * i, -hy + .05, z - .08, z + .08, PLAIN, ch=.025, tint=1.06)       # stepped cornice
            box(-hw - .03, -hw + .09, -hy - .03, -hy + .09, dm + NAM + .06, zt - .3, PLAIN, ch=.05, tint=1.05)      # rounded plaster corner
            if rz in (90, -90):
                box(-.42, .42, -hy - .09, -hy, 3.62, 4.42, PLAIN, ch=.03, tint=1.06); plane('wood_dark', -.27, .27, 3.76, 4.28, -hy - .092, tint=.35); [box(-.27 + .135 * i - .018, -.27 + .135 * i + .018, -hy - .12, -hy - .08, 3.76, 4.28, 'wood_dark', ch=.004) for i in range(5)]; mound(-.42, .42, -hy - .09, -hy, 4.42, .06, 2, n=5); cbox(-.42, .42, -hy - .09, -hy, 3.62, 4.42)
                if not S.lod and not S.mid: [(rod((x, -hy + .02, 2.62), (x, -hy - .2, 2.6), .022, 'tile_roof', n=6, tint=.6), rod((x, -hy - .19, 2.52), (x, -hy - .19, 2.72), .018, 'tile_roof', n=6, tint=.6)) for x in (-1.9, -.7, .7, 1.9)]     # iron hooks for the ladders and mats of the fire watch
    with at((0, -D, 0)):   # stepped plaster frame, heavy leaves folded back against the wall
        for i in range(3): e = w + .02 + .09 * (2 - i); y = -.06 * (2 - i); [box(q * e - .055, q * e + .055, y - .08, .02, dm, hd + .02 + .1 * (2 - i), PLAIN, ch=.02, tint=1.06) for q in (-1, 1)]; box(-e - .055, e + .055, y - .08, .02, hd + .1 * (2 - i), hd + .13 + .1 * (2 - i), PLAIN, ch=.02, tint=1.06)
        for q in (-1, 1):
            a, b = sorted((q * 1.34, q * 2.12)); box(a, b, -.2, -.045, dm + .06, hd + .06, PLAIN, ch=.03, tint=1.07, col=True)
            for i in range(2): m = .09 + .07 * i; box(a + m, b - m, -.2 - .03 * (i + 1), -.19, dm + .06 + m, hd + .06 - m, PLAIN, ch=.02, tint=1.04 - .03 * i)
            S.lod or box((a + b) / 2 - .035, (a + b) / 2 + .035, -.3, -.24, 1.36, 1.54, 'tile_roof', ch=.012, tint=.6); mound(a, b, -.2, -.05, hd + .06, .05, 3 + q, over=0, n=5)
            S.lod or [box(q * 1.3 - .05, q * 1.3 + .05, -.17, -.1, z, z + .16, 'tile_roof', ch=.012, tint=.6) for z in (.65, 1.4, 2.15)]     # hinges
        box(-1.05, 1.05, -.5, 0, dm - .14, dm + .0, 'stone_block', ch=.03, col=True); box(-w, w, -.02, th + .03, dm - .02, fl + .006, tint=1.5)
        # window above with open plaster shutters
        box(-.42, .42, -.1, .02, 3.42, 4.3, PLAIN, ch=.03, tint=1.06); lattice(-.28, .28, 3.56, 4.16, -.13, pitch=.09, rails=(), pane=.02, gt=(.7, .55, .4)); mound(-.42, .42, -.12, .0, 4.3, .05, 2, n=5)
        for s in (-1, 1): box(s * .74 - .3, s * .74 + .3, -.13, -.02, 3.38, 4.32, PLAIN, ch=.03, tint=1.08); S.lod or box(s * .74 - .2, s * .74 + .2, -.15, -.1, 3.5, 4.2, PLAIN, ch=.02, tint=1.); mound(s * .74 - .3, s * .74 + .3, -.13, -.02, 4.32, .05, 4 + s, over=.0, n=4)
        for i, q in ((1, -1), (2, 1)):       # the pair of sliding leaves on the inner face
            with door(i, (q * w / 2, th + .05, fl), q * .84, 'door_2' if i == 1 else 'door_1'):
                k = S.lod, S.mid; S.lod, S.mid = 0, False; a, b = -w / 2 - .02, w / 2 + .03; box(a, b, -.03, .035, 0, hd - fl, 'wood_dark', ch=.012, tint=1.35); planks(a + .02, b - .02, .02, hd - fl - .02, -.03, .15, .014, tint=1.4); planks(a + .02, b - .02, .02, hd - fl - .02, .035, .15, .014, tint=1.4, back=True)
                for z in (.28, 1.06, 1.86): box(a + .005, b - .005, -.056, -.04, z, z + .085, 'tile_roof', ch=.005, tint=.7); [lathe_at((a + (b - a) * f, -.056, z + .042), .019) for f in (.1, .37, .63, .9)]
                c = -q * (w / 2 - .11); box(c - .035, c + .035, -.066, -.04, 1.2, 1.46, 'tile_roof', ch=.008, tint=.6); box(c - .018, c + .018, -.069, -.06, 1.24, 1.42, 'wood_dark', ch=0, tint=.2); S.lod, S.mid = k
    shed_roof((0, -D - .98, 0), 0, 1.35, 1.0, 2.9, .36, .98, seed=14, brackets=(-1.2, 1.2), T=.16, ice=5, ice_skip=((-.7, .7),))
    gable_roof((0, 0, 0), 90, D + .45, W + .5, 4.92, 1.5, over=.5, verge=.45, seed=6, lift=.1, zb=zt - .1, posts=False, slides=((), ((-.8, .5, .6),)), tint_wall=1.05, col_th=.2, open_=True)
    with at((0, -D, 0)):    # family mark high on the gable
        if not S.lod:
            with at((0, -.03, 5.55), rx=90): lathe(PLAIN, [(.24, 0), (.24, .04), (.2, .05), (.19, .03), (.001, .03)], n=24, tint=1.02); [box(-.13, .13, -.022 + .075 * i, .022 + .075 * i, .03, .045, 'tile_roof', ch=.004, tint=.6) for i in (-1, 0, 1)]
    chochin((1.02, -D - .66, 2.72), .13, .34, (1, .72, .45), anchor_i=1)
    if S.lod: return
    # ---- inside: boards, wainscot rails against the plaster, loft over the back, open stair on the right, tie beams
    xi, yi = W - th, D - th; HEW = (1.25, 1.05, .85); cbox(-W, W, -D, D, -.1, fl); boards(-xi, xi, -yi, yi, fl, 'y', .26, tint=(.9, .88, .86)); yl = -.5; st = (1.1, xi, yl, .56)
    ceiling(-xi, xi, yl, yi, zl - .06, 5, .17, along='x', hole=st, w=.11); upper_floor(-xi, xi, yl, yi, zl - .06, zl, st, tint=(.92, .9, .86)); box(-xi, xi, yl - .13, yl + .05, zl - .27, zl - .02, tint=1.3)
    with at((xi, -1.85, fl), 90): stairs_side(2.4, .8, zl - fl, 8)
    railing([(1.04, yl + .02, zl), (-xi, yl + .02, zl)], h=.78, tint=1.3, snow=False); railing([(1.04, yl + .02, zl), (1.04, .5, zl)], h=.78, tint=1.3, snow=False)
    for s in (-1, 1):
        for y in (-yi + .06, yl - .04, .95, yi - .06): box(s * xi - .06, s * xi + .06, y - .06, y + .06, fl, zt + .15, tint=HEW)
        for z in (1.25, 2.3): box(*sorted((s * xi, s * (xi - .03))), -yi, yi, z - .06, z + .06, tint=HEW)
    for y in (yl - .04, .95): log_((-xi, y, 4.93), (xi, y, 4.93), .1)
    for x in (-xi * .52, 0, xi * .52): zz = 4.92 + 1.5 * ((2.7 - abs(x)) / 2.7 * .78 + .22 * ((2.7 - abs(x)) / 2.7) ** 2) - .2; box(x - .06, x + .06, -yi, yi, zz - .14, zz, tint=1.2)
    gab = lambda x: 4.92 + 1.5 * ((2.7 - abs(x)) / 2.7 * .78 + .22 * ((2.7 - abs(x)) / 2.7) ** 2) - .06
    for s in (-1, 1):       # the triangle of the gable seen from inside
        X = np.linspace(-xi, xi, 9); lo = np.stack([X, np.full(9, s * yi), np.full(9, zt)], 1); hi = lo.copy(); hi[:, 2] = [gab(x) for x in X]; grid(PLAIN, np.stack([lo, hi]), np.stack([lo, hi])[..., [0, 2]], flip=s < 0, tint=(1., .95, .87)); ya, yb = sorted((s * yi, s * (yi + .2))); cprism([(-xi, ya, zt), (xi, ya, zt), (xi, yb, zt), (-xi, yb, zt)], [(-.3, ya, 6.15), (.3, ya, 6.15), (.3, yb, 6.15), (-.3, yb, 6.15)])
    anchor('anchor_room', (0, 0, (fl + zl) / 2), half=(xi + .1, yi + .1, (zl - fl) / 2 + .0)); anchor('anchor_room_2', (0, 0, (zl + 6.2) / 2), half=(xi + .1, yi + .1, (6.2 - zl) / 2 + .0))


def stairs_side(l, d, H, n):
    """open stair against the wall on the right (x = 0, room towards +y in this frame), climbing to +x"""
    if S.lod: return
    s = l / n; r = H / (n + 1)
    for y in (.02, d - .05): beam((-.1, y + .025, .05), (l, y + .025, H - r * .55), .05, .2, tint=1.2)
    for i in range(n): x, z = i * s, (i + 1) * r; box(x - .03, x + s + .02, .03, d - .02, z - .045, z, FLOOR, ch=.012, tint=np.multiply((1.45, 1.15, .92), 1.0 + .12 * (i % 2))); cbox(x, x + s, 0, d, max(0, z - r * 1.5), z)


def log_(p, q, r):
    p, q = A(*p), A(*q); t = np.linspace(0, 1, 6); P = p + (q - p) * t[:, None]; P[:, 2] += .05 * np.sin(math.pi * t); sweep('wood_dark', P, ring(1, 8, .3), scale=r * (1.06 - .12 * t), sm=60, tint=1.25)


def lathe_at(o, r):
    with at(o, rx=90): lathe('tile_roof', [(r, 0), (r * .8, .012), (.001, .018)], n=6, tint=.5)
