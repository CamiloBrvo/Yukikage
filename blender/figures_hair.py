"""Hair, beards and headgear of the people kit. Hair is painted in neutral grey: the game multiplies zone HAIR by the colour (black 17161b, brown 2e211b, grey 8b8a88, white d8d6d0 ...).
All the hair of the kit lives in ONE item ('hair'), because the ribbons share their strand textures: item hair_<style> = a list of parts painted in the common tile.
items: hair (tile only), hair_<style>, hat_<name>"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H, hero_kit as K, hero_face as FA, hero_hair as HR, figures_core as Q, figures_kit as FK, figures_kids as KI
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, project, noise, fbm, tube, sheet, curve
from hero_kit import v2
from figures_core import gp, tp, KP, HAIR, FREE, MAIN, SECOND, ACCENT, CL, head
HR.INK, HR.SHEEN, HR.HA = rgb('8c8c8c'), rgb('ffffff'), CL
FACE = FA.HeroFace(); C0 = V(0, .014, 1.680)


@v2
def strand(q):
    u, v = q.st.T; n = noise(np.stack([u * 420, v * 7, u * 0], 1), 1, 3) + .6 * noise(np.stack([u * 1000, v * 12, u * 0], 1), 1, 4); g = noise(np.stack([u * 60, v * 5, u * 0], 1), 1, 6); return dict(col=np.repeat(np.clip(.46 + .16 * n + .10 * g, .08, 1)[:, None], 3, 1), h=.0006 * n + .0009 * g, rough=.52)


def on(a, z): e = np.arcsin(np.clip((z - 1.688) / .092, -.96, .96)); return V(0, .014, 1.688) + .1 * np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1)
def path(hl, tie, a, lift, dz=0., m=10, arch=.030, rad=(.013, .012), rise=.45, puff=0., end=.012):
    """over the skull from the hairline at angle a to the tie"""
    z = float(hl(np.array([a]))[0]) + dz; A = on(a, z); B = tie + V(math.sin(a) * rad[0], -math.cos(a) * rad[1], -.004); t = np.linspace(0, 1, m)[:, None]; X = A + (B - A) * t + V(0, 0, 1) * np.sin(t * math.pi) * arch; X[1:-1] += (X[1:-1] - C0) * .15; pf = puff(a) if callable(puff) else puff
    off = .0012 + (lift + pf * np.sin(np.clip(t[:, 0] * 1.15, 0, 1) * math.pi) ** .8) * np.minimum(1, .30 * (t[:, 0] > 0) + 1.15 * ss(0, rise, t[:, 0])) * np.sin(np.clip(.5 + .62 * (t[:, 0] - .45) * (t[:, 0] > .45), 0, 1) * math.pi) ** .75; off[-1] = end; o = X.copy(); o[:-1] = project(FACE.skull, X[:-1], off[:-1]); o[0] = project(FACE, o[:1], .0004)[0]; return o


class S(HR.Hair):
    """ribbons (level 0 only) on a shell of combed hair (all the levels)"""
    def __init__(s, seed=3): super().__init__(); s.k = []; s.r = np.random.default_rng(seed); s.p = {k: HR.strands(k) for k in HR.KIND}
    def done(s):
        for q in s.parts: q.mat = CL
        return s.k + [KP([q], HAIR) for q in s.parts]
    def shell(s, hl, tie, lift, lim=None, puff=0., low=None, cap=True, rc=((8, 26), (6, 16), (4, 9)), w=head, isl='hcap', **k):
        A = np.linspace(-math.pi, math.pi, 53)[:-1] if lim is None else np.concatenate([np.linspace(lim, TAU - lim, 45)]); G = np.stack([path(hl, tie, (a + math.pi) % TAU - math.pi, lift, puff=puff, m=17, **k) for a in A], 1); G[0] = project(FACE, G[0], -.0015); Gl = [G]
        s.k.append(gp(G, strand, rc, HAIR, closed=lim is None, w=w, out=C0, isl=isl, dens=.55, mat=CL)); s.k[-1].lods[0].occ = True
    def sweep(s, hl, tie, n, dz, lift, w, kind='a', tint=1., lim=None, jit=.06, puff=0., m=7, wav=.004, **k):
        A = np.linspace(-math.pi, math.pi, n + 1)[:-1] if lim is None else (np.linspace(lim, TAU - lim, n) + math.pi) % TAU - math.pi
        for a in A + s.r.uniform(-jit, jit, n):
            X = path(hl, tie, a, lift + s.r.uniform(-.0015, .0025), dz + s.r.uniform(-.004, .006), puff=puff, **k); X[1:-1] += s.r.uniform(-wav, wav, 3) * np.sin(np.linspace(0, 3, len(X)))[1:-1, None]; s.lock(X, w * s.r.uniform(.85, 1.2), unit(X - C0), kind if isinstance(kind, str) and len(kind) == 1 else s.r.choice(list(kind)), m, tint=tint * s.r.uniform(.85, 1.1), taper=.4)
    def roots(s, hl, tie, n=34, lim=1.95, stop=.5, k=1.):
        for a in np.linspace(-lim, lim, n) + s.r.uniform(-.03, .03, n): X = path(hl, tie, a, .0095, s.r.uniform(-.008, .005)); m = max(4, int(10 * s.r.uniform(stop - .1, stop + .12))); s.lock(X[:m], s.r.uniform(.0045, .0095) * k, unit(X[:m] - C0), 'r', 4, tint=s.r.uniform(.8, 1.1), taper=.8)
    def bundle(s, P, r0, n, w, wf=head, kinds='abc', spread=1.6, solid=.8, jit=.15, isl='hbun', tint=1., m=8):
        """a tail: tube of hair in all the levels, ribbons around it"""
        P = spline(np.array(P, float), 12); t = np.linspace(0, 1, 12); T = unit(np.gradient(P, axis=0)); B = unit(np.cross(T, V(1, .01, .02))); B2 = np.cross(T, B); rad = r0 * (1 + (spread - 1) * np.sin(np.clip(t * 1.1, 0, 1) * math.pi * .62)) * (1 - .75 * ss(.6, 1, t)); a = np.arange(24) / 24 * TAU; G = P[:, None] + (B[:, None] * np.cos(a)[None, :, None] + B2[:, None] * np.sin(a)[None, :, None]) * (rad * solid)[:, None, None]
        s.k.append(gp(G, strand, ((7, 8), (6, 6), (4, 4)), HAIR, True, w=wf, isl=isl, dens=.55, caps=(False, True)))
        for i in range(n):
            q = s.r.uniform(0, TAU); d = B * math.cos(q) + B2 * math.sin(q); k = s.r.uniform(.8, 1.05); X = P + d * (rad * k)[:, None]; e = s.r.uniform(.80, 1.12); X = P[0] + 0 * X + np.stack([np.interp(np.linspace(0, min(e, 1), 12), t, X[:, j]) for j in range(3)], 1) - P[0]; X[-3:] += d[-3:] * s.r.uniform(0, r0 * jit * 6) * np.array([.2, .6, 1.])[:, None]; s.lock(X, w * s.r.uniform(.8, 1.25), d, s.r.choice(list(kinds)), m, wfun=wf, tint=tint * s.r.uniform(.8, 1.1))
    def bun(s, c, r, n, w, ax=(0, 1, .3), kinds='ab', tw=2.2, wf=head, isl='hbun2'):
        """knot of hair: flattened ball with ribbons that turn around it"""
        c = V(*c); ax = unit(V(*ax)); u = unit(np.cross(ax, V(1, .02, 0.))); v = np.cross(ax, u); r = V(*r) if np.ndim(r) else V(r, r, r); a = np.arange(26) / 26 * TAU; e = np.linspace(-1.35, 1.35, 13); f = lambda A, E, k=1.: c + ((u * (np.cos(A) * np.cos(E))[..., None]) * r[0] + v * (np.sin(A) * np.cos(E))[..., None] * r[1] + ax * np.sin(E)[..., None] * r[2]) * k; AA, EE = np.meshgrid(a, e); s.k.append(gp(f(AA, EE), strand, ((7, 12), (5, 8), (4, 5)), HAIR, True, w=wf, isl=isl, dens=.55, caps=(True, True), out=c))
        for i in range(n): a0 = i / n * TAU + s.r.uniform(-.2, .2); t = np.linspace(0, 1, 9); E = (1.25 - 2.3 * t) * (.9 + .1 * math.sin(i)); X = f(a0 + tw * t, E, 1.03 + .05 * s.r.random()); s.lock(X, w * s.r.uniform(.8, 1.2), unit(X - c), s.r.choice(list(kinds)), 8, wfun=wf, tint=s.r.uniform(.85, 1.1))
    def fall(s, hl, a, z0, L, w, kind='c', lift=.006, out=.0, drift=0., m=8, tint=1., wf=head, th=.0):
        """lock that hangs from the skull"""
        P = [on(a, z0)]; d = None
        for j in range(1, 8): q = P[-1]; o = unit(q - C0); o2 = unit(V(q[0], q[1] - .012, 0.)); dn = unit(V(math.cos(a), math.sin(a), 0) * drift + V(0, 0, -1)); d1 = unit(dn - o * (dn @ o)) if q[2] > 1.66 else unit(dn + o2 * out); d = d1 if d is None else unit(d * .5 + d1); q = q + d * L / 7; g = float(FACE(np.array([q], F))[0]); P.append(q + (o if q[2] > 1.69 else o2) * np.clip(lift * (.5 + .5 * j / 7) - g, -.010, .03))
        P = np.array(P); N = unit(P - V(0, .012, 1)[None] * [1, 1, 0] - [0, 0, 1] * P[:, 2:] * .0) if False else unit(np.c_[P[:, 0], P[:, 1] - .012, (P[:, 2] - 1.66) * (P[:, 2] > 1.66)]); s.lock(P, w, N, kind, m, tint=tint, wfun=wf); return P


BACK = V(0, .098, 1.668); TOP = V(0, .072, 1.782); hl = FA.hairline
def cord(c, ax, r, col, zone=ACCENT, wf=head, isl='cord'):
    ax = unit(V(*ax)); c = V(*c); return tp(np.c_[[c - ax * .010, c - ax * .006, c + ax * .006, c + ax * .010], [r * .7, r, r, r * .7]], 9, rgb(col), 2, zone, wf, isl, n1=6, step=1, up=(1, 0, 0))
def w_tail(z0=1.62, z1=1.45):
    def w(P): k = ss(z0, z1, P[:, 2])[:, None]; k2 = ss(1.40, 1.20, P[:, 2])[:, None] * .5; return H.one(P, 'head') * (1 - k) + (H.one(P, 'chest') * (1 - k2) + H.one(P, 'spine2') * k2) * k
    return w


def chonmage():
    s = S(5); T_ = V(0, .066, 1.783); lim = 1.02; s.shell(hl, T_, .0075, lim); s.sweep(hl, T_, 26, .002, .0105, .0125, 'ab', lim=lim); s.sweep(hl, T_, 16, .012, .0145, .011, 'bc', lim=lim + .05); s.k.append(cord(T_ + V(0, .004, .006), (0, .75, .66), .0115, 'e8e4da', FREE))
    P = [T_ + V(0, .004, .006), T_ + V(0, .022, .028), T_ + V(0, .012, .042), T_ + V(0, -.03, .036), T_ + V(0, -.075, .028), T_ + V(0, -.092, .025)]; s.bundle(P, .0095, 12, .0065, spread=1.35, jit=.03); return s.done()
def ponytail(L=.24, tie=BACK, n=17, spread=2.0, w=.0145, seed=8, jit=.2):
    s = S(seed); s.shell(hl, tie, .0075); s.sweep(hl, tie, 34, .001, .0100, .0125, 'ab'); s.sweep(hl, tie, 14, .0055, .0085, .013, 'bc'); s.roots(hl, tie, 26); s.k.append(cord(tie + V(0, .006, 0), (0, .8, -.4), .015, 'e8e4da')); wf = w_tail(1.62, 1.46)
    P = [tie + V(0, .004, 0), tie + V(0, .030, -.012), tie + V(0, .046, -.055), tie + V(0, .048, -L * .5), tie + V(0, .040, -L)]; s.bundle(P, .0145, n, w, wf, spread=spread, jit=jit)
    for a, d in ((1.1, -.1), (-1.12, .1)): s.fall(hl, a, 1.725, .085, .0045, 'w', drift=d * .4)
    return s.done()
def miko(): s = ponytail(.52, V(0, .108, 1.630), 17, 1.7, .016, 9, .1); return s
def bun_low():
    s = S(12); T_ = V(0, .096, 1.650); pf = lambda a: .012 * bump(abs(a), 1.45, .55) + .006; s.shell(hl, T_, .010, puff=pf); s.sweep(hl, T_, 34, .001, .0125, .0125, 'ab', puff=pf); s.sweep(hl, T_, 20, .012, .0165, .0110, 'ab', puff=pf); s.roots(hl, T_, 30); s.bun((0, .128, 1.650), (.044, .036, .034), 15, .0125, (0, 1, .1))
    for a, d in ((1.18, 0), (-1.2, 0)): s.fall(hl, a, 1.700, .095, .0040, 'w', lift=.004)
    s.k.append(comb((0, .122, 1.690), 0.)); return s.done()
def bun_old():
    s = S(14); T_ = V(0, .052, 1.785); s.shell(hl, T_, .0045); s.sweep(hl, T_, 32, .003, .0065, .0110, 'ab', wav=.002); s.roots(hl, T_, 30); s.bun((0, .058, 1.803), (.024, .022, .018), 9, .009, (0, .3, 1)); s.k.append(tp(np.c_[[(-.042, .056, 1.800), (.042, .060, 1.806)], [.0022, .0022]], 5, rgb('6b4a2c'), 2, FREE, head, 'pin')); return s.done()
def comb(c, tilt):
    x = np.linspace(-1, 1, 11); G = np.array([[(c[0] + .026 * a * k, c[1] + .012 * h - .004 * a * a, c[2] + .020 * h * (1 - .55 * a * a)) for a in x] for h, k in ((-.6, .9), (.0, 1.), (.7, .96), (1., .84))])
    @v2
    def p(q): c_ = rgb('8c3a22')[None] * (1 + .15 * fbm(q.P, 60, 2))[:, None]; d = np.abs(np.sin(q.c * math.pi * 5)); return dict(col=mix(c_, rgb('d9b45a')[None], ss(.12, .06, np.abs(q.r - .72 - .08 * d)) * .9), rough=.30)
    return gp(G, p, ((4, 7), (3, 5)), FREE, th=.004, hem=None, w=head, isl='comb', out=V(0, 0, 1.6), dens=1.2)


def shimada():
    """dressed hair of a musician: wide wings, front roll, tall knot, silver pins and a hanging cluster of plum flowers"""
    s = S(21); T_ = V(0, .050, 1.800); pf = lambda a: .030 * bump(abs(a), 1.42, .42) + .017 * bump(abs(a), 0, .7) + .016 * bump(abs(a), math.pi, .75); k = dict(rise=.32, arch=.034); s.shell(hl, T_, .013, puff=pf, rc=((9, 30), (7, 18), (5, 10)), **k); s.sweep(hl, T_, 34, .001, .0155, .0145, 'a', puff=pf, wav=.0015, **k); s.sweep(hl, T_, 16, .014, .0190, .0130, 'ab', puff=pf, wav=.0015, **k); s.roots(hl, T_, 38, stop=.36)
    s.bun((0, .048, 1.838), (.030, .026, .050), 12, .0125, (0, 1, .12), 'a', 2.6); s.k.append(cord((0, .048, 1.838), (0, 1, .12), .0315, 'c23a30', ACCENT)); s.k.append(comb((0, -.004, 1.812), 0))
    for sg, z in ((1, 1.838), (-1, 1.830)): s.k.append(tp(np.c_[[(sg * .015, .042, z), (sg * .070, .030, z + .012), (sg * .088, .026, z + .016)], [.0020, .0020, .0042]], 5, rgb('d8c27a'), 2, FREE, head, 'pin'))
    r = np.random.default_rng(3)
    for i in range(9):                                                                   # plum flowers
        t = i / 8; c = V(.079 + .006 * math.sin(i * 2), .000 + .010 * math.sin(i * 1.7), 1.782 - .085 * max(0, t - .35) / .65 + .02 * (t < .35) * math.cos(i * 2)); a = np.arange(10) / 10 * TAU; n_ = unit(c - V(0, .02, c[2])); u = unit(np.cross(n_, V(0, 0, 1))); v = np.cross(n_, u); R = .0095 * (1 + .28 * np.cos(a * 5)); ring = c + n_ * .002 + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * R[:, None]; G = np.array([c + n_ * .004 + (ring - c) * .22, ring]); s.k.append(KP([sheet(G, CL, v2(lambda q: dict(col=mix(rgb('f3d9d6')[None], rgb('cf5560')[None], ss(.1, .9, q.r)), rough=.7)), closed=True, caps=(True, False), w=head, isl='plum', out=c - n_ * .1), None], FREE)); s.k[-1].lods[0].occ = False
    return s.done()


def crop(seed=31, L=.075):
    s = S(seed); h2 = lambda a: hl(a) + .0; c = V(0, .02, 1.790); s.shell(h2, c, .010, rc=((7, 24), (5, 14), (4, 8)), end=.010, isl='hcrop'); r = s.r
    for z, n, l, w, li in ((1.776, 9, .085, .016, .016), (1.760, 15, .080, .016, .015), (1.735, 18, .078, .015, .014), (1.705, 19, .070, .014, .012), (1.670, 14, .062, .013, .010), (1.635, 11, .055, .012, .008)):
        for i in range(n):
            a = (i + .5 + r.uniform(-.35, .35)) / n * TAU - math.pi; z0 = z + r.uniform(-.008, .008)
            if z0 < float(hl(np.array([a]))[0]) + .002: continue
            s.fall(hl, a, z0, l * L / .075 * r.uniform(.75, 1.25), w * r.uniform(.8, 1.2), r.choice(list('bc')), lift=li * r.uniform(.8, 1.3), out=.35, drift=r.uniform(-.5, .5), m=5, tint=r.uniform(.75, 1.1))
    return s.done()
def tuft():
    s = S(33); s.k += crop(33, .055); T_ = V(0, .030, 1.782); P = [T_ - V(0, 0, .012), T_ + V(0, .008, .028), T_ + V(.004, .022, .050), T_ + V(.006, .042, .058)]; s.k.append(cord(T_ + V(0, .003, .012), (0, .25, 1), .0105, 'b8291c')); s.bundle(P, .0085, 12, .0075, spread=2.2, jit=.35, isl='htuft'); return s.done()
def bob():
    """little girl: straight fringe, hair cut at the jaw"""
    s = S(41); a = np.arange(40) / 40 * TAU - math.pi; r = s.r; top = V(0, .012, 1.776); zz = np.interp(np.abs(a), [0, .62, .80, 1.05, 3.15], [1.688, 1.686, 1.600, 1.585, 1.572]); rows = []
    for t in np.linspace(0, 1, 18): z = 1.788 + (zz - 1.788) * t ** 1.5; P = on(a, np.maximum(z, 1.60)); P[:, 2] = z; e = .012 + .010 * ss(.3, .9, t) + .004 * ss(.9, 1.6, np.abs(a)); X = project(FACE.skull, P, e, 8); X[:, 2] = np.where(z < 1.69, z, X[:, 2]); f = z < 1.66; X[f, :2] = (V(0, .012)[None] + unit(X[f, :2] - V(0, .012)) * np.maximum(np.linalg.norm(X[f, :2] - V(0, .012), axis=1), .080)[:, None]); rows.append(X)
    G = np.array(rows)
    @v2
    def pa(q): o = strand(q); o['a'] = np.where(q.r > .90 + .06 * np.sin(q.c * 171) + .05 * np.sin(q.c * 397), 0., 1.); o['col'] = o['col'] * (.75 + .25 * ss(1, .3, np.abs(q.r - .35) * 2))[:, None]; return o
    s.k.append(gp(G, pa, ((9, 26), (6, 16), (4, 9)), HAIR, True, w=head, out=C0, isl='hbob', dens=.75, caps=(True, False)))
    for i in range(40): b = -math.pi + (i + r.uniform(-.3, .3)) / 40 * TAU; e = float(np.interp(abs(b), [0, .62, .80, 1.05, 3.15], [.088, .090, .175, .19, .20])); P = np.array([np.interp((b + math.pi) / TAU * 40, np.arange(40), G[k, :, j]) for k in range(1, 18) for j in range(3)]).reshape(-1, 3); P = P + unit(P - C0) * r.uniform(.001, .004); s.lock(P, .0125 * r.uniform(.8, 1.2), unit(np.c_[P[:, 0], P[:, 1] - .012, np.maximum(P[:, 2] - 1.66, 0)]), r.choice(list('ab')), 7, tint=r.uniform(.85, 1.1), taper=.7)
    return s.done()
def under():
    """what shows below a hat or a wrapped cloth"""
    s = S(51); s.shell(hl, V(0, .02, 1.775), .0035, rc=((6, 22), (4, 12), None), isl='hund'); s.roots(hl, V(0, .05, 1.78), 26, 2.6, .38)
    for a in np.linspace(1.75, TAU - 1.75, 11): s.fall(hl, (a + math.pi) % TAU - math.pi, 1.655, .072 * s.r.uniform(.8, 1.2), .012, 'c', lift=.004, m=5)
    return s.done()


# ---------------------------------------------------------------- children (bent with their faces, figures_kids.py)
def fringe_(s, n=15, lim=.80, z=1.752, L=.074, w=.0135, tint=1., kinds='ab'):
    """locks combed over the forehead, down to the brows"""
    for i, a in enumerate(np.linspace(-lim, lim, n)): s.fall(hl, a + s.r.uniform(-.02, .02), z + s.r.uniform(-.004, .006), L * (1 - .10 * abs(a) / lim) * s.r.uniform(.94, 1.06), w * s.r.uniform(.9, 1.15), kinds[i % len(kinds)], lift=.0115 + .003 * (i % 2), out=.10, drift=.10 * a, m=6, tint=tint * s.r.uniform(.85, 1.1))
def fringe(s, n=15, lim=.80, z=1.752, L=.074, w=.0135, tint=1., kinds='ab', zc=1.682):
    """a sheet of hair combed over the forehead, cut a finger above the brows, with a few locks on it"""
    a = np.linspace(-lim, lim, 25); rows = []
    for t in np.linspace(0, 1, 12): zz = z + .012 + (zc + .010 * np.abs(a / lim) ** 3 - z - .012) * t; P = on(a, zz); X = project(FACE.skull, P, .0100 + .0085 * math.sin(min(1, .25 + t * .75) * math.pi * .62) - .010 * ss(.80, 1, np.abs(a) / lim), 8); X[:, 2] = np.where(t > .3, zz, X[:, 2]); rows.append(X)
    s.k.append(gp(np.array(rows), v2(lambda q: shorn(q, .955, (311, 523))), ((7, 14), (5, 9), (3, 5)), HAIR, w=head, out=C0, isl='hfrg', dens=.75)); fringe_(s, max(5, n // 2), lim * .92, z + .004, (z - zc) * .80, w * 1.1, tint, kinds)
def shorn(q, lo=.86, f=(171, 397)): o = strand(q); o['a'] = np.where(q.r > lo + .06 * np.sin(q.c * f[0]) + .05 * np.sin(q.c * f[1]), 0., 1.); o['col'] = o['col'] * (.75 + .25 * ss(1, .3, np.abs(q.r - .35) * 2))[:, None]; return o
def k_bob():
    """round bowl of hair, straight fringe on the brows, cut at the jaw"""
    s = S(43); a = np.arange(48) / 48 * TAU - math.pi; r = s.r; K_, Z_ = [0, .62, .78, .98, 3.15], [1.673, 1.672, 1.612, 1.574, 1.562]; zz = np.interp(np.abs(a), K_, Z_); rows = []
    for t in np.linspace(0, 1, 20): z = 1.790 + (zz - 1.790) * t ** 1.45; P = on(a, np.maximum(z, 1.60)); P[:, 2] = z; e = .013 + .013 * ss(.2, .8, t) + .006 * ss(.8, 1.5, np.abs(a)) * ss(.2, .7, t) - .006 * ss(.85, 1, t) * ss(.8, 1.3, np.abs(a)); X = project(FACE.skull, P, e, 8); X[:, 2] = np.where(z < 1.69, z, X[:, 2]); f = z < 1.66; X[f, :2] = V(0, .012)[None] + unit(X[f, :2] - V(0, .012)) * np.maximum(np.linalg.norm(X[f, :2] - V(0, .012), axis=1), .092 - .010 * ss(1.60, 1.565, z[f]))[:, None]; rows.append(X)
    G = np.array(rows); s.k.append(gp(G, v2(lambda q: shorn(q, .965 - .05 * (np.abs(q.c - .5) > .13), (611, 947))), ((10, 30), (7, 18), (5, 10)), HAIR, True, w=head, out=C0, isl='hbob', dens=.75, caps=(True, False)))
    for i in range(46): b = -math.pi + (i + r.uniform(-.25, .25)) / 46 * TAU; P = np.array([np.interp((b + math.pi) / TAU * 48, np.arange(48), G[k, :, j]) for k in range(1, 15 if abs(b) < .8 else 20) for j in range(3)]).reshape(-1, 3); P = P + unit(P - C0) * r.uniform(.001, .004); s.lock(P, .0125 * r.uniform(.85, 1.2), unit(np.c_[P[:, 0], P[:, 1] - .012, np.maximum(P[:, 2] - 1.66, 0)]), r.choice(list('ab')), 7, tint=r.uniform(.85, 1.1), taper=.7)
    fringe(s, 15, .84, 1.757, .100, .0140, zc=1.676)
    return s.done()
def k_mop():
    """boy's thick short hair that falls where it likes, one cowlick"""
    s = S(37); r = s.r; c = V(0, .02, 1.790); s.shell(hl, c, .012, rc=((7, 24), (5, 14), (4, 8)), end=.012, isl='hcrop')
    for z, n, l, w, li in ((1.778, 10, .080, .016, .017), (1.762, 15, .076, .016, .016), (1.738, 17, .072, .015, .015), (1.708, 17, .064, .014, .013), (1.672, 13, .056, .013, .011), (1.640, 10, .046, .012, .009)):
        for i in range(n):
            a = (i + .5 + r.uniform(-.3, .3)) / n * TAU - math.pi; z0 = z + r.uniform(-.006, .006)
            if z0 < float(hl(np.array([a]))[0]) + .002 or (abs(a) < .9 and z < 1.77): continue
            s.fall(hl, a, z0, l * r.uniform(.8, 1.2), w * r.uniform(.85, 1.15), r.choice(list('bc')), lift=li * r.uniform(.85, 1.2), out=.30, drift=r.uniform(-.45, .45), m=5, tint=r.uniform(.78, 1.1))
    fringe(s, 14, .90, 1.758, .098, .0150, kinds='bc'); T_ = V(.010, .040, 1.782)
    for i in range(4): s.lock(np.array([T_, T_ + V(.004 * i - .004, .008, .016), T_ + V(.010 * i - .012, .024, .024 - .003 * i)]), .0075, V(0, .2, 1), 'c', 4)
    return s.done()
