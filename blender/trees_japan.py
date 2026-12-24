"""The second half of trees.glb: weeping willow, ginkgo, zelkova, birch, camellia, winter cherry, red pines, propped lakeside pine, sacred sugi with its rope, moso and snow-bent bamboo, saplings, fallen trunk, stump.
The names keep a known prefix (pine_ cedar_ bare_ plum_ bamboo_): the engine recognises trees by it (canopy map, shadow LOD)."""
import math, numpy as np
import trees_tex as T, trees_core as K, trees as M
from trees_core import A, UP, Branch, path, at, pol, unit, lerp, sstep
from trees import Tree, PI, GA, ONE, finish, ramify, sprays, pine_pad, pine_limb, cloud_limb, pine_tree, onz, PINE, GREY, UMBER

def ember(z0, z1, lo=GREY, hi=(1., .80, .62)):
    """red pine: grey plates below, bare orange skin above"""
    return lambda X: lerp(A(lo), A(hi), sstep(z0, z1, X[:, 2] + .35 * K.vnoise(X, 1.7, 4))[:, None])
def pine_red_a(name):
    t = pine_tree(131, 13, 3.6, ember(2.2, 5.), (.9, .66, .5)); r = t.rng; P = A([[0, 0, -.2], [.03, 0, .5], [.22, .05, 2.2], [.34, -.06, 4.4], [.05, -.10, 6.6], [-.22, .04, 8.6], [-.10, .10, 10.4], [.12, .02, 11.8]]); t.trunk = P; t.branch(P, .31, .07, 0, snow=0, lobes=4, flare=.38, knob=.05, tint=t.wt); az = 1.
    for i in range(10): f = i / 9; z = lerp(6.0, 11.3, f); L = (2.5 * math.sin(PI * lerp(.34, .86, f)) + .5) * r.uniform(.85, 1.12); pine_limb(t, onz(P, z), az, lerp(.25, .75, f), L, lerp(.10, .05, f), 3 if L > 2.3 else 2, lerp(.98, .84, f) * r.uniform(.9, 1.1), bend=-.45, tip=.45, pr=.17, dome=.36); az += GA + r.uniform(-.35, .35)
    pine_pad(t, P[-1] + UP * .25, .85, 0, foot=P[-1])
    for z, a, l in ((3.6, 2., .5), (4.6, 5.1, .8), (5.3, .7, .6)): t.branch(path(onz(P, z), a, .15, l, 5, r), .04, .014, 2, snow=.9, parent_r=.2, tint=t.wt)
    return finish(name, t, **{**PINE, 'budget': (14000, 2400)})
def pine_red_b(name):
    """forked red pine: two orange stems that lean apart"""
    t = pine_tree(137, 10, 4., ember(1.2, 3.4), (.9, .66, .5)); r = t.rng; P = A([[.2, 0, -.2], [.2, 0, .4], [.05, .05, 1.6], [-.35, .05, 3.1], [-.95, -.05, 4.7], [-1.25, .05, 6.3], [-1.1, .1, 7.7], [-1.2, 0, 8.9]]); t.trunk = P; t.branch(P, .33, .06, 0, snow=.4, lobes=4, flare=.42, knob=.05, tint=t.wt); q = at(P, .24)[0]; S = A([q, q + A([.45, -.1, .8]), q + A([1.05, .05, 2.1]), q + A([1.35, .2, 3.5]), q + A([1.25, .1, 4.9]), q + A([1.55, 0, 6.0])]); S, _ = K.smooth(S, np.ones(len(S)), .8); t.branch(S, .20, .05, 1, parent_r=.3, snow=.5, tint=t.wt)
    for X, zs in ((P, ((4.3, 3.0, 1.7, 2), (5.2, 1.7, 1.9, 2), (5.9, 4.4, 1.9, 2), (6.7, 3.0, 2.0, 3), (7.4, .8, 1.5, 2), (8.1, 5.3, 1.3, 1), (8.4, 2.4, 1.2, 1))), (S, ((3.9, -.3, 1.8, 2), (4.7, 1.2, 1.7, 2), (5.4, -1.5, 1.7, 2), (6.0, .3, 1.7, 2), (6.6, 2.4, 1.2, 1)))):
        for z, a, L, n in zs: pine_limb(t, onz(X, min(z, X[-1][2] - .1)), a, .3, L, .03 + .022 * L, n, .86 * r.uniform(.9, 1.1), bend=-.4, tip=.4, pr=.15, dome=.36)
        pine_pad(t, X[-1] + UP * .22, .8, 0, foot=X[-1])
    return finish(name, t, **{**PINE, 'budget': (14500, 2500)})
def beam(t, pts, r0, r1, tint, lv=1): b = t.branch(A(pts, float), r0, r1, lv, snow=0, tint=tint, knob=.01); b.prop = True; return b
def straw_band(leaf, c, d, R, w, wind, n=10, tint=(.50, .36, .17), turns=4):
    """a few turns of rice straw rope around a post"""
    t_ = unit(np.cross(d, A([.31, .77, .55]))); b = np.cross(d, t_); th = np.linspace(0, 2 * PI, n + 1); m = n + 1
    for i in range(turns): z = (i + .5) / turns - .5; X = np.vstack([c + d * (z * w + s * w / turns * .5) + (np.cos(th)[:, None] * t_ + np.sin(th)[:, None] * b) * (R + e) for s, e in ((-1, .004), (0, .022), (1, .004))]); N = np.vstack([np.cos(th)[:, None] * t_ + np.sin(th)[:, None] * b + d * s * .7 for s in (-1, 0, 1)]); leaf.add(X, [f for g in (0, 1) for j in range(n) for f in ((g * m + j, g * m + j + 1, (g + 1) * m + j + 1), (g * m + j, (g + 1) * m + j + 1, (g + 1) * m + j))], np.tile(A([.875, T.SH / 4]), (3 * m, 1)), unit(N), np.outer(np.repeat((.45, 1., .45), m), tint), wind(X))
