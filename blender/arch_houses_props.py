"""Facade elements (lattices, shoji, lanterns, noren) and everything that makes the rooms lived in. Fronts look to -y. PLAIN = tinted plaster stands for ceramic, paper, fruit."""
import math
import numpy as np
from arch_houses_kit import *

PLAIN = 'plaster_white'; FLOOR = 'wood_floor'
WARM = (1.45, 1.15, .92); RED = (1.25, .72, .55); PALE = (1.9, 1.6, 1.3)
GLOW = (1, .93, .8)


# ------------------------------------------------------------------------------------------------ facade
def lattice(x0, x1, z0, z1, y, pitch=.085, bar=.034, depth=.045, rails=(.5,), frame=.07, glow=True, tint=1., gt=GLOW, mat='wood_dark', pane=.05):
    """koshi: slender vertical bars before a warm paper pane"""
    if glow: glowpane(x0, x1, z0, z1, y + pane, gt)
    f = frame; box(x0, x1, y - .03, y + .05, z0, z0 + f, mat, tint=tint); box(x0, x1, y - .03, y + .05, z1 - f, z1, mat, tint=tint); box(x0, x0 + f, y - .03, y + .05, z0, z1, mat, tint=tint); box(x1 - f, x1, y - .03, y + .05, z0, z1, mat, tint=tint)
    n = max(2, round((x1 - x0 - 2 * f) / (pitch * (3.2 if S.lod else 1)))); w = (x1 - x0 - 2 * f) / n; bw = bar * (2 if S.lod else 1)
    g_ = rnd('lat', x0, z0, z1); brk = int(g_.integers(2, max(3, n - 1))) if not S.lod and n > 11 and g_.random() < .6 else -1; zs = z0 + f + (z1 - z0) * (.3 + .3 * g_.random())     # fifty winters: uneven wood, one bar broken
    for i in range(1, n):
        x = x0 + f + i * w; tt = np.asarray(tint, float) * (1 if S.lod else .86 + .34 * g_.random() ** 1.5); k = dict(up=(0, -1, 0), ch=0, sides='trl', tint=tt, segs=1, var=0)
        if i != brk: beam((x, y, z0 + f), (x, y, z1 - f), bw, depth, mat, caps=(0, 0), **k)
        else: beam((x, y, z0 + f), (x + .004, y, zs), bw, depth, mat, caps=(0, 1), **k); beam((x, y, zs + .13), (x, y, z1 - f), bw, depth, mat, caps=(1, 0), **k)
    for r in rails: z = z0 + (z1 - z0) * r; beam((x0 + f, y + .012, z), (x1 - f, y + .012, z), .03, .035, mat, ch=0, caps=(0, 0), tint=tint, segs=1)


def inwin(x0, x1, z0, z1, y, n=2, rows=4, cols=3):
    """the inside of a lattice window: framed shoji flush with the inner face y"""
    if S.lod: return
    plane('shoji', x0, x1, z0, z1, y - .035, back=True, ao=.4); w = (x1 - x0) / n; f = .045
    for z in (z0, z1): box(x0 - .05, x1 + .05, y - .05, y + .022, z - .035, z + .035, tint=1.1)
    for i in range(n + 1): x = x0 + i * w; box(x - .03, x + .03, y - .05, y + .012, z0, z1, tint=1.15, ch=.006)
    k = dict(ch=0, caps=(0, 0), tint=1.2, segs=1)
    if S.mid: return
    for i in range(n * cols): x = x0 + (i + .5 * 0) * w / cols; i % cols and beam((x, y - .02, z0), (x, y - .02, z1), .016, .024, up=(0, 1, 0), sides='trl', **k)
    for i in range(1, rows): z = z0 + (z1 - z0) * i / rows; beam((x0, y - .02, z), (x1, y - .02, z), .024, .016, **k)


def glowpane(x0, x1, z0, z1, y, tint=GLOW, back=False):
    """emissive paper, brighter low in the middle as if a lamp stood behind it"""
    nx, nz = (2, 2) if S.lod else (max(2, round((x1 - x0) / .35)), max(2, round((z1 - z0) / .35))); X, ZZ = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1)); u, v = (X - x0) / (x1 - x0) * 2 - 1, (ZZ - z0) / (z1 - z0); g = .4 + .6 * np.exp(-(u * 1.05) ** 2 - ((v - .4) * 1.9) ** 2); grid('glow_paper', np.stack([X, np.full_like(X, y), ZZ], -1), np.stack([X, ZZ], -1), flip=back, tint=(g[..., None] * np.array(tint)), ao=0)


