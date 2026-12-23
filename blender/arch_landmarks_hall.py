"""hall_a: vermilion shrine hall, open front, deep hip-and-gable roof with a step canopy, thick rope, altar with mirror and candles. Also the vermilion timber helpers shared with the gate."""
from arch_landmarks_kit import *
import numpy as np, math
RED, REDD, IVORY, WHITE = (1., 1., 1.), (.62, .58, .58), paint('ffb858'), (.98, .97, .95)
GREEN, GREEND, BLUE, BLACK = paint('2c7355'), paint('1c4a3c'), paint('2b5b94'), paint('26262a')
SG = dict(tint=(.78, .82, .9))

def lattice(k, x0, x1, y, z0, z1, n=None, t=GREEN, back=GREEND, mat='plaster_white', depth=.05, frame=True):
    """renji window in the plane y (outside = -Y): green bars in a red frame"""
    xm, w = (x0 + x1) / 2, x1 - x0; k.box(mat, (xm, y + .03, (z0 + z1) / 2), (w, .03, z1 - z0), tint=back, faces='yY')
    if not k.q:
        n = n or max(4, round(w / .11))
        for i in range(n): x = x0 + w * (i + .5) / n; k.prism(mat, [(-.032, .01), (0, -.035), (.032, .01)], (x, y, z0), (x, y, z1), V(1, 0, 0), V(0, 1, 0), t, caps=(0, 0))
    if frame:
        for z in (z0, z1): k.beam('wood_red', (x0 - .05, y - .01, z), (x1 + .05, y - .01, z), .12, .1, tint=RED)
        for x in (x0, x1): k.beam('wood_red', (x, y - .01, z0), (x, y - .01, z1), .1, .1, up=V(0, 1, 0), tint=RED)

def strut(k, x, y, z, h, t=RED):
    """frog-leg strut (kaerumata) between two brackets"""
    k.prism('wood_red', [(-.42, 0), (-.22, 0), (-.12, h * .45), (0, h * .62), (.12, h * .45), (.22, 0), (.42, 0), (.34, h * .3), (.16, h * .8), (.1, h), (-.1, h), (-.16, h * .8), (-.34, h * .3)] if not k.q else [(-.4, 0), (.4, 0), (.1, h), (-.1, h)], (x, y - .05, z), (x, y + .03, z), V(1, 0, 0), UP, t)

def gable(k, R, wall=WHITE, back=.5):
    """timbered triangle under the verge of an irimoya roof, barge boards and pendant"""
    X = R.Gv - back; d0 = R.Ex - X; d = np.linspace(d0, R.dmax, 7 if not k.q else 3); y = -(R.Ey - d); z = R.F(d) - .1; zb = float(R.F(d0)) - .1
    for g in (-1, 1):
        k.prism('plaster_white', [(a, b) for a, b in zip(y, z)] + [(-a, b) for a, b in list(zip(y, z))[-2::-1]], (g * (X - .06), 0, 0), (g * X, 0, 0), V(0, 1, 0), UP, wall, caps=(g < 0, g > 0))
        if not k.q:
            H = z[-1] - zb; k.beam('wood_red', (g * (X + .05), y[0], zb + .2), (g * (X + .05), -y[0], zb + .2), .14, .24, tint=RED); k.beam('wood_red', (g * (X + .05), 0, zb), (g * (X + .05), 0, z[-1]), .12, .2, up=V(0, 1, 0), tint=RED); k.beam('wood_red', (g * (X + .05), y[0] * .5, zb + H * .52), (g * (X + .05), -y[0] * .5, zb + H * .52), .12, .18, tint=RED)
            for s in (-1, 1): k.beam('wood_red', (g * (X + .05), s * y[0] * .42, zb), (g * (X + .05), s * y[0] * .42, zb + H * .52), .12, .14, up=V(0, 1, 0), tint=RED); k.beam('wood_red', (g * (X + .04), s * y[0] * .75, zb + .2), (g * (X + .04), s * y[0] * .2, zb + H * .55), .08, .12, tint=RED)
            c = V(g * (R.Gv - .02), 0, R.F(R.dmax) - .28); pend(k, c, V(g, 0, 0), .55)
    R.verge(k, 'wood_red', w=.08, h=.27, inset=.06, drop=-.08, d0=R.D - .05, tint=RED)
    if not k.q:
        for g in (-1, 1):                                                       # tile ridges that run down beside the verge
            for s in (-1, 1): d = np.linspace(R.D + .05, R.dmax - .1, 7); P = np.stack([np.full(7, g * (R.Gv - .24)), s * -(R.Ey - d), R.F(d) - .02], 1); k.sweep('tile_roof', P, [(-.1, 0), (.1, 0), (.08, .26), (-.08, .26)], (.9, .95, 1.)); k.snow(P + UP * .24, .2, .12, step=.4, seg=5)

