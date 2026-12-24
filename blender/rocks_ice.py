"""Ice and hanging snow: frozen fall, curtains of icicles, seeps grown into columns, cornice. Material ice carries its tint in COLOR_0; water_fall is a ribbon (v = metres down)."""
import math, numpy as np
from rocks_sdf import *; from rocks_form import *; from rocks_snow import *
ALL = {}
def setup(g): globals().update({k: g[k] for k in ('finish', 'volume', 'save', 'debris')})
def ice(f): ALL[f.__name__] = f; return f


def tint(P, n, v, k, seed, frost=1.):
    """deep blue in the folds, pale and milky where it is thin, frosted on top; streaks follow the water"""
    o = np.clip(.5 - v.d / v.h, 0, 1).astype(F4); A = [np.clip((v.sample(v.blur(v.blur(o, r * .6), r * .6), P + n * r * .7) - .2) / .6, 0, 1) for r in (.12 * k, .4 * k, 1.1 * k)]; ao = (1 - .5 * A[0]) * (1 - .5 * A[1]) * (1 - .45 * A[2]); s = pnoise(P, (2.4 / k, 2.4 / k, .16 / k), seed + 1); w = np.clip(.58 + .3 * s + .5 * np.clip(n[:, 2], -.2, 1) * frost - .55 * (1 - ao), 0, 1)
    c = np.array([.56, .75, .88]) + (np.array([1., 1.02, 1.03]) - np.array([.56, .75, .88])) * w[:, None]; return np.clip(c * (.30 + .70 * ao)[:, None], .03, 1)


def finish_ice(name, v, tris, seed, k=1., thick=0., share=.15, sink=.3, col=0, water=None, snow_floor=-9, anchors=None):
    f = 9 / k; j, Q = v.band(-.3 * k, .1); v.d[j] += ((.017 * pnoise(Q, (f, f, f * .10), seed + 71) + .012 * pnoise(Q, (f * .4, f * .4, f * .05), seed + 72) + .006 * pnoise(Q, (f * .7, f * .7, f * .6), seed + 73)) * k ** .8).astype(F4)            # flutes where water ran, small ripples
    v.zmin, v.kk = -sink, k; v.d = np.maximum(v.d, -sink - v.z).astype(F4); hp, ht = to_mesh(v); out = {}
    if thick: sn = snow_field(v, thick, seed, .55); sp, st = grid_mesh(v, sn); keep = v.sample(v.d, sp) > -v.h * 1.2; st = st[keep[st].any(1)]; sp, st = compact(sp, st); st, _ = drop_small(sp, st, .25 * k); thick = thick if len(st) > 20 else 0; sp, st = compact(sp, st) if thick else (sp, st)
    for lod, b in enumerate(tris):
        nb = int(b * share) if thick else 0; p, t = decimate(hp, ht, b - nb, eps=min(.004, v.h * .2)); t = t[~(p[t][:, :, 2] < -sink + .01).all(1)]; p, t = compact(p, t); vn = vnormals(p, t); c = tint(p, vn, v, k, seed)
        i = 0; q = lambda i: f'{lod}_x{i}_'; out.update({q(0) + 'p': p, q(0) + 't': t, q(0) + 'n': smooth_normals(p, t, 75), q(0) + 'u': region_uv(p, t, 2., seed=seed), q(0) + 'c': c[t].reshape(-1, 3), q(0) + 'm': 'ice'})
        if thick: P, T = decimate(sp, st, nb, eps=.004); out.update({f'{lod}_sp': P, f'{lod}_st': T, f'{lod}_sn': smooth_normals(P, T, 80), f'{lod}_su': region_uv(P, T, 4., seed=seed + 9), f'{lod}_sc': np.clip(1 - .5 * np.clip(-vnormals(P, T)[:, 2:] + .1, 0, 1) * [1, .8, .6], .2, 1)})
        for j, w in enumerate(water or []): P, T, uv = w[lod > 0]; n = smooth_normals(P, T, 80); out.update({q(j + 1) + 'p': P, q(j + 1) + 't': T, q(j + 1) + 'n': n, q(j + 1) + 'u': uv[T], q(j + 1) + 'c': np.ones((len(T) * 3, 3)), q(j + 1) + 'm': 'water_fall'})
        print(f'  {name} lod{lod} ice {len(t)}', flush=True)
    if col: v2 = Vol(v.lo, v.lo, v.h); v2.n, v2.ax, v2.x, v2.y, v2.z = v.n, v.ax, v.x, v.y, v.z; v2.d = v.blur(np.minimum(v.d, sn) if thick else v.d, v.h); p, t = to_mesh(v2); out['c_p'], out['c_t'] = decimate(p, t, col, eps=.005)
    if anchors: import json; out['anchors'] = json.dumps(anchors)
    save(name, out)


