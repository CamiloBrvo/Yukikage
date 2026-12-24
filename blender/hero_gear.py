"""Bandages, belt, laced shoulder guard, iron gauntlet: dense shapes and painters of the hero."""
import math
import numpy as np
import human_lib as H, hero_kit as K, hero_cloth as HC, hero_shoulder as SH, hero_coat as CO
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, curve, project, noise, fbm, tube
from hero_kit import v2, fray, weave, rug
from hero_cloth import CL, BEIGE, BEIGE_D, BEIGE_F, RED, RED_D, RED_F, NAVY, NAVY_D, NAVY_F, PURPLE, fabric
TEAL, TEAL_D, TEAL_L, IRON, GOLD = (rgb(c) for c in ('1d5e60', '0d3236', '3d8a86', '23272d', '9a7a3c'))


# ---------------------------------------------------------------- bandages wound by hand
def turns(s, a, pitch, seed):
    """turn number and position 0..1 inside the turn; uneven overlap, never quite parallel"""
    g = np.random.default_rng(seed); p = g.uniform(0, 6, 4); t = s / pitch; t = t + .22 * np.sin(a + .9 * t + p[0]) + .10 * np.sin(2 * a - 1.7 * t + p[1]) + .10 * np.sin(1.3 * t + p[2]); k = np.floor(t); return k, t - k
def wrap_h(s, a, pitch, seed, th=.0030): k, f = turns(s, a, pitch, seed); return th * (1 - f) + .0011 * np.sin(k * 5.3 + a * 1.0) + .0006 * np.sin(a * 5 + k * 3) * f - .0014 * ss(.93, 1., f)
def wrap_paint(pitch, seed, slen, tint=1.):
    @v2
    def paint(q):
        a = q.c * TAU; k, f = turns(q.r * slen, a, pitch, seed); n = fbm(q.P, 26, 4); c = mix(BEIGE[None] * tint, BEIGE_F[None] * tint, np.clip(.35 + .4 * np.sin(k * 7.7) + .3 * n, 0, 1)); d = np.maximum(ss(.80, 1, f) * .8, ss(.14, 0, f) * .75) * np.clip(.65 + .6 * n, 0, 1); c = mix(c, BEIGE_D[None] * .62, d); c = mix(c, BEIGE_D[None], .35 * np.clip(fbm(q.P, 14, 7) + .1, 0, 1)); edge = (f > .90) & (np.sin(a * 160 + 5 * rug(a, 9, 3)) > .45 - .4 * ss(.9, 1, f)); c = mix(c, BEIGE_D[None] * .45, .45 * edge); w = weave(q.st, .0036, .00010); cr = .00035 * np.sin(a * 23 + 4 * np.sin(k * 3 + f * 2)) * np.clip(fbm(np.stack([a * 2, k * 3, a * 0], 1), 1, 3), 0, 1); return dict(col=np.clip(c * (1 + 600 * w)[:, None], 0, 1), h=w + cr, rough=.92, ao=1 - .45 * ss(.10, 0, f) - .25 * ss(.95, 1, f))
    return paint


def shin(calf, KN, AN, z0=.392, z1=.066):
    R, C_ = 150, 72; a = np.arange(C_) / C_ * TAU; rows = []; pitch = .033; L = z0 - z1
    for z in np.linspace(z0, z1, R): rx, ry, oy = calf(z); c = KN + (AN - KN) * (KN[2] - z) / (KN[2] - AN[2]); d = .0035 + wrap_h(np.full(C_, z0 - z), a, pitch, 11); rows.append(np.stack([c[0] + (rx + d) * np.sin(a), c[1] + oy - (ry + d) * np.cos(a), np.full(C_, z)], 1))
    w = lambda X: H.w_leg(X, knee=.05); p = K.grid(np.array(rows), CL, wrap_paint(pitch, 11, L), 27, 16, closed=True, w=w, isl='shin', crease=180, dens=.9); out = [p, p.mirror()]
    cloth = fabric(RED * .8, RED_D, RED_F, lambda q: fray(np.minimum(q.st[:, 1].max() - q.st[:, 1], .05), q.st[:, 0], .004, .01, 30, 5, fringe=.006), scale=14); b = np.arange(64) / 64 * TAU; g = [np.stack([.105 + (.060 + d + .0016 * np.sin(b * 7 + i)) * np.sin(b), .015 - (.067 + d + .0016 * np.sin(b * 7 + i)) * np.cos(b), np.full(64, z) + .003 * np.sin(b * 2)], 1) for i, (z, d) in enumerate(((.386, -.005), (.3835, .004), (.378, .0075), (.374, .0045), (.369, .0075), (.364, .004), (.361, -.005)))]; q = H.sheet(np.array(g)[:, ::4], CL, cloth, closed=True, w=w, isl='garter', crease=180); out += [q, q.mirror()]
    for e in (0, 1): q = spline([(.166, .005, .374), (.180, .000 + .014 * e, .345), (.179, -.008 + .028 * e, .288 + .02 * e)], 7); w_ = np.linspace(.004, .0105, 7)[:, None, None]; g = q[:, None] + w_ * np.array([[(0, -1, 0), (.25, -.3, 0), (.2, .3, 0), (0, 1, 0)]]); s = H.sheet(g, CL, cloth, th=.0018, w=w, out=V(.10, .01, .33), isl=f'gend{e}', crease=180); out += [s, s.mirror()]
    return out


