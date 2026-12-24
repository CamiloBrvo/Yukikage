"""Tileable barks of trees.glb, light enough to be tinted by COLOR_0: bark_pine (plates and flakes), bark_sugi (long red fibres), bark_smooth (birch, cherry, zelkova: rings of lenticels).
One tile = 1 m around x 2 m along the stem. Run by trees.py when blender/trees_tex/bark_*.png is missing; alone:  Blender -b --factory-startup -P blender/trees_bark.py"""
import bpy, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import trees_tex as T
N = 1024; hx, lin2s, sstep = T.hx, T.lin2s, T.sstep; lerp = lambda a, b, t: a + (b - a) * t
yy, xx = np.mgrid[0:N, 0:N] / N          # x around, y along
def hsh(i, j, s): h = np.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453; return h - np.floor(h)
def pn(fx, fy, s, x=xx, y=yy):
    """periodic value noise, -1..1"""
    X, Y = x * fx, y * fy; i, j = np.floor(X), np.floor(Y); a, b = X - i, Y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); h = lambda u, v: hsh(np.mod(i + u, fx), np.mod(j + v, fy), s)
    return ((h(0, 0) * (1 - a) + h(1, 0) * a) * (1 - b) + (h(0, 1) * (1 - a) + h(1, 1) * a) * b) * 2 - 1
def fbm(fx, fy, s, o=4): return sum(pn(fx * 2 ** k, fy * 2 ** k, s + k) * .5 ** k for k in range(o))
def cells(nx, ny, s, x, y, jit=.42):
    """periodic Voronoi -> distance to the border, id of the cell (0..1), offset to its centre"""
    X, Y = x * nx, y * ny; i, j = np.floor(X), np.floor(Y); d1 = np.full(x.shape, 9.); d2 = d1.copy(); idc = np.zeros(x.shape); ox, oy = np.zeros(x.shape), np.zeros(x.shape)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            u, v = np.mod(i + a, nx), np.mod(j + b, ny); px, py = i + a + .5 + jit * (2 * hsh(u, v, s) - 1), j + b + .5 + jit * (2 * hsh(u, v, s + 9) - 1); d = np.hypot(X - px, Y - py); new = d < d1; d2 = np.where(new, d1, np.minimum(d2, d)); idc = np.where(new, hsh(u, v, s + 5), idc); ox, oy = np.where(new, X - px, ox), np.where(new, Y - py, oy); d1 = np.where(new, d, d1)
    return d2 - d1, idc, ox, oy
