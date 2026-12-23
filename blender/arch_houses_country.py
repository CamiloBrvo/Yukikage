"""The country: minka_a (thatched farmhouse with an irori) and teahouse_a (engawa, curved eaves, the warm room of refs 12 and 13)."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_roof import *
from arch_houses_props import *
from arch_houses_town import frame, ceiling, doorway, side_wall, low_table, railing, PL, PLIN, EARTH

KO = 'fabric_kotatsu'


def spiral(cx, cz, y, r, turns=1.6, s=1, w=.02, tint=1.7):
    """one karakusa scroll carved on a beam"""
    n = 13; t = np.linspace(0, turns * 2 * math.pi, n); q = r * (.12 + .88 * (t / t[-1])); p = np.stack([cx + s * q * np.cos(t), np.full(n, y), cz + q * np.sin(t)], 1); d = np.gradient(p, axis=0); k = np.stack([-d[:, 2], 0 * t, d[:, 0]], 1); k = unit(k) * (w * (.5 + .5 * np.sin(np.linspace(.3, 3.0, n))))[:, None]; G = np.stack([p - k, p + A(0, -.014, 0), p + k]); grid('wood_dark', G, flip=s > 0, sm=60, tint=tint)


def teahouse_a():
    WALL, HON = (1., .87, .72), (1.75, 1.25, .95); fl = .55; R, yf, yb = 2.9, -2.3, 2.9; th = .15; Vx, Vf, Vb = 4.05, -3.75, 3.7; ce = 3.6; zt = 3.95
    # ---- raised veranda on posts, stone feet, dark void below
    for a, b, c, d, al in ((-Vx, Vx, Vf, yf + .02, 'x'), (-Vx, Vx, yb - .02, Vb, 'x'), (-Vx, -R + .02, yf, yb, 'y'), (R - .02, Vx, yf, yb, 'y')): deck(a, b, c, d, fl, al, .165, .05, tint=1.45); cbox(a, b, c, d, fl - .28, fl)
    for a, b in (((-Vx, Vf), (Vx, Vf)), ((Vx, Vf), (Vx, Vb)), ((Vx, Vb), (-Vx, Vb)), ((-Vx, Vb), (-Vx, Vf))): beam((*a, fl - .13), (*b, fl - .13), .1, .17, tint=1.); beam((*a, .12), (*b, .12), .05, .07, tint=.9)
    box(-R - .1, R + .1, yf - .1, yb + .1, -.65, fl - .1, 'stone_block', ch=0, tint=.55, col=True)
    P = [(x, y) for x in (-Vx + .06, -1.5, 1.5, Vx - .06) for y in (Vf + .06, Vb - .06)] + [(x, y) for x in (-Vx + .06, Vx - .06) for y in (-1.3, 1.25)]
    for x, y in P:
        corner = abs(x) > 3 and abs(y) > 3; box(x - .07, x + .07, y - .07, y + .07, -.1, 3.12 if corner or abs(y) > 3 else fl, tint=1.05); box(x - .16, x + .16, y - .16, y + .16, -.6, .04, 'stone_block', ch=.03); cbox(x - .1, x + .1, y - .1, y + .1, -.6, 3.15 if corner or abs(y) > 3 else fl); S.lod or mound(x - .16, x + .16, y - .16, y - .07, .04, .05, x)
    for y in (Vf + .06, Vb - .06): box(-Vx - .32, Vx + .32, y - .065, y + .065, 3.0, 3.17, tint=1.15, cap_mat='plaster_white')
    for x in (-Vx + .06, Vx - .06): box(x - .065, x + .065, Vf - .26, Vb + .26, 3.0, 3.17, tint=1.15, cap_mat='plaster_white')
    if not S.lod:
        for x, y in P:
            if abs(y) > 3:
                for s in (-1, 1): x + s * .5 < Vx and x + s * .5 > -Vx and beam((x + s * .06, y, 2.62), (x + s * .42, y, 2.99), .07, .08, tint=1.2)
    for x0, x1 in ((-Vx + .06, -2.3), (2.3, Vx - .06)): railing([(x0, Vf + .06, fl), (x1, Vf + .06, fl)], .74, tint=1.25); [finial((x, Vf + .06, fl)) for x in (x0, x1)]
    railing([(-Vx + .06, Vf + .06, fl), (-Vx + .06, Vb - .06, fl), (Vx - .06, Vb - .06, fl), (Vx - .06, Vf + .06, fl)], .74, tint=1.25)
    for a, b, c, d, e in ((-2.2, 2.2, Vf - .02, Vf + .55, 1), (2.35, 3.9, Vf + .1, Vf + .8, 2), (-3.9, -2.35, Vf + .1, Vf + .62, 3), (Vx - .5, Vx - .1, -3., 2.9, 4), (-Vx + .1, -Vx + .45, -3., 2.8, 5)): drift(a, b, c, d, fl, .05, e)
    step_stone(0, Vf - .38, 1.75, .6, -.5, .34, .05, 1); step_stone(.35, Vf - .95, 1.6, .58, -.5, .14, .05, 2)
    # ---- walls: glowing shoji on the front, transoms above, timber frame
    zd = fl + 2.2; pan = [(-2.76, -1.04, fl + .02, zd), (1.04, 2.76, fl + .02, zd)]; tr = [(-2.76, -1.04, zd + .2, zd + .62), (-.9, .9, zd + .2, zd + .62), (1.04, 2.76, zd + .2, zd + .62)]
    wall(-R, R, fl, zt, yf, th, tint=PL, tint_in=WALL, holes=[(-.9, .9, fl, zd)], solid=pan + tr); frame(-R, R, fl, zt, yf, (-R, R), (zd + .1, zd + .69), th=th, tint=HON)
    for a, b, c, d in pan: m = (a + b) / 2; shoji(a, m + .025, c, d, yf + .05, 3, 5, .62, glow=True, tint=HON); shoji(m - .025, b, c, d, yf + .085, 3, 5, .62, glow=True, tint=HON, gt=(.92, .82, .66))
    for a, b, c, d in tr: shoji(a, b, c, d, yf + .06, 6, 2, 0, glow=True, tint=HON, frame=.035)
    doorway(1, -.9, fl, yf, -1.78, th=th, lattice_=False); box(-R - .3, R + .3, yf - .1, yf + .02, zd + .7, zd + .98, tint=1.3, cap_mat='plaster_white')
    if not S.lod:
        for s in (-1, 1):
            for i in range(4): spiral(s * (.35 + .62 * i), zd + .845, yf - .105, .085, 1.5, s if i % 2 else -s)
            sweep('wood_dark', [(s * (.1 + .25 * i), yf - .112, zd + .82 + .05 * math.sin(i * 2.5)) for i in range(11)], ring(1, 4), scale=.013 * (1 - np.linspace(0, 1, 11) * .7), tint=1.7, sm=60)
    with at((0, 0, 0), 90):    # right: a second sliding door towards the garden
        a, b = yf, yb; wall(a, b, fl, zt, -R, th, tint=PL, tint_in=WALL, holes=[(-.5, 1.3, fl, zd)]); frame(a, b, fl, zt, -R, (a, b, -1.2), (zd + .1, zd + .69), th=th, tint=HON); planks(a, -.62, fl, fl + .75, -R, .22, .025, tint=1.2); planks(1.44, b, fl, fl + .75, -R, .22, .025, tint=1.2); doorway(2, -.5, fl, -R, -1.62, th=th, lattice_=False)
    with at((0, 0, 0), -90):   # left: plaster with a round window
        a, b = -yb, -yf; wall(a, b, fl, zt, -R, th, tint=PL, tint_in=WALL); frame(a, b, fl, zt, -R, (a, b), (zd + .1, zd + .69), th=th, tint=HON); planks(a, b, fl, fl + .75, -R, .22, .025, tint=1.2); box(a, b, -R - .04, -R + .02, fl + .75, fl + .83, tint=1.2); marumado(-.2, fl + 1.42, -R, .56, th)
    with at((0, 0, 0), 180): wall(-R, R, fl, zt, -yb, th, tint=PL, tint_in=WALL); frame(-R, R, fl, zt, -yb, (-R, -1, 1, R), (zd + .1, zd + .69), th=th, tint=HON); planks(-R, R, fl, fl + .95, -yb, .22, .025, tint=1.2); box(-R, R, -yb - .04, -yb + .02, fl + .95, fl + 1.03, tint=1.2); lattice(-.7, .7, fl + 1.25, fl + 1.95, -yb - .055)
    irimoya_roof((0, 0, 0), 0, 4.62, 4.25, 3.2, 2.3, 1.72, over=1.72, k=.36, lift=.44, lr=2.7, T=.2, seed=8, raf=.235, oni=.8, slides=(((2.2, .5, .5),), (), (), ()))
    for i, (x, y) in enumerate(((-1.95, Vf + .4), (1.95, Vf + .4), (Vx - .4, -.9))): chochin((x, y, 3.13), .17, .5, (1, .86, .62), anchor_i=i + 3 if i < 2 else None, cord=.16)
    if S.lod: return
    # ---- the warm room
    xi, y0, y1 = R - th, yf + th, yb - th; yt = -1.55; cbox(-R, R, yf, yb, .2, fl)
    boards(-xi, xi, y0, yt, fl, tint=(1.6, 1.15, .85)); tatami(-xi, xi, yt, y1, fl + .006, heri='wood_dark', heri_tint=(.75, .45, .4)); flat('wood_dark', -xi, xi, y0, y1, ce, down=True, tint=(2.3, 1.9, 1.5)); cbox(-R, R, yf, yb, ce, ce + .15)
    for i in range(6): y = y0 + (y1 - y0) * (i + .5) / 6; box(-xi, xi, y - .025, y + .025, ce - .05, ce, tint=2.)
    for a, b, c, d in ((-xi, xi, y0, y0 + .09), (-xi, xi, y1 - .09, y1), (-xi, -xi + .09, y0, y1), (xi - .09, xi, y0, y1)): box(a, b, c, d, ce - .12, ce, tint=2.1)
    kx, ky = .15, .45; z = kotatsu((kx, ky, fl), 8, 1.12); cup((kx + .2, ky - .2, z)); mandarins((kx - .12, ky + .05, z)); 
    zabuton((kx - .25, ky + 1.45, fl), 14); zabuton((kx - 1.5, ky + .1, fl), 84); zabuton((kx + .1, ky - 1.45, fl), 2)
    with at((1.93, y0 + .03, fl), 180): cabinet((0, -.42, 0), 0, 1.25, .4, .74); vase((.22, -.2, .74), .3, .1, seed=2, twigs=5); [box(-.45, -.2, -.3, -.12, .74 + .025 * i, .74 + .025 * (i + 1) - .002, PLAIN, ch=.003, tint=t) for i, t in enumerate(((.42, .5, .62), (.9, .85, .72), (.62, .3, .26)))]
    andon((1.1, y0 + .42, fl), 6, .3, .68, i=1, power=1.1)
    # alcove (tokonoma) at the back left with scroll and arrangement, staggered shelves beside it
    box(-xi, -.75, y1 - .72, y1, fl - .05, fl + .14, FLOOR, ch=.012, tint=(1.5, .9, .65), col=True); flat('tatami', -xi + .02, -.78, y1 - .66, y1, fl + .142, tint=(1.2, 1.04, .9)); box(-.79, -.69, y1 - .72, y1 - .6, fl, ce, 'wood_dark', ch=.03, tint=2., col=True); box(-.77, -.71, y1 - .6, y1, fl, ce, PLAIN, ch=0, tint=WALL); box(-xi, -.7, y1 - .7, y1 - .6, fl + 2.2, fl + 2.36, tint=1.9); wall(-xi, -.7, fl + 2.36, ce, y1 - .68, .06, tint=WALL, tint_in=WALL, col=False); cbox(-xi, -.7, y1 - .72, y1 - .6, fl + 2.2, ce)
    with at((0, y1, 0)): scroll((-1.75, 0, fl + 2.05), 0, .5, 1.5, 'sun', KO); vase((-1.2, -.34, fl + .14), .24, .07, (.3, .34, .4), 3, 9, (1.05, .98, .95)); bowl((-2.3, -.3, fl + .14), .09, (.3, .36, .42)); box(-2.45, -2.15, -.42, -.18, fl + .14, fl + .15, 'wood_dark', ch=0, tint=1.5)
    with at((0, y1, 0)):
        for a, b, zz in ((-.7, .35, .95), (.15, 1.15, 1.25)): box(a, b, -.36, 0, fl + zz, fl + zz + .03, FLOOR, ch=.006, tint=(1.6, 1., .72))
        box(.17, .2, -.34, -.02, fl + .98, fl + 1.25, FLOOR, ch=.004, tint=(1.6, 1., .72)); cabinet((.22, -.4, fl), 0, 1.75, .38, .62, 3, .05); jar((-.42, -.18, fl + .98), .1, .19, (.42, .48, .42)); cup((-.1, -.16, fl + .98), saucer=False); cup((.03, -.2, fl + .98), (.8, .78, .7), saucer=False); bowl((.45, -.18, fl + 1.28), .075, (.75, .22, .16), 3); bottle((.7, -.18, fl + 1.28), .22); jar((.93, -.18, fl + 1.28), .09, .15, (.5, .32, .22)); tray((-.25, -.2, fl + .62), .4, .27); kettle((-.25, -.2, fl + .63), .09); cbox(-.7, 1.15, -.36, 0, fl + .95, fl + 1.28)
        bowl((.35, -.2, fl + .62), .07, (.62, .66, .58)); lathe('tatami', [(.02, 0), (.022, .05), (.034, .1), (.001, .1)], (.55, -.2, fl + .62), n=10, tint=1.3)
    with at((-xi, 0, 0), 90): desk((-1.05, -.32, fl), 0, .95, .42); zabuton((-1.05, -.85, fl), 0)
    goban((2.1, 1.75, fl), 90); umbrella((-xi + .16, y0 + .12, fl), 160); sandals((.5, Vf + .75, fl), 6)
    anchor('anchor_lamp_2', (0, .4, 3.0), radius=7, power=.7); chochin((0, .4, ce - .02), .19, .4, (1, .9, .7), text=False)
    anchor('anchor_sit_1', (kx - .25, ky + 1.45, fl + .05), 0); anchor('anchor_sit_2', (1.3, Vf + .42, fl), 0); anchor('anchor_cat', (kx - .55, ky + .98, fl), 150); anchor('anchor_room', (0, (yf + yb) / 2, (fl + ce) / 2), half=(xi + .05, (y1 - y0) / 2 + .05, (ce - fl) / 2 + .05)); anchor('anchor_steam', (kx + .2, ky - .2, z + .1))


def finial(p):
    """bronze giboshi on a railing post"""
    with at(p): box(-.055, .055, -.055, .055, 0, .86, tint=1.25); lathe('tile_roof', [(.06, .86), (.062, .9), (.035, .92), (.058, .97), (.05, 1.02), (.012, 1.06), (.001, 1.07)], n=12, tint=(.85, .9, .8)); mound(-.045, .045, -.045, .045, 1.02, .07, p[0], over=0)


def drift(x0, x1, y0, y1, z, h, seed):
    """thin snow blown over the outer boards, fading inwards with a ragged edge"""
    if S.lod: return
    lx = x1 - x0 > y1 - y0; L = max(x1 - x0, y1 - y0); W = min(x1 - x0, y1 - y0); n = max(6, round(L / .16)); s = np.linspace(0, 1, n + 1); w = W * (.62 + .38 * wob(s * L * 3.2, seed, seed)) * np.sqrt(np.clip(np.minimum(s, 1 - s) * L / .25, 0, 1)); t = np.array([0, .02, .1, .35, .7, .95, 1.]); hh = np.array([0, .6, 1, .9, .55, .22, -.1]) * h
    outer = {1: 1, 2: 1, 3: 1, 4: -1, 5: 1}[seed]; a = s * L; b = t[:, None] * w[None]; H = hh[:, None] * (1 + .3 * wob(a * 4, b * 5, seed)) + z - .001
    if lx: G = np.stack([x0 + np.repeat(a[None], 7, 0), y0 + b, H], -1); grid('snow_cap', G, G[..., :2], sm=80, ao=.4)
    else: G = np.stack([(x1 - b) if outer < 0 else (x0 + b), y0 + np.repeat(a[None], 7, 0), H], -1); grid('snow_cap', G, G[..., :2], sm=80, ao=.4, flip=outer > 0)


def marumado(cx, cz, y, r, th):
    """round window: thick ring, paper disc, lattice clipped to the circle, on both faces"""
    n = 12 if S.lod else 28; t = np.arange(n) / n * 2 * math.pi; o = lambda rr, yy: np.stack([cx + rr * np.cos(t), np.full(n, yy), cz + rr * np.sin(t)], 1)
    for s, yy, m in ((1, y, 'glow_paper'), (-1, y + th, 'shoji')):
        if s < 0 and S.lod: continue
        grid('wood_dark', np.stack([o(r + .08, yy + .01 * s), o(r + .075, yy - .05 * s), o(r + .01, yy - .055 * s), o(r, yy - .012 * s)]), wrap=True, sm=30, tint=1.4, flip=s < 0); V = np.r_[o(r, yy - .014 * s), [A(cx, yy - .014 * s, cz)]]; T = np.array([(n, i, (i + 1) % n) for i in range(n)]); add(m, V, T if s > 0 else T[:, ::-1], sm=0, tint=np.r_[[[.72, .62, .48]] * n, [[1, .93, .8]]] if s > 0 else 1., ao=0)
        for u in np.linspace(-.72, .72, 3 if S.lod else 7): q = r * math.sqrt(1 - u * u); beam((cx + u * r, yy - .028 * s, cz - q), (cx + u * r, yy - .028 * s, cz + q), .018, .024, up=(0, -s, 0), ch=0, caps=(0, 0), sides='trl', tint=1.3, segs=1)
        for u in (-.4, .4): q = r * math.sqrt(1 - u * u); beam((cx - q, yy - .024 * s, cz + u * r), (cx + q, yy - .024 * s, cz + u * r), .024, .02, ch=0, caps=(0, 0), tint=1.3, segs=1)


def log(p, q, r, bow=.1, tint=1.2, n=8, seed=0):
    """barely squared trunk used as a beam"""
    p, q = A(*p), A(*q); t = np.linspace(0, 1, 2 if S.lod else 8); g = rnd('log', *p, seed); P = p + (q - p) * t[:, None]; P[:, 2] += bow * np.sin(math.pi * t) + .015 * np.sin(t * 9 + g.random() * 6); sweep('wood_dark', P, ring(1, 5 if S.lod else n, .3), scale=r * (1.08 - .16 * t + .05 * np.sin(t * 7 + g.random() * 6)), sm=60, tint=tint)


def minka_a():
    W, yf, yb, th = 4.4, -2.9, 2.9, .18; dm, fl, ce, zt = .2, .5, 3.75, 4.0; OC = 'plaster_ochre'; xs = 1.55; OT = (1.05, 1., .95)
    plinth(-W - .12, W + .12, yf - .1, yb + .1, dm - .02, seed=6); step_stone(2.75, yf - .45, 1.8, .55, -.4, .1, .05, 1); step_stone(-1.6, -3.98, 1.5, .5, -.4, .26, .05, 3); step_stone(-1.9, yb + .5, 1.7, .55, -.4, .26, .05, 2)
    dx = 1.85; w1, w2 = (-4.1, -2.35, fl + .75, fl + 2.1), (-2.05, 1.2, fl + .03, fl + 2.12)
    wall(-W, W, dm, zt, yf, th, OC, OC, tint=OT, tint_in=OT, holes=[(dx, dx + 1.8, dm, dm + 2.2)], solid=[w1, w2]); frame(-W, W, dm, zt, yf, (-W, W, -2.2, 1.45), (2.72, 3.3), th=th, w=.17, out=.045, tint=1.15); planks(-4.23, -2.29, dm, fl + .75, yf, .2, .03); planks(3.85, 4.23, dm, 2.6, yf, .2, .03)
    lattice(*w1, yf - .03, pitch=.1, bar=.045, rails=(.5,)); inwin(*w1, yf + th, 2)
    for i in range(4): a = w2[0] + i * (w2[1] - w2[0]) / 4; shoji(a - .012, a + (w2[1] - w2[0]) / 4 + .012, w2[2], w2[3], yf + .05 + .035 * (i % 2), 2, 5, .55, glow=True, tint=1.35, gt=np.array(GLOW) * (1 - .1 * (i % 3)))
    doorway(1, dx, dm, yf, -1.72, th=th)
    # engawa along the living side
    deck(-W, xs - .1, yf - .82, yf + .02, fl, 'x', .17, .05, 1.3); cbox(-W, xs - .1, yf - .82, yf, -.3, fl); box(-W, xs - .1, yf - .8, yf - .7, fl - .2, fl - .05, tint=1.1); [box(x - .06, x + .06, yf - .81, yf - .69, -.4, fl - .05, tint=1.1) for x in (-4.3, -3., -1.5, 0., 1.35)]; drift(-W + .05, xs - .2, yf - .8, yf - .42, fl, .05, 1)
    for rz, k in ((90, 0), (-90, 1)):
        a, b = (yf, yb) if not k else (-yb, -yf)
        with at((0, 0, 0), rz): win = (-.6, .8, 1.9, 2.75) if not k else (-1.4, .2, 1.6, 2.6); wall(a, b, dm, zt, -W, th, OC, OC, tint=OT, tint_in=OT, solid=[win]); planks(a, b, dm, 1.45, -W, .24, .03, battens=True); frame(a, b, dm, zt, -W, (a, b, a + 1.95, b - 1.95), (1.48, 3.3), th=th, w=.17, out=.045, tint=1.15); lattice(*win, -W + .0, rails=(.5,)); inwin(*win, -W + th, 2, 3); loaf([(a + .1, -W - .05, 1.55), (b - .1, -W - .05, 1.55)], .06, .06, seed=rz, over=.012)
    with at((0, 0, 0), 180): wall(-W, W, dm, zt, -yb, th, OC, OC, tint=OT, tint_in=OT, holes=[(1., 2.8, fl, fl + 2.2)], solid=[(-3.6, -2.2, 1.7, 2.6)]); frame(-W, W, dm, zt, -yb, (-W, W, -1.55, .75), (2.84, 3.3), th=th, w=.17, out=.045, tint=1.15); planks(-4.23, .66, dm, 1.45, -yb, .24, .03, battens=True); planks(2.95, 4.23, dm, 1.45, -yb, .24, .03, battens=True); lattice(-3.6, -2.2, 1.7, 2.6, -yb); inwin(-3.6, -2.2, 1.7, 2.6, -yb + th, 2, 3); doorway(2, 1., fl, -yb, -1.72, th=th, lattice_=False); box(.9, 2.9, -yb - .5, -yb, fl - .2, fl - .02, tint=1.3, col=True)
    for x in (-4.3, -1.5, 1.42): box(x - .07, x + .07, yf - .8, yf - .66, fl, 3.0, tint=1.15, col=True)
    log((-W - .3, yf - .73, 3.02), (xs + .2, yf - .73, 3.02), .1, .02)
    thatch_roof((0, 0, 0), 0, W + 1.12, 4.05, 3.42, 4.35, 2.55, over=1.12, seed=21)
    if not S.lod:   # life under the eaves
        for i in range(7): hanging((-3.9 + .3 * i, yf - .73, 2.98), 'persimmon', .62, i)
        for i in range(3): hanging((-.9 + .55 * i, yf - .73, 2.98), 'daikon', .66, i)
        tub((3.95, yf - .4, 0), .25, .36, water=True); basket((-3.7, yf - .42, fl + .04), .2, .22, fill=(1.05, .48, .14)); basket((-3.2, yf - .4, fl), .17, .2); sandals((-1.7, yf - .5, fl + .035), 4)
        with at((4.05, yf, 0), 0): tools((-.1, -.04, .02), 0, ('hoe',))
    chochin((1.62, yf - .5, 2.72), .16, .44, (1, .78, .5), anchor_i=1)
    if S.lod: return
    # ---- one big room: earth floor on the right, boards and mats round the hearth on the left
    xi, y0, y1 = W - th, yf + th, yb - th; cbox(-W, W, yf, yb, -.1, dm); cbox(-W, xs, yf, yb, 0, fl); cbox(xs, xs + .36, y0, y1, 0, .35)
    flat(PLAIN, xs, xi, y0, y1, dm, tint=EARTH); box(xs, xs + .36, y0, y1, .29, .35, FLOOR, tint=(1.45, 1.15, .92)); box(xs + .3, xs + .33, y0, y1, dm, .3, FLOOR, tint=.7); box(xs - .16, xs + .03, y0, y1, .3, fl + .004, 'wood_dark', tint=1.6)
    hx, hy = -1.15, -.1; h = .62
    for a, b, c, d in ((-xi, xs - .16, y0, hy - h), (-xi, xs - .16, hy + h, y1), (-xi, hx - h, hy - h, hy + h), (hx + h, xs - .16, hy - h, hy + h)): boards(a, b, c, d, fl, tint=(1.3, 1.05, .85))
    irori((hx, hy, fl), 1.05, 1.05, ce + .5, 1); tatami(-xi, -2.35, y0 + .1, 2.6, fl + .035)
    # bamboo ceiling with a smoke hole over the hearth, log beams
    for a, b, c, d in ((-xi, hx - .8, y0, y1), (hx + .8, xi, y0, y1), (hx - .8, hx + .8, y0, hy - .8), (hx - .8, hx + .8, hy + .8, y1)): flat('wood_dark', a, b, c, d, ce, down=True, tint=(1.1, .95, .8)); cbox(a, b, c, d, ce, ce + .12)
    for a, b, c, d in ((hx - .8, hx - .74, hy - .8, hy + .8), (hx + .74, hx + .8, hy - .8, hy + .8), (hx - .8, hx + .8, hy - .8, hy - .74), (hx - .8, hx + .8, hy + .74, hy + .8)): box(a, b, c, d, ce - .06, ce + .75, tint=.7, ch=0)
    flat('wood_dark', hx - .8, hx + .8, hy - .8, hy + .8, ce + .75, down=True, tint=.25); cbox(hx - .8, hx + .8, hy - .8, hy + .8, ce + .75, ce + .85)
    for i in range(26): y = y0 + (y1 - y0) * (i + .5) / 26; [rod((a, y, ce - .02), (b, y, ce - .02), .024, 'tatami', n=5, tint=(.75, .6, .42), caps=False) for a, b in (((-xi, xi),) if abs(y - hy) > .8 else ((-xi, hx - .8), (hx + .8, xi)))]
    for x, r in ((-2.9, .13), (.05, .15), (2.75, .13)): log((x, y0, ce - .2), (x + .05, y1, ce - .2), r, .03, 1.25)
    log((-xi, hy + 1.05, ce - .3 + .02), (xi, hy + 1.05, ce - .3 + .02), .14, .04, 1.3); 
    box(xs - .13, xs + .07, hy + .95, hy + 1.15, dm, ce, tint=1.35, ch=.03, col=True)          # the great post
    kamado((3.2, y1 - .5, dm), 0, 1.6, .74, .7); S.anchors.append(('anchor_smoke', [hx, hy, 7.4], 0., None, {}))
    with at((xi, 0, 0), -90): shelf((.3, -.32, dm), 0, 1.3, .3, (.05, .6, 1.15), 1.7, seed=4); tools((1.6, 0, .1), 0, ('mino', 'hat', 'sickle')); tub((-.75, -.35, dm), .24, .36, lid=True)
    [tub((xs + .62 + .0 * i, y1 - .35 - .62 * i, dm), .25, .5, lid=True, tint=(1.2, .9, .7)) for i in range(2)]; basket((2.2, .55, dm), .24, .3, fill=(1.02, .98, .85)); umbrella((4.0, y0 + .12, dm), 180); sandals((xs + .62, -.9, dm), 90)
    with at((-xi, 0, 0), 90): tansu((-1.95, -.44, fl), 0, 1.0, .42, 1.1, tint=(1.1, .75, .58)); jar((-2.15, -.22, fl + 1.1), .11, .22, (.4, .46, .42)); bottle((-1.75, -.2, fl + 1.1), .24)
    futon((-3.45, 1.45, fl + .035), 180, .95, 1.9)
    with at((0, y1, 0)): scroll((-.32, 0, fl + 2.05), 0, .4, 1.3, 'bamboo'); nagamochi((.45, -.3, fl), 0, 1.0, .46, .48); basket((.3, -.3, fl + .48), .17, .18); 
    zabuton((hx, hy + 1.05, fl), 0, .55, 'fabric_indigo', (1.7, 1.5, 1.4)); zabuton((hx + 1.05, hy, fl), 90, .55, 'fabric_indigo', (1.7, 1.5, 1.4)); zabuton((hx, hy - 1.05, fl), 0, .55, 'fabric_indigo', (1.7, 1.5, 1.4)); zenbu((hx + .98, hy + .85, fl), 40); andon((.95, y0 + .35, fl), 0, i=2)
    for i, k in enumerate(('herbs', 'garlic', 'herbs', 'daikon', 'persimmon', 'herbs')): hanging((.7 + .52 * i, hy + 1.05, ce - .4), k, .5, 20 + i)
    anchor('anchor_lamp_3', (3.0, -.6, 2.7), radius=7, power=.75); chochin((3.0, -.6, 3.2), .15, .38, (1, .8, .55), text=False, cord=.12); rod((3., -.6, 3.18), (3., -.6, ce), .006, n=4)
    anchor('anchor_sit_1', (hx, hy + 1.05, fl + .05), 0); anchor('anchor_sit_2', (hx + 1.05, hy, fl + .05), -90); anchor('anchor_cat', (hx - .95, hy - .75, fl), -40); anchor('anchor_room', (0, 0, (dm + ce) / 2), half=(xi + .05, y1 + .05, (ce - dm) / 2 + .05))
