"""What the hero holds, eats, writes and reads. See play_props_kit.py for the axes; sizes in metres."""
from play_props_kit import *


def wrap(z0, z1, r, mat='straw', tint=.7, n=9, w=.0040, step=2.7):
    """cord wound tightly round a handle"""
    if S.lod: return
    k = max(2, round((z1 - z0) / (w * step))); z = np.linspace(z0, z1, k * 2 + 1); f = np.r_[np.tile(A(0, 1), k), 0]; lathe(mat, np.c_[r + w * (.18 + .5 * f), z], n=n, sm=75, tint=(.55 + .6 * f)[:, None] * np.ones(3) * np.asarray(tint, float))


def ribbed(H, r, z0, tint, n=16, ribs=8, sq=2.6, neck=.62, mat='glow_paper'):
    """paper skin on its bamboo ribs, from z0 upward"""
    pr, tn = [], []; R = lambda t: r * (1 - (1 - neck) * abs(2 * t - 1) ** sq)
    for i in range(ribs + 1):
        t = i / ribs; g = 1 - .5 * abs(2 * t - .86) ** 2; pr.append((R(t), z0 + H * t)); tn.append(np.multiply(tint, g * .66))
        if i < ribs: q = (i + .5) / ribs; pr.append((R(q) - .0035, z0 + H * q)); tn.append(np.multiply(tint, g * 1.06))
    lathe(mat, pr, n=n, sm=70, tint=np.array(tn), ao=0); return R


# ------------------------------------------------------------------------------------------------ light
def hand_lantern_a():
    """paper lantern swinging under a short stick: stick along +z, body hinged at its hooked tip"""
    J = A(0, -.165, .352); tube(WD, [(0, 0, -.10), (0, 0, .02), (0, 0, .27)], [.0125, .0118, .0105], n=9, tint=1.5); lathe(WD, [(.001, -.108), (.012, -.106), (.0145, -.098), (.0145, -.09), (.012, -.084)], n=10, tint=1.1); wrap(-.055, .065, .0122, RED, .8)
    lathe(IRON, [(.0125, .25), (.0135, .252), (.0135, .278), (.009, .284)], n=10, tint=1.8); tube(IRON, curve([(0, 0, .28), (0, -.012, .335), (0, -.07, .372), (0, -.135, .372), (0, -.166, .355), (0, -.158, .336)], 4), .0042, n=6, tint=1.7)
    with part('body', J), at((0, J[1], 0)):
        T = J[2] - .075; H = .235; B = T - H; a = np.linspace(0, math.pi, 9); tube(IRON, [(.052 * math.cos(q), 0, T + .012 + .056 * math.sin(q) ** .8) for q in a], .0026, n=5, tint=1.7); hoop(IRON, .008, 0, .002, n=8, k=4, o=(0, 0, J[2]), tint=1.8)
        R = ribbed(H, .088, B, (1.0, .93, .8))
        for z0, z1, s in ((T - .004, T + .022, 1), (B - .022, B + .004, 1)): lathe(WD, [(.036, z0), (.0585, z0), (.0615, z0 + .004), (.0615, z1 - .004), (.0585, z1), (.036, z1)], n=18, sm=40, tint=np.array([.4, .5, .9, .9, .5, .4])[:, None] * np.ones(3))
        lathe(WD, [(.001, B - .012), (.04, B - .012)][::-1], n=12, tint=.5); lathe(GOLD, [(.0622, T + .006), (.0626, T + .011), (.0622, T + .016)], n=18, tint=.9)
        for s in (0, 180):
            with at((0, 0, 0), rz=s): zz, k = (T + B) / 2, .046; brush('yuki', lambda u, v: (u * k, -math.sqrt(max((R((v * k * 1.3 + H / 2) / H) + .0015) ** 2 - (u * k) ** 2, 1e-6)), zz + v * k * 1.3), .2)
        lathe(RED, [(.001, B - .078), (.0085, B - .078), (.0055, B - .046), (.0075, B - .036), (.003, B - .03), (.003, B - .012)], n=8, tint=np.array([.6, .9, 1.2, 1.3, 1., .8])[:, None] * np.ones(3)); mark('anchor_lamp_1', (0, 0, (T + B) / 2), radius=6, power=.3)
    grip(); grip(left=True); about(hold='L', foot=.17)


def torch_a():
    """pine torch: stick, head of resin rags bound with cord. The flame is its own node"""
    g = rnd('torch'); z = np.linspace(-.17, .36, 7); tube(WD, np.c_[.0025 * np.sin(z * 14), .002 * np.cos(z * 11), z], np.linspace(.0135, .0165, 7), n=8, tint=1.5); wrap(-.05, .055, .0142, 'straw', .75)
    a = np.arange(12) / 12 * TAU; pr = [(.017, .335), (.029, .355), (.036, .40), (.0375, .45), (.034, .49), (.022, .515), (.001, .52)]; P = np.array([[(r * (1 + .09 * math.sin(3 * q + h * 60)) * math.cos(q + h * 3), r * (1 + .09 * math.sin(3 * q + h * 60)) * math.sin(q + h * 3), h) for q in a] for r, h in pr]); c = np.array([(1.0, .82, .6), (.85, .66, .46), (.5, .37, .27), (.2, .15, .12), (.09, .075, .07), (.06, .05, .05), (.05, .045, .045)]); grid('straw', P, np.stack(np.meshgrid(np.arange(7) * .04, np.arange(13) * .02, indexing='ij'), -1), wrap=True, sm=50, tint=c[:, None] * np.ones((1, 12, 1)))
    for h, r in ((.352, .029), (.375, .0335), (.425, .0385)): hoop('straw', r, h, .0042, n=12, k=4, tint=.42)
    for i in range(0 if S.lod else 5): q, h = g.random() * TAU, .42 + .07 * g.random(); ball('glow_fire', .007, (.034 * math.cos(q), .034 * math.sin(q), h), 5, 3, sq=(1, 1, 1.6), tint=(1, .4, .2), ao=0)
    with part('flame', (0, 0, .47), alone=True):
        for i, (r, h, x, y, lean_, t) in enumerate(((.034, .21, 0, 0, .012, (1., .50, .20)), (.021, .135, .021, -.012, .03, (1., .66, .32)), (.018, .105, -.022, .008, -.03, (1., .40, .15)), (.015, .085, .004, .024, .01, (1., .55, .22)))):
            z = np.linspace(0, 1, 9); rr = r * np.sin(np.pi * np.clip(z, .03, 1) ** .55) ** 1.1 + .0004; tube('glow_fire', np.c_[x + lean_ * z ** 1.6 + .006 * np.sin(z * 7 + i), y + .008 * np.sin(z * 5 + i * 2) * z, .455 + h * z], rr, n=7, tint=t, ao=0, caps=False)
    mark('anchor_flame', (0, 0, .5), radius=8, power=.4); grip(); about(hold='R', foot=.17)


def canopy(R, h, n=22):
    k = np.array([.035, .25, .47, .475, .6, .605, .8, .96, .965, 1.0]) if not S.lod else np.array([.03, .55, 1.]); m = n * 2 if not S.lod else 14; a = np.arange(m) / m * TAU; dip = np.where(np.arange(m) % 2, -1., 0.) * (not S.lod); prof = lambda t: h * (1 - t ** 1.4)
    c = lambda t: A(1.1, 1.03, .92) if .472 < t < .602 else A(.05, .045, .045) if t > .962 else np.multiply(VERMILION, 1.2 - .25 * t); P = np.array([[(R * t * math.cos(q), R * t * math.sin(q), prof(t) + d * .011 * t) for q, d in zip(a, dip)] for t in k[::-1]]); tn = np.array([[c(t) * (1.08 if d == 0 else .92) for d in dip] for t in k[::-1]])
    grid(PLAIN, P, wrap=True, sm=24, tint=tn, ao=.4); k2 = [0, 2, 3, 5, 6, 8] if not S.lod else [0, 1, 2]; grid(PLAIN, P[k2] - A(0, 0, .002), wrap=True, flip=True, sm=24, tint=tn[k2] * A(.95, .62, .5), ao=.8)
    if S.lod: return
    for q in a[::2]: x, y = math.cos(q), math.sin(q); tube(WL, [(R * t * x, R * t * y, prof(t) - .007) for t in (.05, .5, 1.008)], .0032, n=4, tint=.8, caps=False); tube(WL, [(R * .05 * x, R * .05 * y, h * .42), (R * .53 * x, R * .53 * y, prof(.53) - .011)], .0026, n=3, tint=.95, caps=False)
    r = lambda t: h * .42 + (prof(.53) - h * .42) * (t - .05) / .48
    for t, col in ((.18, (.75, .1, .07)), (.27, (.9, .75, .3)), (.36, (.15, .3, .5)), (.44, (.75, .1, .07))): hoop(PLAIN, R * t, r(t) - .003, .0016, n=n, k=2, tint=col)
    lathe(WD, [(.021, h * .36), (.026, h * .39), (.026, h * .46), (.015, h * .48)], n=12, tint=1.3); lathe(PLAIN, [(R * .065, prof(.065) + .003), (R * .055, h + .009), (.014, h + .024), (.011, h + .036), (.001, h + .038)], n=14, sm=50, tint=BLACK)


def umbrella_hand_a():
    """vermilion paper umbrella for the hand, two states: nodes `open` and `closed` (same pole)"""
    cane((0, 0, -.20), (0, 0, .60), .0098, n=8, gap=.21, tint=np.multiply(CANE, .9)); wrap(-.075, .075, .0105, PLAIN, (.12, .05, .04), w=.0026); lathe(WD, [(.001, -.215), (.0105, -.213), (.0125, -.205), (.0125, -.19), (.0105, -.184)], n=10, tint=1.)
    with part('open', (0, 0, 0), alone=True), at((0, 0, .57)): canopy(.62, .165)
    with part('closed', (0, 0, 0), alone=True):
        n = 14 if S.lod else 36; a = np.arange(n) / n * TAU; z = [.10, .12, .17, .34, .55, .67, .705]; r = [.026, .034, .0355, .0315, .023, .0145, .011]; t = np.array([BLACK, BLACK, np.multiply(VERMILION, 1.1), (1.1, 1.03, .92), np.multiply(VERMILION, 1.15), VERMILION, VERMILION]); P = np.array([[(q * (1.08 if i % 2 else .74) * math.cos(b), q * (1.08 if i % 2 else .74) * math.sin(b), h) for i, b in enumerate(a)] for q, h in zip(r, z)]); grid(PLAIN, P, wrap=True, sm=30, tint=t[:, None] * np.where(np.arange(n) % 2, 1.1, .5)[None, :, None])
        lathe(PLAIN, [(.022, .665), (.021, .70), (.0135, .722), (.0105, .738), (.001, .74)], n=12, tint=BLACK); hoop('straw', .0345, .3, .0036, n=14, k=4, tint=.9); lathe(WL, [(.001, .104), (.026, .101)][::-1], n=12, tint=.5)
    grip(); about(hold='R', foot=.215)