def shoji(x0, x1, z0, z1, y, cols=3, rows=5, skirt=.55, both=True, glow=False, frame=.05, tint=1.2, mat='wood_dark', th=.035, gt=GLOW):
    """paper panel: frame, slim kumiko, wooden skirt. y = centre plane"""
    t = th / 2; f = frame; pm = 'glow_paper' if glow else 'shoji'
    for a, b in ((x0, x0 + f), (x1 - f, x1)): box(a, b, y - t, y + t, z0, z1, mat, tint=tint, ch=.005)
    zs = z0 + skirt if skirt else z0 + f; box(x0 + f, x1 - f, y - t, y + t, z1 - f, z1, mat, tint=tint, ch=.005); box(x0 + f, x1 - f, y - t, y + t, z0, z0 + f, mat, tint=tint, ch=.005)
    if skirt: box(x0 + f, x1 - f, y - t, y + t, zs - f, zs, mat, tint=tint, ch=.005); plane(mat, x0 + f, x1 - f, z0 + f, zs - f, y - t * .3, tint=np.multiply(tint, 1.15), rot=False); plane(mat, x0 + f, x1 - f, z0 + f, zs - f, y + t * .3, back=True, tint=np.multiply(tint, 1.15))
    if glow: glowpane(x0 + f, x1 - f, zs, z1 - f, y - .004, gt); (S.lod or not both) or plane('shoji', x0 + f, x1 - f, zs, z1 - f, y + .004, back=True, ao=.4)
    else: plane(pm, x0 + f, x1 - f, zs, z1 - f, y - .004, ao=.5); plane(pm, x0 + f, x1 - f, zs, z1 - f, y + .004, back=True, ao=.5)
    k = .016 if not S.lod else .03; sd = 'trbl' if both else 'trl'; sh = 'trbl' if both else 'tbr'; a, b, c, d = x0 + f, x1 - f, zs, z1 - f
    if S.lod: cols, rows = max(1, cols // 2), max(1, rows // 2)
    for i in range(1, cols): x = a + (b - a) * i / cols; beam((x, y, c), (x, y, d), k, th * .7, mat, up=(0, -1, 0), ch=0, caps=(0, 0), tint=tint, segs=1, sides=sd)
    for i in range(1, rows): z = c + (d - c) * i / rows; beam((a, y, z), (b, y, z), th * .7, k, mat, ch=0, caps=(0, 0), tint=tint, segs=1)


def planks(x0, x1, z0, z1, y, w=.2, t=.025, mat='wood_dark', tint=1., battens=False, back=False, ch=.006, var=.16):
    """vertical boards"""
    if S.lod: plane(mat, x0, x1, z0, z1, y - t, back=back, rot=True, tint=tint); return
    sd = 't' if S.mid else 'trl'
    n = max(1, round((x1 - x0) / w)); d = (x1 - x0) / n; s = 1 if back else -1
    for i in range(n): r = rnd('pl', x0 + i * d, y); a = x0 + i * d; yy = y + s * t * (.5 + .12 * (r.random() - .5)); beam((a + d / 2, yy, z0), (a + d / 2, yy, z1), d - .006, t, mat, up=(0, s, 0), ch=ch, caps=(0, 0), sides=sd, tint=tint, var=var, segs=1)
    if battens and not S.mid:
        for i in range(n + 1): a = x0 + i * d; beam((a, y + s * (t + .012), z0), (a, y + s * (t + .012), z1), .035, .024, mat, up=(0, s, 0), ch=0, caps=(0, 0), sides='trl', tint=tint, segs=1)


def chochin(p, r=.16, h=.42, tint=(1, .8, .55), text=True, cord=.12, anchor_i=None, squash=1.):
    """paper lantern hanging from p"""
    x, y, z = p; n = 2 if S.lod else 4 if S.mid else 7; top = z - cord; pr, tn = [], []
    for i in range(n + 1):
        t = i / n; zz = top - h + .03 + (h - .06) * t; b = r * (.62 + .38 * math.sin(math.pi * (.12 + .76 * t)) ** .7) * squash; g = .62 + .38 * math.sin(math.pi * (t * .9 + .02)); pr.append((b, zz)); tn.append(np.array(tint) * g)
        if i < n and not S.lod: pr.append((b * .955 + .0, zz + (h - .06) / n * .5)); tn.append(np.array(tint) * g * .72)
    lathe('glow_paper', pr, (x, y, 0), n=14, sm=65, tint=np.array(tn), ao=0)
    for a, b in ((top - h, top - h + .035), (top - .035, top)): lathe('wood_dark', [(.001, a), (r * .66, a), (r * .68, b), (.001, b)], (x, y, 0), n=12, sm=30, tint=.55)
    if not S.lod:
        rod((x, y, top), (x, y, z), .006, 'wood_dark', n=4, tint=.5, caps=False)
        if text:     # a brushed mark on the front
            k = r * 1.01 * squash; kanji('yama', 0, 0, 0, r * .6, .2, .3, lambda u, v: A(x + u * r * .5, y - math.sqrt(k * k - (u * r * .5) ** 2) - .003, top - h * .5 + v * h * .24))
    if anchor_i: anchor(f'anchor_lamp_{anchor_i}', (x, y - r - .06, top - h / 2), radius=6, power=.8)


def noren(x0, x1, z0, z1, y, n=3, mat='fabric_indigo', mark=True, tint=1.3, hem=.0):
    """split curtain on a pole, with a white crest on every other panel"""
    rod((x0 - .12, y, z1), (x1 + .12, y, z1), .018, 'wood_dark', n=6, tint=1.3); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w; nx, nz = (2, 1) if S.lod else (10, 5); u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); ph = i * 2.1; yy = y - .022 + (.018 + .035 * (1 - v)) * np.sin(u * 6.28 * 1.5 + ph) * (1 - v * .7) - .03 * (1 - v) * math.sin(i * 1.7 + 1); P = np.stack([a + .012 + u * (w - .024), yy, z0 + v * (z1 - z0) + .012 * np.sin(u * 5 + i) * (1 - v)], -1); uv = P[..., [0, 2]]; tn = np.ones((*u.shape, 3)) * tint * (.8 + .2 * v[..., None]); grid(mat, P, uv, tint=tn, sm=80); grid(mat, P + A(0, .006, 0), uv, flip=True, tint=tn * .8, sm=80)
        if mark and not S.lod and not S.mid:   # crest: ring and three bars, drawn following the cloth
            cx, cz, R = .5, .42, min(w, z1 - z0) * .27
            def on(px, pz): uu = np.clip(px, 0, 1) * nx; vv = np.clip(pz, 0, 1) * nz; i0, j0 = min(int(uu), nx - 1), min(int(vv), nz - 1); fu, fv = uu - i0, vv - j0; q = (P[j0, i0] * (1 - fu) + P[j0, i0 + 1] * fu) * (1 - fv) + (P[j0 + 1, i0] * (1 - fu) + P[j0 + 1, i0 + 1] * fu) * fv; return q - A(0, .006, 0)
            def strip(pts, wd): pts = np.array(pts); d = unit(np.gradient(pts, axis=0)); nn = np.stack([-d[:, 1], d[:, 0]], 1) * wd / 2; f = lambda q: on(cx + q[0] / w, cz + q[1] / (z1 - z0)); grid(PLAIN, np.array([[f(q - m), f(q + m)] for q, m in zip(pts, nn)])[:, ::-1], sm=80, ao=.4)
            t = np.linspace(0, 2 * math.pi, 21); strip([(R * math.cos(a_), R * math.sin(a_)) for a_ in t[::-1]], R * .16)
            if i % 2: [strip([(-R * .55, k * R * .38), (0, k * R * .38), (R * .55, k * R * .38)], R * .17) for k in (-1, 0, 1)]
            else: [strip([(R * .12 * math.cos(b), R * .12 * math.sin(b)), (R * .4 * math.cos(b), R * .4 * math.sin(b)), (R * .68 * math.cos(b), R * .68 * math.sin(b))], R * .3) for b in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189)]


def plinth(x0, x1, y0, y1, z, depth=.65, snow=True, seed=0, skip=()):
    """field-stone footing: a ring of squared stones round a hidden core, top at z"""
    box(x0 + .05, x1 - .05, y0 + .05, y1 - .05, -depth, z - .015, 'stone_block', ch=0, tint=.8); cbox(x0, x1, y0, y1, -depth, z)
    if S.lod: return
    for L, o, rz, i in ((x1 - x0, ((x0 + x1) / 2, y0, 0), 0, 0), (y1 - y0, (x1, (y0 + y1) / 2, 0), 90, 1), (x1 - x0, ((x0 + x1) / 2, y1, 0), 180, 2), (y1 - y0, (x0, (y0 + y1) / 2, 0), -90, 3)):
        with at(o, rz):
            r = rnd('pli', i, seed); x = -L / 2
            while x < L / 2 - .05:
                w = .42 + r.random() * .4; w = L / 2 - x if L / 2 - x - w < .3 else w; j = r.random() * .025; box(x + .008, x + w - .008, -.012 - j, .3, -.35, z - r.random() * .012, 'stone_block', ch=.025, tint=.85 + r.random() * .3); x += w


def step_stone(x, y, w, d, z0, z1, snow=.05, seed=0): box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1, 'stone_block', col=False, ch=.035, tint=1.05); cbox(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, z1 + snow * .5); snow and mound(x - w / 2 + .03, x + w / 2 - .03, y - d / 2 + .03, y + d / 2 - .03, z1, snow, seed)


def deck(x0, x1, y0, y1, z, along='x', w=.16, t=.05, tint=1., mat='wood_dark', seed=0):
    """floor boards with shadow gaps"""
    if S.lod: flat(mat, x0, x1, y0, y1, z, tint=tint, rot=along == 'y'); return
    if along == 'x': n = max(1, round((y1 - y0) / w)); d = (y1 - y0) / n; [box(x0, x1, y0 + i * d + .003, y0 + (i + 1) * d - .003, z - t, z, mat, ch=.005, tint=tint, var=.14) for i in range(n)]
    else: n = max(1, round((x1 - x0) / w)); d = (x1 - x0) / n; [box(x0 + i * d + .003, x0 + (i + 1) * d - .003, y0, y1, z - t, z, mat, ch=.005, tint=tint, var=.14) for i in range(n)]


