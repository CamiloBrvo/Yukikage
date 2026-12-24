"""Fixed pieces of the dojo yard: roofed gate, raked snow square, archery bank under its shed, washing basin. Same space as dojo.py (front = -Y)."""
from dojo import *
import dojo as D
MT = 'skin_dojo_straw'

GR = Roof('gable', 2.55, 1.75, ze=3.12, s0=.34, s1=.10, lift=.12, L=1.2, p=3, under=.24, ov=1.2, flare=.12)
def gate(q=0):
    """fills a 4 m opening of the yard wall (wall_a: 2.4 high); leaves folded back inside"""
    k = Kit(q, 5); hi = not q; k.box(ST, (0, 0, -.22), (4.0, 2.3, .60), sub=1, faces='xXyY', tint=STONE); k.box(ST, (0, 0, .05), (4.0, 2.4, .10), bev=.03, sub=.9, tint=(.86, .9, .98))
    for g in (-1, 1):
        k.beam(WD, (g * 1.42, 0, .08), (g * 1.42, 0, 3.05), .30, .30, bev=.03, up=V(0, 1, 0), cuts=5 if hi else 0); k.box(ST, (g * 1.42, 0, .13), (.50, .50, .14), bev=.03, tint=STONE); k.box(MG, (g * 1.42, 0, .30), (.32, .32, .18), tint=(.42, .38, .34), faces='xXyY')
        k.beam(WD, (g * 1.42, .95, .08), (g * 1.42, .95, 2.55), .18, .18, bev=.02, up=V(0, 1, 0)); [k.beam(WD, (g * 1.42, 0, z), (g * 1.42, .98, z), .09, .15, bev=.01) for z in (.75, 2.05)]; k.box(ST, (g * 1.42, .95, .10), (.32, .32, .10), bev=.02, tint=STONE)
        k.box(WD, (g * 1.80, 0, 1.25), (.44, .10, 2.3), tint=(.85, .8, .76), faces='yY', sub=.8); [k.beam(WD, (g * 1.56, 0, z), (g * 2.02, 0, z), .16, .12) for z in (.16, 2.35)]
        # leaf, folded back
        M = k.M; k.M = M @ move(g * 1.26, .16) @ rotz(-g * 82); w = 1.18
        for i in range(4 if hi else 1): n = 4 if hi else 1; k.beam(WD, (-g * (w * (i + .5) / n), 0, .16), (-g * (w * (i + .5) / n), 0, 2.45), w / n - .006, .05, bev=0, up=V(0, 1, 0), tint=np.array([1, .95, .9]) * k.rng.uniform(.85, 1.05))
        for z in (.45, 1.25, 2.15): k.beam(WD, (-g * .02, .045, z), (-g * (w - .02), .045, z), .06, .12, bev=.01); k.beam(MG, (-g * .0, -.03, z), (-g * .75, -.03, z), .012, .07, bev=0, tint=(.36, .33, .31)); [k.lathe(MG, [(.026, 0), (.022, .014), (0, .022)], (-g * x, -.036, z), 6, (.5, .45, .4), ax=(0, -1, 0)) for x in (.1, .38, .66)] if hi else None
        k.M = M
    k.beam(WD, (-2.15, 0, 2.62), (2.15, 0, 2.62), .24, .30, bev=.03, cuts=4, end=(PW, PW), endt=IVORY); k.beam(WD, (-1.9, .95, 2.52), (1.9, .95, 2.52), .14, .18, end=(PW, PW), endt=IVORY)
    for g in (-1, 1): k.beam(WD, (g * 1.42, -1.15, 2.98), (g * 1.42, 1.15, 2.98), .17, .22, bev=.02, end=(PW, PW), endt=IVORY); k.beam(WD, (g * 1.42, 0, 3.05), (g * 1.42, 0, 4.0), .16, .16, up=V(0, 1, 0)); k.prism(WD, [(-.62, 3.09), (.62, 3.09), (.34, 3.32), (.12, 3.60), (-.12, 3.60), (-.34, 3.32)], (g * 1.42 - .05, 0, 0), (g * 1.42 + .05, 0, 0), V(0, 1, 0), UP, (.95, .85, .8))
    for y in (-1.02, 0, 1.02): z = float(GR.F(1.75 - abs(y))) - .30; k.beam(WD, (-2.35, y, z), (2.35, y, z), .13, .15, end=(PW, PW), endt=IVORY)
    r = GR; r.soffit(k, WD, (.8, .75, .72), d1=1.75) if hi else None; r.eave(k, WD, h=.10); r.tiles(k, pitch=.30, r=.072, tint=TILE); r.rafters(k, WD, pitch=.30, w=.07, h=.085, cap=PW, capt=IVORY, fly=.96); r.snow(k, T=.26, du=.3, rows=5, scallop=.022, pitch=.30, seed=3, lip=1.3); r.ridge(k, w=.30, h=.36, over=.05, rise=.08, snow=.15, tint=(.85, .9, 1.), accent=MG); r.verge(k, WD, w=.07, h=.20, inset=.03, drop=-.08)
    if hi: [pendant(k, V(g * (r.Ex + .10), 0, float(r.F(r.dmax)) - .30), (g, 0, 0), .42) for g in (-1, 1)]; q_ = V(0, -.15, 2.62); k.box(WL, q_ - V(0, .012, 0), (1.05, .03, .30), bev=.008, tint=(1, .95, .9)); 
    k.box(WL, (1.42, -.175, 1.62), (.27, .04, 1.06), bev=.008, tint=(1, .95, .9)); card(k, 'name', (1.42, -.1965, 1.62), (0, -1, 0), .25, 1.02)
    if hi:
        o = V(0, -.182, 2.62); k.lathe(MG, [(.12, 0), (.12, .012), (.095, .018), (.09, .004)], o, 20, ax=(0, -1, 0), caps=(0, 0)); [k.beam(MG, o + V(-math.cos(a), 0, -math.sin(a)) * .085 - V(0, .008, 0), o + V(math.cos(a), 0, math.sin(a)) * .085 - V(0, .008, 0), .016, .010, bev=0, up=V(0, 1, 0)) for a in (.524, 1.571, 2.618)]
        lantern(k, (-.98, -.55, 2.22), r=.14, h=.36, tint=(1, .82, .58), cord=.55)
        for g in (-1, 1): k.snowpad((g * 1.72, -.85, .09), .75, .6, .14); k.snowpad((g * 1.78, .72, .09), .55, .7, .12)
    return k
