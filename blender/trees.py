"""trees.glb: the trees of Japan under snow. Every species is a skeleton of branches + lumps of snow + foliage (cards, folded fronds, needle tufts); LOD0 and LOD1 are meshed from the
same lists, LOD2 is a set of crossed pictures of LOD0 with a normal map (trees_far.py). Atlases: trees_tex.py, barks: trees_bark.py, tools: trees_core.py, newer species: trees_japan.py.
  Blender -b --factory-startup -P blender/trees.py                      everything -> public/models/trees.glb (several minutes)
  ... -- make=pine_a,bare_a                                             only meshes these species into the cache ($TMPDIR/yukikage-trees)
  ... -- pack [only=pine_a,bare_a] [out=/tmp/t.glb]                     pictures for the far LOD + GLB from the cache"""
import bpy, os, sys, math, time, pickle, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; CACHE = os.path.join(tempfile.gettempdir(), 'yukikage-trees')
import trees_tex as T, trees_core as K
from trees_core import A, UP, Branch, Card, path, at, pol, unit, lerp, sstep
PI = math.pi; GA = 2.399963; ONE = A([1, 1, 1.])

class Tree:
    def __init__(s, seed, leaf, H, R, bark='bark_a'): s.rng = np.random.default_rng(seed); s.leaf, s.H, s.Rm, s.bark = leaf, H, R, bark; s.br, s.cards, s.extra, s.fruits = [], [], [], []; s.snow = K.Snow(); s.trunk = None
    def wind(s, X):
        P = s.trunk; o = np.argsort(P[:, 2]); c = np.stack([np.interp(X[:, 2], P[o, 2], P[o, k]) for k in (0, 1)], -1); h = np.linalg.norm(X[:, :2] - c, axis=1); return np.clip(.10 * np.clip(X[:, 2] / s.H, 0, 1) ** 1.6 + .34 * np.clip(h / s.Rm, 0, 1) ** 1.4, 0, 1)
    def branch(s, *a, **k): b = Branch(*a, **k); s.br.append(b); return b
    def card(s, *a, **k): c = Card(*a, **k); c.pr = s.rng.random() if not c.pr else c.pr; s.cards.append(c); return c
    def fold(s, cell, o, d, L, roll=0., droop=.08, centre=None, tint=ONE, drop=.4, **k): return s.card(cell, o, d, L, roll, droop, centre, tint, kind='fold', drop=drop, **k)
    def tuft(s, o, d, L, snow, centre, tint=ONE): return s.card('ros1' if snow else 'ros0', o, d, L, s.rng.uniform(0, 6.28), 0., centre, tint, (0., .06), kind='tuft')

def finish(name, t, budget=(12000, 2400), snow=(.36, .30), sides=((12, 7, 4, 3), (6, 4, 3, 0)), steps=((.32, .34, .40, .42), (1.1, 1.0, 1.3, 9)), voxel=.07, k=.055, amp=.035, rim=(5, 3), ao=1.1, segs=(3, 1), rw=1.15, rh=.035, rcov=1., cardmax=(2000, 420), root=.62, cardscale=1., ridges=(9, 1), colr=.045, base=True, fans=(1, 0), star=(6, 5), grow=.36, low=None):
    if t.br and base:
        p, R0 = t.br[0].P[1], t.br[0].R[1]
        for i in range(5): a = i * 1.256 + t.H; q = t.rng.uniform(.8, 1.2); t.snow.lump((p[0] + math.cos(a) * R0 * 1.0, p[1] + math.sin(a) * R0 * 1.0, -.12), R0 * 1.0 * q, R0 * 1.2, (.19 + min(R0, .5) * .5) * q, a)
    t0 = time.time(); nodes = []; has = bool(t.snow.B); own = t.bark != 'bark_a'
    if has: t.snow.mesh(voxel, k, amp)
    if low: zc, vx, kl, per, top = low; near = K.Snow(b for b in t.snow.B if b[0][2] < zc); far = K.Snow(b for b in t.snow.B if b[0][2] >= zc); near.mesh(vx, kl, .015, 5.); print(f'[{name}] lumps near {len(near.B)} far {len(far.B)}'); far.B and far.mesh(voxel, k, amp)          # LOD0: what hangs at the height of the lens is meshed finely, the crown above it more coarsely
    for lod in range(2):
        wood, sn, leaf = K.Buf(), K.Buf(), K.Buf(); more = {}
        for b in t.br:
            n = sides[lod][min(b.level, 3)]; fine = low and lod == 0 and b.level and b.P[0][2] < zc
            if n < 3 or getattr(b, 'ghost', False): continue
            K.tube(wood, b, max(n, 6) if fine else n, min(steps[lod][min(b.level, 3)], max(.13, b.L / 7)) if fine else steps[lod][min(b.level, 3)], t.wind, own)
            if b.snow > 0 and b.level <= ridges[lod]: K.ridge(sn, b, max(.16, steps[lod][min(b.level, 3)] * (.75 if lod == 0 else 1)), t.wind, rim[lod] if b.level < 2 else max(3, rim[lod] - 1), rw, rh, rcov)
        for f in t.extra: f(lod, wood, sn, leaf, more)
        if has and low and lod == 0:
            for S, m in ((near, per * len(near.B)), (far, top * len(far.B))):
                if S.B: X, F = S.lod(int(m)); N = S.soft(X); sn.add(X, F, X[:, :2] / 4 + X[:, 2:] * .1, N, K.SNOWC(N), t.wind(X))
        elif has:
            X, F = t.snow.lod(int(budget[lod] * snow[lod])); N = K.vnormals(X, F)
            if lod: N = unit(N + UP * .15)
            sn.add(X, F, X[:, :2] / 4 + X[:, 2:] * .1, N, K.SNOWC(N), t.wind(X))
        cost = lambda c: star[lod] + fans[lod] * 2 if c.kind == 'tuft' else segs[lod] * (4 if c.kind == 'fold' else 2)
        left = budget[lod] - wood.tris() - sn.tris() - leaf.tris() - sum(b.tris() for b in more.values()); cs = []
        for c in sorted(t.cards, key=lambda c: c.pr):
            left -= cost(c)
            if left < 0 or len(cs) >= cardmax[lod]: break
            cs.append(c)
        f = min(1.75, (len(t.cards) / max(len(cs), 1)) ** grow) * (cardscale if lod else 1); solid = [b.get() for b in (wood, sn, leaf, *more.values()) if b.n]; K.occlude([wood, sn, *more.values()], solid, ao, *(() if lod == 0 else (12,)))
        for c in cs:
            if c.kind == 'tuft': K.put_tuft(leaf, c, star[lod], fans[lod], t.wind, f)
            elif c.kind == 'fold': K.put_fold(leaf, c, segs[lod], t.wind, f, root)
            else: K.put_card(leaf, c, segs[lod], t.wind, f, root)
        parts = {m: b.get() for m, b in ((t.bark, wood), ('snow_cap', sn), (t.leaf, leaf), *more.items()) if b.n}; nodes.append((name + ('', '_lod1')[lod], parts)); print(f'[{name}] lod{lod}: wood {wood.tris()} snow {sn.tris()} leaf {leaf.tris()} (cards {len(cs)}/{len(t.cards)} x{f:.2f}) = {sum(len(p[1]) for p in parts.values())}')
    P, F = [], []; n = 0
    for b in t.br:
        if b.level and (b.level > 1 or b.R[min(2, len(b.R) - 1)] < colr): continue
        m = max(2, int((b.R > .045).sum())) if b.R[1] > .09 else len(b.R); ix = np.unique(np.linspace(0, m - 1, min(m, 7 if b.level == 0 else 4)).astype(int)); X, f = K.solid(b.P[ix], np.maximum(b.R[ix], .06) + (.02 if b.level == 0 else .035), 6 if b.level == 0 else 4); P.append(X); F.append(f + n); n += len(X)
    X = np.concatenate(P); F = np.concatenate(F); nodes.append((name + '_col', {'col': (X, F, None, None, None, None)})); print(f'[{name}] col {len(F)} tris, {time.time() - t0:.1f} s', flush=True); return nodes