def boards(x0, x1, y0, y1, z, along='x', w=.24, mat=FLOOR, tint=1., seed=0):
    """interior floor: flat planks as slightly tinted strips (cheap, clean)"""
    if S.lod or S.mid: flat(mat, x0, x1, y0, y1, z, tint=tint, rot=along == 'y'); return
    flat(mat, x0, x1, y0, y1, z - .007, tint=.22, ao=.3, rot=along == 'y'); L, W = (x1 - x0, y1 - y0) if along == 'x' else (y1 - y0, x1 - x0); n = max(1, round(W / w)); d = W / n     # dark bed: no light through the joints
    for i in range(n):
        r = rnd('bo', x0, y0, i, seed); a, b, g = i * d + .003, (i + 1) * d - .003, max(2, round(L / .8)); s = np.linspace(0, L, g + 1); o = r.random() * 2; P = np.array([[(x0 + q, y0 + c, z - .004) if along == 'x' else (x0 + c, y0 + q, z - .004) for q in s] for c in (a, a + .006, b - .006, b)]); P[1:3, :, 2] = z; uv = np.array([[(q + o, c + o) for q in s] for c in (a, a + .006, b - .006, b)]); grid(mat, P, uv, flip=along == 'y', tint=shade(tint, r, .13), sm=60)


