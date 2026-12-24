"""Furniture and props of the interiors c, on top of arch_houses_kit / arch_houses_props (imported, never edited). Origin on the floor, front to -y. ATL = the painted atlas of interiors_c_tex.py."""
import math
import numpy as np
import common as C
from arch_houses_kit import *
from arch_houses_props import *
import interiors_c_tex as X
ATL = 'cloth_c'; C.SHARED[ATL] = ('ffffff', 1); N = X.N
LW = 'wood_light'; BAM = (1.15, 1.12, .72); IRON = (.6, .6, .65); BLACK = (.16, .13, .13); GOLDT = 1.15; ASH = (.5, .49, .47); FL = FLOOR
UPR = (1.15, .8, .62); PALEW = (1.15, 1.05, .9)


# ------------------------------------------------------------------------------------------------ painted surfaces
def cuv(cell, u, v, pad=2.):
    """atlas UV of the fraction (u right, v up) of a cell"""
    x, y, w, h = X.CELL[cell]; u, v = np.asarray(u, float), np.asarray(v, float); return np.stack([(x + pad + u * (w - 2 * pad)) / N, 1 - (y + h - pad - v * (h - 2 * pad)) / N], -1)
def skin(cell, P, U=None, V=None, flip=False, tint=1., both=False, ao=.7, sm=80):
    """grid (rows from the bottom, cols) wearing a cell, or the part U x V of it"""
    P = np.asarray(P, float); r, c = P.shape[:2]; u0, u1 = U or (0, 1); v0, v1 = V or (0, 1); u, v = np.meshgrid(np.linspace(u0, u1, c), np.linspace(v0, v1, r)); uv = cuv(cell, u, v); grid(ATL, P, uv, flip=flip, tint=tint, ao=ao, sm=sm)
    if both: grid(ATL, P, uv, flip=not flip, tint=np.multiply(tint, .8), ao=ao, sm=sm)
def pic(cell, x0, x1, z0, z1, y, back=False, n=1, tint=1., ao=.6, U=None, V=None):
    xs = np.linspace(x0, x1, n + 1); P = np.array([[(x, y, z) for x in xs] for z in np.linspace(z0, z1, n + 1)]); skin(cell, P[:, ::-1] if back else P, tint=tint, ao=ao, U=U, V=V)
def picflat(cell, x0, x1, y0, y1, z, tint=1., n=1, ao=.8, U=None, V=None): skin(cell, [[(x, y, z) for x in np.linspace(x0, x1, n + 1)] for y in np.linspace(y0, y1, n + 1)], tint=tint, ao=ao, U=U, V=V)
def sheet(cell, o, rz=0, w=.24, h=.36, curl=.03, tint=1.):
    """paper lying about, two corners lifted"""
    with at(o, rz): x, y = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 5)); z = .004 + curl * np.clip(np.abs(x * .8 + y * .7) - .75, 0, 1) ** 1.6; skin(cell, np.stack([x * w / 2, y * h / 2, z], -1), tint=tint, ao=.5)
def hang(cell, x0, x1, z0, z1, y, wave=.02, folds=3, both=True, tint=1., rod_=True, nx=12, nz=5, seed=0, U=None, V=None):
    """cloth or paper hanging from a rod at z1"""
    u, v = np.meshgrid(np.linspace(0, 1, 3 if S.lod else nx + 1), np.linspace(0, 1, 2 if S.lod else nz + 1)); yy = y + wave * np.sin(u * 6.283 * folds + seed) * (1.05 - v) - wave * .5 * np.sin(v * 3.1 + seed); skin(cell, np.stack([x0 + u * (x1 - x0), yy, z0 + v * (z1 - z0) + .3 * wave * np.sin(u * 7 + seed) * (1 - v)], -1), both=both, tint=tint, U=U, V=V)
    if rod_: rod((x0 - .06, y, z1 + .008), (x1 + .06, y, z1 + .008), .013, 'wood_dark', n=6, tint=1.2)
def kake(cell, o, rz=0, w=.5, h=1.38):
    """hanging scroll with its rollers, top centre at o"""
    with at(o, rz):
        a = w / 2; P = [[(x, -.016 - .012 * math.sin(k * 3.14), -h + h * k) for x in (-a, 0, a)] for k in np.linspace(0, 1, 5)]; skin(cell, P, ao=.4); rod((-a - .035, -.022, -h), (a + .035, -.022, -h), .018, 'wood_dark', n=7, tint=.7); rod((-a, -.014, 0), (a, -.014, 0), .01, 'wood_dark', n=5)
        [beam((s * a * .6, -.01, 0), (0, -.01, .13), .005, .005, 'wood_dark', ch=0, segs=1) for s in (-1, 1)]
def screen(cell, o, rz=0, n=6, w=.42, h=1.5, fold=20, U=(0, 1), frame_=(.35, .16, .12), back='wave', col=True):
    """folding screen: one painting across n panels, patterned back, lacquered rim with metal corners"""
    x, y = -n * w / 2 * math.cos(math.radians(fold)), 0.
    with at(o, rz):
        for i in range(n):
            s = 1 if i % 2 else -1
            with at((x, y, 0), rz=fold * s):
                for a, b in ((0, .028), (w - .028, w)): box(a, b, -.014, .014, .01, h, 'wood_dark', ch=.004, tint=frame_, var=0)
                for a, b in ((.01, .038), (h - .028, h)): box(.028, w - .028, -.014, .014, a, b, 'wood_dark', ch=.004, tint=frame_, var=0)
                u0 = U[0] + (U[1] - U[0]) * i / n; u1 = U[0] + (U[1] - U[0]) * (i + 1) / n; pic(cell, .028, w - .028, .038, h - .028, -.006, U=(u0, u1), n=2); pic(back, .028, w - .028, .038, h - .028, .006, back=True, tint=.75)
                [box(a, a + .05, -.017, -.012, b, b + .05, 'metal_gold', ch=0, tint=.9) for a in (.0, w - .05) for b in (.01, h - .05)]
            x += w * math.cos(math.radians(fold)); y += w * math.sin(math.radians(fold * s))
        L = n * w * math.cos(math.radians(fold)) / 2; col and cbox(-L, L, -.1, .1, 0, h)
def panel_noren(cell, x0, x1, z0, z1, y, n=2, tint=1.):
    """shop curtain: every panel wears the middle of the painted cell"""
    rod((x0 - .14, y, z1 + .01), (x1 + .14, y, z1 + .01), .02, LW, n=7, tint=BAM); w = (x1 - x0) / n
    for i in range(n): hang(cell, x0 + i * w + .008, x0 + (i + 1) * w - .008, z0, z1, y - .01, .026, 1.5, rod_=False, nx=8, nz=5, seed=i * 2.3, V=(.27, .71), tint=tint)
    if not S.lod: [box(x0 + (x1 - x0) * k / (2 * n) - .018, x0 + (x1 - x0) * k / (2 * n) + .018, y - .03, y + .026, z1 - .03, z1 + .035, 'wood_dark', ch=0, tint=.9) for k in range(1, 2 * n, 2)]


# ------------------------------------------------------------------------------------------------ small general things
def bamboo(p0, p1, r=.02, tint=BAM, n=7, step=.32, caps=True):
    p0, p1 = A(*p0), A(*p1); L = np.linalg.norm(p1 - p0); k = max(1, round(L / step)) if not S.lod else 1; P, s = [p0], [r]
    for i in range(1, k): c = p0 + (p1 - p0) * i / k; d = (p1 - p0) / L * .008; P += [c - d, c, c + d]; s += [r, r * 1.16, r]
    sweep(LW, P + [p1], ring(1, 5 if S.lod else n), scale=s + [r], tint=tint, sm=50, caps=caps)
def rope(P, r=.012, tint=(1.05, .95, .75), n=5, mat='straw'): sweep(mat, P, ring(1, n), scale=[r] * len(P), tint=tint, sm=70)
def sag(p, q, d=.1, n=7): t = np.linspace(0, 1, n)[:, None]; return A(*p) * (1 - t) + A(*q) * t - Z * d * 4 * t * (1 - t)
def ball(o, r, mat=PLAIN, tint=1., n=9, k=6, sq=1.): lathe(mat, [(max(r * math.cos(a), .001), r * sq * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, k)], o, n=n, sm=80, tint=tint)
def crate(o, rz=0, w=.6, d=.42, h=.4, tint=(1.05, .95, .8), label=None, open_=False, col=True, rope_=False):
    """slatted trade crate"""
    with at(o, rz):
        a, b = w / 2, d / 2; g = h / 3
        for i in range(3): z0, z1 = i * g + .008, (i + 1) * g - .008; box(-a, a, -b, b, z0, z1, LW, ch=.006, tint=np.multiply(tint, .9 + .1 * (i % 2)), segs=1) if not open_ or i == 0 else [box(*q, z0, z1, LW, ch=.006, tint=tint, segs=1) for q in ((-a, a, -b, -b + .02), (-a, a, b - .02, b), (-a, -a + .02, -b, b), (a - .02, a, -b, b))]
        [box(sx * (a + .008) - .022, sx * (a + .008) + .022, sy * (b + .008) - .022, sy * (b + .008) + .022, 0, h + .004, LW, ch=.005, tint=np.multiply(tint, .8), segs=1) for sx in (-1, 1) for sy in (-1, 1)]
        if label: s = min(h * .32, .13); pic(label, -s, s, h / 2 - s, h / 2 + s, -b - .004)
        if rope_: [rope([(x, -b - .02, 0), (x, -b - .02, h + .012), (x, b + .02, h + .012), (x, b + .02, 0)], .011) for x in (-a * .5, a * .5)]
        col and cbox(-a, a, -b, b, 0, h)
def bale(o, rz=0, L=.74, r=.215, seed=0, col=False, squash=.9, lo=False):
    """straw rice bale lying along x, bound with four ropes"""
    g = rnd('bale', seed, *o); pr = [(.001, -L / 2 - .006), (r * .84, -L / 2 + .012)]
    for i in range(4): x = -L / 2 + L * (.14 + .24 * i); pr += [(r * .93, x - .02), (r * .99, x), (r * .93, x + .02)]
    pr += [(r * .84, L / 2 - .012), (.001, L / 2 + .006)]; tn = np.ones((len(pr), 3)) * (.92 + .2 * g.random()) * np.array((1.12, 1.03, .82)); 
    for i in range(4): tn[2 + 3 * i:5 + 3 * i] *= np.array([[.6], [.74], [.6]])
    with at(A(*o) + A(0, 0, r * squash), rz + 4 * (g.random() - .5)):
        with at((0, 0, 0), ry=90): lathe('straw', pr, n=6 if S.lod else 9 if lo else 10, sm=60, tint=tn)
    if col: 
        with at(o, rz): cbox(-L / 2, L / 2, -r * .95, r * .95, 0, 2 * r * .95)
def sack(o, r=.2, h=.42, tint=(1.0, .93, .78), tie=True, label=None, seed=0):
    """cloth sack, tied at the neck"""
    with at(o, 57 * seed):
        p = [(r * .7, 0), (r * 1.0, .04), (r * 1.06, h * .35), (r * .92, h * .68), (r * .42, h * .86), (r * .2, h * .92), (r * .42, h * 1.04), (r * .3, h * 1.06), (.001, h * .98)]; n = 12; R = np.array([[(q * math.cos(t) * (1 + .06 * math.sin(3 * t + z * 9 + seed)), q * math.sin(t) * (1 + .05 * math.sin(4 * t + seed)), z) for t in np.arange(n) / n * 6.283] for q, z in p]); grid('tatami', R, wrap=True, sm=70, tint=tint)
        if tie: lathe('straw', [(r * .2, h * .9), (r * .29, h * .92), (r * .2, h * .945)], n=8, tint=.7)
    if label: 
        with at(o): t = np.linspace(-.5, .5, 5); skin(label, [[(r * 1.085 * math.sin(q), -r * 1.085 * math.cos(q), z) for q in t] for z in np.linspace(h * .16, h * .56, 3)])
