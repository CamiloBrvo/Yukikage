"""Shared pieces of the new places (sites_*.py), on top of the kit of the houses: dry stone walls with a curved batter, rustic board and bark roofs, steep gassho thatch, castle walls,
heavy doors, ropes with paper streamers, field stones, water. Same space: Blender Z up, front = -y (engine local +z), x to the right seen from the front."""
import math
import numpy as np
import arch_houses_kit as K, arch_houses_roof as RF
from arch_houses_kit import *
from arch_houses_roof import *
from arch_houses_props import *
from arch_houses_detail import *
from arch_houses_country import log, marumado, drift, finial

WSTONE = 'skin_wet_stone'      # stone under or beside hot water: of the names the engine knows, only skin_* gives an opaque surface that takes neither snow dusting nor snow drifts, and it shines a little
C.SHARED.update({'water_hot': ('2f7478', 2), 'water_run': ('39617c', 2), 'glass_water_hot': ('1a4338', 2), WSTONE: ('5d625f', 2), 'glass_water_run': ('5f8a96', 2)})      # plain named materials, only in the memory of this script; the engine may recognise the names
ROCK, WD, WL, WR, PWH, SN = 'rock_a', 'wood_dark', 'wood_light', 'wood_red', 'plaster_white', 'snow_cap'
GREY = np.array((1.72, 1.66, 1.58)); MOSS = np.array((1.12, 1.24, .96)); WORN = (1.35, 1.2, 1.05); SILVER = (1.5, 1.45, 1.42); SOOT = (.42, .4, .4)
CASTLE = (1.06, 1.05, 1.03); ICE = (.60, .80, 1.02)


class pitch:
    """wider or narrower tile rows for a while"""
    def __init__(s, p): s.p = p
    def __enter__(s): s.k = RF.PITCH; RF.PITCH = s.p * (1.4 if S.mid else 1)
    def __exit__(s, *a): RF.PITCH = s.k


class coarse:
    """the lighter mesh of the middle distance, for parts nobody sees from near"""
    def __init__(s, on=True): s.on = on
    def __enter__(s): s.k = S.mid; S.mid = S.mid or s.on
    def __exit__(s, *a): S.mid = s.k