def tatami(x0, x1, y0, y1, z, heri='fabric_indigo', heri_tint=.55, t=.05):
    """mats of about .9 x 1.8 in alternating directions with cloth borders"""
    if S.lod or S.mid: flat('tatami', x0, x1, y0, y1, z, tint=(1.15, 1., .88)); return
    nx, ny = max(2, round((x1 - x0) / .9)), max(2, round((y1 - y0) / .9)); a, b = (x1 - x0) / nx, (y1 - y0) / ny; done = set()
    def mat_(i, j, w, h):
        X0, Y0, X1, Y1 = x0 + i * a + .004, y0 + j * b + .004, x0 + (i + w) * a - .004, y0 + (j + h) * b - .004; lng = w >= h; e = .035; g = 4; r = rnd('ta', i, j); tn = (.95 + .1 * r.random()) * np.array((1.2, 1.04, .9)); q = lambda u0, u1, v0, v1, m, tt, zz: flat(m, u0, u1, v0, v1, zz, tint=tt, seg=.45, rot=not lng)
        if lng: q(X0, X1, Y0 + e, Y1 - e, 'tatami', tn, z); q(X0, X1, Y0, Y0 + e, heri, heri_tint, z + .003); q(X0, X1, Y1 - e, Y1, heri, heri_tint, z + .003)
        else: q(X0 + e, X1 - e, Y0, Y1, 'tatami', tn, z); q(X0, X0 + e, Y0, Y1, heri, heri_tint, z + .003); q(X1 - e, X1, Y0, Y1, heri, heri_tint, z + .003)
    for j in range(ny):
        for i in range(nx):
            if (i, j) in done: continue
            hz = ((i // 2 + j) % 3 != 0); w, h = (2, 1) if hz else (1, 2)
            if i + w > nx or (i + w - 1, j) in done: w, h = 1, 2
            if j + h > ny or (i, j + h - 1) in done: w, h = (2, 1) if i + 1 < nx and (i + 1, j) not in done else (1, 1)
            for u in range(w): [done.add((i + u, j + v)) for v in range(h)]
            mat_(i, j, w, h)
    box(x0, x1, y0, y1, z - t, z - .006, 'tatami', ch=0, tint=.5)


# ------------------------------------------------------------------------------------------------ furniture (LOD0 only; origin on the floor, front to -y)
def superring(a, b, n, p=4., wave=0., seed=0, k=9):
    t = np.arange(n) / n * 2 * math.pi; c, s = np.cos(t), np.sin(t); r = (np.abs(c) ** p + np.abs(s) ** p) ** (-1 / p); w = 1 + wave * (np.sin(k * t + seed) + .6 * np.sin((k * 2 + 1) * t + seed * 2)); return np.stack([a * r * c * w, b * r * s * w], 1)


def kotatsu(o, rz=0, s=1.15, mat='fabric_kotatsu'):
    with at(o, rz):
        h = .4; a = s / 2; n = 72; R = []
        for z, k, w in ((h, .96, 0), (h + .008, 1.0, 0), (h - .015, 1.035, .002), (h - .08, 1.06, .006), (h - .2, 1.13, .016), (.13, 1.27, .03), (.06, 1.45, .035), (.03, 1.66, .035), (.014, 1.85, .03), (.0, 1.87, .03)): q = superring(a * k, a * k, n, 5 if z > .2 else 3.6, w, 1); R.append(np.c_[q, z + (.012 * np.sin(np.arange(n) / n * 6.283 * 9 + 1) * (z < .1) * (z > .01))])
        R = np.array(R); t = np.r_[np.arange(n), n] / n * 2 * math.pi; rad = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]; P = R; uv = np.empty((len(R), n + 1, 2)); fl = np.concatenate([R, R[:, :1]], 1); d = fl[..., :2] / (np.linalg.norm(fl[..., :2], axis=-1, keepdims=True)); uv[...] = fl[0][None, :, :2] + d * rad[:, None, None]; grid(mat, P[::-1], uv[::-1], wrap=True, sm=80, tint=1.25)
        with at((0, 0, h)): V = [(-a, -a, .012), (a, -a, .012), (a, a, .012), (-a, a, .012)]; box(-a * 1.02, a * 1.02, -a * 1.02, a * 1.02, .01, .05, FLOOR, ch=.012, tint=(1.1, .62, .5)); box(-a * .9, a * .9, -a * .9, a * .9, .05, .053, FLOOR, ch=.002, tint=(1.0, .55, .43))
        cbox(-a * 1.05, a * 1.05, -a * 1.05, a * 1.05, -.05, h + .05); return o[2] + h + .053


def zabuton(o, rz=0, s=.58, mat='fabric_kotatsu', tint=1.2, h=.11):
    with at(o, rz):
        u = np.sin(np.linspace(-1, 1, 9) * math.pi / 2); X, Y = np.meshgrid(u, u); e = np.clip((1 - X ** 4) * (1 - Y ** 4), 0, 1); k = 1 - .06 * (1 - np.abs(X * Y)) * np.maximum(np.abs(X), np.abs(Y)) ** 6; x, y = X * s / 2 * k, Y * s / 2 * k; f = e ** .42; dim = .02 * np.exp(-(X ** 2 + Y ** 2) * 30); uv = np.stack([x, y], -1)
        grid(mat, np.stack([x, y, h * .4 + h * .6 * f - dim], -1), uv, sm=80, tint=tint); grid(mat, np.stack([x, y, h * .4 - h * .4 * f], -1), uv, flip=True, sm=80, tint=tint)


def andon(o, rz=0, w=.27, h=.62, i=None, power=1.):
    """standing paper lamp of ref 13"""
    with at(o, rz):
        a = w / 2; z0 = .16
        for sx in (-1, 1):
            for sy in (-1, 1): box(sx * a - .013, sx * a + .013, sy * a - .013, sy * a + .013, 0, h + .02, 'wood_dark', ch=.004, tint=1.6)
        for z in (.05, z0 - .02, h - .02):
            for sx in (-1, 1): box(sx * a - .01, sx * a + .01, -a, a, z, z + .022, 'wood_dark', ch=.004, tint=1.6); box(-a, a, sx * a - .01, sx * a + .01, z, z + .022, 'wood_dark', ch=.004, tint=1.6)
        for z in (z0 + (h - z0) * .34, z0 + (h - z0) * .67):
            for sx in (-1, 1): box(sx * a - .004, sx * a + .004, -a, a, z, z + .008, 'wood_dark', ch=0, tint=1.6); box(-a, a, sx * a - .004, sx * a + .004, z, z + .008, 'wood_dark', ch=0, tint=1.6)
        for q in range(4):
            with at((0, 0, 0), rz=90 * q): glowpane(-a, a, z0, h - .02, -a + .008, (1, .9, .7))
        flat('wood_dark', -a, a, -a, a, z0 - .005, tint=1.2); flat('glow_paper', -a + .02, a - .02, -a + .02, a - .02, h - .05, tint=.6, ao=0); cbox(-a, a, -a, a, 0, h)
        if i: anchor(f'anchor_lamp_{i}', (0, 0, h * .7), radius=6.5, power=power)


def cup(o, tint=(.62, .72, .62), r=.045, h=.085, saucer=True):
    with at(o):
        if saucer: lathe('wood_dark', [(.001, 0), (r * 1.3, .0), (r * 1.6, .012), (r * 1.5, .016), (.001, .01)], n=9, tint=1.6)
        lathe(PLAIN, [(r * .6, .012), (r * .9, .025), (r * 1.02, h), (r * .92, h), (.001, .045)], n=9, tint=np.r_[[tint] * 4, [np.multiply(tint, .5)]])


def mandarins(o, r=.13):
    with at(o):
        lathe('wood_dark', [(.05, 0), (.05, .015), (r * .75, .03), (r, .085), (r * .95, .09), (r * .7, .045), (.001, .03)], n=20, tint=(1.7, .9, .7))
        for x, y, z in ((-.055, -.02, .075), (.05, -.045, .075), (.03, .055, .075), (-.035, .06, .075), (0, .0, .125), (.075, .01, .085)): b = .036; t = np.linspace(-1, 1, 6) * math.pi / 2; lathe(PLAIN, [(max(b * math.cos(a), .001), b * .86 * math.sin(a) + b) for a in t], (x, y, z - .02), n=10, sm=80, tint=(1.12, .5, .1)); lathe('tatami', [(.006, 0), (.002, .006)], (x, y, z + b * 1.68 - .02), n=5, tint=(.4, .6, .25))


def branch(p, d, L, r, seed, depth=0, blossom=True, col=(1.0, .42, .5)):
    """plum twig with blossoms and buds"""
    g = rnd('br', seed, depth); d = unit(A(*d)); pts = [A(*p)]
    for i in range(3): d = unit(d + (g.random(3) - .5) * .45 + A(0, 0, .06)); pts.append(pts[-1] + d * L / 3)
    sweep('wood_dark', pts, ring(1, 4), scale=np.linspace(r, r * .45, 4), sm=80, tint=.8, caps=False)
    if depth < 2:
        for i in (1, 2, 3)[:3 - depth]: e = unit(d + (g.random(3) - .5) * 1.7); branch(pts[i], e, L * (.5 + .2 * g.random()), r * .55, seed * 7 + i, depth + 1, blossom, col)
    if blossom:
        for i in range(1, 4):
            for _ in range(1 if depth else (i > 2)): c = pts[i] + (g.random(3) - .5) * .012; flower(c, .016 + .008 * g.random(), g, col if g.random() < .72 else (1.05, .98, .95))


def flower(c, r, g, col):
    n = unit(g.random(3) - .5 + A(0, -.35, .2)); t = unit(np.cross(n, A(.3, .2, 1))); b = np.cross(n, t); V = [c + n * r * .1]; T = []
    for k in range(5): a = k * 1.2566; V += [c + (t * math.cos(a + q) + b * math.sin(a + q)) * r + n * r * .35 for q in (-.55, .55)]; m = 1 + 2 * k; T += [(0, m, m + 1)]
    T = np.array(T); tn = np.r_[[np.multiply(col, .55)], [col] * 10]; add(PLAIN, V, np.r_[T, T[:, ::-1]], sm=30, tint=tn, ao=.3)


def vase(o, h=.3, r=.085, tint=(.42, .46, .38), twigs=4, seed=1, col=(1., .3, .34)):
    with at(o):
        p = [(.55, 0), (.6, .03), (.92, .3), (1, .55), (.85, .78), (.5, .9), (.46, .94), (.6, 1), (.5, 1), (.4, .93), (.01, .9)]; lathe(PLAIN, [(r * a, h * b) for a, b in p], n=18, tint=np.array([np.multiply(tint, .8 + .4 * (.5 + .5 * math.sin(i * 2.2))) for i in range(len(p))]))
        for i in range(twigs): a = i * 6.283 / max(twigs, 1) + .5; branch((0, 0, h * .9), (math.cos(a) * 1.0, math.sin(a) * .3, .95), .42 + .08 * (i % 3), .007, seed * 10 + i, col=col)


def cabinet(o, rz=0, w=1.15, d=.4, h=.78, doors=2, legs=.16, tint=(1.5, .95, .68), col=True):
    """low chest with panelled doors and round knobs (ref 13)"""
    with at(o, rz):
        a = w / 2; box(-a, a, 0, d, legs, h - .03, FLOOR, ch=.008, tint=tint); box(-a - .04, a + .04, -.04, d + .01, h - .03, h, FLOOR, ch=.01, tint=np.multiply(tint, .9))
        for i in range(doors): x0, x1 = -a + .03 + i * (w - .06) / doors, -a + .03 + (i + 1) * (w - .06) / doors; box(x0 + .008, x1 - .008, -.014, .0, legs + .035, h - .06, FLOOR, ch=.006, tint=np.multiply(tint, 1.08)); s = 1 if i % 2 == 0 else -1; kx = (x1 - .05) if s > 0 else (x0 + .05); at_ = at((kx, -.014, (legs + h) / 2), rx=90); at_.__enter__(); lathe(PLAIN, [(.008, 0), (.008, .012), (.016, .016), (.012, .026), (.001, .028)], n=8, tint=(.95, .75, .4)); at_.__exit__()
        for x in (-a + .02, a - .07):
            for y in (.0, d - .05): box(x, x + .05, y, y + .05, 0, legs, FLOOR, ch=.006, tint=tint)
        box(-a + .02, a - .02, .0, d, .03, .06, FLOOR, ch=.006, tint=tint); col and cbox(-a - .02, a + .02, -.03, d, 0, h)


def tansu(o, rz=0, w=.95, d=.42, h=1.1, rows=4, tint=(1.35, .82, .6)):
    """drawer chest with dark iron corners and ring pulls"""
    IR = (.55, .55, .6)
    with at(o, rz):
        a = w / 2; box(-a, a, 0, d, 0, h, FLOOR, ch=.01, tint=tint, col=True); g = (h - .1) / rows
        for i in range(rows):
            n = 2 if i % 2 == 0 else 1
            for k in range(n):
                x0, x1 = -a + .035 + k * (w - .07) / n, -a + .035 + (k + 1) * (w - .07) / n; z = .05 + i * g; box(x0 + .006, x1 - .006, -.013, 0, z + .008, z + g - .008, FLOOR, ch=.005, tint=np.multiply(tint, 1.12)); c = (x0 + x1) / 2; m = z + g / 2; box(c - .05, c + .05, -.018, -.012, m - .022, m + .022, 'tile_roof', ch=0, tint=IR); beam((c - .035, -.03, m - .012), (c + .035, -.03, m - .012), .01, .01, 'tile_roof', ch=0, tint=IR, segs=1)
        for sx in (-1, 1):
            for z in (.0, h - .09): box(sx * a - .05 if sx > 0 else sx * a - .004, sx * a + .004 if sx > 0 else sx * a + .05, -.006, .06, z, z + .09, 'tile_roof', ch=0, tint=IR)


def nagamochi(o, rz=0, w=1.1, d=.5, h=.5, tint=(1.2, .85, .65)):
    """travelling chest with a lid and iron bands"""
    with at(o, rz):
        a = w / 2; box(-a, a, -d / 2, d / 2, .03, h - .09, FLOOR, ch=.01, tint=tint); box(-a - .02, a + .02, -d / 2 - .02, d / 2 + .02, h - .09, h, FLOOR, ch=.012, tint=np.multiply(tint, .92)); cbox(-a, a, -d / 2, d / 2, 0, h)
        for x in (-a * .62, a * .62): box(x - .022, x + .022, -d / 2 - .026, d / 2 + .026, .03, h + .005, 'tile_roof', ch=0, tint=.6)
        box(-.05, .05, -d / 2 - .03, -d / 2, h - .16, h - .06, 'tile_roof', ch=.004, tint=.7)


def jar(o, r=.16, h=.4, tint=(.5, .32, .22), lid=True, rope=False):
    with at(o):
        p = [(.62, 0), (.72, .04), (.98, .35), (1, .6), (.8, .85), (.6, .92), (.68, 1), (.5, 1)]; lathe(PLAIN, [(r * a, h * b) for a, b in p], n=12, tint=np.array([np.multiply(tint, 1. if b < .55 else 1.5) for a, b in p]))
        if lid: lathe(FLOOR, [(.001, h), (r * .72, h), (r * .72, h + .025), (.02, h + .03), (.02, h + .05), (.001, h + .052)], n=12, tint=1.2)
        else: lathe(PLAIN, [(r * .55, h * .93), (.001, h * .93)][::-1], n=12, tint=.12)


def bottle(o, h=.26, r=.045, tint=(.9, .88, .8)): lathe(PLAIN, [(r * .8, 0), (r, .02), (r, h * .5), (r * .42, h * .74), (r * .5, h), (.001, h)], o, n=10, tint=tint)
def bowl(o, r=.07, tint=(.7, .3, .25), n=1): [lathe(PLAIN, [(r * .45, 0), (r * .45, .012), (r * .9, .035), (r, .055)] + ([(r * .9, .05), (.001, .02)] if i == n - 1 else []), A(*o) + A(0, 0, i * .022), n=9, tint=tint) for i in range(n)]


def kettle(o, r=.11, hang=True):
    """tetsubin of cast iron"""
    IR = (.5, .5, .55)
    with at(o):
        lathe('tile_roof', [(r * .6, 0), (r * .95, .04), (r, .08), (r * .85, .13), (r * .45, .155), (.001, .16)], n=18, tint=IR); lathe('tile_roof', [(.018, .155), (.012, .17), (.02, .185), (.001, .19)], n=8, tint=IR); sweep('tile_roof', [(r * .85, 0, .09), (r * 1.25, 0, .12), (r * 1.45, 0, .155)], ring(1, 7), scale=[.022, .017, .012], tint=IR)
        t = np.linspace(.15, math.pi - .15, 9); sweep('tile_roof', [(r * .85 * math.cos(a), 0, .13 + r * 1.3 * math.sin(a)) for a in t], ring(.007, 6), tint=IR)


def irori(o, w=1.15, d=1.15, hook_z=3., i=1):
    """sunken hearth with ash, embers, a kettle on an adjustable hook"""
    with at(o):
        a, b = w / 2, d / 2; f = .1
        for x0, x1, y0, y1 in ((-a - f, a + f, -b - f, -b), (-a - f, a + f, b, b + f), (-a - f, -a, -b, b), (a, a + f, -b, b)): box(x0, x1, y0, y1, -.04, .055, 'wood_dark', ch=.014, tint=1.5)
        n = 13; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u); H = -.045 + .035 * np.clip(1 - np.hypot(X, Y), 0, 1) + .012 * wob(X * 6, Y * 6, 4); H = np.where(np.hypot(X, Y) < .32, H - .02, H); grid(PLAIN, np.stack([X * a, Y * b, H], -1), sm=70, tint=(.5, .49, .47))
        for q in range(5): t = q * 1.2566 + .3; rod((math.cos(t) * .34, math.sin(t) * .34, .015), (math.cos(t) * .05, math.sin(t) * .05, .05), .035, 'wood_dark', n=7, tint=.6)
        for q in range(9): g = rnd('em', q); t = q * 2.4; r = .03 + .012 * q; box(math.cos(t) * r * 1.4 - .025, math.cos(t) * r * 1.4 + .025, math.sin(t) * r * 1.4 - .02, math.sin(t) * r * 1.4 + .02, -.035, .02 + .015 * g.random(), 'glow_paper', ch=.006, tint=(1, .36, .1), ao=0)
        rod((0, 0, hook_z), (0, 0, .82), .02, 'wood_dark', n=8, tint=1.1); rod((0, 0, .95), (0, 0, .5), .009, 'tile_roof', n=5, tint=.5); beam((-.16, 0, 1.02), (.16, 0, 1.06), .035, .07, 'wood_dark', tint=1.2)    # fish-shaped lever simplified as a bar
        t = np.linspace(-.6, 3.6, 8); sweep('tile_roof', [(.03 * math.cos(q), 0, .47 + .03 * math.sin(q)) for q in t], ring(.007, 5), tint=.5); kettle((0, 0, .195)); cbox(-a - f, a + f, -b - f, b + f, -.1, .05); anchor('anchor_fire', (0, 0, .06)); S.fire = 1


