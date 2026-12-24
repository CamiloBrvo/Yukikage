"""What stands, hangs, breaks, melts or floats: pieces of the world the hero acts on. See play_props_kit.py; sizes in metres, pivot on the ground unless said."""
from play_props_kit import *
from play_props_hand import arrow_a, torch_a, yumi
import props_life


# ------------------------------------------------------------------------------------------------ clothes, stands
def clothes_pile_a():
    """what a bather leaves on the stone: trousers, coat, scarf, sandals. anchor_sword: the sheathed sword on top"""
    fold(.40, .30, .05, PLAIN, (.115, .115, .135), n=2, seed=1); fold(.37, .27, .075, RED, .85, o=(.005, .0, .05), rz=3, n=3, seed=2); fold(.24, .13, .03, PLAIN, (.62, .57, .49), o=(-.05, .02, .124), rz=-14, n=2, seed=3)
    if not S.lod:
        for s in (-1, 1): sheet(PLAIN, [[(-.16 - .03 * q + x * .035, .02 + s * .03 + x * .01 - .02 * q, .142 - .10 * q ** 1.6 + .004 * math.sin(q * 9 + s)) for x in (-1, 0, 1)] for q in np.linspace(0, 1, 6)], tint=(.60, .55, .47))
    for x, rz in ((.27, 8), (.37, -5)):
        with at((x, -.04, 0), rz=rz): loft('straw', [(.044, 0), (.047, .006), (.045, .014), (.001, .015)], n=14, ch=0, bev=0, sq=(1, 2.7), tint=.95, sm=50); S.lod or [tube(PLAIN, curve([(s * .042, .03, .012), (s * .034, -.02, .045), (0, -.065, .016)], 4), .005, n=5, tint=(.5, .09, .06), caps=False) for s in (-1, 1)]
    mark('anchor_sword', (-.02, -.05, .165), (.98, .12, 0), (0, 0, 1)); about(foot=0)


def sword_stand_a():
    """lacquered rest for one sword"""
    box(-.21, .21, -.075, .075, 0, .022, PLAIN, ch=.006, tint=np.multiply(BLACK, 1.1)); box(-.19, .19, -.058, .058, .022, .03, PLAIN, ch=.004, tint=BLACK)
    for x in (-.15, .15):
        p = [(-.045, .03), (.045, .03), (.034, .085), (.030, .15), (.036, .178), (.020, .185), (.012, .160), (-.012, .160), (-.022, .19), (-.036, .182), (-.028, .13), (-.034, .085)]
        with at((x, 0, 0), rz=90): extrude(PLAIN, p, -.0085, .0085, sm=35, tint=BLACK)
    beam((-.15, 0, .075), (.15, 0, .075), .016, .028, PLAIN, ch=.004, tint=BLACK); S.lod or crest(lambda u, v: (u * .013, -.0762, .011 + v * .0085), tint=(.85, .6, .2)); mark('anchor_sword', (-.24, 0, .176), (1, 0, 0), (0, 0, 1)); about(foot=0)


def torch_rack_a():
    """three torches waiting in a trestle; nodes torch_1..3 so that one can be taken"""
    for s in (-1, 1): [beam((s * .34, y, -.12), (s * .34, y * .25, .66), .05, .05, WD, up=(1, 0, 0), ch=.008, tint=1.45) for y in (-.2, .2)]; beam((s * .34, -.16, .16), (s * .34, .16, .16), .035, .04, WD, tint=1.35)
    for z, w in ((.60, .085), (.2, .07)): beam((-.42, 0, z), (.42, 0, z), w, .04, WD, ch=.008, tint=1.5)
    pad(-.42, .42, -.04, .04, .62, .035, .008, .006, 3, step=.08)
    for i, x in enumerate((-.2, .0, .2)):
        with at((x, -.085, .42), rx=-7 + i * 2, ry=(i - 1) * 5, rz=i * 100): link(f'torch_{i + 1}', 'torch_a')
    about(foot=0); cbox(-.42, .42, -.2, .2, -.1, .64)


def bow_rack_a():
    """yard rack: bow_1 can be taken (same bow as bow_a), two more stay, with a tub of arrows"""
    for s in (-1, 1): beam((s * .62, 0, -.15), (s * .62, 0, 1.52), .07, .07, WD, up=(0, -1, 0), ch=.01, tint=1.4); [beam((s * .62, y, .04), (s * .62, 0, .34), .05, .045, WD, up=(1, 0, 0), ch=.008, tint=1.3) for y in (-.3, .3)]; beam((s * .62, -.34, .03), (s * .62, .34, .03), .07, .06, WD, ch=.01, tint=1.3); ball('snow_cap', .056, (s * .62, 0, 1.525), 9, 5, sq=(1, 1, .62), noise=.10, seed=3 + s)
    for z in (1.34, .42): beam((-.7, 0, z), (.7, 0, z), .05, .075, WD, ch=.01, tint=1.5)
    box(-.6, .6, -.16, .03, .10, .135, WD, ch=.008, tint=1.35); pad(-.66, .66, -.02, .02, 1.378, .03, .008, .005, 6, step=.12)
    if not S.lod:
        for x in (-.36, -.04, .28): [beam((x + d, -.024, 1.35), (x + d, -.10, 1.355), .014, .018, WD, ch=.003, tint=1.6) for d in (-.03, .03)]
    for i, x in enumerate((-.36, -.04, .28)):
        with at((x, -.075, .92), rx=-1.5, rz=180): yumi(6, False, False, 4) if S.lod else link(f'bow_{i + 1}', 'bow_a')
    with at((.50, -.10, .135)):
        lathe(PLAIN, [(.055, 0), (.062, .02), (.062, .36), (.066, .37), (.066, .40), (.058, .40), (.05, .3), (.001, .28)], n=16, sm=40, tint=np.array([BLACK, BLACK, BLACK, (.7, .1, .05), (.7, .1, .05), BLACK, (.02, .02, .02), (.02, .02, .02)])); g = rnd('rack')
        for i in range(0 if S.lod else 6):
            a = i * TAU / 6; keep = P_.anchors[:], dict(P_.extras)
            with at((.034 * math.cos(a), .034 * math.sin(a), .945 + .03 * g.random()), rx=180, ry=4 * math.cos(a), rz=20 * i): arrow_a()
            P_.anchors, P_.extras = keep
    mark('anchor_take', (-.36, -.075, .92), (0, 0, 1), (0, 1, 0)); about(foot=0, use='archery'); cbox(-.7, .7, -.12, .12, -.1, 1.55)


# ------------------------------------------------------------------------------------------------ targets
def face(r, y, z, bands, n=32):
    for i, (a, b, t) in enumerate(bands): q = np.arange(n) / n * TAU if not S.lod else np.arange(14) / 14 * TAU; grid(PLAIN, np.array([[(r * k * math.cos(x), y, z + r * k * math.sin(x)) for x in q] for k in (max(a, .004), b)]), wrap=True, flip=False, sm=30, tint=t, ao=.3)


def target_a():
    """big straw target on a trestle, paper face with black rings, faces -y. anchor_target: its centre, radius .4"""
    Zc = 1.12; R = .47
    with at((0, 0, Zc), rx=90 - 7): lathe('straw', [(.001, -.075), (R * .8, -.075), (R * .97, -.06), (R, 0), (R * .97, .055), (R * .86, .07)], n=28, sm=60, tint=1.05); S.lod or [tube('straw', [(R * k * math.cos(q), R * k * math.sin(q), z) for q in np.linspace(0, TAU, 25)], .018, n=5, tint=.72, caps=False) for k, z in ((.985, .03), (.985, -.03))]
    with at((0, -.0, Zc), rx=-7):
        W, K_ = (1.12, 1.07, .96), (.045, .04, .045); face(.40, -.0735, 0, [(0, .12, K_), (.12, .30, W), (.30, .42, K_), (.42, .62, W), (.62, .74, K_), (.74, .97, W), (.97, 1.0, K_)])
        if not S.lod: [tube(PLAIN, [(x, -.0745, z), (x + .006, -.0745, z + .004), (x + .004, -.0745, z + .011)], .0026, n=4, tint=(.02, .02, .02), ao=0) for x, z in ((.05, .09), (-.11, -.04), (.02, -.13), (-.03, .03), (.17, .06), (-.2, .15), (.09, -.22))]
        a = np.linspace(.28, math.pi - .28, 4 if S.lod else 9); sweep('snow_cap', [((R + .005) * math.cos(q), 0, (R + .005) * math.sin(q)) for q in a], [(-.065, -.01), (.065, -.01), (.07, .012), (.03, .042), (-.03, .042), (-.07, .012)], scale=np.sin(np.linspace(.12, math.pi - .12, len(a))) ** .5, sm=80, ao=.5)
        mark('anchor_target', (0, -.075, 0), radius=.4)
    for s in (-1, 1): beam((s * .44, -.10, -.14), (s * .16, .10, 1.86), .055, .05, WD, up=(0, -1, 0), ch=.009, tint=1.45)
    beam((0, .82, -.12), (0, .10, 1.72), .055, .05, WD, up=(0, 1, .4), ch=.009, tint=1.35); beam((-.46, -.035, .60), (.46, -.035, .60), .06, .055, WD, ch=.009, tint=1.5); S.lod or [rope([(s * .36 + .036 * math.cos(q), -.035 + .044 * math.sin(q), .60 + .006 * q) for q in np.linspace(0, TAU * 1.6, 12)], .006, tint=.7) for s in (-1, 1)]; pad(-.12, .12, .06, .14, 1.80, .03, .01, .006, 5, step=.06)
    about(foot=0); cbox(-.46, .46, -.12, .1, .5, 1.6); cbox(-.45, -.3, -.12, 0, -.1, .6); cbox(.3, .45, -.12, 0, -.1, .6)