def coil(o, r=.16, k=4, w=.02): [lathe('straw', [(r - w, i * w * 1.5), (r, i * w * 1.5 + w), (r + w, i * w * 1.5), (r, i * w * 1.5 - w * .6), (r - w, i * w * 1.5)], (o[0] + .012 * math.sin(i * 2), o[1] + .012 * math.cos(i * 3), o[2] + w), n=12, tint=1. - .12 * (i % 2)) for i in range(k)]
def booklet(o, rz=0, n=1, tints=((.32, .4, .55), (.75, .62, .42), (.55, .22, .2))): 
    with at(o, rz): [box(-.075, .075, -.105, .105, .02 * i, .02 * i + .017, PLAIN, ch=0, tint=tints[i % len(tints)], var=.1) for i in range(n)]
def rolls(o, rz=0, n=6, L=.5, r=.022, cols=((1.1, 1.05, .92),), seed=0):
    """a heap of paper or silk rolls along x"""
    g = rnd('rolls', seed, *o); k, row, i = 0, 0, 0; per = max(1, math.ceil((math.sqrt(8 * n + 1) - 1) / 2))
    with at(o, rz):
        while k < n:
            for j in range(per - row):
                if k >= n: break
                y, z = (j - (per - row - 1) / 2) * r * 2.04, r + row * r * 1.76; dx = (g.random() - .5) * .05; c = cols[k % len(cols)]
                with at((dx, y, z), ry=90): lathe(PLAIN, [(.001, -L / 2), (r * .5, -L / 2), (r * .55, -L / 2 + .003), (r, -L / 2), (r, L / 2), (r * .5, L / 2), (.001, L / 2 - .003)], n=8, sm=40, tint=c)
                k += 1
            row += 1
def candle(o, h=.12, stand=.3, i=None, power=.75, radius=5.5, color='warm'):
    """iron candle holder, wax candle, flame"""
    with at(o):
        lathe('tile_roof', [(.001, 0), (.075, 0), (.08, .012), (.02, .025), (.011, .05), (.011, stand - .03), (.05, stand - .02), (.052, stand), (.001, stand)], n=10, tint=IRON); lathe(PLAIN, [(.017, stand), (.017, stand + h * .9), (.013, stand + h), (.001, stand + h - .004)], n=8, tint=(1.25, 1.12, .9)); lathe('glow_fire', [(.001, stand + h + .004), (.011, stand + h + .022), (.007, stand + h + .045), (.001, stand + h + .07)], n=6, sm=80, ao=0)
        if i: anchor(f'anchor_lamp_{i}', (0, 0, stand + h + .1), radius=radius, power=power, color=color)
def lampbox(o, rz=0, w=.24, h=.46, i=None, power=.85, tint=(1, .9, .7), foot='wood_dark', ft=.5, mark=None):
    """low square paper lamp with a flared lacquer foot"""
    with at(o, rz):
        a = w / 2; box(-a - .03, a + .03, -a - .03, a + .03, 0, .03, foot, ch=.006, tint=ft); box(-a - .01, a + .01, -a - .01, a + .01, .03, .06, foot, ch=.006, tint=ft)
        for q in range(4):
            with at((0, 0, 0), rz=90 * q): glowpane(-a, a, .06, h, -a + .004, tint); box(-a - .008, -a + .012, -a - .008, -a + .012, .05, h + .012, foot, ch=.003, tint=ft); box(-a, a, -a - .006, -a + .01, h - .006, h + .012, foot, ch=.003, tint=ft); box(-a, a, -a - .004, -a + .006, .06 + (h - .06) * .62, .068 + (h - .06) * .62, foot, ch=0, tint=ft)
        flat('glow_paper', -a + .02, a - .02, -a + .02, a - .02, h - .06, tint=.55, ao=0)
        if i: anchor(f'anchor_lamp_{i}', (0, 0, h * .8), radius=6.5, power=power)
def globe(p, r=.2, cord=.5, tint=(1, .85, .6), i=None, power=.9, radius=6.5, sq=.82, hoop=.45):
    """round paper lantern on a cord from p"""
    x, y, z = p; c = z - cord - r * sq; pr, tn = [], []
    for k in range(7): a = -1.25 + 2.5 * k / 6; pr.append((r * math.cos(a), c + r * sq * math.sin(a))); tn.append(np.multiply(tint, .55 + .45 * math.cos(a * .9)));  k < 6 and (pr.append((r * .97 * math.cos(a + .21), c + r * sq * .985 * math.sin(a + .21))), tn.append(np.multiply(tint, .5)))
    lathe('glow_paper', pr, (x, y, 0), n=12, sm=70, tint=np.array(tn), ao=0); [lathe('wood_dark', [(.001, q), (r * .34, q), (r * .34, q + .025), (.001, q + .025)], (x, y, 0), n=10, tint=hoop) for q in (c - r * sq * .97 - .012, c + r * sq * .97 - .012)]; rod((x, y, c + r * sq), (x, y, z), .006, 'wood_dark', n=4, tint=.6, caps=False)
    if i: anchor(f'anchor_lamp_{i}', (x, y, c), radius=radius, power=power)
def embers(o, r=.12, k=7, seed=0):
    lathe(PLAIN, [(r * 1.5, -.012), (r * 1.1, .006), (r * .5, .018), (.001, .02)], o, n=12, sm=80, tint=ASH)
    for q in range(k): g = rnd('em', q, seed); t = q * 2.4; d = r * .6 * math.sqrt(q / k); s = .02 + .012 * g.random(); box(o[0] + d * math.cos(t) - s, o[0] + d * math.cos(t) + s, o[1] + d * math.sin(t) - s * .7, o[1] + d * math.sin(t) + s * .7, o[2] + .005, o[2] + .035 + .012 * g.random(), 'glow_fire' if q % 3 else 'wood_dark', ch=.006, tint=(1, .5, .3) if q % 3 else .3, ao=0)
def hibachi(o, r=.24, h=.27, tint=(.3, .42, .55), kettle_=True, fire=True, rim=1.):
    """glazed brazier: ash, embers, trivet, kettle, tongs"""
    with at(o):
        p = [(.62, 0), (.66, .03), (.9, .3), (1, .62), (.97, .85), (1.0, 1), (.86, 1), (.84, .84), (.001, .8)]; lathe(PLAIN, [(r * a, h * b) for a, b in p], n=18, tint=np.array([np.multiply(tint, (1.25 if i in (2, 5) else 1.) * rim) for i in range(len(p))])); embers((0, 0, h * .84), r * .5)
        if kettle_: [rod((r * .42 * math.cos(q), r * .42 * math.sin(q), h * .8), (r * .36 * math.cos(q), r * .36 * math.sin(q), h * 1.12), .008, 'tile_roof', n=4, tint=.5) for q in (.4, 2.5, 4.6)]; kettle((0, 0, h * 1.12), .1)
        [rod((r * .75, -.02 + .02 * k, h * .9), (r * 1.15, -.05 + .05 * k, h * 1.35), .005, 'tile_roof', n=4, tint=.7) for k in (0, 1)]; cbox(-r * .9, r * .9, -r * .9, r * .9, 0, h); fire and anchor('anchor_fire', (0, 0, h * .9), power=.7)       # world.js still gives every fire 1.3
def nagahibachi(o, rz=0, w=.78, d=.4, h=.36, fire=True):
    """long wooden brazier with drawers and a copper lining"""
    with at(o, rz):
        a, b = w / 2, d / 2; box(-a, a, -b, b, 0, h - .05, FL, ch=.008, tint=(1.05, .72, .55)); [box(*q, h - .05, h, FL, ch=.008, tint=(1.1, .78, .6)) for q in ((-a, a, -b, -b + .035), (-a, a, b - .035, b), (-a, -a + .035, -b, b), (a - .28, a, -b, b))]; [(box(x, x + .22, -b - .008, -b, z, z + .1, FL, ch=.005, tint=(1.2, .85, .66)), box(x + .09, x + .13, -b - .02, -b - .008, z + .04, z + .06, 'tile_roof', ch=0, tint=IRON)) for x, z in ((a - .25, .04), (a - .25, .17))]
        flat(PLAIN, -a + .03, a - .28, -b + .03, b - .03, h - .035, tint=ASH); embers((-.16, 0, h - .03), .1); [rod((-.16 + .09 * math.cos(q), .09 * math.sin(q), h - .04), (-.16 + .07 * math.cos(q), .07 * math.sin(q), h + .05), .007, 'tile_roof', n=4, tint=.5) for q in (.4, 2.5, 4.6)]; kettle((-.16, 0, h + .05), .1); cup((a - .14, .05, h), saucer=False); bottle((a - .14, -.1, h), .16, .035, (.35, .45, .5)); cbox(-a, a, -b, b, 0, h); fire and anchor('anchor_fire', (-.16, 0, h))
def bed(o, rz=0, w=.95, l=1.85, cell='wave', reps=2, pillow=(.75, .7, .6), tint=1., turn=.24, seed=0, two=False):
    """futon with a patterned quilt, turned back, lightly rumpled; head towards +y"""
    def pad(x0, x1, y0, y1, z, h, f, wv, sd, mm=9, nn=12):
        u = lambda k: np.unique(np.r_[0, .025, .07, np.linspace(.14, .86, k), .93, .975, 1]); U, V = np.meshgrid(u(mm), u(nn)); xx, yy = x0 + U * (x1 - x0), y0 + V * (y1 - y0); q = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)); H = z + h * np.sqrt(np.clip(1 - (1 - np.clip(q / .07, 0, 1)) ** 2, 0, 1)) * (1 + wv * wob(xx * 6, yy * 5, sd)); f(np.stack([xx, yy, H], -1), U, V)
    white = lambda tn: (lambda P, U, V: grid(PLAIN, P, P[..., :2], sm=80, tint=tn))
    def quilt(P, U, V):     # the cell repeated: split by tiles
        k = P.shape; m = np.stack([1 - np.abs((U * reps * w / .95) % 2 - 1), 1 - np.abs((V * reps * 1.4) % 2 - 1)], -1); grid(ATL, P, cuv(cell, m[..., 0], m[..., 1]) , sm=80, tint=tint)
    with at(o, rz):
        pad(-w / 2, w / 2, -l / 2, l / 2, 0, .1, white((.95, .93, .88)), .04, 1 + seed, 3, 5); pad(-w / 2 - .05, w / 2 + .05, -l / 2 - .03, l * (.5 - turn - .12), .02, .16, quilt, .2, 2 + seed, 9, 12); pad(-w / 2 - .04, w / 2 + .04, l * (.5 - turn - .15), l * (.5 - turn), .07, .14, white((.95, .92, .85)), .12, 3 + seed, 6, 2)
        for px in ((-w * .24, w * .24) if two else (0,)):
            with at((px, l * .40, .15), ry=90): lathe(PLAIN, [(.001, -.17), (.05, -.165), (.062, -.12), (.056, 0), (.062, .12), (.05, .165), (.001, .17)], n=10, sm=70, tint=pillow)
def geta(o, rz=0, thong=(.7, .15, .12)):
    with at(o, rz):
        for x in (-.07, .07): box(x - .045, x + .045, -.12, .12, .04, .06, LW, ch=.006, tint=(1.1, .95, .75)); [box(x - .042, x + .042, y, y + .02, 0, .04, LW, ch=0, tint=.9) for y in (-.07, .05)]; [beam((x, -.06, .065), (x + s * .04, .03, .085), .014, .01, PLAIN, ch=0, tint=thong, segs=1) for s in (-1, 1)]