def pend(k, c, n, s=.5, mat='wood_red', t=RED):
    """gegyo: carved pendant under the peak of a gable"""
    S = np.cross(UP, n); o = [(0, .42), (.26, .30), (.40, .02), (.52, -.10), (.44, -.30), (.24, -.26), (.16, -.46), (0, -.62)]; k.prism(mat, [(a * s, b * s) for a, b in o] + [(-a * s, b * s) for a, b in o[-2:0:-1]], c - n * .03, c + n * .04, S, UP, t); k.lathe('metal_gold', [(.11 * s, 0), (.11 * s, .02), (.05 * s, .04), (0, .045)], c + n * .04, 8, ax=n)

def tier(k, cols, z, zt, steps, s, inter=True, plaster=True, band=.0, half=None):
    """bracket tier round a rectangle of columns: cols = list of (x, y, rot degrees, corner). returns the bracket kit"""
    br = bracket(k, 'wood_red', steps, s, tint=RED, cap='plaster_white', capt=IVORY, fine=steps < 2); lo = bracket(k, 'wood_red', steps, s, tint=RED, cap='plaster_white', capt=IVORY, only=True, fine=False)
    if not k.q:
        for x, y, r, c in cols:
            k.merge(br, rotz(r, (x, y, z)))
            if c: D = rotz(r + 45, (x, y, z)); D[:3, 1] *= 1.4; k.merge(lo, D)
    else: [k.frustum('wood_red', (*(V(x, y) + rotz(r)[:2, :2] @ V(0, -.2)), z), .3, .95, zt - z, REDD) for x, y, r, c in cols]
    return br

def rectwall(k, X, Y, z, zt, w=.08, tint=WHITE, sub=.7):
    for sd in range(4): k.M = rotz(90 * sd); a, b = (X, Y) if sd % 2 == 0 else (Y, X); k.box('plaster_white', (0, -b + .03, (z + zt) / 2), (2 * a, .06, zt - z), sub=sub, tint=tint, faces='yY'); k.M = np.eye(4)
def rectbeam(k, X, Y, z, w, h, over=.25, tint=RED, cap=True, mat='wood_red', cuts=2):
    for sd in range(4): k.M = rotz(90 * sd); a, b = (X, Y) if sd % 2 == 0 else (Y, X); k.beam(mat, (-a - over, -b, z), (a + over, -b, z), w, h, tint=tint, cuts=cuts if not k.q else 0, end=('plaster_white', 'plaster_white') if cap and over > .1 else None, endt=IVORY); k.M = np.eye(4)
def column(k, x, y, z0, z1, r=.19, mat='wood_red', tint=RED, base=True):
    k.cyl(mat, (x, y, z0), (x, y, z1), r, r * .94, seg=14 if not k.q else 6, cuts=5 if not k.q else 0, tint=tint)
    if base and not k.q: k.lathe('metal_gold', [(r + .012, .0), (r + .018, .03), (r + .012, .16), (r + .0, .17)], (x, y, z0), 14, (.8, .75, .7), caps=(0, 0))