# ------------------------------------------------------------------ foliage groups
def pine_pad(t, c, R, az, dark=1., snowk=1., foot=None, twigs=4, gap=.36, size=.52, dome=.30):
    """one cloud of a pine: shoots spread like a sunflower over a low dome, each with its own star of needles; snow rests on the middle, the rim and the gaps stay green"""
    r = t.rng; c = A(c, float); n = max(5, int(round(PI * R * R / gap ** 2))); mid = c - UP * R * .45; foot = c - UP * R * .30 if foot is None else foot; tn = ONE * dark
    e = lambda a: R * (1.06 if math.cos(a - az) > .3 else .94)
    for i in range(n):
        q = math.sqrt((i + .5) / n); a = az + i * GA + r.uniform(-.25, .25); p = c + pol(a) * q * e(a) * r.uniform(.92, 1.08) + UP * (R * dome * (1 - q * q) - .06 + r.uniform(-.05, .05)); d = unit(UP * (1.12 - .85 * q) + pol(a) * (q * 1.05) + r.normal(0, .12, 3)); t.tuft(p, d, size * r.uniform(.78, 1.18), q < .9 and r.random() < .5, mid, tn * r.uniform(.78, 1.18) * lerp(.92, 1.08, q))
    m = max(6, int(n * .85))          # the underside: shoots that look out and down, so that the snow is never seen through the pad
    for i in range(m): a = az + 1. + i * GA; q = lerp(.22, .95, math.sqrt((i + .5) / m)); t.tuft(c + pol(a) * q * e(a) - UP * R * lerp(.05, .17, r.random()), unit(pol(a) * (.35 + q) + UP * r.uniform(-.75, .15) + r.normal(0, .15, 3)), size * r.uniform(.8, 1.08), False, mid, tn * r.uniform(.60, .82))
    for i in range(twigs): a = az + (i + r.uniform(-.2, .2)) / twigs * 2 * PI; q = c + pol(a) * R * r.uniform(.5, .72) - UP * R * .02; t.branch(A([foot, lerp(foot, q, .5) - UP * R * .07, q]), .020 + .008 * R, .009, 3, snow=0, tint=t.tw)
    t.snow.lump(c + UP * (R * dome + .05), R * .34, R * .30, R * .13 * snowk, az)
    for i in range(int(7 + 5 * R)): a = az + i * GA; q = r.uniform(.40, .88); b = R * r.uniform(.11, .21); t.snow.lump(c + pol(a) * q * e(a) + UP * (R * dome * (1 - q * q) + .05), b * r.uniform(1., 1.4), b, R * r.uniform(.09, .15) * snowk, a + r.uniform(-.6, .6))

def pine_limb(t, p, az, el, L, r0, npad, R, sub=.7, bend=-.25, tip=.35, pr=.3, tint=None, **pk):
    r = t.rng; P = path(p, az, el, L, max(6, int(L / .42)), r, bend, .13, tip); tint = tint or t.wt; b = t.branch(P, r0, r0 * .32, 1, parent_r=pr, snow=.9, tint=tint); pad = []
    pad.append((P[-1], R)); k = npad - 1
    for i in range(k):
        f = lerp(.42, .84, (i + .5) / max(k, 1)); q, d = at(P, f); s = 1 if (i + int(az * 10)) % 2 else -1; a = math.atan2(d[1], d[0]) + s * r.uniform(.65, 1.05); l = L * lerp(.46, .26, f) * r.uniform(.85, 1.15) * sub / .7; Q = path(q, a, r.uniform(0, .25), l, 5, r, -.1, .12, .3); t.branch(Q, r0 * lerp(.62, .36, f), r0 * .16, 2, parent_r=r0 * .6, snow=.8, tint=tint); pad.append((Q[-1], R * r.uniform(.72, .95)))
    for q, Rr in pad: pine_pad(t, q + UP * Rr * .16, Rr, az + r.uniform(-.3, .3), foot=q, **pk)
    return b

