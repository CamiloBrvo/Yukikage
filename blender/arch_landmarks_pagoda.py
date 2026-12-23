"""pagoda_a: five storeys of dark timber after the Yasaka pagoda. bell tower lives in arch_landmarks_shrine.py"""
from arch_landmarks_kit import *
from arch_landmarks_hall import lamp
import numpy as np, math

EAVE0, DZ, N = 4.7, 4.75, 5
RE = [5.85, 5.62, 5.4, 5.2, 5.05]; WH = [2.8, 2.6, 2.42, 2.25, 2.1]; OV = 2.75
WOOD, DEEP, PALE = (1., .96, .92), (.62, .58, .56), (.80, .78, .76)

def roof(i):
    top = i == N - 1; wall = WH[i + 1] + .42 if not top else 0; d = RE[i] - (wall - .1 if not top else .32)
    return Roof('poly', RE[i], ze=EAVE0 + DZ * i, s0=.33, s1=.055 if not top else .085, lift=.55, L=3., p=3.2, ext=.16, n=4, dmax=d, under=.19, ov=OV)

def storey(k, i):
    R, w = roof(i), WH[i]; zf = .95 if i == 0 else float(roof(i - 1).F(roof(i - 1).dmax)) + .02; ze = R.ze
    zp = ze - .19 + R.under * OV - .1; zb = zp - 1.02; hi = not k.q              # wall plate, bracket base
    k.box('wood_dark', (0, 0, (zf + zp) / 2 - .1), (2 * w - .16, 2 * w - .16, zp - zf + .3), sub=1.3, tint=(.7, .66, .64), faces='xXyY')
    ns = 4; bays = np.array([-1, -.36, .36, 1]) * w; z1 = zb - .05
    if i > 0:                                                                   # balcony floor over the roof below
        b = w + .52; k.box('wood_dark', (0, 0, zf - .05), (2 * b, 2 * b, .14), bev=.02, sub=1., tint=PALE)
    for sd in range(4):
        M0 = k.M; k.M = rotz(90 * sd)
        for x in bays[:-1]: k.cyl('wood_dark', (x, -w, zf), (x, -w, zb + .02), .135, .125, seg=(10 if i < 2 else 8) if hi else 5, cuts=2 if hi else 0, caps=(0, 0), tint=WOOD)
        ty = -w - .06
        for z, h in ((zf + .12, .2), (z1 - .1, .2)) + (((zf + (z1 - zf) * .72, .14),) if i == 0 else ()): k.beam('wood_dark', (-w - .1, ty, z), (w + .1, ty, z), .13, h, tint=WOOD, bev=.014 if i < 2 else 0, cuts=3 if hi else 0)
        zt = (zf + (z1 - zf) * .72 - .08) if i == 0 else z1 - .22; zl = zf + .24
        # side bays: lattice windows, warm in the first two storeys
        for g in (-1, 1):
            xa, xb = sorted((g * .36 * w + g * .14, g * w - g * .14)); xm, ww = (xa + xb) / 2, xb - xa; zs = zl + (.62 if i == 0 else .5); lit = i < 2 and sd != 2
            if hi: k.box('glow_paper' if lit else 'wood_dark', (xm, -w + .04, (zs + zt) / 2), (ww, .04, zt - zs), tint=(.8, .62, .45) if lit else (.25, .24, .26), faces='y')
            else: k.box('glow_paper' if lit else 'wood_dark', (xm, -w + .02, (zs + zt) / 2), (ww * .8, .06, (zt - zs) * .8), tint=(.45, .36, .28) if lit else (.25, .24, .26), faces='y')
            if hi:
                n = max(5, round(ww / (.105 if i < 2 else .13)))
                for j in range(1, n): x = xa + ww * j / n; k.beam('wood_dark', (x, -w - .02, zs), (x, -w - .02, zt), .036, .05, bev=0, up=V(0, 1, 0), caps=(0, 0), tint=WOOD)
                for z in (zs, zt): k.beam('wood_dark', (xa - .03, -w - .04, z), (xb + .03, -w - .04, z), .1, .09, tint=WOOD, bev=.012 if i < 2 else 0)
                k.beam('wood_dark', (xa, -w - .02, (zs + zt) / 2), (xb, -w - .02, (zs + zt) / 2), .05, .05, bev=0, tint=WOOD)
                k.box('wood_dark', (xm, -w + .03, (zl + zs) / 2), (ww, .06, zs - zl), sub=.7, tint=DEEP, faces='y')
        # centre: panelled double door
        dw = .36 * w - .15
        if hi:
            for g in (-1, 1):
                k.box('wood_dark', (g * dw / 2, -w + .0, (zl - .04 + zt) / 2), (dw - .03, .08, zt - zl + .04), bev=0, tint=(1., .9, .82), faces='y')
                for z0, zz in ((.06, .30), (.36, .68), (.74, .95)) if i < 2 else ((.06, .42), (.5, .95)):
                    H = zt - zl; k.box('wood_dark', (g * dw / 2, -w - .05, zl + H * (z0 + zz) / 2), (dw - .2, .03, H * (zz - z0)), bev=.012 if i == 0 else 0, tint=(.78, .7, .64), faces='yxXzZ')
                    if i < 2: k.box('metal_gold', (g * (dw - .05), -w - .052, zl + H * z0 - .03), (.1, .012, .05), faces='yxXzZ', tint=(.8, .75, .7))
                k.lathe('metal_gold', [(.05, 0), (.05, .02), (.02, .035), (.0, .036)], (g * .07, -w - .04, (zl + zt) / 2 - .05), 8, ax=(0, -1, 0))
            for g in (-1, 1): k.beam('wood_dark', (g * (dw + .02), -w - .03, zl - .1), (g * (dw + .02), -w - .03, zt), .08, .1, up=V(0, 1, 0), tint=WOOD)
        # plaster between the brackets, wall plate
        k.box('plaster_white', (0, -w + .02, (zb + zp) / 2), (2 * w, .06, zp - zb), sub=1., tint=(.86, .86, .88), faces='y')
        k.beam('wood_dark', (-w - .16, -w, zb - .02), (w + .16, -w, zb - .02), .34, .1, tint=WOOD, cuts=3 if hi else 0)
        k.M = M0
    # brackets
    if hi:
        s = .92; br = bracket(k, 'wood_dark', 2, s, tint=WOOD, cap='plaster_white', capt=(1., .92, .74), fine=False, lite=i > 0); lo = bracket(k, 'wood_dark', 2, s, tint=WOOD, cap='plaster_white', capt=(1., .92, .74), only=True, fine=False)
        for sd in range(4):
            for x in bays[1:3]: k.merge(br, rotz(90 * sd) @ move(x, -w, zb + .03))
            for g in (-1, 1): k.merge(br, rotz(90 * sd) @ move(g * w, -w, zb + .03))
            D = rotz(90 * sd) @ move(w, -w, zb + .03) @ rotz(45); D[:3, 1] *= 1.38; k.merge(lo, D)
            for a, b in zip(bays[:-1], bays[1:]): x = (a + b) / 2; k.M = rotz(90 * sd); k.beam('wood_dark', (x, -w - .02, zb), (x, -w - .02, zb + .42), .1, .1, up=V(0, 1, 0), tint=WOOD); k.frustum('wood_dark', (x, -w - .03, zb + .42), .16, .26, .15, WOOD); k.beam('wood_dark', (x - .4, -w - .03, zb + .63), (x + .4, -w - .03, zb + .63), .1, .11, tint=WOOD); k.M = np.eye(4)
            r = br.R; k.M = rotz(90 * sd); k.beam('wood_dark', (-w - r - .45, -w - r, zb + .03 + br.H + .02), (w + r + .45, -w - r, zb + .03 + br.H + .02), .13, .15, tint=WOOD, end=('plaster_white', 'plaster_white'), endt=(1., .92, .74)); k.beam('wood_dark', (-w - .2, -w, zp + .02), (w + .2, -w, zp + .02), .16, .2, tint=WOOD); k.M = np.eye(4)
    else:
        for sd in range(4):
            k.M = rotz(90 * sd); k.beam('wood_dark', (-w - .5, -w - .3, zp - .25), (w + .5, -w - .3, zp - .25), .6, .34, tint=DEEP)
            for x in bays: k.frustum('wood_dark', (x, -w - .2, zb), .3, .9, .7, WOOD)
            k.M = np.eye(4)
    # roof
    R.soffit(k, 'wood_dark', (.42, .39, .38)); R.eave(k, 'wood_dark', tint=WOOD); R.tiles(k, pitch=.36, r=.085, tint=(.9, .95, 1.)); R.rafters(k, 'wood_dark', pitch=.33 if i < 2 else .42, w=.1, h=.1, cap='plaster_white', capt=(1., .92, .76), tint=WOOD, tint2=WOOD); R.hiprafters(k, 'wood_dark', cap='metal_gold', capt=(.6, .55, .5), tint=WOOD)
    R.snow(k, T=.21, du=.36 if i < 2 else .5, rows=6 if i < 2 else 5, scallop=.022, pitch=.36, seed=i * 7 + 2, bare=.22); R.hips(k, w=.22, h=.34, snow=.12, dend=R.dmax - .02, tint=(.85, .9, 1.))
    # wind bells at the corners
    if hi:
        for sd in R.sides: p = R.P(sd, 1, .12, -.45, True); k.lathe('metal_gold', [(.07, -.2), (.075, -.17), (.055, -.05), (.03, 0), (0, .01)], p, 7, tint=(.45, .5, .42)); k.beam('metal_gold', p, p + UP * .2, .015, .015, bev=0, up=V(1, 0, 0), tint=(.4, .4, .36)); k.box('metal_gold', p - UP * .3, (.09, .012, .1), tint=(.5, .5, .42))
    if i > 0:
        b = w + .47; railing(k, 'wood_dark', [(-b, -b), (b, -b), (b, b), (-b, b)], zf + .02, h=.6, post=1.3 if hi else 3, tint=(1., .93, .88), closed=True, cap='metal_gold', capt=(.65, .6, .55), snow=.055, bev=i < 2) if hi else [k.beam('wood_dark', rotz(90 * sd)[:3, :3] @ V(-b - .2, -b, zf + z), rotz(90 * sd)[:3, :3] @ V(b + .2, -b, zf + z), .09, .1, tint=WOOD) for sd in range(4) for z in (.1, .62)]
    return R