def gate_col():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, 0, -.2), (4.0, 2.4, .6))
    for g in (-1, 1): B((g * 1.72, 0, 1.4), (.90, .30, 2.9)) if False else B((g * 1.78, 0, 1.4), (.46, .22, 2.8)); B((g * 1.42, 0, 1.6), (.32, .32, 3.2)); B((g * 1.42, .60, 1.3), (.22, .95, 2.6)); k.M = move(g * 1.26, .16) @ rotz(-g * 82); B((-g * .59, 0, 1.3), (1.18, .12, 2.4)); k.M = np.eye(4)
    B((0, 0, 2.62), (4.3, .26, .32)); GR.col(k, T=.26, us=(-1, 0, 1), ds=(0, .9, 1.75), bottom=-.25); z = float(GR.F(1.75)); B((0, 0, z + .15), (5.2, .3, .55)); return k

SW, SD = 9.0, 5.4
def square(q=0):
    """raked snow in a low timber frame, corner posts with a rope, two straw mats at the starting lines"""
    k = Kit(q, 8); hi = not q; w, d = SW / 2, SD / 2; nx, ny = (34, 100) if hi else (6, 5); x, y = np.linspace(-w, w, nx + 1), np.linspace(-d, d, ny + 1); XX, YY = np.meshgrid(x, y, indexing='ij'); e = np.minimum(w - np.abs(XX), d - np.abs(YY)); r = np.hypot(XX, YY)
    if hi:
        lines = np.cos(YY / .20 * 2 * math.pi + .5 * np.sin(XX * .7)); rings = np.cos(r / .20 * 2 * math.pi); m = 1 / (1 + np.exp((r - 1.35) * 9)); core = 1 / (1 + np.exp((r - .42) * 14)); Z = (lines * (1 - m) + rings * m) * (1 - core) * .017; brd = np.cos(e / .20 * 2 * math.pi); mb = 1 / (1 + np.exp((e - .62) * 12)); Z = Z * (1 - mb) + brd * mb * .028 + .012 * noise(XX, YY, 1.5, 4); Z += .07 * np.exp(-e / .10)
    else: Z = XX * 0
    P = np.stack([XX, YY, .062 + Z], -1); k.grid(SN, P, P[..., :2] / 4); b = .09
    for g in (-1, 1): k.beam(WD, (-w - .12, g * (d + b), .05), (w + .12, g * (d + b), .05), .16, .24, bev=.02, cuts=4 if hi else 0); k.beam(WD, (g * (w + b), -d, .05), (g * (w + b), d, .05), .16, .24, bev=.02, cuts=3 if hi else 0)
    if not hi: return k
    for g in (-1, 1):
        k.snow([V(-w + .5, g * (d + b), .165), V(w * .3 * g, g * (d + b), .165)], .15, .05); k.snow([V(g * (w + b), -d * .7, .165), V(g * (w + b), d * .4, .165)], .15, .05)
        for h in (-1, 1): p = V(g * (w + b), h * (d + b), 0); k.beam(WD, p - UP * .3, p + UP * .92, .15, .15, bev=.018, up=V(0, 1, 0), cuts=2); snowdome(k, p + UP * .92, .10, .09); [k.tube(STR, [p + V(.095 * math.cos(t), .095 * math.sin(t), z + .012 * t / 6.28) for t in np.linspace(0, 6.283, 9)], .014, 5, (.95, .85, .66)) for z in (.70, .73, .76)]
        # mats: woven, with bound edges, a corner lifted by the frost
        c = V(g * 3.05, 0, .078); n = 10; a, bb = np.meshgrid(np.linspace(-.5, .5, 5), np.linspace(-.5, .5, n + 1), indexing='ij'); lift = .05 * np.clip(a * 2 + bb * 2 - 1.3, 0, 1) ** 2 * 3; M = np.stack([c[0] + a * .92, c[1] + bb * 1.75, c[2] + .012 * np.sin(bb * 9) ** 2 + lift], -1); k.grid(MT, M, cuv('weave', bb + .5, a * .9 + .5), paint('c9b27c') * 1.25); k.grid('tatami', M - UP * .02, np.stack([bb * .9, a * .46], -1), (.6, .55, .45), flip=True)
        for s in (-1, 1): E = M[0 if s < 0 else -1] + UP * .006; k.grid(MT, np.stack([E - V(.035, 0, 0), E + V(.035, 0, 0)]), cuv('weave', np.array([[0] * (n + 1), [.08] * (n + 1)]), np.tile(np.linspace(0, 1, n + 1), (2, 1))), INDIGO)
    # low rope between the corner posts at the back, with paper streamers
    for a, b_ in (((-w - b, d + b), (w + b, d + b)), ((-w - b, -d - b), (-w - b, d + b)), ((w + b, -d - b), (w + b, d + b))): L = math.dist(a, b_); t = np.linspace(0, 1, 13); P = np.stack([a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t, .73 - .035 * L * 4 * t * (1 - t) * .55], 1); k.tube(STR, P, .016, 6, (1, .92, .74)); u = unit(V(b_[0] - a[0], b_[1] - a[1], 0)); [k.box(PW, P[i] - UP * (.05 + .075 * j) + u * ((j % 2) * .035 - .018), (.055 if abs(u[0]) > .5 else .003, .003 if abs(u[0]) > .5 else .055, .085), tint=(1, 1, 1)) for i in (3, 6, 9) for j in range(3)]
    return k