def pine_lean(name):
    """the old pine of the shore: thrown over the water (+x), twisted, one long limb resting on a wooden crutch bound with straw"""
    t = pine_tree(149, 5.5, 5.); P = A([[-2.6, 0, -.2], [-2.55, 0, .3], [-2.2, .12, .9], [-1.45, .16, 1.45], [-.65, -.10, 1.75], [.1, -.22, 2.2], [.55, .02, 2.85], [.45, .22, 3.5], [.8, .15, 4.1]]); t.trunk = P; t.branch(P, .40, .09, 0, snow=.8, lobes=5, flare=.55, knob=.10, pw=.9, tint=GREY); limb = lambda *a: cloud_limb(t, P, *a)
    limb(.55, [(.7, -.45, 2.05), (1.7, -.3, 2.1), (2.8, -.05, 1.95), (3.9, .1, 2.05)], .17, [(3.95, .1, 2.08, 1.05), (3.0, .85, 2.15, .82), (2.6, -.95, 2.15, .85), (1.5, .5, 2.3, .72)])
    limb(.42, [(-1.6, -.9, 2.0), (-1.7, -1.8, 2.15), (-1.5, -2.3, 2.1)], .11, [(-1.5, -2.25, 2.15, .95), (-.6, -1.6, 2.3, .72)])
    limb(.40, [(-1.9, 1.0, 2.0), (-2.1, 1.9, 2.2)], .10, [(-2.1, 1.95, 2.25, .92), (-1.1, 1.5, 2.35, .7)])
    limb(.70, [(-.2, .7, 3.0), (-.9, 1.2, 3.2)], .09, [(-.95, 1.25, 3.25, .92)]); limb(.74, [(1.2, -.5, 3.1), (1.9, -.9, 3.2)], .09, [(1.95, -.9, 3.25, .92), (1.2, -1.4, 3.35, .7)]); limb(.86, [(-.1, -.3, 3.8), (-.7, -.6, 3.95)], .07, [(-.75, -.6, 4.0, .85)]); limb(.88, [(1.2, .6, 3.9), (1.7, .9, 4.0)], .07, [(1.7, .95, 4.05, .82)]); pine_pad(t, A([.8, .15, 4.45]), 1.02, 0, foot=P[-1], snowk=1.1)
    W = (.62, .60, .60); beam(t, [(2.45, -.52, -.3), (2.55, -.12, 1.84)], .062, .052, W); beam(t, [(2.75, .42, -.3), (2.62, .02, 1.84)], .062, .052, W); beam(t, [(2.58, -.45, 1.84), (2.58, .38, 1.84)], .055, .055, W)
    def ropes(lod, wood, sn, leaf, more): straw_band(leaf, A([2.58, -.10, 1.90]), unit(A([1, .15, -.05])), .15, .26, t.wind, (10, 6)[lod], turns=(5, 2)[lod]); straw_band(leaf, A([2.57, -.08, 1.72]), unit(A([.1, .35, 2.1])), .105, .12, t.wind, (8, 5)[lod], turns=(3, 1)[lod])
    t.extra.append(ropes); return finish(name, t, **{**PINE, 'budget': (14000, 2600), 'steps': ((.22, .30, .45, .9), (.7, .9, 9, 9))})
def pine_young(name):
    t = pine_tree(151, 3.2, 1.3); r = t.rng; P = A([[0, 0, -.15], [0, 0, .3], [.06, .03, 1.1], [.0, -.02, 2.0], [.03, 0, 2.7]]); t.trunk = P; t.branch(P, .075, .02, 0, snow=0, tint=UMBER)
    for z, L, m in ((.75, .95, 5), (1.35, .8, 5), (1.95, .55, 5), (2.45, .30, 4)):
        for i in range(m):
            a = i / m * 2 * PI + z * 2 + r.uniform(-.25, .25); B = path(onz(P, z), a, .35, L * r.uniform(.85, 1.15), 5, r, .1, .06, .5); t.branch(B, .022, .009, 2, snow=.8, parent_r=.05, tint=UMBER); mid = onz(P, z) - UP * .4
            for f in (.35, .6, .8, 1.): q, d = at(B, f); t.tuft(q, unit(d + UP * .5 + r.normal(0, .2, 3)), .42 * r.uniform(.85, 1.1), r.random() < .6, mid, ONE * lerp(.8, 1.05, f)); f < 1 and [t.tuft(q + pol(a + s * 1.2, .2) * .13, unit(pol(a + s * 1.2) + UP * .5), .36, False, mid, ONE * .85) for s in (-1, 1)]
            t.snow.lump(at(B, .75)[0] + UP * .08, .15, .09, .055, a, .2)
    t.tuft(P[-1], UP, .46, True, P[-1] - UP * .5); [t.tuft(P[-1] - UP * .1, unit(pol(i * 1.257) + UP * .8), .42, False, P[-1] - UP * .5) for i in range(5)]; return finish(name, t, budget=(3600, 800), snow=(.22, .22), sides=((7, 4, 4, 3), (4, 0, 0, 0)), voxel=.045, k=.03, amp=.012)