def kamado(o, rz=0, w=1.5, d=.7, h=.68):
    """clay stove with two fire mouths, a rice pot and a kettle"""
    with at(o, rz):
        CL = (.72, .55, .42); q = lambda z, k: np.c_[superring(w / 2 * k, d / 2 * k, 40, 4.), np.full(40, z)]; R = np.array([q(0, 1.02), q(.04, 1.02), q(h * .5, 1.), q(h - .06, .97), q(h - .015, .94), q(h, .88), q(h, .05)]); grid(PLAIN, R, wrap=True, sm=60, tint=CL); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h)
        for x in (-w * .24, w * .24):
            p = np.array([(-.13, 0), (.13, 0), (.13, .16), (.09, .24), (0, .27), (-.09, .24), (-.13, .16)]) + A(x, .06); extrude('wood_dark', p, -d / 2 - .012, -d / 2 + .1, tint=.18); [box(x - .1 + .06 * k, x - .06 + .06 * k, -d / 2 - .2, -d / 2 + .02, .06, .1 + .01 * k, 'wood_dark', ch=.008, tint=1.1) for k in range(3)]
        lathe('tile_roof', [(.16, h - .02), (.21, h + .02), (.21, h + .035), (.17, h + .04), (.16, h + .17), (.001, h + .17)], (-w * .24, 0, 0), n=20, tint=.55); lathe(FLOOR, [(.18, h + .165), (.18, h + .2), (.001, h + .2)], (-w * .24, 0, 0), n=20, tint=1.4, sm=20); [box(-w * .24 - .13, -w * .24 + .13, y - .015, y + .015, h + .2, h + .24, FLOOR, ch=.005, tint=1.2) for y in (-.07, .07)]
        kettle((w * .24, 0, h), .13)


