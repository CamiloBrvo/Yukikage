"""Props, part 3: the things of a household in winter: tools, straw clothes, food drying under the eaves, pots, umbrellas, fire, hens. Fronts look to -y, z up, metres.
(w) leans or hangs against a wall lying just behind it, (h) hangs: its cord ends at the top"""
import math
import numpy as np
from props_kit import *

MONO = 'stone_mono'; WD = 'wood_dark'; WL = 'wood_light'; TAU = 2 * math.pi; IRON = 'metal_dark'
GLZ = 'ceramic_glaze'; CREAM = (1.02, .97, .86); LEAF = (.10, .2, .05); CLAY = (.42, .2, .11); CELADON = (.36, .47, .38); BLUE = (.09, .15, .32); GLAZE = (.13, .075, .045); ASH = (.5, .48, .45)
STRAW_END = (1.3, 1.25, 1.1)


def lean(o, deg, rz=0): return at(o, rx=-deg, rz=rz)
def pot(prof, o=(0, 0, 0), tint=CLAY, rim=None, n=16, dark=True):
    """thrown pot: (r, z) from the foot up; the inside goes down dark"""
    p = np.asarray(prof, float); r, z = p[-1]; q = np.r_[p, [(r - .008, z + .004), (r - .016, z - .004), (r * .8, z - .05), (.001, z - .055)]] if dark else p; t = np.array([tint] * len(p) + ([tint, np.multiply(tint, .6), np.multiply(tint, .2), np.multiply(tint, .12)] if dark else []), float); g = rnd('pot', *o); t[1:len(p) - 1] *= (.85 + .3 * g.random(len(p) - 2))[:, None]
    if rim is not None: t[len(p) - 1:len(p) + 1] = rim
    if S.lod: lathe(PLAIN, rdp(p, .02), o, n=6, sm=60, tint=tint); return
    lathe(GLZ, q, o, n=n, sm=60, tint=t * GLAZE_K, uvk=1.3)


def staves(r0, r1, h, o=(0, 0, 0), n=16, hoops=(.2, .75), tint=1.05, fill=None, rope_=True):
    """coopered tub: separate staves, bamboo or rope hoops, a floor. fill: (height 0..1, material, tint)"""
    with at(o):
        if S.lod: lathe(WL, [(r0, 0), (r1, h), (r1 - .02, h), (r0 - .02, h * .5), (.001, h * .5)], n=8, sm=40, tint=tint)
        else:
            g = rnd('st', r0, h, *o)
            for i in range(n):
                a, b = i * TAU / n + .0013 / r1, (i + 1) * TAU / n - .0013 / r1; dz = .004 * g.random(); u = np.linspace(a, b, 3); pr = [(r0, 0), (r1, h - dz), (r1 - .018, h - dz), (r0 - .018, .02)]; P = np.array([[(p * math.cos(x), p * math.sin(x), z) for x in u] for p, z in pr]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))]; grid(WL, P, np.stack(np.meshgrid(s, u * r1 + g.random() * 2, indexing='ij'), -1), sm=40, tint=np.array([.92, 1.12, 1.3, .7])[:, None, None] * np.ones((4, 3, 3)) * tint * (.85 + .3 * g.random()))
            lathe(WL, [(r0 - .01, h * .12), (.001, h * .12)], n=n, tint=tint * .6)
            for q in hoops: r = r0 + (r1 - r0) * q; hoop('straw', r + .006, h * q, .009, tint=.75) if rope_ else lathe(IRON, [(r + .001, h * q - .011), (r + .005, h * q - .011), (r + .005 + .022 * (r1 - r0) / h, h * q + .011), (r + .001, h * q + .011)], n=n, sm=30, tint=1.5)
        if fill: q, m, t = fill; lathe(m, [(r0 + (r1 - r0) * q - .017, h * q), (.001, h * q + (.02 if m != 'glass_ice' else 0))], n=8 if S.lod else n, sm=80, tint=t)


# ------------------------------------------------------------------------------------------------ tools
def broom_a():
    """(w) two brooms: one of bamboo twigs, one of rice straw"""
    with lean((-.1, -.33, .02), 13, rz=0):
        cane((0, 0, .3), (.01, 0, 1.45), .013, bend=.012); g = rnd('b')
        n = 14 if S.lod else 66
        for i in range(n):
            a = g.random() * TAU; q = math.sqrt(g.random()); r0, r1 = .022 * q, (.05 + .11 * q); c, s = math.cos(a), math.sin(a); l = .34 + .1 * g.random(); p = [(c * r0, s * r0, .46), (c * (r0 + r1 * .3), s * (r0 + r1 * .3) * .7, .3), (c * r1, s * r1 * .6, .46 - l * (.96 if q > .5 else 1.05))]; tube(WD, p if not S.lod else [p[0], p[2]], [.004, .0034, .0016] if not S.lod else [.012, .012], n=3, tint=np.multiply((1.5, 1.3, 1.1), .7 + .6 * g.random()), caps=False)
        for z in (.47, .43, .385): hoop('straw', .028 + (.47 - z) * .16, z, .0085, tint=.7)
        lathe(WD, [(.03, .37), (.034, .42), (.02, .5), (.013, .52)], n=9, tint=1.1)
    with lean((.17, -.2, .02), 9, rz=-6):
        tube(WL, [(0, 0, .28), (0, 0, 1.12)], .0125, n=7, tint=.9); b = [(.03, .5), (.055, .4), (.07, .28), (.095, .0), (.001, .0)][::-1]; lathe('straw', [(.001, .0), (.1, .0), (.072, .24), (.05, .4), (.022, .52), (.013, .54)], n=14, sm=50, tint=1.05) if S.lod else None
        if not S.lod:
            with at((0, 0, 0), sc=1): P = np.array([[(r * math.cos(a) * 1.35, r * math.sin(a) * .55, z) for a in np.arange(26) / 26 * TAU] for r, z in ((.105, .0), (.098, .1), (.078, .24), (.056, .38), (.03, .48), (.014, .54))]); P[:, ::2] *= A(.9, .9, 1); P[0, ::2, 2] += .03; P[0, ::3, 2] += .02; grid('straw', P, np.stack(np.meshgrid(np.array([0, .1, .24, .38, .48, .54]), np.arange(27) * .025, indexing='ij'), -1), wrap=True, sm=20, tint=np.where(np.arange(26) % 2, 1.15, .7)[None, :, None] * np.ones((6, 1, 3)))
            for z in (.2, .3, .4, .47): rr = float(np.interp(z, (.0, .1, .24, .38, .48), (.105, .098, .078, .056, .03))); hoop('fabric_red' if z == .3 else 'straw', rr + .003, z, .007, n=16, tint=1.1 if z == .3 else .6, sq=(1.35, .58))
            fringe((0, 0, 0), .095, .04, .07, 40, out=.0, sq=(1.35, .55), w=.006)
    disk(.15, -.01, .05, .03, .01, 3, n=16, o=(-.08, -.36), wr=.14)


def shovel_a():
    """(w) wooden snow shovel and a second, narrower one"""
    for x, rz, w, L, s in ((-.08, 0, .15, .86, 1), (.17, -8, .105, .8, 0)):
        with lean((x, -.33 + .1 * (1 - s), .0), 12, rz=rz):
            tube(WL, [(0, 0, .36), (.004, .003, .36 + L * .5), (0, 0, .4 + L)], [.018, .0165, .0175], n=8, tint=.95 + .2 * s); beam((-.07, 0, .41 + L), (.07, 0, .41 + L), .032, .032, WL, ch=.009, tint=1.05)
            # blade: slightly hollow board, worn thin at the lip, iron shoe
            u = np.linspace(-1, 1, 3 if S.lod else 9); v = np.array([0, .02, .2, .36, .42]) if not S.lod else np.array([0, .42]); f = lambda d: np.array([[(a * w * (1 if q < .37 else .7), -.03 * (1 - a * a) + d * (.3 + .7 * min(q / .2, 1)) + .0, q) for a in u] for q in v]); ug = np.stack(np.meshgrid(v, u * w, indexing='ij'), -1)
            grid(WL, f(-.011), ug, tint=1.05, sm=50); grid(WL, f(.011), ug, flip=True, tint=.95, sm=50)
            for e in (0, -1): P = np.stack([f(-.011)[:, e], f(.011)[:, e]]); grid(WL, P, tint=1.35)
            P = np.stack([f(-.011)[-1], f(.011)[-1]]); grid(WL, P, tint=1.3)
            box(-.03, .03, -.05, -.012, .22, .5, WL, ch=.009, tint=.9)
            if not S.lod: grid(IRON, np.array([[(a * w * 1.01, -.03 * (1 - a * a) + d, z) for a in u] for d, z in ((-.013, .05), (-.01, -.004), (.01, -.004), (.013, .05))])[::-1], tint=1.7, sm=20); [stud((q * w * .8, -.03 * (1 - q * q * .64) - .013, .036), .007) for q in (-1, -.33, .33, 1)]; rope([(-.032, -.052, .3 + .006 * k) if k % 2 else (.032, -.052, .3 + .006 * k) for k in range(8)], .005, tint=.7)
            pad(-w * .8, w * .8, -.075, -.03, .02, .11, .015, .01, 4 + s, step=.05)
    disk(.24, -.01, .07, .03, .01, 8, n=18, o=(.02, -.36), wr=.12, sq=(1, .6))


def boot(o, rz, tint=1., fall=0):
    """yukigutsu: boot of woven straw"""
    with at(o, rz=rz, rx=fall):
        f = lambda p: smin(.07, caps(p, (0, .05, .05), (0, -.12, .045), .062, .055), caps(p, (0, .055, .06), (0, .06, .27), .062, .07)); g = lambda p: smax(.02, smax(.012, f(p), p[..., 2] - .285), -p[..., 2])
        surf('straw', g, (-.09, -.21, 0), (.09, .16, .29), .034, tint=tint, col=lambda P, N: (.72 + .5 * (np.sin(P[:, 2] * 260 + P[:, 1] * 60 * (P[:, 2] < .1)) > -.2) * (.8 + .3 * n3(P, 30)))[:, None] * np.ones(3), lodk=2.6)
        if S.lod: return
        lathe('straw', [(.058, .2885), (.001, .2885)], (0, .059, 0), n=14, tint=.12)
        for z, r in ((.285, .072), (.2, .069), (.125, .071)): hoop('straw', r, z, .008, o=(0, .059, 0), tint=.7)
        rope(curve([(-.066, .02, .115), (-.04, -.055, .118), (.03, -.075, .1), (.064, -.01, .1)]), .007, tint=.62); rope(curve([(.066, .02, .115), (.04, -.055, .118), (-.03, -.075, .1), (-.064, -.01, .1)]), .007, tint=.62); fringe((0, .06, 0), .07, .29, -.05, 30, out=.012, w=.006)
        a = np.linspace(0, TAU, 30); rope(np.stack([.06 * np.sin(a) * (1 + .05 * np.cos(a)), -.035 - .125 * np.cos(a), a * 0 + .008], 1), .009, tint=.75)


