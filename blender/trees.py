"""trees.glb: black pines with cloud pads, sugi cedars, bare winter trees, red maple, persimmon, plum in blossom, bamboo, all under snow.
Every species is a skeleton of branches + lumps of snow + leaf cards; the three LODs are meshed from the same lists. Atlases: trees_tex.py, tools: trees_core.py.
  Blender -b --factory-startup -P blender/trees.py                      everything -> public/models/trees.glb (about 1 min)
  ... -- only=pine_a,bare_a out=/tmp/t.glb                              a few species in another file"""
import bpy, os, sys, math, time, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import trees_tex as T, trees_core as K
from trees_core import A, UP, Branch, Card, path, at, pol, unit, lerp, sstep
PI = math.pi; GA = 2.399963

class Tree:
    def __init__(s, seed, leaf, H, R): s.rng = np.random.default_rng(seed); s.leaf, s.H, s.Rm = leaf, H, R; s.br, s.cards, s.cores, s.fruits, s.extra, s.far = [], [], [], [], [], []; s.snow = K.Snow(); s.trunk = None
    def wind(s, X):
        P = s.trunk; o = np.argsort(P[:, 2]); c = np.stack([np.interp(X[:, 2], P[o, 2], P[o, k]) for k in (0, 1)], -1); h = np.linalg.norm(X[:, :2] - c, axis=1); return np.clip(.10 * np.clip(X[:, 2] / s.H, 0, 1) ** 1.6 + .34 * np.clip(h / s.Rm, 0, 1) ** 1.4, 0, 1)
    def branch(s, *a, **k): b = Branch(*a, **k); s.br.append(b); return b
    def card(s, *a, **k): c = Card(*a, **k); c.pr = s.rng.random() if not c.pr else c.pr; s.cards.append(c)

