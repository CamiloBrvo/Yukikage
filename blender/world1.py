"""The first valley (640 m, version 1): its ground, house pads, streets, stairs and trails. Everything that stood in version 1 keeps its coordinates and its height because
this file still computes the same ground, sample by sample. level.py puts it into the big world (terrain_land.py). Edit house pads here; new places belong in terrain_plan.py."""
import math, os, random, re
import numpy as np
from terrain_kit import PI, sm, lerp, noise, fbm, blur, solve, grid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
random.seed(20); rng = np.random.default_rng(20)
R = random.uniform
globals().update(grid(641, 640.0))

# ------------------------------------------------------------------ macro terrain
def lake_sd(x, z):
    """about metres to the shoreline, negative in the water"""
    q = np.hypot(x / 75, (z + 40) / 66); calm = np.exp(-(x / 20) ** 2) * sm(-10, 15, z)
    return (q - 1) * 69 + (fbm(x / 58 + 3.3, z / 58, 5, 2) * 27 + fbm(x / 19, z / 19, 7, 2) * 4) * (1 - calm) - 3.4 * calm
SD = lake_sd(X, Z)
STREET_Z = [30, 34, 44, 54, 57, 64, 67.5, 75, 78, 86, 90, 98, 101, 108, 111, 118, 121, 128, 131, 139, 144, 163.2, 220]
STREET_Y = [1.12, 1.16, 1.7, 1.8, 2.1, 2.5, 3.5, 4.0, 5.0, 5.5, 6.1, 6.2, 7.2, 7.35, 8.2, 8.75, 9.7, 10.2, 11.2, 11.75, 12.0, 20.0, 21.5]
def macro():
    wet = -4.0 * np.tanh(.3 * np.maximum(-SD, 0) / 4) + noise(X / 13, Z / 13, 9) * .35 * sm(8, 20, -SD)
    d = np.maximum(SD, 0); shore = 1.5 * (1 - np.exp(-d / 4.5)); hills = fbm(X / 75, Z / 75, 20, 4) * 9 * sm(8, 70, d) + noise(X / 19, Z / 19, 31) * .55 * sm(4, 20, d)
    north = shore + .085 * np.maximum(d - 6, 0) + hills
    vz = np.interp(Z, [30, 45, 60, 100, 145, 170, 210], [1.3, 1.8, 2.7, 7, 12.5, 18, 23]); east = 1 - .62 * sm(24, 84, X) * (1 - sm(100, 165, Z))
    south = np.minimum(shore * 1.5, 1.2) + (vz - 1.2) * east + hills * lerp(.25, .8, sm(25, 90, np.abs(X)))
    land = lerp(north, south, sm(18, 62, Z)) + (6 + 17 * (1 - np.abs(noise(X / 60, Z / 60, 33))) ** 2) * sm(125, 208, RAD) ** 1.5
    return np.where(SD < 0, wet, np.maximum(land, shore * .55))
def erode(n=200, steps=46):
    """stream-power erosion (implicit, steepest descent) of a ring of uplift that drains into the valley -> ridges and ravines, 0..~1"""
    ce = S / (n - 1); a = np.linspace(-S / 2, S / 2, n); x, z = np.meshgrid(a, a); r = np.hypot(x, z); rr = r + 44 * fbm(x / 95, z / 95, 40, 3)
    up = np.where(rr > 212, .55 + .75 * sm(212, 300, rr) + .5 * fbm(x / 70, z / 70, 50, 3), 0).ravel(); fixed = (rr <= 212).ravel(); E = rng.random(n * n) * .6 * ~fixed + .02 * np.maximum(rr.ravel() - 212, 0)
    ids = np.arange(n * n).reshape(n, n); off = [(dj, di) for dj in (-1, 0, 1) for di in (-1, 0, 1) if dj or di]
    for _ in range(steps):
        g = np.pad(E.reshape(n, n), 1, constant_values=1e9); ip = np.pad(ids, 1); best = np.zeros((n, n)); rec = ids.copy(); L = np.ones((n, n))
        for dj, di in off:
            q = (slice(1 + dj, n + 1 + dj), slice(1 + di, n + 1 + di)); l = ce * math.hypot(dj, di); sl = (g[1:-1, 1:-1] - g[q]) / l; m = sl > best; best[m] = sl[m]; rec[m] = ip[q][m]; L[m] = l
        rec, L = rec.ravel().tolist(), L.ravel(); order = np.argsort(E).tolist(); A = [1.0] * (n * n)
        for i in reversed(order):
            k = rec[i]
            if k != i: A[k] += A[i]
        F = (.62 * np.sqrt(np.array(A)) / L).tolist(); e = (E + up * 2.2).tolist(); fx = fixed.tolist(); Ll = L.tolist()
        for i in order:
            k = rec[i]
            if fx[i]: e[i] = 0.0
            elif k != i: e[i] = min((e[i] + F[i] * e[k]) / (1 + F[i]), e[k] + 1.12 * Ll[i])
        E = np.array(e)
    return E.reshape(n, n), rr
