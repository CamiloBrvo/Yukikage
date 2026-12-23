"""The people of Yukikage: three bandits, two villagers, one monk. Blender -b --factory-startup -P blender/figures.py -- [name ...]   (no name = all six)
Each one is written to its own public/models/<name>.glb, because three.js renames the bones of a second skeleton in the same file. The cat is in figures_cat.py -> figures.glb.
Look at them with figures_view.py."""
import bpy, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, rig as RIG, human_lib as H, figures_kit as K
from human_lib import V, ss, mix, bump, rgb, unit, TAU, sheet, tube, curve, spline, project, fbm, noise
from figures_kit import CL, SK, HA, ST, cloth
NAMES = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FU = 'fur_fig'


# ---------------------------------------------------------------- 1. the rough ronin
def bandit_a(arm):
    F = H.Face(jaw=1.10, chin=1.12, cheek=1.12, nose=1.10, brow=1.35, open=.80, slant=6, eye=1.0, gaunt=.8, age=.7); B = H.Body(chest=1.06, shoulder=1.04, arm=1.08, neck=1.06); K.use(F, B, arm); hp = H.hair_paint('17130f', '4a3e33')
    HL = curve([(0, 1.7330), (.6, 1.7200), (1.02, 1.6950), (1.18, 1.6550), (1.42, 1.6420), (1.80, 1.6700), (2.05, 1.6250), (2.5, 1.5900), (3.1416, 1.5800)]); line = lambda a: HL(np.clip(np.abs(a), 0, math.pi))[..., 0]
    sk = H.skin_paint(F, tone='b87f5a', shadow='6f3e2c', stubble=1., brow_w=1.6, blush=.45, scar=False, hair_line=line, hair='17130f'); P = K.head(sk, 2750)
    P += [H.hair_cap(F, line, HA, hp, th=.010, cols=28, rows=7)] + K.shag(line, hp, [(1.774, 7, .115, .024, .030, 9), (1.762, 12, .115, .023, .026, 9), (1.738, 13, .140, .021, .024, 2.5), (1.700, 11, .145, .019, .020, 1.95), (1.650, 8, .125, .017, .016, 1.45)], 5)
    # headband, dirty hemp, knotted behind
    hb = cloth('8f8570', '5a5140', dirt=0, extra=lambda P, N, st, c: mix(c, rgb('5b2a22')[None], .55 * ss(.35, .7, noise(P, 26, 4)))); a = np.arange(28) / 28 * TAU; zf = lambda d: (lambda q: 1.7080 + d - .020 * (1 - np.cos(q)) * .5); g = K.head_ring([(zf(-.0145), .006), (zf(-.012), .0165), (zf(0), .0185), (zf(.012), .0170), (zf(.0145), .006)], 28); P.append(sheet(g, CL, hb, closed=True, w=K.wh, isl='hband')); P.append(K.ball(V(.004, .128, 1.686), .016, CL, hb, 8, 5, (1.1, .8, .9), isl='hknot'))
    for s in (-1, 1): P += K.tail(hb, [(.004 + s * .006, .134, 1.684), (.004 + s * .022, .158, 1.655), (.004 + s * .030, .166, 1.60), (.004 + s * .036, .176, 1.53 + .02 * s)], .013, 7, 4, 3 + s, f'hb{s}', .003, .03, lambda X: H.one(X, 'head'))
    grey = cloth('54534f', '2c2c2d', weave=.10, blotch=.13, extra=lambda P, N, st, c: K.stripes('77736a', 40, .88, .35)(P, N, st, c), edge=K.hem_edge); eri = cloth('29282b', '17171a'); und = cloth('6d6455', '463f34')
    P += K.bodice(grey, eri, und, cull=lambda X: ((X[:, 1] > .03) & (X[:, 0] < .13) & (X[:, 2] < 1.44)) | ((X[:, 0] > .112) & (X[:, 2] < 1.42))); P += K.sleeves(grey, 'short', n=15); P += K.forearm_wraps('8f8064', '55482f', n=12)
    for s in 'LR': P.append(H.arm_tube([(.19, .046), (.24, .0445), (.275, .045), (.31, .0465), (.34, .048)], 10, SK, H.hand_paint('b07852'), s, isl='elbow', dens=.5))
    pat = lambda P, N, st, c: K.patches('6e6250', 3, .66)(P, N, st, K.patches('3b2a20', 1, .70)(P, N, st, c)); br = cloth('57422f', '2c2018', weave=.10, blotch=.15, edge=K.hem_edge, extra=pat, dirt=.5, dirt_z=.8); brt = cloth('57422f', '2c2018', weave=.10, blotch=.15, extra=pat, edge=lambda P, st: ss(.010, .001, st[:, 0].max() - st[:, 0]))
    P += K.coat_top(brt, tear=.05, rows=28, cols=8); P += K.coat_skirt(br, hem=.56, torn=.085, n=47, m=11, seed=14, notches=((9, .15), (24, .08), (36, .16)))
    ob = cloth('35312e', '1c1a1a', weave=.1); P += K.obi(ob) + K.sash((1, 1, 1), mat='straw', rope=True, tint=V(.62, .50, .36), off=.045, z=1.012)
    P += K.trousers(cloth('45444a', '222228', weave=.08, dirt=.6, dirt_z=.7, extra=K.patches('5a5148', 7, .68)), K.BALLOON, M=26); P += K.shins('8a7c63', '52462f', None, n=11); P += K.feet('3a332d', tris=380) + K.hands('b07852', 520, wrist=0) + K.saya('241912', '5b4a34')
    return P, K.katana('3a2a1c', '9d8d6c', worn=.18), {}