def target_b():
    """small mist-ring target, .36 m, on a bamboo stake"""
    cane((0, .02, -.2), (0, .0, .30), .014, n=7, tint=CANEG)
    with at((0, -.02, .42), rx=-10):
        with at((0, 0, 0), rx=90): lathe(WL, [(.176, -.02), (.182, -.02), (.182, .035), (.176, .035)], n=26, sm=30, tint=1.1); lathe(PLAIN, [(.001, .0), (.178, 0)][::-1][::-1], n=26, tint=np.multiply(PAPER, .6))
        W, K_ = (1.12, 1.07, .96), (.045, .04, .045); face(.18, -.0355, 0, [(0, .20, W), (.20, .40, K_), (.40, .54, W), (.54, .70, K_), (.70, .88, W), (.88, 1., K_)], 28); mark('anchor_target', (0, -.036, 0), radius=.18)
    disk(.12, -.01, .05, .03, .0, 4, n=16, wr=.12); about(foot=0)


# ------------------------------------------------------------------------------------------------ broken goods
def barrel_broken_a():
    """the straw-coated cask of props.glb (barrel_a) in seven pieces, in place"""
    pr = np.array([(.3, -.02), (.335, .02), (.362, .2), (.37, .4), (.362, .6), (.335, .78)]); R = lambda z: np.interp(z, pr[:, 1], pr[:, 0]); g = rnd('bb'); C0 = .35
    for i in range(4):
        with part(f'bit_{i + 1}', alone=True):
            n = 4; a0 = i * TAU / 4 + .06; da = (TAU / 4 - .03) / n
            for j in range(n):      # staves, each broken at its own height
                a, b = a0 + j * da + .004, a0 + (j + 1) * da - .004; lo, hi = (0, .45 + .33 * g.random()) if i % 2 else (.02 + .3 * g.random() * (j % 2), .78); k = 3 if S.lod else 5; z = np.linspace(lo, hi, k); jag = .05 * (g.random(2) - .5) if hi < .77 else A(0, 0); u = np.linspace(a, b, 3)
                O = np.array([[((R(q) - .014) * math.cos(x), (R(q) - .014) * math.sin(x), q + (jag @ A(1 - t, t) if m == k - 1 else 0)) for x, t in zip(u, (0, .5, 1))] for m, q in enumerate(z)]); I = O * A(1 - .022 / .35, 1 - .022 / .35, 1); uv = np.stack(np.meshgrid(z, u * .35 + j, indexing='ij'), -1); t = 1.05 * (.8 + .35 * g.random()); grid(WL, O, uv, tint=t); grid(WL, I, uv, flip=True, tint=np.multiply(t, A(.72, .6, .5)))
                for e, f in ((0, True), (-1, False)): grid(WL, np.stack([O[e], I[e]]), flip=f, sm=0, tint=1.5)
                for e, f in ((0, False), (-1, True)): grid(WL, np.stack([O[:, e], I[:, e]]), flip=not f, sm=0, tint=1.1)
            lo, hi = (.05, .62) if i % 2 else (.18, .77); aa = np.linspace(a0 + .05, a0 + 4 * da - .05, 4 if S.lod else 9); z = np.linspace(lo, hi, 5); P = np.array([[(R(q) * math.cos(x), R(q) * math.sin(x), q + (.045 * (g.random() - .5) if m in (0, 4) else 0)) for x in aa] for m, q in enumerate(z)]); sheet('straw', P, tint=1.15, tint2=.7, gap=.004, uv=np.stack(np.meshgrid(z, aa * .35, indexing='ij'), -1), sm=60)
            if not S.lod:
                for q in (.09, .7, .4): lo < q < hi and tube('straw', [((R(q) + .012) * math.cos(x), (R(q) + .012) * math.sin(x), q) for x in np.linspace(aa[0] - .04, aa[-1] + .05, 8)], .0100, n=5, tint=.7)
                for _ in range(9): x = aa[0] + (aa[-1] - aa[0]) * g.random(); q = lo if g.random() < .5 else hi; s = -1 if q == lo else 1; c, w = A(math.cos(x), math.sin(x), 0), A(-math.sin(x), math.cos(x), 0) * .006; p = c * (R(q) + .002) + A(0, 0, q - s * .02); both('straw', [p - w, p + w, p + c * .02 + w * (g.random() - .5) * 4 + A(0, 0, s * (.05 + .05 * g.random()))], [(0, 1, 2)], tint=1.2)
    for i, (z, s) in enumerate(((.755, -1), (.755, 1))):
        with part(f'bit_{5 + i}', alone=True):
            for j in range(3): x0, x1 = .02 + j * .095, .02 + (j + 1) * .095 - .003; h = lambda x: math.sqrt(.315 ** 2 - x * x); snap((s * (x0 + x1) / 2, -h(x1) + .01, z), (s * (x0 + x1) / 2, h(x1) - .01, z), x1 - x0, .022, WL, 1.1 + .1 * j, (j == 0 and s > 0, j == 0 and s < 0), seed=i * 3 + j, l=.12)
    with part('bit_7', alone=True): lathe(WL, [(.001, .015), (.305, .015), (.305, .038), (.001, .038)], n=20, sm=30, tint=np.array([.8, .9, 1.1, .95])[:, None] * np.ones(3)); [snap((R(.02) * .93 * math.cos(a), R(.02) * .93 * math.sin(a), 0), (R(.12) * .955 * math.cos(a), R(.12) * .955 * math.sin(a), .10 + .06 * g.random()), .085, .02, WL, 1., (0, 1), seed=int(a * 9), up=(math.cos(a), math.sin(a), 0), l=.07) for a in (.4, .68, .96, 2.6, 2.88, 4.4, 4.7)]
    about(foot=0)


def crate_broken_a():
    """the plank crate of props.glb (crate_a) in seven pieces, in place"""
    a, H = .43, .79; g = rnd('cb')
    for i in range(4):
        with part(f'bit_{i + 1}', alone=True), at((0, 0, 0), rz=90 * i):
            h = (H - .04) / 4
            for j in range(4):
                if (i, j) in ((0, 3), (2, 1)): continue
                e = [(0, 1), (0, 0), (1, 0), (0, 0)][(i + j) % 4]; x0, x1 = -a + .03 + e[0] * (.15 + .2 * g.random()), a - .03 - e[1] * (.15 + .2 * g.random()); snap((x0, -a + .026, (j + .5) * h), (x1, -a + .026, (j + .5) * h), .026, h - .01, WL, 1.02 * (.85 + .3 * g.random()), e, seed=i * 7 + j, l=.14)
            snap((a - .035, -a + .045, 0), (a - .035, -a + .045, H - .02 if i % 2 else .55), .08, .08, WL, .8, (0, i % 2 == 0), seed=i, l=.12)
            for z in (.1, H - .09): z > .5 and i == 2 or snap((-a + (.25 if i % 2 else 0), -a + .004, z), (a, -a + .004, z), .03, .09, WL, .8, (i % 2, 0), seed=i + 40, l=.12)
            if not S.lod: [(box(a - .078, a + .006, -a - .018, -a - .010, z - .05, z + .05, IRON, ch=.003, tint=1.3), [stud((a - .036 + q, -a - .018, z + q), .008, tint=2.) for q in (-.022, .022)]) for z in ((.1,) if i == 2 else (.1, H - .09))]
    w = 2 * a / 5
    for k, js in enumerate(((0, 1, 2), (3, 4))):
        with part(f'bit_{5 + k}', alone=True):
            for j in js: e = (0, 1) if j in (1, 3) else (0, 0); snap((-a, -a + (j + .5) * w, H - .015), (a - .22 * e[1], -a + (j + .5) * w, H - .015), w - .006, .028, WL, 1.05 * (.85 + .25 * g.random()), e, seed=60 + j, l=.16)
            beam((-a + .12, -a + (js[0] + .1) * w, H - .042), (-a + .12, -a + (js[-1] + .9) * w, H - .042), .06, .026, WL, tint=.8)
    with part('bit_7', alone=True): [snap((-a + .04, -a + (j + .5) * w, .02), (a - .04 - .3 * (j == 2), -a + (j + .5) * w, .02), w - .006, .026, WL, .9 * (.85 + .25 * g.random()), (0, j == 2), seed=80 + j, l=.14) for j in range(5)]; [beam((x, -a + .05, .045), (x, a - .05, .045), .06, .028, WL, tint=.8) for x in (-.25, .25)]
    about(foot=0)


# ------------------------------------------------------------------------------------------------ cuts
CUT = .95; CR = .038; CK = math.tan(math.radians(38))
def culm_r(z): return CR * (1 - .72 * np.clip(z / 9., 0, 1) ** 1.3)
def culm(z0, z1, k0=0., k1=0., nodes=(), caps=(0, 0), n=12):
    """green bamboo with its rings, optionally cut on a slant (k = slope along x)"""
    zs = [z0]; ks = [1.]; cs = [1.]
    for q in nodes: zs += [q - .012, q - .004, q + .006, q + .05]; ks += [1., 1.10, 1.0, .985]; cs += [.95, .62, 1.75, 1.05]
    zs.append(z1); ks.append(1.); cs.append(1.); n = 6 if S.lod else n; a = np.arange(n) / n * TAU; P = []
    for i, (z, k) in enumerate(zip(zs, ks)): s = k0 if i == 0 else k1 if i == len(zs) - 1 else 0; r = culm_r(z) * k; P.append([(r * math.cos(b), r * math.sin(b), z + s * r * math.cos(b)) for b in a])
    grid(PLAIN, np.array(P), wrap=True, sm=60, tint=np.array(cs)[:, None, None] * np.ones((1, n, 1)) * A(.24, .37, .115)); pale = (.95, .92, .62)
    for on, e, z, f, k in ((caps[0], 0, z0, -1, k0), (caps[1], -1, z1, 1, k1)):
        if on: O = np.array(P[e]); c = A(0, 0, z); I = c + (O - c) * .76; D = I - A(0, 0, f * .10); grid(PLAIN, np.stack([O, I])[::f], wrap=True, sm=0, tint=pale, ao=0); grid(PLAIN, np.stack([I, D])[::f], wrap=True, sm=60, tint=np.array([(.75, .72, .45), (.10, .11, .05)])[::f][:, None] * np.ones((1, n, 1)), ao=0); add(PLAIN, np.r_[D, D.mean(0)[None]], np.array([(i, (i + 1) % n, n) for i in range(n)])[:, ::f], sm=0, tint=(.10, .11, .05), ao=0)