# ------------------------------------------------------------------------------------------------ stone
def rock(p, r, sq=(1, 1, .7), seed=0, tint=GREY, mat=ROCK, n=9, snow=0., rz=0.):
    """one weathered stone; p = centre of its foot"""
    g = rnd('rock', *p, r, seed); n = n if not S.lod else 5; m = max(4, n * 2 // 3) if not S.lod else 3; a = np.arange(n) / n * 2 * math.pi + rz; b = np.linspace(-.42 * math.pi, .5 * math.pi, m + 1); ph = g.random(8) * 6.283
    X, Y, ZZ = np.cos(b)[:, None] * np.cos(a), np.cos(b)[:, None] * np.sin(a), np.repeat(np.sin(b)[:, None], n, 1); k = 1 + .13 * np.sin(X * 2.6 + ph[0]) * np.sin(Y * 2.9 + ph[1]) + .11 * np.sin(ZZ * 3.4 + X * 1.7 + ph[2]) + .07 * np.sin(X * 5 + Y * 4 + ph[3])
    P = np.stack([X * k * r * sq[0], Y * k * r * sq[1], (ZZ * k + .75) * r * sq[2]], -1) + A(*p); grid(mat, P, wrap=True, sm=38, tint=np.asarray(tint) * (.82 + .36 * g.random()))
    if snow:
        i = max(1, round(m * .64)); Q = P[i:].copy(); c = A(*p); w = np.linspace(1, 0, len(Q)) ** .5; Q[..., :2] = c[:2] + (Q[..., :2] - c[:2]) * (1.0 + .06 * w[:, None, None]); lift = snow * (1 - w * .86); lift[0] = -.02; Q[..., 2] += lift[:, None]; grid(SN, Q, wrap=True, sm=80, ao=.6)


def courses(H, seed=5, h0=.82, h1=.5):
    g = np.random.default_rng(seed); z = [0.]
    while z[-1] < H - h1 * .7: z.append(z[-1] + (h0 + (h1 - h0) * z[-1] / H) * (.8 + .4 * g.random()))
    z = np.array(z); return z * H / z[-1]


def shift(i): return .34 * math.sin(i * 2.399 + .7)       # where a course ends: the same for every piece, so that pieces interlock
PH = [0.]
def seam(i, x, last): return np.zeros_like(x) if i == 0 or i == last else .085 * np.sin((x + PH[0]) * math.pi / 2 + i * 1.9) + .07 * np.sin((x + PH[0]) * math.pi + i * 3.1) + .035 * np.sin((x + PH[0]) * math.pi * 2 + i * 5.3)      # period 4 m


class Batter:
    """curved batter (ogi no kobai): how far the face stands out at height z"""
    def __init__(s, H, o, k=1.5): s.H, s.o, s.k = H, o, k
    def __call__(s, z): return s.o * np.clip(1 - np.asarray(z, float) / s.H, 0, 1) ** s.k
    def d(s, z): return -s.o * s.k / s.H * np.clip(1 - np.asarray(z, float) / s.H, 1e-4, 1) ** (s.k - 1)


def ishi(xa, xb, bat, zs, seed=0, ql=False, qr=False, holes=(), w=(.7, 1.5), relief=.075, tint=GREY, snow=.16, below=.6, moss=.35, top=None, mat=ROCK, ph=0.):
    """dry stone face in the front frame: top edge on y = 0, foot at y = -bat(0). xa, xb: numbers, or functions of z. ql, qr: leave room for corner stones. holes: (x0, x1, z0, z1). top: function of x, stones above it are left out"""
    PH[0] = ph; f = lambda v: v if callable(v) else (lambda z: np.zeros_like(np.asarray(z, float)) + v)
    fa, fb = f(xa), f(xb); H = zs[-1]
    if S.lod:
        zz = np.linspace(0, H, 5); zz = np.r_[-below, zz]; xs = [np.linspace(float(fa(max(z, 0))), float(fb(max(z, 0))), 2 if top is None else 9) for z in zz]; G = np.stack([np.stack([x, np.full(len(x), -float(bat(max(z, 0)))), np.full(len(x), z)], -1) for x, z in zip(xs, zz)])
        if top is not None: G[..., 2] = np.minimum(G[..., 2], top(G[..., 0]))
        s_ = np.r_[0, np.cumsum(np.hypot(np.diff(zz), np.diff([float(bat(max(z, 0))) for z in zz])))]; grid('stone_block', G, np.stack([G[..., 0], np.repeat(s_[:, None], G.shape[1], 1)], -1) * .52, tint=np.array([[(.5 + .22 * min(1, max(z, 0) / 2.5)) * np.array((.94, .98, 1.03))] * G.shape[1] for z in zz])); return
    V, T, tn, led, nv = [], [], [], [], 0; g = np.random.default_rng(zlib.crc32(repr((seed, 'ishi', len(zs))).encode())); last = len(zs) - 1; e = np.array([0, .13, .87, 1.]); far = S.mid; IDX = [0, 3, 15, 12, 5, 6, 10, 9]
    for i in range(last):
        zm = (zs[i] + zs[i + 1]) / 2; hh = zs[i + 1] - zs[i]; a, b = float(fa(zm)), float(fb(zm)); a += quo(i, 0) if ql else shift(i); b -= quo(i, 1) if qr else -shift(i); segs = [(a, b)]
        for h in holes:
            if h[2] < zs[i + 1] - .12 and h[3] > zs[i] + .12: segs = [q for (c, d) in segs for q in ((c, min(d, h[0])), (max(c, h[1]), d)) if q[1] - q[0] > .12]
        for a, b in segs:
            cut = [a]
            while b - cut[-1] > w[1]: cut.append(cut[-1] + min((w[0] + (w[1] - w[0]) * g.random() ** 1.3) * (.75 + .5 * hh), b - cut[-1] - w[0] * .55))
            cut.append(b); sl = [0.] + [(g.random() - .5) * .62 for _ in cut[1:-1]] + [0.]
            for j in range(len(cut) - 1):
                c, d = cut[j], cut[j + 1]
                if top is not None and zs[i + 1] - .1 > min(top(c), top(d)): continue
                parts = [(0., 1.)] if not (d - c < 1.05 and hh > .55 and g.random() < .3) else [(0., .55), (.55, 1.)]       # a big gap filled with two small stones
                for v0, v1 in parts:
                    u, v = np.meshgrid(e, v0 + (v1 - v0) * e); x = (c + sl[j] * (v - .5) * hh) * (1 - u) + (d + sl[j + 1] * (v - .5) * hh) * u; lo, hi = zs[i] + seam(i, x, last), zs[i + 1] + seam(i + 1, x, last); z = lo + (hi - lo) * v; inn = (np.minimum(u, 1 - u) > .05) & (np.minimum(v - v0, v1 - v) > .02)
                    r = g.random(6); bul = .015 + .05 * r[0]; q = np.where(inn, bul + (u - .5) * (r[1] - .5) * .09 + ((v - v0) / (v1 - v0) - .5) * (r[2] - .5) * .07 + .02 * (np.random.default_rng(int(r[3] * 1e6)).random((4, 4)) - .5), -relief); o = bat.d(z); L = np.sqrt(1 + o * o); P = np.stack([x, -bat(z) - q / L, z - q * o / L], -1)
                    if far: P = P.reshape(-1, 3)[IDX]; T += [(nv + a_, nv + b_, nv + c_) for a_, b_, c_ in ((4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7))]
                    else:
                        for k in range(3):
                            for l in range(3): m = nv + k * 4 + l; T += [(m, m + 1, m + 5), (m, m + 5, m + 4)]
                    s_ = tint * (.6 + .62 * r[4]) * (1 + (r[5] - .5) * np.array((.14, .02, -.12))); s_ = s_ * (1 - moss * np.exp(-zm / 1.1) * .6) if r[1] > .3 else s_ * (MOSS / 1.2) ** (moss * 1.6 * math.exp(-zm / 4)); V.append(P.reshape(-1, 3)); tn += [s_] * (8 if far else 16); nv += 8 if far else 16
                    if snow and r[3] < snow and v1 == 1. and d - c > .5: led.append((c + .06 + .3 * r[2] * (d - c), d - .06 - .3 * r[4] * (d - c), float(hi[3, 1]), bul))
    V = np.concatenate(V); add(mat, V, np.array(T), sm=48, tint=np.array(tn))
    zz = np.linspace(0, H, 6); G = np.stack([np.stack([[float(fa(z)) - .3 * (not ql), -float(bat(z)) + relief + .03, z], [float(fb(z)) + .3 * (not qr), -float(bat(z)) + relief + .03, z]]) for z in zz])
    if not holes and top is None: grid(mat, G, tint=.35, ao=.2)
    if below and top is None: box(float(fa(0)), float(fb(0)), -bat(0) + .02, -bat(0) + .5, -below, .1, mat, ch=0, tint=tint * .6)
    for a, b, z, bl in led: y = -float(bat(z)); loaf([(a, y - bl - .01, z - .035), ((a + b) / 2, y - bl, z - .03), (b, y - bl - .01, z - .035)], .15, .085, seed=a + z, over=.02, step=.16, uneven=.7)


def quo(i, side): return (1.62, .82)[(i + side) % 2] * (1 + .12 * math.sin(i * 1.7 + side))


def quoins(bat, zs, tint=GREY, relief=.075, mat=ROCK, seed=0):
    """long corner stones laid alternately (sangi-zumi): outer top corner at the origin, faces towards -y and +x"""
    if S.lod: return
    last = len(zs) - 1; g = np.random.default_rng(77 + seed)
    for i in range(last):
        f, sd = quo(i, 1), quo(i, 0); z0, z1 = zs[i], zs[i + 1]; vz = [z0, z0 + .07, z1 - .07, z1]; bul = .05 + .03 * g.random(); R = []
        for k, z in enumerate(vz):
            o = float(bat(z)); q = -relief if k in (0, 3) else bul; c = A(o, -o, z); ch = .05
            R.append([c + A(-f, relief, 0), c + A(-f + .08, -q, 0), c + A(-ch, -q, 0), c + A(q, ch, 0), c + A(q, sd - .08, 0), c + A(-relief, sd, 0)])
        grid(mat, np.array(R), sm=30, tint=tint * (.85 + .4 * g.random()))


def tower(hx, hy, bat, zs, seed=0, holes=(), **k):
    """stone base with four faces, top half sizes hx, hy. holes are cut in the front"""
    for q in range(4):
        w, d = (hx, hy) if q % 2 == 0 else (hy, hx)
        with at((0, 0, 0), rz=90 * q):
            with at((0, -d, 0)): ishi(lambda z: -w - bat(z), lambda z: w + bat(z), bat, zs, seed + q, True, True, holes if q == 0 else (), **k)
            with at((w, -d, 0)): quoins(bat, zs, seed=seed + q, tint=k.get('tint', GREY))


def cface(x0, x1, bat, H, back, n=4, below=.6):
    """collision of a battered wall piece: prisms from the face to y = back"""
    z = np.linspace(0, H, n + 1)
    for a, b in zip(z, z[1:]): oa, ob = float(bat(a)), float(bat(b)); aa = a - below * (a == 0); cprism([(x0, -oa, aa), (x1, -oa, aa), (x1, back, aa), (x0, back, aa)], [(x0, -ob, b), (x1, -ob, b), (x1, back, b), (x0, back, b)])


def footing(x0, x1, y0, y1, z, n=.55, seed=0, col=True, depth=.6):
    """row of natural stones under a rustic building"""
    box(x0 + .08, x1 - .08, y0 + .08, y1 - .08, -depth, z - .03, ROCK, ch=0, tint=.55)
    if col: cbox(x0, x1, y0, y1, -depth, z)
    if S.lod: return
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        L = math.dist(a, b); k = max(2, round(L / n))
        for i in range(k): t = (i + .5) / k; g = rnd('ft', a, i, seed); h = (z + .22) * (.86 + .12 * g.random()); rock((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z - .02 - h), n * .56, (1, .8, h / (n * .56) / 1.72), seed + i, n=7, tint=GREY * .85)


# ------------------------------------------------------------------------------------------------ rustic roofs
def rustic(s, over, mat=WD, tint=SILVER, board=.32, line=.16, T=.2, poles=(.25, .6), stones=.9, raf=.5, slides=(), under=.09, ice=5, col=True, soffit=True, dmax=None):
    """a Slope covered with long boards or strips of bark, held by poles and stones, under heavy snow"""
    D = dmax or s.D; n = max(3, round(2 * s.w / board)) if not S.lod else 2; w = 2 * s.w / n; sl = s.snow(line, T, dmax=D, slides=slides, bump=0, cs=2, lip=.05)
    dn = float(np.max(sl(np.linspace(-s.w, s.w, 40)))) + .3 if not S.lod else D; dn = min(D, dn)
    for i in range(n):
        g = rnd('rb', s.w, i, s.seed); x0, x1 = -s.w + i * w + .004, -s.w + (i + 1) * w - .004; d0 = -.05 - .07 * g.random() * (not S.lod); up = .008 + .02 * (i % 2); d = np.linspace(d0, dn, 2 if S.lod else max(2, round(dn / .6)) + 1); L, R = s.pts(np.full(len(d), x0), d, up), s.pts(np.full(len(d), x1), d, up); G = np.stack([L, R], 1); tn = np.asarray(tint) * (.72 + .5 * g.random()) * (1 if S.lod else 1.)
        grid(mat, G, np.stack([np.repeat(d[:, None], 2, 1) + g.random() * 2, np.array([[0, w]] * len(d)) + g.random()], -1), tint=tn); e = G[:1]; grid(mat, np.concatenate([e - Z * .05, e]), tint=tn * .8)
        if not S.lod: grid(mat, np.stack([L - Z * .05, L], 1), flip=False, tint=tn * .6)
    if soffit: s.soffit(D, mat=mat, tint=np.multiply(tint, .62), up=-.05)
    if not S.lod:
        xs = np.linspace(-s.w + .22, s.w - .22, max(2, round(2 * s.w / raf)) + 1)
        for x in xs: m = min(over + .2, D); P = s.pts(np.array([x, x]), np.array([.05, m]), -.05 - under / 2); rod(P[0], P[1], under / 2, WD, n=6, tint=1.25)
        for f in poles:
            d = f * D
            if d > float(np.mean(sl(np.zeros(1)))) + .25 and f < .9: continue
            P = s.pts(np.linspace(-s.w + .05, s.w - .05, 4), d, .06); sweep(WD, P, ring(.038, 6), tint=1.6, sm=60)
            for x in np.arange(-s.w + .4, s.w - .2, stones) if stones else (): g = rnd('st', x, d, s.seed); q = s.pts(x + .3 * g.random(), d + .04, .02); rock(q, .11 + .05 * g.random(), (1.2, 1, .7), int(g.random() * 99), snow=.05, n=7)
        s.icicles(ice, .36, seed=s.seed)
    if col: s.col(D, T=T, nx=3, nd=2, th=.22)
    return sl


def rustic_gable(o, rz, w, D, ze, H, over=.6, verge=.35, wall=True, wall_mat=WD, seed=0, tint=SILVER, mat=WD, walltint=1.1, k=.06, T=.22, line=(.16, .22), slides=((), ()), stones=.9, zb=None, inn=None, lift=.05, poles=(.18, .55), ice=5, tri_col=True, boards_w=.24):
    """two rustic slopes, ridge along local x, with boarded gables and a ridge of bark"""
    with at(o, rz):
        for q in (0, 1):
            with at((0, 0, 0), rz=180 * q), at((0, -D, 0)):
                s = Slope(w, D, ze, H, k, lift, 1.5, seed=seed + q); rustic(s, over, mat, tint, line=line[q], T=T, slides=slides[q], stones=stones, poles=poles, ice=ice)
                for sd in (-1, 1): gable_board(s, w - .06, sd, h=.2, t=.045, tint=np.mean(tint) * .8, drop=.0)
                for sd in (-1, 1):
                    xo = w - .04; [rod((sd * (w - verge - .1), D * f, float(s.ze + s.prof(D * f)) - .17), (sd * xo, D * f, float(s.ze + s.prof(D * f)) - .17), .07, WD, n=7, tint=1.3) for f in ((over / D, 1.) if q == 0 else (over / D,)) if not S.lod]
        if wall:
            for sd in (-1, 1):
                x = sd * (w - verge); zb_ = zb if zb is not None else ze + float(s.prof(over)) - .06; n = max(4, round(2 * (D - over) / boards_w)) if not S.lod else 4; b = 2 * (D - over) / n
                for i in range(n):
                    y0 = -(D - over) + i * b; y1 = y0 + b; z0, z1 = (float(s.ze + s.prof(D - abs(y))) - .07 for y in (y0, y1)); g = rnd('gb', x, i, seed); off = sd * (.012 * (i % 2))
                    for m_, fl, dx, tt in ((wall_mat, sd < 0, 0, walltint), (inn, sd > 0, -sd * .1, 1.)):
                        if m_ and max(z0, z1) > zb_ and not (S.lod and dx): V = A((x + off + dx, y0, zb_), (x + off + dx, y1, zb_), (x + off + dx, y1, max(z1, zb_)), (x + off + dx, y0, max(z0, zb_))); t = np.array([(0, 1, 2), (0, 2, 3)]); t = t[:, ::-1] if fl else t; add(m_, V, t, V[t][..., [2, 1]], sm=0, tint=np.asarray(tt) * (.8 + .4 * g.random()) if m_ != PWH else tt)
                if not S.lod: box(x - .05, x + .05 + 0, -(D - over), D - over, zb_ - .08, zb_ + .08, tint=1.2); beam((x + sd * .03, 0, zb_), (x + sd * .03, 0, ze + H - .1), .12, .07, tint=1.2)
                if tri_col: cprism([(x - .1, -(D - over), zb_), (x + .1, -(D - over), zb_), (x + .1, D - over, zb_), (x - .1, D - over, zb_)], [(x - .1, -.12, ze + H - .1), (x + .1, -.12, ze + H - .1), (x + .1, .12, ze + H - .1), (x - .1, .12, ze + H - .1)])
        xs = np.linspace(-w - .04, w + .04, 3 if S.lod else 7); P = np.stack([xs, 0 * xs, ze + H + .03 + 0 * xs], 1); sweep(mat, P, [(.3, -.16), (.2, .02), (.0, .1), (-.2, .02), (-.3, -.16)][::-1], sm=50, tint=np.asarray(tint) * .8); loaf(P + A(0, 0, .06), .42, .2, seed=seed, over=.05); cslab(np.stack([P + A(0, -.2, .2), P + A(0, .2, .2)]), .5)
    return s


def rustic_shed(o, rz, w, D, ze, H, over=.5, seed=0, tint=SILVER, mat=WD, T=.17, line=.12, stones=.8, props=(), poles=(.3,), ice=4, slides=()):
    """lean-to roof against a wall; o = middle of its eave line on the ground"""
    with at(o, rz):
        s = Slope(w, D, ze, H, .03, .02, 1., seed=seed); rustic(s, over, mat, tint, line=line, T=T, stones=stones, poles=poles, ice=ice, slides=slides); [gable_board(s, w - .05, sd, h=.14, t=.03, tint=np.mean(tint) * .8, drop=.0) for sd in (-1, 1)]; loaf(s.pts(np.linspace(-w + .08, w - .08, 4), D - .06, .06), .18, .14, seed=seed, over=.04)
        zz = ze + float(s.prof(.28)) - .16; rod((-w + .05, .28, zz), (w - .05, .28, zz), .06, WD, n=7, tint=1.3)
        for x in props: beam((x, .3, zz), (x, D - .04, zz - .75), .08, .09, tint=1.15)
        return s


def gassho(w, W, ze, H, th=.55, seed=0, line=.8, T=.26, gab=.9, tint=(1., .95, .86), slides=((), ()), open_in=True, over=1.):
    """steep thatch, ridge along y, w = half length, W = half width at the eaves. Returns z_in(|x|), the height of the inner side"""
    al = math.atan2(H, W); si, co = math.sin(al), math.cos(al); zi = lambda x: ze + H - th / co - np.abs(x) * H / W
    for q in (0, 1):
        with at((0, 0, 0), rz=90 + 180 * q), at((0, -W, 0)):
            s = Slope(w, W, ze, H, .0, .0, 1.5, verge=(1, 1), seed=seed + q); sl = s.snow(line, T, bump=0, cs=2, lip=.1, slides=slides[q]); n = max(4, round(2 * w / .35)) if not S.lod else 2; xs = np.linspace(-w, w, n + 1); ti, to = A(co, si), A(-si, co)
            E = A(0, ze); cut = [(.02, 1.), (-.02, .82), (-.04, .6), (-.03, .36), (.02, .14), (.1, .02)] if not S.lod else [(0, 1.), (0, .0)]        # (along, depth 1 = inner)
            top = min(W / co - .02, (float(np.max(sl(xs))) + .5) / co) if not S.lod else W / co; rows = [E + ti * (W / co - .0) - to * th] + ([E + ti * a - to * th for a in (4., 1.6)] if not S.lod else []) + [E + ti * a - to * th * d for a, d in cut] + [E + ti * a for a in (np.linspace(.25, top, 5) if not S.lod else (top,))]
            G, UV, run = [], [], 0.
            for i, r in enumerate(rows): run += 0 if not i else float(np.linalg.norm(r - rows[i - 1])); j = 0 if S.lod or i < 3 else .03 * wob(xs * 5, i * .7, seed + q); G.append(np.stack([xs, np.zeros(len(xs)) + r[0] + j, np.zeros(len(xs)) + r[1] + j * .4], 1)); UV.append(np.stack([xs, np.full(len(xs), run)], -1))
            nn = len(rows); tn = np.array([np.multiply(tint, .5 if i < (3 if not S.lod else 1) else .72 + .07 * (i % 3)) for i in range(nn)]); grid('thatch', G, UV, sm=60, tint=np.repeat(tn[:, None], len(xs), 1))
            for sd in (-1, 1):       # thick verge, trimmed in layers
                a = np.linspace(0, W / co, 9 if not S.lod else 3); L = [E[None] + a[:, None] * ti - to * th * d for d in (1., .66, .33, 0.)]; off = (0, .05, .03, -.04); g_ = np.stack([np.stack([np.full(len(a), sd * (w + (o_ if not S.lod else 0))), l[:, 0], l[:, 1]], 1) for l, o_ in zip(L, off)]); grid('thatch', g_, np.stack([np.stack([a, np.full(len(a), .4 * i)], -1) for i in range(4)]), flip=sd < 0, sm=50, tint=np.repeat(np.array([np.multiply(tint, k_) for k_ in (.6, .8, .95, .9)])[:, None], len(a), 1))
            P = s.pts(np.linspace(-w, w, 3)[None], np.linspace(0, W, 3)[:, None], T * .8); P[0, :, 1] -= .04; cslab(P, th / co)
    xs = np.linspace(-w - .1, w + .1, 3 if S.lod else 9); P = np.stack([0 * xs, xs, ze + H + .02 + .1 * np.abs(xs / w) ** 3], 1); sweep('straw', P, [(.62 * math.cos(q) * (1.25 if math.sin(q) < 0 else 1), .56 * math.sin(q) - .36) for q in np.linspace(-.75, math.pi + .75, 9 if not S.lod else 5)], sm=60, tint=(.6, .55, .47)); loaf(P + A(0, 0, .14), .72, .26, seed=seed, over=.07, step=.4); cslab(np.stack([P + A(-.32, 0, .3), P + A(.32, 0, .3)])[::-1], .8)
    if not S.lod:
        for y in np.linspace(-w + .35, w - .35, max(4, round(w * 1.3))):     # needles and ropes that hold the ridge
            rod((-.62, y, ze + H - .3), (.62, y, ze + H - .3), .05, WD, n=6, tint=1.4); sweep('straw', [(.635 * math.cos(q), y, ze + H - .34 + .57 * math.sin(q)) for q in np.linspace(0, math.pi, 7)], ring(.022, 4), tint=.6)
    return zi


# ------------------------------------------------------------------------------------------------ castle parts
def cwin(x0, x1, z0, z1, y, gt=(.62, .5, .36), glow=True, inn=None):
    """castle window: thick white bars before the dark, a warm breath of light behind"""
    lattice(x0, x1, z0, z1, y, pitch=.19, bar=.08, depth=.08, rails=(), frame=.09, mat=PWH, tint=.98, glow=glow, gt=gt, pane=.07)
    if inn is not None and not S.lod: plane('shoji', x0, x1, z0, z1, inn - .02, back=True, ao=.4); [box(a, b, inn - .04, inn + .02, c, d, tint=1.2) for a, b, c, d in ((x0 - .05, x1 + .05, z0 - .05, z0), (x0 - .05, x1 + .05, z1, z1 + .05), (x0 - .05, x0, z0, z1), (x1, x1 + .05, z0, z1), ((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, z0, z1))]


def sama(x, z, y, kind=0, r=.12):
    """loophole: triangle, square or circle, dark, with a raised rim"""
    if S.lod: return
    p = {0: [(-r, -r), (r, -r), (0, r * 1.1)], 1: [(-r * .7, -r * 1.3), (r * .7, -r * 1.3), (r * .7, r * 1.3), (-r * .7, r * 1.3)], 2: [(r * math.cos(a), r * math.sin(a)) for a in np.arange(9) / 9 * 6.283]}[kind]; p = np.array(p)
    extrude(PWH, p * 1.35 + A(x, z), y - .022, y + .01, tint=.9); extrude(WD, p + A(x, z), y - .026, y, tint=.12, ao=0)


def skirt(hx, hy, ze, D, H, seed=0, lift=.32, k=.25, T=.22, over=1.5, mat=PWH, raf=.36, line=.13, col_nd=2, slides=((), (), (), ())):
    """roof belt round a storey: half sizes hx, hy at the eave, D deep, rising H to the wall above. White plastered eaves"""
    for q in range(4):
        w, d = (hx, hy) if q % 2 == 0 else (hy, hx)
        with at((0, 0, 0), rz=90 * q), at((0, -d, 0)):
            s = Slope(w, D, ze, H, k, lift, 2.3, hip=D, verge=(0, 0), seed=seed + q); sl = s.snow(line, T, slides=slides[q], cs=2); 
            with coarse(): s.tiles(D, sl)
            s.soffit(over + .1, mat=mat, tint=.92); s.rafters(over + .1, raf * (2 if S.mid else 1), .1, .1, mat=mat, ends=PWH, tint=.95); s.fascia(mat=mat, tint=.96, h=.13); s.col(D, nx=4, nd=col_nd, th=.3); s.icicles(int(w * .9), .4, seed=q)
            hip_ridge(s, w=.24, h=.2, seed=seed + q, sx=1, oni=.8)
            P = s.pts(np.linspace(-w + D, w - D, 3), D - .1, .02); sweep('tile_roof', P, [(-.14, -.05), (.14, -.05), (.14, .28), (-.14, .28)], tint=.9); S.lod or loaf(P + A(0, -.02, .27), .22, .1, seed=q, ends=False, over=0)


def dormer(y0, y1, w, ze, H, seed=0, k=.28, win=True, T=.2):
    """chidori-hafu: a triangular gable standing on a roof. ridge along y from the front y0 to y1 inside the wall, half width w"""
    L = (y1 - y0) / 2; cy = (y0 + y1) / 2
    for q in (0, 1):
        with at((0, cy, 0), rz=90 + 180 * q), at((0, -w, 0)):
            s = Slope(L, w, ze, H, k, .05, 1., verge=(1, 0) if q == 0 else (0, 1), seed=seed + q); sl = s.snow(.1, T, bump=.02, cs=2); 
            with coarse(): s.tiles(w, sl)
            s.soffit(w, mat=PWH, tint=.9); sd = -1 if q == 0 else 1; gable_board(s, L - .04, sd, h=.34, t=.09, mat=PWH, tint=.97); s.col(w, nx=2, nd=2, th=.25)
            if q == 0:
                with at((0, 0, 0)): gable_wall(s, L - .32, -1, .05, ze - .3, PWH, None, .96, posts=False, purlins=False)
    f = y0 + .32; zz = ze + H
    extrude(PWH, [(a * .42, zz - .62 + b * .42) for a, b in ((-.5, .4), (.5, .4), (.8, .05), (.35, -.1), (.25, -.6), (0, -1.), (-.25, -.6), (-.35, -.1), (-.8, .05))], y0 - .08, y0 + .04, tint=.95)
    if win: cwin(-w * .24, w * .24, ze + .12, ze + H * .5, f - .02)
    ridge([(0, y0 + .04, zz + .05), (0, y1, zz + .05)], .28, .28, ends=(1, 0), snow=.15, seed=seed, oni=1.05); cslab(np.stack([A((.15, y0, zz + .4), (.15, y1, zz + .4)), A((-.15, y0, zz + .4), (-.15, y1, zz + .4))]), .5)


def karahafu(y0, y1, w, z, h, seed=0, n=15):
    """undulating gable (kara-hafu) over an entrance or on a roof: front at y0"""
    n = n if not S.lod else 9; t = np.linspace(-1, 1, n); p = h * (np.cos(t * math.pi) * .5 + .5) ** .9 + .1 * np.abs(t) ** 6 * h; x = t * w; ln = lambda y, up: np.stack([x, np.full(n, y), z + p + up], 1)
    grid('tile_roof', np.stack([ln(y0, .0), ln(y0, .09), ln(y1, .09)]), sm=60, tint=TILE); grid(PWH, np.stack([ln(y1, -.0), ln(y0, -.0)]), sm=60, tint=.9)
    g = [ln(y0 + .16, .06), ln(y0 + .1, .13), ln(y0 + .13, .24), ln(y0 + .3, .3), ln(y1, .3)]; G = np.stack(g); f = np.sqrt(np.clip(1 - np.abs(t) ** 8, 0, 1)); G[..., 2] = z + p + .06 + (G[..., 2] - z - p - .06) * f; grid(SN, G, sm=80, ao=.6)
    if not S.lod:
        for i in range(n - 1):
            for f_ in (.5,): c = (ln(y0, .05)[i] + ln(y0, .05)[i + 1]) / 2; with_ = at(c + A(0, -.0, .0), rx=90); with_.__enter__(); lathe('tile_roof', [(.085, -.05), (.085, .02), (.05, .03), (.001, .02)], n=8, sm=30, tint=np.multiply(TILE, 1.25)); with_.__exit__()
    lo = lambda y, d: np.stack([x, np.full(n, y), z + p - d], 1); grid(PWH, np.stack([lo(y0 + .02, .42), lo(y0 + .02, .0)]), sm=60, tint=.97); grid(PWH, np.stack([lo(y0 + .1, .42), lo(y0 + .02, .42)]), sm=60, tint=.8); grid(PWH, np.stack([lo(y0 + .02, .52), lo(y0 + .06, .42)]) if 0 else np.stack([lo(y0 + .1, 0), lo(y0 + .1, .42)]), sm=60, tint=.7)
    V = np.r_[lo(y0 + .4, .1), [A(0, y0 + .4, z - .2)]]; T = np.array([(n, i + 1, i) if 0 else (n, i, i + 1) for i in range(n - 1)]); T = T[:, ::-1]; e = np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]]); T = T if e[1] < 0 else T[:, ::-1]; add(PWH, V, T, sm=0, tint=.92)
    if not S.lod: extrude('metal_gold', [(a * .5, z + h - .5 + b * .5) for a, b in ((-.5, .4), (.5, .4), (.8, .05), (.35, -.1), (.25, -.6), (0, -1.), (-.25, -.6), (-.35, -.1), (-.8, .05))], y0 - .03, y0 + .03, tint=1.1)
    q = np.linspace(0, n - 1, 5).astype(int); P = np.stack([ln(y0, .28)[q], ln(y1, .28)[q]]); cslab(P, .5)


