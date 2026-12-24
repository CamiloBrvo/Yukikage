"""The white castle of Shirasagi: keep with four floors, gate, corner turret, curtain wall, great stair and the dry stone ramparts (ishigaki)."""
from sites_kit import *

BA13 = Batter(13., 4.5, 1.5); Z13 = courses(13., 5)
WINT = (1.02, .95, .84); HON = (1.7, 1.3, 1.02)


def cweld(z):
    """joins the last two collision solids that meet at height z: drops the two hidden faces between them (the ledge probe of the player would find a floor inside the wall)"""
    for i in (-2, -1) if not S.lod else (): v, f = S.col[i]; q = np.asarray(v); S.col[i] = (v, [t for t in f if not all(abs(q[k][2] - z) < .02 for k in t)])


def fill(hw, d, z0, z1):
    """nested upright shells inside a low hollow plinth: nobody can be put standing inside it"""
    for i in range(6 if not S.lod else 0):
        w, e = hw - .1 - .27 * i, d - .1 - .27 * i
        if min(w, e) > .05: S.col.append((world([(-w, -e, z0), (w, -e, z0), (w, e, z0), (-w, e, z0), (-w, -e, z1), (w, -e, z1), (w, e, z1), (-w, e, z1)]), np.array([t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))])))


# ------------------------------------------------------------------------------------------------ ramparts
def _ishi(w, seed):
    ishi(-w / 2, w / 2, BA13, Z13, seed=seed, ph=w % 8 / 2, snow=.09); cface(-w / 2, w / 2, BA13, 13., 1.5)
    if S.lod: flat(SN, -w / 2, w / 2, -.02, 1.5, 13.05)
    else: flat(ROCK, -w / 2, w / 2, 0, 1.5, 12.97, tint=.9); mound(-w / 2, w / 2, .12, 1.5, 12.98, .14, seed, over=0, n=7)
def ishigaki_a(): _ishi(8., 11)
def ishigaki_b(): _ishi(4., 12)
def ishigaki_corner():
    L = 6.; quoins(BA13, Z13)
    ishi(-L, lambda z: BA13(z), BA13, Z13, seed=21, qr=True, ph=2., snow=.09)
    with at((0, 0, 0), rz=90): ishi(lambda z: -BA13(z), L, BA13, Z13, seed=22, ql=True, ph=2., snow=.09)
    z = np.linspace(0, 13., 5)
    for a, b in zip(z, z[1:]): oa, ob = float(BA13(a)), float(BA13(b)); aa = a - .6 * (a == 0); cprism([(-L, -oa, aa), (oa, -oa, aa), (oa, L, aa), (-L, L, aa)], [(-L, -ob, b), (ob, -ob, b), (ob, L, b), (-L, L, b)])
    flat(ROCK, -L, 0, 0, L, 12.97, tint=.9) if not S.lod else flat(SN, -L, 0, 0, L, 13.05)
    if not S.lod: mound(-L, -.1, .1, 1.5, 12.98, .14, 3, over=0, n=9); mound(-1.5, -.1, 1.4, L, 12.98, .14, 4, over=0, n=9)


# ------------------------------------------------------------------------------------------------ curtain wall
def castle_wall_a():
    # longer than the 4 m step of the rows (4.00 to 4.08 m, level.py): the pieces lap by half a row of tiles at each end, so no daylight shows at a joint; _lap() keeps the lapped faces apart
    p = 4 / round(4 / RF.PITCH); w = 2 + p / 2; box(-w, w, -.3, .3, -.5, .02, ROCK, ch=0, tint=.8, caps=(1, 1))
    if not S.lod:
        for sy, rz in ((-.33, 0), (.33, 180)):
            with at((0, 0, 0), rz=rz):
                g = rnd('cw', sy); x = -w
                while x < w - .02: q = min(.55 + .5 * g.random(), w - x); q = w - x if w - x - q < .3 else q; box(x + .01, x + q - .01, -.4 - .03 * g.random(), -.2, -.3, .3 - .03 * g.random(), ROCK, ch=.04, tint=GREY * (.7 + .45 * g.random())); x += q
    box(-w, w, -.24, .24, .2, 2.02, PWH, ch=0, tint=CASTLE, sides='trbl', caps=(1, 1)) if S.lod else [wall(-w, w, .22, 2.02, -.24, .24, PWH, None, tint=CASTLE, col=False), _back(w)]
    cbox(-w, w, -.3, .3, -.5, 2.05)
    for x, k in ((-1.5, 0), (-.5, 1), (.5, 2), (1.5, 0)): sama(x, 1.12 - .1 * (k == 1), -.24, k)
    for q in (0, 1):
        with at((0, 0, 0), rz=180 * q), at((0, -.58, 0)):
            s = Slope(w, .58, 2.02, .3, .1, 0, 1., verge=(0, 0), seed=q); sl = s.snow(.08, .15, bump=.02, cs=2, seed=3); s.tiles(.58, sl, m_=6); s.soffit(.4, mat=PWH, tint=.85); s.col(nx=1, nd=1, th=.15)
    P = [(x, 0, 2.34) for x in np.linspace(-w, w, 4)]; sweep('tile_roof', P, [(-.1, -.06), (.1, -.06), (.1, .1), (.05, .15), (-.05, .15), (-.1, .1)], tint=TILE, caps=True); loaf(np.array(P) + A(0, 0, .13), .2, .12, seed=2, ends=False, over=.02); _lap()
def _lap(k=.0015):
    """a hair thicker and higher towards +x: where two pieces lap, one always lies 6 mm outside the other (no flicker)"""
    for i, o in enumerate(S.ops): V = np.array(o[1], float); x = V[..., 0] * k; V[..., 1] += np.sign(V[..., 1]) * x; V[..., 2] += x; S.ops[i] = (o[0], V, *o[2:])
def _back(w):
    with at((0, 0, 0), rz=180): wall(-w, w, .22, 2.02, -.24, .24, PWH, None, tint=np.multiply(CASTLE, .96), col=False)