def loose_end(path, wd, side_w, isl):
    """free end of a bandage"""
    q = spline(path, 9); T = unit(np.gradient(q, axis=0)); N = np.broadcast_to(V(0, -1, 0), T.shape); B = unit(np.cross(T, N)); t = np.linspace(0, 1, 9)[:, None]; k = np.linspace(-1, 1, 4); g = q[:, None] + (B * wd * (.8 + .3 * t))[:, None] * k[None, :, None] + (np.cross(B, T) * .003)[:, None] * np.cos(k * 3)[None, :, None]; return H.sheet(g, CL, fabric(BEIGE, BEIGE_D, BEIGE_F, lambda q: fray(q.st[:, 1].max() - q.st[:, 1], q.st[:, 0], .008, .02, 50, 3, fringe=.012), scale=16, pitch=.0036), th=.0015, w=side_w, out=q[:, None] + V(0, .05, 0), isl=isl, crease=180)


def forearm():
    """right forearm, from under the elbow to the hand"""
    R, C_ = 150, 64; S = np.linspace(.312, .552, R); prof = curve([(.31, .0472), (.35, .0485), (.40, .0432), (.46, .0350), (.52, .0285), (.555, .0290)]); a = np.arange(C_) / C_ * TAU; pitch = .029; h = wrap_h((S - S[0])[:, None] + 0 * a, a[None] + 0 * S[:, None], pitch, 23, .0032); G = _tube(S, prof(S)[:, :1] + h, a); p = K.grid(G, CL, wrap_paint(pitch, 23, S[-1] - S[0]), 27, 16, closed=True, w=lambda X: H.w_arm(X, True), isl='bandage', crease=180); p = p.mirror(); p.shared = False; return p


def _tube(S, r, a):
    C_ = np.array([H._arm_c(s) for s in S]); T = unit(np.gradient(C_, axis=0)); O = unit(H.OUT - T * (T @ H.OUT)[:, None]); Fd = np.cross(O, T); Fd *= np.sign((Fd @ H.FRONT).mean()); return C_[:, None] + O[:, None] * (r * np.cos(a))[..., None] + Fd[:, None] * (r * np.sin(a))[..., None]


def _cotton(q, c, h):
    """plain cotton at true scale on the bare sleeve: single threads, sun-bleached point of the shoulder, one sewn seam down the back, pale worn cuff"""
    u, v = q.st.T; p_ = .0040; w = np.sin(u / p_ * math.pi) * np.sin(v / p_ * math.pi); A_ = noise(np.stack([np.floor(u / p_) * 7.13, v * 9, u * 0], 1), 1, 7); B_ = noise(np.stack([np.floor(v / p_) * 5.37, u * 9, u * 0 + 9], 1), 1, 8); sl = B_ + (A_ - B_) * ss(-.45, .45, w); n = fbm(q.P, 17, 12); c = c * (1 + .06 * np.abs(w) + .16 * sl)[:, None]
    fd = ss(.52, .12, q.r + .10 * n) * ss(-.35, .55, np.cos((q.c - .02) * TAU)); cr = np.clip(q.cav, 0, 1); c = mix(c, NAVY_F[None] * V(1.12, 1.10, 1.02) * (1 + .12 * sl)[:, None], np.clip(.62 * fd * (.65 + .8 * np.clip(n, -.4, .6)) + .34 * cr, 0, .75)); c = mix(c, NAVY_D[None], .50 * np.clip(-q.cav, 0, 1))
    d = (q.c - .70) * u.max(); g = bump(d, 0, .0012); st = bump(np.abs(d), .0044, .0007) * (np.sin(v * TAU / .0085) > -.1); c = mix(c * (1 - .55 * g)[:, None], NAVY_F[None] * 1.3, .5 * st); e = v.max() - v; c = mix(c, NAVY_F[None] * 1.35, .50 * ss(.020, .004, e) * np.clip(.5 + .8 * rug(u, 230, 9, 2), 0, 1)); return c, h + .00012 * np.abs(w) + .00014 * sl - .0007 * g + .0003 * st


