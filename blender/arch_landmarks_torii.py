"""torii_a (weathered vermilion and black, after ref 2) and torii_small"""
from arch_landmarks_kit import *
from arch_landmarks_hall import RED, REDD

def torii(k, W, Z, r, Lx, dep, wear, foot, plaque=True, snow=.19):
    """W half distance of the columns at the ground, Z top of the lintel, r radius, Lx half length of the top beam, dep its depth"""
    hi = not k.q; s = Z / 6.3; T = W - .035 * Z; zk = Z - .62 * s; zn = zk - 1.12 * s; sg = (24 if wear else 16) if hi else 7
    for g in (-1, 1):
        a, b = V(g * W, 0, 0), V(g * T, 0, zk - .3 * s); k.box('stone_block', (g * W, 0, -.22), (r * 3.9, r * 3.9, .66), bev=.05, tint=(.72, .76, .84)); k.snowpad((g * (W + r * 1.35), .0, .105), r * 1.1, r * 3.7, .1 * s, n=5); k.snowpad((g * W, r * 1.4, .105), r * 2.2, r * 1.0, .1 * s, n=4)
        k.lathe('wood_dark', [(r * 1.42, .1), (r * 1.45, .16), (r * 1.4, foot - .06), (r * 1.3, foot), (r * .9, foot)], (g * W, 0, 0), 10 if hi else 6, (.55, .55, .6)); k.snow([V(g * (W + r * 1.17), y * r, foot - .01) for y in (-.95, .95)], r * .5, .07 * s, seg=4); k.cyl('wood_red', a + UP * (foot - .05), b, r, r * .84, seg=sg, cuts=int(36 * min(1, s * .95)) if hi else 1, tint=RED); k.lathe('wood_dark', [(r * .9, -.02), (r * 1.18, .02), (r * 1.2, .14 * s), (r * 1.05, .16 * s)], b - UP * .12 * s, 14 if hi else 6, (.6, .6, .64))
    n = 40 if hi else 6; t = np.linspace(-1, 1, n + 1); cur = lambda x: .34 * s * np.abs(x) ** 2.4                # upward sweep of the ends
    def beam(mat, L, z, w, h, cv=1., tint=None, taper=0): x = t * L; k.sweep(mat, np.stack([x, x * 0, z + cv * cur(x / Lx)], 1), [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 + taper * .5, 0), (w / 2 + taper, h / 2), (-w / 2 - taper, h / 2), (-w / 2 - taper * .5, 0)], tint)
    beam('wood_red', Lx * .86, zk - .12 * s, dep * .62, .36 * s, tint=RED); beam('wood_dark', Lx * .93, zk + .17 * s, dep * .82, .2 * s, tint=(.62, .60, .64), taper=.02)
    x = t * Lx; P = np.stack([x, x * 0, zk + .28 * s + cur(x / Lx)], 1); d = dep / 2; k.sweep('wood_dark', P, [(-d * .92, 0), (d * .92, 0), (d * 1.08, .16 * s), (d * 1.05, .22 * s), (0, .34 * s), (-d * 1.05, .22 * s), (-d * 1.08, .16 * s)] if hi else [(-d, 0), (d, 0), (d, .2 * s), (0, .34 * s), (-d, .2 * s)], (.55, .54, .58))
    k.snow(P + UP * .235 * s, dep * 1.06, snow, step=.24, seg=9, over=1.03, var=.4, seed=4)
    # tie beam, wedges, middle post and plaque
    L = W + .95 * s; m = 30 if hi else 3; x = np.linspace(-L, L, m + 1); h = .32 * s; w = .2 * s; k.bar('wood_red', np.stack([x, x * 0, x * 0 + zn], 1), w, h, tint=RED, bev=.02)
    for g in (-1, 1):
        k.box('wood_dark', (g * (L + .0), 0, zn), (.5 * s, w * 1.08, h * 1.05), bev=.015, tint=(.55, .52, .54))
        for q in (-1, 1): k.prism('wood_dark' if q > 0 else 'wood_red', [(0, 0), (.28 * s * q, 0), (.28 * s * q, .06 * s), (0, .13 * s)], (g * (T + .03) + q * r * .8, -w * .4, zn + h / 2), (g * (T + .03) + q * r * .8, w * .4, zn + h / 2), V(1, 0, 0), UP, (.8, .75, .75))
        k.snow([V(g * (T + r + .1), 0, zn + h / 2), V(g * (L + .22 * s), 0, zn + h / 2)], w, snow * .7, step=.2)
    k.snow([V(-T + r + .3 * s, 0, zn + h / 2), V(-.4 * s, 0, zn + h / 2)], w, snow * .6, step=.25); k.snow([V(.4 * s, 0, zn + h / 2), V(T - r - .3 * s, 0, zn + h / 2)], w, snow * .6, step=.25)
    k.box('wood_dark', (0, 0, (zn + zk) / 2), (.34 * s, .2 * s, zk - zn), bev=.01, tint=(.7, .66, .66))
    if plaque:
        for z, a, b in ((0, .62, .78),): k.box('wood_dark', (0, -.16 * s, (zn + zk) / 2 + .02), (a * s, .08, b * s), bev=.02, tint=(.8, .74, .72)); k.box('metal_gold', (0, -.16 * s - .045, (zn + zk) / 2 + .02), (a * s * .76, .012, b * s * .8), faces='yxXzZ', tint=(.62, .52, .42)); k.box('wood_dark', (0, -.16 * s - .05, (zn + zk) / 2 + .02), (a * s * .68, .014, b * s * .73), faces='y', tint=(.5, .46, .48))
        if hi: k.snow([V(-.3 * s, -.17 * s, (zn + zk) / 2 + .02 + .39 * s), V(.3 * s, -.17 * s, (zn + zk) / 2 + .02 + .39 * s)], .12, .06, step=.1, seg=4)
        z = (zn + zk) / 2 + .02; [k.beam('metal_gold', (x0 * s, -.16 * s - .06, z + z0 * s), (x1 * s, -.16 * s - .06, z + z1 * s), .008, .04 * s, bev=0, tint=(1, .9, .75)) for x0, z0, x1, z1 in ((-.14, .2, .14, .2), (-.14, .06, .14, .06), (-.14, .2, -.14, .06), (.14, .2, .14, .06), (0, .27, 0, -.02), (-.18, -.08, .18, -.08), (0, -.02, -.15, -.24), (0, -.04, .16, -.24))] if hi else None

