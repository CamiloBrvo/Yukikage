"""pavilion_lake: open octagonal pavilion on its stone platform, red columns, painted bracket band, thick snow"""
from arch_landmarks_kit import *
from arch_landmarks_hall import lamp, candle, IVORY, RED, REDD
G1, G2, BLU, ORA, WHI, NAVY, ROSE = paint('2f8560'), paint('1f5f4e'), paint('2f6fb5'), paint('d9622f'), paint('f4efe2'), paint('20365f'), paint('c43f4c')
P8 = math.pi / 8; TAN = math.tan(P8); RC = 4.5; AP = RC * math.cos(P8); FA, FZ, PA, PZ = 5.3, 1.1, 6.75, .42
ROOF = Roof('poly', 7.05, ze=5.12, s0=.335, s1=.031, lift=.24, L=3.2, p=3., ext=.05, n=8, dmax=6.72, under=.2, ov=7.05 - AP)
VERT = [np.array([math.cos(-math.pi / 2 + P8 + i * math.pi / 4), math.sin(-math.pi / 2 + P8 + i * math.pi / 4)]) for i in range(8)]     # vertex i lies between side i and side i+1

def octring(k, mat, a0, a1, z0, z1, nr=1, nu=4, tint=None, sides=range(8), flip=False, along=False):
    """flat or conical octagonal ring between the apothems a0 (outer) and a1 (inner), seen from above"""
    sc = k.sc(mat)
    for i in sides:
        A = np.linspace(a0, a1, nr + 1); u = np.linspace(-1, 1, nu + 1); L = np.stack([np.stack([u * a * TAN, np.full(nu + 1, -a), np.full(nu + 1, z0 + (z1 - z0) * j / nr)], -1) for j, a in enumerate(A)]); W = L @ rotz(45 * i)[:3, :3].T; uv = L[..., :2] / sc if along else W[..., :2] / sc; k.grid(mat, W, uv, tint, flip=not flip)
def octwall(k, mat, a, z0, z1, nu=4, nz=1, tint=None, sides=range(8), inward=False):
    for i in sides: u, z = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(z0, z1, nz + 1)); L = np.stack([u * a * TAN, np.full_like(u, -a), z], -1); k.grid(mat, L @ rotz(45 * i)[:3, :3].T, np.stack([L[..., 0], L[..., 2]], -1) / k.sc(mat), tint, flip=not inward)

def flower(k, c, n, r, cols=(ORA, IVORY, G2), up=UP):
    """painted lotus roundel"""
    n = np.asarray(n, float)
    if k.q: return
    X = unit(np.cross(n, V(0, 0, 1) if abs(n[2]) < .9 else V(0, 1, 0))); Y = np.cross(n, X); c = np.asarray(c, float); P = 24
    for h, R0, t in ((.006, 1., WHI), (.011, .86, cols[0])): k.add('plaster_white', [c + n * h + (X * math.cos(a) + Y * math.sin(a)) * r * R0 * (1 - .27 * abs(math.cos(4 * a)) ** 6) for i, a in enumerate(np.arange(P) * 2 * math.pi / P)], [tuple(range(P))], np.zeros((P, 2)), t, closed=False)
    k.lathe('plaster_white', [(r * .42, .014), (r * .36, .022), (0, .024)], c, 8, cols[1], ax=n, caps=(0, 0)); k.lathe('plaster_white', [(r * .2, .024), (0, .03)], c, 6, cols[2], ax=n, caps=(0, 0))

