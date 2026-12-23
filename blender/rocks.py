"""Snowy rocks and cliffs -> public/models/rocks.glb      voxel sculpts: big clean planes first, few breaks, thick rounded snow on every ledge
Run: Blender -b --factory-startup -P blender/rocks.py [-- only=rock_a,cliff_a] [export] [view=rock_a:35:14]
     sculpts are cached in $TMPDIR/yukikage_rocks; without `only` everything is rebuilt; the GLB is written from the cache; `export` = no sculpting"""
import os, sys, math, tempfile, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np, common as C
from rocks_sdf import *
from mathutils.kdtree import KDTree
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OPT = dict(a.split('=', 1) for a in ARGS if '=' in a); CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_rocks'); os.makedirs(CACHE, exist_ok=True)
TILE = 4.


# ------------------------------------------------------------------ block-out
def rotm(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def block(size, rng, center=(0, 0, 0), rot=(0, 0, 0), ncut=7, depth=(.70, .93), jit=.10, top=None):
    """planes of a broken stone: leaning box faces plus big corner and edge fractures. top: explicit [(normal, height at the centre)]"""
    h = np.array(size) / 2; pl = []
    for ax in range(3):
        for s in (-1, 1):
            if ax == 2 and s == 1 and top: continue
            n = np.zeros(3); n[ax] = s; n += rng.uniform(-jit, jit, 3) * (.35 if ax == 2 else 1); n /= np.linalg.norm(n); pl.append((n, h[ax] * abs(n[ax]) * rng.uniform(.94, 1.)))
    for _ in range(ncut):
        while True:
            s = rng.integers(-1, 2, 3)
            if abs(s).sum() >= 2 and not (s[2] < 0 and rng.random() < .7): break
        n = s / h * rng.uniform(.55, 1.5, 3); n = n / np.linalg.norm(n); pl.append((n, (abs(n) * h).sum() * rng.uniform(*depth)))
    M = rotm(*rot); c = np.array(center, float); out = [(M @ n, d + (M @ n) @ c) for n, d in pl]
    for n, z in top or []: n = np.array(n, float) / np.linalg.norm(n); out.append((n, n @ np.array([c[0], c[1], z])))
    return dict(planes=out, center=c, radius=np.full(3, np.linalg.norm(h) + .12))


def detail(v, seed, big, mid, crack, bed=None, aniso=(1, 1, 1.15), tilt=(.28, .10), rough=1.):
    """big = (size, recess, tilt) of the first breaks, mid = the same for the second breaks (only in patches), crack = (depth, width)"""
    idx, P = v.band(-.45 * max(1, big[0] / 1.5), .10); P = P.astype(F4); d1, i1 = fracture(P, big[0], big[1], big[2], *crack, seed + 1, keep=.26, aniso=aniso); disp = d1 + .012 * rough * pnoise(P, 1. / big[0], seed + 3); tint = (hash01(i1, 31) - .5) * .9
    if bed: d2, k2, _ = strata(P, bed[0], bed[1], crack[0] * .7, crack[1] * .8, seed + 2, tilt=tilt, keep=.25); disp += d2; tint += (hash01(k2, 32) - .5) * .9
    gate = smooth01(-.1, .6, pnoise(P, .9 / big[0], seed + 5) - .3); d3, i3 = fracture(P, mid[0], mid[1], mid[2], crack[0] * .35, crack[1] * .6, seed + 6, keep=.3, aniso=(1, 1, 1.4)); disp += d3 * gate; tint += (hash01(i3, 33) - .5) * .4 * gate
    disp += rough * v.h * (.16 * pnoise(P, .11 / v.h, seed + 20)); v.d[idx] += disp.astype(F4); v.tint[idx] = tint


# ------------------------------------------------------------------ snow
def snow_field(v, thick, seed, minslope=.45):
    """snow lies on what the sky sees: a layer over the smoothed top surface, thinning out with the slope, then rounded in 3D and swollen a little so that it ends in a soft overhanging lip"""
    soft = max(thick * .30, v.h); B = 1.5 * thick + 4 * v.h; base = v.blur(np.clip(v.d, -2 * B, 2 * B), soft); inside = base < 0; hit = inside.any(2); k = v.n[2] - 1 - inside[:, :, ::-1].argmax(2); k = np.clip(k, 0, v.n[2] - 2); a, b = (np.take_along_axis(base, q[:, :, None], 2)[:, :, 0] for q in (k, k + 1))
    zs = np.where(hit, v.lo[2] + (k + np.clip(a / (a - b - 1e-6), 0, 1)) * v.h, v.lo[2] - 1).astype(F4); gx, gy = np.gradient(zs, v.h); nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); T = smooth01(minslope, minslope + .25, nz) * hit * (zs > .12 * v.kk); f2 = lambda q, r: v.blur(v.blur(q[:, :, None].astype(F4), r), r)[:, :, 0]; T = f2(T, thick * .22)
    n2 = v.noise(.55 / max(thick * 2.2, .5), seed + 70)[:, :, 0] * .16 + v.noise(1.6 / max(thick * 2.2, .5), seed + 71)[:, :, 0] * .08; top = zs + thick * T * (.72 + n2) * (.55 + .45 * smooth01(.05, .5 * v.kk, zs))
    s = np.maximum(np.maximum(v.z - top[:, :, None], (zs - .75 * thick)[:, :, None] - v.z), ((.50 - T) * thick * 1.3)[:, :, None]); s = v.blur(v.blur(np.clip(s, -B, B), thick * .22), thick * .22) - .26 * thick; return np.maximum(s, v.zmin - v.z).astype(F4)