def shachi(p, s=1., face=1, mat='metal_gold'):
    """dolphin-tiger of the castle ridge: head down, tail up. face = +1 or -1 along x (where the belly looks)"""
    n = 11 if not S.lod else 5; t = np.linspace(0, 1, n); x = face * (.12 - .5 * np.sin(t * 2.5) * (1 - t * .35)) * s; z = (.12 + 1.35 * t ** 1.15) * s; r = np.interp(t, [0, .12, .35, .7, 1], [.17, .27, .23, .12, .05]) * s; path = np.stack([x, 0 * t, z], 1) + A(*p); sweep(mat, path, ring(1, 8), scale=r, sm=50)
    if S.lod: return
    tip = path[-1]; d = unit(path[-1] - path[-2])
    for a in (-.62, -.2, .25, .7): e = unit(d + face * A(-a, 0, .0)); add(mat, [tip + A(0, .03, 0), tip + e * .5 * s + A(0, .01, .06), tip + e * .5 * s + A(face * .1 * s, 0, -.05), tip + A(0, -.03, 0)], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], sm=0, tint=1.1)
    for i in range(2, n - 1): c = path[i] + face * A(-1, 0, 0) * r[i] * .9; add(mat, [c + A(0, .02, -.06 * s), c + face * A(-.15 * s, 0, .07 * s), c + A(0, .02, .1 * s)], [(0, 1, 2), (2, 1, 0)], sm=0, tint=.9)
    for sg in (-1, 1): c = path[2] + A(face * .02, sg * r[2] * .8, 0); add(mat, [c, c + A(-face * .12 * s, sg * .3 * s, .16 * s), c + A(-face * .02, sg * .1, .24 * s)], [(0, 1, 2), (2, 1, 0)], sm=0)