def sleeve(side, rows, gap=0.):
    """kimono sleeve: soft rings and diagonal pulls; ragged, rolled opening"""
    R, C_ = 90, 72; k = np.asarray(rows, float); S = np.linspace(k[0, 0], k[-1, 0], R); r = np.interp(S, k[:, 0], k[:, 1])[:, None]; a = np.arange(C_) / C_ * TAU; s = S[:, None]; sd = 3 if side == 'L' else 8; ph = s * 60 + 1.6 * np.sin(a + 1) + 1.2 * np.sin(2 * a + s * 22 + sd); f = (np.abs(np.sin(ph * .5)) ** .7 - .6) * .0080 * ss(.0, .06, s - k[0, 0]) * (.45 + .55 * np.cos(a - 2.5) ** 2) + .0022 * np.sin(a * 5 - s * 60 + sd) - .0095 * ss(.02, .11, s) * np.maximum(-np.cos(a), 0) ** 1.5; f = f * ss(k[-1, 0] + .002, k[-1, 0] - .03, s)
    f = f * ss(-.03, .03, s)
    if side == 'R':                                                                # cloth pushed together: three folds that fan out from the armpit, three crossed ones above the bend of the elbow (angle: 0 outside, 90 front, 270 back)
        for s0, tilt, dg, A, w_ in ((.040, .030, 215, .0062, .0085), (.072, .034, 235, .0066, .0095), (.106, .026, 205, .0050, .0090), (.158, -.016, 270, .0048, .0080), (.182, .014, 95, .0060, .0075), (.205, -.012, 250, .0056, .0070)): b = a - math.radians(dg); d = s - s0 + tilt * (1 - np.cos(b)); f = f + A * (np.exp(-(d / w_) ** 2) - .55 * np.exp(-((d - 1.7 * w_) / (.9 * w_)) ** 2)) * (.5 + .5 * np.cos(b)) ** 1.2 * ss(k[-1, 0], k[-1, 0] - .022, s)
    G = _tube(S, r + f, a); ed = (lambda q: CO.ripped(q.st[:, 1].max() - q.st[:, 1], q.st[:, 0], 12, .003, .016, 45., .004)) if side == 'R' else None; p = K.grid(G, CL, fabric(NAVY, NAVY_D, NAVY_F, ed, _cotton) if side == 'R' else fabric(NAVY, NAVY_D, NAVY_F, ed), 27 if side == 'R' else 13, 20 if side == 'R' else 14, closed=True, th=.003, hem=2 if side == 'R' else 0, w=lambda X: SH.w_sh(X, True), isl='sleeve' + side, caps=(True, False), crease=180, dens=.8 if side == 'R' else .4)
    if side == 'R': p = p.mirror(); p.shared = False
    return p