# ------------------------------------------------------------------------------------------------ work
def axe_a():
    """wood axe. Edge to -y; the left hand holds 0.2 m lower"""
    p = curve([(0, .006, -.30), (0, .004, -.24), (0, 0, -.05), (0, -.004, .18), (0, 0, .37)], 4); m = len(p); r = np.interp(p[:, 2], [-.30, -.27, -.2, .1, .37], [.0205, .019, .0155, .0148, .0165]); sweep(WL, p, [(q[0] * .82, q[1] * 1.22) for q in ring(1, 10)], scale=r, tint=1.15, sm=60); rings((0, .006, -.3005), .018, -1, n=10, tint=1.)
    o = [(.030, .305), (.030, .358), (-.018, .366), (-.052, .372), (-.098, .400), (-.125, .418), (-.132, .345), (-.124, .262), (-.100, .272), (-.055, .300), (-.018, .306)]; th = lambda y: .0175 if y > -.02 else max(.0012, .0175 * (1 - ((-.02 - y) / .115) ** .8)); from mathutils.geometry import tessellate_polygon
    q = np.array(o); xs = []; n = len(q); T = np.array(tessellate_polygon([[(*v, 0) for v in q]])); L = np.array([(-th(y), y, z) for y, z in q]); R_ = L * A(-1, 1, 1); g = np.cross(L[T[:, 1]] - L[T[:, 0]], L[T[:, 2]] - L[T[:, 0]])[:, 0]; T[g > 0] = T[g > 0][:, ::-1]; c = np.array([A(1, 1, 1) * (2.0 if y > -.09 else 4.2) for y, z in q])
    add(IRON, L, T, sm=12, tint=c); add(IRON, R_, T[:, ::-1], sm=12, tint=c); V = np.r_[L, R_]; E = np.array([t for i in range(n) for t in ((i, i + n, (i + 1) % n + n), (i, (i + 1) % n + n, (i + 1) % n))]); mid = V.mean(0); g = np.cross(V[E[:, 1]] - V[E[:, 0]], V[E[:, 2]] - V[E[:, 0]]); ctr = V[E].mean(1); outw = np.stack([ctr[:, 0] * 0, ctr[:, 1] + .04, ctr[:, 2] - .335], 1); bad = (g * outw).sum(1) < 0; E[bad] = E[bad][:, ::-1]; add(IRON, V, E, sm=25, tint=np.r_[c, c] * 1.15)
    box(-.006, .006, -.012, .014, .352, .376, WD, ch=.002, tint=.9); grip(); grip((0, 0, -.112), left=True); about(hold='both', foot=.302)


def hammer_a():
    tube(WL, [(0, 0, -.11), (0, 0, -.04), (0, 0, .2)], [.0135, .0148, .0118], n=9, tint=1.12); rings((0, 0, -.1105), .0128, -1, n=9, tint=1.); beam((0, -.062, .185), (0, .044, .185), .031, .031, IRON, ch=.005, tint=1.9); beam((0, .042, .185), (0, .088, .183), .024, .012, IRON, ch=.003, tint=1.8); beam((0, -.068, .185), (0, -.061, .185), .027, .027, IRON, ch=.004, tint=3.); box(-.004, .004, -.007, .007, .2, .206, WD, ch=0, tint=.8); grip(); about(hold='R', foot=.112)


def kine_a():
    """mallet for mochi: the head strikes towards -y; it sits .62 m above the right hand, where the clip mochi_hit (anims_acts_work.py, KL) brings it down on the dough"""
    tube(WL, [(0, 0, -.24), (0, 0, -.1), (0, 0, .67)], [.0185, .0165, .0175], n=10, tint=1.1); rings((0, 0, -.2405), .0175, -1, n=10); g = rnd('kine')
    with at((0, -.03, .62), rx=90): lathe(WL, [(.056, -.225), (.062, -.215), (.064, -.12), (.058, 0), (.064, .12), (.067, .2), (.061, .232)], n=18, sm=60, tint=np.array([.95, 1.05, 1.05, 1., 1.05, 1.25, 1.45])[:, None] * np.ones(3)); rings((0, 0, .232), .061, 1, n=18, tint=1.35); rings((0, 0, -.225), .056, -1, n=18, tint=1.05); [hoop(IRON, r, z, .004, n=18, k=4, tint=1.8) for r, z in ((.0632, -.17), (.0655, .15))]
    box(-.007, .007, -.01, .01, .678, .697, WD, ch=.002, tint=1.); grip(); grip((0, 0, -.112), left=True); about(hold='both', foot=.242)


def split_log(half, r=.078, L=.36, seed=0):
    """standing on its end; the axe comes down along the y-z plane, the half is the +x side"""
    g = rnd('log', seed, half); n = 9 if half else 18; a = np.linspace(-math.pi / 2, math.pi / 2, n) if half else np.arange(n) / n * TAU; w = 1 + .055 * wob(np.cos(a) * 2, np.sin(a) * 2, 4); rough = (1 + .022 * np.where(np.arange(n) % 2, 1, -1)); z = [0, .005, L * .33, L * .66, L - .005, L]; k = [.955, 1, 1.01, .99, 1, .955]
    P = np.array([[(r * w[i] * rough[i] * q * math.cos(b), r * w[i] * rough[i] * q * math.sin(b), h) for i, b in enumerate(a)] for h, q in zip(z, k)]); grid('bark_a', P, np.stack(np.meshgrid(np.arange(n + (not half)) * .03, np.array(z)), -1), wrap=not half, sm=45, tint=np.array([1.5, 1.1, 1.15, 1.05, 1.1, 1.5])[:, None, None] * np.ones((1, n, 3)))
    for h, d in ((0, -1), (L, 1)):
        t = [1.25, .85, 1.18, .86, 1.12, .8]; q = [.955, .8, .62, .44, .26, .002]; Q = np.array([[(r * w[i] * j * math.cos(b), r * w[i] * j * math.sin(b), h) for i, b in enumerate(a)] for j in q]); grid(WL, Q[::d], wrap=not half, sm=0, tint=np.array(t)[::d, None, None] * np.ones((1, n, 1)) * A(1.1, 1.02, .88))
    if half:      # split face: long torn fibres
        y = np.linspace(-r * w[0] * .97, r * w[-1] * .97, 7); zz = np.linspace(0, L, 6); Q = np.array([[((.006 * (g.random() - .5) + .004 * (j % 2)) * (0 < j < 6), v, h) for j, v in enumerate(y)] for h in zz]); grid(WL, Q, np.stack(np.meshgrid(zz, y, indexing='ij'), -1), flip=True, sm=18, tint=(A(1.35, 1.2, .95)[None, None] * (.86 + .3 * np.array([.4, 1, .2, .9, .1, .8, .4]))[None, :, None]) * np.ones((6, 1, 1)))


def log_a(): split_log(False); grip((0, 0, .18)); about(hold='R', foot=0)
def log_half_a(): split_log(True); about(foot=0)


def wood_armful_a():
    """seven pieces across both forearms; origin under the middle of the load"""
    g = rnd('arm')
    for i, (y, z, s, half, turn_) in enumerate(((-.13, .058, 1., 1, -10), (.0, .06, .95, 0, 0), (.125, .055, .9, 1, 190), (-.075, .165, .92, 0, 0), (.07, .165, 1., 1, 100), (-.01, .25, .85, 1, 60), (.085, .262, .68, 1, 200))):
        with at(((g.random() - .5) * .07, y, z), rz=(g.random() - .5) * 9, ry=(g.random() - .5) * 5):
            with at((-.21 * s, 0, 0), ry=90, sc=s):
                with at((0, 0, 0), rz=turn_): split_log(half, .066, .42, i)
    grip((-.165, .02, .0), (-1, 0, 0), (0, -1, 0)); grip((.165, .02, .0), (1, 0, 0), (0, -1, 0), left=True); about(hold='both', foot=0)


def plank_a():
    """one board of the footbridge, held by its middle"""
    beam((0, 0, -.75), (0, 0, .75), .235, .042, WL, up=(0, -1, 0), ch=.007, tint=1.12); [stud((x, -.021, z), .006, d=(0, -1, 0)) for x in (-.07, .07) for z in (-.68, .68)]; grip((0, .03, 0)); about(hold='both', foot=.75)


