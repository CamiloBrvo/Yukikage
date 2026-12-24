"""The scarf: one long thin worn cloth. Two readable turns that cross at the throat, each with its own slant and tension folds, and two ends that leave the turns tangentially, twist and hang down the back."""
import math
import numpy as np
import human_lib as H, hero_kit as K, hero_cloth as HC, hero_shoulder as SH, hero_coat as CO
from human_lib import V, F, ss, mix, bump, unit, TAU, spline, smin, rcone, noise, fbm
from hero_kit import fray, rug
from hero_coat import ripped
from hero_cloth import CL, BEIGE, BEIGE_D, BEIGE_F, fabric


def push(P, f, gap):
    """moves the points that are closer than gap to the layers below straight out of them"""
    sh = P.shape; Q = P.reshape(-1, 3).copy()
    for _ in range(4): d = f(Q.astype(F)); k = d < gap; Q[k] += unit(H.grad(f, Q[k], .002)) * np.minimum(gap - d[k], .02)[:, None] if k.any() else 0
    return Q.reshape(sh)


SOIL = H.rgb('5f5444')
def dirt(q, c, h): return mix(c, BEIGE_D[None] * .8, .62 * np.clip(1.3 * fbm(q.P, 11, 8) + .16, 0, 1)), h
def w_turn(P): k = .50 * ss(1.470, 1.525, P[:, 2]); return SH.w_sh(P) * (1 - k)[:, None] + H.one(P, 'neck') * k[:, None]


def turn(under, coat, side, n=168, m=46):
    """one turn. side +1: high on his left, low on his right; -1 the opposite. The low half lies outside, on the shoulders; the high half hugs the neck"""
    a = np.arange(n) / n * TAU - math.pi; s, c = np.sin(a), np.cos(a); t = np.linspace(0, 1, m)[:, None]; fr = np.clip(.5 + .5 * np.cos(a - .10 * side), 0, 1); A = side > 0
    out = ss(.70, .10, a) * ss(-math.pi, -2.5, a) if A else ss(.25, .85, a) * ss(math.pi, 2.4, a) + .10; low = np.clip(.5 + .5 * np.cos(a + .55), 0, 1) ** 2.2 * (not A)                 # the outer turn sags on his right
    zc = 1.5210 + .0150 * side * np.sin(a) - .040 * fr ** 1.7 * A - (0 if A else .008 + .010 * ss(1.9, 3., np.abs(a))) - .082 * low; R1 = .0125 + .0035 * out + .002 * np.sin(2 * a + side); R2 = .0215 + .009 * fr * A + .017 * low + .0025 * np.sin(3 * a + 2 * side)
    rx, ry = .0700 + .0165 * out + .010 * low, .0810 + .0085 * fr + .0165 * out + .016 * low; b = (t * 1.46 - .24) * math.pi; lo = np.where(np.sin(b) > 0, .92, 1.25); lean = (.010 - .022 * low) * np.sin(b)                            # leans outwards at the bottom
    # each turn lies on the shoulders and on the nape, never in them: height of the coat under its outer edge
    zz = np.linspace(1.40, 1.56, 65); qx, qy = np.maximum(rx + R1 * .6, .083) * s, .012 - np.maximum(ry + R1 * .6, .083) * c; g = coat(np.stack([np.tile(qx, 65), np.tile(qy, 65), np.repeat(zz, n)], 1).astype(F)).reshape(65, n); top = np.where((g < 0).any(0), zz[64 - np.argmax(g[::-1] < 0, 0)], 1.40); need = top + R2 * .95 + .003 + (.018 * ss(.6, 1.2, np.abs(np.sin(a))) * (1 - out)) - .011 * ss(1.9, 2.8, np.abs(a)); wrap = lambda v, k: np.convolve(np.r_[v[-k:], v, v[:k]], np.ones(2 * k + 1) / (2 * k + 1), 'valid'); zc = wrap(np.maximum(zc, need), 9)
    print(f'    turn {side}: centre height front {zc[n // 2]:.3f} left {zc[3 * n // 4]:.3f} back {zc[0]:.3f} right {zc[n // 4]:.3f}')
    G = np.stack([(rx - R1 * np.cos(b) - lean) * s, .012 - (ry - R1 * np.cos(b) - lean) * c, zc + R2 * np.sin(b) * lo], -1); mid = np.stack([rx * s, .012 - ry * c, zc], -1)[None]; nn = unit(G - mid)
    # tension folds: long, sharp on one side, running along the cloth and crossing it slowly; they gather where the turns cross
    g = bump(a, .35, .75); q = t * (2.9 + 1.1 * g) + side * 2 * a / TAU + .20 * np.sin(2 * a + side) + .10 * np.sin(5 * a + 4 * t); f = q - np.floor(q); saw = np.where(f < .72, np.sin(np.minimum(f / .72, 1) * math.pi * .5) ** 1.3, np.clip(np.cos(np.clip((f - .72) / .28, 0, 1) * math.pi * .5), 0, 1) ** .8); q2 = t * 7.3 - side * 3 * a / TAU + .3 * np.sin(3 * a)
    d = (saw - .55) * (.0085 + .0025 * g) + (np.abs(np.sin(math.pi * q2)) ** .8 - .6) * .0022 * (.4 + .6 * np.cos(2 * a - 1) ** 2); env = np.clip(np.sin(np.clip(t * 1.02 + .06, 0, 1) * math.pi), 0, 1) ** .45; return K.smooth(push(K.smooth(G + nn * (d * env)[..., None], 1, True), under, .0035), 1, True)