def mountains():
    E, rr = erode(); th = np.arctan2(X, -Z)                                                    # 0 = north, + = east
    amp = 104 + 18 * noise(1.9 * np.sin(th) + 5, 1.9 * np.cos(th) + 9, 60) + 10 * np.sin(5 * th + .6)
    amp = amp * (1 - .5 * np.exp(-(th / .30) ** 2)) + 24 * np.exp(-((th - .8) / .26) ** 2) + 18 * np.exp(-((th + .72) / .25) ** 2)       # saddle due north: the volcano shows there
    amp = amp * (1 - .5 * np.exp(-((PI - np.abs(th)) / .2) ** 2))                               # and a dip behind the pagoda, whose silhouette needs the sky
    E = np.maximum(up(E), 0) / np.percentile(E[(rr > 255) & (rr < 312)], 97); E = np.where(E > .8, .8 + .34 * np.tanh((E - .8) / .34), E); rf = RAD + 44 * fbm(X / 95, Z / 95, 40, 3)
    crag = (1 - np.abs(noise(X / 15, Z / 15, 70))) ** 2 * 5 + (1 - np.abs(noise(X / 7, Z / 7, 71))) ** 2 * 2.2
    m = amp * E + crag * sm(.06, .3, E); ph = m / 17 + 1.6 * noise(X / 46, Z / 46, 72) + .25 * noise(X / 12, Z / 12, 73)
    m = m + 17 * .9 / (2 * PI) * np.sin(2 * PI * ph) * sm(6, 22, m) * np.clip(.75 + .6 * noise(X / 33, Z / 33, 74), .25, 1)                       # broken ledges that hold the snow
    return m + 15 * sm(0, 9.5, rf - 210 - 5 * noise(X / 17, Z / 17, 81))
BASE = macro() + mountains()

# ------------------------------------------------------------------ constraints
C, M = np.zeros_like(X), np.zeros_like(X, bool)
def fix(mask, val): C[mask] = (np.broadcast_to(val, X.shape))[mask]; M[mask] = True
PATHS, PD, PMASK = [], np.full_like(X, 60.0), np.zeros_like(X)                                 # PD: metres to the nearest path edge
def path(name, pts, half, paint=1.0, heights=None, smooth=4, edge=.9, hold=0.0):
    """books a walkable band. Heights: given (function of the resampled points) or the smoothed macro terrain pinned to what is already fixed."""
    global PD, PMASK
    q = resample(pts, 1, smooth); D, T = along(q)
    if heights is not None: h = heights(q)
    else:
        h = np.array([bil(BASE, *p) for p in q]); h = np.maximum(h, 1.05); p = np.pad(h, 14, mode='edge'); ker = np.exp(-np.linspace(-2.2, 2.2, 29) ** 2); h = np.convolve(p, ker / ker.sum(), 'valid')
        pin = [(k, C[int(round(p[1] + S / 2)), int(round(p[0] + S / 2))]) for k, p in enumerate(q) if M[int(round(p[1] + S / 2)), int(round(p[0] + S / 2))]]
        if pin: ks = [k for k, _ in pin]; h = h + np.interp(np.arange(len(h)), ks, [v - h[k] for k, v in pin]); 
        for _ in range(400):                                                                   # walkable everywhere: at most 28 %
            g = np.diff(h); ex = np.clip(g, -.28, .28) - g
            if np.abs(ex).max() < 1e-3: break
            h[1:] += ex * .5; h[:-1] -= ex * .5
            for k, v in pin: h[k] = v
    H = np.interp(T, np.arange(len(h)), h); m = (D < half + .6) & ~(M if heights is None else np.zeros_like(M)); fix(m, H); PD = np.minimum(PD, D - half)
    if paint: PMASK = np.maximum(PMASK, paint * (1 - sm(half - edge * .5, half + edge, D + noise(X / 3.1, Z / 3.1, 90) * .5)))
    PATHS.append((name, q, half)); return q