GREY, UMBER = (.27, .37, .50), (.36, .46, .60)          # tints of bark_pine: the plates of a black pine are grey, never brown
def pine_tree(seed, H, R, tint=GREY, tw=UMBER): t = Tree(seed, 'leaf_conifer', H, R, 'bark_pine'); t.wt, t.tw = tint, tw; return t
def onz(P, z): return A([np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1]), z])
PINE = dict(budget=(15000, 2800), snow=(.27, .28), segs=(2, 1), sides=((14, 7, 4, 3), (7, 4, 0, 0)), steps=((.30, .34, .45, .9), (1.1, 1.3, 9, 9)))
def pine_a(name):
    t = pine_tree(11, 11, 4.); r = t.rng; P = A([[0, 0, -.2], [.02, 0, .5], [.16, .06, 1.8], [.30, .02, 3.3], [.10, -.12, 4.9], [-.16, -.05, 6.4], [-.10, .10, 7.9], [.10, .06, 9.2], [.16, .0, 10.0]]); t.trunk = P
    t.branch(P, .36, .07, 0, snow=.0, lobes=5, flare=.42, pw=.85, knob=.06, tint=GREY); az = .4
    for i in range(12):
        f = i / 11; z = lerp(3.3, 9.5, f ** .95); L = (3.0 * (1 - f) ** .62 + .75) * r.uniform(.84, 1.1); pine_limb(t, onz(P, z), az, lerp(.10, .55, f), L, lerp(.125, .05, f), 3 if L > 2.2 else 2 if L > 1.4 else 1, lerp(1.18, .82, f) * r.uniform(.9, 1.12), pr=.22); az += GA + r.uniform(-.35, .35)
    pine_pad(t, P[-1] + UP * .25, .92, 0, foot=P[-1]); pine_pad(t, P[-2] + A([-.45, .35, .2]), .7, 2, foot=P[-2])
    for z, a in ((2.4, 2.), (2.9, 4.6)): t.branch(path((np.interp(z, P[:, 2], P[:, 0]), 0, z), a, .3, .75, 5, r), .05, .02, 2, snow=.9, parent_r=.24, tint=GREY)          # dead stubs
    return finish(name, t, **PINE)
def pine_b(name):
    t = pine_tree(23, 8, 3.4); P = A([[-1.0, 0, -.2], [-.96, 0, .4], [-.62, .08, 1.5], [-.10, .04, 2.6], [.55, -.10, 3.6], [.95, -.05, 4.7], [.95, .10, 5.8], [.75, .06, 6.8]]); t.trunk = P
    t.branch(P, .30, .06, 0, snow=.5, lobes=4, flare=.45, knob=.06, tint=GREY)
    for z, a, L, n, R in ((2.7, 2.7, 1.5, 1, .72), (3.3, .1, 1.9, 2, .95), (3.9, 3.5, 2.3, 3, .95), (4.4, 1.5, 1.8, 2, .9), (4.9, -1.2, 1.9, 2, .92), (5.5, .3, 1.5, 2, .85), (5.9, 2.9, 1.6, 2, .85), (6.4, 4.6, .9, 1, .75)): pine_limb(t, onz(P, z), a, .15, L, .035 + .024 * L, n, R, pr=.18)
    pine_pad(t, P[-1] + UP * .25, .85, 0, foot=P[-1]); return finish(name, t, **{**PINE, 'budget': (12500, 2300)})
def pine_d(name):
    """a windswept black pine: double bend, crown thrown to one side, long bare foot"""
    t = pine_tree(29, 9.5, 4.); P = A([[.5, 0, -.2], [.46, 0, .4], [.12, -.06, 1.6], [-.42, .06, 2.9], [-.52, .16, 4.1], [.02, .10, 5.3], [.72, -.06, 6.4], [1.05, -.02, 7.5], [.95, .04, 8.3]]); t.trunk = P
    t.branch(P, .33, .06, 0, snow=.5, lobes=5, flare=.5, knob=.07, tint=GREY)
    for z, a, L, n, R in ((3.2, 3.3, 1.7, 1, .82), (4.0, 2.2, 1.6, 2, .8), (4.7, .3, 3.0, 3, 1.05), (5.4, -1.2, 2.3, 2, .95), (6.0, 1.3, 2.4, 3, .95), (6.6, -.1, 2.5, 3, .98), (7.1, 3.5, 1.4, 1, .8), (7.6, .9, 1.7, 2, .85), (7.9, -1.0, 1.4, 1, .8)): pine_limb(t, onz(P, z), a, .12, L, .035 + .024 * L, n, R, pr=.18, bend=-.35)
    pine_pad(t, P[-1] + UP * .25, .95, 0, foot=P[-1]); return finish(name, t, **{**PINE, 'budget': (14000, 2600)})
def cloud_limb(t, P, f, pts, r0, pads):
    """a limb drawn by hand through points, then its clouds: (x, y, z, R)"""
    r = t.rng; q = at(P, f)[0]; X, _ = K.smooth(np.vstack([q, A(pts)]), np.ones(len(pts) + 1), .4); t.branch(X, r0, r0 * .35, 1, parent_r=.2, snow=.9, knob=.05, tint=t.wt)
    for x, y, z, R in pads:
        c = A([x, y, z]); j = int(np.argmin(np.linalg.norm(X - c, axis=1))); far = np.linalg.norm(X[j] - c) > .35; far and t.branch(path(X[j], math.atan2(*(c - X[j])[1::-1]), .25, np.linalg.norm(c - X[j]), 4, r, 0, .05), r0 * .5, r0 * .25, 2, snow=.8, tint=t.wt); pine_pad(t, c + UP * .14, R, math.atan2(y, x), snowk=1.1, foot=c if far else X[j])
