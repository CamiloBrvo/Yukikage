"""The town: machiya_a, machiya_b (shop with noren and balcony), machiya_c (gable to the street, closed), storehouse_a (kura)."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_roof import *
from arch_houses_props import *

EARTH = (.6, .52, .44); CEIL = (1.25, 1.12, 1.); PL = (.98, .96, .92); PLIN = (1., .93, .82)


def frame(x0, x1, z0, z1, y, posts=(), rails=(), w=.13, out=.035, th=.16, both=True, tint=1.):
    """dark timbers of a wall seen on both faces"""
    ya, yb = y - out, y + th + (out * .7 if both else 0)
    for x in posts: x = min(max(x, x0 + w / 2), x1 - w / 2); box(x - w / 2, x + w / 2, ya, yb, z0, z1, tint=tint)
    for z in rails: h = w * .8; box(x0, x1, ya + .008, yb - .008, z - h / 2, z + h / 2, tint=tint)


def ceiling(x0, x1, y0, y1, z, n=5, h=.17, along='y'):
    """boards on joists"""
    if S.lod: return
    if along == 'y': flat('wood_dark', x0, x1, y0, y1, z, down=True, tint=CEIL); [box(x0 + (x1 - x0) * (i + .5) / n - .06, x0 + (x1 - x0) * (i + .5) / n + .06, y0, y1, z - h, z, tint=1.15) for i in range(n)]
    else: flat('wood_dark', x0, x1, y0, y1, z, down=True, tint=CEIL, rot=True); [box(x0, x1, y0 + (y1 - y0) * (i + .5) / n - .06, y0 + (y1 - y0) * (i + .5) / n + .06, z - h, z, tint=1.15) for i in range(n)]
    cbox(x0, x1, y0, y1, z - .02, z + .1)


def doorway(i, x, z, y, slide, th=.16, lattice_=True, w=1.8, h=2.2):
    """opening [x, x + w] at floor z in the wall whose outer face is y; the panel slides on the inner face"""
    a, b = x, x + w
    for q in (a - .07, b + .07): box(q - .07, q + .07, y - .05, y + th + .03, z, z + h + .14, tint=.95)
    box(a - .16, b + .16, y - .065, y + th + .05, z + h, z + h + .16, tint=.95); box(a, b, y - .03, y + th + .06, z - .05, z + .012, tint=1.3)
    with door(i, (x + w / 2, y + th + .045, z + .012), slide):
        k = S.lod; S.lod = 0; a, b = -w / 2 - .04, w / 2 + .04
        shoji(a, 0 + .03, 0, h, .0, cols=3, rows=6, skirt=.62, tint=1.25); shoji(-.03, b, 0, h, .012, cols=3, rows=6, skirt=.62, tint=1.25)
        if lattice_:
            for j in range(19): q = a + .09 + (b - a - .18) * j / 18; beam((q, -.028, .62), (q, -.028, h - .05), .02, .02, up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl', tint=1.1, segs=1)
        for q in (-.16, .16): box(q - .02, q + .02, -.024 - .006, -.018, .98, 1.12, 'wood_dark', ch=.003, tint=.4)
        S.lod = k


def upper_window(x0, x1, z0, z1, y, n=2, glow=True, gt=GLOW, sill=True, eaves=False):
    """projecting lattice window with a snow-covered sill"""
    w = (x1 - x0) / n
    for i in range(n): lattice(x0 + i * w, x0 + (i + 1) * w, z0, z1, y - .055, pitch=.095, rails=(.33, .67), gt=np.array(gt) * (1 - .18 * (i % 2)))
    box(x0 - .1, x1 + .1, y - .14, y + .05, z0 - .09, z0, tint=1.1); box(x0 - .1, x1 + .1, y - .1, y + .05, z1, z1 + .09, tint=1.1); cbox(x0 - .1, x1 + .1, y - .14, y + .1, z0 - .09, z0 + .03); mound(x0 - .08, x1 + .08, y - .14, y - .035, z0, .055, seed=x0, over=.01, n=6)


def side_wall(L, y, zf, zm, zt, th=.16, posts=(), seed=0, win=None, inn='plaster_white', hole=()):
    """long side: boards below, plaster above. local front frame centred, length L"""
    a = L / 2; wall(-a, a, zf, zt, y, th, inn=inn, tint=PL, tint_in=PLIN, holes=hole, solid=[win] if win else []); planks(-a, a, zf, zm, y, .24, .03, tint=.95, battens=True); frame(-a, a, zf, zt, y, posts, (zm + .02, zt - .13), th=th); loaf([(-a + .1, y - .045, zm + .068), (a - .1, y - .045, zm + .068)], .05, .05, seed=seed, over=.012)
    if win: lattice(*win, y + .02, rails=(.5,)); inwin(*win, y + th, 2, 2); mound(win[0], win[1], y - .05, y + .0, win[2] + .0, .03, over=0, n=4)


def machiya_a():
    W, yf, yb, th = 3.3, -3.6, 3.7, .16; dm, fl, ce = .2, .5, 3.45; L, cy = yb - yf, (yf + yb) / 2
    plinth(-W - .12, W + .12, yf - .1, yb + .1, dm - .02); step_stone(1.5, yf - .42, 1.7, .5, -.4, .1, .04, 1); step_stone(-1.7, yb + .4, 1.7, .5, -.4, .1, .04, 2)
    # ---- ground floor, front
    dx = .6; win = (-3.02, .1, .95, 2.5)
    wall(-W, W, dm, ce, yf, th, tint=PL, tint_in=PLIN, holes=[(dx, dx + 1.8, dm, dm + 2.2)], solid=[win]); frame(-W, W, dm, ce, yf, (-W, W, .32), (2.66, 3.1), th=th); planks(-3.17, .25, dm, .95, yf, .2, .03, tint=1.); planks(2.6, 3.17, dm, 2.6, yf, .19, .03, tint=1.)
    lattice(-3.02, -1.46, .95, 2.5, yf - .13, pitch=.078, pane=.16, rails=(.3, .62)); lattice(-1.46, .1, .95, 2.5, yf - .13, pitch=.078, pane=.16, rails=(.3, .62), gt=(.86, .76, .62)); box(-3.12, .2, yf - .22, yf, .85, .96, tint=1.1); box(-3.12, .2, yf - .2, yf, 2.5, 2.6, tint=1.1); cbox(-3.12, .2, yf - .2, yf + .1, .85, 2.6); [box(x, x + .05, yf - .16, yf + .02, .95, 2.5) for x in (-3.02, .05)]; mound(-3.08, .16, yf - .235, yf - .165, .955, .045, 3, over=.01, n=9); inwin(*win, yf + th, 4); doorway(1, dx, dm, yf, -1.72)
    # ---- sides and back
    for rz, x in ((90, W), (-90, W)):
        with at((0, cy, 0), rz): side_wall(L, -W, dm, 2.05, ce + .02, th, posts=(-L / 2, -L / 4, 0, L / 4, L / 2), seed=rz, win=(-.75, .75, 2.2, 2.95) if rz > 0 else None)
    with at((0, 0, 0), 180):
        wall(-W, W, dm, ce, -yb, th, tint=PL, tint_in=PLIN, holes=[(-2.6, -.8, fl, fl + 2.2)], solid=[(.6, 2.8, 1.3, 2.6)]); frame(-W, W, dm, ce, -yb, (-W, W, .47), (2.84, 3.2), th=th); planks(-.66, 3.17, dm, 1.2, -yb, .22, .03); planks(-3.17, -2.76, dm, 2.7, -yb, .2, .03); lattice(.6, 2.8, 1.3, 2.6, -yb - .02, rails=(.5,), pitch=.095); inwin(.6, 2.8, 1.3, 2.6, -yb + th, 3); box(.5, 2.9, -yb - .08, -yb, 1.21, 1.3, tint=1.1); doorway(2, -2.6, fl, -yb, 1.72, lattice_=False); box(-2.7, -.7, -yb - .5, -yb, fl - .2, fl - .02, tint=1.2, col=True)
        shed_roof((0, -yb - 1.0, 0), 0, W + .4, 1.34, 2.98, .58, 1.0, seed=31, brackets=(-3.1, .47, 3.1)); wall(-W, W, ce, 5.5, -yb + .3, .1, inn=None, tint=PL, col=False); frame(-W, W, ce, 5.5, -yb + .3, (-W, -1.1, 1.1, W), (3.75, 5.2), both=False); upper_window(-.95, .95, 4.1, 4.95, -yb + .3, 1)
    shed_roof((0, yf - 1.08, 0), 0, W + .42, 1.44, 2.95, .62, 1.08, seed=11, brackets=(-3.15, .3, 2.62, 3.15), slides=((2.6, .55, .5),))
    # ---- upper floor
    yu = yf + .34; wall(-W, W, ce, 5.5, yu, .1, inn=None, tint=PL, col=False); frame(-W, W, ce, 5.5, yu, (-W, -2.75, 0, 2.75, W), (3.72, 5.18), both=False); upper_window(-2.6, -.1, 3.98, 5.0, yu, 2); upper_window(.1, 2.6, 3.98, 5.0, yu, 2, gt=(.8, .66, .5))
    for rz, x in ((90, W), (-90, W)):
        with at((0, cy, 0), rz): l = L / 2 - .3; wall(-l, l, ce + .02, 5.39, -W, .1, inn=None, tint=PL, col=False); frame(-l, l, ce + .02, 5.39, -W, (-l, -l / 3, l / 3, l), (4.5,), both=False); planks(-l, l, ce + .02, 4.45, -W, .24, .025, battens=True)
    cbox(-W, W, yu, yb - .3, ce + .05, 5.75)
    gable_roof((0, cy, 0), 0, W + .45, L / 2 + .55, 5.12, 2.15, over=.9, seed=3, lift=.12, slides=(((-1.9, .5, .75),), ((1., .7, .6),)), posts=(0, .36, -.36))
    chochin((-3.25 + 3.58, yf - .7, 2.86), .17, .46, (1, .45, .22), anchor_i=1)
    if S.lod: return
    # ---- room
    xi, y0, y1 = W - th, yf + th, yb - th; ys = -1.55; cbox(-W, W, yf, yb, -.1, dm); cbox(-W, W, ys, yb, 0, fl); cbox(-W, W, ys - .34, ys, 0, .35)
    flat(PLAIN, -xi, xi, y0, ys, dm, tint=EARTH); box(-xi, xi, ys - .34, ys + .02, .28, .35, FLOOR, tint=WARM); box(-xi, xi, ys - .3, ys - .27, dm, .3, FLOOR, tint=.7); box(-xi, xi, ys - .06, ys + .1, .3, fl + .004, 'wood_dark', tint=1.5); boards(-xi, xi, ys + .1, ys + .62, fl, tint=WARM); tatami(-xi, xi, ys + .62, y1, fl); ceiling(-xi, xi, y0, y1, ce, 6); box(-xi, xi, ys - .1, ys + .1, 3.08, 3.3, tint=1.2)
    for x in (-xi, xi): box(x - .09, x + .09, ys - .09, ys + .09, dm, ce, tint=1.2)
    kamado((-2.28, yf + th + .95, dm), 90, 1.5, .72); tub((-2.7, ys - .72, dm), .23, .34, water=True); jar((2.78, ys - .7, dm), .24, .56, (.42, .27, .2)); umbrella((2.95, yf + th + .62, dm), 90); umbrella((2.93, yf + th + .82, dm), 90, tint=(.3, .36, .5)); sandals((.9, ys - .52, dm)); sandals((1.25, ys - .5, dm), 8)
    with at((xi, 0, 0), -90): tools((2.35, 0, .15), 0, ('hat', 'broom')); shelf((-.1, -.3, fl), 0, 1.4, .28, seed=2)
    hanging((-2.4, -2.05, 3.28), 'garlic'); hanging((-1.8, -2.05, 3.28), 'herbs', .5, 1); hanging((-1.3, -2.05, 3.28), 'daikon', .6); hanging((-2.75, -2.05, 3.28), 'persimmon', .6)
    with at((-xi, 0, 0), 90): stairs_chest((-.95, 0, fl), 2.2, .6, ce - fl)
    z = low_table((.35, .95, fl), 0, 1.15, .75); cup((.1, .8, z)); cup((.62, 1.12, z), (.8, .78, .7)); mandarins((.38, .98, z)); zabuton((.35, .2, fl), 3, mat='fabric_indigo', tint=(1.8, 1.7, 1.6)); zabuton((.35, 1.7, fl), -4, mat='fabric_indigo', tint=(1.8, 1.7, 1.6)); zabuton((-.62, .95, fl), 88, mat='fabric_indigo', tint=(1.5, 1.4, 1.4))
    futon((-2.35, 2.35, fl), 180, .95, 1.85); byobu((-1.35, 2.5, fl), 90, 3, .5, 1.45); andon((-.6, 3.05, fl), 0, i=2); 
    with at((0, y1, 0)): scroll((.18, 0, 2.95), 0, .44, 1.45, 'enso')
    with at((xi, 0, 0), -90): tansu((-1.6, -.42, fl), 0, .95, .42, 1.05); vase((-1.85, -.2, fl + 1.05), .24, .075, seed=4)
    goban((1.75, 2.2, fl), 20); box(-.05, .3, y1 - .3, y1 - .06, fl, fl + .16, FLOOR, tint=RED); vase((.18, y1 - .17, fl + .16), .2, .06, (.55, .6, .62), 3, 7, (1.05, .98, .95))
    anchor('anchor_lamp_3', (-1.0, -2.4, 2.6), radius=6, power=.75); chochin((-1.0, -2.4, 3.3), .15, .36, text=False); anchor('anchor_fire', (-2.28 + .5, yf + th + .95 - .36, dm + .2)); anchor('anchor_sit_1', (.35, .2, fl), 180); anchor('anchor_sit_2', (.35, 1.7, fl), 0); anchor('anchor_cat', (1.2, 1.35, fl), 30); anchor('anchor_room', (0, cy, (dm + ce) / 2), half=(xi + .05, L / 2 - th + .05, (ce - dm) / 2 + .05)); anchor('anchor_smoke', (-2.4, -1.5, 6.6))


def low_table(o, rz=0, w=1.2, d=.8, h=.34, tint=(1.35, .78, .6)):
    with at(o, rz): a, b = w / 2, d / 2; box(-a, a, -b, b, h - .035, h, FLOOR, ch=.012, tint=tint); box(-a + .08, a - .08, -b + .08, b - .08, h - .09, h - .035, FLOOR, ch=.006, tint=np.multiply(tint, .8)); [box(x, x + .06, y, y + .06, 0, h - .05, FLOOR, ch=.01, tint=tint) for x in (-a + .08, a - .14) for y in (-b + .08, b - .14)]; cbox(-a, a, -b, b, 0, h)
    return o[2] + h


def stairs_chest(o, l=2.3, d=.6, H=2.95, n=8):
    """hako-kaidan: a staircase made of drawers against a wall (front to -y, climbing to +x)"""
    IR = .55; tn = (1.3, .8, .6)
    with at(o):
        s = l / n; r = H / (n + 1)
        for i in range(n):
            x, z = i * s, (i + 1) * r; box(x, x + s, -d, -.01, 0, z - .03, FLOOR, ch=.006, tint=tn); box(x - .02, x + s, -d - .02, -.01, z - .03, z, FLOOR, ch=.006, tint=np.multiply(tn, 1.15)); cbox(x, x + s, -d, 0, 0, z)
            k = max(1, round((z - .06) / .36)); g = (z - .08) / k
            for j in range(k):
                if (i % 2 == 0 and i + 1 < n) or i == n - 1: w = 2 * s if i + 1 < n else s; box(x + .025, x + w - .025, -d - .012, -d, .03 + j * g + .01, .03 + (j + 1) * g - .01, FLOOR, ch=.004, tint=np.multiply(tn, 1.1 + .1 * ((i + j) % 2))); c = x + w / 2; beam((c - .035, -d - .024, .03 + (j + .5) * g), (c + .035, -d - .024, .03 + (j + .5) * g), .01, .012, 'tile_roof', ch=0, tint=IR, segs=1)


def machiya_b():
    W, yf, yb, th = 4.1, -3.1, 3.3, .16; dm, fl, ce = .2, .5, 3.5; L, cy = yb - yf, (yf + yb) / 2
    plinth(-W - .12, W + .12, yf - .1, yb + .1, dm - .02, seed=2); step_stone(-.6, yf - .42, 2.0, .5, -.4, .1, .04, 1); step_stone(-2.1, yb + .4, 1.7, .5, -.4, .1, .04, 2)
    dx = -1.5; WL, WR = (-3.85, -1.85, .85, 2.5), (.7, 3.85, .95, 2.5)
    wall(-W, W, dm, ce, yf, th, tint=PL, tint_in=PLIN, holes=[(dx, dx + 1.8, dm, dm + 2.2)], solid=[WL, WR]); frame(-W, W, dm, ce, yf, (-W, W, .5), (2.68, 3.12), th=th); planks(-3.97, -1.66, dm, .85, yf, .2, .03); planks(.56, 3.97, dm, .95, yf, .2, .03)
    lattice(*WL, yf - .03, pitch=.1, bar=.045, rails=(.5,)); lattice(.7, 2.27, .95, 2.5, yf - .03, pitch=.075, rails=(.33, .67)); lattice(2.27, 3.85, .95, 2.5, yf - .03, pitch=.075, rails=(.33, .67), gt=(.85, .74, .6)); [box(a - .06, b + .06, yf - .1, yf, z - .09, z, tint=1.1, col=True) for a, b, z in ((-3.85, -1.85, .85), (.7, 3.85, .95))]; [inwin(*q, yf + th, n) for q, n in ((WL, 3), (WR, 4))]; doorway(1, dx, dm, yf, 1.72)
    noren(dx - .02, dx + 1.82, dm + 1.52, dm + 2.17, yf - .13, 4)
    if not S.lod: # display bench and wares
        with at((2.25, yf, 0)):
            box(-1.35, 1.35, -.62, -.12, .5, .56, FLOOR, tint=WARM, col=True); [box(x, x + .07, y, y + .07, -.3, .5, 'wood_dark', tint=1.2) for x in (-1.25, 1.18) for y in (-.58, -.22)]; mound(-1.33, -.35, -.61, -.2, .56, .05, 5); jar((-.05, -.36, .56), .13, .28, (.45, .5, .44)); jar((.32, -.36, .56), .11, .22, (.75, .68, .55)); bowl((.62, -.42, .56), .09, (.75, .22, .16), 3); bowl((.86, -.32, .56), .08, (.3, .36, .46), 4); bottle((1.1, -.38, .56), .28, .055); bottle((1.22, -.28, .56), .24, .05, (.4, .27, .2))
        [sakekeg((-3.45 + .53 * i, yf - .42, 0), .25, .46) for i in range(3)]; [sakekeg((-3.18 + .53 * i, yf - .42, .46), .25, .46) for i in range(2)]; mound(-3.4, -3.0, yf - .6, yf - .24, .9, .06, 4); mound(-2.86, -2.48, yf - .6, yf - .24, .9, .07, 6); box(-3.75, -2.1, yf - .7, yf - .12, -.3, -.0, 'stone_block', tint=.8); cbox(-3.7, -2.15, yf - .7, yf, -.3, .92)
    for rz, x in ((90, W), (-90, W)):
        with at((0, cy, 0), rz): side_wall(L, -W, dm, 2.05, ce + .02, th, posts=(-L / 2, -L / 4, 0, L / 4, L / 2), seed=rz + 1, win=(-.7, .9, 2.2, 2.95) if rz < 0 else None)
    with at((0, 0, 0), 180):
        wall(-W, W, dm, ce, -yb, th, tint=PL, tint_in=PLIN, holes=[(1.2, 3.0, fl, fl + 2.2)], solid=[(-3.2, .4, 1.3, 2.6)]); frame(-W, W, dm, ce, -yb, (-W, W, .8), (2.84, 3.2), th=th); planks(-3.97, .7, dm, 1.2, -yb, .22, .03); planks(3.16, 3.97, dm, 2.7, -yb, .2, .03); lattice(-3.2, -1.4, 1.3, 2.6, -yb, pitch=.095); lattice(-1.4, .4, 1.3, 2.6, -yb, pitch=.095); inwin(-3.2, .4, 1.3, 2.6, -yb + th, 5); box(-3.3, .5, -yb - .08, -yb, 1.21, 1.3, tint=1.1); doorway(2, 1.2, fl, -yb, -1.72, lattice_=False); box(1.1, 3.1, -yb - .5, -yb, fl - .2, fl - .02, tint=1.2, col=True)
        shed_roof((0, -yb - .95, 0), 0, W + .4, 1.2, 3.02, .52, .95, seed=32, brackets=(-3.9, .8, 3.9)); wall(-W, W, ce, 5.95, -yb + .2, .1, inn=None, tint=PL, col=False); frame(-W, W, ce, 5.95, -yb + .2, (-W, -1.4, 1.4, W), (3.75, 5.5), both=False); upper_window(-1.2, 1.2, 4.2, 5.1, -yb + .2, 2)
    shed_roof((0, yf - 1.12, 0), 0, W + .42, 1.2, 2.96, .56, 1.12, seed=12, brackets=(-3.95, -1.75, .5, 3.95), slides=((3.2, .6, .45),))
    # ---- balcony and upper floor
    yu = yf + .95; zb = 3.62; deck(-W, W, yf - .06, yu, zb, 'x', .15, tint=1.1); cbox(-W, W, yf - .06, yu + .1, ce, zb + .03); box(-W - .03, W + .03, yf - .12, yf - .02, zb - .22, zb + .02, tint=1.); mound(-W + .05, W - .05, yf - .06, yf + .28, zb, .06, 7, over=0, n=14)
    railing([(-W + .03, yu, zb), (-W + .03, yf + .02, zb), (W - .03, yf + .02, zb), (W - .03, yu, zb)], h=.82, n=9)
    wall(-W, W, zb, 5.95, yu, .1, inn=None, tint=PL, col=False); frame(-W, W, zb, 5.95, yu, (-W, -2.1, 0, 2.1, W), (5.62,), both=False); [shoji(a + .06, a + (b - a) / 2 + .02, zb + .03, 5.56, yu - .02, 3, 5, .45, glow=True, both=False, gt=g) or shoji(a + (b - a) / 2 - .02, b - .06, zb + .03, 5.56, yu - .035, 3, 5, .45, glow=True, both=False, gt=np.array(g) * .86) for a, b, g in ((-3.98, -2.15, GLOW), (-2.05, -.05, (.72, .6, .45)), (.05, 2.05, GLOW), (2.15, 3.98, (.6, .48, .36)))]
    yc = (yu + yb - .2) / 2; l = (yb - .2 - yu) / 2
    for rz, x in ((90, W), (-90, W)):
        with at((0, yc, 0), rz): wall(-l, l, ce + .02, 5.72, -W, .1, inn=None, tint=PL, col=False); frame(-l, l, ce + .02, 5.7, -W, (-l, -l / 3, l / 3, l), (4.6,), both=False); planks(-l, l, ce + .02, 4.55, -W, .24, .025, battens=True)
    for x in (-W + .1, W - .1): box(x - .07, x + .07, yf + .04, yf + .18, zb, 5.55, tint=1.05)
    box(-W, W, yf + .05, yf + .17, 5.4, 5.56, tint=1.1); cbox(-W, W, yu, yb - .2, zb, 6.1)
    irimoya_roof((0, yc, 0), 0, W + .62, l + 1.2, 5.52, 2.05, 1.35, over=1.0, k=.3, lift=.22, seed=5, slides=(((1.6, .6, .5),), (), (), ()), lr=2.)
    # ---- shop sign standing on the lower roof
    with at((-.6, yf - .32, 3.5)): box(-.85, .85, -.05, .03, .0, .62, 'wood_dark', ch=.02, tint=1.5, col=True); plane(PLAIN, -.76, .76, .08, .54, -.054, tint=(1., .96, .85)); [kanji(k, c, .31, -.058, .17) for k, c in (('yama', -.48), ('tsuki', 0), ('ya', .48))]; loaf([(-.85, -.01, .62), (.85, -.01, .62)], .1, .1, 5)
    chochin((.52, yf - .72, 2.86), .17, .46, (1, .45, .22), anchor_i=1); chochin((-1.95 + .15, yf - .72, 2.86), .17, .46, (1, .45, .22))
    if S.lod: return
    # ---- shop and living room
    xi, y0, y1 = W - th, yf + th, yb - th; ys = -.75; cbox(-W, W, yf, yb, -.1, dm); cbox(-W, W, ys, yb, 0, fl); cbox(-W, W, ys - .34, ys, 0, .35)
    flat(PLAIN, -xi, xi, y0, ys, dm, tint=EARTH); box(-xi, xi, ys - .34, ys + .02, .28, .35, FLOOR, tint=WARM); box(-xi, xi, ys - .3, ys - .27, dm, .3, FLOOR, tint=.7); box(-xi, xi, ys - .06, ys + .1, .3, fl + .004, 'wood_dark', tint=1.5); boards(-xi, xi, ys + .1, ys + .95, fl, tint=WARM); tatami(-xi, xi, ys + .95, y1, fl); ceiling(-xi, xi, y0, y1, ce, 8); box(-xi, xi, ys - .1, ys + .1, 3.1, 3.33, tint=1.2)
    for x in (-xi, xi): box(x - .09, x + .09, ys - .09, ys + .09, dm, ce, tint=1.2)
    with at((-xi, 0, 0), 90): shelf((-1.75, -.34, dm), 0, 1.7, .32, (.05, .62, 1.2), 1.75, seed=5); stairs_chest((.45, 0, fl), 2.3, .62, ce - fl)
    with at((xi, 0, 0), -90): shelf((1.75, -.34, dm), 0, 1.7, .32, (.05, .62, 1.2), 1.75, seed=9); tansu((-.15, -.44, fl), 0, 1.0, .42, 1.15); cabinet((-1.45, -.42, fl), 0, 1.2); vase((-1.15, -.22, fl + .78), .32, .09, seed=3); andon((-2.35, -.3, fl), 0, i=2); bottle((-1.75, -.2, fl + .78), .24); bottle((-1.88, -.26, fl + .78), .2, .04, (.4, .27, .2))
    # counter with abacus and ledger
    low = low_table((1.1, ys + .5, fl), 0, 1.3, .5, .36); 
    with at((1.1, ys + .5, low)): box(-.5, -.12, -.1, .06, 0, .03, FLOOR, ch=.004, tint=RED); [rod((-.47 + .04 * i, -.09, .035), (-.47 + .04 * i, .05, .035), .009, PLAIN, n=5, tint=(.3, .2, .14)) for i in range(9)]; box(.05, .34, -.14, .1, 0, .02, PLAIN, ch=0, tint=(.45, .52, .66)); box(.4, .5, -.1, .08, 0, .03, 'tile_roof', tint=.5); bottle((.56, .12, 0), .2)
    zabuton((1.1, ys + 1.08, fl), 0, mat='fabric_indigo', tint=(1.8, 1.6, 1.5)); [sakekeg((3.0 + .0 * i, yf + th + .42 + .55 * i, dm), .25, .46) for i in range(1)]; [sakekeg((1.55 + .55 * i, yf + th + .34, dm), .25, .46) for i in range(3)]
    z = low_table((-.6, 1.75, fl), 0, 1.15, .8); cup((-.85, 1.6, z)); cup((-.3, 1.95, z), (.8, .78, .7)); kettle((-.58, 1.8, z), .085); tray((-.58, 1.8, z), .3, .26); zabuton((-.6, 1.0, fl), 2, mat='fabric_indigo', tint=(1.8, 1.6, 1.5)); zabuton((-.6, 2.5, fl), 5, mat='fabric_indigo', tint=(1.8, 1.6, 1.5)); zabuton((.4, 1.75, fl), 92, mat='fabric_indigo', tint=(1.5, 1.4, 1.4))
    byobu((1.55, y1 - .28, fl), 0, 4, .5, 1.5)
    with at((0, y1, 0)): scroll((3.57, 0, 2.95), 0, .42, 1.4, 'sun')
    [hanging((-3.4 + .45 * i, ys, 3.1), k, .5, i) for i, k in enumerate(('garlic', 'herbs', 'persimmon'))]; hanging((2.9, ys, 3.1), 'herbs', .45, 5); hanging((3.3, ys, 3.1), 'persimmon', .55, 6)
    chochin((.2, -1.75, 3.33), .16, .38, text=False); anchor('anchor_lamp_3', (.2, -1.75, 2.75), radius=7, power=.85); sandals((-.9, ys - .52, dm)); umbrella((-1.95, yf + th + .1, dm), 180); anchor('anchor_sit_1', (-.6, 1.0, fl), 180); anchor('anchor_sit_2', (-.6, 2.5, fl), 0); anchor('anchor_cat', (2.2, 1.2, fl), -30); anchor('anchor_room', (0, cy, (dm + ce) / 2), half=(xi + .05, L / 2 - th + .05, (ce - dm) / 2 + .05)); anchor('anchor_smoke', (2.4, 1.5, 7))


def railing(path, h=.85, n=8, tint=1.1, posts=True, mat='wood_dark', snow=True, knobs=True):
    """koran: three rails, posts with rounded caps, snow on the top rail"""
    p = [A(*q) for q in path]
    for a, b in zip(p, p[1:]):
        L = np.linalg.norm(b - a); k = max(1, round(L / 1.05)); d = (b - a) / L
        for z, t in ((h, .075), (h * .56, .05), (.12, .06)): beam(a + Z * z - d * .1 * (z == h), b + Z * z + d * .1 * (z == h), t, t * .9, mat, tint=tint)
        for i in range(k + 1): q = a + (b - a) * i / k; beam(q, q + Z * (h - .02), .06, .06, mat, up=(0, 1, 0), tint=tint)
        if snow: loaf([a + Z * (h + .03), b + Z * (h + .03)], .06, .07, seed=L, over=.022); S.lod or loaf([a + Z * (h * .56 + .02), b + Z * (h * .56 + .02)], .035, .035, seed=L + 1, over=.01)
        if not S.lod: m = unit(np.cross(d, Z)) * .1; cprism([a - m, a + m, b + m, b - m] if np.cross(m[:2], d[:2]) > 0 else [b - m, b + m, a + m, a - m], [q + Z * (h + .06) for q in ([a - m, a + m, b + m, b - m] if np.cross(m[:2], d[:2]) > 0 else [b - m, b + m, a + m, a - m])])


def machiya_c():
    W, yf, yb = 2.35, -3.75, 3.95; dm, ce = .18, 3.4; L, cy = yb - yf, (yf + yb) / 2
    plinth(-W - .1, W + .1, yf - .08, yb + .1, dm - .02, seed=3); step_stone(.95, yf - .4, 1.5, .5, -.4, .1, .05, 1)
    wall(-W, W, dm, ce, yf, .1, inn=None, tint=PL, col=False); frame(-W, W, dm, ce, yf, (-W, -.02, 1.95, W), (2.6, 3.05), both=False); planks(-2.22, -.1, dm, .9, yf, .19, .03); lattice(-2.22, -.12, .9, 2.52, yf - .12, pitch=.075, pane=.1, rails=(.33, .67)); box(-2.3, -.04, yf - .2, yf, .81, .91, tint=1.1); [box(x, x + .05, yf - .15, yf + .02, .9, 2.52) for x in (-2.22, -.17)]; mound(-2.26, -.08, yf - .215, yf - .155, .91, .045, 2, over=.01, n=7); planks(2.05, 2.25, dm, 2.5, yf, .1, .03)
    for a, b, y, g in ((.06, 1.03, yf - .03, (.8, .66, .5)), (.95, 1.9, yf - .055, (.9, .78, .6))): shoji(a, b, dm + .03, 2.5, y, 3, 6, .7, glow=True, both=False, gt=g, tint=1.1); S.lod or [beam((a + .09 + i * (b - a - .18) / 9, y - .026, .9), (a + .09 + i * (b - a - .18) / 9, y - .026, 2.44), .02, .02, up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl', segs=1) for i in range(10)]
    shed_roof((0, yf - 1.05, 0), 0, W + .38, 1.2, 2.88, .52, 1.05, seed=13, brackets=(-2.25, 0, 2.25), slides=((-1.4, .5, .55),))
    zt = 5.0; wall(-W, W, ce, zt + .1, yf + .06, .1, inn=None, tint=PL, col=False); frame(-W, W, ce, zt + .1, yf + .06, (-W, -1.5, 1.5, W), (3.72, zt), both=False); upper_window(-1.4, 1.4, 3.95, 4.88, yf + .06, 2)
    for rz in (90, -90):
        with at((0, cy, 0), rz): wall(-L / 2, L / 2, dm, zt + .3, -W, .1, inn=None, tint=PL, col=False); planks(-L / 2, L / 2, dm, 2.4, -W, .24, .03, battens=True); frame(-L / 2, L / 2, dm, zt + .3, -W, (-L / 2, -L / 4, 0, L / 4, L / 2), (2.42, 3.8), both=False); lattice(-1.4, -.4, 2.7, 3.5, -W - .055) if rz > 0 else None; upper_window(.7, 1.9, 4.05, 4.75, -W, 1); loaf([(-L / 2 + .1, -W - .045, 2.475), (L / 2 - .1, -W - .045, 2.475)], .05, .05, seed=rz, over=.012)
    with at((0, 0, 0), 180): wall(-W, W, dm, zt + .1, -yb, .1, inn=None, tint=PL, col=False); planks(-W, W, dm, 2.4, -yb, .22, .03, battens=True); frame(-W, W, dm, zt + .1, -yb, (-W, 0, W), (2.42, 3.8, zt), both=False); lattice(-1.5, -.4, 2.75, 3.55, -yb - .055)
    cbox(-W, W, yf, yb, dm - .05, zt + .5)
    gable_roof((0, cy, 0), 90, L / 2 + .55, W + .55, 4.82, 1.75, over=.55, verge=.55, seed=4, lift=.1, zb=zt, posts=(0, .45, -.45), slides=(((1.5, .6, .7),), ()))
    chochin((-.02, yf - .68, 2.8), .17, .46, (1, .45, .22), anchor_i=1)
    if S.lod: return
    [tub((-1.95 + .5 * i, yf - .5, 0), .2, .3) for i in range(2)]; mound(-2.1, -1.8, yf - .65, yf - .35, .3, .06, 2); mound(-1.6, -1.3, yf - .65, yf - .35, .3, .06, 3)


def storehouse_a():
    """kura: thick white plaster, namako tiles below, vault door, small shuttered window"""
    W, D = 2.2, 2.75; dm = .3; zt = 4.35; NAM = 1.35
    plinth(-W - .22, W + .22, -D - .22, D + .22, dm, seed=5); cbox(-W, W, -D, D, dm - .1, zt + .3); step_stone(0, -D - .62, 1.7, .55, -.4, .14, .05, 1)
    def namako(a, y, holes=()):
        """diagonal dark tiles with raised white joints"""
        plane('tile_roof', -a, a, dm, dm + NAM, y - .012, tint=.95)
        if S.lod: return
        s = .3; k = -20
        while k < 40:     # diagonal joints clipped to the band
            for sg in (1, -1):
                c = -a + k * s; x0, z0, x1, z1 = c, 0., c + sg * NAM, NAM
                def cut(xa, za, xb, zb):
                    t0, t1 = 0., 1.; dx = xb - xa
                    for lo in ((-a - xa) / dx, (a - xa) / dx): t0, t1 = (max(t0, lo), t1) if (dx > 0) == (lo == (-a - xa) / dx) else (t0, min(t1, lo))
                    return (t0, t1) if t1 - t0 > .03 else None
                r = cut(x0, z0, x1, z1)
                if r: p, q = (A(x0 + (x1 - x0) * t, y - .014, dm + NAM * t) for t in r); beam(p, q, .04, .03, PLAIN, up=(0, -1, 0), ch=.012, caps=(0, 0), sides='trl', tint=1.06, segs=max(1, round(np.linalg.norm(q - p) / .5)))
            k += 1
    for rz, hw, hy in ((0, W, D), (90, D, W), (180, W, D), (-90, D, W)):
        with at((0, 0, 0), rz):
            dr = rz == 0; h = [(-.75, .75, dm, 2.55)] if dr else []; wall(-hw, hw, dm, zt, -hy, .3, inn=None, tint=1.05, solid=h, reveal=PLAIN, col=False)
            if dr:
                for s in (-1, 1):
                    with at((s * (.75 + hw) / 2, 0, 0)): namako((hw - .75) / 2, -hy)
            else: namako(hw, -hy)
            for z in ((dm + NAM + .02,) if not dr else ()): box(-hw - .02, hw + .02, -hy - .05, -hy + .05, z - .035, z + .055, PLAIN, ch=.02, tint=1.08); loaf([(-hw, -hy - .02, z + .055), (hw, -hy - .02, z + .055)], .06, .055, seed=rz, over=.01)
            if dr: [box(a, b, -hy - .05, -hy + .05, dm + NAM - .015, dm + NAM + .075, PLAIN, ch=.02, tint=1.08) for a, b in ((-hw - .02, -.78), (.78, hw + .02))]
            for i, z in enumerate((zt - .28, zt - .12)): box(-hw - .04 - .05 * i, hw + .04 + .05 * i, -hy - .05 - .05 * i, -hy + .05, z - .08, z + .08, PLAIN, ch=.025, tint=1.06)       # stepped cornice
            if rz in (90, -90): box(-.42, .42, -hy - .09, -hy, 2.55, 3.45, PLAIN, ch=.03, tint=1.06); plane('wood_dark', -.27, .27, 2.7, 3.3, -hy - .092, tint=.35); [box(-.27 + .135 * i - .018, -.27 + .135 * i + .018, -hy - .12, -hy - .08, 2.7, 3.3, 'wood_dark', ch=.004) for i in range(5)]; mound(-.42, .42, -hy - .09, -hy, 3.45, .06, 2, n=5)
    with at((0, -D, 0)):   # stepped vault door, closed, with iron bands
        for i in range(3): e = .75 + .1 * (2 - i); y = -.06 * (2 - i); [box(q * e - .06, q * e + .06, y - .08, .02, dm, 2.55 + .1 * (2 - i), PLAIN, ch=.02, tint=1.06) for q in (-1, 1)]; box(-e - .06, e + .06, y - .08, .02, 2.53 + .1 * (2 - i), 2.66 + .1 * (2 - i), PLAIN, ch=.02, tint=1.06)
        for a, b in ((-.7, -.01), (.01, .7)):
            box(a, b, -.03, .06, dm, 2.52, 'wood_dark', ch=.015, tint=1.35); S.lod or planks(a + .03, b - .03, dm + .03, 2.49, -.028, .16, .015, tint=1.35)
            if not S.lod: [box(a + .01, b - .01, -.058, -.04, z, z + .08, 'tile_roof', ch=.005, tint=.6) for z in (.55, 1.35, 2.15)]; [lathe_at((a + (b - a) * f, -.058, z + .04), .018) for z in (.55, 1.35, 2.15) for f in (.15, .5, .85)]
        S.lod or box(-.12, .12, -.1, -.05, 1.36, 1.5, 'tile_roof', ch=.01, tint=.55); box(-1.05, 1.05, -.45, 0, dm - .12, dm + .02, 'stone_block', ch=.03, col=True)
        # window above with open plaster shutters
        box(-.42, .42, -.1, .02, 3.02 + .1, 3.9 + .1, PLAIN, ch=.03, tint=1.06); lattice(-.28, .28, 3.26, 3.86, -.13, pitch=.09, rails=(), pane=.02, gt=(.7, .55, .4)); mound(-.42, .42, -.12, .0, 4.0, .05, 2, n=5)
        for s in (-1, 1): box(s * .74 - .3, s * .74 + .3, -.13, -.02, 3.08, 4.02, PLAIN, ch=.03, tint=1.08); S.lod or box(s * .74 - .2, s * .74 + .2, -.15, -.1, 3.2, 3.9, PLAIN, ch=.02, tint=1.); mound(s * .74 - .3, s * .74 + .3, -.13, -.02, 4.02, .05, 4 + s, over=.0, n=4)
    shed_roof((0, -D - .95, 0), 0, 1.35, .98, 2.82 - .08, .36, .95, seed=14, brackets=(-1.15, 1.15), T=.16)
    gable_roof((0, 0, 0), 90, D + .45, W + .5, 4.3, 1.45, over=.5, verge=.45, seed=6, lift=.1, zb=zt - .1, posts=False, slides=((), ((-.8, .5, .6),)), tint_wall=1.05)
    with at((0, -D, 0)):    # family mark high on the gable
        if not S.lod:
            with at((0, -.03, 4.92), rx=90): lathe(PLAIN, [(.24, 0), (.24, .04), (.2, .05), (.19, .03), (.001, .03)], n=24, tint=1.02); [box(-.13, .13, -.022 + .075 * i, .022 + .075 * i, .03, .045, 'tile_roof', ch=.004, tint=.6) for i in (-1, 0, 1)]
    chochin((1.0, -D - .62, 2.72 - .12), .13, .34, (1, .72, .45), anchor_i=1)


def lathe_at(o, r):
    with at(o, rx=90): lathe('tile_roof', [(r, 0), (r * .8, .012), (.001, .018)], n=6, tint=.5)
