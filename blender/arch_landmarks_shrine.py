"""shrine_well (red forest shelter of ref 1) and belltower_a"""
from arch_landmarks_kit import *
from arch_landmarks_hall import RED, REDD, IVORY, WHITE, pend, candle, offering, gable, column
import arch_landmarks_hall as H

def rockring(k, pts, seed=0):
    """rough field stones"""
    r0 = np.random.default_rng(seed)
    for x, y, r, h in pts:
        n = 12 if not k.q else 5; pr = [(r * .92, -.3), (r * 1.02, h * .2), (r * .98, h * .5), (r * .82, h * .78), (r * .52, h * .95), (r * .18, h)]; v0 = r0.random(3); m = k.sub(); m.jit = 0; m.lathe('rock_a', pr, (0, 0, 0), n, np.array([.8, .86, .95]) * (.85 + .3 * v0[0])); d = m.m['rock_a']; v = d['v'][0]; a = np.arctan2(v[:, 1], v[:, 0]); f = 1 + .16 * np.sin(a * 2 + v0[1] * 6) + .1 * np.sin(a * 3 + v0[2] * 6); d['v'][0] = v * np.stack([f * 1.15, f * .9, 1 + .12 * np.sin(a + v0[1] * 9)], 1); k.merge(m, rotz(v0[2] * 360, (x, y, 0)))
        if r0.random() < .75: k.snowpad((x, y, h * .93), r * 1.35, r * 1.15, .09, n=5, rz=v0[2] * 360, pw=2.4)

# ------------------------------------------------------------------ shelter
SR = Roof('gable', 1.95, 2.55, ze=2.72, s0=.40, s1=.155, lift=.10, L=1.6, p=2.4, under=.36, ov=1.6, flare=.22, th=.17, follow=True)
def tag(k, p, l=.3, w=.085, drop=.16, t=RED, mat='wood_red', sw=0.):
    p = np.asarray(p, float); k.beam('wood_dark', p, p - UP * drop, .008, .008, bev=0, up=V(0, 1, 0)); k.box(mat, p - UP * (drop + l / 2), (w, .02, l), bev=.006, tint=t, rz=sw); k.box('wood_dark', p - UP * (drop + .012), (w * 1.1, .026, .03), tint=(.6, .55, .55), rz=sw)