STRAW = (.58, .45, .25)
def cedar_sacred(name):
    """goshinboku: a sugi of a thousand years, buttressed, three crowns, girdled with a shimenawa"""
    t = M.cedar(name, 71, 26., 4.4, 46, 8.0, 1.02, .11, shape=.55, el=(-.35, .35), sag=-1.05, lift=.7, lean=.25, fork=[(10.5, 2.4, 21.5, 16), (12.5, -.5, 19.0, 12)], tint=lambda X: lerp(A([.47, .49, .54]), A([.17, .19, .22]), sstep(6.5, 11., X[:, 2])[:, None]), lobes=7, flare=.55, raw=True); r = t.rng; b0 = t.br[0]; zr = 2.0; R = None
    for a, z, l in ((.9, 5.5, 1.5), (3.6, 6.6, 2.0), (5.2, 7.4, 1.6)): t.branch(path(onz(t.trunk, z), a, .3, l, 6, r, .3), .13, .04, 1, snow=.45, parent_r=.8, tint=(.8, .74, .7))          # dead stumps of limbs
    def rope(lod, wood, sn, leaf, more):
        P, Rr = K.smooth(b0.P, b0.R, .5); c = onz(P, zr); W = A(wood.q[0][0]) - c; W = W[(np.abs(W[:, 2]) < .8) & (np.hypot(W[:, 0], W[:, 1]) < 2)]; wa = np.arctan2(W[:, 1], W[:, 0]); wr = np.hypot(W[:, 0], W[:, 1]); RAD = lambda a: float(np.percentile(wr[np.cos(wa - a) > .93], 70)) - .02;          # pulled tight round the real stem, ribs and all
        n, s = ((132, 12), (22, 5))[lod]; U = np.arange(n + 1) / n * 2 * PI; V = np.arange(s + 1) / s * 2 * PI; thick = .10 + .085 * np.abs(np.sin(U / 2)) ** 1.5; sag = -.10 * np.abs(np.sin(U / 2)) ** 2          # thickest and lowest at the front
        prof = lambda v, u: 1 + .34 * np.abs(np.cos(1.5 * v + 13 * u)) ** .7 - .08; X, C = [], []; a0 = PI / 2
        for u, th, zz in zip(U, thick, sag): e = pol(u + a0); k = prof(V, u); bump = b0.R[1] * 0; X.append(c + e * (RAD(u + a0) + th * .8) + UP * zz + (np.cos(V) * k * th)[:, None] * e + (np.sin(V) * k * th)[:, None] * UP); C.append(np.outer(np.clip((k - .92) * 2.9 + .14, 0, 1.05), STRAW))
        X = np.vstack(X); m = s + 1; F = [f for i in range(n) for j in range(s) for f in ((i * m + j, (i + 1) * m + j + 1, i * m + j + 1), (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1))]; F = A(F); N = K.vnormals(X, F); mid = c + np.repeat(np.stack([pol(u + a0) for u in U]), m, 0) * 1.; (np.einsum('ij,ij->', N, X - mid) < 0) and (F := F[:, ::-1]) is not None; N = K.vnormals(X, F); leaf.add(X, F, np.tile(A([.875, T.SH / 4]), (len(X), 1)), N, np.vstack(C), 0 * X[:, 0]); snow_q = np.sin(np.linspace(.35, PI - .35, 4))
        if lod == 0:          # snow lying on the rope
            q4 = np.linspace(.30, PI - .30, 5); Y = []; ks = range(0, n + 1, 3)
            for i in ks: e = pol(U[i] + a0); g = .7 + .45 * math.sin(i * .21 + 1) * math.sin(i * .083); Y.append(c + e * (RAD(U[i] + a0) + thick[i] * .8) + UP * sag[i] + np.cos(q4)[:, None] * e * thick[i] * (.6 + .4 * g) + np.sin(q4)[:, None] * UP * (thick[i] * 1.02 + .055 * g))
            m2 = len(ks); Y = np.vstack(Y); G = A([f for i in range(m2 - 1) for j in range(4) for f in ((i * 5 + j, i * 5 + 6 + j, i * 5 + 1 + j), (i * 5 + j, i * 5 + 5 + j, i * 5 + 6 + j))]); M = K.vnormals(Y, G)
            if M[:, 2].mean() < 0: G = G[:, ::-1]; M = -M
            sn.add(Y, G, Y[:, :2] / 4 + Y[:, 2:] * .1, M, K.SNOWC(M), 0 * Y[:, 0])
        for i, u in enumerate((PI - 1.05, PI - .36, PI + .36, PI + 1.05, .0)):          # shide: folded white paper lightning, and straw tassels between
            e = pol(u + a0); sd = np.cross(UP, e); th = float(np.interp(u, U, thick)); q = c + e * (RAD(u + a0) + th * 1.75) + UP * (float(np.interp(u, U, sag)) - th * .8); w, h = .15, .20; y = 0.
            for j in range(4): off = sd * (.045 * (1 if j % 2 else -1)) + e * (.02 * j + .03 * (j % 2)); V4 = A([q + off - sd * w / 2 - UP * y, q + off + sd * w / 2 - UP * (y + .05), q + off + sd * w / 2 - UP * (y + h + .05), q + off - sd * w / 2 - UP * (y + h)]); y += h * .86; g = (1., .84)[j % 2]; leaf.add(V4, [(0, 2, 1), (0, 3, 2)], np.tile(A([.875, T.SH / 4]), (4, 1)), np.tile(unit(e + UP * .1), (4, 1)), np.full((4, 3), g), A([.1, .1, .3, .3]) + .12 * j)
        for u in (PI - .70, PI, PI + .70):
            e = pol(u + a0); th = float(np.interp(u, U, thick)); q = c + e * (RAD(u + a0) + th * 1.2) + UP * (float(np.interp(u, U, sag)) - th * .7); ns = (9, 5)[lod]; V = np.arange(ns + 1) / ns * 2 * PI; g1 = np.cross(UP, e); rows = ((0., .035), (.07, .05), (.09, .038), (.45, .085)); X = np.vstack([q - UP * z + (np.cos(V)[:, None] * g1 + np.sin(V)[:, None] * e) * rr for z, rr in rows]); m = ns + 1; N = np.tile(np.cos(V)[:, None] * g1 + np.sin(V)[:, None] * e, (4, 1)); leaf.add(X, [f for g in range(3) for j in range(ns) for f in ((g * m + j, (g + 1) * m + j, (g + 1) * m + j + 1), (g * m + j, (g + 1) * m + j + 1, g * m + j + 1))], np.tile(A([.875, T.SH / 4]), (len(X), 1)), N, np.outer(np.repeat((.6, 1., .5, 1.), m) * np.tile(.8 + .2 * (np.arange(m) % 2), 4), STRAW), np.repeat((0, .05, .05, .25), m))
    t.extra.append(rope); return finish(name, t, **{**M.SUGI, 'budget': (20000, 3400), 'snow': (.22, .22), 'grow': .30, 'voxel': .11, 'steps': ((.9, 1.3, 9, .8), (2.8, 3., 9, 9)), 'sides': ((26, 3, 3, 3), (12, 3, 0, 0))})