# ---------------------------------------------------------------- 2. the lean one: hood, masked face, straw cape
def bandit_b(arm):
    F = H.Face(jaw=.94, chin=.95, cheek=1.05, nose=.95, brow=1.15, open=.86, slant=12, eye=1.04, gaunt=.6); B = H.Body(chest=.95, shoulder=.97, arm=.92, waist=.92, neck=.95); K.use(F, B, arm); hp = H.hair_paint('121117', '3b3f4c')
    line = lambda a: np.interp(np.abs(a), [0, .7, 1.3, 1.6, 2.2, 3.15], [1.728, 1.716, 1.665, 1.655, 1.605, 1.590]); sk = H.skin_paint(F, tone='bd8a68', shadow='6d4334', stubble=.0, brow_w=1.3, blush=.3, scar=True, hair_line=line, hair='121117'); P = K.head(sk, 1950)
    P.append(H.hair_cap(F, line, HA, hp, th=.009, cols=28, rows=7)); r = np.random.default_rng(21); TIE = V(0, .080, 1.785)
    for a in np.linspace(-math.pi, math.pi, 23)[:-1]: P.append(K.swept(line, a + r.uniform(-.06, .06), .009 + r.uniform(0, .005), .0170, TIE, hp, n=6))
    P += K.shag(line, hp, [(1.690, 13, .085, .015, .016, 1.75), (1.655, 9, .080, .014, .012, 1.40)], 4)
    for i in range(17):
        a = i * 2.39996; q = math.sqrt((i + .5) / 17); ax = unit(V(0, .80, .60)); d0 = V(1, 0, 0) * math.cos(a) + unit(np.cross(ax, V(1, 0, 0))) * math.sin(a); L = r.uniform(.10, .17) * (1.1 - .35 * q); b = TIE + d0 * .010 * q; P.append(K.spike([b - ax * .01, b + (ax + d0 * q * .7) * L * .4, b + (ax * .8 + d0 * q * .9 + V(0, 0, -.25)) * L * .8, b + (ax * .75 + d0 * q + V(0, 0, -.65)) * L * 1.1], .015, hp, 6, .008, nrm=unit(d0 + V(0, 0, .3))))
    P.append(tube([(*(TIE - V(0, .8, .6) * .010), .019), (*(TIE + V(0, .8, .6) * .012), .017)], 9, CL, cloth('7c2a22'), up=(1, 0, 0), w=K.wh, isl='tie'))
    a = np.arange(30) / 30 * TAU; fr = .5 + .5 * np.cos(a); m = lambda z0, dip=0.: (lambda q: z0 + dip * (.5 + .5 * np.cos(q)))
    g = K.head_ring([(m(1.6200, .012), .002), (m(1.6190, .013), .0075), (m(1.607, .010), .0085), (m(1.592, .006), .0085), (m(1.575, .002), .0090), (m(1.556, -.003), .0100), (m(1.538, -.006), .012), (m(1.518, -.010), .016)], 30, 3, .01); f = .0030 * np.sin(np.linspace(0, 9, 8)[:, None] + 2.2 * np.sin(a) + np.cos(a * 2)) * np.linspace(.2, 1.4, 8)[:, None]; msk = cloth('2b2631', '14121a', weave=.08); P.append(sheet(g, CL, msk, closed=True, disp=f, w=lambda X: (lambda k: H.one(X, 'head') * k[:, None] + H.one(X, 'neck') * (1 - k)[:, None])(ss(1.535, 1.57, X[:, 2])), isl='mask'))
    bd = cloth('7c2a22', '47130f'); g = K.head_ring([(m(1.700, .010), .006), (m(1.7015, .010), .020), (m(1.7105, .010), .0215), (m(1.7195, .010), .020), (m(1.721, .010), .006)], 28); P.append(sheet(g, CL, bd, closed=True, w=K.wh, isl='bd')); P.append(K.ball(V(.0, .137, 1.706), .014, CL, bd, 8, 5, (1.2, .8, .9), isl='bk'))
    for s in (-1, 1): P += K.tail(bd, [(s * .006, .142, 1.704), (s * .024, .168, 1.675), (s * .034, .180, 1.61), (s * .046, .194, 1.50 + .03 * s)], .014, 8, 4, 6 + s, f'bt{s}', .003, .03, lambda X: H.one(X, 'head'))
    r = np.random.default_rng(2)
    for x, dx, l in ((-.030, -.012, .062), (-.012, -.016, .078), (.008, .010, .070), (.026, .016, .056), (.040, .020, .070)): p0 = project(F.skull, V(x, -.07, 1.716), .004); P.append(K.spike([p0 + V(0, .012, .004), p0 + V(dx * .3, -.014, -.006), p0 + V(dx * .9, -.021, -l * .5), p0 + V(dx * 1.6, -.018, -l)], .0055, hp, 6))
    P += K.roll(msk, h=1.508, r=(.022, .026), rad=(.080, .088), n=26, m=8)
    ind = cloth('30343e', '181a21', weave=.09, extra=K.stripes('49536a', 34, .90, .4), edge=K.hem_edge); P += K.bodice(ind, cloth('17171d', '0d0d12'), None, off=.007) + K.sleeves(ind, 'tight', n=12, end=.49, th=0) + K.forearm_wraps('5c5546', '332e24', s0=.40, N_=13, n=11, grow=.004)
    P += K.obi(cloth('5a2620', '30110e', weave=.1), off=.022) + K.sash(cloth('8a7b5e', '51462f'), off=.030, knot=(.060, -.15), ends=((.02, .13), (-.01, .17)))
    P += K.coat_skirt(ind, a0=26, a1=334, hem=.70, rise=.02, torn=.05, n=41, m=8, seed=4, wide=.75, k=11, notches=((8, .05), (30, .07)), isl='skirtb'); P += K.trousers(cloth('24262f', '101116', weave=.07, dirt=.5), K.LEAN, M=20); P += K.shins('4b463c', '28241c', '7c2a22', n=10, N_=14) + K.feet('1d1d24', tris=340) + K.hands('b3805e', 480, wrist=0) + K.saya('15151b', '7c2a22'); P += mino()
    return P, K.katana('1b1c26', 'a79b80'), {}


def mino():
    """rain cape of rice straw: three tiers of thick fringe over the shoulders"""
    out = []; r = np.random.default_rng(8); B = K.BODY; w = H.w_arm; n = 30; G_ = V(.66, .72, .86)
    for t, (re, zf, zb, L, off, m) in enumerate(((.150, 1.265, 1.215, .165, .026, 6), (.075, 1.350, 1.310, .160, .040, 5), (.000, 1.425, 1.400, .140, .054, 4))):
        sh, g = K.mantle((1, 1, 1), reach=re, zf=zf, zb=zb, off=off, n=n, m=m, amp=.5, mat='straw', a0=16, a1=344, w=w, isl='mino', yf=.145, yb=.160); sh.ST = sh.ST[..., ::-1]; tn = .40 + .10 * t; sh.tint = (G_ * tn)[None] * r.uniform(.8, 1.15, (len(sh.P), 1)); out.append(sh); N = unit(H.grad(B, g.reshape(-1, 3).astype(np.float32))).reshape(g.shape)
        for rw, cnt, Lk in ((-1, 38, 1.), (-2, 30, .95), (-3, 20, .8)):                       # fringe
            for q in np.linspace(.1, n - 1.1, cnt):
                q = np.clip(q + r.uniform(-.45, .45), 0, n - 1.01); i = int(q); k = q - i; p = g[rw, i] * (1 - k) + g[rw, i + 1] * k; nn = unit(N[rw, i]); d = unit(g[-1, i] - g[max(-3, -m), i] + V(0, 0, -.01)); l = L * Lk * r.uniform(.7, 1.15); tq = unit(np.cross(nn, d)); wd = r.uniform(.012, .022); j = tq * r.uniform(-.28, .28); mid = p + nn * .010 + (d + j) * l * .5; end = p + nn * r.uniform(.002, .014) + (unit(d + V(0, 0, -.30)) + j * 1.4) * l; X = np.array([p - tq * wd * .7, p + nn * .007, p + tq * wd * .7, mid - tq * wd, mid + nn * .007, mid + tq * wd, end]); T = np.array([[0, 3, 1], [3, 4, 1], [1, 4, 2], [4, 5, 2], [3, 6, 4], [4, 6, 5]])
                ST = np.array([[0, 0], [0, .5], [0, 1], [.5, 0], [.5, .5], [.5, 1], [1, .5]]) * V(l, wd * 2) + r.random(2); f = np.cross(X[T[0, 1]] - X[T[0, 0]], X[T[0, 2]] - X[T[0, 0]]); T = T if f @ nn > 0 else T[:, ::-1]; ti = r.uniform(.45, .98) * (.85 + .1 * t); pt = H.Part(X, T, ST[T], 'straw', W=None, tint=(G_ * ti)[None] * np.array([.5, .5, .5, .9, 1, .9, 1.2])[:, None]); pt.W = w(X * .6 + p * .4); pt.occ = False; out.append(pt)
    q = spline([(-.085, -.080, 1.470), (-.045, -.120, 1.432), (0, -.138, 1.418), (.045, -.120, 1.432), (.085, -.080, 1.470)], 9); q = project(B, q, .050); out.append(tube(np.c_[q, np.full(9, .0075)], 5, 'straw', w=H.w_torso, tint=G_ * .55)); return out


