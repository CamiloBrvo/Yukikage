"""bridge_section (vermilion lake bridge, joins itself every 6 m along Z) and bridge_koi (arched garden bridge of ref 7). Blender Y = glTF -Z."""
from arch_landmarks_kit import *
from arch_landmarks_hall import RED, REDD
TOP = 1.2

def build_bridge_section(q=0):
    k = Kit(q, 81); hi = not q; rg = np.random.default_rng(4); X = 1.6
    n = 20 if hi else 1; w = 6 / n
    for i in range(n):
        y = -3 + w * (i + .5); dz = rg.uniform(-.005, .005); s = rg.uniform(.78, 1.); worn = np.array([1., 1.02, 1.06]) * s * .82
        if hi:                                                                    # five strips along the plank: the middle is paler, trodden
            xs = np.array([-1.72, -1.05, -.45, .45, 1.05, 1.72]); c = [.70, .86, 1.12, 1.12, .86, .70]; g = .007; e = .012; P = np.array([[(x, y - w / 2 + g, TOP - .05), (x, y - w / 2 + g, TOP - e + dz), (x, y - w / 2 + g + e, TOP + dz), (x, y + w / 2 - g - e, TOP + dz), (x, y + w / 2 - g, TOP - e + dz), (x, y + w / 2 - g, TOP - .05)] for x in xs]); o = rg.random(2) * 2; uv = np.stack([np.broadcast_to((xs[:, None] + o[0] * 2) / 2, P.shape[:2]), P[..., 1] / 2 + o[1] + P[..., 2] / 2], -1); t = np.array([[worn * a] * 6 for a in c]); k.grid('wood_floor', P, uv, t); k.box('wood_floor', (0, y, TOP - .05), (3.44, w - .02, .1), tint=worn * .6, faces='xXz')
        else: k.box('wood_floor', (0, y, TOP - .05), (3.44, w, .1), tint=(.82, .82, .84))
    # stringers, edge beams, cross beams
    for x, a in ((-1.68, 1), (1.68, 1), (-.8, 0), (.8, 0)): k.beam('wood_red' if a else 'wood_dark', (x, -3, TOP - .24 if a else TOP - .22), (x, 3, TOP - .24 if a else TOP - .22), .13 if a else .18, .30 if a else .24, tint=RED if a else (.7, .66, .64), cuts=5 if hi else 0, caps=(1, 1), bev=.015)
    if hi: [k.beam('wood_dark', (-1.62, y, TOP - .16), (1.62, y, TOP - .16), .12, .12, bev=0, tint=(.7, .66, .64)) for y in (-2.25, -.75, .75, 2.25)]
    # trestle in the middle
    for g in (-1, 1): k.cyl('wood_red', (g * 1.85, 0, -3.85), (g * 1.34, 0, TOP - .5), .17, .15, seg=10 if hi else 6, cuts=6 if hi else 0, tint=(.78, .74, .74), caps=(1, 0))
    k.beam('wood_red', (-1.95, 0, TOP - .49), (1.95, 0, TOP - .49), .26, .26, tint=RED, bev=.025, end=('metal_gold', 'metal_gold'), endt=(.85, .8, .7)); k.beam('wood_red', (-1.62, 0, -.02 + .32), (1.62, 0, .30), .1, .2, tint=REDD)
    for g in (-1, 1): k.beam('wood_dark', (g * -1.6, .1 * g, -1.7), (g * 1.44, .1 * g, .5), .08, .16, tint=(.7, .62, .6)); k.prism('wood_red', [(0, 0), (.62, 0), (0, -.5)], (g * .8 - .06, 0, TOP - .34), (g * .8 + .06, 0, TOP - .34), V(0, 1, 0), UP, REDD); k.prism('wood_red', [(0, 0), (-.62, 0), (0, -.5)], (g * .8 - .06, 0, TOP - .34), (g * .8 + .06, 0, TOP - .34), V(0, 1, 0), UP, REDD); k.snow([V(g * 1.72, 0, TOP - .36), V(g * 1.95, 0, TOP - .36)], .24, .09, step=.08, seg=5)
    # balustrade: posts with bronze giboshi at both ends and in the middle, three rails
    for g in (-1, 1):
        x = g * X
        for y in (-3, 0, 3):
            k.beam('wood_red', (x, y, TOP - .42), (x, y, TOP + .86), .17, .17, up=V(0, 1, 0), bev=.022, tint=RED, cuts=2); k.lathe('metal_gold', [(.108, -.10), (.108, .02), (.08, .03)] if hi else [(.11, -.1), (.08, .03)], (x, y, TOP + .86), 10 if hi else 5, (.55, .55, .5), caps=(0, 0)); giboshi(k, (x, y, TOP + .88), .088, 'metal_gold', (.55, .55, .5), snow=.06); k.box('metal_gold', (x, y, TOP + .06), (.182, .182, .07), faces='xXyY', tint=(.6, .56, .5)) if hi else None
        for z, a, b in ((.12, .11, .12), (.42, .07, .09), (.70, .10, .10)): k.beam('wood_red', (x, -3, TOP + z), (x, 3, TOP + z), a, b, bev=.014 if hi else 0, tint=RED, cuts=5 if hi else 0, caps=(0, 0))
        for y0 in (-3, 0):
            if hi: [k.beam('wood_red', (x, y0 + d, TOP + .16), (x, y0 + d, TOP + .66), .07, .07, up=V(0, 1, 0), bev=0, tint=RED, caps=(0, 0)) for d in (.75, 1.5, 2.25)]
            k.snow([V(x, y0 + .10, TOP + .745), V(x, y0 + 2.9, TOP + .745)], .115, .075, step=.2, seed=3 + y0 + g); k.snow([V(x - g * .16, y0 + .06, TOP - .005), V(x - g * .16, y0 + 2.94, TOP - .005)], .34, .10, step=.2, seg=7, seed=9 + y0 * 2 + g, var=.55); k.snow([V(g * 1.70, y0 + .1, TOP - .005), V(g * 1.70, y0 + 2.9, TOP - .005)], .12, .08, step=.25, seg=5)
    return k