def drop_small(P, T, area):
    """removes little crumbs of snow and plates stuck on a wall"""
    lab = np.arange(len(P)); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
    for _ in range(600):
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); new = lab.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); new = new[new]
        if (new == lab).all(): break
        lab = new
    n, ar = fnormals(P, T); l = lab[T[:, 0]]; m = len(P); a = np.bincount(l, ar, minlength=m); up = np.bincount(l, ar * np.clip(n[:, 2], 0, 1), minlength=m); z0, z1 = np.full(m, 9e9), np.full(m, -9e9); np.minimum.at(z0, lab, P[:, 2]); np.maximum.at(z1, lab, P[:, 2])
    ok = (a[l] > area) & (up[l] > .16 * (z1 - z0)[l] ** 2); return T[ok], P[np.unique(T[~ok])]


def nearest(A, Q):
    t = KDTree(max(1, len(A))); [t.insert(c, i) for i, c in enumerate(A.tolist())]; t.balance(); return np.array([t.find(q)[2] for q in Q.tolist()]) if len(A) else np.full(len(Q), 9e9)


def compact(P, T): k, inv = np.unique(T, return_inverse=True); return P[k], inv.reshape(-1, 3)


def grid_mesh(v, d):
    """surface of any field on the grid of v (all pieces kept)"""
    d = d.copy(); B = 3 * v.h
    for ax in range(3):
        for e in (0, -1): ix = [slice(None)] * 3; ix[ax] = e; d[tuple(ix)] = np.maximum(d[tuple(ix)], v.h)
    g = openvdb.FloatGrid(B); g.copyFromArray(np.clip(d, -B, B).astype(F4), tolerance=0); p, t, q = g.convertToPolygons(isovalue=0, adaptivity=0)
    if q.ndim != 2 or q.shape[1] != 4: t, q = q, t
    p = p.astype(float) * v.h + v.lo; q = q.astype(np.int64); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); a, b, c = p[T[:, 0]], p[T[:, 1]], p[T[:, 2]]
    return p, (T[:, ::-1] if (a * np.cross(b, c)).sum() < 0 else T)