# ------------------------------------------------------------------------------------------------ water, jars
def tub(r0, r1, h, o, n=16, tint=1.05, hoops_=(.2, .74)):
    """coopered pail: separate staves, plaited bamboo hoops"""
    with at(o):
        if S.lod: lathe(WL, [(r0, 0), (r1, h), (r1 - .014, h), (r0 - .014, .03), (.001, .03)], n=10, tint=tint); return
        for i in range(n):
            g = rnd('tub', i, r0); a, b = i * TAU / n + .001 / r1, (i + 1) * TAU / n - .001 / r1; dz = .003 * g.random(); u = np.linspace(a, b, 3); pr = np.array([(r0, 0), (r1 - .002, h - dz - .003), (r1 - .004, h - dz), (r1 - .012, h - dz), (r0 - .014, .02)]); P = np.array([[(p * math.cos(x), p * math.sin(x), z) for x in u] for p, z in pr]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; grid(WL, P, np.stack(np.meshgrid(s, u * r1 + g.random() * 2, indexing='ij'), -1), tint=tint * (.82 + .36 * g.random()) * np.array([.8, 1.05, 1.35, 1.2, .7])[:, None, None] * np.ones((1, 3, 3)), sm=35)
        lathe(WL, [(r0 - .008, .022), (.001, .022)], n=n, tint=tint * .6); lathe(WL, [(.001, .004), (r0 - .002, .004)], n=n, tint=.5)
        for q in hoops_: r = r0 + (r1 - r0) * q; [hoop(PLAIN, r + .0035, h * q + d, .0048, n=20, k=4, tint=np.multiply(CANE, c)) for d, c in ((-.0045, .8), (.0045, 1.05))]


def bucket_full_a():
    """pail of water hanging from the fist: the bar of the handle runs front to back through the origin"""
    h = .225; Zb = -.375; tub(.105, .128, h, (0, 0, Zb))
    for s in (-1, 1): box(-.021, .021, s * .117 - .0085, s * .117 + .0085, Zb + .06, .014, WL, ch=.004, tint=1.1); stud((0, s * .1265, Zb + h - .03), .005, d=(0, s, 0))
    tube(WL, [(0, -.142, 0), (0, -.05, 0), (0, .05, 0), (0, .142, 0)], [.0125, .0145, .0145, .0125], n=10, tint=1.25)
    with part('water', (0, 0, Zb + .17)): r = .1185; lathe(PLAIN, [(r, Zb + .167), (.001, Zb + .167)], n=16, tint=(.035, .075, .10), ao=.4); lathe('glass_ice', [(r, Zb + .1735), (r * .93, Zb + .1705), (.001, Zb + .17)], n=16, sm=80, tint=.9, ao=0)
    grip((0, 0, 0), (0, -1, 0), (0, 0, -1)); mark('anchor_pour', (0, -.128, Zb + h)); about(hold='R', foot=.375)


JAR = np.array([(.082, 0), (.09, .012), (.128, .09), (.150, .17), (.152, .235), (.128, .30), (.094, .335), (.090, .352), (.106, .372)]); JTH = .011
def jar_r(z): return np.interp(z, JAR[:, 1], JAR[:, 0])
def jar_tint(z, a):
    """iron-brown glaze, pale ash run from the shoulder, bare clay at the foot"""
    z, a = np.asarray(z, float), np.asarray(a, float); e = .175 + .035 * np.sin(a * 3 + 1) + .03 * np.sin(a * 5) + .02 * np.sin(a * 11); k = smooth(e - .012, e + .018, z)[..., None]; f = smooth(.035, .045, z + .006 * np.sin(a * 4))[..., None]; g = A(.13, .066, .04) * (1 - k) + A(.42, .39, .27) * k; return g * f + A(.40, .235, .15) * (1 - f)
def jar_a():
    """water jar, .37 m: stands on the ground, carried in both arms, thrown, broken"""
    n = 12 if S.lod else 26; a = np.arange(n) / n * TAU; pr = JAR if S.lod else curve(np.c_[JAR, JAR[:, 0] * 0], 2)[:, :2]; P = np.array([[(r * math.cos(q), r * math.sin(q), z) for q in a] for r, z in pr]); grid(PLAIN, P, wrap=True, sm=70, tint=jar_tint(P[..., 2], a[None] * np.ones((len(pr), 1)))); inn = [(.106, .372), (.103, .377), (.097, .373), (.080, .350), (.084, .333), (.12, .26), (.08, .2), (.001, .19)]; lathe(PLAIN, inn, n=n, sm=70, tint=np.array([.95, 1.2, .9, .55, .35, .15, .08, .06])[:, None] * A(.42, .39, .27)); lathe(PLAIN, [(.001, .003), (.082, 0)], n=n, tint=(.3, .18, .12))
    S.lod or [tube(PLAIN, curve([(s * .088, 0, .335), (s * .135, 0, .345), (s * .152, 0, .315), (s * .139, 0, .278)], 3), [.011] * 3 + [.0095] * 4 + [.011] * 3, n=7, tint=(.40, .36, .25), caps=False) for s in (-1, 1)]
    cbox(-.14, .14, -.14, .14, 0, .37); grip((-.150, 0, .17), (0, -1, 0), (1, 0, 0)); grip((.150, 0, .17), (0, -1, 0), (-1, 0, 0), left=True); about(hold='both', foot=0)


def jar_broken_a():
    """the same jar in seven pieces, in place: node origins are their centres"""
    g = rnd('jar'); C0 = .12; f = lambda uv, d: np.stack([(jar_r(uv[:, 1]) - d) * np.cos(uv[:, 0] / C0), (jar_r(uv[:, 1]) - d) * np.sin(uv[:, 0] / C0), uv[:, 1]], 1); per = TAU * C0; sites = [(.02 * per, .10), (.27 * per, .16), (.50 * per, .09), (.78 * per, .13), (.12 * per, .29), (.62 * per, .28)]
    for i in range(6):
        with part(f'bit_{i + 1}', alone=True): shard(cell(sites, i, (0, .03), (per, .368), per), f, JTH, ((PLAIN, lambda uv: jar_tint(uv[:, 1], uv[:, 0] / C0)), (PLAIN, (.30, .2, .14))), e=.042, rim=(PLAIN, (.62, .40, .27)), rough=.007, seed=i, sm=70)
    with part('bit_7', alone=True): m = 18; a = np.arange(m) / m * TAU; h = .034 + .016 * np.where(np.arange(m) % 3, .2, 1) * (.4 + g.random(m)); ra = np.array([jar_r(z) for z in h]); rows = [np.c_[.082 * np.cos(a), .082 * np.sin(a), a * 0], np.c_[ra * np.cos(a), ra * np.sin(a), h], np.c_[(ra - JTH) * np.cos(a), (ra - JTH) * np.sin(a), h], np.c_[.075 * np.cos(a), .075 * np.sin(a), a * 0 + .013], np.zeros((m, 3)) + A(0, 0, .013)]; grid(PLAIN, np.array(rows), wrap=True, sm=30, tint=np.array([(.40, .235, .15), (.42, .25, .16), (.62, .40, .27), (.3, .2, .14), (.3, .2, .14)])[:, None] * np.ones((1, m, 1))); lathe(PLAIN, [(.001, 0), (.082, 0)], n=m, tint=(.3, .18, .12))
    about(foot=0)


# ------------------------------------------------------------------------------------------------ fishing
def rod_a():
    """bamboo rod, 2.7 m, bends towards -y with the shape key `bend`. The code draws the line from anchor_tip; node `line` is a straight metre of it, to scale"""
    L0, L1 = -.36, 2.34; z = [L0]; r = lambda q: .0135 * (1 - (q - L0) / (L1 - L0)) ** .8 + .0014; pr, tn = [], []; q = L0 + .11
    while q < L1 - .03: g_ = .15 + .055 * (q - L0) / 2.7; z.append(q); q += g_
    for i, q in enumerate(z): pr += [(r(q) * k, q + d) for d, k in ((-.004, 1.02), (.0, 1.2), (.004, 1.0))][(0 if i else 1):]; tn += [(1.05, 1., .9), (.5, .42, .35), (1.3, 1.25, 1.1)][(0 if i else 1):]
    pr.append((r(L1), L1)); tn.append((1, 1, 1)); n = 5 if S.lod else 7
    lathe(PLAIN, pr, n=n, sm=70, tint=np.array(tn) * np.multiply(CANE, .95)); lathe(PLAIN, [(.001, L0), (r(L0) * 1.2, L0)], n=n, tint=.4)
    wrap(-.13, .13, .0128, 'straw', .5, n=8); [hoop(PLAIN, r(q) + .001, q, .0022, n=8, k=3, tint=(.35, .04, .03)) for q in (.16, .8, 1.5, 2.0)]; tube(IRON, [(.003 * math.cos(a), -.002 - .0045 - .0045 * math.cos(a), L1 - .004 + .006 * math.sin(a)) for a in np.linspace(0, TAU, 6)], .0008, n=3, tint=2., caps=False)
    B = lambda s: (-.95 * np.clip(s / L1, 0, 1) ** 2.3, -.42 * np.clip(s / L1, 0, 1) ** 2.6)
    def bend(P): y, dz = B(P[:, 2]); s = np.clip(P[:, 2] / L1, 0, 1); t = .95 * 2.3 / L1 * s ** 1.3; a = np.arctan(t); return np.stack([P[:, 0], P[:, 1] * np.cos(a) + y, P[:, 2] + dz + P[:, 1] * np.sin(a)], 1)
    shape('bend', bend); y, dz = B(np.array(L1)); mark('anchor_tip', (0, -.007, L1), bent=[0, round(float(L1 + dz), 3), round(float(-y + .007), 3)])
    with part('line', (0, -.007, L1), alone=True): tube(PLAIN, [(0, -.007, L1), (0, -.007, L1 - 1)], .0008, n=3, tint=(.9, .92, .9), ao=0, caps=False)
    grip(); grip((0, 0, -.112), left=True); about(hold='both', foot=.36)


def float_a():
    """quill float with its hook; origin at the water line"""
    lathe(PLAIN, [(.001, -.045), (.0022, -.043), (.004, -.03), (.0105, -.012), (.0125, .0), (.0105, .012), (.004, .028), (.0026, .034), (.0022, .062), (.001, .064)], n=10, sm=80, tint=np.array([(.9, .85, .7)] * 4 + [(1.05, 1., .9), VERMILION, VERMILION, (.05, .05, .05), (1.1, .5, .1), (1.1, .5, .1)])); tube(PLAIN, [(0, 0, -.045), (0, 0, -.30)], .0007, n=3, tint=.9, caps=False); a = np.linspace(0, math.pi * 1.25, 7); tube(IRON, [(0, 0, -.295), (0, 0, -.318), *[(0, -.0075 + .0075 * math.cos(q), -.318 - .0075 * math.sin(q)) for q in a[1:]]], .0009, n=4, tint=2.5); mark('anchor_line', (0, 0, .064)); mark('anchor_hook', (0, -.007, -.325)); about(foot=0)


def fish(L, H, W, col, tail, fins, eye=.012, n=14, belly=.45, rows=15, blunt=.0):
    """fish along z, head up, back to +y, belly to -y. H, W: half height and half width against t (0 nose .. 1 tail root); col(t, side 0 belly .. 1 back, angle) -> rgb"""
    m = 6 if S.lod else rows; n = 8 if S.lod else n; t = np.linspace(0, 1, m) ** 1.0; t = np.r_[0, .012, t[1:]]; a = np.arange(n) / n * TAU; hh, ww = H(t), W(t); hh[0] = ww[0] = .0008; hh[1] = max(hh[1], hh[2] * (.45 + blunt)); ww[1] = max(ww[1], ww[2] * (.45 + blunt)); P = np.zeros((len(t), n, 3)); tn = np.zeros((len(t), n, 3)); Lb = L * .84; Ztop = L * .5; mid = (.5 - belly) * hh * 1.2
    for i, k in enumerate(t):
        for j, b in enumerate(a): P[i, j] = (ww[i] * math.cos(b), hh[i] * math.sin(b) + mid[i], Ztop - Lb * k); tn[i, j] = col(k, (math.sin(b) + 1) / 2, b)
    grid(PLAIN, P, wrap=True, flip=True, sm=80, tint=tn, ao=.4); Zt = Ztop - Lb; e = lambda k: float(np.interp(k, t, hh)); w_ = lambda k: float(np.interp(k, t, ww)); md = lambda k: float(np.interp(k, t, mid))
    for V, tint in tail(Zt, hh[-1]): V = np.array(V, float); both(PLAIN, V, [(0, i, i + 1) for i in range(1, len(V) - 1)], tint=np.asarray(tint, float) * np.r_[1.1, np.full(len(V) - 1, .8)][:, None], gap=.0005)
    for side, k0, k1, h, rake, tint in fins:      # side +1 back, -1 belly
        z0, z1 = Ztop - Lb * k0, Ztop - Lb * k1; b0, b1 = md(k0) + side * e(k0) * .93, md(k1) + side * e(k1) * .93; both(PLAIN, [(0, b0, z0), (0, (b0 + b1) / 2, (z0 + z1) / 2), (0, b1, z1), (0, b1 + side * h * .45, z1 - rake), (0, b0 + side * h, z0 - rake * .8)], [(0, 1, 4), (1, 3, 4), (1, 2, 3)], tint=np.asarray(tint, float) * A(1.1, 1.1, 1.1, .75, .75)[:, None], gap=.0005)
    if S.lod: return
    for s in (-1, 1):
        k = .115; p = A(s * w_(k) * .86, md(k) + e(k) * .30, Ztop - Lb * k)
        with at(p, ry=90 * s): lathe(PLAIN, [(eye * .52, .0005), (eye * .5, .002), (eye * .28, .0032)], n=9, tint=(1.0, .8, .35)); lathe(PLAIN, [(eye * .3, .0033), (eye * .2, .0042), (.0002, .0045)], n=8, tint=(.02, .02, .02), ao=0)
        q = .235; p = A(s * w_(q) * .97, md(q) - e(q) * .28, Ztop - Lb * q); f = L * .105; both(PLAIN, [p, p + A(s * f * .35, -f * .25, -f * .55), p + A(s * f * .45, -f * .5, -f * 1.05), p + A(s * f * .12, -f * .28, -f * .95)], [(0, 1, 2), (0, 2, 3)], tint=np.asarray(fins[0][5], float) * 1., gap=.0005)
        g0 = .205; u = np.linspace(-.62, .75, 6); pts = [(s * (w_(g0 - .03 * (1 - q * q)) * math.cos(q) + .0006), md(g0) + e(g0 - .03 * (1 - q * q)) * math.sin(q), Ztop - Lb * (g0 + .02 * (1 - (q / .75) ** 2))) for q in u]; tube(PLAIN, pts, .0009, n=3, tint=np.multiply(col(g0, .4, 0), .45), caps=False)
    shape('flex', lambda P: np.stack([P[:, 0] + .9 * L * np.sign(1) * np.clip((L * .28 - P[:, 2]) / L, 0, 2) ** 2, P[:, 1], P[:, 2]], 1)); mark('anchor_mouth', (0, md(0) - .001, Ztop)); mark('anchor_grip', (0, md(.93), Ztop - Lb * .93)); mark('anchor_grip_L', (0, md(.93), Ztop - Lb * .93)); about(hold='L', length=L)


def fork(s, w, cut=.45, tint=(.4, .3, .25), n=4):
    """forked tail: s length, w half height"""
    def f(z, h):
        out = []
        for d in (-1, 1): out.append(([(0, 0, z + .004), (0, d * h * .9, z + .003), (0, d * w * .75, z - s * .72), (0, d * w, z - s), (0, d * w * .4, z - s * (1 - cut * .55)), (0, 0, z - s * (1 - cut))], tint))
        return out
    return f


def spots(L, H, W, belly, where, r, tint, seed=0):
    g = rnd('spots', seed); Lb, Zt = L * .84, L * .5
    for k, b in where:
        s = 1 if g.random() < .5 else -1; b = b; q = r * (.7 + .6 * g.random())
        for s in (-1, 1): kk = np.clip(k + .02 * (g.random() - .5), .05, .95); hh, ww = float(H(np.array([kk]))[0]), float(W(np.array([kk]))[0]); m = (.5 - belly) * hh * 1.2; c = A(s * ww * math.cos(b), hh * math.sin(b) + m, Zt - Lb * kk); n = unit(A(s * math.cos(b) / ww, math.sin(b) / hh, 0)); u = Z; v = np.cross(n, u); V = [c + n * .0011 + (u * math.cos(t) + v * math.sin(t)) * q for t in np.arange(5) / 5 * TAU]; T = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)]); gg = np.cross(V[1] - V[0], V[2] - V[0]); add(PLAIN, V, T if gg @ n > 0 else T[:, ::-1], sm=80, tint=tint, ao=0)


