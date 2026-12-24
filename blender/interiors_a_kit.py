"""Pieces for interiors_a.py (machiya_a 1-5, minka_a 1-3): everyday things of a village, light in triangles. Origins on the floor (or at the hook), fronts to -y. Built on arch_houses_kit and arch_houses_props."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_props import *

WL, WD, IRON, STRAW, INDIGO, SILK, GP = 'wood_light', 'wood_dark', 'tile_roof', 'tatami', 'fabric_indigo', 'fabric_kotatsu', 'glow_paper'
PINE, CEDAR, DARK, LACQ, PAPER, FE = (1.15, .98, .8), (1.0, .68, .48), (.62, .47, .38), (.95, .2, .13), (1.02, .97, .85), (.55, .55, .6)
CLAY = (.62, .4, .28)
KANJI.update({      # sake, book, great, work, light, inn, persimmon, thread, rice, river
 'sake': [(-.92, .85, -.66, .62), (-1, .32, -.74, .14), (-.95, -.85, -.62, -.25), (-.42, .82, .98, .82), (-.38, .42, -.38, -.9), (-.38, .4, .94, .4), (.92, .42, .92, -.9), (-.38, -.84, .92, -.84), (-.38, -.42, .92, -.42), (.1, .8, -.08, -.08), (.46, .8, .46, .02), (.46, .02, .82, -.02)],
 'sho': [(-.62, .86, .64, .86), (0, 1, 0, -.1), (-.95, .62, .95, .62), (-.62, .37, .64, .37), (.62, .88, .62, .36), (-.7, .13, .7, .13), (-.95, -.12, .95, -.12), (-.5, -.33, -.5, -1), (.5, -.33, .5, -1), (-.5, -.35, .5, -.35), (-.5, -.64, .5, -.64), (-.5, -.94, .5, -.94)],
 'dai': [(-.92, .32, .92, .32), (0, .95, 0, .3), (0, .32, -.85, -.88), (0, .32, .88, -.9)], 'ko': [(-.72, .7, .72, .7), (0, .7, 0, -.7), (-.95, -.7, .95, -.7)],
 'to': [(-.82, .45, -.68, .08), (-.16, .5, -.32, .12), (-.48, .92, -.48, 0), (-.48, 0, -.96, -.9), (-.46, -.15, -.1, -.6), (.0, .62, .98, .62), (.54, .62, .54, -.85), (.54, -.85, .28, -.7)],
 'yado': [(0, 1, 0, .76), (-.9, .74, .9, .74), (-.9, .74, -.94, .46), (.9, .74, .84, .48), (-.5, .52, -.92, -.08), (-.68, .18, -.68, -.95), (-.38, .34, .92, .34), (.26, .34, .12, .04), (-.2, .04, -.2, -.95), (.76, .04, .76, -.95), (-.2, .02, .76, .02), (-.2, -.44, .76, -.44), (-.2, -.9, .76, -.9)],
 'kaki': [(-.96, .42, -.14, .42), (-.55, .95, -.55, -.95), (-.55, .38, -.96, -.4), (-.5, .3, -.14, -.12), (.46, .95, .46, .62), (.0, .56, .96, .56), (.12, .2, .12, -.5), (.12, .2, .84, .2), (.84, .2, .84, -.45), (.48, .56, .48, -.95)],
 'ito': [(.1, .95, -.42, .52), (-.42, .5, .2, .34), (.52, .62, -.52, .0), (-.52, -.02, .62, .06), (.32, .28, .68, -.12), (0, 0, 0, -.95), (0, -.95, -.22, -.8), (-.4, -.26, -.76, -.7), (.4, -.26, .8, -.72)],
 'kome': [(-.92, .12, .92, .12), (0, .95, 0, -.95), (-.6, .75, -.32, .35), (.6, .78, .3, .35), (-.08, .08, -.88, -.72), (.08, .08, .88, -.74)], 'kawa': [(-.7, .8, -.72, -.1), (-.72, -.1, -.92, -.9), (0, .7, 0, -.75), (.75, .85, .75, -.92)]})
INKS = ['yama', 'kawa', 'dai', 'tsuki', 'kome', 'ito', 'ko', 'sho', 'ya']
HOUSE = {'machiya_a': dict(l=-3.14, r=3.14, f=-3.44, b=3.54), 'up': dict(l=-3.14, r=3.14, f=-3.10, b=3.24), 'minka_a': dict(l=-4.22, r=4.22, f=-2.72, b=2.72)}


# ------------------------------------------------------------------------------------------------ small tools
def fab(m, t):
    """the indigo cloth texture can only become other blues; any other colour (written as a tint of about 1..2) is put on plain cloth"""
    t = np.ones(3) * np.asarray(t, float); return (m, t) if m != INDIGO or (t[2] >= t[0] and t[2] >= t[1]) else (PLAIN, t * .42)
def on(h, wall, u, z=0., off=.04):
    """frame on a wall: x along it (to the right when one faces it), -y into the room, origin at u along the wall and height z"""
    q = HOUSE[h]; return {'b': at((u, q['b'] - off, z)), 'f': at((u, q['f'] + off, z), 180), 'l': at((q['l'] + off, u, z), 90), 'r': at((q['r'] - off, u, z), -90)}[wall]
def bx(x0, x1, y0, y1, z0, z1, m=WL, t=PINE, col=False, ch=0, **k): box(x0, x1, y0, y1, z0, z1, m, tint=t, ch=ch, col=col, segs=k.pop('segs', 1), **k)
def cyl(o, r, h, m=PLAIN, t=1., n=10, top=None, r1=None, sm=40):
    r1 = r if r1 is None else r1; lathe(m, [(r, 0), (r1, h)], o, n=n, tint=t, sm=sm); lathe(top[0] if top else m, [(r1, h), (.001, h)], o, n=n, tint=top[1] if top else t, sm=0)
def ball(o, r, m=PLAIN, t=1., n=8, k=5, sq=1.): a = np.linspace(-1, 1, k) * math.pi / 2; lathe(m, np.stack([np.maximum(r * np.cos(a), .001), r * sq * (np.sin(a) + 1)], 1), o, n=n, sm=80, tint=t)
def stick(a, b, r, m=WL, t=PINE, n=5, **k): rod(a, b, r, m, n=n, tint=t, caps=k.pop('caps', False), **k)
def poly(m, pts, t=1., both=False, ao=.5):
    """flat convex polygon, counter-clockwise from the side it faces"""
    T = [(0, i, i + 1) for i in range(1, len(pts) - 1)]; add(m, pts, T + ([q[::-1] for q in T] if both else []), sm=0, tint=t, ao=ao)
def disc(m, cx, cz, r, y, t, n=16, both=False): poly(m, [(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in np.arange(n) / n * 2 * math.pi], t, both)
def brush(pts, wd, y, t=.2, m=PLAIN, ao=0):
    """one painted stroke in the plane y, seen from -y"""
    p = np.asarray(pts, float); d = unit(np.gradient(p, axis=0)); w = np.broadcast_to(np.asarray(wd, float), (len(p),)).reshape(-1, 1) / 2; nn = np.stack([-d[:, 1], d[:, 0]], 1) * w; V = np.stack([p - nn, p + nn], 1); grid(m, np.stack([V[..., 0], np.full(V.shape[:2], y), V[..., 1]], -1), flip=True, sm=80, tint=t, ao=ao)
def writing(x0, x1, z0, z1, y, cols=3, seed=0, t=.16, rows=4):
    """columns of brushed marks, read as handwriting"""
    g = rnd('wr', seed); w = (x1 - x0) / cols; h = (z1 - z0) / rows; G_ = [((0, .5, 0, 1), (0, -.35, 0, .8), (.1, 0, 1.5, 1)), ((-.3, 0, 1.45, .9), (.3, .1, 1.6, .8), (0, -.5, .05, .9)), ((0, .6, .1, .6), (0, .1, 0, 1), (-.25, -.5, .9, .6), (.3, -.5, 2.3, .5)), ((-.1, .3, 1.1, .8), (.25, .2, 2.2, .5), (0, -.6, 0, .8)), ((0, 0, 1.55, 1), (0, .3, .05, .7), (-.35, -.3, .8, .4), (.35, -.3, 2.4, .4))]
    for i in range(cols):
        for j in range(rows - (i == cols - 1 and rows > 2)):
            cx, cz = x1 - (i + .5) * w, z1 - (j + .5) * h; s = min(w, h) * .36
            for dx, dz, a, e in G_[int(g.integers(0, 5))]: a += (g.random() - .5) * .3; e *= s * (.8 + .3 * g.random()); ox, oz = dx * s, dz * s; brush([(cx + ox - e * math.cos(a), cz + oz + e * math.sin(a)), (cx + ox + e * math.cos(a), cz + oz - e * math.sin(a))], [s * .3, s * .17], y, t)


# ------------------------------------------------------------------------------------------------ walls and floors
WIN = {('machiya_a', 'f'): [(-3.10, -.02, .87, 2.6), (.5, 2.5, 0, 2.6)], ('machiya_a', 'b'): [(-2.88, -.52, 1.22, 2.68), (.72, 2.68, 0, 2.8)], ('machiya_a', 'r'): [(.15, 1.75, 2.12, 3.03)], ('machiya_a', 'l'): [],
       ('up', 'f'): [(-2.7, 2.7, 4.04, 5.22)], ('up', 'b'): [(-1.03, 1.03, 4.17, 5.18)], ('up', 'l'): [], ('up', 'r'): [],
       ('minka_a', 'f'): [(-4.13, -2.32, 1.22, 2.63), (-2.08, 1.23, 0, 2.65), (1.82, 3.68, 0, 2.43)], ('minka_a', 'b'): [(2.17, 3.63, 1.67, 2.63), (-2.83, -.97, 0, 2.73)], ('minka_a', 'l'): [(-.75, .75, 1.57, 2.63)], ('minka_a', 'r'): [(-.63, .83, 1.87, 2.78)]}
def skin(h, wall, z0, z1, m, t, u0=None, u1=None, rail=None, d=.009, seg=.8):
    """a coat of colour, paper, boards or matting on a wall, around its windows and doors. rail: tint of a moulding on top"""
    q = HOUSE[h]; a, b = (q['f'], q['b']) if wall in 'lr' else (q['l'], q['r']); a, b = a if u0 is None else u0, b if u1 is None else u1; H = [w for w in WIN[(h, wall)] if w[0] < b and w[1] > a and w[2] < z1 and w[3] > z0]
    xs = sorted({a, b, *[min(b, max(a, v)) for w in H for v in w[:2]]}); zs = sorted({z0, z1, *[min(z1, max(z0, v)) for w in H for v in w[2:]]}); sg = -1 if wall in 'fr' else 1; fine = lambda V: np.unique(np.concatenate([np.linspace(u, v, max(1, round((v - u) / seg)) + 1) for u, v in zip(V, V[1:])]).round(4)); fx, fz = fine(sorted(sg * x for x in xs)), fine(zs)        # one lattice for the whole wall, so the baked shade has no seams
    with on(h, wall, 0, 0, 0):
        for x0, x1 in zip(xs, xs[1:]):
            run = []
            for c, e in zip(zs, zs[1:]):
                if any(w[0] < (x0 + x1) / 2 < w[1] and w[2] < (c + e) / 2 < w[3] for w in H): continue
                if run and run[-1][1] == c: run[-1][1] = e
                else: run.append([c, e])
            X0, X1 = sorted((sg * x0, sg * x1))
            for c, e in run:
                if m == 'boards': (planks(X0, X1, c, e, 0, w=.26, t=.018, mat=WL, tint=t, ch=0), plane(WL, X0, X1, c, e, -.006, seg=3, tint=np.multiply(t, .3)))
                else:
                    X, ZZ = np.meshgrid(fx[(fx > X0 - 1e-3) & (fx < X1 + 1e-3)], fz[(fz > c - 1e-3) & (fz < e + 1e-3)]); k = 1 - .13 * np.exp(-(ZZ - z0) / .3) + .04 * wob(X * 1.7, ZZ * 1.9, 3); grid(m, np.stack([X, np.full_like(X, -d), ZZ], -1), np.stack([ZZ, X] if m == WL else [X, ZZ], -1), tint=np.asarray(t, float) * k[..., None])
                if rail is not None and e == z1: bx(X0, X1, -.03, 0, e - .012, e + .03, WD, rail)
def goza(x0, x1, y0, y1, z, t=(1.05, 1., .82), hem=.55, m=STRAW, rz=0, th=.012):
    """thin mat or carpet with cloth ends"""
    c = ((x0 + x1) / 2, (y0 + y1) / 2, z); a, b = (x1 - x0) / 2, (y1 - y0) / 2
    with at(c, rz): bx(-a, a, -b, b, 0, th, m, t, sides='trbl'); [bx(x - .03, x + .03, -b - .002, b + .002, 0, th + .002, INDIGO, hem) for x in (-a + .03, a - .03)]


# ------------------------------------------------------------------------------------------------ paper, books, writing
COVERS = [(.3, .38, .5), (.62, .5, .3), (.45, .2, .16), (.36, .42, .3), (.8, .73, .58), (.24, .26, .3), (.55, .38, .42)]
def books(o, n=5, rz=0, w=.2, d=.27, seed=0, h=.03):
    g = rnd('bk', seed, *o); z = 0
    with at(o, rz):
        for i in range(n):
            t = h * (.6 + .9 * g.random()); k = .85 + .25 * g.random()
            with at(((g.random() - .5) * .03, (g.random() - .5) * .03, z), (g.random() - .5) * 22 * (g.random() < .8)): bx(-w / 2 * k, w / 2 * k - .008, -d / 2 * k + .004, d / 2 * k - .004, .003, t - .003, PLAIN, PAPER, sides='rl'); c = COVERS[g.integers(0, 7)]; bx(-w / 2 * k, w / 2 * k, -d / 2 * k, d / 2 * k, t - .004, t, PLAIN, c); bx(-w / 2 * k - .003, -w / 2 * k + .012, -d / 2 * k, d / 2 * k, 0, t, PLAIN, np.multiply(c, .8)); brush([(w * .28, -d * .32), (w * .28, d * .1)], .03, -.4, PAPER) if False else None
            z += t
    return o[2] + z
def openbook(o, rz=0, s=1.):
    with at(o, rz, sc=s):
        u = np.linspace(-1, 1, 7); z = .012 + .03 * np.abs(np.sin(u * math.pi * .9)) * (1 - .4 * np.abs(u)); P = np.stack([np.stack([u * .2, np.full(7, y), z], 1) for y in (-.14, .14)]); grid(PLAIN, P, sm=60, tint=PAPER, ao=.5); bx(-.21, .21, -.15, .15, 0, .008, PLAIN, (.3, .38, .5))
        for i in range(6): x = (-.165, -.115, -.065, .06, .11, .16)[i]; z = .046 - .02 * abs(x) / .2; poly(PLAIN, [(x - .009, -.11, z), (x + .009, -.11, z), (x + .009, .06 + .05 * (i % 2), z), (x - .009, .06 + .05 * (i % 2), z)], .22, ao=0)
def rolls(o, n=6, L=.32, r=.022, rz=0, seed=0):
    """a heap of rolled scrolls lying along y"""
    g = rnd('ro', seed, n); k, i, row = 0, 0, max(1, math.ceil((math.sqrt(8 * n + 1) - 1) / 2))
    with at(o, rz):
        while i < n and row > 0:
            for j in range(row):
                if i >= n: break
                x, z, l = (j - (row - 1) / 2) * r * 2.05, r + k * r * 1.75, L * (.85 + .3 * g.random()); stick((x, -l / 2, z), (x, l / 2, z), r, PLAIN, np.multiply(PAPER, .85 + .2 * g.random()), 5, caps=True); a = (g.random() - .5) * l * .3; stick((x, a - .02, z), (x, a + .02, z), r * 1.07, PLAIN, [(.7, .16, .1), (.2, .3, .5), (.35, .42, .25)][i % 3], 5) if i % 2 == 0 else None; i += 1
            k += 1; row -= 1
def cubby(o, rz=0, nx=4, nz=5, w=1.6, h=1.8, d=.3, t=CEDAR, seed=0, fill='scrolls'):
    """wall of pigeonholes: scrolls, books, boxes, nothing"""
    g = rnd('cu', seed); cw, chh = w / nx, h / nz
    with at(o, rz):
        [bx(-w / 2 + i * cw - .011, -w / 2 + i * cw + .011, -d, 0, 0, h, WL, t) for i in range(nx + 1)]; [bx(-w / 2, w / 2, -d + .004, 0, j * chh - .01, j * chh + .012, WL, t) for j in range(nz + 1)]; plane(WL, -w / 2, w / 2, 0, h, -.006, tint=np.multiply(t, .6), seg=2); cbox(-w / 2, w / 2, -d, 0, 0, h)
        for i in range(nx):
            for j in range(nz):
                c = (-w / 2 + (i + .5) * cw, -d / 2 - .02, j * chh + .014); k = g.random()
                if fill == 'cloth': bolts((c[0], c[1], c[2]), n=int(g.integers(2, 5)), L=min(d * .85, .3), r=min(.04, cw / 7), rz=0, seed=seed * 50 + i * 9 + j); continue
                if fill == 'lantern':
                    if k < .8: paperbox(c, cw * .7, d * .7, chh * (.4 + .4 * g.random()), seed=i * 9 + j)
                    continue
                if k < .45: rolls(c, int(g.integers(3, 8)), d * .9, min(.026, cw / 9), seed=seed + i * 9 + j)
                elif k < .82: books((c[0] + (g.random() - .5) * .04, c[1], c[2]), int(g.integers(2, 6)), seed=i * 9 + j, w=min(.2, cw * .7), d=d * .8)
                elif k < .92: paperbox(c, cw * .6, d * .7, chh * .5, seed=j)
def paperbox(o, w=.2, d=.2, h=.12, t=None, seed=0):
    t = t or [(.75, .62, .42), (.5, .28, .2), (.35, .42, .4), (.82, .74, .6)][int(rnd('pb', seed, *o).integers(0, 4))]
    with at(o): bx(-w / 2, w / 2, -d / 2, d / 2, 0, h * .72, PLAIN, t); bx(-w / 2 - .006, w / 2 + .006, -d / 2 - .006, d / 2 + .006, h * .72, h, PLAIN, np.multiply(t, .85))
def brushes(o, rz=0, n=5):
    """stand with hanging brushes"""
    with at(o, rz):
        bx(-.15, .15, -.05, .05, 0, .018, WL, CEDAR); [stick((x, 0, 0), (x, 0, .3), .008, WL, CEDAR, 5) for x in (-.13, .13)]; stick((-.16, 0, .3), (.16, 0, .3), .009, WL, CEDAR, 5)
        for i in range(n): x = -.095 + i * .19 / (n - 1); l = .13 + .03 * (i % 3); stick((x, 0, .295), (x, 0, .285 - l), .005 + .002 * (i % 2), WL, PINE, 5); lathe(PLAIN, [(.001, .245 - l), (.009 + .002 * (i % 2), .265 - l), (.006, .288 - l)], (x, 0, 0), n=6, sm=70, tint=(.12, .11, .11) if i % 2 else (.8, .72, .6))
def inkstone(o, rz=0): 
    with at(o, rz): bx(-.05, .05, -.08, .08, 0, .022, IRON, .5); poly(PLAIN, [(-.035, -.05, .0225), (.035, -.05, .0225), (.035, .06, .0225), (-.035, .06, .0225)], .05, ao=0); bx(.07, .085, -.05, .05, 0, .014, PLAIN, .1)
def sheet(o, rz=0, w=.24, d=.33, seed=0, big=False):
    """a page on the floor or a desk"""
    with at(o, rz), at((0, 0, .003), rx=-90): plane(PLAIN, -w / 2, w / 2, -d / 2, d / 2, 0, seg=2, tint=PAPER, ao=.4); (kanji(INKS[seed % 8], 0, 0, -.004, w * .34, .15, .16) if big else writing(-w * .4, w * .4, -d * .42, d * .42, -.002, 3, seed))
def hungsheets(p0, p1, n=5, seed=0, w=.26, h=.36):
    """practice sheets pinned on a string between two points (along x)"""
    a, b = A(*p0), A(*p1); t = np.linspace(0, 1, 9); L = np.linalg.norm(b - a); q = [a + (b - a) * u - Z * .1 * L * .25 * 4 * u * (1 - u) for u in t]; sweep(STRAW, q, ring(.004, 4), tint=.7, caps=False)
    for i in range(n):
        u = (i + .5) / n; c = a + (b - a) * u - Z * .1 * L * u * (1 - u); g = rnd('hs', seed, i)
        with at(c, (g.random() - .5) * 8, rx=(g.random() - .5) * 8, ry=(g.random() - .5) * 5): plane(PLAIN, -w / 2, w / 2, -h, 0, 0, seg=2, tint=PAPER, ao=.4); plane(PLAIN, -w / 2, w / 2, -h, 0, .002, back=True, seg=2, tint=PAPER, ao=.4); kanji(INKS[(i + seed) % 9], 0, -h * .5, -.005, w * .33 * (1 + .1 * (g.random() - .5)), .16, [.14, .14, (.75, .14, .08)][int(g.integers(0, 3))]); bx(-.012, .012, -.01, .01, -.02, .015, WL, PINE)
def scroll2(o, rz=0, w=.5, h=1.45, art='crane', edge=(.5, .55, .45), m=PLAIN):
    """hanging scroll, top centre at o; other pictures than arch_houses_props.scroll"""
    with at(o, rz):
        a = w / 2; P = lambda x0, x1, z0, z1, y, t: plane(m if t is edge else PLAIN, x0, x1, z0, z1, y, tint=t, ao=.5, seg=2); P(-a, a, -h, 0, -.012, edge); u0, u1, v0, v1 = -a * .8, a * .8, -h * .86, -h * .16; P(u0, u1, v0, v1, -.016, PAPER); rod((-a - .03, -.018, -h), (a + .03, -.018, -h), .017, WD, n=6, tint=.8); rod((-a, -.014, 0), (a, -.014, 0), .009, WD, n=5); [beam((s * a * .6, -.01, 0), (0, -.01, .12), .004, .004, WD, ch=0) for s in (-1, 1)]; picture(art, u0, u1, v0, v1, -.019)
def picture(art, u0, u1, v0, v1, y):
    """ink and colour, painted in the rectangle"""
    W_, H_ = u1 - u0, v1 - v0; X = lambda u: u0 + u * W_; Y = lambda v: v0 + v * H_; q = lambda pts, wd, t: brush([(X(a), Y(b)) for a, b in pts], np.asarray(wd) * W_, y, t)
    if art == 'crane':
        disc(PLAIN, X(.68), Y(.78), W_ * .17, y, (.95, .2, .12)); q([(.1, .32), (.3, .4), (.5, .42), (.7, .36), (.95, .3)], [.02, .16, .24, .14, .01], (.88, .9, .92)); q([(.62, .38), (.8, .34), (.97, .27)], [.1, .12, .02], .14); q([(.3, .42), (.2, .52), (.22, .62), (.12, .68)], [.09, .05, .045, .02], (.8, .82, .85)); q([(.22, .66), (.17, .69)], [.05, .03], (.9, .15, .1)); q([(.45, .36), (.42, .2), (.44, .06)], .018, .2); q([(.52, .36), (.55, .22), (.53, .06)], .018, .2)
    elif art == 'peak':
        for k, (b, am, t) in enumerate(((.55, .3, (.55, .62, .7)), (.36, .16, (.36, .46, .52)), (.2, .1, (.2, .28, .3)))): u = np.linspace(0, 1, 13); top = b + am * (np.exp(-((u - .5) / .2) ** 2) if k == 0 else .5 * wob(u * 5, k * 3., 5 + k)); grid(PLAIN, np.stack([np.stack([X(u), np.full(13, y - k * .001), np.full(13, Y(.05))], 1), np.stack([X(u), np.full(13, y - k * .001), Y(np.clip(top, .06, .95))], 1)]), tint=t, sm=80, ao=0)
        poly(PLAIN, [(X(.5), y - .0005, Y(.85)), (X(.41), y - .0005, Y(.72)), (X(.46), y - .0005, Y(.75)), (X(.5), y - .0005, Y(.69)), (X(.55), y - .0005, Y(.75)), (X(.6), y - .0005, Y(.72))][::-1][::-1], (1.1, 1.1, 1.12), ao=0)
    elif art == 'carp':
        q([(.5, .1), (.35, .25), (.42, .45), (.6, .6), (.55, .78)], [.02, .16, .3, .28, .06], (.92, .3, .14)); q([(.42, .4), (.55, .52)], [.12, .14], (1., .95, .88)); q([(.5, .1), (.3, .02)], [.04, .14], (.92, .3, .14)); q([(.5, .1), (.68, .06)], [.04, .12], (.92, .3, .14)); [q([(.05, v), (.3, v + .03), (.6, v - .02), (.95, v + .02)], [.01, .025, .02, .01], (.35, .5, .6)) for v in (.2, .55, .88)]
    elif art == 'words': writing(X(.2), X(.8), Y(.08), Y(.92), y, 1, seed=int(abs(u0 * 100)) + 3, rows=4)
    elif art == 'letters': writing(X(.06), X(.94), Y(.06), Y(.94), y, 4, seed=8, rows=7)
    elif art == 'iris': [(q([(x, .05), (x + dx, .4), (x + dx * 1.4, .62)], [.03, .045, .01], (.25, .4, .28))) for x, dx in ((.3, -.12), (.42, .06), (.6, .12), (.55, -.05))]; [(q([(x - .1, z), (x, z + .05), (x + .1, z)], [.02, .12, .02], (.3, .28, .62)), q([(x, z + .02), (x, z + .1)], [.1, .02], (.38, .34, .7))) for x, z in ((.42, .68), (.66, .76), (.28, .82))]
    elif art == 'pine': q([(.15, .05), (.3, .3), (.22, .5), (.5, .7), (.7, .74)], [.14, .1, .08, .06, .02], (.3, .22, .18)); [q([(x - .2, z), (x, z + .05), (x + .22, z)], [.02, .13, .02], (.2, .36, .28)) for x, z in ((.3, .52), (.55, .74), (.72, .66), (.2, .34), (.55, .9))]
    elif art == 'turtle': turtle_ink(X(.5), Y(.5), W_ * .3, y)
    elif art == 'candle': q([(.5, .1), (.5, .5)], [.12, .1], (.85, .25, .15)); q([(.5, .52), (.44, .62), (.5, .8)], [.04, .14, .01], (1., .62, .2)); q([(.5, .55), (.5, .68)], [.05, .02], (1.1, .95, .6))
def turtle_ink(cx, cz, r, y, t=.95, m=PLAIN):
    disc(m, cx, cz, r, y, t, 14); [disc(m, cx + r * dx, cz + r * dz, r * s, y + .0004, t, 8) for dx, dz, s in ((0, 1.22, .34), (.95, .72, .24), (-.95, .72, .24), (.95, -.72, .24), (-.95, -.72, .24))]; [brush([(cx + r * .8 * math.cos(a), cz + r * .8 * math.sin(a)), (cx - r * .8 * math.cos(a), cz - r * .8 * math.sin(a))], r * .09, y - .002, (.2, .27, .42)) for a in (.52, 1.57, 2.62)]; q = np.linspace(0, 2 * math.pi, 7); brush(np.stack([cx + r * .5 * np.cos(q), cz + r * .5 * np.sin(q)], 1), r * .09, y - .003, (.2, .27, .42))


# ------------------------------------------------------------------------------------------------ cloth
def drape(x0, x1, y, zt, zb, t=1.3, m=INDIGO, folds=3, amp=.03, fade=None, seed=0, nz=4, back=.0, bands=()):
    """a length of cloth hanging from a pole along x; back: how far it falls again behind the pole. bands: [(v0, v1, tint)] woven or dyed stripes"""
    nx = folds * 4; u = np.linspace(0, 1, nx + 1); g = rnd('dr', seed, x0); ph = g.random() * 6
    def side(dy, z1, fl, k):
        v = np.unique(np.r_[np.linspace(0, 1, nz + 1), [q for b in bands for q in (b[0], b[0] + .004, b[1] - .004, b[1])]]); U, V_ = np.meshgrid(u, v); fall = 1 - V_; w = np.minimum(1, .25 + fall * 1.4); P = np.stack([x0 + (x1 - x0) * U, y + dy + amp * w * np.sin(U * folds * 6.283 + ph) * (1 if dy < 0 else .8), z1 + (zt - z1) * V_ + .012 * np.sin(U * 5 + ph) * fall], -1); tn = np.ones((*U.shape, 3)) * np.asarray(t, float) * k
        if fade is not None: f = np.clip(1.25 * fall - .1, 0, 1)[..., None]; tn = tn * (1 - f) + np.asarray(fade, float) * k * f
        for b0, b1, c in bands: tn[(V_ > b0) & (V_ < b1)] = np.asarray(c, float) * k
        grid(m, P, np.stack([P[..., 0], P[..., 2]], -1), flip=fl, tint=tn, sm=80); m == PLAIN and grid(m, P + A(0, .004, 0), np.stack([P[..., 0], P[..., 2]], -1), flip=not fl, tint=tn * .85, sm=80)
    side(-.018, zb, False, 1.); back and side(.018, zt - back, True, .85)
def bolts(o, n=4, L=.34, r=.045, rz=0, seed=0, cols=None):
    """rolls of cloth lying along y"""
    C_ = cols or [(.9, 1.1, 1.5), (1.6, 1.9, 2.3), (.5, .6, .9), (2.2, 2.3, 2.2), (1.2, 1.5, 1.9)]; g = rnd('bo', seed); row, i, k = min(n, 4 if n > 4 else 3), 0, 0
    with at(o, rz):
        while i < n and row > 0:
            for j in range(row):
                if i >= n: break
                x, z = (j - (row - 1) / 2) * r * 2.08, r + k * r * 1.75; stick((x, -L / 2, z), (x, L / 2, z), r, *fab(INDIGO, C_[int(g.integers(0, len(C_)))]), 7, caps=True); stick((x, -L / 2 - .006, z), (x, -L / 2, z), r * .35, WL, PINE, 5, caps=True); i += 1
            k += 1; row -= 1
def folded(o, n=3, rz=0, w=.34, d=.26, seed=0, m=INDIGO, cols=((1.1, 1.3, 1.6), (2., 2., 1.8), (.7, .8, 1.1), (1.7, 1.2, .9))):
    g = rnd('fo', seed); z = 0
    with at(o, rz):
        for i in range(n): h = .035 + .02 * g.random(); k = .92 + .1 * g.random(); bx(-w / 2 * k, w / 2 * k, -d / 2 * k, d / 2 * k, z, z + h - .003, *fab(m, cols[(i + seed) % len(cols)]), ch=0); z += h
    return o[2] + z
def robe(o, rz=0, t=(1.2, .5, .6), hem=None, h=1.35, m=PLAIN, w=1.3, obi=None, art=None):
    """kimono spread on its rack, front to -y"""
    with at(o, rz):
        zt = h + .1; stick((-w / 2 - .12, 0, zt), (w / 2 + .12, 0, zt), .018, WD, LACQ, 6, caps=True); [(stick((s * (w / 2 + .05), 0, 0), (s * (w / 2 + .05), 0, zt + .06), .017, WD, LACQ, 6), bx(s * (w / 2 + .05) - .02, s * (w / 2 + .05) + .02, -.17, .17, 0, .04, WD, LACQ)) for s in (-1, 1)]; beam((-w / 2, 0, .12), (w / 2, 0, .12), .02, .03, WD, ch=0, tint=LACQ)
        out = lambda zz: w / 2 if zz > h - .5 else w * .27 + .05 * (1 - zz / h); zs = np.r_[np.linspace(.16, h - .52, 5), h - .5, h - .25, h]
        for s in (-1, 1):
            V = []
            for z in zs: V.append([(s * (.012 + .03 * (h - z) * .2), -.05, z), (s * out(z) * .5, -.04 - .018 * math.sin(z * 9), z), (s * out(z), -.03 + .01 * math.sin(z * 7), z)])
            tn = np.array([[np.multiply(t, 1) if hem is None or z > .5 else np.multiply(hem, 1)] * 3 for z in zs]); grid(m, np.array(V), flip=s < 0, tint=tn, sm=60); grid(m, np.array(V) * [1, 0, 1] + A(0, .02, 0), flip=s > 0, tint=tn * .7, sm=60)
            brush([(-s * .02, h * .6), (s * .04, h * .8), (s * .1, h)], [.05, .055, .06], -.062, (1.05, 1., .92), PLAIN, .3)
        grid(m, np.array([[(x, -.034, z) for x in (-.07, 0, .07)] for z in (.17, h * .5, h - .01)]), tint=np.multiply(t, .72), sm=60)        # the lining closes the front
        if art: picture(art, -w * .24, w * .24, .2, .72, -.075)
        if obi is not None: drape(w * .18, w * .42, -.07, zt + .03, h * .35, obi, INDIGO, 1, .008, nz=2)
def zab(o, rz=0, s=.52, t=(.9, 1.1, 1.5), m=INDIGO, h=.075):
    """floor cushion, fewer faces than zabuton()"""
    m, t = fab(m, t)
    with at(o, rz):
        a = s / 2; R = [superring(a * k, a * k, 16, 7.) for k in (.93, 1., .97, .72)]; grid(m, np.array([np.c_[r, np.full(16, h * z)] for r, z in zip(R, (0, .45, .85, 1.))]), wrap=True, sm=80, tint=t); poly(m, [(*q, h) for q in R[-1]], t); ball((0, 0, h - .006), .012, m, np.multiply(t, .6), 5, 3)
def bed(o, rz=0, w=.82, l=1.75, t=(1.1, 1.3, 1.7), m=INDIGO, i=None, use='futon', open_=.42, sheet_=(1., .97, .9)):
    """bed on the floor: mattress, pillow roll, quilt drawn up to open_ of the length from the head. Head at +y"""
    def pad(x0, x1, y0, y1, z, h, mm, tn, wave=0., nx=5, ny=6):
        e = lambda n: np.unique(np.r_[0, .05, np.linspace(.12, .88, n - 1), .95, 1]); X, Y = np.meshgrid(x0 + e(nx) * (x1 - x0), y0 + e(ny) * (y1 - y0)); q = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); H = z + h * np.sqrt(np.clip(1 - (1 - np.clip(q / .08, 0, 1)) ** 2, 0, 1)) * (1 + wave * wob(X * 6, Y * 5, o[0])); grid(mm, np.stack([X, Y, H], -1), np.stack([X, Y], -1), sm=80, tint=tn)
    m, t = fab(m, t)
    with at(o, rz):
        ye = l / 2 - l * open_; pad(-w / 2, w / 2, -l / 2, l / 2, 0, .09, PLAIN, sheet_, .03, 3, 3); pad(-w / 2 - .05, w / 2 + .05, -l / 2 - .04, ye, .0, .2, m, t, .14); pad(-w / 2 - .045, w / 2 + .045, ye - .04, ye + .16, .05, .165, PLAIN, sheet_, .08, 5, 1); stick((-.17, l / 2 - .2, .135), (.17, l / 2 - .2, .135), .055, PLAIN, (.72, .66, .55), 8, caps=True); cbox(-w / 2, w / 2, -l / 2, l / 2, -.02, .12)
        if i: anchor(f'anchor_bed_{i}', (0, 0, .09), use=use)


# ------------------------------------------------------------------------------------------------ kitchen, tea, sake
def cask(o, r=.42, h=.95, t=(1.25, .95, .66), mark=None, tap=True, rope=2, rz=0, lid=True, n=16):
    """big cedar cask with bamboo hoops, lid and a wooden tap"""
    with at(o, rz):
        nn = n; a = np.arange(nn + 1) / nn * 2 * math.pi; g = rnd('ck', *o); zs = np.array([0, .06, h * .5, h]); rs = np.array([r * .93, r * .95, r * 1.0, r * 1.04]); P = np.stack([np.stack([rs[k] * np.cos(a[:-1]), rs[k] * np.sin(a[:-1]), np.full(nn, zs[k])], 1) for k in range(4)]); uv = np.stack(np.meshgrid(zs, a * r, indexing='ij'), -1); st = .86 + .24 * g.random(nn); grid(WL, P, uv, wrap=True, tint=np.asarray(t, float) * st[None, :, None] * np.ones((4, 1, 1)), sm=50)
        for z in np.linspace(h * .12, h * .86, rope + 1): rr = np.interp(z, zs, rs); lathe(STRAW, [(rr - .004, z), (rr + .014, z + .012), (rr + .014, z + .034), (rr - .004, z + .046)], n=nn, tint=(.78, .7, .45), sm=60)
        if lid: lathe(WL, [(r * 1.04, h), (r * .97, h), (r * .97, h - .03), (.001, h - .03)], n=nn, tint=np.multiply(t, .9), sm=20); bx(-r * .9, r * .9, -.05, .05, h - .03, h + .01, WL, np.multiply(t, .8))
        else: lathe(WL, [(r * 1.04, h), (r * .96, h), (r * .9, h * .85), (.001, h * .85)], n=nn, tint=np.multiply(t, .7), sm=20)
        if tap: stick((0, -r * .9, .2), (0, -r - .12, .2), .022, WL, DARK, 6, caps=True); stick((0, -r - .08, .16), (0, -r - .08, .27), .012, WL, PINE, 5, caps=True)
        if mark: k = r * 1.015; f = lambda s: (lambda u, v: A(k * math.sin(u * s / k), -k * math.cos(u * s / k) - .008, h * .55 + v * s)); kanji(mark, 0, 0, 0, r * .52, .2, .14, f(r * .52))
        cbox(-r * .85, r * .85, -r * .85, r * .85, 0, h)
def flask(o, h=.17, r=.036, t=(.92, .9, .84), band=(.2, .32, .5)): lathe(PLAIN, [(r * .8, 0), (r, h * .5), (r * .4, h * .8), (r * .56, h)], o, n=6, tint=np.array([t, t, band, t], float), sm=75)
def cupl(o, t=(.9, .88, .8), r=.032, h=.034, n=7): lathe(PLAIN, [(r * .5, 0), (r, h), (r * .88, h), (.001, h * .35)], o, n=n, tint=np.array([t, t, t, np.multiply(t, .6)], float))
def masu(o, s=.045, rz=0, t=(1.5, 1.2, .85)):
    with at(o, rz): [bx(*q, 0, s * 1.2, WL, t) for q in ((-s, s, -s, -s + .008), (-s, s, s - .008, s), (-s, -s + .008, -s, s), (s - .008, s, -s, s))]; bx(-s, s, -s, s, 0, .01, WL, t)
def masus(o, k=3, rz=0):
    """pyramid of square wooden cups"""
    with at(o, rz):
        for l in range(k):
            for i in range(k - l):
                for j in range(1 + (l == 0)): masu(((i - (k - l - 1) / 2) * .098, j * .098, l * .056))
def tray2(o, rz=0, w=.4, d=.28, t=LACQ, legs=0.):
    with at(o, rz): bx(-w / 2, w / 2, -d / 2, d / 2, legs, legs + .014, WL, t); [bx(*q, legs, legs + .034, WL, np.multiply(t, .85)) for q in ((-w / 2, w / 2, -d / 2, -d / 2 + .01), (-w / 2, w / 2, d / 2 - .01, d / 2), (-w / 2, -w / 2 + .01, -d / 2, d / 2), (w / 2 - .01, w / 2, -d / 2, d / 2))]; legs and [bx(x, x + .018, -d / 2 + .02, d / 2 - .02, 0, legs, WL, np.multiply(t, .8)) for x in (-w / 2 + .03, w / 2 - .048)]
def meal(o, rz=0, t=LACQ, food=0):
    """one tray meal: rice, soup, fish, pickles, chopsticks"""
    with at(o, rz):
        tray2((0, 0, 0), 0, .36, .3, t, .13); z = .144; [lathe(PLAIN, [(.022, 0), (.048, .04), (.043, .04), (.001, .025)], (x, y, z), n=8, tint=np.array([c, c, c, f], float)) for x, y, c, f in ((-.09, -.05, (.2, .28, .42), (1.1, 1.08, 1.02)), (.08, -.05, (.7, .14, .1), (.6, .4, .22)))]; bx(-.13, .02, .05, .11, z, z + .008, PLAIN, (.42, .52, .55)); brush_fish((-.055, .08, z + .008)); cupl((.09, .08, z), (.62, .72, .62), .03, .05); [stick((-.12, -.115 + .012 * i, z + .004), (.1, -.115 + .008 * i, z + .004), .0035, WL, PINE, 4) for i in range(2)]
def brush_fish(o, rz=0, s=.055, t=(.75, .5, .3)): 
    with at(o, rz): sweep(PLAIN, [(-s, 0, .008), (-s * .4, 0, .012), (s * .4, 0, .011), (s * .75, 0, .008), (s * 1.15, 0, .008)], ring(1, 6), scale=[.004, .016, .014, .005, .013], tint=t, sm=70)
def hearth(o, w=.9, d=.9, i=1, fish=0, hook_z=None, pot='kettle', frame=(.75, .55, .42), lever='fish'):
    """raised hearth on a closed floor: polished frame, ash combed in waves, embers; o on the floor. hook_z: height of the beam above o"""
    with at(o):
        a, b, f = w / 2, d / 2, .085
        for x0, x1, y0, y1 in ((-a - f, a + f, -b - f, -b), (-a - f, a + f, b, b + f), (-a - f, -a, -b, b), (a, a + f, -b, b)): box(x0, x1, y0, y1, 0, .1, WL, ch=.012, tint=frame, segs=1)
        n = 11; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u); R = np.hypot(X, Y); H = .035 + .035 * np.clip(1 - R, 0, 1) + .006 * np.sin(R * 22) - .02 * (R < .25); grid(PLAIN, np.stack([X * a, Y * b, H], -1), sm=70, tint=np.stack([.36 - .16 * np.exp(-(R / .3) ** 2)] * 3, -1) * (1, .97, .95))
        for q in range(4): t = q * 1.57 + .4; rod((math.cos(t) * a * .62, math.sin(t) * a * .62, .075), (math.cos(t) * .05, math.sin(t) * .05, .085), .028, WD, n=6, tint=.6)
        for q in range(7): g = rnd('em', q, *o); t = q * 2.4; r = .02 + .012 * q; bx(math.cos(t) * r * 1.3 - .022, math.cos(t) * r * 1.3 + .022, math.sin(t) * r * 1.3 - .02, math.sin(t) * r * 1.3 + .02, .05, .085 + .015 * g.random(), GP, (1, .36, .1), ao=0)
        for k in range(fish): t = .5 + k * 6.283 / max(fish, 1); c = A(math.cos(t) * .27, math.sin(t) * .27, .05); e = c + A(math.cos(t) * .05, math.sin(t) * .05, .36); stick(c, e, .005, WL, PINE, 4); p = lambda q, dx=0: c + (e - c) * q + A(-math.sin(t), math.cos(t), 0) * dx; sweep(PLAIN, [p(.3), p(.45, .02), p(.65, -.015), p(.85, .015), p(1.0, 0)], ring(1, 6), scale=[.02, .012, .03, .024, .006], tint=(.46, .27, .16), sm=70)
        zp = .2 if hook_z else .1
        if hook_z:
            stick((0, 0, hook_z), (0, 0, .95), .024, WL, (.72, .62, .4), 7, caps=True); stick((0, 0, 1.0), (0, 0, .5), .008, IRON, .5, 5)
            if lever == 'fish': y = 1.06; sweep(WL, [(-.27, 0, y), (-.2, 0, y + .02), (-.05, 0, y + .035), (.1, 0, y + .01), (.19, 0, y), (.29, 0, y + .035)], [(.022 * math.cos(q), .055 * math.sin(q)) for q in np.arange(8) / 8 * 6.283], scale=[.3, .85, 1.1, .7, .35, .95], tint=(.9, .55, .4), sm=60); [ball((-.2, s * .022, y + .02), .009, PLAIN, .08, 5, 3) for s in (-1, 1)]
            else: beam((-.17, 0, 1.02), (.17, 0, 1.07), .035, .07, WL, tint=(.9, .6, .42))
            t = np.linspace(-.6, 3.6, 7); sweep(IRON, [(.03 * math.cos(q), 0, .47 + .03 * math.sin(q)) for q in t], ring(.007, 4), tint=.5)
        else: [stick((.12 * math.cos(q), .12 * math.sin(q), .05), (.1 * math.cos(q), .1 * math.sin(q), .15), .008, IRON, .5, 4) for q in (0.5, 2.6, 4.7)]; lathe(IRON, [(.095, .145), (.12, .145), (.12, .16), (.095, .16)], n=10, tint=.5); zp = .155
        if pot == 'kettle': kettle((0, 0, zp + (0 if hook_z else 0)), .105)
        elif pot: stew((0, 0, zp), .17)
        cbox(-a - f, a + f, -b - f, b + f, -.05, .1); anchor('anchor_fire', (0, 0, .16)); anchor('anchor_steam', (0, 0, zp + .24))
def stew(o, r=.17, t=(.72, .45, .22), hang=True):
    """iron pot, soup inside"""
    with at(o):
        lathe(IRON, [(r * .55, 0), (r * .95, r * .35), (r, r * .8), (r * 1.06, r * .84), (r * .94, r * .84), (r * .9, r * .68)], n=14, tint=.5); lathe(PLAIN, [(r * .9, r * .68), (.001, r * .7)], n=14, tint=t); [ball((r * .5 * math.cos(q * 2.4), r * .5 * math.sin(q * 2.4), r * .64), .025, PLAIN, c, 6, 4) for q, c in enumerate(((1., .95, .8), (.95, .45, .15), (.35, .5, .22), (1., .95, .8)))]
        if hang: q = np.linspace(.05, math.pi - .05, 9); sweep(IRON, [(r * math.cos(a), 0, r * .8 + r * 1.1 * math.sin(a)) for a in q], ring(.007, 4), tint=.5, caps=False)
def ladle(o, rz=0, L=.4): 
    with at(o, rz): stick((0, 0, 0), (0, 0, L), .008, WL, PINE, 5); lathe(WL, [(.001, -.05), (.035, -.04), (.04, 0), (.034, 0), (.001, -.03)], (0, -.03, 0), n=8, tint=CEDAR)
def hibachi(o, r=.24, h=.27, t=(.3, .42, .52), i=None, pot=True):
    """round china brazier"""
    with at(o):
        lathe(PLAIN, [(r * .7, 0), (r * .75, .03), (r * 1.0, h * .55), (r * .98, h - .02), (r * 1.04, h), (r * .86, h), (r * .84, h - .05)], n=16, tint=np.array([np.multiply(t, k) for k in (.7, .8, 1, 1.5, 1.5, 1.2, .8)])); lathe(PLAIN, [(r * .84, h - .05), (r * .3, h - .025), (.001, h - .03)], n=16, tint=.5); [bx(x - .02, x + .02, y - .02, y + .02, h - .04, h, GP, (1, .36, .1), ao=0) for x, y in ((.02, .03), (-.04, .0), (.03, -.04))]; pot and kettle((0, 0, h + .012), .09); cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)
        if i: anchor('anchor_fire', (0, 0, h + .02)) if i == 'fire' else None
def crock(o, r=.16, h=.4, t=CLAY, cover=None, n=9):
    """earthen jar, paper or cloth tied over its mouth, or a wooden lid"""
    with at(o):
        p = [(.62, 0), (.98, .38), (1, .6), (.7, .9), (.72, 1)]; lathe(PLAIN, [(r * a, h * b) for a, b in p], n=n, tint=np.array([np.multiply(t, k) for k in (.8, 1, 1.1, 1.5, 1.4)]), sm=70); c = cover or (.95, .88, .7); lathe(PLAIN if cover is not None else WL, [(r * .8, h * .93), (r * .74, h * 1.02), (.001, h * 1.04)], n=n, tint=c); cover is not None and lathe(STRAW, [(r * .74, h * .92), (r * .8, h * .945), (r * .74, h * .97)], n=n, tint=.7); r > .14 and cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)
def sack(o, rz=0, r=.24, h=.52, t=(1.1, 1., .72), open_=None, lean=0):
    """straw rice sack standing; open_: tint of what is inside"""
    with at(o, rz, rx=lean):
        n = 12; prof = [(.7, 0), (1.02, .12), (1.06, .5), (.92, .82), (.62, .93) if open_ is None else (.96, .98), (.3, 1.05) if open_ is None else (.86, .99)]; lathe(STRAW, [(r * a, h * b) for a, b in prof], n=n, tint=t, sm=60); lathe(STRAW if open_ is None else PLAIN, [(r * (.3 if open_ is None else .86), h * (1.05 if open_ is None else .9)), (.001, h * (1.08 if open_ is None else 1.0))], n=n, tint=np.multiply(t, .8) if open_ is None else open_); [lathe(STRAW, [(r * k, h * z), (r * k + .016, h * z + .015), (r * k, h * z + .03)], n=n, tint=.6) for z, k in ((.2, 1.02), (.5, 1.05), (.78, .95))]; cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)
def bale(o, rz=0, r=.23, L=.68, t=(1.15, 1.05, .78)):
    """rice bale lying along x"""
    with at(o, rz):
        P = [(-L / 2, 0, r), (-L / 2 + .02, 0, r), (0, 0, r), (L / 2 - .02, 0, r), (L / 2, 0, r)]; sweep(STRAW, P, ring(r, 12), scale=[.82, .97, 1.03, .97, .82], tint=t, sm=60); [sweep(STRAW, [(x - .018, 0, r), (x + .018, 0, r)], ring(r * 1.05, 12), tint=.62, caps=True) for x in (-L * .3, 0, L * .3)]; cbox(-L / 2, L / 2, -r * .85, r * .85, 0, r * 1.95)
def crate(o, rz=0, w=.5, d=.4, h=.34, t=PINE, lid=False, fill=None):
    with at(o, rz):
        for k in range(2): z0, z1 = h * k / 2 + .006, h * (k + 1) / 2 - .006; [bx(*q, z0, z1, WL, np.multiply(t, .92 + .12 * k)) for q in ((-w / 2, w / 2, -d / 2, -d / 2 + .018), (-w / 2, w / 2, d / 2 - .018, d / 2), (-w / 2, -w / 2 + .018, -d / 2, d / 2), (w / 2 - .018, w / 2, -d / 2, d / 2))]
        [bx(x - .02, x + .02, -d / 2 - .014, -d / 2, 0, h, WL, np.multiply(t, .75)) for x in (-w / 2 + .05, w / 2 - .05)]; bx(-w / 2, w / 2, -d / 2, d / 2, h if lid else .02, h + .02 if lid else .035, WL, t); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h); fill and fill(h)
def stove(o, rz=0, holes=2, w=1.5, d=.68, h=.62, t=(.78, .6, .45), pots=('rice', 'soup'), i='hearth', lit=True, band=None, lamp=None):
    """clay kitchen stove; fire mouths to the front"""
    with at(o, rz):
        q = lambda z, k: np.c_[superring(w / 2 * k, d / 2 * k, 24, 4.5), np.full(24, z)]; grid(PLAIN, np.array([q(0, 1.03), q(.06, 1.), q(h - .07, .98), q(h, .93), q(h, .05)]), wrap=True, sm=50, tint=np.array([[np.multiply(t, k)] * 24 for k in (.65, .85, 1., 1.1, .8)])); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h)
        if band is not None: grid(PLAIN, np.array([q(h - .16, .9905) * [1.004, 1.01, 1], q(h - .11, .985) * [1.006, 1.012, 1]]), wrap=True, sm=50, tint=band)
        for k in range(holes):
            x = (k - (holes - 1) / 2) * w / holes; p = np.array([(-.13, 0), (.13, 0), (.13, .16), (.08, .25), (0, .28), (-.08, .25), (-.13, .16)]) + A(x, .05); poly(PLAIN, [(a, -d / 2 * 1.005 - .012, b) for a, b in p], .07, ao=0); sweep(PLAIN, [(x + a, -d / 2 - .02, .05 + b) for a, b in ((-.145, 0), (-.145, .17), (-.09, .27), (0, .305), (.09, .27), (.145, .17), (.145, 0))], [(-.018, -.018), (.018, -.018), (.018, .018), (-.018, .018)], tint=np.multiply(t, .55), sm=30)
            if lit and k == 0: [bx(x - .08 + .055 * j, x - .04 + .055 * j, -d / 2 - .03, -d / 2 - .012, .06, .1 + .03 * (j % 2), GP, (1, .4, .12), ao=0) for j in range(3)]
            [stick((x - .05 + .05 * j, -d / 2 - .26, .025 + .012 * j), (x - .03 + .03 * j, -d / 2 - .01, .06), .02, WD, .8 + .2 * j, 5, caps=True) for j in range(3)]
            with at((x, .02, h)):
                kind = pots[k] if k < len(pots) else None
                if kind == 'rice': lathe(IRON, [(.17, -.01), (.225, .03), (.225, .05), (.185, .055), (.175, .19)], n=16, tint=.55); lathe(WL, [(.2, .19), (.2, .225), (.001, .225)], n=16, tint=PINE, sm=20); [bx(-.14, .14, y - .014, y + .014, .225, .26, WL, CEDAR) for y in (-.07, .07)]
                elif kind == 'soup': stew((0, 0, 0), .2, hang=False); ladle((.09, .05, .1), 0, .36)
                elif kind == 'kettle': kettle((0, 0, 0), .13)
                elif kind == 'steamer': [cyl((0, 0, z), .19, .13, WL, np.multiply(PINE, k_), 14, (WL, PINE), sm=30) for z, k_ in ((.0, .9), (.135, 1.05))]; lathe(STRAW, [(.2, .27), (.12, .3), (.001, .33)], n=12, tint=1.)
                elif kind == 'wax': lathe(IRON, [(.17, 0), (.24, .06), (.25, .16), (.27, .165), (.24, .165), (.23, .13)], n=16, tint=.5); lathe(PLAIN, [(.23, .13), (.001, .13)], n=16, tint=(1.15, 1.02, .72))
        # lamp: number of a weak lamp instead of a fire, for a stove close to a wall (a fire always has power 1.3 and burns the plaster out)
        anchor(f'anchor_lamp_{lamp}', ((-(holes - 1) / 2) * w / holes, -d / 2 - .3, .3), radius=3.5, power=.42) if lamp else anchor('anchor_fire', ((-(holes - 1) / 2) * w / holes, -d / 2 - .12 - .42, .22)); anchor('anchor_steam', (0, 0, h + .3)); anchor('anchor_cook_1', (0, -d / 2 - .5, 0), 180, use=i)
def daikon(o, rz=0, L=.3, r=.034): 
    with at(o, rz): sweep(PLAIN, [(0, -L / 2, r), (0, -L * .2, r), (0, L * .35, r), (0, L / 2, r)], ring(1, 7), scale=[.003, r * .7, r, r * .75], tint=(1.08, 1.05, .95), sm=70); [beam((0, L / 2 - .01, r), (s * .05, L / 2 + .13, r + .02 + .02 * abs(s)), .03, .006, STRAW, ch=0, tint=(.5, .75, .35), segs=1) for s in (-1, 0, 1)]
def cabbage(o, r=.1): 
    with at(o): ball((0, 0, 0), r, PLAIN, (.62, .78, .42), 8, 5, .85); lathe(PLAIN, [(r * .6, .01), (r * 1.2, r * .7), (r * 1.25, r)], n=8, tint=(.42, .6, .3), sm=60); lathe(PLAIN, [(r * 1.25, r), (r * 1.2, r * .7), (r * .6, .01)], n=8, tint=(.42, .6, .3), sm=60)
def bskt(o, r=.2, h=.2, t=(.95, .8, .55), n=12, fill=None, k=5):
    """woven basket. fill: tint of the round things inside"""
    with at(o):
        lathe(STRAW, [(r * .78, 0), (r * .9, h * .5), (r, h), (r * 1.05, h + .012), (r * .93, h), (r * .8, h * .55), (.001, h * .55)], n=n, sm=40, tint=np.array([np.multiply(t, q) for q in (.75, .95, 1, .7, .8, .6, .6)])); fill and [ball((r * .52 * math.cos(i * 2.4) * (i > 0), r * .52 * math.sin(i * 2.4) * (i > 0), h * .5 + .03 * (i == 0)), r * .27, PLAIN, np.multiply(fill, .9 + .05 * i), 7, 5, .9) for i in range(k)]
def persimmons(p, n=7, L=.8, r=.03, t=(1.15, .3, .05)): 
    x, y, z = p; stick((x, y, z), (x, y, z - L), .003, STRAW, .8, 3)
    for i in range(n): lathe(PLAIN, [(.001, 0), (r, r * .6), (r * .95, r * 1.2), (.001, r * 1.5)], (x + .014 * (-1) ** i, y + .01 * (i % 3 - 1), z - L + i * L * .93 / n), n=5, sm=80, tint=np.multiply(t, .85 + .25 * ((i * 7) % 5) / 4))
def drops(xs, y, z, L, r, t):
    """far version of a row of strings: one knotted spindle each"""
    for i, x in enumerate(xs): h = L * (.85 + .1 * (i % 3)); lathe(PLAIN, [(.004, -h), (r, -h + .05), (r * .55, -h * .62), (r, -h * .45), (.004, 0)], (x, y, z), n=4, sm=80, tint=t)
def corn(p, seed=0, t=(1.15, .78, .2), n=5):
    """bunch of maize cobs hung by their husks"""
    x, y, z = p; g = rnd('co', seed)
    for i in range(n): a = i * 2.4; dx, dy = .045 * math.cos(a), .035 * math.sin(a); L = .19 + .03 * g.random(); beam((x, y, z), (x + dx, y + dy, z - .16), .035, .008, STRAW, ch=0, tint=(1.15, 1.1, .8), segs=1, caps=(0, 0)); lathe(PLAIN, [(.001, 0), (.02, .03), (.027, .1), (.022, L)], (x + dx, y + dy, z - .14 - L), n=5, sm=60, tint=np.multiply(t, .85 + .3 * g.random()))
def garlic(p, n=8, t=(1.05, .98, .88)): x, y, z = p; stick((x, y, z), (x, y, z - .08 - .055 * n / 2), .012, STRAW, 1.1, 5); [ball((x + .035 * (-1) ** i, y - .012 * (i % 3), z - .1 - .034 * i), .028, PLAIN, t, 6, 4) for i in range(n)]
def fishline(p0, p1, n=5, t=(.55, .5, .46)):
    """split fish drying on a pole along x"""
    a, b = A(*p0), A(*p1); stick(a, b, .014, WL, (.8, .72, .45), 5, caps=True)
    for i in range(n): c = a + (b - a) * (i + .5) / n; L = .28 + .05 * (i % 3); stick(c, c - Z * .05, .003, STRAW, .8, 4); sweep(PLAIN, [c - Z * .05, c - Z * .09, c - Z * L * .55, c - Z * L * .85, c - Z * (L + .06)], [(.045 * math.cos(q), .012 * math.sin(q)) for q in np.arange(6) / 6 * 6.283], scale=[.3, .8, 1., .35, .9], tint=np.multiply(t, .9 + .1 * (i % 3)), sm=70)


# ------------------------------------------------------------------------------------------------ altar, animals, light
def altar(o, rz=0, w=.7, h=.5, d=.3, fox=True, gold=(1.5, 1.1, .5), t=CEDAR, i=1, stand=.0, name='altar', apos=None):
    """house shrine: small roofed cabinet with open doors, rope, paper zigzags, two candles, sake, foxes. stand: height of a chest under it"""
    with at(o, rz):
        if stand: tansu((0, -d - .06, 0), 0, w + .16, d + .06, stand, 2, DARK)
        z = stand; a = w * .3; bx(-w / 2, w / 2, -d, 0, z, z + .035, WL, t); [bx(s * a - .015, s * a + .015, -d * .75, -.02, z + .035, z + h * .75, WL, t) for s in (-1, 1)]; plane(PLAIN, -a, a, z + .035, z + h * .75, -.03, tint=gold, seg=1); disc(PLAIN, 0, z + h * .42, .055, -.05, (1.6, 1.5, 1.2), 12); [poly(WL, v, np.multiply(t, .8), True) for v in ([(-w * .48, -d * .95, z + h * .72), (0, -d * .95, z + h), (0, 0, z + h), (-w * .48, 0, z + h * .72)], [(0, -d * .95, z + h), (w * .48, -d * .95, z + h * .72), (w * .48, 0, z + h * .72), (0, 0, z + h)])]
        for s in (-1, 1): at_ = at((s * a, -d * .75, z + .035), s * 68); at_.__enter__(); bx(min(0, -s * .15), max(0, -s * .15), -.008, .008, 0, h * .62, WL, np.multiply(t, 1.2)); at_.__exit__()
        q = np.linspace(-1, 1, 9); sweep(STRAW, [(w * .42 * u, -d * .97, z + h * .74 - .05 * (1 - u * u)) for u in q], ring(1, 6), scale=.012 + .016 * (1 - q ** 2), tint=1.15, sm=70); [[poly(PLAIN, [(x + .02 * (k % 2), -d - .02, zz), (x + .02 * (k % 2) + .03, -d - .02, zz), (x + .02 * (k % 2) + .03, -d - .02, zz + .035), (x + .02 * (k % 2), -d - .02, zz + .035)], 1.12, True) for k, zz in enumerate(z + h * .7 - .06 - .035 * np.arange(1, 4))] for x in (-w * .2, w * .12)]
        for s in (-1, 1): flask((s * w * .22, -d * .82, z + .035), .1, .022); candle((s * w * .42, -d * .7, z + .035), .09)
        cupl((0, -d * .85, z + .035)); fox and [foxlet((s * w * .32, -d * .42, z + .035), s * 12) for s in (-1, 1)]; anchor(f'anchor_pray_{i}', apos or (0, -d - .62, 0), 180, use=name)
def foxlet(o, rz=0, s=1., t=(1.12, 1.1, 1.05)):
    with at(o, rz, sc=s): lathe(PLAIN, [(.026, 0), (.03, .02), (.02, .07), (.012, .09)], n=7, tint=t, sm=70); ball((0, -.006, .082), .019, PLAIN, t, 6, 4); sweep(PLAIN, [(0, -.018, .098), (0, -.042, .092)], ring(1, 5), scale=[.011, .003], tint=t); [sweep(PLAIN, [(k * .011, 0, .112), (k * .014, .002, .136)], ring(1, 4), scale=[.008, .001], tint=t) for k in (-1, 1)]; sweep(PLAIN, [(0, .02, .015), (0, .045, .05), (0, .035, .095)], ring(1, 5), scale=[.008, .017, .002], tint=t); lathe(PLAIN, [(.021, .072), (.0225, .077), (.019, .082)], n=7, tint=(.85, .12, .08))
def candle(o, h=.14, r=.012, lit=True, t=(1.1, 1.05, .92), flame=.05):
    lathe(PLAIN, [(r * .85, 0), (r * 1.15, h), (.001, h)], o, n=6, tint=t); lit and lathe(GP, [(.001, h), (r * .7, h + flame * .35), (.001, h + flame)], o, n=4, sm=80, tint=(1, .75, .3), ao=0)
def birdcage(p, t=PINE, bird=(.85, .38, .14)):
    """bamboo cage hung at p, a robin inside"""
    x, y, z = p; stick((x, y, z), (x, y, z - .18), .004, STRAW, .8, 4); z -= .55
    with at((x, y, z)):
        a, b, h = .15, .12, .26; bx(-a - .01, a + .01, -b - .01, b + .01, 0, .035, WL, t); top = lambda u: h + .06 * math.cos(u * 1.57)
        for i in range(9): u = -1 + i * .25; [stick((u * a, s * b, .03), (u * a, s * b, h), .0028, WL, t, 3) for s in (-1, 1)]; sweep(WL, [(u * a, -b, h), (u * a, -b * .5, h + .08), (u * a, b * .5, h + .08), (u * a, b, h)], ring(.0028, 3), tint=t, caps=False)
        for i in range(1, 6): v = -b + i * b / 3; [stick((s * a, v, .03), (s * a, v, h), .0028, WL, t, 3) for s in (-1, 1)]
        for zz in (.14, h): [stick((-a, s * b, zz), (a, s * b, zz), .004, WL, t, 4) for s in (-1, 1)]; [stick((s * a, -b, zz), (s * a, b, zz), .004, WL, t, 4) for s in (-1, 1)]
        stick((-a, 0, .1), (a, 0, .1), .005, WL, CEDAR, 4); ball((.03, 0, .1), .03, PLAIN, (.42, .36, .28), 7, 5, 1.05); ball((.03, -.012, .11), .024, PLAIN, bird, 7, 4); ball((.03, -.012, .145), .018, PLAIN, bird, 6, 4); sweep(PLAIN, [(.03, .02, .12), (.03, .075, .095)], ring(1, 4), scale=[.014, .008], tint=(.42, .36, .28)); stick((.03, -.028, .163), (.03, -.045, .161), .004, PLAIN, .15, 4, r1=.001)
def lampstand(o, i, h=.8, power=.8, radius=6., w=.13):
    """oil lamp on a tall lacquered stand with a paper shade"""
    with at(o): bx(-.13, .13, -.13, .13, 0, .03, WD, .9); stick((0, 0, .03), (0, 0, h), .014, WD, .9, 6); lathe(GP, [(w * .75, h - .02), (w, h + .12), (w * .8, h + .27)], n=10, sm=70, tint=np.array([(.6, .42, .34), (.88, .64, .54), (.55, .37, .3)]), ao=0); [lathe(WD, [(w * k + .004, z), (w * k + .009, z + .008), (w * k + .004, z + .016)], n=10, tint=.8) for k, z in ((.75, h - .025), (.8, h + .262))]; anchor(f'anchor_lamp_{i}', (0, 0, h + .12), radius=radius, power=power); cbox(-.1, .1, -.1, .1, 0, h)
def lantern(p, r=.17, h=.4, t=(.9, .58, .46), lit=True, cord=.15, i=None, mark=None, n=12, k=5, red=False, power=.8, radius=6.5, markt=.12):
    """round paper lantern hung at p; lit or a plain paper one"""
    x, y, z = p; top = z - cord; m = GP if lit else PLAIN; pr, tn = [], []; t = (1., .22, .1) if red and lit else (.95, .22, .14) if red else t if lit else PAPER
    for j in range(k + 1):
        u = j / k; b = r * (.6 + .4 * math.sin(math.pi * (.1 + .8 * u)) ** .7); g = (.6 + .4 * math.sin(math.pi * (u * .9 + .05))) if lit else .95; pr.append((b, top - h + .02 + (h - .04) * u)); tn.append(np.multiply(t, g))
        if j < k: pr.append((b * .95, pr[-1][1] + (h - .04) / k * .5)); tn.append(np.multiply(t, g * .74))
    lathe(m, pr, (x, y, 0), n=n, sm=65, tint=np.array(tn), ao=0 if lit else .7); [cyl((x, y, q), r * .62, .028, WD, .55, 8, sm=30) for q in (top - h, top - .028)]; stick((x, y, top), (x, y, z), .004, WD, .5, 4)
    if mark: kanji(mark, 0, 0, 0, r * .62, .2, markt, lambda u, v: A(x + u * r * .5, y - math.sqrt((r * 1.01) ** 2 - (u * r * .5) ** 2) - .006, top - h * .5 + v * h * .25))
    if i: anchor(f'anchor_lamp_{i}', (x, y, top - h / 2), radius=radius, power=power, **({'color': 'red'} if red else {}))
def geta(o, rz=0, t=CEDAR, strap=(.8, .15, .1)):
    with at(o, rz): [(bx(x - .045, x + .045, -.12, .12, .035, .052, WL, t), [bx(x - .04, x + .04, y - .01, y + .01, 0, .035, WL, t) for y in (-.06, .06)], [beam((x, -.07, .055), (x + s * .035, .03, .075), .012, .008, PLAIN, ch=0, tint=strap, segs=1, caps=(0, 0)) for s in (-1, 1)]) for x in (-.07, .07)]
def boots(o, rz=0, t=(1.05, .95, .7)): 
    with at(o, rz): [(sweep(STRAW, [(x, .05, 0), (x, .05, .12), (x, .055, .24)], ring(1, 8), scale=[.055, .05, .06], tint=t, sm=60, caps=False), sweep(STRAW, [(x, .07, .035), (x, -.03, .04), (x, -.12, .03)], ring(1, 8), scale=[.045, .05, .025], tint=np.multiply(t, .9), sm=60)) for x in (-.075, .075)]
def strawhat(o, rz=0, r=.24, wall=True, t=(1.05, .95, .7)):
    with at(o, rz, rx=80 if wall else 0): lathe(STRAW, [(r, 0), (r * .52, .075), (.001, .135)], n=14, sm=45, tint=np.array([np.multiply(t, k) for k in (.85, 1, 1.1)])); lathe(STRAW, [(.001, .125), (r * .5, .066), (r, 0)], n=14, sm=45, tint=np.multiply(t, .6))
def cape(o, rz=0, w=.5, h=.75, t=(1., .9, .62)):
    """straw rain cape on a peg"""
    with at(o, rz): [grid(STRAW, np.array([[((u - .5) * w * (.35 + .65 * v ** .7), -.04 - .05 * v - .02 * math.sin(u * 9 + r), -h * (v0 + v * dv) - .03 * (v > .9) * ((round(u * 12)) % 2)) for u in np.linspace(0, 1, 13)] for v in (0, .5, 1)][::-1]), tint=np.multiply(t, .85 + .12 * r), sm=40) for r, v0, dv in ((0, .25, .75), (1, .1, .6), (2, 0, .45))]; stick((0, 0, .01), (0, -.07, .02), .01, WD, 1., 5)
def broomw(o, rz=0, lean=10):
    with at(o, rz), at((0, 0, 0), rx=-lean): stick((0, 0, .42), (0, 0, 1.4), .013, WL, PINE, 5); lathe(STRAW, [(.13, 0), (.09, .2), (.028, .42), (.02, .46)], n=9, sm=50, tint=np.array([(.8, .68, .42), (.95, .8, .5), (.95, .8, .5), (.7, .2, .12)]))
def rack_tools(o, rz=0, items=(), w=1.5, peg=1.55):
    """a peg rail with tools: saw plane adze mallet rope sickle basket pan scoop"""
    with at(o, rz):
        bx(-w / 2, w / 2, -.025, 0, peg - .03, peg + .03, WL, DARK)
        for i, k in enumerate(items):
            x = -w / 2 + (i + .5) * w / len(items); stick((x, -.02, peg), (x, -.07, peg + .01), .008, WL, PINE, 4)
            if k == 'saw': extrude(IRON, [(x - .05, peg - .4), (x + .03, peg - .42), (x + .05, peg - .12), (x - .01, peg - .12)], -.05, -.046, tint=.95); stick((x + .02, -.05, peg - .13), (x, -.05, peg + .02), .014, WL, PINE, 5)
            elif k == 'adze': stick((x, -.05, peg - .45), (x + .02, -.05, peg + .02), .014, WL, PINE, 5); beam((x + .0, -.05, peg - .45), (x - .1, -.05, peg - .42), .05, .02, IRON, ch=0, tint=.8, segs=1)
            elif k == 'mallet': stick((x, -.055, peg - .3), (x, -.055, peg + .02), .012, WL, PINE, 5); bx(x - .07, x + .07, -.09, -.02, peg - .36, peg - .28, WL, CEDAR)
            elif k == 'rope': [sweep(STRAW, [(x + r * math.cos(q), -.045 - .012 * j, peg - r + r * math.sin(q)) for q in np.linspace(1.57, 7.85, 13)], ring(.012, 5), tint=.95 + .1 * j, caps=False) for j, r in enumerate((.12, .13, .115))]
            elif k == 'sickle': stick((x, -.05, peg - .3), (x, -.05, peg + .02), .012, WL, PINE, 5); sweep(IRON, [(x + .15 * math.sin(a), -.05, peg - .45 + .15 * math.cos(a)) for a in np.linspace(0, 2., 6)], [(-.003, -.016), (.003, -.016), (.003, .016), (-.003, .016)], scale=np.linspace(1, .4, 6), tint=.95)
            elif k == 'pan': at_ = at((x, -.04, peg - .3), rx=90); at_.__enter__(); lathe(IRON, [(.001, 0), (.1, .0), (.13, .04)], n=12, tint=.55); at_.__exit__(); stick((x, -.05, peg - .18), (x, -.05, peg + .02), .008, IRON, .55, 4)
            elif k == 'scoop': ladle((x, -.05, peg - .36), 0, .38)
            elif k == 'sieve': at_ = at((x, -.03, peg - .17), rx=90); at_.__enter__(); lathe(WL, [(.15, 0), (.15, .07), (.14, .07)], n=14, tint=PINE); lathe(STRAW, [(.14, .03), (.001, .03)], n=14, tint=1.1); at_.__exit__()
            elif k == 'chisels': [(stick((x - .06 + .04 * j, -.05, peg - .22), (x - .06 + .04 * j, -.05, peg - .08), .01, WL, CEDAR, 5), bx(x - .066 + .04 * j, x - .054 + .04 * j, -.053, -.047, peg - .34, peg - .22, IRON, .95)) for j in range(4)]; bx(x - .09, x + .09, -.07, -.03, peg - .13, peg - .1, WL, DARK)
def tags(o, rz=0, n=8, w=1.4, h=.5, seed=0, t=(1.4, 1.1, .8), red=2):
    """row of wooden slips with brushed names"""
    with at(o, rz):
        bx(-w / 2 - .05, w / 2 + .05, -.03, 0, .02, .05, WL, DARK)
        for i in range(n): x = -w / 2 + (i + .5) * w / n; ww = w / n * .36; g = rnd('tg', seed, i); at_ = at((x, -.02, .02), ry=(g.random() - .5) * 5); at_.__enter__(); bx(-ww, ww, -.012, 0, -h, -.02, WL if i % 3 else PLAIN, t if i % 3 else PAPER); writing(-ww * .8, ww * .8, -h * .92, -h * .12, -.016, 1, seed * 30 + i, (.75, .12, .07) if i % 4 == red else .13, 3); at_.__exit__()
def bigtable(o, rz=0, w=1.6, d=.62, h=.33, t=CEDAR): 
    with at(o, rz): box(-w / 2, w / 2, -d / 2, d / 2, h - .045, h, WL, ch=.012, tint=t); [bx(x - .025, x + .025, -d / 2 + .06, d / 2 - .06, 0, h - .045, WL, np.multiply(t, .85)) for x in (-w / 2 + .14, w / 2 - .14)]; bx(-w / 2 + .14, w / 2 - .14, -.02, .02, .08, .12, WL, np.multiply(t, .8)); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h)
    return o[2] + h
def ladder(o, rz=0, h=2.2, w=.4, lean=12, t=PINE): 
    with at(o, rz), at((0, 0, 0), rx=-lean): [stick((s * w / 2, 0, 0), (s * w / 2 * .9, 0, h), .022, WL, t, 6, caps=True) for s in (-1, 1)]; [stick((-w / 2, 0, z), (w / 2, 0, z), .015, WL, t, 5) for z in np.arange(.3, h - .1, .33)]


# ------------------------------------------------------------------------------------------------ lighter takes on pieces of arch_houses_props.py
def andon(o, rz=0, w=.27, h=.62, i=None, power=1.):
    """standing paper lamp"""
    with at(o, rz):
        a = w / 2; z0 = .14; [bx(x * a - .012, x * a + .012, y * a - .012, y * a + .012, 0, h + .02, WD, 1.5) for x in (-1, 1) for y in (-1, 1)]; [[bx(-a, a, s * a - .008, s * a + .008, z, z + .018, WD, 1.5) for s in (-1, 1)] + [bx(s * a - .008, s * a + .008, -a, a, z, z + .018, WD, 1.5) for s in (-1, 1)] for z in (z0, z0 + (h - z0) * .5, h - .02)]
        for q in range(4):
            with at((0, 0, 0), rz=90 * q): u = np.linspace(-a, a, 3); v = np.linspace(z0, h, 4); X, ZZ = np.meshgrid(u, v); g = .45 + .55 * np.exp(-(X / a) ** 2 - ((ZZ - z0) / (h - z0) * 2 - .8) ** 2); grid(GP, np.stack([X, np.full_like(X, -a + .008), ZZ], -1), tint=g[..., None] * np.array((.9, .66, .56)), ao=0)
        poly(WD, [(-a, -a, z0), (a, -a, z0), (a, a, z0), (-a, a, z0)], 1.2); cbox(-a, a, -a, a, 0, h); i and anchor(f'anchor_lamp_{i}', (0, 0, h * .7), radius=6.5, power=power)
def mandarins(o, r=.13):
    with at(o): lathe(WL, [(.05, 0), (r * .75, .03), (r, .085), (r * .93, .085), (.001, .04)], n=10, tint=(.75, .3, .22)); [ball((x * r * 7.6, y * r * 7.6, z), .036, PLAIN, (1.12, .5, .1), 7, 4, .88) for x, y, z in ((-.055, -.02, .055), (.05, -.045, .055), (.03, .055, .055), (-.035, .06, .055), (0, .0, .1))]
def goban(o, rz=0):
    with at(o, rz):
        bx(-.21, .21, -.22, .22, .11, .26, WL, (1.5, 1.25, .85)); [bx(x, x + .05, y, y + .05, 0, .11, WL, PINE) for x in (-.18, .13) for y in (-.19, .14)]; cbox(-.21, .21, -.22, .22, 0, .26); g = rnd('go'); L = lambda a, b, c, d: poly(PLAIN, [(a, c, .2612), (b, c, .2612), (b, d, .2612), (a, d, .2612)], .1, ao=0); [(L(q - .0018, q + .0018, -.18, .18), L(-.18, .18, q - .0018, q + .0018)) for q in np.linspace(-.18, .18, 9)]
        for i in range(17): u, v = g.integers(1, 8, 2); lathe(PLAIN, [(.018, .262), (.011, .271), (.001, .272)], (-.18 + .045 * u, -.18 + .045 * v, 0), n=6, tint=.1 if i % 2 else 1.05)
        [cyl((x, .1, 0), .055, .08, WL, CEDAR, 9) for x in (-.32, .32)]
def framed(o, rz, w, h, art, t=DARK, ground=(.98, .9, .72)):
    """a painting on a panel in a wooden frame; o = lower left corner on the wall"""
    with at(o, rz): plane(PLAIN, 0, w, 0, h, -.012, tint=ground, seg=2, ao=.5); picture(art, .02, w - .02, .02, h - .02, -.018); [bx(*q, -.04, 0, *r, WL, t) for q, r in (((-.04, w + .04), (-.045, .0)), ((-.04, w + .04), (h, h + .045)), ((-.04, 0), (0, h)), ((w, w + .04), (0, h)))]
def winnow(o, rz=0, r=.3, t=(1.05, .92, .62)):
    """flat round basket hung on a wall"""
    with at(o, rz, rx=90): lathe(STRAW, [(r, .0), (r * 1.03, .05), (r * .97, .05), (r * .9, .012), (.001, .006)], n=16, sm=40, tint=np.array([np.multiply(t, k) for k in (.8, .7, .75, 1., 1.05)])); [lathe(STRAW, [(r * k, .0135 - .004 * j), (r * k - .012, .0145 - .004 * j)], n=16, tint=np.multiply(t, .62)) for j, k in enumerate((.7, .42))]
def wavecloth(o, rz=0, w=1.3, h=1.1):
    """dyed panel on a pole: white waves on deep blue, a full moon"""
    with at(o, rz):
        plane(PLAIN, -w / 2, w / 2, -h, 0, -.016, tint=(.1, .19, .45), seg=.5); stick((-w / 2 - .07, -.02, .01), (w / 2 + .07, -.02, .01), .016, WL, DARK, 6, caps=True); disc(PLAIN, w * .2, -h * .3, h * .15, -.022, (1.05, 1.06, 1.05), 18); q = np.linspace(0, 1, 9)
        for j in range(4):
            for i in range(5 + j % 2): x, z, r = -w / 2 + (i + (.5 if j % 2 == 0 else 0)) * w / 5, -h + .02 + j * .1, .125; [brush([(min(w / 2, max(-w / 2, x + r * k * math.cos(a))), z + r * k * math.sin(a) * .8) for a in q * 3.14], .018, -.021 + .001 * j - k * .001, c) for k, c in ((1, (.95, 1., 1.05)), (.62, (.45, .65, .95)))]
def fan(o, rz=0, r=.28, t=(.95, .28, .18), t2=PAPER, a0=20):
    """open paper fan on a wall, pivot at o"""
    with at(o, rz):
        n = 10; A2 = np.radians(np.linspace(a0, 180 - a0, n + 1)); P = np.array([[(k * r * math.cos(a), -.012 - .012 * (i % 2), k * r * math.sin(a)) for i, a in enumerate(A2)] for k in (.42, .8, 1.)]); grid(PLAIN, P, sm=10, tint=np.array([[t] * (n + 1), [t] * (n + 1), [t2] * (n + 1)], float), flip=True); [stick((0, -.012, 0), (k_[0], -.014, k_[2]), .004, WL, DARK, 3) for k_ in P[0][::2]]
def glyph(name, cx, cz, y, s, w=.18, t=(1., .72, .25)):
    """a raised character in light paint, for signs; kanji() can only be dark"""
    for a, b, c, d in KANJI[name]: beam((cx + a * s, y, cz + b * s), (cx + c * s, y, cz + d * s), w * s * (1 if abs(a - c) < abs(b - d) else .72), .012, PLAIN, up=(0, -1, 0), ch=0, tint=t, caps=(0, 0), sides='trl', segs=1, var=0)


def straw():
    """the straw texture is a strong yellow and lamplight makes it stronger: everything woven is cooled a little"""
    S.ops[:] = [(m, V, N, UV, tn * (.86, .8, 1.02), ao) if m == STRAW else (m, V, N, UV, tn, ao) for m, V, N, UV, tn, ao in S.ops]
def wagasa(o, rz=0, t=(.8, .15, .1), lean=11, band=(1.05, .98, .85)):
    """closed oil-paper umbrella, standing on its tip against a wall"""
    with at(o, rz), at((0, 0, 0), rx=-lean):
        n = 8 if S.lod else 20; z = np.array([.05, .1, .2, .45, .62, .68, .8, .84]); r = np.array([.012, .03, .042, .06, .068, .07, .062, .03]); a = np.arange(n) / n * 6.283; k = 1 + .16 * (-1.) ** np.arange(n) * (0 if S.lod else 1); grid(PLAIN, np.stack([r[:, None] * np.cos(a) * k, r[:, None] * np.sin(a) * k, np.repeat(z[:, None], n, 1)], -1), wrap=True, sm=20, tint=np.array([[band if j in (4, 5) else t] * n for j in range(8)], float)); stick((0, 0, 0), (0, 0, 1.08), .011, WL, PINE, 6, caps=True); lathe(WD, [(.018, .0), (.018, .06)], n=6, tint=.8)


# ------------------------------------------------------------------------------------------------ faces nobody can see
def trim(h):
    """drops what touches another surface (book on book, pot on shelf, back on wall) and undersides lower than any lens; no visible change, a fifth fewer triangles"""
    if S.lod: return
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    own = np.concatenate([np.full(len(o[1]), i) for i, o in enumerate(S.ops)])        # the two sides of a cloth are neighbours in this list: they never hide each other
    P = np.concatenate([o[1] for o in S.ops]); tree = BVHTree.FromPolygons(P.reshape(-1, 3).tolist(), np.arange(len(P) * 3).reshape(-1, 3).tolist()); n0 = len(P); out = []
    for oi, (mat, V, N, UV, tn, ao) in enumerate(S.ops):
        g = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); g = unit(g); c = V.mean(1); keep = np.ones(len(V), bool)
        fl = np.where(c[:, 2] > 3.5, 3.62, .5); keep &= ~((g[:, 2] < -.94) & (c[:, 2] < fl + .42) & (c[:, 2] > .19))
        q = HOUSE[h]
        for w, ax, sg in (('l', 0, -1), ('r', 0, 1), ('f', 1, -1), ('b', 1, 1)):
            b = np.where(c[:, 2] > 3.5, HOUSE['up'][w], q[w]) if h == 'machiya_a' else q[w]; keep &= ~((g[:, ax] * sg > .97) & (np.abs(V[:, :, ax] - np.reshape(b, (-1, 1))).max(1) < .05))
        for i in np.nonzero(keep & (ao > 0))[0]:
            hit = 0; d = Vector(g[i])
            for a in (c[i], *(V[i] * .86 + c[i] * .14)):
                p, m, k, _ = tree.ray_cast(Vector(a + g[i] * 2e-4), d, .0035)
                if p is None or m.dot(d) > -.93 or abs(own[k // 1] - oi) < 2: break
                hit += 1
            keep[i] = hit < 4
        if keep.any(): out.append((mat, V[keep], N[keep], UV[keep], tn[keep], ao))
    S.ops[:] = out; print(f'[trim] {n0} -> {sum(len(o[1]) for o in out)}')