# ------------------------------------------------------------------------------------------------ storeys
def storey(hx, hy, z0, z1, wins=(), th=.3, holes={}, inn=PWH, board=0., sills=True, loop=0, tin=WINT):
    """four white walls. wins: {side: [(x0, x1, z0, z1)]}; holes: {side: [...]}"""
    wins = dict(wins)
    for q in range(4):
        w, d = (hx, hy) if q % 2 == 0 else (hy, hx); W_ = wins.get(q, []); Hh = holes.get(q, [])
        with at((0, 0, 0), rz=90 * q):
            wall(-w, w, z0, z1, -d, th, PWH, inn, holes=Hh, solid=W_, tint=CASTLE, tint_in=tin, reveal=PWH, seg=1.1)
            with coarse():
                for v in W_: cwin(*v, -d - .01, inn=-d + th if inn else None)
            box(-w - .06, w + .06, -d - .07, -d + .02, z1 - .62, z1 - .42, PWH, tint=.99, ch=.02); sills and box(-w - .05, w + .05, -d - .06, -d + .02, z0 + .02, z0 + .2, PWH, tint=.93, ch=.02)
            if board and not S.lod: [planks(a, b, z0 + .1, z0 + board, -d, .24, .04, tint=(.8, .78, .78), battens=True) for a, b in gaps(-w, w, Hh)]
            for i in range(loop): x = -w + (2 * w) * (i + .5) / loop; any(v[0] - .25 < x < v[1] + .25 for v in [*W_, *Hh]) or sama(x, z0 + .75, -d, i % 3)
            box(-w - .02, -w + .16, -d - .05, -d + .05, z0, z1, PWH, tint=.98, ch=.03)
def gaps(a, b, H):
    c = [a, *[v for h in sorted(H) for v in h[:2]], b]; return [(p, q) for p, q in zip(c[::2], c[1::2]) if q - p > .1]
def eave_block(hx, hy, z, h=.35, o=.22):
    """plastered corbel band under the eaves"""
    for q in range(4):
        w, d = (hx, hy) if q % 2 == 0 else (hy, hx)
        with at((0, 0, 0), rz=90 * q): box(-w - o, w + o, -d - o, -d + .05, z, z + h, PWH, tint=.95, ch=.05)


def pillar(x, y, z0, z1, r=.17, tint=HON): box(x - r, x + r, y - r, y + r, z0, z1, WD, tint=tint, ch=.03, col=True); S.lod or box(x - r * 1.5, x + r * 1.5, y - r * 1.5, y + r * 1.5, z0, z0 + .06, WD, tint=np.multiply(tint, .8))
def beams(x0, x1, y0, y1, z, n, r=.1, tint=(1.25, 1.05, .9)): S.lod or [log((x0 + (x1 - x0) * (i + .5) / n, y0, z), (x0 + (x1 - x0) * (i + .5) / n, y1, z), r, .02, tint) for i in range(n)]


def armour(o, rz=0, red=False):
    """suit of armour sitting on its chest: helmet with crescent, mask, laced plates"""
    LA = 'fabric_indigo' if not red else 'fabric_red'; IR = (.55, .52, .5)
    with at(o, rz):
        box(-.34, .34, -.28, .28, 0, .46, WD, ch=.02, tint=.8, col=True); [box(x - .02, x + .02, -.29, .29, 0, .47, 'metal_gold', ch=0) for x in (-.26, .26)]; box(-.05, .05, -.05, .05, .4, 1.5, WD, tint=.9)
        for i in range(5): z = .98 - i * .09; r = .235 + .012 * i; lathe(LA, [(r, z - .02), (r * 1.02, z + .055)], (0, 0, 0), n=14, tint=1.35); lathe('metal_dark', [(r * 1.0, z + .03), (r * 1.04, z + .04), (r * 1.0, z + .075)], (0, 0, 0), n=14, tint=IR)
        lathe('metal_dark', [(.24, 1.0), (.25, 1.15), (.2, 1.36), (.1, 1.42)], (0, 0, 0), n=12, tint=IR)
        for a in range(7):       # skirt plates
            t = a / 7 * 6.283 + .45
            with at((.27 * math.cos(t), .23 * math.sin(t), .6), rz=math.degrees(t) + 90, rx=-14): [box(-.1, .1, -.012, .012, -.02 - .07 * k, .05 - .07 * k, LA if k % 2 else 'metal_dark', ch=.004, tint=1.3 if k % 2 else IR) for k in range(4)]
        for sx in (-1, 1):
            with at((sx * .34, -.02, 1.3), ry=sx * 12): [box(-.03, .03, -.15, .15, -.06 - .075 * k, .015 - .075 * k, LA if k % 2 else 'metal_dark', ch=.005, tint=1.3 if k % 2 else IR) for k in range(5)]
        with at((0, -.02, 1.5)):
            lathe('metal_dark', [(.15, .06), (.155, .12), (.12, .22), (.05, .27), (.001, .275)], n=14, tint=IR); [lathe('metal_dark' if k % 2 else LA, [(.155 + .025 * k, .06 - .035 * k), (.18 + .025 * k, .03 - .035 * k)], n=14, tint=1.2) for k in range(4)]
            lathe(WR, [(.07, -.08), (.105, -.02), (.1, .06), (.06, .08)], (0, -.045, 0), n=10, tint=.55); t = np.linspace(-.35, math.pi + .35, 11); sweep('metal_gold', [(.2 * math.cos(a), -.14, .28 + .17 * math.sin(a)) for a in t], [(-.006, -.02), (.006, -.02), (.006, .02), (-.006, .02)], scale=np.sin(np.linspace(.35, 2.8, 11)), tint=1.3)
        cbox(-.35, .35, -.28, .28, 0, 1.6)


def spears(o, rz=0, n=5, L=2.5):
    with at(o, rz):
        [box(-.7, .7, -.12, -.04, z, z + .07, WD, tint=1.3) for z in (.35, 1.35)]
        for i in range(n): x = -.55 + 1.1 * i / (n - 1); rod((x, -.16, .02), (x, -.13, L * .82), .016, WR if i % 2 else WD, n=6, tint=.8); sweep('metal_dark', [(x, -.13, L * .82), (x, -.13, L * .9), (x, -.13, L)], ring(1, 4), scale=[.018, .026, .002], sm=0, tint=1.7); lathe('fabric_red', [(.018, L * .77), (.035, L * .79), (.02, L * .82)], (x, -.135, 0), n=6)
        cbox(-.72, .72, -.22, 0, 0, 1.5)