def finish(name, t, budget=(16000, 4000, 900), snow=(.40, .40, .42), sides=((14, 8, 5, 4), (8, 5, 3, 0), (5, 3, 0, 0)), steps=((.30, .30, .32, .34), (1., .9, 1.2, 9), (2.6, 1.8, 9, 9)), voxel=.07, k=.055, amp=.035, rim=(5, 3, 3), ao=1.1, segs=(4, 2, 1), rw=1.15, rh=.035, rcov=1., cardmax=(900, 420, 140), root=.62, cardscale=1., ridges=(9, 1, 1), coref=.5, colr=.045, cseg=(8, 4)):
    if t.br:
        p, R0 = t.br[0].P[1], t.br[0].R[1]
        for i in range(5): a = i * 1.256 + t.H; q = t.rng.uniform(.8, 1.2); t.snow.lump((p[0] + math.cos(a) * R0 * 1.0, p[1] + math.sin(a) * R0 * 1.0, -.12), R0 * 1.0 * q, R0 * 1.2, (.19 + R0 * .5) * q, a)
    t0 = time.time(); nodes = []; has = bool(t.snow.B)
    if has: t.snow.mesh(voxel, k, amp)
    for lod in range(3):
        wood, sn, leaf = K.Buf(), K.Buf(), K.Buf()
        for b in t.br:
            n = sides[lod][min(b.level, 3)]
            if n < 3: continue
            K.tube(wood, b, n, steps[lod][min(b.level, 3)], t.wind)
            if b.snow > 0 and b.level <= ridges[lod]: K.ridge(sn, b, max(.16, steps[lod][min(b.level, 3)] * (.75 if lod == 0 else 1)), t.wind, rim[lod] if b.level < 2 else max(3, rim[lod] - 1), rw, rh, rcov)
        for i, c in enumerate(t.cores):
            if lod == 0: K.lumpmesh(leaf, *c[:5], t.wind, c[5], *cseg, seed=i, pitch=c[6] if len(c) > 6 else 0.)
            elif lod == 1 or len(c) > 7 or (i * .618) % 1 < coref: g = 1. if lod == 1 else coref ** -.35; K.lumpmesh(leaf, c[0], c[1] * g, c[2] * g, c[3] * g, c[4], t.wind, c[5], (5, 4)[lod - 1], 2, seed=i, pitch=c[6] if len(c) > 6 else 0.)
        for f in t.extra: f(lod, wood, sn, leaf)
        if lod == 2 and t.far:
            if len(t.far) < 48:
                for i, q in enumerate(t.far): K.dome(sn, *q, t.wind, 4 if len(t.far) > 30 else 5, i * 1.7)
            nh = (7, 6, 5, 4)[min(3, len(t.far) // 30)]; m = 0 if len(t.far) < 48 else min(len(t.far), int(budget[2] * snow[2] / nh)); g = (len(t.far) / max(m, 1)) ** .4
            for i in np.linspace(0, len(t.far) - 1, m).astype(int): c, a, b, h, y, p = t.far[i]; K.hat(sn, c, a * g, b * g, h, y, p, t.wind, nh, i * 1.7)
        elif has:
            X, F = t.snow.lod(int(budget[lod] * snow[lod])); N = K.vnormals(X, F)
            if lod: N = unit(N + UP * .15)
            sn.add(X, F, X[:, :2] / 4 + X[:, 2:] * .1, N, K.SNOWC(N), t.wind(X))
        left = budget[lod] - wood.tris() - sn.tris() - leaf.tris(); per = segs[lod] * 2; n = min(len(t.cards), max(0, left // per), cardmax[lod]); cs = sorted(t.cards, key=lambda c: c.pr)[:n]; f = min(1.75, (len(t.cards) / max(n, 1)) ** .36) * (cardscale if lod else 1)
        solid = [K.Buf.get(b) for b in (wood, sn) if b.n] + ([leaf.get()] if leaf.n else [])
        if lod == 0: K.occlude([wood, sn], solid, ao); 
        else: K.occlude([wood, sn], solid, ao, 12)
        for c in cs: K.put_card(leaf, c, segs[lod], t.wind, f, root)
        parts = {m: b.get() for m, b in (('bark_a', wood), ('snow_cap', sn), (t.leaf, leaf)) if b.n}; nodes.append((name + ('', '_lod1', '_lod2')[lod], parts)); print(f'[{name}] lod{lod}: wood {wood.tris()} snow {sn.tris()} leaf {leaf.tris()} (cards {n}/{len(t.cards)} x{f:.2f}) = {wood.tris() + sn.tris() + leaf.tris()}')
        assert wood.tris() + sn.tris() + leaf.tris() <= budget[lod], (name, lod)
    P, F = [], []; n = 0
    for b in t.br:
        if b.level > 1 or b.R[min(2, len(b.R) - 1)] < colr: continue
        m = max(2, int((b.R > .045).sum())); ix = np.unique(np.linspace(0, m - 1, min(m, 7 if b.level == 0 else 4)).astype(int)); X, f = K.solid(b.P[ix], np.maximum(b.R[ix], .06) + (.02 if b.level == 0 else .035), 6 if b.level == 0 else 4); P.append(X); F.append(f + n); n += len(X)
    X = np.concatenate(P); F = np.concatenate(F); nodes.append((name + '_col', {'col': (X, F, None, None, None, None)})); print(f'[{name}] col {len(F)} tris, {time.time() - t0:.1f} s', flush=True); return nodes

# ------------------------------------------------------------------ foliage groups
def pine_pad(t, c, R, az, z0=0., dark=1., snowk=1., n=None, fan=PI):
    """one cloud of a black pine: spokes of twigs, dark needles below and at the rim, a thick cushion of snow on top"""
    r = t.rng; n = n or int(round(lerp(5, 8, sstep(.6, 1.4, R)))); c = A(c, float); mid = c - UP * R * .5; t.far.append((c + UP * R * .02, R * .98, R * .90, R * .38 * snowk, az, 0.)); t.cores.append((c - UP * R * .05, R * .62, R * .56, R * .12, az, A([1, 1, 1.]) * dark))
    t.snow.lump(c + UP * R * .10, R * .60, R * .52, R * .26 * snowk, az)
    for i in range(n):
        a = az + (i + r.uniform(-.25, .25)) / n * 2 * fan; l = R * r.uniform(.78, 1.12) * (1.1 if math.cos(a - az) > .3 else .92); d = pol(a, r.uniform(-.06, .10)); q = c + d * l * .55
        t.snow.lump(q + UP * R * r.uniform(.0, .10), l * .36, R * r.uniform(.20, .28), R * r.uniform(.13, .20) * snowk, a, r.uniform(-.1, .1)); t.snow.lump(c + pol(a + r.uniform(-.25, .25)) * l * .82 - UP * R * .02, R * r.uniform(.14, .22), R * r.uniform(.12, .18), R * r.uniform(.09, .13) * snowk, a)
        L = l * .98; o = c + d * l * .24 - UP * R * .19; tn = A([1, 1, 1.]) * dark * r.uniform(.85, 1.05)
        t.card(f'pine{r.integers(2)}', o, d, L, r.choice((-1, 1)) * r.uniform(.25, .85), .08, mid, tn); t.card('pine_flat', o - UP * R * .06, pol(a + .2, -.04), L * 1.08, PI / 2 + r.uniform(-.6, .6), .16, mid, tn * .82, flip=r.random() < .5)
        t.card(('pine0', 'pine_flat', 'pine_flat')[i % 3], c + pol(a + PI / n) * l * .30 - UP * R * .17, pol(a + PI / n, .0), L * .86, r.choice((-1, 1)) * r.uniform(.5, 1.0), .08, mid, tn)
    for i in range(max(3, n // 2)): a = r.uniform(0, 2 * PI); t.card('pine_flat', c - UP * R * .18, pol(a, -.12), R * .95, r.uniform(-.5, .5), .05, mid, A([1, 1, 1.]) * .74 * dark)

def pine_limb(t, p, az, el, L, r0, npad, R, sub=.7, bend=-.25, tip=.35, pr=.3, pads=True):
    r = t.rng; P = path(p, az, el, L, max(6, int(L / .42)), r, bend, .13, tip); b = t.branch(P, r0, r0 * .32, 1, parent_r=pr, snow=.9); pad = []
    pad.append((P[-1], R)); k = npad - 1
    for i in range(k):
        f = lerp(.42, .84, (i + .5) / max(k, 1)); q, d = at(P, f); s = 1 if (i + int(az * 10)) % 2 else -1; a = math.atan2(d[1], d[0]) + s * r.uniform(.65, 1.05); l = L * lerp(.46, .26, f) * r.uniform(.85, 1.15) * sub / .7; Q = path(q, a, r.uniform(0, .25), l, 5, r, -.1, .12, .3); t.branch(Q, r0 * lerp(.62, .36, f), r0 * .16, 2, parent_r=r0 * .6, snow=.8); pad.append((Q[-1], R * r.uniform(.72, .95)))
    for q, Rr in pad: pine_pad(t, q + UP * Rr * .10, Rr, az + r.uniform(-.3, .3))
    return b

def pine_a(name):
    t = Tree(11, 'leaf_conifer', 11, 4.); r = t.rng; P = A([[0, 0, -.2], [.02, 0, .5], [.16, .06, 1.8], [.30, .02, 3.3], [.10, -.12, 4.9], [-.16, -.05, 6.4], [-.10, .10, 7.9], [.10, .06, 9.2], [.16, .0, 10.0]]); t.trunk = P
    t.branch(P, .36, .07, 0, snow=.0, lobes=5, flare=.42, pw=.85, knob=.06, tint=(1, .93, .9)); az = .4
    for i in range(13):
        f = i / 12; z = lerp(3.2, 9.5, f ** .95); q = A([np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1]), z]); L = (3.0 * (1 - f) ** .62 + .75) * r.uniform(.84, 1.1); pine_limb(t, q, az, lerp(.10, .55, f), L, lerp(.125, .05, f), 3 if L > 2.2 else 2 if L > 1.4 else 1, lerp(1.22, .86, f) * r.uniform(.9, 1.12), pr=.22); az += GA + r.uniform(-.35, .35)
    pine_pad(t, P[-1] + UP * .25, .92, 0, n=7); pine_pad(t, P[-2] + A([-.45, .35, .2]), .7, 2)
    for z, a in ((2.4, 2.), (2.9, 4.6)): t.branch(path((np.interp(z, P[:, 2], P[:, 0]), 0, z), a, .3, .75, 5, r), .05, .02, 2, snow=.9, parent_r=.24)          # dead stubs
    return finish(name, t, snow=(.36, .36, .40), segs=(3, 2, 1), coref=.25)
def pine_b(name):
    t = Tree(23, 'leaf_conifer', 8, 3.4); r = t.rng; P = A([[-1.0, 0, -.2], [-.96, 0, .4], [-.62, .08, 1.5], [-.10, .04, 2.6], [.55, -.10, 3.6], [.95, -.05, 4.7], [.95, .10, 5.8], [.75, .06, 6.8]]); t.trunk = P
    t.branch(P, .30, .06, 0, snow=0, lobes=4, flare=.45, knob=.06, tint=(1, .93, .9))
    for z, a, L, n, R in ((2.7, 2.7, 1.5, 1, .72), (3.3, .1, 1.9, 2, .95), (3.9, 3.5, 2.3, 3, .95), (4.4, 1.5, 1.8, 2, .9), (4.9, -1.2, 1.9, 2, .92), (5.5, .3, 1.5, 2, .85), (5.9, 2.9, 1.6, 2, .85), (6.4, 4.6, .9, 1, .75)): pine_limb(t, (np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1]), z), a, .15, L, .035 + .024 * L, n, R, pr=.18)
    pine_pad(t, P[-1] + UP * .25, .85, 0, n=6); return finish(name, t, snow=(.38, .38, .40))
def pine_c(name):
    t = Tree(37, 'leaf_conifer', 6, 4.6); r = t.rng; CR = 1; P = A([[-.4, 0, -.2], [-.42, 0, .35], [-.05, .10, 1.0], [.62, .06, 1.55], [.80, -.10, 2.2], [.25, -.16, 2.8], [-.35, .02, 3.3], [-.30, .12, 4.0], [.12, .05, 4.6]]); t.trunk = P
    t.branch(P, .37, .09, 0, snow=.7, lobes=5, flare=.50, knob=.085, pw=.9, tint=(1, .93, .9))
    def limb(i, f, pts, r0, pads):
        q = at(P, f)[0]; X, _ = K.smooth(np.vstack([q, A(pts)]), np.ones(len(pts) + 1), .4); t.branch(X, r0, r0 * .35, 1, parent_r=.2, snow=.9, knob=.05)
        for x, y, z, R in pads: c = A([x, y, z]); j = int(np.argmin(np.linalg.norm(X - c, axis=1))); (np.linalg.norm(X[j] - c) > .35) and t.branch(path(X[j], math.atan2(*(c - X[j])[1::-1]), .25, np.linalg.norm(c - X[j]), 4, r, 0, .05), r0 * .5, r0 * .25, 2, snow=.8); pine_pad(t, c + UP * .12, R, math.atan2(y, x), snowk=1.12)
    limb(0, .40, [(1.6, .2, 1.75), (2.5, .1, 1.95), (3.4, .3, 1.9)], .15, [(3.45, .3, 1.95, 1.08), (2.3, -.75, 2.05, .82), (2.1, .95, 2.15, .80)])
    limb(1, .55, [(.0, -.9, 2.5), (-.4, -1.7, 2.6), (-.3, -2.4, 2.55)], .11, [(-.3, -2.35, 2.6, 1.0), (.75, -1.6, 2.75, .72)])
    limb(2, .66, [(-1.1, .2, 3.1), (-2.1, .3, 3.0), (-3.2, .1, 3.05)], .13, [(-3.25, .1, 3.05, 1.08), (-2.2, 1.0, 3.2, .85), (-1.9, -.7, 3.3, .75)])
    limb(3, .60, [(.4, .8, 2.9), (.5, 1.7, 3.1), (.2, 2.5, 3.1)], .11, [(.2, 2.45, 3.15, .98), (1.2, 1.4, 3.25, .75)])
    limb(4, .84, [(.5, -.2, 4.0), (1.4, -.3, 4.1)], .09, [(1.55, -.3, 4.15, .98)]); limb(5, .88, [(-.9, .1, 4.2), (-1.4, .2, 4.35)], .07, [(-1.4, .15, 4.4, .82)]); pine_pad(t, A([.12, .05, 4.95]), 1.12, 0, n=8, snowk=1.15)
    return finish(name, t, snow=(.42, .40, .42), steps=((.22, .30, .32, .34), (.6, .8, 1.2, 9), (.9, 1.2, 9, 9)))

def cedar(name, seed, H, Rm, n, z0, r0, voxel):
    t = Tree(seed, 'leaf_conifer', H, Rm); r = t.rng; P = A([[0, 0, -.2], [0, 0, .6], [.05, .02, H * .25], [-.04, .04, H * .5], [.03, -.02, H * .75], [0, 0, H - .9]]); t.trunk = P; P2, _ = K.smooth(P, np.ones(len(P)), 1.); t.trunk = P2
    t.branch(P2, r0, .05, 0, snow=0, lobes=6, flare=.45, knob=.04, pw=.85, tint=(1, .84, .78)); az = 0.
    for i in range(n):
        f = (i + .5) / n; z = lerp(z0, H - .75, f ** .94); L = (Rm * .98 * (1 - f) ** .72 * sstep(-.22, .12, f) + .42) * r.uniform(.80, 1.12); q = A([np.interp(z, P2[:, 2], P2[:, 0]), np.interp(z, P2[:, 2], P2[:, 1]), z]); el = lerp(-.10, .50, f ** 1.6) + r.uniform(-.10, .10); B = path(q, az, el, L, 7, r, -.95, .07, .30)
        t.branch(B, .018 + .020 * L, .012, 1 if L > 1.6 else 2, snow=0, parent_r=.12, tint=(.9, .8, .75)); yaw = math.atan2(*(B[-1] - B[0])[1::-1]); tn = A([1, 1, 1.]) * r.uniform(.80, 1.05) * lerp(.86, 1.05, f); mid = q - UP * .9; dd = unit(B[-1] - B[1]); pitch = math.asin(dd[2])
        for g, w, h in ((.50, .22, .13), (.80, .21, .12)): c, _ = at(B, g); t.snow.lump(c + UP * .07, L * .24 + .08, (w * L * .54 + .09) * r.uniform(.85, 1.2), h * r.uniform(.8, 1.3) + .02 * L, yaw + r.uniform(-.15, .15), pitch * .8)
        if L > 1.1:
            for s in (-1, 1):
                g = r.uniform(.42, .72); c, _ = at(B, g); a = yaw + s * r.uniform(.55, .9); l = L * r.uniform(.36, .50); t.snow.lump(c + pol(a, -.15) * l * .55 + UP * .02, l * .42, l * .22 + .04, .09, a, -.22); t.card(f'cedar{r.integers(2)}', c - UP * .02, pol(a, -.18), l * 1.35, r.uniform(-.5, .5), .22, mid, tn); t.card('cedar_flat', c - UP * .05, pol(a, -.22), l * 1.35, PI / 2 + r.uniform(-.5, .5), .2, mid, tn * .8)
        o, _ = at(B, .16); t.far.append((at(B, .62)[0] + UP * .05, L * .50 + .06, L * .20 + .10, .14 + .05 * L, yaw + r.uniform(-.2, .2), pitch)) if i % 4 != 1 or L < 1 else None; t.cores.append((at(B, .55)[0] - UP * (.13 + .02 * L), L * .27, L * .15 + .05, .08 + .02 * L, yaw, tn * .72, pitch)) if L > .8 else None
        t.card(f'cedar{r.integers(2)}', o, dd, L * 1.05, r.uniform(-.35, .35), .08, mid, tn); t.card(f'cedar{r.integers(2)}', o - UP * .04, unit(dd + pol(yaw + PI / 2) * r.choice((-1, 1)) * .28), L * 1.0, r.choice((-1, 1)) * r.uniform(.5, .9), .12, mid, tn * .92); t.card('cedar_flat', o - UP * .08, dd, L * 1.12, PI / 2 + r.uniform(-.3, .3), .12, mid, tn * .74); L > 1. and t.card('cedar_flat', at(B, .38)[0] - UP * .05, unit(pol(yaw + r.uniform(-.5, .5), -.75)), L * .62, r.uniform(-.6, .6), .1, mid, tn * .8); az += GA + r.uniform(-.3, .3)
    for z in np.arange(z0 + .5, H - 1.2, 1.15): f = (z - z0) / (H - z0); w = Rm * .19 * (1 - f) ** .8 + .10; [t.card('cedar_flat', A([0, 0, z + r.uniform(0, 1.)]) + pol(q_) * w * .7, unit(pol(q_ + r.uniform(-.4, .4), -.9)), Rm * .52 * (1 - f) ** .7 + .35, r.uniform(-.5, .5) + PI / 2 * (j_ % 2), .05, A([0, 0, z - .5]), A([1, 1, 1.]) * .8) for j_ in range(5) for q_ in (j_ * 1.256 + z * 2,)]; t.cores.append((A([np.interp(z, P2[:, 2], P2[:, 0]), np.interp(z, P2[:, 2], P2[:, 1]), z]), w, w, .85, z * 3, A([1, 1, 1.]) * .85, 0., 1))          # dark heart around the stem
    top = P2[-1]; t.snow.lump(top + UP * .35, .16, .16, .45); t.snow.lump(top + UP * .0, .30, .30, .3)
    for i in range(5): t.card(f'cedar{i % 2}', top - UP * .25, pol(i * 1.256, .95), 1.15, r.uniform(-.4, .4), .1, top - UP * .5)
    for i in range(6): a = r.uniform(0, 6.28); z = lerp(1.8, z0, i / 6); t.branch(path((0, 0, z), a, .05, r0 + r.uniform(.25, .7), 5, r), .055, .022, 2, snow=0, tint=(1, .84, .78))
    return finish(name, t, budget=(12500, 3000, 720), snow=(.52, .42, .42), segs=(3, 2, 1), coref=.22, colr=.051, cseg=(6, 3), sides=((14, 4, 3, 3), (7, 3, 0, 0), (5, 0, 0, 0)), steps=((.6, 1.2, 1.2, .5), (2.4, 1.4, 9, 9), (5., 9, 9, 9)), voxel=voxel, k=.06, amp=.014, ao=1.4)
def cedar_a(name): return cedar(name, 41, 21., 2.75, 68, 4.4, .46, .085)
def cedar_b(name): return cedar(name, 57, 16., 2.3, 58, 2.9, .36, .075)

def ramify(t, P, r0, level, n, spread, lenk, bend, wob, tip, f0=.25, up=.25, snow=1., tint=(1, 1, 1), rk=.6, npt=6):
    """side branches alternating along P -> list of new axes"""
    r = t.rng; out = []; L0 = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); roll = r.uniform(0, 6.28)
    for i in range(n):
        f = lerp(f0, .96, (i + .5) / n) + r.uniform(-.03, .03); q, d = at(P, f); roll += PI + r.uniform(-.7, .7); s = unit(np.cross(d, UP) + 1e-3); u = np.cross(s, d); v = unit(d * math.cos(spread) + (s * math.cos(roll) + u * math.sin(roll) * .55) * math.sin(spread) + UP * up); L = L0 * lenk * lerp(1.05, .55, f) * r.uniform(.8, 1.2); Q = path(q, math.atan2(v[1], v[0]), math.asin(np.clip(v[2], -1, 1)), L, npt, r, bend, wob, tip); rr = r0 * lerp(rk, rk * .55, f); t.branch(Q, rr, max(rr * .30, .006), level, parent_r=r0 * .7, snow=snow, tint=tint); out.append((Q, rr))
    return out
def sprays(t, Q, cells, L, k=(.35, .7, 1.), tint=(1, 1, 1), droop=.05, soft=1., cross=True, el=0.):
    r = t.rng
    for f in k:
        q, d = at(Q, f); a = math.atan2(d[1], d[0]) + (r.uniform(-.8, .8) if f < .99 else r.uniform(-.2, .2)); e = math.asin(np.clip(d[2], -.8, .8)) * .7 + el + r.uniform(-.15, .15); l = L * r.uniform(.8, 1.2); mid = q - UP * .6 - pol(a) * .3; tn = A(tint) * r.uniform(.9, 1.); t.card(cells[r.integers(len(cells))], q, pol(a, e), l, r.uniform(-.35, .35), droop, mid, tn)
        if cross and r.random() < .5: t.card(cells[r.integers(len(cells))], q, pol(a + r.choice((-1, 1)) * r.uniform(.5, 1.1), e), l * .85, r.choice((-1, 1)) * r.uniform(.5, 1.2), droop, mid, tn)

def bare(name, seed, H, R, r0, P, limbs, tint):
    t = Tree(seed, 'leaf_winter', H, R); r = t.rng; P = A(P, float); t.trunk = P; t.branch(P, r0, r0 * .30, 0, snow=.3, lobes=5, flare=.5, knob=.05, tint=tint)
    for f, az, el, L in limbs:
        q, _ = at(P, f); rr = r0 * lerp(.62, .34, f) * min(1, L / 3 + .15); X = path(q, az, el, L, 9, r, -.35, .12, .30); t.branch(X, rr, .02, 1, parent_r=r0 * .7, tint=tint); sprays(t, X, ('bare0', 'bare1'), 1.35, (1.,))
        for Q, r2 in ramify(t, X, rr, 2, 5, .85, .50, -.15, .14, .2, tint=tint, up=.15):
            sprays(t, Q, ('bare0', 'bare1'), 1.30, (.40, .72, 1.)); r.random() < .5 and t.card('bare_flat', at(Q, .5)[0], unit(Q[-1] - Q[1]), 1.3, PI / 2 + r.uniform(-.4, .4), .05, Q[0] - UP * .5)
            for W, _ in ramify(t, Q, r2, 3, 3, .8, .45, 0, .16, .1, tint=tint, npt=5, up=.12): sprays(t, W, ('bare0', 'bare1'), 1.05, (.5, 1.), cross=False)
        for g in (.28, .5, .72): c, d = at(X, g + r.uniform(-.06, .06)); t.snow.lump(c + UP * (rr * .7 + .02), r.uniform(.16, .28), .07 + rr * .9, .06 + rr * .45, math.atan2(d[1], d[0]), math.asin(d[2]))
    c, _ = at(P, .97); t.snow.lump(c + UP * .02, .2, .15, .12)
    return finish(name, t, snow=(.13, .10, .10), sides=((12, 7, 4, 3), (7, 4, 3, 0), (4, 3, 0, 0)), steps=((.35, .36, .42, .5), (.9, .8, .9, 9), (3., 1.5, 9, 9)), voxel=.05, k=.04, amp=.02, rim=(5, 3, 3), root=.9, rw=1.25, rh=.045, cardmax=(620, 330, 170))
def bare_a(name): return bare(name, 63, 9, 4.2, .30, [[0, 0, -.2], [.02, 0, .5], [.12, .05, 1.6], [.02, .10, 2.8], [-.14, .02, 4.2], [.02, -.06, 5.6], [.10, 0, 6.8], [.05, .05, 7.7]], [(.30, .3, .55, 3.3), (.38, 2.6, .5, 3.4), (.46, 4.5, .55, 3.2), (.56, 1.4, .65, 2.9), (.64, 3.6, .7, 2.7), (.74, 5.6, .75, 2.4), (.84, .7, .9, 2.0), (.92, 2.9, .9, 1.7), (.99, 5., 1.2, 1.3)], (1., .95, .94))
def bare_b(name): return bare(name, 71, 7, 3.2, .21, [[0, 0, -.2], [0, 0, .4], [-.12, .04, 1.2], [-.22, .06, 2.1], [-.02, -.02, 3.1], [.16, .02, 4.2], [.12, .05, 5.2]], [(.28, 3.2, .55, 2.5), (.38, .2, .55, 2.6), (.48, 1.8, .6, 2.4), (.60, 4.6, .65, 2.3), (.72, 5.9, .8, 1.9), (.84, 2.7, .85, 1.7), (.98, .9, 1.15, 1.3)], (.92, .86, .84))

def maple_a(name):
    t = Tree(83, 'leaf_winter', 7, 3.6); r = t.rng; P = A([[0, 0, -.2], [0, 0, .35], [.12, .04, 1.0], [.06, .10, 1.8], [-.10, .04, 2.7], [.02, -.04, 3.7], [.08, 0, 4.7]]); t.trunk = P; tint = (.92, .84, .82); t.branch(P, .24, .06, 0, snow=.3, lobes=5, flare=.5, tint=tint)
    for f, az, el, L in ((.30, .2, .55, 3.0), (.36, 2.4, .5, 3.1), (.44, 4.3, .5, 2.9), (.54, 1.3, .6, 2.6), (.62, 3.3, .65, 2.5), (.72, 5.4, .7, 2.3), (.82, .5, .8, 1.8), (.90, 2.6, .85, 1.6), (.98, 4.6, 1.1, 1.3)):
        q, _ = at(P, f); rr = .24 * lerp(.55, .32, f); X = path(q, az, el, L, 8, r, -.55, .10, .15); t.branch(X, rr, .018, 1, parent_r=.18, tint=tint); tips = [(X[-1], az, .95)]
        for Q, _ in ramify(t, X, rr, 2, 4, .95, .46, -.2, .12, .1, tint=tint, up=.08): tips.append((Q[-1], math.atan2(*(Q[-1] - Q[0])[1::-1]), r.uniform(.72, .95)))
        for c, a0, R in tips:
            mid = c - UP * .5; n = 6
            for i in range(n):
                a = a0 + (i + r.uniform(-.3, .3)) / n * 2 * PI; tn = A([1, 1, 1.]) * r.uniform(.82, 1.); t.card(('maple0', 'maple1', 'maple_flat', 'maple_flat')[r.integers(4)], c + pol(a) * R * .10, pol(a, r.uniform(-.12, .1)), R * 1.12, r.choice((-1, 1)) * r.uniform(.45, 1.05), .12, mid, tn)
                if i % 2 == 0: t.card('maple_flat', c + pol(a + .5) * R * .06 - UP * .05, pol(a + .5, -.05), R * 1.15, PI / 2 + r.uniform(-.4, .4), .12, mid, tn * .85)
            t.snow.lump(c + UP * .08 + pol(a0 + 2) * R * .12, R * .52, R * .42, .15, a0)
            for i in range(3): a = r.uniform(0, 6.28); t.snow.lump(c + pol(a) * R * r.uniform(.45, .7) + UP * .02, R * .24, R * .18, .085, a, -.12)
    return finish(name, t, snow=(.32, .30, .32), sides=((12, 7, 4, 0), (7, 4, 3, 0), (4, 3, 0, 0)), voxel=.06, k=.04, amp=.03, cardmax=(520, 300, 200), root=.7)

def persimmon_a(name):
    t = Tree(97, 'leaf_winter', 6.5, 3.2); r = t.rng; P = A([[0, 0, -.2], [0, 0, .35], [.16, 0, 1.0], [.10, .10, 1.7], [-.14, .06, 2.5], [-.06, -.08, 3.4], [.12, 0, 4.3]]); t.trunk = P; tint = (.86, .76, .72); t.branch(P, .23, .07, 0, snow=.4, lobes=4, flare=.45, knob=.07, tint=tint); hang = []
    for f, az, el, L in ((.34, .5, .6, 2.6), (.44, 2.7, .55, 2.7), (.52, 4.6, .6, 2.6), (.64, 1.6, .75, 2.2), (.72, 3.6, .8, 2.1), (.82, 5.7, .85, 1.9), (.97, 2.2, 1.15, 1.6)):
        q, _ = at(P, f); rr = .23 * lerp(.55, .34, f); X = path(q, az, el, L, 9, r, -.75, .20, .0); t.branch(X, rr, .018, 1, parent_r=.16, tint=tint, knob=.07)
        for Q, r2 in ramify(t, X, rr, 2, 5, .95, .46, -.75, .20, 0, tint=tint, up=.15):
            hang += [(Q, g) for g in (.45, .7, .86, 1.)]; sprays(t, Q, ('bare0', 'bare1'), .85, (.55, 1.), cross=False, el=-.1)
            for W, _ in ramify(t, Q, r2, 3, 3, .9, .5, -1.0, .18, 0, tint=tint, npt=5, up=.05): hang += [(W, g) for g in (.55, .8, 1.)]; r.random() < .4 and sprays(t, W, ('bare0', 'bare1'), .6, (1.,), cross=False, el=-.2)
        for g in (.35, .65): c, d = at(X, g); t.snow.lump(c + UP * (rr * .7 + .02), .2, .06 + rr * .9, .05 + rr * .45, math.atan2(d[1], d[0]), math.asin(d[2]))
    for Q, g in hang:
        if r.random() < .62: q, _ = at(Q, g); t.fruits.append((q + A([r.uniform(-.04, .04), r.uniform(-.04, .04), -r.uniform(.07, .13)]), r.uniform(.062, .080), r.random()))
    def fruits(lod, wood, sn, leaf):
        fr = sorted(t.fruits, key=lambda x: x[2] * 97 % 1)[:(125, 90, 38)[lod]]; nu, nv = ((7, 4), (5, 3), (4, 2))[lod]; k = (1., 1.25, 2.0)[lod]; th = np.linspace(0, 2 * PI, nu + 1); ph = np.linspace(-PI / 2, PI / 2, nv + 1); S = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.repeat(np.sin(ph)[:, None], nu + 1, 1)], -1).reshape(-1, 3)
        F = [(i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1) for i in range(1, nv) for j in range(nu)] + [(i * (nu + 1) + j, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j) for i in range(nv - 1) for j in range(nu)]
        for q, R, h in fr:
            col = lerp(A([.80, .055, .012]), A([.98, .15, .02]), h); X = q + S * A([1, 1, .84]) * R * k; cc = col * (.72 + .28 * S[:, 2:])
            if lod: cc = np.where(S[:, 2:] > .9, A([.95, .97, 1.]), cc)          # the snow cap is only painted at a distance
            leaf.add(X, F, np.tile(A([.875, T.SH / 4]), (len(X), 1)), S, cc, t.wind(X) + .12)
            if lod == 0: m = nu + 1; cap = S[-2 * m:]; rows = 2; Y = q + UP * R * k * .12 + cap * A([1.22, 1.22, 1.08]) * R * k; Fc = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1) for i in range(rows - 1) for j in range(nu)] + [(i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(rows - 2) for j in range(nu)]; sn.add(Y, Fc, Y[:, :2] / 4, cap, K.SNOWC(cap), t.wind(Y) + .12)
            if lod == 0: s = R * .06; Z = A([q + UP * R * .8 + A([math.cos(a) * s, math.sin(a) * s, 0]) for a in (0, 2.1, 4.2)] + [q + UP * (R * .8 + .09)]); wood.add(Z, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], np.zeros((4, 2)), unit(Z - q), A(tint) * .7, t.wind(Z) + .12)
    t.extra.append(fruits); return finish(name, t, snow=(.08, .08, .10), sides=((12, 7, 4, 3), (7, 4, 3, 0), (4, 3, 0, 0)), steps=((.32, .30, .36, .36), (.8, .7, .9, 9), (1.2, 1.1, 9, 9)), voxel=.05, k=.04, amp=.02, root=.9, rw=1.25, rh=.04, cardmax=(260, 140, 90))