def k_keshi():
    """little boy of Edo: shaved head, a tuft over the forehead, one over each ear, a tied one at the back of the crown"""
    s = S(39); r = s.r
    def patch(a0, da, z0, z1, L, n, li=.013, out=.25):
        a = a0 + np.linspace(-da, da, 15); t = np.linspace(0, 1, 9); G = np.stack([project(FACE.skull, on(a * 1. + (a - a0) * -.35 * (1 - t_), np.full(15, z0 + (z1 - z0) * t_)), .0012 + (.012 if out > 0 else .0075) * math.sin(min(1, t_ * 1.25 + .08) * math.pi) ** .8 * np.sin(np.linspace(.12, .88, 15) * math.pi) ** .6) for t_ in t]); s.k.append(gp(G, v2(lambda q: shorn(q, .90, (61, 143))), ((6, 8), (4, 5), (3, 4)), HAIR, w=head, out=C0, isl='hkes', dens=.75))
        for i in range(n if out > 0 else 0): b = a0 + da * .85 * (2 * (i + .5) / n - 1); s.fall(hl, a0 + (b - a0) * .7, z0 - .004 + r.uniform(-.004, .002), L * r.uniform(.9, 1.15), .0105, r.choice(list('bc')), lift=li, out=out, drift=(b - a0) * .5, m=5, tint=r.uniform(.8, 1.1))
    patch(0, .50, 1.772, 1.698, .088, 9); patch(1.52, .30, 1.712, 1.652, .058, 6, .008, -.3); patch(-1.52, .30, 1.712, 1.652, .058, 6, .008, -.3)
    T_ = V(0, .066, 1.768); G = np.stack([project(FACE.skull, T_ + V(0, 0, 0) + q * np.stack([np.cos(b := np.arange(16) / 16 * TAU), np.sin(b) * .6, -np.sin(b) * .8], 1), .002 + .010 * (1 - q / .034)) for q in np.linspace(.034, .010, 6)]); s.k.append(gp(G, strand, ((4, 9), (3, 6), (2, 4)), HAIR, True, w=head, out=C0, isl='hkes2', dens=.75, caps=(False, True))); s.k.append(cord(T_ + V(0, .008, .012), (0, .5, .85), .0105, 'b8291c')); s.bundle([T_, T_ + V(0, .014, .024), T_ + V(.003, .034, .036), T_ + V(.005, .056, .030)], .0085, 9, .0075, spread=1.8, jit=.25, isl='htuft'); return s.done()