def prof(*p):
    """smooth curve through (t, value)"""
    p = np.array(p, float); c = curve(np.c_[p, p[:, 0] * 0], 6); return lambda t: np.maximum(np.interp(t, c[:, 0], c[:, 1]), .0006)
def lerp3(a, b, k): return A(*a) * (1 - k) + A(*b) * k


def fish_a():
    """iwana: olive char with pale dots, orange belly fins edged white"""
    L = .28; H = prof((0, .006), (.08, .017), (.22, .027), (.42, .031), (.7, .022), (1, .0115)); W = prof((0, .005), (.08, .013), (.22, .018), (.42, .019), (.7, .012), (1, .004)); f = (.55, .24, .08); fish(L, H, W, lambda t, s, b: lerp3((.75, .55, .30), (.17, .17, .10), smooth(.2, .62, s)), fork(.047, .036, .25, (.26, .2, .1)), [(1, .44, .58, .028, .012, (.25, .22, .12)), (1, .80, .85, .010, .008, (.4, .22, .1)), (-1, .52, .6, .02, .012, f), (-1, .74, .84, .021, .012, f)]); S.lod or spots(L, H, W, .45, [(k, b) for i, k in enumerate(np.linspace(.27, .92, 12)) for b in ((.15, .75) if i % 2 else (.45, 1.05))], .0023, (.75, .72, .52))


def fish_b():
    """carp, white patched with vermilion"""
    L = .42; H = prof((0, .012), (.08, .033), (.22, .053), (.4, .062), (.7, .042), (1, .019)); W = prof((0, .01), (.08, .027), (.22, .038), (.4, .041), (.7, .025), (1, .007)); red = lambda t, s, b: smooth(.50, .56, n3(A(t * 5, math.cos(b) * .7, s * 1.3), 1.5, 2) * .8 + .22 * s); w_ = (1.02, .97, .9)
    fish(L, H, W, lambda t, s, b: lerp3(w_, (.92, .20, .07), red(t, s, b) * (s > .3)), fork(.08, .068, .42, (.95, .85, .75)), [(1, .34, .62, .045, .02, (.95, .82, .7)), (-1, .44, .52, .036, .02, (.95, .85, .75)), (-1, .74, .82, .032, .018, (.95, .85, .75))], eye=.013, rows=20, n=16); S.lod or [tube(PLAIN, [(s * .008, -.004, L * .5 - .006), (s * .018, -.012, L * .5 - .004), (s * .022, -.022, L * .5 - .014)], [.0016, .0012, .0004], n=4, tint=(.9, .7, .5)) for s in (-1, 1)]


def fish_c():
    """wakasagi: finger-long, silver, translucent back"""
    L = .13; H = prof((0, .003), (.1, .007), (.35, .0108), (.7, .008), (1, .0038)); W = prof((0, .0025), (.1, .0052), (.35, .0062), (.7, .0042), (1, .0014)); fish(L, H, W, lambda t, s, b: lerp3((1.15, 1.15, 1.1), (.40, .46, .38), smooth(.52, .8, s)) * (1.35 if .45 < s < .6 else 1), fork(.024, .015, .55, (.8, .82, .74)), [(1, .42, .54, .012, .006, (.75, .78, .7)), (-1, .5, .56, .009, .005, (.8, .8, .74)), (-1, .68, .84, .009, .005, (.8, .8, .74))], eye=.0085, rows=10, n=10)


def fish_d():
    """namazu: broad flat head, four long barbels, no scales"""
    L = .5; H = prof((0, .018), (.06, .032), (.2, .046), (.36, .05), (.7, .034), (1, .011)); W = prof((0, .028), (.06, .046), (.2, .054), (.36, .042), (.7, .018), (1, .004)); k = (.16, .14, .1); fish(L, H, W, lambda t, s, b: lerp3((.72, .66, .5), (.13, .12, .085) if n3(A(t * 9, s * 3, b), 1.2) > .5 else (.2, .18, .12), smooth(.18, .42, s)), fork(.05, .03, -.15, k), [(1, .27, .32, .04, .012, k), (-1, .46, .95, .03, .01, (.2, .17, .12)), (-1, .38, .43, .028, .015, k)], eye=.008, belly=.42, rows=16, blunt=.3)
    if not S.lod: [tube(PLAIN, curve([(s * .024, y, L * .5 - .008), (s * .06, y - .01, L * .5 + .01), (s * .10, y - .035, L * .5 - .03), (s * .11, y - .05, L * .5 - .09)][:c], 4), np.linspace(.0026, .0007, 4 * (c - 1) + 1), n=4, tint=(.17, .15, .1)) for s in (-1, 1) for y, c in ((.008, 4), (-.02, 3))]


def fish_e():
    """unagi: eel, dark back, cream belly, one long fin all round the tail"""
    L = .62; H = prof((0, .009), (.05, .0165), (.15, .021), (.45, .0215), (.8, .016), (1, .008)); W = prof((0, .008), (.05, .0135), (.15, .017), (.45, .0175), (.8, .0095), (1, .003)); d = (.09, .1, .075); fish(L, H, W, lambda t, s, b: lerp3((.85, .8, .6), (.085, .095, .07), smooth(.25, .42, s)), lambda z, h: [([(0, 0, z + .006), (0, h, z + .004), (0, .010, z - .04), (0, .004, z - .085), (0, -.004, z - .085), (0, -.010, z - .04), (0, -h, z + .004)], d)], [(1, .34, .66, .013, .02, d), (1, .66, .995, .013, .004, d), (-1, .48, .74, .012, .02, d), (-1, .74, .995, .012, .004, d)], eye=.006, rows=22, n=11)


def fish_grilled_a():
    """trout grilled on a bamboo skewer, salt on the fins"""
    tube(PLAIN, [(0, 0, -.09), (0, .004, .02), (0, -.006, .12), (0, .004, .27)], .0028, n=5, tint=CANE)
    with at((0, 0, .145)):
        H = prof((0, .005), (.1, .016), (.25, .023), (.45, .026), (.7, .019), (1, .010)); W = prof((0, .004), (.1, .011), (.25, .0145), (.45, .0155), (.7, .010), (1, .004)); keep = len(P_.anchors), len(P_.shapes), dict(P_.extras); char = lambda t, s, b: lerp3((.62, .36, .15), (.12, .06, .035), smooth(.48, .66, n3(A(t * 9, s * 4, 1), 1.) * .55 + .35 * (abs(math.sin(t * 17)) ** 3) + .12 * s)); fish(.22, H, W, char, fork(.036, .028, .25, (.75, .6, .42)), [(1, .42, .58, .02, .008, (.7, .56, .4)), (-1, .5, .6, .015, .008, (.7, .55, .4)), (-1, .74, .84, .014, .008, (.4, .24, .13))], eye=.009, rows=16); del P_.anchors[keep[0]:]; del P_.shapes[keep[1]:]; P_.extras = keep[2]
    grip((0, 0, -.05)); mark('anchor_mouth', (0, -.02, .16)); about(hold='R')


def boot_old_a():
    """what else comes out of a lake: a straw boot, soaked and gaping"""
    f = lambda p: smin(.06, caps(p, (0, .05, .05), (.008, -.115, .038), .054, .05), caps(p, (0, .055, .06), (.018, .075, .235), .055, .062)); g = lambda p: smax(.014, smax(.01, f(p), p[..., 2] - .235 - .05 * p[..., 0] / .06 - .012 * np.sin(p[..., 1] * 90)), -p[..., 2] - .004)
    surf('straw', g, (-.08, -.19, -.01), (.10, .16, .27), .030, col=lambda P, N: ((.40 + .36 * (np.sin(P[:, 2] * 260 + P[:, 1] * 60 * (P[:, 2] < .1)) > -.2) * (.7 + .5 * n3(P, 30)))[:, None] * A(.86, .92, .74)) * (1 - .55 * smooth(.55, .7, n3(P, 14, 3)))[:, None] + smooth(.62, .72, n3(P, 18, 5))[:, None] * A(.03, .1, .03), lodk=2.)
    if not S.lod: lathe('straw', [(.046, .222), (.001, .20)], (.018, .075, 0), n=12, tint=.07); [hoop('straw', r, z, .0055, n=14, k=4, o=(x, .06 + x * .5, 0), tint=.42) for r, z, x in ((.0625, .195, .014), (.0605, .13, .008))]; fringe((.018, .075, 0), .058, .235, -.045, 26, out=.012, w=.004, tint=.55); tube(PLAIN, curve([(-.05, .01, .1), (-.075, -.03, .02), (-.05, -.09, -.05), (-.06, -.10, -.12)], 4), .0035, n=4, tint=(.06, .14, .04)); [both(PLAIN, [(x, y, z), (x + .012, y - .01, z - .03), (x + .004, y - .014, z - .075), (x - .008, y - .006, z - .035)], [(0, 1, 2), (0, 2, 3)], tint=(.07, .17, .05)) for x, y, z in ((-.056, -.05, .07), (.058, -.06, .06), (.02, -.165, .03))]
    grip((.018, .115, .22)); about(hold='R', foot=0)