def pine_c(name):
    t = pine_tree(37, 6, 4.6); P = A([[-.4, 0, -.2], [-.42, 0, .35], [-.05, .10, 1.0], [.62, .06, 1.55], [.80, -.10, 2.2], [.25, -.16, 2.8], [-.35, .02, 3.3], [-.30, .12, 4.0], [.12, .05, 4.6]]); t.trunk = P
    t.branch(P, .37, .09, 0, snow=.7, lobes=5, flare=.50, knob=.085, pw=.9, tint=GREY); limb = lambda *a: cloud_limb(t, P, *a)
    limb(.40, [(1.6, .2, 1.75), (2.5, .1, 1.95), (3.4, .3, 1.9)], .15, [(3.45, .3, 1.95, 1.08), (2.3, -.75, 2.05, .82), (2.1, .95, 2.15, .80)])
    limb(.55, [(.0, -.9, 2.5), (-.4, -1.7, 2.6), (-.3, -2.4, 2.55)], .11, [(-.3, -2.35, 2.6, 1.0), (.75, -1.6, 2.75, .72)])
    limb(.66, [(-1.1, .2, 3.1), (-2.1, .3, 3.0), (-3.2, .1, 3.05)], .13, [(-3.25, .1, 3.05, 1.08), (-2.2, 1.0, 3.2, .85), (-1.9, -.7, 3.3, .75)])
    limb(.60, [(.4, .8, 2.9), (.5, 1.7, 3.1), (.2, 2.5, 3.1)], .11, [(.2, 2.45, 3.15, .98), (1.2, 1.4, 3.25, .75)])
    limb(.84, [(.5, -.2, 4.0), (1.4, -.3, 4.1)], .09, [(1.55, -.3, 4.15, .98)]); limb(.88, [(-.9, .1, 4.2), (-1.4, .2, 4.35)], .07, [(-1.4, .15, 4.4, .82)]); pine_pad(t, A([.12, .05, 4.95]), 1.12, 0, snowk=1.15, foot=P[-1])
    return finish(name, t, **{**PINE, 'budget': (13500, 2400), 'steps': ((.22, .30, .45, .9), (.65, .9, 9, 9))})

RED = lambda X: lerp(A([.47, .49, .55]), A([.17, .19, .22]), sstep(2.6, 6.2, X[:, 2])[:, None])          # the crown shades its own stem
def sugi_branch(t, q, az, el, L, r0, tn, sag=-.95, lift=.45, parent=.12, snowk=1., rough=None):
    """one limb of a sugi: it leaves the stem, sags under the snow and lifts its tip; side fronds left and right, tassels hanging below"""
    r = t.rng; B = path(q, az, el, L, 7, r, sag, .07, lift); t.branch(B, r0, .003, 1 if L > 1.6 else 2, collar=1.9, pw=.9, snow=0, parent_r=parent, tint=(.62, .60, .60)); mid = q - UP * .9; top = lambda f: at(B, f); yaw = math.atan2(*(B[-1] - B[0])[1::-1])
    def frond(o, d, l, k=1., cell=None): t.fold(cell or ('cedar_snow' if r.random() < .62 else 'cedar_flat'), o, d, l, r.uniform(-.25, .25), r.uniform(.02, .16), mid, tn * k * r.uniform(.88, 1.08), drop=r.uniform(.35, .65))
    o, d = top(.50 if L > .9 else .15); e = unit(B[-1] - o); frond(o, e, np.linalg.norm(B[-1] - o) + .42 + .12 * L, 1.05, 'cedar_snow'); n = int(round(lerp(1, 4.6, sstep(.6, 2.8, L)))); s = r.choice((-1, 1))
    for i in range(n):
        f = lerp(.24, .80, (i + .5) / n); o, d = top(f + r.uniform(-.04, .04)); a = math.atan2(d[1], d[0])
        for sd in (-1, 1): l = (L * lerp(.46, .26, f) + .52) * r.uniform(.82, 1.15); b = a + sd * r.uniform(.60, .98); v = pol(b, math.asin(np.clip(d[2], -.9, .9)) * .6 - r.uniform(.05, .30)); frond(o - UP * .02, v, l); (r.random() < .88 and f < .8) and t.snow.lump(o + v * l * .44 + UP * .018, l * .34, .065 + .075 * l, (.052 + .040 * l) * snowk, b, v[2])
        s = -s; l = L * .28 + .50; t.card(f'cedar{r.integers(2)}', o - UP * .03, unit(pol(a + s * r.uniform(.2, .6), -r.uniform(.25, .75))), l * 1.05, r.uniform(-.5, .5), .16, mid, tn * r.uniform(.66, .84))
    o = top(.12)[0]; t.card(f'cedar{r.integers(2)}', o - UP * .02, unit(B[-1] - B[1]), L * .92, r.uniform(-.25, .25), .06, mid, tn * .86)
    for f, k in ((.34, .20), (.62, .19), (.88, .12)): c, d = top(f); t.snow.lump(c + UP * .045, L * k * 1.22 + .05, (.075 + .046 * L) * r.uniform(.8, 1.25), (.05 + .022 * L) * r.uniform(.8, 1.3) * snowk, math.atan2(d[1], d[0]), math.asin(d[2]))