def sorin(k, z):
    """bronze spire: dew basin, inverted bowl, lotus, nine rings, water flame, jewels"""
    T = np.array([.16, .27, .62]); m = 'metal_gold'; hi = not k.q; sg = 14 if hi else 6
    k.box(m, (0, 0, z + .16), (1.0, 1.0, .36), bev=.03, tint=T * .8); k.box(m, (0, 0, z + .37), (1.18, 1.18, .08), bev=.02, tint=T); k.snowpad((0, 0, z + .41), 1.14, 1.14, .1)
    k.lathe(m, [(.46, .4), (.47, .5), (.42, .66), (.28, .8), (.13, .86)] , (0, 0, z), sg, T); k.lathe(m, [(.12, .84), (.2, .92), (.42, 1.06), (.44, 1.1), (.16, 1.1), (.1, 1.16)] , (0, 0, z), sg, T)
    k.cyl(m, (0, 0, z + .8), (0, 0, z + 6.2), .07, .045, seg=8 if hi else 5, tint=T * .8)
    for i in range(9):
        r, zz = .44 - i * .021, z + 1.5 + i * .37
        if hi:
            k.lathe(m, [(r - .05, -.03), (r, -.035), (r + .012, .02), (r, .05), (r - .05, .045), (r - .05, -.03)], (0, 0, zz), 12, T)
            for a in range(4): c = rotz(a * 45 + i * 9)[:3, 0]; k.beam(m, -c * (r - .02) + V(0, 0, zz), c * (r - .02) + V(0, 0, zz), .03, .035, bev=0, tint=T)
            for a in range(4): c = rotz(a * 90 + i * 9)[:3, 0]; k.lathe(m, [(.026, -.1), (.02, -.03), (0, -.02)], c * (r - .01) + V(0, 0, zz - .02), 5, T)
            k.lathe(m, [(.1, -.05), (.12, 0), (.1, .06)], (0, 0, zz), 8, T)
        else: k.lathe(m, [(r * .8, -.06), (r, 0), (r * .8, .06)], (0, 0, zz), 6, T)
    zz = z + 4.95
    for a in range(4):
        c = rotz(a * 90 + 45)[:3, 0]; W = V(-c[1], c[0], 0); pl = [(.05, 0), (.22, .06), (.34, .2), (.30, .34), (.38, .5), (.26, .62), (.24, .8), (.12, .98), (.05, 1.02)]; k.prism(m, pl, V(0, 0, zz) - W * .012, V(0, 0, zz) + W * .012, c, UP, T * 1.1) if hi else None
    k.lathe(m, [(.05, 6.05), (.13, 6.15), (.16, 6.26), (.1, 6.36), (.05, 6.42), (.14, 6.52), (.17, 6.64), (.1, 6.78), (.03, 6.92), (0, 7.0)], (0, 0, z), 10 if hi else 5, T * 1.2)