def boots_a():
    """two pairs of straw snow boots, one still white with snow, one boot fallen"""
    boot((-.27, -.02, 0), 8); boot((-.11, .0, 0), -4, .95); boot((.12, .02, 0), 12, .8); boot((.29, .06, 0), -14, .82)
    disk(.16, -.012, .035, .02, .0, 3, n=18, o=(-.2, -.12), wr=.16, sq=(1.1, .6)); S.lod or [ball('snow_cap', .034, p, 8, 5, sq=(1.25, 1.5, .5), noise=.2, seed=i) for i, p in enumerate(((-.27, -.15, .098), (-.115, -.13, .098)))]


def geta(o, rz=0, cord=(.62, .06, .05), flip=False, tint=1.):
    with at(o, rz=rz, ry=180 if flip else 0):
        H = .055; n = 5 if S.lod else 13; t = np.linspace(-1, 1, n); w = .05 * (1 - .28 * np.abs(t) ** 4.); top = np.array([[(x, y * .118, H + .018 * (1 if S.lod else 1) + .004 * abs(y) ** 3) for y in t] for x in (0, 1)]); P = np.array([np.c_[-w, t * .118, t * 0 + z] for z in (H, H + .02)] + [np.c_[w, t * .118, t * 0 + z] for z in (H + .02, H)]); P = np.concatenate([P, P[:1]]); grid(WL, P, np.stack(np.meshgrid(np.array([0, .02, .12, .14, .24]), t * .118, indexing='ij'), -1)[..., ::-1], flip=True, sm=30, tint=tint * 1.15); [add(WL, np.concatenate([P[:4, e]]), [(0, 1, 2), (0, 2, 3)], sm=0, tint=tint) for e in (0, -1)]
        for y in (-.045, .055): box(-.046, .046, y - .011, y + .011, 0, H + .002, WL, ch=.004, tint=tint * .9)
        for s in (-1, 1): tube(PLAIN, curve([(0, -.072, H + .02), (s * .02, -.055, H + .045), (s * .042, .0, H + .05), (s * .044, .05, H + .02)], 5), [.0065] * 16 if not S.lod else .007, n=6, tint=cord)
        S.lod or tube(PLAIN, [(0, -.076, H + .017), (0, -.07, H + .042)], .0065, n=6, tint=np.multiply(cord, .7))


def geta_a():
    """three pairs of clogs left on a stepping board before a door"""
    box(-.46, .46, -.2, .2, -.12, .055, WD, ch=.014, tint=1.3); S.lod or box(-.46, .46, -.206, -.198, .0, .022, WD, ch=0, tint=.5)
    geta((-.33, -.03, .055), 3); geta((-.21, -.02, .055), -2); geta((.0, .01, .055), 6, BLUE, tint=.75); geta((.115, -.02, .055), -9, BLUE, tint=.75); geta((.3, .02, .055), 2, (.75, .7, .6), tint=.55); geta((.41, .02, .055 + .098), 38, (.75, .7, .6), flip=True, tint=.55)
    pad(-.46, .46, -.2, -.14, .053, .02, .01, .01, 4, step=.1, uneven=.7)


def kasa(r=.27, h=.13, tint=1.):
    """woven sedge hat, crown up, at the origin"""
    n = 12 if S.lod else 34; k = np.linspace(0, 1, 3 if S.lod else 9); a = np.arange(n) / n * TAU; P = np.array([[(r * q * math.cos(x), r * q * math.sin(x), h * (1 - q ** 1.25) + (0 if S.lod else .0022 * (i % 2) * (q > .05))) for i, x in enumerate(a)] for q in k[::-1] + .004]); tn = (np.where(np.arange(len(k)) % 2, .82, 1.15)[:, None] * np.where(np.arange(n) % 2, 1.12, .8)[None])[..., None] * np.ones(3) * tint
    grid('straw', P, np.stack(np.meshgrid(k * r, np.arange(n + 1) * r / n * 6, indexing='ij'), -1), wrap=True, sm=25, tint=tn); S.lod or [hoop('straw', r * .985, .006, .008, tint=.62 * tint), tube('straw', [(.02, 0, h), (0, 0, h + .02), (-.02, 0, h)], .007, n=5, tint=.6)]


def mino_a():
    """(w) peg board with a straw raincoat, two hats and a coil of rope"""
    S.damp = 0; box(-.72, .72, -.035, .0, 1.72, 1.84, WD, ch=.012, tint=1.3); [stud((x, -.036, 1.78), .012) for x in (-.68, .68)]
    for x in (-.52, -.12, .3, .6): tube(WD, [(x, -.02, 1.78), (x, -.13, 1.8), (x, -.15, 1.83)], [.014, .013, .012], n=6, tint=1.6)
    # raincoat: three skirts of straw over a rounded back
    g = rnd('mi'); X, Y = -.12, -.1
    with at((X, Y, 0)):
        for (z0, z1, r0, r1, m) in ((1.3, .82, .23, .33, 90), (1.52, 1.12, .19, .31, 90), (1.72, 1.36, .07, .27, 80)):
            a = np.linspace(-.05, math.pi + .05, 5 if S.lod else 17) + math.pi; P = np.array([[(math.cos(q) * r * 1.0, math.sin(q) * r * .52 + .06, z) for q in a] for r, z in ((r1 * .97, z1 + .07), ((r0 + r1) / 2 * 1.04, (z0 + z1) / 2 + .04), (r0, z0))]); grid('straw', P, np.stack(np.meshgrid(np.array([0, .25, .5]), a * r1, indexing='ij'), -1), sm=70, tint=np.array([.95, 1.1, .8])[:, None, None] * np.ones((3, len(a), 3)))
            for i in range(0 if S.lod else m):
                q = math.pi + math.pi * (i + g.random()) / m; k = .15 + .5 * g.random(); w = .009 + .006 * g.random(); rr = r0 + (r1 - r0) * k + .008; e = r1 * (1.0 + .1 * g.random()); zz = z0 + (z1 - z0) * k; d = A(-math.sin(q), math.cos(q), 0) * w; p = A(math.cos(q) * rr, math.sin(q) * rr * .52 + .055, zz); b = A(math.cos(q) * e, math.sin(q) * e * .52 + .05, z1 - .05 * g.random()); m_ = (p + b) / 2 + A(math.cos(q), math.sin(q), 0) * .012; add('straw', [p - d, p + d, m_ - d * .9, m_ + d * .9, b], [(0, 1, 2), (1, 3, 2), (2, 3, 4)], sm=80, tint=(.75 + .6 * g.random()))
        if not S.lod:
            rope(curve([(-.09, -.0, 1.71), (0, -.045, 1.715), (.09, .0, 1.71)]), .012, tint=.6); rope(curve([(-.03, -.03, 1.72), (-.02, -.03, 1.79), (.02, -.03, 1.79), (.03, -.03, 1.72)]), .009, tint=.6)
            for z, r in ((1.5, .2), (1.29, .25)): a = np.linspace(math.pi, TAU, 14); rope(np.stack([np.cos(a) * r * 1.05, np.sin(a) * r * .56 + .05, a * 0 + z], 1), .008, tint=.55)
    for x, r, z, t in ((-.52, .24, 1.62, 1.05), (.3, .27, 1.6, .85)):
        with at((x, -.05, z), rx=84): kasa(r, .13, t)
    if not S.lod:
        for i in range(5): a = np.linspace(0, TAU, 22); rope(np.stack([.6 + (.085 + .004 * i) * np.sin(a), a * 0 - .06 - .016 * i, 1.66 + (.15 + .003 * i) * np.cos(a)], 1), .009, tint=.85 + .05 * (i % 3))
    else: tube('straw', [(.6 + .09 * math.sin(a), -.09, 1.66 + .15 * math.cos(a)) for a in np.linspace(0, TAU, 7)], .035, n=3, tint=.7)


def ladle(p0, p1, r=.045):
    """bamboo cup on a long handle: p0 cup, p1 end of the handle"""
    p0 = A(*p0); cane(p0 + A(0, 0, .03), p1, .008, gap=.2, n=6); lathe(PLAIN, [(.001, 0), (r * .92, 0), (r, .012), (r, .075), (r - .006, .075), (r - .008, .015), (.001, .012)], p0, n=14, sm=35, tint=np.multiply(CANE, 1.05))


def bucket_a():
    """two pails, one full of clear water with a ladle across, one tipped, a wash tub"""
    for o, h, f in (((-.3, .05, 0), .27, (.78, 'glass_ice', .8)), ((.02, -.12, 0), .24, (.8, 'snow_cap', 1.))):
        staves(.115, .145, h, o, fill=f, hoops=(.16, .72))
        with at(o):
            for s in (-1, 1): box(s * .137 - .011, s * .137 + .011, -.024, .024, h * .5, h + .14, WL, ch=.005, tint=1.05)
            beam((-.165, 0, h + .11), (.165, 0, h + .11), .026, .026, WL, ch=.007, tint=1.2)
            f[1] == 'glass_ice' and lathe(PLAIN, [(.13, h * .7), (.001, h * .7)], n=12, tint=(.05, .09, .12)); cbox(-.15, .15, -.15, .15, 0, h + .02)
    ladle((-.27, .1, .24), (-.62, -.12, .36)); staves(.22, .25, .2, (.3, .1, 0), n=20, fill=(.6, 'snow_cap', 1.)); cbox(.06, .54, -.14, .34, 0, .2)
    disk(.2, -.012, .04, .03, .0, 5, n=20, o=(.02, -.12), wr=.12); disk(.29, -.012, .045, .02, .0, 6, n=22, o=(.3, .1), wr=.08)


