"""The hero's clothes. Each garment is a dense grid that Blender's cloth solver lets fall on the layer below it; the light mesh is picked from that grid and keeps the lost folds as normals (hero_kit.grid)."""
import math
import numpy as np
import human_lib as H, hero_kit as K, hero_shoulder as SH
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, curve, project, noise, fbm, smin, rcone
from hero_kit import v2, fray, weave, rug, lines
CL = 'cloth_hero'; SELF = True
RED, RED_D, RED_F, NAVY, NAVY_D, NAVY_F, BEIGE, BEIGE_D, BEIGE_F, PURPLE = (rgb(c) for c in ('84261c', '380d0b', 'a0603f', '20283a', '0f141e', '3a4557', 'ae9f84', '665842', 'c9bda4', '46305c'))


def fabric(base, dark, fade, edge=None, extra=None, scale=8, wv=1., cavk=1., fadek=1., rough=.9, pitch=.0032):
    """cloth that has been outside for years. Levels: broad value changes > folds (dark and saturated inside, faded on ridges and on what faces the sky) > stains > threads.
    edge(q) -> (alpha, distance to the torn border) ; extra(q, c, h) -> (c, h)"""
    @v2
    def paint(q):
        P, N = q.P, q.N; b = fbm(P, scale, 2); m = fbm(P * V(1, 1, .35), scale * 4, 5); f = noise(P, 90, 6); cav = q.cav * cavk; c = np.repeat(base[None], len(P), 0)
        c = mix(c, dark[None], np.clip(.20 + .34 * b + .20 * m - .60 * cav, 0, 1) * .62); up = np.clip(np.clip(N[:, 2], 0, 1) + .55 * ss(1.26, 1.44, P[:, 2]) * (fadek > 1.2), 0, 1) * ss(.9, 1.5, P[:, 2]); c = mix(c, fade[None], np.clip(.10 + .55 * up * fadek + .42 * np.clip(cav, 0, 1) + .22 * np.clip(m, 0, 1) - .1 * f, 0, 1) * (.62 if fadek < 1.2 else .74))
        u, v = q.st.T; h = weave(q.st, pitch, .00007 * wv); c = c * (1 + .075 * wv * h / .0001 * .5 + .035 * f)[:, None]; o = dict(rough=rough - .03 * np.clip(cav, 0, 1), ao=np.clip(1 + .42 * np.minimum(cav, 0), 0, 1))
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
    M, IN = 76, 22; R = 74; piv = math.radians(50); leg = curve([(.735, .089, .008, .080, .108), (.68, .092, .006, .081, .107), (.60, .097, .002, .087, .106), (.52, .103, .000, .098, .109), (.46, .107, .004, .106, .112), (.415, .107, .010, .094, .100), (.385, .106, .013, .076, .083), (.365, .105, .014, .060, .067), (.345, .105, .015, .054, .061)]); hip = curve([(1.01, .143, .108, .010), (.94, .150, .114, .012), (.86, .156, .119, .010), (.80, .158, .119, .009), (.735, .162, .119, .008)])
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
        ri = np.unique(np.r_[0, 3, K.pick(24, 9), 23, 23 + K.pick(R - 23, 23)]); g = K.grid(S, CL, p, ri, 36, closed=True, w=lambda X, sd=side: w(np.stack([X[:, 0] + sd * .12 * ss(.80, .66, X[:, 2]), X[:, 1], X[:, 2]], 1)), isl=f'hak{side}', dens=.62, crease=180); c = g.P[g.T]; inner = (np.abs(c[:, :, 0]).max(1) < .012) & (c[:, :, 2].min(1) > .815); g.cull(~inner); out.append(g)
    return out, np.concatenate([o.P for o in out])


# ---------------------------------------------------------------- coat
def half(body, inner, outer, rows, cols, off, ease=1.):
    a = max(3, round(rows * .22)); si = spline(outer[0], a); ov = spline([outer[0][-1], *outer[1], outer[0][-1]], rows - 2 * a + 2)[1:-1]; I, O = spline(inner, rows), np.vstack([si, ov, si[::-1]]); u = np.linspace(0, 1, cols) ** ease; P = I[:, None] + (O - I)[:, None] * u[None, :, None]; return project(body, P, off, 10)


