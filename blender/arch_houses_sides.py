"""The long side walls of the shells, close to the lens when the hero climbs them: weathered boards with a damp foot, plaster bays that each aged in their own way, and the accidents of fifty winters (repaired boards, fallen plaster, fresh patches, cracks, a shuttered window, a bamboo downpipe, a ladder on its hooks).
Everything is drawn in the local front frame of the wall (x to the right seen from outside, -y outwards, z up) and stays within 9 cm of it, so the collision boxes of wall() still hold."""
import math
import numpy as np
from arch_houses_kit import *
from arch_houses_props import *
from arch_houses_detail import *

IRON = 'tile_roof'; WD = 'wood_dark'; NEW = (2.2, 1.95, 1.68); OLD = (1.5, 1.42, 1.3)
BAMBOO, ROPE, CLAY = (.5, .43, .29), (.52, .4, .23), (.27, .21, .165)      # on plain plaster, so that these small things add no material (= no draw call) to a house


# ------------------------------------------------------------------------------------------------ surfaces
def bay(x0, x1, z0, z1, y, tint=1., mat='plaster_white', runs=(), holes=(), foot=.16, cell=.16):
    """one plaster panel with its own tone, 5 mm behind the wall plane because the corner posts of the next wall end in that plane. runs: (x, z top, width, length, strength) = tracks left by water; holes: windows (x0, x1, z0, z1)"""
    q = 9. if S.lod else .5 if S.mid else cell; cut = lambda a, b, v: np.array(sorted({w for c, d in zip(v, v[1:]) for w in np.linspace(c, d, max(1, round((d - c) / q)) + 1)})); X = cut(x0, x1, sorted({x0, x1, *[w for h in holes for w in h[:2] if x0 < w < x1]})); ZZ = cut(z0, z1, sorted({z0, z1, *[w for h in holes for w in h[2:] if z0 < w < z1]}))
    Vx, Vz = np.meshgrid(X, ZZ); n = len(X); V = np.stack([Vx, np.full_like(Vx, y + .005), Vz], -1).reshape(-1, 3); x, z = V[:, 0], V[:, 2]
    k = 1 - foot * np.exp(-(z - z0) / .16) * (1 + .5 * wob(x * 2.3, z, x0)) + .055 * wob(x * 1.7, z * 1.9, x0 + z0) - .1 * np.exp(-(z1 - z) / .1); k = np.stack([k, k, k], 1)
    for a, t, w, l, s in runs: d = np.clip((t - z) / l, 0, 1); f = s * np.exp(-((x - a - .03 * np.sin(z * 5)) / (w * (.7 + .6 * d))) ** 2) * (z <= t + .02) * (1 - d) ** .7; k = k * (1 - f[:, None] * np.array([.85, .95, 1.1]))
    T = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ZZ) - 1) for i in range(n - 1) if not any(h[0] < (X[i] + X[i + 1]) / 2 < h[1] and h[2] < (ZZ[j] + ZZ[j + 1]) / 2 < h[3] for h in holes)]
    T = quads(T); add(mat, V, T, V[T][..., [0, 2]] + x0 * 1.7, tint=np.asarray(tint, float) * (1 if S.lod else k))