# ---------------------------------------------------------------- belt
def obi(ring):
    """dark wide belt with crushed folds, under a twisted pale sash"""
    n, m = 144, 48; a = np.arange(n) / n * TAU; t = np.linspace(0, 1, m); z = np.linspace(.948, 1.076, m); fo = np.array([.0052 * (np.abs(np.sin(math.pi * (3.3 * t_ + .30 * np.sin(a * 2 + 1) + .16 * np.sin(a * 5 + 4 * t_)))) ** .6 - .4) + .0014 * np.sin(a * 17 + t_ * 9) for t_ in t]); o = .0315 + .004 * np.sin(np.clip(t, 0, 1) * math.pi)[:, None] ** .5 + fo; o[0] = o[-1] = .020; G = ring(z, o, n); G[..., 2] += .007 * np.sin(a - .6)
    base, dk, fd = rgb('26242f'), rgb('111016'), rgb('4a4552')
    def ex(q, c, h): u, v = q.st.T; d = np.abs(((u / .022 + .5 * (np.floor(v / .019) % 2)) % 1) - .5) * .022 + np.abs((v / .019) % 1 - .5) * .019; return mix(c, rgb('5c4c34')[None], .38 * ss(.0062, .0042, d) * np.clip(.4 + fbm(q.P, 30, 2), 0, 1)), h
    out = [K.grid(G, CL, fabric(base, dk, fd, None, ex, scale=12, cavk=1.2), 12, 38, closed=True, w=H.w_torso, isl='obi', crease=180, dens=.9)]
    m = 26; t = np.linspace(0, 1, m); z = np.linspace(.988, 1.026, m); fo = np.array([.0036 * (np.abs(np.sin(math.pi * (2.2 * t_ + a * 2.5 / TAU * 2 + .2 * np.sin(a * 4)))) ** .7 - .3) for t_ in t]); o = .0360 + .0085 * np.sin(t * math.pi)[:, None] ** .5 + fo; o[0] = o[-1] = .030; G = ring(z, o, n); G[..., 2] += .012 * np.sin(a + .9); out.append(K.grid(G, CL, fabric(BEIGE * .92, BEIGE_D, BEIGE_F, scale=14, cavk=1.2), 7, 40, closed=True, w=H.w_torso, isl='sash', crease=180, dens=.9))
    c0 = V(-.066, -.160, 1.003); kp = fabric(BEIGE * .92, BEIGE_D, BEIGE_F, scale=20); tw = lambda t_, an: 1 + .10 * np.sin(an * 3 + t_ * 9); out.append(tube([(*(c0 + V(-.019, .006, .004)), .004), (*(c0 + V(-.012, -.003, .003)), .013, .014), (*(c0 + V(-.002, -.008, 0)), .0155, .0175), (*(c0 + V(.008, -.005, -.002)), .014, .016), (*(c0 + V(.018, .004, -.004)), .004)], 12, CL, kp, rad=tw, w=lambda X: H.one(X, 'hips'), isl='knot2', crease=180)); w = lambda X: H.w_coat(X, .15)
    for sx, L, e in ((-.034, .165, 0), (.010, .225, 1)):
        q = spline([c0 + V(0, -.004, -.004), c0 + V(sx * .4, -.017, -L * .3), c0 + V(sx * .8, -.022, -L * .65), c0 + V(sx, -.026 - .004 * e, -L)], 14); k = np.linspace(-1, 1, 6); wd = np.interp(np.linspace(0, 1, 14), [0, .3, 1], [.007, .017, .024]); G = q[:, None] + wd[:, None, None] * (k[None, :, None] * V(1, .15, .08)) + V(0, -1, 0) * (.0055 * np.cos(k * 5.5 + e + np.linspace(0, 1.5, 14)[:, None]))[..., None]; out.append(H.sheet(G, CL, fabric(BEIGE * .92, BEIGE_D, BEIGE_F, lambda q: fray(np.minimum(q.st[:, 1].max() - q.st[:, 1], .5), q.st[:, 0], .010, .035, 40, 21, fringe=.016, bigf=16.), scale=18), th=.0018, w=w, out=V(0, .05, .9), isl=f'end{e}', crease=180))
    return out


