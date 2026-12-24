"""Shared tools of the level scripts: seeded noise, a square height grid and everything measured on it. Pure numpy.
globals().update(grid(n, size)) gives a script the functions that belong to one grid (X, Z, RAD, local, world, rect_sd, bil, resample, along, up, ...)."""
import math
import numpy as np
PI = math.pi
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t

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
def spread(m, n):
    """metres to the nearest True cell of m, capped at n (octagonal distance, 1 cell = 1 m)"""
    d = np.where(m, 0.0, float(n)); cur = m.copy()
    for k in range(1, n):
        p = np.pad(cur, 1); cur = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if k % 2 == 0: cur = cur | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
        d[cur & (d == n)] = k
    return d

def grid(N, S):
    ax = np.linspace(-S / 2, S / 2, N); X, Z = np.meshgrid(ax, ax)
    def local(x, z, ry, px=X, pz=Z):
        c, s = math.cos(ry), math.sin(ry); dx, dz = px - x, pz - z; return c * dx - s * dz, s * dx + c * dz
    def world(x, z, ry, lx, lz): c, s = math.cos(ry), math.sin(ry); return x + c * lx + s * lz, z - s * lx + c * lz
    def rect_sd(x, z, hw, hd, ry=0, px=X, pz=Z): lx, lz = local(x, z, ry, px, pz); a, b = np.abs(lx) - hw, np.abs(lz) - hd; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0)
    def bil(f, x, z):
        u = min(max((x / S + .5) * (N - 1), 0), N - 1.001); v = min(max((z / S + .5) * (N - 1), 0), N - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
        return (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b
    def bils(f, x, z):
        """bil for arrays of points"""
        u = np.clip((np.asarray(x, float) / S + .5) * (N - 1), 0, N - 1.001); v = np.clip((np.asarray(z, float) / S + .5) * (N - 1), 0, N - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
        return (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b
    def resample(pts, step=1.0, smooth=4):
        """evenly spaced, smoothed polyline; extra columns (height, width ...) are carried along"""
        p = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; n = max(int(d[-1] / step), 2); t = np.linspace(0, d[-1], n + 1); q = np.stack([np.interp(t, d, p[:, k]) for k in range(p.shape[1])], 1)
        for _ in range(int(smooth * smooth * 2)): q[1:-1] = .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]
        return q
    def along(q, reach=26):
        """distance to the polyline q and arc index (float) for the whole grid, exact within reach metres"""
        D, T = np.full_like(X, 1e9), np.zeros_like(X); q = q[:, :2]
        for s in range(0, len(q) - 1, 16):
            sg = q[s:s + 17]; lo, hi = sg.min(0) - reach, sg.max(0) + reach; j0, j1 = [int(np.clip(v + S / 2, 0, N - 1)) for v in (lo[1], hi[1])]; i0, i1 = [int(np.clip(v + S / 2, 0, N - 1)) for v in (lo[0], hi[0])]; w = (slice(j0, j1 + 1), slice(i0, i1 + 1)); x, z, d, t = X[w], Z[w], D[w], T[w]
            for k in range(len(sg) - 1):
                a, b = sg[k], sg[k + 1] - sg[k]; u = np.clip(((x - a[0]) * b[0] + (z - a[1]) * b[1]) / (b @ b), 0, 1); e = np.hypot(x - a[0] - u * b[0], z - a[1] - u * b[1]); m = e < d; d[m] = e[m]; t[m] = s + k + u[m]
        return D, T
    def up(a):
        """bicubic-ish upsampling of a coarse square grid to this grid"""
        n = a.shape[0]; t = np.linspace(0, n - 1, N); i = np.clip(t.astype(int), 0, n - 2); f = t - i; ix = [np.clip(i + k, 0, n - 1) for k in (-1, 0, 1, 2)]; w = [(-f + 2 * f * f - f ** 3) / 2, (2 - 5 * f * f + 3 * f ** 3) / 2, (f + 4 * f * f - 3 * f ** 3) / 2, (-f * f + f ** 3) / 2]
        b = sum(a[:, k] * v for k, v in zip(ix, w)); return sum(b[k, :] * v[:, None] for k, v in zip(ix, w))
    return dict(N=N, S=S, X=X, Z=Z, RAD=np.hypot(X, Z), local=local, world=world, rect_sd=rect_sd, bil=bil, bils=bils, resample=resample, along=along, up=up)

def solve(BASE, C, M, L=9.0, it=700):
    """screened Poisson: the fixed cells M take the height C, their difference to BASE fades out around them over about L metres"""
    d = np.where(M, C - BASE, 0.0); f = d.copy(); k = 1 / (1 + 1 / (4 * L * L)) / 4
    for _ in range(it): p = np.pad(d, 1, mode='edge'); d = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * k; d[M] = f[M]
    return BASE + d