def bamboo_stump_a():
    """what stays of a cut stem: slanted cut .95 m up (radius .038, scale it to the stem)"""
    culm(-.15, CUT, 0, CK, (.16, .44, .76), (0, 1)); disk(.13, -.01, .05, .03, .0, 4, n=16, wr=.12); mark('anchor_cut', (0, 0, CUT)); about(foot=0, cut=CUT, radius=CR)


def bamboo_top_a():
    """the part that falls: origin at the cut, leaves with _WIND"""
    H = 6.2; L = H - CUT; g = rnd('btop'); z = [1.13]
    while z[-1] < H - .5: z.append(z[-1] + .34 + .05 * math.sin(len(z)))
    with at((0, 0, -CUT)): culm(CUT, H, CK, 0, z if not S.lod else z[::4], (1, 0), n=9)
    V, T, C_ = [], [], []; bw = []
    for i, q in enumerate(z[5:]):
        for s in range(1 if i % 3 == 2 else 2):
            a = i * 2.4 + s * math.pi + g.random() * .6; e = A(math.cos(a), math.sin(a), 0); l = (.55 + .45 * g.random()) * (1 - .45 * i / len(z)); r0 = culm_r(q); p = [A(0, 0, q - CUT) + e * r0 * .9, A(0, 0, q - CUT + .28 * l) + e * l * .5, A(0, 0, q - CUT + .30 * l) + e * l]; tube(PLAIN, p, [.0065, .0045, .0018], n=3, tint=(.24, .33, .11), caps=False)
            if not S.lod and s == 0 and i % 3 != 1:
                with at(p[1] * .7 + p[2] * .3 + A(0, 0, .012), rz=math.degrees(a)): ball('snow_cap', .04, (0, 0, 0), 8, 4, sq=(2.6, .75, .42), noise=.15, seed=i)
            for m in range(4 if S.lod else 11):
                k = .35 + .65 * (m + g.random()) / 11 if not S.lod else .4 + .6 * m / 4; c = p[0] * (1 - k) ** 2 + 2 * p[1] * k * (1 - k) + p[2] * k * k; b = a + (g.random() - .5) * 2.6; d = unit(A(math.cos(b), math.sin(b), -.35 - .5 * g.random())); w = unit(np.cross(d, Z)) * (.014 + .006 * g.random()) * (2 if S.lod else 1); ll = .16 + .09 * g.random(); n0 = len(V); V += [c, c + d * ll * .4 + w, c + d * ll - A(0, 0, .03), c + d * ll * .4 - w]; T += [(n0, n0 + 1, n0 + 2), (n0, n0 + 2, n0 + 3)]; t = lerp_((.17, .30, .08), (.42, .46, .16), g.random() ** 2); C_ += [np.multiply(t, .8), t, np.multiply(t, 1.25), t]
    S.wind = lambda W: np.clip(np.hypot(W[:, 0], W[:, 1]) / 1., 0, 1) * .8; both(PLAIN, V, T, tint=np.array(C_), gap=.0006); S.wind = None
    mark('anchor_cut', (0, 0, 0)); about(length=L, radius=CR)
def lerp_(a, b, k): return A(*a) * (1 - k) + A(*b) * k


def mat_roll_a():
    """rolled wet straw mat on its peg, cut in three: slice_1 (low) .. slice_3 (top), slopes .62 and -.62 along x"""
    loft(WD, [(.14, 0), (.14, .035), (.12, .05), (.001, .05)], n=4, ch=.01, bev=.004, tint=1.35); tube(WL, [(0, 0, .04), (0, 0, .30)], [.017, .012], n=8, tint=1.2); z0, z3 = .055, .98; cuts = [(z0, 0), (.40, .62), (.70, -.62), (z3, 0)]; r = .062
    def end(z, k, d):      # spiral of the roll on the cut face
        n = 8 if S.lod else 16; a = np.arange(n) / n * TAU; q = [.985, .84, .83, .66, .65, .48, .47, .30, .29, .12, .001] if not S.lod else [1, .001]; t = [1.25, 1.3, .55, 1.25, .55, 1.3, .5, 1.25, .5, 1.1, .3]; P = np.array([[(r * v * math.cos(b), r * v * math.sin(b), z + k * r * v * math.cos(b)) for b in a] for v in q]); grid('straw', P[::d], wrap=True, sm=30, tint=np.array(t[:len(q)])[::d, None, None] * np.ones((1, n, 3)), ao=0)
    for i in range(3):
        (a, ka), (b, kb) = cuts[i], cuts[i + 1]; pv = (0, 0, z0) if i == 0 else (0, 0, a)
        with part(f'slice_{i + 1}', pv, cut=b if i < 2 else 0, slope=kb):
            n = 8 if S.lod else 16; rr = 4; an = np.arange(n) / n * TAU; P = np.array([[((r + (.0018 if m % 2 else -.0008)) * math.cos(q), (r + (.0018 if m % 2 else -.0008)) * math.sin(q), a + (b - a) * v + (ka + (kb - ka) * v) * r * math.cos(q)) for m, q in enumerate(an)] for v in np.linspace(0, 1, rr)]); grid('straw', P, np.stack(np.meshgrid(np.linspace(0, b - a, rr), np.arange(n + 1) * .02, indexing='ij'), -1), wrap=True, sm=30, tint=np.where(np.arange(n) % 2, 1.12, .82)[None, :, None] * np.ones((rr, 1, 3)) * A(1., 1.02, .86)); end(a, ka, -1); end(b, kb, 1); S.lod or hoop('straw', r + .003, (a + b) / 2 + (.06 if i == 0 else 0), .0052, n=18, k=4, tint=.55)
            S.lod or box(-.0008, .0008, -r - .0035, -r + .001, a + (.03 if ka == 0 else .05), b - (.03 if kb == 0 else .05), 'straw', ch=0, tint=.35)
    about(foot=0, radius=r, height=z3)


def paper_tear_a():
    """slash across a paper screen, laid on it: faces -y, lies in the plane y = 0, .5 m long. Light through the gap, two curled lips"""
    g = rnd('tear'); m = 6 if S.lod else 15; u = np.linspace(-1, 1, m); d = unit(A(.86, 0, .5)); nn = A(-d[2], 0, d[0]); w = .021 * (1 - np.abs(u) ** 2.2) + .0006; j = (g.random((2, m)) - .5) * .007 * (1 - u ** 2); c = d * (u * .26)[:, None] + nn * (.010 * np.sin(u * 2.2))[:, None]; up, lo = c + nn * (w + j[0])[:, None], c - nn * (w * 1.05 + j[1])[:, None]; grid('glow_paper', np.stack([lo, up]) - A(0, .0004, 0), sm=0, tint=np.array([.62, .8])[:, None, None] * np.ones((1, m, 3)), ao=0)
    for e, s in ((up, 1), (lo, -1)): k = (w * 1.1)[:, None]; P = np.stack([e - A(0, .0006, 0), e + nn * k * .45 * s - A(0, .55, 0) * k, e + nn * k * 1.05 * s - A(0, .75, 0) * k, e + nn * k * 1.5 * s - A(0, .5, 0) * k * (1 + j[0][:, None] * 40)]); sheet(PLAIN, P if s < 0 else P[::-1], tint=np.multiply(PAPER, .98), tint2=np.multiply(PAPER, .75), gap=.0004)
    if not S.lod: [tube(PLAIN, [q, q + A(.004, -.001, -.009)], .0003, n=3, tint=PAPER, ao=0) for q in up[2:-2:2] - A(0, .001, 0)]
    about(length=.56)


def paper_hole_a():
    """a wet finger through the paper: faces -y, in the plane y = 0"""
    g = rnd('hole'); n = 14; a = np.arange(n) / n * TAU; r = .0105 * (1 + .28 * (g.random(n) - .5)); O = np.stack([r * np.cos(a), a * 0 - .0004, r * np.sin(a)], 1); add('glow_paper', np.r_[O, [(0, -.0004, 0)]], [(i, (i + 1) % n, n) for i in range(n)], sm=0, tint=(.55, .5, .42), ao=0)
    for i in range(0, n, 2): p, q = O[i], O[(i + 2) % n]; m = unit((p + q) / 2) * A(1, 0, 1); both(PLAIN, [p, q, (p + q) / 2 + m * .0065 + A(0, -.0035 - .002 * g.random(), 0)], [(0, 1, 2)], tint=PAPER, gap=.0002)
    b = np.arange(20) / 20 * TAU; grid(PLAIN, np.array([[(k * .001 * math.cos(q), -.0002, k * .001 * math.sin(q)) for q in b] for k in (10.5, 17 + 2 * math.sin(3))]), wrap=True, sm=0, tint=np.multiply(PAPER, .72), ao=0); about(length=.04)