# ------------------------------------------------------------------------------------------------ the keep
KB = Batter(9., 3.0, 1.55); KZ = courses(9., 9, .85, .52); BX, BY = 9., 8.; F1, F2, F3 = 9., 15., 21.
def castle_keep_a():
    px, pz = 1.25, 2.75; ph = (-2.05, 2.05, -.5, 3.9)
    tower(BX, BY, KB, KZ, seed=31, holes=(ph,), snow=.08, w=(.85, 1.75))
    # collision of the base: four thick sides round the cellar, a tunnel in the front one
    cx, cy = 4.6, 3.6; zz = np.linspace(0, 9, 4)
    for a, b in zip(zz, zz[1:]):
        oa, ob = float(KB(a)), float(KB(b)); aa = a - .6 * (a == 0); X, Y, U, V_ = BX + oa, BY + oa, BX + ob, BY + ob
        cprism([(cx, -Y, aa), (X, -Y, aa), (X, Y, aa), (cx, Y, aa)], [(cx, -V_, b), (U, -V_, b), (U, V_, b), (cx, V_, b)]); cprism([(-X, -Y, aa), (-cx, -Y, aa), (-cx, Y, aa), (-X, Y, aa)], [(-U, -V_, b), (-cx, -V_, b), (-cx, V_, b), (-U, V_, b)]); cprism([(-cx, cy, aa), (cx, cy, aa), (cx, Y, aa), (-cx, Y, aa)], [(-cx, cy, b), (cx, cy, b), (cx, V_, b), (-cx, V_, b)])
        for x0, x1 in ((-cx, -px), (px, cx)): cprism([(x0, -Y, aa), (x1, -Y, aa), (x1, -cy, aa), (x0, -cy, aa)], [(x0, -V_, b), (x1, -V_, b), (x1, -cy, b), (x0, -cy, b)])
        if a >= 3 - 1e-6: cprism([(-px, -Y, aa), (px, -Y, aa), (px, -cy, aa), (-px, -cy, aa)], [(-px, -V_, b), (px, -V_, b), (px, -cy, b), (-px, -cy, b)])
    cbox(-px, px, -BY - 1.8, -cy, pz + .05, 3.05)
    # portal: posts, lintel, small roof, iron-bound door
    yp = -BY - 2.72
    box(-px - .85, -px, yp, yp + 1.7, -.5, 3.3, WD, tint=1.0, ch=.03, col=True); box(px, px + .85, yp, yp + 1.7, -.5, 3.3, WD, tint=1.0, ch=.03, col=True); box(-px - 1.15, px + 1.15, yp - .1, yp + 1.6, pz, pz + .5, WD, tint=1.15, ch=.03, col=True); box(-px - .8, px + .8, yp + .06, yp + 1.6, pz + .5, 3.95, PWH, tint=CASTLE)
    for x in (-px - .4, px + .4): studs([x], [.5, 1.3, 2.1], yp, .06)
    with at((0, 0, 0)): s = shed_roof((0, yp - .75, 0), 0, 2.75, 1.7, 3.75, .75, .75, T=.18, seed=44, brackets=(-1.5, 1.5), ice=4, ice_skip=((-1.2, 1.2),))
    box(-px - .1, px + .1, yp - .6, yp + .2, -.5, .1, ROCK, tint=GREY * .8, ch=.04, col=True)
    if not S.lod:
        box(-px, px, yp + .1, -cy, -.3, .1, 'stone_paving', ch=0, sides='t', caps=(0, 0)); [with_plane(px, yp + 1.4, -cy, .1, pz, sg) for sg in (-1, 1)]; flat(WD, -px, px, yp + .3, -cy, pz, down=True, tint=1.)
        [box(-px, px, y, y + .2, pz - .16, pz, WD, tint=1.25) for y in np.arange(yp + 1.8, -cy - .2, 1.2)]
    plankdoor(1, -px + .02, .1, yp + .3, 2.0 * px * 0 - 2.3, w=2 * px - .04, h=pz - .12, frame_=False) if 0 else None
    with door(1, (0, -cy + .12, .1), -2.45): k = S.lod; S.lod = 0; planks(-1.3, 1.3, 0, 2.62, 0, .22, .06, tint=1.1); planks(-1.3, 1.3, 0, 2.62, 0, .22, .03, tint=1.2, back=True); [box(-1.3, 1.3, -.085, -.06, z - .07, z + .07, 'metal_dark', ch=.005, tint=.9) for z in (.3, 1.3, 2.35)]; studs(np.linspace(-1.15, 1.15, 7), (.3, 1.3, 2.35), -.085, .035); box(1.0, 1.05, -.14, -.05, 1.1, 1.5, 'metal_dark'); S.lod = k
    for q in range(4):
        w, d = (BX, BY) if q % 2 == 0 else (BY, BX)
        with at((0, 0, 0), rz=90 * q): flat(ROCK, -w, w, -d, -d + .7, 8.96, tint=GREY * .8); S.lod or mound(-w + .1, w - .1, -d + .02, -d + .55, 8.95, .1, q, over=0, n=14)
    # storeys and roofs
    W1 = {q: [(x - .75, x + .75, 10.5, 12.1) for x in xs] for q, xs in ((0, (-5.8, -2.6, 2.6, 5.8)), (2, (-5.8, -2., 2., 5.8)), (1, (-4.2, 0, 4.2)), (3, (-4.2, 0, 4.2)))}
    storey(8.4, 7.4, F1, 14.74, W1, board=0, loop=9); eave_block(8.4, 7.4, 13.65)
    with pitch(.36): skirt(10.0, 9.0, 13.92, 3.3, 1.95, seed=51)
    W2 = {0: [(-5.2, -3.6, 16.4, 17.9), (3.6, 5.2, 16.4, 17.9)], 2: [(-4.6, -3.1, 16.4, 17.9), (-.8, .8, 16.4, 17.9), (3.1, 4.6, 16.4, 17.9)], 1: [(-3.6, -2.2, 16.4, 17.9), (2.2, 3.6, 16.4, 17.9)], 3: [(-3.6, -2.2, 16.4, 17.9), (2.2, 3.6, 16.4, 17.9)]}
    storey(6.7, 5.7, F2 - .1, 20.14, W2, board=0, loop=5); eave_block(6.7, 5.7, 19.1)
    with pitch(.36):
        skirt(8.2, 7.2, 19.42, 3.3, 1.75, seed=61); dormer(-8.7, -5.45, 3.1, 14.25, 3.2, seed=71)
        with at((0, 0, 0), rz=180): dormer(-8.7, -5.45, 3.1, 14.25, 3.2, seed=73)
        for q in (90, -90):
            with at((0, 0, 0), rz=q): dormer(-7.95, -5.96, 1.8, 20.13, 1.5, seed=81 + q, win=False)
    karahafu(-7.6, -5.0, 2.2, 20.13, .85, seed=4)
    # top floor with its balcony
    zf = F3; bx, by = 4.9, 3.9; b2 = 1.05; ho = {0: [(-.9, .9, zf, zf + 2.2)], 3: [(-.9, .9, zf, zf + 2.2)]}
    W3 = {0: [(-3.9, -1.5, 22.0, 23.3), (1.5, 3.9, 22.0, 23.3)], 2: [(-3.6, -1., 22.0, 23.3), (1., 3.6, 22.0, 23.3)], 1: [(-2.6, 2.6, 22.0, 23.3)], 3: [(-3.1, -1.5, 22.0, 23.3), (1.5, 3.1, 22.0, 23.3)]}
    storey(bx, by, zf - .4, 25.4, W3, holes=ho); eave_block(bx, by, 24.35, .3)
    for q in range(4):
        w, d = (bx, by) if q % 2 == 0 else (by, bx)
        with at((0, 0, 0), rz=90 * q):
            for z in (zf + .12, 23.45): box(-w - .07, w + .07, -d - .06, -d + .02, z - .09, z + .09, WD, tint=1.) if q not in (0, 3) or z > 22 else [box(a, b, -d - .06, -d + .02, z - .09, z + .09, WD, tint=1.) for a, b in ((-w - .07, -.95), (.95, w + .07))]
            for x in (-w + .08, *((-1.02, 1.02) if q in (0, 3) else ()), w - .08): box(x - .08, x + .08, -d - .05, -d + .02, zf, 24.3, WD, tint=1.)
            deck(-w - b2, w + b2, -d - b2, -d + .02, zf - .02, 'x', .2, .07, 1.35); box(-w - b2, w + b2, -d - b2 + .02, -d - b2 + .14, zf - .3, zf - .08, WD, tint=1.); S.lod or [beam((x, -d + .02, zf - .62), (x, -d - b2 + .1, zf - .2), .13, .16, WD, tint=1.1) for x in np.linspace(-w + .2, w - .2, 6)]
            cbox(-w - b2, w + b2, -d - b2, -d, zf - .3, zf - .02); S.lod or mound(-w - b2 + .1, w * .5, -d - b2 + .1, -d - b2 + .45, zf - .02, .06, q, over=0)
    railing([(-bx - b2 + .06, -by - b2 + .06, zf), (bx + b2 - .06, -by - b2 + .06, zf), (bx + b2 - .06, by + b2 - .06, zf), (-bx - b2 + .06, by + b2 - .06, zf), (-bx - b2 + .06, -by - b2 + .06, zf)], .82, tint=1.15); [finial((x, y, zf)) for x in (-bx - b2 + .06, bx + b2 - .06) for y in (-by - b2 + .06, by + b2 - .06)]
    doorway(2, -.9, zf, -by, -1.55, th=.3)
    with at((0, 0, 0), rz=-90): doorway(3, -.9, zf, -bx, -1.55, th=.3)
    with pitch(.36), coarse(): irimoya_roof((0, 0, 0), 0, 6.75, 5.75, 24.75, 4.9, 2.5, over=1.75, verge=.5, k=.3, lift=.5, T=.24, seed=91, wall=PWH, raf=.4, oni=1.15)
    zr = 24.75 + 4.9 + .28; [shachi((sx * 4.25, 0, zr), 1.25, sx) for sx in (-1, 1)]
    if S.lod: return
    if S.mid: return
    with coarse(): keep_inside(cx, cy)