SUGI = dict(low=(4.4, .030, .024, 42, 6), budget=(13500, 2400), snow=(.32, .26), segs=(2, 1), colr=.051, sides=((14, 4, 3, 3), (7, 3, 0, 0)), steps=((.6, .9, 1.2, .5), (2.4, 1.8, 9, 9)), k=.045, amp=.012, ao=1.4, root=.55, grow=.36)
def cedar(name, seed, H, Rm, n, z0, r0, voxel, shape=.72, el=(-.10, .50), sag=-.95, lift=.45, lean=.05, fork=None, tint=RED, lobes=6, flare=.45, **kw):
    t = Tree(seed, 'leaf_conifer', H, Rm, 'bark_sugi'); r = t.rng; P = A([[0, 0, -.2], [0, 0, .6], [lean, .02, H * .25], [-lean, .04, H * .5], [lean * .6, -.02, H * .75], [0, 0, H - .9]]); P2, _ = K.smooth(P, np.ones(len(P)), 1.); t.trunk = P2; t.branch(P2, r0, .05, 0, snow=0, lobes=lobes, flare=flare, knob=.04, pw=.85, tint=tint); az = r.uniform(0, 6.28); axes = [(P2, z0, H, n, 1.)]
    if fork:          # second leader
        for zf, ang, h2, m in fork: q = onz(P2, zf); F2 = A([q, q + pol(ang, .5) * .55, q + pol(ang) * .95 + UP * (h2 - zf) * .45, q + pol(ang) * 1.02 + UP * (h2 - zf)]); F2, _ = K.smooth(F2, np.ones(4), 1.); t.branch(F2, r0 * .50, .05, 1, snow=0, parent_r=r0 * .6, tint=tint); axes.append((F2, zf + 1.2, h2 + .7, m, .72))
    for Px, a0, Hx, m, k in axes:
        for i in range(m):
            f = (i + .5) / m; z = lerp(a0, Hx - .75, f ** .94); pr = float(np.interp(z, Px[:, 2], np.linspace(1, 0, len(Px)) ** .85)) * (r0 if k == 1. else r0 * .5) + .02; L = (Rm * k * .98 * (1 - f) ** shape * sstep(-.22, .12, f) + .42) * r.uniform(.78, 1.14); sugi_branch(t, onz(Px, min(z, Px[-1][2])), az, lerp(*el, f ** 1.6) + r.uniform(-.10, .10), L, .018 + .020 * L, ONE * r.uniform(.82, 1.04) * lerp(.86, 1.05, f), sag, lift, parent=pr); az += GA + r.uniform(-.3, .3)
        for z in np.arange(a0 + .4, Hx - 1.2, .8):          # short shoots close to the stem, so that the light does not run through the crown
            f = (z - a0) / (Hx - a0); w = Rm * k * .16 * (1 - f) ** .8 + .12
            for j in range(4): a = j * 1.571 + z * 2.6; t.fold('cedar_flat', onz(Px, min(z + r.uniform(0, .9), Px[-1][2])) + pol(a) * w * .5, unit(pol(a + r.uniform(-.4, .4), -.7)), Rm * k * .42 * (1 - f) ** .7 + .55, r.uniform(-.4, .4), .1, A([0, 0, z - .5]), ONE * .66, drop=.5, pr=r.random() * .55)
        top = Px[-1]; t.snow.lump(top + UP * .42, .09, .09, .36); t.snow.lump(top + UP * .05, .20, .18, .2)
        for i in range(6): t.fold('cedar_flat' if i % 2 else 'cedar_snow', top - UP * (.30 + .35 * (i % 2)), pol(i * 1.047, 1.22 - .55 * (i % 2)), .80 if i % 2 else .72, r.uniform(-.4, .4), .1, top - UP * .5, drop=.5)
    for i in range(7):          # last dead twigs under the crown: thin, drooping, pointed, with a brush of old needles
        a = r.uniform(0, 6.28); z = lerp(min(1.9, z0 * .8), z0, i / 7); q = onz(P2, z); rt = r0 * (1 - z / H) ** .85; l = min(.75, H * .06) * r.uniform(.6, 1.1); Q = path(q, a, .12, rt + l, 6, r, -.75, .08); t.branch(Q, .010 + .014 * l, .002, 2, collar=2.1, snow=0, parent_r=rt, tint=(.45, .42, .42))
        for g in (.62, .86): o, d = at(Q, g); t.card(f'cedar{r.integers(2)}', o, unit(d - UP * .35), .34 + .30 * l, r.uniform(-.5, .5), .14, q - UP * .5, ONE * r.uniform(.60, .74), pr=.01)
    t.kw = kw; return t if kw.get('raw') else finish(name, t, **{**SUGI, 'voxel': voxel, **kw})
def cedar_a(name): return cedar(name, 41, 21., 2.95, 66, 4.4, .46, .085)
def cedar_b(name): return cedar(name, 57, 16., 2.5, 56, 2.9, .36, .075)
def cedar_c(name): return cedar(name, 61, 18.5, 3.0, 54, 6.2, .42, .08, shape=.50, el=(-.30, .30), sag=-1.25, lift=.75, lean=.16)          # old, high rounded crown, strongly drooping
def cedar_d(name): return cedar(name, 67, 13.5, 2.6, 42, 1.7, .33, .07, shape=.85, el=(.0, .6), sag=-.8, fork=[(5.2, 1.1, 11.2, 18)])           # two leaders, green almost to the ground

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
            sprays(t, Q, ('bare0', 'bare1'), 1.30, (.40, .72, 1.)); r.random() < .5 and t.fold('keyaki0', at(Q, .5)[0], unit(Q[-1] - Q[1]), 1.2, r.uniform(-.5, .5), .05, Q[0] - UP * .5, drop=.3)
            for W, _ in ramify(t, Q, r2, 3, 3, .8, .45, 0, .16, .1, tint=tint, npt=5, up=.12): sprays(t, W, ('bare0', 'bare1'), 1.05, (.5, 1.), cross=False)
        for g in (.28, .5, .72): c, d = at(X, g + r.uniform(-.06, .06)); abs(d[2]) < .62 and t.snow.lump(c + UP * (rr * .7 + .02), r.uniform(.16, .28), .07 + rr * .9, .06 + rr * .45, math.atan2(d[1], d[0]), math.asin(d[2]))
    c, _ = at(P, .97); t.snow.lump(c + UP * .02, .2, .15, .12)
    return finish(name, t, budget=(11500, 1900), snow=(.12, .10), steps=((.35, .36, .42, .5), (1.2, 1.1, 1.4, 9)), voxel=.05, k=.04, amp=.02, root=.9, rw=1.15, rh=.035)
def bare_a(name): return bare(name, 63, 9, 4.2, .30, [[0, 0, -.2], [.02, 0, .5], [.12, .05, 1.6], [.02, .10, 2.8], [-.14, .02, 4.2], [.02, -.06, 5.6], [.10, 0, 6.8], [.05, .05, 7.7]], [(.30, .3, .55, 3.3), (.38, 2.6, .5, 3.4), (.46, 4.5, .55, 3.2), (.56, 1.4, .65, 2.9), (.64, 3.6, .7, 2.7), (.74, 5.6, .75, 2.4), (.84, .7, .9, 2.0), (.92, 2.9, .9, 1.7), (.99, 5., 1.2, 1.3)], (1., .95, .94))
def bare_b(name): return bare(name, 71, 7, 3.2, .21, [[0, 0, -.2], [0, 0, .4], [-.12, .04, 1.2], [-.22, .06, 2.1], [-.02, -.02, 3.1], [.16, .02, 4.2], [.12, .05, 5.2]], [(.28, 3.2, .55, 2.5), (.38, .2, .55, 2.6), (.48, 1.8, .6, 2.4), (.60, 4.6, .65, 2.3), (.72, 5.9, .8, 1.9), (.84, 2.7, .85, 1.7), (.98, .9, 1.15, 1.3)], (.92, .86, .84))