# ---------------------------------------------------------------- shoulder guard
def sode():
    """lacquered scales laced in six rows, left arm. Chipped edges show the iron, the laces have loosened, one is missing"""
    out = []; n = 23; al = np.radians(np.linspace(-148, 112, n)); hug = .0105 * ss(math.radians(78), math.radians(135), np.abs(al)); KN_ = 6; O, Fd, T = H.OUT, H.FRONT, H.D
    def w(X):
        """the rows hang from the shoulder: each lower one follows the arm a little less, most of all on its two edges, so that they drop and close around the arm when it lifts"""
        W = SH.w_sh(X, True); s, o = H.arm_s(X); row = np.clip(np.floor((s - .008) / .0345), 0, 5) / 5; lag = (.45 * ss(.03, .23, s) + .55 * row) * (.035 + .050 * ss(.050, -.035, o)); k = lag * W[:, H.BI['upperarm_L']]; W[:, H.BI['upperarm_L']] -= k; W[:, H.BI['clavicle_L']] += k; f = .75 * W[:, H.BI['forearm_L']]; W[:, H.BI['forearm_L']] -= f; W[:, H.BI['upperarm_L']] += f; return W
    def plate(row):
        @v2
        def paint(q):
            u, v = q.st.T; um, vm = u.max(), v.max(); s = v / vm; cn = 25; x = u / um * cn; ci = np.floor(x); f = x - ci; g = np.random.default_rng(row); j = g.uniform(-1, 1, cn + 2)[np.clip(ci.astype(int), 0, cn)]
            sc = 1 - np.abs(f - .5) * 2; groove = ss(.16, .02, sc); hh = .0011 * np.sqrt(np.clip(sc, 0, 1)) + .0003 * j; n1 = fbm(q.P, 45, row); c = mix(TEAL[None] * (1 + .16 * j)[:, None], TEAL_D[None], np.clip(.45 - .45 * s + .30 * n1, 0, 1)); c = mix(c, TEAL_L[None], .38 * ss(.45, .9, s) * np.clip(.5 + n1, 0, 1) * sc)
            # brocade: small gold-green flecks painted in the lacquer
            fl = noise(np.stack([u * 210, v * 210, u * 0 + row], 1), 1, 3); c = mix(c, (TEAL_L * V(1.25, 1.1, .7))[None], .30 * ss(.52, .70, fl)); c = mix(c, TEAL_D[None] * .5, groove * .8); lip = ss(.0050, .0036, vm - v); c = mix(c, GOLD[None] * (.75 + .3 * n1)[:, None], lip * .75)
            wear = ss(.62, .80, noise(q.P, 150, 7 + row) * .5 + .5 * fbm(q.P, 40, 8) + .55 * ss(.008, .0, vm - v) + .35 * ss(.004, 0, v) + .30 * ss(.02, 0, np.minimum(u, um - u))); c = mix(c, IRON[None] * (1.1 + .5 * n1)[:, None], wear); ch = wear * ss(.95, .70, wear); c = mix(c, rgb('6e7a80')[None], ch * .5)
            # laces: pairs of cords over the joint, every third scale
            lx = (x / 3) % 1; li = np.floor(x / 3).astype(int); miss = (li == (2 if row == 3 else 99)); off = .012 * g.uniform(-1, 1, 12)[np.clip(li, 0, 11)]; lc = np.minimum(np.abs(lx - .5 - .085 - off), np.abs(lx - .5 + .085 - off)) * 3 * um / cn; la = ss(.0024, .0017, lc) * (s < .60 + .05 * g.uniform(-1, 1, 12)[np.clip(li, 0, 11)]) * ~miss; br = .8 + .35 * np.sin(v * TAU / .0034 + lc * 900); c = mix(c, (PURPLE * V(1.25, 1.0, .95))[None] * br[:, None], la); hh = hh * (1 - la) + la * (.0016 + .0003 * br); hole = (np.hypot(lc, (s - .66) * vm) < .0014); c = mix(c, rgb('0b0c0f')[None], hole * .9)
            return dict(col=np.clip(c, 0, 1), h=hh - .0008 * groove - .0004 * wear, rough=np.clip(.52 + .18 * n1 + .45 * la + .05 * wear, .3, .95), metal=.35 * wear * (1 - la) + .3 * lip * (1 - la), ao=1 - .5 * groove - .4 * ss(.18, 0, s))
        return paint
    for i in range(KN_):
        s0 = .012 + i * .0345; s1 = s0 + .0475; R0 = .0735 - .0019 * i + .0012 * math.sin(i * 2.3); rows = []; tl = .003 * math.sin(i * 4.1)
        for t, dr in ((0, -.0035), (.10, .0008), (.38, .0030), (.70, .0055), (.93, .0080), (1, .0078)): R = R0 + dr; s = s0 + (s1 - s0) * t; c = H._arm_c(s); rows.append(c + (O[None] * np.cos(al)[:, None] + Fd[None] * np.sin(al)[:, None]) * (R - hug * (1 + .10 * i))[:, None] + T[None] * (.010 * (np.cos(al) * .5 + .2) + tl * np.sin(al))[:, None])
        out.append(H.sheet(np.array(rows), CL, plate(i), th=.0038, hem=1, w=w, out=lambda P: np.array([H._arm_c(s0 + (s1 - s0) * .5)]), isl=f'sode{i}', crease=60, dens=1.35))
    cord = v2(lambda q: dict(col=np.clip(PURPLE[None] * (1. + .35 * np.sin(q.st[:, 0] * TAU / .012 + q.st[:, 1] * TAU / .006))[:, None], 0, 1), h=.0005 * np.sin(q.st[:, 0] * TAU / .012 + q.st[:, 1] * TAU / .006), rough=.85)); s = .012 + KN_ * .0345 + .013; c = H._arm_c(s) + T * .004; pts = c + (O[None] * np.cos(al)[:, None] + Fd[None] * np.sin(al)[:, None]) * (.0722 - hug * 1.5)[:, None] + T[None] * (.010 * (np.cos(al) * .5 + .2))[:, None]; out.append(tube(np.c_[pts, np.full(n, .0055)], 7, CL, cord, up=T, w=w, isl='sodehem', crease=180))
    # padded lining: closes the armour from the inside, so that a raised arm never shows an empty tube; it narrows onto the sleeve at the bottom
    ph = np.arange(18) / 18 * TAU; inn = np.clip(np.cos(ph + math.radians(18)), -1, 1); lin = v2(lambda q: dict(col=np.clip(rgb('1a1d27')[None] * (1 + .22 * fbm(q.P, 40, 3) + .10 * np.sign(np.sin(q.st[:, 0] * TAU / .018)))[:, None], 0, 1), h=.0010 * np.abs(np.sin(q.st[:, 0] * TAU / .036)), rough=.95)); rows = []
    for s, ro, ri_ in ((.020, .0640, .0555), (.060, .0705, .0575), (.120, .0700, .0580), (.180, .0670, .0575), (.216, .0655, .0570), (.228, .0610, .0560), (.231, .0545, .0540)): rr = ri_ + (ro - ri_) * ss(-.45, .35, inn); rows.append(H._arm_c(s) + (O[None] * np.cos(ph)[:, None] + Fd[None] * np.sin(ph)[:, None]) * rr[:, None] + T[None] * (.006 * np.cos(ph))[:, None])
    out.append(H.sheet(np.array(rows), CL, lin, closed=True, w=w, isl='sodelin', crease=180, dens=.5))
    # leather strap round the bare side of the arm, with its knot: it holds the armour to the sleeve
    lea = v2(lambda q: dict(col=np.clip(rgb('4a3224')[None] * (1 + .25 * fbm(q.P, 60, 3))[:, None], 0, 1), rough=.62)); 
    for s_, ra, hw, nm in ((.190, .0760, .0090, 'strap'), (.098, .0775, .0075, 'strap2')):     # two of them, from edge to edge of the guard, pressed into the sleeve
        b = np.linspace(math.radians(100), math.radians(222), 14); c = H._arm_c(s_); rad = np.interp(b, [b[0], math.radians(122), math.radians(200), b[-1]], [ra, .0610, .0610, ra]); up_ = [c + T * d + (O[None] * np.cos(b)[:, None] + Fd[None] * np.sin(b)[:, None]) * (rad + e)[:, None] for d, e in ((-hw - .0015, -.004), (-hw, .0022), (hw, .0022), (hw + .0015, -.004))]; out.append(H.sheet(np.array(up_), CL, lea, w=w, out=lambda P, c=c: np.broadcast_to(c, P.shape), isl=nm, crease=40, dens=.8))
        q = math.radians(150); C0_ = c + (O * math.cos(q) + Fd * math.sin(q)) * .0640; n_ = O * math.cos(q) + Fd * math.sin(q); s1 = np.cross(n_, T); k = np.arange(9) / 8 * TAU; out.append(tube(np.c_[C0_ + (T[None] * np.cos(k)[:, None] * (hw + .0030) + s1[None] * np.sin(k)[:, None] * .0085), np.full(9, .0017)], 5, 'metal_dark', up=n_, w=w, tint=1.5))                                                    # iron buckle
    for s, R in ((.060, .0620),): b = np.linspace(math.radians(95), math.radians(265), 12); c = H._arm_c(s); pts = c + (O[None] * np.cos(b)[:, None] + Fd[None] * np.sin(b)[:, None]) * np.interp(b, [b[0], math.pi, b[-1]], [.076, R, .076])[:, None]; out.append(tube(np.c_[pts, np.full(12, .0040)], 5, CL, cord, up=T, w=w, isl='sodecord', crease=180))
    return out