def irimoya(k, R, seed, rp=.3, tp=.36, T=.33, ridge=.55, wallback=.5, bare=.05, lip=1.5):
    R.soffit(k, 'wood_red', (.60, .54, .54)); R.eave(k, 'wood_red', tint=RED, h=.14); R.tiles(k, pitch=tp, r=.088, tint=(.9, .95, 1.)); R.rafters(k, 'wood_red', pitch=rp, w=.095, h=.11, cap='plaster_white', capt=IVORY, tint=RED, tint2=RED); R.hiprafters(k, 'wood_red', w=.18, h=.24, cap='metal_gold', tint=RED)
    R.snow(k, T=T, du=.36, rows=8, scallop=.028, pitch=tp, seed=seed, bare=bare, lip=lip); R.hips(k, w=.24, h=.38, snow=.15, dend=R.D + .1, tint=(.85, .9, 1.)); R.ridge(k, w=.4, h=ridge, rise=.22, snow=.2, tint=(.85, .9, 1.), orn=1.15, accent='metal_gold'); gable(k, R, back=wallback)

# ------------------------------------------------------------------ hall
X, Y, FL, CT = 4.6, 2.9, 1.0, 4.0; BX = [-4.6, -1.95, 1.95, 4.6]; BY = [-2.9, 0, 2.9]
ROOF = Roof('irimoya', 6.95, 5.05, ze=4.78, s0=.40, s1=.075, lift=.55, L=2.3, p=3., ext=.16, Gv=4.6, under=.24, ov=2.15)
def canopy():
    c = Roof('gable', 2.75, 7.0, ze=ROOF.ze - .60, s0=.31, s1=0, lift=.10, L=1.6, p=3, under=.24, ov=1.9); c.sides = c.sides[:1]; c.dmax = 2.75; return c

def rope(k, a, b, sag, r=.13, turns=9):
    """shimenawa: two thick straw strands twisted together, straw tassels and white paper zigzags"""
    n = 72 if not k.q else 8; t = np.linspace(0, 1, n + 1); base = a + (b - a) * t[:, None] - UP * (sag * 4 * t * (1 - t))[:, None]; th = r * (.45 + .55 * np.sin(np.pi * t) ** .7); ph = t * turns * 2 * math.pi; N = V(0, 1, 0)
    for o in ((0, math.pi) if not k.q else (0,)):
        P = base + (np.cos(ph + o) * th * .5)[:, None] * UP + (np.sin(ph + o) * th * .5)[:, None] * N if not k.q else base; seg = 8 if not k.q else 5; ang = np.arange(seg + 1) * 2 * math.pi / seg; G = P[:, None] + (th[:, None] * (.62 if not k.q else 1) * np.cos(ang))[..., None] * UP + (th[:, None] * (.62 if not k.q else 1) * np.sin(ang))[..., None] * N; al = np.linspace(0, np.linalg.norm(b - a), n + 1)
        k.grid('straw', G, np.stack([np.broadcast_to(al[:, None], G.shape[:2]), np.broadcast_to(ang / 6.28 * r * 4, G.shape[:2])], -1), (1., .96, .86))
    if k.q: return
    for i, u in enumerate((.2, .4, .6, .8)): p = base[int(u * n)] - UP * r * .7; k.lathe('straw', [(.075, -.42), (.06, -.2), (.03, -.02), (.02, .05)], p, 7, (1., .94, .82))
    for u in (.1, .3, .5, .7, .9):
        p = base[int(u * n)] - UP * r * .8 + V(0, -.05, 0); x = 0
        for j in range(4): q = p + V((j % 2) * .07 - .03, -.012 * j, -.13 * j); k.box('plaster_white', q - UP * .07, (.10, .008, .15), tint=(1, 1, 1))

def candle(k, p, h=.22, r=.025, mat='plaster_white'): k.cyl(mat, p, V(*p) + UP * h, r, seg=7, tint=(1, .97, .9)); k.lathe('glow_fire', [(.004, 0), (.016, .025), (.012, .055), (0, .1)], V(*p) + UP * (h + .005), 6)