def with_plane(px, y0, y1, z0, z1, sg):
    with at((0, 0, 0), rz=-90 * sg): a, b = (y0, y1) if sg < 0 else (-y1, -y0); plane('stone_block', a, b, z0, z1, px, back=False) if 0 else None
    V = A((sg * px, y0, z0), (sg * px, y1, z0), (sg * px, y1, z1), (sg * px, y0, z1)); T = np.array([(0, 1, 2), (0, 2, 3)]); add('stone_block', V, T if sg < 0 else T[:, ::-1], sm=0, tint=.8)


def well_floor(x0, x1, y0, y1, zc, z, hole, tint=(1.05, .92, .8), rail=True):
    """floor of a storey: ceiling boards at zc, planks at z, a lined well for the stair with a rail on its two long sides"""
    for a, b, c, d in rects(x0, x1, y0, y1, hole): flat(WD, a, b, c, d, zc, down=True, tint=(1.5, 1.25, 1.05)); boards(a, b, c, d, z, 'x', .55, tint=tint); cbox(a, b, c, d, zc, z)
    a, b, c, d = hole
    for q in ((a, b, c - .05, c), (a, b, d, d + .05), (a - .05, a, c - .05, d + .05), (b, b + .05, c - .05, d + .05)): box(*q, zc - .1, z + .012, WD, tint=1.3)


def posts_in(x, y, z0, z1, pitch, rail=1.32, skip=()):
    """dark posts, sill and rail on the inner side of the plaster: half sizes x, y"""
    for q in range(4):
        w, d = (x, y) if q % 2 == 0 else (y, x)
        with at((0, 0, 0), rz=90 * q):
            for a in np.linspace(-w, w, max(2, round(2 * w / pitch)) + 1): any(u < a < v for k, u, v in skip if k == q) or box(a - .07, a + .07, -d - .02, -d + .07, z0, z1, WD, tint=1.35, sides='trl' if 0 else 'trbl')
            for z, h in ((z0, .16), (z0 + rail - .12, .1), (z1 - .2, .2)):
                for u, v in gaps(-w, w, [(u, v, 0, 0) for k, u, v in skip if k == q]): box(u, v, -d - .02, -d + .05, z, z + h, WD, tint=1.35)