def k_buns():
    """little girl: fringe, two round buns tied with coloured cord"""
    s = S(45); T_ = V(0, .040, 1.782); s.shell(hl, T_, .0100); s.sweep(hl, T_, 28, .003, .0125, .0130, 'ab', wav=.002); s.roots(hl, T_, 20, 2.4); fringe(s, 17, .86, 1.758, .104, .0135)
    for sg in (1, -1): c = V(sg * .060, .036, 1.768); ax = unit(V(sg * .75, .15, .62)); s.k.append(cord(c + ax * .006, ax, .0215, 'c23a30')); s.bun(c + ax * .024, (.027, .027, .022), 9, .0100, ax, 'ab')
    for sg in (1, -1): s.fall(hl, sg * 1.02, 1.705, .100, .0065, 'c', lift=.006, m=6)
    return s.done()
def k_plait():
    """two plaits behind the ears, fringe"""
    s = S(47); T_ = V(0, .100, 1.640); s.shell(hl, T_, .0110); s.sweep(hl, T_, 34, .001, .0135, .0135, 'ab', wav=.002); s.sweep(hl, T_, 24, .012, .0165, .0130, 'ab', wav=.002); s.roots(hl, T_, 20, 2.0); fringe(s, 17, .86, 1.757, .108, .0135); wf = w_tail(1.60, 1.47)
    for sg in (1, -1):
        P = spline(np.array([(sg * .052, .066, 1.622), (sg * .074, .078, 1.592), (sg * .092, .082, 1.545), (sg * .104, .078, 1.480), (sg * .108, .082, 1.420)]), 25); t = np.linspace(0, 1, 25); rad = (.0105 + .0040 * np.abs(np.sin(t * math.pi * 6))) * (1 - .35 * t); s.k.append(tp(np.c_[P, rad, rad * .75], 8, strand, 3, HAIR, wf, 'hplait', n1=5, step=2, up=(0, 1, 0), caps=(True, True)))
        for i in range(12):                                                                # strands that cross from side to side
            q, d = P[2 * i + 1], unit(P[min(2 * i + 2, 24)] - P[2 * i]); u = unit(np.cross(d, V(0, 1, 0))) * (1 if i % 2 else -1); R = rad[2 * i + 1] * 1.10
            for f in (1, -1): n_ = V(0, f, 0); s.lock(np.array([q - d * .008 + u * R, q + n_ * R * .85, q + d * .010 - u * R * .8]), .0065, n_, 'a', 4, wfun=wf, taper=.8, tint=r_(s))
        s.k.append(cord(P[-1], P[-1] - P[-3], .0088, 'c23a30', wf=wf)); s.bundle([P[-1], P[-1] + V(0, .002, -.016), P[-1] + V(sg * .004, .004, -.034)], .0070, 6, .0065, wf, spread=1.6, jit=.2, isl='htuft')
    return s.done()