def shelf(o, rz=0, w=1.4, d=.28, levels=(.0, .38, .74), h=1.05, fill=True, tint=1.4, seed=0, back=True):
    """open shelves with crockery"""
    with at(o, rz):
        a = w / 2; [box(x, x + .035, 0, d, 0, h, FLOOR, ch=.006, tint=tint) for x in (-a, a - .035)]; back and box(-a, a, d - .015, d, 0, h, FLOOR, ch=0, tint=np.multiply(tint, .7)); box(-a - .02, a + .02, -.01, d, h - .03, h, FLOOR, ch=.006, tint=tint); cbox(-a, a, 0, d, 0, h); g = rnd('sh', seed)
        for l in levels:
            box(-a + .035, a - .035, 0, d - .01, l + .02, l + .045, FLOOR, ch=.005, tint=tint); x = -a + .15
            while fill and x < a - .12:
                k = g.integers(0, 6); z = l + .045; y = d * .48
                if k == 0: bowl((x, y, z), .075, [(.75, .22, .16), (.85, .85, .8), (.25, .3, .38)][g.integers(0, 3)], int(g.integers(2, 5))); x += .2
                elif k == 1: bottle((x, y, z), .22 + .05 * g.random(), .045, [(.9, .88, .8), (.35, .24, .18), (.45, .55, .55)][g.integers(0, 3)]); x += .13
                elif k == 2: jar((x + .03, y, z), .1, .2, [(.5, .32, .22), (.4, .46, .42), (.75, .68, .55)][g.integers(0, 3)]); x += .27
                elif k == 3: [cup((x + .1 * i, y + .03 * (i % 2), z - .01), [(.62, .72, .62), (.8, .78, .7)][i % 2], .036, .07, False) for i in range(2)]; x += .24
                elif k == 4: box(x - .05, x + .12, y - .08, y + .09, z, z + .12, FLOOR, ch=.006, tint=(1.7, 1.3, .9)); x += .22
                else: x += .1


def scroll(o, rz=0, w=.42, h=1.35, art='enso', mat='fabric_indigo'):
    """hanging scroll on a wall (front to -y), top centre at o"""
    with at(o, rz):
        a = w / 2; P = lambda x0, x1, z0, z1, y, m, t: plane(m, x0, x1, z0, z1, y, tint=t, ao=.5); P(-a, a, -h, 0, -.012, mat, 1.5 if mat != 'fabric_kotatsu' else .9); P(-a * .8, a * .8, -h * .84, -h * .17, -.015, PLAIN, (1.05, 1., .88)); rod((-a - .03, -.015, -h), (a + .03, -.015, -h), .017, 'wood_dark', n=8, tint=.8); rod((-a, -.012, 0), (a, -.012, 0), .009, 'wood_dark', n=6); beam((-a * .6, -.01, 0), (0, -.01, .12), .004, .004, 'wood_dark', ch=0); beam((a * .6, -.01, 0), (0, -.01, .12), .004, .004, 'wood_dark', ch=0); c = -h * .47; r = a * .5
        def stroke(p, wd, tint=.22, m='wood_dark'): p = np.asarray(p, float); d = unit(np.gradient(p, axis=0)); nn = np.stack([-d[:, 1], d[:, 0]], 1) * np.asarray(wd).reshape(-1, 1) / 2; V = np.stack([p - nn, p + nn], 1); grid(m, np.stack([V[..., 0], np.full(V.shape[:2], -.018), V[..., 1]], -1), flip=True, sm=80, tint=tint, ao=0)
        if art == 'enso': t = np.linspace(2.0, 2.0 - 5.7, 26); stroke(np.stack([r * np.cos(t), c + r * np.sin(t)], 1), np.linspace(.05, .012, 26) * w / .42); 
        elif art == 'bamboo':
            for x, b in ((-.03, .02), (.05, -.03)): stroke([(x + b * k, c - .3 + .15 * k) for k in range(5)], [.02] * 5, .3)
            for k in range(11): g = rnd('bl', k); x, z = (.05 * (k % 3) - .04), c - .12 + .035 * k; e = -1 if k % 2 else 1; stroke([(x, z), (x + e * .045, z - .012), (x + e * .1, z - .05)], [.004, .022, .002], .25)
        elif art == 'sun': t = np.linspace(0, 6.283, 17); stroke(np.stack([r * .28 * np.cos(-t), c + .14 + r * .28 * np.sin(-t)], 1), [r * .54] * 17, (.95, .22, .14), PLAIN); [stroke([(-a * .75, c - .16 - .05 * k), (-a * .3, c - .02 - .07 * k), (0, c - .12 - .05 * k), (a * .35, c - .04 - .09 * k), (a * .75, c - .17 - .04 * k)], [.05] * 5, (.45 + .15 * k, .5 + .15 * k, .58 + .14 * k), PLAIN) for k in range(3)]
        else: [stroke(p, q, .2) for p, q in (([(-.05, c + .2), (.06, c + .22)], [.02, .03]), ([(.0, c + .26), (-.01, c + .1), (-.07, c + .02)], [.03, .025, .008]), ([(0, c + .14), (.07, c + .04)], [.01, .035]), ([(-.06, c - .06), (.07, c - .04)], [.018, .03]), ([(0, c - .01), (0, c - .22)], [.025, .03]), ([(-.05, c - .13), (.05, c - .12)], [.02, .02]), ([(-.08, c - .23), (.08, c - .21)], [.02, .035]))]


def byobu(o, rz=0, n=4, w=.55, h=1.5, fold=22, tint=(1.05, .86, .5)):
    """folding screen: gold paper, ink hills, pine and a red sun, one composition over the panels"""
    x, y = -n * w / 2 * math.cos(math.radians(fold)), 0.
    with at(o, rz):
        for i in range(n):
            s = 1 if i % 2 else -1; f = fold * s
            with at((x, y, 0), rz=f):
                box(0, w, -.012, .012, .02, h, 'wood_dark', ch=.004, tint=.6); plane(PLAIN, .035, w - .035, .06, h - .04, -.015, tint=tint, seg=.3); u = np.linspace(.035, w - .035, 9); g = i * w + u
                for k, (b, am, tn) in enumerate(((.78, .2, (.62, .66, .62)), (.52, .16, (.36, .46, .46)), (.27, .1, (.2, .28, .28)))): zt = b * h * .7 + am * wob(g * 1.4, k * 9., 31 + k) * h * .6; zt = np.clip(zt, .1, h - .1); grid(PLAIN, np.stack([np.stack([u, np.full(9, -.0165 - .001 * k), np.full(9, .06)], 1), np.stack([u, np.full(9, -.0165 - .001 * k), zt], 1)]), tint=tn, ao=.4, sm=80)
                if i == n - 2: q = np.arange(16) / 16 * 6.283; V = [(w * .45, -.0162, h * .8)] + [(w * .45 + .1 * math.cos(a), -.0162, h * .8 + .1 * math.sin(a)) for a in q]; add(PLAIN, V, [(0, k + 1, (k + 1) % 16 + 1) for k in range(16)], tint=(1.0, .2, .12), ao=0, sm=0)
            x += w * math.cos(math.radians(f)); y += w * math.sin(math.radians(f))
        L = n * w * math.cos(math.radians(fold)) / 2; cbox(-L, L, -.12, .12, 0, h)


