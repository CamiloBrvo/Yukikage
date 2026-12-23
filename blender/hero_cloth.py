"""The hero's clothes. Each garment is a dense grid that Blender's cloth solver lets fall on the layer below it; the light mesh is picked from that grid and keeps the lost folds as normals (hero_kit.grid)."""
import math
import numpy as np
import human_lib as H, hero_kit as K
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, curve, project, noise, fbm, smin, rcone
from hero_kit import v2, fray, weave, rug, lines
CL = 'cloth_hero'; SELF = True
RED, RED_D, RED_F, NAVY, NAVY_D, NAVY_F, BEIGE, BEIGE_D, BEIGE_F, PURPLE = (rgb(c) for c in ('86271d', '45110d', '9c4a3a', '20283a', '0f141e', '3a4557', 'ae9f84', '665842', 'c9bda4', '46305c'))


def fabric(base, dark, fade, edge=None, extra=None, scale=8, wv=1., cavk=1., fadek=1., rough=.9, pitch=.0032):
    """cloth that has been outside for years. Levels: broad value changes > folds (dark and saturated inside, faded on ridges and on what faces the sky) > stains > threads.
    edge(q) -> (alpha, distance to the torn border) ; extra(q, c, h) -> (c, h)"""
    @v2
    def paint(q):
        P, N = q.P, q.N; b = fbm(P, scale, 2); m = fbm(P * V(1, 1, .35), scale * 4, 5); f = noise(P, 90, 6); cav = q.cav * cavk; c = np.repeat(base[None], len(P), 0)
        c = mix(c, dark[None], np.clip(.20 + .34 * b + .20 * m - .60 * cav, 0, 1) * .62); up = np.clip(N[:, 2], 0, 1) * ss(.9, 1.5, P[:, 2]); c = mix(c, fade[None], np.clip(.10 + .55 * up * fadek + .42 * np.clip(cav, 0, 1) + .22 * np.clip(m, 0, 1) - .1 * f, 0, 1) * .62)
        u, v = q.st.T; h = weave(q.st, pitch, .00007 * wv); c = c * (1 + .075 * wv * h / .0001 * .5 + .035 * f)[:, None]; o = dict(rough=rough - .05 * np.clip(cav, 0, 1), ao=np.clip(1 + .42 * np.minimum(cav, 0), 0, 1))
        if edge is not None: a, e = edge(q); o['a'] = a; w = ss(.012, .0, e); c = mix(c, np.clip(fade * 1.10 + .02, 0, 1)[None], w * np.clip(.40 + .5 * rug(u + v, 260, 9, 2), 0, 1) * .75); h = h + .0005 * ss(.004, 0, e) * (e > 0)
        if extra is not None: c, h = extra(q, c, h)
        o.update(col=np.clip(c, 0, 1), h=h); return o
    return paint


# ---------------------------------------------------------------- what the cloth falls on
class Dummy:
    """collision body: torso and arms from BODY, plus thighs and shins"""
    def __init__(s, body): s.body = body
    def legs(s, P):
        P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); d = rcone(P, (.090, .006, .93), (.098, -.010, .505), .080, .054); d = smin(d, rcone(P, (.098, -.006, .505), (.103, .012, .30), .052, .050), .03); d = smin(d, rcone(P, (.103, .012, .30), (.104, .022, .10), .049, .036), .03); return smin(d, H.ell(P, (.055, .070, .88), (.085, .060, .085)), .05)
    def mesh(s, off=0., legs=True, arms=True, h=.011, zlo=.05, zhi=1.56, extra=None):
        def f(P):
            d = s.body(P, arms=arms)
            if legs: d = smin(d, s.legs(P), .04)
            d = d - off
            return d if extra is None else np.minimum(d, extra(P))
        return K.field_mesh(f, (-.62 if arms else -.26, -.24, zlo), (.62 if arms else .26, .24, zhi), h)


def tri(G, closed): q = K.quads(*G.shape[:2], closed); return np.vstack([q[:, :3], q[:, [0, 2, 3]]])