# ------------------------------------------------------------------ colour
def shade(P, n, v, solid, seed, k):
    """COLOR_0: occlusion, dark cracks, light worn edges, fragment tones, wash streaks. k = size of the rock in metres"""
    o = np.maximum(np.clip(.5 - solid / v.h, 0, 1), .55 * (v.z < 0)).astype(F4); S = []
    for r in (.045, .14, .45): r = max(r * k ** .5, v.h * 1.3); S.append(v.blur(v.blur(o, r * .6), r * .6))
    cav, edge, ao = [v.sample(a, P + n * v.h * .3) for a in S]; c = np.clip((cav - .5) / .38, 0, 1); a = np.clip((ao - .46) / .46, 0, 1); e = np.clip((.47 - edge) / .2, 0, 1) * .75 + np.clip((.46 - cav) / .22, 0, 1) * .45
    val = .84 * (1 - .60 * a) * (1 - .50 * c) * (1 + .30 * np.clip(e, 0, 1) * (1 - a)); t = v.sample(v.tint, P - n * v.h); val *= 1 + .12 * np.clip(t, -1, 1); st = smooth01(.45, 1.35, pnoise(P, (4.2 / k, 4.2 / k, .4 / k), seed + 63)) * np.clip(1.15 - 1.3 * np.abs(n[:, 2]), 0, 1)
    val *= 1 - .13 * st; val *= 1 - .25 * np.clip(-n[:, 2] - .1, 0, 1); val *= .78 + .22 * smooth01(0, .5 * k ** .5, P[:, 2]); w = np.clip(.5 * pnoise(P, .5, seed + 60) + .5 * t, -1.2, 1.2) * .035; return np.clip(np.stack([val * (1 + w), val, val * (1 - w)], 1), .08, 1.)


def shade_snow(P, n, v, solid, k):
    o = np.clip(.5 - solid / v.h, 0, 1).astype(F4); A = 0
    for r in (.12, .4): r = max(r * k ** .5, v.h * 1.5); A = A + np.clip((v.sample(v.blur(v.blur(o, r * .6), r * .6), P + n * v.h) - .5) / .45, 0, 1) * .5
    d = np.clip(.75 * A + .30 * np.clip(-n[:, 2] + .1, 0, 1), 0, .8); return np.stack([1 - .72 * d, 1 - .58 * d, 1 - .42 * d], 1)


# ------------------------------------------------------------------ finishing
def finish(name, v, thick, seed, tris, snow_share=.34, col=160, sink=.25, k=1., crumbs=.12, minslope=.45):
    v.zmin, v.kk = -sink, k; v.d = np.maximum(v.d, -sink - v.z).astype(F4); v.d = np.maximum(v.d, (.27 - v.blur(v.blur(v.occ(), v.h * 1.5), v.h * 1.5)) * v.h * 8)                 # flat base, no paper thin shards
    sn = snow_field(v, thick, seed, minslope); solid = np.minimum(v.d, sn); out = {}; hp, ht = to_mesh(v); sp, st = grid_mesh(v, sn); keep = v.sample(v.d, sp) > -max(.05 * k ** .5, v.h * 1.2); st = st[keep[st].any(1)]; sp, st = compact(sp, st); st, gone = drop_small(sp, st, crumbs); sp, st = compact(sp, st)
    for lod, b in enumerate(tris):
        if lod == 2: c = Vol(v.lo, v.lo, v.h * 2); d = v.blur(v.d, v.h * 2)[::2, ::2, ::2] + v.h * .4; c.n = np.array(d.shape); c.d = d; hp, ht = to_mesh(c)
        nb = int(b * snow_share); p, t = decimate(hp, ht, b if lod else int(b * 1.12), eps=min(.003, v.h * .12)); hid = v.sample(sn, p) < -.03 * k ** .5; hid[hid] = nearest(sp, p[hid]) < nearest(gone, p[hid]); t = t[~hid[t].all(1)]; p, t = compact(p, t)       # rock under the snow is never seen
        if len(t) > b - nb: p, t = decimate(p, t, b - nb, eps=.002)
        P, T = decimate(sp, st, nb, eps=min(.004, v.h * .2)); n, N = vnormals(p, t), vnormals(P, T)
        out.update({f'{lod}_rp': p, f'{lod}_rt': t, f'{lod}_rn': smooth_normals(p, t, 34 + 8 * lod), f'{lod}_ru': region_uv(p, t, TILE, seed=seed), f'{lod}_rc': shade(p, n, v, solid, seed, k),
                    f'{lod}_sp': P, f'{lod}_st': T, f'{lod}_sn': smooth_normals(P, T, 80), f'{lod}_su': region_uv(P, T, TILE, seed=seed + 9), f'{lod}_sc': shade_snow(P, N, v, solid, k)}); print(f'  {name} lod{lod} rock {len(t)} snow {len(T)}', flush=True)
    if col: v2 = Vol(v.lo, v.lo, v.h); v2.n, v2.ax, v2.x, v2.y, v2.z = v.n, v.ax, v.x, v.y, v.z; v2.d = v.blur(solid, v.h); p, t = to_mesh(v2); p, t = decimate(p, t, col, eps=.004); out['c_p'], out['c_t'] = p, t
    np.savez_compressed(os.path.join(CACHE, name + '.npz'), **out)