def plum_a(name):
    t = Tree(103, 'leaf_winter', 5, 2.6); r = t.rng; P = A([[-.3, 0, -.2], [-.3, 0, .3], [-.05, .05, .8], [.30, .02, 1.25], [.26, -.12, 1.8], [-.04, -.10, 2.25], [-.12, .06, 2.8], [.10, .10, 3.3]]); t.trunk = P; tint = (.50, .45, .46); t.branch(P, .23, .07, 0, snow=.8, lobes=4, flare=.5, knob=.10, tint=tint)
    for f, az, el, L in ((.36, .1, .5, 1.9), (.46, 1.7, .45, 1.8), (.54, -1.4, .5, 1.9), (.64, 3.2, .4, 2.0), (.76, 2.2, .7, 1.6), (.84, 4.6, .7, 1.6), (.96, .8, .9, 1.4)):
        q, _ = at(P, f); rr = .23 * lerp(.52, .36, f); X = path(q, az, el, L, 9, r, -.2, .26, .4); t.branch(X, rr, .020, 1, parent_r=.15, tint=tint, knob=.09); sprays(t, X, ('plum0', 'plum1'), .95, (.55, .8, 1.), el=.1)
        for Q, _ in ramify(t, X, rr, 2, 5, .8, .52, .35, .18, .3, tint=tint, up=.45): sprays(t, Q, ('plum0', 'plum1'), .86, (.25, .5, .75, 1.), el=-.05)
        for g in (.3, .6): c, d = at(X, g); t.snow.lump(c + UP * (rr * .7 + .03), .20, .06 + rr, .06 + rr * .5, math.atan2(d[1], d[0]), math.asin(d[2]))
    return finish(name, t, snow=(.12, .12, .12), sides=((12, 8, 5, 3), (7, 5, 3, 0), (5, 3, 0, 0)), steps=((.20, .20, .26, .3), (.5, .45, .6, 9), (.75, .8, 9, 9)), voxel=.045, k=.035, amp=.02, root=.85, rw=1.2, rh=.045, cardmax=(520, 330, 200))