def tail(under, path, W0, wd, roll, pleat, sd, n=60, m=110, swing=((0, 0), (1, 0))):
    """hanging end. path: centre line starting inside a turn; W0: rows (t, x, y, z) direction of the width; wd: rows (t, half width); roll: (t0, t1, side): between t0 and t1 one long edge rolls over the other
    until the back of the cloth shows (half a turn). The cloth is folded, not wrung: it keeps at least half its width and the fold has a real radius. swing: rows (t, degrees) of slow turning"""
    p = spline(np.asarray(path, float), m); t = np.linspace(0, 1, m); T = unit(np.gradient(p, axis=0)); it = lambda K_: np.stack([np.interp(t, [r[0] for r in K_], [r[i] for r in K_]) for i in range(1, len(K_[0]))], 1); sm = lambda A: np.stack([np.convolve(np.pad(A[:, i], 5, 'edge'), np.ones(11) / 11, 'valid') for i in range(A.shape[1])], 1)
    W = sm(it(W0)); W = unit(W - T * (W * T).sum(1, keepdims=True)); N = np.cross(T, W); N *= np.where((N * (p - V(0, .01, 0) * 1. - p * V(0, 0, 1))).sum(1).mean() > 0, 1, -1); an = np.radians(sm(it(swing))); W, N = W * np.cos(an) + N * np.sin(an), N * np.cos(an) - W * np.sin(an); w = sm(it(wd)) * (1 + .08 * np.sin(t * 13 + sd) + .04 * np.sin(t * 29 + 2 * sd))[:, None]; k = np.linspace(-1, 1, n)[None]; t_ = t[:, None]
    t0, t1, side = roll; q = np.clip((t_ - t0) / (t1 - t0), 0, 1); q = q + .10 * np.sin(q * math.pi * 2); nar = np.sin(q * math.pi) ** 1.5; R = .0075 + .0045 * nar; s_ = k * side * w; k0 = w + .004 - q * (2 * w + .010 + math.pi * R); o = s_ - k0; L_ = math.pi * R; ar = np.clip(o / L_, 0, 1) * math.pi; x = np.minimum(s_, k0) + R * np.sin(ar) - np.maximum(o - L_, 0); up = R * (1 - np.cos(ar)); x = x - (x.max(1, keepdims=True) + x.min(1, keepdims=True)) / 2 * .85          # the fold line travels across the cloth; what lies beyond it comes back on top
    kk = k + .22 * np.sin(2.1 * k + sd) + .12 * np.sin(5 * t_ + sd); am = pleat * (1 - .55 * ss(.25, .95, t_)) * (.08 + .92 * ss(.09, .32, t_)) * (1 - .55 * nar); die = .5 + .5 * np.sin(6.5 * t_ + sd * 1.7); d = am * np.sin(kk * math.pi * 1.05 + 1.7 * t_ + sd) + am * .55 * die * np.sin(kk * math.pi * 1.75 - 2.4 * t_ + 2 * sd) + .008 * k * k * np.sin(7 * t_ + sd) * ss(.35, .7, t_) * (1 - nar)
    d = d + (np.abs(np.sin(math.pi * (k * 1.7 + .55 * k * k * np.sin(2.3 * t_ + sd) + .9 * np.sin(3.5 * t_ + sd)))) ** 1.6 - .4) * .0011 * (.4 + .6 * np.sin(5 * t_ + 2 * k + sd) ** 2) * ss(.10, .25, t_) * (1 - .4 * ss(.8, 1, t_)); d = d + .0085 * nar * (np.abs(np.sin(math.pi * (k * 1.45 + .35 * np.sin(4 * t_ + sd)))) ** .8 - .5) * (1 - .75 * np.exp(-((o - L_ / 2) / L_) ** 2))        # three gathers in the narrow part
    x = x * (1 - .10 * nar); G = p[:, None] + W[:, None] * (x * side)[..., None] + N[:, None] * (d * np.cos(ar) + up)[..., None]; G = G + T[:, None] * (.018 * k * np.sin(sd + 1) * ss(.75, 1, t_))[..., None]; vis = np.ptp(x, axis=1) / (2 * w[:, 0]); print(f'    tail {sd}: length {np.linalg.norm(np.diff(p, axis=0), axis=1).sum():.2f} m, narrowest {vis.min() * 100:.0f} % of the width'); return push(K.smooth(push(G, under, .007), 1), under, .0055)