def sculpt(name, lo, hi, h, blocks, seed, thick, tris, big, mid, crack, cham=.06, rough=.012, seam=.03, rubble=(), k=1., sink=.25, **kw):
    f = {a: kw.pop(a) for a in ('col', 'snow_share', 'crumbs', 'minslope') if a in kw}; v = Vol(np.array(lo) - .1 * k, np.array(hi) + np.array([.1, .1, .1 + thick * 1.6 / k]) * k, h)
    for i, b in enumerate(blocks): v.add(v.poly(b['planes'], b.get('cham', cham), rough, seed * 31 + i, b['center'], b['radius']), seam)
    detail(v, seed, big, mid, crack, **kw)
    for i, b in enumerate(rubble): v.add(v.poly(b['planes'], cham * .6, rough, seed * 57 + i, b['center'], b['radius'], rfreq=4.), .02)
    finish(name, v, thick, seed, tris, sink=sink, k=k, **f)


def rubble(r, spots): return [block((s * r.uniform(1., 1.5), s * r.uniform(.8, 1.1), s * r.uniform(.7, 1.)), r, (x, y, s * .14), (*r.uniform(-.35, .35, 2), r.uniform(0, 3)), 7, (.66, .9)) for x, y, s in spots]


# ------------------------------------------------------------------ the catalogue
T3 = (5000, 1200, 300)


def rock_a():
    r = np.random.default_rng(101); sculpt('rock_a', (-1.75, -1.55, -.3), (1.75, 1.55, 2.3), .021, [
        block((2.35, 2.1, 2.3), r, (-.25, .15, .95), (.05, -.08, .25), 11, (.70, .90), .16, top=[((-.10, -.10, 1), 1.98), ((.75, .12, 1), 2.35)]), block((1.45, 1.5, 1.5), r, (.95, -.30, .45), (.1, .20, -.4), 7, (.70, .9)), block((1.1, .95, .9), r, (-1.05, -.75, .25), (.1, -.15, .5), 6, (.7, .9))],
        1, .23, T3, (1.0, .05, .09), (.40, .016, .08), (.06, .035), bed=(.7, .02), rubble=rubble(r, [(.15, -1.25, .38), (1.45, .7, .36), (-1.45, .55, .30)]), col=320)