def studs(xs, zs, y, r=.05, mat='metal_dark', tint=1.):
    if S.lod or S.mid: return
    for x in xs:
        for z in zs:
            with at((x, y, z), rx=90): lathe(mat, [(r, -.01), (r * .9, .018), (r * .45, .035), (.001, .04)], n=7, sm=50, tint=tint)


def plankdoor(i, x, z, y, slide, w=1.8, h=2.2, th=.16, iron=True, tint=1.15, frame_=True, pane=False):
    """one heavy sliding door of boards with iron bands behind the wall whose outer face is y"""
    if frame_:
        for q in (x - .09, x + w + .09): box(q - .09, q + .09, y - .06, y + th + .03, z, z + h + .18, tint=1.0)
        box(x - .24, x + w + .24, y - .08, y + th + .05, z + h, z + h + .2, tint=1.05); box(x, x + w, y - .03, y + th + .06, z - .05, z + .01, tint=1.7)
    with door(i, (x + w / 2, y + th + .055, z + .012), slide):
        k = S.lod, S.mid; S.lod, S.mid = 0, False; a = w / 2 + .05; planks(-a, a, 0, h, 0, .2, .05, tint=tint); planks(-a, a, 0, h, .0, .2, .02, tint=tint, back=True)
        for zz in (.24, h * .5, h - .22): box(-a, a, -.075, -.05, zz - .06, zz + .06, 'metal_dark' if iron else WD, ch=.005, tint=.9 if iron else .9); iron and studs(np.linspace(-a + .12, a - .12, 5), [zz], -.075, .032)
        sg = 1 if slide < 0 else -1; box(sg * (a - .22) - .02, sg * (a - .22) + .02, -.12, -.05, h * .42, h * .58, 'metal_dark', ch=.004); S.lod, S.mid = k