def mortar_a():
    """usu and kine: mortar cut from a trunk, steaming rice inside, mallet across, tray of round cakes"""
    n = 20; pr = [(.27, -.1), (.285, .0), (.24, .1), (.205, .22), (.24, .38), (.285, .5), (.29, .55), (.275, .57), (.215, .565), (.16, .46), (.001, .42)]; g = rnd('usu')
    lathe(WL, pr if not S.lod else [(.28, -.1), (.21, .22), (.29, .55), (.2, .56), (.001, .45)], (-.25, .05, 0), n=n, sm=42, tint=np.array([.75, .8, .92, 1., 1.05, 1.1, 1.2, 1.35, 1.2, .8, .7])[:, None] * np.ones(3) * .95 if not S.lod else 1.)
    if not S.lod:
        for i in range(9): a = g.random() * TAU; h = .2 + .3 * g.random(); tube(WD, [(-.25 + (float(np.interp(z, (0, .1, .22, .38, .5), (.285, .24, .205, .24, .285))) + .001) * math.cos(a + .03 * z), .05 + (float(np.interp(z, (0, .1, .22, .38, .5), (.285, .24, .205, .24, .285))) + .001) * math.sin(a + .03 * z), z) for z in np.linspace(.55 - h, .53, 6)], [.001, .0035, .004, .0035, .003, .001], n=4, tint=.35, caps=False)
        for z, r in ((.05, .268), (.505, .287)): hoop('straw', r, z, .013, o=(-.25, .05, 0), tint=.75)
    surf(PLAIN, lambda p: smin(.09, ell(p, (-.25, .05, .47), (.17, .165, .07)), ell(p, (-.2, .02, .52), (.09, .08, .055))), (-.43, -.13, .42), (-.07, .22, .58), .032, tint=(1.18, 1.16, 1.1), lodk=3)
    with at((-.13, .05, .57), rz=-24): tube(WL, [(-.02, 0, .1), (.35, 0, .03), (.8, 0, -.05)], [.017, .015, .016], n=8, tint=1.15); lathe(WL, [(.001, -.13), (.06, -.13), (.066, -.118), (.06, 0), (.066, .118), (.06, .13), (.001, .13)], (-.0, 0, .1), n=12, sm=35, tint=1.1)
    # tray on a trestle
    with at((.42, -.12, 0)):
        for x in (-.2, .2): [beam((x, y * .16, 0), (x, y * .1, .3), .035, .035, WL, up=(1, 0, 0), ch=.008, tint=.85) for y in (-1, 1)]; beam((x, -.16, .31), (x, .16, .31), .04, .04, WL, tint=.9)
        box(-.28, .28, -.17, .17, .33, .345, WL, ch=.004, tint=1.1); [box(-.28, .28, y - .008, y + .008, .33, .385, WL, ch=.004, tint=1.) for y in (-.165, .165)]; [box(x - .008, x + .008, -.17, .17, .33, .385, WL, ch=.004, tint=1.) for x in (-.275, .275)]
        g = rnd('mo'); [ball(PLAIN, .047, (-.22 + i * .11 + .01 * g.random(), -.11 + j * .105, .363), 10, 5, sq=(1, 1, .5), tint=np.multiply((1.2, 1.18, 1.12) if (i + j) % 4 else (.95, .55, .55), .93 + .1 * g.random())) for i in range(5) for j in range(3)]
    disk(.3, -.01, .05, .03, 0, 4, n=22, o=(-.25, .05), wr=.12); hexcol([(.27, -.1), (.22, .2), (.29, .57)], n=8, o=(-.25, .05, 0)); cbox(.13, .71, -.3, .06, 0, .38)


# ------------------------------------------------------------------------------------------------ hanging under the eaves
def cordtop(z0, z1, x=0, y=0): rope([(x, y, z0), (x, y, z1 - .03)], .006, tint=.75); S.lod or tube(IRON, [(x + .014 * math.cos(q), y, z1 - .018 + .016 * math.sin(q)) for q in np.linspace(-math.pi / 2, 1.5 * math.pi, 9)], .004, n=4, tint=1.3, caps=False)


def sugidama_a():
    """(h) ball of cedar tips: the sign of the sake brewer, under its own small roof"""
    S.damp = 0; g = rnd('su'); c = A(0, 0, .36); R = .27; ball('thatch', R * .9, c, 16, 9, tint=(.45, .55, .3)); n = 90 if S.lod else 760; V, T, tn = [], [], []
    ph = np.arange(n) * 2.39996; zz = 1 - 2 * (np.arange(n) + .5) / n
    for i in range(n):
        d = A(math.sqrt(1 - zz[i] ** 2) * math.cos(ph[i]), math.sqrt(1 - zz[i] ** 2) * math.sin(ph[i]), zz[i]); d = unit(d + (g.random(3) - .5) * .25); h = unit(np.cross(np.cross(d, -Z + (g.random(3) - .5) * 1.1), d)); s = unit(np.cross(d, h)); L = R * (1.0 + .06 * g.random()); w = (.036 if S.lod else .0135) * (.7 + .6 * g.random()); k = len(V); t = A(.62, .85, .34) * (.55 + .9 * g.random()) * (1 if g.random() > .18 else A(1.7, 1.1, .8)); V += [c + d * R * .82 - s * w, c + d * R * .82 + s * w, c + d * L * .98 + h * .034 + s * w, c + d * L * .98 + h * .034 - s * w, c + d * L * 1.02 + h * .066]; T += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 3, k + 2, k + 4)]; tn += [t * .3, t * .3, t, t, t * 1.5]
    add('thatch', V, T, sm=30, tint=np.array(tn), ao=.35); prof = [(-.3, .7), (-.15, .775), (0, .87), (.15, .775), (.3, .7)] if not S.lod else [(-.3, .7), (0, .87), (.3, .7)]; gable(-.3, .3, prof, .022, WD, tint=1.35)
    if not S.lod:
        for s in (-1, 1): [beam((x, s * .315, .672), (x, s * .02, .845), .016, .02, WD, ch=0, tint=1.1, segs=1) for x in np.linspace(-.26, .26, 5)]; icicles((-.28, s * .3, .685), (.28, s * .3, .685), 7, .07, .006, 3 + s)
    snow(-.3, .3, prof, .075, .025, .02, 5, step=.1); beam((0, 0, .6), (0, 0, .85), .03, .03, WD, tint=1.2); rope([(0, 0, .6), (0, 0, .62)], .01); cordtop(.93, 1.05)


def kaki(c, r, g, tint=1.):
    """dried or fresh persimmon with its calyx"""
    t = np.multiply((1.0, .3 + .12 * g.random(), .05), tint * (.72 + .45 * g.random())); ball(PLAIN, r, c, 11, 6, sq=(1, 1, .92 + .3 * g.random()), tint=t)
    if not S.lod: z = c[2] + r * .92; a = g.random() * 2; add(PLAIN, [(c[0], c[1], z + .006)] + [(c[0] + r * k * math.cos(a + i * TAU / 8), c[1] + r * k * math.sin(a + i * TAU / 8), z - (.004 if i % 2 else .012)) for i, k in enumerate([.75, .3] * 4)], [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)], sm=60, tint=(.16, .15, .06))


def rail(L, z, H):
    """bamboo pole hung by two cords (h)"""
    cane((-L / 2, 0, z), (L / 2, 0, z), .018); [rope([(s * L * .36, 0, z + .01), (s * L * .36, 0, H)], .007, tint=.75) for s in (-1, 1)]


def persimmons_a():
    """(h) curtain of peeled persimmons drying on strings"""
    S.damp = 0; g = rnd('ka'); rail(1.56, .95, 1.15)
    for i in range(10):
        x = -.69 + i * .153; n = 6 - (i * 7 % 3 == 0) - (i % 4 == 1); rope([(x, 0, .97), (x, 0, .95 - .125 * n - .02)], .004, tint=.8) if not S.lod else None
        if S.lod: tube(PLAIN, [(x, 0, .88), (x, 0, .9 - .13 * n)], .042, n=4, tint=(.85, .28, .06)); continue
        S.lod or hoop('straw', .02, 0, .006, o=(x, 0, .95), tint=.7); [kaki((x + (.02 if j % 2 else -.02), .012 * (-1) ** j, .86 - .128 * j), .037 + .008 * g.random(), g) for j in range(n)]


def daikon_a():
    """(h) white radishes hung to dry in pairs, tied by their leaves"""
    S.damp = 0; g = rnd('da'); rail(1.56, .8, .95)
    for i in range(9):
        x = -.68 + i * .17; r = .03 + .009 * g.random(); l = .36 + .1 * g.random(); b = .02 * (g.random() - .5)
        with at((x, -.012 * (-1) ** i, .8), ry=4 * (g.random() - .5)):
            tube(PLAIN, [(0, 0, -.13), (0, 0, -.16), (b, 0, -.16 - l * .4), (b * 1.6, 0, -.16 - l * .8), (b * 2.4, 0, -.16 - l), (b * 3.4, .0, -.2 - l)], [.012, r, r * 1.12, r * .8, r * .3, .003], n=9, tint=np.multiply((1.12, 1.08, .98), .9 + .15 * g.random()))
            if not S.lod:
                [tube('tatami', curve([(0, 0, -.14), (q * .012, -.02 * abs(q % 2), .0), (q * .03, -.02 * (q % 2), .045), (q * .045, .03, -.02 - .04 * abs(q))], 2), [.008, .012, .013, .012, .011, .008, .003], n=3, tint=(.35, .5, .18)) for q in (-2, -1, 0, 1, 2)]; hoop('straw', .014, -.105, .008, tint=.7); [tube(PLAIN, [(b * .7 + r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), -.22 - .05 * k), (b * .7 + r * 1.1 * math.cos(a + .5), r * 1.1 * math.sin(a + .5), -.221 - .05 * k)], .0012, n=3, tint=(.6, .55, .45), caps=False) for k in range(4) for a in (-2.2 + k * .5,)]
            else: tube('tatami', [(0, 0, .02), (0, 0, -.14)], .03, n=3, tint=(.35, .5, .18))