def rock_b():
    r = np.random.default_rng(208); sculpt('rock_b', (-2.35, -1.85, -.3), (2.35, 1.85, 3.1), .026, [
        block((2.5, 2.4, 3.1), r, (-.65, .2, 1.2), (.03, .10, -.2), 9, (.70, .88), .15, top=[((.16, -.12, 1), 2.72), ((-.7, .05, 1), 3.25)]), block((2.1, 2.2, 2.1), r, (1.05, .1, .75), (.02, .12, .25), 8, (.72, .9), .15, top=[((.10, -.14, 1), 1.66)]), block((1.5, 1.1, 1.2), r, (.25, -1.2, .3), (.14, .05, .2), 6, (.70, .9)), block((1.1, 1.3, .9), r, (-1.75, -.6, .2), (.2, .1, .6), 6, (.70, .9))],
        2, .28, T3, (1.25, .06, .10), (.46, .018, .09), (.075, .045), bed=(1.0, .03), aniso=(1.1, 1.1, .75), rubble=rubble(r, [(1.6, -1.25, .5), (2.05, -.7, .32), (-1.1, -1.55, .36)]), k=1.2, col=360)


def rock_c():
    r = np.random.default_rng(303); sculpt('rock_c', (-1.02, -.88, -.3), (1.02, .88, 1.15), .0135, [
        block((1.6, 1.3, 1.15), r, (-.1, .05, .4), (.04, -.08, .15), 11, (.70, .90), .16, top=[((-.08, -.1, 1), .94), ((.5, .2, 1), 1.12)]), block((.85, .8, .65), r, (.6, -.3, .2), (.1, .15, -.4), 7, (.70, .9))],
        3, .155, T3, (.62, .03, .10), (.26, .010, .09), (.035, .022), cham=.04, rough=.008, rubble=rubble(r, [(-.65, -.62, .24), (.1, -.72, .16)]), k=.75, col=200, crumbs=.05)


def rock_d():
    r = np.random.default_rng(404); sculpt('rock_d', (-3.0, -2.5, -.5), (3.0, 2.5, 6.2), .042, [
        block((3.1, 3.0, 6.3), r, (-.55, .35, 2.7), (.03, .06, -.15), 9, (.72, .90), .12, top=[((.12, -.10, 1), 5.55), ((-.75, .1, 1), 6.4)]), block((2.2, 2.6, 4.4), r, (1.35, .15, 1.6), (.02, .09, .2), 8, (.72, .9), .13, top=[((.12, -.12, 1), 3.75)]), block((2.4, 1.7, 2.8), r, (.2, -1.35, .8), (.06, .03, .1), 7, (.70, .9), .14, top=[((.05, -.16, 1), 2.05)]), block((1.5, 1.8, 1.7), r, (-2.1, -.8, .4), (.1, -.1, .5), 7, (.70, .9)), block((1.4, 1.3, 1.1), r, (2.1, -1.35, .25), (.2, .1, .7), 6, (.70, .9))],
        4, .36, T3, (1.7, .09, .10), (.65, .028, .09), (.12, .07), cham=.09, rough=.02, bed=(1.5, .045), aniso=(1.2, 1.2, .55), rubble=rubble(r, [(-1.0, -2.05, .6), (1.3, -2.15, .42), (2.65, .4, .5)]), k=1.7, sink=.4, col=440, crumbs=.5)