def even(G, f, off, it=5):
    """spreads the rows of a grid evenly along each column and relaxes it on the surface: no long triangles over the shoulder"""
    R, C_ = G.shape[:2]; t = np.linspace(0, 1, R)
    for k in range(it):
        for j in range(C_): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, j], axis=0), axis=1))]; s /= s[-1]; q = np.stack([np.interp(t, s, G[:, j, a]) for a in range(3)], 1); G[1:-1, j] = (q[1:-1] * .5 + G[1:-1, j] * .5) if 0 < j < C_ - 1 else q[1:-1]
        for _ in range(3): G[1:-1, 1:-1] = (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:]) / 4; G[1:-1, -1] = G[1:-1, -1] * .4 + .3 * (G[:-2, -1] + G[2:, -1])
        G = project(f, G, off, 4)
    print(f'    longest edge after even(): {np.linalg.norm(np.diff(G, axis=0), axis=2).max():.3f}'); return G


def coat(body, clear, under):
    """vermilion sleeveless coat with ripped armholes: bodice halves + full skirt. under: [(P, T)] trousers"""
    I = [(.066, -.125, .985), (.068, -.12, 1.10), (.068, -.12, 1.24), (.072, -.10, 1.37), (.080, -.02, 1.475), (.055, .065, 1.490), (0, .095, 1.480), (0, .125, 1.36), (0, .11, 1.18), (0, .11, .985)]; O = [(.152, .0, .985), (.148, .0, 1.12), (.170, .005, 1.265)], [(.170, -.074, 1.350), (.196, .004, 1.462), (.176, .080, 1.390), (.170, .078, 1.325)]; R, C_ = 120, 44; col = Dummy(body).mesh(.0075, legs=False, h=.010, zlo=.90, extra=lambda P: _armcol(P)); out = []; fd = SH.field(body); wf = SH.follow(body)
    FOLDS = [([(-.02, .12), (.17, .40), (.38, .62)], .012, .020, .009), ([(-.02, .42), (.10, .66), (.225, .99)], .015, .021, .009), ([(-.02, .74), (.07, .88), (.15, 1.)], .011, .016, .009), ([(.455, .30), (.36, .55), (.265, .97)], .010, .017, .008),
             ([(1.02, .06), (.84, .26), (.62, .74)], .015, .024, .010), ([(1.02, .36), (.88, .62), (.765, .98)], .017, .022, .010), ([(1.02, .70), (.93, .86), (.85, 1.)], .012, .017, .009), ([(.575, .10), (.67, .42), (.755, .95)], .012, .020, .009), ([(.62, .02), (.76, .10), (.93, .02)], .007, .018, .012)]
    for side in (1, -1):
        r = np.random.default_rng(15 + side); G = even(half(fd, I, O, R, C_, .014), fd, .014); t = np.linspace(0, 1, R)[:, None]; u = np.linspace(0, 1, C_)[None]; G = G + unit(H.grad(body, G.reshape(-1, 3))).reshape(G.shape) * (.0025 * np.sin(u * 11 + t * 25 + side) * ss(.02, .1, np.minimum(t, 1 - t)))[..., None]
        pin = np.zeros((R, C_)); pin[:6] = pin[-6:] = 1; back = (t[:, 0] > .60); pin[back, 0] = 1; pin[~back, 0] = .7; pin[:26, -1] = pin[-26:, -1] = 1; S = K.simulate(G, pin, [col], frames=26, grow=.055, mass=.3, tension=16, bend=.30, gap=.0035, gravity=8.); S = K.smooth(S, 2); B_ = K.smooth(S, 14); S = S + (B_ - S) * (ss(.30, .38, t) * ss(.70, .62, t) * ss(.35, .65, u))[..., None]
        # clearance over the crossed collars, blouse over the belt, then the large folds pulled from the belt to the shoulder and under the arm
        N = H._grid_normals(S, False); N = N * np.sign((N * (S - V(0, .01, 1.3))).sum()); g = fd(S.reshape(-1, 3).astype(F)).reshape(R, C_); need = .0165 + .0085 * ss(.42, .10, u) * ss(.50, .40, t); S = S + N * np.maximum(need - g, 0)[..., None]; z = S[..., 2]; S = S + N * (.015 * bump(z, 1.115, .040) * (.55 + .45 * ss(.3, .8, u)) * ss(1.055, 1.085, z))[..., None]
        j = 1 + .16 * r.uniform(-1, 1, len(FOLDS)); S = SH.ridges(S, N, [([(a_ + .012 * r.uniform(-1, 1), b_ + .05 * r.uniform(-1, 1) * (0 < b_ < .95)) for a_, b_ in q], A * k, wa, wb) for (q, A, wa, wb), k in zip(FOLDS, j)]); S = K.smooth(S, 1); S[back, 0, 0] = -.005; S[back, 1, 0] = np.minimum(S[back, 1, 0], .002)
        # torn armhole: the outline itself is irregular
        ed = np.linspace(0, 1, R); am = ss(.225, .27, ed) * ss(.775, .73, ed); dp = am * (.004 + .010 * np.clip(.5 + rug(ed, 16, 31 + side), 0, 1.2) + .030 * np.clip(1 - np.abs(rug(ed, 6., 37 + side, 2)) * 6, 0, 1) ** 1.3); S = SH.tear(S, dp)
        def edge(q): return np.ones(len(q.P)), np.minimum(q.st[:, 0].max() - q.st[:, 0] + .05 * (1 - ss(.22, .27, q.r) * ss(.78, .73, q.r)), .1)
        def ex(q, c, h): u, v = q.st.T; b = bump(u, .034, .0011) * (q.r < .58); c = c * (1 - .45 * b)[:, None]; st = b * (np.sin(v * TAU / .007) > .2); return mix(c, (RED_D * 1.2)[None], .5 * st), h - .0006 * b + .0003 * ss(.032, .028, u) * (q.r < .58)
        ri = np.r_[0, 3, 5 + K.pick(R - 10, 42), R - 4, R - 1]; g = K.grid(S * V(side, 1, 1), CL, fabric(RED, RED_D, RED_F, edge, ex, fadek=1.9, cavk=1.15), ri, 15, th=.0050, hem=1, w=wf, out=V(0, .01, 1.3), isl=f'haori{side}', crease=180, cavw=3); out.append(SH.solid_rim(g))
        k = np.flatnonzero((ed > .235) & (ed < .765) & (np.abs(ed - .5) > .11))[::2]; th_ = v2(lambda q: dict(col=mix(RED_F[None], RED[None], np.clip(.5 + rug(q.st[:, 0], 400, 3), 0, 1)), a=((np.sin(q.st[:, 0] * TAU / .0034 + 2.5 * rug(q.st[:, 0], 60, 5) + 60 * q.st[:, 1] * rug(q.st[:, 0], 90, 8)) > .35) & (q.st[:, 1] < .004 + .014 * np.clip(.35 + 1.2 * rug(q.st[:, 0], 120, 6), 0, 1))).astype(float), rough=.95)); M = V(side, 1, 1); out.append(SH.fringe(S[k, -1] * M, (S[k, -1] - S[k, -3]) * M, N[k, -1] * M, CL, th_, wf, np.full(len(k), .016), f'thr{side}'))
    # skirt: pleated at the waist, falls over the trousers
    n, m = 190, 58; a = np.radians(np.linspace(38, 322, n)); t = np.linspace(0, 1, m)[:, None]; r = np.random.default_rng(9); L = .565 + .03 * np.sin(a * 2 + 1) + .03 * ss(.2, 1, -np.cos(a)); ple = np.sin(np.linspace(0, 1, n) * TAU * 21 + 1.2 * np.sin(np.linspace(0, 1, n) * 17)); amp = .0035 + .017 * ss(0, .5, t); wob = .010 * np.sin(a * 7 + 2) * t; rx, ry = .160 + .070 * t ** .7 + .012 * bump(t, .12, .12), .120 + .085 * t ** .8
    G = np.stack([(rx + ple * amp + wob) * np.sin(a), .008 - (ry + ple * amp + wob) * np.cos(a), np.broadcast_to(1.030 - t * L, (m, n))], -1); G = clear(outside(G, under, .016), .034); pin = np.zeros((m, n)); pin[:4] = 1; pin[4:7] = .3; S = K.simulate(G, pin, under + [Dummy(body).mesh(.018, arms=False, h=.012, zhi=1.12)], frames=44, grow=.0, mass=.32, tension=14, bend=.22, gap=.005, air=2.5, gravity=8.5); S = K.smooth(S, 1); S[..., :2] *= (1 + .10 * t ** 1.5)[..., None]; S = clear(outside(S, under, .008 + .010 * np.exp(-((t - .22) / .20) ** 2)), .032); q_ = 1 - .11 * ss(.20, .10, t); S[..., 0] *= q_; S[..., 1] = .008 + (S[..., 1] - .008) * q_
    def edge(q): u, v = q.st.T; W = u.max(); e = q.st[:, 1].max() - v; a1, d1 = fray(e, u, .020, .125, 15, 3, fringe=.016, bigf=4.6); a2, d2 = fray(np.minimum(u, W - u), v, .004, .012, 24, 7, fringe=.004); return np.minimum(a1, a2), np.minimum(d1, d2)
    def ex(q, c, h):
        u, v = q.st.T; W = u.max(); e = v.max() - v; dirt = ss(.34, .02, e) * np.clip(.55 + .9 * fbm(q.P, 15, 6), 0, 1); c = mix(c, (RED_D * .72 + V(.02, .015, .01))[None], .80 * dirt); b = bump(np.minimum(u, W - u), .032, .0011); c = c * (1 - .4 * b)[:, None]
        # one clumsy repair: a darker patch and big stitches, right side of the back
        x, y = u - W * .60, v - v.max() * .46; px, py = x + .12 * y, y - .10 * x; ins = np.maximum(np.abs(px) - .036, np.abs(py) - .044); pat = ss(.0012, -.0004, ins + .002 * rug(px + py, 60, 3)); c = mix(c, mix(rgb('5d2622')[None], rgb('3d1a1b')[None], np.clip(.5 + .8 * fbm(q.P, 40, 3), 0, 1)), pat * .85); al = np.where(np.abs(px) * 44 > np.abs(py) * 36, py, px); s = (np.abs(ins + .003) < .0045) * (np.sin(al * TAU / .0115 + 1.5 * np.sin(al * 90)) > .55); c = mix(c, rgb('1d1614')[None], s * .9); return c, h + .0007 * pat + .0008 * s - .0006 * b
    g = K.grid(S, CL, fabric(RED, RED_D, RED_F, edge, ex, fadek=.8, cavk=1.35), np.r_[0, 2, K.pick(m, 19)[1:]], 70, th=.0028, hem=1, w=w_skirt, out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), isl='skirt', crease=180, dens=.92); g.occ = False; out.append(g); return out