def bottle_a():
    """stoneware sake bottle, waxed stopper, a paper tied to its neck"""
    pr = curve(np.c_[[(.036, 0), (.042, .012), (.046, .06), (.040, .11), (.018, .148), (.0135, .17), (.0145, .19), (.0195, .202)], np.zeros(8)], 2)[:, :2]; n = 18; t = np.array([lerp3((.33, .42, .40), (.13, .2, .24), smooth(.12, .02, z)) if z > .014 else A(.45, .3, .2) for r, z in pr]); lathe(PLAIN, pr, n=n, sm=75, tint=t); lathe(PLAIN, [(.001, .0), (.036, 0)], n=n, tint=(.4, .27, .18)); lathe(PLAIN, [(.0195, .2015), (.0175, .206), (.0165, .218), (.012, .225), (.001, .226)], n=14, sm=60, tint=(.55, .06, .035)); hoop('straw', .0155, .182, .0024, n=12, k=4, tint=.8); S.lod or brush('yuki', lambda u, v: (u * .018, -math.sqrt(max(float(np.interp(.075 + v * .024, pr[:, 1], pr[:, 0])) ** 2 - (u * .018) ** 2, 1e-6)) - .0012, .075 + v * .024), .2, tint=(.75, .8, .76))
    with at((.0, -.0165, .178), rx=-8): sheet(PLAIN, [[(x, -.004 - .002 * math.sin(z * 90), z) for x in (-.009, .009)] for z in (-.062, -.04, -.02, 0)], tint=PAPER)
    grip((0, 0, .165)); about(hold='R', foot=0)


# ------------------------------------------------------------------------------------------------ bow
class Yumi:
    """the great asymmetric bow: centre line at rest and drawn, thicknesses. y > 0 is towards the archer"""
    pts = curve([(0, .150, -.78), (0, .118, -.735), (0, .030, -.56), (0, -.018, -.28), (0, 0, 0), (0, .004, .30), (0, -.030, .72), (0, -.022, 1.05), (0, .055, 1.28), (0, .128, 1.40), (0, .150, 1.45)], 5); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; NOCK = .035; DRAW = .835
    @classmethod
    def drawn(c):
        i0 = int(np.abs(c.pts[:, 2]).argmin()); s = c.s - c.s[i0]; d = np.gradient(c.pts, axis=0); th = np.arctan2(d[:, 1], d[:, 2]); up, lo = s.max(), -s.min(); rest = (np.linalg.norm(c.pts[-1] - A(0, .15, c.NOCK)) + np.linalg.norm(c.pts[0] - A(0, .15, c.NOCK))); a, b = 0., 2.5
        def make(k):
            e = np.where(s > 0, k * (np.clip(s / up, 0, 1)) ** 1.5, -k * 1.12 * (np.clip(-s / lo, 0, 1)) ** 1.4); t = th + e; st = np.diff(c.s); m = (t[1:] + t[:-1]) / 2; q = np.zeros_like(c.pts); inc = np.c_[st * 0, np.sin(m) * st, np.cos(m) * st]; q[1:] = np.cumsum(inc, 0); q += c.pts[i0] - q[i0]; return q, e
        for _ in range(30): m = (a + b) / 2; q, _e = make(m); l = np.linalg.norm(q[-1] - A(0, c.DRAW, c.NOCK)) + np.linalg.norm(q[0] - A(0, c.DRAW, c.NOCK)); a, b = (m, b) if l > rest else (a, m)
        return make((a + b) / 2)


def yumi(step=1, string=True, morph=True, n=8):
    Y = Yumi; p = Y.pts[::step]; z = p[:, 2]; w = np.interp(z, [-.78, -.7, -.3, 0, .6, 1.35, 1.45], [.006, .0105, .0145, .0155, .0145, .010, .0055]); h = np.interp(z, [-.78, -.3, 0, .6, 1.45], [.0055, .0095, .0115, .0095, .005]); sec = [(math.cos(a), math.sin(a)) for a in np.arange(n) / n * TAU + math.pi / n]; d, R, U = frames(p); Q = np.array([[p[i] + A(1, 0, 0) * w[i] * a * 1.08 + np.cross(d[i], A(1, 0, 0)) * h[i] * b * 1.08 for a, b in sec] for i in range(len(p))])
    c = np.array([[A(.05, .035, .035) if abs(b) < .5 else A(.30, .055, .035) for a, b in sec]] * len(p)); grid(PLAIN, Q, wrap=True, flip=True, sm=50, tint=c)
    f = lambda q: (float(np.interp(q, z, p[:, 1])), float(np.interp(q, z, w)), float(np.interp(q, z, h)))
    if step == 1:
        for q, l in ((-.68, .016), (-.60, .01), (-.46, .016), (-.33, .01), (-.2, .016), (.17, .05), (.34, .012), (.50, .016), (.66, .01), (.82, .016), (.98, .01), (1.12, .016), (1.24, .01), (1.33, .02)):      # rattan bindings
            a_, b_ = f(q - l / 2), f(q + l / 2); e = 1.22; grid(PLAIN, np.array([[(x * v[1] * e, v[0] + y * v[2] * e, q + s * l / 2) for x, y in sec] for s, v in ((-1, a_), (1, b_))]), wrap=True, sm=50, tint=(.86, .68, .40))
        zz = np.linspace(-.062, .075, 12); grid(PLAIN, np.array([[(x * f(q)[1] * (1.38 if i % 2 else 1.27), f(q)[0] + y * f(q)[2] * (1.45 if i % 2 else 1.32), q) for x, y in sec] for i, q in enumerate(zz)]), wrap=True, sm=50, tint=np.where(np.arange(12) % 2, 1.1, .6)[:, None, None] * np.ones((1, n, 1)) * A(.40, .22, .12))
    if not string: return
    q, e = Y.drawn()
    def draw(P):
        k = np.interp(P[:, 2], Y.pts[:, 2], np.arange(len(Y.pts))); at_ = lambda M: np.stack([np.interp(k, np.arange(len(M)), M[:, i]) for i in range(M.shape[1])], 1); c0, c1, t = at_(Y.pts), at_(q), np.interp(k, np.arange(len(e)), e); v = P - c0; return c1 + np.stack([v[:, 0], v[:, 1] * np.cos(t) + v[:, 2] * np.sin(t), -v[:, 1] * np.sin(t) + v[:, 2] * np.cos(t)], 1)
    if morph: shape('draw', draw)
    a, b = Y.pts[0] + A(0, .004, .012), Y.pts[-1] + A(0, .004, -.012); a1, b1 = draw(np.array([a, b])); N = A(0, .154, Y.NOCK); N1 = A(0, Y.DRAW, Y.NOCK)
    with part('string', (0, 0, 0), alone=True):
        m = N; r = .0014; V = [np.array([c_ + A(math.cos(t), math.sin(t), 0) * r * k for t in np.arange(4) / 4 * TAU]) for c_, k in ((a, 1), (N - A(0, 0, .07), 1), (N - A(0, 0, .069), 1.7), (N, 1.7), (N + A(0, 0, .045), 1.7), (N + A(0, 0, .046), 1), (b, 1))]; grid(PLAIN, np.array(V), wrap=True, sm=80, tint=np.array([.95, .95, .55, .55, .55, .95, .95])[:, None, None] * np.ones((1, 4, 1)) * A(1., .93, .75), ao=0)
        def pull(P): zq = P[:, 2]; k = np.where(zq < N[2], (zq - a[2]) / (N[2] - a[2]), (zq - b[2]) / (N[2] - b[2]))[:, None]; e0 = np.where(zq[:, None] < N[2], a, b); e1 = np.where(zq[:, None] < N[2], a1, b1); c0 = e0 + (N - e0) * k; return e1 + (N1 - e1) * k + (P - c0)
        if morph: shape('draw', pull)
    mark('anchor_nock', N, (0, -1, 0), (0, 0, 1), drawn=[0, Y.NOCK, -Y.DRAW])


def bow_a():
    """2.2 m bow held in the left hand: back to -y (the target), string to +y. Shape key `draw` on the wood and on the node `string`; anchor_nock.drawn = the string hand at full draw"""
    yumi(); grip((0, 0, 0), (0, 0, 1), (-.252, -.968, 0), left=True); mark('anchor_rest', (.014, -.012, Yumi.NOCK), (0, -1, 0), (0, 0, 1)); about(hold='L', foot=.78)


def arrow_a(o=(0, 0, 0)):
    """origin at the nock, point at +z"""
    with at(o):
        tube(PLAIN, [(0, 0, .004), (0, 0, .87)], .0038, n=3 if S.lod else 6, tint=np.multiply(CANE, .85)); lathe(PLAIN, [(.001, 0), (.0046, 0), (.0046, .014), (.0038, .016)], n=6, tint=(.05, .04, .04)); lathe(IRON, [(.0042, .862), (.0052, .874), (.0046, .895), (.0006, .926)], n=6, sm=30, tint=2.4)
        S.lod or [hoop(PLAIN, .0042, z, .0012, n=6, k=3, tint=(.5, .05, .03)) for z in (.03, .175)]
        for a in (90, 210, 330):
            with at((0, 0, 0), rz=a): V = [(.003, 0, .032), (.019, 0, .024), (.0205, .0, .05), (.017, 0, .13), (.003, 0, .172)]; both(PLAIN, V, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=np.array([(.95, .9, .82), (.95, .9, .82), (.95, .9, .82), (.16, .12, .1), (.16, .12, .1)]), gap=.0004)
        mark('anchor_tip', (0, 0, .926)); grip((0, 0, 0), (.997, 0, .072), (-.072, .054, .996)); about(hold='R', length=.926)      # nock on the string in the fist; the small angles lay it on anchor_rest of the bow at full draw


# ------------------------------------------------------------------------------------------------ quiet things
def flute_a():
    """shakuhachi, 54 cm: root end down, mouthpiece up, holes to -y"""
    z = [-.27, -.262, -.245, -.225, -.205, -.18, -.15, -.10, -.02, .065, .15, .225, .262, .27]; r = [.0235, .0255, .0235, .0245, .0215, .022, .0188, .0178, .0172, .0168, .0166, .0166, .0170, .0168]; g = rnd('fl'); pr, tn = [], []; R = lambda q: float(np.interp(q, z, r))
    nodes = [-.248, -.228, -.206, -.182, -.10, .03, .155]
    for q in sorted([*z, *[n + d for n in nodes for d in (-.004, 0, .004)]]): k = min(abs(q - n) for n in nodes); pr.append((R(q) * (1.10 if k < 1e-6 else 1), q)); tn.append((.42 if k < 1e-6 else 1.) * np.array(lerp3((.36, .19, .08), (.62, .42, .19), smooth(-.27, -.05, q))))
    n = 8 if S.lod else 14; lathe(PLAIN, pr, n=n, sm=65, tint=np.array(tn)); lathe(PLAIN, [(.0168, .27), (.0125, .2705), (.0118, .25), (.001, .25)], n=n, sm=40, tint=np.array([(.95, .85, .6), (.95, .85, .6), (.1, .05, .03), (.03, .02, .02)])); lathe(PLAIN, [(.001, -.25), (.012, -.25), (.0128, -.27), (.0235, -.27)], n=n, sm=40, tint=np.array([(.02, .01, .01), (.05, .03, .02), (.6, .4, .2), (.6, .4, .2)]))
    if not S.lod:
        for s, q in ((-1, -.13), (-1, -.068), (-1, -.01), (-1, .055), (1, .1)):
            y = s * (R(q) + .0006); V = [(.0052 * math.cos(t), y, q + .0052 * math.sin(t)) for t in np.arange(9) / 9 * TAU]; T = np.array([(0, i, i + 1) for i in range(1, 8)]); add(PLAIN, V, T if s < 0 else T[:, ::-1], sm=0, tint=(.025, .015, .012), ao=0); hoop_ = [(.0060 * math.cos(t), y - s * .0008, q + .0060 * math.sin(t)) for t in np.linspace(0, TAU, 10)]; tube(PLAIN, hoop_, .0008, n=3, tint=(.85, .62, .3), caps=False)
        add(PLAIN, [(-.0085, -.0165, .271), (.0085, -.0165, .271), (.006, -.0185, .258), (-.006, -.0185, .258)], [(0, 3, 2), (0, 2, 1)], sm=0, tint=(1.1, 1., .8)); [wrap(q - .006, q + .006, R(q), RED, .8, n=12, w=.0016) for q in (-.036, .118)]
    grip((0, 0, -.075)); grip((0, 0, .105), left=True); mark('anchor_mouth', (0, -.012, .27)); about(hold='both')