def cedar_young(name): return M.cedar(name, 73, 4.6, 1.05, 22, .5, .085, .05, shape=.9, el=(.05, .7), sag=-.7, lift=.4, lean=.02, lobes=0, flare=0., snow=(.40, .28), sides=((8, 3, 3, 0), (4, 0, 0, 0)), steps=((.5, .8, 1.2, .5), (1.5, 9, 9, 9)), k=.03, low=(9., .022, .018, 34, 0), budget=(7560, 1000))

def bare_keyaki(name):
    """zelkova of the square: a short thick bole that opens like a vase into a hundred rising arms, the outline a perfect fan"""
    t = Tree(163, 'leaf_winter', 15.5, 7.2, 'bark_smooth'); r = t.rng; tn = (.30, .28, .27); P = A([[0, 0, -.2], [0, 0, .5], [.06, .03, 1.5], [.0, .08, 2.6], [-.05, .05, 3.6], [.02, 0, 4.6]]); t.trunk = P; t.branch(P, .62, .40, 0, snow=0, lobes=6, flare=.55, knob=.05, pw=1., tint=tn)
    for i in range(9):
        a = i * 2 * PI / 6 + r.uniform(-.2, .2); e = r.uniform(.92, 1.10) if i < 6 else r.uniform(1.25, 1.38); q, _ = at(P, .72 + .26 * (i % 3) / 2); L = r.uniform(8.0, 9.4); X = path(q, a, e, L, 11, r, -.22, .06, -.05); t.branch(X, .27 if i < 6 else .30, .03, 1, parent_r=.42, collar=1.3, tint=tn, snow=.7); mid = q + UP * 2
        for Q, r2 in ramify(t, X, .22, 2, 6, .42, .50, -.12, .07, -.1, .30, tint=tn, up=.16, rk=.5, npt=7):
            for W, _ in ramify(t, Q, r2, 3, 3, .45, .55, -.1, .08, -.1, .25, tint=tn, up=.12, npt=5): [t.card('keyaki0', at(W, f)[0], unit(at(W, f)[1] + r.normal(0, .18, 3)), 1.75 * r.uniform(.85, 1.15), r.uniform(-1.4, 1.4), .06, mid, ONE * r.uniform(.85, 1.)) for f in (.25, .6, .97)]
            [t.card('keyaki0', at(Q, f)[0], unit(at(Q, f)[1] + r.normal(0, .15, 3)), 1.9, r.uniform(-1.4, 1.4), .05, mid) for f in (.35, .65, 1.)]; [t.card(f'bare{r.integers(2)}', at(X, f)[0], unit(at(X, f)[1] + r.normal(0, .45, 3)), 1.5, r.uniform(-1.4, 1.4), .05, mid) for f in (.55, .75, .9)]
        t.card('keyaki0', X[-1], unit(X[-1] - X[-2]), 2., r.uniform(-1, 1), .05, mid); [t.snow.lump(at(X, g)[0] + UP * .16, .30, .13, .10, a, 1.) for g in (.04, .1)]
    t.snow.lump(P[-1] + UP * .1, .42, .40, .25); return finish(name, t, budget=(15500, 2300), snow=(.06, .07), sides=((16, 7, 3, 3), (8, 3, 0, 0)), steps=((.5, .8, 1.1, 1.5), (1.5, 2.2, 9, 9)), voxel=.08, root=.92, rw=1.05, rh=.02, ridges=(1, 0), colr=.05, ao=1.6)