def weathered(x0, x1, z0, z1, y, w=.24, t=.03, tint=.95, foot=1., seed=0, fresh=(), battens=True):
    """vertical boards of uneven width: silvered by the sun, dark and a little green where the snow lies against them. fresh = numbers of boards that were replaced"""
    if S.lod: plane(WD, x0, x1, z0, z1, y - t, rot=True, tint=tint); return
    if foot <= 0: add(WD, [(x0, y + .06, z0), (x1, y + .06, z0), (x1, y - t * 1.1, z0), (x0, y - t * 1.1, z0)], [(0, 2, 1), (0, 3, 2)], sm=0, tint=tint * .8); add(WD, [(x0, y - .003, z0), (x1, y - .003, z0), (x1, y - .003, z1), (x0, y - .003, z1)], [(0, 1, 2), (0, 2, 3)], sm=0, tint=.3)      # overhanging boards are seen from below: closed underneath and behind
    g = rnd('wea', x0, z0, seed); n = max(1, round((x1 - x0) / w)); e = np.r_[0, np.cumsum(.72 + .56 * g.random(n))]; e = x0 + e / e[-1] * (x1 - x0); H = z1 - z0; rows = [0, 1] if S.mid and foot <= 0 else [0, min(.5, H * .3) / H, 1] if S.mid else [0, .1 / H, min(.3, H * .2) / H, min(.65, H * .4) / H, 1]
    for i in range(n):
        a, b = e[i], e[i + 1]; new = i in fresh; tn = np.array(NEW if new else 1., float) * (tint if not new else .8) * (1 + .22 * (g.random() * 2 - 1)); silver = 0 if new else g.random() ** 2 * .5; tn = tn * (1 + silver * np.array([.75, .8, .85])); wet = (.3 + .25 * g.random()) * foot; hi = .75 + .6 * g.random(); u, v = g.random(2) * 2; P, uv, c = [], [], []
        for r in rows:
            z = z0 + r * H; f = np.exp(-((z - z0) / (.3 * hi)) ** 1.5) if foot > 0 else 0; P.append([(a, y - t * (.8 + .3 * hi), z), (b, y - t * (.8 + .3 * hi), z)]); uv.append([(z + u, a + v), (z + u, b + v)]); c.append([tn * (1 - f * (wet + .25 * foot) * np.array([1.12, .92, 1.05]))] * 2)
        grid(WD, P, uv, sm=0, tint=np.array(c))
    if S.mid or not battens: return
    for i in range(n + 1):
        a = e[i]; h = .5 / H; k = 1.25 * tint * (1 + .16 * (g.random() * 2 - 1)); d = y - t; q = [(a - .0175, d + .004), (a - .0175, d - .026), (a + .0175, d - .026), (a + .0175, d + .004)]; low = z0 + (.12 + .3 * g.random() if g.random() < .12 else 0)      # here and there the foot of a batten has rotted away
        grid(WD, [[(*p, z) for p in q] for z in (low, z0 + .5, z1)], np.array([[(z + a, .03 * j) for j in range(4)] for z in (low, z0 + .5, z1)]), sm=0, tint=np.array([[np.array([1., 1.06, .98]) * k * f] * 4 for f in (1 - .5 * max(foot, 0), 1, 1)]))


# ------------------------------------------------------------------------------------------------ accidents
def blob(cx, cz, w, h, seed, n=26, rough=.34):
    g = rnd('blob', cx, cz, seed); a = np.arange(n) / n * 2 * math.pi; r = 1 + rough * (g.random(n) - .6) + .14 * np.sin(2 * a + g.random() * 6) + .1 * np.sin(3 * a + g.random() * 6); return np.stack([cx + w / 2 * r * np.cos(a), cz + h / 2 * r * np.sin(a)], 1)


def fan(mat, P, y, tint, inner=None):
    """flat polygon seen from outside, star-shaped about its middle"""
    c = P.mean(0); V = np.r_[[(c[0], y, c[1])], [(p[0], y, p[1]) for p in P]]; n = len(P); T = np.array([(0, i + 1, (i + 1) % n + 1) for i in range(n)]); t = np.ones((n + 1, 3)) * np.asarray(tint, float); t[0] = np.asarray(tint if inner is None else inner, float); add(mat, V, T, V[T][..., [0, 2]], tint=t, sm=0)


def lip(mat, P, y, out, crest, inn, wo, wi, tint):
    """broken edge round a polygon: from the wall (out) over a crest down to the inside (inn)"""
    c = P.mean(0); d = unit(P - c); R = [np.c_[P + d * k] for k in (wo, 0, -wi)]; Q = np.stack([np.stack([r[:, 0], np.full(len(P), y - h), r[:, 1]], 1) for r, h in zip(R, (out, crest, inn))]); Q = np.concatenate([Q, Q[:, :1]], 1); grid(mat, Q, Q[..., [0, 2]], flip=True, sm=30, tint=tint)