def build_shrine_well(q=0):
    k = Kit(q, 61); hi = not q; k.jit = .1
    k.box('stone_block', (0, 0, -.14), (3.5, 3.3, .60), bev=.05, sub=.8, tint=(.66, .72, .82)); k.box('stone_block', (0, 0, .23), (3.0, 2.8, .22), bev=.045, sub=.8, tint=(.78, .84, .94)); k.box('stone_block', (0, -1.75, -.14), (1.7, .7, .44), bev=.05, tint=(.7, .76, .86))
    for g in (-1, 1): k.snow([V(g * 1.62, -1.5, .155), V(g * 1.62, 1.5, .155)], .26, .13, step=.2); k.snow([V(g * 1.44, -1.2, .335), V(g * 1.44, 1.2, .335)], .16, .07, step=.2)
    k.snow([V(-1.6, 1.53, .155), V(1.6, 1.53, .155)], .24, .14, step=.2); k.snow([V(-1.7, -1.55, .155), V(-.95, -1.55, .155)], .22, .12, step=.15); k.snow([V(.95, -1.55, .155), V(1.7, -1.55, .155)], .22, .12, step=.15)
    rockring(k, [(-1.95, -1.35, .28, .3), (-1.5, -1.95, .22, .2), (-2.05, -.6, .2, .18), (1.95, -1.45, .3, .28), (1.45, -1.98, .2, .2), (2.1, -.75, .2, .2), (1.98, .7, .26, .26), (-2.0, .8, .24, .22), (-1.2, 1.95, .24, .24), (.7, 2.0, .26, .22), (1.7, 1.75, .2, .2), (-.98, -2.0, .15, .15)], 5)
    bx, by, tx, ty, zp = 1.12, 1.0, .93, .86, 2.86; f = lambda z: (z - .3) / (zp - .3); px = lambda z: bx + (tx - bx) * f(z); py = lambda z: by + (ty - by) * f(z)
    for g in (-1, 1):
        for s in (-1, 1): k.box('stone_block', (g * bx, s * by, .36), (.44, .44, .12), bev=.03, tint=(.8, .86, .95)); k.beam('wood_red', (g * bx, s * by, .38), (g * tx, s * ty, zp), .27, .27, up=V(0, 1, 0), bev=.03, tint=RED, cuts=7 if hi else 0); k.box('wood_dark', (g * px(.5), s * py(.5), .47), (.29, .29, .1), tint=(.6, .55, .55), faces='xXyY')
        # side ties, low and high, with wedges
        for z, h, o in ((1.18, .17, .2), (2.22, .18, .26), (2.62, .2, .0)): k.beam('wood_red', (g * px(z), -py(z) - o, z), (g * px(z), py(z) + o, z), .13, h, tint=RED, cuts=2, bev=.015); [k.prism('wood_red', [(0, 0), (.16, 0), (.16, .03), (0, .075)], (g * px(z) - .05, s * (py(z) + .13), z + h / 2), (g * px(z) + .05, s * (py(z) + .13), z + h / 2), V(0, s, 0), UP, REDD) for s in (-1, 1) if o and hi]
    for s in (-1, 1):
        for z, h, o in ((2.22, .2, .34), (2.62, .2, .22)): k.beam('wood_red', (-px(z) - o, s * py(z), z), (px(z) + o, s * py(z), z), .14, h, tint=RED, cuts=5, bev=.018)
        k.box('wood_dark', (0, s * py(2.42), 2.42), (1.8, .05, .2), tint=(.35, .32, .34), faces='yY'); [k.beam('wood_red', (x, s * py(2.42), 2.3), (x, s * py(2.42), 2.54), .1, .1, up=V(0, 1, 0), bev=0, tint=REDD) for x in (-.45, 0, .45)]
        # gable frame
        y = s * 1.2; k.beam('wood_red', (-1.35, y, 2.92), (1.35, y, 2.92), .16, .22, tint=RED, cuts=5, bev=.02); k.beam('wood_red', (0, y, 3.0), (0, y, 4.35), .16, .18, up=V(0, 1, 0), tint=RED, cuts=2); k.beam('wood_red', (-.78, y, 3.45), (.78, y, 3.45), .12, .18, tint=RED, bev=.015); [k.beam('wood_red', (g * .72, y, 3.0), (g * .72, y, 3.4), .13, .13, up=V(0, 1, 0), tint=RED, bev=0) for g in (-1, 1)]
    d = np.linspace(.95, SR.dmax, 7); yy = -(SR.Ey - d); zz = SR.F(d) - .22                       # dark boards behind the gable frames
    for g in (-1, 1): k.prism('wood_dark', [(a, b) for a, b in zip(yy, zz)] + [(-a, b) for a, b in list(zip(yy, zz))[-2::-1]], (0, g * 1.12, 0), (0, g * 1.16, 0), V(1, 0, 0), UP, (.42, .36, .36))
    for g in (-1, 1): k.beam('wood_red', (g * .9, -1.75, 2.80), (g * .9, 1.75, 2.80), .17, .2, tint=RED, cuts=3, bev=.02); k.beam('wood_red', (g * 1.75, -1.7, 2.66), (g * 1.75, 1.7, 2.66), .13, .14, tint=REDD, cuts=3); k.beam('wood_red', (g * 1.0, -1.05, 2.62), (g * 1.85, -1.05, 2.60), .12, .14, tint=RED); k.beam('wood_red', (g * 1.0, 1.05, 2.62), (g * 1.85, 1.05, 2.60), .12, .14, tint=RED)
    # roof, ridge from front to back
    k.M = rotz(90); R = SR; dk = (.62, .68, .78); R.soffit(k, 'wood_dark', (.5, .42, .40), d1=2.5); R.tiles(k, rolls=False, tint=dk, dtop=2.4); R.eave(k, 'wood_red', tint=REDD, h=.1); R.rafters(k, 'wood_red', pitch=.31, w=.08, h=.1, tint=REDD, cap='wood_red', capt=RED, fly=.98)
    R.verge(k, 'tile_roof', w=.16, h=.13, inset=.05, drop=.03, tint=dk, grow=.35, n=11); R.verge(k, 'tile_roof', w=.12, h=.08, inset=.11, drop=-.12, tint=(.5, .55, .64), grow=.3, n=11); R.verge(k, 'wood_red', w=.09, h=.25, inset=.17, drop=-.20, tint=RED, grow=.45, n=11)
    R.snow(k, T=.26, du=.22, rows=8, scallop=.0, seed=8, bare=.10, lip=1.2); R.ridge(k, w=.4, h=.34, rise=.18, over=.12, snow=.24, tint=dk, orn=.62, accent='tile_roof'); k.M = np.eye(4)
    z = float(R.F(R.dmax)); [pend(k, V(0, s * 2.02, z - .62), V(0, s, 0), .52) for s in (-1, 1)]
    # hanging tags on a cord between the front posts, one under the eave
    y = -ty - .16; xs = [-.52, -.34, -.22, .0, .16, .33, .47]; ln = [.26, .34, .30, .36, .28, .34, .26]; dr = [.34, .12, .42, .52, .16, .34, .10]
    for i, x in enumerate(xs): tag(k, (x, y, 2.2), ln[i], .075 + .012 * (i % 3), dr[i], RED if i != 3 else (.5, .4, .4), 'wood_red' if i != 3 else 'wood_dark', sw=(-14, 8, -5, 12, -9, 6, 15)[i])
    [tag(k, (x, 0.35, 2.3), .3, .08, d, RED, sw=a) for x, d, a in ((-.4, .3, 20), (.1, .2, -12), (.5, .42, 7))]
    if hi: k.tube('wood_dark', [V(x, y, 2.215 - .05 * (1 - (x / .9) ** 2)) for x in np.linspace(-.9, .9, 9)], .011, 5); k.tube('wood_dark', [V(1.0 + 1.0 * t, -ty - .1 - .1 * t, 2.2 + .42 * t - .22 * 4 * t * (1 - t) * .6) for t in np.linspace(0, 1, 8)], .011, 5)
    tag(k, (1.62, -ty - .16, 2.38), .36, .085, .18, RED, sw=10)
    # chest with its emblem and two candles
    c = V(.12, .1, .34); offering(k, c, .86, .58, .66); k.box('wood_red', c + UP * .70, (1.0, .70, .07), bev=.018, tint=(.9, .85, .85)); [candle(k, c + V(g * .62, -.32, 0), h, .026, 'snow_cap') for g, h in ((-1, .16), (1, .11))]
    return k