def bare_willow(name):
    """yanagi: a leaning, split old bole, arms that rise and fall, and curtains of straw-yellow rods almost to the ground"""
    t = Tree(167, 'leaf_winter', 8.5, 4.6); r = t.rng; tn = (.95, .92, .88); P = A([[-.5, 0, -.2], [-.48, 0, .4], [-.25, .05, 1.2], [.05, -.02, 2.1], [.10, .06, 3.0], [-.10, .10, 3.9], [.05, .05, 4.9]]); t.trunk = P; t.branch(P, .42, .14, 0, snow=.5, lobes=5, flare=.5, knob=.10, tint=tn); arms = []
    for f, a, e, L in ((.42, .2, .95, 4.3), (.48, 2.5, .90, 4.4), (.58, 4.2, .95, 4.2), (.66, 1.3, 1.05, 4.0), (.76, 3.3, 1.0, 3.9), (.84, 5.4, 1.05, 3.8), (.92, .7, 1.15, 3.2), (.99, 2.7, 1.25, 2.9)):
        q, _ = at(P, f); X = path(q, a, e, L, 11, r, -1.75, .10, .0); t.branch(X, .42 * lerp(.42, .28, f), .018, 1, parent_r=.3, tint=tn); arms.append((X, 5)); arms += [(Q, 3) for Q, _ in ramify(t, X, .42 * lerp(.4, .26, f), 2, 4, .75, .52, -1.2, .12, 0, .28, tint=tn, up=.20)]
    for X, m in arms:
        for j in range(m * 2 + 1):
            f = lerp(.35, 1., j / (m * 2)); q, d = at(X, f); a = math.atan2(d[1], d[0]) + r.uniform(-.9, .9); L = min(r.uniform(1.9, 3.3), (q[2] - .25) / 1.18)
            if L < .7: continue
            t.card('willow0', q, unit(pol(a) * lerp(.42, .16, L / 3.3) - UP * .62), L, r.uniform(-1.5, 1.5), .42, A([0, 0, q[2] - 1.]), ONE * r.uniform(.82, 1.05), (.05, .60))
        [t.snow.lump(at(X, g)[0] + UP * .05, .16, .07, .06, r.uniform(0, 6)) for g in (.3, .5) if X.shape[0] > 6]
    return finish(name, t, budget=(11500, 2000), snow=(.10, .10), segs=(4, 2), steps=((.3, .36, .45, .5), (1., 1.1, 1.8, 9)), voxel=.055, k=.04, amp=.02, root=.8, rw=1.1, rh=.03, ridges=(2, 0), grow=.30)
def bare_ginkgo(name):
    """icho: a straight grey pillar, short steep limbs, the last gold leaves still on their spurs, more of them low and inside"""
    t = Tree(173, 'leaf_broad', 14, 4.2); r = t.rng; tn = (1., .98, .96); P = A([[0, 0, -.2], [0, 0, .5], [.06, .02, 2.5], [-.03, .06, 5.0], [.05, 0, 7.5], [.0, .03, 10.], [.02, 0, 12.6]]); P2, _ = K.smooth(P, np.ones(len(P)), 1.); t.trunk = P2; t.branch(P2, .42, .06, 0, snow=0, lobes=6, flare=.45, knob=.05, tint=tn); az = .3
    for i in range(17):
        f = i / 16; z = lerp(2.6, 12.2, f); L = (3.9 * (1 - f) ** .75 + .9) * r.uniform(.85, 1.12); q = onz(P2, z); X = path(q, az, lerp(.55, 1.1, f), L, 8, r, .10, .09, .2); r0 = .032 + .022 * L; t.branch(X, r0, .014, 1, parent_r=.2 * (1 - f) + .06, tint=tn); mid = A([0, 0, z - .5]); az += GA + r.uniform(-.3, .3)
        for Q, _ in ramify(t, X, r0, 2, 3 if L > 1.8 else 2, .8, .42, .1, .10, .2, .30, tint=tn, up=.2): [r.random() < .80 and t.card('ginkgo0', at(Q, g)[0], unit(at(Q, g)[1] + r.normal(0, .3, 3)), 1.0 * r.uniform(.85, 1.15), r.uniform(-1., 1.), .06, mid, ONE * r.uniform(.88, 1.04)) for g in (.3, .65, 1.)]
        [t.card('ginkgo0', at(X, g)[0], unit(at(X, g)[1] + r.normal(0, .45, 3)), 1.05 * r.uniform(.85, 1.1), r.uniform(-1.2, 1.2), .06, mid, ONE * r.uniform(.85, 1.02)) for g in (.22, .4, .6, .8, 1.)]; t.snow.lump(at(X, .12)[0] + UP * .05, .16, .09, .08, az)
    return finish(name, t, budget=(12000, 2100), snow=(.07, .08), sides=((14, 6, 4, 3), (7, 4, 0, 0)), steps=((.5, .45, .5, .5), (1.8, 1.4, 9, 9)), voxel=.06, k=.04, amp=.02, root=.85, rw=1.1, rh=.03, ridges=(2, 0), colr=.05)
def bare_birch(name):
    """shirakaba: two slim white stems with black scars, wine-brown twigs that hang at the ends"""
    t = Tree(179, 'leaf_winter', 11, 2.7, 'bark_smooth'); r = t.rng; dark = (.30, .20, .19); white = lambda X: lerp(A([.52, .47, .43]), A([1., 1., 1.]), sstep(.0, .9, X[:, 2] + .3 * K.vnoise(X, 3., 2))[:, None]); mixr = lambda q: (lambda X: lerp(A([.85, .82, .80]), A(dark), sstep(.05, .7, np.linalg.norm(X - q, axis=1))[:, None])); stems = [A([[.0, 0, -.2], [.0, 0, .5], [.10, .03, 2.5], [.02, .0, 5.], [.16, -.05, 7.6], [.10, .0, 10.2]]), A([[.38, .16, -.2], [.42, .18, .5], [.80, .30, 2.3], [1.10, .32, 4.3], [1.22, .45, 6.2], [1.45, .42, 8.1]])]; t.trunk = stems[0]
    for s, (S, r0, m) in enumerate(zip(stems, (.135, .105), (17, 13))):
        S, _ = K.smooth(S, np.ones(len(S)), .9); t.branch(S, r0, .022, 0, snow=0, lobes=0, knob=.02, tint=white); az = s * 2.; Ht = S[-1][2]
        for i in range(m):
            f = i / (m - 1); z = lerp(Ht * .28, Ht - .2, f); L = (2.0 * (1 - f) ** .7 + .6) * r.uniform(.85, 1.15); q = onz(S, z); X = path(q, az, lerp(.75, 1.15, f), L, 8, r, -.75, .08, -.35); t.branch(X, .014 + .010 * L, .007, 1 if L > 1.6 else 2, parent_r=r0 * .6, tint=mixr(q), snow=.8); az += GA + r.uniform(-.3, .3); mid = A([S[0][0], 0, z - .5])
            for g in (.25, .4, .55, .7, .85, 1.): o, d = at(X, g); t.card(('keyaki0', 'bare0', 'bare1')[r.integers(3)], o, unit(d * .8 + r.normal(0, .3, 3) - UP * .12), lerp(1.25, .9, f) * r.uniform(.85, 1.15), r.uniform(-1.3, 1.3), .38, mid, A([.92, .80, .80]) * r.uniform(.85, 1.), (0., .4))
    return finish(name, t, budget=(8500, 1600), snow=(.05, .06), sides=((12, 5, 3, 3), (6, 3, 0, 0)), steps=((.45, .35, .4, .5), (1.6, 1.2, 9, 9)), voxel=.05, root=.92, rw=1.1, rh=.02, ridges=(2, 0), colr=.05)