# ------------------------------------------------------------------------------------------------ rope and load
def rope_load_a():
    """gibbet holding a net of logs. The blade cuts rope_low (between post and pulley); then rope_1..8 whip away, `load` falls, log_1..6 roll out. anchor_cut: where to strike"""
    H, X = 3.5, 1.55; P0 = A(-.0, -.13, 1.02); Pu = A(.12, -.13, H - .08)
    beam((0, 0, -.3), (0, 0, H + .28), .17, .17, WD, up=(0, -1, 0), ch=.02, tint=1.4); beam((-.35, 0, H + .02), (X + .22, 0, H + .02), .15, .17, WD, ch=.02, tint=1.45); beam((0, 0, H - .95), (.92, 0, H - .06), .11, .11, WD, ch=.014, tint=1.35); [beam((s * .72 if ax else 0, 0 if ax else s * .72, -.06), (0, 0, .75), .10, .10, WD, up=(0, 1, 0) if ax else (1, 0, 0), ch=.014, tint=1.3) for s in (-1, 1) for ax in (0, 1)]
    snow(-.36, X + .22, [(-.075, H + .105), (.075, H + .105)], .08, .02, .015, 5, step=.2, uneven=.35); pad(-.085, .085, -.085, .085, H + .28, .07, .02, .012, 6, step=.06)
    if not S.lod:
        for z in (H - .16, H + .14): [stud((x, -.088, z), .014, tint=1.8) for x in (-.05, .05)]
        cord([(.122 * math.cos(q), .122 * math.sin(q), .985 + .0285 * q / TAU) for q in np.linspace(0, TAU * 4, 49)], .0145, .8)
    for x in (.12, X):      # pulleys
        beam((x - .035, 0, H - .06), (x - .035, 0, H - .28), .02, .07, WD, up=(0, -1, 0), tint=1.6, ch=.004); beam((x + .035, 0, H - .06), (x + .035, 0, H - .28), .02, .07, WD, up=(0, -1, 0), tint=1.6, ch=.004)
        with at((x, 0, H - .22), rz=0, ry=90): lathe(WL, [(.001, -.018), (.065, -.018), (.065, -.013), (.05, -.004), (.05, .004), (.065, .013), (.065, .018), (.001, .018)], n=14, sm=30, tint=1.1); tube(IRON, [(0, 0, -.05), (0, 0, .05)], .009, n=6, tint=2.)
    lo, hi = A(.0, -.115, 1.06), A(.12, -.066, H - .22)
    with part('rope_low', lo): cord([lo + (hi - lo) * q for q in (0, .28)], .0135, .92)
    for i in range(4):
        with part(f'rope_{i + 1}', lo + (hi - lo) * (.28 + .18 * i)): cord([lo + (hi - lo) * (.28 + .18 * (i + q)) for q in (0, 1.02)], .0135, .92)
    a, b = A(.12, 0, H - .165), A(X, 0, H - .165)
    for i in range(4):
        with part(f'rope_{i + 5}', a + (b - a) * i / 4): cord([a + (b - a) * (i + q) / 4 - A(0, 0, .0) for q in (0, 1.02)], .0135, .92)
    Zk = 2.42; c = A(X, 0, 1.86); g = rnd('load')
    with part('load', (X, 0, Zk)):
        cord([(X, .0, H - .22), (X, 0, 2.9), (X, 0, Zk)], .0135, .92); ball('straw', .05, (X, 0, Zk), 9, 6, tint=.75); S.lod or hoop('straw', .032, 0, .014, n=12, o=(X, 0, Zk + .05), tint=.7)
        for s in (-1, 1):       # two slings round the bundle, closed over the knot
            q = np.linspace(-.80, TAU / 2 + .80, 6 if S.lod else 15); ring_ = [(X + s * .34, .335 * math.cos(-t), c[2] + .325 * math.sin(-t)) for t in q]; cord([(X + s * .03, .02, Zk), (X + s * .3, .235, c[2] + .30), *ring_[1:-1], (X + s * .3, -.235, c[2] + .30), (X + s * .03, -.02, Zk)], .0125, .85)
    for i, (y, z) in enumerate(((-.13, -.18), (.13, -.18), (-.215, .035), (.0, .03), (.215, .035), (.02, .225))):
        r = .101; n = 7 if S.lod else 10; w = .72
        if i and not S.lod:
            with at((X + .05 * (g.random() - .5), y, c[2] + z), rz=(g.random() - .5) * 4, rx=i * 77): link(f'log_{i + 1}', '.log_1', radius=r, length=w * 2)
            continue
        with part(f'log_{i + 1}', (X, y, c[2] + z), radius=r, length=w * 2), at((X, y, c[2] + z), ry=90): lathe('bark_a', [(r * .97, -w), (r, -w * .5), (r * 1.02, .1), (r * .98, w * .6), (r * .96, w)], n=n, sm=60, tint=1.15); rings((0, 0, w), r * .96, 1, n=n, seed=i); rings((0, 0, -w), r * .97, -1, n=n, seed=i + 9)
    mark('anchor_cut', (0, -.12, 1.4)); about(foot=0); cbox(-.12, .12, -.12, .12, -.2, H + .3); cbox(-.3, X + .2, -.09, .09, H - .07, H + .13)


# ------------------------------------------------------------------------------------------------ snow and ice
def snow_slab_a():
    """slab that slides off an eave, 2.4 m along x: lies on y 0 (lip) .. .8, bit_1..5 in place"""
    g = rnd('slab'); L, D = 2.4, .8; sites = [(-.98, .35), (-.5, .5), (.02, .34), (.5, .48), (1.0, .36)]; top = lambda x, y: .15 * np.clip(1 - (1 - np.clip(np.minimum(y + .02, .3) / .22, 0, 1)) ** 2, .02, 1) ** .5 * (1 + .28 * wob(x * 2.6, y * 3, 4)) * np.clip((L / 2 + .03 - np.abs(x)) / .10, .1, 1) ** .5 + .02 * wob(x * 9, y * 9, 7); f = lambda uv, d: np.stack([uv[:, 0], uv[:, 1] - .03 * (uv[:, 1] < .02) * (d == 0), top(uv[:, 0], uv[:, 1]) if d == 0 else uv[:, 0] * 0 - .015 * (uv[:, 1] < .04)], 1)
    for i in range(5):
        with part(f'bit_{i + 1}', alone=False): shard(cell(sites, i, (-L / 2, 0), (L / 2, D)), f, 1., (('snow_cap', 1.), ('snow_cap', .82)), e=.085, rough=.018, seed=i, sm=70, rim=('snow_cap', (.86, .92, 1.)))
    about(length=L)


def lump(r, seed, n=16, k=11, rough=.05, tint=1.):
    """hand-packed ball of snow: finger dents, a few crumbs"""
    n, k = (9, 6) if S.lod else (n, k); t = np.linspace(-1, 1, k + 1) * math.pi / 2; a = np.arange(n) / n * TAU; P = np.stack([np.cos(t)[:, None] * np.cos(a), np.cos(t)[:, None] * np.sin(a), np.repeat(np.sin(t)[:, None], n, 1)], -1); P[0], P[-1] = (0, 0, -1), (0, 0, 1); m = 1 + rough * (1.1 * (n3(P, 2.1, seed) - .5) + .9 * (n3(P, 4.6, seed + 1) - .5)) * 2; grid('snow_cap', P * m[..., None] * r, wrap=True, sm=80, tint=(.88 + .26 * n3(P, 4.6, seed + 1))[..., None] * np.ones(3) * tint, ao=.5)


def snowball_a(): lump(.042, 3, 12, 8, .10); grip(); about(hold='R')
def snowball_big_a():
    """rolled ball of radius .5, origin at its centre: scale it from .2 to 1"""
    lump(.5, 11, 18, 11, .07); g = rnd('big'); S.lod or [ball('snow_cap', .035 + .03 * g.random(), .5 * unit(g.normal(size=3)) * 1.0, 7, 4, noise=.25, seed=i) for i in range(7)]; grip((-.26, .40, .05), (-1, 0, 0), (0, -1, 0)); grip((.26, .40, .05), (1, 0, 0), (0, -1, 0), left=True); about(hold='both', radius=.5)