def col_shrine_well():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, 0, -.14), (3.5, 3.3, .6)); B((0, 0, .17), (3.0, 2.8, .34)); B((0, -1.75, -.14), (1.7, .7, .44)); B((.12, .1, .7), (1.0, .7, .76))
    for g in (-1, 1): [k.beam('col', (g * 1.12, s * 1., .3), (g * .93, s * .86, 2.9), .28, .28, bev=0, up=V(0, 1, 0)) for s in (-1, 1)]; B((g * 1.05, 0, 1.18), (.2, 1.9, .2)); B((g * .95, 0, 2.5), (.22, 2.2, .75)); B((0, g * .9, 2.5), (2.4, .22, .75))
    k.M = rotz(90); SR.col(k, T=.26, us=(-1, 1), ds=(0, 1.3, 2.55), bottom=-.5); B((0, 0, float(SR.F(2.55)) + .14), (4.5, .42, .8)); return k
ANCHORS_shrine_well = [('anchor_lamp_1', (.12, -.5, .75), dict(radius=5., power=.55))]
AO_shrine_well = dict(ao=1.2)
def paintf_shrine_well(mat, v):
    c = np.ones((len(v), 3))
    if mat == 'wood_red': a = v[:, 0] * 1.9 + v[:, 1] * 2.3; n = np.clip(noise(a, v[:, 2] * .5, .35, 3.) * 1.4 - .35, 0, 1)[:, None]; g = np.clip(1.05 - v[:, 2], 0, .7)[:, None] * .5; c = c * (1 - .55 * n) * (1 - g)
    return c