def pbeam(k, a, b, w, h, n, core=G1):
    """painted beam: white, red, gold, blue and green stripes at both ends, roundels in the middle. n = outward normal"""
    a, b, n = V(*a), V(*b), V(*n); L = np.linalg.norm(b - a); d = (b - a) / L; st = [(0, .16, G2), (.16, .20, WHI), (.20, .32, ORA), (.32, .36, WHI), (.36, .50, BLU), (.50, .54, IVORY), (.54, .64, ROSE), (.64, .67, WHI)]
    if k.q: k.beam('plaster_white', a, b, w, h, tint=core * .9); return
    for s0, s1, t in st: k.beam('plaster_white', a + d * s0, a + d * s1, w, h, bev=0, tint=t, caps=(0, 0)); k.beam('plaster_white', b - d * s1, b - d * s0, w, h, bev=0, tint=t, caps=(0, 0))
    k.beam('plaster_white', a + d * .67, b - d * .67, w, h, bev=0, tint=core, cuts=2, caps=(0, 0)); m = (a + b) / 2
    for z in (-1, 1): k.beam('plaster_white', a + d * .67 + UP * z * h * .42 + n * .004, b - d * .67 + UP * z * h * .42 + n * .004, w, h * .06, bev=0, tint=IVORY, caps=(0, 0))
    for x in np.linspace(-1, 1, 3) * (L / 2 - .67 - h * .5):
        for s in (-1, 1): flower(k, m + d * x + n * s * w / 2, n * s, h * .33, (ORA, IVORY, BLU) if abs(x) < .1 else (ROSE, IVORY, G2))