def r_(s): return s.r.uniform(.85, 1.15)
def k_under(): s = under(); return s


def beard(long=0):
    s = S(61 + long); f = FACE; r = s.r
    def st(x, y, z, L, w, out, kind='c', dx=0.): p0 = project(f, V(x, y, z), .0003); d = V(dx + x * .5, -out, -1); d = unit(d); P = np.array([p0, p0 + d * L * .35 + V(0, -.006 * out, 0), p0 + d * L * .7 + V(0, .002, 0), p0 + d * L + V(-x * .25, .006, 0)]); s.lock(P, w, V(x * 6, -1, .1) / np.linalg.norm(V(x * 6, -1, .1)), kind, 5, taper=.6, tint=r.uniform(.8, 1.1))
    if long:
        c = V(0, -.076, 1.556); a = np.linspace(-math.pi, math.pi, 21)[:-1]; G = np.array([[(c[0] + .024 * k * math.sin(b), c[1] - .012 * t + (.012 + .004 * t) * k * -math.cos(b), c[2] - .125 * t) for b in a] for t, k in zip(np.linspace(0, 1, 9), (.9, 1.05, 1.1, 1.05, .95, .8, .6, .4, .12))]); s.k.append(gp(G, strand, ((7, 9), (5, 6), (3, 4)), HAIR, True, w=head, isl='hbeard', dens=.5))
        for i in range(24): x = r.uniform(-.034, .034); st(x, -.075, 1.566 - .010 * abs(x) / .03 + r.uniform(-.006, .004) + .012 * ss(.018, .034, abs(x)), r.uniform(.08, .14) * (1 - .4 * abs(x) / .034), .0085, .25)
    else:
        for i in range(26): x = r.uniform(-.040, .040); st(x, -.07, 1.562 + .022 * ss(.018, .040, abs(x)) + r.uniform(-.006, .003), r.uniform(.022, .036), .0065, .35, 'r')
    for sg in (1, -1):
        for i in range(7): x = sg * (.003 + i * .0034); p0 = project(f, V(x, -.10, 1.5955 - .0002 * i * i), .0004); L = (.020 if not long else .040) * (1 + .06 * i); P = np.array([p0, p0 + V(sg * .30, -.12, -.35) * L, p0 + V(sg * .62, .10, -.85) * L]); s.lock(P, .0036, V(0, -1, .2), 'w', 4, taper=.7)
    return s.done()