def corn_a():
    """(h) two thick bunches of maize, husks pulled back and knotted, and a braid of garlic"""
    S.damp = 0; g = rnd('co'); rail(1.16, .7, .85)
    for bx in (-.36, .28):
        for k in range(9 if not S.lod else 4):
            a = k * TAU / 9 * (1 if not S.lod else 2.25); R = .062; x, y = bx + R * math.cos(a), R * math.sin(a) * .9; z = .56 - .05 * (k % 3); l = .19 + .03 * g.random(); c = np.multiply((1.0, .5, .07) if k % 4 else (.75, .22, .04), .85 + .3 * g.random()); o = A(math.cos(a), math.sin(a), 0) * .03
            if S.lod: tube(PLAIN, [(x, y, z + .02), (x, y, z - l)], .034, n=4, tint=c)
            else: m = 10; zz = np.linspace(0, 1, 10); rr = .027 * np.sqrt(np.clip(1 - (2 * zz * .93 - .93) ** 4, .02, 1)) * (1 - .3 * zz); P = np.array([[(x + o[0] * q + r * (1 + .1 * ((i + j) % 2)) * math.cos(i * TAU / m), y + o[1] * q + r * (1 + .1 * ((i + j) % 2)) * math.sin(i * TAU / m), z - l * q) for i in range(m)] for j, (q, r) in enumerate(zip(zz, rr))]); tn = np.where((np.arange(10)[:, None] + np.arange(m)) % 2, 1.15, .62)[..., None] * c; grid(PLAIN, P, wrap=True, flip=True, sm=50, tint=tn)
            [add('straw', [(x + .012 * math.cos(b), y + .012 * math.sin(b), z - .02), (bx, 0, .71), (x + .03 * math.cos(b), y + .03 * math.sin(b), z + .03)], [(0, 1, 2)], sm=80, tint=(1.3, 1.35, 1.0)) for b in g.random(3) * TAU]; S.lod or tube('straw', [(x, y, z), (bx + (x - bx) * .5, y * .5, .64), (bx, 0, .72)], [.017, .014, .008], n=5, tint=(1.25, 1.3, .95))
        S.lod or [hoop('straw', .024, z, .009, o=(bx, 0, 0), tint=.7) for z in (.66, .675)]
    if not S.lod:
        for k in range(10): s = (-1) ** k; z = .62 - .034 * k; ball(PLAIN, .026, (-.04 + s * .024, .0, z), 8, 5, sq=(1, 1, .85), tint=np.multiply((1.1, 1.02, .98), .85 + .2 * g.random())); tube('straw', [(-.04 + s * .02, 0, z + .01), (-.04, 0, z + .05)], .006, n=4, tint=1.1)
        rope([(-.04, 0, .29), (-.04, 0, .7)], .008, tint=.95)


def windchime_a():
    """(h) cast iron bell chime with a paper slip that turns in the wind"""
    S.damp = 0; cordtop(.42, .6); lathe(IRON, [(.012, .43), (.018, .435), (.045, .42), (.055, .39), (.058, .35), (.07, .325), (.066, .322), (.052, .35), (.04, .4), (.001, .41)], n=16, sm=50, tint=np.array([2.2, 2.2, 1.9, 1.7, 1.6, 2.3, 1.2, .5, .4, .4])[:, None] * A(.85, 1.05, 1.0)); S.lod or [ball(IRON, .0045, (.0565 * math.cos(a), .0565 * math.sin(a), z), 5, 3, tint=2.4) for z in (.37, .388) for a in np.arange(14) * TAU / 14]
    tube(PLAIN, [(0, 0, .41), (0, 0, .22)], .0018, n=4, tint=.5); lathe(IRON, [(.001, .312), (.022, .312), (.022, .318), (.001, .318)], n=10, tint=1.7); S.wind = lambda W: np.clip((.24 - W[:, 2]) / .22, 0, 1) * .8
    v = np.linspace(0, 1, 2 if S.lod else 6); grid(PLAIN, np.array([[(x * math.cos(q * .5), x * math.sin(q * .5) + .012 * math.sin(q * 4), .23 - .2 * q) for x in (-.024, 0, .024)] for q in v[::-1]]), tint=np.array([(1.12, 1.06, .95) if .06 < q < .9 else (.8, .12, .08) for q in v[::-1]])[:, None] * np.ones((1, 3, 1)), sm=80, ao=.3); S.wind = None


# ------------------------------------------------------------------------------------------------ stores
def fish(o, l=.3, rz=0, ry=0, tint=(.5, .46, .42), opened=False):
    """fish hanging head up from o"""
    with at(o, rz=rz, ry=ry):
        k = np.array([0, .04, .14, .3, .55, .78, .9]); w = np.array([.004, .035, .058, .07, .058, .026, .017]) * l / .3 * .5; n = 4 if S.lod else 10; a = np.arange(n) / n * TAU; k, w = (k, w) if not S.lod else (k[[0, 3, 6]], w[[0, 3, 6]]); P = np.array([[(math.cos(q) * r * .42, math.sin(q) * r * 1.2, -t * l) for q in a] for t, r in zip(k, w)]); c = np.where(np.sin(a) > .3, .55, np.where(np.sin(a) < -.3, 1.5, 1.))[None, :, None] * np.ones((len(k), 1, 3)) * np.asarray(tint, float); grid(PLAIN, P, wrap=True, flip=True, sm=70, tint=c)
        e = -l * .9; add(PLAIN, [(0, -.008, e), (0, .008, e), (0, .05, e - l * .16), (0, .012, e - l * .09), (0, -.05, e - l * .16)], [(0, 1, 3), (1, 2, 3), (0, 3, 4)], sm=80, tint=np.multiply(tint, .8))
        if not S.lod: add(PLAIN, [(0, .03, -l * .28), (0, .065, -l * .4), (0, .034, -l * .55)], [(0, 1, 2)], sm=80, tint=np.multiply(tint, .6)); [ball(PLAIN, .0075, (s * .0125, .008, -l * .09), 6, 4, tint=(.04, .04, .04)) for s in (-1, 1)]; [tube(PLAIN, [(s * .015, y * .034, -l * .17) for y in (-1, -.3, .3, 1)], .0016, n=3, tint=np.multiply(tint, .3), caps=False) for s in (-1, 1)]


def fishrack_a():
    """A-frame drying rack with split fish and squid under a little snow"""
    g = rnd('fr')
    for s in (-1, 1):
        x = s * 1.08; cane((x, -.42, -.12), (x, .1, 1.84), .026); cane((x + .03 * s, .42, -.12), (x + .03 * s, -.1, 1.84), .026); cane((x - .05 * s, -.33, .55), (x - .05 * s, .33, .55), .017); S.lod or rope([(x + .035 * math.cos(a) + .01, .035 * math.sin(a) * 1.3, 1.655 + .012 * a / TAU) for a in np.linspace(0, TAU * 3, 30)], .008, tint=.75); cbox(x - .06, x + .06, -.4, .4, -.15, 1.0); cbox(x - .06, x + .06, -.14, .14, 1.0, 1.85)
    for y, z in ((0, 1.7), (-.19, 1.1), (.19, 1.1)): cane((-1.24, y, z), (1.24, y, z), .021)
    for i in range(11):
        x = -.92 + i * .184 + .02 * g.random(); l = .3 + .07 * g.random(); z = 1.67; S.lod or rope([(x, 0, z + .05), (x + .02, 0, z), (x, 0, z - .03)], .004, tint=.8)
        fish((x, 0, z - .02), l, rz=(g.random() - .5) * 50, ry=(g.random() - .5) * 5, tint=np.multiply((.62, .42, .3) if i % 3 == 0 else (.42, .44, .47), .85 + .3 * g.random()))
    for i in range(7):       # squid, flat and pale, clipped over the lower poles
        x = -.86 + i * .28; y = -.19 if i % 2 else .19; w = .06; z = 1.09; V = [(x, y - .022, z), (x - w, y - .024, z - .05), (x + w, y - .024, z - .05), (x - w * .8, y - .026, z - .24), (x + w * .8, y - .026, z - .24)]; add(PLAIN, V, [(0, 1, 2), (1, 3, 2), (2, 3, 4)], sm=80, tint=(1.0, .72, .5)); S.lod or [tube(PLAIN, [(x + q * .018, y - .026, z - .235), (x + q * .024, y - .03 - .01 * (q % 2), z - .31), (x + q * .028 + .01, y - .02, z - .37 - .02 * (q % 2))], [.006, .005, .002], n=4, tint=(.95, .6, .42)) for q in (-2, -1, 0, 1, 2)]
    snow(-1.2, 1.2, [(-.012, 1.718), (.012, 1.718)], .035, .012, .006, 3, step=.1, uneven=.6); [disk(.09, -.01, .05, .02, 0, 4 + i, n=14, o=(sx * 1.09, sy * .4), wr=.15) for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]


def basket(r0, r1, h, n=24, m=11, tint=1., lid=None, mat='straw', belly=.0, sq=(1, 1)):
    """woven splint basket, over and under"""
    if S.lod: lathe(mat, [(r0, 0), (r0 + (r1 - r0) * .5 + belly, h * .5), (r1, h), (r1 * .9, h * .7), (.001, h * .6)], n=7, tint=tint * .85); return
    a = np.arange(n) / n * TAU; z = np.linspace(0, 1, m); r = r0 + (r1 - r0) * z + belly * np.sin(np.pi * z); al = (np.arange(m)[:, None] + np.arange(n)) % 2; k = r[:, None] + np.where(al, .0055, -.0035); P = np.stack([k * np.cos(a) * sq[0], k * np.sin(a) * sq[1], np.repeat(z[:, None] * h, n, 1)], -1); grid(mat, P, np.stack(np.meshgrid(z * h, np.arange(n + 1) * r1 * TAU / n, indexing='ij')[::-1], -1), wrap=True, flip=False, sm=15, tint=np.where(al, 1.2, .55)[..., None] * np.ones(3) * tint)
    lathe(mat, [(r1 - .012, h), (r0 + (r1 - r0) * .4, h * .4), (r0 * .9, .012), (.001, .012)][::-1], n=18, sm=60, tint=.5 * tint); [hoop(mat, r1 + d, h + e, .009, tint=.8 * tint, sq=sq) for d, e in ((.004, 0),)]; h > .15 and hoop(mat, r0 + .004, .01, .01, tint=.7 * tint, sq=sq)