def man_bits(z1, r1, z2, r2):
    """face, scarf, hat and arms for a snowman whose head (radius r2) is centred at z2; -y is his front"""
    f = lambda u, v, d=0.: (lambda q: tuple(A(0, 0, z2) + q * (r2 + d)))(unit(A(math.sin(math.radians(u)) * math.cos(math.radians(v)), -math.cos(math.radians(u)) * math.cos(math.radians(v)), math.sin(math.radians(v)))))
    with part('eyes'): [ball(PLAIN, .024, f(s * 24, 14, .002), 9, 5, sq=(1, 1, 1.1), noise=.16, seed=2 + s, tint=(.055, .05, .055)) for s in (-1, 1)]
    if not S.lod:
        with part('mouth'): [ball(PLAIN, .0105, f(u, -15 - 7 * math.cos(math.radians(u * 3.2)), .001), 6, 4, noise=.15, seed=int(u), tint=(.07, .06, .065)) for u in (-26, -15, -5, 5, 15, 26)]
    with part('nose', f(0, 0)): p = [A(*f(0, 0, -.02)), A(*f(0, 0, .05)), A(*f(0, -1, .10)) + A(.004, 0, 0), A(*f(1, -3, .155))]; tube(PLAIN, p, [.0225, .019, .012, .003], n=9, tint=(1.05, .37, .05))
    with part('scarf', (0, 0, z2 - r2 * .82)):
        zc = z2 - r2 * .80; rr = r2 * .78; a = np.linspace(0, TAU, 9 if S.lod else 25); tube(RED, [(rr * math.cos(q), rr * math.sin(q), zc + .014 * math.sin(q * 2 + .6)) for q in a], .042, n=6 if S.lod else 9, tint=1.1, caps=False); S.lod or ball(RED, .05, (.09, -rr - .025, zc - .005), 10, 6, sq=(1.1, .7, 1.1), tint=1.2)
        for dx, l, w in ((.03, .30, .048), (-.05, .22, .045))[:1 if S.lod else 2]: v = np.linspace(0, 1, 6); sheet(RED, [[(.09 + dx * (1 + q) + x * w * (1 - .1 * q), -rr - .045 - .055 * math.sin(q * 1.9) + .008 * math.sin(x * 2 + q * 6), zc - .02 - l * q) for x in (-1, 0, 1)] for q in v], tint=1.15, tint2=.8, gap=.003); S.lod or [tube(RED, [(.09 + dx * 2 + x * w * .9, -rr - .045 - .055 * math.sin(1.9), zc - .02 - l), (.09 + dx * 2 + x * w * .95, -rr - .045 - .05 * math.sin(1.9), zc - .055 - l)], .003, n=3, tint=1.3) for x in np.linspace(-1, 1, 6)]
    with part('hat', (0, 0, z2 + r2 * .7)):
        with at((0, .02, z2 + r2 * .62), rx=7, ry=-5): R, h = r2 * 1.25, r2 * .78; n = 12 if S.lod else 30; k = np.linspace(0, 1, 3 if S.lod else 7)[::-1]; a = np.arange(n) / n * TAU; pr = lambda q: h * (1 - q ** 1.2); P = np.array([[(R * max(q, .004) * math.cos(b), R * max(q, .004) * math.sin(b), pr(q) + .003 * (i % 2) * (q > .1)) for i, b in enumerate(a)] for q in k]); t = (np.where(np.arange(len(k)) % 2, .82, 1.15)[:, None] * np.where(np.arange(n) % 2, 1.12, .82)[None])[..., None] * np.ones(3); grid('straw', P, np.stack(np.meshgrid(k * R, np.arange(n + 1) * R / n * 6, indexing='ij'), -1), wrap=True, sm=25, tint=t); grid('straw', P - A(0, 0, .006), wrap=True, flip=True, sm=40, tint=.6); S.lod or hoop('straw', R * .99, -.002, .006, n=20, k=3, tint=.7)
    for s in (-1, 1):
        with part('arm_l' if s > 0 else 'arm_r', (s * r1 * .88, 0, z1 + r1 * .36)):
            q0 = A(s * r1 * .80, -.02, z1 + r1 * .33); e = A(s, -.18, .42 + .12 * s); p = [q0, q0 + e * .16 + A(0, 0, .012), q0 + e * .30 - A(0, 0, .01), q0 + e * .45]; limb(p, [.015, .013, .011, .007], 6, 1.2); [limb([p[2], p[2] + A(s * .06, y, .07 * d), p[2] + A(s * .11, y * 1.4, .115 * d)], [.008, .006, .003], 5, 1.2) for y, d in ((-.03, 1.1), (.03, -.2)) if not S.lod]


SM = (.36, .40, .93, .275)      # z and radius of the two balls
def snowman_a():
    """yukidaruma in three stages: `ball_1`, then `ball_2`, then the bits one by one (eyes mouth nose scarf hat arm_l arm_r)"""
    z1, r1, z2, r2 = SM
    with part('ball_1', (0, 0, z1)), at((0, 0, z1), sc=1): lump(r1, 5, 20, 11, .07)
    with part('ball_2', (0, 0, z2)), at((0, 0, z2)): lump(r2, 8, 16, 10, .07)
    disk(.36, -.02, .07, .05, .0, 6, n=24, wr=.12); man_bits(*SM); about(foot=0, r1=r1, r2=r2, z2=z2); cbox(-.33, .33, -.33, .33, 0, 1.15)
def snowman_bits_a():
    """only the bits, placed for a head of radius .275 centred at z .93 (same numbers as snowman_a)"""
    man_bits(*SM); about(foot=0, r1=SM[1], r2=SM[3], z2=SM[2])


def spike(x, y, l, r, seed, k=7):
    n = 5 if S.lod else 7; q = np.linspace(0, 1, 4 if S.lod else k); g = rnd('sp', seed); pr = [(max(r * (1 - v) ** .8 * (1 + .16 * math.sin(v * 21 + seed)), .0006), -l * v) for v in q]; lathe('glass_ice', pr[::-1], (x, y, 0), n=n, sm=80, tint=.95, ao=0); lathe(PLAIN, [(max(a * .42, .0004), b * .82) for a, b in pr][::-1], (x, y, 0), n=4, sm=80, tint=(1.05, 1.12, 1.2), ao=0)
def icicle_a(): spike(0, 0, .52, .026, 1, 9); ball('snow_cap', .035, (0, 0, 0), 8, 4, sq=(1.5, 1.2, .5), noise=.12); grip((0, 0, -.06), (0, 0, -1), (0, -1, 0)); about(length=.52)
def icicle_b(): [spike(x, y, l, r, i) for i, (x, y, l, r) in enumerate(((-.07, 0, .30, .019), (0, .008, .44, .024), (.065, -.006, .21, .016), (.11, .004, .12, .011)))]; S.lod or pad(-.11, .15, -.028, .028, -.012, .03, .012, .008, 4, step=.05); about(length=.44)
def icicle_c():
    """row for 1.2 m of eave"""
    g = rnd('row'); [spike(-.57 + i * .088 + .03 * g.random(), .012 * (g.random() - .5), .07 + .26 * g.random() ** 1.6 + .10 * (i in (4, 9)), .009 + .009 * g.random(), i, 5) for i in range(14)]; pad(-.6, .6, -.022, .022, -.012, .028, .010, .008, 7, step=.12); about(length=1.2)


def ice_plate_a():
    """thin ice over a puddle, .75 m: states `whole`, `cracked`, then piece_1..6 adrift"""
    g = rnd('ice'); n = 18; a = np.arange(n) / n * TAU; R = .72 * (1 + .13 * wob(np.cos(a) * 2, np.sin(a) * 2, 3)); sites = [(.05, .12), (.42, .28), (-.38, .34), (-.42, -.25), (.10, -.42), (.48, -.18)]; TH = .022; top = ((.95, 1.0, 1.05))
    f = lambda uv, d: np.c_[uv, uv[:, 0] * 0 - d]; frost = lambda uv: (.72 + .5 * n3(np.c_[uv, uv[:, 0] * 0], 7, 2))[:, None] * A(*top); poly = np.c_[R * np.cos(a), R * np.sin(a)] * .80      # convex enough: clipped cells follow it
    def clip(P):
        for i in range(n):
            p, q = poly[i], poly[(i + 1) % n]; e = q - p; m = A(e[1], -e[0]); out = []
            for s, t in zip(P, np.roll(P, -1, 0)):
                ds, dt = (s - p) @ m, (t - p) @ m
                if ds <= 0: out.append(s)
                if ds * dt < 0: out.append(s + (t - s) * ds / (ds - dt))
            P = np.array(out) if len(out) > 2 else P
        return P
    m = (('glass_ice', frost), ('glass_ice', (.5, .6, .7)))
    with part('whole', (0, 0, 0), alone=True): shard(clip(np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)), f, TH, m, e=.24, rim=(PLAIN, (.82, .95, 1.05)))
    with part('cracked', (0, 0, 0), alone=True):
        shard(clip(np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)), f, TH, m, e=.24, rim=(PLAIN, (.82, .95, 1.05)))
        for i in range(11):      # star of cracks from the foot
            q = i * TAU / 11 + .3 * g.random(); p = [A(.02, .0, .0012)]; l = .22 + .3 * g.random()
            for j in range(4): q += (g.random() - .5) * .7; p.append(p[-1] + A(math.cos(q), math.sin(q), 0) * l / 4)
            for s, t, w0, w1 in zip(p, p[1:], (.005, .0038, .0026, .0014), (.0038, .0026, .0014, .0004)): d = unit(t - s); v = A(-d[1], d[0], 0); add(PLAIN, [s - v * w0, s + v * w0, t + v * w1, t - v * w1], [(0, 2, 1), (0, 3, 2)], sm=0, tint=(1.15, 1.2, 1.25), ao=0)
        for r in (.10, .21): b = np.linspace(0, TAU, 12); pts = [A(.02 + r * (1 + .2 * (g.random() - .5)) * math.cos(q), r * (1 + .2 * (g.random() - .5)) * math.sin(q), .0012) for q in b]; [add(PLAIN, [s * A(.99, .99, 1), s * A(1.02, 1.02, 1), t * A(1.02, 1.02, 1), t * A(.99, .99, 1)], [(0, 1, 2), (0, 2, 3)], sm=0, tint=(1.1, 1.16, 1.22), ao=0) for k, (s, t) in enumerate(zip(pts, pts[1:])) if k % 4 != 3]
    for i in range(6):
        with part(f'piece_{i + 1}', alone=True): shard(clip(cell(sites, i, (-1, -1), (1, 1))), f, TH, m, e=.24, rim=(PLAIN, (.9, 1.02, 1.12)), rough=.006, seed=i)
    about(foot=0, radius=.62)


def pebble_flat_a(): ball('rock_a', .036, (0, 0, 0), 12, 7, sq=(1.15, .92, .30), noise=.09, seed=4, tint=1.35); grip((0, 0, 0), (0, 0, 1), (0, -1, 0)); about(hold='R')