def w_tail(P):
    """turns -> chest -> the three spring bones, with long overlaps so that the cloth bends as a curve"""
    L = H.ladder(P, -P[:, 2], ['chest', 'scarf1', 'scarf2', 'scarf3'], [-1.405, -1.255, -1.085], [.055, .085, .085]); k = (ss(1.500, 1.440, P[:, 2]) * ss(.075, .125, P[:, 1]))[:, None]; return w_turn(P) * (1 - k) + L * k


def scarf(body, face):
    neck = lambda P: np.minimum(face(P), rcone(np.array(P, F), (0, .034, 1.42), (0, .022, 1.60), .055, .049)); chest = SH.field(body); coat = lambda P: H.smax(chest(P) - .0205, np.array(P, F)[:, 2] - 1.497, .012); under = lambda P: np.minimum(coat(P), neck(P) - .001); out = []
    ed = lambda sd: (lambda q: fray(q.st[:, 1].max() - q.st[:, 1], q.st[:, 0], .003, .008, 30, sd, fringe=.005, bigf=6.))
    G_ = []
    for sd, side in ((62, 1), (61, -1)): G_.append(turn(under, coat, side)); out.append(K.grid(G_[-1], CL, fabric(BEIGE, BEIGE_D, BEIGE_F, ed(sd), dirt, scale=7, wv=1.7, cavk=1.1, rough=.96, pitch=.0048), 14, 38, closed=True, soft=.18, th=.0025, hem=1, w=w_turn, isl=f'scarf{side}', crease=180, dens=.85))
    back = lambda P: smin(body(P, arms=False), H.ell(P, (0, .01, 1.0), (.172, .128, .10)), .05) - .036; ub = lambda P: np.minimum(np.minimum(H.smax(back(P), np.array(P, F)[:, 2] - 1.47, .02), coat(P)), neck(P) - .006)
    # the long end: leaves the low side of the outer turn, crosses the throat, is thrown over his left shoulder and hangs down the back
    T1 = dict(path=[(-.062, -.090, 1.470), (-.014, -.122, 1.462), (.038, -.120, 1.474), (.082, -.084, 1.500), (.112, -.022, 1.512), (.114, .044, 1.502), (.100, .098, 1.474), (.083, .136, 1.422), (.066, .163, 1.340), (.058, .182, 1.230), (.036, .200, 1.090), (.058, .208, .960), (.036, .232, .830)],
              W0=[(0, 0, 0, 1), (.14, -.1, 0, 1), (.22, -.7, .1, .6), (.29, -1, .05, .22), (.37, -1, 0, .05), (.5, -1, 0, 0), (1, -1, 0, 0)], wd=[(0, .020), (.12, .027), (.30, .036), (.42, .049), (.55, .064), (.70, .078), (.88, .086), (1, .076)], roll=(.60, .90, 1), swing=[(0, 0), (.50, 0), (.66, 14), (.80, -16), (1, 10)], pleat=.0240, sd=2, n=64, m=124, lead=1)
    T2 = dict(path=[(-.042, .082, 1.514), (-.037, .096, 1.499), (-.030, .112, 1.484), (-.024, .130, 1.462), (-.020, .160, 1.438), (-.034, .194, 1.345), (-.070, .216, 1.240), (-.116, .226, 1.135), (-.190, .244, 1.050), (-.272, .280, .985)], W0=[(0, -1, -.45, .25), (.10, -1, -.30, .20), (.27, -1, 0, .05), (.42, -1, 0, 0), (1, -1, 0, 0)], wd=[(0, .018), (.12, .024), (.36, .044), (.60, .060), (.85, .066), (1, .056)], roll=(.48, .84, -1), swing=[(0, 0), (.38, 0), (.55, -14), (.75, 18), (1, -20)], pleat=.0225, sd=5)
    shoulder = lambda P: chest(P) - .0225; ring_ = np.concatenate([g.reshape(-1, 3) for g in G_])
    for i, k in enumerate((T1, T2)):
        lead = k.pop('lead', 0); S = tail(shoulder if lead else ub, **k); sd = k['sd']
        if lead: q_ = np.linspace(0, 1, len(S))[:, None, None]; S = S + (over(S, ring_, .0045) - S) * ss(.05, .15, q_); S = S + V(.45, .85, 0) * (.020 * ss(.05, .0, q_)); S = K.smooth(S, 1)
        def edge(q, sd=sd, lead=lead):
            """a border of 11 mm is left free all along: the cloth ends inside it, uneven, and loose threads of 1 to 3 cm lie across it"""
            u, v = q.st.T; e = v.max() - v; U = u.max(); m_ = .011 * ss(.10, .20, q.r); mid = U * (.40 if lead else .62); sd_ = np.minimum(u, U - u) - m_ + .02 * (q.r < .12); g = np.random.default_rng(90 + sd); a1, d1 = ripped(e - .010, u, 70 + sd, .010, .080, 26., .010); a2, d2 = ripped(sd_, v + (u > U / 2) * 3.1, 80 + sd, .003, .020, 9., .0032); Ls = .20 if lead else .10; x = np.abs(u - mid - .010 * np.sin(e * 22)); w = .0075 * np.clip(1 - e / Ls, 0, 1) ** .6; a3 = (x > w) | (e > Ls)
            al = np.minimum.reduce([a1, a2, a3.astype(float)]); dd = np.minimum.reduce([d1, d2, np.where(e < Ls, np.maximum(x - w, 0), .1)])
            for sgn in (0, 1):                                                        # threads that have come out of the long edges and hang along them
                o = u if sgn else U - u
                for v0 in np.sort(g.beta(1.5, 1.1, int(v.max() * 26)) * v.max() * .86 + v.max() * .13): L = g.uniform(.008, .034); f = (v - v0) / L * g.choice((1, 1, 1, -1)); k_ = (f > 0) & (f < 1); out_ = g.uniform(.004, .0125); pos = .0150 - out_ * np.clip(f, 0, 1) ** g.uniform(.5, 1.3) - .0011 * np.sin(f * g.uniform(3, 9) + v0 * 70); al = np.maximum(al, k_ * (np.abs(o - pos) < .0009 * (1.1 - .5 * f)))
            for x0 in g.uniform(.012, U - .012, 22 if lead else 16): L = g.uniform(.010, .030); al = np.maximum(al, (np.abs(u - x0 - .004 * np.sin(e * 120 + x0 * 90)) < .0010) & (e < .010 + L) & (e > .010 + L - .030))
            return al, dd
        def ex(q, c_, h, sd=sd):
            u, v = q.st.T; e = v.max() - v; n = fbm(q.P, 14, 6); thin = (noise(np.stack([u * 45, v * 30, u * 0 + sd], 1), 1, 3) > .70) * ss(.28, .05, e); c_, h = dirt(q, c_, h); p_ = .0040; a_, b_ = u / p_ + .25 * rug(v, 40, 3), v / p_ + .25 * rug(u, 40, 4); over_ = np.sin(a_ * math.pi) * np.sin(b_ * math.pi); knit = np.maximum(np.abs(np.sin(a_ * math.pi)), np.abs(np.sin(b_ * math.pi))) ** .6; slub = noise(np.stack([u * 60, v * 420, u * 0], 1), 1, 7) + noise(np.stack([u * 420, v * 60, u * 0], 1), 1, 8); c_ = c_ * (.94 + .07 * knit + .035 * over_ + .085 * slub)[:, None]; h = h + .00032 * over_ + .00012 * slub          # coarse weave: thick and thin threads
            tide = v.max() * .70 + .030 * rug(u, 14, 5 + sd) + .012 * rug(u, 50, 6); soil = np.clip(ss(.40, .0, e) * (.62 + .9 * n), 0, 1); c_ = mix(c_, SOIL[None], .74 * soil); c_ = mix(c_, SOIL[None], .30 * ss(.0, .003, v - tide) * ss(.09, .0, v - tide)); c_ = mix(c_, SOIL[None] * .7, .60 * ss(.13, 0, e) * np.clip(.5 + 1.2 * fbm(q.P, 31, 9), 0, 1)); side_ = np.minimum(u, u.max() - u); c_ = mix(c_, SOIL[None] * .9, .40 * ss(.030, .012, side_) * np.clip(.4 + 1.2 * fbm(q.P, 40, 12), 0, 1)); return mix(c_, SOIL[None] * .6, .12 * thin), h
        out.append(K.grid(S, CL, fabric(BEIGE, BEIGE_D, BEIGE_F, edge, ex, scale=7, wv=1.3, cavk=.50, rough=.96, pitch=.0052), 40 if lead else 26, 15, soft=.25, th=.0018, hem=1, w=w_tail, out=(lambda Q: Q * V(0, 0, 1) + V(0, .02, -.03)) if lead else (lambda Q: Q * V(.2, 0, 1) + V(0, .02, 0)), isl=f'tail{i}', crease=180, dens=.95))
    return out