def col_bridge_section():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, 0, TOP - .2), (3.44, 6, .4)); B((0, 0, TOP - .49), (3.9, .26, .26))
    for g in (-1, 1): B((g * 1.6, 0, TOP + .38), (.2, 6, .8)); k.beam('col', (g * 1.85, 0, -3.85), (g * 1.34, 0, TOP - .4), .3, .3, bev=0, up=V(0, 1, 0)); [B((g * 1.6, y, TOP + .5), (.2, .2, 1.25)) for y in (-2.9, 0, 2.9)]
    return k
AO_bridge_section = dict(ao=.8, ground=None)

# ------------------------------------------------------------------ garden bridge
LK, RISE, Z0 = 4.45, 1.18, .12; zk = lambda y: Z0 + RISE * (1 - (np.asarray(y, float) / LK) ** 2) - .05 * np.exp(-((np.abs(np.asarray(y, float)) - LK) / .3) ** 2); WK = 1.12
def build_bridge_koi(q=0):
    k = Kit(q, 91); hi = not q; rg = np.random.default_rng(3); B = np.array([.78, .60, .47]); wl = 'wood_light'; n = 29 if hi else 8; ys = np.linspace(-LK, LK, n + 1)
    for a, b in zip(ys[:-1], ys[1:]):
        y = (a + b) / 2; P, Q = V(0, a, zk(a)), V(0, b, zk(b)); d = unit(Q - P); c = (P + Q) / 2 - np.cross(V(1, 0, 0), d) * .035; L = np.linalg.norm(Q - P); up = np.cross(V(1, 0, 0), d); s = rg.uniform(.72, 1.); k.beam(wl, c - V(WK + .06, 0, 0), c + V(WK + .06, 0, 0), L - .022, .07, bev=.012, up=up, tint=B * s, cuts=2 if hi else 0)
        if hi:                                                                    # a long pillow of snow on every plank, thinner where people walk
            u = np.array([-1, -.94, -.6, -.25, .1, .45, .8, .95, 1]); v = np.array([-1, -.8, -.3, .3, .8, 1]); sd = rg.random() * 30; U, W = np.meshgrid(u, v, indexing='ij'); h = (.018 + .052 * (1 - .55 * np.exp(-(U / .42) ** 2)) * (1 + .5 * noise(U * 1.2, W * .1, .5, sd))) * np.clip(1 - np.abs(W) ** 5, 0, 1) ** .5 * np.clip(1 - np.abs(U) ** 24, 0, 1) ** .5; G = c + up * .035 + (U * (WK - .015 + .02 * noise(W, U, .4, sd)))[..., None] * V(1, 0, 0) + (W * (L / 2 - .02))[..., None] * d + (h - .006)[..., None] * up; k.grid('snow_cap', G, G[..., :2] / 4)
        else: k.beam('snow_cap', c + up * .05 - V(WK, 0, 0), c + up * .05 + V(WK, 0, 0), L, .05, bev=0, up=up)
    yy = np.linspace(-LK - .05, LK + .05, 19 if hi else 7); S = lambda x, z, e=0: np.stack([yy * 0 + x, yy, zk(np.clip(yy, -LK, LK)) + z], 1)
    for g in (-1, 1):
        k.bar(wl, S(g * (WK + .02), -.22), .13, .30, tint=B * .92); k.bar(wl, S(g * (WK + .05), -.075), .17, .05, tint=B * .75, bev=.0); k.bar('wood_dark', S(g * .55, -.17), .14, .2, tint=(.7, .66, .62), bev=0)
        x = g * (WK + .02)
        for i, y in enumerate((-LK + .12, -LK / 3 * 1.02, LK / 3 * 1.02, LK - .12)):
            e = i in (0, 3); z = float(zk(y)); w = .19 if e else .12; top = z + (1.02 if e else .84); k.beam(wl, (x, y, z - (.75 if e else .32)), (x, y, top), w, w, up=V(0, 1, 0), bev=.02 if e else .012, tint=B * rg.uniform(.85, 1.), cuts=3)
            if e: k.lathe('metal_dark', [(.118, -.12), (.122, -.1), (.122, .0), (.10, .015)], (x, y, top), 12 if hi else 5, (1.1, 1.15, 1.2), caps=(0, 0)); giboshi(k, (x, y, top + .015), .098, 'metal_dark', (1., 1., 1.), snow=.08)
        ym = np.linspace(-LK + .2, LK - .2, 19 if hi else 7); q0 = lambda z: np.stack([ym * 0 + x, ym, zk(ym) + z], 1)
        for z, w, h in ((.80, .10, .085), (.46, .07, .08)): k.bar(wl, q0(z), w, h, tint=B * .95, bev=.012); k.snow(q0(z + h / 2 - .004), w, .065 if z > .6 else .045, step=.24, seg=6)
    # abutment stones and trestle
    for g in (-1, 1): k.box('stone_block', (0, g * (LK - .1), -.22), (2.7, .62, .56), bev=.05, sub=.8, tint=(.7, .76, .86)); k.snowpad((-1.22, g * (LK + .02), .055), .26, .5, .1, n=4); k.snowpad((1.24, g * (LK + .02), .055), .24, .5, .1, n=4)
    for y in (-LK / 3 * 1.02, LK / 3 * 1.02):
        for g in (-1, 1): k.cyl(wl, (g * (WK - .02), y, -1.3), (g * (WK - .08), y, float(zk(y)) - .3), .11, .10, seg=9 if hi else 5, cuts=3 if hi else 0, tint=B * .7, caps=(0, 0))
        k.beam(wl, (-WK - .2, y, float(zk(y)) - .42), (WK + .2, y, float(zk(y)) - .42), .15, .16, tint=B * .8)
    return k
def col_bridge_koi():
    k = Kit(1); ys = np.linspace(-LK - .06, LK + .06, 9)
    for a, b in zip(ys[:-1], ys[1:]):
        za, zb = float(zk(np.clip(a, -LK, LK))) + .03, float(zk(np.clip(b, -LK, LK))) + .03; k.prism('col', [(a, za), (b, zb), (b, zb - .4), (a, za - .4)], (-WK - .1, 0, 0), (WK + .1, 0, 0), V(0, 1, 0), UP); [k.prism('col', [(a, za - .02), (b, zb - .02), (b, zb + .86), (a, za + .86)], (g * (WK + .02) - .1, 0, 0), (g * (WK + .02) + .1, 0, 0), V(0, 1, 0), UP) for g in (-1, 1)]
    for g in (-1, 1): k.box('col', (0, g * (LK - .1), -.22), (2.7, .62, .56))
    return k
AO_bridge_koi = dict(ao=.7, ground=None)