def square_col():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, 0, -.12), (SW, SD, .36)); [B((0, g * (SD / 2 + .09), -.02), (SW + .3, .18, .40)) for g in (-1, 1)]; [B((g * (SW / 2 + .09), 0, -.02), (.18, SD, .40)) for g in (-1, 1)]; [B((g * (SW / 2 + .09), h * (SD / 2 + .09), .40), (.2, .2, 1.1)) for g in (-1, 1) for h in (-1, 1)]; return k

AR = Roof('gable', 2.25, 1.05, ze=2.35, s0=.38, s1=.06, lift=.06, L=1., p=3, under=.3, ov=.8)
def bank(q=0):
    """azuchi: bank of dark sand under a small roof, three paper targets, cloth hung behind. Archers stand at -Y; target centres at (x -1.2/0/1.2, -.42, 1.05)"""
    k = Kit(q, 12); hi = not q; k.box(ST, (0, .10, -.2), (4.3, 1.9, .62), sub=1.2, faces='xXyYZ', tint=STONE)
    n, m = (16, 10) if hi else (2, 3); x, t = np.linspace(-1.92, 1.92, n + 1), np.linspace(0, 1, m + 1); XX, TT = np.meshgrid(x, t, indexing='ij'); Y0 = -.78 + 1.30 * TT ** 1.3; Z0 = .11 + 1.62 * np.sin(TT * math.pi / 2) ** .9; P = np.stack([XX, Y0 + .02 * noise(XX, TT * 2, .5, 2), Z0 + .035 * noise(XX, TT * 2, .4, 5) * (TT < 1)], -1); k.grid(AT, P, cuv('sand', (XX + 1.92) / 3.84, TT), (1.15, 1.10, 1.02))
    for g in (-1, 1): k.prism(WD, [(-.86, .05), (.66, .05), (.66, 1.85), (.40, 1.85), (.0, 1.35), (-.55, .60), (-.86, .30)], (g * 1.96 - .03, 0, 0), (g * 1.96 + .03, 0, 0), V(0, 1, 0), UP, (.85, .8, .76)); [k.beam(WD, (g * 1.96, y, 0), (g * 1.96, y, 2.42), .13, .13, bev=.014, up=V(0, 1, 0)) for y in (-.62, .72)]; k.beam(WD, (g * 1.96, -.95, 2.40), (g * 1.96, 1.0, 2.40), .10, .14); k.beam(WD, (g * 1.96, 0, 2.4), (g * 1.96, 0, 2.95), .10, .10, up=V(0, 1, 0))
    k.box(WD, (0, .72, 1.35), (3.9, .05, 1.9), tint=(.7, .66, .64), faces='yY', sub=.8)
    for y, z in ((-.62, 2.52), (.72, 2.52)): k.beam(WD, (-2.2, y, z), (2.2, y, z), .11, .13, end=(PW, PW), endt=IVORY)
    r = AR; r.soffit(k, WD, (.8, .75, .72), d1=1.05); r.eave(k, WD, h=.08); r.tiles(k, pitch=.30, r=.066, tint=TILE); r.snow(k, T=.24, du=.3, rows=4, scallop=.02, pitch=.3, seed=7, lip=1.2); r.ridge(k, w=.26, h=.26, over=.03, rise=.05, snow=.13, tint=(.85, .9, 1.)); r.verge(k, WD, w=.06, h=.15, inset=.03, drop=-.07)
    P = lambda s: np.array([[(s * (.62 + 1.28 * a), .62 - .05 * math.cos(a * 22), 2.38 - .52 * b - .06 * math.sin(a * 9) * b) for b in np.linspace(0, 1, 3)] for a in np.linspace(0, 1, 13 if hi else 2)])
    for x in (-1.2, 0, 1.2):
        c = V(x, -.60, 1.05); n_ = unit(V(0, -1, .10)); disc(k, 'target', c + n_ * .055, n_, .30, 22 if hi else 8); k.lathe(WL, [(.30, 0), (.305, .05), (.298, .056)], c, 22 if hi else 8, ax=n_, caps=(0, 0)); disc(k, 'weave', c, -n_, .30, 10, (.3, .25, .2)) if hi else None; k.cyl(WL, c - V(0, -.03, .3), c - V(0, -.10, .55), .014, seg=5) if hi else None
    if hi:
        for s in (-1, 1): G = np.array([[(-.98 * s + a, -.655, 2.42 - b * .46 - .02 * math.sin(a * 14) * b) for b in np.linspace(0, 1, 4)] for a in np.linspace(-.90, .90, 9)]); Gu = np.linspace(0, 1, 9); k.grid(AT, G + np.array([[(0, .02 * math.sin(a * 11 + b * 2) * b, 0) for b in np.linspace(0, 1, 4)] for a in np.linspace(-.9, .9, 9)]), cuv('weave', *np.meshgrid(Gu, np.linspace(1, .6, 4), indexing='ij')), INDIGO); [card(k, 'crest', (-.98 * s + x, -.69, 2.13), (0, -1, 0), .30, .30, part=(.08, .34, .92, .86)) for x in (-.45, .45)]
        for i, (x, z, a) in enumerate(((-1.13, 1.12, .1), (-1.28, .93, -.1), (.05, 1.02, .05), (.31, .80, -.06), (1.42, 1.32, .12))): p = V(x, -.62 if abs(x) != .31 and x != -1.28 else -.52, z); d = unit(V(a, -1, .06 + a * .2)); arrow(k, p + d * .72, -d)
        k.snow([V(-1.9, -.98, .11), V(1.9, -.98, .11)], .34, .10); [k.snowpad((g * 2.02, -.2, .11), .3, 1.3, .1) for g in (-1, 1)]
    return k