def pebbles_a():
    r = np.random.default_rng(66); v = Vol((-.85, -.85, -.10), (.85, .85, .34), .0095); sp = []
    while len(sp) < 17:
        s = (.21, .15, .11, .075)[min(3, len(sp) // 4)] * r.uniform(.85, 1.15); a, d = r.uniform(0, 6.28), .66 * math.sqrt(r.random()); x, y = d * math.cos(a), d * math.sin(a)
        if d + s < .80 and all(math.hypot(x - q[0], y - q[1]) > (s + q[2]) * .95 for q in sp): sp.append((x, y, s))
    for i, (x, y, s) in enumerate(sp): b = block((s * 2, s * r.uniform(1.4, 1.8), s * 1.45), r, (x, y, s * .30), (*r.uniform(-.2, .2, 2), r.uniform(0, 3)), 12, (.62, .80), .2); v.add(v.poly(b['planes'], s * .22, .006, 500 + i, b['center'], b['radius'], rfreq=5.))
    v.tint[:] = 0; finish('pebbles_a', v, .042, 66, (2000, 380), col=0, sink=.06, k=.35, crumbs=.004, snow_share=.42)


def cliff(name, seed, W, D, H, rows, dip, big, **kw):
    """broken monoliths under a ridge line, all dipping the same way, buttresses in front (-Y); the back is meant to sink into the slope"""
    r = np.random.default_rng(seed); bl = []
    for y, dep, w0, w1, prof, gap, jz in rows:
        x = -W / 2 + r.uniform(.1, .4); px, pz = zip(*prof)
        while x < W / 2 - w0 * .6:
            w = min(w0 + (w1 - w0) * r.random() ** 1.4, W / 2 - x + .2); cx = x + w / 2; x += w * r.uniform(.80, .92)
            if r.random() < gap: continue
            z = np.interp(cx / W * 2, px, pz) * r.uniform(1 - jz, 1 + jz * .4); c = (cx, y + r.uniform(-.5, .5), z / 2 - .5); nx = dip + r.uniform(-.10, .10); bl.append(block((w * 1.20, dep * r.uniform(.9, 1.15), z + 1.), r, c, (r.uniform(-.02, .07), dip * .28 + r.uniform(-.03, .03), r.uniform(-.40, .40)), 8, (.72, .93), .13, top=[((nx, r.uniform(-.30, -.10), 1), z), ((-1.1 * np.sign(dip), r.uniform(-.5, .1), .9), z + w * .10)]))
    sculpt(name, (-W / 2 - .1, -D / 2 - .1, -1.), (W / 2 + .1, D / 2 + .1, H), .066, bl, seed, .34, (14000, 3000), big, (1.1, .05, .09), (.24, .13), cham=.14, rough=.04, seam=.05, aniso=(1.3, 1.3, .45), rubble=rubble(r, [(r.uniform(-W / 2 + .8, W / 2 - .8), -D / 2 + r.uniform(.5, 1.1), r.uniform(.6, 1.3)) for _ in range(6)]), k=3., sink=.9, col=1500, crumbs=.9, snow_share=.30, minslope=.42, **kw)


def cliff_a(): cliff('cliff_a', 711, 15.8, 7.8, 12., [(2.0, 4.0, 3.2, 6.2, ((-1, 5.5), (-.45, 11.6), (.1, 10.6), (.55, 8.2), (1, 4.2)), 0, .10), (-.4, 3.4, 2.0, 4.4, ((-1, 3.2), (-.5, 7.6), (.2, 5.2), (.7, 5.8), (1, 2.6)), .12, .28), (-2.4, 2.6, 1.4, 3.6, ((-1, 1.4), (-.3, 3.0), (.35, 3.4), (1, 1.4)), .30, .35)], .20, (2.8, .18, .11), bed=(2.4, .10))
def cliff_b(): cliff('cliff_b', 823, 11.8, 7.8, 17., [(2.0, 4.0, 3.0, 5.2, ((-1, 8.), (-.2, 13.), (.35, 16.6), (1, 10.)), 0, .08), (-.3, 3.4, 1.9, 3.8, ((-1, 4.), (-.4, 8.5), (.4, 11.), (1, 5.)), .10, .28), (-2.4, 2.6, 1.3, 3.0, ((-1, 1.6), (0, 4.8), (.5, 4.0), (1, 1.6)), .25, .35)], -.22, (3.0, .19, .11), bed=(2.8, .10))


# ------------------------------------------------------------------ GLB
def build(name, X=0.):
    z = np.load(os.path.join(CACHE, name + '.npz')); obs = []; lod = 0
    while f'{lod}_rp' in z:
        g = [[z[f'{lod}_{a}{b}'] for b in 'ptnuc'] for a in 'rs']; nv = len(g[0][0]); me = mesh_from(np.concatenate([g[0][0], g[1][0]]), np.concatenate([g[0][1], g[1][1] + nv]), name); me.materials.append(C.mat('rock_a')); me.materials.append(C.mat('snow_cap')); me.polygons.foreach_set('material_index', np.repeat([0, 1], [len(g[0][1]), len(g[1][1])]).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate([g[0][3], g[1][3]]).ravel().astype(F4)); c = np.concatenate([g[0][4][g[0][1]].reshape(-1, 3), g[1][4][g[1][1]].reshape(-1, 3)]); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).ravel().astype(F4)); me.color_attributes.active_color = a
        me.normals_split_custom_set(np.concatenate([g[0][2], g[1][2]]).reshape(-1, 3).astype(float)); o = bpy.data.objects.new(name + (f'_lod{lod}' if lod else ''), me); bpy.context.scene.collection.objects.link(o); obs.append(o); lod += 1
    if 'c_p' in z: o = bpy.data.objects.new(name + '_col', mesh_from(z['c_p'], z['c_t'], name + '_col')); bpy.context.scene.collection.objects.link(o); obs.append(o)
    return obs