# ------------------------------------------------------------------------------------------------ mochi
def dough(r, h, seed, grain, tint, n=20):
    n = 9 if S.lod else n; a = np.arange(n) / n * TAU; k = [(1., .02), (1.04, .22), (.98, .5), (.82, .78), (.55, .95), (.26, 1.02), (.01, 1.03)]; g = rnd('dough', seed); P = np.array([[(r * q * (1 + .07 * wob(math.cos(b) * 2, math.sin(b) * 2 + z, seed)) * math.cos(b), r * q * (1 + .07 * wob(math.cos(b) * 2, math.sin(b) * 2 + z, seed)) * math.sin(b), h * z + grain * (g.random() - .5) * (q < 1) * min(1, q * 1.4)) for b in a] for q, z in k]); grid(PLAIN, P, wrap=True, sm=28 if grain > .004 else 80, tint=np.asarray(tint, float) * (1 - (grain * 14) * g.random((7, n)))[..., None], ao=.8)
def mochi_a():
    """dough in the mortar, three moments: shape_1 steamed rice, shape_2 half pounded, shape_3 smooth"""
    with part('shape_1', (0, 0, 0), alone=True): dough(.135, .085, 1, .016, (1.1, 1.06, .96)); g = rnd('grains'); [ball(PLAIN, .0075, (.10 * math.cos(q), .10 * math.sin(q), .062 + .018 * g.random()), 5, 3, sq=(1.6, .8, .8), tint=(1.15, 1.12, 1.02)) for q in g.random(0 if S.lod else 16) * TAU]
    with part('shape_2', (0, 0, 0), alone=True): dough(.145, .065, 2, .005, (1.12, 1.08, 1.0))
    with part('shape_3', (0, 0, 0), alone=True): dough(.13, .082, 5, .0, (1.15, 1.12, 1.06), 24)
    about(foot=0)
def mortar_bare_a():
    """mortar_a of props_b.glb at work: the very same trunk and tray (same origin, same seed), without the mallet standing in it and without its heap of rice. mochi_a goes to `anchor_dough`, in the hollow"""
    keep = S.seed, S.damp; S.seed, S.damp = MORTAR_SEED, .3; props_life.mortar_a(); S.seed = keep[0]      # the damp foot is painted after this function: S.damp stays
    with at((-.13, .05, .57), rz=-24): M = np.linalg.inv(S.xf[-1])      # the frame of the mallet in props_life.mortar_a
    def gone(op): P = op[1].reshape(-1, 3); q = P @ M[:3, :3].T + M[:3, 3]; mallet = op[0] == WL and q[:, 0].min() > -.08 and np.abs(q[:, 1]).max() < .15 and q[:, 2].min() > -.09; return mallet or (op[0] == PLAIN and np.hypot(P[:, 0] + .25, P[:, 1] - .05).max() < .22)
    n = len(S.ops); S.ops = [o for o in S.ops if not gone(o)]; assert n - len(S.ops) == 5, f'mortar_a has changed: {n - len(S.ops)} pieces taken away instead of 5 (shaft and its two ends, head, rice)'
    mark('anchor_dough', (-.25, .05, .455)); about(foot=0, _bake=.7); S.col = []      # the collider of the mortar_a stays in the world
def mochi_plate_a():
    """tray of round cakes; cake_1..6 go one by one"""
    box(-.17, .17, -.11, .11, .012, .022, PLAIN, ch=.002, tint=(.30, .028, .02)); [box(*q, .012, .036, PLAIN, ch=.003, tint=(.34, .03, .022)) for q in ((-.176, -.168, -.116, .116), (.168, .176, -.116, .116), (-.176, .176, -.116, -.108), (-.176, .176, .108, .116))]; [box(x - .01, x + .01, -.09, .09, 0, .012, PLAIN, ch=.002, tint=BLACK) for x in (-.12, .12)]
    for i, (x, y, z, c) in enumerate(((-.10, -.045, .022, 0), (0, -.05, .022, 1), (.10, -.045, .022, 0), (-.055, .045, .022, 1), (.06, .046, .022, 2), (.005, -.002, .056, 0))):
        with part(f'cake_{i + 1}'): n = 9 if S.lod else 16; lathe(PLAIN, [(.030, z), (.0385, z + .009), (.0375, z + .021), (.027, z + .032), (.012, z + .0355), (.001, z + .036)], (x, y, 0), n=n, sm=80, tint=[(1.14, 1.1, 1.02), (1.05, .72, .72), (.52, .62, .3)][c])
    palm((0, 0, -.006), True); about(hold='both', foot=0)


# ------------------------------------------------------------------------------------------------ chest, kite, chimes
def chest_a():
    """iron-bound chest, `lid` hinged behind: open = -105 degrees about x (glTF). Empty inside, lined with paper"""
    W, D, H, t = .42, .25, .40, .024; nb = 1 if S.lod else 3
    for y0, y1, tn in ((-D, -D + t, 1.05), (D - t, D, .9)): [box(-W, W, y0, y1, .03 + i * (H - .03) / nb + .0015, .03 + (i + 1) * (H - .03) / nb - .0015, WD, ch=.003, tint=1.75 * tn, var=.18, segs=1) for i in range(nb)]
    for s in (-1, 1): [box(*sorted((s * W, s * (W - t))), -D + t, D - t, .03 + i * (H - .03) / nb + .0015, .03 + (i + 1) * (H - .03) / nb - .0015, WD, ch=.003, tint=1.7, var=.18, segs=1) for i in range(nb)]
    box(-W + t, W - t, -D + t, D - t, .04, .055, WL, ch=0, tint=.8); box(-W - .012, W + .012, -D - .012, D + .012, .0, .035, WD, ch=.006, tint=1.3); cbox(-W - .01, W + .01, -D - .01, D + .01, 0, H + .1)
    for y0, y1 in ((-D + t - .001, -D + t + .001), (D - t - .001, D - t + .001)): box(-W + t, W - t, y0, y1, .055, H - .004, PLAIN, ch=0, tint=(.75, .66, .5))
    for s in (-1, 1): box(*sorted((s * (W - t - .001), s * (W - t + .001))), -D + t, D - t, .055, H - .004, PLAIN, ch=0, tint=(.75, .66, .5))
    e = .0035
    if not S.lod:
        for s in (-1, 1):
            for z0, z1 in ((.035, .10), (H - .07, H - .002)): box(*sorted((s * (W + e), s * (W - .075))), -D - e, -D + .001, z0, z1, IRON, ch=.001, tint=1.5); box(*sorted((s * (W - .001), s * (W + e))), -D - e, -D + .075, z0, z1, IRON, ch=.001, tint=1.5); [stud((s * (W - x), -D - e, (z0 + z1) / 2 + q), .005, tint=2.3) for x, q in ((.015, .018), (.015, -.018), (.058, .018), (.058, -.018))]
            a = np.linspace(0, math.pi, 9); tube(IRON, [(s * (W + .008 + .020 * math.sin(q)), .062 * math.cos(q), .255 - .038 * math.sin(q)) for q in a], .0055, n=6, tint=1.9); [ball(IRON, .012, (s * (W + .004), y, .257), 7, 4, sq=(.6, 1, 1), tint=1.7) for y in (-.062, .062)]
        V = [(.055 * math.cos(q), -D - .0045, H - .078 + .060 * math.sin(q)) for q in np.arange(16) / 16 * TAU]; extrude(IRON, [(v[0], v[2]) for v in V], -D - .0055, -D, tint=1.6); box(-.004, .004, -D - .0068, -D - .005, H - .098, H - .070, PLAIN, ch=0, tint=(.02, .02, .02)); [stud((.043 * math.cos(q), -D - .0055, H - .078 + .047 * math.sin(q)), .0045, tint=2.4) for q in (.8, 2.34, 3.94, 5.48)]
    with part('lid', (0, D, H), open=-105):
        r = .05; n = 3 if S.lod else 9; prf = [(y, H + .002 + .03 + r * math.cos(y / (D + .012) * 1.15) ** 1.0) for y in np.linspace(-D - .012, D + .008, n)]; lo = H + .002; X = [-W - .012, W + .012]; sec = np.array([*prf, (D + .008, lo), (-D - .012, lo)]); P = np.array([np.c_[np.full(len(sec), x), sec] for x in X]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[sec, sec[:1]], axis=0).T))]; grid(WD, P, np.stack(np.meshgrid(l, X)[::-1], -1), wrap=True, sm=30, tint=1.8); m = len(sec)
        for q, f in ((0, -1), (1, 1)): c = np.array([(X[q], *s) for s in sec]); add(WD, c, np.array([(m - 1, i + 1, i) for i in range(m - 2)])[:, ::-f], sm=0, tint=1.6)
        flat(PLAIN, -W + t, W - t, -D + t, D - t, lo - .0008, down=True, tint=(.75, .66, .5))
        if not S.lod:
            for x in (-.27, .27): sec2 = np.array([(y * 1.0, z + e) for y, z in prf]); P = np.array([np.c_[np.full(n, x + d), sec2] for d in (-.026, .026)]); grid(IRON, P, sm=60, tint=1.5); [grid(IRON, np.stack([P[k], P[k] - A(0, 0, e)])[::1 if k else -1], tint=1.5) for k in (0, 1)]; [stud((x, y, z + e), .006, d=(0, 0, 1), tint=2.3) for y, z in (prf[1], prf[4], prf[7])]; box(x - .026, x + .026, -D - .012 - e, -D - .010, lo + .002, prf[0][1] + e, IRON, ch=0, tint=1.5)
            box(-.022, .022, -D - .012 - e, -D - .009, lo - .055, prf[0][1] + .002, IRON, ch=.001, tint=1.8); ball(GOLD, .008, (0, -D - .018, lo - .038), 8, 5, tint=1.1)
    mark('anchor_inside', (0, 0, .057)); about(foot=0, use='open')