def over(S, R, gap, c=(0, .012)):
    """pushes S radially out of the turns R (points): largest radius per angle and height"""
    f = lambda X: ((np.arctan2(X[..., 0] - c[0], -(X[..., 1] - c[1])) / TAU + .5) * 72, (X[..., 2] - 1.36) / .008, np.hypot(X[..., 0] - c[0], X[..., 1] - c[1])); a, z, r = f(R); A = np.zeros((72, 32)); np.maximum.at(A, (np.round(a).astype(int) % 72, np.clip(np.round(z).astype(int), 0, 31)), r); A = np.maximum.reduce([A, np.roll(A, 1, 0), np.roll(A, -1, 0)])
    a, z, r = f(S); i, j = np.floor(a).astype(int), np.clip(np.floor(z).astype(int), 0, 30); u, v = a - i, np.clip(z - j, 0, 1); lim = (A[i % 72, j] * (1 - u) + A[(i + 1) % 72, j] * u) * (1 - v) + (A[i % 72, j + 1] * (1 - u) + A[(i + 1) % 72, j + 1] * u) * v; k = np.where((lim > 0) & (S[..., 2] > 1.37), np.maximum(lim + gap, r) / np.maximum(r, 1e-6), 1); Q = S.copy(); Q[..., 0] = c[0] + (S[..., 0] - c[0]) * k; Q[..., 1] = c[1] + (S[..., 1] - c[1]) * k; return Q