def brush_a():
    """writing brush, hair at -z"""
    tube(PLAIN, [(0, 0, -.055), (0, 0, .04), (0, 0, .145)], [.0052, .005, .0046], n=8, tint=np.multiply(CANE, 1.05)); lathe(PLAIN, [(.0054, -.056), (.0060, -.052), (.0060, -.042), (.0052, -.038)], n=8, tint=(.05, .04, .04)); lathe(PLAIN, [(.0008, -.104), (.003, -.092), (.0056, -.075), (.0054, -.056)], n=9, sm=80, tint=np.array([(.02, .02, .025), (.02, .02, .025), (.1, .09, .08), (.85, .78, .66)])); lathe(PLAIN, [(.0046, .145), (.0056, .148), (.0045, .155), (.001, .156)], n=8, tint=(.5, .05, .03)); a = np.linspace(-math.pi / 2, math.pi * 1.5, 7); tube(PLAIN, [(.0055 * math.cos(q), 0, .163 + .008 * math.sin(q)) for q in a], .0009, n=3, tint=(.6, .06, .04), caps=False)
    mark('anchor_tip', (0, 0, -.104)); grip(); about(hold='R')


def ink_a():
    """ink stone with its stick, on a felt"""
    fold(.2, .16, .005, PLAIN, (.09, .13, .2), n=1); loft('rock_a', [(.05, .004), (.052, .008), (.052, .022), (.049, .026), (.044, .026), (.042, .018), (.001, .0175)], n=4, ch=.012, bev=0, sq=(.86, 1.3), tint=.42, o=(-.03, 0, 0)); loft(PLAIN, [(.026, .0185), (.001, .0195)], n=10, ch=0, bev=0, sq=(1.1, .8), o=(-.03, .035, 0), tint=(.012, .012, .016), ao=0); box(.045, .062, -.03, .05, .005, .019, PLAIN, ch=.002, tint=(.05, .045, .05)); about(foot=0)


def ema_one_a():
    """votive tablet: painted front (red sun, mountain, pine), wish written behind. Origin where its cord hangs"""
    W, H, y = .082, .115, .0055; Zt = -.075; pl = [(-W, Zt - .032), (-W, Zt - H), (W, Zt - H), (W, Zt - .032), (0, Zt)]; extrude(WL, pl, -y, y, tint=1.55); rf = [(-W - .008, Zt - .034), (0, Zt + .003), (W + .008, Zt - .034), (W + .008, Zt - .022), (0, Zt + .017), (-W - .008, Zt - .022)]
    for a, b in ((0, 1), (1, 2)): beam((rf[a][0], 0, rf[a][1] + .006), (rf[b][0], 0, rf[b][1] + .006), .018, .009, WD, up=(0, 0, 1), ch=.002, tint=1.1)
    f = lambda q: (q[0], -y - .0008, q[1]); V = [f((.022 * math.cos(t) + .02, Zt - .048 + .022 * math.sin(t))) for t in np.arange(14) / 14 * TAU]; add(PLAIN, V, [(0, i, i + 1) for i in range(1, 13)], sm=0, tint=(.85, .08, .04), ao=0); m = [(-.076, -.108), (-.045, -.082), (-.012, -.062), (-.004, -.064), (.012, -.066), (.048, -.092), (.076, -.108)]; V = [f((a, Zt + b)) for a, b in m]; add(PLAIN, np.array(V) - A(0, .0004, 0), [(0, i + 1, i) for i in range(1, 6)], sm=0, tint=(.10, .15, .26), ao=0); V = [(a, -y - .0016, Zt + b) for a, b in ((-.030, -.0733), (-.012, -.062), (-.004, -.064), (.012, -.066), (.022, -.074), (.010, -.073), (.002, -.081), (-.008, -.073), (-.018, -.079))]; add(PLAIN, V, [(1, 0, 8), (1, 8, 7), (1, 7, 2), (2, 7, 6), (2, 6, 5), (2, 5, 3), (3, 5, 4)], sm=0, tint=(1.1, 1.08, 1.05), ao=0)
    with at((0, 0, 0), rz=180): brush('kichi', lambda u, v: (u * .016, -y - .0008, Zt - .036 + v * .016), .2) if not S.lod else None
    with part('wish', (0, y, Zt - .08)), at((0, 0, 0), rz=180): script(lambda u, v: (u * .058, -y - .0008, Zt - .082 + v * .027), 6, 5, seed=2)
    tube(RED, [(-.012, 0, Zt - .012), (-.010, -.004, Zt + .02), (0, 0, 0), (.010, .004, Zt + .02), (.012, 0, Zt - .012)], .0018, n=5, tint=1.3); ball(RED, .0042, (0, 0, -.052), 7, 4, tint=1.2); grip((0, 0, Zt - H + .012), (0, 0, 1)); grip((.035, .015, -.185), (.867, -.193, .459), (-.477, -.585, .655), left=True); about(hold='R')      # left: lies in the palm, blank side to the writer


def omikuji_box_a():
    """hexagonal shaker; the numbered `stick` slides out of the hole when it is tipped"""
    H = .27; R = .044; loft(WL, [(R * .96, 0), (R, .006), (R, H - .006), (R * .96, H)], n=6, ch=.003, bev=0, tint=1.0); loft(WL, [(R * .96, H), (.011, H)], n=6, ch=0, bev=0, tint=1.25); loft(WL, [(.001, 0), (R * .96, 0)], n=6, ch=0, bev=0, tint=.7); lathe(PLAIN, [(.0105, H + .0006), (.001, H + .0004)], n=10, tint=(.02, .015, .012), ao=0)
    for z in (.018, H - .018): loft(RED, [(R + .0006, z - .009), (R + .0022, z - .007), (R + .0022, z + .007), (R + .0006, z + .009)], n=6, ch=.003, bev=0, tint=.95)
    if not S.lod:
        for k, (name, z) in enumerate((('kichi', .185), ('hi', .095))): brush(name, lambda u, v: (u * .019, -R - .001, z + v * .027), .2)
    with part('stick', (0, 0, H - .06), alone=True, out=.13): beam((0, 0, H - .19), (0, 0, H - .004), .008, .0035, WL, up=(0, -1, 0), ch=.0008, tint=1.5); beam((0, 0, H - .024), (0, 0, H - .003), .0084, .0039, RED, up=(0, -1, 0), ch=0, tint=1.1)
    grip((-.055, 0, .125), (0, 0, 1), (.31, -.95, 0)); grip((.055, 0, .075), (0, 0, 1), (-.31, -.95, 0), left=True); about(hold='both', foot=0)


def omikuji_paper_a():
    """printed oracle: `open`, and `tied` as it is left on the rack"""
    with part('open', (0, 0, 0), alone=True):
        v = np.linspace(0, 1, 4 if S.lod else 9); f = lambda x, q: (x * .034, .006 * math.sin(q * 7) + .004 * x * x - .018 * q * q, -.02 + .19 * q); sheet(PLAIN, [[f(x, q) for x in (-1, 0, 1)] for q in v], tint=PAPER, tint2=np.multiply(PAPER, .9), gap=.0003); on = lambda u, w: A(*f(u * .84, w)) - A(0, .0008, 0)
        if not S.lod: brush('kichi', lambda a, b: on(a * .34, .84 + b * .075), .2); script(lambda a, b: on(a, .37 + b * .3), 6, 9, seed=5); [tube(PLAIN, [on(-1.08, q), on(0, q), on(1.08, q)], .0006, n=3, tint=(.65, .07, .04), ao=0) for q in (.71, .955, .05)]; [tube(PLAIN, [on(s * 1.08, q) for q in np.linspace(.05, .955, 9)], .0006, n=3, tint=(.65, .07, .04), ao=0) for s in (-1, 1)]
    with part('tied', (0, 0, 0), alone=True):
        for s in (-1, 1): sheet(PLAIN, [[(s * (.003 + .012 * q) + x * .009, -.007 - .005 * math.sin(q * 3) + x * .002, -.004 - .062 * q) for x in (-1, 1)] for q in np.linspace(0, 1, 4)], tint=np.multiply(PAPER, .97), gap=.0004)
        ball(PLAIN, .0095, (0, -.006, 0), 8, 5, sq=(1.25, .8, .8), tint=PAPER); hoop(PLAIN, .0085, 0, .0042, n=10, k=5, o=(0, .001, .002), tint=np.multiply(PAPER, .92), sq=(1, 1))
    grip((0, .002, -.01), (0, 0, 1), (-.345, .938, 0)); about(hold='R')


def incense_a():
    """three incense sticks, lit tips"""
    for i, (x, y) in enumerate(((0, 0), (.0042, .002), (-.0035, .0032))): h = .19 - .012 * i; tube(PLAIN, [(x, y, -.03), (x * 1.6, y * 1.4, h)], .0014, n=4, tint=(.24, .30, .13)); tube(PLAIN, [(x * 1.6, y * 1.4, h), (x * 1.6, y * 1.4, h + .009)], .0014, n=4, tint=(.55, .52, .5)); tube('glow_fire', [(x * 1.6, y * 1.4, h + .009), (x * 1.6, y * 1.4, h + .0135)], [.0017, .0012], n=5, tint=(1, .35, .15), ao=0)
    tube(PLAIN, [(0, .001, .0), (0, .001, .012)], .0058, n=7, tint=(.6, .06, .04)); mark('anchor_smoke', (0, 0, .205)); grip(); about(hold='R')


def reading(x, y, z):
    """held open in front of the face by its lower corners, the written side (-y) towards the reader: his right hand is at +x. Angles of the hands in the clip read_paper"""
    grip((x, y, z), (-.079, 0, .997), (-.345, .938, 0)); grip((-x, y, z), (.079, 0, .997), (.345, .938, 0), left=True)