# ---------------------------------------------------------------- headgear
def straw(tone='c9ab6d', ring=.0105, sp=95, dark='6d5533'):
    """woven sedge: radial blades, stitched rings"""
    t, d = rgb(tone), rgb(dark)
    @v2
    def p(q):
        r = q.r * q.w[1]; a = q.c * TAU; b = np.sin(a * sp); f = np.abs((r / ring) % 1 - .5) * 2; n = noise(np.stack([a * 40, r * 30, a * 0], 1), 1, 3); n2 = noise(np.stack([a * 160, r * 60, a * 0], 1), 1, 4); c = t[None] * (.80 + .16 * n + .10 * n2 + .07 * b)[:, None]; c = mix(c, d[None], .50 * ss(.86, .98, f) + .28 * np.clip(-fbm(q.P, 9, 5), 0, 1)); return dict(col=np.clip(c, 0, 1), h=.0004 * b + .0007 * ss(1, .7, f) + .0003 * n2, rough=.86)
    return p
def dome(rows, n=48, c=(0, .030), wob=0., seed=1):
    a = np.arange(n) / n * TAU - math.pi; g = np.random.default_rng(seed); R = spline(np.array([(r, z, 0) for r, z in rows], float), 26); return np.array([np.stack([c[0] + r * np.sin(a), c[1] - r * np.cos(a), z + wob * r * np.sin(a * 2 + 1) + a * 0], 1) for r, z, _ in R])
