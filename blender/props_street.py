"""Props, part 1: lanterns, garden wall and gate, stone steps, fence, signpost, banner. Fronts look to -y, z up, metres."""
import math
import numpy as np
from props_kit import *

STONE = 'stone_block'; MONO = 'stone_mono'
SN = (.86, .9, .97)       # shaded snow tint for undersides


# ------------------------------------------------------------------------------------------------ lanterns
def lantern_stone_a():
    """kasuga lantern: hexagonal base, round shaft, platform, fire box, curved roof, jewel; everything under thick snow"""
    S.moss, S.tess = .40, .105; k = dict(n=6, sub=1, a0=math.pi / 6 + math.pi / 6)
    if not S.lod:
        t0, S.tess = S.tess, 9
        for i in range(12):         # lotus petals: turned down on the base, turned up under the tray
            a = i * math.pi / 6 + .1; petal(a, [(.262, .222), (.30, .175), (.318, .142), (.30, .128)], .075); petal(a, [(.15, 1.055), (.215, 1.085), (.275, 1.135), (.302, 1.185)], .082)
        for i in range(6):          # scroll horns at the roof corners, relief on the base
            with at((0, 0, 0), rz=60 * i): q = np.linspace(0, 1, 9); tube(MONO, np.c_[q * 0, -(.40 + .075 * np.sin(q * 2.6)), 1.70 + .10 * q + .015 * np.sin(q * 5)], [.034, .035, .034, .032, .030, .028, .027, .027, .024], n=7, tint=1.15); ball(MONO, .035, (0, -.425, 1.815), 9, 6, tint=1.2)
            with at((0, 0, 0), rz=60 * i + 30): crest(lambda u, v: (u * .045, -.324, .02 + v * .045), tint=(.12, .13, .14)) if i % 2 else None
        brush('ten', lambda u, v: (u * .05, -.124, .87 + v * .055), .2, tint=(.05, .055, .06)); brush('kichi', lambda u, v: (u * .05, -.124, .49 + v * .055), .2, tint=(.05, .055, .06)); S.tess = t0
        icicles((-.33, -.33, 1.585), (.33, -.33, 1.585), 7, .12, .010, 2); icicles((-.38, .1, 1.585), (-.2, .36, 1.585), 4, .1, .009, 3)
    loft(MONO, [(.37, -.16), (.37, .1), (.33, .13), (.3, .13), (.27, .23), (.15, .27), (.001, .27)], **k, bev=.022, ch=.03, tint=1.0)
    lathe(MONO, [(.15, .2), (.155, .3), (.128, .36), (.122, .62), (.15, .645), (.155, .69), (.15, .735), (.122, .76), (.128, 1.0), (.16, 1.06)], n=16, sm=50, tint=1.05)
    loft(MONO, [(.12, 1.02), (.17, 1.05), (.3, 1.15), (.3, 1.235), (.265, 1.25), (.001, 1.25)], **k, bev=.016, ch=.025, tint=1.1)
    loft(MONO, [(.225, 1.245), (.225, 1.295), (.2, 1.3), (.001, 1.3)], **k, tint=1.05); loft(MONO, [(.001, 1.5), (.2, 1.5), (.235, 1.53), (.235, 1.6), (.001, 1.6)], **k, tint=1.05)
    for i in range(6):
        with at((0, 0, 0), rz=60 * i): beam((0, -.236, 1.27), (0, -.236, 1.53), .062, .05, MONO, up=(0, -1, 0), ch=.012, tint=1.15, caps=(0, 0))
        with at((0, 0, 0), rz=60 * i + 30):
            w = .105; grid('glow_paper', [[(-w, -.183, z), (w, -.183, z)] for z in (1.29, 1.4, 1.51)], [[(-w, z), (w, z)] for z in (0, .1, .2)], tint=np.array([[(1, .86, .62)] * 2, [(1, .95, .8)] * 2, [(.8, .66, .42)] * 2]), ao=0)
            if not S.lod: beam((0, -.19, 1.29), (0, -.19, 1.51), .016, .02, 'wood_dark', up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl'); beam((-w, -.19, 1.405), (w, -.19, 1.405), .02, .016, 'wood_dark', ch=0, caps=(0, 0))
    r = dict(n=6, sub=3, a0=k['a0'], lift=.13, lp=1.7)
    loft(MONO, [(.2, 1.585), (.395, 1.575), (.405, 1.655), (.27, 1.725), (.15, 1.79), (.085, 1.815), (.001, 1.815)], **r, bev=.014, ch=.03, tint=1.05)
    loft('snow_cap', [(.365, 1.655), (.392, 1.652), (.41, 1.685), (.4, 1.73), (.345, 1.765), (.25, 1.815), (.15, 1.86), (.08, 1.885), (.001, 1.885)] if not S.lod else [(.4, 1.61), (.425, 1.66), (.38, 1.75), (.12, 1.88), (.001, 1.885)], **r, bev=0, ch=.035, sm=80, noise=(.03, .012, 4), ao=.55)
    lathe(MONO, [(.07, 1.8), (.09, 1.87), (.06, 1.89), (.05, 1.905), (.085, 1.95), (.088, 1.985), (.055, 2.03), (.001, 2.05)], n=14, sm=60, tint=1.15); disk(.082, 1.985, .075, .008, .004, 8, n=14, wr=.04)
    hexcol([(.37, -.16), (.36, .14)], a0=k['a0']); hexcol([(.17, .14), (.15, 1.05)], n=6); hexcol([(.3, 1.08), (.29, 1.25)], a0=k['a0']); hexcol([(.25, 1.25), (.25, 1.6)], a0=k['a0']); hexcol([(.42, 1.6), (.4, 1.72), (.16, 1.88)], a0=k['a0']); hexcol([(.09, 1.85), (.08, 2.05)], n=6)
    anchor('anchor_lamp_1', (0, 0, 1.42), radius=7, power=1.)


def petal(a, prof, w):
    """one raised lotus petal following a radial profile (r, z), at angle a"""
    n = len(prof); W = np.array([.55, 1., .82, .12]) * w; u = np.linspace(-1, 1, 5); c, s = math.cos(a), math.sin(a); P = [[(c * (r + .016 * (1 - q * q)) - s * q * W[i], s * (r + .016 * (1 - q * q)) + c * q * W[i], z + .006 * (1 - q * q)) for q in u] for i, (r, z) in enumerate(prof)]; grid(MONO, P, sm=60, flip=prof[0][1] > prof[-1][1], tint=np.array([.75, 1., 1., .75])[:, None, None] * np.array([.55, 1.1, 1.25, 1.1, .55])[None, :, None] * np.ones(3))


def corbel(w=.055):
    """scrolled green bracket under a tray, lying against the post at x=0 and reaching x=.25"""
    t = np.linspace(0, math.pi / 2, 7); c = [(.25 - .19 * math.sin(a) * 1.0, -.02 - .3 * (1 - math.cos(a)) ** .9) for a in t]; wavy = [(x, z - .018 * math.sin(i * 2.1)) for i, (x, z) in enumerate(c)]; extrude(PLAIN, [(.0, .0), (.25, .0), *wavy, (.0, -.36)], -w / 2, w / 2, tint=GREEN)


def lantern_post_a():
    """ref 6: vermilion post, green brackets, tray, flared paper lantern, heavy snowy roof"""
    R = 'wood_red'; Zp = 1.42
    loft(MONO, [(.2, -.16), (.19, .06), (.16, .09), (.001, .09)], bev=.02, tint=.9); pad(-.19, .19, -.19, .19, .07, .06, .015, .02, 2)
    loft(R, [(.09, .02), (.088, Zp)], ch=.018, bev=0, tint=1.15); loft('metal_dark', [(.097, .1), (.097, .2)], ch=.02, bev=.004, tint=1.2)
    for i in range(4):
        with at((0, 0, Zp - .01), rz=90 * i):
            with at((.085, 0, 0)): corbel()
    loft(R, [(.001, Zp - .02), (.3, Zp - .02), (.32, Zp + .03), (.35, Zp + .035), (.35, Zp + .1), (.001, Zp + .1)], bev=.01, ch=.014, tint=1.2)
    if not S.lod:
        for i in range(4):      # gilded corner fittings of the tray
            with at((0, 0, 0), rz=90 * i + 45): box(-.035, .035, -.497, -.47, Zp + .037, Zp + .098, 'metal_gold', ch=0)
    z0, z1, b0, b1 = Zp + .1, Zp + .56, .225, .275; q = lambda z: b0 + (b1 - b0) * (z - z0) / (z1 - z0)
    for i in range(4):
        with at((0, 0, 0), rz=90 * i):
            beam((-b0, -b0, z0), (-b1, -b1, z1 + .02), .052, .052, R, up=(0, -1, 0), ch=.008, tint=1.2, caps=(0, 0)); f = lambda x, z, d=0.: (x * q(z), -q(z) - d, z); zs, zt = z0 + .1, z1 - .13
            for a, c in ((z0, z0 + .045), (zs - .02, zs + .012), (zt - .012, zt + .022), (z1 - .03, z1 + .02)): box(-q(a) + .02, q(a) - .02, -q((a + c) / 2) - .012, -q((a + c) / 2) + .03, a, c, R, ch=.005, tint=1.2)
            add(R, [f(-1, z0), f(1, z0), f(1, zs), f(-1, zs)], [(0, 1, 2), (0, 2, 3)], sm=0, tint=1.0)
            gz = np.linspace(zs, zt, 4); grid('glow_paper', [[f(x, z, -.012) for x in (-1, -.3, .3, 1)] for z in gz], [[(x * .25, z) for x in (-1, -.3, .3, 1)] for z in gz], tint=np.array([[np.array((1, .92, .76)) * a for a in c] for c in ((.72, .95, .95, .72), (.8, 1.1, 1.1, .8), (.75, .98, .98, .75), (.6, .75, .75, .6))]), ao=0)
            if not S.lod:
                brush(('yuki', 'hi')[i % 2], lambda u, v: f(u * .38, zs + (zt - zs) * (.5 + v * .34), -.006), .2, tint=(.12, .06, .04)); [stud(f(s, z, .014), .0085, mat='metal_gold') for s in (-.97, .97) for z in (z0 + .022, zt + .005, z1 - .01)]
                for x in (-.78, -.5, .5, .78): beam(f(x, zs, .002), f(x, zt, .002), .012, .014, 'wood_dark', up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl', tint=.7)
                for j in (.35, 3.65): z = zs + (zt - zs) * j / 4; beam(f(-.95, z, .003), f(.95, z, .003), .014, .012, 'wood_dark', ch=0, caps=(0, 0), tint=.7)
                add(PLAIN, [f(-1, zt), f(1, zt), f(1, z1), f(-1, z1)], [(0, 1, 2), (0, 2, 3)], sm=0, tint=np.multiply(GREEN, .55))
                for j in range(11): x = -.86 + 1.72 * j / 10; beam(f(x, zt + .02, .002), f(x, z1 - .02, .002), .018, .014, PLAIN, up=(0, -1, 0), ch=0, caps=(0, 0), sides='trl', tint=np.multiply(GREEN, 1.25), var=.15)
            else: add(PLAIN, [f(-1, zt), f(1, zt), f(1, z1), f(-1, z1)], [(0, 1, 2), (0, 2, 3)], sm=0, tint=GREEN)
    # roof: ridge along x, gently curved slopes
    e, h0, h1 = .5, z1 + .045, z1 + .32; t = np.linspace(-1, 1, 9 if not S.lod else 3); prof = [(e * a, h0 + (h1 - h0) * (1 - abs(a)) ** 1.25) for a in t]; W = .5
    box(-.3, .3, -.3, .3, z1 + .01, z1 + .05, R, ch=.008, tint=1.1); gable(-W, W, prof, .05, 'wood_dark', tint=1.25)
    for s in (-1, 1):
        with at((s * .3, 0, z1 + .04), rz=90 * s): extrude(PLAIN, [(-.28, 0), (.28, 0), (0, h1 - h0 - .04)], -.012, .012, tint=(1., .97, .9)); box(-.03, .03, -.03, .01, 0, .22, R, ch=.006, tint=1.2)
        for m in (1, -1): seg = [(s * (W - .02), y * m, z - .05) for y, z in prof[:len(prof) // 2 + 1]]; sweep(R, seg, [(-.022, -.05), (.022, -.05), (.022, .035), (-.022, .035)], tint=1.25, sm=30)
    if not S.lod:
        for x in np.linspace(-.42, .42, 8):
            for m in (-1, 1): beam((x, m * (e - .02), h0 - .06), (x, m * .24, h0 + .03), .032, .036, R, ch=.004, tint=1.1, segs=1)
    snow(-W, W, prof, .12, .045, .035, seed=5, step=.13, uneven=.42); icicles((-.46, -.5, h0 - .035), (.46, -.5, h0 - .035), 9, .15, .010, 1); icicles((-.46, .5, h0 - .035), (.46, .5, h0 - .035), 7, .13, .010, 2)
    if not S.lod:
        [stud((s * .098 * (k == 0), -.098 if k else 0, z), .011, d=(s * (k == 0), -k, 0)) for s in (-1, 1) for k in (0, 1) for z in (.13, .17)]; [stud((s * .20, -.352, Zp + .068), .012, mat='metal_gold') for s in (-1, 0, 1)]
        [stud((x, m * .515, h0 - .012), .009) for x in np.linspace(-.42, .42, 5) for m in (-1, 1)]
    cbox(-.12, .12, -.12, .12, -.16, Zp); cbox(-.34, .34, -.34, .34, Zp - .05, Zp + .1); cbox(-.27, .27, -.27, .27, Zp + .1, z1 + .05); cprism([(-.53, -.53, h0 - .05), (.53, -.53, h0 - .05), (.53, .53, h0 - .05), (-.53, .53, h0 - .05)], [(-.53, -.03, h1 + .13), (.53, -.03, h1 + .13), (.53, .03, h1 + .13), (-.53, .03, h1 + .13)])
    anchor('anchor_lamp_1', (0, 0, (z0 + z1) / 2), radius=8, power=1.1)


def chochin(H, r, h, p, tint, name, mat, ribs=15, vig=.5):
    """hanging paper lantern: black caps, ribbed paper, brush mark on both faces, loop on top (z = H). p: squareness of the belly"""
    top = H - .13; bot = top - h; n = 4 if S.lod else ribs; pr, tn = [], []; R = lambda t: r * (1 - (1 - .56) * abs(2 * t - 1) ** p)
    for i in range(n + 1):
        t = i / n; g = 1 - vig * abs(2 * t - .9) ** 2; pr.append((R(t), bot + .035 + (h - .07) * t)); tn.append(np.multiply(tint, g))
        if i < n and not S.lod: tm = (i + .5) / n; pr.append((R(tm) - .010, bot + .035 + (h - .07) * tm)); tn.append(np.multiply(tint, g * .62))
    lathe(mat, pr, n=22, sm=75, tint=np.array(tn), ao=0); c = r * .6
    for a, b in ((bot, bot + .045), (top - .045, top)): lathe('wood_dark', [(.001, a), (c, a), (c + .008, a + .01), (c + .008, b - .01), (c, b), (.001, b)], n=18, sm=50, tint=.42)
    disk(c - .01, top, .035, .004, .0, 3, n=14)
    if S.lod: return
    for s in (-1, 1): tube('wood_dark', [(s * c * .8, 0, top), (s * c * .74, 0, top + .06), (0, 0, top + .1)], .006, n=5, tint=.5)
    a = np.linspace(-math.pi / 2, math.pi * 1.5, 11); tube('metal_dark', [(.022 * math.cos(q), 0, H - .022 + .022 * math.sin(q)) for q in a], .0055, n=5, caps=False)
    lathe('fabric_red' if mat == 'glow_red' else 'wood_dark', [(.001, bot - .075), (.018, bot - .075), (.012, bot - .035), (.016, bot - .02), (.006, bot - .01), (.006, bot + .01)], n=8, tint=1.1 if mat == 'glow_red' else .6)      # small tassel
    for s in (0, 180):
        with at((0, 0, 0), rz=s):
            zz = (top + bot) / 2; k = r * .62
            def f(u, v): x, z = u * k, zz + v * k * 1.25; q = R((z - bot - .035) / (h - .07)) + .004; return x, -math.sqrt(max(q * q - x * x, 1e-6)), z
            brush(name, f, .2)


def lantern_red(): chochin(.9, .225, .68, 2.6, (1.0, .82, .7), 'sake', 'glow_red'); anchor('anchor_lamp_1', (0, 0, .42), color='red', radius=8, power=1.)
def lantern_white(): chochin(.8, .2, .58, 4.2, (1.0, .95, .84), 'yuki', 'glow_paper'); anchor('anchor_lamp_1', (0, 0, .37), radius=7, power=1.)


# ------------------------------------------------------------------------------------------------ garden wall
WP = [(-.4, 1.86), (-.27, 1.915), (-.13, 1.985), (0, 2.09), (.13, 1.985), (.27, 1.915), (.4, 1.86)]


def wall_run(x0, x1, posts, tile=True, seed=0):
    """plastered wall under a small tiled roof, seen the same from both sides"""
    W = 'wood_dark'; xs = [x0, x1] if S.lod else np.linspace(x0, x1, max(2, round((x1 - x0) / .5) + 1))
    for s in (0, 180):
        with at(((x0 + x1) / 2, 0, 0), rz=s):
            a, b = -(x1 - x0) / 2, (x1 - x0) / 2
            grid(PLAIN, [[(x, -.11, z) for x in np.linspace(a, b, len(xs))] for z in ((.38, 1.75) if S.lod else (.38, .7, 1.2, 1.75))], [[(x, z) for x in np.linspace(a, b, len(xs))] for z in ((.38, 1.75) if S.lod else (.38, .7, 1.2, 1.75))], tint=np.array([[(.8, .79, .8)] * len(xs)] + [[(.98, .97, .95)] * len(xs)] * ((1 if S.lod else 3))))
            if S.lod: plane(STONE, a, b, -.6, .38, -.19); flat(STONE, a, b, -.19, 0, .38)
            else:       # squared field stones; the pattern closes at the module ends
                r = rnd('st', s, seed); z = -.6
                for hh, off in ((.62, 0), (.36, .3)):
                    n = max(1, round((b - a) / .58)); w = (b - a) / n; cuts = [a] + [a + w * (i + (r.random() - .5) * .35) + (0 if off == 0 else w * .5) for i in range(1, n if off == 0 else n - 1)] + [b]
                    for c, d in zip(cuts, cuts[1:]): j = r.random() * .018; box(c + .004, d - .004, -.19 - j, .02, z, z + hh - .008, STONE, ch=.022, tint=.82 + .32 * r.random(), segs=1)
                    z += hh
            pad(a, b, -.2, -.1, .375, .045, .01, .005, seed + s, tile=True, uneven=.5) if not S.lod else None
            for z, hh in ((.42, .1), (1.7, .11)): beam((a, -.115, z), (b, -.115, z), .05, hh, W, ch=.01, caps=(0, 0) if tile else (1, 1), tint=1.2, sides='trb')
            beam((a, -.112, 1.3), (b, -.112, 1.3), .03, .05, W, ch=.006, caps=(0, 0), tint=1.2, sides='trb')
            for x in posts: px = (x - (x0 + x1) / 2) * (1 if s == 0 else -1); beam((px, -.125, .38), (px, -.125, 1.8), .15 - .012 * (x > x1 - .01), .07 - .008 * (x > x1 - .01), W, up=(0, -1, 0), ch=.012, tint=1.25, caps=(0, 0), var=0)
            if not S.lod: [beam((x + .1 + a, -.36, 1.832), (x + .1 + a, -.08, 1.90), .05, .055, W, ch=.006, segs=1, tint=1.35) for x in np.arange(0, b - a - .05, .2)]
    box(x0, x1, -.1, .1, 1.74, 1.98, W, ch=0, tint=1.05, caps=(1, 1))
    gable(x0, x1, WP, .05, 'tile_roof', tint=1.1); tiles(x0, x1, WP, .25, .042, tint=1.15); beam((x0, 0, 2.1), (x1, 0, 2.1), .16, .1, 'tile_roof', ch=.02, caps=(1, 1), tint=1.05)
    P = [(y, z + .035) for y, z in WP[:3]] + [(-.07, 2.15), (.07, 2.15)] + [(y, z + .035) for y, z in WP[-3:]]
    if S.lod: P = [P[0], P[3], P[4], P[-1]]
    snow(x0, x1, P, .115, .02, .03, seed=seed, step=.2, tile=tile, uneven=.25); cbox(x0, x1, -.19, .19, -.6, .4); cbox(x0, x1, -.14, .14, .4, 1.86); cprism([(x0, -.42, 1.86), (x1, -.42, 1.86), (x1, .42, 1.86), (x0, .42, 1.86)], [(x0, -.2, 2.2), (x1, -.2, 2.2), (x1, .2, 2.2), (x0, .2, 2.2)])


def wall_a(): wall_run(-2, 2, (-2, 0, 2), seed=1)


def wall_corner():
    k = dict(bev=.02, ch=.03); loft(STONE, [(.4, -.6), (.4, .3), (.37, .42), (.001, .42)], **k, tint=.95); pad(-.38, .38, -.38, .38, .4, .05, .012, .01, 6); loft(PLAIN, [(.27, .42), (.27, 1.95)], bev=0, ch=.01, tint=.97)
    for i in range(4):
        with at((0, 0, 0), rz=90 * i):
            beam((-.255, -.255, .4), (-.255, -.255, 2.0), .11, .11, up=(0, -1, 0), ch=.014, tint=1.25, caps=(0, 0))
            for z, h in ((.47, .1), (1.3, .06), (1.9, .12)): box(-.22, .22, -.292, -.2, z - h / 2, z + h / 2, ch=.01, tint=1.2)
            if not S.lod: [beam((x, -.43, 1.99), (x, -.2, 2.03), .05, .055, ch=.006, segs=1, tint=1.35) for x in (-.33, -.165, 0, .165, .33)]
    r = dict(n=4, sub=3, lift=.05, lp=2.5); loft('tile_roof', [(.2, 2.0), (.455, 2.0), (.465, 2.05), (.3, 2.13), (.14, 2.25), (.07, 2.3), (.001, 2.3)], **r, bev=.01, ch=.02, tint=1.1)
    loft('snow_cap', [(.43, 2.035), (.475, 2.03), (.495, 2.075), (.48, 2.135), (.42, 2.18), (.27, 2.25), (.14, 2.35), (.001, 2.38)] if not S.lod else [(.47, 2.03), (.49, 2.09), (.4, 2.19), (.12, 2.36), (.001, 2.38)], **r, bev=0, ch=.1, sm=80, noise=(.03, .012, 3), ao=.55)
    lathe('tile_roof', [(.075, 2.28), (.085, 2.37), (.05, 2.39), (.075, 2.43), (.07, 2.47), (.03, 2.51), (.001, 2.52)], n=12, tint=1.2); disk(.066, 2.475, .05, .008, .0, 5, n=12)
    cbox(-.4, .4, -.4, .4, -.6, .42); cbox(-.31, .31, -.31, .31, .42, 2.0); f = lambda a, z: [(-a, -a, z), (a, -a, z), (a, a, z), (-a, a, z)]; cprism(f(.48, 2.0), f(.46, 2.14)); cprism(f(.46, 2.14), f(.13, 2.36)); cbox(-.09, .09, -.09, .09, 2.3, 2.52)


def lathe_ball(x, z): ball('metal_gold', .034, (x, -.092, z), 8, 5, sq=(1, .5, 1))


def wall_gate():
    """roofed garden gate: two main posts, plank leaves folded back, tiled gable. Clear opening 2.1 x 2.3"""
    W = 'wood_dark'; [wall_run(a, b, (), tile=True, seed=q) for a, b, q in ((-2, -1.3, 3), (1.3, 2, 4))]
    for s in (-1, 1):
        x = s * 1.2; loft(STONE, [(.24, -.6), (.24, .1), (.2, .14), (.001, .14)], o=(x, 0, 0), bev=.02, tint=.95); loft(W, [(.13, .1), (.13, 2.62)], o=(x, 0, 0), bev=0, ch=.022, tint=1.3); loft('metal_dark', [(.138, .16), (.138, .34)], o=(x, 0, 0), bev=.004, ch=.022, tint=1.3); cbox(x - .24, x + .24, -.24, .24, -.6, .14); cbox(x - .14, x + .14, -.14, .14, .14, 2.62)
        y = .72; loft(STONE, [(.17, -.6), (.17, .06), (.14, .1), (.001, .1)], o=(x, y, 0), bev=.02, tint=.95); loft(W, [(.075, .08), (.075, 2.4)], o=(x, y, 0), bev=0, ch=.014, tint=1.2); cbox(x - .1, x + .1, y - .1, y + .1, -.6, 2.4)
        for z in (.7, 2.2): beam((x, -.02, z), (x, y + .16, z), .07, .13, W, tint=1.2)
        # leaf folded back against the brace
        X = s * 1.045
        with at((X, .14, 0), rz=90):
            for i in range(5): a = .02 + i * .19; box(a, a + .183, -.022, .022, .16, 2.2, W, ch=.006, tint=1.05, var=.2, segs=1)
            for z in (.42, 1.2, 1.98): [box(.0, .98, q - .018, q + .018, z - .05, z + .05, W, ch=.006, tint=1.35) for q in (-.03, .03)]
            if not S.lod: [ball('metal_dark', .024, (.1 + .26 * i, q, z), 6, 3, tint=1.6) for i in range(4) for z in (.42, 1.2, 1.98) for q in (-.047, .047)]
        cbox(min(X - s * .03, X + s * .15), max(X - s * .03, X + s * .15), .14, 1.12, .14, 2.2)
    box(-1.62, 1.62, -.09, .09, 2.3, 2.52, W, ch=.018, tint=1.3); box(-1.5, 1.5, -.075, .075, 2.62, 2.8, W, ch=.016, tint=1.2); box(-1.34, 1.34, -.03, .03, 2.5, 2.64, PLAIN, ch=0, tint=.95); cbox(-1.6, 1.6, -.14, .14, 2.3, 2.8)
    for x in (-.6, 0, .6): box(x - .05, x + .05, -.05, .05, 2.5, 2.66, W, ch=.01, tint=1.25)
    for x in (-1.2, 0, 1.2): beam((x, -.86, 2.62), (x, .86, 2.62), .12, .14, W, tint=1.3)
    for y in (-.76, .76): beam((-1.62, y, 2.72), (1.62, y, 2.72), .11, .11, W, tint=1.25)
    t = np.linspace(-1, 1, 7); E, z0, z1 = 1.0, 2.76, 3.32; prof = [(E * a, z0 + (z1 - z0) * (1 - abs(a)) ** 1.3) for a in (t if not S.lod else (-1, -.5, 0, .5, 1))]; X = 1.78
    gable(-X, X, prof, .07, 'tile_roof', tint=1.1); tiles(-X, X, prof, .254, .05, tint=1.15); beam((-X - .03, 0, z1 + .04), (X + .03, 0, z1 + .04), .2, .16, 'tile_roof', ch=.03, tint=1.1)
    for s in (-1, 1):
        for m in (1, -1): sweep(W, [(s * (X - .05), y * m, z - .07) for y, z in prof[:len(prof) // 2 + 1]], [(-.025, -.1), (.025, -.1), (.025, .03), (-.025, .03)], tint=1.4, sm=30)
        with at((s * 1.2, 0, 2.78), rz=90 * s): extrude(PLAIN, [(-.62, 0), (.62, 0), (.25, .26), (0, .5), (-.25, .26)], -.02, .02, tint=.95)
        box(s * (X + .03) - .03, s * (X + .03) + .03, -.13, .13, z1 - .04, z1 + .2, 'tile_roof', ch=.03, tint=1.3)
    if not S.lod:
        for x in np.linspace(-X + .12, X - .12, 17):
            for m in (-1, 1): beam((x, m * (E - .05), z0 - .05), (x, m * .1, z1 - .16), .05, .06, W, ch=0, segs=1, tint=1.45)
    P = [(y, z + .04) for y, z in prof]; P[len(P) // 2] = (0, z1 + .1); snow(-X, X, P, .16, .04, .04, seed=9, step=.22, uneven=.25); icicles((-1.66, -1.02, z0 + .0), (1.66, -1.02, z0 + .0), 19, .2, .012, 4)
    if not S.lod:       # crest board on the beam, nail covers
        with at((0, -.095, 2.41)): box(-.15, .15, -.02, .01, -.14, .14, W, ch=.008, tint=1.9); crest(lambda u, v: (u * .105, -.022, v * .105), tint=(1.0, .62, .14))
        [(lathe_ball(s * q, 2.41)) for s in (-1, 1) for q in (1.2, .62)]
    f = lambda a, z: [(-X - .03, -a, z), (X + .03, -a, z), (X + .03, a, z), (-X - .03, a, z)]; cprism(f(1.03, z0 - .06), f(1.0, z0 + .16)); cprism(f(1.0, z0 + .16), f(.5, z0 + .37)); cprism(f(.5, z0 + .37), f(.06, z1 + .24))
    box(-1.05, 1.05, -.12, .12, -.3, .05, STONE, ch=.02, tint=.9); cbox(-1.05, 1.05, -.12, .12, -.3, .05)


# ------------------------------------------------------------------------------------------------ ground
def steps_a():
    """five worn steps between low side stones: rises 1.0 over 2.4 m, lowest at the front (-y)"""
    S.tess = .42      # 53 of these stand in the level
    for i in range(5):
        z, y = .2 * (i + 1), -1.2 + .48 * i; r = rnd('step', i); cuts = [-1.46, *sorted((-.5 - (i % 2) * .22 + (r.random() - .5) * .25, .62 - (i % 2) * .3 + (r.random() - .5) * .2)), 1.46] if not S.lod else [-1.46, 1.46]
        for a, b in zip(cuts, cuts[1:]): k = r.random(); box(a + .004, b - .004, y - .018 - .012 * k, y + .56, z - (.42 if i == 0 else .3), z - .006 * k, MONO, ch=.026, tint=1.3 + .35 * r.random(), segs=max(1, round((b - a) / .5)))
        cbox(-1.46, 1.46, y - .02, y + .5, z - .6, z)
        # one drift per step, left where nobody walks: thin along the riser, deep towards the sides
        x = np.linspace(-1.455, 1.455, 5 if S.lod else 27); n = wob(x * 3.1, x * 0 + i * 3., i + 2); d = np.clip(.055 + .37 * smooth(.35, 1.25, np.abs(x + .12 * math.sin(i * 2.2))) + .055 * n, .03, .44); h = .022 + .05 * smooth(.3, 1.3, np.abs(x)) + .008 * n; yb = y + .475
        V = ((1.0, -.006), (.985, .4), (.9, .72), (.6, .96), (0, 1.02)) if not S.lod else ((1., 0), (.8, .9), (0, 1)); grid('snow_cap', [np.c_[x, yb - d * f, z - .004 + (h * g if g > 0 else h * 0 + g)] for f, g in V], [np.c_[x, yb - d * f] for f, g in V], sm=80, ao=.6)
    for s in (-1, 1):     # side stones, one per half flight, following the slope
        g = lambda y: .26 + (y + 1.2) / 2.4; a, b = sorted((s * 1.45, s * 1.71))
        for q, (y0, y1) in enumerate(((-1.2, 0), (0, 1.2)) if not S.lod else ((-1.2, 1.2),)): sweep(MONO, [(s * 1.58, y0 + .004, g(y0)), (s * 1.58, y1 - .004, g(y1))], [(-.12, -.48), (.12, -.48), (.12, -.022), (.098, 0), (-.098, 0), (-.12, -.022)], sm=30, tint=1.45 + .1 * q)
        Y = np.linspace(-1.2, 1.2, 2 if S.lod else 11); w = [(-.125, -.012), (-.13, .015), (-.1, .055), (-.04, .078), (.04, .078), (.1, .055), (.13, .015), (.125, -.012)]; sweep('snow_cap', [(s * 1.58, y, g(y)) for y in Y], (w if not S.lod else [w[0], w[2], w[5], w[7]])[::-1], sm=80, ao=.5, scale=1 + .13 * np.sin(Y * math.pi / 1.2 * 2 + s) - .13 * math.sin(s))
        cprism([(a, -1.2, -.4), (b, -1.2, -.4), (b, 1.2, .4), (a, 1.2, .4)], [(a, -1.2, .32), (b, -1.2, .32), (b, 1.2, 1.32), (a, 1.2, 1.32)])


def stepstone_a(): loft(MONO, [(.36, -.15), (.41, -.05), (.425, .045), (.4, .08), (.001, .085)], n=14, ch=0, bev=.02, noise=(.07, .0, 6), sq=(1, .88), sm=60, tint=1.3); disk(.375, .075, .055, .012, .0, 6, n=22, wr=.075, sq=(1, .88)); hexcol([(.41, -.15), (.4, .125)], n=8)


def fence_a():
    """ref 12: round-topped posts and two rails, each wearing its snow; module of 3 m, posts at the pitch so that modules chain"""
    for i in range(4):
        x = -1.125 + .75 * i; r = rnd('f', i); h = 1.04 + .05 * r.random(); loft('wood_dark', [(.055, -.16), (.052, h - .03), (.036, h), (.001, h)], ch=.014, bev=.006, o=(x, 0, 0), tint=1.35 + .15 * r.random()); disk(.056, h - .012, .075, .012, .012, i, n=12, o=(x, 0), wr=.06)
    for z in (.42, .82): beam((-1.5, .0, z), (1.5, .0, z), .05, .085, tint=1.3, caps=(1, 1)); snow(-1.49, 1.49, [(-.024, z + .042), (.024, z + .042)], .042, .01, .008, int(z * 10), step=.22, uneven=.4)
    cbox(-1.5, 1.5, -.1, .1, -.16, .9)


# ------------------------------------------------------------------------------------------------ signs
def signpost_a():
    W = 'wood_dark'; loft(W, [(.062, -.16), (.058, 1.98)], ch=.012, bev=0, tint=1.4); disk(.12, .0, .07, .05, .01, 3, n=14)
    for z, s, n, rz in ((1.6, 1, 'yama', 7), (1.3, -1, 'mizu', -6)):
        with at((0, -.075, z), rz=rz):
            p = [(-.24, -.1), (.3, -.1), (.42, 0), (.3, .1), (-.24, .1)]; extrude('wood_light', [(s * x, y) for x, y in p], -.02, .02, tint=1.15); brush(n, lambda u, v: (s * .05 + u * .075, -.0225, v * .08), .22); a, b = sorted((s * -.235, s * .3)); snow(a, b, [(-.018, .1), (.018, .1)], .045, .012, .012, int(z * 10), step=.12)
            for x in (-.03, .03): S.lod or ball('metal_dark', .012, (x - s * .0, -.022, .07), 6, 4, tint=1.5)
    prof = [(-.17, 1.98), (0, 2.1), (.17, 1.98)]; gable(-.26, .26, prof, .025, W, tint=1.4); snow(-.26, .26, prof, .085, .025, .025, 4, step=.12); cbox(-.1, .1, -.1, .1, -.16, 2.0); cbox(-.27, .27, -.16, .16, 1.98, 2.15)


def nobori_a():
    """tall banner on a bamboo pole; the cloth carries _WIND: 0 at the pole, 1 at the free lower corner"""
    px = -.32; loft(MONO, [(.19, -.16), (.18, .1), (.14, .15), (.001, .15)], n=8, bev=.025, o=(px, 0, 0), tint=.95); disk(.16, .14, .06, .012, .005, 2, n=16, o=(px, 0)); zs = [.1, .55, 1.05, 1.6, 2.2, 2.8, 3.4, 3.95, 4.36]
    lathe('wood_light', [q for z in zs[:-1] for q in ((.03 - z * .0035, z), (.036 - z * .0035, z + .012), (.03 - z * .0035, z + .024))] + [(.014, 4.34), (.001, 4.345)] if not S.lod else [(.032, .1), (.016, 4.34)], (px, 0, 0), n=8, tint=(1.15, 1.2, .85)); ball('metal_gold', .03, (px, 0, 4.37), 8, 6); disk(.02, 4.385, .02, .006, 0, 2, n=8, o=(px, 0))
    beam((px - .03, 0, 4.2), (.4, 0, 4.2), .022, .022, 'wood_light', ch=.004, tint=1.1); snow(px + .06, .39, [(-.01, 4.211), (.01, 4.211)], .03, .008, .005, 2, step=.12, uneven=.5)
    x0, x1, z0, z1 = px + .055, .39, 1.05, 4.15; nx, nz = (2, 6) if S.lod else (8, 26); shape = lambda u, v: np.stack([x0 + (x1 - x0) * u - .015 * np.sin(v * 7) * u, (.035 * np.sin(v * 9 + u * 2.4) * (1 - v * .6) + .02 * np.sin(u * 5 + v * 4)) * u, z0 + (z1 - z0) * v - .02 * u * (1 - v)], -1)
    def wind(W): u, v = np.clip((W[:, 0] - x0) / (x1 - x0), 0, 1), np.clip((z1 - W[:, 2]) / (z1 - z0), 0, 1); return u ** 1.1 * (.18 + .82 * v ** .9) * .95
    S.wind = wind; U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); P = shape(U, V); tn = np.where((V > .955)[..., None] | (V < .03)[..., None], .55, 1.15) * np.ones(3); grid('fabric_red', P, np.stack([P[..., 0], P[..., 2]], -1), tint=tn, sm=80, ao=.7)
    def on(cx, cz, r, d): return lambda a, b: (lambda q: q + A(0, d, 0))(shape(np.array(cx + a * r / (x1 - x0)), np.array((cz + b * r - z0) / (z1 - z0))))
    for d in (-.005, .005):
        crest(on(.5, 3.72, .22, d), far=True); W_ = (1.05, 1.02, .95)
        for z, h in ((3.38, .018), (3.3, .018), (1.42, .09)): grid(PLAIN, np.array([[on(.5, z, .3, d)(a, b) for a in np.linspace(-1.08, 1.08, 3 if S.lod else 9)] for b in (-h / .3, h / .3)]), sm=80, tint=W_, ao=.3)
        for n, z in (('yuki', 2.85), ('yama', 2.3)): g = on(.5, z, .21, d); brush(n, lambda u, v: g(u * (1 if d < 0 else -1), v), .22, tint=W_)
    S.wind = None
    if not S.lod:
        for z in np.linspace(1.12, 4.08, 9): hoop('fabric_red', .036, z, .01, 8, (px + .008, 0, 0), k=4, tint=.7); box(px + .03, px + .062, -.006, .006, z - .02, z + .02, 'fabric_red', ch=0, tint=.7)
    hexcol([(.19, -.16), (.17, .16)], n=6, o=(px, 0, 0)); cbox(px - .1, px + .1, -.1, .1, .16, 4.35)