def keep_inside(cx, cy):
    WB = (1.15, .98, .86); fl = .1
    # ---- cellar in the stone, two levels
    for q in range(4):
        w, d = (cx, cy) if q % 2 == 0 else (cy, cx)
        with at((0, 0, 0), rz=90 * q):
            for a, b, c, e in ([(-w, w, fl, 8.75)] if q else [(-w, -1.25, fl, 2.75), (1.25, w, fl, 2.75), (-w, w, 2.75, 8.75)]): plane('stone_block', a, b, c, e, d, tint=.95, seg=1.2) if q != 0 else None
    for (x0, y0), (x1, y1), hs in (((-cx, -cy), (cx, -cy), 1), ((cx, -cy), (cx, cy), 0), ((cx, cy), (-cx, cy), 0), ((-cx, cy), (-cx, -cy), 0)):
        L = math.dist((x0, y0), (x1, y1)); d = A(x1 - x0, y1 - y0, 0) / L
        for a, b, c, e in ([(0, L, fl, 8.75)] if not hs else [(0, L / 2 - 1.25, fl, 2.75), (L / 2 + 1.25, L, fl, 2.75), (0, L, 2.75, 8.75)]):
            nx, nz = max(1, round((b - a) / .9)), max(1, round((e - c) / .9)); G = np.array([[A(x0, y0, z) + d * s for s in np.linspace(a, b, nx + 1)] for z in np.linspace(c, e, nz + 1)]); grid('stone_block', G, np.array([[(s, z) for s in np.linspace(a, b, nx + 1)] for z in np.linspace(c, e, nz + 1)]), flip=True, tint=(1.3, 1.16, 1.02))
    flat('stone_paving', -cx, cx, -cy, cy, fl, tint=(1.1, 1., .9)); cbox(-cx, cx, -12, cy, -.6, fl)
    hA, hB = (-2.5, -.05, cy - 1.05, cy), (.05, 2.5, -cy, -cy + 1.05); well_floor(-cx, cx, -cy, cy, 4.2, 4.5, hA); 
    for x in (-3., 0, 3.): log((x, -cy, 4.08), (x, cy, 4.08), .14, .0, 1.3); log((x, -cy, 8.5), (x, cy, 8.5), .15, .0, 1.3)
    for x in (-1.9, 1.9): pillar(x, .2, fl, 4.2); pillar(x, .2, 4.5, 8.7)
    stairs_open((-4.0, cy, fl), 3.9, .98, 4.4, 15); ramp(-4.0, -.1, cy - .98, cy, fl, 4.5)
    with at((4.0, -cy, 4.5), 180): stairs_open((0, 0, 0), 3.9, .98, 4.5, 15); ramp(0, 3.9, -.98, 0, 0, 4.5)
    for i, (x, y) in enumerate(((3.9, .6), (3.9, 1.5), (3.1, 3.0), (2.2, 3.1))): sakekeg((x, y, fl), .34, .62)
    for i, y in enumerate((-2.6, -1.7, -.8)): nagamochi((4.0, y, fl), 90, 1.0, .6, .6); nagamochi((4.0, y, fl + .6), 90, .9, .55, .5) if i < 2 else None
    [jar((-4.1 + .55 * i, -3.05, fl), .24, .62) for i in range(4)]; rock_sacks((-3.6, 1.4, fl)); andon((-1.9, -.4, fl), i=1); chochin((0, -2.3, 2.7), .15, .4, anchor_i=2)
    shelf((-cx + .1, 1.6, 4.5), -90 + 180, 2.2, .4, (0, .45, .9), 1.5, seed=3); [nagamochi((-cx + .4, -2.3 + 1.2 * i, 4.5), 90, 1.0, .55, .55) for i in range(2)]; [nagamochi((3.6, 2.4 - .75 * i, 4.5), 90) for i in range(3)]; [tub((-2.6 + .7 * i, 2.9, 4.5), .28, .42, lid=True) for i in range(1)]; andon((2.4, .9, 4.5), i=3)
    room((0, 0, 2.2), (cx + .1, cy + .1, 2.15), 1); room((0, 0, 6.6), (cx + .1, cy + .1, 2.15), 2)
    # ---- 1st storey: guard hall and armoury, z 9
    x1, y1 = 8.1, 7.1; hC = (-2.45, .1, -5.45, -4.4); boards(-x1, x1, -y1, -cy, F1, 'x', .55, tint=(1.05, .92, .8)); boards(-x1, x1, cy, y1, F1, 'x', .55, tint=(1.05, .92, .8)); boards(-x1, -cx, -cy, cy, F1, 'x', .55, tint=(1.05, .92, .8)); boards(cx, x1, -cy, cy, F1, 'x', .55, tint=(1.05, .92, .8)); well_floor(-cx, cx, -cy, cy, 8.75, F1, hB); cbox(-BX, BX, -BY, -cy, 8.6, F1); cbox(-BX, BX, cy, BY, 8.6, F1); cbox(-BX, -cx, -cy, cy, 8.6, F1); cbox(cx, BX, -cy, cy, 8.6, F1)
    zc = F2 - .3; well_floor(-x1, x1, -y1, y1, zc, F2, hC, tint=(1.05, .92, .8)) if 0 else None
    X2, Y2 = 6.4, 5.4
    for a, b, c, d in rects(-x1, x1, -y1, y1, hC): flat(WD, a, b, c, d, zc, down=True, tint=(1.35, 1.15, .98)); cbox(a, b, c, d, zc, F2)
    for a, b, c, d in rects(-X2, X2, -Y2, Y2, hC): boards(a, b, c, d, F2, 'x', .55, tint=(1.15, 1.0, .86))
    a, b, c, d = hC; [box(*q, zc - .1, F2 + .012, WD, tint=1.3) for q in ((a, b, c - .05, c), (a, b, d, d + .05), (a - .05, a, c - .05, d + .05), (b, b + .05, c - .05, d + .05))]
    for x in (-4.3, 0, 4.3):
        for y in (-2.4 if x else 9, 2.4): y < 8 and pillar(x, y, F1, zc, .19)
    for y in (-2.4, 2.4): log((-x1, y, zc - .32), (x1, y, zc - .32), .19, .02, 1.35)
    beams(-x1, x1, -y1, y1, zc - .1, 7, .11)
    with at((2.5, -4.42, F1), 180): stairs_open((0, .98, 0), 5.0, .98, 6., 20); ramp(0, 5., 0, .98, 0, 6.)
    posts_in(x1, y1, F1, zc, 1.95)
    for i in range(4): spears((-6.6 + 2.2 * i, y1 - .04, F1), 0, 6)
    for i, y in enumerate((-3.2, -1., 1.2)): armour((-7.4, y, F1), 90, i == 1)
    [nagamochi((7.6, -3 + 1.3 * i, F1), 90, 1.1, .55, .55) for i in range(4)]; tatami(1.6, 5.2, -.9, 1.8, F1 + .04); irori((3.4, .45, F1 + .1), 1., 1., 3.2); 
    for i, (x, y, r) in enumerate(((3.4, -.75, 180), (3.4, 1.65, 0), (2.1, .45, -90 + 180), (4.7, .45, -90))): zabuton((x, y, F1 + .04), 0, .55, 'fabric_indigo'); seat(i + 1, (x, y, F1 + .1), r, ('tea', 'tea', 'meal', 'meal')[i])
    goban((5.9, -3.2, F1), 20); [futon((-1.6 + 1.15 * i, 5.0, F1), 180, mat='fabric_indigo') for i in range(2)]; [anchor(f'anchor_bed_{i + 1}', (-1.6 + 1.15 * i, 5.0, F1 + .1), 180, use='futon') for i in range(3)]; byobu((-3.1, 5.3, F1), 90, 3, .55, 1.4)
    andon((1.4, 2.4, F1), i=4); andon((-6.4, -4.9, F1), i=5); chochin((0, 2.4, zc - .45), .2, .55, anchor_i=6); chochin((-5.6, 0, zc - .1), .2, .55, anchor_i=7); room((0, 0, (F1 + zc) / 2), (x1 + .15, y1 + .15, (zc - F1) / 2), 3)
    # ---- 2nd storey: the family, z 15
    zc = 20.1; X3, Y3 = 4.6, 3.6; hD = (.0, 2.55, 2.6, 3.6)
    for a, b, c, d in rects(-X2, X2, -Y2, Y2, hD): flat(WD, a, b, c, d, zc, down=True, tint=(1.7, 1.42, 1.15)); cbox(a, b, c, d, zc, F3)
    for a, b, c, d in rects(-X3, X3, -Y3, Y3, hD): boards(a, b, c, d, F3, 'x', .55, tint=(1.25, 1.05, .86))
    a, b, c, d = hD; [box(*q, zc - .1, F3 + .012, WD, tint=1.5) for q in ((a, b, c - .05, c), (a, b, d, d + .05), (a - .05, a, c - .05, d + .05), (b, b + .05, c - .05, d + .05))]
    for x, y in ((-3.6, -2.2), (3.6, -2.2), (-3.6, 2.2), (3.6, 2.2)): pillar(x, y, F2, zc, .14)
    [box(-X2, X2, y - .08, y + .08, zc - .26, zc, WD, tint=1.5) for y in (-2.2, 2.2)]; [box(x - .05, x + .05, -Y2, Y2, zc - .1, zc, WD, tint=1.6) for x in np.linspace(-X2 + .6, X2 - .6, 9)]
    stairs_open((-2.5, 3.6, F2), 5.0, .98, 6., 20); ramp(-2.5, 2.5, 2.62, 3.6, F2, F3)
    posts_in(X2, Y2, F2, zc, 1.85)
    tatami(-6.3, -.4, -3.6, 2.2, F2 + .05); tatami(1.1, 6.3, -3.6, 2.2, F2 + .05); low_table((-3.4, -.9, F2 + .05), 0, 1.5, .9)
    for i, (x, y, r) in enumerate(((-3.8, -1.75, 180), (-3.0, -1.75, 180), (-3.8, -.05, 0), (-3.0, -.05, 0))): zabuton((x, y, F2 + .05), 0, .55, 'fabric_kotatsu'); seat(i + 5, (x, y, F2 + .1), r, 'meal')
    [futon((3.0 + 1.2 * i, .9, F2 + .05), 180, mat=m, tint=t) for i, (m, t) in enumerate((('fabric_indigo', 1.5), ('fabric_kotatsu', 1.2), ('fabric_red', 1.)))]; [anchor(f'anchor_bed_{i + 3}', (3. + 1.2 * i, .9, F2 + .12), 180, use='futon') for i in range(3)]
    byobu((3.9, 2.55, F2 + .02), 0, 5, .6, 1.55); desk((4.6, -4.6, F2 + .05), 180); zabuton((4.6, -3.95, F2 + .05)); seat(9, (4.6, -3.95, F2 + .1), 0, 'reading'); desk((-5.0, -4.7, F2), 180); seat(10, (-5., -4.05, F2 + .05), 0, 'lesson')
    cabinet((-6.35, .9, F2), 90, 1.4); vase((-6.1, .9, F2 + .78), .3, twigs=4); scroll((-2.0, Y2 - .02, 17.6), 0, .5, 1.5, 'sun'); box(-5.6, -4.2, 4.7, 5.35, F2, F2 + .85, FLOOR, tint=(1.1, .6, .45), ch=.02, col=True); [candle((x, 4.95, F2 + .85)) for x in (-5.4, -4.4)]; lathe('metal_gold', [(.05, 0), (.03, .1), (.15, .16), (.16, .3), (.001, .32)], (-4.9, 5.05, F2 + .85), n=12); anchor('anchor_pray_1', (-4.9, 4.2, F2), 180, use='altar')
    andon((-1.0, -2.6, F2 + .05), i=8); andon((2.1, -.4, F2 + .05), i=9); chochin((-3.4, -.9, zc - .1), .2, .5, anchor_i=10); room((0, 0, (F2 + zc) / 2), (X2 + .15, Y2 + .15, (zc - F2) / 2), 4)
    # ---- top floor: the empty seat of the lord, z 21
    zc = 24.9; flat(WD, -X3, X3, -Y3, Y3, zc, down=True, tint=(1.9, 1.5, 1.1)); cbox(-bxo(), bxo(), -3.9, 3.9, zc, zc + .2); [box(-X3, X3, y - .035, y + .035, zc - .08, zc, 'metal_gold' if i % 3 == 0 else WD, tint=1.) for i, y in enumerate(np.linspace(-Y3 + .4, Y3 - .4, 7))]; [box(x - .035, x + .035, -Y3, Y3, zc - .085, zc, WD, tint=1.5) for x in np.linspace(-X3 + .5, X3 - .5, 9)]
    posts_in(X3, Y3, F3, zc, 1.6, .92, skip=((0, -1.1, 1.1), (3, -1.1, 1.1)))
    tatami(-3.4, 4.5, -2.4, 2.5, F3 + .05); box(2.7, 4.55, -1.5, 1.5, F3, F3 + .24, WD, tint=.7, ch=.02, col=True); tatami(2.75, 4.5, -1.45, 1.45, F3 + .28, 'fabric_red', 1.); armour((3.85, 0, F3 + .28), -90, True); byobu((4.35, 0, F3 + .26), 90 + 180, 4, .62, 1.8, 14); seat(11, (2.1, 0, F3 + .1), 90, 'dais'); zabuton((2.1, 0, F3 + .05), 0, .6, 'fabric_indigo')
    andon((2.3, 1.5, F3 + .05), i=11); andon((2.3, -1.5, F3 + .05), i=12); andon((-4.2, 2.3, F3), i=13); jar((3.9, 2.95, F3), .22, .5); sweep(WD, [(-3.6, 3.2, F3), (-3.6, 3.2, F3 + 1.2)], ring(.03, 6), tint=1.); beam((-3.9, 3.2, F3 + 1.2), (-3.3, 3.2, F3 + 1.2), .05, .05, tint=1.); anchor('anchor_pet_1', (-3.6, 3.2, F3 + 1.23), 0, use='perch')
    room((0, 0, (F3 + zc) / 2), (X3 + .15, Y3 + .15, (zc - F3) / 2), 5); anchor('anchor_chime_1', (0, -5.3, 24.3), 0, use='chime', note=10)
    for i, (x, y, r) in enumerate(((3., -4.5, 0), (-5.5, 1.8, -90))): anchor(f'anchor_stand_{i + 1}', (x, y, F3), r, use='balcony')