def letter_a():
    """a letter: `folded` in its long wrapper, `open` with its creases"""
    with part('folded', (0, 0, 0), alone=True): W, H = .034, .20; box(-W, W, -.0035, .0035, -.03, -.03 + H, PLAIN, ch=.0015, tint=PAPER); add(PLAIN, [(-W, -.0042, -.03 + H), (W, -.0042, -.03 + H), (W, -.0046, -.03 + H - .035), (-W, -.0046, -.03 + H - .052)], [(0, 3, 2), (0, 2, 1)], sm=0, tint=np.multiply(PAPER, .9)); add(PLAIN, [(-W, -.0042, -.03), (W, -.0042, -.03), (W, -.0046, .006), (-W, -.0046, -.006)], [(0, 1, 2), (0, 2, 3)], sm=0, tint=np.multiply(PAPER, .9)); S.lod or [brush(c, lambda u, v: (u * .013, -.0042, z + v * .017), .22) for c, z in (('yuki', .10), ('tsuki', .058))]
    with part('open', (0, 0, 0), alone=True):
        u = np.linspace(-1, 1, 5 if S.lod else 13); f = lambda x, z: (x * .155, .010 * abs(math.sin(x * 3 * math.pi / 2)) + .02 * x * x - .012 * z, -.02 + .185 * z); sheet(PLAIN, [[f(x, z) for x in u] for z in (0, .33, .66, 1)], tint=np.array([[np.multiply(PAPER, .88 if abs(math.sin(x * 3 * math.pi / 2)) < .1 else 1.02) for x in u]] * 4), tint2=np.multiply(PAPER, .88), gap=.0003, sm=30); S.lod or script(lambda a, b: A(*f(a * .92, .5 + b * .4)) - A(0, .0009, 0), 13, 9, seed=8); S.lod or add(PLAIN, [A(*f(x, z)) - A(0, .0012, 0) for x, z in ((-.96, .06), (-.89, .06), (-.89, .17), (-.96, .17))], [(0, 1, 2), (0, 2, 3)], sm=0, tint=(.75, .07, .04), ao=0)
    reading(.115, .015, .015); about(hold='both')


def book_a():
    """thread-bound book, indigo cover: `closed` and `open`"""
    def leaves(x0, x1, z0, z1, t): box(x0, x1, -t, t, z0, z1, PLAIN, ch=0, tint=PAPER)
    W, H = .125, .18
    with part('closed', (0, 0, 0), alone=True):
        leaves(-W / 2, W / 2 - .001, -.018, H - .022, .009); [box(-W / 2 - .001, W / 2 + .001, s * .0105 - .0015, s * .0105 + .0015, -.02, H - .02, BLUE, ch=.0008, tint=1.9) for s in (-1, 1)]; box(-W / 2 + .008, -W / 2 + .034, -.0132, -.012, .05, H - .03, PLAIN, ch=0, tint=PAPER); S.lod or brush('yuki', lambda u, v: (-W / 2 + .021 + u * .0085, -.0136, H - .058 + v * .012), .22)
        for z in np.linspace(-.005, H - .035, 5): tube(PLAIN, [(W / 2 - .012, -.0125, z), (W / 2 + .0015, -.0125, z), (W / 2 + .0015, .0125, z), (W / 2 - .012, .0125, z)], .0006, n=3, tint=PAPER, caps=False)
        tube(PLAIN, [(W / 2 - .012, -.0125, -.02), (W / 2 - .012, -.0125, H - .02)], .0006, n=3, tint=PAPER, caps=False)
    with part('open', (0, 0, 0), alone=True):
        u = np.linspace(0, 1, 3 if S.lod else 7); y = lambda q: .030 * (1 - q) ** 2 - .012 * math.sin(q * math.pi) - .010 * q
        for s in (-1, 1):
            P = np.array([[(s * W * q, y(q) - .004 + .010, z) for q in u] for z in (-.02, H - .02)]); P = P if s > 0 else P[:, ::-1]; grid(PLAIN, P - A(0, .012, 0), sm=60, tint=PAPER); grid(BLUE, P + A(0, .004, 0), flip=True, sm=60, tint=1.9); e = -1 if s > 0 else 0; E = np.stack([P[:, e] - A(0, .012, 0), P[:, e] + A(0, .004, 0)]); grid(PLAIN, E.transpose(1, 0, 2), flip=s < 0, sm=0, tint=np.multiply(PAPER, .8)); [grid(PLAIN, np.stack([P[k] + A(0, .004, 0), P[k] - A(0, .012, 0)][::1 if k else -1]), flip=True, sm=0, tint=np.multiply(PAPER, .8)) for k in (0, 1)]
            S.lod or script(lambda a, b: (s * W * (.52 + .4 * a * s), y(.52 + .4 * a * s) - .0068, H * .5 - .02 + b * .07), 6, 8, seed=9 + s)
    reading(.112, .0, .01); about(hold='both')


# ------------------------------------------------------------------------------------------------ meals
def bowl(r, h, out, inn, band=None, foot=.45, n=20):
    p = [(r * foot, 0), (r * foot, .008), (r * .55, .012), (r * .82, h * .42), (r * .96, h * .8), (r, h), (r - .003, h + .001), (r * .92, h * .8), (r * .76, h * .42), (r * .4, .017), (.001, .015)]; t = np.array([out] * 6 + [np.multiply(inn, 1.1)] + [inn] * 4, float)
    if band is not None: t[3] = t[4] = band
    lathe(PLAIN, p, n=n, sm=60, tint=t); lathe(PLAIN, [(.001, .003), (r * foot, 0)], n=n, tint=np.multiply(out, .7)); return lambda z: float(np.interp(z, [.015, h * .42, h * .8, h], [r * .4, r * .76, r * .92, r - .003]))


def bowl_noodles_a():
    """soba in broth: node `fill` = everything that gets eaten"""
    r, h = .077, .072; R = bowl(r, h, (.10, .15, .27), (.86, .85, .78), band=(.78, .8, .76), n=24); g = rnd('nood'); z = h * .76
    with part('fill', (0, 0, z)):
        lathe(PLAIN, [(R(z) - .0005, z), (.001, z)], n=20, tint=(.22, .095, .03), ao=.4)
        for i in range(4 if S.lod else 13):      # bundle of noodles folded over itself
            x = -.043 + i * .0068 + .003 * g.random(); a = np.linspace(-1, 1, 7); w = math.sqrt(max(.055 ** 2 - x * x, 1e-5)); tube(PLAIN, [(x + .006 * math.sin(3 * q + i) + .004 * g.random(), w * q, z - .003 + .009 * (1 - q * q) * (1 + .5 * math.sin(i * 2.1)) + .002 * g.random()) for q in a], .0024, n=4, tint=np.multiply((.62, .46, .30), .9 + .25 * g.random()), caps=False, ao=.7)
        if not S.lod:
            for x, y, s in ((.032, .022, 1), (.014, .040, -1)):
                with at((x, y, z + .008), rx=14 * s, ry=9): lathe(PLAIN, [(.0145, 0), (.0155, .002), (.0145, .0048), (.001, .005)], n=12, tint=(1.1, 1.05, 1.0)); tube(PLAIN, [(.0095 * k * math.cos(t), .0095 * k * math.sin(t), .0054) for t, k in zip(np.linspace(0, 9, 12), np.linspace(1, .2, 12))], .0012, n=3, tint=(1., .35, .42), ao=0)
            with at((-.032, .022, z + .006), rx=-12, ry=-14): ball(PLAIN, .017, (0, 0, 0), 12, 6, sq=(1.2, .95, .55), tint=(1.1, 1.08, 1.02)); ball(PLAIN, .0095, (0, 0, .0052), 10, 5, sq=(1.05, .95, .6), tint=(1.15, .55, .08))
            for i in range(9): q, d = g.random() * TAU, .012 * math.sqrt(g.random()); hoop(PLAIN, .0036, 0, .0011, n=7, k=3, o=(.004 + d * math.cos(q), -.022 + d * math.sin(q), z + .009 + .003 * g.random()), tint=(.32, .55, .14) if i % 3 else (.75, .85, .5))
            sheet(PLAIN, [[(-.052 + .022 * u, .036 - .01 * u + .003 * v, z - .004 + .042 * v) for u in (0, .5, 1)] for v in (0, 1)], tint=(.035, .055, .03))
    mark('anchor_steam', (0, 0, h)); palm((0, 0, -.006), True); about(hold='L', foot=0)


def bowl_rice_a():
    r, h = .058, .056; R = bowl(r, h, (.88, .87, .82), (.9, .89, .84), band=(.16, .24, .45)); z = h * .84
    with part('fill', (0, 0, z)): n = 9 if S.lod else 20; a = np.arange(n) / n * TAU; g = rnd('rice'); k = [1, .86, .66, .42, .2, .01]; P = np.array([[(R(z) * q * math.cos(b), R(z) * q * math.sin(b), z - .004 + .026 * (1 - q ** 2) + .0022 * (g.random() - .5) * (q < 1)) for b in a] for q in k]); grid(PLAIN, P, wrap=True, sm=30, tint=A(1.16, 1.14, 1.08) * (.9 + .14 * g.random((6, n)))[..., None], ao=.6); S.lod or ball(PLAIN, .0095, (.002, -.004, z + .022), 10, 6, sq=(1, 1, .82), tint=(.62, .07, .07), noise=.12)
    mark('anchor_steam', (0, 0, h)); palm((0, 0, -.006), True); about(hold='L', foot=0)


def bowl_soup_a():
    """lacquer bowl of miso soup"""
    r, h = .058, .058; R = bowl(r, h, (.40, .025, .018), (.05, .035, .035), foot=.52); z = h * .74
    with part('fill', (0, 0, z)):
        lathe(PLAIN, [(R(z) - .0005, z), (.02, z + .0003), (.001, z)], n=18, tint=(.52, .30, .12), ao=.3)
        if not S.lod:
            for x, y, q in ((.012, .01, 20), (-.018, .014, 50), (-.004, -.018, 75), (.026, -.012, 10)):
                with at((x, y, z), rz=q): box(-.0065, .0065, -.0065, .0065, -.004, .0045, PLAIN, ch=.0012, tint=(1.1, 1.06, .96))
            g = rnd('soup'); [hoop(PLAIN, .0036, 0, .001, n=7, k=3, o=(.034 * math.cos(i * 1.7) * g.random(), .034 * math.sin(i * 1.7) * g.random(), z + .001), tint=(.35, .56, .16)) for i in range(6)]; [both(PLAIN, [(x, y, z + .0014), (x + .014, y + .004, z + .0018), (x + .012, y + .013, z + .0014), (x + .001, y + .009, z + .0014)], [(0, 1, 2), (0, 2, 3)], tint=(.03, .09, .04), gap=.0003) for x, y in ((-.034, -.004), (.008, .024))]
    mark('anchor_steam', (0, 0, h)); palm((0, 0, -.006), True); about(hold='L', foot=0)


def chopsticks_a():
    """pair, tips at +z, a little open"""
    for i, s in enumerate((-1, 1)):
        with at((0, 0, .033)), part(f'stick_{i + 1}', (s * .004, 0, -.07)): tube(PLAIN, [(s * .0052, 0, -.085), (s * .0045, 0, 0), (s * .0025, 0, .135)], [.0038, .0033, .0014], n=6, tint=(.30, .03, .02)); tube(PLAIN, [(s * .0053, 0, -.0856), (s * .005, 0, -.06)], .0040, n=6, tint=(.05, .04, .04)); S.lod or hoop(GOLD, .0042, -.058, .0007, n=8, k=3, o=(s * .005, 0, 0))
    mark('anchor_tip', (0, 0, .168)); grip(); about(hold='R')