def build(q=0):
    k = Kit(q, 11); hi = not q
    # stone podium: ashlar faces, coping, steps on the four sides
    k.box('stone_block', (0, 0, -.1), (7.7, 7.7, 1.8), sub=1.1, tint=(.82, .86, .92), faces='xXyY'); k.box('stone_block', (0, 0, .84), (8.0, 8.0, .22), bev=.035, sub=1.2, tint=(.95, .98, 1.)); k.box('stone_block', (0, 0, -.45), (8.3, 8.3, 1.2), bev=.04, tint=(.7, .74, .8), faces='xXyYZ', sub=1.2)
    for sd in range(4):
        k.M = rotz(90 * sd)
        for g in (-1, 1): k.snow([V(g * 1.25, -3.86, .95), V(g * 3.98, -3.86, .95)], .5, .13, seed=sd * 5 + g, step=.3); k.snow([V(g * 1.7, -4.1, .16), V(g * 4.15, -4.1, .16)], .36, .17, seed=sd * 7 + g, step=.35)
        n = 5
        for j in range(n): z = .95 - (j + 1) * .19 + .0; k.box('stone_block', (0, -4.0 - .3 * j - .12, z / 2 - .35), (2.1, .32, z + .7), bev=.02 if hi else 0, tint=(.86, .9, .96), faces='xXyZ')
        for g in (-1, 1): k.prism('stone_block', [(-3.95, .98), (-4.25, .98), (-5.62, .2), (-5.62, -.7), (-3.95, -.7)], (g * 1.05, 0, 0), (g * 1.3, 0, 0), V(0, 1, 0), UP, (.92, .95, 1.)); k.snow([V(g * 1.18, -4.2, .97), V(g * 1.18, -5.6, .2)], .24, .09, step=.3, seg=5)
        k.M = np.eye(4)
    k.box('wood_dark', (0, 0, .97), (2 * WH[0] + .5, 2 * WH[0] + .5, .1), bev=.015, tint=PALE)
    for i in range(N): R = storey(k, i)
    z = float(R.F(R.dmax)) - .1; sorin(k, z)
    for x in (-1.93, 1.93): lamp(k, (x, -3.62, 3.2), 1.15, 'glow_paper', cord=.75)
    return k