# ---------------------------------------------------------------- trousers
def hakama(body, clear):
    """wide heavy cotton, tied under the knee: each leg falls and piles up on its tie. clear(P, gap): makes room for the scabbard"""
    M, IN = 76, 22; R = 74; piv = math.radians(50); leg = curve([(.735, .094, .008, .106, .122), (.68, .099, .006, .106, .121), (.60, .103, .002, .108, .118), (.52, .106, .000, .110, .116), (.46, .107, .004, .106, .112), (.415, .107, .010, .094, .100), (.385, .106, .013, .076, .083), (.365, .105, .014, .060, .067), (.345, .105, .015, .054, .061)]); hip = curve([(1.01, .143, .108, .010), (.94, .156, .118, .012), (.86, .172, .126, .010), (.80, .184, .131, .009), (.735, .196, .134, .008)])
    ph = np.linspace(-piv, math.pi + piv, M + 1); qv = np.linspace(0, 1, M + 1); t = np.arange(1, IN) / IN; pin_ = math.pi + piv + (math.pi - 2 * piv) * t; allp = np.r_[ph, pin_]; n = M + IN; zs = np.r_[np.linspace(1.01, .735, 24), np.linspace(.735, .345, R - 23)[1:]]; col = Dummy(body).mesh(.004, arms=False, h=.012, zhi=1.15); out = []; w = lambda X: H.w_leg(X, knee=.095, hip=(1.0, .78), split=.05)
    def tone(q, c, h):
        z = q.P[:, 2]; wet = ss(.52, .36, z + .05 * fbm(q.P, 12, 3)); c = c * (1 - .38 * wet)[:, None]; k = ss(.42, .36, z) * ss(.25, .60, fbm(q.P, 55, 4) + .5 * q.N[:, 2] + .3 * q.cav); c = mix(c, rgb('b9c4d2')[None], .55 * k); s = np.abs(np.sin(q.st[:, 0] * TAU / .012)); return mix(c, (NAVY_F * .9)[None], .10 * ss(.93, 1, s)), h
    p = fabric(NAVY, NAVY_D, NAVY_F, extra=tone, scale=6, cavk=1.1)
    for side in (1, -1):
        r = np.random.default_rng(4 + side); f1 = H.folds(qv, 8, 21 + side, 1.9); f2 = H.folds(qv, 11, 27 + side, 1.4); rows = []; pin = np.zeros((R, n))
        for i, z in enumerate(zs):
            a = ss(1.0, .80, z) * ss(.40, .50, z); d = (.004 + .009 * a) * f1 + .004 * ss(.8, .55, z) * f2; k = ss(.93, .735, z); hx, hy, hc = hip(z); cx, cy, rx, ry = leg(min(z, .735)); e = math.pi * qv; de = d * np.minimum(1, 5 * np.minimum(qv, 1 - qv) + .2); E = np.stack([(hx + de) * np.sin(e), hc - (hy + de) * np.cos(e), np.full(M + 1, z)], 1); G = np.stack([cx + (rx + d) * np.sin(ph), cy - (ry + d) * np.cos(ph), np.full(M + 1, z)], 1); O = E * (1 - k) + G * k
            if z >= .735 - 1e-6: O[[0, -1], 0] = 0; I = O[-1] + (O[0] - O[-1]) * t[:, None]; I[:, 2] -= .025 * np.sin(t * math.pi) ** .7 * ss(.80, .735, z); pin[i, M + 1:] = 1; pin[i, [0, M]] = 1
            else: b = ss(.735, .64, z); I = np.stack([cx + rx * np.sin(pin_), cy - ry * np.cos(pin_), np.full(IN - 1, z)], 1); I[:, 2] -= .025 * (1 - b) * np.sin(t * math.pi) ** .7; O[:, 0] = np.maximum(O[:, 0], .003); I[:, 0] = np.maximum(I[:, 0], .003)
            rows.append(np.vstack([O, I]))
        G0 = np.array(rows); pin[:6] = 1; pin[-3:] = 1; G0 += (np.sin(G0[..., 2:] * 40 + r.uniform(0, 6)) * .001) * (1 - pin[..., None]); S = K.simulate(G0, pin, [col], closed=True, frames=34, grow=.085, mass=.35, tension=14, bend=.25, gap=.004, air=1.5, gravity=7.5)
        S = K.smooth(S, 1, True); S[..., 0] = np.where(zs[:, None] < .735, np.maximum(S[..., 0], .002), np.maximum(S[..., 0], 0)); S = S * V(side, 1, 1)
        if side > 0: S = clear(S, .036)
        ri = np.unique(np.r_[0, 3, K.pick(24, 9), 23, 23 + K.pick(R - 23, 27)]); g = K.grid(S, CL, p, ri, 38, closed=True, w=lambda X, sd=side: w(np.stack([X[:, 0] + sd * .12 * ss(.80, .66, X[:, 2]), X[:, 1], X[:, 2]], 1)), isl=f'hak{side}', dens=.62, crease=180); c = g.P[g.T]; inner = (np.abs(c[:, :, 0]).max(1) < .012) & (c[:, :, 2].min(1) > .70); g.cull(~inner); out.append(g)
    return out, np.concatenate([o.P for o in out])