# ---------------------------------------------------------------- 3. the chief
RED = '8f1f17'
def oni(F, sk_red):
    """lacquered half mask: brow, eyes, nose and snarling upper lip; the jaw stays bare"""
    f32 = np.float32; sm_ = H.smin; big = H.smax
    def feat(P):
        P = np.array(P, f32); P[:, 0] = np.abs(P[:, 0]); d = F(P) - .0065; x = P[:, 0]
        d = sm_(d, H.ell(P, (0, -.055, 1.655), (.070, .048, .060)), .02)
        d = sm_(d, H.chain(P, [(.007, -.108, 1.668, .0110), (.024, -.108, 1.688, .0125), (.046, -.090, 1.706, .0110), (.066, -.058, 1.722, .0065)]), .010)          # flaming brows
        d = sm_(d, H.chain(P, [(.004, -.110, 1.684, .0060), (.010, -.107, 1.706, .0055), (.013, -.098, 1.724, .0040)]), .007)                                     # frown
        d = sm_(d, H.chain(P, [(0, -.104, 1.662, .0095), (0, -.120, 1.636, .0110), (0, -.130, 1.618, .0130)]), .012); d = sm_(d, H.ell(P, (.0165, -.114, 1.615), (.0110, .0135, .0095)), .008)      # nose
        d = sm_(d, H.ell(P, (.047, -.080, 1.622), (.0215, .0200, .0165), H.rotm(0, 25, 0)), .012)                                                               # cheeks
        d = sm_(d, H.chain(P, [(.0, -.110, 1.5965, .0060), (.016, -.107, 1.5985, .0062), (.034, -.092, 1.5930, .0060), (.052, -.068, 1.5960, .0050)]), .008)             # lip
        d = big(d, -H.ell(P, (.0072, -.124, 1.606), (.0038, .010, .0045)), .003)
        d = d + .0022 * bump(np.abs(P[:, 2] - 1.6440 + (x - .02) * .15), 0, .0022) * (x > .012) * (x < .046) * (P[:, 1] < -.07)
        e = H.ell(P, (.0325, -.092, 1.6515), (.0185, .040, .0088), H.rotm(0, -12, 0)); d = big(d, -e, .004); return d
    def f(P): d = feat(P); d = big(d, -(F(np.array(P, f32)) - .0028), .002); d = big(d, P[:, 1] + .018 + .25 * np.maximum(1.65 - P[:, 2], 0), .003); d = big(d, 1.5915 - P[:, 2], .003); return big(d, P[:, 2] - 1.738 + 2.2 * np.maximum(np.abs(P[:, 0]) - .03, 0) ** 1.5, .003)
    P, T = H.surface_nets(f, H.axis(-.10, .10, .0021), H.axis(-.150, .0, .0023), H.axis(1.575, 1.750, .0021)); P, T = H.decimate(P, T, 1350)
    def paint(P, N, st):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; c = rgb(RED)[None] * (.88 + .22 * fbm(P, 28, 3) + .28 * np.clip(N[:, 2], -.8, 1))[:, None]; s = P.copy(); s[:, 0] = x; cav = np.clip((feat(s + N * .006) - .0056) * 260, -1, 1); c = mix(c, rgb('240807')[None], np.clip(-cav, 0, 1) * .8); c = mix(c, rgb('c4482f')[None], np.clip(cav, 0, 1) * .25)
        c = mix(c, rgb('b28636')[None], .9 * ss(.0045, .0030, H.chain(s.astype(f32), [(.024, -.1195, 1.6915, .001), (.046, -.100, 1.7105, .002), (.066, -.062, 1.7255, .001)]))); ins = F(P.astype(f32)) < .0045; c = mix(c, rgb('120505')[None], ins * .9); c = mix(c, rgb('16080a')[None], .9 * ss(.004, .0, H.ell(s.astype(f32), (.0325, -.092, 1.6515), (.0185, .040, .0088), H.rotm(0, -12, 0)))); return np.clip(mix(c, rgb('b89a86')[None], .5 * ss(.62, .8, noise(P, 260, 6)) * np.clip(cav, 0, 1)), 0, 1)
    m = H.field_part(f, P, T, SK, paint, lambda P, T: np.stack([np.arctan2(P[T][:, :, 0], -P[T][:, :, 1] + .02) * .11 + np.where((F(P[T].mean(1).astype(f32)) < .0045)[:, None], .5, 0), P[T][:, :, 2]], -1), isl='oni', dens=1.7); m.W = K.wh(m.P); out = [m]
    bone = lambda P, N, st: np.clip(mix(rgb('2a1c15')[None], rgb('a08a66')[None], ss(0, .75, st[:, 1] / st[:, 1].max()) * .9) * (1 + .16 * np.sin(st[:, 1] * 420) * ss(.9, .3, st[:, 1] / st[:, 1].max()) + .1 * fbm(P, 60, 2))[:, None], 0, 1)
    h = spline([(.040, -.075, 1.722, .0185), (.060, -.092, 1.750, .0165), (.082, -.096, 1.788, .0135), (.092, -.082, 1.835, .0090), (.086, -.060, 1.880, .0040), (.080, -.050, 1.895, .0006)], 9); hn = tube(h, 7, SK, bone, up=(0, 1, 0), w=K.wh, isl='horn', dens=1.); out += [hn, hn.mirror()]; iv = rgb('d8c9a4')
    for x, y, L, r_ in ((.0065, -.112, .009, .0042), (.0165, -.110, .010, .0044), (.0275, -.102, .024, .0052), (.038, -.090, .009, .0040)): t = tube([(x, y, 1.597, r_), (x + .001, y - .001, 1.597 - L * .5, r_ * .85), (x + .002, y + .001, 1.597 - L, .0004)], 6, SK, iv, up=(0, 1, 0), w=K.wh, isl='fang'); out += [t, t.mirror()]
    a = np.linspace(math.radians(72), math.radians(288), 14); cord = np.array([project(F.skull, V(.09 * math.sin(q), .01 - .10 * math.cos(q), 1.690), .010) for q in a]); out.append(tube(np.c_[cord, np.full(14, .005)], 5, CL, cloth('6b1f1a'), w=K.wh, isl='mcord')); return out