def offering(k, c, w=1.5, d=.72, h=.72):
    c = np.asarray(c, float); k.box('wood_red', c + UP * h * .5, (w, d, h - .1), bev=.012, tint=REDD, sub=.6)
    for x in (-1, 1):
        for y in (-1, 1): k.box('wood_red', c + V(x * (w / 2 - .02), y * (d / 2 - .02), h * .5), (.1, .1, h), bev=.012, tint=RED)
    for z in (.1, h - .06): k.box('wood_red', c + UP * z, (w + .08, d + .08, .1), bev=.015, tint=RED, faces='xXyY' if z > .2 else 'xXyYzZ')
    for i in range(9 if not k.q else 0): x = (i - 4) * w / 9.6; k.prism('wood_red', [(-.045, 0), (.045, 0), (0, .05)], c + V(x, -d / 2, h - .02), c + V(x, d / 2, h - .02), V(1, 0, 0), UP, RED)
    if not k.q: k.lathe('metal_gold', [(.15, 0), (.15, .012), (.12, .02), (0, .02)], c + V(0, -d / 2 - .01, h * .5), 14, ax=(0, -1, 0)); k.lathe('wood_red', [(.09, 0), (.09, .012), (0, .012)], c + V(0, -d / 2 - .025, h * .5), 6, REDD, ax=(0, -1, 0))

