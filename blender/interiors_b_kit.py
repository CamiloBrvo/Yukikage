"""Pieces for interiors_b.py: wall skins, lamps, pottery, stoves, silk, fish, masks, dolls ... all original, modelled for close view at a low triangle count.
Same conventions as arch_houses_kit: Blender space, z up, a piece stands at `o` and looks to -y."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_props import tatami, scroll, kettle, hanging, branch, flower, noren, chochin, umbrella, kotatsu, byobu, PLAIN

WL, WD, WR, IR, GO, ST = 'wood_light', 'wood_dark', 'wood_red', 'metal_dark', 'metal_gold', 'straw'
OAK, NUT, HONEY, ASH, SMOKE = (.62, .44, .31), (.4, .27, .19), (.95, .74, .52), (.8, .78, .74), (.3, .23, .19)
INK, GOLD, WHITE, COBALT = (.05, .045, .05), (1.25, .8, .22), (1.2, 1.16, 1.08), (.1, .17, .5)
PLAN = {}


# ------------------------------------------------------------------------------------------------ the room itself
def plan(X, y0, y1): PLAN.update(X=X, y0=y0, y1=y1)
def on(side, s=0., z=0., off=0.):
    """frame on a wall: L R B F, s = world coordinate along it. Local x runs along the wall (towards +world for L and B, - for R and F), the room is at -y"""
    X, a, b = PLAN['X'], PLAN['y0'], PLAN['y1']; return {'L': at((-X + off, s, z), 90), 'R': at((X - off, s, z), -90), 'B': at((s, b - off, z), 0), 'F': at((s, a + off, z), 180)}[side]


def cut(b, seg): return np.array(sorted({float(v) for a, c in zip(b, b[1:]) for v in np.linspace(a, c, max(1, round((c - a) / seg)) + 1)}))


def skin(side, z0, z1, mat, tint=1., holes=(), s0=None, s1=None, off=.012, seg=.9, foot=.16):
    """thin new face on a plaster wall between the timbers: its own colour in every house. holes in world coordinates (s0, s1, z0, z1)"""
    lo, hi = (PLAN['y0'], PLAN['y1']) if side in 'LR' else (-PLAN['X'], PLAN['X']); lo = lo if s0 is None else s0; hi = hi if s1 is None else s1; H = [h for h in holes if h[0] < hi and h[1] > lo and h[3] > z0 and h[2] < z1]
    if side in 'RF': lo, hi, H = -hi, -lo, [(-h[1], -h[0], h[2], h[3]) for h in H]
    H = [(max(a, lo), min(b, hi), max(c, z0), min(d, z1)) for a, b, c, d in H]; X, ZZ = cut(sorted({lo, hi, *[v for h in H for v in h[:2]]}), seg), cut(sorted({z0, z1, *[v for h in H for v in h[2:]]}), seg); n = len(X)
    q = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ZZ) - 1) for i in range(n - 1) if not any(h[0] < (X[i] + X[i + 1]) / 2 < h[1] and h[2] < (ZZ[j] + ZZ[j + 1]) / 2 < h[3] for h in H)]
    Vx, Vz = np.meshgrid(X, ZZ); V = np.stack([Vx, 0 * Vx, Vz], -1).reshape(-1, 3); T = quads(np.array(q)); k = (1 - foot * np.exp(-(V[:, 2] - z0) / .35)) * (1 + .05 * wob(V[:, 0] * 1.4, V[:, 2] * 1.3, z0 + len(H)))
    with on(side, 0, 0, off): add(mat, V, T, V[T][..., [0, 2]] + 7, tint=np.asarray(tint, float) * k[:, None], sm=0)


def panel(side, s0, s1, z0, z1, mat=WL, tint=OAK, w=.24, off=.022, cap=.05, horiz=False, var=.2):
    """boards on a wall, flat strips with dark joints, a rail on top"""
    a, b = (s0, s1) if side in 'LB' else (-s1, -s0); r = rnd('pan', side, s0, z0)
    with on(side, 0, 0, off):
        plane(mat, a, b, z0, z1, .006, seg=9, tint=np.multiply(tint, .25))
        L, W = (b - a, z1 - z0) if horiz else (z1 - z0, b - a); n = max(1, round(W / w)); d = W / n
        for i in range(n):
            t = np.multiply(tint, 1 - var / 2 + var * r.random()); u, v = i * d + .004, (i + 1) * d - .004; o = r.random() * 2
            P = np.array([[(a, 0, z0 + u), (b, 0, z0 + u)], [(a, 0, z0 + v), (b, 0, z0 + v)]]) if horiz else np.array([[(a + u, 0, z0), (a + v, 0, z0)], [(a + u, 0, z1), (a + v, 0, z1)]]); UV = np.array([[(o, u), (o + L, u)], [(o, v), (o + L, v)]]) if horiz else np.array([[(o, u), (o, v)], [(o + L, u), (o + L, v)]]); grid(mat, P, UV, tint=t)
        if cap: beam((a, -.012, z1), (b, -.012, z1), .035, cap, mat, ch=.006, caps=(0, 0), tint=np.multiply(tint, .8), segs=1)


def tidy():
    """silk, glaze and skin use the plaster material: keep their UVs in a patch of the texture without cracks. Call before the skins are drawn"""
    for i, (m, W, N, UV, tn, ao) in enumerate(S.ops):
        if m == PLAIN: S.ops[i] = (m, W, N, .5 + .1 * np.sin(UV * 2.1), tn, ao)


def bx(x0, x1, y0, y1, z0, z1, mat=WL, tint=OAK, ch=0, col=False, **k): box(x0, x1, y0, y1, z0, z1, mat, tint=tint, ch=ch, segs=1, col=col, **k)


def stroke(p, w, y=0., mat=WD, tint=INK, ao=0.):
    """brush stroke on the plane y, facing -y. p: (x, z) points, w: width or one per point"""
    p = np.asarray(p, float); d = unit(np.gradient(p, axis=0)); r = np.stack([d[:, 1], -d[:, 0]], 1) * (np.ones(len(p)) * np.asarray(w)).reshape(-1, 1) / 2; V = np.stack([p - r, p + r], 1); grid(mat, np.stack([V[..., 0], np.full(V.shape[:2], y), V[..., 1]], -1), sm=80, tint=tint, ao=ao)


def disc(cx, cz, r, y=0., mat=PLAIN, tint=1., n=10, ry=None, a0=0., ao=0.):
    t = np.arange(n) / n * 2 * math.pi + a0; V = np.r_[[(cx, y, cz)], np.stack([cx + r * np.cos(t), np.full(n, y), cz + (ry or r) * np.sin(t)], 1)]; add(mat, V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], sm=0, tint=tint, ao=ao)


GLYPH = dict(
    katana=[[(-.7, .6), (.7, .6), (.6, -.6), (.35, -.78), (.15, -.6)], [(-.02, .6), (-.15, 0), (-.75, -.8)]],
    tsuchi=[[(-.5, .3), (.5, .3)], [(0, .85), (0, -.75)], [(-.85, -.75), (.85, -.75)]],
    cha=[[(-.8, .7), (.8, .7)], [(-.32, .92), (-.28, .5)], [(.32, .92), (.28, .5)], [(0, .5), (-.35, .2), (-.85, -.02)], [(0, .48), (.35, .2), (.85, -.02)], [(-.45, -.1), (.45, -.1)], [(0, .2), (0, -.88), (-.14, -.75)], [(-.25, -.32), (-.6, -.7)], [(.25, -.32), (.6, -.7)]],
    sakana=[[(-.15, .95), (-.65, .5)], [(-.25, .76), (.3, .76), (.08, .45)], [(-.55, .45), (-.55, -.25)], [(-.55, .45), (.55, .45), (.55, -.25)], [(-.55, .1), (.55, .1)], [(-.55, -.25), (.55, -.25)], [(0, .45), (0, -.25)], [(-.65, -.45), (-.85, -.85)], [(-.25, -.48), (-.2, -.82)], [(.2, -.48), (.3, -.82)], [(.6, -.45), (.88, -.85)]],
    men=[[(-.85, .85), (.85, .85)], [(.02, .85), (-.12, .52)], [(-.72, .52), (-.72, -.82)], [(-.72, .52), (.72, .52), (.72, -.82)], [(-.72, -.76), (.72, -.76)], [(-.25, .52), (-.25, -.76)], [(.25, .52), (.25, -.76)], [(-.25, .1), (.25, .1)], [(-.25, -.32), (.25, -.32)]],
    kusuri=[[(-.85, .76), (.85, .76)], [(-.32, .96), (-.3, .6)], [(.32, .96), (.3, .6)], [(.02, .62), (-.08, .48)], [(-.28, .48), (-.28, -.08)], [(-.28, .48), (.28, .48), (.28, -.08)], [(-.28, .2), (.28, .2)], [(-.28, -.08), (.28, -.08)], [(-.75, .48), (-.45, .26)], [(-.8, -.08), (-.45, .1)], [(.75, .5), (.48, .3)], [(.45, .14), (.8, -.05)], [(-.85, -.28), (.85, -.28)], [(0, -.08), (0, -.98)], [(-.05, -.3), (-.75, -.88)], [(.05, -.3), (.75, -.88)]],
    koromo=[[(0, .97), (.02, .66)], [(-.85, .6), (.85, .6)], [(-.05, .6), (-.35, .22), (-.88, -.1)], [(-.28, .2), (-.28, -.75), (.1, -.5)], [(.65, .32), (.2, .02)], [(.02, .38), (.35, -.35), (.88, -.8)]],
    so=[[(-.5, .82), (.5, .86), (-.62, .22), (.68, .32), (.02, -.05), (-.18, -.45), (.05, -.78), (.4, -.86)]],
    ba=[[(-.65, .8), (-.76, 0), (-.6, -.82)], [(-.2, .35), (.7, .42)], [(.28, .85), (.3, -.5), (.05, -.8), (-.12, -.6), (.3, -.55), (.7, -.85)], [(.68, .98), (.76, .76)], [(.88, 1.02), (.98, .8)]])


def glyph(name, cx, cz, y, s, w=.2, tint=INK, mat=WD):
    """a character brushed on the plane y, half size s"""
    for q in GLYPH[name]: q = np.array(q) * s + (cx, cz); n = len(q); stroke(q, s * w * (np.linspace(1.15, .7, n) if n > 1 else 1), y, mat, tint)


SCR = [[(-1, .1, 1, .2)], [(-1, .7, 1, .8), (-.8, -.7, .9, -.6), (.05, .8, -.05, -.7)], [(-.6, .8, -.8, -.8), (-.7, .75, .7, .8), (.7, .8, .6, -.9), (-.6, 0, .6, .05)], [(.1, 1, -.9, -.7), (-.1, .4, .9, -.8)], [(-.9, .5, .9, .6), (0, 1, -.1, -1), (-.1, 0, -.8, -.6), (.1, 0, .8, -.6)], [(-.7, .9, -.5, .4), (-.9, 0, .9, .1), (.2, .9, -.6, -.9)], [(-.8, .8, .8, .85), (-.6, .2, .6, .25), (-.9, -.5, .9, -.4)], [(-.5, .9, -.7, -.6), (.5, .9, .6, -.9), (-.9, .2, .9, .3)]]
def scribble(x, z0, z1, y, s=.03, k=1, tint=INK):
    """a column of small writing: every sign is one of eight little figures of two to four strokes"""
    g = rnd('scr', x, z0, k); z = z1 - s; last = -1
    while z > z0 + s * .5:
        c = int(g.integers(0, 8)); c = (c + 1) % 8 if c == last else c; last = c; h = s * (.62 + .2 * g.random())
        for a, b, d, e in SCR[c]: stroke([(x + a * h, z + b * h), (x + d * h, z + e * h)], [s * .3, s * .2], y, tint=tint)
        z -= s * 2.05


# ------------------------------------------------------------------------------------------------ lamps
def flame(p, h=.05, tint=(1, .66, .3)): lathe('glow_paper', [(.001, 0), (h * .28, h * .3), (h * .16, h * .62), (.001, h)], p, n=6, sm=80, tint=tint, ao=0)


def lamp(o, kind='andon', i=None, power=.9, radius=6.5, h=.6, r=.13, tint=(1, .88, .66), wood=OAK, mat=WL, col=True):
    """standing lamps: andon (square), round, bonbori (six-sided on a stem), candle (iron), dish (oil)"""
    with at(o):
        zl = h * .7
        if kind == 'andon':
            for sx in (-1, 1):
                for sy in (-1, 1): bx(sx * r - .012, sx * r + .012, sy * r - .012, sy * r + .012, 0, h, mat, wood)
            for q in range(4):
                with at((0, 0, 0), 90 * q):
                    z0 = h * .24; Z_ = np.linspace(z0, h - .03, 3); X = np.linspace(-r, r, 3); g = np.array([[.62, .8, .62], [.8, 1.1, .8], [.45, .6, .45]]); grid('glow_paper', np.array([[(x, -r + .006, z) for x in X] for z in Z_]), sm=0, tint=g[..., None] * np.array(tint), ao=0)
                    for z in (.05, z0, h - .03): bx(-r, r, -r - .008, -r + .008, z - .01, z + .01, mat, wood, caps=(0, 0))
                    bx(-.004, .004, -r - .004, -r + .004, z0, h - .03, mat, wood, caps=(0, 0), sides='trl')
        elif kind == 'round':
            z = np.linspace(h * .2, h * .94, 5); lathe('glow_paper', np.stack([r * np.array([.97, 1, 1, 1, .97]), z], 1), n=14, sm=70, tint=np.array([.55, .85, 1.1, .8, .45])[:, None] * np.array(tint), ao=0)
            for q in (.2, .58, .94): lathe(mat, [(r * .98, h * q - .009), (r * 1.06, h * q - .009), (r * 1.06, h * q + .009), (r * .98, h * q + .009)], n=14, sm=20, tint=wood)
            lathe(mat, [(r * 1.25, 0), (r * 1.25, .03), (.001, .035)], n=14, sm=20, tint=wood); [rod((r * math.cos(a), r * math.sin(a), .03), (r * math.cos(a), r * math.sin(a), h * .94), .008, mat, n=4, tint=wood, caps=False) for a in (.5, 2.6, 4.7)]
        elif kind == 'bonbori':
            lathe(mat, [(r * 1.1, 0), (r * 1.1, .025), (r * .5, .045), (.014, .06), (.014, h * .6), (r * .55, h * .62), (.001, h * .625)], n=6, sm=20, tint=wood); z = [h * .62, h * .82, h]; lathe('glow_paper', [(r * .56, z[0]), (r * .86, z[1]), (r * 1.12, z[2])], n=6, sm=10, tint=np.array([.75, 1.1, .55])[:, None] * np.array(tint), ao=0); lathe(mat, [(r * 1.12, h - .01), (r * 1.18, h - .01), (r * 1.18, h + .012), (r * 1.1, h + .012)], n=6, sm=10, tint=wood)
            [beam((r * .56 * math.cos(a), r * .56 * math.sin(a), z[0]), (r * 1.13 * math.cos(a), r * 1.13 * math.sin(a), h), .01, .01, mat, ch=0, tint=wood, segs=1, caps=(0, 0)) for a in np.arange(6) * math.pi / 3]; zl = h * .85
        elif kind == 'candle':
            lathe(IR, [(r * .9, 0), (r * .8, .015), (.012, .03), (.01, h * .74), (r * .45, h * .78), (r * .5, h * .8), (.001, h * .79)], n=10, sm=35, tint=1.2); lathe(PLAIN, [(.016, h * .79), (.02, h * .97), (.001, h * .98)], n=7, tint=(1.2, 1.1, .9)); flame((0, 0, h * .98), .07); zl = h
        elif kind == 'dish':
            lathe(mat, [(r * .8, 0), (r * .8, .025), (.02, .04), (.018, h * .86), (r * .5, h * .88), (.001, h * .885)], n=8, sm=25, tint=wood); lathe(PLAIN, [(r * .3, h * .885), (r * .6, h * .94), (r * .5, h * .93), (.001, h * .91)], n=10, tint=(.55, .36, .26)); flame((r * .4, 0, h * .93), .06); zl = h
        if col: cbox(-r, r, -r, r, 0, h)
        if i: anchor(f'anchor_lamp_{i}', (0, 0, zl), radius=radius, power=power)


def hang_lamp(p, kind='hachiken', i=None, power=.9, radius=7., drop=.5, r=.24, tint=(1, .85, .6), wood=NUT):
    """hanging from p (on a joist): hachiken (broad shop lamp), box (square with a roof), ball (paper), basket (woven shade)"""
    x, y, z = p; b = z - drop; rod((x, y, b), (x, y, z), .006, WD, n=4, tint=.5, caps=False)
    with at((x, y, b)):
        if kind == 'hachiken':
            lathe('glow_paper', [(r * .62, -.3), (r * .74, -.17), (r * .74, -.05)], n=12, sm=70, tint=np.array([.75, 1.1, .7])[:, None] * np.array(tint), ao=0); lathe('glow_paper', [(.001, -.302), (r * .62, -.3)], n=12, tint=np.multiply(tint, .8), ao=0); lathe(WL, [(r * 1.5, -.07), (r * 1.52, -.055), (r * .8, .01), (.001, .035)], n=12, sm=30, tint=wood); lathe(WL, [(r * .7, -.05), (r * 1.5, -.07)], n=12, tint=np.multiply(wood, 1.3)); [lathe(WL, [(r * k, zz - .008), (r * k + .008, zz), (r * k, zz + .008)], n=12, tint=wood) for k, zz in ((.62, -.3), (.745, -.17))]
        elif kind == 'box':
            a = r * .5
            for q in range(4):
                with at((0, 0, 0), 90 * q): grid('glow_paper', np.array([[(s, -a, zz) for s in (-a, 0, a)] for zz in (-.32, -.2, -.06)]), sm=0, tint=np.array([[.6, .8, .6], [.8, 1.1, .8], [.45, .6, .45]])[..., None] * np.array(tint), ao=0); [bx(-a - .01, a + .01, -a - .01, -a + .008, zz - .012, zz + .012, WL, wood, caps=(0, 0)) for zz in (-.32, -.06)]; bx(-a - .012, -a + .01, -a - .012, -a + .01, -.33, -.04, WL, wood); bx(-.004, .004, -a - .005, -a, -.32, -.06, WL, wood, caps=(0, 0), sides='trl')
            lathe(WL, [(a * 2.05, -.045), (a * 2.05, -.03), (.02, .06), (.001, .06)], n=4, sm=10, tint=wood)
        elif kind == 'ball':
            t = np.linspace(-1.35, 1.35, 8); lathe('glow_paper', np.stack([r * np.cos(t), -r + r * .92 * np.sin(t)], 1), n=14, sm=75, tint=(.55 + .5 * np.cos(t - .1))[:, None] * np.array(tint), ao=0); [lathe(WD, [(.001, zz), (r * .3, zz), (r * .3, zz + .025), (.001, zz + .025)], n=10, sm=20, tint=.6) for zz in (-r * 1.92, -.1 * r)]
        else:
            lathe('glow_paper', [(.001, -.2), (.05, -.16), (.05, -.1), (.001, -.06)], n=8, sm=70, tint=tint, ao=0); lathe('tatami', [(r, -.2), (r * .95, -.1), (r * .5, 0), (.001, .02)], n=12, sm=40, tint=(.85, .66, .42)); lathe('tatami', [(.001, .0), (r * .5, -.015), (r * .93, -.11), (r * .98, -.2)], n=12, sm=40, tint=(1.5, 1.05, .6))
    if i: anchor(f'anchor_lamp_{i}', (x, y, b - .32), radius=radius, power=power)


# ------------------------------------------------------------------------------------------------ pottery and small vessels
PR = dict(bowl=[(.42, 0), (.46, .14), (.82, .42), (1, 1), (.92, .97), (.5, .3), (.001, .24)], dish=[(.45, 0), (.5, .2), (1, .85), (1, 1), (.5, .4), (.001, .35)], cup=[(.72, 0), (.95, .15), (1, 1), (.88, .97), (.7, .35), (.001, .3)],
          jar=[(.6, 0), (.72, .06), (1, .5), (.92, .74), (.55, .9), (.63, 1), (.48, .98), (.42, .87), (.001, .85)], vase=[(.5, 0), (.78, .2), (1, .48), (.72, .72), (.3, .85), (.29, .92), (.5, 1), (.34, .97), (.001, .9)], bottle=[(.82, 0), (1, .08), (1, .42), (.38, .66), (.3, .88), (.42, 1), (.001, .98)],
          lid=[(.7, 0), (.95, .08), (1, .62), (.92, .76), (.98, .78), (.9, .86), (.15, .92), (.18, 1), (.001, 1)], urn=[(.55, 0), (.8, .2), (1, .56), (.98, .75), (.72, .9), (.76, 1), (.6, .99), (.55, .9), (.001, .88)])


def pot(o, kind='bowl', r=.07, h=.07, tint=(.62, .42, .3), glaze=None, line=None, n=9, dip=.4, inner=None, at_z=.62):
    """thrown pottery: raw foot, glaze from `dip` upwards, one brushed line"""
    p = PR[kind]; P, tn = [], []; g = tint if glaze is None else glaze; top = max(range(len(p)), key=lambda i: p[i][1])
    for i, (a, z) in enumerate(p):
        c = np.array(tint if z < dip and i <= top else g, float); c = np.multiply(g if inner is None else inner, .75) if i > top + 1 else c; q = p[i - 1] if i else None
        if q and i <= top:
            for b, before, after in ((dip, tint, g),) + (((at_z, g, line), (at_z + .09, line, g)) if line is not None else ()):
                if q[1] < b < z: k = (b - q[1]) / (z - q[1]); e = q[0] + (a - q[0]) * k; P += [(e, b), (e, b)]; tn += [np.array(before, float), np.array(after, float)]
        P.append((a, z)); tn.append(c)
    lathe(PLAIN, [(a * r, z * h) for a, z in P], o, n=n, sm=70, tint=np.array(tn))


def bowls(o, k=3, r=.07, tint=(.55, .13, .1), rim=None, n=9):
    """a stack: only the top one is hollow"""
    pr = [(.45, 0)] + [q for i in range(k) for q in ((.86, .03 + .024 * i), (1, .055 + .024 * i))] + [(.92, .053 + .024 * (k - 1)), (.001, .02 + .024 * (k - 1))]; lathe(PLAIN, [(a * r, z * r / .07) for a, z in pr], o, n=n, sm=35, tint=tint)


def big_dish(cx, cz, r, y=-.03, art='wave', ground=(1.15, 1.13, 1.08), ink=COBALT):
    """painted dish standing or hung, facing -y"""
    n = 20; t = np.arange(n + 1) / n * 2 * math.pi; rr = [0.001, .55, .8, .81, .86, .87, 1., 1.02]; yy = [0, 0, -.012, -.013, -.022, -.024, -.05, -.02]; tn = [ground, ground, ground, ink, ink, ground, ground, ink]
    P = np.array([[(cx + r * a * math.cos(q), y + b * r / .25, cz + r * a * math.sin(q)) for q in t] for a, b in zip(rr, yy)]); grid(PLAIN, P, flip=True, sm=60, tint=np.repeat(np.array(tn, float)[:, None], n + 1, 1), ao=.5); e = y - .004
    if art == 'wave':
        for k in range(3): x = np.linspace(-.5 + .09 * k, .5 - .09 * k, 13); stroke(np.stack([cx + r * x, cz + r * (-.12 - .13 * k + .06 * np.sin(x * 17 + k * 2))], 1), r * .045, e, PLAIN, ink)
        a = np.linspace(3.6, -1.2, 12); q = np.linspace(.34, .06, 12); stroke(np.stack([cx + r * (-.05 + q * np.cos(a)), cz + r * (.16 + q * np.sin(a))], 1), r * np.linspace(.1, .03, 12), e, PLAIN, ink); disc(cx + r * .32, cz + r * .36, r * .1, e, PLAIN, ink)
    elif art == 'carp': fish_flat(cx, cz, r * 1.05, e, ink)
    else: [disc(cx + r * .33 * math.cos(a), cz + r * .33 * math.sin(a), r * .17, e, PLAIN, ink, 7, r * .17, a) for a in np.arange(5) * 1.2566 + .3]; disc(cx, cz, r * .1, e - .001, PLAIN, GOLD, 8)


def fish_flat(cx, cz, L, y, tint): 
    s = np.linspace(0, 1, 10); a = .5 * np.sin(s * 3.4 - .4); x = cx + L * (s - .5) * .85; z = cz + L * a * .28 - L * .05; w = L * np.array([.02, .16, .24, .26, .23, .17, .1, .05, .13, .24]); stroke(np.stack([x, z], 1), w, y, PLAIN, tint); stroke([(cx - L * .12, cz + L * .08), (cx + .02 * L, cz + L * .3), (cx + .1 * L, cz + L * .33)], [L * .16, L * .08, .002], y + .0005, PLAIN, tint); disc(x[1] + L * .015, z[1] + L * .03, L * .025, y - .002, PLAIN, WHITE, 6)


# ------------------------------------------------------------------------------------------------ bedding, seats, tables
def cushion(o, rz=0, s=.56, mat='fabric_indigo', tint=1.4, h=.09):
    with at(o, rz):
        u = np.array([-1, -.86, 0, .86, 1]); X, Y = np.meshgrid(u, u); f = np.where((np.abs(X) > .9) | (np.abs(Y) > .9), .25, np.where((np.abs(X) > .5) | (np.abs(Y) > .5), .88, .8)); k = s / 2 * (1 - .05 * (np.minimum(np.abs(X), np.abs(Y)) < .1)); P = np.stack([X * k, Y * k, h * f], -1); grid(mat, P, P[..., :2], sm=80, tint=tint); e = np.r_[P[0], P[1:, -1], P[-1, :-1][::-1], P[1:-1, 0][::-1]]; lo = e * A(.94, .94, 0); grid(mat, np.stack([lo, e]), wrap=True, sm=60, tint=np.multiply(tint, .7))


def enza(o, r=.25, tint=(.86, .8, .72)): lathe(ST, [(r, 0), (r * 1.03, .025), (r * .94, .05), (r * .6, .046), (.001, .04)], o, n=18, sm=50, tint=np.array([.6, .9, 1.05, .9, 1.])[:, None] * np.array(tint))


def bed(o, rz=0, mat='fabric_indigo', tint=1.6, w=.92, l=1.86, style='made', pillow=WHITE, seed=0):
    """head towards +y. made: quilt folded back; open: thrown aside; slept: humped quilt"""
    with at(o, rz):
        bx(-w / 2, w / 2, -l / 2, l / 2, 0, .08, PLAIN, (1.05, 1., .9), ch=.025); a, b = (-l / 2 - .03, l * .22); nx, ny = 7, 7; u = np.array([-1, -.93, -.5, 0, .5, .93, 1]); X, Y = np.meshgrid(u, np.linspace(0, 1, ny)); e = 1 - np.abs(X) ** 8; f = np.where(np.abs(X) > .95, 0, 1.) * np.where((Y < .01) | (Y > .99), .35, 1); H = .02 + f * (.12 + .045 * wob(X * 2.4, Y * 5, seed + 2) + (.05 * np.exp(-(X * 1.8) ** 2) if style != 'open' else 0)); sk = .22 * w * Y if style == 'open' else 0; P = np.stack([X * (w / 2 + .05) + sk, a + Y * (b - a), H], -1); grid(mat, P, P[..., :2], sm=80, tint=tint)
        P2 = np.stack([X[:3] * (w / 2 + .045) + (.22 * w if style == 'open' else 0), b - .02 + np.array([0, .07, .15])[:, None] * np.ones(nx), np.where(np.abs(X[:3]) > .95, .03, np.array([.15, .165, .1])[:, None])], -1); grid(PLAIN, P2, sm=80, tint=(1.12, 1.08, .98)); cushion((0, l * .39, .075), 0, .34, PLAIN, np.multiply(pillow, .85), .1); cbox(-w / 2, w / 2, -l / 2, l / 2, -.02, .12)


def bedroll(o, rz=0, n=2, w=.9, d=.55, tints=((.5, .62, .95), (1., .95, .85)), mat='fabric_indigo'):
    """quilts folded away for the day"""
    with at(o, rz):
        for i in range(n): m = mat if i % 2 == 0 else PLAIN; t = tints[i % len(tints)]; z = i * .15; bx(-w / 2 + .02 * i, w / 2 - .015 * i, -d / 2, d / 2 - .01 * i, z, z + .145, m, t, ch=.05); bx(-w / 2 + .02 * i, w / 2 - .015 * i, -d / 2 - .012, -d / 2 + .1, z + .065, z + .08, m, np.multiply(t, .55))
        cushion((.1, 0, n * .15), 8, .32, PLAIN, (.9, .8, .7), .1); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, n * .15)


def table(o, rz=0, w=1.2, d=.75, h=.33, style='slab', mat=WL, tint=OAK, th=.04, col=True):
    """slab (two solid ends), legs, round, cloud (curved ends), trestle (high work table)"""
    with at(o, rz):
        a, b = w / 2, d / 2
        if style == 'round': lathe(mat, [(.001, h - th), (a * .94, h - th), (a, h - th * .5), (a * .98, h), (.001, h)], n=22, sm=25, tint=tint); [beam((q * a * .45, r_ * a * .45, 0), (q * a * .5, r_ * a * .5, h - th), .05, .05, mat, ch=.008, tint=np.multiply(tint, .8), segs=1) for q in (-1, 1) for r_ in (-1, 1)]
        else:
            bx(-a, a, -b, b, h - th, h, mat, tint, ch=.01); t2 = np.multiply(tint, .82)
            if style == 'slab': [bx(q * (a - .12) - .025, q * (a - .12) + .025, -b + .06, b - .06, 0, h - th, mat, t2, ch=.006) for q in (-1, 1)]; bx(-a + .12, a - .12, -.015, .015, h - th - .09, h - th, mat, t2)
            elif style == 'cloud': [extrude(mat, [(q * (a - .02), h - th), (q * (a - .16), h - th), (q * (a - .12), h * .5), (q * (a - .2), 0), (q * (a - .04), 0), (q * (a - .03), h * .45)], -b + .05, b - .05, tint=t2) for q in (-1, 1)]
            elif style == 'trestle':
                for q in (-1, 1): [beam((q * (a - .12), r_ * (b - .02), 0), (q * (a - .12), r_ * (b - .1), h - th), .07, .07, mat, tint=t2, segs=1) for r_ in (-1, 1)]; bx(q * (a - .12) - .025, q * (a - .12) + .025, -b + .06, b - .06, h * .35, h * .35 + .07, mat, t2)
                bx(-a + .12, a - .12, -.03, .03, h * .36, h * .36 + .06, mat, t2)
            else: [bx(q * (a - .06) - .028, q * (a - .06) + .028, r_ * (b - .06) - .028, r_ * (b - .06) + .028, 0, h - th, mat, t2, ch=.006) for q in (-1, 1) for r_ in (-1, 1)]; [bx(-a + .06, a - .06, r_ * (b - .06) - .012, r_ * (b - .06) + .012, h - th - .06, h - th, mat, t2) for r_ in (-1, 1)]
        if col: cbox(-a, a, -b, b, 0, h)
    return o[2] + h


def shelf_frame(x0, x1, d, levels, z1, mat=WL, tint=OAK, back=True, th=.03, z0=0., mids=()):
    """standing shelves in a wall frame: back at y = 0, front at -d"""
    for x in (x0, x1 - .045, *mids): bx(x, x + .045, -d, -.005, z0, z1, mat, np.multiply(tint, .85), ch=.006)
    if back: plane(mat, x0, x1, z0, z1, -.012, seg=9, tint=np.multiply(tint, .42), ao=.8)
    for z in levels: bx(x0 + .02, x1 - .02, -d + .01, -.012, z - th, z, mat, tint, ch=.005 if th > .025 else 0)
    bx(x0 - .03, x1 + .03, -d - .025, -.005, z1 - .035, z1, mat, tint, ch=.008); cbox(x0, x1, -d, 0, z0, z1)


def chest(o, rz=0, w=1., d=.42, h=.6, rows=2, cols=2, tint=(.55, .33, .22), mat=WL, metal=IR, lid=False, knob=GO, col=True):
    """drawer chest, back at y = 0"""
    with at(o, rz):
        a = w / 2; bx(-a, a, -d, 0, 0, h, mat, np.multiply(tint, .75), ch=.012); gz = (h - .05) / rows; gx = (w - .04) / cols
        for j in range(rows):
            for i in range(cols): x0, z0 = -a + .02 + i * gx, .025 + j * gz; bx(x0 + .007, x0 + gx - .007, -d - .012, -d, z0 + .007, z0 + gz - .007, mat, np.multiply(tint, 1. + .12 * ((i + j) % 2)), sides='trbl'); c = x0 + gx / 2; m = z0 + gz * .55; bx(c - .045, c + .045, -d - .02, -d - .012, m - .018, m + .018, metal, 1.); stroke([(c - .035, m), (c - .03, m - .035), (c + .03, m - .035), (c + .035, m)], .01, -d - .026, knob, 1.)
        for q in (-1, 1): [bx(*sorted((q * a + q * .003, q * a - q * .06)), -d - .016, -d + .05, z, z + .07, metal, 1.) for z in (0, h - .07)]
        if lid: bx(-a - .015, a + .015, -d - .02, .0, h, h + .025, mat, tint, ch=.008)
        if col: cbox(-a, a, -d, 0, 0, h)


def crate(o, rz=0, w=.5, d=.36, h=.26, mat=WL, tint=HONEY, fill=None, col=True):
    with at(o, rz):
        a, b = w / 2, d / 2; t2 = np.multiply(tint, .85); [bx(-a, a, y - .012, y + .012, 0, h, mat, tint) for y in (-b, b)]; [bx(x - .012, x + .012, -b, b, 0, h, mat, t2) for x in (-a, a)]; flat(mat, -a, a, -b, b, h * .55 if fill is None else h * .86, seg=9, tint=.3 if fill is None else fill); bx(-a - .01, a + .01, -b - .022, -b - .012, h * .42, h * .58, mat, t2)
        if col: cbox(-a, a, -b, b, 0, h)


def sack(o, r=.2, h=.42, mat=ST, tint=1., rz=0, open_=None, mark=None):
    with at(o, rz):
        p = [(.72, 0), (1, .12), (1.03, .45), (.84, .76)] + ([(.24, .87), (.4, 1), (.001, .95)] if open_ is None else [(.9, .84), (.78, .86), (.001, .84)]); tn = np.ones((len(p), 3)) * np.asarray(tint)
        if open_ is not None: tn[-2:] = open_
        lathe(mat, [(a * r, z * h) for a, z in p], n=10, sm=70, tint=tn)
        if open_ is not None: lathe(PLAIN, [(r * .8, h * .855), (r * .4, h * .93), (.001, h * .97)], n=8, sm=80, tint=open_)
        if mark: disc(0, h * .42, r * .42, -r * 1.05, WD, INK, 10); glyph(mark, 0, h * .42, -r * 1.06, r * .28, .24, WHITE, PLAIN)


def bale(o, rz=0, r=.19, L=.62, tint=1.):
    with at(o, rz), at((0, 0, r), ry=90): t = np.array([-.5, -.47, -.25, -.24, -.2, -.19, .19, .2, .24, .25, .47, .5]) * L; rr = np.array([.55, .95, 1, 1.05, 1.05, 1, 1, 1.05, 1.05, 1, .95, .55]) * r; lathe(ST, np.r_[[(.001, t[0])], np.stack([rr, t], 1), [(.001, t[-1])]], n=9, sm=60, tint=np.array([.5, .8, 1, 1, .45, .45, 1, 1, .45, .45, 1, .8, .6, .5])[:, None] * np.ones(3) * tint)


def pail(o, r=.2, h=.28, tint=HONEY, fill=.8, water=None, n=12, hoop=.55, col=True, handle=False):
    with at(o):
        lathe(WL, [(r * .88, 0), (r, h), (r * .92, h), (r * .88, h * fill)], n=n, sm=30, tint=tint); lathe(PLAIN if water is not None else WL, [(r * .885, h * fill), (.001, h * fill)], n=n, tint=np.multiply(tint, .4) if water is None else water); [lathe(ST, [(r * (.885 + .115 * k) + .007, h * k - .012), (r * (.885 + .115 * k) + .007, h * k + .012)], n=n, tint=np.multiply(hoop, (1, .8, .55))) for k in (.2, .75)]
        if handle: [bx(q * r - .02, q * r + .02, -.018, .018, h * .5, h * 1.5, WL, tint) for q in (-1, 1)]; bx(-r - .02, r + .02, -.014, .014, h * 1.42, h * 1.5, WL, tint)
        if col: cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)


def barrel(o, r=.26, h=.6, tint=HONEY, lid=True, mark=None, hoop=(.5, .4, .28)):
    with at(o):
        lathe(WL, [(r * .88, 0), (r, h * .5), (r * .92, h), (r * .86, h), (r * .86, h - .03), (.001, h - .03)], n=14, sm=35, tint=np.array([.8, 1, 1.05, .9, .7, .85])[:, None] * np.array(tint)); [lathe(ST, [(r * k + .006, z - .016), (r * k + .014, z), (r * k + .006, z + .016)], n=14, tint=hoop) for k, z in ((.92, h * .12), (.985, h * .36), (.965, h * .72), (.93, h * .93))]
        if mark: disc(0, h * .53, r * .42, -r * 1.02, PLAIN, WHITE, 12); glyph(mark, 0, h * .53, -r * 1.03, r * .28, .24)
        cbox(-r * .85, r * .85, -r * .85, r * .85, 0, h)


def logs(o, rz=0, n=(5, 4), r=.055, L=.42, tint=(.8, .66, .5)):
    """stacked firewood, cut ends to -y"""
    with at(o, rz):
        g = rnd('logs', *o)
        for j in range(n[1]):
            for i in range(n[0] - j % 2): q = r * (.8 + .25 * g.random()); x = (i + .5 * (j % 2)) * r * 2 + g.random() * .01; z = r + j * r * 1.75; e = .05 * g.random(); sweep(WD, [(x, L / 2, z), (x, -L / 2 - e, z)], ring(q, 6, g.random()), caps=False, tint=1.2); disc(x, z, q, -L / 2 - e, WL, np.multiply(tint, .8 + .5 * g.random()), 6, ao=1)
        cbox(-r, r * 2 * n[0], -L / 2, L / 2, 0, n[1] * r * 1.75)


def rope(pts, r=.012, mat=ST, tint=(.9, .75, .55), n=5): sweep(mat, pts, ring(r, n), tint=tint, sm=80, caps=False)


# ------------------------------------------------------------------------------------------------ fires and iron
def cauldron(o, r=.24, collar=True, fill=(.75, .5, .28), wood=HONEY):
    """iron pot sunk in a stove, wooden collar, steaming broth"""
    with at(o):
        lathe(IR, [(r * .8, -.08), (r, .0), (r * 1.12, .015), (r * 1.12, .03), (r * .98, .035), (r * .98, .12)], n=16, sm=30, tint=1.3)
        if collar: lathe(WL, [(r * .96, .03), (r * 1.02, .2), (r * .94, .2), (r * .92, .15)], n=16, sm=25, tint=wood)
        lathe(PLAIN, [(r * .95, .14), (.001, .145)], n=16, tint=fill, ao=.3)


def stove(o, rz=0, w=1.5, d=.72, h=.62, mouths=(-.36, .36), tint=(.62, .44, .33), lip=(.42, .3, .24)):
    """plastered clay range with arched fire mouths to -y"""
    with at(o, rz):
        q = lambda z, k, e=0.: np.c_[superr(w / 2 * k - e, d / 2 * k - e, 28), np.full(28, z)]; R = np.array([q(0, 1.03), q(.05, 1.02), q(h - .07, .99), q(h - .02, .97), q(h, .92), q(h + .002, .05)]); grid(PLAIN, R, wrap=True, sm=55, tint=np.array([.55, .8, 1., 1.08, 1.05, .95])[:, None, None] * np.ones((6, 28, 1)) * np.array(tint)); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h)
        for x in mouths:
            y = -d / 2 * 1.02; a = np.linspace(0, math.pi, 7); arc = np.r_[[(.15, .05)], np.stack([.15 * np.cos(a), .2 + .13 * np.sin(a)], 1), [(-.15, .05)]] + A(x, 0); extrude(WD, arc, y - .012, y + .05, tint=.12, ao=0); c = np.c_[arc[:, 0], np.full(len(arc), y - .01), arc[:, 1]]; sweep(PLAIN, c, ring(.026, 5), tint=lip, sm=70)
            grid('glow_paper', np.array([[(x + u, y - .014, z) for u in (-.12, -.04, .05, .12)] for z in (.055, .12, .2)]), sm=0, ao=0, tint=np.array([[.5, 1.2, .9, .4], [.25, .7, .55, .2], [.02, .1, .06, .02]])[..., None] * np.array((1, .32, .08)))
            for k in range(3): bx(x - .09 + .07 * k, x - .04 + .07 * k, y - .22 - .03 * (k % 2), y, .055 + .012 * k, .1 + .012 * k, WD, 1.3)


def superr(a, b, n, p=5.): t = np.arange(n) / n * 2 * math.pi; c, s = np.cos(t), np.sin(t); r = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p); return np.stack([a * r * c, b * r * s], 1)


def embers(o, r=.2, k=10, flat_=True, seed=0):
    g = rnd('emb', *o, seed)
    for i in range(k): a = i * 2.4; q = r * math.sqrt((i + .5) / k) * .85; s = .025 + .02 * g.random(); hot = 1 - q / r * .6; x, y = o[0] + q * math.cos(a), o[1] + q * math.sin(a); z = o[2]; bx(x - s, x + s, y - s * .8, y + s * .8, z - .02, z + .02 + .025 * g.random() * hot, 'glow_paper' if i % 3 else WD, tuple(np.multiply((1.1, .34, .08), hot)) if i % 3 else .3, ao=0)


def brazier(o, r=.22, h=.3, tint=(.13, .2, .42), i=None, fire=False):
    """round porcelain fire bowl with ash and tongs"""
    with at(o):
        lathe(PLAIN, [(r * .72, 0), (r * .8, .03), (r, h * .5), (r * .97, h * .93), (r * 1.03, h), (r * .88, h), (r * .86, h * .86)], n=16, sm=50, tint=np.array([1.2, 1.2, 1, 1, 2.2, 1.6, 1])[:, None] * np.array(tint)); lathe(PLAIN, [(r * .87, h * .85), (r * .3, h * .9), (.001, h * .86)], n=16, sm=70, tint=(.62, .6, .57)); embers((0, 0, h * .9), r * .42, 7); [rod((r * .5 + .02 * q, .02 * q, h * .87), (r * .95 + .02 * q, .1, h * 1.7), .004, IR, n=4, tint=1.) for q in (0, 1)]; cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)
        if fire: anchor('anchor_fire', (0, 0, h * .95))


def pot_on_hook(top, z, r=.2, i=None):
    """iron pot on a bamboo adjuster from the beam"""
    x, y, zt = top; rod((x, y, z + .75), (x, y, zt), .024, WL, n=8, tint=SMOKE); rod((x, y, z + .4), (x, y, z + .8), .008, IR, n=5); fish(( x + .02, y, z + .98), 0, .36, (.2, .14, .1), (.3, .2, .14), WL); t = np.linspace(0, math.pi, 9); sweep(IR, [(x + r * math.cos(a), y, z + .14 + r * 1.25 * math.sin(a)) for a in t], ring(.008, 5), caps=False)
    lathe(IR, [(.001, -.1), (r * .6, -.09), (r, .02), (r * 1.02, .14), (r * 1.08, .15), (r * .95, .155), (r * .93, .1)], (x, y, z), n=16, sm=50, tint=1.2); lathe(PLAIN, [(r * .94, .105), (.001, .11)], (x, y, z), n=12, tint=(.7, .5, .3))


def hammer(p, q, head=.13, r=.03): 
    p, q = A(*p), A(*q); rod(p, q, .013, WL, n=5, tint=HONEY); d = unit(q - p); s = unit(np.cross(d, A(0, -1, 0))); beam(q - s * head / 2, q + s * head / 2, r * 2, r * 2, IR, tint=1.5, segs=1, ch=.008)


def sword(p, rz=0, L=.72, tint=2.4, hot=False, bare=False, koshi=.03, hilt=(.12, .12, .16)):
    """blade lying along +x from p, edge up, slight curve; flat faces to -y"""
    with at(p, rz):
        x = np.linspace(0, L, 8); c = koshi * np.sin(np.pi * np.linspace(0, 1, 8)); top = np.stack([x, 0 * x, c + .015 * (1 - .3 * x / L)], 1); mid = np.stack([x, 0 * x - .005, c + .004], 1); bot = np.stack([x, 0 * x, c - .015 * (1 - .3 * x / L)], 1); top[-1, 2] = bot[-1, 2] = c[-1] + .012; m = 'glow_paper' if hot else IR
        t = np.linspace(.2, 1.2, 8)[:, None] * A(1, .42, .1) if hot else np.ones((8, 1)) * tint; tn = np.stack([t * .8, t, t * 1.25]) * np.ones(3); grid(m, np.array([bot, mid, top]), sm=20, tint=tn, ao=0 if hot else .5); back = np.array([bot, mid * A(1, -1, 1), top]); grid(m, back, sm=20, tint=tn, ao=0 if hot else .5, flip=True)
        if not bare: lathe_x(-.012, .038, GO, 1.); bx(-.27, -.014, -.014, .014, -.016, .016, PLAIN, hilt, ch=.005); [stroke([(-.25 + .04 * k, -.012), (-.23 + .04 * k, .012)], .008, -.0155, PLAIN, GOLD) for k in range(6)]
        elif bare == 'tang': bx(-.17, 0, -.003, .003, -.012, .01, IR, .7)


def lathe_x(x, r, mat, tint):
    with at((x, 0, 0), ry=90): lathe(mat, [(.001, -.003), (r, -.003), (r, .003), (.001, .003)], n=12, sm=20, tint=tint)


# ------------------------------------------------------------------------------------------------ fish, food
def fish(o, rz=0, L=.3, back=(.3, .38, .42), belly=(1.1, 1.08, 1.02), mat=PLAIN, thick=.14, high=.3, rx=0, ry=0, eye=True):
    """on its side in the xz plane, head to -x"""
    with at(o, rz, rx, ry):
        s = np.array([0, .06, .2, .42, .64, .82, .9]); w = np.array([.06, .5, .92, 1, .72, .32, .2]); a = np.arange(6) / 6 * 2 * math.pi + math.pi / 6; P = np.array([[((q - .5) * L, L * thick / 2 * k * math.cos(t), L * high / 2 * k * math.sin(t) * (1 if math.sin(t) > 0 else .9)) for t in a] for q, k in zip(s, w)]); tn = np.where(np.sin(a)[None, :, None] > .2, np.array(back, float), np.array(belly, float)) * np.ones((7, 1, 1)); grid(mat, P, wrap=True, sm=80, tint=tn, flip=True)
        t = [(.38 * L, .0, .0), (.5 * L, 0, .15 * L), (.46 * L, 0, 0), (.5 * L, 0, -.14 * L)]; add(mat, np.array(t), [(0, 3, 2), (0, 2, 1), (2, 3, 0), (1, 2, 0)], sm=0, tint=np.multiply(back, .8), ao=0); f = [(-.12 * L, 0, high * .48 * L), (.12 * L, 0, high * .42 * L), (.1 * L, 0, high * .72 * L)]; add(mat, np.array(f), [(0, 1, 2), (2, 1, 0)], sm=0, tint=np.multiply(back, .7), ao=0)
        if eye:
            for q in (-1, 1): c = (-.4 * L, q * L * thick * .4, L * high * .1); r = L * .022; add(mat, np.array([c, *[(c[0] + r * math.cos(b), c[1] + q * .003, c[2] + r * math.sin(b)) for b in np.arange(5) * 1.2566]]), [(0, i + 1, (i + 1) % 5 + 1)[::1 if q < 0 else -1] for i in range(5)], sm=0, tint=INK, ao=0)


def daikon(o, rz=0, L=.32): 
    with at(o, rz), at((0, 0, .035), ry=90): lathe(PLAIN, [(.001, -L / 2), (.018, -L * .3), (.034, L * .1), (.032, L * .4), (.012, L * .5), (.001, L * .5)], n=8, sm=80, tint=(1.12, 1.1, 1.)); [beam((0, 0, L * .48), (.03 * (k - 1), .02 * (k % 2), L * .85), .03, .005, PLAIN, ch=0, segs=1, tint=(.3, .5, .2)) for k in range(3)]


def bundle(p, L=.45, r=.09, tint=(.5, .62, .35), n=7, seed=0, mat='tatami', flowers=None):
    """bunch of plants hanging head down from p"""
    g = rnd('bun', *p, seed); x, y, z = p; rod((x, y, z - .1), (x, y, z), .004, ST, n=3, caps=False, tint=.7)
    for i in range(n):
        a = i * 6.283 / n + g.random(); q = r * (.5 + .6 * g.random()); e = L * (.75 + .3 * g.random()); c = A(x + q * math.cos(a), y + q * math.sin(a), z - .1 - e); t = np.multiply(tint, .75 + .5 * g.random()); d = A(-math.sin(a), math.cos(a), 0) * (.028 + .02 * g.random()); m = A(x + q * .55 * math.cos(a), y + q * .55 * math.sin(a), z - .1 - e * .5); V = np.array([(x, y, z - .08), m - d, m + d, c]); add(mat, V, [(0, 1, 2), (1, 3, 2), (2, 1, 0), (2, 3, 1)], sm=0, tint=t, ao=.6)
        if flowers is not None: lathe(PLAIN, [(.001, 0), (.016, .012), (.001, .028)], c - A(0, 0, .01), n=5, sm=80, tint=flowers)
    lathe(ST, [(.02, z - .13), (.026, z - .115), (.02, z - .1)], (x, y, 0), n=6, tint=.8)


# ------------------------------------------------------------------------------------------------ cloth
def silk(P, tint, mat=PLAIN, both=False, sm=80, ao=1.):
    """a sheet given as a grid of points; tint may be a function (u, v) -> rgb"""
    P = np.asarray(P, float); r, c = P.shape[:2]; u, v = np.meshgrid(np.linspace(0, 1, c), np.linspace(0, 1, r)); tn = tint(u, v) if callable(tint) else np.ones((r, c, 3)) * np.asarray(tint, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, c // 2], axis=0), axis=1))]; W = np.linalg.norm(P[0, -1] - P[0, 0]); uv = np.stack([u * W, np.repeat(L[:, None], c, 1)], -1); grid(mat, P, uv, sm=sm, tint=tn, ao=ao)
    if both: grid(mat, P + 0, uv, sm=sm, tint=tn * .75, flip=True)


def mixc(a, b, k): k = np.asarray(k)[..., None]; return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


def crane(cx, cz, s, y, flip=1, tint=WHITE, rot=0.):
    """white crane in flight, flat, facing -y"""
    c, n = math.cos(rot), math.sin(rot); T = lambda q: np.array([(cx + s * (flip * (x * c - z * n)), cz + s * (x * n + z * c)) for x, z in q]); st = lambda q, w, t=tint: stroke(T(q)[::1], np.multiply(w, s), y, PLAIN, t)
    st([(-.35, .02), (-.05, .06), (.25, .02), (.42, -.02)], [.03, .2, .16, .04]); st([(-.3, .03), (-.55, .1), (-.75, .0), (-.92, -.02)], [.1, .06, .06, .02]); st([(-.72, .02), (-.8, .02)], [.07, .07], (1.2, .12, .08)); st([(-.02, .08), (.1, .4), (.38, .72)], [.3, .3, .02]); st([(.05, .0), (.28, -.25), (.62, -.4)], [.26, .22, .02]); st([(.28, .62), (.4, .74)], [.12, .02], INK); st([(.5, -.33), (.64, -.41)], [.1, .02], INK); st([(.4, -.02), (.78, .04)], [.03, .015], INK)


def blossom(cx, cz, r, y, tint=(1.2, .55, .62), core=GOLD): [disc(cx + r * .55 * math.cos(a), cz + r * .55 * math.sin(a), r * .46, y, PLAIN, np.multiply(tint, .9 + .15 * (k % 2)), 6, a0=a) for k, a in enumerate(np.arange(5) * 1.2566 + 1.57)]; disc(cx, cz, r * .2, y - .001, PLAIN, core, 6)


def robe_flat(top=(1.15, 1.1, 1.), low=(.75, .1, .09), hem=GOLD, obi=None, sleeve=.8, L=1.5, motif='crane', bar=True, wood=(.12, .05, .04), W=1.42, y=-.06):
    """kimono spread on a lacquered stand, seen from behind; top edge at z = 0"""
    b = .36; fold = lambda x, v, k: y - .012 * np.sin(x * 26 + k) * (.3 + v) - .02 * v
    def part(x0, x1, z1, z0, k, nx, nz, fl=0.):
        u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); X = x0 + (x1 - x0) * u; X = X * (1 + fl * (1 - v)); ZZ = z0 + (z1 - z0) * v; silk(np.stack([X, fold(X, 1 - v, k), ZZ], -1), lambda u_, v_: mixc(top, top if low is None else low, smooth(.75 * L, L * 1.0, -ZZ + .06 * wob(X * 3, ZZ, 3)) if low is not None else 0 * u), ao=.25)
    part(-b, b, 0, -L, 0, 10, 8, .1)
    for q in (-1, 1): a, c = sorted((q * b, q * W / 2)); part(a, c, -.01, -sleeve, 1 + q, 6, 6)
    for q in (-1, 1): stroke([(q * b, -.02), (q * b * 1.0, -sleeve)], .006, y - .02, PLAIN, np.multiply(top, .45))
    stroke([(-.1, .012), (-.075, -.05), (.0, -.075), (.075, -.05), (.1, .012)], .05, y - .03, PLAIN, np.multiply(low if low is not None else top, .9)); stroke([(-b * 1.08, -L + .02), (0, -L + .015), (b * 1.08, -L + .02)], .05, y - .045, PLAIN, hem)
    if motif == 'crane': crane(-.02, -.62, .3, y - .05, 1); crane(.5, -.42, .19, y - .035, -1, rot=.2); crane(-.52, -.5, .17, y - .035, 1, rot=.3); crane(.12, -1.12, .22, y - .055, -1, rot=-.1)
    elif motif == 'flower': [blossom(x, z, r, y - .05 - .001 * i) for i, (x, z, r) in enumerate(((-.2, -1.18, .1), (.08, -1.3, .13), (.27, -1.05, .08), (-.12, -.88, .06), (.52, -.66, .08), (-.55, -.6, .09), (.18, -.35, .05), (-.02, -1.02, .05)))]
    elif motif == 'stripe': [stroke([(x, -.08), (x * 1.06, -L + .06)], .014, y - .034, PLAIN, np.multiply(top, 2.2)) for x in np.linspace(-.3, .3, 7)]
    if obi is not None: bx(-b - .02, b + .02, y - .05, y - .02, -.62, -.4, PLAIN, obi, ch=.01)
    if bar: rod((-W / 2 - .12, y + .03, .0), (W / 2 + .12, y + .03, 0), .018, WL, n=6, tint=wood)


def dressed(o, rz=0, tint=(.3, .25, .55), under=(1.2, 1.15, 1.05), obi=(1.1, .75, .2), hem=(.85, .5, .65), motif=True):
    """a kimono on a turned wooden stand, belted, sleeves hanging: it holds itself like a person"""
    with at(o, rz):
        n = 16; a = np.arange(n) / n * 2 * math.pi; rows = [(.05, .3, .25, 0), (.3, .26, .21, 0), (.7, .2, .16, 0), (.95, .165, .13, 0), (1.15, .19, .14, 0), (1.32, .22, .13, 0), (1.42, .15, .1, 0), (1.47, .07, .065, .01)]; R = np.array([[(rx * math.cos(t) * (1 + (.03 * math.sin(7 * t) if z < .8 else 0)), ry * math.sin(t) * (1 + (.04 * math.sin(6 * t) if z < .8 else 0)) + dy, z) for t in a] for z, rx, ry, dy in rows]); tn = np.array([hem, tint, tint, tint, tint, tint, tint, np.multiply(tint, .9)], float)[:, None] * np.ones((1, n, 1)); grid(PLAIN, R, wrap=True, sm=75, tint=tn)
        for q in (-1, 1):
            stroke([(q * .085, 1.47), (q * .04, 1.3), (-q * .05, 1.1)], [.05, .06, .05], -.15 - .004 * (q > 0), PLAIN, under)
            sl = [(q * .17, 1.37), (q * .5, 1.24), (q * .52, .62), (q * .3, .6), (q * .27, 1.08)]; extrude(PLAIN, sl, -.05, .05, sm=20, tint=np.multiply(tint, 1.05)); stroke([(q * .515, .64), (q * .3, .62)], .045, -.054, PLAIN, hem)
        O = np.array([[(1.12 * (.172 + k) * math.cos(t), 1.15 * (.135 + k) * math.sin(t), z) for t in a] for z, k in ((.9, 0), (.905, .012), (1.13, .015), (1.14, 0))]); grid(PLAIN, O, wrap=True, sm=30, tint=obi); lathe(PLAIN, [(.21, 1.0), (.212, 1.02), (.21, 1.04)], (0, -.018, 0), n=14, tint=(1., .16, .12)) ; [bx(q * .11 - .09, q * .11 + .09, .15, .24, .92, 1.16, PLAIN, np.multiply(obi, .9), ch=.03) for q in (-1, 1)]
        rod((0, 0, 1.45), (0, 0, 1.56), .02, WL, n=6, tint=NUT); lathe(WL, [(.001, 1.55), (.035, 1.57), (.04, 1.6), (.001, 1.64)], n=8, tint=NUT); lathe(WL, [(.25, 0), (.25, .03), (.03, .06)], n=12, sm=20, tint=NUT)
        if motif: [blossom(x, z, r, -.24 - .02 * (z < .3)) for x, z, r in ((-.08, .32, .06), (.05, .2, .075), (.13, .42, .045))]
        cbox(-.25, .25, -.22, .22, 0, 1.5)


def bolt(p, d, r=.045, tint=(.6, .2, .3), core=(1.05, .95, .8), n=7, band=None):
    """roll of silk from p along d (vector)"""
    p, d = A(*p), A(*d); rod(p, p + d, r, PLAIN, n=n, tint=tint); u = unit(d); rod(p - u * .012, p + d + u * .012, r * .35, WL, n=4, tint=core)
    if band is not None: rod(p + d * .42, p + d * .58, r * 1.04, PLAIN, n=n, tint=band, caps=False)


# ------------------------------------------------------------------------------------------------ masks and dolls
MASK = {   # face colour, width, chin, nose (length, width, z), brow, options
    'oni': dict(c=(.75, .09, .06), w=1.12, chin=.72, nose=(.2, .3, -.02), brow=.2, eye=GOLD, mouth='fang', horns=1, brows=INK),
    'blue': dict(c=(.1, .2, .42), w=1.1, chin=.75, nose=(.22, .28, 0), brow=.22, eye=GOLD, mouth='fang', horns=2, brows=GOLD),
    'okame': dict(c=(1.15, 1.08, .98), w=1.12, chin=.9, nose=(.05, .16, .02), brow=.02, eye=None, mouth='tiny', hair=1, blush=1),
    'hyottoko': dict(c=(.98, .7, .5), w=1., chin=.8, nose=(.1, .2, .05), brow=.05, eye=WHITE, mouth='kiss', scarf=1, brows=INK),
    'fox': dict(c=(1.18, 1.14, 1.06), w=.95, chin=.4, nose=(.42, .3, -.3), brow=.05, eye=GOLD, mouth='fox', ears=1, marks=(.85, .08, .06)),
    'black': dict(c=(.09, .08, .1), w=.95, chin=.4, nose=(.42, .3, -.3), brow=.05, eye=GOLD, mouth='fox', ears=1, marks=GOLD),
    'tengu': dict(c=(.8, .13, .08), w=1.02, chin=.7, nose=(.95, .12, .05), brow=.16, eye=GOLD, mouth='grim', brows=WHITE, beard=1),
    'noh': dict(c=(1.12, 1.02, .86), w=.9, chin=.68, nose=(.12, .13, 0), brow=.03, eye=None, mouth='smile', hair=1, smudge=1),
    'okina': dict(c=(.85, .62, .42), w=.96, chin=.7, nose=(.14, .2, 0), brow=.08, eye=None, mouth='smile', beard=1, puff=1, wrinkle=1),
    'monkey': dict(c=(.72, .4, .26), w=1.05, chin=.75, nose=(.08, .3, -.1), brow=.18, eye=GOLD, mouth='grim', fur=1),
    'raw': dict(c=(.95, .74, .52), w=1.02, chin=.74, nose=(.16, .22, 0), brow=.14, eye=None, mouth='grim')}


def mask(o, kind='oni', s=.13, rz=0, rx=0, ry=0, hi=True):
    """carved mask, half height s, hanging with its back on y = 0, facing -y"""
    M = MASK[kind]; nx, nz = (11, 11) if hi else (7, 8); (nl, nw, nzp) = M['nose']; mat = WL if kind == 'raw' else PLAIN
    wid = lambda v: M['w'] * .8 * np.where(v > .0, np.sqrt(np.clip(1.02 - (np.maximum(v, 0) * .96) ** 2.6, 0, 1)), 1 - (1 - M['chin'] * .55) * (-v).clip(0) ** 2.2) * np.where(v < -.8, np.sqrt(np.clip(1.04 - ((-v - .8) / .2) ** 2, .02, 1)), 1)
    def dep(u, v): q = np.clip(1 - np.abs(u) ** 2.4, 0, 1); d = .42 * q ** .55 * (1 - .25 * np.abs(v) ** 2); d = d + nl * np.exp(-(u / nw) ** 2 - ((v - nzp) / (.17 if nl < .5 else .13)) ** 2) * (1 if nl < .9 else .35); d = d + M['brow'] * np.exp(-((v - .36) / .12) ** 2) * (1 - .6 * u * u) * q ** .4 - .07 * np.exp(-((np.abs(u) - .42) / .2) ** 2 - ((v - .2) / .1) ** 2); return d + .06 * np.exp(-((np.abs(u) - .5) / .22) ** 2 - ((v + .15) / .2) ** 2)
    f = lambda u, v, e=0.: A(u * wid(np.float64(v)) * s, -(dep(np.float64(u), np.float64(v)) + e) * s, v * s)
    with at(o, rz, rx, ry):
        g = np.sin(np.linspace(-1, 1, nx) * math.pi / 2) * .999; vv = np.linspace(-1, 1, nz); U, V = np.meshgrid(g, vv); P = np.stack([U * wid(V) * s, -dep(U, V) * s, V * s], -1); c = np.array(M['c'], float); tn = np.ones((nz, nx, 1)) * c; tn = tn * (.72 + .28 * np.clip(1 - np.abs(U) ** 6, 0, 1)[..., None])
        if M.get('blush'): tn = tn * (1 - .32 * np.exp(-((np.abs(U) - .55) / .22) ** 2 - ((V + .2) / .2) ** 2)[..., None] * A(0, 1, .9))
        grid(mat, P, sm=80, tint=tn, ao=.7); t = np.linspace(-1, 1, nz)
        def dr(q, w, tint, e=.02, m=PLAIN):
            q = np.asarray(q, float); d = unit(np.gradient(q, axis=0)); r = np.stack([d[:, 1], -d[:, 0]], 1) * (np.ones(len(q)) * np.asarray(w)).reshape(-1, 1) / 2; grid(m, np.array([[f(*(a - b), e), f(*(a + b), e)] for a, b in zip(q, r)]), sm=80, tint=tint, ao=0)
        for k in (-1, 1):
            if M['eye'] is not None: dr([(k * .2, .17), (k * .38, .2), (k * .58, .27)][::k], [.06, .2, .04], M['eye'], .02); dr([(k * .33, .19), (k * .42, .21)][::k], [.12, .13], INK, .03)
            else: dr([(k * .2, .19), (k * .38, .235 if M['mouth'] == 'smile' and kind != 'noh' else .17), (k * .58, .19)][::k], [.03, .07, .03], INK)
            if M.get('brows') is not None: dr([(k * .14, .38), (k * .4, .56), (k * .72, .6)][::k], [.14, .2, .04], M['brows'], .03)
            if M.get('smudge'): dr([(k * .3, .7), (k * .5, .7)][::k], [.12, .1], (.12, .1, .1))
            if M.get('puff'): [lathe(PLAIN, [(.001, -.1 * s), (.11 * s, 0), (.001, .1 * s)], f(k * (.34 + .16 * j), .5, .05), n=6, sm=80, tint=WHITE) for j in (0, 1)]
            if M.get('marks') is not None: dr([(k * .75, -.1), (k * .5, -.16)][::k], [.03, .05], M['marks']); dr([(k * .78, .02), (k * .5, -.04)][::k], [.03, .05], M['marks']); dr([(k * .18, .22), (k * .4, .33), (k * .62, .4)][::k], [.02, .06, .02], M['marks'], .035); dr([(k * .12, .62), (k * .16, .82)][::k], [.06, .02], M['marks'])
            if M.get('wrinkle') and hi: dr([(k * .55, .02), (k * .72, .1)][::k], .025, np.multiply(c, .45)); dr([(k * .2, .68), (k * .5, .72)][::k], .025, np.multiply(c, .45))
            if M.get('ears'): a = f(k * .62, .72); b = f(k * .12, .9); tip = A(k * .55 * s, -.12 * s, 1.55 * s); V_ = np.array([a, b, tip, (a + b) / 2 + A(0, .16 * s, 0)]); F = np.array([(0, 1, 2), (1, 3, 2), (3, 0, 2)]); F = F if k > 0 else F[:, ::-1]; add(PLAIN, V_, F, sm=10, tint=c); w_ = np.array([a * .65 + b * .35 * 1 + (tip - a) * .12, a * .3 + b * .7 + (tip - b) * .12, tip * .8 + (a + b) * .1]) - A(0, .012 * s, 0); add(PLAIN, w_, [(0, 1, 2)] if k > 0 else [(2, 1, 0)], sm=0, tint=M['marks'], ao=0)
            if M.get('horns'): h = np.linspace(0, 1, 5); q = np.stack([k * s * (.42 + .28 * np.sin(h * 1.6)), -s * (.3 + .12 * h), s * (.72 + .75 * h)], 1); sweep(PLAIN, q, ring(1, 6), scale=s * np.array([.16, .14, .1, .055, .006]), sm=80, caps=False, tint=GOLD if M['horns'] == 1 else (1.1, 1., .8))
            if M.get('hair'): dr([(k * .02, .93), (k * .5, .82), (k * .95, .3), (k * .97, -.1)][::k], [.16, .24, .16, .05], INK, .03)
        m = M['mouth']
        if m == 'fang': dr([(-.5, -.42), (-.3, -.5), (0, -.47), (.3, -.5), (.5, -.42)], [.1, .26, .3, .26, .1], (.22, .02, .02)); dr([(-.4, -.4), (0, -.38), (.4, -.4)], .08, WHITE, .035); [dr([(k * .36, z0), (k * .37, z1)][::1 if z1 > z0 else -1], [.1, .015] if z1 > z0 else [.015, .1], GOLD if M['horns'] == 1 else WHITE, .06) for k in (-1, 1) for z0, z1 in ((-.66, -.36),)]
        elif m == 'tiny': dr([(-.12, -.45), (0, -.47), (.12, -.45)], [.05, .14, .05], (.85, .07, .07))
        elif m == 'smile': dr([(-.36, -.4), (-.15, -.5), (.15, -.5), (.36, -.4)], [.04, .13, .13, .04], (.6, .08, .06)); dr([(-.2, -.465), (.2, -.465)], .035, WHITE, .03)
        elif m == 'grim': dr([(-.42, -.5), (0, -.42), (.42, -.5)], [.05, .1, .05], (.25, .04, .03)); dr([(-.25, -.46), (.25, -.46)], .03, WHITE, .03)
        elif m == 'fox': dr([(-.42, -.34), (-.12, -.55), (0, -.5), (.12, -.55), (.42, -.34)], [.02, .05, .05, .05, .02], M['marks']); dr([(-.07, -.16), (.07, -.16)], [.08, .08], INK, .03)
        elif m == 'kiss': sweep(PLAIN, [f(.1, -.42), f(.25, -.45) - A(0, .22 * s, 0), f(.32, -.44) - A(0, .3 * s, 0)], ring(.14 * s, 7), scale=[1.2, .9, 1.], tint=np.multiply(c, .92), sm=60)
        if nl > .9: q = f(0, nzp); sweep(PLAIN, [q + A(0, .08 * s, 0), q - A(0, .5 * s, -.02 * s), q - A(0, 1.05 * s, -.1 * s)], ring(1, 8), scale=s * np.array([.17, .125, .1]), tint=c, sm=70)
        if M.get('beard'): [beam(f(x, -.86) - A(0, .02 * s, 0), A(x * .5 * s, -(.36 - .1 * abs(x)) * s, (-1.7 + .5 * abs(x)) * s), .15 * s, .02 * s, PLAIN, up=(0, -1, 0), ch=0, segs=1, tint=np.multiply(WHITE, .85 + .1 * (i % 2))) for i, x in enumerate((-.42, -.2, 0, .2, .42))]
        if M.get('scarf'): dr([(-.97, .5), (-.5, .72), (0, .78), (.5, .72), (.97, .5)], .3, (1.15, 1.12, 1.05), .05); [dr([(x, .62), (x + .02, .8)], .07, COBALT, .06) for x in (-.6, -.25, .12, .5)]; lathe(PLAIN, [(.001, -.12 * s), (.13 * s, 0), (.001, .13 * s)], f(.92, .55, .1), n=6, sm=80, tint=(1.15, 1.12, 1.05))
        if M.get('fur'): [dr([(k * .3, .92), (k * .85, .45), (k * .98, 0), (k * .8, -.5)][::k], [.2, .26, .22, .08], (.35, .22, .14), .05) for k in (-1, 1)]


def doll(o, rz=0, s=.3, robe=(.7, .1, .12), trim=GOLD, hair=INK, crown=False, sleeves=True, kind='seat'):
    """court doll: wide robe, white face. s = height"""
    with at(o, rz):
        p = [(.52, 0), (.5, .06), (.36, .3), (.24, .5), (.17, .62), (.08, .67)]; n = 8; lathe(PLAIN, [(a * s, z * s) for a, z in p], n=n, sm=45, tint=np.array([trim, robe, robe, np.multiply(robe, 1.2), robe, WHITE], float))
        if sleeves:
            for k in (-1, 1): extrude(PLAIN, [(k * .14 * s, .58 * s), (k * .5 * s, .34 * s), (k * .46 * s, .12 * s), (k * .16 * s, .3 * s)], -.3 * s, -.16 * s, sm=0, tint=np.multiply(robe, 1.15)); stroke([(k * .5 * s, .34 * s), (k * .46 * s, .12 * s)], .03 * s, -.305 * s, PLAIN, trim)
            stroke([(-.05 * s, .64 * s), (0, .5 * s)], .04 * s, -.235 * s, PLAIN, WHITE); stroke([(.05 * s, .64 * s), (0, .5 * s)], .04 * s, -.236 * s, PLAIN, trim)
        t = np.linspace(-1.3, 1.45, 6); lathe(PLAIN, np.stack([.115 * s * np.cos(t), .8 * s + .135 * s * np.sin(t)], 1), n=8, sm=80, tint=(1.2, 1.1, 1.)); q = np.linspace(-.5, 1.5, 5)
        with at((0, .025 * s, 0)): lathe(PLAIN, np.stack([.135 * s * np.cos(q), .82 * s + .15 * s * np.sin(q)], 1)[1:], n=8, sm=80, tint=hair); bx(-.09 * s, .09 * s, .04 * s, .12 * s, .5 * s, .85 * s, PLAIN, hair)
        for k in (-1, 1): stroke([(k * .03 * s, .8 * s), (k * .07 * s, .805 * s)][::k], .012 * s, -.118 * s, PLAIN, INK)
        stroke([(-.012 * s, .735 * s), (.012 * s, .735 * s)], .014 * s, -.112 * s, PLAIN, (.9, .1, .08))
        if crown: lathe(GO, [(.1 * s, .93 * s), (.13 * s, 1.02 * s), (.04 * s, .98 * s)], n=6, sm=10); lathe(GO, [(.02 * s, .97 * s), (.012 * s, 1.12 * s), (.001, 1.14 * s)], n=5)


# ------------------------------------------------------------------------------------------------ outside
def sign(x, y, z, w, h, name=None, tint=NUT, ink=GOLD, inkmat=PLAIN, roof=True, frame_=(.7, .1, .07), snow=True, vertical=False, names=None, th=.06, k=.36):
    """carved shop board, front at y, bottom at z; small snow-covered roof"""
    a = w / 2; bx(x - a, x + a, y, y + th, z, z + h, WL, tint, ch=0 if S.lod else .012); t = .045; [bx(*q, y - .02, y + th, *r, WL, frame_) for q, r in (((x - a - t, x - a), (z - t, z + h + t)), ((x + a, x + a + t), (z - t, z + h + t)), ((x - a, x + a), (z - t, z)), ((x - a, x + a), (z + h, z + h + t)))]
    names = names or ([name] if name else []); m = len(names)
    for i, q in enumerate(names):
        cx, cz = (x, z + h * (1 - (i + .5) / m)) if vertical else (x - a + w * (i + .5) / m, z + h / 2); S.lod or glyph(q, cx, cz, y - .004, min(w if vertical else w / m, h / m if vertical else h) * k, .19, ink, inkmat)
    if roof:
        for q in (0, 1): beam((x - a - .16, y - .13 + .3 * q, z + h + .1), (x + a + .16, y - .13 + .3 * q, z + h + .1), .2, .03, WD, tint=1.1, segs=1)
        if snow: loaf([(x - a - .16, y + .02, z + h + .1), (x + a + .16, y + .02, z + h + .1)], .36, .11, seed=x + w, over=.01, step=.5)


def crest(kind, x, z, y, r, tint=WHITE):
    """white mark on a curtain panel"""
    if S.lod: return
    a = np.linspace(0, 2 * math.pi, 17); 
    if kind != 'none': stroke(np.stack([x + r * np.cos(-a), z + r * np.sin(-a)], 1), r * .13, y, PLAIN, tint)
    if kind == 'jar': stroke([(x, z - r * .5), (x, z - r * .2), (x, z + r * .15), (x, z + r * .3), (x, z + r * .5)], np.array([.5, .9, .8, .3, .5]) * r, y, PLAIN, tint)
    elif kind == 'fish': fish_flat(x, z + r * .02, r * 1.5, y, tint)
    elif kind == 'leaf': [stroke([(x, z - r * .5), (x + q * r * .4, z + r * .05), (x + q * r * .3, z + r * .6)], np.array([.05, .34, .02]) * r, y, PLAIN, tint) for q in (-1, 0, 1)]
    elif kind == 'flower': [disc(x + r * .4 * math.cos(b), z + r * .4 * math.sin(b), r * .3, y, PLAIN, tint, 7) for b in np.arange(5) * 1.2566 + 1.57]
    elif kind == 'waves': [stroke(np.stack([x + r * np.linspace(-.6, .6, 9), z + r * (.3 - .3 * k + .08 * np.sin(np.linspace(0, 12.5, 9)))], 1), r * .1, y, PLAIN, tint) for k in range(3)]
    elif kind == 'hammer': stroke([(x - r * .5, z + r * .3), (x + r * .4, z + r * .3)], r * .34, y, PLAIN, tint); stroke([(x, z + r * .2), (x, z - r * .65)], r * .16, y, PLAIN, tint)
    elif kind in GLYPH: glyph(kind, x, z, y - .0, r * .6, .22, tint, PLAIN)


def curtain(x0, x1, z0, z1, y, n=3, mat='fabric_indigo', tint=1.3, mark='jar', ink=WHITE, every=1, band=None, big=.3, under=None):
    """noren with its own colour, crest and hem; two-sided"""
    rod((x0 - .12, y, z1), (x1 + .12, y, z1), .018, WL, n=6, tint=HONEY); w = (x1 - x0) / n
    for i in range(n):
        nx, nz = (2, 1) if S.lod else (8, 4); u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); a = x0 + i * w; yy = y - .022 - .022 * (1 - v) * np.sin(u * 9.4 + i * 2.1) - .02 * (1 - v) * math.sin(i * 1.7 + 1); P = np.stack([a + .01 + u * (w - .02), yy, z0 + v * (z1 - z0) + .01 * np.sin(u * 5 + i) * (1 - v)], -1); k = (.82 + .18 * v)[..., None]; tn = np.asarray(tint, float) * k * np.ones(3)
        grid(mat, P, P[..., [0, 2]], tint=tn, sm=80); grid(mat, P + A(0, .006, 0), P[..., [0, 2]], tint=tn * .75, sm=80, flip=True)
        if band is not None and not S.lod: Q = P[:2].copy(); Q[1, :, 2] = Q[0, :, 2] + .06; Q[..., 1] -= .006; Q[1, :, 1] = Q[0, :, 1]; grid(PLAIN, Q, tint=band, sm=80)
        if i % every == 0: crest(mark, a + w / 2, z0 + (z1 - z0) * .5, float(P[..., 1].min()) - .008, min(w, z1 - z0) * big, ink)