def futon(o, rz=0, w=.95, l=1.9, mat='fabric_indigo', tint=1.5):
    """made-up bed: mattress, quilt folded back, buckwheat pillow"""
    def pad(x0, x1, y0, y1, z, h, m, tn, wave=.0, sd=0): nx, ny = 9, 13; e = np.r_[0, .02, .06]; g = lambda k: np.unique(np.r_[e, np.linspace(.1, .9, k), 1 - e]); X, Y = np.meshgrid(x0 + g(nx) * (x1 - x0), y0 + g(ny) * (y1 - y0)); q = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); H = z + h * np.sqrt(np.clip(1 - (1 - np.clip(q / .07, 0, 1)) ** 2, 0, 1)) * (1 + wave * wob(X * 7, Y * 5, sd)); grid(m, np.stack([X, Y, H], -1), np.stack([X, Y], -1), sm=80, tint=tn)
    with at(o, rz): pad(-w / 2, w / 2, -l / 2, l / 2, 0, .09, PLAIN, (.95, .93, .88), .04, 1); pad(-w / 2 - .04, w / 2 + .04, -l / 2 - .03, l * .2, .02, .16, mat, tint, .16, 2); pad(-w / 2 - .035, w / 2 + .035, l * .12, l * .26, .06, .15, PLAIN, (.95, .92, .85), .1, 3); zabuton((0, l * .38, .08), 0, .3, PLAIN, (.75, .7, .6), .12); cbox(-w / 2, w / 2, -l / 2, l / 2, -.02, .13)


def desk(o, rz=0, w=.95, d=.42, h=.3):
    """low writing desk with brush, ink stone, papers"""
    with at(o, rz):
        a = w / 2; box(-a, a, -d / 2, d / 2, h - .035, h, FLOOR, ch=.01, tint=RED); [box(x, x + .035, -d / 2 + .03, d / 2 - .03, 0, h - .035, FLOOR, ch=.006, tint=RED) for x in (-a + .06, a - .095)]; cbox(-a, a, -d / 2, d / 2, 0, h)
        with at((-.08, 0, h), rz=4): box(-.15, .15, -.12, .12, 0, .004, PLAIN, ch=0, tint=(1.05, 1, .9)); [beam((-.1 + .05 * i, .08, .006), (-.1 + .05 * i, -.08 + .03 * (i % 2), .006), .012, .002, 'wood_dark', ch=0, tint=.2) for i in range(5)]
        box(.2, .3, -.06, .09, h, h + .025, 'tile_roof', ch=.006, tint=.5); rod((.34, -.08, h + .012), (.36, .12, h + .012), .006, FLOOR, n=6, tint=1.6); [box(-.42, -.28, -.11, .1, h + .012 * i, h + .012 * (i + 1) - .001, PLAIN, ch=0, tint=t) for i, t in enumerate(((.5, .58, .72), (.95, .9, .78), (.72, .36, .3)))]


def basket(o, r=.2, h=.26, tint=1.1, fill=None):
    with at(o):
        k = 5; pr = [(r * .8, 0)] + [(r * (.8 + .2 * i / (2 * k)) + (.006 if i % 2 else -.004), h * i / (2 * k)) for i in range(1, 2 * k + 1)] + [(r * 1.04, h + .01), (r * .95, h), (r * .8, h * .6), (.001, h * .6)]; lathe('tatami', pr, n=18, sm=30, tint=np.multiply(tint, (.95, .8, .6)))
        if fill: [lathe(PLAIN, [(.001, 0), (.05, .03), (.05, .06), (.001, .09)], (r * .5 * math.cos(i * 2.4) * (i > 0), r * .5 * math.sin(i * 2.4) * (i > 0), h * .6), n=9, sm=80, tint=fill) for i in range(6)]


def hanging(p, kind='herbs', L=.5, seed=0):
    """bunches under the beams: herbs | persimmon | daikon | garlic"""
    g = rnd('ha', kind, seed); x, y, z = p; rod((x, y, z), (x, y, z - .12 if kind in ('herbs', 'garlic') else z - L), .004, 'tatami', n=4, caps=False, tint=.8)
    if kind == 'herbs':
        for i in range(12): a = g.random() * 6.283; r = .1 * math.sqrt(g.random()); q = L * (.75 + .3 * g.random()); b = A(x + r * math.cos(a), y + r * math.sin(a), z - q); beam((x + r * .1 * math.cos(a), y + r * .1 * math.sin(a), z - .08), b, .03, .006, 'tatami', up=(math.cos(a), math.sin(a), .1), ch=0, segs=2, tint=[(.55, .75, .4), (.7, .75, .45), (.5, .62, .42)][i % 3], caps=(0, 0))
        lathe('tatami', [(.012, z - .13), (.022, z - .11), (.012, z - .09)], (x, y, 0), n=6, tint=1.2)
    elif kind == 'persimmon': [lathe(PLAIN, [(.001, 0), (.03, .012), (.034, .034), (.018, .055), (.001, .057)], (x + .012 * (-1) ** i, y, z - L + i * L / 6), n=8, sm=80, tint=(1.05, .42, .12)) for i in range(6)]
    elif kind == 'daikon': [lathe(PLAIN, [(.001, 0), (.018, .06), (.032, .2), (.03, .3), (.001, .32)], (x + .075 * (i - 1), y, z - L + .02 * i), n=8, sm=80, tint=(1.05, 1.03, .92)) for i in range(3)]; [beam((x + .075 * (i - 1), y, z - L + .33), (x, y, z - .02), .025, .008, 'tatami', ch=0, tint=(.6, .8, .4)) for i in range(3)]
    else: [lathe(PLAIN, [(.001, 0), (.026, .015), (.022, .04), (.004, .06)], (x + .03 * math.cos(i * 2.2), y + .03 * math.sin(i * 2.2), z - .16 - .035 * i), n=8, sm=80, tint=(1., .95, .88)) for i in range(9)]


def tools(o, rz=0, kinds=('broom', 'hoe', 'sickle')):
    """leaning or hung on a wall, front to -y"""
    with at(o, rz):
        for i, k in enumerate(kinds):
            x = i * .28
            if k == 'broom': rod((x, -.2, .5), (x + .05, -.03, 1.5), .013, FLOOR, n=6, tint=1.7); [beam((x + .02 * (j - 4) * .4, -.2, .52), (x + .035 * (j - 4), -.27 - .02 * (j % 2), .0), .016, .02, 'tatami', ch=0, tint=1. - .1 * (j % 3)) for j in range(9)]
            elif k == 'hoe': rod((x, -.2, .0), (x + .03, -.03, 1.6), .016, FLOOR, n=6, tint=1.5); beam((x + .03, -.05, 1.55), (x + .03, -.33, 1.42), .13, .012, 'tile_roof', ch=.003, tint=.7)
            elif k == 'sickle': rod((x, -.03, 1.2), (x, -.03, 1.6), .013, FLOOR, n=6, tint=1.6); t = np.linspace(0, 1.9, 7); sweep('tile_roof', [(x + .16 * math.sin(a), -.03, 1.44 + .16 * math.cos(a)) for a in t], [(-.003, -.018), (.003, -.018), (.003, .018), (-.003, .018)], scale=np.linspace(1, .4, 7), tint=.9)
            elif k == 'hat': at_ = at((x, -.05, 1.5), rx=78); at_.__enter__(); lathe('tatami', [(.23, 0), (.235, .012), (.12, .09), (.001, .14)], n=20, sm=35, tint=1.05); at_.__exit__()
            elif k == 'mino': [beam((x + .03 * (j - 5), -.05 - .01 * (j % 2), 1.5), (x + .05 * (j - 5), -.09 - .015 * (j % 3), .72), .055, .02, 'tatami', ch=0, tint=.75 + .1 * (j % 3)) for j in range(11)]