def maple_a(name):
    t = Tree(83, 'leaf_broad', 7, 3.6, 'bark_smooth'); r = t.rng; P = A([[0, 0, -.2], [0, 0, .35], [.12, .04, 1.0], [.06, .10, 1.8], [-.10, .04, 2.7], [.02, -.04, 3.7], [.08, 0, 4.7]]); t.trunk = P; tint = (.20, .165, .15); t.branch(P, .24, .06, 0, snow=.3, lobes=5, flare=.5, tint=tint)
    for f, az, el, L in ((.30, .2, .55, 3.0), (.36, 2.4, .5, 3.1), (.44, 4.3, .5, 2.9), (.54, 1.3, .6, 2.6), (.62, 3.3, .65, 2.5), (.72, 5.4, .7, 2.3), (.82, .5, .8, 1.8), (.90, 2.6, .85, 1.6), (.98, 4.6, 1.1, 1.3)):
        q, _ = at(P, f); rr = .24 * lerp(.55, .32, f); X = path(q, az, el, L, 8, r, -.55, .10, .15); t.branch(X, rr, .018, 1, parent_r=.18, tint=tint); tips = [(X[-1], az, .95)]
        for Q, _ in ramify(t, X, rr, 2, 4, .95, .46, -.2, .12, .1, tint=tint, up=.08): tips.append((Q[-1], math.atan2(*(Q[-1] - Q[0])[1::-1]), r.uniform(.72, .95)))
        for c, a0, R in tips:
            mid = c - UP * .5; n = 6
            for i in range(n):
                a = a0 + (i + r.uniform(-.3, .3)) / n * 2 * PI; tn = A([1, 1, 1.]) * r.uniform(.90, 1.); t.card(('maple0', 'maple1', 'maple_flat', 'maple_flat', 'maple_flat')[r.integers(5)], c + pol(a) * R * .10, pol(a, r.uniform(-.12, .1)), R * 1.12, r.choice((-1, 1)) * r.uniform(.45, 1.05), .12, mid, tn)
                if i % 2 == 0: t.fold('maple_flat', c + pol(a + .5) * R * .06 - UP * .05, pol(a + .5, -.05), R * 1.15, r.uniform(-.3, .3), .12, mid, tn * .96, drop=.35)
            t.snow.lump(c + UP * .08 + pol(a0 + 2) * R * .12, R * .38, R * .28, .11, a0)
            for i in range(3): a = r.uniform(0, 6.28); t.snow.lump(c + pol(a) * R * r.uniform(.4, .75) + UP * .03, R * .20, R * .12, .07, a, -.12)
    return finish(name, t, budget=(12000, 2200), snow=(.24, .22), sides=((12, 7, 4, 0), (6, 4, 0, 0)), voxel=.06, k=.04, amp=.03, root=.82)

def persimmon_a(name):
    t = Tree(97, 'leaf_winter', 6.5, 3.2); r = t.rng; P = A([[0, 0, -.2], [0, 0, .35], [.16, 0, 1.0], [.10, .10, 1.7], [-.14, .06, 2.5], [-.06, -.08, 3.4], [.12, 0, 4.3]]); t.trunk = P; tint = (.86, .76, .72); t.branch(P, .23, .07, 0, snow=.4, lobes=4, flare=.45, knob=.07, tint=tint); hang = []
    for f, az, el, L in ((.34, .5, .6, 2.6), (.44, 2.7, .55, 2.7), (.52, 4.6, .6, 2.6), (.64, 1.6, .75, 2.2), (.72, 3.6, .8, 2.1), (.82, 5.7, .85, 1.9), (.97, 2.2, 1.15, 1.6)):
        q, _ = at(P, f); rr = .23 * lerp(.55, .34, f); X = path(q, az, el, L, 9, r, -.75, .20, .0); t.branch(X, rr, .018, 1, parent_r=.16, tint=tint, knob=.07)
        for Q, r2 in ramify(t, X, rr, 2, 5, .95, .46, -.75, .20, 0, tint=tint, up=.15):
            hang += [(Q, g) for g in (.45, .7, .86, 1.)]; sprays(t, Q, ('bare0', 'bare1'), .85, (.55, 1.), cross=False, el=-.1)
            for W, _ in ramify(t, Q, r2, 3, 3, .9, .5, -1.0, .18, 0, tint=tint, npt=5, up=.05): hang += [(W, g) for g in (.55, .8, 1.)]; r.random() < .4 and sprays(t, W, ('bare0', 'bare1'), .6, (1.,), cross=False, el=-.2)
        for g in (.35, .65): c, d = at(X, g); abs(d[2]) < .62 and t.snow.lump(c + UP * (rr * .7 + .02), .2, .06 + rr * .9, .05 + rr * .45, math.atan2(d[1], d[0]), math.asin(d[2]))
    for Q, g in hang:
        if r.random() < .62: q, _ = at(Q, g); t.fruits.append((q + A([r.uniform(-.04, .04), r.uniform(-.04, .04), -r.uniform(.07, .13)]), r.uniform(.062, .080), r.random()))
    def fruits(lod, wood, sn, leaf, more):
        fr = sorted(t.fruits, key=lambda x: x[2] * 97 % 1)[:(125, 70)[lod]]; nu, nv = ((7, 4), (5, 3), (4, 2))[lod]; k = (1., 1.25, 2.0)[lod]; th = np.linspace(0, 2 * PI, nu + 1); ph = np.linspace(-PI / 2, PI / 2, nv + 1); S = np.stack([np.cos(ph)[:, None] * np.cos(th), np.cos(ph)[:, None] * np.sin(th), np.repeat(np.sin(ph)[:, None], nu + 1, 1)], -1).reshape(-1, 3)
        F = [(i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1) for i in range(1, nv) for j in range(nu)] + [(i * (nu + 1) + j, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j) for i in range(nv - 1) for j in range(nu)]
        for q, R, h in fr:
            col = lerp(A([.80, .055, .012]), A([.98, .15, .02]), h); X = q + S * A([1, 1, .84]) * R * k; cc = col * (.72 + .28 * S[:, 2:])
            if lod: cc = np.where(S[:, 2:] > .9, A([.95, .97, 1.]), cc)          # the snow cap is only painted at a distance
            leaf.add(X, F, np.tile(A([.875, T.SH / 4]), (len(X), 1)), S, cc, t.wind(X) + .12)
            if lod == 0: m = nu + 1; cap = S[-2 * m:]; rows = 2; Y = q + UP * R * k * .12 + cap * A([1.22, 1.22, 1.08]) * R * k; Fc = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1) for i in range(rows - 1) for j in range(nu)] + [(i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(rows - 2) for j in range(nu)]; sn.add(Y, Fc, Y[:, :2] / 4, cap, K.SNOWC(cap), t.wind(Y) + .12)
            if lod == 0: s = R * .06; Z = A([q + UP * R * .8 + A([math.cos(a) * s, math.sin(a) * s, 0]) for a in (0, 2.1, 4.2)] + [q + UP * (R * .8 + .09)]); wood.add(Z, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], np.zeros((4, 2)), unit(Z - q), A(tint) * .7, t.wind(Z) + .12)
    t.extra.append(fruits); return finish(name, t, budget=(13000, 2500), snow=(.08, .08), steps=((.32, .30, .36, .36), (1.0, .9, 1.2, 9)), voxel=.05, k=.04, amp=.02, root=.9, rw=1.15, rh=.034)

