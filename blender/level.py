"""Yukikage level: height field, masks and full placement -> public/layout.json + public/field.bin + docs/renders/level_map.png
Pure numpy, no bpy needed:  /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/level.py
(also runs as  Blender -b --factory-startup -P blender/level.py)
How it works: a macro terrain, then exact constraints (streets, stairs, house pads, clearings) and a screened Poisson fill that blends
them into the terrain, then the placement which samples the final surface and books every footprint so nothing overlaps."""
import json, math, os, random, struct, zlib
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N, S = 641, 640.0
PI = math.pi
random.seed(20); rng = np.random.default_rng(20)
ax = np.linspace(-S / 2, S / 2, N); X, Z = np.meshgrid(ax, ax)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t
R = random.uniform

# ------------------------------------------------------------------ noise
def _grad(seed):
    r = np.random.default_rng(seed); a = r.random((256, 256)) * 2 * PI; return np.cos(a), np.sin(a)
_G = {}
def noise(x, z, seed=0):
    """gradient noise, about -1..1"""
    if seed not in _G: _G[seed] = _grad(seed)
    gx, gz = _G[seed]; x = np.asarray(x, float); z = np.asarray(z, float); i, j = np.floor(x).astype(int), np.floor(z).astype(int); a, b = x - i, z - j
    u, v = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10)
    g = lambda p, q: gx[(j + q) & 255, (i + p) & 255] * (a - p) + gz[(j + q) & 255, (i + p) & 255] * (b - q)
    return 1.5 * lerp(lerp(g(0, 0), g(1, 0), u), lerp(g(0, 1), g(1, 1), u), v)
def fbm(x, z, seed=0, o=4):
    s = 0; a = .5
    for k in range(o): s = s + a * noise(x, z, seed + k); x, z = x * 1.6 + z * 1.2 + 7.1, z * 1.6 - x * 1.2 + 3.7; a *= .5
    return s
def blur(a, n=1):
    for _ in range(n): p = np.pad(a, 1, mode='edge'); a = (4 * p[1:-1, 1:-1] + 2 * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) + p[:-2, :-2] + p[2:, 2:] + p[:-2, 2:] + p[2:, :-2]) / 16
    return a

# ------------------------------------------------------------------ macro terrain
RAD = np.hypot(X, Z)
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
def up(a):
    """bicubic-ish upsampling of a coarse square grid to the level grid"""
    n = a.shape[0]; t = np.linspace(0, n - 1, N); i = np.clip(t.astype(int), 0, n - 2); f = t - i; ix = [np.clip(i + k, 0, n - 1) for k in (-1, 0, 1, 2)]; w = [(-f + 2 * f * f - f ** 3) / 2, (2 - 5 * f * f + 3 * f ** 3) / 2, (f + 4 * f * f - 3 * f ** 3) / 2, (-f * f + f ** 3) / 2]
    b = sum(a[:, k] * v for k, v in zip(ix, w)); return sum(b[k, :] * v[:, None] for k, v in zip(ix, w))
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
def local(x, z, ry, px=X, pz=Z):
    c, s = math.cos(ry), math.sin(ry); dx, dz = px - x, pz - z; return c * dx - s * dz, s * dx + c * dz