# the street
zs = np.linspace(33, 145, 57); street_pts = [(3.0 * math.sin(2 * PI * (z - 46) / 98) * float(sm(44, 58, z)) * float(1 - sm(132, 144, z)), z) for z in zs]
street_q = resample(street_pts, 1, 3); street_y = lambda z: float(np.interp(z, STREET_Z, STREET_Y))
def street_at(z):
    """axis x, unit tangent angle (direction of travel south)"""
    k = int(np.clip(np.searchsorted(street_q[:, 1], z), 2, len(street_q) - 3)); x = float(np.interp(z, street_q[:, 1], street_q[:, 0])); t = street_q[k + 2] - street_q[k - 2]; return x, math.atan2(t[0], t[1])

OBJ, BOOK, HOUSES = {}, [], []
SIZE = {}
_cat = open(os.path.join(ROOT, "src/core/catalog.js")).read()
for nme, fl, sz in re.findall(r"(\w+): A\('(\w+)', \[([^\]]+)\]", _cat): SIZE[nme] = [float(v) for v in sz.split(',')]

def pad(name, x, z, ry, y, margin=1.0, front=0.0):
    """level ground for a building"""
    w, h, d = SIZE[name]; lx, lz = local(x, z, ry); fix((np.abs(lx) < w / 2 + margin) & (lz > -d / 2 - margin) & (lz < d / 2 + margin + front), y); HOUSES.append(dict(name=name, x=x, z=z, ry=ry, y=y, w=w, h=h, d=d)); return HOUSES[-1]
FACADE = 6.5
def on_street(name, side, z):
    w, h, d = SIZE[name]; x, t = street_at(z); nx, nz = side * math.cos(t), -side * math.sin(t); k = FACADE + d / 2; return pad(name, x + nx * k, z + nz * k, math.atan2(-nx, -nz), street_y(z), .8)