def bare_young(name):
    t = Tree(181, 'leaf_winter', 3.6, 1.2); r = t.rng; tn = (.9, .86, .84); P = A([[0, 0, -.15], [.02, 0, .5], [.10, .03, 1.3], [.02, .06, 2.1], [.08, .02, 2.9]]); t.trunk = P; t.branch(P, .05, .015, 0, snow=.6, tint=tn)
    for i in range(9): f = lerp(.35, 1., i / 8); q, _ = at(P, f); X = path(q, i * GA, lerp(.7, 1.1, f), lerp(1.2, .55, f), 6, r, -.1, .12, .2); t.branch(X, .018, .007, 2, parent_r=.03, tint=tn); sprays(t, X, ('bare0', 'bare1'), .85, (.35, .65, 1.))
    return finish(name, t, budget=(1900, 450), snow=(.05, .06), sides=((6, 4, 4, 3), (4, 0, 0, 0)), voxel=.04, k=.03, amp=.01, root=.92)

def plum_cherry(name):
    """fuyuzakura: a low wide winter cherry, dark ringed bark, level layers of pale flowers"""
    t = Tree(191, 'leaf_winter', 6, 4.2, 'bark_smooth'); r = t.rng; tn = (.24, .17, .16); P = A([[-.2, 0, -.2], [-.2, 0, .3], [-.02, .05, .9], [.14, -.03, 1.5], [.02, .02, 2.2], [-.08, .06, 2.9]]); t.trunk = P; t.branch(P, .30, .16, 0, snow=.5, lobes=5, flare=.5, knob=.08, pw=1., tint=tn)
    for f, a, e, L in ((.50, .2, .55, 3.7), (.56, 2.3, .50, 3.8), (.64, 4.3, .55, 3.6), (.74, 1.3, .75, 3.3), (.80, 3.3, .75, 3.3), (.88, 5.3, .80, 3.2), (.95, .6, 1.05, 2.7), (.99, 2.9, 1.15, 2.6)):
        q, _ = at(P, f); rr = .30 * lerp(.48, .34, f); X = path(q, a, e, L, 10, r, -.70, .14, .15); t.branch(X, rr, .018, 1, parent_r=.2, tint=tn, knob=.06); mid = q
        for Q, r2 in ramify(t, X, rr, 2, 6, .85, .48, -.35, .13, .15, .22, tint=tn, up=.12): sprays(t, Q, ('cherry0', 'cherry1'), 1.0, (.3, .55, .8, 1.), el=.02, droop=.12)
        sprays(t, X, ('cherry0', 'cherry1'), 1.05, (.5, .7, .85, 1.), el=.05, droop=.1)
        for g in (.2, .45): c, d = at(X, g); t.snow.lump(c + UP * (rr * .8 + .02), .20, .05 + rr * .8, .05 + rr * .4, math.atan2(d[1], d[0]), math.asin(d[2]))
    return finish(name, t, budget=(12000, 2200), snow=(.09, .09), sides=((13, 8, 4, 3), (7, 4, 3, 0)), steps=((.24, .28, .34, .4), (.8, .9, 1.3, 9)), voxel=.05, k=.035, amp=.02, root=.88, rw=1.1, rh=.03)