def bxo(): return 4.9
def ramp(x0, x1, y0, y1, z0, z1):
    """the lane beside the last step stays closed below"""
    return None
def rock_sacks(o):
    with at(o):
        for i, (x, y, z, r) in enumerate(((0, 0, 0, 0), (0, .55, 0, 5), (0, .27, .36, -4), (.8, .1, 0, 90))):
            with at((x, y, z), rz=r): sweep('straw', [(-.42, 0, .19), (-.36, 0, .19), (0, 0, .2), (.36, 0, .19), (.42, 0, .19)], ring(1, 10), scale=[.1, .19, .215, .19, .1], tint=(1., .92, .8)); [sweep('straw', [(a, .215 * math.cos(q), .2 + .215 * math.sin(q)) for q in np.linspace(0, 6.283, 11)], ring(.014, 4), tint=.6) for a in (-.22, .22)]
        cbox(-.42, 1.0, -.2, .75, 0, .5)


# ------------------------------------------------------------------------------------------------ gate, turret, stair
def castle_gate_a():
    px, pz, d = 2.1, 3.8, 2.0; W = 5.6
    for sg in (-1, 1):       # side towers of stone and plaster
        with at((sg * (px + .55 + (W - px - .55) / 2), 0, 0)):
            hw = (W - px - .55) / 2; b = Batter(2.2, .45, 1.3); zs = courses(2.2, 14, .62, .5)
            for q in range(4):
                w, dd = (hw, d) if q % 2 == 0 else (d, hw)
                with at((0, 0, 0), rz=90 * q):
                    with at((0, -dd, 0)): ishi(lambda z: -w - b(z), lambda z: w + b(z), b, zs, 7 + q, True, True, w=(.6, 1.1), snow=.1)
                    with at((w, -dd, 0)): quoins(b, zs, seed=q)
            box(-hw, hw, -d, d, 1.9, 2.2, ROCK, ch=0, tint=.6); cprism([(-hw - .4, -d - .4, -.6), (hw + .4, -d - .4, -.6), (hw + .4, d + .4, -.6), (-hw - .4, d + .4, -.6)], [(-hw, -d, 2.2), (hw, -d, 2.2), (hw, d, 2.2), (-hw, d, 2.2)])
            for q in range(4):
                w, dd = (hw, d) if q % 2 == 0 else (d, hw)
                with at((0, 0, 0), rz=90 * q): wall(-w, w, 2.18, 4.3, -dd + .1, .2, PWH, None, tint=CASTLE, col=False); planks(-w, w, 2.2, 3.1, -dd + .1, .24, .04, tint=(.8, .78, .78), battens=True); loaf([(-w + .05, -dd + .05, 3.12), (w - .05, -dd + .05, 3.12)], .07, .05, seed=q, over=.01); q % 2 == 0 and [sama(x, 3.6, -dd + .1, k) for k, x in enumerate((-.7, .7))]
            cbox(-hw, hw, -d, d, 2.2, 4.4); cweld(2.2); fill(hw, d, -.3, 4.2)      # flush with the plinth
    for y in (-d + .1, d - .1):     # massive posts with iron, lintel
        for sg in (-1, 1): x = sg * (px + .32); box(x - .3, x + .3, y - .3, y + .3, -.05, pz + .05, WD, tint=1.05, ch=.04, col=True); box(x - .4, x + .4, y - .4, y + .4, -.6, .12, ROCK, ch=.05, tint=GREY * .8); S.lod or [box(x - .315, x + .315, y - .315, y + .315, z, z + .16, 'metal_dark', ch=.006) for z in (.3, 1.9, 3.3)]; studs([x - .18, x + .18], [.38, 1.98, 3.38], y - .315, .045)
        box(-px - .85, px + .85, y - .28, y + .28, pz, pz + .62, WD, tint=1.15, ch=.04, col=True); studs(np.linspace(-px, px, 7), [pz + .31], y - .28, .07, 'metal_gold')
    box(-px - .1, px + .1, -d - .3, d + .3, -.5, .06, 'stone_paving', ch=.02, col=True)
    for sg in (-1, 1):       # open leaves folded against the passage
        with at((sg * (px - .02), -d + .45, 0), rz=90 * sg):
            a, b = (0, 2.05) if sg > 0 else (-2.05, 0); planks(a, b, .12, pz - .06, 0, .3, .07, tint=1.15); planks(a, b, .12, pz - .06, .0, .3, .02, tint=1.1, back=True); S.lod or [box(a, b, -.09, -.065, z - .07, z + .07, 'metal_dark', ch=.005) for z in (.5, 1.5, 2.5, 3.4)]; studs(np.linspace(a + .2, b - .2, 5), (.5, 1.5, 2.5, 3.4), -.09, .04); cbox(a, b, -.09, .06, .1, pz)
    if not S.lod: flat(WD, -px - .4, px + .4, -d, d, pz + .5, down=True, tint=1.3); [box(-px - .5, px + .5, y - .1, y + .1, pz + .25, pz + .5, WD, tint=1.25) for y in np.linspace(-d + .7, d - .7, 4)]
    # storey above
    z0 = 4.4; cbox(-W - .3, W + .3, -d - .35, d + .35, z0, 7.1); storey(W + .3, d + .35, z0, 7.0, {0: [(x - .8, x + .8, 5.25, 6.25) for x in (-4.2, -1.45, 1.45, 4.2)], 2: [(x - .8, x + .8, 5.25, 6.25) for x in (-3.2, 0, 3.2)]}, inn=None); flat(PWH, -W - .3, W + .3, -d - .35, d + .35, z0, down=True, tint=.8)
    eave_block(W + .3, d + .35, 6.3, .25, .16)
    for q, w_, d_ in ((0, W + .3, d + .35), (1, d + .35, W + .3), (2, W + .3, d + .35), (3, d + .35, W + .3)):      # boarded walk on the beam ends all around: drip roof, and the standing place of a climber
        with at((0, 0, 0), rz=90 * q):
            o = .66; n = 3 if not S.lod else 1
            for k in range(n): a = -d_ - o + o * k / n; box(-w_ - o, w_ + o, a + .008, a + o / n - .008, z0 - .03, z0 + .06 - .012 * (k % 2), WD, tint=1.05 + .12 * (k % 2), ch=.012)
            cbox(-w_ - o, w_ + o, -d_ - o, -d_ + .02, z0 - .03, z0 + .06)
            if not S.lod: [box(x - .08, x + .08, -d_ - o + .06, -d_ + .3, z0 - .2, z0 - .03, WD, tint=1.2, cap_mat=PWH) for x in np.linspace(-w_ - .2, w_ + .2, 13 if q % 2 == 0 else 6)]; [loaf([(x0_, -d_ - .4, z0 + .06), ((x0_ + x1_) / 2, -d_ - .36, z0 + .06), (x1_, -d_ - .4, z0 + .06)], .2, .07, seed=q + 3 + int(x0_), over=.01) for x0_, x1_ in ((-w_ - .45, -w_ * .25), (w_ * .1, w_ + .4))]
    with pitch(.33), coarse(): irimoya_roof((0, 0, 0), 0, W + 1.35, d + 1.4, 6.55, 2.35, 1.5, over=1.05, verge=.4, k=.3, lift=.38, seed=31, wall=PWH, raf=.32, oni=1.)
    S.lod or [chochin((x, -d - .5, 3.75), .2, .56, (1, .8, .55), anchor_i=i + 1) for i, x in enumerate((-px - .32, px + .32))]
    [anchor(f'anchor_stand_{i + 1}', (x, -d - 1.2, .0), 0, use='gate') for i, x in enumerate((-px - .6, px + .6))]