def bamboo(name, seed, H, n, spread, lean, csize):
    t = Tree(seed, 'leaf_conifer', H, 1.8); r = t.rng; t.trunk = A([[0, 0, 0], [0, 0, H]], float); culms = []; bow = .5
    for i in range(n):
        a = (i * GA + r.uniform(-.4, .4) + PI) % (2 * PI) - PI; p = pol(a) * spread * math.sqrt((i + .3) / n); h = H * r.uniform(.88, 1.20); d = lerp(a, bow, .62) if i else bow; d += r.uniform(-.35, .35); Lk = lean * r.uniform(.6, 1.25); s = np.linspace(0, 1, 15); X = A([[p[0] + math.cos(d) * Lk * k ** 2.3, p[1] + math.sin(d) * Lk * k ** 2.3, -.15 + h * (k - .30 * (Lk / lean) * k ** 5)] for k in s]); R0 = r.uniform(.036, .054); culms.append((X, R0, d))
        for j in range(5): f = lerp(.62, .99, j / 4); c, v = at(X, f); t.snow.lump(c + UP * .05, .26, .10, .08, d, math.asin(v[2]) * .9) if f > .75 else None
        m = 15
        for j in range(m):
            f = lerp(.34, .99, (j / (m - 1)) ** .85); c, v = at(X, f); b = j * 2.6 + r.uniform(-.6, .6); L = lerp(1.05, .72, f) * csize * r.uniform(.8, 1.2) * (1.15 if j == m - 1 else 1); e = lerp(.35, .0, f); dr = pol(b, e) if j < m - 1 else unit(v + pol(d, -.3)); tn = A([1, 1, 1.]) * r.uniform(.8, 1.05); mid = c - UP * .7
            t.card(f'bamboo{r.integers(2)}', c, dr, L, r.uniform(-.4, .4), .32, mid, tn); r.random() < .55 and t.card(f'bamboo{r.integers(2)}', c, pol(b + r.uniform(1.6, 3.), e - .1), L * .85, r.uniform(-.7, .7), .35, mid, tn * .85)
            if j > 2 and (j % 2 or r.random() < .35): q = c + pol(b, e * .4) * L * .42 + UP * .03; t.snow.lump(q, L * .32, L * .15, .10, b, -.18); t.far.append((q, L * .42, L * .2, .13, b, -.25)); r.random() < .6 and t.snow.lump(q + pol(b, -.4) * L * .3, L * .16, L * .10, .06, b, -.4)
    def culm(lod, wood, sn, leaf):
        for X, R0, d in culms:
            sd = (7, 5, 3)[lod]; P, _ = K.smooth(X, np.ones(len(X)), .33) if lod == 0 else (X[::(2, 4)[lod - 1]] if (len(X) - 1) % (2, 4)[lod - 1] == 0 else np.vstack([X[::(2, 4)[lod - 1]], X[-1:]]), 0); T_, Nn, Bn, S = K.frames(P); th = np.linspace(0, 2 * PI, sd + 1); L = S[-1]
            for i in range(len(P) - 1):          # one internode per segment: swollen joint at both ends, pale ring in the picture
                q = []; uvs = []; nn = []
                for e, k in ((0, i), (1, i + 1)): R = R0 * (1 - .72 * (S[k] / L) ** 1.3) * (1.0 if lod else (1.14 if e else .97)); D = Nn[k] * np.cos(th)[:, None] + Bn[k] * np.sin(th)[:, None]; q.append(P[k] + D * R); nn.append(D); uvs.append(K.patch_uv('culm', np.full(sd + 1, .03 + .93 * e if lod == 0 else .3 + .3 * e), .04 + .92 * th / (2 * PI)))
                m = sd + 1; F = [(j, j + 1, m + j + 1) for j in range(sd)] + [(j, m + j + 1, m + j) for j in range(sd)]; Q = np.vstack(q); zz = np.clip((Q[:, 2:] + .1) / 2.2, 0, 1); leaf.add(Q, F, np.vstack(uvs), np.vstack(nn), lerp(.55, 1., zz) * A([.95, 1, 1.]), t.wind(Q))
    t.extra.append(culm); 
    # rigid collision posts: the lower part of the culms
    nodes = finish_bamboo(name, t, culms); return nodes