def fallen(cx, cz, w, h, y, seed=0, wall_=(.9, .87, .8), mat='plaster_white'):
    """the plaster fell: brown clay and the lattice of split bamboo under it"""
    if S.lod: return
    P = blob(cx, cz, w, h, seed)
    if S.mid: fan(PLAIN, P, y - .012, np.multiply(CLAY, 1.15)); return
    fan(PLAIN, P, y, np.multiply(CLAY, .72), np.multiply(CLAY, 1.25)); lip(mat, P, y, -.005, .006, 0, .03, .01, wall_); g = rnd('lath', cx, cz); lo, hi = P.min(0), P.max(0); Q = P.mean(0) + (P - P.mean(0)) * .86
    for ax, step, dy in ((0, .062, .002), (1, .15, .0045)):       # horizontal strips, then uprights over them, each one cut where the hole ends
        for v in np.arange(lo[1 - ax] + step * .6, hi[1 - ax], step):
            s = [Q[i][ax] + (Q[(i + 1) % len(Q)][ax] - Q[i][ax]) * (v - Q[i][1 - ax]) / (Q[(i + 1) % len(Q)][1 - ax] - Q[i][1 - ax]) for i in range(len(Q)) if (Q[i][1 - ax] - v) * (Q[(i + 1) % len(Q)][1 - ax] - v) < 0]
            if len(s) < 2 or max(s) - min(s) < .06 or g.random() < .14: continue
            a, b = min(s), max(s); b = b if g.random() < .7 else a + (b - a) * (.4 + .4 * g.random()); j = .012 * (g.random() - .5); p, q = ((a, y - dy, v), (b, y - dy, v + j)) if ax == 0 else ((v, y - dy, a), (v + j, y - dy, b)); beam(p, q, .019, .005, PLAIN, up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl', tint=np.array(BAMBOO) * (.75 + .5 * g.random()), segs=1)


def crack(pts, y, w=.011, seed=0):
    """hairline crack that wanders and closes at its end; it lies under the edge of a fallen patch, so it may start in its middle"""
    if S.lod or S.mid: return
    g = rnd('crack', *pts[0], seed); pts = np.asarray(pts, float); P = [pts[0]]
    for a, b in zip(pts, pts[1:]): n = max(2, round(np.linalg.norm(b - a) / .075)); m = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a); P += [a + (b - a) * i / n + m * (g.random() - .5) * .05 * (i < n) for i in range(1, n + 1)]
    P = np.array(P); d = unit(np.gradient(P, axis=0)); m = np.stack([-d[:, 1], d[:, 0]], 1); s = w / 2 * (1.1 - np.linspace(0, 1, len(P))) * (.7 + .6 * g.random(len(P))); L, R = P + m * s[:, None], P - m * s[:, None]; Q = np.stack([np.stack([q[:, 0], np.full(len(P), y + .002), q[:, 1]], 1) for q in (R, L)]); grid(WD, Q, Q[..., [0, 2]], sm=0, tint=(.3, .27, .25), ao=0)


# the wall lies at y + .005 and the samples of bake() start 12 mm before it: what is thinner than that throws no false shadow round itself
def mended(cx, cz, w, h, y, seed=0, tint=(1.12, 1.08, .98), mat='plaster_white'):
    """a fresh patch trowelled over an old hole, a little proud and cleaner than its wall"""
    if S.lod: return
    P = blob(cx, cz, w, h, seed, rough=.12); fan(mat, P, y - .001 if not S.mid else y - .008, np.multiply(tint, .97), tint); S.mid or lip(mat, P, y, -.005, .0015, .001, .022, .012, np.multiply(tint, .9))


def nail(x, z, y, r=.011):
    S.lod or S.mid or add(IRON, [(x, y - .006, z), *[(x + r * math.cos(a), y, z + r * math.sin(a)) for a in np.arange(5) * 1.2566]], [(0, i + 1, (i + 1) % 5 + 1) for i in range(5)], sm=80, tint=(.75, .5, .36))


def nailed(x0, x1, zs, y, seed=0, tint=NEW, w=.17):
    """boards nailed across a rotten place, each cut to its own length"""
    if S.lod: return
    g = rnd('nailed', x0, seed)
    for i, z in enumerate(zs):
        a, b, t = x0 + (g.random() - .5) * .16, x1 + (g.random() - .5) * .2, (g.random() - .5) * .05; beam((a, y - .012, z - t), (b, y - .012, z + t), w, .024, WD, up=(0, -1, 0), ch=.004, tint=np.multiply(tint, .8 + .35 * g.random()), sides='trl', segs=1)
        for x, s in ((a + .06, -1), (b - .06, 1)): [nail(x + .01 * s * q, z + s * t * .9 + q * w * .26, y - .024) for q in (-1, 1)]