def snowcap(rows, k=.55, c=(0, .030), seed=2):
    G = dome([(r, z + .006) for r, z in rows], c=c)[:int(26 * k)]; a = np.arange(48) / 48 * TAU; t = np.linspace(0, 1, len(G))[:, None]; ed = 1 - .22 * np.clip(np.sin(a * 2 + seed) + .6 * np.sin(a * 5 + seed * 2), -.4, 1); G = c_ = V(*c, 0) * [1, 1, 0] + (G - V(*c, 0) * [1, 1, 0]) * np.concatenate([np.repeat((1 - (1 - ed)[None] * t)[..., None], 2, 2), np.ones((len(G), 48, 1))], 2); G[..., 2] += .010 * np.sin(np.clip(1.1 - t, 0, 1) * math.pi * .5) - .016 * ss(.8, 1, t) + rowz(rows, np.hypot(G[..., 0] - c[0], G[..., 1] - c[1])) - rowz(rows, np.linspace(0, 1, 26)[:len(G), None] * 0 + np.hypot(dome(rows, c=c)[:len(G), :, 0] - c[0], dome(rows, c=c)[:len(G), :, 1] - c[1])); return gp(G, v2(lambda q: dict(col=np.repeat(rgb('eef3f9')[None] * 1., len(q.P), 0), rough=.8, h=.0006 * fbm(q.P, 90, 2))), ((6, 18), (4, 10)), FREE, True, w=head, isl='snow', dens=.35, caps=(True, False), out=V(0, .03, 1.5))