def umbrella(o, rz=0, tint=(.95, .2, .14), lean=14):
    """closed paper umbrella leaning on a wall"""
    with at(o, rz), at((0, 0, 0), rx=-lean): lathe(PLAIN, [(.012, .1), (.045, .16), (.055, .5), (.03, .78), (.012, .82)], n=14, sm=20, tint=tint); rod((0, 0, 0), (0, 0, 1.02), .011, FLOOR, n=6, tint=1.6)


def sandals(o, rz=0):
    with at(o, rz):
        for x in (-.07, .07): sweep('tatami', [(x, -.13, .012), (x, .13, .012)], [(a * .048, b) for a, b in ((-1, -.01), (1, -.01), (1, .008), (-1, .008))], tint=1.2); [beam((x, -.07, .02), (x + s * .04, .03, .035), .012, .008, 'tatami', ch=0, tint=.45) for s in (-1, 1)]


def tray(o, w=.36, d=.26): 
    with at(o): box(-w / 2, w / 2, -d / 2, d / 2, 0, .012, FLOOR, ch=.003, tint=RED); [box(*q, 0, .03, FLOOR, ch=.003, tint=RED) for q in ((-w / 2, w / 2, -d / 2, -d / 2 + .012), (-w / 2, w / 2, d / 2 - .012, d / 2), (-w / 2, -w / 2 + .012, -d / 2, d / 2), (w / 2 - .012, w / 2, -d / 2, d / 2))]


def tub(o, r=.24, h=.32, tint=(1.7, 1.35, 1.), lid=False, water=False):
    with at(o):
        lathe(FLOOR, [(r * .88, 0), (r, h), (r * .93, h), (r * .84, .04), (.001, .04)], n=18, sm=30, tint=tint); [lathe('tatami', [(r * k + .006, z), (r * k + .012, z + .015), (r * k + .006, z + .03)], n=18, tint=.7) for k, z in ((.9, h * .15), (.97, h * .7))]
        if lid: lathe(FLOOR, [(r * .96, h - .01), (r * .96, h + .02), (.001, h + .02)], n=18, sm=20, tint=tint)
        cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)


def sakekeg(o, r=.24, h=.42, mark=True):
    with at(o):
        lathe('tatami', [(r * .9, 0), (r, .05), (r * 1.02, h * .5), (r, h - .05), (r * .9, h), (.001, h)], n=14, sm=50, tint=(1.15, 1.05, .85)); [lathe('tatami', [(r * 1.0, z), (r * 1.045, z + .015), (r * 1.0, z + .03)], n=14, tint=.6) for z in (.06, h - .1)]
        if mark: t = np.linspace(-.62, .62, 7); f = lambda z: np.stack([r * 1.03 * np.sin(t), -r * 1.03 * np.cos(t), np.full(7, z)], 1); grid(PLAIN, np.stack([f(h * .28), f(h * .72)]), sm=80, tint=(1, .97, .88)); [grid('wood_dark', np.stack([np.stack([r * 1.036 * np.sin(q), -r * 1.036 * np.cos(q), np.full(2, z0)], 1), np.stack([r * 1.036 * np.sin(q), -r * 1.036 * np.cos(q), np.full(2, z1)], 1)]), tint=.2) for q, z0, z1 in ((np.array([-.32, .32]), h * .56, h * .61), (np.array([-.06, .06]), h * .34, h * .66), (np.array([-.25, .25]), h * .4, h * .45))]


def zenbu(o, rz=0): 
    """meal tray on legs: rice bowl, soup, chopsticks"""
    with at(o, rz): box(-.18, .18, -.16, .16, .16, .18, FLOOR, ch=.004, tint=(1.2, .45, .35)); [box(x, x + .02, -.13, .13, 0, .16, FLOOR, ch=.004, tint=(1.2, .45, .35)) for x in (-.15, .13)]; bowl((-.08, .04, .18), .058, (.25, .3, .38)); bowl((.08, .04, .18), .055, (.75, .22, .16)); lathe(PLAIN, [(.05, 0), (.03, .025), (.001, .032)], (-.08, .04, .225), n=10, sm=80); [rod((-.12, -.1 + .015 * i, .185), (.1, -.095 + .012 * i, .185), .004, FLOOR, n=4, tint=1.4) for i in range(2)]


def goban(o, rz=0):
    with at(o, rz):
        box(-.21, .21, -.22, .22, .11, .26, FLOOR, ch=.006, tint=(2.1, 1.7, 1.1)); [box(x, x + .05, y, y + .05, 0, .11, FLOOR, ch=.01, tint=(1.8, 1.4, 1.)) for x in (-.18, .13) for y in (-.19, .14)]; cbox(-.21, .21, -.22, .22, 0, .26); g = rnd('go')
        for i in range(9): q = -.18 + .045 * i; flat('wood_dark', q - .0015, q + .0015, -.18, .18, .2608, tint=.3, seg=9); flat('wood_dark', -.18, .18, q - .0015, q + .0015, .2608, tint=.3, seg=9)
        for i in range(15): u, v = g.integers(1, 8, 2); lathe(PLAIN, [(.018, .262), (.012, .27), (.001, .272)], (-.18 + .045 * u, -.18 + .045 * v, 0), n=8, tint=.12 if i % 2 else 1.05)
        [lathe(FLOOR, [(.05, 0), (.065, .04), (.05, .08), (.001, .08)], (x, .1, 0), n=12, tint=1.2) for x in (-.32, .32)]


KANJI = {'yama': [(0, .9, 0, -.7), (-.8, .25, -.8, -.7), (-.8, -.7, .8, -.7), (.8, .3, .8, -.8)], 'tsuki': [(-.45, .9, -.5, -.2), (-.5, -.2, -.8, -.9), (-.45, .88, .5, .88), (.5, .9, .5, -.85), (.5, -.85, .3, -.7), (-.42, .4, .45, .4), (-.45, -.08, .45, -.08)],
         'ya': [(-.65, .85, .7, .85), (.7, .85, .7, .5), (-.65, .5, .7, .5), (-.65, .88, -.65, -.1), (-.65, -.1, -.95, -.9), (-.4, .22, .8, .22), (.1, .2, -.25, -.12), (-.25, -.12, .55, -.15), (.4, .05, .7, -.25), (-.3, -.48, .65, -.48), (.17, -.15, .17, -.85), (-.5, -.87, .9, -.87)]}


def kanji(name, cx, cz, y, s, w=.17, tint=.2, f=None):
    """a real character painted with flat strokes, half size s"""
    for a, b, c, d in KANJI[name]: q = (lambda u, v: A(cx + u * s, y, cz + v * s)) if f is None else f; beam(q(a, b), q(c, d), w * s * (1 if abs(a - c) < abs(b - d) else .72), .006, up=(0, -1, 0), ch=0, tint=tint, caps=(0, 0), sides='t', segs=1, var=0)


def low_table(o, rz=0, w=1.2, d=.8, h=.34, tint=(1.35, .78, .6)):
    with at(o, rz): a, b = w / 2, d / 2; box(-a, a, -b, b, h - .035, h, FLOOR, ch=.012, tint=tint); box(-a + .08, a - .08, -b + .08, b - .08, h - .09, h - .035, FLOOR, ch=.006, tint=np.multiply(tint, .8)); [box(x, x + .06, y, y + .06, 0, h - .05, FLOOR, ch=.01, tint=tint) for x in (-a + .08, a - .14) for y in (-b + .08, b - .14)]; cbox(-a, a, -b, b, 0, h)
    return o[2] + h