# ---------------------------------------------------------------- coat
def half(body, inner, outer, rows, cols, off, ease=1.):
    a = max(3, round(rows * .22)); si = spline(outer[0], a); ov = spline([outer[0][-1], *outer[1], outer[0][-1]], rows - 2 * a + 2)[1:-1]; I, O = spline(inner, rows), np.vstack([si, ov, si[::-1]]); u = np.linspace(0, 1, cols) ** ease; P = I[:, None] + (O - I)[:, None] * u[None, :, None]; return project(body, P, off, 10)


def coat(body, clear, under):
    """vermilion sleeveless coat with ripped armholes: bodice halves + full skirt. under: [(P, T)] trousers"""
    I = [(.066, -.125, .985), (.068, -.12, 1.10), (.068, -.12, 1.24), (.070, -.10, 1.37), (.078, -.02, 1.475), (.055, .065, 1.490), (0, .095, 1.480), (0, .125, 1.36), (0, .11, 1.18), (0, .11, .985)]; O = [(.152, .0, .985), (.148, .0, 1.12), (.170, .005, 1.265)], [(.172, -.075, 1.350), (.212, .004, 1.447), (.180, .082, 1.385), (.172, .080, 1.325)]; R, C_ = 96, 34; col = Dummy(body).mesh(.0075, legs=False, h=.010, zlo=.90, extra=lambda P: _armcol(P)); out = []
    seam = lambda q: ss(.0030, .0008, np.abs(q.st[:, 0] - .030)) + 0 * q.P[:, 0]
    for side in (1, -1):
        r = np.random.default_rng(15 + side); G = half(lambda P: smin(body(P, arms=False), _shoulder(P), .035), I, O, R, C_, .013); t = np.linspace(0, 1, R)[:, None]; u = np.linspace(0, 1, C_)[None]; G = G + unit(H.grad(body, G.reshape(-1, 3))).reshape(G.shape) * (.0025 * np.sin(u * 11 + t * 25 + side) * ss(.02, .1, np.minimum(t, 1 - t)))[..., None]
        pin = np.zeros((R, C_)); pin[:5] = pin[-5:] = 1; back = (t[:, 0] > .60); pin[back, 0] = 1; pin[~back, 0] = .7; pin[:21, -1] = pin[-21:, -1] = 1; S = K.simulate(G, pin, [col], frames=26, grow=.055, mass=.3, tension=16, bend=.30, gap=.0035, gravity=8.); S = K.smooth(S, 1); S[back, 0, 0] = -.005; S[back, 1, 0] = np.minimum(S[back, 1, 0], .002)
        def edge(q, side=side):
            u, v = q.st.T; e = u.max() - u; tm = q.r; am = ss(.235, .29, tm) * ss(.765, .71, tm); a, d = fray(e + .05 * (1 - am), v, .013, .030, 22, 30 + side, bigf=9.); i, d2 = fray(u + .02 + .02 * (tm > .6), v, .003, 0., 30, 50 + side, fringe=.003); return np.minimum(a, i), np.minimum(np.where(am > .05, d, .1), .1)
        def ex(q, c, h): u, v = q.st.T; b = bump(u, .034, .0011) * (q.r < .58); c = c * (1 - .45 * b)[:, None]; st = b * (np.sin(v * TAU / .007) > .2); return mix(c, (RED_D * 1.2)[None], .5 * st), h - .0006 * b + .0003 * ss(.032, .028, u) * (q.r < .58)
        g = K.grid(S * V(side, 1, 1), CL, fabric(RED, RED_D, RED_F, edge, ex, fadek=1.5), np.r_[0, 2, 4, 5 + K.pick(R - 10, 34), R - 5, R - 3, R - 1], 13, th=.003, hem=1, w=lambda X: H.w_arm(X), out=V(0, .01, 1.3), isl=f'haori{side}', crease=180); out.append(g)
    # skirt: pleated at the waist, falls over the trousers
    n, m = 190, 58; a = np.radians(np.linspace(38, 322, n)); t = np.linspace(0, 1, m)[:, None]; r = np.random.default_rng(9); L = .565 + .03 * np.sin(a * 2 + 1) + .03 * ss(.2, 1, -np.cos(a)); ple = np.sin(np.linspace(0, 1, n) * TAU * 21 + 1.2 * np.sin(np.linspace(0, 1, n) * 17)); amp = .0035 + .017 * ss(0, .5, t); wob = .010 * np.sin(a * 7 + 2) * t; rx, ry = .160 + .070 * t ** .7 + .012 * bump(t, .12, .12), .120 + .085 * t ** .8
    G = np.stack([(rx + ple * amp + wob) * np.sin(a), .008 - (ry + ple * amp + wob) * np.cos(a), np.broadcast_to(1.030 - t * L, (m, n))], -1); G = clear(outside(G, under, .016), .034); pin = np.zeros((m, n)); pin[:4] = 1; pin[4:7] = .3; S = K.simulate(G, pin, under + [Dummy(body).mesh(.018, arms=False, h=.012, zhi=1.12)], frames=44, grow=.0, mass=.32, tension=14, bend=.22, gap=.005, air=2.5, gravity=8.5); S = K.smooth(S, 1); S[..., :2] *= (1 + .10 * t ** 1.5)[..., None]; S = clear(outside(S, under, .008 + .010 * np.exp(-((t - .22) / .20) ** 2)), .032); q_ = 1 - .11 * ss(.20, .10, t); S[..., 0] *= q_; S[..., 1] = .008 + (S[..., 1] - .008) * q_
    def edge(q): u, v = q.st.T; W = u.max(); e = q.st[:, 1].max() - v; a1, d1 = fray(e, u, .020, .125, 15, 3, fringe=.016, bigf=4.6); a2, d2 = fray(np.minimum(u, W - u), v, .004, .012, 24, 7, fringe=.004); return np.minimum(a1, a2), np.minimum(d1, d2)
    def ex(q, c, h):
        u, v = q.st.T; W = u.max(); e = v.max() - v; dirt = ss(.26, .02, e) * np.clip(.55 + .9 * fbm(q.P, 15, 6), 0, 1); c = mix(c, (RED_D * .72 + V(.02, .015, .01))[None], .62 * dirt); b = bump(np.minimum(u, W - u), .032, .0011); c = c * (1 - .4 * b)[:, None]
        # one clumsy repair: a darker patch and big stitches, right side of the back
        x, y = u - W * .60, v - v.max() * .46; px, py = x + .12 * y, y - .10 * x; ins = np.maximum(np.abs(px) - .036, np.abs(py) - .044); pat = ss(.0012, -.0004, ins + .002 * rug(px + py, 60, 3)); c = mix(c, mix(rgb('5d2622')[None], rgb('3d1a1b')[None], np.clip(.5 + .8 * fbm(q.P, 40, 3), 0, 1)), pat * .85); al = np.where(np.abs(px) * 44 > np.abs(py) * 36, py, px); s = (np.abs(ins + .003) < .0045) * (np.sin(al * TAU / .0115 + 1.5 * np.sin(al * 90)) > .55); c = mix(c, rgb('1d1614')[None], s * .9); return c, h + .0007 * pat + .0008 * s - .0006 * b
    g = K.grid(S, CL, fabric(RED, RED_D, RED_F, edge, ex, fadek=.7, cavk=.9), np.r_[0, 2, K.pick(m, 19)[1:]], 70, th=.0028, hem=1, w=w_skirt, out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), isl='skirt', crease=180, dens=.92); g.occ = False; out.append(g); return out