def elbow():
    """left elbow: padded linen, crushed into folds in the bend, stretched over a pointed olecranon, dirty in the creases"""
    R, C_ = 84, 64; S = np.linspace(.205, .336, R); a = np.arange(C_) / C_ * TAU; s = S[:, None]; r = np.interp(S, [.205, .235, .262, .285, .310, .336], [.0480, .0490, .0470, .0460, .0465, .0460])[:, None]; inn = np.clip(np.sin(a), 0, 1) ** .8; back = np.clip(-np.sin(a), 0, 1)
    ph = (s - .232) / .0155 + .55 * np.cos(a * 1. + .4) + .22 * np.sin(3 * a + 1); f = (np.abs(np.sin(ph * math.pi)) ** .6 - .55) * .0098 * inn * ss(.222, .236, s) * ss(.306, .292, s); f = f + (np.abs(np.sin((s - .21) * 105 + 1.8 * np.sin(a + 2.2))) ** .7 - .6) * .0034 * (1 - inn) * (1 - .8 * np.exp(-((s - .277) / .016) ** 2) * back)
    f = f + .0125 * np.exp(-((s - .278) / .017) ** 2 - (np.where(np.abs(a + math.pi / 2) < math.pi, a + math.pi / 2, a - 1.5 * math.pi) / .42) ** 2) - .0022 * np.sin(np.clip((s - .23) / .1, 0, 1) * math.pi) * np.abs(np.cos(a)) ** 3
    def ex(q, c, h): d = np.clip(-q.cav, 0, 1); n = fbm(q.P, 24, 4); c = c * (.80 + .10 * n)[:, None]; return mix(c, BEIGE_D[None] * .50, np.clip(.75 * d + .40 * np.clip(n + .1, 0, 1), 0, .85)), h
    return K.grid(_tube(S, r + f, a), CL, fabric(BEIGE * .92, BEIGE_D, BEIGE_F, None, ex, scale=16, cavk=1.4, pitch=.0036), 19, 19, closed=True, w=lambda X: H.w_arm(X, True, elbow=.038), isl='elbowcloth', crease=180, dens=1.)