def bandit_chief(arm):
    F = H.Face(jaw=1.20, chin=1.25, cheek=1.12, nose=1.12, brow=1.3, open=.95, slant=8, eye=1.0, fat=.002, neck=1.15); B = H.Body(chest=1.20, shoulder=1.10, arm=1.26, neck=1.22, belly=.022, waist=1.08); K.use(F, B, arm); r = np.random.default_rng(3)
    line = lambda a: np.interp(np.abs(a), [0, .7, 1.2, 1.6, 2.2, 3.15], [1.738, 1.730, 1.690, 1.650, 1.60, 1.575]); sk = H.skin_paint(F, tone='a9704e', shadow='5a3022', stubble=.9, brow_w=1.5, blush=.4, scar=False); P = K.head(sk, 1150, iris='b0641c'); mane = H.hair_paint('5a130b', 'c4502a'); P.append(H.hair_cap(F, line, HA, mane, th=.014, cols=18, rows=5)); P += oni(F, None)
    # the mane: from the crown down the back, bristling
    def wm(X): k = ss(1.60, 1.46, X[:, 2])[:, None] * ss(.05, .11, X[:, 1])[:, None]; return H.one(X, 'head') * (1 - k) + H.ladder(X, -X[:, 2], ['chest', 'scarf1', 'scarf2'], [-1.42, -1.27], [.05, .06]) * k
    for z, n, L, w, up, dn, lim in ((1.768, 9, .20, .023, 1.0, .25, 9), (1.752, 13, .24, .024, .85, .5, 9), (1.728, 15, .27, .024, .65, .75, 2.65), (1.700, 14, .31, .023, .5, 1., 2.25), (1.665, 13, .34, .023, .4, 1.2, 1.95), (1.630, 11, .36, .022, .35, 1.4, 1.65), (1.595, 9, .34, .021, .35, 1.5, 1.35)):
        for i in range(n):
            a = (i + .5 + r.uniform(-.35, .35)) / n * TAU - math.pi
            if math.pi - abs(a) > lim: continue
            p = K.on_skull(a, max(z + r.uniform(-.008, .008), float(line(a)) + .003), .004); o = unit(p - K.C0); fl = V(math.sin(a), -math.cos(a), 0); k = L * r.uniform(.75, 1.2); s = V(math.cos(a), math.sin(a), 0) * r.uniform(-.3, .3); back = V(0, .55, 0); d1 = unit(o + V(0, 0, up * .5) + back * .5 + s); d2 = unit(fl * .45 + back + V(0, 0, -dn) + s); Q = [p - o * .008, p + d1 * k * .24, p + d1 * k * .36 + d2 * k * .26, p + d1 * k * .38 + d2 * k * .54, p + d1 * k * .36 + d2 * k * .82 + (s + V(0, .1, r.uniform(-.1, .35))) * k * .22]; P.append(K.spike(Q, w * r.uniform(.8, 1.25), mane, 5, w * .42, wm, root=.5, p=1.8))
    for i in range(36):                                                       # beard under the mask
        a = -1.35 + 2.7 * (i % 23 + r.uniform(0, .9)) / 23; q = project(F, V(.05 * math.sin(a), -.03 - .045 * math.cos(a), (1.572 if i > 22 else 1.552) + .022 * abs(math.sin(a)) + r.uniform(-.003, .004)), .0); l = r.uniform(.060, .105) * (1.15 - .45 * abs(a)); P.append(K.spike([q + V(0, .006, .004), q + V(math.sin(a) * .010, -.014, -.014), q + V(math.sin(a) * .016, -.018, -l * .6), q + V(math.sin(a) * .012 + r.uniform(-.008, .008), -.010, -l)], .0110, mane, 4, .006, nrm=V(math.sin(a), -math.cos(a), .1)))
    bk = cloth('1f1d22', '0f0e12', weave=.09); P += K.bodice(bk, cloth('5c1914', '2f0b09'), None, off=.007, rows=16, cols=6, cull=lambda X: X[:, 2] < 1.36) + K.sleeves(bk, 'long', n=9, end=.44, th=0)
    # cuirass: five lames laced in red, chest and back plates
    n = 22; a = np.arange(n) / n * TAU
    for i in range(5): z0 = 1.052 + i * .056; zz = np.array([z0 + .064, z0 + .056, z0 + .032, z0 + .008, z0]); of = np.array([.030, .036, .0395, .0415, .040]) + .0010 * (4 - i); g = K.ring(zz, of, n); P.append(sheet(g, CL, K.lacquer('232126', cells=26, seed=i), closed=True, w=H.w_torso, isl=f'lame{i % 2}', crease=40, dens=.9))
    for s, sp in ((1, 56), (-1, 62)):
        b = np.radians(np.linspace(-sp, sp, 11)); g = [];
        for z, o in ((1.322, .036), (1.335, .041), (1.375, .043), (1.415, .040), (1.438, .034)): k = 1 - .28 * ss(1.36, 1.44, z); g.append(np.stack([.17 * np.sin(b * k), .01 - s * .12 * np.cos(b * k), np.full(11, z) + .012 * (1 - np.cos(b * 1.4)) * (z > 1.40)], 1))
        g = np.array(g); g = project(lambda Q: B(Q, arms=False), g, np.array([.036, .041, .043, .040, .034])[:, None], 6)
        def crest(P, N, st, base=K.lacquer('232126', cells=1, seed=8, lace='232126')): c = base(P, N, st); d = np.hypot(P[:, 0], P[:, 2] - 1.378); return mix(c, rgb('b28636')[None], (ss(.032, .030, d) * ss(.024, .026, d) + ss(.015, .013, d)) * .9) if s > 0 else c
        P.append(sheet(g, CL, crest, th=.005, hem=1, w=H.w_torso, out=V(0, .01, 1.36), isl=f'plate{s}', crease=40))
    for x in (.105,): q = project(B, spline([(x, -.095, 1.415), (x + .004, -.05, 1.475), (x + .004, .02, 1.500), (x, .085, 1.430)], 9), .040); t = tube(np.c_[q, np.full(9, .023), np.full(9, .006)], 6, CL, cloth('5c1914', '2f0b09'), up=np.array([unit(H.grad(B, np.float32([k]))[0]) for k in q]), w=H.w_arm, isl='strap'); P += [t, t.mirror()]
    P += K.obi(cloth('5c1914', '2f0b09', weave=.12), z0=.955, z1=1.060, off=.040, n=20, rows=5) + K.sash(cloth('b08e4c', '6b5122', weave=.1), z=1.006, off=.049, n=28)
    # kusazuri: hanging skirts of plates on the coat bones
    for i, ac in enumerate(np.radians([22, 68, 114, 180 - 22, 180 + 22, 246, 292, 338])):
        hw = math.radians(20.5)
        for j in range(4):
            z1 = .955 - j * .072; b = ac + np.linspace(-hw, hw, 5) * (1 + .02 * j); g = []
            for t, d in ((0, -.004), (.12, .002), (.55, .006), (.92, .009), (1, .010)): z = z1 - .082 * t; q = np.clip((1.0 - z) / .5, 0, 1); g.append(np.stack([(.198 + .100 * q + d) * np.sin(b), .006 - (.155 + .108 * q + d) * np.cos(b), np.full(5, z)], 1))
            g = K.clear_saya(np.array(g), .030); s = sheet(g, CL, K.lacquer('232126' if j < 3 else '5c1914', cells=5, seed=i * 4 + j), w=lambda X: H.w_coat(X, .72), out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), isl=f'kz{j}', crease=40, dens=.8); s.occ = j == 0; P.append(s)
    P += K.pauldron('232126', K=4); g_ = curve([(.31, .0500), (.36, .0500), (.42, .0445), (.48, .0375), (.54, .0325)])
    for i in range(4): s0 = .345 + i * .048; P += [H.arm_tube([(s0 + .056 * t, g_(s0 + .056 * t)[0] * 1.22 + d) for t, d in ((0, .002), (.5, .0062), (.92, .0072), (1, .004))], 7, CL, K.lacquer('26242a', cells=1, lace='26242a', seed=i), s, isl='kote', crease=35, dens=.8) for s in 'LR']
    P += K.hands('1f1c20', 440, grow=.004, nail='1f1c20', wrist=0); P += K.trousers(cloth('26242c', '121116', weave=.07, dirt=.5, extra=K.stripes('4c1a17', 9, .93, .5)), K.BALLOON, M=16, grow=.012); P += K.shins('57503f', '2f2a1f', '5c1914', n=8, N_=10, pitch=.045)
    for i, b0 in enumerate((-.62, 0, .62)):                                       # splinted greaves
        for s in (1, -1): q = np.array([np.r_[(lambda c, e: c + V(math.sin(b0) * (e[0] + .012) * 1., e[2] - (e[1] + .012) * math.cos(b0), 0))(KNEE(z), K.CALF(z)), .0135 - .003 * (z < .2), .005] for z in np.linspace(.375, .125, 7)]); t = tube(q, 6, CL, K.lacquer('26242a', cells=1, lace='26242a', seed=i), up=V(math.sin(b0), -math.cos(b0), 0), w=lambda X: H.w_leg(X, knee=.05), caps=(True, True), isl=f'greave{i}', crease=40); P.append(t if s > 0 else t.mirror())
    P += K.feet('1d1b20', tris=300) + K.saya('3a0f0c', 'b08e4c', 'metal_gold', .8)
    # fur collar: grey wolf
    fp = lambda P, N, st: np.clip(mix(rgb('241e1b')[None], rgb('75675a')[None], np.clip(st[:, 1] / .16 - .1 + .25 * noise(np.stack([st[:, 0] * 500, st[:, 1] * 9, st[:, 0] * 0], 1), 1, 3), 0, 1) ** 1.2), 0, 1); wf = lambda X: H.w_arm(X, shoulder=(-.02, .20)); m = 30; b = np.arange(m) / m * TAU
    core = K.drape(lambda P, N, st: rgb('4a433e')[None] * (1 + .3 * fbm(P, 60, 2))[:, None], rim_z=1.435, front=.060, rx=.190, ry=.130, off=.045, n=26, m=7, amp=.3, isl='furcore', w=wf)[0]; core.mat = FU; P.append(core)
    for zr, L, w, off, cnt in ((1.0, .080, .019, .044, 34), (.78, .080, .019, .052, 30), (.55, .076, .018, .058, 27), (.32, .070, .017, .060, 22), (.14, .060, .014, .056, 18)):
        q = (np.arange(cnt) + r.uniform(-.3, .3, cnt)) / cnt * TAU; fr_ = .5 + .5 * np.cos(q); top = np.stack([.078 * np.sin(q), .014 - .090 * np.cos(q), 1.500 - .025 * fr_ ** 2], 1); rim = np.stack([(.190 - .03 * fr_ ** 2) * np.sin(q), .012 - .140 * np.cos(q), 1.440 - .060 * fr_ ** 2.2], 1); p = project(B, top + (rim - top) * zr + V(0, 0, .02), off, 6); nn = unit(H.grad(B, p.astype(np.float32))); P += K.fur_locks(p, nn, unit(rim - top) + V(0, 0, -.35), L, w, fp, wf, seed=cnt, isl='fur', n=4, jit=.30)
    return P, K.katana('4a120e', 'c9bd9f', 'metal_gold', .85, k_=1.12), dict(scale=1.12)