def plum_camellia(name):
    """yabutsubaki: a dense glossy dome on smooth pale stems, red flowers among the snow, some fallen whole at its foot"""
    t = Tree(193, 'leaf_broad', 4.6, 1.9, 'bark_smooth'); r = t.rng; tn = (.52, .47, .42); P = A([[0, 0, -.15], [.02, 0, .4], [.08, .04, 1.1], [.0, .06, 2.0], [.03, 0, 3.1]]); t.trunk = P; t.branch(P, .115, .04, 0, snow=.3, lobes=3, flare=.25, knob=.03, tint=tn)
    for a in (.8, 3.4): X = path((.05 * math.cos(a), .05 * math.sin(a), .1), a, 1.15, 2.2, 7, r, .1, .06); t.branch(X, .075, .025, 0, snow=.3, tint=tn, knob=.02)
    c0 = A([0, 0, 2.45]); balls = [(c0 + A([0, 0, .75]), .98)] + [(c0 + pol(i * 1.257 + r.uniform(-.3, .3)) * r.uniform(.72, .92) + UP * r.uniform(-.75, .35), r.uniform(.80, .98)) for i in range(5)] + [(c0 - UP * .25, 1.05)]; pts = []
    for cb, R in balls:          # a camellia is a heap of rounded boughs with dark seams between them, not an egg
        for i in range(44):
            z = 1 - 2 * (i + .5) / 44; a = i * GA + cb[0] * 9; n = A([math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z]); q = cb + n * R * r.uniform(.88, 1.06)
            if q[2] > .75 and not any(np.linalg.norm(q - c2) < R2 * .86 for c2, R2 in balls if c2 is not cb): pts.append((q, n, a, z))
    for q, n, a, z in pts:          # shoots end on an egg-shaped shell and point out of it
        cell = 'camellia1' if z > .15 or r.random() < .12 else 'camellia0'; d = unit(n + UP * .55 + r.normal(0, .25, 3)); L = .88 * r.uniform(.85, 1.15); o = q - d * L * .60; dk = lerp(.70, 1.04, sstep(-.9, .5, z)); t.fold(cell, o, d, L, r.uniform(-.6, .6), .10, c0 - UP * .3, ONE * dk * r.uniform(.88, 1.05), drop=r.uniform(.2, .5)); t.card('camellia0', q - n * .30 - UP * .10, unit(pol(a + r.choice((-1, 1)) * r.uniform(.9, 1.6), .15)), L * .9, r.uniform(-1.3, 1.3), .08, c0 - UP * .3, ONE * dk * .66)
        z > .45 and r.random() < .5 and t.snow.lump(q + UP * .01 - n * .10, r.uniform(.12, .22), r.uniform(.10, .16), r.uniform(.07, .10), a + 1.57, 0.)
    for i in range(14): a = i * GA; q = c0 + pol(a, r.uniform(-.2, .9)) * .9; t.branch(path(at(P, r.uniform(.45, .9))[0], a, .7, .9, 4, r), .022, .010, 2, snow=.5, parent_r=.05, tint=tn)
    for cb, R in balls[:-1]: t.snow.lump(cb + UP * R * .88, R * .40, R * .32, .15, cb[0] * 5)
    def fallen(lod, wood, sn, leaf, more):
        for i in range((15, 6)[lod]):
            a = i * GA + .5; q = pol(a) * (.55 + 1.15 * math.sqrt((i * .618) % 1)) + UP * .035; k = (1., 1.5)[lod] * (.048 + .012 * (i % 3)); th = np.arange(6) / 6 * 2 * PI + i; e = np.stack([np.cos(th), np.sin(th), 0 * th], -1); X = np.vstack([q + e * k + UP * .022, q + e * k * .45 + UP * .004, q[None] + UP * .012]); C = np.vstack([np.tile(A([.62, .025, .035]), (6, 1)), np.tile(A([.30, .01, .015]), (6, 1)), A([[.95, .62, .12]])]); leaf.add(X, [f for j in range(6) for f in ((j, (j + 1) % 6, 6 + (j + 1) % 6), (j, 6 + (j + 1) % 6, 6 + j), (6 + j, 6 + (j + 1) % 6, 12))], np.tile(A([.875, T.SH / 4]), (13, 1)), np.tile(UP, (13, 1)), C, np.zeros(13))
    t.extra.append(fallen); return finish(name, t, budget=(9000, 1700), snow=(.24, .24), segs=(3, 1), voxel=.05, k=.035, amp=.015, root=.72, sides=((9, 5, 4, 3), (5, 0, 0, 0)), steps=((.3, .4, .4, .4), (1., 9, 9, 9)))

def bamboo_moso(name): return M.bamboo(name, 139, 14., 6, 1.15, 1.35, 1.12, R=(.050, .078), low=.40, arch=2.6, budget=(9000, 1300), wide=2.4, bias=.25)
def bamboo_bent(name):
    """a clump the snow has pulled down: long bows whose heads nearly touch the ground"""
    return M.bamboo(name, 157, 8.6, 5, .40, 4.2, .92, R=(.034, .048), low=.30, arch=1.8, sink=.66, heavy=1.5, budget=(7000, 1050), wide=4.)

WOODCUT = [(.50, .33, .19), (.66, .47, .29), (.48, .31, .18), (.62, .44, .27), (.44, .28, .16), (.17, .12, .09)]
def moss(leaf, spots, wind, lod):
    """cushions of moss: many small ones melting into each other, thinner and darker at the border. spots: (centre, half length, half height, outward direction)"""
    r = np.random.default_rng(7)
    for i, (c, a, h, d) in enumerate(spots):
        d = unit(A(d, float)); s = unit(np.cross(UP, d)); yaw = math.atan2(s[1], s[0])
        for j in range((16, 4)[lod]): x, z = r.uniform(-1, 1), r.uniform(-1, 1); k = max(0., 1 - x * x * .8 - z * z * .6) ** .5; w = (.05 + .11 * k) * (1, 1.9)[lod]; K.lumpmesh(leaf, A(c, float) + s * x * a + UP * z * h - d * (.03 + .14 * z * z * h), w * 1.3, .035 + .02 * k, w, yaw, wind, A([.80, .74, .52]) * lerp(.35, .95, k) * r.uniform(.8, 1.1), *((6, 4), (4, 2))[lod], patch='moss', seed=i * 9 + j)