def arrow(k, nock, d, L=.80):
    d = unit(np.asarray(d, float)); nock = np.asarray(nock, float); k.cyl(WL, nock, nock + d * L, .0045, seg=5, tint=(.95, .85, .66)); k.cyl(MG, nock + d * L, nock + d * (L + .05), .006, .001, seg=5, tint=(.5, .5, .52)); S = unit(np.cross(d, UP)); U2 = np.cross(S, d)
    for a in (0, 2.094, 4.189): w = S * math.cos(a) + U2 * math.sin(a); p = nock + d * .03; k.add(PW, [p, p + d * .12, p + d * .115 + w * .020, p + d * .01 + w * .024], [(0, 1, 2, 3)], np.zeros((4, 2)), paint('e8e2d4') if a else paint('8c2a20'), closed=False)
def bank_col():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, .1, -.2), (4.3, 1.9, .64)); k.prism('col', [(-.80, .05), (.76, .05), (.76, 2.4), (.52, 2.4), (.44, 1.70), (-.02, 1.35), (-.55, .60)], (-2.0, 0, 0), (2.0, 0, 0), V(0, 1, 0), UP); [B((g * 1.96, y, 1.2), (.16, .16, 2.4)) for g in (-1, 1) for y in (-.62, .72)]; AR.col(k, T=.24, us=(-1, 1), ds=(0, 1.05), bottom=-.2); return k