KNEE = lambda z: K.KN + (K.AN - K.KN) * (K.KN[2] - z) / (K.KN[2] - K.AN[2])


# ---------------------------------------------------------------- 4. the villager in the padded coat
def villager_m(arm):
    F = K.Kind(.7, jaw=1.06, chin=1.0, cheek=1.14, nose=1.08, brow=.95, open=.86, slant=2, eye=.98, fat=.003, age=1.0, lips=.95); B = H.Body(chest=.98, shoulder=.98, arm=1., belly=.018); K.use(F, B, arm); hp = H.hair_paint('2b2928', '6d6a68')
    line = lambda a: np.interp(np.abs(a), [0, .6, 1.02, 1.2, 1.42, 1.8, 2.05, 2.5, 3.15], [1.735, 1.722, 1.695, 1.655, 1.645, 1.670, 1.625, 1.595, 1.588]); sk = H.skin_paint(F, tone='b9825d', shadow='7a4a37', stubble=.75, brow_w=0, brow='b9825d', blush=.75, scar=False, hair_line=line, hair='2b2928'); sk = K.kind_brows(sk, F, '3a3634', ((.010, 1.6690), (.030, 1.6750), (.054, 1.6640)), .0038, F.smile); P = K.head(sk); P.append(H.hair_cap(F, line, HA, hp, th=.007, cols=28, rows=7)); r = np.random.default_rng(6)
    TIE = V(0, .070, 1.762)
    for a in np.linspace(-math.pi, math.pi, 23)[:-1]: P.append(K.swept(line, a + r.uniform(-.05, .05), .007 + r.uniform(0, .003), .0165, TIE, hp, n=6))
    P.append(K.spike([TIE + V(0, -.004, .0), TIE + V(0, .012, .012), TIE + V(0, .036, .008), TIE + V(0, .052, -.012)], .013, hp, 6))
    for s in (1, -1):                                                         # moustache and a small goatee
        for x, L in ((.004, .020), (.010, .024), (.016, .022)): q = H._drop(F, np.array([[s * x, -.10, 1.5915]]), V(0, -1, 0), .0005)[0]; P.append(K.spike([q, q + V(s * .004, -.004, -.005), q + V(s * .010, -.002, -L * .5), q + V(s * .014, .005, -L)], .0040, hp, 5, .0025, nrm=V(0, -1, 0)))
    for i in range(7): x = (i - 3) * .0045; q = V(x, -.088, 1.553); P.append(K.spike([q + V(0, .006, .004), q + V(x * .2, -.006, -.012), q + V(x * .1, -.007, -.028), q + V(0, -.003, -.046 + abs(x) * 1.2)], .0055, hp, 5, .003, nrm=V(0, -1, 0)))
    def quilt(P, N, st, c): g = np.minimum(np.abs((st[:, 0] / .062) % 1 - .5), 1) ; h = np.abs((st[:, 1] / .062) % 1 - .5); s = np.maximum(bump(g, 0, .035) * (np.sin(st[:, 1] * TAU * 70) > -.2), bump(h, 0, .035) * (np.sin(st[:, 0] * TAU * 70) > -.2)); return mix(c, rgb('8a909c')[None], .38 * s)
    ind = cloth('2e3646', '181d28', weave=.08, blotch=.11, extra=quilt, edge=K.hem_edge); blk = cloth('1b1d27', '0e0f16'); und = cloth('b0a48c', '7b705a')
    P += K.bodice(ind, blk, None, off=.026, fold=.007) + K.sleeves(ind, 'long', grow=.013, th=.010, n=14, end=.485); P += K.hands('b07a56', 620, wrist=.44)
    P += K.coat_skirt(ind, a0=7, a1=353, hem=.665, rise=0., torn=0, n=46, m=9, grow=.026, wide=.62, saya=False, k=10, th=.012, z0=1.04, fold=.8, isl='hanten', follow=.90)
    P += K.obi(cloth('6b5236', '3a2a19', weave=.12), z0=.985, z1=1.045, off=.040, rows=7, turns=2) + K.sash((1, 1, 1), z=1.012, off=.047, mat='straw', rope=True, tint=V(.70, .56, .40), knot=(.03, -.16), ends=((-.02, .13), (.02, .16)))
    P += K.trousers(cloth('4a4c55', '26272f', weave=.08, dirt=.5, extra=K.patches('5d5a55', 5, .60)), K.STRAIGHT, M=22, saya=False) + K.feet('5a4c3c', tris=360, tint=V(.66, .55, .40))
    sc = cloth('7f5a40', '4c3426', weave=.07, extra=K.stripes('c49a5c', 17, .80, .55, 1)); P += K.roll(sc, h=1.520, r=(.026, .032)) + K.drape(sc, rim_z=1.455, front=.080, rx=.140, ry=.105, off=.040, n=30, m=10, amp=.8) + K.tail(sc, [(.055, -.120, 1.440), (.062, -.158, 1.40), (.066, -.166, 1.32), (.068, -.166, 1.225)], .034, 9, 5, 4, 'tailv', w=lambda X: H.w_torso(X))
    return P, None, dict(hat=K.kasa())