def build(q=0):
    k = Kit(q, 41); hi = not q; k.jit = .05
    # stone platform, two steps to the south
    octwall(k, 'stone_block', PA, -.75, PZ - .1, 6, 1, tint=(.80, .84, .92)); octwall(k, 'stone_block', PA + .08, PZ - .13, PZ, 6, tint=(.95, .98, 1.)); octring(k, 'stone_block', PA + .08, PA - .05, PZ - .13, PZ - .13, flip=True, tint=(.7, .7, .75)); octring(k, 'stone_block', PA + .08, 3.4, PZ, PZ, 5, 6, tint=(.92, .96, 1.))
    for j in range(2): k.box('stone_block', (0, -PA - .22 - .36 * j, PZ - .15 * (j + 1) - .3), (3.2 + .3 * j, .46, .6), bev=.03, sub=1., tint=(.9, .94, 1.)); [k.snowpad((g * (1.32 + .15 * j), -PA - .24 - .36 * j, PZ - .15 * (j + 1) - .005), .6, .36, .09, n=5) for g in (-1, 1)]
    pt = [V(1.75, -6.3)] + [v * 6.3 / math.cos(P8) for v in VERT] ; pt[-1:] = [pt[-1], V(-1.75, -6.3)]; dense = []
    for a, b in zip(pt[:-1], pt[1:]): dense += [a + (b - a) * t for t in np.linspace(.08, .92, 5)]
    k.snow([V(p[0], p[1], PZ - .01) for p in dense], 1.12, .2, step=.4, seg=9 if hi else 5, seed=3, var=.3)
    # piers and dark core
    octwall(k, 'plaster_white', 4.0, PZ, FZ - .1, 1, tint=NAVY * .35)
    for i, v in enumerate(VERT):
        for r in ((RC, .24), (5.35, .2)): p = v * r[0]; k.frustum('stone_block', (p[0], p[1], PZ - .02), .56 * r[1] / .22, .42 * r[1] / .22, FZ - PZ - .1, (.85, .89, .97), rz=22.5 + 45 * i, foot=.1)
        if i != 7: m = (VERT[i] + VERT[(i + 1) % 8]) / 2 * 5.35; k.frustum('stone_block', (m[0], m[1], PZ - .02), .5, .38, FZ - PZ - .1, (.85, .89, .97), rz=45 * (i + 1), foot=.1)
    # floor and its red skirt
    octring(k, 'wood_floor', FA, .02, FZ, FZ, 7, 5, along=True, tint=(1., .93, .88)); octring(k, 'wood_floor', FA, 4., FZ - .14, FZ - .14, 1, 2, flip=True, tint=(.4, .36, .34))
    if hi:
        for i in range(8): k.M = rotz(45 * i); [k.beam('wood_floor', (-a * TAN, -a, FZ + .002), (a * TAN, -a, FZ + .002), .012, .004, bev=0, tint=(.32, .28, .26), caps=(0, 0)) for a in np.arange(.5, FA, .32)]; k.beam('wood_floor', (FA * TAN, -FA, FZ + .003), (0, 0, FZ + .003), .12, .012, bev=0, tint=(.8, .72, .66), caps=(0, 0)); k.M = np.eye(4)
    S = FA * TAN
    for i in range(8):
        k.M = rotz(45 * i); k.beam('wood_red', (-S - .02, -FA, FZ - .09), (S + .02, -FA, FZ - .09), .16, .2, tint=RED, cuts=3); k.beam('wood_red', (-S, -FA + .02, FZ - .30), (S, -FA + .02, FZ - .30), .08, .26, tint=(.8, .74, .74), cuts=3); k.beam('wood_red', (-S, -FA, FZ - .45), (S, -FA, FZ - .45), .12, .08, tint=RED)
        if hi: [k.prism('wood_red', [(0, 0), (-.16, -.02), (-.12, -.26), (0, -.34)], (x - .03, -FA + .02, FZ - .1), (x + .03, -FA + .02, FZ - .1), V(0, 1, 0), UP, RED) for x in np.linspace(-S + .12, S - .12, 7)]
        k.M = np.eye(4)
    # wooden stair
    for j in range(2): z = FZ - .227 * (j + 1); k.box('wood_red', (0, -FA - .24 - .32 * j, z - .05), (2.2, .38, .1), bev=.012, tint=(.75, .7, .7)); k.box('wood_red', (0, -FA - .08 - .32 * j, z + .06), (2.2, .04, .2), tint=REDD, faces='y')
    for g in (-1, 1):
        k.beam('wood_red', (g * 1.16, -FA, FZ - .12), (g * 1.16, -FA - .92, PZ + .1), .1, .26, tint=RED); k.beam('wood_red', (g * 1.16, -FA + .1, FZ + .74), (g * 1.16, -FA - .92, PZ + .78), .08, .08, tint=RED); k.snow([V(g * 1.16, -FA + .0, FZ + .74), V(g * 1.16, -FA - .88, PZ + .84)], .09, .05); k.beam('wood_red', (g * 1.16, -FA - .94, PZ), (g * 1.16, -FA - .94, PZ + .92), .14, .14, up=V(0, 1, 0), tint=RED, bev=.02); giboshi(k, (g * 1.16, -FA - .94, PZ + .92), .08, 'metal_gold'); k.beam('wood_red', (g * 1.16, -FA + .1, FZ), (g * 1.16, -FA + .1, FZ + .92), .14, .14, up=V(0, 1, 0), tint=RED, bev=.02); giboshi(k, (g * 1.16, -FA + .1, FZ + .92), .08, 'metal_gold')
    # balustrade with panels
    RA = FA - .1; pts = [V(1.16, -RA)] + [v * RA / math.cos(P8) for v in VERT] + [V(-1.16, -RA)]
    def panel(a, b, d, L):
        n = max(1, round(L / .72)); w = L / n
        for i in range(n): c = a + d * w * (i + .5); k.beam('wood_red', c - d * (w / 2 - .05) + UP * .21, c + d * (w / 2 - .05) + UP * .21, .03, .2, bev=0, tint=(.8, .72, .72)); k.beam('plaster_white', c - d * (w / 2 - .14) + UP * .21, c + d * (w / 2 - .14) + UP * .21, .044, .09, bev=0, tint=G1)
        for i in range(n + 1): c = a + d * w * i; k.frustum('plaster_white', c + UP * .52, .07, .15, .14, G1, rz=math.degrees(math.atan2(d[1], d[0])))
    if hi: railing(k, 'wood_red', pts, FZ, h=.74, post=.72, tint=RED, cap='metal_gold', capt=(.95, .9, .8), snow=.075, proj=.16, panel=panel, corner=True)
    else:
        for a, b in zip(pts[:-1], pts[1:]): [k.beam('wood_red', (*a, FZ + z), (*b, FZ + z), .08, h, tint=RED) for z, h in ((.2, .3), (.74, .09))]; k.snow([V(*a, FZ + .78), V(*b, FZ + .78)], .1, .07)
    # columns: red shafts, painted heads
    for i, v in enumerate(VERT):
        p = V(*(v * RC), 0); k.lathe('stone_block', [(.36, 0), (.36, .05), (.28, .12)], p + UP * FZ, 14 if hi else 6, (.9, .94, 1.)); k.cyl('wood_red', p + UP * (FZ + .1), p + UP * 3.5, .2, .19, seg=16 if hi else 6, cuts=5 if hi else 0, tint=RED)
        if hi:
            for z0, z1, t in ((3.5, 3.54, WHI), (3.54, 3.66, G1), (3.66, 3.69, IVORY), (3.69, 3.80, BLU), (3.80, 3.83, WHI), (3.83, 4.3, G2)): k.lathe('plaster_white', [(.20, z0), (.20, z1)], p, 16, t, caps=(0, 0))
            for a in np.arange(8) * math.pi / 4: k.prism('plaster_white', [(-.05, 0), (.05, 0), (0, -.16)], p + UP * 3.52 + V(math.cos(a), math.sin(a), 0) * .185, p + UP * 3.52 + V(math.cos(a), math.sin(a), 0) * .204, V(-math.sin(a), math.cos(a), 0), UP, G1)
        else: k.cyl('plaster_white', p + UP * 3.5, p + UP * 4.3, .2, seg=6, tint=G1)
    # painted beams, plate, band
    H = AP * TAN; zt = ROOF.ze - .19 + ROOF.under * ROOF.ov - .12; zb = 4.38
    for i in range(8):
        k.M = rotz(45 * i); pbeam(k, (-H + .17, -AP, 4.1), (H - .17, -AP, 4.1), .2, .36, (0, -1, 0)); k.beam('plaster_white', (-H - .1, -AP, 4.33), (H + .1, -AP, 4.33), .42, .1, bev=.015, tint=G2)
        k.beam('plaster_white', (-H + .17, -AP, 3.66), (H - .17, -AP, 3.66), .1, .1, bev=0, tint=ROSE)
        if hi:
            for x in np.linspace(-H + .5, H - .5, 5): k.box('plaster_white', (x, -AP, 3.81), (.07, .05, .22), tint=G1)
            for g in (-1, 1): k.prism('plaster_white', [(0, 0), (g * .62, 0), (g * .56, -.10), (g * .34, -.13), (g * .26, -.26), (g * .10, -.32), (0, -.46)], (g * -(H - .19), -AP - .05, 3.62), (g * -(H - .19), -AP + .05, 3.62), V(1, 0, 0), UP, G1); k.plate('plaster_white', (g * -(H - .19) + g * .17, -AP - .056, 3.52), (0, -1, 0), .12, .09, tint=IVORY); k.plate('plaster_white', (g * -(H - .19) + g * .4, -AP - .056, 3.565), (0, -1, 0), .16, .035, tint=ORA)
        k.box('plaster_white', (0, -AP + .02, (zb + zt) / 2), (2 * H, .05, zt - zb), sub=.8, tint=paint('8e2a22'), faces='yY'); k.M = np.eye(4)
    if hi:
        br = bracket(k, 'plaster_white', 2, .86, tint=G1, cap='plaster_white', capt=ORA, blockt=BLU, fine=False); br2 = bracket(k, 'plaster_white', 2, .86, tint=G2, cap='plaster_white', capt=IVORY, blockt=ORA, fine=False, lite=True)
        for i in range(8):
            v = VERT[i] * RC; k.merge(br, rotz(22.5 + 45 * i, (v[0], v[1], zb)))
            for x in (-.62, .62): p = rotz(45 * i)[:3, :3] @ V(x, -AP, zb); k.merge(br2, rotz(45 * i, p))
            k.M = rotz(45 * i); [flower(k, V(x, -AP - .03, zb + .3), V(0, -1, 0), .17, (ORA if abs(x) < .1 else BLU, IVORY, G2)) for x in (-1.22, 0, 1.22)]; r = AP + br.R; k.beam('plaster_white', (-r * TAN - .06, -r, zb + br.H + .05), (r * TAN + .06, -r, zb + br.H + .05), .14, .16, bev=0, tint=G2); k.beam('plaster_white', (-r * TAN, -r - .002, zb + br.H + .05), (r * TAN, -r - .002, zb + br.H + .05), .14, .04, bev=0, tint=IVORY); k.M = np.eye(4)
    else:
        for i in range(8): k.M = rotz(45 * i); k.prism('plaster_white', [(-AP, zb), (-AP - .75, zt - .15), (-AP, zt)], (-H - .1, 0, 0), (H + .1, 0, 0), V(0, 1, 0), UP, G1 * .8, caps=(0, 0)); k.M = np.eye(4)
    # roof
    R = ROOF; R.soffit(k, 'plaster_white', paint('6d2a22')); R.eave(k, 'plaster_white', tint=G1, h=.13); R.tiles(k, pitch=.34, r=.09, tint=(.85, .95, 1.1)); R.rafters(k, 'plaster_white', pitch=.29, w=.1, h=.11, cap='plaster_white', capt=ORA, tint=paint('b5432f'), tint2=G1); R.hiprafters(k, 'plaster_white', w=.18, h=.24, cap='plaster_white', capt=ORA, tint=G1)
    R.snow(k, T=.40, du=.2, rows=8, scallop=.05, pitch=.34, seed=6, lip=1.5, hipbump=.13)
    if hi:
        for sd in R.sides:
            for d, s in ((.0, 1.), (2.6, 1.25)): p = R.P(sd, 1, d, .16 if d < 1 else .50); o = unit((R.P(sd, 1, d) - R.P(sd, 1, d + .3))); o = unit(o * V(1, 1, .4)); k.lathe('plaster_white', [(.15 * s, -.3), (.15 * s, 0), (.13 * s, .02), (0, .02)], p, 10, paint('2c4f8f'), ax=o); k.lathe('plaster_white', [(.08 * s, .02), (.07 * s, .035), (0, .035)], p, 8, paint('7fa6d8'), ax=o); k.snowpad(p - o * .12 + UP * .11 * s, .34 * s, .34 * s, .13, n=4)
    # finial
    z = float(R.F(R.dmax)) + .2; T = paint('2c4f8f'); sg = 14 if hi else 6
    k.lathe('plaster_white', [(.62, -.3), (.60, .10), (.52, .16), (.50, .30), (.56, .36), (.50, .42), (.3, .5)], (0, 0, z), sg, T); k.lathe('stone_block', [(.34, .46), (.44, .58), (.44, .70), (.24, .82), (.22, .9), (.34, 1.0), (.34, 1.1), (.18, 1.22), (.16, 1.28), (.25, 1.38), (.24, 1.48), (.12, 1.62), (.03, 1.8), (0, 1.82)], (0, 0, z), sg, (.95, 1., 1.05))
    for r, a in ((.55, .40), (.44, .70), (.34, 1.1), (.24, 1.47)): k.lathe('snow_cap', [(r * .98, a - .03), (r * 1.06, a + .03), (r * .98, a + .10), (r * .72, a + .15), (r * .5, a + .16)], (0, 0, z), sg)
    if hi: [k.lathe('plaster_white', [(.09, 0), (.08, .03), (0, .03)], V(math.cos(a) * .55, math.sin(a) * .55, z + .23), 8, paint('9cc0ea'), ax=(math.cos(a), math.sin(a), 0)) for a in np.arange(8) * math.pi / 4 + P8]
    # painted ceiling
    zc = zt + .02
    for a0, a1, dz, t in ((AP, 3.55, 0, G2), (3.55, 3.45, .0, IVORY), (3.45, 2.75, .05, paint('8e2a22')), (2.75, 2.65, .05, WHI), (2.65, 1.9, .1, NAVY), (1.9, 1.8, .1, IVORY), (1.8, .95, .15, G1), (.95, .87, .15, WHI), (.87, .01, .2, paint('8e2a22'))): octring(k, 'plaster_white', a0, a1, zc + dz, zc + dz, 1, 2, tint=t, flip=True)
    if hi:
        for i in range(8):
            k.M = rotz(45 * i); [k.beam('plaster_white', (-a * TAN, -a, zc + dz - .02), (a * TAN, -a, zc + dz - .02), .1, .12, bev=0, tint=t) for a, dz, t in ((3.5, 0, ORA), (2.7, .05, G1), (1.85, .1, ORA), (.91, .15, G1))]; [flower(k, V(x, -y, zc + dz), V(0, 0, -1), r, c) for x, y, dz, r, c in ((-.8, 3.85, 0, .2, (ORA, IVORY, BLU)), (.8, 3.85, 0, .2, (ORA, IVORY, BLU)), (0, 3.85, 0, .24, (ROSE, IVORY, G1)), (0, 3.1, .05, .26, (BLU, IVORY, G1)), (-.75, 3.1, .05, .18, (G1, IVORY, ORA)), (.75, 3.1, .05, .18, (G1, IVORY, ORA)), (0, 2.25, .1, .26, (ROSE, WHI, IVORY)), (0, 1.36, .15, .24, (ORA, IVORY, BLU)))]; k.M = rotz(45 * i + 22.5); k.beam('plaster_white', (0, -RC + .1, zc - .06), (0, -.8, zc + .06), .14, .16, bev=0, tint=G1); k.M = np.eye(4)
        flower(k, V(0, 0, zc + .2), V(0, 0, -1), .8, (ROSE, IVORY, G1))
    # benches on the three northern sides
    for i in (3, 4, 5):
        k.M = rotz(45 * i); k.box('wood_red', (0, -AP + .32, FZ + .43), (2.75, .5, .07), bev=.015, sub=.9, tint=(.85, .8, .8)); [k.box('wood_red', (x, -AP + .32, FZ + .2), (.1, .4, .4), tint=REDD) for x in (-1.2, 0, 1.2)]; k.beam('wood_red', (-1.2, -AP + .32, FZ + .16), (1.2, -AP + .32, FZ + .16), .05, .08, tint=REDD); k.M = np.eye(4)
    # altar
    c = V(0, 1.55, FZ); k.box('wood_red', c + UP * .06, (2.0, 1.1, .12), bev=.02, tint=REDD); k.box('wood_red', c + UP * .36, (1.5, .62, .5), bev=.012, tint=RED, sub=.6); k.box('wood_red', c + UP * .64, (1.74, .76, .06), bev=.015, tint=(.8, .75, .75))
    if hi:
        for g in (-1, 1): k.box('metal_gold', c + V(g * .74, -.315, .36), (.06, .012, .5), faces='yxX'); k.box('metal_gold', c + V(g * .4, -.316, .36), (.3, .01, .22), bev=.004, faces='yxXzZ')
        k.box('plaster_white', c + V(0, -.02, .675), (.62, .78, .012), tint=IVORY); k.box('plaster_white', c + V(0, -.385, .56), (.62, .012, .24), tint=IVORY, faces='yxX'); flower(k, c + V(0, -.392, .56), V(0, -1, 0), .085, (ROSE, IVORY, G1)); z = .68
        k.lathe('metal_gold', [(.09, 0), (.06, .03), (.05, .06), (.14, .12), (.17, .2), (.15, .27), (.17, .29), (.13, .28), (0, .24)], c + V(0, .0, z), 14); [k.beam('wood_red', c + V(x, .0, z + .24), c + V(x * 1.4, .01, z + .52), .008, .008, bev=0) for x in (-.03, 0, .03)]
        for g in (-1, 1):
            for x, y, h in ((.36, .1, .26), (.52, .14, .34), (.68, .06, .2), (.6, -.2, .12)): k.lathe('metal_gold', [(.055, 0), (.04, .015), (.015, .03), (.015, .07), (.04, .085)], c + V(g * x, y, z), 7); candle(k, c + V(g * x, y, z + .085), h, .02)
        for x, y in ((-.85, -.7), (-.6, -.82), (.9, -.66), (.66, -.84)): candle(k, V(x, 1.55 + y, FZ), .1 + abs(x) * .06, .03)
        # hanging lamps
        for i in range(8): k.M = rotz(45 * i); lamp(k, V(0, -AP + .05, 3.12), .95, cord=.4); k.M = np.eye(4)
        lamp(k, V(0, 0, 3.55), 2.1, cord=zc - 3.55 - .7)
    else: [k.lathe('glow_fire', [(.12, -.15), (.14, .15)], V(*(rotz(45 * i)[:3, :3] @ V(0, -AP, 3.12))), 5, (1., .85, .65)) for i in range(8)]; k.lathe('glow_fire', [(.28, -.35), (.32, .3)], (0, 0, 3.55), 5, (1., .85, .65))
    return k