# square and lakeside (y 1.7)
fix(rect_sd(0, 47, 13, 6.5) < 3, 1.7); fix((np.hypot(X + 21, Z - 46) < 9), 1.7)
SQ = dict(minka=pad('minka_a', -21.5, 47.5, PI / 2, 1.75), east=pad('machiya_c', 23.5, 53, -PI / 2, 1.85))
# houses of the street: [side(+1 east), z]
W_ = [('machiya_b', 61), ('machiya_c', 71.7), ('machiya_a', 81.4), ('machiya_a', 114.2), ('machiya_c', 123.9), ('machiya_b', 134.6)]
E_ = [('machiya_a', 60), ('machiya_b', 71.4), ('machiya_c', 82.1), ('machiya_b', 115.2), ('machiya_a', 126.6), ('machiya_c', 136.3)]
ST_W = [on_street(n, -1, z) for n, z in W_]; ST_E = [on_street(n, 1, z) for n, z in E_]
# plaza with the well (west of the crossing), lane houses, storehouses behind
fix(rect_sd(-15, 93, 10, 5.2) < .5, 6.2)
LANE = [(2, 94.2), (18, 94), (36, 93.2), (48, 91), (60, 87.2), (73, 84), (80, 83.6)]
lane_y = lambda q: np.interp(q[:, 0], [0, 6, 14, 28, 44, 60, 74, 82], [6.2, 6.15, 5.7, 4.6, 3.6, 2.2, 1.2, 1.15])
LH = [pad('machiya_a', 23, 85.2, 0, 5.05, .8), pad('machiya_b', 34.6, 84.8, .03, 4.2, .8), pad('machiya_c', 24, 102.6, PI, 4.95, .8), pad('minka_a', 36.2, 101.6, PI + .04, 4.1, .8)]
ST = [pad('storehouse_a', -23.5, 66, .1, 3.6), pad('storehouse_a', 24, 69, -PI / 2, 3.0), pad('storehouse_a', -25, 104, PI / 2 - .1, 7.4), pad('storehouse_a', 24.5, 122, -PI / 2, 8.2), pad('storehouse_a', -24.5, 131, PI / 2, 11.2)]
# gate
gx, gt = street_at(104.5); GATE = pad('gate_a', gx, 104.5, gt + PI, 7.2, 1.0)
path('street', street_pts, 4.0, 1.0, lambda q: np.array([street_y(z) for z in q[:, 1]]), 3)
fix(rect_sd(0, 40, 5, 4.5) < 0, np.interp(Z, STREET_Z, STREET_Y)); PMASK = np.maximum(PMASK, 1 - sm(-1, 1, rect_sd(0, 47, 12, 5.5) + noise(X / 4, Z / 4, 91)))
PD = np.minimum(PD, rect_sd(0, 47, 12, 5.5))
# grand stairs to the pagoda terrace: 8 rows of 3
STAIRS = []                                                                                     # (x, z, ry (front = low side), y)
def stair_h(z): return np.interp(z, [144, 163.2, 163.3], [12.0 - .13, 20.0 - .13, 20.0])
fix((np.abs(X) < 7.4) & (Z > 144.4) & (Z < 163.6), stair_h(Z)); fix((np.abs(X) < 7.4) & (Z > 142.6) & (Z <= 144.4), 12.0); PD = np.minimum(PD, rect_sd(0, 153.6, 5.2, 10))
for i in range(8):
    for k in (-1, 0, 1): STAIRS.append((k * 3.4, 144 + 1.2 + 2.4 * i, PI, 12.0 + i))