# ------------------------------------------------------------------------------------------------ small things
def rope(p, q, sag=.3, r=.03, n=10, mat='straw', tint=(.95, .88, .72), m=6):
    t = np.linspace(0, 1, 3 if S.lod else n); P = A(*p) + (A(*q) - A(*p)) * t[:, None]; P[:, 2] -= sag * 4 * t * (1 - t); sweep(mat, P, ring(r, 4 if S.lod else m), sm=60, tint=tint); return P


def shide(p, s=.3, rz=0):
    """zigzag paper streamer"""
    if S.lod: return
    with at(p, rz):
        x = 0.
        for i in range(4): z = -i * s * .42; V = A((x - s * .17, 0, z), (x + s * .17, 0, z), (x + s * .17 + s * .1, .01, z - s * .5), (x - s * .17 + s * .1, .01, z - s * .5)); T = np.array([(0, 2, 1), (0, 3, 2)]); [add(PWH, V + A(0, .002 * k, 0), t, sm=0, tint=1.25, ao=.4) for k, t in ((0, T), (1, T[:, ::-1]))]; x += s * .16 * (-1) ** i


def post(x, y, z0, z1, r=.09, tint=1.2, col=True, snow=False, square=False, mat=WD, foot=False):
    if square: box(x - r, x + r, y - r, y + r, z0, z1, mat, tint=tint)
    else: g = rnd('po', x, y); t = np.linspace(0, 1, 2 if S.lod else 4); b = .02 * (g.random(2) - .5); sweep(mat, [(x + b[0] * math.sin(q * 3), y + b[1] * math.sin(q * 3), z0 + (z1 - z0) * q) for q in t], ring(1, 5 if S.lod else 8), scale=r * (1.06 - .14 * t), sm=60, tint=tint)
    if col: a = max(r, .1); cbox(x - a, x + a, y - a, y + a, z0, z1)
    if snow: mound(x - r, x + r, y - r, y + r, z1, .08, x + y, over=.01)
    if foot: rock((x, y, z0 - .16), r * 2.1, (1, 1, .55), int(abs(x * 7 + y * 3)), tint=GREY * .9)