def baskets_a():
    """baskets: tall back basket with straps, a stack of flat ones, a tray of chestnuts, a round one with charcoal"""
    g = rnd('bk')
    with at((-.36, .12, 0), ry=-3): basket(.17, .25, .58, 28, 12, .95, belly=.02); S.lod or [tube('fabric_indigo', curve([(s * .1, -.24, .52), (s * .13, -.29, .38), (s * .11, -.27, .2), (s * .09, -.2, .1)], 6), .013, n=6, tint=1.6) for s in (-1, 1)]; S.lod or [tube(WL, [(.215 * math.cos(a), .215 * math.sin(a), .35), (.29 * math.cos(a), .29 * math.sin(a), .66)], .009, n=5, tint=1.) for a in (0, math.pi)]
    for i, (r, t) in enumerate(((.24, 1.), (.232, .85), (.22, 1.1), (.21, .95))):
        with at((.22 + .012 * i, .16 - .01 * i, .1 * i), rz=20 * i, rx=2 * (i % 2)): basket(r * .85, r, .12, 24, 5, t)
    with at((.3, -.24, 0)):
        basket(.2, .23, .07, 28, 4, 1.15, belly=.0); [ball(PLAIN, .024, (r * math.cos(a), r * math.sin(a), .055 + .02 * (1 - r / .18) + .008 * g.random()), 7, 4, sq=(1, 1, .8), tint=np.multiply((.24, .09, .04), .8 + .7 * g.random())) for r, a in ((.19 * math.sqrt(q), q * 300) for q in np.linspace(.0, .95, 8 if S.lod else 44))]
    with at((-.1, -.26, 0)): basket(.13, .17, .2, 24, 8, .8, belly=.012); surf(PLAIN, lambda p: ell(p, (0, 0, .17), (.15, .15, .07)) + .02 * n3(p, 25), (-.16, -.16, .13), (.16, .16, .26), .034, tint=(.05, .05, .055), sm=0) if not S.lod else None
    mound(.12, .36, .05, .25, .4, .05, 3); mound(-.5, -.24, .02, .22, .545, .06, 4); cbox(-.62, -.1, -.12, .36, 0, .6); cbox(-.02, .47, -.08, .4, 0, .44); cbox(.08, .53, -.46, -.02, 0, .1); cbox(-.27, .07, -.42, -.09, 0, .22)


def pottery_a():
    """potter's pile: big jars, stacked bowls in straw, a broken one"""
    g = rnd('pt')
    pot([(.15, 0), (.17, .02), (.25, .22), (.28, .42), (.25, .58), (.17, .66), (.15, .68), (.17, .71), (.175, .73)], (-.42, .16, 0), GLAZE, n=22); S.lod or lathe(GLZ, [(.282, .42), (.283, .43), (.256, .575), (.2, .64), (.172, .665)], (-.42, .16, 0), n=22, sm=60, tint=np.array([(.2, .12, .06), (.45, .33, .18), (.5, .4, .24), (.42, .32, .18), (.3, .2, .1)]))
    pot([(.13, 0), (.15, .02), (.21, .18), (.22, .32), (.17, .45), (.12, .49), (.13, .52)], (.02, .24, 0), CELADON, n=20); pot([(.11, 0), (.13, .02), (.165, .13), (.16, .27), (.1, .37), (.085, .41), (.1, .43)], (-.12, -.16, 0), CLAY, n=24)
    pot([(.07, 0), (.085, .02), (.13, .14), (.11, .26), (.05, .34), (.04, .42), (.055, .44)], (.32, .3, 0), (.75, .72, .66), n=16)
    if not S.lod:       # blue brush bands on the white bottle and a drip glaze on the clay jar
        for z, r in ((.1, .1175), (.108, .1206), (.24, .1155)): hoop(PLAIN, r, z, .004, 18, o=(.32, .3, 0), tint=BLUE, k=4)
        with at((.32, .3, 0)): brush('kawa', lambda u, v: (u * .05, -math.sqrt(max((.1235) ** 2 - (u * .05) ** 2, 0)) - .004, .175 + v * .045), .2, tint=BLUE)
        a = np.arange(48) / 48 * TAU; dr = .25 - .05 * (.5 + .5 * np.sin(a * 5)) ** 2 - .05 * np.clip(np.sin(a * 3 + 1), 0, 1) ** 6; f = lambda z: np.interp(z, (.13, .27, .37, .41), (.1695, .1645, .1045, .0895)); P = np.array([np.stack([f(z) * np.cos(a) - .12, f(z) * np.sin(a) - .16, z], -1) for z in (dr, a * 0 + .27, a * 0 + .37, a * 0 + .408)]); grid(GLZ, P + 0, wrap=True, sm=80, tint=(.46, .56, .5))
    for (x, y), k, c, r in (((.26, -.1), 7, (.78, .75, .7), .085), ((.46, -.02), 9, CELADON, .075), ((.42, -.25), 5, GLAZE, .09), ((.64, .16), 6, (.55, .28, .16), .095)):
        for i in range(k if not S.lod else 1):
            h = .024; o = (x + .006 * (g.random() - .5), y + .006 * (g.random() - .5), i * h); e = np.array([(r * .42, 0), (r * .5, .012), (r * .85, .035), (r, .062), (r - .005, .064)]); lathe(GLZ, np.r_[e, [(r * .8, .04), (.001, .022)]] if i == k - 1 else e, o, n=16, sm=60, tint=np.multiply(c, .85 + .3 * g.random())) if not S.lod else lathe(PLAIN, [(r * .5, 0), (r, k * h + .04), (.001, k * h + .03)], (x, y, 0), n=6, tint=c)
    loft('straw', [(.72, -.01), (.7, .012), (.5, .02), (.001, .022)], n=14, ch=0, bev=0, o=(.05, .02, 0), sq=(1, .58), noise=(.06, .006, 3), tint=.95, sm=70); fringe((.05, .02, 0), .7, .015, .02, 90, out=.12, sq=(1, .58), w=.006); [tube('straw', [(x, y, .02), (x + .1 * math.cos(a), y + .1 * math.sin(a), .035), (x + .2 * math.cos(a), y + .2 * math.sin(a), .02)], .003, n=3, tint=1.2) for x, y, a in ((g.random() * 1.1 - .5, g.random() * .6 - .3, g.random() * TAU) for _ in range(0 if S.lod else 26))]
    if not S.lod: [add(PLAIN, [(x + .05 * math.cos(b + q) * (1 + .4 * (j == 1)), y + .05 * math.sin(b + q), .03 + .02 * (j == 2)) for j, q in enumerate((0, 1.9, 3.8))], [(0, 1, 2)], sm=0, tint=CLAY) for x, y, b in ((-.05, -.36, 0), (.04, -.38, 1), (-.0, -.33, 2.2))]
    disk(.11, .728, .05, .03, .012, 3, n=16, o=(-.42, .16), wr=.05); disk(.078, .195, .035, .008, .006, 4, n=14, o=(.26, -.1), wr=.05); cbox(-.69, -.15, -.1, .42, 0, .74); cbox(-.18, .4, .05, .45, 0, .5); cbox(-.28, .04, -.32, 0, 0, .43); cbox(.16, .74, -.34, .24, 0, .22)


def teaset_a():
    """lacquer tray, iron kettle-shaped pot, three cups, one overturned, a plate of dango"""
    S.damp = 0; loft(PLAIN, [(.001, .0), (.16, 0), (.17, .008), (.175, .03), (.168, .031), (.163, .012), (.001, .011)], n=4, ch=.02, bev=.003, sq=(1.4, 1), tint=(.09, .018, .014))
    with at((-.1, .03, .012)):
        lathe(IRON, [(.03, 0), (.055, .005), (.072, .035), (.07, .062), (.045, .085), (.034, .088), (.034, .092), (.012, .098), (.008, .104), (.012, .112), (.001, .116)], n=18, sm=50, tint=2.0); S.lod or [ball(IRON, .0032, (.0722 * math.cos(a) * k, .0722 * math.sin(a) * k, z), 4, 3, tint=2.6) for z, k in ((.035, 1.), (.045, .995), (.055, .98)) for a in np.arange(20) * TAU / 20 + z * 9]
        tube(IRON, curve([(.066, 0, .04), (.095, 0, .055), (.108, 0, .082)], 4), [.014] * 3 + [.011] * 3 + [.007] * 3 if not S.lod else .01, n=7, tint=2.); a = np.linspace(.15, math.pi - .15, 9); tube(IRON, [(0, .052 * math.cos(q), .078 + .085 * math.sin(q)) for q in a], .0042, n=5, tint=1.8); S.lod or tube('straw', [(0, .052 * math.cos(q), .078 + .085 * math.sin(q)) for q in a[2:-2]], .0066, n=6, tint=.8)
    for x, y, c, o in ((.05, -.09, CELADON, 0), (.125, .02, CLAY, 0), (-.0, .105, CELADON, 1)):
        with at((x, y, .013 + .03 * o), rx=90 * o, rz=40 * o): lathe(PLAIN, [(.018, 0), (.02, .005), (.029, .02), (.031, .052), (.028, .052), (.026, .02), (.001, .012)], n=14, sm=60, tint=np.multiply(c, 1.1)); o or lathe(PLAIN, [(.0275, .04), (.001, .04)], n=10, tint=(.16, .2, .05))
    with at((.17, -.08, .012)):
        lathe(PLAIN, [(.03, 0), (.055, .012), (.053, .014), (.001, .006)], n=14, sm=60, tint=(.8, .78, .74))
        for k in range(2): tube(WL, [(-.05, -.02 + .03 * k, .03), (.075, .01 + .03 * k, .03)], .002, n=4); [ball(PLAIN, .0135, (-.036 + .026 * i, -.017 + .03 * k + .006 * i, .03), 8, 5, tint=c) for i, c in enumerate(((.9, .42, .42), (1.15, 1.1, 1.0), (.4, .55, .2)))]