def outside(G, under, gap, c=(0, .008)):
    """pushes the points of a skirt radially out of the garments below it (largest radius per angle and height)"""
    P = np.concatenate([p for p, _ in under]); f = lambda X: (np.arctan2(X[..., 0] - c[0], -(X[..., 1] - c[1])) / TAU + .5, (X[..., 2] - .30) / .012, np.hypot(X[..., 0] - c[0], X[..., 1] - c[1])); a, z, r = f(P); A = np.zeros((72, 64)); np.maximum.at(A, (np.round(a * 72).astype(int) % 72, np.clip(np.round(z).astype(int), 0, 63)), r)
    for _ in range(2): A = np.maximum(A, .985 * np.maximum.reduce([np.roll(A, 1, 0), np.roll(A, -1, 0), np.roll(A, 1, 1), np.roll(A, -1, 1)]) * (A == 0))
    a, z, r = f(G); i, j = np.floor(a * 72).astype(int), np.clip(np.floor(z).astype(int), 0, 62); u, v = a * 72 - i, np.clip(z - j, 0, 1); lim = (A[i % 72, j] * (1 - u) + A[(i + 1) % 72, j] * u) * (1 - v) + (A[i % 72, j + 1] * (1 - u) + A[(i + 1) % 72, j + 1] * u) * v + gap; k = np.maximum(lim, r) / np.maximum(r, 1e-6); Q = G.copy(); Q[..., 0] = c[0] + (G[..., 0] - c[0]) * k; Q[..., 1] = c[1] + (G[..., 1] - c[1]) * k; return Q