def seat(i, p, rz=0, use='tea', kind='sit'): anchor(f'anchor_{kind}_{i}', p, rz, use=use)
def lamp(i, p, r=6.5, pw=.9, color=None): anchor(f'anchor_lamp_{i}', p, radius=r, power=pw, **({'color': color} if color else {}))
def room(c, half, i=''): anchor(f'anchor_room{i}', c, half=half)


def candle(p, h=.16, tint=(1.6, .42, .34), lit=True):
    with at(p): lathe(PWH, [(.022, 0), (.026, h), (.001, h - .004)], n=7, tint=tint); lit and lathe('glow_fire', [(.001, h + .002), (.012, h + .022), (.009, h + .045), (.001, h + .075)], n=6, sm=80, tint=1., ao=0)


def grass_tuft(p, h=.3, n=7, tint=(.8, .75, .5)):
    if S.lod: return
    g = rnd('gt', *p)
    for i in range(n): a = g.random() * 6.28; q = h * (.6 + .6 * g.random()); beam(p, A(*p) + A(math.cos(a) * q * .5, math.sin(a) * q * .5, q), .018, .004, 'straw', up=(math.cos(a), math.sin(a), .2), ch=0, caps=(0, 0), tint=np.multiply(tint, .7 + .5 * g.random()))