def col():
    k = Kit(1); oc = lambda a: [tuple(v * a / math.cos(P8)) for v in VERT]; pr = lambda a, z0, z1: k.prism('col', oc(a), (0, 0, z0), (0, 0, z1), V(1, 0, 0), V(0, 1, 0)); B = lambda c, s, r=0: k.box('col', c, s, rz=r)
    pr(PA + .05, -.75, PZ); pr(FA + .05, PZ - .05, FZ); B((0, -PA - .4, PZ - .55), (3.5, .86, .8)); k.prism('col', [(-FA + .1, FZ), (-FA - .02, FZ), (-FA - .98, PZ - .02), (-FA - .98, PZ - .3), (-FA + .1, PZ - .3)], (-1.2, 0, 0), (1.2, 0, 0), V(0, 1, 0), UP)
    for i in range(8):
        v = VERT[i] * RC; B((v[0], v[1], 2.7), (.37, .37, 3.3), 22.5 + 45 * i); k.M = rotz(45 * i); L = 2 * (FA - .1) * TAN
        if i: B((0, -FA + .1, FZ + .4), (L + .1, .2, .8))
        else: [B((g * (1.16 + L / 2) / 2, -FA + .1, FZ + .4), (L / 2 - 1.1, .2, .8)) for g in (-1, 1)]
        if i in (3, 4, 5): B((0, -AP + .32, FZ + .23), (2.75, .5, .46))
        k.prism('col', [(-AP + .1, 3.9), (-AP - .12, 3.9), (-AP - .12, 4.4), (-AP - .7, 5.1), (-AP + .1, 5.3)], (-1.75, 0, 0), (1.75, 0, 0), V(0, 1, 0), UP); k.M = np.eye(4)
    for g in (-1, 1): B((g * 1.16, -FA - .94, PZ + .5), (.2, .2, 1.1)); k.beam('col', (g * 1.16, -FA + .1, FZ + .42), (g * 1.16, -FA - .92, PZ + .42), .2, .8, bev=0)
    B((0, 1.55, FZ + .33), (1.74, .76, .68)); ROOF.col(k, T=.40, us=(-1, 0, 1), ds=(0, 3.2, 6.7), bottom=-2.6); z = float(ROOF.F(6.72)); B((0, 0, z + .4), (1.0, 1.0, 1.2)); B((0, 0, z + 1.3), (.45, .45, 1.4)); pr(3.9, 5.2, 5.6); return k
ANCHORS = [('anchor_lamp_1', (0, 0, 3.4), dict(radius=10., power=1.2))] + [(f'anchor_lamp_{i + 2}', tuple(rotz(45 * i)[:3, :3] @ V(0, -AP + .05, 3.12)), dict(radius=5., power=.45)) for i in range(8)] + [('anchor_lamp_10', (0, 1.4, 2.2), dict(radius=4., power=.5)), ('anchor_sit_1', (1.5, -.6, FZ), dict(rot=0.)), ('anchor_sit_2', (-2.6, .3, FZ), dict(rot=-math.pi / 2)), ('anchor_sit_3', (0, .2, FZ), dict(rot=math.pi)), ('anchor_cat', (1.9, 2.0, FZ), dict(rot=.4))]
AO = dict(ao=1.6)