def pegs(x0, x1, y, z, n=4): box(x0, x1, y - .022, y, z - .03, z + .03, 'wood_dark', ch=.006, tint=1.2); [rod((x0 + (x1 - x0) * (i + .5) / n, y - .01, z), (x0 + (x1 - x0) * (i + .5) / n, y - .1, z + .03), .011, 'wood_dark', n=6, tint=1.3) for i in range(n)]
def robe(p, rz=0, w=.62, h=1.02, tint=(.35, .35, .4), collar=(.9, .85, .75), mat=PLAIN, cell=None):
    """kimono spread on a pole, front to -y, top centre at p"""
    with at(p, rz):
        a = w / 2; rod((-a - .22, 0, 0), (a + .22, 0, 0), .014, LW, n=6, tint=BAM); t = np.linspace(-1, 1, 11)
        for s, y in ((1, -.028), (0, .02)): P = np.array([[(x * a * (1 - .06 * (k == 0)), y - .022 * math.sin(x * 9) * (1 - k * .6), -h + h * k) for x in t] for k in np.linspace(0, 1, 5)]); skin(cell, P, flip=not s) if cell else grid(mat, P, P[..., [0, 2]], flip=not s, sm=80, tint=tint)
        for sg in (-1, 1): P = np.array([[(sg * (a + .2 * u), -.026 + .012 * math.sin(u * 5), -.46 + .46 * k - .03 * (1 - k) * u) for u in (0, .5, 1)] for k in (0, .5, 1)]); [(skin(cell, P, flip=(sg < 0) != f) if cell else grid(mat, P, P[..., [0, 2]], flip=(sg < 0) != f, sm=80, tint=np.multiply(tint, .92))) for f in (0, 1)]
        [beam((sg * .07, -.045, .0), (-sg * .03, -.056, -.36), .05, .008, PLAIN, up=(0, -1, 0), ch=0, segs=1, tint=collar) for sg in (-1, 1)]
def foodtray(o, rz=0): zenbu(o, rz)
def pot(o, r=.13, tint=IRON, lid=True):
    with at(o):
        lathe('tile_roof', [(r * .5, 0), (r * .9, .03), (r, .09), (r * .95, .13), (r * 1.06, .14), (r * 1.06, .15), (.001, .13)], n=14, tint=tint)
        if lid: lathe(FL, [(r, .148), (r, .165), (.001, .168)], n=14, sm=20, tint=1.1); box(-.05, .05, -.012, .012, .165, .19, FL, ch=0, tint=1.)
def hearth(o, w=.62, d=.62, hook=None, pot_=True):
    """small raised hearth set on the closed floor: oak rim, ash combed in rings, three embers, a pot"""
    with at(o):
        a, b = w / 2, d / 2; f = .08; [box(*q, 0, .1, 'wood_dark', ch=.012, tint=1.5) for q in ((-a - f, a + f, -b - f, -b), (-a - f, a + f, b, b + f), (-a - f, -a, -b, b), (a, a + f, -b, b))]; u = np.linspace(-1, 1, 11); X_, Y_ = np.meshgrid(u, u); q = np.hypot(X_, Y_); grid(PLAIN, np.stack([X_ * a, Y_ * b, .035 + .012 * np.sin(q * 16) + .02 * np.clip(.5 - q, 0, 1)], -1), sm=70, tint=(.55, .54, .52)); embers((0, 0, .055), .1)
        if hook: bamboo((0, 0, hook), (0, 0, .78), .017, (.75, .6, .42)); rod((0, 0, .8), (0, 0, .42), .007, 'tile_roof', n=4, tint=.6); beam((-.13, 0, .86), (.13, 0, .9), .025, .06, 'wood_dark', tint=1.3, segs=1)
        if pot_:
            z = .2 if hook else .13; pot((0, 0, z), .12); t = np.linspace(.1, 3.04, 9); hook and rope([(.115 * math.cos(q), 0, z + .13 + .15 * math.sin(q)) for q in t], .005, .6, 4, 'tile_roof')
            if not hook: [rod((.11 * math.cos(q), .11 * math.sin(q), .05), (.1 * math.cos(q), .1 * math.sin(q), .14), .008, 'tile_roof', n=4, tint=.5) for q in (.4, 2.5, 4.6)]
        cbox(-a - f, a + f, -b - f, b + f, 0, .1); anchor('anchor_fire', (0, 0, .12))


# ------------------------------------------------------------------------------------------------ paper, brushes
def brushes(o, rz=0, n=7, w=.6, h=.42):
    """brushes hanging from a lacquered rack"""
    with at(o, rz):
        [box(s * w / 2 - .014, s * w / 2 + .014, -.016, .016, 0, h, 'wood_dark', ch=.004, tint=.6) for s in (-1, 1)]; [box(s * w / 2 - .02, s * w / 2 + .02, -.09, .09, 0, .022, 'wood_dark', ch=.004, tint=.6) for s in (-1, 1)]; box(-w / 2 - .04, w / 2 + .04, -.014, .014, h - .02, h + .008, 'wood_dark', ch=.004, tint=.6)
        for i in range(n): x = -w / 2 + w * (i + .7) / (n + .4); r = .006 + .007 * ((i * 3) % n) / n; L = .13 + .1 * ((i * 5) % n) / n; z = h - .05; rod((x, 0, z), (x, 0, z - L), r, LW, n=6, tint=(BAM, (.7, .35, .25), (.4, .32, .3))[i % 3]); lathe(PLAIN, [(.001, z - L - r * 9), (r * 1.0, z - L - r * 4.5), (r * 1.25, z - L - r * 1.5), (r, z - L)], (x, 0, 0), n=6, sm=70, tint=(.12, .11, .1) if i % 2 else (.8, .7, .55)); rod((x, 0, h - .02), (x, 0, z), .002, LW, n=3, caps=False)
def bigbrush(o, rz=0, rx=0, L=1.15):
    """the giant brush for floor writing"""
    with at(o, rz, rx): rod((0, 0, .26), (0, 0, L), .026, LW, n=9, tint=BAM); lathe('wood_dark', [(.05, .2), (.058, .24), (.03, .3)], n=10, tint=.5); lathe(PLAIN, [(.001, 0), (.025, .03), (.056, .12), (.05, .21)], n=10, sm=70, tint=(.1, .095, .09)); rope([(0, .03, L - .06), (.03, .05, L - .14), (0, .03, L - .22)], .004, (.7, .15, .12), 4)
def inkset(o, rz=0):
    with at(o, rz): box(-.07, .07, -.1, .1, 0, .03, 'tile_roof', ch=.008, tint=.42); picflat('p0', -.05, .05, -.08, .04, .0305, tint=.06); box(.02, .045, -.02, .08, .03, .05, 'wood_dark', ch=.003, tint=.25); rod((.11, -.12, .012), (.13, .12, .012), .007, LW, n=6, tint=BAM); lathe(PLAIN, [(.02, 0), (.028, .025), (.012, .04), (.001, .04)], (-.13, .05, 0), n=9, tint=(.35, .5, .62))
def pigeon(o, rz=0, w=1.1, d=.34, h=.95, nx=5, nz=4, fill=.75, seed=0, cols=((1.1, 1.05, .92),), tint=1.1):
    """cabinet of pigeonholes full of paper rolls"""
    with at(o, rz):
        a = w / 2; box(-a, a, d - .015, d, 0, h, FL, ch=0, tint=np.multiply(tint, .5)); [box(-a + w * i / nx - .009, -a + w * i / nx + .009, 0, d - .01, 0, h, FL, ch=.003, tint=tint, segs=1) for i in range(nx + 1)]; [box(-a - .01, a + .01, -.004, d - .01, h * k / nz - .008 + .01 * (k == 0), h * k / nz + .012, FL, ch=.003, tint=tint, segs=1) for k in range(nz + 1)]; g = rnd('pig', seed); cbox(-a, a, 0, d, 0, h)
        for i in range(nx):
            for k in range(nz):
                if g.random() > fill: continue
                c = -a + w * (i + .5) / nx; z = h * k / nz + .012; m = int(g.integers(2, 7)); r = min(.026, w / nx * .2)
                for q in range(m):
                    row = 0 if q < 3 else 1; x = c + ((q % 3) - (1 if not row else .5)) * r * 2.1; zz = z + r + row * r * 1.8
                    with at((x, .02 + .05 * g.random(), zz), rx=-90): lathe(PLAIN, [(.001, .003), (r, 0), (r, d * .3)], n=5, sm=60, tint=np.multiply(cols[(q + i + k) % len(cols)], .85 + .2 * g.random()))


# ------------------------------------------------------------------------------------------------ music
def koto(o, rz=0, L=1.82):
    """thirteen strings on an arched board, bridges in a flight"""
    with at(o, rz):
        xs = np.linspace(-L / 2, L / 2, 13); w = .125; arc = lambda x: .115 + .035 * math.cos(x / L * 2.6); t = np.linspace(-1, 1, 9); P = np.array([[(x, w * q * (1 - .03 * abs(x)), arc(x) - .03 * q * q) for q in t] for x in xs]); grid(FL, P, np.stack([P[..., 0], P[..., 1]], -1), sm=60, tint=(1.25, .82, .55)); B = np.array([[(x, s * w, arc(x) - .03 - k * .055) for k in (0, 1)] for x in xs for s in (-1,)]); grid(FL, B[:, ::-1], sm=30, tint=(.75, .45, .33)); B2 = B.copy(); B2[..., 1] *= -1; grid(FL, B2, sm=30, tint=(.75, .45, .33)); grid(FL, np.array([[(x, s * w, arc(x) - .085) for s in (1, -1)] for x in xs]), sm=30, tint=.5)
        for s in (-1, 1): box(s * L / 2 - .02, s * L / 2 + .02, -w, w, arc(L / 2) - .09, arc(L / 2) - .024, 'wood_dark', ch=.005, tint=.55); box(s * (L / 2 - .1) - .008, s * (L / 2 - .1) + .008, -w * .95, w * .95, arc(L / 2) - .018, arc(L / 2 - .1) + .012, PLAIN, ch=.003, tint=(1.1, 1., .8)); box(s * L * .38 - .03, s * L * .38 + .03, -.1, .1, 0, .06, 'wood_dark', ch=.006, tint=.6)
        for i in range(13):
            y = -.1 + .2 * i / 12; bx = -.55 + .085 * i + .012 * (i % 3); z = arc(bx) - .03 * (y / w) ** 2 + .045; e = L / 2 - .1; ze = arc(e) + .012; [beam(p, q, .0022, .0022, PLAIN, ch=0, caps=(0, 0), sides='trl', tint=(1.3, 1.2, 1.), segs=1, var=0) for p, q in (((-e, y, ze), (bx, y, z)), ((bx, y, z), (e, y, ze)))]; 
            with at((bx, y, z - .046)): V = [(-.005, -.016, 0), (.005, -.016, 0), (.005, .016, 0), (-.005, .016, 0), (-.003, -.004, .046), (.003, -.004, .046), (.003, .004, .046), (-.003, .004, .046)]; add(PLAIN, V, BOXF[2:], sm=0, tint=(1.15, 1.05, .85))
        cbox(-L / 2, L / 2, -w, w, 0, .16)
def shamisen(o, rz=0, rx=0, ry=0):
    """three strings, square skinned body, long neck; stands on its body, front to -y"""
    with at(o, rz, rx, ry):
        s = .095; q = superring(s, s * 1.05, 20, 5.); P = np.array([np.c_[q[:, 0], np.full(20, y), q[:, 1] + .12] for y in (-.045, .045)]); grid('wood_dark', P, wrap=True, flip=False, sm=50, tint=(.9, .5, .4)); [add(PLAIN, np.r_[[[0, y, .12]], P[k]], [(0, i + 1, (i + 1) % 20 + 1)[::(1 if k == 0 else -1)] for i in range(20)], sm=0, tint=(1.12, 1.06, .92), ao=.5) for k, y in ((0, -.045), (1, .045))]
        box(-.016, .016, -.028, .004, .2, .92, 'wood_dark', ch=.004, tint=(.8, .4, .32)); beam((0, -.012, .92), (0, .05, 1.03), .034, .026, 'wood_dark', tint=(.8, .4, .32), segs=1); [rod((-.05 * (1 if i != 1 else -1), .01 + .014 * i, .94 + .024 * i), (.018 * (1 if i != 1 else -1), .01 + .014 * i, .94 + .024 * i), .008, PLAIN, n=6, tint=(1.1, 1., .8)) for i in range(3)]; box(-.03, .03, -.06, -.045, .06, .072, LW, ch=0, tint=1.2)
        [beam((-.01 + .01 * i, -.062, .066), (-.008 + .008 * i, -.032, .92), .0018, .0018, PLAIN, ch=0, caps=(0, 0), sides='trl', tint=1.3, segs=1, var=0) for i in range(3)]