def build_hall_a(q=0):
    k = Kit(q, 21); hi = not q
    # stone podium
    k.box('stone_block', (0, .1, -.15), (12.6, 9.0, 1.0), sub=1.2, faces='xXyY', **SG); k.box('stone_block', (0, .1, .3), (12.9, 9.3, .16), bev=.03, sub=1.3, tint=(.9, .94, 1.)); k.snowpad((-5.0, -4.3, .375), 2.6, .7, .16); k.snowpad((5.0, -4.3, .375), 2.6, .7, .14)
    for g in (-1, 1): k.snow([V(g * 6.2, -4.4, .37), V(g * 6.2, 4.6, .37)], .5, .15)
    k.snow([V(-6.2, 4.5, .37), V(6.2, 4.5, .37)], .5, .15)
    # raised floor and veranda on short posts
    vx, vy = 5.75, 4.05; k.box('wood_red', (0, 0, FL - .07), (2 * vx, 2 * vy, .14), bev=.02, sub=1.1, tint=(.30, .95, .9)); rectbeam(k, vx - .1, vy - .1, FL - .2, .12, .16, over=.18)
    for x in np.linspace(-vx + .25, vx - .25, 7):
        for y in (-vy + .25, vy - .25): k.beam('wood_red', (x, y, .3), (x, y, FL - .12), .18, .18, up=V(0, 1, 0), tint=RED)
    for y in np.linspace(-vy + .25, vy - .25, 5)[1:-1]:
        for x in (-vx + .25, vx - .25): k.beam('wood_red', (x, y, .3), (x, y, FL - .12), .18, .18, up=V(0, 1, 0), tint=RED)
    k.box('plaster_white', (0, 0, .62), (2 * vx - 1.4, 2 * vy - 1.4, .6), tint=BLACK, faces='xXyY')
    if hi:
        for i in range(1, 12): x = -vx + i * 2 * vx / 12; k.box('wood_red', (x, -vy + .55, FL + .001), (.012, 1.1, .004), tint=(.2, .18, .18), faces='Z')
        P = lambda p: railing(k, 'wood_red', p, FL, h=.68, post=1.25, tint=RED, cap='metal_gold', capt=(.95, .9, .8), snow=.06, proj=.2)
        b = .1; P([(-1.75, -vy + b), (-vx + b, -vy + b), (-vx + b, vy - b), (vx - b, vy - b), (vx - b, -vy + b), (1.75, -vy + b)])
        for g in (-1, 1): k.beam('wood_red', (g * 1.75, -vy + b, FL - .3), (g * 1.75, -vy + b, FL + .85), .15, .15, up=V(0, 1, 0), tint=RED, bev=.02); giboshi(k, (g * 1.75, -vy + b, FL + .85), .085, 'metal_gold')
    # steps with stringers
    for j in range(4): z = FL - .2 * (j + 1); k.box('wood_red' if j < 3 else 'stone_block', (0, -vy - .16 - .32 * j, z - .05), (3.3, .4, .1), bev=.012, tint=REDD if j < 3 else (.9, .94, 1.)); k.box('wood_red', (0, -vy - .02 - .32 * j, z - .1), (3.2, .04, .24), tint=(.4, .36, .36), faces='y')
    k.box('stone_block', (0, -vy - 1.7, .02), (4.6, 2.6, .3), bev=.03, sub=1.2, tint=(.9, .94, 1.)); k.box('stone_block', (0, -vy - 1.7, -.4), (4.9, 2.9, .9), sub=1.2, **SG)
    for g in (-1, 1): k.beam('wood_red', (g * 1.72, -vy - .0, FL - .1), (g * 1.72, -vy - 1.4, .25), .12, .3, tint=RED); k.beam('wood_red', (g * 1.75, -vy, FL + .6), (g * 1.75, -vy - 1.32, .85), .09, .09, tint=RED, bev=.01); k.snow([V(g * 1.75, -vy - .1, FL + .625), V(g * 1.75, -vy - 1.25, .92)], .1, .05); k.beam('wood_red', (g * 1.75, -vy - 1.36, .1), (g * 1.75, -vy - 1.36, .98), .15, .15, up=V(0, 1, 0), tint=RED, bev=.02); giboshi(k, (g * 1.75, -vy - 1.36, .98), .085, 'metal_gold')
    # frame
    for x in BX:
        for y in BY:
            if abs(x) > 4 or y != 0: column(k, x, y, FL, CT)
    rectbeam(k, X, Y, CT - .12, .16, .22, over=.35); rectbeam(k, X, Y, CT + .06, .4, .1, over=.3, cap=False)
    for sd in (1, 2, 3): k.M = rotz(90 * sd); a, b = (X, Y) if sd == 2 else (Y, X); [k.beam('wood_red', (-a, -b, z), (a, -b, z), .16, .18, tint=RED, cuts=3) for z in (FL + .1, FL + 1.0, CT - .62)]; k.M = np.eye(4)
    k.beam('wood_red', (-X, -Y, CT - .62), (X, -Y, CT - .62), .14, .2, tint=RED, cuts=6)
    for g in (-1, 1): k.beam('wood_red', (g * X, -Y, FL + .1), (g * 1.95, -Y, FL + .1), .16, .2, tint=RED)
    k.box('plaster_white', (0, -Y + .02, CT - .37), (2 * X, .05, .32), sub=1, tint=WHITE, faces='yY')
    # walls: back and sides (seen from both faces), front side bays with green lattices
    z0, z1 = FL + .1, CT - .1; w = .12
    for x0, x1, y in ((-X, X, Y),): k.box('plaster_white', (0, y, (z0 + z1) / 2), (2 * X, w, z1 - z0), sub=.7, tint=WHITE)
    for g in (-1, 1):
        k.box('plaster_white', (g * X, 0, (z0 + z1) / 2), (w, 2 * Y, z1 - z0), sub=.7, tint=WHITE)
        for y0, y1 in ((-2.72, -.18), (.18, 2.72)):
            k.M = rotz(90 * g); lattice(k, *(sorted((g * y0, g * y1))), -X - .10, FL + 1.12, CT - .74, back=GREEND); k.M = np.eye(4)
        lattice(k, *sorted((g * 2.2, g * 4.36)), -Y - .02, FL + .95, CT - .74); k.box('wood_red', (g * 3.28, -Y + .02, FL + .55), (2.2, .06, .8), tint=REDD, sub=.6, faces='yY'); k.box('plaster_white', (g * 3.28, -Y + .07, FL + 1.6), (2.2, .04, 1.4), tint=WHITE, faces='Y')
        for x in (2.15, 4.4): k.beam('wood_red', (g * x, -Y, FL), (g * x, -Y, CT - .6), .14, .14, up=V(0, 1, 0), tint=RED)
        k.beam('wood_red', (g * 3.28, -Y - .02, FL + .1), (g * 3.28, -Y - .02, FL + .95), .07, .09, up=V(0, 1, 0), tint=RED)
    # brackets, struts and roof
    zb, zt = CT + .11, ROOF.ze + .22; rectwall(k, X - .02, Y - .02, zb - .02, zt, sub=.9)
    cols = [(x, -Y, 0, 0) for x in BX] + [(x, Y, 180, 0) for x in BX] + [(X, y, 90, 0) for y in BY] + [(-X, y, 270, 0) for y in BY]; br = tier(k, cols, zb, zt - .1, 1, 1.0)
    for g, r in ((-1, 0), (1, 180)):
        for a in (-3.28, 0, 3.28): k.M = rotz(r); strut(k, a, -Y - .02, zb, .44); k.M = np.eye(4)
    rectbeam(k, X + br.R, Y + br.R, zb + br.H + .06, .14, .16, over=.45)
    rectbeam(k, X, Y, zt - .1, .16, .2, over=.2, cap=False)
    irimoya(k, ROOF, 5)
    # canopy over the steps
    c = canopy(); c.soffit(k, 'wood_red', (.60, .54, .54)); c.eave(k, 'wood_red', tint=RED, h=.13); c.tiles(k, pitch=.36, r=.088, tint=(.9, .95, 1.), dtop=1.9); c.rafters(k, 'wood_red', pitch=.3, w=.09, h=.1, cap='plaster_white', capt=IVORY, tint=RED, fly=.97); c.snow(k, T=.33, du=.34, rows=4, lip=1.4, scallop=.028, pitch=.36, seed=5)
    for g in (-1, 1): d = np.linspace(-.02, 2.1, 5); P = np.stack([np.full(5, g * 2.7), -(7.0 - d), c.F(d) - .22 + c.lift * c.g(d)], 1); k.bar('wood_red', P, .08, .3, tint=RED); k.beam('wood_red', (g * 2.05, -6.3, .15), (g * 2.05, -6.3, 3.35), .26, .26, up=V(0, 1, 0), tint=RED, bev=.035, cuts=4 if hi else 0); k.box('stone_block', (g * 2.05, -6.3, .16), (.52, .52, .14), bev=.03, tint=(.85, .9, .97)); k.box('metal_gold', (g * 2.05, -6.3, .34), (.285, .285, .16), faces='xXyY', tint=(.8, .75, .7)); (k.merge(bracket(k, 'wood_red', 1, .8, tint=RED, cap='plaster_white', capt=IVORY), move(g * 2.05, -6.3, 3.35)) if hi else None); k.beam('wood_red', (g * 2.05, -6.3, 3.1), (g * 2.05, -Y, 3.55), .15, .22, tint=RED, cuts=3)
    n = 10 if hi else 3; t = np.linspace(-1, 1, n + 1); k.bar('wood_red', np.stack([t * 2.35, t * 0 - 6.3, 3.12 + .14 * (1 - t * t)], 1), .2, .3, tint=RED, bev=.03); [k.plate('plaster_white', (g * 2.357, -6.3, 3.12), (g, 0, 0), .17, .26, tint=IVORY) for g in (-1, 1)]; k.beam('wood_red', (-2.55, -6.3, 3.9), (2.55, -6.3, 3.9), .16, .18, tint=RED); strut(k, 0, -6.3, 3.4, .42)
    rope(k, V(-1.9, -6.48, 3.02), V(1.9, -6.48, 3.02), .34, .15)
    offering(k, (0, -3.35, FL))
    if hi:                                                                        # suzu bell with its cloth rope
        k.lathe('metal_gold', [(.03, -.17), (.09, -.15), (.135, -.105), (.162, -.05), (.168, -.012), (.182, -.012), (.182, .012), (.168, .012), (.162, .05), (.135, .105), (.09, .15), (.03, .17), (.03, .22)], (0, -3.6, 3.15), 18); P = np.stack([np.zeros(9), np.full(9, -3.6) + .02 * np.sin(np.arange(9)), np.linspace(2.98, 2.0, 9)], 1); [k.tube('plaster_white', P + V(x, 0, 0), .032, 6, tint=paint(h), up=V(0, 1, 0)) for x, h in ((-.03, 'c23a2c'), (.03, 'f0ead8'))]; k.lathe('plaster_white', [(.085, -.22), (.05, -.05), (.03, 0)], (0, -3.6, 2.0), 7, paint('c23a2c'))
    # inside: ceiling, dais, altar, mirror, candles, lamps
    k.box('wood_red', (0, 0, CT + .12), (2 * X - .1, 2 * Y - .1, .06), sub=1.2, tint=(.26, .9, .9), faces='z')
    if hi:
        for x in np.linspace(-X, X, 8)[1:-1]: k.beam('wood_red', (x, -Y, CT + .07), (x, Y, CT + .07), .1, .12, bev=0, tint=REDD)
        for y in np.linspace(-Y, Y, 5)[1:-1]: k.beam('wood_red', (-X, y, CT + .07), (X, y, CT + .07), .1, .12, bev=0, tint=REDD)
    k.box('wood_red', (0, 2.05, FL + .15), (6.4, 1.5, .3), bev=.02, sub=.9, tint=(.42, .9, .85)); k.box('wood_red', (0, 2.3, FL + .7), (2.6, .7, .8), bev=.015, sub=.7, tint=(.7, .7, .7)); k.box('wood_red', (0, 2.3, FL + 1.13), (2.9, .85, .07), bev=.015, tint=REDD); k.box('wood_red', (0, 1.5, FL + .5), (1.7, .4, .4), bev=.012, tint=REDD); k.box('plaster_white', (0, 1.5, FL + .71), (1.3, .44, .02), tint=(1, 1, .97))
    if hi:
        k.box('plaster_white', (0, 2.82, FL + 1.95), (2.8, .03, 1.6), tint=paint('7c1f1c'), faces='yxXzZ'); k.lathe('metal_gold', [(.38, 0), (.40, .02), (.37, .045), (.34, .03)], (0, 2.35, FL + 1.68), 24, (.6, .6, .6), ax=(0, -1, 0), caps=(0, 0)); k.lathe('plaster_white', [(.35, 0), (.35, .03), (0, .034)], (0, 2.35, FL + 1.68), 24, paint('8f7a52'), ax=(0, -1, 0)); k.lathe('wood_red', [(.2, 0), (.2, .05), (.1, .1), (.12, .16)], (0, 2.35, FL + 1.165), 10, REDD)
        for g in (-1, 1):
            for x, h in ((.75, .3), (1.05, .22), (1.3, .15)): k.lathe('metal_gold', [(.07, 0), (.05, .02), (.02, .05), (.02, .12), (.05, .14)], (g * x, 2.2, FL + 1.165), 8); candle(k, (g * x, 2.2, FL + 1.3), h)
            k.lathe('plaster_white', [(.05, 0), (.11, .1), (.09, .22), (.04, .27), (.055, .32)], (g * .45, 2.25, FL + 1.165), 10, (.95, .97, 1.)); k.box('wood_red', (g * .4, 1.5, FL + .76), (.28, .28, .1), bev=.01, tint=RED); [k.lathe('plaster_white', [(.05, 0), (.07, .04), (.05, .085), (0, .1)], (g * .4 + a, 1.5 + b, FL + .81), 8, paint(c)) for a, b, c in ((-.06, -.05, 'e8892e'), (.06, -.05, 'e8892e'), (0, .06, 'f3efe6'))]
            lamp(k, V(g * 2.6, .2, 3.05)); lamp(k, V(g * 3.3, -3.55, 3.1))
            for j, (a, b, z) in enumerate(((0, 0, 0), (.56, 0, 0), (.28, 0, .5))): c0 = V(g * (3.05 + a), 2.3, FL + .3 + z); k.lathe('straw', [(.23, 0), (.26, .1), (.27, .24), (.26, .38), (.23, .48), (0, .47)], c0, 12, (1., .96, .9)); k.lathe('plaster_white', [(.15, 0), (.0, .006)], c0 + V(0, -.265, .24), 12, paint(('c23a2c', '2b5b94', 'c23a2c')[j]), ax=(0, -1, 0)); k.tube('straw', [c0 + V(.268 * math.cos(t), .268 * math.sin(t), .4) for t in np.linspace(0, 6.283, 13)], .02, 4, (.8, .75, .65))
    return k