def shuttered(x0, x1, z0, z1, y, shut=.45, side=1, gt=(.86, .72, .52)):
    """small barred window with a board shutter that slides along two rails; shut = part that it covers"""
    lattice(x0, x1, z0, z1, y - .02, pitch=.08, rails=(.5,), gt=gt, pane=.012); w = x1 - x0; a, b = (x1 - w * shut, x1 + w * (1 - shut) - .02) if side > 0 else (x0 - w * (1 - shut) + .02, x0 + w * shut); lo, hi = min(x0, a) - .05, max(x1, b) + .05
    for z in (z0 - .03, z1 + .03): box(lo, hi, y - .085, y, z - .028, z + .028, tint=1.15)
    if S.lod: plane(WD, a, b, z0, z1, y - .07, rot=True, tint=1.3); return
    n = max(2, round((b - a) / .17)); [beam((a + (b - a) * (i + .5) / n, y - .068, z0), (a + (b - a) * (i + .5) / n, y - .068, z1), (b - a) / n - .004, .02, WD, up=(0, -1, 0), ch=.003, caps=(0, 0), sides='trl', tint=1.45, var=.16, segs=1) for i in range(n)]
    for z in (z0 + .12, z1 - .12): box(a + .01, b - .01, y - .09, y - .076, z - .022, z + .022, tint=1.2, ch=.004)
    mound(lo, hi, y - .085, y - .0, z1 + .058, .04, x0, over=.006, n=6)


def mushiko(x0, x1, z0, z1, y, n=7, tint=(.97, .95, .9), mat='plaster_white'):
    """window with thick plastered bars, under the roof of a town house"""
    glowpane(x0, x1, z0, z1, y - .004, (.34, .25, .16)); w = (x1 - x0) / n
    for a, b, c, d in ((x0 - .07, x1 + .07, z0 - .07, z0), (x0 - .07, x1 + .07, z1, z1 + .07), (x0 - .07, x0, z0, z1), (x1, x1 + .07, z0, z1)): box(a, b, y - .06, y, c, d, mat, ch=.014, tint=tint)
    for i in range(n): x = x0 + w * (i + .5); beam((x, y - .028, z0), (x, y - .028, z1), w * .52, .044, mat, up=(0, -1, 0), ch=.012, caps=(0, 0), sides='trl', tint=tint, segs=1)
    mound(x0 - .07, x1 + .07, y - .065, y, z1 + .07, .045, x0, over=.008, n=5)


def downpipe(x, z0, z1, y, top=(.4, -.28), r=.042):
    """thick bamboo that brings the water of the roof down, tied to the wall with rope; top = (dx, dy) where it comes from under the eave"""
    c = np.array(BAMBOO) * 1.12; n = 4 if S.lod else 5 if S.mid else 8; Y = y - r - .012; P = [(x, Y, z0 + .1), (x, Y, z1)]; sweep(PLAIN, P, ring(r, n), tint=c * .85, sm=60); a = A(x, Y, z1 - .05); b = A(x + top[0], y + top[1], z1 + .55); sweep(PLAIN, [a, b], ring(r * .92, n), tint=c * .9, sm=60)
    if S.lod: return
    sweep(PLAIN, [(x, Y, z0 + .17), (x, Y - .05, z0 + .05)], ring(r * 1.02, n), tint=c * .7, sm=60)
    if S.mid: return
    for z in np.arange(z0 + .45, z1 - .05, .47): sweep(PLAIN, [(x, Y, z - .012), (x, Y, z), (x, Y, z + .012)], ring(1, n), scale=[r * 1.0, r * 1.13, r * 1.0], tint=c * .62, sm=60, caps=False)
    for z in np.arange(z0 + .75, z1 - .2, 1.35): box(x - .075, x + .075, y - .014, y, z - .05, z + .05, tint=1.3, ch=.003); [sweep(PLAIN, [(x - r * 1.4, y - .012, z + q), (x - r * .8, Y - r * 1.05, z + q + .006), (x + r * .8, Y - r * 1.05, z + q - .004), (x + r * 1.4, y - .012, z + q)], ring(.0085, 5), tint=ROPE, sm=60, caps=False) for q in (-.018, 0, .018)]
    [rod((x + dx, Y - .06, z0 + .06), (x + dx * 1.3, Y - .062, z0 - l), .013 - .003 * i, 'snow_cap', n=5, tint=(.8, .92, 1.05), r1=.002) for i, (dx, l) in enumerate(((0, .12), (.024, .07)))]