UME = (1., .64, .72)          # kobai: the crimson plum, a red accent that must hold through snow and mist
def plum_a(name):
    t = Tree(103, 'leaf_winter', 5, 2.6); r = t.rng; P = A([[-.3, 0, -.2], [-.3, 0, .3], [-.05, .05, .8], [.30, .02, 1.25], [.26, -.12, 1.8], [-.04, -.10, 2.25], [-.12, .06, 2.8], [.10, .10, 3.3]]); t.trunk = P; tint = (.50, .45, .46); t.branch(P, .23, .07, 0, snow=.8, lobes=4, flare=.5, knob=.10, tint=tint)
    for f, az, el, L in ((.36, .1, .5, 1.9), (.46, 1.7, .45, 1.8), (.54, -1.4, .5, 1.9), (.64, 3.2, .4, 2.0), (.76, 2.2, .7, 1.6), (.84, 4.6, .7, 1.6), (.96, .8, .9, 1.4)):
        q, _ = at(P, f); rr = .23 * lerp(.52, .36, f); X = path(q, az, el, L, 9, r, -.2, .26, .4); t.branch(X, rr, .020, 1, parent_r=.15, tint=tint, knob=.09); sprays(t, X, ('plum0', 'plum1'), .95, (.55, .8, 1.), tint=UME, el=.1)
        for Q, _ in ramify(t, X, rr, 2, 5, .8, .52, .35, .18, .3, tint=tint, up=.45): sprays(t, Q, ('plum0', 'plum1'), .86, (.25, .5, .75, 1.), tint=UME, el=-.05)
        for g in (.3, .6): c, d = at(X, g); abs(d[2]) < .62 and t.snow.lump(c + UP * (rr * .7 + .03), .20, .06 + rr, .06 + rr * .5, math.atan2(d[1], d[0]), math.asin(d[2]))
    return finish(name, t, budget=(11000, 2000), snow=(.10, .10), sides=((12, 8, 5, 3), (7, 4, 3, 0)), steps=((.20, .20, .26, .3), (.6, .6, .9, 9)), voxel=.045, k=.035, amp=.02, root=.85, rw=1.1, rh=.035)