# ------------------------------------------------------------------------------------------------ paper and snow
def canopy(R, h, n=28, mat='fabric_red', tint=1.2, band=None, scallop=.012):
    """paper umbrella skin, apex at z = h, ribs under it. band: (t0, t1, tint) painted ring"""
    k = np.array([.03, .12, .3, .48, .54, .6, .8, .97, 1.0]) if not S.lod else np.array([.03, .55, 1.]); m = n * 2 if not S.lod else 14; a = np.arange(m) / m * TAU; dip = np.where(np.arange(m) % 2, -1., 0.) if not S.lod else np.zeros(m); prof = lambda t: h * (1 - t ** 1.35)
    P = np.array([[(R * t * (1 + .0 * d) * math.cos(q), R * t * math.sin(q), prof(t) + d * scallop * t) for q, d in zip(a, dip)] for t in k[::-1]]); tn = np.array([[np.multiply(tint, (band[2] if band and band[0] <= t <= band[1] else 1.)) * (1.12 if d == 0 else .92) * np.ones(3) for d in dip] for t in k[::-1]]); grid(mat, P, np.stack(np.meshgrid(k[::-1] * R, np.r_[a, TAU] * R * .6, indexing='ij'), -1), wrap=True, sm=22, tint=tn, ao=.7)
    if S.lod: return
    for q in a[::2]: c, s = math.cos(q), math.sin(q); tube(WL, [(R * t * c, R * t * s, prof(t) - .009) for t in (.05, .4, .75, 1.012)], .0045, n=4, tint=.75, caps=False); tube(WL, [(R * .06 * c, R * .06 * s, h * .52), (R * .55 * c, R * .55 * s, prof(.55) - .014)], .0035, n=3, tint=.8, caps=False)
    for t, c in ((.3, .5), (.2, .8), (.4, .8)): S.lod or tube(PLAIN, [(R * t * math.cos(q), R * t * math.sin(q), (h * .52 + (prof(.55) - h * .52) * (t - .06) / .49) - .004) for q in np.r_[a, a[:1]]], .0022, n=3, tint=np.multiply((.8, .1, .07), c), caps=False)
    lathe(WD, [(.03, h * .47), (.036, h * .5), (.036, h * .55), (.02, h * .56)], n=12, tint=1.3); lathe(PLAIN, [(R * .07, prof(.07) + .004), (R * .06, h + .012), (.018, h + .035), (.014, h + .05), (.001, h + .052)], n=14, sm=50, tint=(.06, .05, .05))


def umbrella_open_a():
    """red wagasa set down open on its rim, handle in the air to one side"""
    S.damp = 0
    with at((0, .06, .37), rx=-38, rz=16): canopy(.58, .17, 26, band=(.47, .61, (1.0, 1.0, 1.0)), tint=1.25); cane((0, 0, -.42), (0, 0, .17), .011, n=8); lathe(WD, [(.012, -.46), (.016, -.45), (.016, -.32), (.012, -.31)], n=10, tint=1.); S.lod or [hoop('fabric_red', .0165, z, .003, 10, k=4, tint=1.) for z in (-.44, -.33)]
    disk(.3, -.012, .045, .03, 0, 4, n=22, o=(-.08, .48), wr=.15, sq=(1, .5))


def umbrella_closed_a():
    """(w) two folded umbrellas standing in a jar"""
    pot([(.1, 0), (.12, .02), (.15, .14), (.14, .28), (.12, .36), (.135, .39)], (0, 0, 0), GLAZE, n=20)
    for x, y, rx, ry, m, t in ((-.03, .0, -8, -5, 'fabric_red', 1.2), (.04, .03, -5, 9, 'fabric_indigo', 1.7)):
        with at((x, y, .06), rx=rx, ry=ry):
            n = 22; a = np.arange(n) / n * TAU; z = [.0, .12, .4, .62, .68]; r = [.018, .036, .034, .024, .012]; P = np.array([[(q * (1.12 if i % 2 else .8) * math.cos(b), q * (1.12 if i % 2 else .8) * math.sin(b), h) for i, b in enumerate(a)] for q, h in zip(r, z)]) if not S.lod else None
            if S.lod: tube(m, [(0, 0, .1), (0, 0, .66)], .034, n=5, tint=t)
            else: grid(m, P, wrap=True, sm=20, tint=np.where(np.arange(n) % 2, 1.2, .5)[None, :, None] * np.ones((5, 1, 3)) * t); lathe(PLAIN, [(.026, .6), (.028, .66), (.014, .7), (.001, .705)], n=10, tint=(.06, .05, .05)); hoop('straw', .037, .3, .006, 14, tint=.9)
            cane((0, 0, .66), (0, 0, .96), .0105, n=7); lathe(WD, [(.013, .82), (.015, .83), (.014, .95), (.001, .955)], n=9, tint=1.1)
    disk(.15, -.01, .04, .03, 0, 4, n=18, wr=.12)


def parasol_a():
    """nodate-gasa: the great red parasol of the tea house on its stone foot, snow in its lap"""
    loft(MONO, [(.27, -.15), (.27, .1), (.24, .14), (.001, .145)], n=8, bev=.02, ch=.02, tint=1.); pad(-.2, .2, -.2, .2, .138, .05, .01, .005, 4, step=.12); H = 2.28
    tube('wood_red', [(0, 0, .1), (0, 0, 1.2), (0, 0, H)], [.032, .03, .026], n=10, tint=1.05); S.lod or [lathe('metal_gold', [(.034, z), (.036, z + .008), (.036, z + .05), (.034, z + .058)], n=12) for z in (.2, 1.45)]
    with at((0, 0, H - .1), ry=5, rx=3):
        canopy(1.16, .42, 32, tint=1.25, scallop=.02); n = 26
        for t0, t1 in ((.47, .485), (.60, .615)): pr = lambda t: .42 * (1 - t ** 1.35) + .006; m = 64; a = np.arange(m) / m * TAU; S.lod or grid(PLAIN, np.array([[(1.16 * t * math.cos(q), 1.16 * t * math.sin(q), pr(t) - (.02 * t if i % 2 else 0)) for i, q in enumerate(a)] for t in (t1, t0)]), wrap=True, sm=40, tint=CREAM, ao=.3)
        # valance
        m = 16 if S.lod else 64; a = np.arange(m) / m * TAU; z0 = .42 * (1 - 1) - .0; grid('fabric_red', np.array([[(1.16 * math.cos(q) * k, 1.16 * math.sin(q) * k, z - (.02 if i % 2 and not S.lod else 0)) for i, q in enumerate(a)] for z, k in ((-.12, 1.0), (-.06, 1.004), (.0, 1.0))]), wrap=True, sm=30, tint=np.array([.8, 1.1, 1.25])[:, None, None] * np.ones((3, m, 3)))
        # snow lying on the shoulder of the skin
        n = 10 if S.lod else 40; a = np.arange(n) / n * TAU; e = .74 + .1 * wob(np.cos(a) * 2.2, np.sin(a) * 2.2, 5) + .05 * np.sin(a * 7); rows = [(1.0, -.004), (1.015, .02), (.97, .05), (.7, .075), (.35, .085), (.08, .06)] if not S.lod else [(1., 0), (.9, .06), (.1, .07)]; grid('snow_cap', np.array([np.stack([e * f * 1.16 * np.cos(a), e * f * 1.16 * np.sin(a), .42 * (1 - (e * f) ** 1.35) + d * (1 + .2 * np.sin(a * 5 + f * 6))], -1) for f, d in rows]), wrap=True, sm=80, ao=.5)
    cprism([(.12 * math.cos(q), .12 * math.sin(q), -.15) for q in np.arange(6) * TAU / 6], [(.1 * math.cos(q), .1 * math.sin(q), 2.2) for q in np.arange(6) * TAU / 6]); cbox(-.27, .27, -.27, .27, -.15, .16); c8 = lambda r, z: [(r * math.cos(q), r * math.sin(q), z) for q in np.arange(8) * TAU / 8]; cprism(c8(1.18, 2.1), c8(1.12, 2.24)); cprism(c8(1.12, 2.24), c8(.15, 2.66))


def sled_a():
    """wood sled with bent runners, a tied load of brushwood, pulling rope"""
    for s in (-1, 1):
        P = curve([(s * .27, .85, .045), (s * .27, .1, .04), (s * .27, -.5, .045), (s * .27, -.8, .16), (s * .27, -.88, .36)], 5); sweep(WL, P, [(-.026, -.035), (.026, -.035), (.026, .035), (-.026, .035)], sm=40, tint=.9); S.lod or sweep(IRON, P[:-4] - A(0, 0, .038), [(-.02, -.005), (.02, -.005), (.02, .005), (-.02, .005)], sm=40, tint=2.)
        for y in (-.42, .1, .62): beam((s * .27, y, .06), (s * .25, y, .25), .04, .045, WL, up=(0, -1, 0), ch=.009, tint=.95); S.lod or rope([(s * .26 + .032 * math.cos(q), y + .036 * math.sin(q), .225 + .02 * q / TAU) for q in np.linspace(0, TAU * 2.6, 22)], .006, tint=.7)
        beam((s * .25, -.55, .26), (s * .25, .78, .26), .045, .04, WL, ch=.01, tint=1.)
    for y in (-.42, .1, .62): beam((-.31, y, .235), (.31, y, .235), .05, .035, WL, ch=.009, tint=.9)
    for i in range(5): x = -.22 + i * .11; box(x - .05, x + .05, -.52, .8, .282, .3, WL, ch=.005, tint=1.05, var=.25)
    tube(WL, [(-.31, -.87, .35), (.31, -.87, .35)], .02, n=7, tint=1.); g = rnd('sl')
    for i in range(6 if S.lod else 34): a = g.random() * TAU; q = math.sqrt(g.random()); x, z = .19 * q * math.cos(a), .40 + .1 * q * math.sin(a); r = .012 + .012 * g.random(); L = .5 + .12 * g.random(); b = (g.random(4) - .5) * .06; tube('bark_a', [(x + b[0], .12 - L, z + b[1] * .5), (x + b[2] * .5, .12, z), (x + b[3], .12 + L, z + b[1])], [r, r * .95, r * .7] if not S.lod else .05, n=5, tint=.9 + .5 * g.random()); S.lod or tube(WL, [(x + b[0], .118 - L, z + b[1] * .5), (x + b[0], .122 - L, z + b[1] * .5)], r * .9, n=5, tint=1.2)
    if not S.lod:
        for y in (-.2, .42): rope(curve([(-.24, y, .29), (-.225, y, .42), (-.1, y, .52), (.1, y, .52), (.225, y, .42), (.24, y, .29)], 5), .0105, tint=.85)
        rope(curve([(-.29, -.87, .35), (-.14, -1.02, .1), (.1, -1.04, .03), (.2, -.99, .06), (.29, -.87, .35)], 7), .011, tint=.95)
    snow(-.17, .17, [(-.38, .47), (.1, .49), (.6, .47)], .06, .02, .01, 5, step=.1, uneven=.5, edge=.3); [pad(a, b, .67, .79, .3, .035, .005, .004, i, step=.08) for i, (a, b) in enumerate(((-.26, .26),))]; cbox(-.31, .31, -.6, .85, 0, .5)