def normal(h, depth):
    """h in 0..1, depth in metres -> tangent normal map (u around 1 m, v along 2 m)"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * depth * N / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * depth * N / 4; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
def mix(c, stops):
    """colour ramp"""
    out = np.zeros((*c.shape, 3)); out[:] = stops[0][1]
    for (a, ca), (b, cb) in zip(stops, stops[1:]): t = np.clip((c - a) / (b - a), 0, 1)[..., None]; out = np.where(c[..., None] >= a, lerp(ca, cb, t), out)
    return out
def pine():
    wx, wy = xx + .034 * fbm(4, 4, 1) + .006 * pn(26, 18, 6), yy + .040 * fbm(4, 4, 3) + .008 * pn(26, 18, 9); e, idc, ox, oy = cells(8, 6, 11, wx, wy, .48); e2, id2, _, _ = cells(19, 17, 23, wx + .005 * pn(40, 30, 2), wy + .006 * pn(30, 30, 5), .48); crack = sstep(.0, .20 + .10 * pn(7, 5, 13), e + .05 * pn(34, 26, 15)); crack = lerp(crack, 1, .45 * sstep(.1, .6, pn(6, 5, 19))); fl = sstep(.0, .10, e2); lay = np.floor(id2 * 4) / 4
    h = crack * (.55 + .22 * idc + .16 * lay + .05 * fl) + .05 * fbm(24, 24, 7, 3); h = np.clip(h, 0, 1); c = mix(np.clip(.15 + .75 * lay + .22 * fbm(9, 9, 5), 0, 1), [(0, hx('8a5a3e')), (.4, hx('b9825e')), (.75, hx('cf9f7c')), (1, hx('dcbca0'))])
    c = c * lerp(.16, 1, crack)[..., None] * lerp(.66, 1, fl)[..., None] * (1 + .16 * fbm(40, 40, 17, 2) + .16 * pn(170, 60, 27))[..., None]; return c, h, .030
def sugi():
    w = xx + .010 * fbm(3, 3, 2) + .004 * pn(9, 14, 8); f = lambda n, s: 1 - np.abs(pn(n, 4, s, w, yy)); r = f(13, 1) ** 2.2 * .55 + f(29, 4) ** 2 * .30 + f(64, 6) ** 2 * .15; fis = lambda n, s, wd: sstep(.0, wd, np.abs((w * n + .42 * pn(5, 4, s) + .16 * pn(9, 11, s + 1) + .5) % 1 - .5) + .5 * wd * (1 + 1.3 * pn(n, 6, s + 2, np.floor(w * n + .42 * pn(5, 4, s) + .16 * pn(9, 11, s + 1) + .5) / n + .5 / n, yy))); gap = np.minimum(fis(12, 41, .16), lerp(.55, 1, fis(31, 51, .22))); strip = sstep(.35, .5, pn(16, 5, 31, w, yy) + .15 * pn(60, 9, 2))
    h = np.clip(gap * (.30 + .55 * r) + .16 * strip, 0, 1); c = mix(np.clip(.10 + .8 * r + .20 * fbm(6, 4, 9), 0, 1), [(0, hx('6b3f2d')), (.45, hx('9c6245')), (.8, hx('bd8562')), (1, hx('cfa98a'))]); c = lerp(c, np.broadcast_to(hx('b7a294'), c.shape), (.45 * strip)[..., None])
    return c * lerp(.18, 1, gap)[..., None] * (1 + .20 * pn(150, 10, 7, w, yy) + .22 * pn(340, 24, 17, w, yy) + .10 * pn(300, 160, 4))[..., None], h, .028
def smooth_():
    c = np.ones((N, N, 3)) * hx('e8e2d8') * (1 + .05 * fbm(4, 8, 3))[..., None]; h = .6 + .05 * fbm(7, 16, 4); rng = np.random.default_rng(5); d = np.zeros((N, N))
    for i in range(230):          # lenticels: thin lens-shaped slits across the stem
        x0, y0, w, t = rng.random(), rng.random(), rng.uniform(.012, .075) * (1 if i % 7 else 1.8), rng.uniform(.0010, .0028); dx = np.abs((xx - x0 + .5) % 1 - .5) / w; dy = np.abs((yy + .003 * pn(12, 3, i % 5) - y0 + .5) % 1 - .5) / t; d = np.maximum(d, np.clip(1.25 - np.hypot(dx, dy) ** 1.4, 0, 1) * rng.uniform(.55, 1))
    for i in range(5):            # old branch scars: dark chevrons
        x0, y0, s = rng.random(), rng.random(), rng.uniform(.05, .10); dx = ((xx - x0 + .5) % 1 - .5) / s; dy = ((yy - y0 + .5) % 1 - .5) * 2 / s; m = np.exp(-(dx * 1.1) ** 4 - ((dy + .55 * np.abs(dx) + .05 * fbm(20, 20, i, 2)) / .17) ** 2) + np.exp(-(dx / .32) ** 2 - ((dy + .05) / .30) ** 2); d = np.maximum(d, np.clip(m, 0, 1))
    peel = sstep(.42, .52, fbm(3, 9, 21)); d = np.clip(d, 0, 1); c = lerp(c, np.broadcast_to(hx('d9b99a'), c.shape), (.5 * peel)[..., None]); c = lerp(c, np.broadcast_to(hx('2e2522'), c.shape), (d * .9)[..., None]); return c, np.clip(h - .35 * d + .06 * peel, 0, 1), .010
def save(name, a):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True); p = np.ones((*a.shape[:2], 4), np.float32); p[..., :3] = a; im.pixels.foreach_set(p.ravel()); im.file_format = 'PNG'; im.filepath_raw = os.path.join(T.OUT, name + '.png'); im.save()
BARKS = {'bark_pine': pine, 'bark_sugi': sugi, 'bark_smooth': smooth_}
def ensure(force=False):
    for n, f in BARKS.items():
        if force or not os.path.exists(os.path.join(T.OUT, n + '_nrm.png')): c, h, d = f(); save(n, lin2s(c)); save(n + '_nrm', normal(h, d).reshape(N, N, 3)); print('[bark]', n, 'mean', np.round(c.mean((0, 1)), 3))
if __name__ == '__main__': ensure(True)