def castle_turret_a():
    b = Batter(1.0, .3, 1.2); zs = courses(1.0, 6, .55, .45); h1, h2 = 2.75, 2.05
    tower(h1 + .15, h1 + .15, b, zs, seed=5, w=(.6, 1.1), snow=.1); cprism([(-3.2, -3.2, -.6), (3.2, -3.2, -.6), (3.2, 3.2, -.6), (-3.2, 3.2, -.6)], [(-2.9, -2.9, 1.0), (2.9, -2.9, 1.0), (2.9, 2.9, 1.0), (-2.9, 2.9, 1.0)]); flat(ROCK, -2.9, 2.9, -2.9, 2.9, .98, tint=.9)
    storey(h1, h1, 1.0, 4.84, {q: [(-1.5, -.4, 2.5, 3.6), (.4, 1.5, 2.5, 3.6)] for q in range(4)}, inn=None, board=1.0, loop=0); cbox(-h1 - .15, h1 + .15, -h1 - .15, h1 + .15, 1., 5.1); cweld(1.); eave_block(h1, h1, 4.05, .3, .15)
    with pitch(.32): skirt(h1 + 1.05, h1 + 1.05, 4.3, 1.75, 1.05, seed=15, lift=.28, T=.2, over=1.05, raf=.33)
    with coarse(): storey(h2, h2, 5.2, 7.9, {0: [(-1.3, 1.3, 6.1, 7.1)], 1: [(-.8, .8, 6.1, 7.1)], 3: [(-.8, .8, 6.1, 7.1)], 2: [(-1.3, 1.3, 6.1, 7.1)]}, inn=None); cbox(-h2, h2, -h2, h2, 5.2, 8.1); eave_block(h2, h2, 7.05, .25, .13)
    with pitch(.32), coarse(): irimoya_roof((0, 0, 0), 0, h2 + 1.1, h2 + 1.0, 7.3, 2.0, 1.15, over=1., verge=.3, k=.3, lift=.3, seed=25, wall=PWH, raf=.33, oni=.8, lr=1.8)
    S.lod or lamp(1, (0, -h2 - .7, 6.6), 7, .5)