def ladder_a():
    """(w) bamboo ladder with lashed rungs"""
    with lean((0, -.62, -.1), 12.5):
        for s in (-1, 1): cane((s * .23, 0, 0), (s * .2, 0, 2.98), .032, r1=.025, bend=.012 * s)
        for i in range(9):
            z = .32 + i * .3; w = .23 - .03 * z / 3; cane((-w - .07, -.02, z), (w + .07, -.02, z), .02, gap=.3, n=7)
            if not S.lod:
                for s in (-1, 1): rope([(s * w + .04 * math.cos(q) * (1 if k else -1), -.012 + .045 * math.sin(q), z + .028 * math.sin(q * .5) * (1 if k else -1)) for k in (0, 1) for q in np.linspace(0, TAU, 9)], .0065, tint=.75)
        for i in (1, 4, 7): z = .34 + i * .3; pad(-.17, .17, -.035, -.005, z - .002, .02, .006, .004, i, step=.07, uneven=.7)


# ------------------------------------------------------------------------------------------------ yard
def chopblock_a():
    """chopping block with the axe in it, split logs and chips on the snow"""
    g = rnd('ch'); n = 20; a = np.arange(n) / n * TAU; w = 1 + .05 * wob(np.cos(a) * 2, np.sin(a) * 2, 3); o = A(-.25, .05, 0); R = .24
    if S.lod: lathe('bark_a', [(.27, -.1), (.24, .42)], o, n=8); lathe(WL, [(.24, .42), (.001, .42)], o, n=8, tint=1.2)
    else:
        P = np.array([np.stack([o[0] + R * k * w * (1 + (.03 if i % 2 else -.03)) * np.cos(a), o[1] + R * k * w * (1 + (.03 if i % 2 else -.03)) * np.sin(a), a * 0 + z + (.012 * (np.arange(n) % 2) if z > .4 else 0)], -1) * 1. for i, (k, z) in enumerate(((1.2, -.1), (1.12, .0), (1.02, .12), (1., .28), (1.0, .42)))]); P[:, ::2, :2] = o[:2] + (P[:, ::2, :2] - o[:2]) * .955; grid('bark_a', P, np.stack(np.meshgrid(np.arange(5) * .12, np.arange(n + 1) * .08, indexing='ij')[::-1], -1), wrap=True, sm=30, tint=1.15)
        t = [1.25, .8, 1.2, .85, 1.25, .75, 1.1]; rr = [.97, .8, .66, .5, .34, .18, .01]; T_ = np.array([np.stack([o[0] + R * k * w * np.cos(a), o[1] + R * k * w * np.sin(a), a * 0 + .432 + .004 * np.sin(a * 3 + k * 9)], -1) for k in rr]); grid(WL, T_, wrap=True, sm=60, tint=np.array(t)[:, None, None] * np.ones((7, n, 3)) * A(1.05, 1, .9))
        for q in (.4, 1.7, 2.9, 4.4): e = A(math.cos(q), math.sin(q), 0); s = A(-e[1], e[0], 0); p = o + A(0, 0, .4365); add(WD, [p + e * .03, p + e * .15 + s * .004, p + e * .225, p + e * .15 - s * .004], [(0, 2, 1), (0, 3, 2)], sm=0, tint=.35)
        for i in range(5): q = g.random() * TAU; p = o + A(.1 * math.cos(q * 3), .1 * math.sin(q * 5), .4375); e = A(math.cos(q), math.sin(q), 0) * .06; s = A(-e[1], e[0], 0) * .05; add(WD, [p - e, p + s, p + e, p - s], [(0, 2, 1), (0, 3, 2)], sm=0, tint=.45)
    # axe: head driven in, handle rising to the front right
    with at(o + A(.03, -.02, .425), rz=28, ry=-24):
        f = lambda y: [(-.05, y * .3, -.03), (.05, y * .3, -.03), (.032, y, .1), (.03, y, .135), (-.03, y, .135), (-.032, y, .1)]; V = f(-.016) + f(.016); T = [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)]; T += [(a_ + 6, c + 6, b + 6) for a_, b, c in T] + [t_ for i in range(6) for t_ in ((i, i + 6, (i + 1) % 6), ((i + 1) % 6, i + 6, (i + 1) % 6 + 6))]; add(IRON, V, T, sm=25, tint=2.2)
        tube(WL, [(-.045, 0, .118), (.2, 0, .122), (.42, 0, .118), (.6, 0, .105), (.66, 0, .1)], [.0165, .0155, .0155, .018, .021], n=9, tint=1.2)
    def log(o, rz, r, L, rx=0, k=4):
        with at(o, rz=rz, rx=rx):
            p = np.r_[[(0, 0)], ring(r * 1.3, 11, .0)[:k + 1]]; p = p - p.mean(0); T = np.array([(0, j, j + 1) for j in range(1, len(p) - 1)])
            for i in range(len(p)): u, v = p[i], p[(i + 1) % len(p)]; bark = 0 < i < len(p) - 1; P = np.array([[(u[0], y, u[1]), (v[0], y, v[1])] for y in ((-L / 2, L / 2))]); grid('bark_a' if bark else WL, P, np.array([[(y, 0), (y, np.hypot(*(v - u)))] for y in (0, L)])[..., ::-1 if bark else 1], sm=60, tint=1.2 if bark else 1.2 + .1 * i)
            for y, fl in ((-L / 2, 1), (L / 2, -1)): add(WL, np.c_[p[:, 0], np.full(len(p), y), p[:, 1]], T[:, ::fl], sm=0, tint=1.35)
    for i, (x, y, z, rz, rx) in enumerate(((.28, .22, .05, 80, 0), (.45, .1, .05, 68, 0), (.38, .15, .14, 100, 0), (.56, .3, .05, 95, 0), (.12, -.38, .05, 20, 0), (.62, -.2, .05, -35, 0), (-.62, -.25, .05, 40, 0))): log((x, y, z), rz, .08 + .02 * g.random(), .42, rx, 4 if i % 2 else 5)
    for i in range(0 if S.lod else 36): a, q = g.random() * TAU, .3 + .4 * g.random(); p = A(o[0] + q * math.cos(a), o[1] + q * math.sin(a) * .8, .012 + .01 * g.random()); b = g.random() * TAU; e = A(math.cos(b), math.sin(b), .25 * g.random()) * (.02 + .03 * g.random()); s = A(-math.sin(b), math.cos(b), .1) * .011; add(WL, [p - e - s, p + e - s * .5, p + e + s * .6, p - e + s], [(0, 1, 2), (0, 2, 3)], sm=0, tint=1.15 + .4 * g.random())
    mound(.3, .52, .05, .22, .2, .045, 4); disk(.31, -.012, .05, .02, 0, 3, n=22, o=(-.25, .05), wr=.12); hexcol([(.27, -.1), (.24, .43)], n=8, o=(-.25, .05, 0)); cbox(.1, .74, .0, .42, 0, .2)


def hen(o, rz, c=(.55, .2, .07), peck=0, k=1., cock=False):
    """a round little hen"""
    with at(o, rz=rz, sc=k):
        h = A(0, -.115, .27) if not peck else A(0, -.19, .1); f = lambda p: smin(.05, ell(p, (0, .0, .165), (.075, .115, .078)), caps(p, (0, -.055, .19), h, .05, .031), caps(p, (0, .08, .19), (0, .165, .285 if cock else .25), .04, .022)); dark = np.multiply(c, .45)
        surf(PLAIN, f, (-.1, -.26, .06), (.1, .22, .33), .026, tint=1., col=lambda P, N: np.where((P[:, 1:2] > .1), dark, np.asarray(c)) * (.75 + .5 * n3(P * A(1, .5, 1), 38, 2))[:, None], lodk=2.6)
        for s in (-1, 1):
            if not S.lod: surf(PLAIN, lambda p: ell(p, (s * .068, .025, .17), (.017, .082, .045), rx=-12), (s * .068 - .03, -.09, .11), (s * .068 + .03, .13, .23), .022, tint=dark); ball(PLAIN, .0055, h + A(s * .026, -.012, .006), 5, 4, tint=(.03, .02, .02)); tube(PLAIN, [(s * .03, .01, .1), (s * .032, .0, .012), (s * .034, -.045, .004)], [.008, .006, .004], n=4, tint=(.7, .42, .1)); tube(PLAIN, [(s * .032, .0, .01), (s * .055, -.03, .003)], .004, n=3, tint=(.7, .42, .1))
        d = A(0, -.75, -.3) if not peck else A(0, -.4, -.9); tube(PLAIN, [h + d * .028, h + d * .058], [.012, .002], n=5, tint=(.8, .5, .12))
        if not S.lod: [ball(PLAIN, .011, h + A(0, -.022 + .017 * i, .036 - .004 * abs(i - 1)) + (A(0, -.02, -.01) if peck else 0), 6, 4, sq=(.45, .9, 1.4), tint=(.8, .05, .04)) for i in range(3)]; ball(PLAIN, .009, h + d * .03 + A(0, .006, -.02), 6, 4, sq=(.7, .7, 1.4), tint=(.75, .05, .04))
        if cock and not S.lod: [tube(PLAIN, curve([(q * .006, .14, .26), (q * .012, .2, .34 - .01 * abs(q)), (q * .02, .27, .3 - .03 * abs(q)), (q * .024, .29, .23 - .03 * abs(q))], 3), [.009, .01, .011, .011, .01, .009, .008, .006, .004, .002], n=4, tint=(.03, .07, .06)) for q in (-2, -1, 0, 1, 2)]


