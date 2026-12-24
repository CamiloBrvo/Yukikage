"""Training dojo of Yukimori -> public/models/dojo.glb (dojo_a and the fixed pieces of its yard) and public/models/dojo_props.glb (what the training uses).
blender -b --factory-startup -P blender/dojo.py -- [building] [yard] [props] [--publish]     parts are cached as .blend in $DOJO_TMP; --publish writes the GLBs (to $DOJO_TMP, move them after check-assets)
Blender space: front = -Y, right (seen from the yard) = +X. Plan, anchors and names: docs/DOJO.md"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time
import numpy as np
import common as C, dojo_tex as T
from arch_landmarks_kit import *
from arch_landmarks_hall import rope, candle

C.SHARED['cloth_dojo'] = ('ffffff', 1); C.SHARED['skin_dojo_floor'] = ('ffffff', 4)
WD, WL, FLOOR, PW, SN, ST, MG, AT, SH, GP, STR = 'wood_dark', 'wood_light', 'skin_dojo_floor', 'plaster_white', 'snow_cap', 'stone_block', 'metal_gold', 'cloth_dojo', 'shoji', 'glow_paper', 'straw'
IVORY, WALL, DARK, STONE, TILE = paint('d8c49a'), (.97, .95, .90), (.62, .58, .55), (.80, .84, .92), (.9, .95, 1.)
def hexc(h): return np.array(C.lin(h))                 # tint of the white weave cell
RED, INDIGO, PURPLE, CREAM, BLACK = hexc('a5261c'), hexc('2b4066'), hexc('4b3560'), hexc('e2d6ba'), hexc('1e1c20')

# ------------------------------------------------------------------ atlas pieces
def cuv(cell, a, b):
    """a, b in 0..1 (b up) -> uv of the atlas in Blender (v up)"""
    x, y, w, h = T.CELL[cell]; p = 1.5; return np.stack([(x + p + np.asarray(a, float) * (w - 2 * p)) / T.W, 1 - (y + p + (1 - np.asarray(b, float)) * (h - 2 * p)) / T.H], -1)
def card(k, cell, c, n, w, h, up=UP, tint=None, sub=(1, 1), part=(0, 0, 1, 1), bend=None):
    """flat picture facing n, centre c"""
    n = unit(np.asarray(n, float)); S = unit(np.cross(up, n)); Tt = np.cross(n, S); a, b = np.meshgrid(np.linspace(0, 1, sub[0] + 1), np.linspace(0, 1, sub[1] + 1), indexing='ij'); P = np.asarray(c, float) + ((a - .5) * w)[..., None] * S + ((b - .5) * h)[..., None] * Tt
    if bend is not None: P = P + bend(a, b)[..., None] * n
    k.grid(AT, P, cuv(cell, part[0] + a * (part[2] - part[0]), part[1] + b * (part[3] - part[1])), tint)
def dry(k, mats=(WD,), up=.35, tint=1.):
    """turns the upper faces of these materials into the atlas plank, on which the game lays no snow dust (a dusted beam looks like a painted white stripe)"""
    for mat in mats:
        d = k.m.get(mat)
        if not d: continue
        v, c, uv = np.concatenate(d['v']), np.concatenate(d['c']), np.concatenate(d['uv']); F, U, i = [], [], 0; top = []
        for f in d['f']:
            q = v[list(f)]; n = np.zeros(3)
            for j in range(1, len(f) - 1): n += np.cross(q[j] - q[0], q[j + 1] - q[0])
            (top.append((f, unit(n))) if n[2] > up * np.linalg.norm(n) else (F.append(f), U.append(uv[i:i + len(f)]))); i += len(f)
        d['f'] = F; d['uv'] = [np.concatenate(U)] if U else [np.zeros((0, 2))]; K = k.M; k.M = np.eye(4); j0 = k.jit; k.jit = 0
        for f, n in top:
            q = v[list(f)]; e = np.roll(q, -1, 0) - q; L = np.linalg.norm(e, axis=1); a = e[int(L.argmax())] / L.max(); b = np.cross(n, a); s, t = (q - q[0]) @ a, (q - q[0]) @ b; s -= s.min(); t -= t.min(); o = k.rng.random(); k.add('skin_dojo_straw', q, [tuple(range(len(f)))], cuv('plank', np.clip(o * .5 + t / .5, 0, 1), np.clip(s / max(.9, s.max()), 0, 1)), c[list(f)] * tint, closed=False)
        k.M = K; k.jit = j0
def snowdome(k, c, r, t, seg=12): seg = seg if not k.q else 6; k.lathe(SN, [(r * .94, -.012), (r * 1.06, .012), (r * 1.02, t * .45), (r * .80, t * .80), (r * .42, t * .98), (0, t)], c, seg)
def disc(k, cell, c, n, r, seg=20, tint=None, dome=0., up=UP):
    n = unit(np.asarray(n, float)); S = unit(np.cross(up, n)) if abs(np.dot(up, n)) < .99 else V(1, 0, 0); Tt = np.cross(n, S); t = np.arange(seg) * 2 * math.pi / seg; c = np.asarray(c, float); v = [c + n * dome] + [c + r * (math.cos(a) * S + math.sin(a) * Tt) for a in t]; F = [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)]; uv = cuv(cell, [.5] + [.5 + .498 * math.cos(a) for a in t], [.5] + [.5 + .498 * math.sin(a) for a in t]); k.add(AT, v, F, uv[np.array(F).ravel()], tint, closed=False)
def cloth(k, P, tint, sc=1., cell='weave'):
    """grid of points in woven cloth of any colour (sc = metres per cell)"""
    P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; u, v = np.minimum(u / max(sc, u[-1]), 1), np.minimum(v / max(sc, v[-1]), 1); A, B = np.meshgrid(u, v, indexing='ij'); k.grid(AT, P, cuv(cell, A, B), tint)
def cushion(k, c, w, d, h, tint, rz=0, n=6, sag=.0):
    n = n if not k.q else 2; a = np.linspace(-1, 1, n + 1); a = np.sign(a) * np.abs(a) ** .7; X, Y = np.meshgrid(a, a, indexing='ij'); e = np.clip((1 - X ** 6) * (1 - Y ** 6), 0, 1) ** .5; R = rotz(rz)[:3, :3]; pin = 1 - .05 * (1 - np.abs(X)) * 0
    for g in (1, -1): Z = h * .5 + g * h * .5 * e - (sag * np.exp(-(X ** 2 + Y ** 2) * 3) if g > 0 else 0); P = np.stack([X * w / 2 * pin, Y * d / 2 * pin, Z], -1) @ R.T + np.asarray(c, float); cloth(k, P if g > 0 else P[::-1], tint, .8)
def lames(k, arc, z0, z1, rows, cell='lame', flare=.0, lap=.012, tint=None, rep=1.):
    """rows of laced scales hanging along an open or closed curve arc (n, 2) from z1 (top) to z0; flare = how far the bottom stands out"""
    arc = np.asarray(arc, float); d = np.gradient(arc, axis=0); nr = np.stack([d[:, 1], -d[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-9; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arc, axis=0), axis=1))]; rows = rows if not k.q else max(1, rows // 2); h = (z1 - z0) / rows; al = np.clip(s / s[-1], 0, 1)
    for i in range(rows):
        za, zb = z1 - i * h, z1 - (i + 1) * h - h * .18; fa, fb = flare * i / rows, flare * (i + 1) / rows + lap; P = np.stack([np.c_[arc + nr * f, np.full(len(arc), z)] for f, z in ((fb, zb), (fa, za))]); uv = np.stack([cuv(cell, al, np.full(len(al), b)) for b in (0, 1)]); k.grid(AT, P, uv, tint, flip=True)
def atrect(k, c, size, tint, **kw):
    """box in woven cloth or lacquer (colour from the tint)"""
    c, h = np.asarray(c, float), np.asarray(size, float) / 2
    for ax in range(3):
        for g in (-1, 1): n = np.zeros(3); n[ax] = g; i, j = [(1, 2), (0, 2), (0, 1)][ax]; card(k, 'weave', c + n * h[ax], n, 2 * h[i], 2 * h[j], up=UP if ax < 2 else V(0, 1, 0), tint=tint, part=(.1, .1, .5, .5))

# ------------------------------------------------------------------ measures
X, Y, FL, HD = 7.5, 6.0, .78, 3.10; VX, VY = X + 1.42, Y + 1.42; WT = 5.06; W = .24
PX, PY = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5], [-6, -4.5, -1.5, 1.5, 4.5, 6]
SIDES = {'F': (0, Y, PX), 'R': (90, X, PY), 'B': (180, Y, PX), 'L': (270, X, PY)}
ROOF = Roof('irimoya', X + 2.42, Y + 2.42, ze=4.80, s0=.40, s1=.028, lift=.50, L=2.6, p=3., ext=.16, Gv=6.5, under=.22, ov=2.32)
TB = 5.10                                                                     # underside of the tie beams
SILL, WTOP = FL + .78, FL + 2.42

class side:
    """local frame of one side: x to the right seen from outside, wall plane at y = -w"""
    def __init__(s, k, n): s.k = k; s.a, s.w, s.p = SIDES[n]
    def __enter__(s): s.keep = s.k.M; s.k.M = s.keep @ rotz(s.a); return s
    def __exit__(s, *a): s.k.M = s.keep

def paper(k, c, w, h):
    """sheet of paper seen from both sides, in even tone: the map is stretched over the sheet, so that its fibres and stains do not show as blotches"""
    n = V(0, 1, 0); c = np.asarray(c, float); a, b = np.meshgrid(np.linspace(-.5, .5, 2), np.linspace(-.5, .5, 2), indexing='ij'); uv = np.stack([.31 + a * .02, .37 + b * .02], -1)
    for g in (-1, 1): k.grid(SH, c + n * g * .004 + (a * w)[..., None] * V(1, 0, 0) + (b * h)[..., None] * UP, uv, flip=g > 0)
def lattice(k, a, b, c, d, y, nx, nz, w=.018, t=.013):
    """fine bars on the room side of a sheet whose face lies at y; they stand t proud"""
    for i in range(1, nx): q = a + (b - a) * i / nx; k.beam(WD, (q, y + t / 2, c), (q, y + t / 2, d), w, t, bev=0, up=V(0, 1, 0), caps=(0, 0))
    for i in range(1, nz): q = c + (d - c) * i / nz; k.beam(WD, (a, y + t / 2 - .001, q), (b, y + t / 2 - .001, q), t, w, bev=0, caps=(0, 0))

def panel(k, w=1.5, h=HD - FL, kick=.62, y=0., x=0., z=0., both=True):
    """sliding leaf: dark frame, boarded foot, paper behind a fine lattice"""
    fr, t = .07, .045; y0 = y
    for g in (-1, 1): k.beam(WD, (x + g * (w / 2 - fr / 2), y0, z), (x + g * (w / 2 - fr / 2), y0, z + h), fr, t, bev=.006, up=V(0, 1, 0))
    for zz, hh in ((z + .05, .10), (z + kick, .07), (z + h - .04, .08)): k.beam(WD, (x - w / 2 + fr, y0, zz), (x + w / 2 - fr, y0, zz), t, hh, bev=.006, caps=(0, 0))
    k.box(WD, (x, y0, z + kick / 2 + .02), (w - 2 * fr + .02, .018, kick - .06), tint=(.8, .74, .7), faces='yY'); a, b, c, d = x - w / 2 + fr, x + w / 2 - fr, z + kick + .035, z + h - .08; paper(k, (x, y0 + .004, (c + d) / 2), b - a + .02, d - c + .02)
    if k.q: return
    lattice(k, a, b, c, d, y0 + .008, 6, 8)
    for i in range(1, 5): q = a + (b - a) * i / 5; k.beam(WD, (q, y0 + .010, z + .1), (q, y0 + .010, z + kick - .035), .022, .018, bev=0, up=V(0, 1, 0), caps=(0, 0))
    for i in range(1, 6): q = a + (b - a) * i / 6; k.beam(WD, (q, y0 - .008, c), (q, y0 - .008, d), .016, .022, bev=0, up=V(0, 1, 0), caps=(0, 0))
    for i in range(1, 8): q = c + (d - c) * i / 8; k.beam(WD, (a, y0 - .010, q), (b, y0 - .010, q), .020, .014, bev=0, caps=(0, 0))
    for i in range(1, 5): q = a + (b - a) * i / 5; k.beam(WD, (q, y0 - .010, z + .1), (q, y0 - .010, z + kick - .035), .022, .018, bev=0, up=V(0, 1, 0), caps=(0, 0))
    k.lathe(MG, [(.034, 0), (.036, .006), (.026, .008), (.024, .002), (0, .002)], (x + w / 2 - fr / 2 if x >= 0 else x - w / 2 + fr / 2, y0 - t / 2, z + .95), 10, (.55, .48, .4), ax=(0, -1, 0))

def planks(k, x0, x1, z0, z1, y, n=None, mat=WD, tint=(.9, .85, .8), th=.03, face=-1):
    """upright boards with battens on the joints"""
    if k.q: k.box(mat, ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, th, z1 - z0), tint=tint, faces='yY'); return
    n = n or max(2, round((x1 - x0) / .27)); w = (x1 - x0) / n
    for i in range(n): k.beam(mat, (x0 + w * (i + .5), y, z0), (x0 + w * (i + .5), y, z1), w, th, bev=0, up=V(0, 1, 0), tint=np.asarray(tint) * k.rng.uniform(.82, 1.05), caps=(0, 0), cuts=1)
    for i in range(1, n): k.beam(mat, (x0 + w * i, y + face * (th / 2 + .008), z0), (x0 + w * i, y + face * (th / 2 + .008), z1), .034, .018, bev=0, up=V(0, 1, 0), tint=tint, caps=(0, 0))

def window(k, x0, x1, z0, z1, pitch=.215, b=.075, broken=False):
    """open lattice of strong bars: the low sun draws them on the floor. One bar is broken (LOOK: wear)"""
    n = round((x1 - x0) / pitch) if not k.q else 6
    for i in range(1, n): x = x0 + (x1 - x0) * i / n; k.beam(WD, (x, -.0, z0), (x, -.0, z1), b if not k.q else .09, b, bev=.006, up=V(0, 1, 0), caps=(0, 0)) if (i, broken) != (6, True) else k.beam(WD, (x, 0, z0), (x + .012, 0, z0 + (z1 - z0) * .36), b, b, bev=.006, up=V(0, 1, 0))
    for z in (z0 + (z1 - z0) * .33, z0 + (z1 - z0) * .67): k.beam(WD, (x0, .0, z), (x1, .0, z), .03, .045, bev=0, caps=(0, 0))
    for z, h in ((z0, .11), (z1, .11)): k.beam(WD, (x0 - .02, 0, z), (x1 + .02, 0, z), W * .92, h)
    k.beam(WD, (x0 - .1, -.17, z0 + .02), (x1 + .1, -.17, z0 + .02), .16, .05)

def bay(k, n, x0, x1, kind):
    """fills the space between two posts of a side"""
    with side(k, n) as s:
        k.M = k.M @ move(0, -s.w); a, b = x0 + W / 2, x1 - W / 2; m, w = (a + b) / 2, b - a; H = lambda z0, z1, t=WALL: k.box(PW, (m, 0, (z0 + z1) / 2), (w, .14, z1 - z0), sub=.6, tint=t, faces='yY')
        H(HD + .86, WT - .1)                                                    # plaster under the plate, everywhere
        if n in 'FL' and abs(m) < 4.5:                                          # transom lattice over the doors
            k.box(WD, (m, 0, HD + .155), (w, .11, .15), faces='yYzZ')
            paper(k, (m, .015, HD + .47), w, .56)
            if not k.q:
                lattice(k, a, b, HD + .19, HD + .76, .019, 12, 3)
                for i in range(1, 14): k.beam(WD, (a + w * i / 14, -.012, HD + .19), (a + w * i / 14, -.012, HD + .75), .02, .03, bev=0, up=V(0, 1, 0), caps=(0, 0))
                for z in (HD + .38, HD + .56): k.beam(WD, (a, -.014, z), (b, -.014, z), .03, .02, bev=0, caps=(0, 0))
        else: H(HD + .12, HD + .80)
        if kind == 'open': return
        if kind == 'panel': [panel(k, w / 2 + .03, x=m + g * w / 4, y=.04, z=FL) for g in (-1, 1)]; return
        planks(k, a, b, FL + .1, SILL - .05, -.07); k.box(WL, (m, .085, (FL + SILL) / 2 + .04), (w, .02, SILL - FL - .14), sub=.8, tint=(.55, .47, .42), faces='yY')
        if not k.q: [k.beam(WD, (a + w * i / 4, .10, FL + .1), (a + w * i / 4, .10, SILL - .05), .05, .02, bev=0, up=V(0, 1, 0), caps=(0, 0)) for i in range(1, 4)]
        k.beam(WD, (a, 0, SILL), (b, 0, SILL), W * .8, .10)
        if kind == 'window': k.box(PW, (m, 0, (WTOP + HD) / 2), (w, .14, HD - WTOP + .02), sub=.6, tint=WALL, faces='yY'); window(k, a + .02, b - .02, SILL, WTOP, broken=n == 'F' and a > 0)
        else: H(SILL + .05, HD)

BAYS = [('F', -7.5, -4.5, 'window'), ('F', -4.5, -1.5, 'half'), ('F', -1.5, 1.5, 'open'), ('F', 1.5, 4.5, 'half'), ('F', 4.5, 7.5, 'window'), ('R', -6, -4.5, 'wall'), ('R', -4.5, -1.5, 'window'), ('R', -1.5, 1.5, 'wall'), ('R', 1.5, 4.5, 'window'), ('R', 4.5, 6, 'wall'),
        ('B', -7.5, -4.5, 'window'), ('B', -4.5, -1.5, 'window'), ('B', -1.5, 1.5, 'wall'), ('B', 1.5, 4.5, 'window'), ('B', 4.5, 7.5, 'window'), ('L', -6, -4.5, 'wall'), ('L', -4.5, -1.5, 'half'), ('L', -1.5, 1.5, 'open'), ('L', 1.5, 4.5, 'half'), ('L', 4.5, 6, 'wall')]
# doors: name, side, x of the leaf, track, slide, pair. The leaf of the middle bay slides in front of the fixed panel beside it; the outer leaf slides behind it
YA, YB = -.240, -.175
DOORS = [('door_1', 'F', -.75, YA, -1.5, 'door_2'), ('door_2', 'F', .75, YA, 1.5, 'door_1'), ('door_3', 'F', -3.69, YB, 1.38, None), ('door_4', 'F', 3.69, YB, -1.38, None), ('door_5', 'L', -.75, YA, -1.5, 'door_6'), ('door_6', 'L', .75, YA, 1.5, 'door_5'), ('door_7', 'L', -3.69, YB, 1.38, None), ('door_8', 'L', 3.69, YB, -1.38, None)]

def frame(k):
    hi = not k.q
    for n, (a, w, ps) in SIDES.items():
        L = ps[-1]
        with side(k, n):
            for i, x in enumerate(ps[:-1] if n in 'FRBL' else ps):
                k.beam(WD, (x, -w, FL - .55), (x, -w, WT), W, W, bev=.022, up=V(0, 1, 0), cuts=5 if hi else 0)
                if hi and n in 'FL': k.box(MG, (x, -w - W / 2 - .003, HD + .90), (.12, .012, .12), bev=.004, tint=(.55, .48, .40)); 
            for z, h, d in ((FL + .06, .16, W * .84), (HD + .06, .13, W * .84), (HD + .81, .10, W * .84)): k.beam(WD, (-L, -w, z), (L, -w, z), d, h, cuts=6 if hi else 0)
            k.beam(WD, (-L - .16, -w - W / 2 - .012, HD + .90), (L + .16, -w - W / 2 - .012, HD + .90), .05, .15, cuts=6 if hi else 0); k.beam(WD, (-L, -w + W / 2 + .012, HD + .90), (L, -w + W / 2 + .012, HD + .90), .05, .15, cuts=6 if hi else 0)
            k.beam(WD, (-L - .42, -w, WT + .02), (L + .42, -w, WT + .02), .26, .26, bev=.02, cuts=6 if hi else 0, end=(PW, PW), endt=IVORY)
            if n in 'FL':                                                      # tracks of the doors, below and above
                for g in (-1, 1):                                               # stops: no daylight between a closed leaf and its post, nor between the two leaves of a side bay
                    k.beam(WD, (g * 4.475, -w - .162, FL), (g * 4.475, -w - .162, HD), .07, .10, bev=0, up=V(0, 1, 0), caps=(0, 0)); k.beam(WD, (g * 1.5, -w - .164, FL), (g * 1.5, -w - .164, HD), .08, .096, bev=0, up=V(0, 1, 0), caps=(0, 0)); k.beam(WD, (g * 2.985, -w - .131, FL + .036), (g * 2.985, -w - .131, HD), .05, .030, bev=0, up=V(0, 1, 0), caps=(0, 0))
                for z, h in ((FL + .018, .036), (HD + .02, .10)): k.beam(WD, (-4.55, -w - .195, z), (4.55, -w - .195, z), .20, h, bev=.006, tint=(.95, .9, .86), cuts=3 if hi else 0)
    # boat brackets on every post and the eave purlin they carry
    if hi:
        br = k.sub(); br.jit = .04; arm(br, WD, (0, 0, 0), .95, .14, .13, V(1, 0, 0), None, PW, IVORY); arm(br, WD, (0, 0, 0), .62, .14, .13, V(0, -1, 0), None, PW, IVORY, half=True); br.frustum(WD, (0, -.50, .14), .12, .17, .07); arm(br, WD, (0, -.50, .20), .8, .11, .11, V(1, 0, 0), None, PW, IVORY)
        for n, (a, w, ps) in SIDES.items():
            for x in ps[1:-1] if n in 'RL' else ps: k.merge(br, rotz(a) @ move(x, -w - .02, WT - .19))
    for n, (a, w, ps) in SIDES.items():
        with side(k, n): L = ps[-1] + .5; k.beam(WD, (-L - .5, -w - .52, WT + .20), (L + .5, -w - .52, WT + .20), .13, .15, cuts=6 if hi else 0, end=(PW, PW), endt=IVORY)

def gableface(k, x, y, z, wall=WALL, big=True):
    """timbered and carved gable in the plane x = 0 facing +X of the local frame: base corners at y[0] (negative) with height z along y -> 0"""
    H = z[-1] - z[0]; b = -y[0]; k.prism(PW, [(a, c) for a, c in zip(y, z)] + [(-a, c) for a, c in list(zip(y, z))[-2::-1]], (x - .06, 0, 0), (x, 0, 0), V(0, 1, 0), UP, wall, caps=(0, 1))
    if k.q: k.beam(WD, (x + .05, y[0], z[0] + .15), (x + .05, -y[0], z[0] + .15), .14, .24); return
    k.beam(WD, (x + .06, y[0], z[0] + .16), (x + .06, -y[0], z[0] + .16), .16, .26, cuts=4); zc = z[0] + H * .50; hw = float(np.interp(zc, z, -y)); k.beam(WD, (x + .05, -hw, zc), (x + .05, hw, zc), .13, .18, end=None); k.beam(WD, (x + .05, 0, zc), (x + .05, 0, z[-1] - .05), .12, .22, up=V(0, 1, 0))
    for g in (-1, 1): k.beam(WD, (x + .05, g * b * .40, z[0]), (x + .05, g * b * .40, zc), .12, .15, up=V(0, 1, 0)); k.beam(WD, (x + .05, g * b * .69, z[0]), (x + .05, g * b * .69, z[0] + H * .30), .10, .12, up=V(0, 1, 0))
    # carving: scrolling clouds round a snow crystal, between the two middle posts
    c = V(x + .07, 0, (z[0] + .29 + zc - .09) / 2); hh = (zc - .09 - z[0] - .29) / 2; ww = b * .40 - .09; k.box(WD, c - V(.05, 0, 0), (.02, 2 * ww, 2 * hh), tint=(.45, .42, .42), faces='X'); clouds(k, c, ww, hh)

def clouds(k, c, w, h, mat=WL, tint=(.92, .82, .66), n=V(1, 0, 0)):
    """relief: tapering spirals and a six-armed crystal in a ring, on a panel facing +X"""
    S = V(0, 1, 0); at_ = lambda y, z, o=.0: np.asarray(c, float) + S * y + UP * z + n * o
    def curl(y, z, r, turn, a0, g, tail):
        t = np.linspace(0, 1, 15); a = a0 + g * turn * 6.283 * t; q = r * (1 - .86 * t); P = [at_(y + q_ * math.cos(b), z + q_ * math.sin(b), .012 + .03 * u) for q_, b, u in zip(q, a, t)]; p0 = V(math.cos(a0), math.sin(a0)) * r; d = V(-math.sin(a0), math.cos(a0)) * -g
        P = [at_(y + p0[0] + d[0] * tail * u - p0[0] * .25 * u * u, z + p0[1] + d[1] * tail * u - p0[1] * .55 * u * u, .012) for u in (1, .66, .33)] + P; m = len(P); R = np.r_[np.linspace(.25, 1, 5), np.ones(m - 9), np.linspace(1, .55, 4)] * r * .20; ang = np.arange(7) * math.pi / 3; P = np.array(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; B = np.cross(D, n); G = P[:, None] + (R[:, None] * np.cos(ang))[..., None] * B[:, None] + (R[:, None] * np.sin(ang) * .9)[..., None] * n; k.grid(mat, G, None if False else np.stack([np.broadcast_to(np.arange(m)[:, None] * .05, G.shape[:2]), np.broadcast_to(ang * .02, G.shape[:2])], -1), tint)
    r = min(h * .9, w * .4)
    for g in (-1, 1):
        for y, z, q, tn, a0, d, tl in ((.42, .28, .42, 1.6, -1.6, 1, 1.1), (.70, -.36, .40, 1.5, 1.4, -1, 1.0), (.86, .34, .30, 1.4, -2.0, 1, .8), (.40, -.62, .26, 1.3, 1.9, -1, .7)): curl(g * y * w, z * h, q * h, tn, a0 if g > 0 else math.pi - a0, d * g, tl * h)
    k.lathe(MG, [(r * .60, .02), (r * .60, .045), (r * .52, .05), (r * .50, .02)], at_(0, 0), 24, (.85, .8, .7), ax=n, caps=(0, 0))
    for i in range(3): a = i * math.pi / 3 + math.pi / 6; d = S * math.cos(a) + UP * math.sin(a); k.beam(MG, at_(0, 0, .035) - d * r * .5, at_(0, 0, .035) + d * r * .5, r * .09, .02, bev=0, up=n); [k.beam(MG, at_(0, 0, .035) + d * g * r * .28, at_(0, 0, .035) + d * g * r * .28 + (d * g * .5 + np.cross(n, d) * s * .866) * r * .17, r * .06, .02, bev=0, up=n) for g in (-1, 1) for s in (-1, 1)]

def pendant(k, c, n, s=.6):
    """gegyo: the carved drop under the peak, two scrolls and a gilt boss"""
    n = np.asarray(n, float); S = np.cross(UP, n); o = [(0, .42), (.26, .30), (.40, .02), (.56, -.08), (.62, -.24), (.48, -.36), (.34, -.28), (.28, -.42), (.14, -.60), (0, -.78)]; k.prism(WD, [(a * s, b * s) for a, b in o] + [(-a * s, b * s) for a, b in o[-2:0:-1]], c - n * .03, c + n * .05, S, UP, (1, .96, .9)); k.lathe(MG, [(.12 * s, 0), (.13 * s, .02), (.07 * s, .045), (0, .05)], c + n * .05, 8, ax=n)
    if not k.q:
        for g in (-1, 1): k.lathe(MG, [(.075 * s, 0), (.075 * s, .012), (0, .016)], c + S * g * .46 * s - UP * .2 * s + n * .05, 8, (.7, .62, .5), ax=n)

DG = Roof('gable', 2.6, 3.45, ze=5.62, s0=.62, s1=.085, lift=.16, L=1.6, p=3, under=.5, ov=.5, flare=.18); DGY = -(ROOF.Ey - 1.55) + 2.6      # front dormer gable: its ridge runs along Y
def dormer(main):
    """built apart, then everything that lies under the great roof is dropped (it would show through the ceiling)"""
    k = main.sub(); k.M = move(0, DGY) @ rotz(-90)                      # local +X -> -Y (towards the yard)
    r = DG; r.tiles(k, pitch=.34, r=.082, tint=TILE, dtop=.5); r.eave(k, WD, h=.10); r.snow(k, T=.30, du=.34, rows=8, lip=1.35, scallop=.02, pitch=.34, seed=9); r.ridge(k, w=.34, h=.42, over=.05, rise=.10, snow=.17, tint=(.85, .9, 1.), orn=1.15, accent=MG)
    Xv = r.Ex - .06; n = 9 if not k.q else 4; d = np.linspace(-.02, r.dmax + .02, n)
    for sd in (-1, 1):
        P = np.stack([Xv + r.flare * d / r.dmax, sd * (r.Ey - d), r.F(d) - .10 + r.lift * r.g(d)], 1); k.bar(WD, P, .09, .32, tint=(1, .95, .9), off=-.10); P2 = P + V(.05, 0, -.0); k.bar(MG, P2, .012, .035, tint=(.7, .62, .5), off=-.24, bev=0) if not k.q else None
    d0 = .75; d = np.linspace(d0, r.dmax, 7 if not k.q else 3); gableface(k, r.Ex - .42, -(r.Ey - d), r.F(d) - .10); pendant(k, V(r.Ex + .12, 0, float(r.F(r.dmax)) - .42), (1, 0, 0), .62)
    for m, e in k.m.items():
        v = np.concatenate(e['v']); low = v[:, 2] < ROOF.F(ROOF.Ey + v[:, 1]) - .10; i, F, U = 0, [], []; uv = np.concatenate(e['uv'])
        for f in e['f']:
            if not all(low[j] for j in f): F.append(f); U.append(uv[i:i + len(f)])
            i += len(f)
        e['f'] = F; e['uv'] = [np.concatenate(U)] if U else [np.zeros((0, 2))]
    main.merge(k)

def roof(k):
    R = ROOF; hi = not k.q; R.soffit(k, WD, (.72, .68, .66)); R.eave(k, WD, h=.14); R.tiles(k, pitch=.35, r=.086, tint=TILE); R.rafters(k, WD, pitch=.36, w=.085, h=.105, cap=PW, capt=IVORY, fly=.52); R.hiprafters(k, WD, w=.18, h=.24, cap=MG, capt=(.8, .74, .62))
    R.snow(k, T=.36, du=.36, rows=8, scallop=.028, pitch=.35, seed=17, bare=.05, lip=1.6); R.hips(k, w=.24, h=.38, snow=.16, dend=R.D + .1, tint=(.85, .9, 1.)); R.ridge(k, w=.42, h=.62, rise=.24, snow=.22, tint=(.85, .9, 1.), orn=1.2, accent=MG); R.verge(k, WD, w=.09, h=.30, inset=.05, drop=-.08, d0=R.D - .05)
    XG = R.Gv - .5; d = np.linspace(R.Ex - XG, R.dmax, 7 if hi else 3)
    for g in (0, 180): keep = k.M; k.M = keep @ rotz(g); gableface(k, XG, -(R.Ey - d), R.F(d) - .1); pendant(k, V(R.Gv + .02, 0, float(R.F(R.dmax)) - .34), (1, 0, 0), .66); k.M = keep
    if hi:
        for g in (-1, 1):
            for s in (-1, 1): d = np.linspace(R.D + .05, R.dmax - .1, 7); P = np.stack([np.full(7, g * (R.Gv - .24)), s * -(R.Ey - d), R.F(d) - .02], 1); k.sweep('tile_roof', P, [(-.1, 0), (.1, 0), (.08, .28), (-.08, .28)], TILE); k.snow(P + UP * .26, .2, .13, step=.4, seg=5)
    nu = round(2 * R.Ey / .36) if hi else 5; ft = np.array([R.D - .02, R.D + .12, R.D + .30, R.Ex - XG + .08]); yy = np.linspace(-1, 1, nu + 1) * (R.Ey - R.D + .02)      # the snow of the lower roof goes on, from its last row of points, to the foot of the side gables: no open strip under the carving
    for g in (0, 180):
        A, B = np.meshgrid(ft, yy, indexing='ij'); q = 1 if g == 0 else -1; s = A - ft[0]; Z = float(R.F(ft[0])) + .36 * (1 + .3 * noise(q * (R.Ex - A), q * B, 1.3, 17)) + .56 * s - .52 * s * s; keep = k.M; k.M = keep @ rotz(g); P = np.stack([R.Ex - A, B, Z], -1); k.grid(SN, P, P[..., :2] / 4, flip=True); k.M = keep
    dormer(k)

def base(k):
    """stone terrace, veranda all around, steps"""
    hi = not k.q; k.box(ST, (0, 0, -.22), (2 * VX + .9, 2 * VY + .9, .80), sub=1.3, faces='xXyY', tint=STONE); k.box(ST, (0, 0, .14), (2 * VX + 1.1, 2 * VY + 1.1, .12), bev=.025, sub=1.3, tint=(.9, .94, 1.))
    for s, w, L in ((0, VY, VX), (90, VX, VY), (180, VY, VX), (270, VX, VY)):                          # snow drifts along the edge of the terrace, open in front of the steps
        k.M = rotz(s); q = [(-L - .3, -2.6), (2.6, L + .3)] if s in (0, 270) else [(-L - .3, L + .3)]
        for a, b in q: k.snow([V(a, -w - .27, .195), V(b, -w - .27, .195)], .55, .15, step=.35)
        k.beam(WD, (-L, -w + .03, FL - .09), (L, -w + .03, FL - .09), .12, .20, cuts=8 if hi else 0); k.M = np.eye(4)
    # veranda boards (laid across), dark void below, short posts on stones, outer posts up to the eave purlin
    k.box(PW, (0, 0, .48), (2 * X, 2 * Y, .56), tint=(.03, .03, .035), faces='xXyY')
    for n, (a, w, ps) in SIDES.items():
        with side(k, n):
            V0 = VX if n in 'FB' else VY; wo = VY if n in 'FB' else VX; z = FL - .02; m = round(2 * V0 / .30) if hi else 1; bw = 2 * V0 / m; ins = wo - w + W / 2
            for i in range(m):
                x0, x1 = -V0 + i * bw, -V0 + (i + 1) * bw; c0 = -w - max(0, abs(x0) - (V0 - ins + 0)) if hi else -w; c1 = -w - max(0, abs(x1) - (V0 - ins + 0)) if hi else -w; c0, c1 = max(-wo, c0 + W / 2), max(-wo, c1 + W / 2); t = np.array([.44, .43, .45]) * k.rng.uniform(.82, 1.12); g = .004 if hi else 0
                k.grid('wood_light', [[(x0 + g, -wo, z + .02), (x0 + g, (c0 - wo) / 2, z + .02), (x0 + g, c0, z + .02)], [(x1 - g, -wo, z + .02), (x1 - g, (c1 - wo) / 2, z + .02), (x1 - g, c1, z + .02)]], [[(0, x0 / 2), (.35, x0 / 2), (.7, x0 / 2)], [(0, x1 / 2), (.35, x1 / 2), (.7, x1 / 2)]], t)
            for x in np.linspace(-V0 + .12, V0 - .12, 7 if n in 'FB' else 6): k.beam(WD, (x, -wo + .14, .16), (x, -wo + .14, FL - .06), .15, .15, up=V(0, 1, 0), bev=.012); k.box(ST, (x, -wo + .14, .21), (.34, .34, .10), bev=.02, tint=STONE) if hi else None
            for x in (ps if n in 'FB' else ps[1:-1]):
                if n in 'FL' and abs(x) < 1: continue
                xx = x + (.0 if abs(x) < ps[-1] - .1 else math.copysign(wo - w - .14, x)); k.beam(WD, (xx, -wo + .14, FL - .02), (xx, -wo + .14, WT + .02), .15, .15, up=V(0, 1, 0), bev=.016, cuts=3 if hi else 0)
            k.beam(WD, (-V0 + .0, -wo + .14, WT - .12), (V0 - .0, -wo + .14, WT - .12), .13, .20, cuts=5 if hi else 0, end=(PW, PW), endt=IVORY)
            if n in 'RB':                                                      # low rail where nobody has to pass
                for z, h in ((.52, .06), (.26, .045)): k.beam(WD, (-V0 + .14, -wo + .14, FL + z), (V0 - .14, -wo + .14, FL + z), .06, h, bev=.008, cuts=4 if hi else 0)
                k.snow([V(-V0 + .2, -wo + .14, FL + .548), V(V0 - .2, -wo + .14, FL + .548)], .075, .035, step=.5, seg=4)
    for s, w, L in ((0, VY, 2.1), (270, VX, 1.6)):                              # steps: two of wood, one great stone
        k.M = rotz(s); k.box(WD, (0, -w - .20, .55), (2 * L, .42, .07), bev=.014, sub=.8, tint=(1, .95, .9)); k.box(WD, (0, -w - .52, .35), (2 * L, .42, .07), bev=.014, sub=.8, tint=(1, .95, .9))
        for g in (-1, 0, 1): k.prism(WD, [(-w, .16), (-w, .62), (-w - .30, .52), (-w - .36, .32), (-w - .68, .32), (-w - .68, .16)], (g * (L - .1) - .035, 0, 0), (g * (L - .1) + .035, 0, 0), V(0, 1, 0), UP)
        k.box(ST, (0, -w - 1.0, .02), (2 * L + .5, .85, .36), bev=.04, sub=.7, tint=(.86, .9, .98)); k.M = np.eye(4)

def boards(k):
    """every board is laid by itself: those of the fighting floor use the polished half of the texture (roughness about .25), those along the walls the dull half (about .5). The change always falls on a joint"""
    r = np.random.default_rng(8); w, x1, y1 = .25, X - .06, Y - .06; n = math.ceil(2 * y1 / w); last = -1
    for j in range(n):
        y0 = -y1 + j * w; yb = min(y0 + w, y1); b = int(r.choice([i for i in range(8) if i not in (last, (last + 1) % 8)])); last = b; inner = -5.0 < (y0 + yb) / 2 < 4.25; off = r.random() * 4; e = [5.55 + r.uniform(-.35, .25) for _ in range(2)]
        for a, c, h in ((-x1, -e[0], 8), (-e[0], e[1], 0), (e[1], x1, 8)) if inner else ((-x1, x1, 8),):
            m = max(1, round((c - a) / .75)); xs = np.linspace(a, c, m + 1); P = np.array([[(x, y, FL) for y in (y0, yb)] for x in xs]); vt = 1 - (b + h + 1) / 16; k.grid(FLOOR, P, np.stack([np.broadcast_to(((xs + off) / 4)[:, None], (m + 1, 2)), np.broadcast_to(np.array([vt, vt + (yb - y0) / 4]), (m + 1, 2))], -1))

def shell_inside(k):
    """floor, coved ceiling on great tie beams"""
    hi = not k.q; n = 20 if hi else 2; m = 16 if hi else 2; xs, ys = np.linspace(-X + .06, X - .06, n + 1), np.linspace(-Y + .06, Y - .06, m + 1); P = np.stack([*np.meshgrid(xs, ys, indexing='ij'), np.full((n + 1, m + 1), FL)], -1); boards(k) if hi else k.grid(FLOOR, P, P[..., :2] / 4)
    if not hi: k.box(WD, (0, 0, 5.6), (2 * X, 2 * Y, .05), faces='z', tint=DARK); return
    zc, cx, cy, z0 = 5.78, 5.6, 3.3, 5.22; ct = (.42, .36, .32)
    q = lambda a, b, c, d, nu, nv: np.array([[(np.asarray(a) * (1 - u) + np.asarray(b) * u) * (1 - v) + (np.asarray(d) * (1 - u) + np.asarray(c) * u) * v for v in np.linspace(0, 1, nv + 1)] for u in np.linspace(0, 1, nu + 1)])
    for a, b, c, d, L in (((-X, -Y, z0), (X, -Y, z0), (cx, -cy, zc), (-cx, -cy, zc), 0), ((X, Y, z0), (-X, Y, z0), (-cx, cy, zc), (cx, cy, zc), 0), ((X, -Y, z0), (X, Y, z0), (cx, cy, zc), (cx, -cy, zc), 1), ((-X, Y, z0), (-X, -Y, z0), (-cx, -cy, zc), (-cx, cy, zc), 1)):
        P = q(a, b, c, d, 16, 4); k.grid(WL, P, np.stack([P[..., L] / 2, np.linalg.norm(P - P[:, :1], axis=-1) / 2], -1), ct); 
        N = 20 if not L else 16
        for i in range(1, N): u = i / N; o = np.asarray(a) * (1 - u) + np.asarray(b) * u; e = o.copy(); lim = (cx, cy)[L]; e[L] = np.clip(o[L], -lim, lim); f = max(0, abs(o[L]) - lim) / ((X, Y)[L] - lim); s = 1 - f; j = 1 - L; tgt = o + (np.asarray(d if abs(o[0] - a[0]) < abs(o[0] - b[0]) else c) - o) * 0; tgt[j] = o[j] * (1 - s) + math.copysign((cx, cy)[j], o[j]) * s; tgt[2] = z0 + (zc - z0) * s; k.beam(WD, o - UP * .05, tgt - UP * .05, .075, .10, bev=0, caps=(0, 0))
    P = q((-cx, -cy, zc), (-cx, cy, zc), (cx, cy, zc), (cx, -cy, zc), 6, 10); k.grid(WL, P, P[..., :2][..., ::-1] / 2, ct); 
    for x in np.linspace(-cx, cx, 9): k.beam(WD, (x, -cy, zc - .05), (x, cy, zc - .05), .09, .11, bev=0, caps=(0, 0))
    for y in np.linspace(-cy, cy, 6): k.beam(WD, (-cx, y, zc - .06), (cx, y, zc - .06), .10, .13, bev=0, caps=(0, 0))
    for g in (-1, 1):                                                          # hips of the cove
        for s in (-1, 1): k.beam(WD, (g * X, s * Y, z0 - .06), (g * cx, s * cy, zc - .06), .12, .15, bev=0)
    for x in PX[1:-1]:                                                         # four great tie beams, slightly arched, adzed
        t = np.linspace(-1, 1, 13); P = np.stack([np.full(13, x), t * (Y + .05), TB + .21 + .10 * (1 - t * t)], 1); a, b, c = .17, .21, .06; k.sweep(WD, P, [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)], (1, .95, .9))
        for y in (-2.6, 0, 2.6): k.beam(WD, (x, y, TB + .45), (x, y, zc), .20, .20, up=V(0, 1, 0), bev=.015); k.box(WD, (x, y, TB + .50), (.34, .34, .10), bev=.015)
        for g in (-1, 1): arm(k, WD, (x, g * (Y - .12), TB - .17), .75, .18, .15, V(0, -g, 0), None, half=True)
    for y in (-2.6, 2.6): k.beam(WD, (-X, y, TB + .47), (X, y, TB + .47), .18, .20, cuts=6)
    k.box(WD, (0, 0, FL + .06), (.01, .01, .01)); 
    for n in SIDES:                                                            # skirting
        with side(k, n) as s: L = s.p[-1]; [k.beam(WD, (a, -s.w + .16, FL + .05), (b, -s.w + .16, FL + .05), .05, .10, bev=.006, cuts=3) for a, b in (((-L, -4.5), (4.5, L)) if n in 'FL' else ((-L, L),))]

# ------------------------------------------------------------------ furniture
def paperlamp(k, c, r=.24, h=.52, cord=.9, crest=True):
    """great hanging lantern of the hall"""
    c = V(*c); n = 9; pr = []
    for i in range(n + 1): t = i / n; a = r * (.60 + .40 * math.sin(math.pi * (.06 + .88 * t)) ** .8); pr += [(a, -h / 2 + h * t)] + ([(a * .97 + .001, -h / 2 + h * (t + .5 / n))] if i < n else [])
    k.lathe(GP, pr, c, 14, (1., .84, .62), caps=(0, 0))
    for z, a in ((-h / 2, .66), (h / 2, .66)): k.lathe(WD, [(r * a, -.03), (r * (a + .05), -.02), (r * (a + .05), .02), (r * a, .03)], c + UP * z, 14, (.5, .45, .45))
    k.beam(WD, c + UP * h / 2, c + UP * (h / 2 + cord), .018, .018, bev=0, up=V(0, 1, 0)); k.lathe(STR, [(.03, -.24), (.022, -.06), (.008, 0)], c - UP * (h / 2 + .02), 6, (.8, .25, .2))

def andon(k, c, s=1.):
    c = V(*c); w, h = .15 * s, .62 * s; k.box(WD, c + UP * .025, (.36 * s, .36 * s, .05), bev=.008, tint=(.6, .55, .55)); k.lathe(GP, [(w * 1.30, .10 * s), (w * 1.38, h)], c, 4, (1, .86, .64), caps=(0, 0))
    M = k.M; k.M = M @ move(*c) @ rotz(45) @ move(*(-c)); 
    for x in (-1, 1):
        for y in (-1, 1): k.beam(WD, c + V(x * w * .95, y * w * .95, .04), c + V(x * w * 1.0, y * w * 1.0, h + .05), .022, .022, bev=0, up=V(0, 1, 0), tint=(.6, .55, .55))
    for z in (.09, h * .5, h + .02): [k.beam(WD, c + V(-w, y * w, z * 1.), c + V(w, y * w, z), .016, .02, bev=0, tint=(.6, .55, .55)) or k.beam(WD, c + V(y * w, -w, z), c + V(y * w, w, z), .016, .02, bev=0, tint=(.6, .55, .55)) for y in (-1, 1)]
    k.M = M

def sword(k, a, b, blade=False, r=.017, tint=None, tsuba=True):
    """sheathed sword from the pommel a to the tip b, slightly curved upwards"""
    a, b = V(*a), V(*b); t = np.linspace(0, 1, 9); L = np.linalg.norm(b - a); P = a + (b - a) * t[:, None] + UP * (np.sin(t * math.pi) * -.022 * L)[:, None]; o = [(r * .75 * math.cos(x), r * 1.25 * math.sin(x)) for x in np.arange(6) * math.pi / 3]; k.sweep(WD, P[2:], o, tint if tint is not None else (.32, .28, .30)); d = unit(P[2] - P[0]); cloth_t = INDIGO * .5
    for i in range(7): p = P[0] + (P[2] - P[0]) * (i + .5) / 7; k.sweep(PW, [p - d * L * .016, p + d * L * .016], [(x * 1.0, y * 1.0) for x, y in o], paint('2a3148' if i % 2 else '4a5474'), caps=False)
    if tsuba: k.lathe(MG, [(.040, -.004), (.042, 0), (.040, .004)], P[2], 10, (.4, .36, .32), ax=d); k.lathe(MG, [(r, 0), (r * 1.2, .008), (r, .02)], P[0] - d * .01, 6, ax=d)

def bokken(k, a, b, tint=(.95, .86, .72), up=UP):
    a, b = V(*a), V(*b); t = np.linspace(0, 1, 9); L = np.linalg.norm(b - a); P = a + (b - a) * t[:, None] - np.asarray(up, float) * (np.sin(t * math.pi) * .025 * L)[:, None]; o = [(-.010, -.016), (.010, -.016), (.013, 0), (.009, .015), (-.009, .015), (-.013, 0)]; k.sweep(WL, P, o, tint, up=up); k.lathe(WD, [(.030, -.004), (.030, .004)], P[2], 8, ax=P[3] - P[1]) if k.rng.random() < .4 else None

def rack_bokken(k):
    """wall frame with six wooden swords; local: wall behind at y = 0, facing -Y"""
    for g in (-1, 1): k.beam(WD, (g * .42, -.05, 0), (g * .42, -.05, 1.12), .07, .05, up=V(0, 1, 0)); [k.prism(WD, [(-.05, 0), (-.17, .0), (-.17, .06), (-.14, .06), (-.13, .025), (-.05, .025)], (g * .42 - .015, 0, z), (g * .42 + .015, 0, z), V(0, 1, 0), UP) for z in np.arange(6) * .17 + .10]
    k.beam(WD, (-.56, -.045, 1.14), (.56, -.045, 1.14), .09, .06); k.beam(WD, (-.50, -.045, .0), (.50, -.045, .0), .08, .06)
    for i, z in enumerate(np.arange(6) * .17 + .15): 
        if i == 4: continue                                                      # one is out: the pupil has it
        bokken(k, (-.52 + .03 * (i % 2), -.142, z), (.50 + .02 * (i % 3), -.142, z), tint=np.array([.95, .84, .70]) * (.62 if i in (1, 5) else 1))

def rack_spears(k, L=2.7):
    """three pole arms lying on wall pegs: spear, crescent spear, glaive"""
    for g in (-1, 1): k.beam(WD, (g * L * .30, -.04, -.08), (g * L * .30, -.04, .78), .09, .06, up=V(0, 1, 0)); [k.prism(WD, [(-.05, 0), (-.20, .02), (-.20, .09), (-.17, .09), (-.15, .045), (-.05, .04)], (g * L * .30 - .02, 0, z), (g * L * .30 + .02, 0, z), V(0, 1, 0), UP) for z in (0, .30, .60)]
    for i, z in enumerate((.075, .375, .675)):
        y = -.165; k.cyl(WD, (-L / 2, y, z), (L * .36, y, z), .016, seg=7, tint=(.75, .3, .25) if i == 1 else (.9, .8, .75)); x = L * .36; k.lathe(MG, [(.019, 0), (.021, .02), (.019, .10)], (x - .06, y, z), 7, (.8, .7, .6), ax=(1, 0, 0)); steel = dict(tint=paint('b9c2cc'))
        if i == 0: k.prism(PW, [(0, -.016), (.06, -.020), (.26, 0), (.06, .020), (0, .016)], (x, y - .006, z), (x, y + .006, z), V(1, 0, 0), UP, **steel)
        if i == 1: k.prism(PW, [(0, -.012), (.05, -.014), (.24, 0), (.05, .014), (0, .012)], (x, y - .006, z), (x, y + .006, z), V(1, 0, 0), UP, **steel); k.prism(PW, [(.03, -.10), (.09, -.13), (.055, -.05), (.055, .05), (.09, .13), (.03, .10), (.01, 0)], (x, y - .005, z), (x, y + .005, z), V(1, 0, 0), UP, **steel)
        if i == 2: k.prism(PW, [(0, -.014), (.18, -.020), (.34, .0), (.43, .055), (.32, .040), (.17, .018), (0, .014)], (x, y - .005, z), (x, y + .005, z), V(1, 0, 0), UP, **steel)
        k.lathe(AT, [(.030, -.03), (.034, 0), (.022, .025)], (x - .10, y, z), 7, RED if i != 1 else CREAM, ax=(1, 0, 0)) if False else k.cyl(PW, (x - .16, y, z), (x - .08, y, z), .021, seg=7, tint=paint('a5261c' if i != 1 else 'd8c49a'))

def rack_bows(k):
    """four tall bows leaning in a stand, two quivers of arrows"""
    k.beam(WD, (-.75, -.12, 0.04), (.75, -.12, .04), .20, .08); k.beam(WD, (-.75, -.05, 1.35), (.75, -.05, 1.35), .07, .08)
    for g in (-1, 1): k.beam(WD, (g * .72, -.06, 0), (g * .72, -.06, 1.42), .07, .07, up=V(0, 1, 0))
    for i in range(4):
        x = -.45 + i * .24; t = np.linspace(-1, 1, 15); z = .09 + 1.10 * (t + 1); off = .16 * (1 - t ** 2) - .07 * np.exp(-((np.abs(t) - .86) / .14) ** 2); P = np.stack([np.full(15, x), -.10 - off * .9, z], 1); k.sweep(PW, P, [(-.013, -.008), (.013, -.008), (.010, .008), (-.010, .008)], paint(('2b1c18', '6b2a1e', '2b1c18', '8a6a3e')[i]), up=V(0, 1, 0)); k.cyl(PW, P[0], P[-1], .0028, seg=3, tint=(.9, .85, .75), caps=(0, 0)); [k.cyl(PW, P[j] - UP * .03, P[j] + UP * .03, .017, seg=6, tint=paint(c)) for j, c in ((6, 'a5261c'), (3, 'd8c49a'), (11, 'd8c49a'))]
    for x in (.50, .64):
        k.lathe(WD, [(.05, 0), (.055, .02), (.06, .55), (.066, .58)], (x, -.16, .08), 8, (.6, .3, .25) if x < .6 else (.5, .5, .55)); 
        for j in range(6): a = j * 1.05; p = V(x + .03 * math.cos(a), -.16 + .03 * math.sin(a), .3); q = p + V(.02 * math.cos(a), .02 * math.sin(a), .62 + .03 * (j % 3)); k.cyl(WL, p, q, .005, seg=4, tint=(.9, .8, .6)); [k.plate(PW, q - UP * .08, (math.cos(b), math.sin(b), 0), .035, .13, tint=(.95, .93, .88) if j % 2 else paint('5b4a3c')) for b in (a, a + 1.57)]

def plaques(k, rows=2, n=12):
    """names of the pupils: tablets hanging from pegs on a long board; one peg is empty"""
    k.box(WD, (0, -.03, .40), (2.44, .04, .90), bev=.01, sub=.6, tint=(.72, .66, .62)); 
    for z in (-.05, .85): k.beam(WD, (-1.27, -.04, z), (1.27, -.04, z), .08, .07)
    i = 0
    for r in range(rows):
        for c in range(n):
            x = (c - (n - 1) / 2) * .195; z = .62 - r * .42; k.cyl(MG, (x, -.05, z + .18), (x, -.085, z + .18), .006, seg=5, tint=(.4, .35, .3))
            if (r, c) != (1, 9): k.box(WL, (x, -.062, z), (.115, .016, .35), bev=.004, faces='xXzZ'); card(k, f'p{i}', (x, -.0715, z), (0, -1, 0), .115, .35)
            i += 1

def armour(k, stand=True, cell='lame', cell2='lame2'):
    """suit of armour, origin on the ground, facing -Y; about 1.55 high when it sits on its chest"""
    hi = not k.q; el = lambda a, b, z=0, s=0., e=2 * math.pi, n=20: np.array([(a * math.sin(t), -b * math.cos(t)) for t in np.linspace(s, e, n)]); 
    def at_h(z): return z
    z = .42 if stand else .0
    if stand:
        k.box(WD, (0, 0, .20), (.56, .46, .38), bev=.012, tint=(.42, .36, .36)); k.box(WD, (0, 0, .405), (.60, .50, .035), bev=.01, tint=(.5, .42, .42)); card(k, 'crest', (0, -.2315, .20), (0, -1, 0), .26, .26, part=(.05, .33, .95, .87))
        for x in (-1, 1): k.box(MG, (x * .27, -.22, .2), (.05, .03, .34), tint=(.6, .52, .42), faces='xXyY')
        k.cyl(WD, (0, 0, .4), (0, 0, 1.35), .035, seg=8); k.beam(WD, (-.24, 0, 1.12), (.24, 0, 1.12), .06, .06)
    # skirts, cuirass, shoulders, neck guard, helmet, mask
    for i in range(7): a = i * 2 * math.pi / 7 + .0; lames(k, el(.200, .160, s=a - .40, e=a + .40, n=4), z + .02, z + .32, 4, cell, flare=.075)
    lames(k, el(.190, .150), z + .30, z + .56, 4, cell2, flare=.0); lames(k, el(.185, .145), z + .54, z + .74, 3, cell, flare=.0); k.lathe(WD, [(.150, 0), (.17, .03), (.12, .06), (.07, .075)], (0, 0, z + .73), 14, (.35, .32, .36))
    cloth(k, [[(.200 * math.sin(t) * 1.03, -.158 * math.cos(t) * 1.03, z + zz) for zz in (.30, .345)] for t in np.linspace(0, 2 * math.pi, 17)], RED * .8)
    for i, g in enumerate((-1, 1)): k.box(PW, (g * .035, -.175, z + .30 - .06), (.03, .012, .16), tint=paint('a5261c'), rz=g * 4)
    for g in (-1, 1):
        M = k.M; k.M = M @ move(g * .245, 0, z) @ rotz(90 * g); lames(k, np.array([(x, -.03 + .10 * x * x * 8) for x in np.linspace(-.13, .13, 6)]), .36, .70, 5, cell, flare=.05); k.box(WD, (0, -.01, .715), (.27, .06, .035), bev=.008, tint=(.35, .32, .36)); k.M = M
        a = np.linspace(0, 2 * math.pi, 9); cloth(k, [[(g * (.185 + .075 * t) + q * math.cos(b), -.07 * t + q * math.sin(b), z + .68 - .36 * t) for b in a] for t, q in ((0, .055), (.35, .056), (.45, .044), (.8, .040), (1, .046))][::(-1 if False else 1)], INDIGO * .55); k.lathe(WD, [(.046, -.03), (.050, .05), (.042, .10)], (g * .252, -.063, z + .36), 9, (.42, .36, .40))
    hz = z + .90; k.lathe(WD, [(.128, -.03), (.134, .0), (.128, .05), (.108, .105), (.066, .142), (.02, .155), (0, .156)], (0, .01, hz), 16, (.42, .38, .42)); k.lathe(MG, [(.026, .150), (.030, .160), (.014, .175), (.0, .176)], (0, .01, hz), 8)
    for i in range(12 if hi else 0): a = i * math.pi / 6 + .26; P = [V(r * math.sin(a), .01 - r * math.cos(a), hz + zz) for r, zz in ((.136, .0), (.131, .05), (.111, .106), (.069, .143), (.026, .156))]; k.sweep(MG, P, [(-.003, 0), (.003, 0), (0, .005)], (.55, .48, .4), caps=False)
    lames(k, el(.140, .150, s=.75, e=2 * math.pi - .75, n=14) + V(0, .015), hz - .20, hz + .0, 4, cell, flare=.075); k.prism(WD, [(.10, 0), (.135, -.05), (.142, -.09), (.12, -.10), (0, -.115), (-.12, -.10), (-.142, -.09), (-.135, -.05), (-.10, 0)], (0, -.045, hz + .015), (0, -.045, hz + .027), V(1, 0, 0), V(0, 1, 0), (.36, .33, .37)) if False else k.grid(WD, [[(.118 * math.sin(t) * s, .01 - .128 * math.cos(t) * s - q, hz + .012 - q * .25) for s, q in ((1, 0), (1.06, .035), (1.05, .06))] for t in np.linspace(-1.05, 1.05, 9)], None, (.36, .33, .37))
    for g in (-1, 1): t = np.linspace(0, 1, 8); P = np.stack([g * (.020 + .150 * np.sin(t * 1.75)), -.137 - .02 * t, hz + .035 + .27 * t ** 1.15], 1); w = .046 * (1 - t) ** .6 * (.5 + .5 * np.minimum(1, t * 6)) + .002; k.grid(MG, np.stack([P - V(0, 0, 0) - np.c_[w * g * -1 * 0 + 0 * w, 0 * w, w], P + np.c_[w * g, 0 * w, 0 * w]], 1), None, (1, .95, .85))
    k.lathe(MG, [(.03, 0), (.028, .010), (0, .014)], (0, -.137, hz + .045), 10, ax=(0, -1, .1))
    a = np.linspace(-1.1, 1.1, 9); k.grid(WD, np.stack([np.stack([r * np.sin(a), .01 - (r + b) * np.cos(a), np.full(9, hz + zz)], 1) for r, b, zz in ((.050, .018, -.165), (.080, .026, -.150), (.092, .030, -.105), (.094, .026, -.070), (.090, .018, -.045))]), None, (.62, .20, .17), flip=False); k.lathe(WD, [(.013, 0), (.017, .018), (.008, .045)], (0, -.115, hz - .055), 6, (.62, .20, .17), ax=(0, -1, -.35))
    k.box(PW, (0, -.121, hz - .108), (.075, .012, .010), tint=paint('2a1512')); [k.grid(PW, [[(x, -.124 + abs(x) * .25, hz - .088 + z1 - abs(x) * .2) for z1 in (-.012, .010)] for x in np.linspace(-.06, .06, 5)], None, (.92, .9, .86))]

def drum(k):
    """great drum on its stand, facing -Y; origin on the ground"""
    c, L, r = V(0, 0, 1.02), .92, .40; pr = [(r, -L / 2), (r * 1.05, -L * .40), (r * 1.18, -L * .16), (r * 1.21, 0), (r * 1.18, L * .16), (r * 1.05, L * .40), (r, L / 2)]; k.lathe(WD, pr, c, 24, (.95, .62, .48), ax=(0, 1, 0), caps=(0, 0))
    for g in (-1, 1):
        disc(k, 'drum', c + V(0, g * (L / 2 + .004), 0), (0, g, 0), r * 1.0, 24, dome=.012); k.lathe(PW, [(r * 1.004, 0), (r * 1.03, .008), (r * 1.055, .055), (r * 1.045, .062)], c + V(0, g * L / 2, 0), 24, paint('cdb891'), ax=(0, -g, 0), caps=(0, 0))
        for i in range(22): a = i * 2 * math.pi / 22; p = c + V(r * 1.075 * math.cos(a), g * (L / 2 - .075), r * 1.075 * math.sin(a)); d = V(math.cos(a), 0, math.sin(a)); k.lathe(MG, [(.020, -.01), (.018, .008), (0, .016)], p, 6, (.45, .4, .36), ax=d)
        for i in range(4): a = i * math.pi / 2 + .785
        k.lathe(MG, [(.045, 0), (.05, .01), (.03, .02), (0, .022)], c + V(g * r * 1.2, 0, 0), 10, (.6, .52, .42), ax=(g, 0, 0)); P = [c + V(g * (r * 1.22 + .012), .055 * math.cos(t), -.05 + .055 * math.sin(t)) for t in np.linspace(0, 6.283, 11)]; k.tube(MG, P, .007, 5, (.5, .44, .38))
        for y in (-.27, .27): k.beam(WD, (g * .50, y, .02), (g * .10, y, .60), .09, .11, bev=.012, tint=(1, .9, .85)); 
        k.beam(WD, (g * .47, -.40, .05), (g * .47, .40, .05), .11, .10, bev=.014); k.beam(WD, (g * .33, -.33, .30), (g * .33, .33, .30), .07, .08)
    for y in (-.27, .27): k.beam(WD, (-.42, y, .12), (.42, y, .12), .06, .08); k.prism(WD, [(-.34, .50), (-.22, .44), (.22, .44), (.34, .50), (.40, .66), (.33, .68), (.20, .575), (0, .545), (-.20, .575), (-.33, .68), (-.40, .66)], (0, y - .04, 0), (0, y + .04, 0), V(1, 0, 0), UP, (1, .9, .85))

def sakaki(k, c, s=1., seed=0):
    """evergreen branches in a white vase"""
    c = V(*c); r = np.random.default_rng(seed); k.lathe(PW, [(.026, 0), (.040, .03), (.044, .07), (.020, .12), (.026, .145)], c, 10, (.97, .98, 1.)); g = paint('2c5a34')
    for b in range(4):
        a = b * 1.6 + r.random(); d = V(math.cos(a) * .10, math.sin(a) * .08, .30 + .06 * r.random()) * s; p0 = c + UP * .13; k.cyl(WD, p0, p0 + d, .004, .002, seg=4, tint=(.7, .7, .5))
        for i in range(8):
            t = .25 + .75 * i / 7; p = p0 + d * t; q = a + (i % 2) * 3.14 + r.normal(0, .5); e = V(math.cos(q), math.sin(q), .35 + .3 * r.random()); e = unit(e); l, w = .075 * s, .020 * s; o = unit(np.cross(e, UP)); u = np.cross(o, e) * .008; k.add(PW, [p, p + e * l * .5 + o * w, p + e * l, p + e * l * .5 - o * w, p + e * l * .5 - u], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], np.zeros((12, 2)), g * r.uniform(.6, 1.35), closed=False)

def shrine(k, c):
    """small house altar on its shelf: three roofs, doors, mirror, rope, offerings; faces -Y"""
    c = V(*c); wood = dict(tint=(1., .92, .78)); k.box(WL, c + V(0, -.02, -.02), (1.5, .44, .04), bev=.006, **wood); [k.prism(WD, [(0, -.04), (0, -.26), (-.05, -.26), (-.34, -.04)], c + V(x - .02, .2, 0), c + V(x + .02, .2, 0), V(0, 1, 0), UP) for x in (-.6, .6)]
    k.box(WL, c + V(0, .02, .03), (.98, .30, .06), bev=.005, **wood)
    for x, w, h in ((-.30, .26, .26), (.30, .26, .26), (0, .34, .33)):
        b = c + V(x, .05, .06); k.box(WL, b + UP * h / 2, (w * .84, .17, h), faces='xXyY', **wood); [k.box(WL, b + V(g * w * .19, -.092, h * .5), (w * .33, .012, h * .78), bev=.002, tint=(.86, .76, .62)) for g in (-1, 1)]; [k.cyl(WL, b + V(g * w * .42, -.10, 0), b + V(g * w * .42, -.10, h), .011, seg=7, **wood) for g in (-1, 1)]
        for g in (-1, 1): k.prism(WL, [(-.17, h - .01), (.17, h - .01), (.17, h + .015), (-.17, h + .015)], b + V(0, -.02, 0), b + V(g * w * .72, -.02, 0), V(0, 1, 0), UP, (.6, .52, .42)) if False else k.beam(WL, b + V(g * w * .72, -.02, h - .02), b + V(0, -.02, h + w * .34), .36, .022, bev=0, tint=(.62, .54, .44), up=V(0, 0, 1))
        k.beam(WD, b + V(0, -.22, h + w * .36), b + V(0, .17, h + w * .36), .03, .03, bev=0); [k.beam(WL, b + V(-.05 * g, y, h + w * .30), b + V(.07 * g, y, h + w * .36 + .11), .012, .016, bev=0, tint=(.8, .7, .55), up=V(0, 1, 0)) for y in (-.19, .14) for g in (-1, 1)]; k.box(MG, b + V(0, -.10, h * .45), (.02, .01, .02))
    k.lathe(MG, [(.045, 0), (.048, .006), (0, .008)], c + V(0, -.12, .16), 14, ax=(0, -1, .2)); rope(k, c + V(-.62, -.25, .56), c + V(.62, -.25, .56), .07, .026, 10) if False else None
    for g in (-1, 1): sakaki(k, c + V(g * .60, -.10, 0), .9, 3 + g); (k.cyl(PW, c + V(g * .40, -.15, 0), c + V(g * .40, -.15, .09), .012, seg=6, tint=(1, .97, .9)), k.lathe(GP, [(.003, 0), (.009, .012), (.007, .028), (0, .05)], c + V(g * .40, -.15, .093), 5, (1., .75, .4))); k.lathe(PW, [(.018, 0), (.034, .04), (.022, .075), (.010, .10), (.014, .12)], c + V(g * .18, -.17, 0), 8, (.98, .98, 1.))
    k.lathe(PW, [(.03, 0), (.045, .012), (.04, .014), (0, .035)], c + V(0, -.18, 0), 9, (1, 1, 1)); t = np.linspace(0, 1, 25); P = c + V(-.70, -.235, .50) + V(1.40, 0, 0) * t[:, None] - UP * (.09 * 4 * t * (1 - t))[:, None]; th = .014 + .018 * np.sin(np.pi * t)
    for o in (0, math.pi): k.grid(STR, (P + np.stack([0 * t, np.sin(t * 56 + o) * th * .5, np.cos(t * 56 + o) * th * .5], 1))[:, None] + th[:, None, None] * .62 * np.stack([np.zeros(6), np.sin(np.arange(6) * 1.2566), np.cos(np.arange(6) * 1.2566)], 1)[None], np.stack([np.broadcast_to(t[:, None] * 1.4, (25, 6)), np.broadcast_to(np.arange(6) * .02, (25, 6))], -1), (1., .95, .84))
    for u in (.2, .4, .6, .8): 
        p = P[int(u * 24)] - UP * .02; [k.box(PW, p + V((j % 2) * .022 - .011, -.006, -.03 - .042 * j), (.032, .003, .048), tint=(1, 1, 1)) for j in range(3)]

def kamiza(k):
    """seat of honour against the back wall: dais, scroll, sword stand, flowers, altar above, lamps"""
    yb = Y - W / 2; k.box(WL, (0, yb - .66, FL + .11), (5.0, 1.32, .20), bev=.015, sub=.7, tint=(.62, .52, .44)); k.beam(WD, (-2.55, yb - 1.32, FL + .13), (2.55, yb - 1.32, FL + .13), .12, .26, bev=.02, cuts=4)
    for i in range(3): x = (i - 1) * 1.62; k.box('tatami', (x, yb - .68, FL + .225), (1.60, 1.12, .03), tint=(1, 1, .95), faces='xXyYZ'); [card(k, 'weave', (x, yb - .68 + g * .53, FL + .2415), (0, 0, 1), 1.60, .06, up=V(0, 1, 0), tint=BLACK * 1.5, part=(0, 0, 1, .1)) for g in (-1, 1)]
    for g in (-1, 1): k.beam(WD, (g * 2.5, yb - .15, FL), (g * 2.5, yb - .15, HD + .85), .20, .20, up=V(0, 1, 0), bev=.03, tint=(1, .85, .75)); None
    k.beam(WD, (-2.6, yb - .15, HD + .72), (2.6, yb - .15, HD + .72), .14, .22, bev=.02, cuts=4); k.box(PW, (0, yb - .02, (FL + HD) / 2 + .36), (4.9, .03, HD - FL + .66), tint=paint('a98a62'), faces='y', sub=.6); None
    # scroll
    P = lambda a, b: .012 * np.sin(b * 5) * (1 - b); card(k, 'scroll', (0, yb - .045, FL + 1.30), (0, -1, 0), .74, 1.64, sub=(1, 8), bend=P); [k.cyl(WD, (-.42, yb - .045, z), (.42, yb - .045, z), .018, seg=8, tint=(.4, .3, .3)) for z in (FL + .47, FL + 2.13)]; [k.lathe(PW, [(.024, 0), (.024, .03), (0, .034)], (g * .42, yb - .045, FL + .47), 8, (.95, .92, .85), ax=(g, 0, 0)) for g in (-1, 1)]; k.beam(WD, (0, yb - .04, FL + 2.13), (0, yb - .04, FL + 2.26), .006, .006, bev=0, up=V(0, 1, 0))
    shrine(k, (0, yb - .24, FL + 2.36))
    # sword stand with the pair of swords of the house
    s = V(-1.15, yb - .62, FL + .24); k.box(WD, s + UP * .02, (.56, .20, .04), bev=.008, tint=(.4, .32, .32)); [k.prism(WD, [(-.05, .03), (.05, .03), (.035, .30), (.045, .34), (.02, .34), (.0, .30), (-.03, .30), (-.02, .20), (-.045, .20), (-.05, .16)], s + V(x - .012, 0, 0), s + V(x + .012, 0, 0), V(0, 1, 0), UP, (.4, .32, .32)) for x in (-.20, .20)]; sword(k, s + V(-.50, -.0, .345), s + V(.48, .0, .345)); sword(k, s + V(-.34, -.035, .225), s + V(.33, -.035, .225), r=.015)
    k.lathe(PW, [(.05, 0), (.11, .02), (.13, .06), (.10, .07), (0, .06)], (1.10, yb - .60, FL + .24), 14, paint('3f5a63')); sakaki(k, (1.10, yb - .60, FL + .29), 1.5, 9)
    B = [V(1.10, yb - .6, FL + .34), V(1.02, yb - .62, FL + .62), V(1.16, yb - .58, FL + .86), V(1.36, yb - .60, FL + 1.02)]; k.tube(WD, B, .009, 5, (.9, .8, .8)); [k.lathe(PW, [(.004, 0), (.020, .010), (.024, .018), (0, .012)], B[1 + i % 3] * (1 - u) + B[max(0, i % 3)] * u + V(.012 * (-1) ** i, -.012, 0), 5, paint('d98aa0'), ax=((-1) ** i * .5, -1, .4)) for i, u in enumerate((.1, .4, .2, .6, .7, .35, .8, .05))]
    for g in (-1, 1): andon(k, (g * 2.18, yb - .98, FL + .24), 1.15)
    M = k.M; k.M = M @ move(-1.95, yb - .58, FL + .24) @ rotz(-14); k.M = M
    # master's place in front of the dais: cushion, armrest, folded fan
    cushion(k, (.0, 3.92, FL + .002), .72, .68, .085, PURPLE * 1.3, 0, sag=.02); k.box(WD, (.58, 3.95, FL + .24), (.16, .46, .035), bev=.012, tint=(.42, .34, .34)); [k.beam(WD, (.58, 3.95 + g * .17, FL), (.58, 3.95 + g * .17, FL + .23), .10, .03, up=V(0, 1, 0), tint=(.42, .34, .34)) for g in (-1, 1)]; k.beam(PW, (-.58, 3.80, FL + .012), (-.50, 4.10, FL + .012), .03, .02, bev=0, tint=paint('a5261c'))

def tea(k):
    """corner of the guests: two mats, low table, brazier with its kettle, shelf with bowls. Corner +X +Y"""
    for i in range(2): k.box('tatami', (6.35, 4.02 + i * .92, FL + .022), (1.80, .90, .045), tint=(1, 1, .95), faces='xXyYZ'); [card(k, 'weave', (6.35, 4.02 + i * .92 + g * .42, FL + .0455), (0, 0, 1), 1.80, .055, up=V(0, 1, 0), tint=INDIGO * .8, part=(0, 0, 1, .1)) for g in (-1, 1)]
    z = FL + .045; c = V(6.55, 4.85, z); k.lathe(PW, [(.17, 0), (.21, .05), (.22, .20), (.20, .26), (.185, .25), (.17, .19), (0, .18)], c, 16, paint('4a4f58')); k.lathe(GP, [(.0, .205), (.07, .20), (.13, .185)], c, 8, (1., .22, .06)); [k.beam(MG, c + V(.13 * math.cos(a), .13 * math.sin(a), .19), c + V(.10 * math.cos(a), .10 * math.sin(a), .285), .015, .015, bev=0, up=V(0, 1, 0), tint=(.3, .28, .28)) for a in (0, 2.09, 4.19)]
    q = c + UP * .28; k.lathe(MG, [(.05, 0), (.10, .015), (.125, .07), (.11, .12), (.06, .15), (.055, .16), (.03, .175), (.012, .19), (.016, .205), (0, .21)], q, 14, (.26, .24, .25)); k.tube(MG, [q + V(0, .10 * math.cos(t), .12 + .13 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .007, 5, (.3, .28, .28)); k.cyl(MG, q + V(-.10, 0, .08), q + V(-.17, 0, .14), .018, .010, seg=6, tint=(.26, .24, .25))
    k.box(WD, (6.0, 4.45, z + .20), (.52, .76, .035), bev=.012, tint=(.75, .55, .48)); [k.beam(WD, (6.0 + a * .2, 4.45 + b * .32, z), (6.0 + a * .2, 4.45 + b * .32, z + .19), .04, .04, bev=0, up=V(0, 1, 0), tint=(.75, .55, .48)) for a in (-1, 1) for b in (-1, 1)]
    for a, b, h in ((-.1, -.2, '5d6b52'), (.08, .02, '8a4a34'), (-.06, .22, 'd8d2c4')): k.lathe(PW, [(.026, 0), (.046, .02), (.050, .065), (.045, .066), (.04, .03), (0, .025)], (6.0 + a, 4.45 + b, z + .218), 10, paint(h))
    cushion(k, (6.0, 3.72, z), .52, .5, .06, INDIGO * 1.3, 4); cushion(k, (5.62, 5.18, z), .50, .5, .06, RED * .8, -8)
    k.M = move(X - W / 2 - .17, 5.22) @ np.eye(4); [k.box(WD, (0, 0, FL + zz), (.30, 1.05, .035), bev=.008) for zz in (.40, .80, 1.2)]; [k.beam(WD, (0, g * .50, FL), (0, g * .50, FL + 1.26), .30, .04, up=V(0, 1, 0)) if False else k.box(WD, (0, g * .51, FL + .62), (.30, .035, 1.26), bev=.006) for g in (-1, 1)]
    for i, (y, zz, h) in enumerate(((-.3, .42, '3f5a63'), (-.1, .42, '8a4a34'), (.12, .42, 'd8d2c4'), (.32, .42, '5d6b52'), (-.32, .82, '2a2628'), (.0, .82, 'b7905a'))): k.lathe(PW, [(.03, 0), (.055, .03), (.058, .08), (.05, .078), (0, .03)] if i < 4 else [(.05, 0), (.075, .04), (.08, .13), (.05, .18), (.055, .20), (0, .20)], (0, y, FL + zz), 10, paint(h))
    [k.cyl(PW, (-.10, .24, FL + .85 + i * .055), (.10, .24, FL + .85 + i * .055), .026, seg=7, tint=paint(h)) for i, h in enumerate(('d8c9a4', 'c8b78c', 'd8c9a4'))]; k.box(WD, (0, 0, FL + 1.32), (.22, .36, .20), bev=.01, tint=(.5, .25, .22)); k.M = np.eye(4)

def furnish(k):
    if k.q: return
    kamiza(k); tea(k); E = np.eye(4)
    def on(n, x, z=FL, off=0., rz=0): a, w, _ = SIDES[n]; k.M = rotz(a) @ move(x, -w + W / 2 + off) @ rotz(180) @ move(0, 0, z) @ rotz(rz)      # against the inside of a wall, facing the room
    on('R', -3.0, SILL - .72); k.M = k.M @ move(0, -.30); E2 = k.M
    k.M = E; on('R', 0, FL + 1.42); plaques(k); on('R', 0, FL + .32); rack_spears(k); on('R', -5.25, FL + .55); rack_bokken(k); on('R', 3.0, FL, .06); rack_bows(k)
    on('F', 6.0, FL + .55 - .0); k.M = E
    # weapon chest under the right window, rolled mats, basket of straw balls, lacquered boxes
    on('R', -3.0); k.box(WD, (0, -.26, .27), (1.5, .46, .50), bev=.012, sub=.5, tint=(.85, .72, .64)); k.box(WD, (0, -.26, .54), (1.56, .52, .05), bev=.012, tint=(.95, .8, .7)); [k.box(MG, (x, -.495, .3), (.05, .02, .44), tint=(.45, .4, .36)) for x in (-.6, 0, .6)]; k.lathe(MG, [(.05, 0), (.05, .012), (0, .016)], (0, -.50, .42), 8, (.5, .44, .38), ax=(0, -1, 0)); [bokken(k, (-.6 + .02 * i, -.36 + i * .08, .585), (.42 + .03 * i, -.33 + i * .07, .585), tint=(.8, .66, .5)) for i in range(3)]
    k.M = E; on('F', 6.0, FL, 0)                                                # right of the entrance (seen from outside): rolls of mat for the cutting
    for i, (x, zz) in enumerate(((-.36, .10), (-.12, .10), (.12, .10), (.36, .10), (-.24, .285), (0, .285), (.24, .285))): c0 = V(x, -.08, zz); k.cyl(STR, c0, c0 - V(0, .92, 0), .10, seg=12, tint=np.array([1, .95, .8]) * (.85 + .05 * (i % 4)), caps=(0, 0)); disc(k, 'straw', c0 - V(0, .925, 0), (0, -1, 0), .10, 12); [k.lathe(STR, [(.103, -.012), (.106, 0), (.103, .012)], c0 - V(0, y, 0), 10, (.55, .45, .3), ax=(0, 1, 0), caps=(0, 0)) for y in (.2, .7)]
    [k.beam(WD, (g * .50, -.12, 0), (g * .50, -.12, .42), .05, .05, up=V(0, 1, 0)) for g in (-1, 1)]; [k.beam(WD, (g * .50, -.85, 0), (g * .50, -.85, .42), .05, .05, up=V(0, 1, 0)) for g in (-1, 1)]
    k.lathe(STR, [(.20, 0), (.24, .10), (.26, .30), (.27, .32), (.25, .32), (.22, .10), (0, .06)], (-1.0, -.38, 0), 14, (.75, .6, .42)); [ball(k, V(-1.0 + .11 * math.cos(a) * (i > 0), -.38 + .11 * math.sin(a) * (i > 0), .27 + .05 * (i == 0)), .085) for i, a in enumerate((0, 0, 1.26, 2.5, 3.8, 5.0))]
    k.M = E; on('F', -6.0, FL, 0); shoes(k)                                      # left of the entrance: shelf for sandals, straw hats, broom, rule of the house
    k.M = E; on('L', 5.25, FL + 1.15); card(k, 'poem', (0, -.03, .55), (0, -1, 0), .62, .84); [k.beam(WD, (-.36, -.03, z), (.36, -.03, z), .03, .035) for z in (.12, .98)]; [k.beam(WD, (g * .34, -.03, .12), (g * .34, -.03, .98), .03, .03, up=V(0, 1, 0)) for g in (-1, 1)]
    k.M = move(-6.35, 4.72, FL) @ rotz(38); drum(k); k.M = E; k.M = move(3.42, 5.28, FL) @ rotz(-8); armour(k); k.M = E; k.M = move(-3.42, 5.30, FL) @ rotz(10); armour(k, True, 'lame2', 'lame'); k.M = E
    for g in (-1, 1): on('B', g * 3.0, FL)
    k.M = E
    for x in (-4.5, 4.5):
        for y in (-2.35, 2.35): paperlamp(k, (x, y, 4.05), cord=.86)
    # banners with the crest on both sides of the seat of honour, above the armours
    for g in (-1, 1): card(k, 'crest', (g * 6.0, Y - W / 2 - .10, FL + 2.95 + .35), (0, -1, 0), .9, 1.35, sub=(2, 6), bend=lambda a, b: .025 * np.sin(a * 5 + b * 3)) if False else None

def ball(k, c, r=.09): k.lathe(STR, [(0, -r), (r * .55, -r * .84), (r * .92, -r * .4), (r, 0), (r * .92, r * .4), (r * .55, r * .84), (0, r)], c, 10, (1, .93, .76)); [k.tube(STR, [np.asarray(c) + r * 1.02 * (V(math.cos(t), 0, math.sin(t)) if a else V(0, math.cos(t), math.sin(t))) for t in np.linspace(0, 6.283, 11)], r * .07, 4, (.55, .42, .26), up=V(.3, .9, .1)) for a in (0, 1)]

def shoes(k):
    for zz in (.02, .34, .66): k.box(WD, (0, -.18, zz + .02), (1.7, .34, .035), bev=.006)
    for g in (-1, 0, 1): k.box(WD, (g * .84, -.18, .36), (.035, .34, .72), bev=.005)
    r = np.random.default_rng(5)
    for zz in (.055, .375):
        for i in range(5):
            if r.random() < .25: continue
            x = -.68 + i * .34 + (.0 if i < 2 else .0)
            for g in (-1, 1): p = V(x + g * .055, -.19, zz); t = np.linspace(0, 6.283, 9)[:-1]; k.prism(STR, [(.044 * math.cos(a), .115 * math.sin(a)) for a in t], p, p + UP * .018, V(1, 0, 0), V(0, 1, 0), (.95, .85, .66)); k.tube(PW, [p + V(-.03, .02, .02), p + V(-.008, -.05, .045), p + V(0, -.075, .02)], .005, 4, paint('a5261c' if i % 2 else '2b4066')); k.tube(PW, [p + V(.03, .02, .02), p + V(.008, -.05, .045), p + V(0, -.075, .02)], .005, 4, paint('a5261c' if i % 2 else '2b4066'))
    for x, zz in ((-.45, .70), (.1, .70)): k.lathe(STR, [(.24, 0), (.245, .008), (.13, .075), (.04, .12), (0, .125)], (x, -.18, zz), 14, (.95, .85, .66)); 
    k.cyl(WL, (1.05, -.12, .30), (1.12, -.05, 1.45), .013, seg=6); [k.cyl(STR, (1.05, -.12, .34), (1.05 + a, -.13 + b, .02), .018, .010, seg=4, tint=(.8, .66, .42)) for a, b in ((-.10, 0), (-.05, .03), (0, -.03), (.05, .03), (.10, 0))]

def outside(k):
    """what hangs on the facade: board over the entrance, name plate on its post, lanterns under the eave, a forgotten cup"""
    if k.q: card(k, 'sign', (0, -VY - .05, HD + 1.24), (0, -1, -.15), .80, 1.20); return
    n = unit(V(0, -1, -.16)); c = V(0, -VY + .0, 3.84); up = unit(np.cross(n, V(-1, 0, 0))); up = up if up[2] > 0 else -up; Sx = V(1, 0, 0); w, h = .80, 1.18
    k.prism(WD, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], c - n * .05, c, Sx, up, (.7, .6, .55)); card(k, 'sign', c + n * .004, n, w, h, up=up)
    for a, b, L in (((-w / 2 - .03, -h / 2 - .03), (w / 2 + .03, -h / 2 - .03), 0), ((-w / 2 - .06, h / 2 + .03), (w / 2 + .06, h / 2 + .03), 0), ((-w / 2 - .03, -h / 2), (-w / 2 - .03, h / 2), 1), ((w / 2 + .03, -h / 2), (w / 2 + .03, h / 2), 1)): p, q = c + Sx * a[0] + up * a[1], c + Sx * b[0] + up * b[1]; k.beam(WD, p, q, .11 if not L else .09, .09, bev=.014, up=up if not L else n, tint=(.5, .42, .42), end=(MG, MG) if not L else None, endt=(.8, .72, .6))
    k.snow([c + V(-w / 2, 0, h / 2 + .055), c + V(w / 2, 0, h / 2 + .055)], .13, .05); 
    p = V(1.5 + .26, -Y - W / 2 - .35, FL + 1.42)                                # upright plate with the name of the school, on the outer post
    x = 1.5 + .40; q = V(1.5, -VY + .14 - .095, FL + 1.42); k.box(WL, q, (.30, .035, 1.20), bev=.008, tint=(1, .95, .9)); card(k, 'name', q - V(0, .0185, 0), (0, -1, 0), .285, 1.17); k.snow([q + V(-.14, 0, .60), q + V(.14, 0, .60)], .05, .03)
    for x, y in ((-3.0, -VY - .20), (3.0, -VY - .20)): lantern(k, (x, y, 3.62), r=.19, h=.46, tint=(1., .82, .58), cord=.95)
    for y in (-3.0, 3.0): lantern(k, (-VX - .20, y, 3.62), r=.17, h=.42, tint=(1., .82, .58), cord=.98)
    k.lathe(PW, [(.026, 0), (.046, .02), (.050, .065), (.045, .066), (.04, .03), (0, .025)], (2.6, -VY + .42, FL + .002), 10, paint('5d6b52')); k.cyl(WL, (4.15, -Y - .40, FL + .28), (4.24, -Y - .235, FL + 1.5), .013, seg=6); [k.cyl(STR, (4.15, -Y - .395, FL + .32), (4.15 + a, -Y - .43 + b, FL + .01), .018, .010, seg=4, tint=(.8, .66, .42)) for a, b in ((-.10, 0), (-.05, .03), (0, -.03), (.05, .03), (.10, 0))]
    for i, (x, rz) in enumerate(((-.55, 4), (-.25, -6), (1.0, 3))):                                                 # sandals left on the stone
        for g in (-1, 1): p = V(x + g * .06, -VY - .98 + .02 * g, .205); a = np.linspace(0, 6.283, 9)[:-1]; k.prism(STR, [(.045 * math.cos(t), .12 * math.sin(t)) for t in a], p, p + UP * .02, V(1, 0, 0), V(0, 1, 0), (.95, .85, .66)); k.tube(PW, [p + V(-.03, -.02, .02), p + V(0, .05, .05), p + V(.03, -.02, .02)], .006, 4, paint('2b4066'))

def build(q=0):
    k = Kit(q, 31); base(k); frame(k); [bay(k, n, a, b, 'open' if t == 'half' else t) for n, a, b, t in BAYS]
    for n, a, b, t in BAYS:
        if t == 'half':
            with side(k, n) as s: x = (a + 1.5 if False else (b - .75 if a < 0 else a + .75)); panel(k, 1.5 - W / 2 + .02, x=x + math.copysign(W / 4, x), y=-s.w - .095, z=FL)       # fixed leaf next to the middle bay
    if k.q:
        for d in DOORS:
            with side(k, d[1]) as s: panel(k, 1.5, x=d[2], y=-s.w + d[3], z=FL)
    shell_inside(k); roof(k); furnish(k); outside(k); return k

def col():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); bx = lambda x0, x1, y0, y1, z0, z1: B(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
    B((0, 0, -.21), (2 * VX + 1.1, 2 * VY + 1.1, .82)); bx(-VX, VX, -VY, VY, .15, FL)
    for s, w, L in ((0, VY, 2.1), (270, VX, 1.6)): k.M = rotz(s); bx(-L, L, -w - .41, -w + .1, 0, .585); bx(-L, L, -w - .73, -w + .1, 0, .385); bx(-L - .25, L + .25, -w - 1.42, -w, -.3, .20); k.M = np.eye(4)
    for n, x0, x1, t in BAYS:
        with side(k, n) as s:
            w = s.w; f = (lambda a, b, c, d: bx(a, b, -w - .13, -w + .13, c, d)); f(x0, x1, HD, WT + .2)
            if t in ('wall', 'window'): f(x0, x1, FL - .3, HD)
            if t == 'half': a = (x1 - 1.5, x1) if x0 < 0 else (x0, x0 + 1.5); f(a[0], a[1], FL - .3, HD)
    for n, (a, w, ps) in SIDES.items():
        with side(k, n):
            [bx(x - .13, x + .13, -w - .13, -w + .13, FL - .3, HD) for x in ps[1:-1]] if n in 'FL' else None; wo = VY if n in 'FB' else VX; V0 = VX if n in 'FB' else VY
            for x in (ps if n in 'FB' else ps[1:-1]): xx = x + (.0 if abs(x) < ps[-1] - .1 else math.copysign(wo - w - .14, x)); bx(xx - .1, xx + .1, -wo + .04, -wo + .24, .1, WT)
            bx(-V0, V0, -wo + .04, -wo + .24, WT - .24, WT + .0)
            if n in 'RB': bx(-V0 + .04, V0 - .04, -wo + .04, -wo + .24, FL, FL + .58)
    # furniture
    yb = Y - W / 2; bx(-2.6, 2.6, yb - 1.38, yb, FL - .1, FL + .24); bx(-1.5, -.8, yb - .75, yb - .5, FL, FL + .5); bx(.95, 1.25, yb - .74, yb - .46, FL, FL + .7); bx(-.75, .75, yb - .45, yb, FL + 2.3, FL + 2.95)
    for g in (-1, 1): B((g * 2.18, yb - .98, FL + .55), (.36, .36, .75)); B((g * 3.42, 5.28, FL + .72), (.66, .58, 1.5)); B((g * 2.5, yb - .15, FL + 1.4), (.24, .24, 2.8))
    k.M = move(-6.35, 4.72, FL) @ rotz(38); B((0, 0, .72), (.98, .92, 1.44)); k.M = np.eye(4)
    B((6.55, 4.85, FL + .22), (.44, .44, .48)); B((6.0, 4.45, FL + .12), (.52, .76, .26)); bx(5.44, 7.3, 3.56, 5.4, FL - .1, FL + .045); bx(X - .46, X - .1, 4.68, 5.76, FL, FL + 1.4); B((.58, 3.95, FL + .13), (.18, .48, .27))
    bx(X - .60, X - .1, -3.78, -2.22, FL, FL + .6); bx(X - .34, X - .1, -1.4, 1.4, FL + .2, FL + 1.12); bx(X - .32, X - .1, -5.8, -4.7, FL + .5, FL + 1.72); bx(X - .45, X - .1, 2.2, 3.8, FL, FL + 1.5)
    bx(5.44, 6.56, -Y + .1, -Y + 1.1, FL, FL + .40); B((7.0, -5.5, FL + .16), (.54, .54, .34)); bx(-6.88, -5.12, -Y + .1, -Y + .48, FL, FL + .72)
    for x in PX[1:-1]: bx(x - .17, x + .17, -Y, Y, TB, TB + .50)
    D = ROOF.D; ROOF.col(k, T=.36, us=(-1, -.72, 0, .72, 1), ds=(0, 2.0, D, 5.4, ROOF.dmax), bottom=-.7); XG = ROOF.Gv - .5
    bx(-X + .1, X - .1, -Y + .1, Y - .1, 5.80, 6.02)                                      # the ceiling: nothing falls from the roof into the hall
    d = np.linspace(ROOF.Ex - XG - .6, ROOF.dmax - .05, 6); Yd, Zd = ROOF.Ey - d, ROOF.F(d) + .12
    for g in (-1, 1):                                                          # side gables: a wall .3 thick in the plane of the carving, closed up to the great roof; the lower roof goes on to its foot
        k.prism('col', [(-Yd[0], 5.95), (Yd[0], 5.95)] + list(zip(Yd, Zd)) + [(-a, b) for a, b in list(zip(Yd, Zd))[::-1]], (g * (XG - .16), 0, 0), (g * (XG + .14), 0, 0), V(0, 1, 0), UP)
        zt = float(ROOF.F(D)) + .36 * .95; k.prism('col', [(XG - .1, 5.95), (ROOF.Gv + .06, 5.95), (ROOF.Gv + .06, zt - .02), (XG - .1, zt + .04)], (0, -(ROOF.Ey - D), 0), (0, ROOF.Ey - D, 0), V(g, 0, 0), UP)
    z = float(ROOF.F(ROOF.dmax)); B((0, 0, z + .26), (2 * ROOF.Gv + .2, .42, 1.0)); k.M = move(0, DGY) @ rotz(-90); DG.col(k, T=.30, us=(-1, 0, 1), ds=(0, 1.7, DG.dmax), bottom=-.4); d = np.linspace(.3, DG.dmax - .05, 5); Yd, Zd = DG.Ey - d, DG.F(d) + .10; k.prism('col', [(-Yd[0], 5.0), (Yd[0], 5.0)] + list(zip(Yd, Zd)) + [(-a, b) for a, b in list(zip(Yd, Zd))[::-1]], (DG.Ex - .72, 0, 0), (DG.Ex - .40, 0, 0), V(0, 1, 0), UP); z = float(DG.F(DG.dmax)); B((0, 0, z + .16), (2 * DG.Ex + .4, .34, .72)); k.M = np.eye(4); return k

pi = math.pi
ANCHORS = [('anchor_room', (0, 0, FL + 2.35), dict(half=(X + .10, Y + .10, 2.45))), ('anchor_ring', (0, -.75, FL), dict(half=(5.4, 4.3, 1.))), ('anchor_master', (0, 3.92, FL + .07), dict(rot=0.)), ('anchor_drum', (-6.35, 4.72, FL + 1.02), dict(rot=math.radians(38))),
           *[(f'anchor_lamp_{i + 1}', (x, y, 4.05), dict(radius=8., power=.85)) for i, (x, y) in enumerate(((-4.5, -2.35), (4.5, -2.35), (-4.5, 2.35), (4.5, 2.35)))], *[(f'anchor_lamp_{i + 5}', (g * 2.18, Y - W / 2 - .98, FL + .65), dict(radius=5., power=.55)) for i, g in enumerate((-1, 1))], *[(f'anchor_lamp_{i + 7}', p, dict(radius=7., power=.75)) for i, p in enumerate(((-3., -VY - .2, 3.6), (3., -VY - .2, 3.6), (-VX - .2, -3., 3.6), (-VX - .2, 3., 3.6)))],
           *[(f'anchor_sit_{i + 1}', p, dict(rot=math.radians(r))) for i, (p, r) in enumerate((((0, 3.92, FL + .07), 0), ((-5.6, -2.4, FL), 90), ((-5.6, -.9, FL), 90), ((5.7, -2.6, FL), -90), ((5.7, -1.3, FL), -90), ((6.0, 3.72, FL + .10), 180), ((-5.2, -VY + .5, FL), 0), ((4.6, -VY + .5, FL), 0)))],
           ('anchor_steam', (6.38, 4.85, FL + .52), {}), ('anchor_cat', (5.4, -VY + .55, FL), dict(rot=.4)),
           # the yard, in the frame of the house: ground level y = 0
           ('anchor_ring_yard', (6.6, -11.6, .06), dict(half=(4.4, 2.6, 1.))), ('anchor_dummy_1', (-3.9, -11.4, 0), {}), ('anchor_dummy_2', (-6.2, -10.6, 0), {}), ('anchor_dummy_3', (11.7, 3.2, 0), dict(rot=pi / 2)), ('anchor_dummy_4', (-2.6, 1.2, FL), {}), ('anchor_dummy_5', (2.6, 1.2, FL), {}),
           ('anchor_mat_1', (11.6, -6.4, 0), {}), ('anchor_mat_2', (11.6, -4.4, 0), {}), ('anchor_mat_3', (11.6, -2.4, 0), {}), ('anchor_mat_4', (-1.4, .4, FL), {}), ('anchor_mat_5', (0, .4, FL), {}), ('anchor_mat_6', (1.4, .4, FL), {}),
           *[(f'anchor_target_{i + 1}', (-11.8 + x, 6.9 - .66, 1.05), {}) for i, x in enumerate((-1.2, 0, 1.2))], *[(f'anchor_shoot_{i + 1}', (-11.8 + x, -13.2, 0), dict(rot=pi)) for i, x in enumerate((-1.2, 0, 1.2))],
           ('anchor_plum', (-8.8, -14.3, 0), {}), ('anchor_basin', (-2.7, -9.9, 0), {}), ('anchor_balls', (0, -4.6, FL + 1.3), {})]

# ------------------------------------------------------------------ assembly
def door_objects(main):
    out = []
    for name, n, x, y, slide, pair in DOORS:
        k = Kit(0, 40 + int(name[-1])); panel(k, 1.5, x=0, z=.036, h=HD - FL - .06); o = k.finish(name, ao=.5, samples=10, strength=.5, ground=None); evenpaper(o); a, w, _ = SIDES[n]; o.location = rotz(a)[:3, :3] @ V(x, -w + y, FL); o.rotation_euler.z = math.radians(a); o['slide'] = float(slide); o.parent = main
        if pair: o['pair'] = pair
        out.append(o)
    return out
def save(part, objs): bpy.data.libraries.write(os.path.join(os.environ['DOJO_TMP'], part + '.blend'), set(objs)); print(f'[saved] {part}')
def evenpaper(o, k=.97):
    """paper lit from behind carries no shade of its own: the baked occlusion is taken off the sheets"""
    me = o.data; s = [i for i, m in enumerate(me.materials) if m and m.name.split('.')[0] == SH]; at = me.color_attributes.get('Color')
    if s and at:
        for p in me.polygons:
            if p.material_index in s:
                for l in p.loop_indices: at.data[l].color = (k, k * .985, k * .95, 1)
def triple(name, f, cf, anchors=(), **o):
    o = {'ao': 1.6, 'samples': 16, **o}; main = f(0).finish(name, **o); lod = f(1).finish(name + '_lod1', **{**o, 'samples': 8}); c = cf().finish_col(name + '_col'); [C.empty(a, p, main, half=(e := dict(ex)).pop('half', None), rot_z=e.pop('rot', 0), **e) for a, p, ex in anchors]; return [main, lod, c, *main.children]

def make(part):
    t = time.time(); C.reset(); T.materials()
    keep = C.mat; C.mat = lambda n: bpy.data.materials.get(n) or keep(n)
    if part == 'building': objs = triple('dojo_a', build, col, ANCHORS, ao=1.7, samples=18, strength=.85, floor=.28); [evenpaper(o) for o in objs[:2]]; objs += door_objects(objs[0])
    elif part == 'yard': import dojo_yard as D; objs = D.make(triple)
    else: import dojo_props as D; objs = D.make(triple)
    save(part, objs); print(f'[time] {part} {time.time() - t:.1f} s')

def load(part):
    with bpy.data.libraries.load(os.path.join(os.environ['DOJO_TMP'], part + '.blend')) as (src, dst): dst.objects = src.objects
    for o in dst.objects: bpy.context.scene.collection.objects.link(o)
    for o in dst.objects:
        if o.data:
            for s in o.material_slots:
                n = s.material.name.split('.')[0] if s.material else None
                if n: s.material = bpy.data.materials.get(n) if n in (AT, FLOOR) else C.mat(n)
    return [o for o in dst.objects if not o.parent]

def compact(path):
    """arch_landmarks_kit.compact_glb plus the embedded images it does not know about"""
    import json, struct
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; im = [B[(v := J['bufferViews'][i['bufferView']]).get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for i in J.get('images', [])]; compact_glb(path)
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); out = bytearray(b[28 + n:])
    for i, d in zip(J.get('images', []), im): J['bufferViews'].append(dict(buffer=0, byteOffset=len(out), byteLength=len(d))); i['bufferView'] = len(J['bufferViews']) - 1; out += d; out += b'\0' * (-len(out) % 4)
    J['buffers'] = [dict(byteLength=len(out))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(out)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(out), 0x004E4942) + bytes(out)); print(f'[images] {len(im)} kept, {(28 + len(j) + len(out)) / 1e6:.2f} MB')

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; parts = [a for a in argv if not a.startswith('--')]
    sys.modules['dojo'] = sys.modules['__main__']
    for p in parts: make(p)
    if '--publish' in argv:
        C.MODELS = os.environ['DOJO_TMP']
        for f, ps in (('dojo', ('building', 'yard')), ('dojo_props', ('props',))):
            if all(os.path.exists(os.path.join(os.environ['DOJO_TMP'], p + '.blend')) for p in ps): C.reset(); T.materials(('floor', 'atlas') if f == 'dojo' else ('atlas',)); tops = [o for p in ps for o in load(p)]; compact(C.export(f, tops, embed=True))