# ------------------------------------------------------------------ bell tower
BR = Roof('irimoya', 2.75, 2.55, ze=3.98, s0=.44, s1=.10, lift=.42, L=1.25, p=2.8, ext=.12, Gv=1.6, under=.26, ov=1.55); WD = (1., .95, .9)
def build_belltower_a(q=0):
    k = Kit(q, 71); hi = not q
    k.box('stone_block', (0, 0, .1), (4.1, 4.1, 1.4), sub=.8, tint=(.76, .81, .9), faces='xXyY'); k.box('stone_block', (0, 0, .82), (4.35, 4.35, .18), bev=.035, sub=.9, tint=(.92, .96, 1.)); k.box('stone_block', (0, 0, -.3), (4.5, 4.5, .8), bev=.04, sub=1.2, tint=(.7, .75, .84))
    for j in range(4): z = .91 - .2 * (j + 1); k.box('stone_block', (0, -2.2 - .3 * j - .1, z / 2 - .3), (1.7, .36, z + .6), bev=.02, tint=(.88, .92, 1.), faces='xXyZ')
    for g in (-1, 1): k.prism('stone_block', [(-2.1, .95), (-2.35, .95), (-3.45, .2), (-3.45, -.6), (-2.1, -.6)], (g * .85, 0, 0), (g * 1.07, 0, 0), V(0, 1, 0), UP, (.92, .96, 1.)); k.snow([V(g * .96, -2.3, .95), V(g * .96, -3.42, .2)], .22, .08, step=.25, seg=5); k.snow([V(g * 1.2, -2.0, .905), V(g * 2.1, -2.0, .905)], .3, .13); k.snow([V(g * 2.02, -1.9, .905), V(g * 2.02, 2.1, .905)], .3, .14)
    k.snow([V(-2.1, 2.02, .905), V(2.1, 2.02, .905)], .3, .13)
    bx, tx, zp = 1.55, 1.12, 3.9; p = lambda z: bx + (tx - bx) * (z - .9) / (zp - .9)
    for g in (-1, 1):
        for s in (-1, 1): k.lathe('stone_block', [(.34, 0), (.33, .08), (.26, .13)], (g * bx, s * bx, .9), 12 if hi else 6, (.85, .9, .97)); k.cyl('wood_dark', (g * bx, s * bx, 1.0), (g * tx, s * tx, zp), .17, .15, seg=12 if hi else 6, cuts=5 if hi else 0, tint=WD, caps=(0, 0))
        for z, h, o in ((1.35, .2, .28), (3.3, .22, .3), (3.78, .24, .3)):
            for M in (np.eye(4), rotz(90)):
                if z < 2 and M[0, 0] == 1: continue                              # the front and the back stay open at the bottom
                k.M = M; P = g * p(z); k.beam('wood_dark', (-p(z) - o, P, z), (p(z) + o, P, z), .13, h, tint=WD, cuts=4, bev=.015, end=('plaster_white', 'plaster_white'), endt=IVORY); k.M = np.eye(4)
    for sd in range(4):
        k.M = rotz(90 * sd); k.box('plaster_white', (0, -p(3.55) + .02, 3.55), (2 * p(3.5), .05, .3), tint=(.85, .85, .84), faces='yY'); k.beam('wood_dark', (0, -p(3.55), 3.4), (0, -p(3.55), 3.68), .12, .12, up=V(0, 1, 0), tint=WD); k.beam('wood_dark', (-tx - .35, -tx, 3.95), (tx + .35, -tx, 3.95), .34, .1, tint=WD)
        k.M = np.eye(4)
    if hi:
        br = bracket(k, 'wood_dark', 1, .78, tint=WD, cap='plaster_white', capt=IVORY)
        for sd in range(4): [k.merge(br, rotz(90 * sd) @ move(x, -tx, 3.98)) for x in (-tx, 0, tx)]; k.M = rotz(90 * sd); k.box('plaster_white', (0, -tx + .02, 4.2), (2 * tx, .05, .46), tint=(.8, .8, .8), faces='y'); r = tx + br.R; k.beam('wood_dark', (-r - .3, -r, 3.98 + br.H + .03), (r + .3, -r, 3.98 + br.H + .03), .12, .13, tint=WD); k.M = np.eye(4)
    else: k.box('wood_dark', (0, 0, 4.2), (2.8, 2.8, .5), tint=(.6, .56, .54))
    R = BR; R.soffit(k, 'wood_dark', (.5, .46, .44)); R.eave(k, 'wood_dark', tint=WD); R.tiles(k, pitch=.32, r=.078, tint=(.9, .95, 1.)); R.rafters(k, 'wood_dark', pitch=.27, w=.08, h=.095, cap='plaster_white', capt=IVORY, tint=WD); R.hiprafters(k, 'wood_dark', w=.15, h=.19, cap='metal_gold', tint=WD); R.snow(k, T=.28, du=.3, rows=7, scallop=.024, pitch=.32, seed=12, bare=.08, lip=1.4); R.hips(k, w=.2, h=.32, snow=.13, dend=R.D + .08, tint=(.85, .9, 1.)); R.ridge(k, w=.34, h=.42, rise=.14, snow=.18, tint=(.85, .9, 1.), orn=1., accent='metal_gold')
    red = H.RED; g0 = Kit(q, 5); gable(g0, R, back=.36); g0.m['wood_dark'] = g0.m.pop('wood_red'); k.merge(g0)
    # beam that carries the bell, the bell, the striking log
    k.box('wood_dark', (0, 0, 4.04), (2.3, 2.3, .06), tint=(.45, .42, .4), faces='z'); [k.beam('wood_dark', (-1.1, y, 3.86), (1.1, y, 3.86), .16, .2, tint=WD) for y in (-.62, .62)]; k.beam('wood_dark', (0, -1.12, 3.7), (0, 1.12, 3.7), .24, .26, tint=WD, bev=.025, cuts=2)
    T = np.array([.14, .27, .75]); z = 1.98; sg = 24 if hi else 8; m = 'metal_gold'
    k.lathe(m, [(.36, .1), (.42, .0), (.50, -.02), (.525, .03), (.515, .10), (.495, .12), (.485, .30), (.50, .31), (.50, .35), (.482, .36), (.468, .62), (.482, .63), (.482, .66), (.465, .67), (.45, .98), (.462, .99), (.462, 1.02), (.44, 1.03), (.41, 1.14), (.33, 1.23), (.18, 1.28), (0, 1.29)] if hi else [(.4, 0), (.52, .02), (.47, .6), (.44, 1.0), (.3, 1.25), (0, 1.29)], (0, 0, z), sg, T, caps=(0, 0)); k.lathe('wood_dark', [(.40, .1), (.38, .9)], (0, 0, z), 10, (.1, .1, .1), caps=(0, 0)) if hi else None
    if hi:
        for a in range(4):                                                        # four fields of bosses, crossed bands, lotus for the log
            k.M = rotz(90 * a + 45); [k.lathe(m, [(.021, 0), (.018, .025), (.008, .04), (0, .042)], (x, -.45, z + h), 5, T * 1.15, ax=(x * .8, -1, 0)) for x in (-.17, -.057, .057, .17) for h in (.73, .82, .91)]; k.M = rotz(90 * a); k.beam(m, (0, -.482, z + .34), (0, -.448, z + 1.0), .03, .09, bev=0, up=V(0, 1, 0), tint=T * 1.1); k.M = np.eye(4)
        for g in (-1, 1): k.lathe(m, [(.12, 0), (.11, .02), (.06, .035), (0, .036)], (g * .478, 0, z + .33), 12, T * 1.3, ax=(g, 0, 0))
        k.tube(m, [V(0, .11 * math.cos(t), z + 1.27 + .2 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .038, 6, T); k.beam('metal_gold', (0, 0, z + 1.42), (0, 0, 3.75), .05, .05, bev=0, up=V(0, 1, 0))
    L0, L1, zl = .60, 2.15, z + .33; k.cyl('wood_light', (L0, 0, zl), (L1, 0, zl), .115, .125, seg=12 if hi else 6, cuts=3, tint=(.82, .76, .7), bev=.015); [k.cyl('metal_gold', (x, 0, zl), (x + .06, 0, zl), .13, seg=12 if hi else 6) for x in (.72, 1.95)]
    for x, y in ((.85, 0), (1.75, 0)): [k.tube('straw', [V(x, s * .12, zl), V(x, s * .3, 3.75)], .014, 5, up=V(0, 1, 0)) for s in (-1, 1)]; k.lathe('straw', [(.135, -.03), (.145, 0), (.135, .03)], (x, 0, zl), 10, ax=(1, 0, 0))
    k.tube('straw', [V(1.45, 0, zl - .1), V(1.45, -.03, zl - .45), V(1.44, 0, zl - .85)], .018, 5, up=V(0, 1, 0)); k.lathe('straw', [(.05, -.16), (.03, 0)], (1.44, 0, zl - .85), 7); k.beam('wood_dark', (.75, -1.1, 3.72), (.75, 1.1, 3.72), .1, .12, tint=WD); k.beam('wood_dark', (1.0, -.33, 3.68), (1.85, -.33, 3.68), .07, .1, tint=WD); k.beam('wood_dark', (1.0, .33, 3.68), (1.85, .33, 3.68), .07, .1, tint=WD)
    return k
def col_belltower_a():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, 0, .1), (4.35, 4.35, 1.62)); B((0, 0, -.3), (4.5, 4.5, .8)); k.prism('col', [(-2.1, .91), (-2.25, .91), (-3.4, .05), (-3.4, -.6), (-2.1, -.6)], (-1.07, 0, 0), (1.07, 0, 0), V(0, 1, 0), UP)
    for g in (-1, 1): [B((g * 1.42, s * 1.42, 2.4), (.52, .52, 3.2)) for s in (-1, 1)]; B((g * 1.42, 0, 1.35), (.2, 3.0, .22)); B((g * 1.17, 0, 3.7), (.24, 2.9, 1.05)); B((0, g * 1.17, 3.7), (2.9, .24, 1.05))
    B((0, 0, 2.62), (.95, .95, 1.3)); B((1.38, 0, 2.31), (1.55, .24, .24)); B((0, 0, 4.2), (2.7, 2.7, .5)); BR.col(k, T=.28, us=(-1, -.72, 0, .72, 1), ds=(0, 1.15, 2.55), bottom=-.4); B((0, 0, float(BR.F(2.55)) + .15), (3.5, .34, .75)); return k
ANCHORS_belltower_a = [('anchor_bell', (0, 0, 2.6), {})]
AO_belltower_a = dict(ao=1.3)