# ---------------------------------------------------------------- iron
def iron(edge=.0045, line=.70, seed=0, tone='343a42'):
    """oiled iron: black in the joints, bright on the ridges and lips, two engraved lines, fine scratches"""
    t = rgb(tone)
    @v2
    def paint(q):
        u, v = q.st.T; vm = v.max(); n = fbm(q.P, 40, 3 + seed); c = t[None] * (1 + .35 * n)[:, None]; lip = ss(edge, edge * .3, vm - v); sc = ss(.80, .93, noise(np.stack([u * 40 + v * 500, v * 60 - u * 700, u * 0 + seed], 1), 1, 4)); c = mix(c, rgb('98a1a8')[None], np.clip(lip * (.55 + .6 * noise(q.P, 230, 4)) + .35 * sc, 0, .85)); en = np.maximum(bump(v, vm * line, .0008), bump(v, vm * line - .0042, .0008)); joint = ss(.009, .001, v); c = mix(c, rgb('0c0e11')[None], np.clip(.85 * en + .85 * joint, 0, 1)); rust = ss(.35, .75, fbm(q.P, 75, 9 + seed)) * (1 - lip); c = mix(c, rgb('3b2a22')[None], .35 * rust); return dict(col=np.clip(c, 0, 1), h=-.0005 * en - .0001 * sc + .00025 * n * .3, rough=np.clip(.54 + .18 * n + .25 * rust - .14 * lip, .30, .95), metal=.42 - .2 * rust + .3 * lip, ao=1 - .6 * joint - .3 * en)
    return paint


@v2
def mail(q):
    """dark leather glove covered with fine rings"""
    u, v = q.st.T; r = np.sin(u * TAU / .0034) * np.sin(v * TAU / .0034 + (np.floor(u / .0034) % 2) * math.pi); n = fbm(q.P, 60, 3); c = mix(rgb('17181c')[None] * (1 + .4 * n)[:, None], rgb('5b636b')[None], .55 * ss(.35, .9, r)); return dict(col=np.clip(c, 0, 1), h=.00025 * r, rough=.60 + .15 * n, metal=.25 * ss(.3, .9, r))