def worn(amount, seed):
    """vermilion paint that has burnt and flaked off to black wood"""
    def f(mat, v):
        c = np.ones((len(v), 3))
        if mat != 'wood_red': return c
        top = v[:, 2] > 4.6 * (1 if amount > .5 else .5); a = v[:, 0] * np.where(top, .75, 1.7) + v[:, 1] * 2.9; z = v[:, 2] * np.where(top, 3., 1.); n = noise(a, z * .42, .34, seed) + .55 * noise(a * 1.5, z * .8, .2, seed + 3); side = .35 * np.sign(v[:, 0]) * np.clip(v[:, 0] * np.sign(v[:, 0]) - 2.55 * (amount > .5), -.3, .3) * 2; k = np.clip((n - (.75 - amount) + side) * 4.5, 0, 1)[:, None] * .97; return (1 - k) * c * (1 - .18 * np.clip(noise(a, z, .9, seed + 8), 0, 1))[:, None] + k * np.array([.10, .30, .42])
    return f
def build_torii_a(q=0): k = Kit(q, 51); k.jit = .03; torii(k, 2.72, 6.45, .33, 4.05, .82, 1, .95); return k
def build_torii_small(q=0): k = Kit(q, 52); k.jit = .03; torii(k, 1.28, 3.25, .14, 1.86, .42, 0, .34, plaque=False, snow=.12); return k
paintf_torii_a = worn(.86, 2.); paintf_torii_small = worn(.12, 6.)
def _col(W, Z, r, Lx, dep, foot):
    k = Kit(1); s = Z / 6.3; T = W - .035 * Z; zk = Z - .62 * s; zn = zk - 1.12 * s; B = lambda c, z: k.box('col', c, z)
    for g in (-1, 1): B((g * W, 0, -.2), (r * 3.9, r * 3.9, .64)); B((g * W, 0, foot / 2), (r * 2.7, r * 2.7, foot)); k.beam('col', (g * W, 0, 0), (g * T, 0, zk), r * 1.8, r * 1.8, bev=0, up=V(0, 1, 0)); k.beam('col', (g * Lx * .42, 0, zk + .2 * s), (g * Lx, 0, zk + .53 * s), dep * 1.05, .76 * s, bev=0)
    B((0, 0, zk + .2 * s), (Lx * .9, dep * 1.05, .72 * s)); B((0, 0, zn), (2 * W + 2.3 * s, .24 * s, .36 * s)); B((0, 0, (zn + zk) / 2), (.4 * s, .3 * s, 1.1 * s)); return k
def col_torii_a(): return _col(2.72, 6.45, .33, 4.05, .82, .95)
def col_torii_small(): return _col(1.28, 3.25, .14, 1.86, .42, .34)
AO = dict(ao=.9)