def rowz(rows, r): q = spline(np.array([(a, b, 0) for a, b in rows], float), 40); return np.interp(r, q[:, 0], q[:, 1])
def chin(col='3a3a4a', y=-.066, zone=ACCENT, top=1.752): return [KP([tube(np.c_[spline([(s * .088, -.004, top), (s * .0845, -.016, 1.68), (s * .068, -.030, 1.592), (s * .034, -.054, 1.545), (0, y - .004, 1.530)], 9), np.full(9, .0026)], 5, CL, rgb(col), up=(0, 1, 0), w=head, isl='chin')], zone) for s in (1, -1)]
def rimring(rows, r=.0048, col='8f7344', c=(0, .030), n=40, zone=FREE): R, z = rows[-1]; a = np.linspace(0, TAU, n + 1); return KP([tube(np.stack([c[0] + R * np.sin(a), c[1] - R * np.cos(a), np.full(n + 1, z), np.full(n + 1, r)], 1), 5, CL, rgb(col), w=head, isl='rim')], zone)
def hat(rows, paint, zone=FREE, snow=.5, rim=True, ch=True, th=.006, n=(30, 18, 11), nr=(9, 6, 4), c=(0, .030), wob=.01, dens=1.):
    G = dome(rows, c=c, wob=wob); o = [gp(G, paint, tuple(zip(nr, n)), zone, True, th=th, hem=None, th1=False, w=head, out=V(0, .03, 1.4), isl='hat', dens=dens, caps=(True, False))]; o += [rimring(rows, c=c)] if rim else []; o += chin() if ch else []; return o + ([snowcap(rows, snow, c)] if snow else [])
KASA = [(.004, 1.925), (.06, 1.888), (.14, 1.838), (.23, 1.788), (.31, 1.742), (.345, 1.717)]
SUGE = [(.004, 1.888), (.05, 1.872), (.11, 1.832), (.17, 1.776), (.215, 1.728)]
JIN = [(.004, 1.880), (.05, 1.868), (.10, 1.832), (.15, 1.782), (.19, 1.752), (.225, 1.738)]
def lacq(tone='23221f', mon='c9a24a'):
    @v2
    def p(q): c = rgb(tone)[None] * (1 + .25 * fbm(q.P, 22, 2) + .1 * np.sin(q.c * TAU * 24))[:, None]; x, z = q.P[:, 0], q.P[:, 2]; d = np.hypot(x, (z - 1.806) * 1.25); m = (q.P[:, 1] < -.02) * np.maximum(ss(.0265, .0250, d) * ss(.0205, .0220, d), ss(.0135, .0120, np.minimum.reduce([np.hypot(x - .010 * math.sin(k), (z - 1.806) * 1.25 - .010 * math.cos(k)) for k in (0, 2.1, 4.2)]) + .005)); c = mix(c, rgb(mon)[None], m * .92); wear = ss(.93, 1, q.r) * np.clip(.4 + fbm(q.P, 70, 4), 0, 1); return dict(col=np.clip(mix(c, rgb('6b4a30')[None], wear * .7), 0, 1), rough=.30 + .3 * wear, h=.0003 * np.sin(q.c * TAU * 24))
    return p
def fab(base='d5d5d5', dark='6c6c6c', pat=None, weave=1.):
    """neutral cloth: the game gives the colour"""
    import hero_cloth as HC
    return HC.fabric(rgb(base), rgb(dark), rgb('f0f0f0'), None, pat, wv=weave, cavk=1.2)
def tenugui():
    """cotton towel wrapped over the hair and tied at the nape"""
    a = np.arange(64) / 64 * TAU - math.pi; line = lambda b: np.interp(np.abs(b), [0, .7, 1.2, 1.6, 2.4, 3.15], [1.712, 1.708, 1.690, 1.672, 1.632, 1.618]); rows = []
    for t in np.linspace(0, 1, 26): z = line(a) + (1.768 - line(a)) * t; P = on(a, z); rows.append(project(FACE.skull, P, .013 + .007 * math.sin(min(1, t * 1.2 + .06) * math.pi) + .0022 * np.sin(a * 7 + 7 * t) + .0016 * np.sin(a * 13 - 12 * t) * (np.abs(a) > 1)))
    G = np.array(rows)
    def dots(q, c, h): u, v = q.st.T; k = .034; i = np.floor(v / k); d = np.hypot(((u / k + .5 * (i % 2)) % 1 - .5), ((v / k) % 1 - .5)) * k; return mix(c, np.ones((1, 3)), .95 * np.maximum(ss(.0112, .0098, d), ss(.016, .013, v))), h
    p = fab('9a9a9a', '4c4c4c', dots); o = [gp(G, p, ((8, 26), (5, 14), (3, 9)), MAIN, True, w=head, out=C0, isl='tenu', caps=(False, True), th=.003, hem=1)]; c = V(0, .118, 1.640); o.append(tp(np.array([(-.020, .112, 1.644, .005), (-.010, .120, 1.642, .012), (0, .124, 1.640, .014), (.010, .120, 1.638, .012), (.020, .112, 1.636, .005)]), 8, p, 2, MAIN, head, 'tknot', step=1))
    for s, L in ((1, .085), (-1, .070)): q = spline([c, c + V(s * .022, .016, -.02), c + V(s * .040, .020, -L)], 10); k = np.linspace(-1, 1, 7); wd = np.linspace(.006, .024, 10); G = q[:, None] + np.stack([np.outer(wd, k) * .9, .004 * np.cos(k * 4)[None] + 0 * np.outer(wd, k), np.outer(wd, k) * -.2 * s], -1); o.append(gp(G, p, ((5, 4), (3, 2)), MAIN, w=head, isl='tend', out=c - V(0, .1, 0), th=.002, hem=None))
    return o