def _armcol(P): P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); return rcone(P, tuple(H.SH + V(-.004, 0, -.008)), tuple(H.SH + (H.EL - H.SH) * .9), .056, .054)
def _shoulder(P): P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); return rcone(P, tuple(H.SH + V(-.030, 0, -.004)), tuple(H.SH + V(.012, 0, -.016)), .054, .054)


# ---------------------------------------------------------------- scarf
def scarf(body, face):
    """long thin cloth, wound twice, thrown over the left shoulder; two frayed ends hang on the spring bones of the back"""
    neck = lambda P: np.minimum(face(P), rcone(np.array(P, F), (0, .034, 1.42), (0, .022, 1.60), .056, .050)); f = lambda P: np.minimum(np.minimum(body(P) - .017, _armcol(P) - .006), neck(P) - .004); base = K.field_mesh(f, (-.33, -.20, 1.10), (.33, .20, 1.80), .010); s, c = np.sin, np.cos; wn = lambda X: _mixw(H.w_arm(X, shoulder=(-.02, .16)), H.one(X, 'neck'), .50 * ss(1.475, 1.525, X[:, 2])); wl = lambda X: H.w_arm(X, shoulder=(-.02, .16)); out = []
    def dirt(q, c_, h): return mix(c_, BEIGE_D[None] * .8, .45 * np.clip(fbm(q.P, 13, 8) + .1, 0, 1)), h
    # first turn: low, wide, falls in a soft point on the chest, more to his right
    n, m = 100, 30; a = np.arange(n) / n * TAU; t = np.linspace(0, 1, m)[:, None]; fr = .5 + .5 * c(a - .22); G = np.stack([(.104 + .066 * t) * s(a), .010 - (.112 + .046 * t) * c(a), 1.545 + .016 * s(a) - t * (.085 + .150 * fr ** 2.2)], -1); G += np.stack([s(a) * 0 + .004 * s(a * 9 + 14 * t), .004 * s(a * 7 - 11 * t), 0 * a + 0 * t], -1); A = K.simulate(G, np.zeros((m, n)), [base], closed=True, frames=46, grow=.03, mass=.18, tension=9, bend=.6, gap=.0055, air=1.5, selfc=SELF, quality=6); A = K.smooth(A, 3, True)
    ed = lambda sd: (lambda q: fray(q.st[:, 1].max() - q.st[:, 1], q.st[:, 0], .004, .012, 30, sd, fringe=.006, bigf=6.)); out.append(K.grid(A, CL, fabric(BEIGE, BEIGE_D, BEIGE_F, ed(61), dirt, scale=7, wv=1.5, cavk=1.1, pitch=.0040), 21, 52, closed=True, th=.0025, hem=1, w=wl, isl='scarfA', crease=180, dens=.85))
    # second turn: a soft roll around the neck, folds run along the cloth and spiral slowly (shaped by hand: the solver tore it between chin and first turn)
    n, m = 160, 52; a = np.arange(n) / n * TAU; fr = .5 + .5 * c(a - .22); t = np.linspace(0, 1, m)[:, None]; b = (t * 1.42 - .22) * math.pi; hg = 1.507 - .026 * fr + .009 * s(a - .6); R1 = .027 + .004 * s(a * 2 + 1); R2 = .027 + .007 * fr + .003 * s(a * 3 + 2)
    lo = np.where(np.sin(b) > 0, .90, 1.35); G = np.stack([(.081 - R1 * np.cos(b)) * s(a), .012 - (.091 + .008 * fr - R1 * np.cos(b)) * c(a), hg + R2 * np.sin(b) * lo], -1); mid = np.stack([.081 * s(a), .012 - (.091 + .008 * fr) * c(a), hg], -1)[None]; nn = unit(G - mid)
    q1 = t * 3.6 + 1.15 * a / TAU * 2 + .22 * s(a * 2 + .7) + .13 * s(a * 5 + 5 * t); q2 = t * 6.5 - a / TAU * 3 + .3 * s(a * 3 + 1); d = (np.abs(s(math.pi * q1)) ** .75 - .55) * .0092 + (np.abs(s(math.pi * q2)) ** .8 - .6) * .0030 * (.4 + .6 * c(a * 2 - 1) ** 2) + .0010 * s(a * 23 + 9 * t); B = K.smooth(G + nn * (d * np.sin(np.clip(t * 1.05 + .05, 0, 1) * math.pi) ** .4)[..., None], 2, True)
    out.append(K.grid(B, CL, fabric(BEIGE, BEIGE_D, BEIGE_F, ed(62), dirt, scale=7, wv=1.5, cavk=1.2, pitch=.0040), 19, 48, closed=True, th=.0025, hem=1, w=wn, isl='scarfB', crease=180, dens=.85))
    # ends
    def wt(X): return H.ladder(X, -X[:, 2], ['chest', 'scarf1', 'scarf2', 'scarf3'], [-1.435, -1.27, -1.08], [.03, .06, .06])
    back = K.field_mesh(lambda P: np.minimum(body(P, arms=False) - .022, H.ell(P, (0, .01, 1.0), (.185, .145, .10))), (-.24, -.18, .80), (.24, .22, 1.56), .010)
    for i, (x0, wd, ln, top, sd) in enumerate(((.050, .105, .66, .046, 2), (-.030, .070, .42, .032, 5))):
        n, m = 40, 90; k = np.linspace(-1, 1, n)[None]; t = np.linspace(0, 1, m)[:, None]; w_ = top + (wd - top) * ss(0, .35, t); kk = k + .28 * np.sin(k * 2.3 + sd) + .10 * np.sin(k * 5 + t * 4 + sd); pl = np.sin(kk * math.pi * (1.5 - .3 * i) + sd + 2.2 * t + .5 * np.sin(t * 6 + sd)) * (.012 * ss(.6, 0, t) + .007) + .0045 * np.sin(k * 4 + sd - 9 * t) * ss(.1, .4, t); G = np.stack([x0 + (.012 - .02 * i) * t + w_ * k, .135 + .035 * i + .020 * ss(0, .15, t) + .03 * t + pl, 1.525 - .012 * np.cos(k * 1.4) * (1 - t) - t * ln + .010 * k * np.sin(sd)], -1); G[:6, :, 1] -= (np.linspace(.050, 0, 6) ** 1)[:, None]; pin = np.zeros((m, n)); pin[:7] = 1
        S = K.simulate(G, pin, [back], frames=40, grow=.0, mass=.15, tension=10, bend=.10, gap=.005, air=2.5, gravity=8.); S = K.smooth(S, 1)
        def edge(q, sd=sd): u, v = q.st.T; a1, d1 = fray(v.max() - v, u, .022, .060, 26, 70 + sd, thread=.0022, fringe=.030, bigf=11.); a2, d2 = fray(np.minimum(u, u.max() - u), v, .006, .016, 20, 80 + sd, fringe=.006, bigf=5.); return np.minimum(a1, a2), np.minimum(d1, d2)
        def ex(q, c_, h): e = q.st[:, 1].max() - q.st[:, 1]; hole = (noise(np.stack([q.st[:, 0] * 45, q.st[:, 1] * 30, q.st[:, 0] * 0 + sd], 1), 1, 3) > .74) * ss(.30, .1, e); c_, h = dirt(q, c_, h); return mix(c_, BEIGE_D[None] * .62, .60 * ss(.24, .02, e) * np.clip(.6 + .9 * fbm(q.P, 14, 6), 0, 1) + .5 * hole), h
        out.append(K.grid(S, CL, fabric(BEIGE, BEIGE_D, BEIGE_F, edge, ex, scale=7, wv=1.5, pitch=.0040), 28, 12, th=.002, hem=1, w=wt, out=lambda Q: Q - V(0, .1, 0), isl=f'tail{i}', crease=180, dens=.85))
    return out


def _mixw(A, B, k): return A * (1 - k)[:, None] + B * k[:, None]


def w_skirt(P):
    """like H.w_coat, but over the hips the coat follows the thighs exactly as the trousers do, so that they never come through; the springs take over lower down"""
    A = H.w_coat(P); B = H.w_leg(P, knee=.095, hip=(1.0, .78), split=.05); return _mixw(A, B, ss(.74, .87, P[:, 2]))