def drip(v, r, x, y, z1, z0, r1, r0=.02, wob=.1, blend=.1, bulge=.12):
    """one icicle or frozen column: a wandering tapered rope with swellings, from z1 down to z0"""
    L = z1 - z0; a, b, c = r.uniform(0, 6.28, 3); m = r1 + wob + .1
    def f(P): t = np.clip((z1 - P[:, 2]) / L, 0, 1); cx = x + wob * np.sin(t * 3.1 + a) * t; cy = y + wob * .7 * np.sin(t * 2.3 + b) * t; rad = (r1 + (r0 - r1) * t ** 1.15) * (1 + bulge * np.sin(P[:, 2] * 5.2 / max(.35, r1 * 3) * .35 + c) + .5 * bulge * np.sin(P[:, 2] * 2.9 + a)); d = np.hypot(P[:, 0] - cx, P[:, 1] - cy) - rad; return np.maximum(d * .92, np.maximum(P[:, 2] - z1, z0 - P[:, 2]))
    put(v, f, ((x, y, (z1 + z0) / 2), (m + .3, m + .3, L / 2 + .3)), blend)


@ice
def ice_curtain_a():
    r = np.random.default_rng(2101); v = volume((-4.1, -.85, -.3), (4.1, .85, 6.6), .034, 1., .2)
    for i in range(11): x = -3.8 + .76 * i + r.uniform(-.2, .2); s = r.uniform(.34, .5); put(v, lambda P, x=x, s=s: np.linalg.norm((P - np.array([x, .25, 6.15], F4)) / np.array([1.5, 1., .8], F4), axis=1) * .8 - s, ((x, .25, 6.15), (1.2, .9, .8)), .15)
    for x in np.arange(-3.9, 3.95, .19):
        x += r.uniform(-.07, .07); gap = -3.3 < x < -1.95; y = r.uniform(-.25, .35); L = r.choice([.5, .9, 1.4, 2.2, 3.4, 4.8], p=[.2, .22, .22, .18, .11, .07]) * r.uniform(.8, 1.2)
        if gap: L = min(L, 1.7)
        elif r.random() < .15: L = 6.3
        drip(v, r, x, y, 6.1, max(6.1 - L, -.2), .05 + .05 * L ** .8 * r.uniform(.8, 1.2), .012 if L < 5.5 else .10 + .05 * r.random(), .02 + .02 * L, .07)
    for x in (-3.75, -1.55, .2, 1.7, 3.5): drip(v, r, x, .3, 6.2, -.3, .34, .19, .10, .16, .05); [drip(v, r, x + s * r.uniform(.22, .42), .25 - r.uniform(0, .25), 6.2, z, .17, w, .16, .12, .06) for s, z, w in ((-1, -.3, .10), (1, -.3, .13), (-1.7, r.uniform(1, 4), .012), (1.8, r.uniform(1, 4), .012))]; put(v, lambda P, x=x: np.linalg.norm((P - np.array([x, .2, -.1], F4)) * np.array([1, 1.1, 1.6], F4), axis=1) * .8 - .42, ((x, .2, 0), (.8, .8, .7)), .16)
    finish_ice('ice_curtain_a', v, (5000, 1200), 2101, .7, .10, .12, col=700)


@ice
def ice_columns_a():
    r = np.random.default_rng(2202); v = volume((-2.05, -1.0, -.3), (2.05, .95, 5.1), .026, 1., .2)
    put(v, lambda P: boxf(P, (0, .72, 2.1), (1.95, .16, 2.5), .14) + .10 * pnoise(P, (1.4, 1.4, .3), 4) + .12 * smooth01(3.2, 4.9, P[:, 2]) * (1 + np.sin(P[:, 0] * 3)), None, .1)
    for x, z1, rr in ((-1.6, 3.9, .24), (-1.05, 4.9, .34), (-.5, 4.3, .22), (.05, 5.0, .40), (.62, 4.6, .26), (1.15, 4.1, .33), (1.68, 3.3, .22)): drip(v, r, x, .38 - rr * .4, z1, -.3, rr * .62, rr * 1.05, .10, .14, .06); [drip(v, r, x + s * rr * r.uniform(.7, 1.3), .30 - rr * r.uniform(.3, 1.2), z1 * r.uniform(.55, 1.), -.3, rr * .30, rr * q, .12, .10, .06) for s, q in ((-1, .55), (1, .45), (.3, .5))]; put(v, lambda P, x=x, rr=rr: np.linalg.norm((P - np.array([x, .15, -.05], F4)) * np.array([1, 1, 1.5], F4), axis=1) * .8 - rr * 1.5, ((x, .15, 0), (1, 1, .9)), .2)
    for _ in range(26): z = r.uniform(2.2, 4.8); L = r.uniform(.3, 1.5); drip(v, r, r.uniform(-1.8, 1.8), r.uniform(-.2, .35), z, z - L, .04 + .05 * L, .01, .02, .07)
    finish_ice('ice_columns_a', v, (4200, 950), 2202, .7, .10, .12, col=420)