def outside(G, under, gap, c=(0, .008)):
    """pushes the points of a skirt radially out of the garments below it (largest radius per angle and height)"""
    P = np.concatenate([p for p, _ in under]); f = lambda X: (np.arctan2(X[..., 0] - c[0], -(X[..., 1] - c[1])) / TAU + .5, (X[..., 2] - .30) / .012, np.hypot(X[..., 0] - c[0], X[..., 1] - c[1])); a, z, r = f(P); A = np.zeros((72, 64)); np.maximum.at(A, (np.round(a * 72).astype(int) % 72, np.clip(np.round(z).astype(int), 0, 63)), r)
    for _ in range(2): A = np.maximum(A, .985 * np.maximum.reduce([np.roll(A, 1, 0), np.roll(A, -1, 0), np.roll(A, 1, 1), np.roll(A, -1, 1)]) * (A == 0))
    a, z, r = f(G); i, j = np.floor(a * 72).astype(int), np.clip(np.floor(z).astype(int), 0, 62); u, v = a * 72 - i, np.clip(z - j, 0, 1); lim = (A[i % 72, j] * (1 - u) + A[(i + 1) % 72, j] * u) * (1 - v) + (A[i % 72, j + 1] * (1 - u) + A[(i + 1) % 72, j + 1] * u) * v + gap; k = np.maximum(lim, r) / np.maximum(r, 1e-6); Q = G.copy(); Q[..., 0] = c[0] + (G[..., 0] - c[0]) * k; Q[..., 1] = c[1] + (G[..., 1] - c[1]) * k; return Q


def _armcol(P): P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); return rcone(P, tuple(H.SH + V(-.004, 0, -.008)), tuple(H.SH + (H.EL - H.SH) * .9), .056, .054)
def _shoulder(P): P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); return rcone(P, tuple(H.SH + V(-.030, 0, -.004)), tuple(H.SH + V(.012, 0, -.016)), .054, .054)


def _mixw(A, B, k): return A * (1 - k)[:, None] + B * k[:, None]


def w_skirt(P):
    """like H.w_coat, but over the hips the coat follows the thighs exactly as the trousers do, so that they never come through; the springs take over lower down"""
    A = H.w_coat(P); B = H.w_leg(P, knee=.095, hip=(1.0, .78), split=.05); return _mixw(A, B, ss(.74, .87, P[:, 2]))