def bamboo(name, seed, H, n, spread, lean, csize, R=(.030, .046), low=.34, arch=2.3, sink=.30, heavy=1., budget=(9000, 1150), wide=1.8, bias=.55):
    t = Tree(seed, 'leaf_broad', H, wide); r = t.rng; t.trunk = A([[0, 0, 0], [0, 0, H]], float); culms = []; bow = .5
    for i in range(n):
        a = (i * GA + r.uniform(-.4, .4) + PI) % (2 * PI) - PI; p = pol(a) * spread * math.sqrt((i + .3) / n); h = H * r.uniform(.86, 1.16); d = lerp(a, bow, bias) if i else bow; d += r.uniform(-.35, .35); Lk = lean * r.uniform(.55, 1.25); s = np.linspace(0, 1, 19); X = A([[p[0] + math.cos(d) * Lk * k ** arch, p[1] + math.sin(d) * Lk * k ** arch, -.15 + h * (k - sink * (Lk / lean) * k ** 5)] for k in s]); R0 = r.uniform(*R); hue = r.random(); culms.append((X, R0, d, lerp(A([.72, .86, .70]), A([1.0, .98, .86]), hue) * r.uniform(.84, 1.), h))
        for j in range(4): f = lerp(.66, .99, j / 3); c, v = at(X, f); f > .75 and t.snow.lump(c + UP * .04, .24, .075, .06 * heavy, d, math.asin(v[2]) * .9)
        m = 15
        for j in range(m):
            f = lerp(low, .99, (j / (m - 1)) ** .85); c, v = at(X, f); b = j * 2.6 + r.uniform(-.6, .6); L = lerp(1.05, .72, f) * csize * r.uniform(.8, 1.2) * (1.15 if j == m - 1 else 1); e = lerp(.35, .0, f); dr = pol(b, e) if j < m - 1 else unit(v + pol(d, -.3)); tn = ONE * r.uniform(.8, 1.05); mid = c - UP * .7
            for q in range(3 if r.random() < .6 else 2): t.card(f'bamboo{r.integers(2)}', c, dr if q == 0 else pol(b + q * 2.1 + r.uniform(-.5, .5), e - .1), L * (1 - .15 * q), r.uniform(-.6, .6), .32, mid, tn * (1 - .12 * q), (0., .35))
            if j > 2 and (j % 2 or r.random() < .35): q = c + pol(b, e * .4) * L * .42 + UP * .03; t.snow.lump(q, L * .27, L * .10, .065 * heavy, b, -.18); r.random() < .6 and t.snow.lump(q + pol(b, -.4) * L * .3, L * .15, L * .075, .045 * heavy, b, -.4)
    def culm(lod, wood, sn, leaf, more):
        for X, R0, d, hue, h in culms:
            sd = (7 if R0 > .05 else 6, 4 if R0 > .05 else 3)[lod]; step = lerp(.30, .46, sstep(.03, .07, R0)) if lod == 0 else 1.3; P, _ = K.smooth(X, np.ones(len(X)), .2); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); S = [0.]
            while S[-1] < c[-1] - step * .7: S.append(S[-1] + step * (lerp(.55, 1.2, min(1., S[-1] / 2.5)) if lod == 0 else 1.))          # short internodes near the ground
            S[-1] = c[-1]; P = np.stack([np.interp(S, c, P[:, k]) for k in range(3)], -1); T_, Nn, Bn, S = K.frames(P); th = np.linspace(0, 2 * PI, sd + 1); L = S[-1]; m = sd + 1
            for i in range(len(P) - 1):          # one internode: raised pale ring at its foot, then a clean cylinder
                q, uvs, nn, cc = [], [], [], []; P[0] = P[1] - unit(P[1] - P[0]) * (np.linalg.norm(P[1] - P[0]) + .5) if i == 0 else P[0]; tone = hue * r.uniform(.90, 1.06)
                for k, e, w, u, tn in (((i, 0., 1.10, .985, 1.), (i, .07, .965, .86, 1.), (i, 1., .99, .05, .84)) if lod == 0 and R0 > .02 and (S[i] < L * .5 or R0 < .05) else ((i, 0., 1., .7, 1.), (i, 1., 1., .3, 1.))): c0 = lerp(P[i], P[i + 1], e); rr = R0 * (1 - .72 * (lerp(S[i], S[i + 1], e) / L) ** 1.3) * w; k2 = i + int(e > .5); D = Nn[k2] * np.cos(th)[:, None] + Bn[k2] * np.sin(th)[:, None]; q.append(c0 + D * rr); nn.append(D); uvs.append(K.patch_uv('culm', np.full(m, u), .04 + .92 * th / (2 * PI))); cc.append(np.tile(tone * tn, (m, 1)))
                F = [f for g in range(len(q) - 1) for j in range(sd) for f in ((g * m + j, g * m + j + 1, (g + 1) * m + j + 1), (g * m + j, (g + 1) * m + j + 1, (g + 1) * m + j))]; Q = np.vstack(q); zz = np.clip((Q[:, 2:] + .1) / 2.2, 0, 1); leaf.add(Q, F, np.vstack(uvs), np.vstack(nn), np.clip(lerp(.55, 1., zz) * np.vstack(cc), 0, 1), t.wind(Q))
    t.extra.append(culm)
    for X, R0, d, *_ in culms: b = Branch(X[:10], R0 + .03, R0 + .03, 0, snow=0); b.R[:] = R0 + .03; b.ghost = True; t.br.append(b)          # rigid posts for the collision only
    return finish(name, t, budget=budget, segs=(3, 1), snow=(.22, .24), voxel=.05, k=.035, amp=.010, root=.75, base=False)
def bamboo_a(name): return bamboo(name, 113, 11., 8, .5, 1.45, .82, budget=(7400, 1150))
def bamboo_b(name): return bamboo(name, 127, 9., 6, .42, 1.3, .74)

SPECIES = [pine_a, pine_b, pine_c, pine_d, cedar_a, cedar_b, cedar_c, cedar_d, bare_a, bare_b, maple_a, persimmon_a, plum_a, bamboo_a, bamboo_b]
IMAGES = ('leaf_conifer', 'leaf_winter', 'leaf_broad', 'leaf_far', 'leaf_far_nrm', 'bark_pine', 'bark_pine_nrm', 'bark_sugi', 'bark_sugi_nrm', 'bark_smooth', 'bark_smooth_nrm')
def main():
    sys.modules['trees'] = sys.modules['__main__']; import trees_japan, trees_bark, trees_far
    av = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = dict(a.split('=', 1) if '=' in a else (a, '') for a in av); allsp = SPECIES + trees_japan.SPECIES; make = opt['make'].split(',') if 'make' in opt else [f.__name__ for f in allsp] if 'pack' not in opt else []
    bpy.ops.wm.read_factory_settings(use_empty=True); T.ensure(); trees_bark.ensure(); os.makedirs(CACHE, exist_ok=True)
    for f in allsp:
        if f.__name__ in make: pickle.dump(f(f.__name__), open(os.path.join(CACHE, f.__name__ + '.pkl'), 'wb'))
    if 'make' in opt: return
    SOLID = ('log_snow_a', 'stump_moss_a'); only = opt['only'].split(',') if 'only' in opt else [f.__name__ for f in allsp]; nodes = []; far = trees_far.build([(n, pickle.load(open(os.path.join(CACHE, n + '.pkl'), 'rb'))) for n in only if n not in SOLID]) + [(n, pickle.load(open(os.path.join(CACHE, n + '.pkl'), 'rb'))) for n in only if n in SOLID]          # wood on the ground stays a mesh: two LODs
    for n, l in far: nodes += l
    used = {m for _, p in nodes for m in p}; K.write_glb(opt.get('out', os.path.join(os.path.dirname(HERE), 'public', 'models', 'trees.glb')), nodes, {m: K.webp(m, 78 if m.startswith('bark') else 80, 512 if m.startswith('bark') and m.endswith('_nrm') else 0) for m in IMAGES if m.replace('_nrm', '') in used})
if __name__ == '__main__': main()