@ice
def waterfall_ice_a():
    r = np.random.default_rng(2303); v = volume((-7.6, -4.4, -.6), (7.6, 2.6, 28.2), .082, 2.4, .4)
    front = lambda x, z: -1.5 - .7 * np.sin(x * .55 + .6) - .35 * np.sin(x * 1.7) + .055 * (z - 4) * (1 + .3 * np.sin(x)) - 1.1 * np.exp(-((x - .6) / 2.2) ** 2) * smooth01(20, 3, z)
    ends = lambda x: np.interp(x, [-7.6, -6.4, -5.4, -4.6, -4.0, -3.0, -2.9, 4.6, 5.4, 6.2, 7.6], [15., 9., 4.5, 2.7, 2.6, 2.7, -.6, -.6, 3., 8., 14.])
    def sheet(P): x, y, z = P[:, 0], P[:, 1], P[:, 2]; th = .30 + .16 * pnoise(P, (.7, .7, .10), 3) + .10 * pnoise(P, (2., 2., .2), 4); top = 27. - .10 * x ** 2 * .35 - .5 * np.sin(x * .9); return np.maximum(np.abs(y - front(x, z)) - np.maximum(th, .1), np.maximum(z - top, ends(x) + .6 * np.sin(x * 5) - z)) * .8
    put(v, sheet)
    put(v, lambda P: np.maximum(boxf(P, (0, .5, 26.4), (6.4, 2.1, .75), .5) + .25 * pnoise(P, .5, 5), P[:, 2] - 27.8 + .10 * np.abs(P[:, 0]) ** 1.3), ((0, 0, 26.4), (7.6, 3., 2.)), .5)                       # the lip
    put(v, lambda P: boxf(P, (0, 2.35, 12.), (6.9, .22, 13.), .1) + .05 * pnoise(P, (.8, .8, .2), 6), None, .2)                                                                                  # ice on the wall behind
    def rope(x, z1, z0, rr):
        """one frozen stream from the lip down, always lying on the front of the fall"""
        a, b = r.uniform(0, 6.28, 2); w = r.uniform(.15, .4)
        def f(P): z = P[:, 2]; cx = x + w * np.sin(z * .19 + a) + .4 * w * np.sin(z * .47 + b); t = np.clip((z1 - z) / (z1 - z0), 0, 1); rad = rr * (.80 + .22 * np.sin(z * .31 + b) + .10 * np.sin(z * .9 + a)) * (1 if z0 < 0 else np.maximum(1 - t ** 2.2, .02)); d = np.hypot(P[:, 0] - cx, (P[:, 1] - front(cx, z) + .15) * .9) - rad; return np.maximum(d * .8, np.maximum(z - z1, z0 - z) * .6)
        put(v, f, ((x, -2., (z1 + z0) / 2), (rr + 1.4, 2.6, (z1 - z0) / 2 + .4)), .22)
    for q in ((-6.7, 25.2, 11.5, .50), (-5.8, 26, 6.5, .60), (-4.9, 26.4, 3.4, .52), (-3.9, 26.6, 5.2, .60), (-2.5, 26.8, -.5, .80), (-1.6, 27.1, -.5, .55), (-.7, 27.2, -.5, .85), (.5, 27.3, -.5, .95), (1.5, 27.2, -.5, .62), (2.4, 27, -.5, .80), (3.4, 26.8, -.5, .60), (4.2, 26.6, -.5, .55), (5.1, 26.3, 4.4, .62), (5.9, 25.9, 8.4, .48), (6.7, 25.2, 11.5, .50)): rope(*q)
    for _ in range(95): x = r.uniform(-7., 7.); z = r.uniform(max(3., ends(x) + 1.2), 26.5); L = r.uniform(.8, 3.6); drip(v, r, x, float(front(x, z)) - r.uniform(.2, .6), z, max(z - L, .2 if not -4.6 < x < -2.7 else 2.8), .09 + .055 * L, .02, .05, .18)
    for x in np.arange(-4.6, -2.75, .24): L = r.uniform(.2, .7); drip(v, r, x, float(front(x, 3.)) - .05, 3.4, 2.75 - L * .4, .10, .02, .03, .12)
    for x, y, s, zz in ((.4, -2.7, 2.1, 1.25), (2.7, -2.3, 1.8, .95), (-1.6, -2.4, 1.5, .8), (4.6, -1.7, 1.4, .7), (-5.6, -1.4, 1.2, .5)): put(v, lambda P, x=x, y=y, s=s, zz=zz: (np.linalg.norm((P - np.array([x, y, 0], F4)) / np.array([s, min(s, 4.2 + y) , zz], F4), axis=1) - 1) * zz + .10 * pnoise(P, 1.1, 8), ((x, y, 0), (s + .3, s + .3, zz + .4)), .4)          # frozen spray
    W = []
    for x, wd, z0 in ((.25, .85, 1.3), (1.75, .5, 1.1)):
        L = []
        for dz, nx in ((.55, 5), (2.2, 2)):
            zs = np.arange(26.6, z0, -dz); xs = np.linspace(-.5, .5, nx); G = np.array([[x + a * wd * (1 - .25 * math.sin(z * .4)) + .12 * math.sin(z * .35), 0, z] for z in zs for a in xs]); ys = np.arange(-4.3, 0, .06, dtype=F4); Q = np.stack([np.repeat(G[:, 0], len(ys)), np.tile(ys, len(G)), np.repeat(G[:, 2], len(ys))], 1).astype(F4); d = v.sample(v.d, Q).reshape(len(G), -1); hit = (d < .02).argmax(1); hit[~(d < .02).any(1)] = 40; G[:, 1] = ys[hit]; Y = G[:, 1].reshape(len(zs), nx)
            for i in range(1, len(zs)): Y[i] = np.minimum(Y[i], Y[i - 1] + .05)                              # water falls away from the ice, it does not follow every hollow
            G[:, 1] = Y.ravel() - .10; I = np.arange(len(G)).reshape(len(zs), nx); T = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); uv = np.stack([np.tile(xs + .5, len(zs)), np.repeat(26.6 - zs, nx)], 1); L.append((G, T, uv))
        W.append(L)
    finish_ice('waterfall_ice_a', v, (14000, 3000, 700), 2303, 1.8, .30, .08, sink=.5, col=2600, water=W)