def kite_a():
    """rectangular paper kite, red sun over waves; faces -y, origin where the line is tied (.35 m in front)"""
    y, W, H = .34, .29, .39; bul = lambda u, v: y - .035 * (1 - u * u) - .01 * (1 - v * v); on = lambda u, v, d=0.: (u * W, bul(u, v) - d, v * H); u, v = np.linspace(-1, 1, 5 if S.lod else 13), np.linspace(-1, 1, 4 if S.lod else 7); sheet(PLAIN, [[on(a, b) for a in u] for b in v], tint=PAPER, tint2=np.multiply(PAPER, .85), gap=.0006)
    q = np.arange(12 if S.lod else 30) / (12 if S.lod else 30) * TAU; grid(PLAIN, np.array([[on(.56 * k * math.cos(b), .18 + .56 * k * math.sin(b) * W / H, .0024) for b in q] for k in (1, .75, .5, .25, .01)]), wrap=True, flip=True, sm=80, tint=(.90, .07, .035), ao=0)
    for j, (z, c, amp) in enumerate(((-.52, (.09, .17, .38), .09), (-.72, (.32, .46, .62), .07))): m = 25; x = np.linspace(-.985, .985, m); T_ = np.array([on(a, z + amp * abs(math.sin(a * 6 + j * 1.3)) ** .7, .0034 + .0014 * j) for a in x]); B_ = np.array([on(a, -.985, .0034 + .0014 * j) for a in x]); grid(PLAIN, np.stack([B_, T_]), sm=80, tint=c, ao=0)
    if not S.lod: brush('ten', lambda a, b: on(a * .26, .18 + b * .20, .0042), .2, tint=(1.12, 1.08, 1.0)); [tube(PLAIN, [on(*a), on(*b)], .0022, n=3, tint=(.05, .045, .05), caps=False, ao=0) for a, b in (((-1, -1, .001), (-1, 1, .001)), ((1, -1, .001), (1, 1, .001)))]
    for a, b in (((-1.03, 1), (1.03, 1)), ((-1.03, 0), (1.03, 0)), ((-1.03, -1), (1.03, -1)), ((0, -1.02), (0, 1.03)), ((-1, -1), (1, 1)), ((1, -1), (-1, 1))): tube(PLAIN, [on(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, -.004) for k in np.linspace(0, 1, 6)], .0032, n=4, tint=CANE)
    for p in ((-1, 1), (1, 1), (0, 0), (0, -1)): tube(PLAIN, [on(*p), (0, 0, .05)], .0008, n=3, tint=PAPER, caps=False)
    with part('tail', (0, y, -H)): S.wind = lambda W_: np.clip((-H - W_[:, 2]) / 1.1, 0, 1); [sheet(RED if s > 0 else PLAIN, [[(s * W * .62 + x * .014 + .03 * math.sin(k * 7 + s), y + .02 * math.sin(k * 9 + s * 2), -H - 1.1 * k) for x in (-1, 1)] for k in np.linspace(0, 1, 12)], tint=1.2 if s > 0 else PAPER, gap=.0005) for s in (-1, 1)]; S.wind = None
    mark('anchor_line', (0, 0, .05)); grip((0, y + .008, 0)); about(hold='R')


def chime_rail_a():
    """rail of 3 m for the twelve wind chimes: origin at its middle, under a beam. anchor_chime_1..12 = tops of the cords"""
    beam((-1.5, 0, -.035), (1.5, 0, -.035), .05, .06, WD, ch=.008, tint=1.5); [(box(x - .03, x + .03, -.03, .03, -.075, .01, IRON, ch=.003, tint=1.5)) for x in (-1.35, 0, 1.35)]
    for i in range(12):
        x = -1.32 + i * .24; S.lod or tube(IRON, [(x, 0, -.06), (x, 0, -.082), (x + .009, 0, -.092), (x, 0, -.10), (x - .009, 0, -.092)], .0022, n=4, tint=2.); mark(f'anchor_chime_{i + 1}', (x, 0, -.098), note=i + 1)
    about(length=3)


# ------------------------------------------------------------------------------------------------ footbridge, boat
def bridge_foot_a():
    """footbridge over a stream, 4.6 m along y, deck at z .30, 1.5 m wide, three boards gone. `broken`: the splintered ends, hidden when plank_1..3 are laid. bridge_foot_a_fix_col closes the gap"""
    L, W, zt = 2.3, .75, .30; arch = lambda y: .16 * (1 - (y / L) ** 2); g = rnd('br')
    for s in (-1, 1):
        p = [(s * .52, y, zt - .13 + arch(y)) for y in np.linspace(-L, L, 4 if S.lod else 9)]; limb(p, .095, 10)
        for e in (-1, 1):
            with at((s * .52, e * L, zt - .13), rx=-90 * e): S.lod or rings((0, 0, 0), .095, 1, n=9)
    n = 17; pitch = 2 * L / n; gap = (7, 8, 9)
    for i in range(n):
        y = -L + (i + .5) * pitch; z = zt - .021 + arch(y); sl = -.32 * y / L ** 2; d = A(0, 1, sl)
        def board(x0, x1, mat=WL, t=1., **k): beam((x0, y, z), (x1, y, z), pitch - .012, .042, mat, up=(0, -sl, 1), ch=.006, tint=t, segs=1, **k)
        if i in gap:
            j = gap.index(i)
            with part(f'plank_{j + 1}', (0, y, z)): board(-W, W, t=1.35); S.lod or [stud((x, y + q, z + .021), .008, d=(0, 0, 1), tint=2.2) for x in (-.52, .52) for q in (-.06, .06)]
            with part('broken_' + str(j + 1), (0, y, z), alone=False):
                if j != 1: s = -1 if j == 0 else 1; snap((s * W, y, z), (s * .40, y, z - .02), pitch - .012, .04, WL, .72, (0, 1), seed=j, l=.2)
                if j == 2: snap((-W, y, z), (-.46, y, z), pitch - .012, .04, WL, .72, (0, 1), seed=8, l=.12)
        else: board(-W + .02 * (g.random() - .5), W + .02 * (g.random() - .5), t=.78 + .25 * g.random()); S.lod or [stud((x, y, z + .021), .008, d=(0, 0, 1), tint=1.6) for x in (-.52, .52)]
    for s in (-1, 1):
        for y in (-L + .22, 0, L - .22): z = zt + arch(y); beam((s * .70, y, z - .28), (s * .70, y, z + .72), .075, .075, WD, up=(0, -1, 0), ch=.012, tint=1.4); ball('snow_cap', .058, (s * .70, y, z + .725), 9, 5, sq=(1, 1, .62), noise=.10, seed=int(y * 3 + s) + 9)
        p = [(s * .70, y, zt + arch(y) + .60) for y in np.linspace(-L + .1, L - .1, 4 if S.lod else 9)]; sweep(WL, p, ring(.030, 6 if S.lod else 8), sm=60, tint=.95); S.lod or [hoop('straw', .043, 0, .009, n=10, o=(s * .70, y, zt + arch(y) + .615), tint=.7) for y in (-L + .22, 0, L - .22)]
    for y0, y1, sd in ((-L + .06, -.50, 1), (.62, L - .06, 2)):
        for s in (-1, 1): m = [(q, zt + arch(q)) for q in np.linspace(y0, y1, 4)]; [snow(*sorted((s * .44, s * .73)), m, .055, .008, .004, sd + s * 3, step=.42, uneven=.5, edge=.3)]
    for e in (-1, 1): [ball('rock_a', .22, (s * .52, e * (L + .02), .0), 10, 6, sq=(1.2, .9, .8), noise=.13, seed=int(e * 2 + s) + 8) for s in (-1, 1)]
    c = lambda ys: [cprism([(-W, a, zt + arch(a) - .22), (W, a, zt + arch(a) - .22), (W, b, zt + arch(b) - .22), (-W, b, zt + arch(b) - .22)], [(-W, a, zt + arch(a)), (W, a, zt + arch(a)), (W, b, zt + arch(b)), (-W, b, zt + arch(b))]) for a, b in zip(ys, ys[1:])]; g0, g1 = -L + 7 * pitch, -L + 10 * pitch; c([-L, -1.3, g0]); c([g1, 1.3, L])
    for s in (-1, 1): [cbox(*sorted((s * .62, s * .80)), a, b, zt - .1, zt + .75) for a, b in ((-L, -1), (-1, 1), (1, L))]
    keep = S.col; S.col = []; c([g0, (g0 + g1) / 2, g1]); P_.extras['_fix'] = S.col; S.col = keep; mark('anchor_work', (0, g0 - .35, zt + arch(g0 - .35)), (0, 0, 1), (0, 1, 0)); about(foot=0, use='bridge', gap=[round(float(-g1), 2), round(float(-g0), 2)])