def lamp(k, c, s=1., glow='glow_fire', red='wood_red', cord=.55):
    """hexagonal hanging temple lantern: gilt frame, warm panes"""
    c = np.asarray(c, float); sg = 6; k.lathe(glow, [(.13 * s, -.17 * s), (.15 * s, .15 * s)], c, sg, (1., .82, .6), caps=(0, 0)); k.lathe('metal_gold', [(.05 * s, -.26 * s), (.14 * s, -.22 * s), (.17 * s, -.17 * s), (.13 * s, -.165 * s)], c, sg); k.lathe('metal_gold', [(.16 * s, .15 * s), (.27 * s, .16 * s), (.26 * s, .185 * s), (.12 * s, .27 * s), (.04 * s, .33 * s), (.03 * s, .4 * s), (0, .41 * s)], c, sg)
    if not k.q: [k.beam('metal_gold', c + V(math.cos(a) * .135, math.sin(a) * .135, -.17) * s, c + V(math.cos(a) * .155, math.sin(a) * .155, .16) * s, .018 * s, .018 * s, bev=0, up=V(0, 1, 0)) for a in np.arange(6) * math.pi / 3]
    k.beam('metal_gold', c + UP * .4 * s, c + UP * (.4 * s + cord), .014, .014, bev=0, up=V(0, 1, 0), tint=(.5, .45, .4))