def log_snow_a(name):
    """a sugi blown over long ago: torn root plate, broken arms, moss on the shaded flank, a long quilt of snow"""
    t = Tree(197, 'leaf_broad', 1.6, 3.6, 'bark_sugi'); r = t.rng; tn = (.42, .39, .39); P = A([[-3.1, 0, .46], [-2.4, .02, .44], [-1., -.06, .38], [.6, .05, .34], [2.0, -.04, .28], [3.2, .06, .24]]); t.trunk = A([[0, 0, 0], [0, 0, 1.6]], float); b = t.branch(P, .43, .27, 0, snow=0, lobes=5, flare=.30, knob=.05, pw=1., tint=tn)
    for i in range(11): a = i / 11 * 2 * PI + r.uniform(-.2, .2); d = A([-.35, math.cos(a), math.sin(a)]); q = A([-3.0, 0, .46]) + d * .22; L = r.uniform(.45, .85); X = A([q, q + unit(d) * L * .5 + r.normal(0, .05, 3), q + unit(d + A([-.4, 0, -.15])) * L + r.normal(0, .08, 3)]); X[:, 2] = np.maximum(X[:, 2], -.12); t.branch(X, .11, .022, 1, snow=.8, parent_r=.0, tint=(.46, .40, .38))
    for x, a, e, L in ((-1.3, 1.5, .5, .8), (.1, -1.4, .35, .9), (.9, 1.7, .9, .55), (1.9, -1.8, .6, .6)): q = A([x, 0, .36]); t.branch(path(q, a, e, L, 5, r, .2), .075, .035, 1, snow=1., parent_r=.3, tint=tn)
    for i in range(16): x = lerp(-2.9, 3.0, (i + .5) / 16); c, _ = at(P, (x + 3.1) / 6.3); w = lerp(.36, .22, (x + 3) / 6); t.snow.lump(c + UP * w * .98 + A([0, r.uniform(-.05, .05), 0]), r.uniform(.24, .40), w * r.uniform(.62, .92), w * r.uniform(.30, .52), r.uniform(-.1, .1)) if r.random() < .9 else None
    for i in range(26): x = lerp(-3.2, 3.2, i / 25); s = 1 if i % 2 else -1; t.snow.lump(A([x, s * (.36 + r.uniform(0, .10)), -.14]), r.uniform(.42, .66), r.uniform(.28, .42), r.uniform(.22, .34), r.uniform(-.15, .15))
    def ends(lod, wood, sn, leaf, more):
        e = unit(P[-1] - P[-2]); K.disc(leaf, P[-1] + e * .01, e, .27, t.wind, WOODCUT if lod == 0 else WOODCUT[::3], (14, 7)[lod]); K.disc(leaf, P[0] - e * .02, -unit(P[1] - P[0]), .50, t.wind, [(.10, .075, .06), (.14, .10, .08), (.09, .07, .06)], (12, 6)[lod], .2)
        moss(leaf, [((-1.9, -.40, .46), .60, .20, (0, -1, .2)), ((-.5, -.37, .42), .55, .17, (0, -1, .2)), ((1.2, -.31, .36), .50, .14, (0, -1, .2)), ((-2.3, .40, .46), .40, .18, (0, 1, .2)), ((.4, .34, .38), .45, .14, (0, 1, .2))], t.wind, lod)
    t.extra.append(ends); n = finish(name, t, budget=(4200, 900), snow=(.42, .42), sides=((16, 7, 5, 4), (9, 4, 0, 0)), steps=((.26, .2, .2, .2), (1.0, .4, 9, 9)), voxel=.05, k=.05, amp=.02, base=False, colr=.06, rw=1.1, rh=.03); return n
def stump_moss_a(name):
    """an old felling cut: roots gripping the ground, moss up the north side, a cushion of snow and a seedling that took hold"""
    t = Tree(199, 'leaf_broad', 1.1, 1.0, 'bark_sugi'); r = t.rng; tn = (.46, .42, .41); P = A([[0, 0, -.2], [0, 0, .15], [.02, .01, .45], [.01, .02, .80]]); t.trunk = P; t.branch(P, .50, .40, 0, snow=0, lobes=6, flare=.55, knob=.06, pw=.6, tint=tn)
    for i in range(6): a = i / 6 * 2 * PI + r.uniform(-.25, .25); q = pol(a) * .42 + UP * .16; X = A([q, q + pol(a) * .32 - UP * .10, q + pol(a + r.uniform(-.4, .4)) * .72 - UP * .24]); t.branch(X, .15, .05, 1, snow=.5, tint=tn)
    t.snow.lump((-.03, .03, .81), .39, .35, .15, .4); t.snow.lump((.14, -.12, .82), .26, .22, .10); [t.snow.lump(pol(i * 1.05 + .3) * r.uniform(.66, .78) - UP * .17, .46, .36, r.uniform(.26, .32), i * 1.05 + 1.87) for i in range(6)]
    def top(lod, wood, sn, leaf, more): K.disc(leaf, A([.01, .02, .81]), UP, .415, t.wind, WOODCUT if lod == 0 else WOODCUT[::3], (18, 8)[lod], .06); moss(leaf, [((.03, .50, .32), .22, .26, (0, 1, .2)), ((-.36, .34, .28), .16, .22, (-1, 1, .2)), ((.40, .30, .24), .16, .20, (1, .8, .2)), ((-.50, -.18, .16), .16, .12, (-1, -.4, .3))], t.wind, lod)
    t.extra.append(top); return finish(name, t, budget=(2600, 560), snow=(.34, .34), sides=((20, 7, 4, 3), (9, 4, 0, 0)), steps=((.14, .16, .2, .2), (.4, .4, 9, 9)), voxel=.045, k=.04, amp=.015, base=False, rw=1.1, rh=.03)

SPECIES = [pine_red_a, pine_red_b, pine_lean, pine_young, cedar_sacred, cedar_young, bare_keyaki, bare_willow, bare_ginkgo, bare_birch, bare_young, plum_cherry, plum_camellia, bamboo_moso, bamboo_bent, log_snow_a, stump_moss_a]