# ------------------------------------------------------------------------------------------------ nodes, boxes of buildings, gables, furniture of the country
class node:
    """geometry about the origin becomes a node of its own (wheel_1, gap_1), which the engine may turn or hide"""
    def __init__(s, name, p): s.n, s.d = name, door(1, p, 0)
    def __enter__(s): s.k = (S.lod, S.mid); return s.d.__enter__()
    def __exit__(s, *a): s.d.__exit__(*a); S.lod, S.mid = s.k; e = S.doors[-1]; S.doors[-1] = (s.n, *e[1:])


def four(X, Y):
    """yields (side, half width) with the frame turned so that the outer face of the side is y = -d; side 0 front, 1 right, 2 back, 3 left"""
    for q in range(4):
        with at((0, 0, 0), rz=90 * q): yield q, *((X, Y) if q % 2 == 0 else (Y, X))


def shell(X, Y, z0, z1, th=.14, holes={}, wins={}, out='planks', inn='planks', rail=(.95,), tint=1.1, tin=(1.45, 1.2, 1.0), gt=GLOW, tplas=(1.05, 1., .95), pitch=.1, posts=1.9, skipin=False, glow=True):
    """walls of a small wooden building: boards or plaster between posts, lattice windows, board lining"""
    for q, w, d in four(X, Y):
        H, W_ = holes.get(q, []), wins.get(q, []); pl = out == 'planks'; o = WD if pl else out; i_ = None if skipin else WD if inn == 'planks' else inn
        wall(-w, w, z0, z1, -d, th, o, i_, holes=H, solid=W_, tint=tint if pl else tplas, tint_in=tin, seg=1.2)
        if pl and not S.lod:
            for a, b in gaps_(-w, w, H): 
                ww = [v for v in W_ if a < (v[0] + v[1]) / 2 < b]
                if not ww: planks(a, b, z0, z1, -d, .23, .03, tint=tint, battens=q != 0)
                else:
                    x = a
                    for v in sorted(ww): planks(x, v[0], z0, z1, -d, .23, .03, tint=tint); planks(v[0], v[1], z0, v[2], -d, .23, .03, tint=tint); planks(v[0], v[1], v[3], z1, -d, .23, .03, tint=tint); x = v[1]
                    planks(x, b, z0, z1, -d, .23, .03, tint=tint)
        ps = [-w + .07, w - .07] + [x for x in np.linspace(-w, w, max(1, round(2 * w / posts)) + 1)[1:-1] if not any(v[0] - .1 < x < v[1] + .1 for v in [*H, *W_])] + [x for v in H for x in (v[0] - .08, v[1] + .08)]
        for x in ps: box(x - .075, x + .075, -d - .055, -d + th + .02, z0 - .1, z1, WD, tint=1.15 * tint if np.ndim(tint) == 0 else 1.2)
        for z in (z1 - .09, *(z0 + r for r in rail)):
            for a, b in gaps_(-w - .06, w + .06, [h for h in H if h[2] < z < h[3]] + [v for v in W_ if v[2] < z < v[3]]): box(a, b, -d - .045, -d + .02, z - .06, z + .06, WD, tint=1.2)
        for v in W_: lattice(*v, -d - .03, pitch=pitch, bar=.04, rails=(.5,), gt=gt, glow=glow); i_ and inwin(*v, -d + th, 2, 3)
def gaps_(a, b, H):
    c = [a, *[v for h in sorted(H) for v in h[:2]], b]; return [(p, q) for p, q in zip(c[::2], c[1::2]) if q - p > .1]


def gtri(y, zb, zi, hw, wins=(), out=WD, inn=WD, th=.14, tint=1.1, tin=(1.4, 1.2, 1.), w=.26, gt=GLOW, collars=(), glow=True):
    """gable wall under a steep roof, seen from the front (outer face y): boards up to zi(|x|), rows of paper windows, tie beams at the heights `collars`"""
    n = max(4, round(2 * hw / w)) if not S.lod else 6; e = sorted({*np.round(np.linspace(-hw, hw, n + 1), 4), 0., *[round(v, 4) for q in wins for v in q[:2]]}); e = [x for i, x in enumerate(e) if i == 0 or x - e[i - 1] > .012]
    for i, (a, b) in enumerate(zip(e, e[1:])):
        m = (a + b) / 2; g = rnd('gt', y, i); cut = sorted((v[2], v[3]) for v in wins if v[0] - .01 < m < v[1] + .01); z = zb
        for lo, hi in [*cut, (None, None)]:
            ta, tb = (float(zi(a)), float(zi(b))) if lo is None else (lo, lo)
            if max(ta, tb) > z + .02:
                for mt, yy, fl, tt in ((out, y + .012 * (i % 2) * (not S.lod), False, tint), (inn, y + th, True, tin)):
                    if mt is None or (fl and S.lod): continue
                    V = A((a, yy, z), (b, yy, z), (b, yy, max(tb, z)), (a, yy, max(ta, z))); T = np.array([(0, 1, 2), (0, 2, 3)]); T = T[:, ::-1] if fl else T; add(mt, V, T, V[T][..., [2, 0]] + g.random() * (mt == WD), sm=0, tint=np.asarray(tt) * (.8 + .4 * g.random() if mt == WD else 1))
            if hi: z = hi
    top = float(zi(0)); cprism([(-hw, y, zb), (hw, y, zb), (hw, y + th, zb), (-hw, y + th, zb)], [(-.05, y, top), (.05, y, top), (.05, y + th, top), (-.05, y + th, top)])
    for v in wins: lattice(*v, y - .02, pitch=.3, bar=.035, rails=(.33, .66), gt=gt, glow=glow); inn and inwin(*v, y + th, max(2, round((v[1] - v[0]) / .8)), 3)
    if S.lod: return
    for z in collars:
        x = (top - z) / (top - float(zi(1.))) ; x = min(x, hw); beam((-x + .1, y - .03, z), (x - .1, y - .03, z), .1, .2, WD, tint=1.2, segs=1)
    for sg in (-1, 1): beam((sg * hw, y - .02, float(zi(hw)) - .1), (0, y - .02, top - .1), .09, .17, WD, tint=1.15, segs=2)
    for x in {-1.: 0, 1.: 0}: any(v[0] < x * hw / 3 < v[1] for v in wins) or beam((x * hw / 3, y - .025, zb), (x * hw / 3, y - .025, float(zi(hw / 3)) - .1), .13, .09, WD, up=(0, 1, 0), tint=1.2, segs=1)