def col():
    k = Kit(1); k.box('col', (0, 0, 0), (8.0, 8.0, 1.96)); k.box('col', (0, 0, -.4), (8.3, 8.3, 1.1))
    for sd in range(4): k.M = rotz(90 * sd); k.prism('col', [(-3.9, .96), (-4.15, .96), (-5.6, .02), (-5.6, -.7), (-3.9, -.7)], (-1.3, 0, 0), (1.3, 0, 0), V(0, 1, 0), UP); k.M = np.eye(4)
    for i in range(N):
        R, w = roof(i), WH[i]; zf = .95 if i == 0 else float(roof(i - 1).F(roof(i - 1).dmax)) + .02; zp = R.ze + .2; b = w + .52
        k.box('col', (0, 0, (zf + zp) / 2 - .1), (2 * w + .1, 2 * w + .1, zp - zf + .5)); R.col(k, T=.21, us=(-1, -.7, 0, .7, 1), ds=(0, R.dmax * .5, R.dmax), bottom=-.9)
        k.box('col', (0, 0, zp - .42), (2 * w + .9, 2 * w + .9, .8))
        for sd in range(4):
            k.M = rotz(90 * sd)
            for x in (-w, -.36 * w, .36 * w): k.box('col', (x, -w - .02, (zf + zp) / 2 - .5), (.26, .26, zp - zf - .8), faces='xXy')
            if i: k.box('col', (0, -b + .07, zf + .33), (2 * b + .1, .2, .72), faces='yYZxX')
            k.M = np.eye(4)
        if i: k.box('col', (0, 0, zf - .1), (2 * b, 2 * b, .26))
    r = roof(N - 1); z = float(r.F(r.dmax)); k.box('col', (0, 0, z + .3), (1.1, 1.1, .9)); k.box('col', (0, 0, z + 3.2), (.5, .5, 6))
    return k

ANCHORS = [('anchor_lamp_1', (1.93, -3.62, 3.2), dict(radius=8., power=.9)), ('anchor_lamp_2', (-1.93, -3.62, 3.2), dict(radius=8., power=.9)), ('anchor_lamp_3', (3.0, 1.6, 2.6), dict(radius=5., power=.5)), ('anchor_lamp_4', (-3.0, 1.6, 2.6), dict(radius=5., power=.5)),
           ('anchor_lamp_5', (1.77, -2.72, 7.7), dict(radius=5., power=.5)), ('anchor_lamp_6', (-1.77, -2.72, 7.7), dict(radius=5., power=.5)), ('anchor_lamp_7', (2.72, 1.5, 7.7), dict(radius=5., power=.4)), ('anchor_lamp_8', (-2.72, 1.5, 7.7), dict(radius=5., power=.4))]
AO = dict(ao=1.7, floor=.38, strength=.75)