def boat_row_a():
    """the lake boat of props.glb made for use: floats at z 0 (draught .12), bow to -y, stands open and dry. `oar` = stern oar on its pin, `oar_2` = paddle lying inside. Anchors: stand (rower), sit (passenger), lantern (bow), oar_grip"""
    m = 7 if S.lod else 21; t = np.linspace(0, 1, m); y = -2.42 + 4.84 * t; W = .7 * np.clip(1 - (1 - np.clip(t / .55, 0, 1)) ** 2.3, 0, 1) * (1 - .16 * np.clip((t - .6) / .4, 0, 1) ** 1.5) + .035; Bt = W * .72 * np.clip(t / .3, 0, 1) ** .6; top = .44 + .34 * (1 - np.clip(t / .55, 0, 1)) ** 2.2 + .06 * np.clip((t - .7) / .3, 0, 1) ** 2; bot = -.12 + .46 * (1 - np.clip(t / .3, 0, 1)) ** 2.2 + .05 * np.clip((t - .8) / .2, 0, 1) ** 2; rake = -.3 * np.clip(1 - t / .3, 0, 1) ** 2; I = lambda q, a: float(np.interp(q, y, a)); K3 = 3
    for s in (-1, 1):
        for d, inner, tn in ((0., False, 1.0), (-.034, True, .9)):
            for j in range(1 if S.lod else K3):      # three strakes, each lapped over the one below
                a, b = (0, 1) if S.lod else (j / K3, (j + 1) / K3); mid = lambda k: (Bt + (W - Bt) * k, bot + (top - bot) * k); (x0, z0), (x1, z1) = mid(a), mid(b); o = .007 * (0 if S.lod or inner else 1); P = np.stack([np.c_[s * np.maximum(x0 + d + o, .012), y + rake * a, z0 - .012 * (j > 0) * (not inner)], np.c_[s * np.maximum(x1 + d, .012), y + rake * b, z1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[1], axis=0), axis=1))]; h = .19 * (j + A(0, .96)); c = .86 + .12 * ((j * 7 + (s > 0) * 3) % 5) / 4; wet = A(.62, .6, .58) if j == 0 and not inner else A(1, 1, 1); grid(WL, P, np.stack([np.stack([l, l * 0 + h[0]], -1), np.stack([l, l * 0 + h[1]], -1)]), flip=(s < 0) != inner, tint=(np.array([wet, A(1, 1, 1)])[:, None] * np.ones((1, m, 1))) * tn * c, sm=40)
        if not S.lod: [tube(IRON, [(s * (I(q, Bt) + (I(q, W) - I(q, Bt)) * k + .006), q, I(q, bot) + (I(q, top) - I(q, bot)) * k), (s * (I(q, Bt) + (I(q, W) - I(q, Bt)) * k + .010), q, I(q, bot) + (I(q, top) - I(q, bot)) * k)], .007, n=5, tint=2.) for q in np.linspace(-1.5, 2.2, 7) for k in (.37, .70, .93)]
    for dz, fl, tn in ((0, True, .6), (.035, False, .82)): b = np.maximum(Bt - (0 if fl else .03), .01); P = np.stack([np.c_[-b, y, bot + dz], np.c_[b * 0, y, bot + dz], np.c_[b, y, bot + dz]]); grid(WL, P, P[..., [1, 0]], flip=not fl, tint=tn)
    if not S.lod:      # slatted floor
        [box(x - .055, x + .055, -1.25 + .25 * abs(k), 2.28, .02 + bot[m // 2] + .035, .02 + bot[m // 2] + .053, WL, ch=.004, tint=1.1 + .08 * (k % 2), segs=2) for k, x in enumerate(np.linspace(-.36, .36, 7), -3)]
    for s in (-1, 1): sweep(WD, np.c_[s * (W + .004), y + rake, top], [(-.032, -.035), (.032, -.035), (.032, .02), (.02, .032), (-.02, .032), (-.032, .02)] if not S.lod else [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)], sm=40, tint=1.6)
    e = -1; box(-W[e] + .01, W[e] - .01, y[e] - .045, y[e], bot[e], top[e] - .02, WL, ch=.008, tint=.9); beam((-W[e] - .07, y[e] - .02, top[e] + .01), (W[e] + .07, y[e] - .02, top[e] + .01), .085, .07, WD, ch=.014, tint=1.6); beam((0, y[0] + .02, bot[0] - .03), (0, y[0] - .37, top[0] + .12), .085, .10, WD, up=(0, -1, 0), ch=.014, tint=1.5)
    for q in (-1.15, .15): z = I(q, top) - .15; f = (z - I(q, bot)) / (I(q, top) - I(q, bot)); w = I(q, Bt) + (I(q, W) - I(q, Bt)) * f - .03; box(-w, w, q - .14, q + .14, z - .036, z, WL, ch=.009, tint=1.15); S.lod or [beam((s * (I(q, Bt) - .045), q, I(q, bot) + .04), (s * (w - .03), q, z - .036), .05, .05, WL, up=(0, -1, 0), ch=.006, tint=.95) for s in (-1, 1)]
    if not S.lod:
        for q in (-.5, .8, 1.6): [beam((s * (I(q, Bt) - .05), q, I(q, bot) + .035), (s * (I(q, W) - .062), q, I(q, top) - .02), .045, .04, WL, up=(0, -1, 0), ch=.007, tint=1., caps=(0, 0)) for s in (-1, 1)]
        a = np.linspace(0, TAU * 3.2, 46); cord([(.0 + (.075 + .010 * q / TAU) * math.cos(q), -1.72 + (.075 + .010 * q / TAU) * math.sin(q), .235 + .004 * q) for q in a], .0095, .9)
        for s in (-1, 1): k = slice(4, 12); n_ = len(y[k]); sweep('snow_cap', np.c_[s * (W + .004), y + rake, top + .03][k], [(.034, -.01), (.036, .008), (.02, .026), (-.02, .026), (-.036, .008), (-.034, -.01)], scale=np.sin(np.linspace(.1, math.pi - .1, n_)) ** .5 * (1 + .15 * np.sin(np.arange(n_) * 1.9)), sm=80, ao=.5)
    Pn = A(.10, 2.43, top[e] + .055); lathe(IRON, [(.013, -.03), (.013, .045), (.020, .05), (.020, .06), (.001, .068)], Pn - A(0, 0, .02), n=9, sm=40, tint=2.)
    with part('oar', Pn, blade=[.1, -.42, -4.0]):      # long two-piece stern oar, bent at the joint; handle over the stern, blade in the water
        h, j, b = A(-.02, 1.02, 1.12), A(.10, 2.50, .54), A(.16, 4.12, -.52); d = unit(j - h); d2 = unit(b - j); tube(WL, [h, h + d * .5, j + d * .22], [.021, .024, .03], n=8, tint=1.2); beam((h[0] - .11, h[1] + .02, h[2] - .01), (h[0] + .11, h[1] + .02, h[2] - .01), .034, .034, WL, ch=.01, tint=1.3); q = np.linspace(0, 1, 3 if S.lod else 7); L_ = np.linalg.norm(b - j) + .3; s_ = j - d2 * .30; P = []
        for v in q: ww, th = np.interp(v, [0, .3, .6, .97, 1], [.032, .04, .075, .085, .07]), np.interp(v, [0, .3, 1], [.026, .022, .009]); c = s_ + d2 * L_ * v; u = unit(np.cross(d2, A(1, 0, 0))); P.append([c + A(1, 0, 0) * ww * a_ + u * th * b_ for a_, b_ in ((1, 0), (.55, .9), (-.55, .9), (-1, 0), (-.55, -.9), (.55, -.9))])
        P = np.array(P); grid(WL, P, np.stack(np.meshgrid(q * L_, np.arange(7) * .04, indexing='ij'), -1), wrap=True, flip=True, sm=35, tint=np.linspace(1.15, .75, len(q))[:, None, None] * np.ones((1, 6, 3))); [add(WL, P[k], np.array([(0, i, i + 1) for i in range(1, 5)])[:, ::f], sm=0, tint=1.2) for k, f in ((0, 1), (-1, -1))]
        S.lod or [hoop('straw', .043, 0, .0085, n=10, o=tuple(j - d2 * o - d * 0), tint=.75) for o in (.13, .18)]; mark('anchor_oar_grip', h + A(0, .02, 0), (0, 1, -.38), (0, -.4, -1))
    with part('oar_2', (-.30, .75, .10)): p, q = A(-.32, -.75, .035), A(-.29, 1.35, .045); tube(WL, [p, p + (q - p) * .7], .017, n=7, tint=1.25); beam(p + (q - p) * .66, q, .125, .02, WL, up=(0, 0, 1), ch=.007, tint=1.2); beam(p - A(.06, 0, 0), p + A(.06, 0, 0), .028, .028, WL, ch=.008, tint=1.3)
    mark('anchor_stand', (-.10, 1.62, -.012), (0, 0, 1), (0, 1, 0)); mark('anchor_sit_1', (0, .15, I(.15, top) - .15)); mark('anchor_lantern', (0, -2.55, .95)); mark('anchor_oar_pin', Pn); about(foot=0, draught=.12, length=5.2)
    for a, b in ((-2.42, -1.6), (-1.6, -.6), (-.6, .8), (.8, 2.42)):
        w0, w1, g0, g1, z0, z1 = I(a, W) + .03, I(b, W) + .03, I(a, bot), I(b, bot), I(a, top) + .035, I(b, top) + .035; cprism([(-w0, a, g0 - .06), (w0, a, g0 - .06), (w1, b, g1 - .06), (-w1, b, g1 - .06)], [(-w0, a, g0 + .10), (w0, a, g0 + .10), (w1, b, g1 + .10), (-w1, b, g1 + .10)])
        for s in (-1, 1): o = [(s * w0, a), (s * w1, b)]; i = [(s * max(w1 - .12, .02), b), (s * max(w0 - .12, .02), a)]; f = o + i; f = f if s > 0 else f[::-1]; zz = {a: z0, b: z1}; bb = {a: g0, b: g1}; cprism([(u, v, bb[v] - .06) for u, v in f], [(u, v, zz[v]) for u, v in f])
    cbox(-.62, .62, 2.32, 2.44, -.1, .53)
