"""Joinery and structure of the shells: framed walls with nail covers, doorways with worn grooved sills, ceilings, upper floors with a stair well, coved ceilings, stairs, railings. Used by arch_houses_town and arch_houses_country."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_props import *

EARTH = (.6, .52, .44); CEIL = (1.25, 1.12, 1.); PL = (.98, .96, .92); PLIN = (1., .93, .82)


def cover(x, y, z, r=.032):
    """kugikakushi: small dark bronze flower over the head of a nail, on a face at y looking to -y"""
    if S.lod or S.mid: return
    with at((x, y, z), rx=90): lathe('tile_roof', [(r, -.004), (r * .96, .008), (r * .7, .014), (r * .42, .011), (r * .3, .021), (.001, .024)], n=6, sm=35, tint=(1.05, .86, .62))


def frame(x0, x1, z0, z1, y, posts=(), rails=(), w=.13, out=.035, th=.16, both=True, tint=1., nails=True):
    """dark timbers of a wall seen on both faces, bronze nail covers where they cross"""
    ya, yb = y - out, y + th + (out * .7 if both else 0); px = [min(max(x, x0 + w / 2), x1 - w / 2) for x in posts]
    for x in px: box(x - w / 2, x + w / 2, ya, yb, z0, z1, tint=tint)
    for z in rails: h = w * .8; box(x0, x1, ya + .008, yb - .008, z - h / 2, z + h / 2, tint=tint)
    if nails: [cover(x, ya, z) for x in px for z in rails if z1 - z > .05]


def ceiling(x0, x1, y0, y1, z, n=5, h=.17, along='y', hole=None, w=.12, tint=CEIL):
    """boards on joists; hole (x0,x1,y0,y1) = stair well"""
    if S.lod: return
    for a, b, c, d in rects(x0, x1, y0, y1, hole): flat('wood_dark', a, b, c, d, z, down=True, tint=tint, rot=along != 'y'); cbox(a, b, c, d, z - .02, z + .1)
    for i in range(n):
        if along == 'y':
            m = x0 + (x1 - x0) * (i + .5) / n
            for c, d in ((y0, y1),) if not hole or not hole[0] - w / 2 < m < hole[1] + w / 2 else ((y0, hole[2]), (hole[3], y1)): d - c > .1 and box(m - w / 2, m + w / 2, c, d, z - h, z, tint=1.15, sides='rbl')
        else: m = y0 + (y1 - y0) * (i + .5) / n; box(x0, x1, m - w / 2, m + w / 2, z - h, z, tint=1.15, sides='rbl')


def rects(x0, x1, y0, y1, hole=None):
    if not hole: return [(x0, x1, y0, y1)]
    a, b, c, d = max(hole[0], x0), min(hole[1], x1), max(hole[2], y0), min(hole[3], y1); return [r for r in ((x0, a, y0, y1), (b, x1, y0, y1), (a, b, y0, c), (a, b, d, y1)) if r[1] - r[0] > .02 and r[3] - r[2] > .02]


def upper_floor(x0, x1, y0, y1, zc, z, hole=None, tint=(1.12, 1.03, .9), along='x'):
    """boards of an upper storey at z over a ceiling at zc, with the lined well of a stair"""
    if S.lod: return
    for a, b, c, d in rects(x0, x1, y0, y1, hole): boards(a, b, c, d, z, along, tint=tint); cbox(a, b, c, d, zc, z)
    if hole:
        a, b, c, d = hole; t = .05
        for q in ((a, b, c - t, c), (a, b, d, d + t), (b, b + t, c - t, d + t), (a - t, a, c - t, d + t)):
            if q[0] < x0 - .01 or q[1] > x1 + .01: continue
            box(*q, zc - .17, z + .012, 'wood_dark', tint=1.35)


def cove(x0, x1, y0, y1, z0, z1, ix, iy, tint=(1.55, 1.3, 1.08), n=5):
    """funazoko: a coved board ceiling, flat in the middle at z1, sloping down to z0 at the walls"""
    if S.lod: return
    a, b, c, d = x0 + ix, x1 - ix, y0 + iy, y1 - iy; O = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]; I = [(a, c, z1), (b, c, z1), (b, d, z1), (a, d, z1)]; flat('wood_dark', a, b, c, d, z1, down=True, tint=tint)
    for i in range(4):
        j = (i + 1) % 4; p = np.array([O[i], O[j], I[j], I[i]], float); L = np.linalg.norm(p[1] - p[0]); q = [np.linspace(p[0], p[1], 5), np.linspace(p[3], p[2], 5)]; g = np.stack([q[0], (q[0] + q[1]) / 2, q[1]]); ax = 0 if i % 2 == 0 else 1; uv = np.stack([g[..., ax], np.repeat(np.array([0, .5, 1])[:, None], 5, 1) * math.dist(p[1], p[2])], -1); grid('wood_dark', g, uv, flip=True, tint=np.multiply(tint, .92), sm=0)
        up = A(0, 0, .12); r = [A(*v) for v in p]; cprism(r, [v + up for v in r]); beam(p[3], p[2], .07, .07, tint=1.5); beam(p[1], p[2], .07, .07, tint=1.5)
        S.mid or [beam(p[0] + (p[1] - p[0]) * t + (0 if .22 < t < .78 else 0), p[3] + (p[2] - p[3]) * t, .045, .05, tint=1.45, sides='rbl') for t in np.linspace(0, 1, n + 2)[1:-1]]
    cbox(a, b, c, d, z1, z1 + .12)
    for k in range(1, n): m = a + (b - a) * k / n; box(m - .022, m + .022, c, d, z1 - .045, z1, tint=1.45, sides='rbl')
    for q in ((x0, x1, y0, y0 + .06), (x0, x1, y1 - .06, y1), (x0, x0 + .06, y0, y1), (x1 - .06, x1, y0, y1)): box(*q, z0 - .1, z0 + .02, tint=1.4)


def doorway(i, x, z, y, slide, th=.16, lattice_=True, w=1.8, h=2.2, pane=None):
    """opening [x, x + w] at floor z in the wall whose outer face is y; the panel slides on the inner face. The sill is grooved and polished by feet"""
    a, b = x, x + w
    for q in (a - .07, b + .07): box(q - .07, q + .07, y - .05, y + th + .03, z, z + h + .14, tint=.95)
    box(a - .16, b + .16, y - .065, y + th + .05, z + h, z + h + .16, tint=.95); [cover(q, y - .065, z + h + .08, .038) for q in (a - .07, b + .07)]
    if S.lod or S.mid: box(a, b, y - .03, y + th + .06, z - .05, z + .012, tint=1.3)
    else:
        box(a, b, y - .03, y + th + .075, z - .05, z + .004, tint=1.2, sides='tr' 'l'); n = 9; q = np.linspace(a, b, n)
        for k, (c, d) in enumerate(((y - .03, y + .035), (y + .055, y + th - .035), (y + th - .012, y + th + .02), (y + th + .055, y + th + .075))):      # ribs between the grooves, light where feet pass
            wear = 1.25 + .85 * np.exp(-((q - (a + b) / 2) / .42) ** 2); P = np.array([[(v, u, zz) for v in q] for u, zz in ((c, z), (c + .006, z + .012), (d - .006, z + .012), (d, z))]); grid('wood_dark', P, np.array([[(v, u) for v in q] for u in (c, c + .006, d - .006, d)]), sm=60, tint=np.repeat(wear[None, :, None] * np.array([1., .93, .84]), 4, 0))
    with door(i, (x + w / 2, y + th + .045, z + .012), slide):
        k = S.lod, S.mid; S.lod, S.mid = 0, False; a, b = -w / 2 - .04, w / 2 + .04; r = h / 2.2
        shoji(a, 0 + .03, 0, h, .0, cols=3, rows=6, skirt=.62 * r, tint=1.25); shoji(-.03, b, 0, h, .012, cols=3, rows=6, skirt=.62 * r, tint=1.25)
        if lattice_:
            for j in range(19): q = a + .09 + (b - a - .18) * j / 18; beam((q, -.028, .62 * r), (q, -.028, h - .05), .02, .02, up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl', tint=1.1, segs=1)
        for q in (-.16, .16):      # finger pulls: an iron cup in a worn patch
            box(q - .026, q + .026, -.03, -.018, .97, 1.13, 'tile_roof', ch=.004, tint=(1.1, .9, .66)); box(q - .017, q + .017, -.0315, -.029, .985, 1.115, 'wood_dark', ch=0, tint=.2); box(q - .026, q + .026, .024, .036, .97, 1.13, 'tile_roof', ch=.004, tint=(1.1, .9, .66)); box(q - .017, q + .017, .035, .0375, .985, 1.115, 'wood_dark', ch=0, tint=.2)
        S.lod, S.mid = k


def upper_window(x0, x1, z0, z1, y, n=2, glow=True, gt=GLOW, sill=True, eaves=False):
    """projecting lattice window with a snow-covered sill"""
    w = (x1 - x0) / n
    for i in range(n): lattice(x0 + i * w, x0 + (i + 1) * w, z0, z1, y - .055, pitch=.095, rails=(.33, .67), gt=np.array(gt) * (1 - .18 * (i % 2)))
    box(x0 - .1, x1 + .1, y - .14, y + .05, z0 - .09, z0, tint=1.1); box(x0 - .1, x1 + .1, y - .1, y + .05, z1, z1 + .09, tint=1.1); cbox(x0 - .1, x1 + .1, y - .14, y + .1, z0 - .09, z0 + .03); mound(x0 - .08, x1 + .08, y - .14, y - .035, z0, .055, seed=x0, over=.01, n=6)
    if not S.lod and not S.mid: [beam((x, y - .125, z0 - .1), (x, y - .01, z0 - .24), .05, .06, tint=1.05) for x in np.linspace(x0 + .1, x1 - .1, max(2, round(x1 - x0)))]


def side_wall(L, y, zf, zm, zt, th=.16, posts=(), seed=0, win=None, inn='plaster_white', hole=()):
    """long side: boards below, plaster above. local front frame centred, length L"""
    a = L / 2; wall(-a, a, zf, zt, y, th, inn=inn, tint=PL, tint_in=PLIN, holes=hole, solid=[win] if win else []); planks(-a, a, zf, zm, y, .24, .03, tint=.95, battens=True); frame(-a, a, zf, zt, y, posts, (zm + .02, zt - .13), th=th); loaf([(-a + .1, y - .045, zm + .068), (a - .1, y - .045, zm + .068)], .05, .05, seed=seed, over=.012)
    if win: lattice(*win, y + .02, rails=(.5,)); inwin(*win, y + th, 2, 2); mound(win[0], win[1], y - .05, y + .0, win[2] + .0, .03, over=0, n=4)


def stairs_chest(o, l=2.3, d=.6, H=2.95, n=8):
    """hako-kaidan: a staircase made of drawers against a wall (front to -y, climbing to +x)"""
    IR = .55; tn = (1.08, .84, .7)
    if S.lod: return
    with at(o):
        s = l / n; r = H / (n + 1)
        for i in range(n):
            x, z = i * s, (i + 1) * r; box(x, x + s, -d, -.01, 0, z - .03, FLOOR, ch=.006, tint=tn, sides='trbl'); box(x - .02, x + s, -d - .02, -.01, z - .03, z, FLOOR, ch=.006, tint=np.multiply(tn, 1.15)); cbox(x, x + s, -d, 0, 0, z)
            k = max(1, round((z - .06) / .36)); g = (z - .08) / k
            if S.mid: continue
            for j in range(k):
                if (i % 2 == 0 and i + 1 < n) or i == n - 1: w = 2 * s if i + 1 < n else s; box(x + .025, x + w - .025, -d - .012, -d, .03 + j * g + .01, .03 + (j + 1) * g - .01, FLOOR, ch=.004, tint=np.multiply(tn, 1.1 + .1 * ((i + j) % 2))); c = x + w / 2; beam((c - .035, -d - .024, .03 + (j + .5) * g), (c + .035, -d - .024, .03 + (j + .5) * g), .01, .012, 'tile_roof', ch=0, tint=IR, segs=1)


def stairs_open(o, l, d, H, n, tint=(1.5, 1.15, .9)):
    """steep open stair: two strings and thick worn treads (front to -y, climbing to +x)"""
    if S.lod: return
    with at(o):
        s = l / n; r = H / (n + 1)
        for y in (-d, -.05): beam((-.12, y + .025, .0), (l + .1, y + .025, H + .02 - r * .2), .05, .2, tint=1.15)
        for i in range(n): x, z = i * s, (i + 1) * r; box(x - .03, x + s + .02, -d + .02, -.03, z - .045, z, FLOOR, ch=.012, tint=np.multiply(tint, 1.05 + .1 * (i % 2))); cbox(x, x + s, -d, 0, max(0, z - r * 1.4), z)


def railing(path, h=.85, n=8, tint=1.1, posts=True, mat='wood_dark', snow=True, knobs=True):
    """koran: three rails, posts with rounded caps, snow on the top rail"""
    p = [A(*q) for q in path]
    for a, b in zip(p, p[1:]):
        L = np.linalg.norm(b - a); k = max(1, round(L / 1.05)); d = (b - a) / L
        for z, t in ((h, .075), (h * .56, .05), (.12, .06)): beam(a + Z * z - d * .1 * (z == h), b + Z * z + d * .1 * (z == h), t, t * .9, mat, tint=tint)
        for i in range(k + 1): q = a + (b - a) * i / k; beam(q, q + Z * (h - .02), .06, .06, mat, up=(0, 1, 0), tint=tint)
        if snow: loaf([a + Z * (h + .03), b + Z * (h + .03)], .06, .07, seed=L, over=.022); S.lod or S.mid or loaf([a + Z * (h * .56 + .02), b + Z * (h * .56 + .02)], .035, .035, seed=L + 1, over=.01)
        if not S.lod: m = unit(np.cross(d, Z)) * .1; e = [a - m, a + m, b + m, b - m] if np.cross(m[:2], d[:2]) > 0 else [b - m, b + m, a + m, a - m]; cprism(e, [q + Z * (h + .06) for q in e])


def broom(x, y, z, lean=.16, tint=(1.15, .95, .7)):
    """someone swept the step: a broom of twigs against the wall (wall towards +y)"""
    if S.lod or S.mid: return
    rod((x, y - lean, z + .32), (x + .05, y, z + 1.5), .013, 'tatami', n=6, tint=(.9, .75, .5)); r = rnd('broom', x)
    for i in range(16): t = i * 2.4; q = .02 + .075 * math.sqrt(i / 16); rod((x - .012, y - lean, z + .36), (x - .02 + q * math.cos(t) * 1.3, y - lean - .03 + q * math.sin(t) * .8, z + .005 + .03 * r.random()), .006, 'tatami', n=4, tint=np.multiply(tint, .7 + .4 * r.random()), caps=False)