# ---------------------------------------------------------------- 5. the woman with the shawl
def flowers(base_, col, seed=0, size=.085, amt=.85):
    """scattered five-petal plum blossoms"""
    c1 = [rgb(c) for c in col]
    def f(P, N, st, c):
        q = st / size; i = np.floor(q)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                j = i + V(dx, dy); h = lambda k: .5 + .5 * noise(np.stack([j[:, 0] * 3.7 + k, j[:, 1] * 5.3, j[:, 0] * 0 + seed], 1), 1.13, seed + k); on = h(1) > .50; o = q - j - .5 - (np.stack([h(2), h(3)], 1) - .5) * .7; r = np.hypot(*o.T); a = np.arctan2(o[:, 1], o[:, 0]) + h(4) * 9; R = (.20 + .14 * h(5)) * (.72 + .28 * np.abs(np.cos(a * 2.5))); m = ss(R, R * .86, r) * on * amt; cc = np.where((h(6) > .5)[:, None], c1[0], c1[1]); c = mix(c, cc * (1 - .25 * ss(.0, .12, r))[:, None], m); c = mix(c, rgb('d9b45c')[None], ss(.055, .035, r) * on * amt)
        return c
    return f
def villager_f(arm):
    F = K.Kind(.8, jaw=.90, chin=.90, cheek=1.04, nose=.76, nose_len=-.0025, brow=.45, open=1.05, slant=6, eye=1.16, lips=1.10, fat=.0035, neck=.84); B = H.Body(chest=.90, shoulder=.90, arm=.86, waist=.94, neck=.84, bust=.55); K.use(F, B, arm); hp = H.hair_paint('16131a', '4b4552')
    line = lambda a: np.interp(np.abs(a), [0, .35, .62, .82, 1.02, 1.18, 1.32, 1.55, 1.80, 2.1, 2.5, 3.15], [1.722, 1.719, 1.710, 1.706, 1.688, 1.660, 1.648, 1.672, 1.668, 1.630, 1.605, 1.598]); sk = H.skin_paint(F, tone='dcab8b', shadow='bd8570', lip='b23f3c', stubble=0, brow_w=0, brow='dcab8b', blush=.75, scar=False, hair_line=line, hair='16131a'); sk = K.kind_brows(sk, F, '2f2428', ((.011, 1.6705), (.031, 1.6770), (.053, 1.6690)), .0017, F.smile, 'b8433f', .85); P = K.head(sk, 3250); P.append(H.hair_cap(F, line, HA, hp, th=.012, cols=30, rows=8)); r = np.random.default_rng(9); TIE = V(0, .100, 1.735)
    for a in np.linspace(-math.pi, math.pi, 25)[:-1]: P.append(K.swept(line, a + r.uniform(-.03, .03), .016 + .008 * bump(abs(a), 1.25, .5), .0165, TIE, hp, n=8, th=.007, tip=.12))
    for a in np.linspace(-math.pi, math.pi, 17)[:-1]: P.append(K.swept(line, a + .12, .021 + .008 * bump(abs(a), 1.25, .5), .0130, TIE, hp, dz=.006, n=7, th=.007, tip=.45))
    bc = V(0, .112, 1.768); P.append(K.ball(bc, .040, HA, hp, 14, 8, (1.12, .92, .86)))                  # bun, coiled
    for i in range(7): b = i / 7 * TAU; ax = V(math.cos(b), 0, math.sin(b)); q = np.array([bc + unit(ax * math.sin(t * 2.6 + .25) + V(0, .55, .83) * math.cos(t * 2.6 + .25) + np.cross(V(0, .55, .83), ax) * .5 * t) * V(1.12, .92, .86) * .0415 for t in np.linspace(0, 1, 9)]); P.append(H.lock(q, lambda t: .0135 * np.sin(np.clip(t + .06, 0, 1) * math.pi) ** .5 + .001, lambda t: .006 * np.sin(np.clip(t + .06, 0, 1) * math.pi) ** .5 + .0005, 8, HA, hp, unit(q - bc), K.wh))
    P.append(tube([(*(bc + V(-.078, .012, .030)), .0026), (*bc, .0026), (*(bc + V(.080, -.012, -.028)), .0018)], 5, 'metal_gold', w=K.wh, caps=(True, True), tint=.9)); P.append(K.ball(bc + V(-.082, .012, .032), .0095, SK, rgb('b3261d'), 8, 5, isl='bead'))
    a5 = np.arange(5) / 5 * TAU
    for c0, s in ((bc + V(-.052, -.030, .010), 1.), (bc + V(-.060, -.004, -.008), .8)): nn = unit(c0 - bc + V(-.02, -.01, .01)); t1 = unit(np.cross(nn, V(0, 0, 1))); t2 = np.cross(nn, t1); P += [K.ball(c0 + nn * .003 + (t1 * math.cos(q) + t2 * math.sin(q)) * .0095 * s, .0085 * s, CL, rgb('e2a0a8'), 6, 4, (1, .8, 1), isl='petal') for q in a5] + [K.ball(c0 + nn * .008, .0045 * s, CL, rgb('e0bd62'), 6, 4, isl='pist')]
    for s in (1, -1): p0 = K.on_skull(s * .98, 1.700, .010); P.append(K.spike([p0, p0 + V(s * .006, -.008, -.022), p0 + V(s * .001, -.010, -.055), p0 + V(s * .004, -.006, -.088)], .0042, hp, 7))
    kb = cloth('74404a', '482530', weave=.045, blotch=.08, extra=lambda P, N, st, c: flowers(None, ('dcbcb8', 'd8d0c2'), 3)(P, N, st, mix(c, rgb('4a1a30')[None], .7 * ss(.55, .10, P[:, 2]))), edge=lambda P, st: ss(.010, .002, st[:, 1].max() - st[:, 1]) * .6)
    P += K.bodice(kb, cloth('3a1626', '230c17'), None, off=.008) + K.sleeves(kb, 'wide', grow=-.002, n=16, end=.485); P += K.hands('d9a888', 620, wrist=.42)
    P += K.robe(kb, hem=.075, rx=(.158, .192, .168, .158), ry=(.120, .146, .142, .142), k=8, fold=.75); P += K.robe(cloth('e3dccd', 'b3a996', blotch=.06), hem=.055, top=.30, m=5, n=30, rx=(.150,) * 2 + (.160, .149), ry=(.130,) * 2 + (.134, .133), z_keys=(1.02, .8, .45, .06), k=6, fold=.6, isl='juban', th=0)
    ob = cloth('ab8d56', '6e5530', weave=.10, blotch=.08, extra=lambda P, N, st, c: mix(mix(c, rgb('6e2a35')[None], .8 * ss(.55, .75, np.sin(st[:, 0] * TAU * 16) * np.sin(st[:, 1] * TAU * 28))), rgb('efe0b4')[None], .4 * ss(.8, .95, np.cos(st[:, 0] * TAU * 16) * np.cos(st[:, 1] * TAU * 28)))); P += K.obi(ob, z0=1.000, z1=1.165, off=.026, rows=9, turns=1, tilt=.003); P += K.sash(cloth('5b2333', '35101c'), z=1.085, off=.034, h=.008, knot=None)
    # flat bow behind
    w = H.w_torso; g = []
    for x, h, d in ((-.110, .062, .006), (-.085, .072, .022), (-.035, .060, .024), (0, .040, .020), (.035, .060, .024), (.085, .072, .022), (.110, .062, .006)): g.append([V(x, .120 + d + q * .004 - .10 * abs(x) ** 1.5, 1.105 + h * k) for k, q in ((-1, 0), (-.5, 2), (0, 3), (.5, 2), (1, 0))])
    P.append(sheet(np.array(g), CL, ob, th=.012, w=w, out=V(0, 0, 1.10), isl='bow')); P.append(tube([(0, .125, 1.045, .018, .012), (0, .152, 1.060, .022, .012), (0, .160, 1.105, .022, .010), (0, .152, 1.150, .022, .012), (0, .125, 1.165, .018, .012)], 8, CL, ob, up=(0, 1, 0), w=w, isl='bowk', caps=(True, True)))
    P += K.feet('e2dccf', tris=360, straps='red', tint=V(.75, .22, .18), sole=V(.55, .42, .30))
    sh = cloth('c9b795', '8c7a58', weave=.12, blotch=.09, extra=lambda P, N, st, c: mix(mix(c, rgb('7a4a35')[None], .75 * ss(.72, .80, np.sin(st[:, 1] * TAU * 9)) * (st[:, 1] > .10)), rgb('efe4cc')[None], .35 * ss(.8, .9, np.sin(st[:, 0] * TAU * 26)))); d, _ = K.mantle(sh, reach=.165, zf=1.235, zb=1.230, off=.026, n=40, m=12, amp=1.); P.append(d); P += K.roll(sh, h=1.505, r=(.028, .030), rad=(.084, .090), n=28, m=9, amp=1.1)
    # fringe
    q = d.P[:40 * 12].reshape(12, 40, 3)[-1]; wf = H.w_arm; rr = np.random.default_rng(1)
    for t in np.linspace(0, 39.99, 70): i = int(t); p = q[i] + (q[(i + 1) % 40] - q[i]) * (t - i); o = unit(V(p[0], p[1], 0)); P.append(K.spike([p + V(0, 0, .010) - o * .001, p - V(0, 0, .010) + o * .002, p - V(0, 0, .024) + o * .003, p + V(rr.uniform(-.005, .005), 0, -.040)], .0042, rgb('b9a680'), 4, .003, wf, root=.9, nrm=o, mat=CL, isl='fr', p=4))
    return P, None, {}