def hachimaki():
    a = np.arange(64) / 64 * TAU - math.pi; z = lambda k: 1.708 + .012 * np.cos(a) * .4 - .010 * ss(1.2, 3, np.abs(a)) + k; G = np.array([project(FACE.skull, on(a, z(k)), .0125 + b + .0015 * np.sin(a * 9 + k * 400)) for k, b in ((-.0155, -.004), (-.0145, .003), (-.007, .0055), (0, .004), (.007, .0055), (.0145, .003), (.0155, -.004))]); p = fab(); o = [gp(G, p, ((5, 26), (3, 14), (2, 8)), ACCENT, True, w=head, out=C0, isl='hachi')]; c = V(0, .122, 1.692); o.append(tp(np.array([(-.018, .112, 1.697, .005), (-.008, .121, 1.695, .011), (.008, .121, 1.691, .011), (.018, .112, 1.689, .005)]), 7, p, 2, ACCENT, head, 'hknot', step=1))
    for s, L in ((1, .15), (-1, .12)): q = spline([c, c + V(s * .018, .022, -.02), c + V(s * .030, .030, -L * .5), c + V(s * .040, .024, -L)], 10); k = np.linspace(-1, 1, 5); G = q[:, None] + np.stack([.011 * k[None] + 0 * q[:, :1], .003 * np.cos(k * 3)[None] + 0 * q[:, :1], .002 * k[None] * 0 + 0 * q[:, :1]], -1); o.append(gp(G, p, ((6, 3), (4, 2)), ACCENT, w=head, isl='hend', out=c - V(0, .1, 0)))
    return o
def hood():
    """okoso-zukin: thick snow hood of women and travellers, open on the face, falling on the shoulders"""
    BD = H.Body(); n = 60; a = np.linspace(.52, TAU - .52, n); b = (a + math.pi) % TAU - math.pi; rows = []; f = lambda P: H.smin(H.smin(FACE.skull(P), H.rcone(P, (0, .03, 1.44), (0, .015, 1.62), .072, .070), .04), BD(P), .06)
    for t in np.linspace(0, 1, 38): z = 1.775 - .36 * t; w = np.interp(t, [0, .10, .25, .55, .72, 1], [.0, .50, .97, .92, .72, .55]); az = b * (1 - 0 * w); P = np.stack([.10 * np.sin(b), .014 - .10 * np.cos(b), np.full(n, z)], 1); e = on(b, np.full(n, max(z, 1.61))); P = e if z > 1.61 else P * [1.25, 1.25, 1]; P[:, 2] = z + .012 * np.cos(b) * (t > .5) * -1; X = project(f, P, .022 + .010 * ss(.05, .3, t) + .0035 * np.sin(b * 5 + t * 14) + .003 * np.sin(b * 9 - t * 25) * ss(.4, .8, t), 8); rows.append(X)
    G = np.array(rows); wf = lambda P: (lambda k, j: H.one(P, 'head') * (1 - k)[:, None] + H.one(P, 'neck') * (k * (1 - j))[:, None] + H.w_arm(P, shoulder=(-.02, .16)) * (k * j)[:, None])(ss(1.60, 1.52, P[:, 2]), ss(1.54, 1.47, P[:, 2])); return [gp(G, fab(), ((15, 26), (9, 14), (5, 8)), MAIN, th=.006, hem=1, w=wf, out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0 + .012, np.minimum(P[..., 2], 1.68)], -1), isl='hood', cav=1.2)]
HATS = {'kasa': lambda: hat(KASA, straw(ring=.030)), 'suge': lambda: hat(SUGE, straw('bfa064', ring=.016, sp=80), snow=.42), 'jingasa': lambda: hat(JIN, lacq(), snow=0, rim=False), 'tenugui': tenugui, 'hachimaki': hachimaki, 'hood': hood}
STYLES = {'chonmage': chonmage, 'ponytail': ponytail, 'miko': miko, 'bun_low': bun_low, 'bun_old': bun_old, 'shimada': shimada, 'crop': crop, 'tuft': tuft, 'bob': bob, 'under': under, 'k_bob': k_bob, 'k_mop': k_mop, 'k_keshi': k_keshi, 'k_buns': k_buns, 'k_plait': k_plait, 'k_under': k_under, 'beard': beard, 'beard_long': lambda: beard(1)}
SIZE = {'hat_kasa': (512, 256), 'hat_suge': (512, 256), 'hat_jingasa': (512, 256), 'hat_tenugui': (256, 256), 'hat_hachimaki': (256, 128), 'hat_hood': (512, 256)}


def build_hair():
    """one common tile for all the styles: islands of the same name are painted once"""
    P = {k: f() for k, f in STYLES.items()}; seen = set(); allp = []
    for k, ps in P.items():
        for p in ps:
            q = p.lods[0]
            if q.isl in seen:
                q.shared = True
            seen.add(q.isl); allp.append(p)
    M = Q.paint_tile(allp, 512, 512); f, X, T = FA.bust_mesh(FACE, H.Body(neck=.8), h=.006, fine=.005, low=1.45); X, T = H.decimate(X, T, 900); dummy = H.Part(X, T, np.zeros((len(T), 3, 2)), CL)
    kid = H.Part(KI.warp(X), T, np.zeros((len(T), 3, 2)), CL)
    for k, ps in P.items(): c = k.startswith('k_'); Q.finish('hair_' + k, KI.bend(ps) if c else ps, M, (512, 512), extra=[kid if c else dummy], ao=.03, strength=.75)
def build(names):
    for n in names:
        if n == 'hair': build_hair()
        else: Q.build(n, HATS[n[4:]](), SIZE[n], ao=.14, strength=.75)