def biwa(o, rz=0, rx=0, ry=0):
    """pear-shaped lute, bent-back head"""
    with at(o, rz, rx, ry):
        n = 9; zs = np.linspace(0, .74, 12); w = lambda z: .02 + .175 * math.sin(min(1, (z + .035) / .42) * 1.57) ** .8 if z < .36 else .195 * max(.12, 1 - ((z - .36) / .40) ** 1.05) ; t = np.linspace(-1, 1, n); F = np.array([[(w(z) * q, -.02, z) for q in t] for z in zs]); grid(LW, F, np.stack([F[..., 2], F[..., 0]], -1), sm=60, tint=(1.05, .85, .6)); Bk = np.array([[(w(z) * q, -.02 + .13 * (1 - q * q) ** .6 * min(1, w(z) / .15), z) for q in t] for z in zs]); grid('wood_dark', Bk[:, ::-1], sm=80, tint=(1.0, .5, .38)); box(-.02, .02, -.026, .012, .72, .98, 'wood_dark', ch=.004, tint=(.8, .4, .3)); beam((0, -.01, .97), (0, .17, .99), .036, .022, 'wood_dark', tint=(.8, .4, .3), segs=1)
        [rod((-.06, .04 + .035 * i, .98), (.06, .04 + .035 * i, .98), .007, 'wood_dark', n=5, tint=.5) for i in range(4)]; [box(-.02, .02, -.045, -.026, .74 + .055 * i, .75 + .055 * i, LW, ch=0, tint=1.2) for i in range(4)]; box(-.06, .06, -.036, -.02, .11, .125, 'wood_dark', ch=.003, tint=.5); box(-.125, .125, -.0235, -.0205, .17, .26, 'wood_dark', ch=0, tint=(.25, .12, .1)); [beam((-.018 + .012 * i, -.034, .12), (-.012 + .008 * i, -.044, .95), .002, .002, PLAIN, ch=0, caps=(0, 0), sides='trl', tint=1.3, segs=1, var=0) for i in range(4)]
        for s in (-1, 1): a = np.linspace(-1.1, 1.1, 7); sweep('wood_dark', [(s * (.085 + .018 * math.cos(q)), -.0215, .33 + .045 * math.sin(q)) for q in a], [(-.004, 0), (.004, 0), (0, .002)], tint=.15)
def tsuzumi(o, rz=0, rx=0, s=1., cord=(1.1, .3, .12)):
    """hour-glass hand drum with orange cords, axis up"""
    with at(o, rz, rx, sc=s):
        r, h = .1, .25; lathe('wood_dark', [(.05, .015), (.04, .07), (.022, .105), (.022, .145), (.04, .18), (.05, .235)], n=10, tint=(.6, .2, .14))
        for z, k in ((0, 1), (h, -1)): lathe(PLAIN, [(r, z), (r * 1.04, z + .009 * k), (r, z + .018 * k), (r * .8, z + .006 * k)][::1 if k > 0 else -1], n=14, tint=(1.05, .9, .7)); lathe(PLAIN, [(r, z), (.001, z - .001 * k)][::-1 if k > 0 else 1], n=14, sm=20, tint=(1.12, 1.02, .85))
        for i in range(8): a, b = i * .785, (i + .5) * .785; m = .062; [beam((r * math.cos(p), r * math.sin(p), z0), (m * math.cos(b), m * math.sin(b), h / 2), .006, .006, PLAIN, ch=0, caps=(0, 0), tint=cord, segs=1) for p, z0 in ((a, .012), (a + .785, h - .012))]
        lathe(PLAIN, [(.060, h / 2 - .012), (.07, h / 2), (.060, h / 2 + .012)], n=10, tint=cord)
def drum(o, r=.26, L=.42, rz=0, rx=90, tint=(1.0, .5, .34), n=18, ringh=True, sk='drum'):
    """barrel drum, axis along local z (rx=90: the skin faces -y); o = centre"""
    with at(o, rz, rx):
        a = L / 2; lathe(FL, [(r * .92, -a), (r * 1.06, -a * .45), (r * 1.1, 0), (r * 1.06, a * .45), (r * .92, a)], n=n, sm=60, tint=tint)
        for s in (-1, 1):
            t = np.arange(n + 1) / n * 6.2832; P = np.array([[(k * r * .95 * math.cos(q), k * r * .95 * math.sin(q), s * (a + .004)) for q in t] for k in (.001, 1)]); uv = cuv(sk, .5 + .5 * np.array([[k * math.cos(q) for q in t] for k in (0, 1)]), .5 + .5 * np.array([[k * math.sin(q) * s for q in t] for k in (0, 1)])); grid(ATL, P, uv, flip=s > 0, sm=20, ao=.5)
            [ball((r * .985 * math.cos(q), r * .985 * math.sin(q), s * (a - .03)), .014, 'tile_roof', .8, 4, 3) for q in np.arange(14) / 14 * 6.2832] if n > 14 and s > 0 else None
        if ringh:
            for s in (-1, 1): 
                with at((s * r * 1.1, 0, 0), ry=90): lathe('tile_roof', [(.026, 0), (.034, .006), (.026, .012), (.02, .006), (.026, 0)], n=8, tint=.8)