def ladder_on_hooks(x0, x1, z, y, w=.36, tint=(2.4, 2.2, 1.95)):
    """the ladder of the snow days, lying on two iron hooks under the eave"""
    Y = y - .052
    for q in (0, w): beam((x0, Y, z + q), (x1, Y, z + q + .012), .042, .05, WD, tint=tint, segs=1)
    n = round((x1 - x0) / (.9 if S.lod else .3)); [beam((x, Y, z), (x, Y, z + w), .036, .036, WD, up=(0, -1, 0), ch=0, caps=(0, 0), tint=np.multiply(tint, .85 if i % 5 else 1.4), segs=1) for i, x in enumerate(np.linspace(x0 + .16, x1 - .16, n))]
    if S.lod or S.mid: return
    for x in (x0 + (x1 - x0) * .2, x0 + (x1 - x0) * .78): sweep(IRON, [(x, y, z + .02), (x, y - .03, z - .036), (x, y - .086, z - .036), (x, y - .09, z + .045)], ring(.011, 5), tint=(.75, .6, .5), sm=60); box(x - .03, x + .03, y - .008, y, z - .02, z + .1, IRON, ch=0, tint=(.7, .55, .45))
    loaf([(x0 + .02, Y, z + w + .026), (x1 - .02, Y, z + w + .037)], .045, .035, seed=x0, over=.004)


def pegs(x0, x1, z, y, things=('coil', 'sickle', 'hat')):
    """a row of wooden pegs with what hangs there"""
    if S.lod: return
    box(x0, x1, y - .022, y, z - .04, z + .04, tint=1.4, ch=.004)
    for i, k in enumerate(things):
        x = x0 + (x1 - x0) * (i + .5) / len(things); rod((x, y - .02, z), (x, y - .085, z + .02), .012, WD, n=5, tint=1.7)
        if k == 'coil':
            for j in range(1 if S.mid else 3): t = np.linspace(0, 2 * math.pi, 11 if S.mid else 17); sweep(PLAIN, np.stack([x + (.115 + .012 * j) * np.sin(t), y - .035 - .014 * j + 0 * t, z - .135 - .008 * j + (.15 + .01 * j) * np.cos(t)], 1), ring(.013, 4 if S.mid else 5), tint=np.array(ROPE) * (.95 + .12 * j), sm=60, caps=False)
        if k == 'sickle': rod((x, y - .05, z + .03), (x + .02, y - .05, z - .36), .013, WD, n=5, tint=1.9); t = np.linspace(0, 1, 6); s = np.stack([np.stack([x + .02 - .2 * t, np.full(6, y - .05), z - .34 - .07 * np.sin(t * 2.4) + o * (1 - t * .85)], 1) for o in (-.028, .012)]); grid(IRON, s, s[..., [0, 2]], tint=1.9, sm=0, flip=True)
        if k == 'hat':
            with at((x, y - .012, z - .16), rx=90): lathe(PLAIN, [(.205, 0), (.2, .006), (.165, .022), (.125, .042), (.08, .062), (.035, .079), (.001, .083)], n=8 if S.mid else 14, tint=np.array([(.3, .21, .11), (.62, .46, .26), (.42, .3, .16), (.64, .48, .27), (.44, .32, .17), (.62, .46, .26), (.3, .21, .11)]), sm=60)


# ------------------------------------------------------------------------------------------------ the wall
def side(L, y, zf, zm, zt, th=.16, posts=(), seed=0, win=None, tones=(), runs=(), fresh=(), inn='plaster_white'):
    """long side: boards below, plaster bays above; same frame, window and collision as side_wall() of arch_houses_detail. tones: one tint per bay, from left to right"""
    a = L / 2; wall(-a, a, zf, zt, y, th, out=None, inn=inn, tint_in=PLIN, solid=[win] if win else []); weathered(-a, a, zf, zm, y, seed=seed, fresh=fresh); frame(-a, a, zf, zt, y, posts, (zm + .02, zt - .13), th=th); loaf([(-a + .1, y - .045, zm + .068), (a - .1, y - .045, zm + .068)], .05, .05, seed=seed, over=.012); bays(posts, zm, zt + .03, y, tones, runs, win)      # 3 cm up behind the boards of the next floor: no lamp light through the joint
    if win: lattice(*win, y + .02, rails=(.5,)); inwin(*win, y + th, 2, 2); mound(win[0], win[1], y - .05, y + .0, win[2] + .0, .03, over=0, n=4)


def bays(posts, z0, z1, y, tones, runs=(), win=None, mat='plaster_white', foot=.16):
    for i, (a, b) in enumerate(zip(posts, posts[1:])): bay(a, b, z0, z1, y, tones[i % len(tones)], mat, [r for r in runs if a < r[0] < b], [win] if win and win[0] < b and win[1] > a else [], foot)


# tones of old lime plaster: fresh, warm, smoked, grey
LIME, WARMP, SMOKE, GREY = (1.05, 1.03, .98), (.99, .93, .82), (.82, .75, .66), (.86, .87, .86)