# ---------------------------------------------------------------- 6. the monk
def monk(arm):
    F = K.Kind(.8, jaw=1.02, chin=.98, cheek=1.10, nose=1.0, brow=.80, open=.72, slant=2, eye=1.0, fat=.003, age=.8, ear=1.18); B = H.Body(chest=.97, shoulder=.97, arm=.95, belly=.014); K.use(F, B, arm); r = np.random.default_rng(4)
    line = lambda a: np.interp(np.abs(a), [0, .6, 1.02, 1.2, 1.42, 1.8, 2.05, 2.5, 3.15], [1.735, 1.722, 1.695, 1.665, 1.665, 1.675, 1.635, 1.605, 1.598]); base = K.kind_brows(H.skin_paint(F, tone='c39069', shadow='85523d', stubble=.25, brow_w=0, brow='c39069', blush=.45, scar=False), F, '4a4542', ((.011, 1.6690), (.030, 1.6745), (.052, 1.6640)), .0030, F.smile)
    def sk(P, N, st): c = base(P, N, st); a = np.arctan2(P[:, 0], -(P[:, 1] - .01)); m = ss(-.012, .010, P[:, 2] - line(a)) * ss(1.55, 1.57, P[:, 2]) * (np.abs(P[:, 0]) < .076 + .02 * (P[:, 2] > 1.68)); return np.clip(mix(c, c * V(.80, .82, .86)[None], m * np.clip(.55 + .35 * noise(P, 1100, 4), 0, 1)), 0, 1)
    P = K.head(sk, 3600); blk = cloth('26242a', '131217', weave=.07, blotch=.12, edge=K.hem_edge, dirt=.35, dirt_z=.45); P += K.bodice(blk, cloth('1a191e', '0e0d11'), cloth('c9c0ae', '94897a', blotch=.05), off=.012, fold=.006) + K.sleeves(blk, 'wide', grow=.006, n=17, end=.49) + K.hands('bb8862', 620, wrist=.42) + K.robe(blk, hem=.10, rx=(.166, .200, .196, .196), ry=(.124, .148, .160, .170), k=10, fold=.8)
    oc = lambda P, N, st, c: mix(c, rgb('6e4312')[None], .75 * np.maximum(bump(np.abs((st[:, 0] / .115) % 1 - .5), .5, .045), bump(np.abs((st[:, 1] / .150) % 1 - .5), .5, .035))); och = cloth('9c6b36', '5c3a1a', weave=.07, blotch=.12, extra=oc, edge=K.hem_edge)
    # kesa: wrapped over the hips, then across the chest and over the left shoulder
    P += K.robe(och, hem=.40, top=1.075, n=44, m=14, a0=-62, over=30, rx=(.182, .226, .230, .232), ry=(.153, .180, .194, .200), k=9, isl='kesa', slit=.05, z_keys=(1.07, .80, .45, .38), w=lambda X: w_robe_soft(X))
    path = [(-.150, .0, 1.085), (-.110, -.105, 1.130), (-.020, -.130, 1.235), (.070, -.105, 1.370), (.105, -.020, 1.490), (.085, .070, 1.440), (.0, .125, 1.290), (-.100, .105, 1.150), (-.150, .0, 1.085)]; n = 44; c = spline(path, n)[:-1]
    for _ in range(3): c = project(lambda Q: B(Q, arms=False), c, .037); c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
    Tn = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); N = unit(H.grad(B, c.astype(np.float32))); Bn = unit(np.cross(Tn, N)); k = np.linspace(-1, 1, 9); wd = .078; g = c[:, None] + Bn[:, None] * (k * wd)[None, :, None]; g = project(lambda Q: B(Q, arms=False), g, .037, 5); f = .0045 * np.sin(k * 8 + np.arange(n - 1)[:, None] * .12) + .004 * np.sin(k * 15); g = g + N[:, None] * f[..., None]; g[:, [0, -1]] -= N[:, None] * .016; g = np.concatenate([g, g[:1]]); P.append(sheet(np.swapaxes(g, 0, 1)[:, :-1], CL, och, closed=True, w=lambda X: H.w_arm(X, shoulder=(.02, .16)), out=V(0, .01, 1.28), isl='kesaband', crease=80))
    # prayer beads: long necklace and a wrist loop
    q = spline([(0, .085, 1.505), (.070, .040, 1.512), (.088, -.050, 1.440), (.072, -.120, 1.330), (.030, -.150, 1.215), (0, -.155, 1.185), (-.030, -.150, 1.215), (-.072, -.120, 1.330), (-.088, -.050, 1.440), (-.070, .040, 1.512), (0, .085, 1.505)], 47)[:-1]; q = project(B, q, .050, 5)
    for _ in range(4): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    q[:, 2] -= .020 * ss(1.44, 1.50, q[:, 2]); wd_ = lambda P, N, st: np.clip(rgb('5a2c18')[None] * (1 + .3 * np.clip(N[:, 2:3], -.5, 1)) + .16 * np.clip(N[:, 2:3] - .75, 0, 1), 0, 1); hw = lambda X: H.w_arm(X, shoulder=(.05, .20))
    for i, p in enumerate(q): big = i in (23,); P.append(K.ball(p, .0160 if big else .0098, SK, wd_ if not big else rgb('a33a22'), 7, 4, w=hw, isl='bead' if not big else 'beadb', dens=.4))
    p = q[23]; P += [K.spike([p, p + V(s * .004, -.004, -.02), p + V(s * .008, -.004, -.05), p + V(s * .010, .0, -.085)], .006, rgb('8c2f1c'), 5, .005, hw, nrm=V(0, -1, 0), mat=CL, isl='tassel', root=.7, p=4) for s in (-1, 0, 1)]
    c = H._arm_c(.515); 
    for i in range(15): b = i / 15 * TAU; P.append(K.ball((c + (H.OUT * math.cos(b) + H.FRONT * math.sin(b)) * .038 + H.D * .012 * math.sin(b)) , .0082, SK, wd_, 6, 4, w=lambda X: H.w_arm(X, True), isl='bead', dens=.4))
    P += K.shins(plain=cloth('d6cebd', 'a0967f', blotch=.07), garter=None, N_=6, n=10, z0=.30) + K.feet('d6cebd', tris=360); return P, None, {}