def sheaf(p, L=.85, r=.11, rz=0, tilt=0, tint=(1., .92, .74)):
    """bundle of rice straw hanging or standing from its tied end"""
    with at(p, rz=rz, rx=tilt):
        lathe('straw', [(.03, .0), (r * .55, -.05), (r * .5, -.14), (r * .95, -L * .55), (r * 1.25, -L), (r * .5, -L * .97), (.001, -L * .93)], n=7 if not S.mid else 5, sm=40, tint=tint); S.mid or lathe('straw', [(r * .56, -.16), (r * .62, -.13), (r * .56, -.1)], n=7, tint=.55)


def firewood(x0, x1, y0, y1, z, h, seed=0, snow=True, col=True, r=.075):
    """split logs stacked with the cut ends to the front (-y)"""
    if S.lod: box(x0, x1, y0, y1, z, z + h, 'bark_a', ch=0, tint=1.1); snow and mound(x0, x1, y0, y1, z + h, .12, seed); return
    nz = max(1, round(h / (r * 1.75))); g = rnd('fw', x0, y0, seed)
    for j in range(nz):
        x = x0 + r * (1 + (j % 2) * .8)
        while x < x1 - r * .7:
            q = r * (.82 + .35 * g.random()); c = (x, z + r + j * r * 1.72); a0 = g.random() * 6.28; k = 5 if g.random() < .6 else 7; o = g.random() * .06; P = [[(c[0] + q * math.cos(a0 + i * 6.283 / k), yy, c[1] + q * math.sin(a0 + i * 6.283 / k)) for i in range(k)] for yy in ((y1 - o) if not S.mid else y0 + .2, y0 + o)]
            grid('bark_a', P, wrap=True, sm=30, tint=1.2 + .5 * g.random(), flip=False); V = np.array(P[1]); T = np.array([(0, i, i + 1) for i in range(1, k - 1)]); e = np.cross(V[1] - V[0], V[2] - V[0]); add(WL, V, T if e[1] < 0 else T[:, ::-1], sm=0, tint=np.array((1.15, 1., .85)) * (.75 + .4 * g.random())); x += q * 1.95
    box(x0 + .05, x1 - .05, y0 + .14, y1 - .05, z, z + h - .06, WD, ch=0, tint=.25); snow and mound(x0, x1, y0, y1, z + h - .02, .13, seed)
    if col: cbox(x0, x1, y0, y1, z - .1, z + h)


def bench(o, rz=0, w=1.4, d=.42, h=.42, tint=1.4, mat=WD, cloth=None):
    with at(o, rz):
        box(-w / 2, w / 2, -d / 2, d / 2, h - .06, h, mat, tint=tint, ch=.012, col=False); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h); [box(x - .035, x + .035, -d / 2 + .04, d / 2 - .04, 0, h - .06, WD, tint=1.1) for x in (-w / 2 + .15, w / 2 - .15)]; S.lod or box(-w / 2 + .15, w / 2 - .15, -.02, .02, .14, .2, WD, tint=1.1)
        if cloth: box(-w / 2 + .1, w / 2 - .1, -d / 2 - .012, d / 2 + .012, h - .1, h + .015, cloth, tint=1.1, ch=.012)


def water(mat, ringpts, z, seed=0):
    """flat pool of water: fan inside a closed ring"""
    R = np.array([(x, y, z) for x, y in ringpts]); c = R.mean(0); n = len(R); V = np.r_[R, [c]]; T = np.array([(i, (i + 1) % n, n) for i in range(n)]); e = np.cross(V[1] - V[0], c - V[0]); add(mat, V, T if e[2] > 0 else T[:, ::-1], V[T if e[2] > 0 else T[:, ::-1]][..., :2], sm=80, ao=0)


def tubbig(o, w=1.7, d=1.1, h=.72, mat='water_hot', rz=0):
    """rectangular cypress bath full of hot water"""
    with at(o, rz):
        HI = (1.55, 1.3, 1.02); t = .07
        for a, b, c, e in ((-w / 2, w / 2, -d / 2, -d / 2 + t), (-w / 2, w / 2, d / 2 - t, d / 2), (-w / 2, -w / 2 + t, -d / 2 + t, d / 2 - t), (w / 2 - t, w / 2, -d / 2 + t, d / 2 - t)):
            for i in range(3): box(a, b, c, e, h * i / 3 + .002, h * (i + 1) / 3, WL, tint=np.multiply(HI, .92 + .06 * i), ch=.012)
        S.lod or [box(x - .03, x + .03, -d / 2 - .03, d / 2 + .03, .1, .18, WL, tint=1.1) for x in (-w / 2 + .3, w / 2 - .3)]
        water(mat, [(-w / 2 + t, -d / 2 + t), (w / 2 - t, -d / 2 + t), (w / 2 - t, d / 2 - t), (-w / 2 + t, d / 2 - t)], h - .09); box(-w / 2 + t, w / 2 - t, -d / 2 + t, d / 2 - t, 0, .15, WL, ch=0, tint=.5)
        for q in ((-w / 2, w / 2, -d / 2, -d / 2 + t), (-w / 2, w / 2, d / 2 - t, d / 2), (-w / 2, -w / 2 + t, -d / 2, d / 2), (w / 2 - t, w / 2, -d / 2, d / 2)): cbox(*q, 0, h)
        cbox(-w / 2, w / 2, -d / 2, d / 2, 0, .15)