# ------------------------------------------------------------------------------------------------ umbrellas
def janome(k, ringc=(1.25, 1.15, .95), base=(.95, .13, .07)): return ringc if .46 < k < .64 else (.1, .08, .07) if k > .95 or k < .14 else base
def wagasa(o, rz=0, rx=0, ry=0, r=.56, drop=.2, L=.82, cell=None, glow=False, base=(.95, .13, .07), ringc=(1.25, 1.15, .95), ribs=24, under=True, rib_only=False, partial=1., open_=1., handle=True, zig=True, top=True):
    """paper umbrella; o = tip of the shaft (hub), shaft going down. partial: share of the ribs already papered. open_: 1 open .. .25 nearly shut. cell='wagasa' wears the painted wedding paper; glow lights the paper from inside"""
    with at(o, rz, rx, ry):
        rr = r * open_ ** .8; dz = drop + (1 - open_) * (r * .82); n = 10 if S.lod else ribs; ks = [0, .14, .15, .45, .46, .63, .64, .94, .955, 1.] if not cell else [0, .25, .5, .75, 1.]; f = lambda k, a: (k * rr * math.cos(a), k * rr * math.sin(a), -dz * (k ** 1.35) - (.012 if k == 1. else 0)); m = max(1, round(n * partial)); t = np.arange(m + 1) / n * 6.2832
        dip = lambda i: 1.
        if not rib_only:
            tt = np.arange(2 * m + 1) / (2 * n) * 6.2832 if zig else t; P = np.array([[np.array(f(k, a)) - A(0, 0, .016 * k * (i % 2) * zig) for i, a in enumerate(tt)] for k in ks])
            if cell: uv = cuv(cell, .5 + .47 * np.array([[k * math.cos(a) for a in tt] for k in ks]), .5 + .47 * np.array([[k * math.sin(a) for a in tt] for k in ks])); top and grid(ATL, P, uv, flip=True, sm=25, ao=.4); under and grid(ATL, P - A(0, 0, .004), uv, sm=25, tint=.8, ao=.4)
            else: tn = np.array([[np.multiply(janome(k, ringc, base), .92 + .16 * (((i // 2) if zig else i) % 2)) for i in range(len(tt))] for k in ks]); mt = 'glow_paper' if glow else PLAIN; top and grid(mt, P, P[..., :2], flip=True, sm=25, tint=tn * (.45 if glow else 1), ao=0 if glow else .4); under and grid(mt, P - A(0, 0, .004), P[..., :2], sm=25, tint=tn * (.9 if glow else .85), ao=0 if glow else .4)
        if not S.lod:
            for i in range(n):
                a = i / n * 6.2832; e = A(*f(1.0 if i % 2 == 0 or rib_only else .98, a)) - A(0, 0, .008); beam((.02 * math.cos(a), .02 * math.sin(a), -.012), e, .007, .007, LW, ch=0, caps=(0, 0), tint=(1.2, 1.05, .7), segs=1) if (rib_only or i % 2 == 0 or partial < 1) else None
                if i % 2 == 0 or rib_only: q = A(*f(.52, a)) - A(0, 0, .012); beam((.022 * math.cos(a), .022 * math.sin(a), -dz * .9 - .1), q, .006, .006, LW, ch=0, caps=(0, 0), tint=(1.05, .9, .6), segs=1)
            if rib_only or partial < 1: [rope([A(*f(k, a)) - A(0, 0, .004) for a in np.linspace(0, 6.2832, 25)], .0022, (1.1, .25, .15), 3, PLAIN) for k in (.3, .75)]
        lathe('wood_dark', [(.03, -.03), (.032, 0), (.02, .02), (.001, .03)], n=9, tint=.4); rod((0, 0, -.02), (0, 0, -L), .011, LW, n=6, tint=(.55, .3, .2) if not rib_only else BAM); lathe('wood_dark', [(.024, -dz * .9 - .13), (.026, -dz * .9 - .1), (.02, -dz * .9 - .08)], n=9, tint=.5); handle and lathe('tatami', [(.014, -L), (.016, -L + .15)], n=7, tint=.6)
def shut(o, rz=0, rx=0, ry=0, L=.8, tint=(.95, .13, .07), band=(1.2, 1.1, .9)):
    """closed umbrella standing on its handle"""
    with at(o, rz, rx, ry): n = 10; pr = [(.014, L * .2), (.036, L * .22), (.046, L * .48), (.044, L * .5), (.043, L * .62), (.041, L * .64), (.022, L * .94), (.012, L)]; R = np.array([[(q * (1 + .18 * (j % 2)) * math.cos(j / n * 6.283), q * (1 + .18 * (j % 2)) * math.sin(j / n * 6.283), z) for j in range(n)] for q, z in pr]); tn = np.array([[band if i in (3, 4) else (.1, .08, .07) if i in (0, 7) else tint] * n for i in range(8)]); grid(PLAIN, R, wrap=True, sm=20, tint=tn); rod((0, 0, 0), (0, 0, L * .22), .012, LW, n=6, tint=(.55, .3, .2))


# ------------------------------------------------------------------------------------------------ arms
def lames(cell, cx, cz, w0, w1, h, rows, yf, bulge=.10, tint=1., a=1.25, off=.012):
    """rows of laced plates wrapped round a body half"""
    for i in range(rows): z1 = cz - h * i / rows; z0 = z1 - h / rows * 1.12; k0, k1 = (w0 + (w1 - w0) * (i + e) / rows for e in (0, 1)); t = np.linspace(-a, a, 9); P = [[(cx + k * math.sin(q), yf + bulge * 2.0 * (k / max(w0, .01)) * (1 - math.cos(q)) - off * (1 - e) - .0, z) for q in t] for k, z, e in ((k1, z0, 0), (k0, z1, 1))]; skin(cell, P, U=(0, min(1, w1 * 2.6)), tint=tint, ao=.8)
def armour(o, rz=0, lace='lame_r', horn='sun', s=1., box_=True, plate=(.2, .17, .17), face=(.6, .16, .1)):
    """a suit of armour sitting on its chest: helmet with crest, mask, shoulder guards, cuirass, skirt"""
    with at(o, rz, sc=s):
        if box_: box(-.27, .27, -.22, .22, 0, .4, 'wood_dark', ch=.01, tint=.42); [box(q - .02, q + .02, -.228, .228, 0, .405, 'metal_gold', ch=0, tint=.7) for q in (-.2, .2)]; pic('b_crest', -.1, .1, .1, .3, -.232, U=(.1, .9), V=(.72, .9)); cbox(-.27, .27, -.24, .24, 0, 1.3)
        z = .4; box(-.05, .05, .0, .1, z, z + .75, FL, ch=.01, tint=1.); t = np.linspace(-1.75, 1.75, 13)
        for zz, zz1, k0, k1 in ((z + .3, z + .62, .165, .19), (z + .62, z + .72, .19, .16)): grid('tile_roof', [[(k * math.sin(q), .05 - k * .8 * math.cos(q), h) for q in t] for k, h in ((k0, zz), (k1, zz1))], sm=70, tint=np.multiply(plate, 1.5))
        skin(lace, [[(k * math.sin(q), .05 - k * .82 * math.cos(q), h) for q in t] for k, h in ((.172, z + .3), (.186, z + .44))]); skin(lace, [[(k * math.sin(q), .05 - k * .82 * math.cos(q), h) for q in t] for k, h in ((.19, z + .52), (.186, z + .63))])
        lames('braid', 0, z + .315, .175, .178, .02, 1, -.095, .09)
        for i in range(7):   # skirt: seven hanging panels
            q = -1.5 + .5 * i; r0, r1 = .17, .25; c = lambda r, e, h: (r * math.sin(q + e), .05 - r * .85 * math.cos(q + e), h); 
            for k in range(4): a0, a1 = k / 4, (k + 1.1) / 4; R0, R1 = r0 + (r1 - r0) * a0, r0 + (r1 - r0) * a1 + .008; h0, h1 = z + .28 - .3 * a0, z + .28 - .3 * a1; skin(lace, [[c(R1, e, h1) for e in (-.215, 0, .215)], [c(R0, e, h0) for e in (-.215, 0, .215)]], U=(.1 * i, .1 * i + .2), ao=.8)
        for sg in (-1, 1):   # shoulder guards
            with at((sg * .235, .03, z + .69), rz=sg * 28, ry=sg * 9): [skin(lace, [[(x, -.035 - .02 * (1 - (x / .12) ** 2) - .006 * k, -.06 * (k + 1.12)) for x in np.linspace(-.115, .115, 5)], [(x, -.03 - .02 * (1 - (x / .12) ** 2) - .006 * k, -.06 * k) for x in np.linspace(-.115, .115, 5)]], U=(0, .55), both=True) for k in range(5)]; box(-.118, .118, -.055, -.02, -.004, .035, 'metal_gold', ch=.004, tint=.8)
            beam((sg * .2, .03, z + .6), (sg * .27, -.06, z + .34), .085, .07, 'fabric_indigo', tint=1.2, ch=.02, segs=2); beam((sg * .27, -.065, z + .36), (sg * .2, -.17, z + .13), .07, .06, 'tile_roof', tint=np.multiply(plate, 2.), ch=.018, segs=1)
        with at((0, .02, z + .76)):   # mask and helmet
            t2 = np.linspace(-1.5, 1.5, 9); grid('tile_roof', [[(k * math.sin(q), .02 - k * 1.05 * math.cos(q), h) for q in t2] for k, h in ((.05, -.01), (.078, .02), (.086, .07), (.08, .125))], sm=60, tint=face); box(-.018, .018, -.095, -.07, .055, .1, 'tile_roof', ch=.008, tint=face); [beam((s_ * .015, -.082, .043), (s_ * .06, -.07, .03), .02, .014, PLAIN, ch=0, tint=(1.1, 1.05, .95), segs=1) for s_ in (-1, 1)]
            lathe('tile_roof', [(.118, .13), (.122, .15), (.115, .2), (.085, .25), (.03, .275), (.001, .278)], (0, .03, 0), n=16, sm=22, tint=np.multiply(plate, 1.5)); lathe('metal_gold', [(.022, .27), (.026, .285), (.012, .3), (.001, .3)], (0, .03, 0), n=8)
            for k in range(4): r0, r1 = .118 + .028 * k, .152 + .028 * k; q = np.linspace(-2.25, 2.25, 13); skin(lace, [[(r * math.sin(e), .03 + r * math.cos(e), h) for e in q] for r, h in ((r1, .10 - .034 * k), (r0, .142 - .034 * k))], both=True)
            q = np.linspace(-1., 1., 7); grid('tile_roof', [[(r * math.sin(e), .03 - r * math.cos(e), h) for e in q] for r, h in ((.175, .105), (.118, .14))], sm=60, tint=np.multiply(plate, 1.3))
            if horn == 'sun': lathe_disc((0, -.1, .27), .075, 'metal_gold', 1.2)
            for sg in (-1, 1):
                if horn in ('hoe', 'sun'): g = np.linspace(0, 1, 8); sweep('metal_gold', [(sg * (.02 + .16 * math.sin(e * 1.6)), -.1 - .02 * e, .16 + .3 * e ** 1.25) for e in g], [(-.022, -.002), (.022, -.002), (.022, .002), (-.022, .002)], scale=[.8, 1, 1.1, 1.15, 1.1, 1, .75, .1], tint=1.15, sm=50)
                elif horn == 'ox': g = np.linspace(0, 1, 8); sweep('wood_dark', [(sg * (.09 + .15 * math.sin(e * 2.2)), .0, .2 + .27 * e) for e in g], ring(1, 7), scale=np.linspace(.024, .004, 8), tint=.35)
def lathe_disc(c, r, mat, tint=1.):
    with at(c, rx=90): lathe(mat, [(r, .0), (r, .004), (.001, .007)] if r < .02 else [(.001, -.004), (r, -.004), (r, .004), (.001, .007)], n=6 if r < .02 else 14, sm=30, tint=tint)
def yari(p0, p1, tip='yari', tint=(.55, .2, .14), r=.014, ax=(0, 1, 0)):
    """pole arm from butt to socket, blade beyond"""
    p0, p1 = A(*p0), A(*p1); d = unit(p1 - p0); rod(p0, p1, r, 'wood_dark', n=6, tint=tint); [rod(p1 - d * (.02 + .07 * k), p1 - d * (.055 + .07 * k), r * 1.25, 'metal_gold' if k % 2 == 0 else 'wood_dark', n=6, tint=.8) for k in range(3)]; s = unit(np.cross(d, A(*ax))); q = np.cross(s, d); ST = (1.7, 1.75, 1.85)
    if tip == 'yari': V = [p1 + s * .012, p1 + q * .007, p1 - s * .012, p1 - q * .007, p1 + d * .06 + s * .02, p1 + d * .06 + q * .008, p1 + d * .06 - s * .02, p1 + d * .06 - q * .008, p1 + d * .27]; T = [t for i in range(4) for t in ((i, (i + 1) % 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, i + 4), (i + 4, (i + 1) % 4 + 4, 8))]; add('tile_roof', V, np.r_[np.array(T), np.array(T)[:, ::-1]], sm=0, tint=ST)
    elif tip == 'nagi': g = np.linspace(0, 1, 9); sweep('tile_roof', [p1 + d * .46 * e + s * .09 * e ** 2.2 for e in g], [(-.004, -.02), (.004, -.02), (.001, .02), (-.001, .02)], scale=[.8, .85, .9, 1, 1.05, 1.1, 1.0, .7, .1], tint=ST)
    else:   # the forked catching pole
        for sg in (-1, 1): sweep('tile_roof', [p1 + s * sg * .14 * math.sin(e) + d * (.10 * (1 - math.cos(e)) + .02) for e in np.linspace(0, 2., 8)], ring(1, 5), scale=np.linspace(.012, .006, 8), tint=1.1)
def jingasa(p, rz=0, rx=78, r=.2, tint=(.2, .22, .3)):
    with at(p, rz, rx): lathe('tile_roof', [(r, 0), (r * 1.01, .006), (r * .55, .06), (.001, .1)], n=16, sm=50, tint=np.multiply(tint, 3)); lathe('metal_gold', [(.05, .083), (.046, .088), (.001, .1035)], n=12, sm=60) if r > .1 else None
def sword(p, rz=0, saya=(.14, .12, .13), wrap=(.75, .7, .6), L=.98, gold=.8):
    """sheathed sword lying along x, edge up, grip to +x"""
    with at(p, rz):
        g = np.linspace(0, 1, 9); c = lambda e: (-L * .5 + L * e, 0, .035 * (4 * (e - .5) ** 2)); el = [(-.009, -.016), (.009, -.016), (.012, 0), (.009, .016), (-.009, .016), (-.012, 0)]; sweep('wood_dark', [c(e) for e in g[:7]], el, tint=saya, sm=60); sweep(PLAIN, [c(e) for e in (.76, .85, .93, 1.)], el, tint=wrap, sm=60); [rod(A(*c(e)) - A(.004, 0, 0), A(*c(e)) + A(.012, 0, 0), .019, 'tile_roof' if e < .9 else 'metal_gold', n=8, tint=gold) for e in (.995,)]
        with at(c(.755), ry=90): lathe('tile_roof', [(.001, -.004), (.036, -.004), (.036, .004), (.001, .004)], n=12, sm=20, tint=IRON)
        [beam((x, -.02, .0), (x + .03, -.022, -.06), .01, .006, PLAIN, ch=0, tint=wrap, segs=1) for x in (-.13, -.1)]
def swordrack(o, rz=0, n=2, w=.5, tint=.5):
    with at(o, rz):
        box(-w / 2 - .05, w / 2 + .05, -.09, .09, 0, .03, 'wood_dark', ch=.008, tint=tint)
        for s in (-1, 1): box(s * w / 2 - .02, s * w / 2 + .02, .02, .05, .03, .12 + .11 * n, 'wood_dark', ch=.006, tint=tint); [box(s * w / 2 - .018, s * w / 2 + .018, -.05, .03, .1 + .11 * i, .12 + .11 * i, 'wood_dark', ch=.004, tint=tint) or box(s * w / 2 - .018, s * w / 2 + .018, -.055, -.04, .11 + .11 * i, .145 + .11 * i, 'wood_dark', ch=.004, tint=tint) for i in range(n)]


# ------------------------------------------------------------------------------------------------ brewing
def staves(o, r0, r1, h, n=26, tint=(1.0, .88, .7), th=.05, hoops=(.12, .2, .62, .86), fill=.86, brew=(1.2, 1.15, 1.02), hoop=(.95, .85, .5), col=True):
    """open wooden vat of staves with twisted bamboo hoops and foaming mash"""
    with at(o):
        z = np.linspace(0, 1, 4); R = np.array([[((r0 + (r1 - r0) * k) * (1 - .006 * (j % 2)) * math.cos(j / n * 6.2832), (r0 + (r1 - r0) * k) * (1 - .006 * (j % 2)) * math.sin(j / n * 6.2832), h * k) for j in range(n)] for k in z]); t = np.arange(n + 1) * (r1 * 6.28 / n); uv = np.stack([np.repeat(z[:, None] * h, n + 1, 1), np.repeat(t[None], 4, 0)], -1); g = rnd('sv', *o); tn = np.array([[np.multiply(tint, (.82 if k == 0 else 1.) * (.9 + .2 * g.random()))] * 1 for k in z for j in range(1)]).reshape(4, 1, 3) * (1 + .12 * (np.sin(np.arange(n) * 2.7) + np.sin(np.arange(n) * 1.3)) / 2)[None, :, None]; grid(LW, R, uv, wrap=True, sm=20, tint=tn); lathe(LW, [(r1, h), (r1 - th, h), (r1 - th, h * .5)], n=n, sm=20, tint=np.multiply(tint, .95))
        for k in hoops: r = r0 + (r1 - r0) * k; lathe('straw', [(r + .002, h * k - .022), (r + .02, h * k - .008), (r + .009, h * k), (r + .02, h * k + .008), (r + .002, h * k + .022)], n=n, tint=hoop)
        zf = h * fill; q = (r1 - th) * .995; m = 9; G = np.array([[(e * q * math.cos(a), e * q * math.sin(a), zf + .022 * wob(e * math.cos(a) * 9, e * math.sin(a) * 9, 3) * (e < .99)) for a in np.arange(20) / 20 * 6.2832] for e in (.001, .3, .55, .78, 1.)]); grid(PLAIN, G, wrap=True, flip=True, sm=80, tint=brew, ao=.6); g = rnd('bub', *o)
        for i in range(m): a, e, s = g.random() * 6.28, math.sqrt(g.random()) * .85 * q, .02 + .035 * g.random(); ball((e * math.cos(a), e * math.sin(a), zf + .008), s, PLAIN, np.multiply(brew, 1.08), 7, 4, .55)
        col and [cbox(*b, 0, h) for b in ((-r1 * .72, r1 * .72, -r1 * .72, r1 * .72), (-r1 * .95, r1 * .95, -r1 * .36, r1 * .36), (-r1 * .36, r1 * .36, -r1 * .95, r1 * .95))]
def paddle(p0, p1, tint=(1.1, .98, .78)): rod(p0, p1, .017, LW, n=6, tint=tint); d = unit(A(*p0) - A(*p1)); box_ = A(*p0); beam(box_ - d * .02, box_ + d * .06, .24, .1, LW, ch=.008, tint=tint, segs=1)
def cedar_ball(p, r=.32, tint=(.33, .38, .18), n=150, cord=.3):
    """sugidama: ball of cut cedar tips"""
    c = A(*p) - Z * (cord + r); ball(c, r * .9, 'tatami', np.multiply(tint, .5), 14, 9); k = 40 if S.lod else n; rod(p, c + Z * r * .9, .008, 'straw', n=4, tint=.7, caps=False)
    for i in range(k):
        z = 1 - 2 * (i + .5) / k; a = i * 2.39996; q = math.sqrt(1 - z * z); d = A(q * math.cos(a), q * math.sin(a), z); t = unit(np.cross(d, A(.3, .2, 1))); b = np.cross(d, t); g = rnd('cb', i, r); s = r * (.15 if not S.lod else .3); e = c + d * r * (.98 + .06 * g.random()); m = c + d * r * .86; tn = np.multiply(tint, .75 + .6 * g.random()); add('tatami', [e, *(m + (t * math.cos(w) + b * math.sin(w)) * s for w in (0, 1.57, 3.14, 4.71))], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)], sm=0, tint=[np.multiply(tn, 1.35), *[tn * .8] * 4])
def steamer(o, r=.3, h=.52):
    """cedar rice steamer on an iron pot"""
    with at(o): lathe('tile_roof', [(r * .6, 0), (r * .98, .1), (r * 1.18, .13), (r * 1.18, .15), (r * .9, .16)], n=16, tint=IRON); lathe(LW, [(r * .92, .15), (r, .16 + h), (r * .92, .16 + h), (r * .9, h * .9)], n=18, sm=20, tint=(1.0, .88, .7)); [lathe('straw', [(r * k, z), (r * k + .018, z + .015), (r * k, z + .03)], n=18, tint=.85) for k, z in ((.93, .2), (.98, .52))]; lathe(PLAIN, [(r * .92, h * .95), (r * .6, h * 1.08 + .1), (.001, h * 1.14 + .1)], n=14, sm=70, tint=(1.15, 1.12, 1.05)); anchor('anchor_steam', (0, 0, h + .3))
def kojitray(o, rz=0, n=4, w=.62, d=.36):
    with at(o, rz):
        for i in range(n): z = i * .075; box(-w / 2, w / 2, -d / 2, d / 2, z, z + .012, LW, ch=0, tint=(1.05, .95, .78)); [box(*q, z, z + .06, LW, ch=.003, tint=(1.05, .95, .78), segs=1) for q in ((-w / 2, w / 2, -d / 2, -d / 2 + .014), (-w / 2, w / 2, d / 2 - .014, d / 2), (-w / 2, -w / 2 + .014, -d / 2, d / 2), (w / 2 - .014, w / 2, -d / 2, d / 2))]
        x, y = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 5)); z = (n - 1) * .075 + .03 + .022 * np.clip(1 - np.maximum(np.abs(x), np.abs(y)) ** 3, 0, 1) + .005 * wob(x * 6, y * 6, 2); grid(PLAIN, np.stack([x * (w / 2 - .015), y * (d / 2 - .015), z], -1), sm=80, tint=(1.12, 1.1, 1.))
def keg(o, r=.23, h=.42, cell='l0', rz=0):
    """straw-wrapped sake keg with its painted mark"""
    with at(o, rz):
        lathe('straw', [(r * .9, 0), (r, .05), (r * 1.02, h * .5), (r, h - .05), (r * .9, h), (.001, h)], n=14, sm=50, tint=(1.12, 1.04, .86)); [lathe('straw', [(r * 1.0, z), (r * 1.05, z + .015), (r * 1.0, z + .03)], n=14, tint=.6) for z in (.05, h * .5 - .015, h - .085)]; t = np.linspace(-.72, .72, 7); skin(cell, [[(r * 1.055 * math.sin(q), -r * 1.055 * math.cos(q), z) for q in t] for z in (h * .1, h * .5, h * .9)], ao=.6); rope([(r * .8, -r * .5, h), (r * .3, -r * .2, h + .03), (-r * .4, .0, h + .02), (-r * .8, r * .4, h)], .012, .7)


# ------------------------------------------------------------------------------------------------ festival
def mikoshi(o, rz=0, s=1., poles=2.1):
    """portable shrine: black and vermilion body, curved gold-edged roof, phoenix, cords and bells, on two trestles"""
    LQ = (.16, .13, .14); VR = 'wood_red'; G = 'metal_gold'
    with at(o, rz, sc=s):
        for x in (-.62, .62): [box(x - .04, x + .04, y - .04, y + .04, 0, .5, FL, ch=.008, tint=.8) for y in (-.34, .34)]; box(x - .035, x + .035, -.45, .45, .44, .52, FL, ch=.008, tint=.85); box(x - .02, x + .02, -.34, .34, .15, .2, FL, ch=.005, tint=.75)
        for y in (-.3, .3): rod((-poles / 2, y, .565), (poles / 2, y, .565), .045, 'wood_dark', n=10, tint=LQ); [rod((s_ * (poles / 2 - .1), y, .565), (s_ * poles / 2 + s_ * .01, y, .565), .05, G, n=10) for s_ in (-1, 1)]
        z = .61; box(-.44, .44, -.44, .44, z, z + .07, 'wood_dark', ch=.01, tint=LQ); box(-.4, .4, -.4, .4, z + .07, z + .14, VR, ch=.01, tint=1.); box(-.44, .44, -.44, .44, z + .14, z + .18, 'wood_dark', ch=.01, tint=LQ); [box(-.442, .442, sy * .442 - .004, sy * .442 + .004, z + .025, z + .045, G, ch=0) or box(sy * .442 - .004, sy * .442 + .004, -.442, .442, z + .025, z + .045, G, ch=0) for sy in (-1, 1)]
        for q in range(4):     # railing, doors, columns, brackets on the four sides
            with at((0, 0, z + .18), rz=90 * q):
                [rod((-.41, -.41, h), (.41, -.41, h), .012, VR, n=6) for h in (.06, .12)]; [box(x - .014, x + .014, -.424, -.396, 0, .15, VR, ch=.003) for x in (-.41, -.14, .14)]; box(-.28, .28, -.28, .0, 0, .42, 'wood_dark', ch=0, tint=.35); [rod((sx * .28, -.28, 0), (sx * .28, -.28, .42), .026, VR, n=8) for sx in (-1, 1)]; [box(x - .1, x + .1, -.296, -.28, .02, .33, G, ch=.004, tint=.85) or box(x - .085, x + .085, -.3, -.296, .04, .31, 'wood_dark', ch=0, tint=LQ) or lathe_disc((x, -.302, .2), .042, G) for x in (-.115, .115)]; [box(-.33 - .035 * k, .33 + .035 * k, -.33 - .035 * k, 0, .4 + .035 * k, .428 + .035 * k, VR if k % 2 else 'wood_dark', ch=.004, tint=1. if k % 2 else LQ) for k in range(3)]
        zr = z + .68; n = 9; prof = [(.66, 0), (.52, .055), (.38, .13), (.24, .25), (.13, .36), (.07, .40)]
        for q in range(4):
            with at((0, 0, zr), rz=90 * q):
                P = np.array([[(r * u, -r * (1 - 0.0), h + .11 * abs(u) ** 3 * (r / .66) ** 2) for u in np.linspace(-1, 1, n)] for r, h in prof]); grid('wood_dark', P, sm=60, tint=LQ); grid('wood_dark', P[:2] - A(0, 0, .03), flip=True, sm=60, tint=(.5, .1, .07)); e = P[0]; sweep(G, e - A(0, -.004, .012), [(-.012, -.018), (.012, -.018), (.012, .018), (-.012, .018)], sm=40); sweep(G, [P[i, -1] + A(0, 0, .012) for i in range(len(prof))], ring(1, 6), scale=[.024, .022, .02, .018, .016, .014]); c = P[0, -1]; sweep(G, [c, c + A(.05, -.05, .02), c + A(.075, -.075, .08), c + A(.05, -.05, .115)], ring(1, 6), scale=[.02, .017, .012, .004]); lathe_disc((0, -.405, .17), .06, G)
                for x in (-.4, 0, .4): rod((x, -.62, -.01), (x, -.62, -.1), .004, G, n=4, caps=False); lathe(G, [(.022, -.15), (.02, -.115), (.001, -.095)], (x, -.62, 0), n=8, sm=60)
                rope([(c[0] - .02, c[1] + .02, c[2] - .05), (c[0] - .06, c[1] + .06, -.22), (.33, -.36, -.42), (.38, -.40, -.52)], .02, (.42, .12, .5), 6, PLAIN); lathe(PLAIN, [(.045, -.70), (.035, -.6), (.028, -.54), (.001, -.52)], (.38, -.40, 0), n=8, tint=(.42, .12, .5))
        zt = zr + .4; box(-.09, .09, -.09, .09, zt, zt + .05, G, ch=.01)       # phoenix
        with at((0, 0, zt + .05)):
            [rod((x, 0, 0), (x, 0, .1), .008, G, n=5) for x in (-.02, .02)]; sweep(G, [(.0, .12, .13), (0, .03, .12), (0, -.05, .17), (0, -.08, .25), (0, -.1, .31), (0, -.15, .30)], ring(1, 8), scale=[.02, .05, .045, .022, .024, .004]); [sweep(G, [(s_ * .03, 0, .15), (s_ * .15, .02, .24), (s_ * .27, .05, .23 + .1 * k), (s_ * (.33 - .03 * k), .07, .20 + .16 * k)], [(-.03, -.003), (.03, -.003), (.03, .003), (-.03, .003)], scale=[1, 1.2, .9, .1], sm=50) for s_ in (-1, 1) for k in range(3)]; [sweep(G, [(0, .1, .13), (.02 * (k - 2), .2, .22 + .02 * k), (.045 * (k - 2), .26, .36 - .01 * abs(k - 2)), (.06 * (k - 2), .22, .44)], [(-.014, -.002), (.014, -.002), (.014, .002), (-.014, .002)], scale=[.6, 1, 1.4, .3], sm=50) for k in range(5)]; lathe(G, [(.001, .33), (.012, .35), (.001, .38)], (0, -.1, 0), n=5)
        cbox(-.66, .66, -.42, .42, 0, 1.35)
def lion(o, rz=0, rx=0, s=1.):
    """shishi head: vermilion lacquer, gold eyes and teeth, white mane, green cloth"""
    RD = 'wood_red'; G = 'metal_gold'; HR = (1.15, 1.1, 1.0)
    with at(o, rz, rx, sc=s):
        def shell(pr, tint=1., m=RD): grid(m, [[(w * math.sin(a), y - d * math.cos(a), z) for a in np.linspace(-1.57, 1.57, 11)] for w, d, y, z in pr], sm=60, tint=tint)
        shell([(.17, .24, .08, .125), (.18, .26, .08, .17), (.17, .23, .09, .215), (.165, .19, .1, .235), (.175, .17, .1, .29), (.16, .13, .11, .35), (.1, .08, .12, .39), (.01, .01, .13, .4)]); shell([(.13, .17, .08, .0), (.155, .22, .08, .03), (.16, .235, .08, .075)], 1.); flat(RD, -.15, .15, -.13, .1, .075, tint=.6); flat(RD, -.16, .16, -.15, .1, .125, down=True, tint=.45)
        for a in np.linspace(-1.2, 1.2, 9): x, y = .16 * math.sin(a), .08 - .238 * math.cos(a); box(x - .013, x + .013, y - .004, y + .02, .100, .127, G, ch=0); box(x - .012, x + .012, y + .01, y + .03, .074, .096, G, ch=0)
        for sg in (-1, 1):
            ball((sg * .075, -.098, .27), .042, G, 1., 10, 7); ball((sg * .078, -.134, .268), .016, PLAIN, .08, 7, 5); sweep(PLAIN, [(sg * .02, -.12, .32), (sg * .08, -.12, .345), (sg * .15, -.06, .33)], ring(1, 6), scale=[.024, .028, .008], tint=HR); ball((sg * .04, -.155, .205), .024, RD, .8, 8, 5); ball((sg * .04, -.176, .203), .009, PLAIN, .06, 5, 4)
            with at((sg * .17, .06, .33), ry=sg * 40): lathe(RD, [(.03, 0), (.04, .04), (.02, .1), (.001, .12)], n=8, sm=60); lathe(G, [(.012, .02), (.02, .05), (.001, .085)], (0, -.025, 0), n=6)
            sweep(PLAIN, [(sg * .06, -.19, .16), (sg * .14, -.14, .15), (sg * .2, -.04, .16), (sg * .22, .04, .2)], ring(1, 5), scale=[.008, .022, .02, .004], tint=HR)
        lathe(G, [(.014, .37), (.02, .4), (.001, .47)], (0, -.0, 0), n=6)
        for i in range(26): g = rnd('ln', i); a = -1.9 + 3.8 * i / 25; x, z = .17 * math.sin(a), .22 + .17 * math.cos(a); sweep(PLAIN, [(x * .85, .1, z), (x * 1.25, .17 + .04 * g.random(), z + .05), (x * 1.45, .28, z - .04), (x * 1.4 + .03 * g.random(), .36, z - .16 - .06 * g.random())], ring(1, 4), scale=[.022, .03, .024, .002], tint=np.multiply(HR, .85 + .2 * g.random()))
def dragon(P, r=.17, head=1., seed=0):
    """paper dragon on hoops along the path P (last point = head)"""
    P = np.asarray(P, float); n = len(P); d, R, U = frames(P); sc = np.interp(np.arange(n), [0, 2, n * .5, n - 1], [.15, .55, 1., .82]) * r; k = 10; t = np.arange(k + 1) / k * 6.2832; G = np.array([[P[i] + (R[i] * math.cos(a) + U[i] * math.sin(a)) * sc[i] * (1.05 if i % 2 else .93) for a in t] for i in range(n)]); belly = np.sin(t) < -.62
    for i in range(n - 1): uv = cuv('scale', np.linspace(0, 1, k + 1)[None].repeat(2, 0), np.array([[(i % 2) * .5] * (k + 1), [(i % 2) * .5 + .5] * (k + 1)])); grid(ATL, G[i:i + 2], uv, sm=70, ao=.6, tint=1.15)
    for i in range(1, n - 1):
        b = P[i] + U[i] * sc[i] * .95; h = sc[i] * .75; V = [b - d[i] * .07 - R[i] * .01, b + d[i] * .07 - R[i] * .01, b + U[i] * h - d[i] * .07, b + d[i] * .07 + R[i] * .01, b - d[i] * .07 + R[i] * .01]; add(PLAIN, V, [(0, 1, 2), (1, 3, 2), (3, 4, 2), (4, 0, 2)], sm=0, tint=(1.0, .24, .1))
        if i % 3 == 1: lathe_ring(P[i], d[i], sc[i] * 1.06)
    with at(P[-1], math.degrees(math.atan2(d[-1][0], -d[-1][1])), sc=head):      # head looks along the path, front -y
        RD, G_ = (.95, .2, .1), 'metal_gold'; loop = lambda pr, tn, m=ATL: grid(m, [[(w * math.cos(a), y, z + h * math.sin(a)) for a in np.arange(10) / 10 * 6.2832] for y, z, w, h in pr], cuv('scale', np.linspace(0, 1, 11)[None].repeat(len(pr), 0), np.linspace(0, .6, len(pr))[:, None].repeat(11, 1)), wrap=True, sm=70, tint=tn, ao=.6, flip=True)
        loop([(.06, .02, .13, .13), (-.06, .05, .16, .13), (-.18, .05, .12, .085), (-.3, .055, .1, .06), (-.38, .07, .085, .055), (-.41, .07, .02, .02)], 1.15); loop([(.0, -.06, .1, .05), (-.14, -.1, .085, .03), (-.3, -.105, .07, .024), (-.35, -.1, .015, .012)], 1.1); beam((0, .0, -.05), (0, -.3, -.075), .1, .012, PLAIN, ch=0, tint=RD, segs=1)
        for sg in (-1, 1):
            ball((sg * .1, -.12, .13), .036, PLAIN, 1.2, 9, 6); ball((sg * .112, -.148, .135), .014, PLAIN, .05, 6, 5); sweep(G_, [(sg * .06, -.02, .16), (sg * .1, .1, .26), (sg * .13, .26, .3), (sg * .11, .36, .37)], ring(1, 6), scale=[.02, .017, .012, .003]); sweep(G_, [(sg * .1, .1, .26), (sg * .16, .14, .34)], ring(1, 5), scale=[.012, .003]); [box(sg * .075 - .008, sg * .075 + .008, -.32 + .055 * k, -.30 + .055 * k, -.035, .008, PLAIN, ch=0, tint=1.25) for k in range(4)]; sweep(PLAIN, [(sg * .07, -.37, .04), (sg * .2, -.46, .06), (sg * .26, -.42, -.06), (sg * .34, -.46, -.14)], ring(1, 4), scale=[.01, .008, .006, .002], tint=(1.1, .8, .3))
            for k in range(7): g = rnd('dm', k, sg); a = .25 + .36 * k; sweep(PLAIN, [(sg * .13 * math.sin(a), .04, .04 + .13 * math.cos(a)), (sg * .24 * math.sin(a), .13, .05 + .2 * math.cos(a)), (sg * .3 * math.sin(a), .27, .02 + .22 * math.cos(a))], ring(1, 4), scale=[.024, .026, .002], tint=(1.05, .32 + .3 * (k % 2), .1))
def lathe_ring(c, d, r, w=.012, mat='metal_gold'):
    d = unit(d); a = unit(np.cross(d, A(.1, .2, 1))); b = np.cross(d, a); t = np.linspace(0, 6.2832, 15); sweep(mat, [A(*c) + (a * math.cos(q) + b * math.sin(q)) * r for q in t], ring(1, 4), scale=[w] * 15, caps=False)


# ------------------------------------------------------------------------------------------------ treasure
def coffer(o, rz=0, w=.95, d=.5, h=.55, tint=BLACK, crest='metal_gold', open_=0., legs=.05, col=True, seed=0):
    """lacquer chest with gilt corners, lock plate and crest. open_: angle of the lid"""
    with at(o, rz):
        a, b = w / 2, d / 2; t = .03; [box(sx * a - .05 * (sx > 0), sx * a + .05 * (sx < 0), sy * b - .05 * (sy > 0), sy * b + .05 * (sy < 0), 0, legs, 'wood_dark', ch=0, tint=tint) for sx in (-1, 1) for sy in (-1, 1)]; hb = h * .74
        if open_: [box(*q, legs, hb, 'wood_dark', ch=.006, tint=tint, segs=1) for q in ((-a, a, -b, -b + t), (-a, a, b - t, b), (-a, -a + t, -b, b), (a - t, a, -b, b))]; flat('wood_red', -a, a, -b, b, legs + .03, tint=.8); [plane('wood_red', -a + t, a - t, legs, hb, y, back=k, tint=.75) for y, k in ((b - t - .002, 0), (-b + t + .002, 1))]
        else: box(-a, a, -b, b, legs, hb, 'wood_dark', ch=.008, tint=tint, segs=1)
        with at((0, b, hb), rx=-open_): box(-a - .014, a + .014, -d - .014, .014, .004, h - hb, 'wood_dark', ch=.02, tint=np.multiply(tint, 1.15), segs=1); [box(x - .03, x + .03, -d - .019, .018, .004, h - hb + .004, crest, ch=0, tint=.9, segs=1) for x in (-a * .7, a * .7)]; box(-.035, .035, -d - .024, -d - .012, -.05, .06, crest, ch=.003); open_ or lathe('metal_gold', [(.001, h - hb + .004), (.07, h - hb + .003), (.07, h - hb + .001)][::-1], (0, -b, 0), n=16, sm=20)
        for sx in (-1, 1): [box(*sorted((sx * (a + .004), sx * (a - .075))), -b - .004, -b + .01, z, z + .075, crest, ch=0, tint=.9, segs=1) for z in (legs, hb - .075)]
        lathe_disc((0, -b - .004, legs + (hb - legs) * .5), .055, crest); [box(x - .02, x + .02, -b - .005, -b + .002, legs, hb, crest, ch=0, tint=.8, segs=1) for x in (-a * .7, a * .7)]; col and cbox(-a, a, -b, b, 0, h)
def scales(o, rz=0):
    """merchant's balance on a small drawer box"""
    with at(o, rz):
        box(-.17, .17, -.07, .07, 0, .08, FL, ch=.006, tint=(1.0, .65, .5)); [ball((x, -.075, .04), .008, 'metal_gold', 1., 6, 4) for x in (-.09, .09)]; rod((0, 0, .08), (0, 0, .4), .009, 'metal_gold', n=7); beam((-.17, 0, .385), (.17, 0, .375), .012, .012, 'metal_gold', ch=0, segs=1); ball((0, 0, .41), .015, 'metal_gold')
        for s, z in ((-1, .385), (1, .375)): [rod((s * .165, 0, z), (s * .165 + .05 * math.cos(q), .05 * math.sin(q), z - .2), .002, 'metal_gold', n=3, caps=False) for q in (.5, 2.6, 4.7)]; lathe('metal_gold', [(.001, z - .215), (.03, z - .21), (.056, z - .198), (.03, z - .206), (.001, z - .21)], (s * .165, 0, 0), n=12, sm=50)
def coins(o, n=6, r=.016, oval=False, seed=0):
    with at(o): lathe('metal_gold', [(.001, 0), (r, 0), (r, .0045 * n), (.001, .0045 * n)], n=9, sm=20) 
def silkroll(o, rz=0, r=.055, L=.4, cell='wave', tint=1.):
    with at(A(*o) + A(0, 0, r), rz), at((0, 0, 0), ry=90):
        n = 10; t = np.arange(n + 1) / n * 6.2832; P = np.array([[(r * math.cos(a), r * math.sin(a), z) for a in t] for z in (-L / 2, 0, L / 2)]); skin(cell, P, tint=tint, U=(0, 1), ao=.7); [lathe(PLAIN, [(.001, z), (r, z)][::k], n=10, sm=20, tint=(1.05, .95, .8)) for z, k in ((-L / 2, -1), (L / 2, 1))]
def pot_fine(o, h=.42, r=.15, tint=(.75, .85, .9), band=(.18, .3, .55)):
    p = [(.5, 0), (.55, .03), (.72, .2), (.98, .52), (1, .68), (.8, .84), (.42, .91), (.4, .96), (.52, 1), (.38, .97), (.001, .9)]; tn = np.array([np.multiply(band if i in (2, 5, 8) else tint, 1.) for i in range(len(p))]); lathe(PLAIN, [(r * a, h * b) for a, b in p], o, n=18, sm=60, tint=tn)


def floorcloth(cell, x0, x1, y0, y1, z, tint=1., edge=.012): x, y = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 7)); skin(cell, np.stack([x0 + (x1 - x0) * x, y0 + (y1 - y0) * y, z + edge + .003 * wob(x * 5, y * 5, 2)], -1), tint=tint, ao=.8)
def rug(x0, x1, y0, y1, z, mat='fabric_red', tint=1.1, rim=(.9, .7, .35)): 
    P = np.array([[(x, y, z + .012 + .002 * wob(x * 6, y * 6, 1)) for x in np.linspace(x0, x1, 6)] for y in np.linspace(y0, y1, 6)]); grid(mat, P, P[..., :2], sm=80, tint=tint); [box(*q, z, z + .016, PLAIN, ch=0, tint=rim) for q in ((x0, x1, y0, y0 + .02), (x0, x1, y1 - .02, y1), (x0, x0 + .02, y0, y1), (x1 - .02, x1, y0, y1))]


# ------------------------------------------------------------------------------------------------ people's places
_n = {}
def fresh(): _n.clear()
def fold():
    """fewer draw calls: small amounts of rare materials move to a common one with the same colour"""
    from collections import Counter
    c = Counter()
    for o in S.ops: c[o[0]] += len(o[1])
    lin = lambda m: np.array(C.lin(C.SHARED[m][0])); to = {}
    for m, d, k in (('fabric_red', PLAIN, 400), ('fabric_indigo', PLAIN, 400), ('fabric_kotatsu', PLAIN, 400), ('bark_a', 'wood_dark', 400), ('wood_red', PLAIN, 200), ('straw', 'tatami', 9999) if c['tatami'] > c['straw'] else ('tatami', 'straw', 9999), ('stone_block', PLAIN, 99)):
        if 0 < c[m] < k: to[m] = d, lin(m) / lin(d), C.SHARED[m][1] / C.SHARED[d][1]
    S.ops = [o if o[0] not in to else (to[o[0]][0], o[1], o[2], o[3] * to[o[0]][2], o[4] * to[o[0]][1], o[5]) for o in S.ops]
def folded(rooms, box_=None, dim=None):
    """box_ = half width and depth range of the plaster: twigs and rods never pierce a wall. dim = {room: share of the lamp power}: white plaster burns out easily, and every fire already gives 1.3"""
    def w(fn, q=1.):
        def f():
            fn(); fold()
            for a in S.anchors:
                if 'power' in a[4] and 'fire' not in a[0]: a[4]['power'] = round(a[4]['power'] * q, 3)
            if box_: [np.clip(o[1], (-box_[0], box_[1], -9), (box_[0], box_[2], 99), out=o[1]) for o in S.ops]
        return f
    return {k: w(v, (dim or {}).get(k, 1.)) for k, v in rooms.items()}
def place(kind, p, rz=0, use=None, **k): _n[kind] = _n.get(kind, 0) + 1; anchor(f'anchor_{kind}_{_n[kind]}', p, rz, **({'use': use} if use else {}), **k)
def cushion(o, rz=0, cell='hemp', s=.55, h=.09, tint=1.):
    with at(o, rz):
        u = np.sin(np.linspace(-1, 1, 8) * math.pi / 2); X_, Y_ = np.meshgrid(u, u); e = np.clip((1 - X_ ** 4) * (1 - Y_ ** 4), 0, 1) ** .42; k = 1 - .06 * (1 - np.abs(X_ * Y_)) * np.maximum(np.abs(X_), np.abs(Y_)) ** 6; x, y = X_ * s / 2 * k, Y_ * s / 2 * k; uv = cuv(cell, X_ * .4 + .5, Y_ * .4 + .5); grid(ATL, np.stack([x, y, h * (.35 + .65 * e) - .018 * np.exp(-(X_ ** 2 + Y_ ** 2) * 9)], -1), uv, sm=80, tint=tint); grid(ATL, np.stack([x, y, h * .35 * (1 - e)], -1), uv, flip=True, sm=80, tint=tint)
def seat(o, rz=0, use='meal', cell='hemp', s=.55): cell and cushion(o, rz, cell, s); place('sit', (o[0], o[1], o[2]), rz, use)
def abacus(o, rz=0):
    with at(o, rz): [box(*q, 0, .022, 'wood_dark', ch=.003, tint=.6, segs=1) for q in ((-.17, .17, -.055, -.045), (-.17, .17, .045, .055), (-.17, -.16, -.055, .055), (.16, .17, -.055, .055), (-.16, .16, .014, .02))]; [lathe(FL, [(.004, -.004), (.011, 0), (.004, .004)], (-.14 + .028 * i, y, .012), n=6, tint=(1.1, .6, .45)) for i in range(11) for y in (-.034, -.02 - .008 * (i % 2), .032)]
def ribs(o, rz=0, n=14, L=.6, r=.05):
    """bundle of split bamboo ribs tied twice"""
    with at(o, rz):
        for i in range(n): q = i * 2.4; k = r * math.sqrt(i / n); g = rnd('ribs', i, *o); beam((-L / 2 + .03 * g.random(), k * math.cos(q), r + k * math.sin(q)), (L / 2 - .03 * g.random(), k * math.cos(q + .1), r + k * math.sin(q)), .012, .012, LW, ch=0, segs=1, tint=np.multiply(BAM, .9 + .3 * g.random()))
        for x in (-L * .3, L * .3):
            with at((x, 0, r), ry=90): lathe(PLAIN, [(r * 1.05, -.012), (r * 1.18, 0), (r * 1.05, .012)], n=8, tint=(.8, .25, .15))
def camellia(p, s=.045):
    """one red camellia, yellow stamens, three leaves"""
    c = A(*p)
    for ring_, (k, r, up, m) in enumerate(((.95, 1.25, .1, 5), (.6, .95, .35, 5), (.3, .6, .6, 4))):
        for i in range(m):
            a = i / m * 6.2832 + ring_ * .6; d, t = A(math.cos(a), math.sin(a), 0), A(-math.sin(a), math.cos(a), 0); P = np.array([[c + d * s * (.1 + r * v) + t * s * .62 * u * math.sin(.45 + v * 2.2) + Z * s * (up * v + .22 * v * v + .12 * u * u) for u in (-1, 0, 1)] for v in (0, .4, .8, 1.)]); [grid(PLAIN, P, flip=f, sm=80, tint=(1.05 - .12 * ring_, .1, .08), ao=.4) for f in (0, 1)]
    [rod(c + A(math.cos(i * 1.05), math.sin(i * 1.05), 0) * s * .1, c + A(math.cos(i * 1.05) * .2, math.sin(i * 1.05) * .2, .8) * s, s * .035, PLAIN, n=4, tint=(1.3, 1.0, .3)) for i in range(6)]
def leaf(p, d, L=.09, w=.035, tint=(.16, .34, .16)):
    d = unit(A(*d)); t = unit(np.cross(d, Z)); u = np.cross(t, d); P = np.array([[A(*p) + d * L * v + t * w * q * math.sin(v * 3.0 + .1) + u * (.012 * abs(q) - .3 * L * v * v) for q in (-1, 0, 1)] for v in np.linspace(0, 1, 5)]); [grid(PLAIN, P, flip=f, sm=80, tint=tint) for f in (0, 1)]
def rack_cradle(o, rz=0, r=.4, w=.6):
    """stand for a barrel drum: the drum axis lies along y"""
    with at(o, rz): [beam((s * r * .95, y, .0), (-s * r * .55, y, r * 1.35), .06, .05, 'wood_dark', tint=.7, segs=1) for s in (-1, 1) for y in (-w * .32, w * .32)]; [box(-.03 + s * r * .7, .03 + s * r * .7, -w * .42, w * .42, .08, .13, 'wood_dark', ch=.006, tint=.7) for s in (-1, 1)]
def beater(p, q): rod(p, q, .014, LW, n=6, tint=(1.1, 1., .8)); ball(q, .026, LW, 1., 8, 5)
def board(cell, o, rz=0, w=.6, h=.3, tint=(.5, .4, .35), U=None, V=None, rim='metal_gold'):
    """sign board, front to -y, centre o"""
    with at(o, rz): box(-w / 2, w / 2, -.02, .02, -h / 2, h / 2, 'wood_dark', ch=.008, tint=tint, segs=1); s = min(w, h) * .42; pic(cell, -s, s, -s, s, -.023, U=U, V=V); [box(sx * w / 2 - .02, sx * w / 2 + .02, -.026, .026, sz * h / 2 - .02, sz * h / 2 + .02, rim, ch=0, tint=.8) for sx in (-1, 1) for sz in (-1, 1)]


# ------------------------------------------------------------------------------------------------ walls
def sieve(o, r=.2, rz=0, tint=(1., .92, .7)):
    """flat bamboo tray hung on the wall, front to -y"""
    with at(o, rz, 90): lathe('straw', [(.001, .012), (r * .5, .01), (r * .9, .014), (r * .94, .045), (r, .045), (r, 0), (.001, 0)], n=18, sm=40, tint=[np.multiply(tint, q) for q in (.8, .9, .75, 1.05, 1.1, .8, .8)])
def plaques(o, rz=0, n=8, w=.075, h=.26, gap=.035, turned=()):
    """wooden name tags on a rail, one written column each, front to -y; turned = tags that show their blank side"""
    with at(o, rz):
        a = n * (w + gap) / 2; box(-a - .03, a + .03, -.03, 0, .0, .035, 'wood_dark', ch=.005, tint=.9, segs=1)
        for k in range(n): x = -a + (k + .5) * (w + gap); box(x - w / 2, x + w / 2, -.03, -.016, -h - .02, -.01, LW, ch=0, tint=(1.05 - .05 * (k % 3), .95 - .05 * (k % 3), .8 - .05 * (k % 3)), segs=1); k in turned or pic(('p5', 'p4')[k % 3 == 2], x - w * .36, x + w * .36, -h, -.03, -.0312, tint=(1., .9, .72), U=((k * 3 % 4) / 4 + .02, (k * 3 % 4) / 4 + .23), V=(.06, .96))
def kamidana(o, rz=0, w=.82):
    """house altar: shelf on two brackets, little cedar shrine, sacred rope, two vases of evergreen; o = middle of the shelf at the wall, front to -y"""
    with at(o, rz):
        a = w / 2; box(-a, a, -.27, 0, 0, .025, LW, ch=.004, tint=(1.05, .92, .75), segs=1); [beam((s * a * .8, -.21, -.005), (s * a * .8, -.005, -.17), .02, .025, LW, ch=0, segs=1, tint=(.95, .82, .66)) for s in (-1, 1)]
        box(-.15, .15, -.2, -.04, .025, .06, LW, ch=.003, tint=.95, segs=1); box(-.115, .115, -.17, -.05, .06, .23, LW, ch=.003, tint=1.05, segs=1); [box(s * .055 - .045, s * .055 + .045, -.176, -.168, .075, .215, LW, ch=0, tint=.8, segs=1) for s in (-1, 1)]; [ball((s * .016, -.18, .14), .007, 'metal_gold', 1., 5, 4) for s in (-1, 1)]
        [beam((-.2, -.11 + s * .055, .272), (.2, -.11 + s * .055, .272), .15, .014, LW, up=(0, s * .62, 1), ch=0, segs=1, tint=(1., .86, .7)) for s in (-1, 1)]; [rod((x, -.11, .31), (x + .001, -.19, .305), .011, 'metal_gold', n=6, tint=.9) for x in (-.1, 0, .1)]
        P = sag((-a + .03, -.275, .03), (a - .03, -.275, .03), .045, 7); sweep('straw', P, ring(1, 6), scale=.012 + .016 * np.sin(np.linspace(0, 3.14, 7)), tint=(1.1, 1., .75), sm=70)
        for k in (1, 3, 5): x, y, z = P[k]; [plane(PLAIN, x - .025 + .018 * (j % 2), x + .012 + .018 * (j % 2), z - .09 - .045 * j, z - .035 - .045 * j, y - .012 - .003 * j, tint=1.15) for j in range(3)]
        for s in (-1, 1):
            lathe(PLAIN, [(.022, .025), (.034, .06), (.016, .1), (.02, .115), (.001, .11)], (s * .29, -.14, 0), n=8, sm=60, tint=1.2)
            for k in range(7): q = k * 2.4; leaf((s * .29, -.14, .115 + .02 * k), (math.cos(q), math.sin(q), 1.1), .085, .035, (.12, .3, .13))
def kite(cell, o, rz=0, w=.5, h=.8, tail=.7, U=None, V=None):
    """paper kite with bamboo frame and two tails, front to -y, centre o"""
    with at(o, rz):
        P = np.array([[(w * u, -.03 - .05 * (1 - (2 * u) ** 2), h * v) for u in np.linspace(-.5, .5, 7)] for v in (-.5, 0, .5)]); skin(cell, P, U=U, V=V, ao=.4); [sweep(LW, [(w * u * 1.05, -.022 - .05 * (1 - (2 * u) ** 2), h * v) for u in np.linspace(-.5, .5, 7)], [(-.007, 0), (.007, 0), (0, .007)], tint=BAM) for v in (-.5, .5)]; [rod((s * w / 2, -.03, -h / 2 - .03), (s * w / 2, -.03, h / 2 + .03), .007, LW, n=4, tint=BAM) for s in (-1, 1)]
        for s in (-1, 1): Q = np.array([[(s * w * .32 + x + .03 * math.sin(v * 5 + s), -.03 - .02 * math.sin(v * 7), -h / 2 - tail * v) for x in (-.02, .02)] for v in np.linspace(0, 1, 8)[::-1]]); grid(PLAIN, Q, Q[..., [0, 2]], sm=80, tint=(.85, .15, .1) if s < 0 else (1.1, 1.05, .95))