def coop_a():
    """chicken coop on legs: slatted front, thatched lid, ramp; three hens and a cock"""
    X, Y = .62, .36; z0, z1 = .3, .82
    for s in (-1, 1):
        for y in (-Y, Y): beam((s * X, y, -.12), (s * X, y, z1 + (.0 if y < 0 else .16)), .055, .055, WL, up=(0, -1, 0), ch=.01, tint=.85)
        for i in range(1 if S.lod else 4): h = (z1 - z0) / (1 if S.lod else 4); box(s * X - .012, s * X + .012, -Y, Y, z0 + i * h + .003, z0 + (i + 1) * h - .003, WL, ch=.004, tint=1., var=.25)
    box(-X, X, -Y, Y, z0 - .03, z0, WL, ch=.006, tint=.8); [box(-X, X, Y - .012, Y + .012, z0 + i * .15 + .003, z0 + (i + 1) * .15 - .003, WL, ch=.004, tint=.95, var=.25) for i in range(1 if S.lod else 4)]; [box(-X - .03, X + .03, -Y - .025, -Y + .025, a, b, WL, ch=.008, tint=.95) for a, b in ((z0 - .04, z0 + .03), (z1 - .05, z1 + .02))]
    for i in range(6 if S.lod else 15):
        x = -X + .06 + i * (2 * X - .12) / (5 if S.lod else 14)
        if S.lod or not .12 < x < .36: cane((x, -Y, z0), (x, -Y, z1), .009, gap=.25, n=6)
    box(-X + .03, X - .03, -Y + .05, Y - .03, z0, z0 + .05, 'straw', ch=.02, tint=.9); fringe((0, 0, 0), .55, z0 + .05, .05, 50, out=.03, sq=(1, .55)); box(-X, X, .02, .04, z0, z1, PLAIN, ch=0, tint=(.05, .045, .04)) if S.lod else None
    with at((.24, -Y - .02, z0), rx=0): P0, P1 = A(0, -.42, -.3), A(0, .02, .0); beam(P0, P1, .2, .02, WL, tint=1.1); S.lod or [beam(P0 + (P1 - P0) * t - A(.095, 0, -.016), P0 + (P1 - P0) * t + A(.095, 0, .016), .02, .014, WL, ch=.003, tint=.8) for t in (.15, .35, .55, .75, .95)]
    prof = [(-Y - .16, z1 + .0), (0, z1 + .13), (Y + .14, z1 + .24)]; gable(-X - .12, X + .12, prof, .07, 'thatch', tint=1.15); S.lod or [cane((-X - .14, y, z), (X + .14, y, z), .012) for y, z in ((-Y - .05, z1 + .06),)]
    snow(-X - .12, X + .12, prof, .1, .035, .03, 6, step=.13, uneven=.35); icicles((-X - .08, -Y - .155, z1 - .06), (X + .08, -Y - .155, z1 - .06), 12, .1, .008)
    g = rnd('hn'); hen((-.32, -.05, z0 + .03), 40, (.8, .74, .64)); hen((.6 - .1, -.62 + .02, 0), 60, (.5, .19, .07), peck=1) ; hen((-.35, -.62 + .02, 0), -30, (.6, .28, .1), k=1.05, cock=True); S.lod or hen((-.02, -.0, z0 + .03), -20, (.3, .13, .07))
    [ball(PLAIN, .006, (.55 + (g.random() - .5) * .4, -.7 + .3 * (g.random() - .5) + .1, .008), 4, 3, tint=(.8, .55, .2)) for _ in range(0 if S.lod else 26)]; cbox(-X - .05, X + .05, -Y - .05, Y + .05, 0, z1); cprism([(-X - .12, -Y - .16, z1 - .07), (X + .12, -Y - .16, z1 - .07), (X + .12, Y + .14, z1 + .16), (-X - .12, Y + .14, z1 + .16)], [(-X - .12, -Y - .16, z1 + .08), (X + .12, -Y - .16, z1 + .08), (X + .12, Y + .14, z1 + .33), (-X - .12, Y + .14, z1 + .33)])


def embers(o, r, n=26, seed=0):
    """glowing coals"""
    g = rnd('em', seed)
    with at(o):
        loft('glow_fire', [(r, -.01), (r * .85, .012), (r * .4, .024), (.001, .026)], n=12, ch=0, bev=0, sm=80, noise=(.12, .008, 5), tint=(.75, .42, .3), ao=0)
        for i in range(0 if S.lod else n): a = g.random() * TAU; q = r * .92 * math.sqrt(g.random()); k = g.random(); s = .016 + .02 * g.random(); ball('glow_fire' if k < .55 else PLAIN, s, (q * math.cos(a), q * math.sin(a), .024 * (1 - q / r) + s * .4), 6, 4, sq=(1, 1.3, .8), noise=.2, seed=i, tint=np.multiply((1, .62, .45), .5 + .7 * g.random()) if k < .55 else (.06, .055, .055), ao=0 if k < .55 else 1)


def brazier_a():
    """kagari-bi: iron fire basket on three legs, split pine burning in it"""
    H = .86
    for i in range(3): a = i * TAU / 3 + .5; c, s = math.cos(a), math.sin(a); tube(IRON, [(c * .33, s * .33, -.05), (c * .12, s * .12, .48), (c * .2, s * .2, H)], .013, n=6, tint=1.8); tube(IRON, [(c * .33, s * .33, .0), (c * .37, s * .37, .005)], .014, n=5, tint=1.6)
    S.lod or [hoop(IRON, r, z, w, 20, tint=1.8, k=5) for r, z, w in ((.125, .47, .011), (.2, H - .02, .011), (.27, 1.08, .012), (.165, H - .1, .008))]
    for i in range(6 if S.lod else 14): a = i * TAU / (6 if S.lod else 14); c, s = math.cos(a), math.sin(a); sweep(IRON, [(c * .03, s * .03, H - .19), (c * .15, s * .15, H - .14), (c * .21, s * .21, H + .02), (c * .275, s * .275, 1.13)], [(-.012, -.003), (.012, -.003), (.012, .003), (-.012, .003)], sm=40, tint=1.8)
    embers((0, 0, H - .02), .19, 30); g = rnd('bz')
    for i in range(3 if S.lod else 9): a = i * 2.4 + g.random(); c, s = math.cos(a), math.sin(a); p0, p1 = A(c * .16, s * .16, H), A(-c * .06 - s * .05, -s * .06 + c * .05, 1.2 + .08 * g.random()); r = .024 + .01 * g.random(); m = (p0 + p1) / 2; tube('bark_a' if i % 2 else WL, [p0, m], r, n=5, tint=.25); tube('bark_a' if i % 2 else WL, [m, p1], [r, r * .7], n=5, tint=.75); S.lod or tube('glow_fire', [p0 + A(0, 0, .03), m + A(-s, c, 0) * r * .5], [r * .9, r * .5], n=5, tint=(1, .5, .3), ao=0)
    # snow melted in a ring round it
    k = 12 if S.lod else 26; a = np.linspace(0, TAU, k); sweep('snow_cap', np.c_[.36 * np.cos(a), .36 * np.sin(a), a * 0 - .01], [(-.05, -.01), (.05, -.01), (.045, .03), (0, .05), (-.04, .025)], scale=1 + .3 * np.sin(a * 4), sm=80, caps=False); hexcol([(.36, -.05), (.14, .5)], n=6); hexcol([(.14, .5), (.28, 1.14)], n=6); anchor('anchor_fire', (0, 0, 1.12))


def hibachi_a():
    """glazed fire bowl with ash and embers, iron trivet, small kettle, tongs"""
    S.damp = .12; c = (.05, .09, .19); pot([(.2, 0), (.22, .015), (.25, .1), (.285, .24), (.29, .3), (.275, .325), (.29, .34)], (0, 0, 0), c, rim=(.12, .17, .28), n=26, dark=False); lathe(PLAIN, [(.29, .34), (.282, .346), (.25, .342), (.245, .3), (.001, .305)], n=26 if not S.lod else 8, sm=60, tint=np.array([(.14, .19, .3), (.16, .2, .32), (.1, .14, .24), (.42, .41, .4), (.5, .48, .46)]))
    if not S.lod:
        for i in range(12): a = i * TAU / 12; tube(PLAIN, [((float(np.interp(z, (.1, .24, .3), (.25, .285, .29))) + .001) * math.cos(a + d), (float(np.interp(z, (.1, .24, .3), (.25, .285, .29))) + .001) * math.sin(a + d), z) for z, d in ((.12, 0), (.18, .1), (.24, 0), (.28, -.1))], [.001, .006, .005, .001], n=4, tint=(.55, .6, .68), caps=False)
    embers((0, 0, .305), .1, 14, 2); lathe(IRON, [(.086, .375), (.1, .375), (.1, .383), (.086, .383), (.086, .375)], n=16, tint=1.8); [tube(IRON, [(.095 * math.cos(a), .095 * math.sin(a), .38), (.1 * math.cos(a), .1 * math.sin(a), .3)], .006, n=5, tint=1.7) for a in (0.3, 0.3 + TAU / 3, .3 + 2 * TAU / 3)]
    with at((0, 0, .383)):
        lathe(IRON, [(.04, 0), (.08, .004), (.098, .03), (.1, .055), (.08, .085), (.045, .098), (.043, .104), (.012, .11), (.009, .118), (.014, .128), (.001, .132)] if not S.lod else [(.05, 0), (.1, .05), (.04, .1), (.001, .12)], n=20, sm=50, tint=1.9); tube(IRON, [(.085, 0, .05), (.125, 0, .07), (.14, 0, .098)], [.017, .012, .008], n=7, tint=1.8); a = np.linspace(.3, math.pi - .3, 9); tube(IRON, [(0, .08 * math.cos(q), .06 + .1 * math.sin(q)) for q in a], .005, n=5, tint=1.7)
    S.lod or [tube(IRON, [(-.17, -.1 + d, .31), (-.24, -.17 + d, .52)], .0035, n=4, tint=2.) for d in (0, .014)]; hexcol([(.22, 0), (.29, .34)], n=8); anchor('anchor_lamp_1', (0, 0, .42), color='fire', radius=4, power=1., use='warm')      # charcoal: no anchor_fire, the engine would put tall flames round the kettle