@ice
def cornice_a():
    """wind-built lip of snow: back on the ridge (+Y), the roll hangs over the void (-Y); foot at z 0 = edge of the rock"""
    v = volume((-4.1, -1.6, -.7), (4.1, 1.6, 1.8), .032, 1., .1)
    def f(P): x, y, z = P[:, 0], P[:, 1], P[:, 2]; a = .22 * np.sin(x * .8 + .4) + .10 * np.sin(x * 2.1) + .05 * pnoise(P, 1.3, 3); e = smooth01(4.1, 2.9, np.abs(x)); lip = -.95 * e - a * .8; top = (.55 + .62 * smooth01(1.5, -.7, y)) * (.35 + .65 * e) + a * .35; roll = np.hypot((y - lip + .02) * .9, (z - top + .50) * 1.05) - .46 * (.45 + .55 * e); deck = np.maximum(np.maximum(z - top, -(z + .55)), np.maximum(lip - y + .05 + .65 * np.maximum(top - .45 - z, 0) * 1.1, y - 1.5)); d = smin(roll, deck, .22); return np.maximum(d, np.abs(x) - 4.02)
    put(v, f); s = v.blur(np.clip(v.d, -.4, .4), .05); v.d = np.maximum(s, np.abs(v.x) - 4.04).astype(F4); v.zmin, v.kk = -.6, 1.; hp, ht = to_mesh(v); out = {}
    for lod, b in enumerate((2200, 420)): p, t = decimate(hp, ht, b); n = vnormals(p, t); d = np.clip(.62 * np.clip(-n[:, 2] + .25, 0, 1) + .25 * smooth01(.4, -.5, p[:, 2]), 0, .8); out.update({f'{lod}_x0_p': p, f'{lod}_x0_t': t, f'{lod}_x0_n': smooth_normals(p, t, 80), f'{lod}_x0_u': region_uv(p, t, 4., seed=5), f'{lod}_x0_c': np.stack([1 - .72 * d, 1 - .58 * d, 1 - .42 * d], 1)[t].reshape(-1, 3), f'{lod}_x0_m': 'snow_cap'})
    save('cornice_a', out)