def col_hall_a():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); vx, vy = 5.75, 4.05
    B((0, .1, -.12), (12.9, 9.3, 1.0)); B((0, 0, .7), (2 * vx, 2 * vy, .6)); B((0, -5.75, -.32), (4.7, 2.7, 1.0))
    k.prism('col', [(-vy + .1, 1.0), (-vy - .02, 1.0), (-vy - 1.45, .12), (-vy - 1.45, -.3), (-vy + .1, -.3)], (-1.8, 0, 0), (1.8, 0, 0), V(0, 1, 0), UP)
    for g in (-1, 1): B((g * (vx - .1), 0, FL + .36), (.2, 2 * vy, .76)); B((g * 3.75, -vy + .1, FL + .36), (4.0, .2, .76)); B((g * X, 0, 3.15), (.32, 2 * Y + .3, 4.7)); B((g * 3.28, -Y, 2.7), (2.65, .3, 3.6)); B((g * 1.95, -Y, 2.7), (.38, .38, 3.6)); B((g * 2.05, -6.3, 1.9), (.28, .28, 4.0))
    B((0, vy - .1, FL + .36), (2 * vx, .2, .76)); B((0, Y, 3.15), (2 * X + .3, .32, 4.7)); B((0, -Y, CT + .5), (2 * X + .3, .3, 2.0)); B((0, 0, CT + .4), (2 * X, 2 * Y, .6)); B((0, 2.05, FL + .15), (6.4, 1.5, .3)); B((0, 2.3, FL + .6), (2.9, .85, 1.2)); B((0, 1.5, FL + .35), (1.7, .42, .72)); B((0, -3.35, FL + .36), (1.6, .8, .72)); B((0, -6.3, 3.3), (4.6, .24, .5))
    for g in (-1, 1): B((g * 3.33, 2.3, FL + .5), (1.1, .5, .9))
    ROOF.col(k, T=.33, us=(-1, -.72, 0, .72, 1), ds=(0, 2.35, 5.05), bottom=-.75); canopy().col(k, T=.33, us=(-1, 1), ds=(0, 2.2), bottom=-.3); z = float(ROOF.F(5.05)); B((0, 0, z + .2), (9.6, .4, .95))
    return k
ANCHORS_hall_a = [('anchor_lamp_1', (2.6, .2, 3.0), dict(radius=7., power=.9)), ('anchor_lamp_2', (-2.6, .2, 3.0), dict(radius=7., power=.9)), ('anchor_lamp_3', (3.3, -3.75, 3.0), dict(radius=7., power=.8)), ('anchor_lamp_4', (-3.3, -3.75, 3.0), dict(radius=7., power=.8)), ('anchor_lamp_5', (0, .9, 3.3), dict(radius=5., power=.4)),
                  ('anchor_room', (0, 0, 2.5), dict(half=(4.5, 2.8, 1.55))), ('anchor_sit_1', (1.3, .1, FL), dict(rot=math.pi)), ('anchor_sit_2', (-1.3, .1, FL), dict(rot=math.pi)), ('anchor_cat', (4.9, -3.2, FL), dict(rot=.3))]
AO_hall_a = dict(ao=1.8, samples=20)
