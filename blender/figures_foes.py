"""The three bandits, made of the pieces of the people kit (figures_wear, figures_hair): torn coat and headband; mask and straw cape; oni mask, red mane and laced armour.
items foe_a, foe_b, foe_chief ; the swords come from figures_kit.katana. figures_pack.py writes the bandit_*.glb"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H, hero_kit as K, hero_face as FA, hero_gear as HG, figures_core as Q, figures_kit as FK, figures_wear as W, figures_hair as FH, figures_tools as FT, rig as RIG
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, project, noise, fbm, curve
from hero_kit import v2
from figures_core import gp, tp, KP, FREE, MAIN, SECOND, ACCENT, HAIR, SKIN, INNER, CL, SK
from figures_wear import fab, stripes, patches, both, PLd, PL, bodice, sleeves, trousers, shins, feet, coat, obi, rope, sash, hide, cape, scarf, fur, strawp, lacquer, capture, conv
head = lambda P: H.one(P, 'head')


def torn(p, amp=.05, rips=.16, seed=3):
    """ragged lower edge with threads"""
    @v2
    def f(q):
        o = p(q); d = (1 - q.r) * (q.w[1] if hasattr(q, 'w') else .5); a, e = K.fray(d, q.st[:, 0], amp, rips, 22, seed, fringe=.014, bigf=8.); o['a'] = a; o['col'] = o['col'] * (1 - .35 * ss(.03, 0, e))[:, None]; return o
    return f


def armwraps(tint=.8, s0=.318):
    S = np.linspace(s0, .550, 130); a = np.arange(56) / 56 * TAU; prof = curve([(.31, .0462), (.35, .0478), (.40, .0428), (.46, .0350), (.52, .0288), (.555, .0288)])(S)[:, :1]; h = HG.wrap_h((S - S[0])[:, None] + 0 * a, a[None] + 0 * S[:, None], .029, 7)
    p = HG.wrap_paint(.029, 7, S[-1] - S[0], tint); q = gp(HG._tube(S, prof + h, a), p, ((18, 12), (7, 8), (3, 5)), FREE, True, w=W.w_sl, isl='awrap', dens=.8); return [q, q.mirror()]
def kote(lq):
    """laced plates on the forearm"""
    S = np.linspace(.325, .535, 60); a = np.radians(np.linspace(-115, 115, 40)); r = curve([(.31, .053), (.36, .054), (.42, .049), (.48, .041), (.54, .036)])(S)[:, :1] + .004 * ((S - .325) / .042 % 1)[:, None]; q = gp(HG._tube(S, r + 0 * a, a), lq, ((10, 9), (4, 6), (3, 4)), FREE, th=.004, w=W.w_sl, isl='kote', dens=.8, out=HG._tube(S, 0 * r + 0 * a, a).mean((0, 1))); return [q, q.mirror()]


def mask(p):
    """cloth over nose and mouth, tucked in the collar"""
    b = np.arange(72) / 72 * TAU; b = (b + math.pi) % TAU - math.pi; rows = []
    for t in np.linspace(0, 1, 34): z = 1.630 - .116 * t; zz = z + .010 * np.cos(b) * (1 - t); P = np.stack([.095 * np.sin(b), .010 - .105 * np.cos(b), zz], 1); off = np.interp(t, [0, .06, .4, 1], [.003, .0085, .0095, .017]) + .0022 * np.sin(b * 6 + 9 * t) * t + .0016 * np.sin(b * 3 - t * 30); off = off + .0125 * np.exp(-(b / .24) ** 2 - ((zz - 1.614) / .026) ** 2); f = lambda X: H.smin(W.FACE(X), H.rcone(X, (0, -.055, 1.565), (0, -.02, 1.50), .036, .060), .03); X = project(f, P, off, 8); X[:, 2] = zz; rows.append(X)
    w = lambda P: (lambda k: head(P) * k[:, None] + H.one(P, 'neck') * (1 - k)[:, None])(ss(1.525, 1.565, P[:, 2])); return [gp(np.array(rows), p, ((13, 30), (7, 16), (4, 9)), INNER, True, w=w, out=V(0, .01, 1.57), isl='mask', dens=.9, cav=1.3)]


def scabbard(col='1b1614', cord='4b3c2c', fit=('4a4d52', .5)):
    o = []
    for p in FK.saya(col, cord):
        if not H.own(p.mat): p.paint = FT.steel(fit[0], .35, fit[1]); p.isl = 'fit%d' % len(o)
        p.mat = CL; o.append(KP([p, p if p.isl == 'saya' else None, p if p.isl == 'saya' else None], FREE))
    return o
def old(L):
    """parts of the first version of the figures (triangles only)"""
    for p in L:
        if p.mat != CL: p.mat = SK if p.isl in ('oni', 'horn', 'fang') else CL
    return [KP([p, p if p.isl in ('oni', 'horn') else None, None], FREE) for p in L]


def foe_a():
    p = fab(pat=stripes(.022, .30, .62, 0, True), dirt=.45, hemc=.012); c = torn(fab('b8b8b8', '4c4c4c', pat=patches(.72, 3, .15, .2), dirt=.6)); W.SAYA = True
    o = bodice(p, PLd, None, {'eri': INNER, 'eri2': INNER}, off=.008) + sleeves(p, 'short', grow=.004, seed=2) + armwraps(.72) + trousers(fab(pat=patches(.68, 6), dirt=.8), 'balloon') + shins() + feet('tabi', INNER, 'waraji') + coat(c, .062, .48, ACCENT, .010, .70, .022, None, sewn=False, seed=4) + obi(fab('9a9a9a', '3c3c3c', dirt=.3), .955, 1.06, .040, 3, INNER) + rope(1.010, .050)
    lq = lacquer('2b2a2c', '5a3a2a', 5); A = np.radians(np.linspace(-80, 80, 40)); S = np.linspace(-.045, .150, 44); G = HG._tube(S, .084 + .010 * np.linspace(0, 1, 44)[:, None] + .004 * (np.linspace(0, 5, 44) % 1)[:, None] + .006 * (1 - np.cos(A)), A); sd = gp(G, lq, ((11, 11), (5, 6), (3, 4)), FREE, th=.005, w=lambda P: H.w_arm(P, True) * .55 + H.w_arm(P) * .45, isl='sode', dens=.8, out=lambda P: P.mean((0, 1), keepdims=True) - H.OUT * .12)
    strap = spline([(.115, -.095, 1.41), (.05, -.125, 1.36), (-.06, -.12, 1.25), (-.145, -.03, 1.14), (-.12, .09, 1.17), (0, .135, 1.31), (.09, .09, 1.44)], 26); q = project(W.torso, strap, .034, 6); o += [sd, tp(np.c_[q, np.full(26, .010), np.full(26, .004)], 6, W.leather('4d3524'), 1, FREE, W.w_bd, 'belt', up=np.array([unit(H.grad(W.BODY, np.float32([k]))[0]) for k in q]))]
    W.SAYA = False; return o + scabbard('241912', '5b4a34')


def foe_b():
    p = fab(pat=stripes(.014, .4, .78), dirt=.3, hemc=.012); W.SAYA = True; m = fab('b0b0b0', '303030', wv=1.2)
    o = bodice(p, PLd, None, {'eri': INNER, 'eri2': INNER}, off=.007) + sleeves(p, 'tight', grow=.003) + armwraps(.60, .36) + trousers(fab('d0d0d0', '585858', dirt=.6), 'balloon', sc=.7) + shins() + feet('tabi', INNER, 'waraji') + coat(torn(p, .02, .07, 6), .035, .66, MAIN, .004, .55, .012)[2:] + obi(fab('d8d8d8', '707070'), .960, 1.075, .036, 3, ACCENT) + sash(PL, INNER, z=1.012, off=.044, h=.012, knot=(.05, -.155), ends=((-.02, .15), (.03, .19)))
    o += mask(m) + scarf(m, INNER, h=1.500, r=(.020, .024), rad=(.080, .088)) + cape(strawp('b09058', '4a381d', frayd=.42), .20, 1.13, 1.06, FREE, .040, amp=1.6, seed=3, isl='mino1', rc=((8, 34), (5, 17), (3, 9)), th=0, folds=17, crumb=.008) + cape(strawp('c4a76a', '5b4524', frayd=.45), .12, 1.30, 1.26, FREE, .056, amp=1.3, seed=8, isl='mino2', rc=((7, 34), (4, 16), None), th=0, folds=21, crumb=.008) + cape(strawp('d0b57c', '6b5430', frayd=.5), .05, 1.41, 1.39, FREE, .068, amp=1., seed=5, isl='mino3', rc=((5, 30), None, None), th=0, folds=19, crumb=.006)
    W.SAYA = False; return o + scabbard('15151b', '7c2a22')


def mane():
    """bristling red hair, from the crown down the back"""
    s = FH.S(3); r = s.r; hl = FA.hairline; s.shell(hl, V(0, .03, 1.785), .013, isl='hmane')
    def wm(X): k = (ss(1.60, 1.46, X[:, 2]) * ss(.05, .11, X[:, 1]))[:, None]; return head(X) * (1 - k) + H.ladder(X, -X[:, 2], ['chest', 'scarf1', 'scarf2'], [-1.42, -1.27], [.05, .06]) * k
    C0 = V(0, .014, 1.680)
    for z, n, L, w, up, dn, lim in ((1.772, 12, .20, .020, 1.0, .25, 9), (1.755, 18, .25, .022, .85, .5, 9), (1.730, 21, .29, .023, .65, .75, 2.55), (1.700, 20, .33, .023, .5, 1., 2.2), (1.665, 18, .36, .023, .4, 1.2, 1.9), (1.625, 15, .38, .022, .35, 1.4, 1.6), (1.595, 11, .36, .021, .35, 1.5, 1.35)):
        for i in range(n):
            a = (i + .5 + r.uniform(-.35, .35)) / n * TAU - math.pi
            if math.pi - abs(a) > lim: continue
            p = project(W.FACE.skull, FH.on(a, max(z + r.uniform(-.008, .008), float(hl(np.array([a]))[0]) + .003))[None], .004)[0]; o = unit(p - C0); fl = V(math.sin(a), -math.cos(a), 0); k = L * r.uniform(.75, 1.2); sd = V(math.cos(a), math.sin(a), 0) * r.uniform(-.3, .3); back = V(0, .55, 0); d1 = unit(o + V(0, 0, up * .5) + back * .5 + sd); d2 = unit(fl * .45 + back + V(0, 0, -dn) + sd); X = np.array([p - o * .004, p + d1 * k * .20, p + d1 * k * .34 + d2 * k * .24, p + d1 * k * .38 + d2 * k * .54, p + d1 * k * .36 + d2 * k * .84 + (sd + V(0, .1, r.uniform(-.1, .35))) * k * .22]); X = spline(X, 9)
            s.lock(X, w * r.uniform(.9, 1.4), unit(X - C0 + V(0, .02, 0)), r.choice(list('abc')), 6, tint=r.uniform(.65, 1.15), wfun=wm)
    for i in range(26): a = -1.25 + 2.5 * (i % 13 + r.uniform(0, .9)) / 13; q = project(W.FACE, V(.05 * math.sin(a), -.03 - .045 * math.cos(a), (1.570 if i > 12 else 1.550) + .022 * abs(math.sin(a)))[None], 0.)[0]; l = r.uniform(.07, .115) * (1.15 - .45 * abs(a)); X = np.array([q, q + V(math.sin(a) * .010, -.012, -.014), q + V(math.sin(a) * .016, -.018, -l * .6), q + V(math.sin(a) * .012, -.010, -l)]); s.lock(spline(X, 7), .013, unit(np.c_[X[:1, 0] * 0 + math.sin(a), [-math.cos(a)], [.1]])[[0] * 7], r.choice(list('bc')), 4, tint=r.uniform(.6, 1.05))
    return s.done()


def foe_chief():
    import figures as OLD
    W.SAYA = True; W.LQ = lambda *a, **k: lacquer('201c1f', '8f2a1e', **{**k, 'gold': 'b8913f'})
    o = W.guard(); W.LQ = lacquer; p = fab(pat=stripes(.016, .4, .75)); o += kote(lacquer('201c1f', '8f2a1e', 5, gold='b8913f')) + sleeves(p, 'long', MAIN, grow=.006, end=.36, seed=3)[:2] + mane() + old(OLD.oni(W.FACE, None))
    fu = fur('4a423c', '9a9088', '1a1614', shag=.040); o += cape(fur('3a332f', '7a7068', under=True), .055, 1.37, 1.36, FREE, .052, amp=.6, seed=5, isl='furu', rc=((8, 30), (5, 16), (3, 9)), th=0, folds=7, crumb=.006, top=1.51)
    for r_, zf, of, i in ((.085, 1.33, .064, 1), (.045, 1.395, .078, 2)): o += cape(fu, r_, zf, zf - .01, FREE, of, amp=.8, seed=5 + i, isl=f'fur{i}', rc=((6, 34), None, None), th=0, folds=9, crumb=.010, top=1.515)
    W.SAYA = False; return o + scabbard('3a0f0c', 'b08e4c', ('b8913f', .15))
FOES = dict(foe_a=foe_a, foe_b=foe_b, foe_chief=foe_chief)
SWORD = dict(foe_a=dict(wrap='3a2a1c', skin='9d8d6c', worn=.18), foe_b=dict(wrap='1b1c26', skin='a79b80'), foe_chief=dict(wrap='4a120e', skin='c9bd9f', fit='metal_gold', fit_tint=.85, k_=1.12))


def build(names):
    arm = RIG.build('rig'); FK.use(W.FACE, W.BODY, arm); X, T = H.surface_nets(lambda P: H.smin(W.FACE(P), W.BODY(P), .02), H.axis(-.13, .13, .012), H.axis(-.14, .14, .012), H.axis(1.46, 1.80, .012))
    for n in names: Q.build(n, FOES[n](), (1024, 768 if n != 'foe_chief' else 1024), ao=.20, strength=.85, extra=[H.Part(X, T, np.zeros((len(T), 3, 2)), CL)])