def finish_bamboo(name, t, culms):
    for X, R0, d in culms: b = Branch(X[:8], R0 + .03, R0 + .03, 0, snow=0); b.R[:] = R0 + .03; b.ghost = True; t.br.append(b)
    keep = t.br; real = K.tube; K.tube = lambda buf, b, *a: None if getattr(b, 'ghost', False) else real(buf, b, *a)
    try: n = finish(name, t, budget=(6200, 1450, 500), segs=(3, 1, 1), snow=(.36, .40, .24), voxel=.055, k=.045, amp=.012, cardmax=(400, 240, 100), root=.75)
    finally: K.tube = real
    return n
def bamboo_a(name): return bamboo(name, 113, 11., 9, .5, 1.45, .82)
def bamboo_b(name): return bamboo(name, 127, 9., 7, .42, 1.3, .74)

SPECIES = [pine_a, pine_b, pine_c, cedar_a, cedar_b, bare_a, bare_b, maple_a, persimmon_a, plum_a, bamboo_a, bamboo_b]
def main():
    av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = dict(a.split('=', 1) for a in av if '=' in a); only = opt.get('only', '').split(',') if 'only' in opt else None; bpy.ops.wm.read_factory_settings(use_empty=True); T.ensure(); nodes = []
    for f in SPECIES:
        if not only or f.__name__ in only: nodes += f(f.__name__)
    used = {m for _, p in nodes for m in p}; K.write_glb(opt.get('out', os.path.join(os.path.dirname(HERE), 'public', 'models', 'trees.glb')), nodes, {m: K.webp(m) for m in ('leaf_conifer', 'leaf_winter') if m in used})
if __name__ == '__main__': main()