STONES = ((.0, .0, .45, .0), (.856, .278, .33, .015), (.352, .72, .20, -.03), (-.347, .72, .19, -.01), (-.836, .304, .31, -.02), (-.719, -.449, .27, .025), (-.131, -.933, .36, .0), (.617, -.596, .28, -.025))      # flat stones: x, y, radius, how much higher than the others. 5 cm of snow between them
STONE_T = np.array(C.lin('6b737c')) / np.array(C.lin('a08a66')) * 1.05
def outline(i, a, k=1.): return 1 + k * (.085 * np.sin(a * 2 + i * 1.7) + .045 * np.sin(a * 3 + i * 2.9) + .018 * np.sin(a * 5 + i * 1.3))
def rock(k, x, y, r, dz, i):
    """flat stone with a worn round edge. Atlas material: the game lays no snow dust on it, its snow is modelled and leaves the edge dark"""
    n = 22 if not k.q else 8; a = np.arange(n + 1) * 2 * math.pi / n; w = outline(i, a); w[-1] = w[0]; t = .105 + dz; pr = [(1.0, -.30), (1.03, .0), (1.02, t - .055), (.985, t - .025), (.93, t - .008), (.80, t), (.40, t + .003)]; G = np.stack([np.stack([x + r * f * w * np.cos(a), y + r * f * w * np.sin(a), z + 0 * a], 1) for f, z in pr]); k.grid(MT, G, cuv('sand', np.clip(.5 + (G[..., 0] - x) * .55 + (i % 3 - 1) * .1, 0, 1), np.clip(.5 + (G[..., 1] - y) * .9 + (G[..., 2]) * .4, 0, 1)), STONE_T * (.82 + .14 * (i % 3)), flip=True); k.add(MT, G[-1][:-1], [tuple(range(n))], cuv('sand', np.clip(.5 + (G[-1][:-1, 0] - x) * .55 + (i % 3 - 1) * .1, 0, 1), np.clip(.5 + (G[-1][:-1, 1] - y) * .9, 0, 1)), STONE_T * (.82 + .14 * (i % 3)), closed=False)
def cap(k, x, y, r, dz, i, t=.05):
    """the snow on such a stone: off centre, thin at its edge"""
    n = 22 if not k.q else 8; a = np.arange(n + 1) * 2 * math.pi / n; w = outline(i, a) * (1 + .09 * np.sin(a * 3 + i * 2.1) + .05 * np.sin(a * 5 + i)); w[-1] = w[0]; o = .13 * r * np.array([math.cos(i * 2.4), math.sin(i * 2.4)]); z0 = .105 + dz; pr = [(.76, -.004), (.775, .010), (.745, t * .55), (.64, t * .85), (.36, t)]; G = np.stack([np.stack([x + o[0] + r * f * w * np.cos(a), y + o[1] + r * f * w * np.sin(a), z0 + z + 0 * a], 1) for f, z in pr]); k.grid(SN, G, G[..., :2] / 4, flip=True); k.add(SN, G[-1][:-1], [tuple(range(n))], G[-1][:-1, :2] / 4, closed=False)