TERR = 20.0; fix(rect_sd(0, 185, 31, 21.4) < .4, TERR); PD = np.minimum(PD, rect_sd(0, 176, 12, 12)); PMASK = np.maximum(PMASK, 1 - sm(-1, 1.2, np.minimum(rect_sd(0, 176, 9, 12.5), rect_sd(-4, 181, 14, 4)) + noise(X / 4, Z / 4, 92)))
PAG = pad('pagoda_a', 0, 183, PI, TERR); HALL = pad('hall_a', -20.5, 184, PI / 2, TERR); BELL = pad('belltower_a', 20, 175, -PI / 2, TERR)
# steps in the street, below the gate: 1 m
for k in (-1, 0): x0, t0 = street_at(99.4); STAIRS.append((*world(x0, 99.4, t0 + PI, k * 3.4 + 1.7, 0), t0 + PI, 6.2))
_x, _t = street_at(99.4); _lx, _lz = local(_x, 99.4, _t); fix((np.abs(_lx) < 4.6) & (np.abs(_lz) < 1.5), np.where(_lz < -.75, 6.2, np.clip(6.2 + (_lz + 1.2) / 2.4, 6.2, 7.2) - .1))
path('lane_east', LANE, 2.2, .85, lane_y, 3)
# koi garden (x 74..114, z 58..98), level 1.15, pond at the lake level
GX, GZ, GH = 94, 78, 20
def pond_sd(x, z): a, b = np.hypot(x - 89.5, z - 71) - 6.3, np.hypot(x - 101.5, z - 77) - 6.0; k = 4.0; h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return lerp(b, a, h) - k * h * (1 - h) + noise(np.asarray(x) / 3.7, np.asarray(z) / 3.7, 95) * .55
PSD = pond_sd(X, Z); fix(rect_sd(GX, GZ, GH, GH) < 1.3, 1.15 + np.maximum(noise(X / 7, Z / 7, 96), 0) * .9 * sm(1.5, 5, PSD) * sm(1, 4, -rect_sd(GX, GZ, GH, GH)) * (1 - sm(80, 83, Z)))
fix(PSD < 2.2, np.clip(PSD * .62, -1.35, 1.15))
TEA = pad('teahouse_a', 101, 91.2, PI, 1.15, 1.0, .6)
_q = np.array([(74., 84), (84, 84.6), (96, 85.4), (101, 85.4)]); 
path('garden', _q, 1.1, .7, lambda q: np.full(len(q), 1.15), 3)
BK = (95.3, 74.0); BKD = math.atan2(-.447, .894); BRK = pad('bridge_koi', *BK, BKD, 0); HOUSES.pop()      # restore the pond under the bridge afterwards
fix((PSD < 2.2), np.clip(PSD * .62, -1.35, 1.15))
for s in (-1, 1): ex, ez = world(*BK, BKD, 0, s * 5.1); fix(np.hypot(X - ex, Z - ez) < 1.3, .62)
path('garden_n', [(84, 84.6), (88, 82.5), world(*BK, BKD, 0, 5.2)], .8, .6, None, 2); path('garden_n2', [world(*BK, BKD, 0, -5.2), (100, 66), (106, 64)], .8, .6, None, 2)
# dojo (x 42..70, z 110..134)
DJ = 7.6; fix(rect_sd(56, 122, 14, 12) < 1.4, DJ); DOJO = pad('minka_a', 56, 128.2, PI, DJ); path('lane_dojo', [(47, 91.2), (49, 97), (54, 103), (56, 109.5)], 1.7, .8, None, 2)
PD = np.minimum(PD, rect_sd(56, 117, 9, 5)); PMASK = np.maximum(PMASK, .7 * (1 - sm(-1, 1.5, rect_sd(56, 117, 9, 4.5) + noise(X / 4, Z / 4, 93))))
# shrine clearing, farm, camp, ledge
SHR = (-95, 45); SY = 5.6; fix(np.hypot(X - SHR[0], Z - SHR[1]) < 10 + 2 * noise(X / 8, Z / 8, 97), SY); SHRINE = pad('shrine_well', *SHR, PI / 2 - .25, SY)
FARM = (-60, 150); FY = 13.2; fix(rect_sd(-60, 152, 13, 10, .15) < 0, FY); FARMH = pad('minka_a', -62, 155, .15 + PI, FY); FARMS = pad('storehouse_a', -49.5, 156.5, PI - .2, FY)
CAMP = (-115, -105); CY = 9.0; fix(np.hypot(X - CAMP[0], Z - CAMP[1]) < 18 + 3 * noise(X / 9, Z / 9, 98), CY + .35 * noise(X / 7, Z / 7, 99))
LEDGE = (140, -135); LY = 31.0; fix(np.hypot(X - LEDGE[0], Z - LEDGE[1]) < 11.5 + 1.5 * noise(X / 7, Z / 7, 100), LY)
T0 = (98., -90.); TY = 8.0
# stair path: 4 rows up to the torii, then four flights with landings between them
def flight(p, ang, n, y, small=()):
    """n chained steps_a from p along ang (0 = +z). Returns the end point and height."""
    f = np.array([math.sin(ang), math.cos(ang)])
    for i in range(n): c = p + f * (1.2 + 2.4 * i); STAIRS.append((c[0], c[1], ang + PI, y + i))
    L = n * 2.4; lx, lz = local(p[0], p[1], ang); fix((np.abs(lx) < 2.7) & (lz > .45) & (lz < L + .1), y + np.clip(lz / 2.4, 0, n) - .15); global PD, PMASK; sd = np.maximum(np.abs(lx) - 1.8, np.maximum(-lz, lz - L)); PD = np.minimum(PD, sd); PMASK = np.maximum(PMASK, .6 * (1 - sm(-.3, .8, sd))); PATHS.append(('stairs', np.array([p + f * v for v in np.linspace(0, L, 8)]), 1.8)); return p + f * L, y + n