def castle_stair_a():
    n, W, L, H = 48, 2.6, 28.8, 12.; run, r = L / n, H / n; y0 = -14.4; hz = lambda y: np.clip((np.asarray(y) - y0) / L, 0, 1) * H; o = 1.15
    if S.lod: V = [(-W, y0, 0), (W, y0, 0), (W, -y0, H), (-W, -y0, H)]; grid('stone_paving', np.array([V[:2], V[3:1:-1]], float), tint=.95)
    else:
        for i in range(n):
            g = rnd('cs', i); x = -W; y = y0 + i * run; z = (i + 1) * r
            while x < W - .02: q = .9 + .8 * g.random(); q = W - x if W - x - q < .7 else q; box(x + .008, x + q - .008, y - .02 - .02 * g.random(), y + run + .06, z - r - .1, z - .012 * g.random(), ROCK, ch=.03, tint=GREY * (.72 + .4 * g.random()), sides='trbl', caps=(1, 1)); x += q
            if i % 2 == 0: k = 1 if g.random() < .5 else -1; mound(*sorted((k * W, k * (W - .5 - .5 * g.random()))), y + .06, y + run - .03, z, .08, i, over=0)
            i % 3 == 1 and mound(*sorted((-k0(i) * W, -k0(i) * (W - .7))), y + .04, y + run - .03, z, .07, i, over=0)
    for i in range(12): a, b = i * 4, i * 4 + 4; cprism([(-W, y0 + a * run, -.6), (W, y0 + a * run, -.6), (W, y0 + b * run, -.6), (-W, y0 + b * run, -.6)], [(-W, y0 + a * run, a * r + .06), (W, y0 + a * run, a * r + .06), (W, y0 + b * run, b * r + .03), (-W, y0 + b * run, b * r + .03)])
    # battered flanks with a coping that climbs along
    for sg in (-1, 1):
        b = Batter(12.6, .0, 1.); zs = courses(12.6, 8, .7, .6)
        with at((sg * (W + o), 0, 0), rz=90 * sg):
            tp = (lambda x: hz(x) + .55) if sg > 0 else (lambda x: hz(-x) + .55); ishi(-14.4, 14.4, Batter(12.6, 0, 1.), zs, 50 + sg, top=tp, w=(.9, 1.7), snow=.08)
            s_ = 1 if sg > 0 else -1; grid(ROCK, np.array([[(s_ * -14.4, .08, -.6), (s_ * 14.4, .08, -.6)][::s_], [(s_ * -14.4, .08, .55), (s_ * 14.4, .08, 12.55)][::s_]], float), tint=.45)
        xi, xo = sg * W, sg * (W + o)
        for i in range(24 if not S.lod else 1):       # coping stones
            m = 24 if not S.lod else 1; ya, yb = -14.4 + 28.8 * i / m, -14.4 + 28.8 * (i + 1) / m; g = rnd('cop', i, sg); beam(((xi + xo) / 2 + sg * .03, ya + .01, float(hz(ya)) + .42), ((xi + xo) / 2 + sg * .03, yb - .01, float(hz(yb)) + .42), o + .16, .46, ROCK, ch=.06, tint=GREY * (.72 + .35 * g.random()))
        P = np.stack([np.full(13, (xi + xo) / 2), np.linspace(-14.2, 14.2, 13), hz(np.linspace(-14.2, 14.2, 13)) + .66], 1); loaf(P, o * .86, .16, seed=sg, over=.02)
        cprism([(min(xi, xo), -14.4, -.6), (max(xi, xo), -14.4, -.6), (max(xi, xo), 14.4, -.6), (min(xi, xo), 14.4, -.6)], [(min(xi, xo), -14.4, .74), (max(xi, xo), -14.4, .74), (max(xi, xo), 14.4, 12.74), (min(xi, xo), 14.4, 12.74)])
        y_ = np.linspace(-14.4, 14.4, 9); a, b = [np.stack([np.full(9, xi + sg * .015), y_, hz(y_) + k], 1) for k in (-.4, .3)]; S.lod or grid(ROCK, np.stack([a, b]), np.stack([np.stack([y_, 0 * y_], -1), np.stack([y_, 0 * y_ + .7], -1)]), flip=sg < 0, tint=GREY * .6)
def k0(i): return 1 if rnd('cs', i).random() < .5 else -1


ASSETS = {'ishigaki_a': (ishigaki_a, 2), 'ishigaki_b': (ishigaki_b, 2), 'ishigaki_corner': (ishigaki_corner, 2), 'castle_wall_a': (castle_wall_a, 2), 'castle_turret_a': (castle_turret_a, 2), 'castle_gate_a': (castle_gate_a, 2), 'castle_stair_a': (castle_stair_a, 2), 'castle_keep_a': (castle_keep_a, 3)}