def pretty():
    """preview only: normal and roughness maps too"""
    C.textured_preview()
    for m in bpy.data.materials:
        f = os.path.join(C.TEX, m.name)
        if not os.path.exists(f + '_nrm.webp'): continue
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f + '_nrm.webp'); t.image.colorspace_settings.name = 'Non-Color'; k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], k.inputs['Color']); nt.links.new(k.outputs[0], b.inputs['Normal'])
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f + '_orm.webp'); t.image.colorspace_settings.name = 'Non-Color'; s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness'])


ALL = (rock_a, rock_b, rock_c, rock_d, pebbles_a, cliff_a, cliff_b); C.reset()
if 'export' not in ARGS:
    only = OPT.get('only', '').split(',') if 'only' in OPT else None
    for f in ALL:
        if not only or f.__name__ in only: t0 = time.time(); f(); print(f'[rocks] {f.__name__} {time.time() - t0:.1f}s', flush=True)
have = [f.__name__ for f in ALL if os.path.exists(os.path.join(CACHE, f.__name__ + '.npz'))]; objs = {n: build(n) for n in have}
if len(have) == len(ALL): C.export('rocks', [o for g in objs.values() for o in g])
if 'view' in OPT:                                                                                          # view=lineup | <name>:<az>:<el>[:lod]
    pretty(); q = OPT['view'].split(':'); fl = bpy.data.meshes.new('floor'); fl.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); fo = bpy.data.objects.new('floor', fl); bpy.context.scene.collection.objects.link(fo); m = bpy.data.materials.new('floor'); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.55, .65, .78, 1); fl.materials.append(m)
    lod = int(q[3]) if len(q) > 3 else 0
    for n, g in objs.items():
        for i, o in enumerate(g): o.hide_render = i != lod or (q[0] != 'lineup' and n != q[0])
    if q[0] == 'lineup':
        for n, x in zip(('pebbles_a', 'rock_c', 'rock_a', 'rock_b', 'rock_d'), (-7.2, -4.8, -1.6, 2.9, 9)): [setattr(o, 'location', (x, 0, 0)) for o in objs.get(n, [])]
        for n in ('cliff_a', 'cliff_b'): [setattr(o, 'hide_render', True) for o in objs.get(n, [])]
        C.preview('rocks_lineup', (1.5, 0, 2.0), 24, float(q[1]) if len(q) > 1 else 0, float(q[2]) if len(q) > 2 else 12, (1280, 620))
    else: o = objs[q[0]][0]; d = max(o.dimensions); C.preview(f'rocks_{q[0]}', (0, 0, o.dimensions.z * .42), d * 2.2, float(q[1]) if len(q) > 1 else 30, float(q[2]) if len(q) > 2 else 12, (1000, 800))