def dango_a():
    """three dumplings on a skewer; one node each, so that each bite takes one (bun_3 first)"""
    tube(PLAIN, [(0, 0, -.035), (0, 0, .2)], .0021, n=5, tint=CANE)
    for i, (z, c) in enumerate(((.12, (.42, .55, .22)), (.15, (1.12, 1.08, 1.0)), (.18, (1.0, .52, .54)))):
        with part(f'bun_{i + 1}', (0, 0, z)): ball(PLAIN, .0172, (0, 0, z), 12, 8, sq=(1, 1, .92), tint=c, noise=.03, seed=i); S.lod or loft(PLAIN, [(.0165, z + .002), (.0172, z + .006), (.0118, z + .0135), (.001, z + .0168)], n=12, ch=0, bev=0, sm=80, noise=(.05, .001, i), tint=np.multiply(c, A(.80, .62, .42)))
    mark('anchor_mouth', (0, 0, .19)); grip(); about(hold='R')


def yakiimo_a():
    """roast sweet potato in a paper: `whole` and `bitten`"""
    skin = lambda n: np.array([[A(.34, .085, .10) * (1 + .3 * wob(i * .9, j * .7, 3)) for j in range(12)] for i in range(n)]); pr = [(.004, -.085), (.017, -.07), (.026, -.035), (.0285, .005), (.026, .035), (.0185, .06), (.006, .078), (.0008, .081)]; r = lambda z: float(np.interp(z, [p[1] for p in pr], [p[0] for p in pr])); a = np.arange(12) / 12 * TAU
    ring_ = lambda q, z: [(q * (1 + .05 * math.sin(2 * b + z * 30)) * math.cos(b) + .006 * math.sin(z * 14), q * math.sin(b), z) for b in a]
    with part('whole', (0, 0, 0), alone=True): grid(PLAIN, np.array([ring_(q, z) for q, z in pr]), wrap=True, sm=70, tint=skin(len(pr)))
    with part('bitten', (0, 0, 0), alone=True):
        p2 = [p for p in pr if p[1] < .03]; grid(PLAIN, np.array([ring_(q, z) for q, z in p2] + [ring_(r(.03) * .99, .024)]), wrap=True, sm=70, tint=skin(len(p2) + 1)); g = rnd('bite'); top = [np.array(ring_(r(.03) * k, z)) + (np.c_[np.zeros((12, 2)), .004 * (g.random(12) - .5)] if 0 < k < .95 else 0) for k, z in ((.99, .024), (.86, .021), (.55, .012), (.22, .015), (.01, .013))]; grid(PLAIN, np.array(top), wrap=True, sm=40, tint=np.array([(.9, .5, .16), (1.15, .78, .2), (1.2, .85, .24), (1.15, .78, .2), (1.2, .85, .24)])[:, None] * np.ones((1, 12, 1)))
    n = 14; b = np.linspace(-.3, TAU - .75, n); P = np.array([[((r(z) + .0025 + e) * math.cos(q) + .006 * math.sin(z * 14), (r(z) + .0025 + e) * math.sin(q), z + (.007 * math.sin(q * 3) if e else 0)) for q in b] for z, e in ((-.088, 0), (-.06, 0), (-.03, 0), (.006, .004))]); sheet(PLAIN, P, tint=np.multiply(PAPER, .92), gap=.0004, sm=40); mark('anchor_steam', (0, 0, .07)); mark('anchor_mouth', (0, -.01, .07)); grip((0, 0, -.035)); about(hold='R')


def feed_bowl_a():
    """wooden bowl of grain for hens, koi and deer"""
    r, h = .085, .06; p = [(r * .5, 0), (r * .56, .004), (r * .86, h * .5), (r, h), (r - .008, h + .001), (r * .76, h * .5), (.001, .014)]; lathe(WL, p, n=20, sm=60, tint=np.array([.7, .8, 1., 1.3, 1.35, .9, .7])[:, None] * np.ones(3)); lathe(WL, [(.001, .002), (r * .5, 0)], n=20, tint=.6)
    with part('fill', (0, 0, h * .7)):
        g = rnd('grain'); loft(PLAIN, [(r * .84, h * .70), (r * .6, h * .80), (r * .3, h * .9), (.001, h * .94)], n=16, ch=0, bev=0, sm=60, noise=(.03, .003, 2), tint=(.62, .42, .17), ao=.5)
        for i in range(0 if S.lod else 70): q, d = g.random() * TAU, r * .78 * math.sqrt(g.random()); z = h * (.94 - .22 * (d / (r * .84))); e = unit(g.random(3) - .5) * .0042; s = unit(np.cross(e, Z)) * .0017; c = A(d * math.cos(q), d * math.sin(q), z + .0022); add(PLAIN, [c - e, c + s, c + e, c - s], [(0, 3, 2), (0, 2, 1)], sm=0, tint=np.multiply((.95, .68, .30), .65 + .7 * g.random()), ao=0)
    palm((0, 0, -.006), True); about(hold='L', foot=0)


def bento_a():
    """lunch box tied in a cloth; origin in the knot, the box hangs under it"""
    Zb = -.155; W, D, H = .1, .075, .105; t = np.multiply((.13, .20, .40), 1.); U = np.linspace(-1, 1, 5 if S.lod else 9); sup = lambda u: np.sign(u) * abs(u) ** .8
    n = 12 if S.lod else 28; a = np.arange(n) / n * TAU; sq = lambda q, k: (np.sign(math.cos(q)) * abs(math.cos(q)) ** .42 * W * k, np.sign(math.sin(q)) * abs(math.sin(q)) ** .42 * D * k); pr = [(.90, 0), (1., .012), (1.01, .05), (1., H - .012), (.90, H + .004), (.62, H + .010), (.30, H + .022), (.11, H + .036)]; g = rnd('ben')
    P = np.array([[(*sq(q, k * (1 + .018 * math.sin(q * 4 + z * 40) * (z > .02))), Zb + z + .0035 * math.sin(q * 8 + 1) * (.3 < k < .95)) for q in a] for k, z in pr]); c = np.array([[np.multiply(t, (.8 + .35 * (abs(math.sin(q * 4)) if k < .95 else .6))) for q in a] for k, z in pr]); grid(PLAIN, P, wrap=True, sm=50, tint=c); add(PLAIN, np.r_[P[0], [(0, 0, Zb)]], np.array([((i + 1) % n, i, n) for i in range(n)]), sm=0, tint=np.multiply(t, .6))
    if not S.lod:      # white dots of the print
        for x in np.linspace(-.07, .07, 5):
            for j, z in enumerate((.03, .055, .08)): xx = x + .0175 * (j % 2) - .008; both(PLAIN, [(xx + .0045 * math.cos(q), -D * 1.014 - .001, Zb + z + .0045 * math.sin(q)) for q in np.arange(6) / 6 * TAU], [(0, i, i + 1) for i in range(1, 5)], tint=(.95, .93, .88), gap=.0002)
    ball(PLAIN, .0175, (0, 0, 0), 10, 6, sq=(1.2, .9, .9), tint=np.multiply(t, 1.1), noise=.1)
    for s, d in ((-1, -1), (1, -1), (-1, 1), (1, 1)): v = np.linspace(0, 1, 4 if S.lod else 6); sheet(PLAIN, [[(s * (.012 + .062 * q) + x * .004, d * (.004 + .012 * q) + x * (.004 + .013 * math.sin(q * 2.4)), .004 + .03 * math.sin(q * 2.2) - .018 * q + abs(x) * .004) for x in (-1, 0, 1)] for q in v], tint=np.multiply(t, 1.05), tint2=np.multiply(t, .8), gap=.0008, sm=50)
    grip((0, 0, -.005), (0, -1, 0), (0, 0, -1)); about(hold='R', foot=.155)


def persimmon_one_a():
    lathe(PLAIN, [(.001, .004), (.02, .001), (.034, .012), (.0385, .027), (.034, .044), (.02, .052), (.008, .050)], n=16, sm=80, tint=np.array([.8, .9, 1., 1.05, 1.08, 1., .8])[:, None] * A(1.05, .33, .05))
    for a in (20, 110, 200, 290):
        with at((0, 0, .050), rz=a): both(PLAIN, [(.002, 0, .002), (.013, -.009, .0035), (.022, 0, .0005), (.013, .009, .0035)], [(0, 1, 2), (0, 2, 3)], tint=(.22, .25, .09), gap=.0006)
    tube(PLAIN, [(0, 0, .05), (.001, 0, .062)], [.003, .0022], n=5, tint=(.18, .11, .06)); grip((0, .012, .026), (0, 0, 1)); about(hold='R', foot=0)


def apple_a():
    n = 16; a = np.arange(n) / n * TAU; pr = [(.001, .006), (.012, .001), (.028, .010), (.036, .030), (.034, .048), (.022, .058), (.009, .054), (.001, .047)]; P = np.array([[(r * (1 + .03 * math.cos(5 * q) * (z < .02)) * math.cos(q), r * (1 + .03 * math.cos(5 * q) * (z < .02)) * math.sin(q), z) for q in a] for r, z in pr]); grid(PLAIN, P, wrap=True, sm=80, tint=np.array([[lerp3((.62, .045, .035), (.78, .5, .12), smooth(.62, .85, n3(A(math.cos(q), math.sin(q), z * 22), 1.3)) * .8 + .35 * (z > .053)) for q in a] for r, z in pr])); tube(PLAIN, [(0, 0, .047), (.001, .001, .058), (.005, .001, .066)], [.0012, .0011, .0016], n=5, tint=(.16, .1, .06)); grip((0, .012, .03)); about(hold='R', foot=0)


def toy_top_a():
    """spinning top with its cord"""
    lathe(PLAIN, [(.001, 0), (.003, .004), (.004, .012), (.028, .026), (.032, .032), (.0318, .038), (.024, .042), (.014, .044), (.005, .046), (.0038, .066), (.001, .067)], n=20, sm=45, tint=np.array([(.3, .3, .3), (.3, .3, .3), (.7, .5, .3), (.75, .55, .32), (.75, .07, .04), (.75, .07, .04), (.95, .75, .25), (.10, .18, .36), (.85, .8, .7), (.7, .5, .3), (.7, .5, .3)])); S.lod or tube('straw', [(.052 * math.cos(q) * (1 + .1 * math.sin(3 * q)) * (1 + .03 * q), .052 * math.sin(q) * (1 + .03 * q), .002) for q in np.linspace(0, 11, 34)], .0014, n=4, tint=.95, caps=False); grip((0, 0, .058)); about(hold='R', foot=0)


def towel_a():
    """hand towel folded in four, blue waves"""
    fold(.17, .10, .024, PLAIN, (1.05, 1.03, .98), n=4, seed=3); g = rnd('tw')
    if not S.lod: [tube(PLAIN, [(x, y + .006 * math.sin(x * 74), .0252 + .0009 * math.sin(x * 4)) for x in np.linspace(-.08, .08, 13)], .0011, n=3, tint=(.09, .16, .36), ao=0) for y in (-.034, -.026, .026, .034)]
    about(foot=0)