def world(x, z, ry, lx, lz): c, s = math.cos(ry), math.sin(ry); return x + c * lx + s * lz, z - s * lx + c * lz
def rect_sd(x, z, hw, hd, ry=0, px=X, pz=Z): lx, lz = local(x, z, ry, px, pz); a, b = np.abs(lx) - hw, np.abs(lz) - hd; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0)
def bil(f, x, z):
    u = min(max((x / S + .5) * (N - 1), 0), N - 1.001); v = min(max((z / S + .5) * (N - 1), 0), N - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
    return (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b
def resample(pts, step=1.0, smooth=4):
    p = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(int(d[-1] / step), 2); t = np.linspace(0, d[-1], n + 1); q = np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
    for _ in range(int(smooth * smooth * 2)): q[1:-1] = .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]
    return q
def along(q):
    """distance to the polyline q and arc index (float) for the whole grid"""
    D, T = np.full_like(X, 1e9), np.zeros_like(X); lo, hi = q.min(0) - 26, q.max(0) + 26; j0, j1 = [int(np.clip(v + S / 2, 0, N - 1)) for v in (lo[1], hi[1])]; i0, i1 = [int(np.clip(v + S / 2, 0, N - 1)) for v in (lo[0], hi[0])]; w = (slice(j0, j1 + 1), slice(i0, i1 + 1)); x, z, d, t = X[w], Z[w], D[w], T[w]
    for k in range(len(q) - 1):
        a, b = q[k], q[k + 1] - q[k]; u = np.clip(((x - a[0]) * b[0] + (z - a[1]) * b[1]) / (b @ b), 0, 1); e = np.hypot(x - a[0] - u * b[0], z - a[1] - u * b[1]); m = e < d; d[m] = e[m]; t[m] = k + u[m]
    return D, T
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
import re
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

# ------------------------------------------------------------------ blend: screened Poisson on the height difference
def solve(L=9.0, it=700):
    d = np.where(M, C - BASE, 0.0); f = d.copy(); k = 1 / (1 + 1 / (4 * L * L)) / 4
    for _ in range(it): p = np.pad(d, 1, mode='edge'); d = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * k; d[M] = f[M]
    return BASE + d
H = solve(); Hs = blur(H, 2); near = sm(0, 1, blur(M.astype(float), 3)); H = np.where(M, H, lerp(H, Hs, .8)); 
gyy, gxx = np.gradient(H); SLOPE = np.degrees(np.arctan(np.hypot(gxx, gyy)))
h = lambda x, z: float(bil(H, x, z)); slope = lambda x, z: float(bil(SLOPE, x, z))

# ------------------------------------------------------------------ placement
GRID = {}
# measured on the real models (tools/level-probe.mjs), in the house frame: half width of the walls, back line, front line where props can stand, front door x, back door x, eave lamps [(x, z, underside of the eave)]
HM = dict(machiya_a=(3.4, -3.85, 3.95, 1.5, 1.7, [(-2.9, 4.3, 2.9), (2.95, 4.3, 2.9)]), machiya_b=(4.4, -3.45, 3.9, -.6, -2.1, [(-3.5, 3.85, 2.9), (3.5, 3.85, 2.9)]), machiya_c=(2.6, -3.9, 4.45, 0, None, [(-1.9, 4.45, 2.8), (1.9, 4.45, 2.8)]),
          minka_a=(5.0, -3.4, 3.65, 2.75, -1.9, [(-3.4, 3.85, 3.02), (4.7, 3.85, 3.02)]), teahouse_a=(4.7, -4.3, 4.55, 0, None, [(-3.6, 4.05, 3.0), (3.6, 4.05, 3.0)]), storehouse_a=(2.55, -3.2, 3.3, 0, None, []))
FZ = lambda ho: HM[ho['name']][2] if ho['name'] in HM else ho['d'] / 2
BACKX = dict(machiya_a=-1.9, machiya_b=2.0, minka_a=2.6)
def book(x, z, hw, hd, ry=0.0, tag=''):
    """reserves an oriented rectangle"""
    r = math.hypot(hw, hd); it = (x, z, hw, hd, ry, r, tag); BOOK.append(it)
    for i in range(int((x - r) // 8), int((x + r) // 8) + 1):
        for j in range(int((z - r) // 8), int((z + r) // 8) + 1): GRID.setdefault((i, j), []).append(it)
def gap(x, z, r=0.0, ignore=()):
    """metres from a disc to the nearest booking (capped at 8)"""
    best = 8.0; seen = set()
    for i in range(int((x - r - 8) // 8), int((x + r + 8) // 8) + 1):
        for j in range(int((z - r - 8) // 8), int((z + r + 8) // 8) + 1):
            for it in GRID.get((i, j), ()):
                if id(it) in seen or it[6] in ignore: continue
                seen.add(id(it)); c, s = math.cos(it[4]), math.sin(it[4]); dx, dz = x - it[0], z - it[1]; a, b = abs(c * dx - s * dz) - it[2], abs(s * dx + c * dz) - it[3]; d = math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) - r
                if d < best: best = d
    return best
def tilt_of(x, z, ry, k=1.0, e=.6):
    nx, ny, nz = h(x - e, z) - h(x + e, z), 2 * e, h(x, z - e) - h(x, z + e); l = math.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / l * k, ny / l, nz / l * k; c, s = math.cos(ry), math.sin(ry); lx, lz = c * nx - s * nz, s * nx + c * nz
    l = math.sqrt(lx * lx + ny * ny + lz * lz); return math.atan2(lz / l, ny / l), -math.asin(lx / l)
def put(name, x, z, ry=0.0, s=1.0, y=None, tilt=0.0, bookit=True, sink=0.0, lift=0.0, tag=None):
    x, z, ry = float(x), float(z), float(ry); w, hh, d = [v * s for v in SIZE[name]]
    if y is None:
        if tilt >= .5: y = h(x, z)
        else: r = .5 if name in TREES else 1; pts = [world(x, z, ry, a * w * .42 * r, b * d * .42 * r) for a in (-1, 0, 1) for b in (-1, 0, 1)] if name not in TREES else [(x + a * .45, z + b * .45) for a in (-1, 0, 1) for b in (-1, 0, 1)]; hs = [h(*q) for q in pts]; y = min(hs) * .8 + h(x, z) * .2
        y -= sink
    tx, tz = tilt_of(x, z, ry, tilt, max(.6, min(w, d) * .4)) if tilt else (0, 0)
    if tilt:                                                                                   # settle until no corner hangs in the air
        up_ = max(y + math.tan(tz) * a * w - math.tan(tx) * b * d - h(*world(x, z, ry, a * w, b * d)) for a in (-.4, 0, .4) for b in (-.4, 0, .4)); y -= min(max(0, up_ - .08), hh * .22 if name[:4] == 'rock' else 9)
    if name[:4] == 'rock': y = max(y, h(x, z) - .58 * hh)
    elif name in TREES: y = max(y, h(x, z) - .85)
    row = [round(x, 3), round(y + lift, 3), round(z, 3), round((ry + PI) % (2 * PI) - PI, 4), round(s, 3)]
    if tilt: row += [round(tx, 4), round(tz, 4)]
    OBJ.setdefault(name, []).append(row)
    if bookit: book(x, z, w / 2, d / 2, ry, tag or name)
    return row
TREES = {'pine_a', 'pine_b', 'pine_c', 'cedar_a', 'cedar_b', 'bare_a', 'bare_b', 'maple_a', 'persimmon_a', 'plum_a', 'bamboo_a', 'bamboo_b'}
def tree(name, x, z, s=1.0, ry=None, clear=.36):
    if gap(x, z, SIZE[name][0] * clear * s) < 0: print('  tree refused', name, round(x), round(z)); return
    put(name, x, z, R(0, 2 * PI) if ry is None else ry, s, bookit=False, sink=.03); book(x, z, .5, .5, 0, 'tree')
def fits(name, x, z, ry, s=1.0, r=None):
    """is the footprint free? tested with discs along the long axis"""
    w, _, d = SIZE[name]; w, d = w * s, d * s
    if r is not None: return gap(x, z, r * .85) >= 0
    q = min(w, d) / 2; L = max(w, d) / 2 - q; n = max(1, math.ceil(L / max(q, .2))) if L > .05 else 0
    return all(gap(*(world(x, z, ry, L * k / n, 0) if w > d else world(x, z, ry, 0, L * k / n)), q * .92) >= 0 for k in range(-n, n + 1)) if n else gap(x, z, q * .92) >= 0
def small(name, x, z, ry=None, s=1.0, tilt=1.0, r=None, force=False, **k):
    """a small prop; skipped when its place is taken"""
    ry = R(0, 2 * PI) if ry is None else ry
    if not force and not fits(name, x, z, ry, s, r): return None
    return put(name, x, z, ry, s, tilt=tilt, **k)
def wall_line(a, b, skip=(), name='wall_a', L=4.0, y=None):
    """chains straight 4 m walls from a to b (the length should be a multiple of 4)"""
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.hypot(*(b - a)) / L)); f = (b - a) / n; ry = math.atan2(-f[1], f[0])
    for i in range(n):
        if i in skip: continue
        c = a + f * (i + .5); lo = min(h(*(c - f * .48)), h(*c), h(*(c + f * .48))); put(name, *c, ry, 1, y=(lo + .02) if y is None else y)

# keep-free zones that are not objects
for ho in HOUSES:
    if ho['name'] in HM:
        hw, zb, zf, dx, bx, _ = HM[ho['name']]; book(*world(ho['x'], ho['z'], ho['ry'], 0, (zb + zf) / 2), hw, (zf - zb) / 2, ho['ry'], ho['name']); book(*world(ho['x'], ho['z'], ho['ry'], dx, zf + 1.1), 1.0, 1.1, ho['ry'], 'door')
        if bx is not None: book(*world(ho['x'], ho['z'], ho['ry'], bx, zb - .9), .95, .9, ho['ry'], 'door')
    else:
        book(ho['x'], ho['z'], ho['w'] / 2, ho['d'] / 2, ho['ry'], ho['name'])
        if ho['name'] == 'hall_a': book(*world(ho['x'], ho['z'], ho['ry'], 0, 7.4), 3.2, 2.0, ho['ry'], 'door')
        if ho['name'] == 'pagoda_a': book(*world(ho['x'], ho['z'], ho['ry'], 0, 6.8), 2.2, 2.0, ho['ry'], 'door')
    OBJ.setdefault(ho['name'], []).append([round(ho['x'], 3), round(ho['y'] - (.07 if ho['name'][:7] == 'machiya' else 0), 3), round(ho['z'], 3), round((ho['ry'] + PI) % (2 * PI) - PI, 4), .86 if ho['name'] == 'gate_a' else 1])                # a slightly smaller gate leaves the pagoda visible above it
for x, z, ry, y in STAIRS: OBJ.setdefault('steps_a', []).append([round(float(x), 3), round(float(y), 3), round(float(z), 3), round((float(ry) + PI) % (2 * PI) - PI, 4), 1]); book(x, z, 1.7, 1.2, ry, 'steps')
OBJ['pavilion_lake'] = [[0, 1.0, -40, 0, 1]]; book(0, -40, 7.5, 7.5, 0, 'pavilion_lake')
OBJ['bridge_section'] = [[0, 0, 30.5 - 6 * i, 0, 1] for i in range(9)]; book(0, 6.5, 1.7, 27, 0, 'bridge')
OBJ['bridge_koi'] = [[round(BK[0], 3), .6, round(BK[1], 3), round(BKD, 4), 1]]; book(*BK, 1.4, 4.5, BKD, 'bridge_koi')
onpath = lambda x, z: float(bil(PD, x, z))

# ---- helpers relative to a house: lx to its left/right, lz from its FRONT wall outwards (negative = towards the back)
def by(ho, name, lx, lz, ry=0.0, s=1.0, side=None, **k):
    """side=None: in front; side=+1/-1: along that side wall, lx = distance from the wall, lz = position along the depth"""
    if side is None: x, z = world(ho['x'], ho['z'], ho['ry'], lx, FZ(ho) + lz * .8)
    else: x, z = world(ho['x'], ho['z'], ho['ry'], side * ((HM[ho['name']][0] + .1 if lx < 1 and ho['name'] in HM else ho['w'] / 2) + lx), lz)
    return small(name, x, z, ho['ry'] + ry, s, **k)
def stack(x, z, ry, n=2, s=1.0, y=None):
    """crates piled as a stair for the climber: n at the back, n-1 in front"""
    c0 = None
    for i in range(n):
        for lv in range(n - i):
            px, pz = world(x, z, ry, i * .98 * s, R(-.04, .04)); 
            if lv == 0:
                if gap(px, pz, .4 * s) < 0: return
                c0 = put('crate_a', px, pz, ry + R(-.1, .1), s, tag='crate_a')
            else: put('crate_a', px, pz, ry + R(-.25, .25), s, y=c0[1] + lv * .8 * s, bookit=False)
def lamps(ho, name='lantern_red', which=(0, 1)):
    """paper lanterns under the front eave, on the corners away from the lamp each house already has"""
    for k in which: lx, lz, ey = HM[ho['name']][5][k]; x, z = world(ho['x'], ho['z'], ho['ry'], lx, lz); put(name, x, z, ho['ry'], 1, y=ho['y'] + ey - LDROP - .08, bookit=False)
LDROP = SIZE['lantern_red'][1] - .02

# ---- lakeside square: torii on the axis of the bridge, pines that frame the pavilion
put('torii_a', 0, 38.6, 0, 1, y=h(0, 38.6) - .05, bookit=False); [book(sx * 2.8, 38.6, .5, .5, 0, 'torii') for sx in (-1, 1)]; book(0, 38, 2.4, 6, 0, 'door')
for sx in (-1, 1): put('lantern_stone_a', sx * 5.0, 41.4, 0 if sx < 0 else PI)
tree('pine_c', -9.6, 34.8, 1.05, 2.6); tree('pine_a', -14.6, 37.2, 1.0); tree('pine_c', 10.4, 35.4, .95, .3); tree('pine_a', 16.4, 35.2, 1.08); tree('plum_a', 7.8, 40.6, .85); tree('maple_a', -17.0, 55.8, .95)
STALLS = [put('stall_a', 15.2, 44.6, -PI / 2 - .12), put('stall_a', 14.6, 48.6, -PI / 2 + .1)]
put('campfire_a', -8.2, 47.2, .4); put('bench_a', -8.6, 49.6, PI, 1); put('bench_a', -10.8, 46.4, PI / 2 + .1, 1); put('bench_a', 5.8, 42.6, PI, 1)
put('signpost_a', 5.6, 52.6, -2.6); put('nobori_a', 17.9, 46.6, -.4); put('nobori_a', 12.2, 50.6, -2.4); put('cart_a', -12.8, 52.6, 1.9)
by(SQ['minka'], 'haypile_a', 2.0, 1.5, side=-1); by(SQ['minka'], 'firewood_a', .55, -1.5, PI / 2, side=1); by(SQ['minka'], 'barrel_a', 4.4, .7); by(SQ['minka'], 'barrel_a', 3.5, .65); lamps(SQ['minka']); by(SQ['east'], 'sacks_a', -2.0, .8); by(SQ['east'], 'haypile_a', 1.9, .5, side=1); lamps(SQ['east'], which=(1,))
for x, z, ry in ((-6.4, 30.4, 1.25), (-11.2, 29.6, 1.0), (7.0, 30.2, -1.2)): put('boat_a', x, z, ry, 1, tilt=.8)
stack(11.0, 40.2, .3, 2); put('barrel_a', 16.6, 50.7, 0); put('barrel_a', 17.4, 51.2, 0); put('sacks_a', 13.2, 46.6, 1.2)

# ---- the street: lanterns, red paper lamps, things to climb, snow piles
ALL = ST_W + ST_E
for k, z in enumerate(np.arange(55.5, 144, 9.0)):
    for sd in ((-1, 1) if k % 3 == 2 else ((-1,) if k % 2 else (1,))):
        for dz in (0, .8, -.8, 1.6, -1.6, 2.4, -2.4, 3.2, -3.2, 4):
            x, t = street_at(z + dz); px, pz = x + sd * math.cos(t) * 4.75, z + dz - sd * math.sin(t) * 4.75
            if gap(px, pz, .62) > .1 and not 90.8 < pz < 97.6 and not 97.8 < pz < 109: put('lantern_post_a' if k % 2 else 'lantern_stone_a', px, pz, t - sd * PI / 2); break
for i, ho in enumerate(ALL):
    w = ho['w']; lamps(ho, which=(0, 1) if i % 3 != 1 else (i % 2,))
    a = 1 if i % 2 else -1; e = w / 2
    kit = i % 6
    if kit == 0: by(ho, 'barrel_a', a * (e - .5), .6); by(ho, 'barrel_a', a * (e - 1.35), .55, s=.92); by(ho, 'bench_a', -a * (e - 1.1), .55)
    if kit == 1: stack(*world(ho['x'], ho['z'], ho['ry'], a * (e - .55), FZ(ho) + .5), ho['ry'] + (PI if a > 0 else 0), 2); by(ho, 'sacks_a', -a * (e - .7), .6)
    if kit == 2: by(ho, 'firewood_a', a * (e - .95), .5); by(ho, 'barrel_a', -a * (e - .5), .6)
    if kit == 3: by(ho, 'cart_a', a * (e - .9), 1.15, .12); by(ho, 'crate_a', -a * (e - .55), .65)
    if kit == 4: by(ho, 'bench_a', a * (e - 1.0), .5); by(ho, 'barrel_a', -a * (e - .5), .6); by(ho, 'crate_a', -a * (e - 1.4), .6, .2)
    if kit == 5: by(ho, 'crate_a', a * (e - .5), .65); by(ho, 'barrel_a', a * (e - 1.4), .6); by(ho, 'nobori_a', -a * (e - .3), .75)
    back = -ho['d'] / 2 - 1.75
    x, z = world(ho['x'], ho['z'], ho['ry'], BACKX.get(ho['name'], 0) + R(-.3, .3), back)
    if kit in (0, 2, 4): small('haypile_a', x, z, ho['ry'], r=1.15)                              # soft landing behind, below the back eave
    elif kit == 1: small('snowpile_a', x, z, ho['ry'], r=1.2)
    else: stack(x, z, ho['ry'], 3 if kit == 5 else 2)
    x, z = world(ho['x'], ho['z'], ho['ry'], a * (e + 1.7), R(-2.5, .5)); small('snowpile_a' if kit % 2 else 'firewood_a', x, z, ho['ry'] + PI / 2, r=.9)
for sx, z in ((-1, 66.4), (1, 65.4), (-1, 118.8), (1, 121.2), (1, 131.6), (-1, 129.0), (-1, 76.6)): x, t = street_at(z); small('snowpile_a', x + sx * 6.6, z, PI / 2 + R(-.3, .3), .8, r=.9)
nob = [(1, 58.0), (-1, 87.6), (1, 88.4), (-1, 110.6), (1, 110.6)]
for sx, z in nob: x, t = street_at(z); small('nobori_a', x + sx * 4.9, z, t + (PI if sx > 0 else 0) + PI / 2 * sx, r=.4)
# gate: walls to both sides join it to the houses, so the roofs, the wall tops and the gate make one climbing line
gc = np.array([GATE['x'], GATE['z']]); gd = np.array([math.cos(gt), -math.sin(gt)])
for sx in (-1, 1):
    a = gc + gd * sx * 5.6; b = a + gd * sx * 8.0; wall_line(a, b); put('wall_corner', *(b + gd * sx * .4), gt)
    put('lantern_stone_a', *(gc + gd * sx * 5.4 + np.array([math.sin(gt), math.cos(gt)]) * -5.0), gt + PI)
stack(*(gc + gd * 8.4 + np.array([0, 1.15])), gt, 2); stack(*(gc - gd * 8.6 + np.array([0, -1.3])), gt + PI, 2)
# the plaza with the well
put('well_a', -14.5, 98.0, .1); tree('persimmon_a', -20.5, 90.2, 1.0); put('bench_a', -17.2, 89.4, 0); put('bench_a', -11.6, 89.2, 0); put('lantern_post_a', -9.2, 97.6, PI / 2); put('barrel_a', -12.6, 98.6); put('barrel_a', -16.7, 98.4); put('cart_a', -21.8, 97.8, .7); put('jizo_a', -18.6, 98.8, PI); put('jizo_a', -19.3, 98.9, PI, .85); by(ST[2], 'haypile_a', 2.0, 0, side=1); tree('plum_a', -23.6, 88.6, .9)
# lane houses and storehouses
for ho in LH: lamps(ho)
by(LH[0], 'barrel_a', 2.9, .6); by(LH[0], 'crate_a', -2.9, .6); by(LH[1], 'bench_a', 3.2, .55); by(LH[1], 'firewood_a', -3.2, .5); by(LH[2], 'crate_a', -2.1, .6); by(LH[3], 'sacks_a', 3.9, .7); by(LH[3], 'barrel_a', -4.4, .6); by(LH[3], 'haypile_a', 1.9, 0, side=-1); by(LH[1], 'haypile_a', 1.9, -1, side=1); by(LH[2], 'haypile_a', 0, -LH[2]['d'] - 1.8)
for x, z, r in ((13, 97.4, 0), (29.2, 97.0, PI), (43.6, 89.2, 0), (57, 90.4, PI), (68.2, 82.2, 0)): put('lantern_post_a', x, z, r)
for i, ho in enumerate(ST):
    a = 1 if i % 2 else -1; by(ho, 'crate_a', a * 1.9, .7); by(ho, 'barrel_a', -a * 1.95, .6); stack(*world(ho['x'], ho['z'], ho['ry'], -a * (ho['w'] / 2 + .7), -.6), ho['ry'] + PI / 2, 3); by(ho, 'firewood_a', .55, .3, PI / 2, side=a)
    if i != 2: by(ho, 'haypile_a', 0, -ho['d'] - 1.8)
# back-yard walls behind both rows of houses, open in front of the storehouses: a second, lower line for the climber
for a, b, sk in (((-19.5, 57), (-19.5, 85), (2,)), ((19.6, 57), (19.6, 77), (2, 3)), ((-21.7, 110), (-21.7, 122), (1,)), ((19.6, 110), (19.6, 138), (2, 3))): wall_line(a, b, sk)

# ---- grand stairs and the terrace of the pagoda
for i in range(4):
    for sx in (-1, 1): z = 145.6 + i * 5.1; put('lantern_stone_a', sx * 6.2, z, -sx * PI / 2, 1.0, sink=.04)
for sx in (-1, 1): wall_line((sx * 7.6, 165.2), (sx * 27.6, 165.2)); put('wall_corner', sx * 28.1, 165.2); put('wall_corner', sx * 7.1, 165.2); wall_line((sx * 28.1, 165.8), (sx * 28.1, 169.8)); wall_line((sx * 28.1, 174), (sx * 28.1, 202)); put('lantern_post_a', sx * 5.6, 170.6, -sx * PI / 2); put('lantern_stone_a', sx * 7.4, 176.4, PI); put('lantern_post_a', sx * 10.4, 189.0, -sx * PI / 2); wall_line((sx * 28.1, 204.2), (sx * 4.1, 204.2)); put('nobori_a', sx * 7.6, 167.4, PI)
wall_line((-4, 204.2), (4, 204.2))
put('offering_a', 0, 173.6, PI, 1.1); put('jizo_a', 13.0, 168.0, PI, 1); [put('jizo_a', 14.2 + i * .85, 167.6, PI + R(-.1, .1), R(.85, 1.05)) for i in range(6)]; put('lantern_stone_a', 24.4, 178.6, -PI / 2); put('lantern_stone_a', -10.9, 178.4, PI / 2); None; put('bench_a', 15.6, 178.8, -PI / 2); put('bench_a', -12, 168.6, 0); put('well_a', -22.5, 170.2, 0)
tree('pine_a', 14.6, 187.6, 1.15); tree('pine_c', 21.5, 184.4, 1.0); tree('maple_a', 23.4, 169.6, .95); tree('plum_a', -15.4, 172.8, 1.0); tree('plum_a', 11.8, 180.6, .9); tree('cedar_a', 23.6, 198.0, 1.05); tree('cedar_a', 13.2, 199.4, 1.15); tree('cedar_a', -13.6, 199.8, 1.1); tree('cedar_a', -23.4, 198.6, 1.2); tree('cedar_b', 3.6, 199.2, 1.1); tree('cedar_b', -4.6, 199.6, 1.05); tree('pine_b', 18.8, 192.8, 1)
stack(-24.4, 194.4, 0, 3); small('haypile_a', 24.6, 189, 0)
for sx in (-1, 1):
    for i, z in enumerate((146.5, 151.5, 157, 161.5)): tree('cedar_a' if i % 2 else 'cedar_b', sx * (12 + (i % 3) * 1.6), z, R(.95, 1.15))

# ---- koi garden
gx0, gx1, gz0, gz1 = GX - GH, GX + GH, GZ - GH, GZ + GH
wall_line((gx0, gz0), (gx1, gz0)); wall_line((gx1, gz0), (gx1, gz1)); wall_line((gx1, gz1), (gx0, gz1)); wall_line((gx0, gz1), (gx0, gz0), skip=(3,)); put('wall_gate', gx0, 84, PI / 2, 1, y=1.15)
for x in (gx0, gx1):
    for z in (gz0, gz1): put('wall_corner', x, z)
lamps(TEA, 'lantern_white')
for x, z, r in ((86.2, 80.6, .5), (107.4, 84.2, PI), (96.2, 66.2, 0), (82.4, 65.0, 1.2), (77.2, 87.4, PI / 2)): put('lantern_stone_a', x, z, r)
tree('maple_a', 80.6, 74.6, .95); tree('maple_a', 108.8, 69.6, .9); tree('plum_a', 92.0, 90.6, 1); tree('plum_a', 79.4, 61.8, .95); tree('pine_c', 94.6, 62.6, 1.0, .4); tree('pine_c', 110.2, 80.4, .9, 1.9); tree('persimmon_a', 80.0, 92.8, .95); tree('pine_b', 87.0, 94.4, .85); tree('bare_a', 109.4, 61.8, .8); tree('plum_a', 109.6, 93.6, .85)
put('bench_a', 84.2, 88.2, PI, 1); by(TEA, 'barrel_a', 4.0, .6)
sdp = lambda x, z: float(pond_sd(x, z))
for i in range(900):                                                                           # rim of stones, then ranks of trimmed bushes
    a = R(0, 2 * PI); x, z = R(gx0 + 2, gx1 - 2), R(gz0 + 2, gz1 - 2); d = sdp(x, z)
    if .55 < d < 1.15 and len(OBJ.get('rock_c', [])) < 26: small('rock_c', x, z, s=R(.45, .85), tilt=.5, r=.55)
for i in range(1500):
    x, z = R(gx0 + 1.6, gx1 - 1.6), R(gz0 + 1.6, gz1 - 1.6); d = sdp(x, z); s = R(.55, 1.05); n = 'bush_round_a' if random.random() < .6 else 'bush_round_b'
    if d < 1.6 or onpath(x, z) < SIZE[n][0] * .5 * s or noise(x / 5, z / 5, 110) < -.12 + .05 * max(0, d - 5): continue
    if len(OBJ.get('bush_round_a', [])) + len(OBJ.get('bush_round_b', [])) < 88: small(n, x, z, s=s, r=SIZE[n][0] * .5 * s * .86, tilt=.5)
p = np.array(world(*BK, BKD, 0, 5.6))
def stones(q, st=1.15):
    for x, z in resample(q, st, 1): 
        if gap(x, z, .3) > 0 and sdp(x, z) > .3: put('stepstone_a', x, z, R(-.4, .4), R(.85, 1.1), tilt=1, bookit=False, lift=.02)
stones([(76, 84), (84, 84.6), (99, 85.6)]); stones([(84.4, 84.4), (88.4, 82), tuple(p)]); stones([world(*BK, BKD, 0, -5.6), (100, 66), (107, 63.6)])

# ---- dojo
wx0, wx1, wz0, wz1 = 42, 70, 110, 134
wall_line((wx0, wz0), (wx1, wz0), skip=(3,)); wall_line((wx1, wz0), (wx1, wz1)); wall_line((wx1, wz1), (wx0, wz1)); wall_line((wx0, wz1), (wx0, wz0)); put('wall_gate', 56, wz0, 0 + PI, 1, y=DJ)
for x in (wx0, wx1):
    for z in (wz0, wz1): put('wall_corner', x, z)
for x, z, r in ((48.0, 114.6, .2), (50.4, 117.4, .1), (47.0, 119.2, .3), (62.8, 114.4, -.3), (65.0, 117.8, -.5)): put('dummy_a', x, z, r)
lamps(DOJO); put('lantern_stone_a', 53.0, 112.4, PI); put('lantern_stone_a', 59.0, 112.4, PI); put('nobori_a', 50.2, 122.6, PI); put('nobori_a', 61.4, 122.6, PI); put('bench_a', 67.6, 113.4, -PI / 2); put('barrel_a', 43.4, 111.4); stack(44.0, 124.2, PI / 2, 3); by(DOJO, 'haypile_a', 2.1, 0, side=1); by(DOJO, 'firewood_a', .6, 0, PI / 2, side=-1); tree('plum_a', 66.0, 122.4, .85); tree('pine_c', 46.2, 129.8, .7, 1); put('crate_a', 68.4, 111.6, .2)

# ---- shrine clearing (ref 1)
put('offering_a', *world(*SHR, PI / 2 - .25, 0, 3.6), PI / 2 - .25, .85); 
for k in (-1, 1): put('lantern_stone_a', *world(*SHR, PI / 2 - .25, k * 2.6, 5.4), PI / 2 - .25)
for i in range(4): put('jizo_a', *world(*SHR, PI / 2 - .25, -4.4 - i * .8, 1.6 - i * .25), PI / 2 - .1, R(.8, 1.05))
put('torii_small', *world(*SHR, PI / 2 - .25, .2, 10.5), PI / 2 - .25, 1.35); put('bench_a', *world(*SHR, PI / 2 - .25, 5.6, 2.4), PI / 2 - .9)
for lx, lz, n, s in ((-6.0, -3, 'shrub_bare_a', 1.1), (5.4, -3.4, 'shrub_bare_a', 1.2), (6.8, -.6, 'shrub_bare_a', 1), (-7.2, 0, 'berries_a', 1), (4.2, -5.4, 'berries_a', 1), (-3.6, -5.6, 'rock_c', 1), (7.8, 1.6, 'rock_c', 1.1)): x, z = world(*SHR, PI / 2 - .25, lx, lz); small(n, x, z, s=s)

# ---- farm
by(FARMH, 'haypile_a', 2.1, 0, side=-1); by(FARMH, 'haypile_a', 4.9, -1.2, side=-1, s=.9); by(FARMH, 'firewood_a', .6, 0, PI / 2, side=1); by(FARMH, 'firewood_a', .6, -2.6, PI / 2, side=1); by(FARMH, 'barrel_a', 4.6, .7); lamps(FARMH, which=(0,)); by(FARMS, 'sacks_a', 1.6, .8); by(FARMS, 'crate_a', -1.8, .7); stack(*world(FARMS['x'], FARMS['z'], FARMS['ry'], -3.3, 0), FARMS['ry'] + PI / 2, 3)
put('well_a', -66.6, 145.6, .3); put('cart_a', -53.4, 147.0, -.9); tree('persimmon_a', -60.6, 144.4, 1.05); tree('persimmon_a', -70.0, 149.8, .95); tree('persimmon_a', -51.4, 143.4, .9); put('lantern_post_a', -57.4, 146.0, PI); put('barrel_a', -65.0, 146.6)
def fence(pts):
    pts = np.array(pts, float)
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.hypot(*(b - a)); n = max(1, round(L / 3)); f = (b - a) / n
        for i in range(n):
            c = a + f * (i + .5); ry = math.atan2(-f[1], f[0])
            if gap(*c, 1.2) > -.4 and onpath(*c) > 1.4 and slope(*c) < 30: put('fence_a', *c, ry, 1, tilt=1.0)
fence([(-73.5, 161), (-75, 147), (-70, 140.4), (-60.5, 139.6)]); fence([(-52, 139.6), (-45.8, 143)]); fence([(-46, 161), (-60, 163.6), (-73.5, 161)])

# ---- mountain stairs and the high shrine (ref 2)
put('torii_a', *T0, A0 + PI, 1, y=TY - .05, bookit=False); [book(*world(*T0, A0, k * 2.8, 0), .5, .5, 0, 'torii') for k in (-1, 1)]
for i, (x, z, a, y) in enumerate(SMALL): put('torii_small', x, z, a + PI, 1.38, y=min(h(*world(x, z, a, k * 2.1, q)) for k in (-1, 0, 1) for q in (-.4, .4)) - .04, bookit=False); [book(*world(x, z, a, k * 1.75, 0), .3, .3, 0, 'torii') for k in (-1, 1)]
for k in (-1, 1): put('lantern_stone_a', *world(*T0, A0, k * 4.7, -1.2), A0 + PI)
for i, (p0, p1, a, y, n) in enumerate(FLIGHTS):
    for f in (.25, .8): sd = 1 if (i + (f > .5)) % 2 else -1; q = p0 + (p1 - p0) * f; q = world(*q, a, sd * 2.5, 0); (put('lantern_stone_a', *q, a - sd * PI / 2, .85) if gap(*q, .4) > 0 else None)
LS = put('shrine_well', *(np.array(LEDGE) + u * 2.2), A0 + PI, .95, y=LY); sh = np.array(LEDGE) + u * 2.2
put('offering_a', *world(*sh, A0 + PI, 0, 3.7), A0 + PI, .9)
for k in (-1, 1): put('lantern_stone_a', *world(*sh, A0 + PI, k * 3.0, 4.6), A0 + PI)
for i in range(5): put('jizo_a', *world(*sh, A0 + PI, 4.4 + i * .8, .6 - i * .35), A0 + PI, R(.8, 1.05))
put('bench_a', *world(*sh, A0 + PI, -5.6, 5.4), A0 + PI); tree('pine_c', *world(*sh, A0 + PI, -7.6, 1.6), 1.0, 2.0)

# ---- bandit camp in a ruined yard
cw = lambda dx, dz: (CAMP[0] + dx, CAMP[1] + dz)
FIRES = [cw(5, 3.4), cw(-7, -5.5)]
for q in FIRES: put('campfire_a', *q, R(0, 3))
for (fx, fz), angs in ((FIRES[0], (.2, 1.35)), (FIRES[1], (-2.7, -1.5, 2.5))):
    for a in angs: x, z = fx + 5.6 * math.sin(a), fz + 5.6 * math.cos(a); (put('tent_a', x, z, a + PI) if gap(x, z, 1.8) > 0 else print('  tent refused', a))
for dx, dz, r, t in ((-3, 14.6, .1, .06), (1.0, 14.9, -.05, -.05), (14.6, -4.0, 1.45, .08), (5.0, -16.4, .3, 0), (-15.4, 2.0, 1.5, .05), (-15.0, 6.2, 1.62, -.06)):
    x, z = cw(dx, dz); o = put('wall_a', x, z, r, 1); 
    if o: o += [round(t, 3), round(t * .6, 3)]; o[1] -= .22
o = put('torii_small', *cw(13.4, 4.6), -1.9, 1.35); o += [.05, .13]; o[1] -= .1
for dx, dz, r, n in ((9.4, 8.6, .4, 3), (-12.4, -1.6, 1.2, 3), (1.4, -13.2, 2, 2)): stack(*cw(dx, dz), r, n)
for n, dx, dz, r in (('cart_a', -2.6, 5.4, .8), ('barrel_a', 1.2, 6.6, 0), ('barrel_a', 2.0, 7.2, 0), ('sacks_a', -.6, 8.0, .4), ('nobori_a', 10.6, -.2, -1.2), ('nobori_a', -4.4, -12.6, .3), ('firewood_a', 8.6, 5.9, .9), ('firewood_a', -10.4, -6.8, 1.4), ('crate_a', -3.8, -5.6, .3), ('barrel_a', -8.4, -2.4, 0), ('haypile_a', -13.0, 9.4, .3), ('dummy_a', 2.6, -6.0, -.8), ('bench_a', 5.0, 5.6, PI), ('bench_a', 2.8, 2.6, PI / 2)): small(n, *cw(dx, dz), r)

# ---- small stories along the trails
tr = {n: q for n, q, _ in PATHS}
def beside(name, path_, k, side, off, ry=0.0, s=1.0, **kw):
    q = tr[path_]; i = int(np.clip(k * (len(q) - 1), 1, len(q) - 2)); t = q[i + 1] - q[i - 1]; a = math.atan2(t[0], t[1]); x, z = q[i][0] + side * math.cos(a) * off, q[i][1] - side * math.sin(a) * off; return small(name, x, z, a - side * PI / 2 + ry, s, **kw)
for p_, ks in (('shore_west', (.12, .3, .47, .66)), ('shore_east', (.14, .33, .53, .76)), ('shore_north', (.25, .5, .74)), ('lane_west', (.42, .72)), ('trail_bamboo', (.3, .62, .86)), ('trail_terrace', (.5,)), ('trail_shrine', (.4,))):
    for i, k in enumerate(ks): beside('lantern_stone_a', p_, k, 1 if i % 2 else -1, 2.4)
beside('jizo_a', 'shore_west', .2, -1, 2.4); beside('jizo_a', 'shore_west', .21, -1, 2.4); beside('jizo_a', 'shore_north', .4, 1, 2.3); beside('signpost_a', 'lane_west', .4, -1, 2.3); beside('signpost_a', 'shore_west', .34, 1, 2.3, PI); beside('signpost_a', 'shore_east', .97, -1, 2.6); beside('signpost_a', 'lane_east', .55, 1, 3.0); beside('bench_a', 'shore_west', .55, 1, 2.6); beside('bench_a', 'shore_east', .45, -1, 2.6, 0); beside('bench_a', 'shore_north', .55, 1, 2.6); beside('cart_a', 'lane_west', .85, 1, 2.8, .4)
def shore_boat(a, ry=0):
    d = np.array([math.cos(a), math.sin(a)]); r = 40.0
    while lake_sd(d[0] * r, -40 + d[1] * r) < .6: r += .3
    put('boat_a', d[0] * r, -40 + d[1] * r, math.atan2(-d[0], -d[1]) + ry, 1, tilt=.8)
for a, r in ((2.6, .3), (.3, -.4), (-1.9, .2)): shore_boat(a, r)
put('lantern_stone_a', 5.4, -26.8, PI); put('lantern_stone_a', -5.4, -26.8, PI); tree('pine_c', -11.4, -41, .72, .4); tree('plum_a', 11.2, -44, .72)

# ---- cliffs at the foot of the mountains, behind the high places, along the stairs
def cliff(name, x, z, ry, s=1.0, sink=2.0): put(name, x, z, ry, s, y=min(h(*world(x, z, ry, a * SIZE[name][0] * .4 * s, b * 3)) for a in (-1, 0, 1) for b in (0, 1)) - sink * s)
n = 0
for k in range(400):
    a = R(0, 2 * PI); r = R(196, 236); x, z = r * math.sin(a), r * math.cos(a); sl = slope(x, z)
    if not (40 < sl < 72) or gap(x, z, 6.5) < 1 or onpath(x, z) < 11 or n >= 46: continue
    gxx_, gzz_ = float(bil(gxx, x, z)), float(bil(gyy, x, z)); cliff('cliff_b' if k % 3 == 0 else 'cliff_a', x, z, math.atan2(-gxx_, -gzz_) + R(-.3, .3), R(.8, 1.25)); n += 1

# ---- vegetation. w = where am I; every choice comes from distance to the lake, altitude, slope and two slow noises
VIEW = [((0, 60), (0, -40), 9, 8), (tuple(np.array(LEDGE) + u), (0, -40), 9, 26), ((-60, -10), (0, -40), 6, 12), (LEDGE, (-20, 110), 6, 22)]   # corridors kept open: from, to, start half width, end half width
VLEN = [200, 46, 40, 40]
MENU = dict(pos=[13, 0, -82], look=[5, 9.5, 60]); VIEW.append(((MENU['pos'][0], MENU['pos'][2]), (0, 60), 4, 34)); VLEN.append(40)
def in_view(x, z):
    for (a, b, w0, w1), L in zip(VIEW, VLEN):
        dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz); t = ((x - a[0]) * dx + (z - a[1]) * dz) / l
        if -1 < t < L and abs((x - a[0]) * dz - (z - a[1]) * dx) / l < w0 + (w1 - w0) * t / L: return True
    return False
TP = []; TG = {}
def far(x, z, r):
    i, j = int(x // 7), int(z // 7)
    return all(math.hypot(x - a, z - b) >= max(r, .5 * (r + c)) for p in range(i - 1, i + 2) for q in range(j - 1, j + 2) for a, b, c in TG.get((p, q), ()))
def plant_tree(name, x, z, s, sp):
    row = put(name, x, z, R(0, 2 * PI), s, bookit=False, sink=.06); book(x, z, .5, .5, 0, 'tree'); TG.setdefault((int(x // 7), int(z // 7)), []).append((x, z, sp)); TP.append((x, z, s, name)); return row
for n in list(OBJ):
    if n in TREES:
        for o in OBJ[n]: TG.setdefault((int(o[0] // 7), int(o[2] // 7)), []).append((o[0], o[2], 4)); TP.append((o[0], o[2], o[4], n))
# bamboo grove: tight, on both sides of the trail
for _ in range(5200):
    x, z = -90 + rng.normal() * 11.5, 108 + rng.normal() * 9.5; d = math.hypot((x + 90) / 25, (z - 108) / 20)
    if d > 1 or onpath(x, z) < .95 or gap(x, z, .5) < .4 or not far(x, z, 1.15 + d * .7) or slope(x, z) > 38: continue
    if sum(len(OBJ.get(k, [])) for k in ('bamboo_a', 'bamboo_b')) < 270: plant_tree('bamboo_a' if random.random() < .62 else 'bamboo_b', x, z, R(.82, 1.2), .9)
def pick(tab):
    r = random.random() * sum(tab.values())
    for k, v in tab.items():
        r -= v
        if r < 0: return k
    return k
CREST = H - blur(H, 60); TARGET = 2250; count = 0
for _ in range(90000):
    if count >= TARGET: break
    x, z = R(-268, 268), R(-268, 268); r = math.hypot(x, z)
    if r > 268: continue
    y, sl = h(x, z), slope(x, z); d = float(lake_sd(x, z)); pd = onpath(x, z)
    if y < .7 or d < 2.2 or sl > (51 if r > 208 else 43 if r > 150 else 37) or pd < 1.3 or in_view(x, z): continue
    if r > 212 and (y > 62 or bil(CREST, x, z) > 1.0 or abs(x) < 26 and z > 0): continue
    village = rect_sd(0, 105, 40, 70, 0, x, z) < 0; clump = float(noise(x / 26, z / 26, 120)); kind = float(noise(x / 48, z / 48, 121)); west = sm(-55, -72, x) * sm(-60, -25, z) * (1 - sm(120, 140, z)); west = float(1 - sm(-74, -58, x)) * float(sm(-60, -20, z)) * float(1 - sm(118, 136, z))
    dens = .10 + .5 * float(sm(18, 75, d)) + .45 * float(sm(130, 185, r)) + .45 * west + .55 * clump
    if village: dens = .10 + .3 * clump
    if x > 60 and 40 < z < 110: dens -= .25
    if r > 212: dens = (.75 - (y - 25) / 85 + .5 * clump) * (.5 if sl > 42 else 1)
    dens = min(max(dens, 0.015), 1)
    if random.random() > dens ** 1.25: continue
    if r > 205: tab = dict(cedar_b=.5, pine_b=.4, cedar_a=.15) if y > 34 else dict(cedar_a=.4, cedar_b=.4, pine_b=.2, pine_a=.1)
    elif west > .5: tab = dict(cedar_a=.62, cedar_b=.34, bare_b=.05, pine_b=.04)
    elif village: tab = dict(plum_a=.25, pine_b=.3, bare_b=.25, persimmon_a=.12, maple_a=.12, cedar_b=.15)
    elif d < 26: tab = dict(pine_a=.34, pine_c=.2, bare_a=.3, bare_b=.16, maple_a=.05)
    elif kind > .22: tab = dict(bare_a=.5, bare_b=.4, maple_a=.05, pine_b=.12)
    elif kind < -.25: tab = dict(cedar_a=.5, cedar_b=.45, pine_b=.1)
    else: tab = dict(pine_a=.42, pine_b=.33, cedar_b=.2, bare_a=.06, maple_a=.02)
    n = pick(tab); s = R(.78, 1.22); w = SIZE[n][0]; sp = w * s * float(lerp(1.05, .56, min(dens, 1)))
    if pd < w * .2 * s + .8 or gap(x, z, w * .34 * s) < .15 or not far(x, z, sp): continue
    if math.hypot(x - SHR[0], z - SHR[1]) < 12.5 or math.hypot(x - CAMP[0], z - CAMP[1]) < 18 or math.hypot(x - LEDGE[0], z - LEDGE[1]) < 10: continue
    plant_tree(n, x, z, s, sp); count += 1

# conifers keep the ground bare: forest floor mask and thinner snow
FF = np.zeros_like(X)
for x, z, s, n in TP:
    k = {'cedar': 1.0, 'pine_': .85, 'bambo': .9}.get(n[:5], .28); r = SIZE[n][0] * s * .95 + .8; i0, i1, j0, j1 = [int(np.clip(v + S / 2, 0, N - 1)) for v in (x - r, x + r + 1, z - r, z + r + 1)]; q = (slice(j0, j1 + 1), slice(i0, i1 + 1)); FF[q] += k * .46 * (1 - sm(.1, 1, np.hypot(X[q] - x, Z[q] - z) / r))
FF = np.clip((blur(FF, 2) + .16 * noise(X / 6, Z / 6, 160) - .12) * (1 - PMASK * .8) * sm(0, 8, rect_sd(0, 105, 30, 68)) * sm(0, 3, rect_sd(GX, GZ, GH, GH)), 0, 1)

# rocks: shores, slopes, both sides of the mountain stairs, forest
nr = 0
for _ in range(9000):
    if nr >= 190: break
    x, z = R(-215, 215), R(-215, 215); r = math.hypot(x, z); d = float(lake_sd(x, z)); pd = onpath(x, z); sl = slope(x, z)
    if r > 222 or pd < 1.0 or d < -2.5 or sl > 47: continue
    stairs_near = math.hypot(x - 119, z + 112) < 34 and pd < 8; shore = -1.6 < d < 2.4; cl = float(noise(x / 15, z / 15, 130))
    if shore and (abs(x) < 16 and z > 0 or random.random() > .35 + cl): continue
    if not shore and not stairs_near and (random.random() > .02 + max(0, cl) * .22 + (sl > 30) * .15): continue
    if rect_sd(0, 105, 34, 72, 0, x, z) < 0 or rect_sd(GX, GZ, GH, GH, 0, x, z) < 2 or rect_sd(56, 122, 14, 12, 0, x, z) < 2 or math.hypot(x - SHR[0], z - SHR[1]) < 9: continue
    n = pick(dict(rock_a=.4, rock_b=.22, rock_c=.45, rock_d=.03 + .12 * (sl > 24))); s = R(.65, 1.2); w = max(SIZE[n][0], SIZE[n][2]) * s
    if gap(x, z, w * .5) < 0 or pd < w * .5 + .2: continue
    if in_view(x, z) and n in ('rock_d', 'rock_b'): continue
    put(n, x, z, R(0, 2 * PI), s, tilt=.45, sink=.22 * s); nr += 1
    if not shore and sl < 34 and random.random() < .6:
        for _k in range(2): a = R(0, 2 * PI); small('rock_c', x + math.cos(a) * w * .75, z + math.sin(a) * w * .75, s=R(.4, .8), tilt=.5, sink=.1)
for _ in range(1500):
    a = R(-PI, PI); q = R(35, 95); x, z = q * math.cos(a), -40 + q * math.sin(a); d = float(lake_sd(x, z))
    if -.8 < d < 1.8 and len(OBJ.get('pebbles_a', [])) < 90 and gap(x, z, .5) > 0: put('pebbles_a', x, z, R(0, 6), R(.7, 1.3), tilt=1, bookit=False)

# small plants
def sow(names, n, cond, sc=(.75, 1.25), tries=60000, box_=205, r=.35, tilt=.7):
    k = 0
    for _ in range(tries):
        if k >= n: break
        x, z = R(-box_, box_), R(-box_, box_)
        if x * x + z * z > 210 ** 2 or onpath(x, z) < .5 or not cond(x, z) or gap(x, z, r) < .1 or slope(x, z) > 40: continue
        nm = random.choice(names); put(nm, x, z, R(0, 2 * PI), R(*sc), tilt=tilt, bookit=False); k += 1; book(x, z, .25, .25, 0, 'plant')
    return k
def reeds():
    k = 0
    for _ in range(60000):
        if k >= 260: break
        a = R(-PI, PI); q = R(35, 95); x, z = q * math.cos(a), -40 + q * math.sin(a); d = float(lake_sd(x, z))
        if -1.4 < d < .7 and h(x, z) > -.62 and not (abs(x) < 10 and z > 0) and noise(x / 11, z / 11, 140) > .0 and gap(x, z, .3) > 0: put('reeds_a', x, z, R(0, 6.28), R(.75, 1.2), bookit=False); k += 1; book(x, z, .3, .3, 0, 'plant')
reeds()
for x, z, s in ((84.2, 75.6, .75), (107.2, 79.6, .8)): put('reeds_a', x, z, R(0, 6), s, bookit=False)
ffl = lambda x, z: float(bil(FF, x, z)); lk = lambda x, z: float(lake_sd(x, z)); nz = lambda x, z, s, k: float(noise(x / s, z / s, k))
ingarden = lambda x, z: rect_sd(GX, GZ, GH, GH, 0, x, z) < 0
sow(['grass_a', 'grass_b', 'grass_b'], 420, lambda x, z: lk(x, z) > .8 and nz(x, z, 14, 141) > .1 and ffl(x, z) < .6 and not (rect_sd(0, 105, 16, 60, 0, x, z) < 0))
sow(['fern_a'], 110, lambda x, z: ffl(x, z) > .55 and nz(x, z, 20, 142) > -.1)
sow(['shrub_bare_a'], 150, lambda x, z: lk(x, z) > 2 and nz(x, z, 24, 143) > .05 and not ingarden(x, z), (.8, 1.3), r=.8)
sow(['berries_a'], 85, lambda x, z: lk(x, z) > 2 and nz(x, z, 24, 144) > .15 and not ingarden(x, z), (.8, 1.2), r=.7)
sow(['bush_round_a', 'bush_round_b'], 50, lambda x, z: rect_sd(0, 105, 42, 75, 0, x, z) < 0 and nz(x, z, 9, 145) > 0, (.6, .95), r=.9)
sow(['flower_violet_a'], 60, lambda x, z: math.hypot(x + 88, z - 22) < 26 and nz(x, z, 9, 146) > 0 or (math.hypot(x - 84, z + 40) < 16 and nz(x, z, 7, 147) > .1), (.8, 1.2))
sow(['flower_red_a'], 34, lambda x, z: math.hypot(x - SHR[0], z - SHR[1]) < 12 or math.hypot(x - 116, z + 108) < 14 or (ingarden(x, z) and sdp(x, z) > 1.5), (.8, 1.15))

# ------------------------------------------------------------------ people, animals, regions
def npc(kind, x, z, face, role): yaw = math.atan2(face[0] - x, face[1] - z); return dict(kind=kind, x=round(float(x), 2), z=round(float(z), 2), yaw=round(yaw, 3), role=role)
px_, pt_ = street_at(76.4); sx_, st_ = street_at(118.6)
NPCS = [npc('villager_m', 12.9, 45.0, (15, 44.6), 'talk'), npc('villager_f', -7.4, 45.9, FIRES and (-8.2, 47.2), 'warm_hands'), npc('villager_m', -8.6, 49.55, (-8.4, 40), 'sit_bench'), npc('villager_f', px_ + 4.6, 76.4, (px_, 74), 'sweep'),
        npc('villager_f', -13.0, 96.6, (-10, 94.5), 'talk'), npc('monk', -7.6, 171.0, (-2, 172), 'sweep'), npc('monk', 0, 171.9, (0, 183), 'pray')]
ck = lambda k, dx, dz, r, g: dict(kind=k, x=round(CAMP[0] + dx, 2), z=round(CAMP[1] + dz, 2), r=r, group=g)
q = tr['shore_west']; w1, w2 = q[int(len(q) * .74)], q[int(len(q) * .60)]; q = tr['shore_north']; w3 = q[int(len(q) * .24)]
EN = [ck('bandit_a', 7.4, 1.2, 4, 'camp_est'), ck('bandit_b', 3.4, 5.4, 3, 'camp_est'), ck('bandit_a', 8.2, -2.6, 5, 'camp_est'), ck('bandit_chief', -7.4, -3.6, 2, 'camp_ouest'), ck('bandit_b', -5.0, -7.2, 4, 'camp_ouest'), ck('bandit_a', -9.8, -4.0, 5, 'camp_ouest'),
      dict(kind='bandit_a', x=round(float(w1[0]), 2), z=round(float(w1[1]), 2), r=11, group='sentier'), dict(kind='bandit_b', x=round(float(w2[0]), 2), z=round(float(w2[1]), 2), r=9, group='guetteur'), dict(kind='bandit_b', x=round(float(w3[0]), 2), z=round(float(w3[1]), 2), r=11, group='nord')]
tcx, tcz = world(TEA['x'], TEA['z'], TEA['ry'], -.4, -1.43)                                 # anchor_cat, on the tatami
CATS = [dict(x=round(tcx, 2), y=round(TEA['y'] + .55, 2), z=round(tcz, 2), yaw=round(TEA['ry'], 2)), dict(x=10.2, z=44.4, yaw=-1.2), dict(x=-17.4, z=88.3, yaw=.3)]
KOI = [dict(x=89.2, z=71.2, r=4.2, y=-.35, n=9), dict(x=101.4, z=77.2, r=4.0, y=-.35, n=8), dict(x=5.2, z=20, r=5, y=-.5, n=7), dict(x=-6, z=8, r=5, y=-.6, n=6)]
REG = [('lac', 'Lac Kagami', 0, -40, 70), ('pavillon', 'Pavillon du Miroir', 0, -40, 19), ('village', 'Village de Yukimori', 0, 98, 56), ('rive', 'Place de la Rive', 0, 46, 16), ('pagode', 'Terrasse de la Pagode', 0, 184, 29), ('jardin', 'Jardin des Carpes', 94, 78, 22), ('dojo', 'Dojo de la Grue', 56, 121, 16), ('sanctuaire', 'Puits des Cèdres', -95, 45, 17), ('bambous', 'Bambouseraie', -90, 108, 24), ('ferme', 'Ferme aux Kakis', -60, 151, 18), ('torii', 'Sentier des Torii', 116, -108, 26), ('cimes', 'Autel des Cimes', 141, -136, 13), ('camp', 'Camp des Bandits', -115, -105, 24)]
REG = sorted(REG, key=lambda r: -r[4])
sx, sz = 3.0, 47.6
MENU['pos'][1] = round(max(h(MENU['pos'][0], MENU['pos'][2]), 0) + 2.4, 2)
LAYOUT = dict(n=N, size=int(S), water=0, spawn=[sx, round(h(sx, sz), 3), sz, round(PI + .10, 4)], menu=MENU, objects=dict(sorted(OBJ.items())), regions=[dict(id=a, name=b, x=c, z=d, r=e) for a, b, c, d, e in REG], enemies=EN, npcs=NPCS, cats=CATS, koi=KOI,
              paths=[[[round(float(a), 1), round(float(b), 1)] for a, b in q[::4]] for n, q, _ in PATHS if n != 'stairs'])

# ------------------------------------------------------------------ masks and files
nn = noise(X / 11, Z / 11, 150) * .12 + noise(X / 4, Z / 4, 151) * .06
SNOW = .82 + nn - .26 * FF - .62 * PMASK - .55 * sm(36, 56, SLOPE); hol = blur(H, 14) - H; SNOW = lerp(SNOW, np.clip(.5 + hol * .55, 0, 1.2), sm(40, 52, SLOPE)); SNOW *= sm(-.1, 1.0, H)
for x, z in FIRES + [(-8.2, 47.2)]: SNOW *= .15 + .85 * sm(.6, 2.6, np.hypot(X - x, Z - z))
FIELD = np.stack([H, np.clip(PMASK, 0, 1), np.clip(SNOW, 0, 1), FF], -1).astype('<f4')
FIELD.tofile(os.path.join(ROOT, 'public/field.bin')); json.dump(LAYOUT, open(os.path.join(ROOT, 'public/layout.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
tot = lambda *k: sum(len(v) for n, v in OBJ.items() if n.startswith(k))
print(f"[level] h {H.min():.1f}..{H.max():.1f}  trees {sum(len(OBJ.get(n, [])) for n in TREES)}  plants {tot('reeds','grass','fern','shrub','berries','bush','flower')}  rocks {tot('rock')}  cliffs {tot('cliff')}  props {tot('barrel','crate','cart','hay','lantern','bench','wall')}  objects {sum(map(len, OBJ.values()))}")
print('       ', {k: len(v) for k, v in sorted(OBJ.items())})

# ------------------------------------------------------------------ map render
def png(path_, img):
    img = np.clip(img * 255, 0, 255).astype(np.uint8); hh, ww = img.shape[:2]; raw = b''.join(b'\0' + img[i].tobytes() for i in range(hh)); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path_, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', ww, hh, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def render_map(file, x0=-320, z0=-320, span=640, px=1280, extra=()):
    k = px / span; gx, gz = np.meshgrid(x0 + (np.arange(px) + .5) / k, z0 + (np.arange(px) + .5) / k); u, v = np.clip(gx + 320, 0, 639.9), np.clip(gz + 320, 0, 639.9); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    s = lambda f: (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b
    y, sx, sz = s(H), s(gxx), s(gyy); l = np.sqrt(sx * sx + sz * sz + 1); lit = np.clip((sx * .55 + sz * .45 + .7) / l, 0, 1.3); c = np.stack([lit * .86, lit * .92, lit * 1.0], -1) * .95
    sl = np.degrees(np.arctan(l * l - 1) ** .5) if False else np.degrees(np.arctan(np.sqrt(sx * sx + sz * sz))); st = sm(44, 54, sl)[..., None]; c = c * (1 - st) + st * lit[..., None] * np.array([.42, .40, .42])
    p = s(PMASK)[..., None]; c = c * (1 - p * .6) + p * .6 * np.array([.62, .52, .40]) * lit[..., None]; w = (y < 0)[..., None]; c = np.where(w, np.array([.12, .24, .36]) + .03 * y[..., None] / 4, c)
    con = (np.abs(((y / 5) % 1) - .5) > .46)[..., None] & ~w; c = np.where(con, c * .86, c)
    COL = {'machiya': (.75, .2, .15), 'minka': (.75, .35, .1), 'teahouse': (.9, .4, .1), 'storehouse': (.5, .3, .25), 'pagoda': (.8, .05, .1), 'pavilion': (.85, .1, .1), 'hall': (.7, .1, .1), 'gate': (.85, .1, .1), 'torii': (.95, .1, .05), 'shrine': (.9, .1, .1), 'bell': (.7, .2, .1), 'bridge': (.8, .15, .1), 'wall': (.25, .22, .25), 'steps': (.5, .5, .55), 'lantern': (1, .65, .1), 'cedar': (.08, .25, .22), 'pine': (.12, .36, .22), 'bamboo': (.35, .6, .2), 'bare': (.45, .38, .45), 'maple': (.8, .25, .1), 'persimmon': (.9, .5, .1), 'plum': (.85, .35, .55), 'rock': (.3, .3, .33), 'cliff': (.35, .28, .28), 'reeds': (.65, .6, .3), 'bush': (.3, .45, .3), 'tent': (.6, .5, .2), 'campfire': (1, .4, 0)}
    def stamp(x, z, hw, hd, ry, col, round_=False):
        r = math.hypot(hw, hd); a0, a1 = int(max((x - r - x0) * k, 0)), int(min((x + r - x0) * k + 1, px)); b0, b1 = int(max((z - r - z0) * k, 0)), int(min((z + r - z0) * k + 1, px))
        if a1 <= a0 or b1 <= b0: return
        q = (slice(b0, b1), slice(a0, a1)); lx, lz = local(x, z, ry, gx[q], gz[q]); m = (lx * lx / hw ** 2 + lz * lz / hd ** 2 < 1) if round_ else (np.abs(lx) < hw) & (np.abs(lz) < hd); c[q][m] = c[q][m] * .25 + np.array(col) * .75
        if not round_ and hd > 2: m = m & (lz > hd - max(.8, 1.5 / k)); c[q][m] = (1, .9, .5)
    for nm in sorted(OBJ, key=lambda n: SIZE[n][1]):
        col = next((v for kk, v in COL.items() if nm.startswith(kk)), (.55, .42, .3)); t = nm in TREES or nm.startswith(('bush', 'reeds', 'rock', 'grass', 'fern', 'shrub', 'berries', 'flower'))
        for o in OBJ[nm]: f = .3 if nm in TREES else .5; stamp(o[0], o[2], max(SIZE[nm][0] * o[4] * f, .7 / k), max(SIZE[nm][2] * o[4] * f, .7 / k), o[3], col, t)
    for x, z, r, col in extra: stamp(x, z, r, r, 0, col, True)
    png(file, c)
ex = [(e['x'], e['z'], 1.2, (1, 0, 1)) for e in EN] + [(e['x'], e['z'], 1.0, (0, .4, 1)) for e in NPCS] + [(sx, sz, 1.4, (0, 1, 0))]
render_map(os.path.join(ROOT, 'docs/renders/level_map.png'), extra=ex)
if 'zoom' in os.environ.get('MAP', ''): render_map(os.environ['MAPOUT'], *[float(v) for v in os.environ['MAP'].split(':')[1].split(',')], 1280, ex)