def w_robe_soft(X): return K.w_robe(X, .12, .13)


# ---------------------------------------------------------------- build
ALL = dict(bandit_a=bandit_a, bandit_b=bandit_b, bandit_chief=bandit_chief, villager_m=villager_m, villager_f=villager_f, monk=monk)
def build(name):
    t0 = time.time(); C.reset(); arm = RIG.build(name); parts, kat, o = ALL[name](arm); hat = o.get('hat'); allp = parts + (kat or []) + (hat or []); n = sum(len(p.T) for p in allp); print(f'[{name}] {n} tris, body {sum(len(p.T) for p in parts)}, {time.time() - t0:.1f}s')
    im = H.paint_atlas(allp, 2048, name + '_atlas'); M = {CL: H.material('cloth_' + name, im, rough=.88), SK: H.material('skin_' + name, im, rough=.60), HA: H.material('hair_' + name, im, rough=.62), FU: H.material('fur_' + name, im, rough=.9), ST: H.material(ST, None, 'b9bec4', .42, .85)}
    H.bake_ao(parts, dist=.22, strength=.95)
    if kat: H.bake_ao(kat, dist=.05, strength=.6)
    if hat: H.bake_ao(hat, dist=.25, strength=.7)
    H.assemble(name + '_body', parts, arm, M); objs = [arm]
    if hat: H.assemble('hat', hat, arm, M)
    if kat: objs.append(H.assemble('katana', kat, None, M))
    arm.scale = (o.get('scale', 1),) * 3; C.export(name, objs, embed=True, export_skins=True); print(f'  done {time.time() - t0:.1f}s')
if __name__ == '__main__':
    for q in NAMES or ALL: build(q)