def landing(p, y, r=2.6): global PD, PMASK; d = np.hypot(X - p[0], Z - p[1]); fix(d < r + .5, y); PD = np.minimum(PD, d - r); PMASK = np.maximum(PMASK, .65 * (1 - sm(r - .8, r + .6, d + noise(X / 2, Z / 2, 94) * .4)))
u = np.array(LEDGE) - np.array(T0); u /= np.hypot(*u); A0 = math.atan2(u[0], u[1]); tp = np.array(T0); FLIGHTS = []
landing(tp, TY, 3.2); p0 = tp - u * (2.6 + 9.6); landing(p0 - u * 1.8, 4.0, 2.4); flight(p0, A0, 4, 4.0); LOWER = p0 - u * 2
p, y = tp + u * 3.2, TY; phi = math.radians(46); SMALL = []
for i, n in enumerate((6, 6, 6, 5)):
    a = A0 + (phi if i % 2 else -phi); SMALL.append((*(p + .9 * np.array([math.sin(a), math.cos(a)])), a, y + .4)); p1, y1 = flight(p, a, n, y); SMALL.append((*((p + p1) / 2), a, y + n / 2 - .1)); FLIGHTS.append((p, p1, a, y, n)); p, y = p1, y1
    if i < 3: nxt = p + u * 3.6; landing((p + nxt) / 2, y, 2.6); p = nxt
SMALL.append((*(p + .4 * u), A0, LY)); ENTRY = p; landing(p + u * 1.2, LY, 2.4)
# trails (they pin themselves to everything fixed above)
path('shore_west', [(-12, 46), (-30, 38.5), (-46, 37), (-64, 27), (-80, 12), (-93, -10), (-96, -35), (-93, -58), (-98, -78), (-108, -92)], 1.6, .62)
path('shore_east', [(8, 43.4), (17, 41.4), (30, 40.4), (50, 34), (68, 20), (84, 2), (93, -20), (95, -42), (90, -62), tuple(LOWER)], 1.6, .62)
path('shore_north', [(-112, -110), (-92, -119), (-66, -124), (-34, -129), (0, -126), (34, -122), (60, -108), (78, -92), tuple(LOWER)], 1.5, .58)
path('trail_shrine', [(-62, 29), (-73, 38), (-82, 46), (-86, 47.2), (-90, 46.4)], 1.4, .6, None, 3)
path('lane_west', [(-4, 94), (-15, 94), (-27, 93), (-40, 98), (-50, 110), (-55, 125), (-57, 142)], 1.7, .72)
path('trail_bamboo', [(-50, 109), (-66, 107), (-80, 112), (-92, 108), (-104, 98), (-108, 80), (-103, 62), (-97, 51)], 1.4, .6)
path('trail_terrace', [(-54, 145), (-42, 152), (-38, 166), (-31, 171), (-20, 172)], 1.4, .6)
path('trail_dojo_east', [(70.5, 100), (60, 98), (52, 98.5)], 1.2, .5, None, 2)
# island and bridge landing
isd = np.hypot(X, Z + 40) - 16.3 - .8 * noise(X / 6, Z / 6, 101); isd = np.minimum(isd, rect_sd(0, -23, 2.6, 3.4) - .5); ISL = np.clip(1.0 - np.maximum(isd, 0) * .85, -4, 1.0); m = isd < 5.5; fix(m, np.maximum(ISL, BASE)); fix(np.hypot(X, Z + 40) < 13, 1.0); PMASK = np.maximum(PMASK, .8 * (1 - sm(0, 1, np.maximum(np.abs(X) - 1.6, np.abs(Z + 26) - 6))))


# ------------------------------------------------------------------ blend
H = solve(BASE, C, M); Hs = blur(H, 2); H = np.where(M, H, lerp(H, Hs, .8))