def basin(q=0):
    """stone basin with a bamboo spout, a ladle on its rack, ice at the lip"""
    k = Kit(q, 14); hi = not q; s = 26 if hi else 8
    for i, (x, y, r, dz) in enumerate(STONES): rock(k, x, y, r, dz, i); cap(k, x, y, r, dz, i, .035 + .02 * (i * 7 % 4) / 3) if i else None
    k.lathe('rock_a', [(.30, .06), (.36, .12), (.40, .34), (.39, .58), (.355, .655), (.29, .665), (.26, .64), (.24, .50), (0, .48)], (0, 0, 0), s, (.92, .96, 1.)); a = np.linspace(0, 2 * math.pi, s + 1); k.grid(MT, np.stack([np.stack([r * np.cos(a), r * np.sin(a), a * 0 + .60], 1) for r in (.004, .262)]), cuv('sand', np.full((2, s + 1), .5) + .02 * np.cos(a), np.full((2, s + 1), .5) + .02 * np.sin(a)), paint('3d6076'), flip=True)
    k.cyl(WL, (0, .58, .0), (0, .58, 1.10), .048, seg=9, tint=(.72, .82, .50)); k.cyl(WL, (0, .66, 1.02), (0, .16, .92), .034, seg=9, tint=(.78, .88, .55)); [k.lathe(WL, [(.052, -.008), (.055, 0), (.052, .008)], (0, .58, z), 9, (.55, .62, .38), caps=(0, 0)) for z in (.35, .72, 1.05)] if hi else None
    if not hi: return k
    k.lathe(PW, [(.009, -.30), (.012, -.12), (.018, 0)], (0, .15, .905), 6, (.85, .95, 1.)); [k.lathe(PW, [(0, -.10 - .05 * (i % 3)), (.010, -.02), (.014, .02)], (.372 * math.cos(a), .372 * math.sin(a), .615), 5, (.85, .95, 1.)) for i, a in enumerate((3.6, 3.9, 4.3, 4.9, 5.4))]
    for x in (-.13, .13): k.cyl(WL, (x - .0, -.42, .69), (x, .40, .69), .012, seg=6, tint=(.8, .85, .55))
    p, e = V(-.34, -.10, .725), V(.18, -.04, .725); k.cyl(WL, p, e, .009, seg=6, tint=(1, .92, .75)); k.lathe(WL, [(.040, -.035), (.046, .035), (.040, .035), (.036, -.025), (0, -.025)], e + V(.045, 0, 0), 9, (1, .9, .72))
    for i, a in enumerate((.5, 1.2, 1.9, 2.6)): None
    t = np.linspace(.2, 2.9, 15); k.snow(np.stack([.325 * np.cos(t), .325 * np.sin(t), t * 0 + .655], 1), .13, .07, step=.08); snowdome(k, (0, .58, 1.10), .056, .05); return k
def basin_col():
    k = Kit(1); k.lathe('col', [(.40, -.2), (.40, .66)], (0, 0, 0), 8); [k.lathe('col', [(r * 1.02, -.25), (r * .98, .105 + dz)], (x, y, 0), 8) for x, y, r, dz in STONES]; k.cyl('col', (0, .58, 0), (0, .58, 1.12), .07, seg=6); return k

def make(triple):
    return [*triple('dojo_gate_a', gate, gate_col, [('anchor_lamp_gate', (-.98, -.55, 2.2), dict(radius=7., power=.75))], ao=1.2), *triple('dojo_square_a', square, square_col, [('anchor_centre', (0, 0, .06), dict(half=(SW / 2 - .1, SD / 2 - .1, 1.))), ('anchor_stand_1', (-3.05, 0, .09), dict(rot=math.pi / 2)), ('anchor_stand_2', (3.05, 0, .09), dict(rot=-math.pi / 2))], ao=.5, strength=.6),
            *triple('dojo_bank_a', bank, bank_col, [(f'anchor_aim_{i + 1}', (x, -.66, 1.05), {}) for i, x in enumerate((-1.2, 0, 1.2))], ao=1.2), *triple('dojo_basin_a', basin, basin_col, ao=.6)]
