"""Hand made tileable materials (see SCANNED at the end: twenty-one of them are now built by blender/scans.py) -> public/textures/<name>_{col,nrm,orm}.webp      pure numpy, seeded, periodic by construction
Run: Blender -b --factory-startup -P blender/surfaces.py [-- only=wood_dark,tatami] [fast]
     (also works with Blender's own python binary directly, bpy is not used)
col sRGB albedo without light | nrm OpenGL (+Y = +V) | orm R occlusion, G roughness, B metalness for metal_*, for everything else B = relief 0 (joints, hollows) .. 1 (crests), used to settle snow, water and frost
detail.webp: strip of 8 fine layers for the close range, R G = normal, B = tone (.5 neutral), order DETAIL below, 512 px each
U = right, V = up in the image (Blender UV). Orientation of the oriented ones:
  wood_*: grain along U | straw: stalks along U | tile_roof, thatch: V+ = up the slope (exposed lower edge of a tile = V- side), 7 columns x 8 courses per tile
  stone_dressed (2 m), cloth_canvas paper_washi ceramic_glaze moss (1 m): no direction | bamboo_culm (1 m): culm along V, nodes at V = .25 and .75
  bark_a: fissures along V (V up the trunk) | tatami: ribs along U | stone_block: 4 courses of .5 m, joints at V multiples of .25 | wood_floor: 10 boards of .2 m, joints at V multiples of .1"""
import os, sys, zlib, struct, subprocess, tempfile, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = os.environ.get('TEX_OUT') or os.path.join(ROOT, 'public', 'textures'); os.makedirs(TEX, exist_ok=True)
F = np.float32
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
FAST = 'fast' in ARGS; ONLY = next((a[5:].split(',') for a in ARGS if a.startswith('only=')), None)
CWEBP = next((p for p in ('/opt/homebrew/bin/cwebp', '/usr/local/bin/cwebp') if os.path.exists(p)), 'cwebp')


# ------------------------------------------------------------------ helpers
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, m): m = m[..., None] if np.ndim(m) == 2 else m; return a + (b - a) * m


def ramp(x, stops):
    """scalar field -> colour through hex stops [(position, 'rrggbb'), ...]"""
    p = [s[0] for s in stops]; c = np.stack([rgb(s[1]) for s in stops]); return np.stack([np.interp(x, p, c[:, k]) for k in range(3)], -1).astype(F)


class Tile:
    """square periodic canvas of n pixels covering S metres"""
    def __init__(s, n, S, seed):
        s.n, s.S, s.r = n, S, np.random.default_rng(seed); s.px = S / n; a = ((np.arange(n) + .5) * s.px).astype(F); s.u, s.v = a[None, :], a[:, None]
        s.fu, s.fv = np.fft.rfftfreq(n, s.px)[None, :].astype(F), np.fft.fftfreq(n, s.px)[:, None].astype(F)

    def blur(s, a, su, sv=None):
        sv = su if sv is None else sv; g = np.exp(-2 * np.pi ** 2 * ((s.fu * su) ** 2 + (s.fv * sv) ** 2)); return np.fft.irfft2(np.fft.rfft2(a) * g, s=(s.n, s.n)).astype(F)

    def noise(s, su, sv=None):
        """smooth periodic noise, features about su x sv metres, mean 0, std 1"""
        a = s.blur(s.r.standard_normal((s.n, s.n)).astype(F), su * .45, (su if sv is None else sv) * .45); a -= a.mean(); return a / (a.std() + 1e-9)

    def fbm(s, su, sv=None, o=4, g=.5):
        sv = su if sv is None else sv; out, w = 0, 0
        for k in range(o): out = out + s.noise(su / 2 ** k, sv / 2 ** k) * g ** k; w += g ** (2 * k)
        return out / w ** .5

    def warp(s, a, du, dv):
        """resample a at (u + du, v + dv), metres, periodic"""
        x, y = (np.arange(s.n)[None, :] + du / s.px), (np.arange(s.n)[:, None] + dv / s.px); x, y = np.broadcast_arrays(x, y); i, j = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32); fx, fy = (x - i).astype(F), (y - j).astype(F); m = s.n
        if a.ndim == 3: fx, fy = fx[..., None], fy[..., None]
        return (a[j % m, i % m] * (1 - fx) + a[j % m, (i + 1) % m] * fx) * (1 - fy) + (a[(j + 1) % m, i % m] * (1 - fx) + a[(j + 1) % m, (i + 1) % m] * fx) * fy

    def cells(s, nx, ny, jit=.8, stagger=False, du=0, dv=0):
        """periodic worley. returns border distance (m), id, local vector from the centre (u, v)"""
        cx, cy = s.S / nx, s.S / ny; J = s.r.random((ny, nx, 2)).astype(F) * jit + (1 - jit) / 2; x, y = np.broadcast_arrays((s.u + du) / cx, (s.v + dv) / cy); iy = np.floor(y).astype(np.int32); D1 = np.full(x.shape, 99, F); D2 = D1.copy(); A = np.zeros((*x.shape, 2), F); B = A.copy(); I = np.zeros(x.shape, np.int32)
        for oy in (-1, 0, 1):
            ry = iy + oy; sh = (ry % 2) * .5 if stagger else 0; ix = np.floor(x - sh).astype(np.int32)
            for ox in (-1, 0, 1):
                rx = ix + ox; j = J[ry % ny, rx % nx]; vx, vy = (x - sh - rx - j[..., 0]) * cx, (y - ry - j[..., 1]) * cy; d = vx * vx + vy * vy; m = d < D1; k = ~m & (d < D2); V = np.stack([vx, vy], -1)
                D2 = np.where(m, D1, np.where(k, d, D2)); B = np.where(m[..., None], A, np.where(k[..., None], V, B)); D1 = np.where(m, d, D1); A = np.where(m[..., None], V, A); I = np.where(m, (ry % ny) * nx + rx % nx, I)
        return ((D2 - D1) / (2 * np.sqrt(((A - B) ** 2).sum(-1)) + 1e-6)).astype(F), I, A.astype(F)

    def bricks(s, rows, cuts, du=0, dv=0):
        """rows along U; cuts = per row the sorted joint positions in metres. returns distance to horizontal joint, to vertical joint, id"""
        hgt = s.S / rows; u, v = np.broadcast_arrays((s.u + du) % s.S, (s.v + dv) % s.S); r = np.minimum((v / hgt).astype(np.int32), rows - 1); f = v - r * hgt; dh = np.minimum(f, hgt - f); dw = np.full(u.shape, 9, F); I = np.zeros(u.shape, np.int32); k = 0
        for q in range(rows):
            m = r == q; x = u[m]; c = np.array(cuts[q]); d = np.abs(x[:, None] - c[None]); dw[m] = np.minimum(d, s.S - d).min(1); I[m] = k + np.searchsorted(c, x) % len(c); k += len(c)
        return dh.astype(F), dw, I, k

    def strands(s, count, L, W, ang=0, spread=.1, bend=0, lift=.5):
        """stamps count overlapping stalks. returns height (m), id (-1 none), across (-1..1)"""
        n, p = s.n, s.px; H = np.zeros((n, n), F); I = np.full((n, n), -1, np.int32); X = np.zeros((n, n), F); r = s.r
        for k in range(count):
            l, w, a = L * r.uniform(.6, 1.2) / 2, W * r.uniform(.65, 1.3) / 2, ang + r.normal(0, spread); c, z = np.cos(a), np.sin(a); b = bend * r.normal() * l; ex, ey = abs(c) * l + abs(z) * (w + abs(b)) + p, abs(z) * l + abs(c) * (w + abs(b)) + p; cx, cy = r.uniform(0, s.S, 2)
            i, j = np.arange(int((cx - ex) / p), int((cx + ex) / p) + 1), np.arange(int((cy - ey) / p), int((cy + ey) / p) + 1); x, y = ((i + .5) * p - cx)[None], ((j + .5) * p - cy)[:, None]; t = (x * c + y * z) / l; q = (-x * z + y * c - b * (t * t - .4)) / w
            z0 = r.random() * lift * W; h = z0 + w * np.sqrt(np.clip(1 - q * q, 0, 1)); ok = (np.abs(q) < 1) & (np.abs(t) < 1); g = np.ix_(j % n, i % n); old = H[g]; m = ok & (h > old); old[m] = h[m]; H[g] = old; o = I[g]; o[m] = k; I[g] = o; o = X[g]; o[m] = q[m]; X[g] = o
        return H, I, X


def tone(t, I, k, lo=-1, hi=1):
    a = t.r.uniform(lo, hi, k + 1).astype(F); a[-1] = 0; return a[I]


def spots(t, nx, r, share, wob=.22):
    """round colonies (lichen, drops of moss, dents): 0..1, own tone"""
    w = t.fbm(r * 2., None, 3, .35) * r * wob; w2 = t.fbm(r * 2., None, 3, .35) * r * wob; bd, I, A = t.cells(nx, nx, .9, du=w, dv=w2); k = nx * nx; R = r * tone(t, I, k, .35, 1.) * (tone(t, I, k, 0, 1) < share); d = np.hypot(A[..., 0], A[..., 1]); return (1 - ss(.72, 1., d / np.maximum(R, 1e-5))) * (R > 0), tone(t, I, k), d / np.maximum(R, 1e-5)


def png(path, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]; h, w, c = a.shape; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(); ch = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 1)) + ch(b'IEND', b''))


def half(a): return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


def save(name, t, col, h, rough, metal=0., ao=1., ns=1., mean=None, radii=(.006, .025, .08)):
    """h in metres (real relief), ns = normal strength, ao = occlusion strength, mean = target average colour (hex)"""
    sl = lambda ax: (np.roll(h, -1, ax) - np.roll(h, 1, ax)) / (2 * t.px) * ns; gx, gy = sl(1), sl(0); k = 1 / np.sqrt(1 + (gx * gx + gy * gy) / 2.6); gx, gy = gx * k, gy * k; l = 1 / np.sqrt(1 + gx * gx + gy * gy); nrm = np.stack([-gx * l, -gy * l, l], -1) * .5 + .5
    occ = np.zeros_like(h)
    for r in radii:
        if r > t.px * .7: occ += np.clip((t.blur(h, r) - h) / r, 0, 1)
    occ = np.clip(1 - ao * 1.5 * occ / len(radii) ** .5, .15, 1)
    if mean: g = rgb(mean) / np.clip(col.reshape(-1, 3).mean(0), .01, 1); col = col * g
    if not np.any(metal): lo, hi = np.percentile(h[::4, ::4], (2, 98)); metal = np.clip((h - lo) / (hi - lo + 1e-9), 0, 1)
    orm = np.stack([occ, np.clip(np.broadcast_to(rough, h.shape), .04, 1), np.broadcast_to(np.float32(metal), h.shape)], -1)
    if t.n > 1024: orm = half(orm)
    with tempfile.TemporaryDirectory() as d:
        ps = []
        for s, a, q in (('col', col, 88), ('nrm', nrm, 90), ('orm', orm, 84)):
            f = os.path.join(d, s + '.png'); png(f, a); ps.append(subprocess.Popen([CWEBP, '-quiet', '-m', '4', '-q', str(q), *(['-sharp_yuv'] if s != 'orm' else []), f, '-o', os.path.join(TEX, f'{name}_{s}.webp')]))
        for p in ps:
            if p.wait(): raise RuntimeError('cwebp ' + name)


# ------------------------------------------------------------------ wood
def grain(t, rings, wob, knots=0, su=.7, sv=.10, kr=.05):
    """growth rings drawn lengthwise: phase field, late wood lines 0..1, fibre noise, knot mask"""
    ph = rings * t.v / t.S + wob * t.fbm(su, sv, 3, .4) ; kn = np.zeros((t.n, t.n), F)
    for _ in range(knots):
        cu, cv, r = *t.r.uniform(0, t.S, 2), kr * t.r.uniform(.6, 1.2); du, dv = (t.u - cu + t.S / 2) % t.S - t.S / 2, (t.v - cv + t.S / 2) % t.S - t.S / 2; q = np.exp(-((du / (r * 3.4)) ** 2 + (dv / (r * 1.25)) ** 2)); ph = ph + 3.2 * q; kn = np.maximum(kn, np.exp(-((du / (r * .50)) ** 2 + (dv / (r * .30)) ** 2) ** 2))
    f = ph % 1; late = ss(.35, .93, f) * (1 - ss(.93, 1, f)); return ph, late.astype(F), t.noise(.22, .0032) * .6 + t.noise(.09, .006) * .5, kn


def checks(t, n, lo, hi, w):
    """long drying cracks that wander with the grain; 0..1"""
    out = np.zeros((t.n, t.n), F); wv = t.noise(.5, .5) * .006 + t.noise(.1, .1) * .0012
    for _ in range(n):
        cu, cv, l = *t.r.uniform(0, t.S, 2), t.r.uniform(lo, hi) / 2; du, dv = (t.u - cu + t.S / 2) % t.S - t.S / 2, (t.v + wv - cv + t.S / 2) % t.S - t.S / 2; a = np.clip(1 - (du / l) ** 2, 0, 1) ** .6 * w * t.r.uniform(.6, 1.2); out = np.maximum(out, np.clip(1.3 - np.abs(dv) / (a + 1e-5), 0, 1) * (a > w * .12))
    return out


def pores(t, thr=1.75): return np.clip((t.noise(.030, .0019) - thr) * 1.5, 0, 1)      # short dark vessels along the grain


def wood_dark(n):
    t = Tile(n, 2, 11); ph, late, fib, kn = grain(t, 34, 2.1, 5); big = t.fbm(.5, .10, 3); ck = checks(t, 15, .5, 1.9, .0022); fine = checks(t, 60, .10, .5, .0011); wear = ss(.3, 1.6, t.fbm(.5, .09, 3)); po = pores(t); ridge = t.noise(.35, .0045)
    x = .46 + .055 * big - .21 * late + .055 * fib + .030 * ridge; col = ramp(x, [(0, '1d1512'), (.3, '30231d'), (.5, '42322a'), (.72, '594539'), (1, '77604f')]); col = mix(col, rgb('77726e') * (.8 + .25 * x[..., None]), .22 * wear * (1 - .6 * late))      # silvered by the weather, on the soft early wood
    col = mix(col, rgb('1b120f'), .75 * kn); col *= (1 - .72 * np.maximum(ck, .6 * fine))[..., None] * (1 - .28 * po)[..., None]
    save('wood_dark', t, col, .0013 * late + .00035 * fib + .00025 * ridge - .004 * ck - .0016 * fine - .0004 * po + .0012 * kn + .0012 * big, .80 - .12 * late + .07 * wear + .1 * ck, ns=1.05, mean='423730')


def wood_red(n):
    t = Tile(n, 2, 12); ph, late, fib, kn = grain(t, 22, 1.6, 3); big = t.fbm(.8, .3, 4); ck = checks(t, 7, .3, 1.2, .0016); brush = t.noise(.5, .0036)
    worn = .85 * ss(2.35, 2.62, t.fbm(.22, .018, 5, .62) + .35 * late + .2 * big)                               # lacquer flaked along the grain
    thin = ss(.2, 1.6, big + .5 * t.noise(.4, .03)); col = ramp(.5 + .07 * big + .05 * fib - .10 * late, [(0, '7c170f'), (.35, 'a4231a'), (.6, 'b92e20'), (1, 'd04a33')]); col = mix(col, rgb('8d2219'), .20 * thin); col = mix(col, rgb('d4705a'), .10 * ss(.4, 1.8, t.fbm(.7, .5, 3))); lipw = np.clip(4 * worn * (.85 - worn) / .72, 0, 1); col = mix(col, ramp(.5 - .3 * late + .1 * fib, [(0, '241612'), (1, '6b4d3c')]), worn); col = mix(col, rgb('6a130c'), .5 * lipw)      # chalky bloom, brush marks, chipped lips; col *= (1 - .65 * ck)[..., None]
    save('wood_red', t, col, .00055 * late + .00016 * fib + .00016 * brush - .0011 * worn - .003 * ck + .0008 * big, .50 + .07 * big + .30 * worn + .05 * late, ns=1., mean='ab2b1f')


def wood_light(n):
    t = Tile(n, 2, 13); ph, late, fib, kn = grain(t, 30, 2.6, 3, .9, .12, .035); big = t.fbm(.9, .2, 3); ck = checks(t, 4, .3, .9, .0011)
    po = pores(t); x = .56 + .05 * big - .25 * late + .05 * fib - .10 * po + .02 * t.noise(.35, .0045); col = ramp(x, [(0, '63452b'), (.35, '86663f'), (.55, 'a07e55'), (.8, 'b8966b'), (1, 'cbad82')]); col = mix(col, rgb('5a3a22'), .8 * kn); col *= (1 - .6 * ck)[..., None]
    save('wood_light', t, col, .0006 * late + .00022 * fib - .002 * ck, .66 - .08 * late + .04 * big, mean='977650')


def wood_floor(n):
    t = Tile(n, 2, 14); rows = 10; cuts = [[(q * .7 + t.r.uniform(-.15, .15)) % 2] for q in range(rows)]; dh, dw, I, k = t.bricks(rows, cuts); off = t.r.uniform(-1, 1, (2, rows)).astype(F); row = np.minimum((t.v / .2).astype(int), rows - 1)[:, 0]
    ph, late, fib, kn = grain(t, 26, 2.2, 4, .8, .1, .03); po = pores(t); sh = [np.broadcast_to(o[row][:, None], (n, n)) for o in off]; late, fib, kn, po = (t.warp(a, sh[0], sh[1]) for a in (late, fib, kn, po)); tn, hue = tone(t, I, k), tone(t, I, k)
    d = np.minimum(dh, dw); gap = 1 - ss(.0010, .0030, d); edge = ss(.0025, .012, d); end = (1 - ss(.0, .05, dw)) * (.6 + .4 * np.clip(fib, -1, 1)); big = t.fbm(.5, .4, 3); feet = ss(-.4, 1.3, t.fbm(.7, .35, 3)) * edge; scr = checks(t, 26, .06, .3, .0007)      # end grain drinks and darkens; steps polish the middle
    x = .5 + .15 * tn + .03 * big - .17 * late + .045 * fib - .09 * po + .05 * feet; col = ramp(x, [(0, '38251a'), (.35, '583c29'), (.55, '704f37'), (.8, '8c6647'), (1, 'a67d59')]); col = mix(col, col * np.array([1.07, .99, .90], F), hue * .5 + .5); col = mix(col, rgb('3b2416'), .7 * kn); col *= (1 - .28 * end)[..., None]
    nail = np.zeros((n, n), F)
    for q in range(rows):
        for du in (-.035, .035):
            for dv in (.05, .15): u, v = (t.u - cuts[q][0] - du + 1) % 2 - 1, (t.v - q * .2 - dv + 1) % 2 - 1; nail = np.maximum(nail, 1 - ss(.0032, .0046, np.hypot(u, v)))
    col = mix(col, rgb('1f1a18'), .85 * nail); col *= (1 - .82 * gap)[..., None] * (.88 + .12 * edge)[..., None]
    save('wood_floor', t, col, .0004 * late + .0001 * fib + .0022 * edge - .004 * gap + .0006 * tn - .0003 * po - .0006 * nail - .0005 * scr, .50 + .06 * big - .06 * late + .35 * gap + .05 * tn - .16 * feet + .10 * end, mean='6b5443')


# ------------------------------------------------------------------ walls, roofs
def plaster(name, n, seed, stops, mean, straw):
    t = Tile(n, 3, seed); a, b = t.fbm(.9, .7, 4), t.fbm(.28, .28, 4); fine = t.noise(.006); H, I, X = t.strands(420, .75, .15, .1, .55, .35, .8); tn = tone(t, I, 420); lip = ss(.80, 1., np.abs(X)) * ss(-.2, .8, t.noise(.10)); drag = t.warp(t.noise(.28, .008), t.noise(.5) * .05, t.noise(.6) * .10)      # overlapping passes of the trowel, each with its own tilt, its lip and its fine drag lines
    on = ss(-.7, .6, t.noise(.6)); facet = t.blur((tn * X).astype(F), .004) * on; lip = t.blur(lip.astype(F), .003) * on; hair = checks(t, 3, .25, .7, .0011) * ss(-.2, .6, t.noise(.2)); pit = np.clip(t.noise(.011) - 2.5, 0, 1); damp = ss(.4, 1.9, a)
    x = .55 + .050 * a + .045 * b + .030 * facet + .035 * lip + .018 * drag * on; col = ramp(x, stops); col = mix(col, col * np.array([.96, .955, .93], F), damp); col *= (1 + .010 * fine)[..., None]; col *= (1 - .34 * hair - .25 * pit)[..., None]; h = .0014 * a + .0010 * b + .0013 * facet + .0007 * lip + .00022 * drag * on + .00010 * fine - .0013 * hair - .001 * pit
    if straw: H, S, X = t.strands(1700, .045, .0030, 0, 1.6, .15); m = (S >= 0) * ss(-.4, .9, t.noise(.35)); col = mix(col, ramp(.5 + .5 * tone(t, S, 1700), [(0, '8a6a3e'), (1, 'd0ad72')]), .60 * m); h = h + .4 * H * m
    save(name, t, col, h, .90 - .04 * facet - .05 * lip, mean=mean, ns=1.1)


def plaster_white(n): plaster('plaster_white', n, 21, [(0, 'b9b4a8'), (.35, 'd0cbc0'), (.6, 'ddd9cf'), (1, 'ebe8e0')], 'd9d5ca', False)
def plaster_ochre(n): plaster('plaster_ochre', n, 22, [(0, '8a673f'), (.35, 'a37f52'), (.6, 'b69060'), (1, 'caa878')], 'b08b5d', True)


def tile_roof(n):
    t = Tile(n, 2, 23); C, R = 7, 8; w, l = 2 / C, 2 / R; x = (t.u / w + .5) % 1 - .5; X = x * w; cu = np.floor(t.u / w + .5).astype(int) % C; pu = np.floor(t.u / w).astype(int) % C; rc = .062                          # cover tile centred on every column joint
    cover = np.sqrt(np.clip(1 - (X / rc) ** 2, 0, 1)); isc = np.broadcast_to(np.abs(X) < rc, (n, n))
    fp, fc = (t.v / l) % 1, ((t.v / l + .5) % 1); ip, ic = np.floor(t.v / l).astype(int) % R, np.floor(t.v / l + .5).astype(int) % R
    pan = .042 * (1 - np.clip((np.abs(X) - rc) / (w / 2 - rc), 0, 1)) ** 2; lip = lambda f, e=.05: ss(0, e, f)      # rounded lower edge, then the tile dives under the next one
    hp = pan + .020 * (1 - fp) * lip(fp) ; hc = .030 + .046 * cover * (1 + .10 * (1 - fc)) + .013 * (1 - fc) * lip(fc, .06)
    h = np.where(isc, hc, hp).astype(F); I = np.where(isc, ic * C + cu, R * C + ip * C + pu); tn = tone(t, I, 2 * R * C); hue = tone(t, I, 2 * R * C); a, b = t.fbm(.4, .6, 4), t.fbm(.05, .08, 3)
    joint = np.where(isc, 1 - ss(0, .035, fc), 1 - ss(0, .035, fp)); under = np.where(isc, ss(.93, 1., fc), ss(.90, 1., fp)); side = (~isc) * (1 - ss(0, .022, np.abs(X) - rc))
    xx = .5 + .15 * tn + .03 * a + .05 * b + .34 * np.where(isc, cover - .62, -.34) + .22 * joint; col = ramp(xx, [(0, '171d25'), (.3, '252d38'), (.5, '323c49'), (.75, '475361'), (1, '677482')]); col = mix(col, col * np.array([1.08, 1.0, .93], F), (hue * .5 + .5) * .8)
    fire = ss(.2, 1.8, t.fbm(.16, .22, 4)); col = mix(col, col * np.array([1.30, 1.22, 1.12], F), .55 * fire); rub = np.where(isc, ss(.80, .99, cover), 0) * ss(-.2, 1.2, a); col = mix(col, rgb('6d7986'), .30 * rub)      # silver bloom of the kiln, polished crowns
    sp, st, sr = spots(t, 26, .017, .20); lich = np.maximum(.5 * ss(1.0, 2.6, t.fbm(.09, .12, 5, .65) + .5 * side), sp * ss(-.2, .8, t.fbm(.35, None, 3) + .5 * side)); col = mix(col, mix(np.broadcast_to(rgb('707c78'), col.shape), rgb('858566'), (st > .35).astype(F)) * (.82 + .25 * np.clip(sr, 0, 1))[..., None], .50 * lich); chip = ss(2.4, 2.8, t.fbm(.03, None, 2, .35) + 1.3 * joint); col = mix(col, rgb('77808a'), .5 * chip); col *= (1 - .60 * np.maximum(under, side * .75))[..., None]
    save('tile_roof', t, col, h + .0006 * b + .0009 * tn + .0011 * lich - .0016 * chip, .47 + .08 * tn + .05 * b + .34 * lich + .12 * under - .07 * rub + .10 * fire, mean='2f3945', ao=1.15, radii=(.008, .03, .07))


def thatch(n):
    t = Tile(n, 2, 24); H, I, X = t.strands(9000 if n > 512 else 5000, .42, .0075, np.pi / 2, .055, .03, 2.2); tn = tone(t, I, 9000); big = t.fbm(.7, .5, 4); lay = (t.v / .5 + .035 * t.noise(.10, .5) + .02 * t.noise(.02, .5)) % 1; shade = ss(0, .22, lay)      # layers of 50 cm
    x = .5 + .19 * tn + .04 * big + 9 * (H - H.mean()); col = ramp(x, [(0, '3a2f22'), (.3, '5d4c36'), (.55, '7d694b'), (.8, '9c8661'), (1, 'b8a37c')]); col = mix(col, rgb('6f706a'), .16 * ss(-.2, 1.5, big + .5 * t.noise(.05, .3))); col *= (.62 + .38 * np.clip(H / .009, 0, 1))[..., None] * (.88 + .12 * shade)[..., None]
    save('thatch', t, col, H + .008 * (1 - lay) * ss(0, .12, lay), .93, mean='7a664a', ns=.8)


def shoji(n):
    t = Tile(n, 1, 25); H, I, X = t.strands(900, .10, .0016, 0, 1.6, .35); f = t.blur((I >= 0).astype(F), .0008); H2, I2, X2 = t.strands(130, .13, .0030, 0, 1.6, .5); g = t.blur((I2 >= 0).astype(F), .0010); cl = t.fbm(.10, .10, 4)
    col = ramp(.55 + .13 * cl + .10 * f - .14 * g, [(0, 'd9caa8'), (.4, 'e9ddc3'), (.65, 'f1e8d3'), (1, 'f8f2e3')]); save('shoji', t, col, .0001 * cl + .00025 * f + .0003 * g, .88, mean='eee3ca')


def tatami(n):
    t = Tile(n, 2, 26); P = 192; v = t.v / 2 * P; r = np.floor(v).astype(int) % P; f = v % 1; half_ = .06 * (np.floor(v * 2) % 2); rib = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); warp = 40; k = t.u / 2 * warp; c = np.floor(k).astype(int); pin = np.exp(-(((k + .5 * (r % 2)) % 1 - .5) / .085) ** 2)      # rush ribs pinched by the warp threads, every other row
    seg = np.floor(k + .5 * (r % 2)).astype(int) % warp; q = t.r.normal(0, 1, (P, warp)).astype(F); tn = q[np.broadcast_to(r, (n, n)), np.broadcast_to(seg, (n, n))]; row = t.r.normal(0, 1, P).astype(F)[r]; long = t.noise(.25, .010); big = t.fbm(.8, .8, 3); fib = t.noise(.05, .0022)
    x = .52 + .045 * tn + .07 * row + .06 * long + .05 * big + .03 * fib + .16 * (rib - .75) - .13 * pin + half_ + .05 * ss(.2, 1.6, t.fbm(.5, .3, 3)); col = ramp(x, [(0, '6f6236'), (.3, '95864e'), (.55, 'b4a468'), (.8, 'c9ba80'), (1, 'd9cd9a')]); col = mix(col, rgb('9aa066'), .13 * ss(0, 1.5, t.fbm(.9, .05, 2)))
    save('tatami', t, col.astype(F), (.0017 * rib * (1 - .50 * pin) + .0002 * fib).astype(F), .70 - .06 * rib, mean='b5a068', ns=.8)


# ------------------------------------------------------------------ stone
def granite(t):
    """fine crystals: tone, relief"""
    return .5 * t.noise(.007) + .35 * t.noise(.016) + .4 * np.maximum(t.noise(.010) - 1.4, 0) - .5 * np.maximum(t.noise(.009) - 1.5, 0)


def chisel(t, L=.055, W=.011, count=5200):
    """short parallel strokes of the pointed chisel, their direction changing from patch to patch"""
    H, I, X = t.strands(count, L, W, .9, .10, .02, .5); H2, I2, X2 = t.strands(count, L, W, -.75, .10, .02, .5); m = ss(-.25, .25, t.noise(.45)); a = t.blur(H, .0016) * m + t.blur(H2, .0016) * (1 - m); a -= a.mean(); return (a / (a.std() + 1e-9)).clip(-2, 2)


def stone_dressed(n):
    t = Tile(n, 2, 34); ch = chisel(t); g = granite(t); a, b = t.fbm(.5, None, 5, .55), t.fbm(.13, None, 4); rub = ss(-.3, 1.2, t.fbm(.5, None, 3)); pit = np.clip(t.noise(.012) - 1.9, 0, 1); sp, st, sr = spots(t, 18, .045, .20); drip = ss(.4, 2.2, t.fbm(.05, .6, 4)); ch = ch * (1 - .75 * rub)
    x = .54 + .06 * a + .045 * b + .04 * g + .045 * ch; col = ramp(x, [(0, '474d55'), (.3, '69707a'), (.55, '858c94'), (.8, 'a0a7ac'), (1, 'bcc2c4')]); col = mix(col, col * np.array([1.05, 1, .93], F), ss(-.5, 1.3, t.fbm(.6, None, 3))); col *= (1 - .14 * drip - .35 * pit)[..., None]; col = mix(col, rgb('a5aba0') * (.82 + .22 * np.clip(sr, 0, 1))[..., None], .45 * sp)
    save('stone_dressed', t, col, .0022 * a + .0012 * b + .0007 * ch + .0004 * g - .002 * pit + .0008 * sp, .84 - .10 * rub + .05 * sp, mean='828990', ns=1.)


def stone_block(n):
    t = Tile(n, 2, 31); wa, wb = t.fbm(.35, None, 4, .55) * .006, t.fbm(.35, None, 4, .55) * .006; cuts = [[.30, .98, 1.62], [.02, .68, 1.30], [.40, 1.12, 1.78], [.10, .84, 1.52]]; dh, dw, I, k = t.bricks(4, cuts, wa, wb); rr = .022; d = rr - np.hypot(np.maximum(rr - dh, 0), np.maximum(rr - dw, 0)); d = np.minimum(d, np.minimum(dh, dw)); tn = tone(t, I, k); hue = tone(t, I, k)
    face = ss(.003, .020, d); g = granite(t); a = t.fbm(.35, None, 5, .55); tool = t.warp(t.noise(.010, .05), t.noise(.3) * .03, 0); chip = ss(1.2, 2.6, t.fbm(.09, None, 3) + 1.5 * (1 - ss(.0, .035, d))) * face
    x = .54 + .13 * tn + .07 * a + .035 * g + .05 * (d < .014) * face; col = ramp(x, [(0, '454b53'), (.3, '666d75'), (.55, '7f868e'), (.8, '9aa1a7'), (1, 'b4babd')]); col = mix(col, col * np.array([1.06, 1, .92], F), hue * .5 + .5); drip = ss(.3, 2.4, t.fbm(.07, .7, 4)); col *= (1 - .13 * drip)[..., None]; col = mix(col, rgb('5e6a5c'), .28 * ss(.9, 1.7, t.fbm(.2, None, 4) + .6 * (1 - face)))
    ch = chisel(t); sp, st, sr = spots(t, 22, .035, .22); sp *= face; col *= (1 + .045 * ch * face)[..., None]; col = mix(col, rgb('9ba19a') * (.85 + .2 * np.clip(sr, 0, 1))[..., None], .42 * sp)      # pale lichen rosettes
    col *= (.38 + .62 * ss(.0005, .009, d))[..., None]; save('stone_block', t, col, .016 * face + .0006 * ch * face + .0008 * sp + .0022 * a * face + .0004 * g + .0005 * tool + .003 * tn * face - .004 * chip, .84 + .04 * a, mean='7b8189', ns=.9)


def stone_paving(n):
    t = Tile(n, 3, 32); r = t.r; cuts = []
    for q in range(6): c = np.cumsum(r.uniform(.55, 1., 4)); cuts.append(sorted(((c / c[-1] * 3 + r.uniform(0, 3)) % 3).tolist()))
    dv = .075 * np.sin(2 * np.pi * t.v / 1.5 + .6) + .05 * np.sin(2 * np.pi * t.v / 3) + t.fbm(.7, None, 4, .45) * .013; dh, dw, I, k = t.bricks(6, cuts, t.fbm(.45, None, 4, .45) * .016, dv)      # cut slabs in uneven rows
    rr = .055; bd = np.minimum(rr - np.hypot(np.maximum(rr - dh, 0), np.maximum(rr - dw, 0)), np.minimum(dh, dw)) + .0015 * t.fbm(.05, None, 3); tn, hue = tone(t, I, k), tone(t, I, k); tx, ty = tone(t, I, k), tone(t, I, k); A = np.stack([t.blur(ss(0, .3, dw), .05), t.blur(ss(0, .25, dh), .05)], -1) * .2
    edge = 1 - np.exp(-np.maximum(bd - .008, 0) / .020); stone = ss(.006, .012, bd); g = granite(t); a, b = t.fbm(.4, None, 5, .55), t.fbm(.11, None, 4)
    x = .52 + .12 * tn + .05 * a + .045 * b + .03 * g + .10 * (edge * (1 - ss(.012, .05, bd))); col = ramp(x, [(0, '3c434c'), (.3, '58606a'), (.55, '717983'), (.8, '8d959d'), (1, 'aab1b6')]); col = mix(col, col * np.array([1.07, 1, .92], F), hue * .5 + .5)
    fill = ramp(.5 + .22 * t.fbm(.05, None, 3), [(0, '272829'), (1, '4b4a48')]); snow = 0 * a; tool = chisel(t, .06, .013, 8000) * (1 - ss(-.5, .9, t.fbm(.4, None, 3))); pit = np.clip(t.noise(.016) - 2., 0, 1) * stone; chip = ss(1.9, 2.3, t.fbm(.05, None, 2, .4) + 1.7 * (1 - ss(.012, .035, bd))) * stone; vein = checks(t, 5, .4, 1.1, .0018) * stone; col *= (1 + .035 * tool - .22 * pit - .30 * vein)[..., None]; col = mix(col, rgb('8f979e'), .25 * chip); col = mix(fill, col, stone); col *= (1 - .30 * stone * (1 - ss(.012, .024, bd)))[..., None]
    wet = ss(.1, 1.3, t.fbm(.7, None, 3)); h = stone * (.018 * edge + .0025 * a + .0014 * b + .05 * (tx * A[..., 0] + ty * A[..., 1]) * .5) + .0004 * g + (1 - stone) * .002 * t.noise(.03) + stone * .00045 * tool - .0025 * pit - .004 * chip - .003 * vein; col = mix(col, col * .80, .5 * wet * stone)
    save('stone_paving', t, col, h, mix(np.stack([.84 + 0 * wet] * 3, -1), np.stack([.62 - .20 * wet + .05 * b] * 3, -1), stone)[..., 0], mean='6c737c', ns=.9)


def rock_a(n):
    t = Tile(n, 4, 33); h = 0; ed = 0; fac = 0
    for k, (c, amp, sl) in enumerate(((4, .050, .24), (9, .022, .22), (21, .007, .16))):                      # planes inside planes, slanted like split stone
        q = .055 / 2 ** k; sk = t.u if k != 1 else -t.u; bd, I, A = t.cells(c, (4, 8, 18)[k] , .95, False, t.fbm(1. / 2 ** k, None, 5, .5) * q, sk * 1. + t.fbm(1. / 2 ** k, None, 5, .5) * q); N = c * (4, 8, 18)[k]; a, b, o = tone(t, I, N), tone(t, I, N), tone(t, I, N); m = ss(-.3, .9, t.noise(.8)) if k else 1.
        h = h + (sl * (a * A[..., 0] + b * A[..., 1]) + amp * o * .35) * m; ed = ed + m * (1 - ss(0, .0065 / 1.45 ** k, bd)) * (.35 if k else .5) * ss(0, 1.1, t.noise(.5 / 1.5 ** k)); fac = fac + o * (.45, .32, .2)[k] * m
    soft = t.blur(h.astype(F), .020); g = t.noise(.012) * .5 + t.noise(.03) * .5; a, b = t.fbm(.7, None, 5, .55), t.fbm(.18, None, 5, .62); ed = np.clip(t.blur(ed.astype(F), .003), 0, 1); h = .35 * h + .65 * soft
    cv = np.clip((h - t.blur(h, .05)) / .012, -1, 1); x = .50 + .09 * fac + .04 * a + .055 * b + .03 * g + .035 * cv; col = ramp(x, [(0, '272b31'), (.3, '434951'), (.52, '5c636c'), (.75, '7b838b'), (1, 'a0a7ab')])
    col = mix(col, col * np.array([1.05, 1, .95], F), ss(-.4, 1.4, t.fbm(.6, None, 3))); lich = ss(1.5, 2.0, t.fbm(.16, None, 5, .6)); col = mix(col, rgb('868f8a'), .30 * lich); col *= (1 - .5 * ed)[..., None]
    save('rock_a', t, col, h - .006 * ed + .0008 * g + .003 * a + .0026 * b, .86 - .05 * fac + .05 * lich, mean='5b626b', ns=.95, radii=(.006, .025, .09))


# ------------------------------------------------------------------ metal, fabric
def metal_dark(n):
    t = Tile(n, 1, 41); bd, I, A = t.cells(22, 22, .8); r2 = (A ** 2).sum(-1); dent = t.blur(np.minimum(r2, .0011), .003); a, b = t.fbm(.25, None, 5), t.noise(.004); rust = ss(1.9, 2.6, t.fbm(.07, None, 5, .6)); w = ss(.0004, .0011, dent)
    col = ramp(.48 + .05 * a + .12 * w + .03 * b, [(0, '191a1d'), (.4, '292b2f'), (.7, '3b3e43'), (1, '54585e')]); col = mix(col, rgb('4a3023'), .5 * rust); save('metal_dark', t, col, 1.6 * dent + .00008 * b, .50 + .08 * a - .08 * w + .25 * rust, .85 - .6 * rust, mean='2d2f33')


def metal_gold(n):
    t = Tile(n, 1, 42); a, b = t.fbm(.3, None, 5), t.fbm(.03, None, 3); leaf = t.noise(.10, .004); worn = ss(2.1, 2.7, t.fbm(.06, None, 5, .6)); col = ramp(.52 + .025 * a + .04 * b + .02 * leaf, [(0, '8a6222'), (.4, 'b98a34'), (.65, 'cfa049'), (1, 'e6c070')]); col = mix(col, rgb('5b3d1f'), .6 * worn)
    save('metal_gold', t, col, .0006 * a + .00012 * b - .0003 * worn, .36 + .04 * a + .02 * leaf + .3 * worn, .95 - .5 * worn, mean='c4963f')


def weave(t, N=256):
    """2/1 twill of N threads per tile: relief 0..1, slubs"""
    x, y = t.u / t.S * N, t.v / t.S * N; i, j = np.floor(x).astype(int), np.floor(y).astype(int); over = ((i + j) % 4) < 2; bu, bv = np.sin(np.pi * (x % 1)), np.sin(np.pi * (y % 1)); q = np.where(over, bu, bv * .8); sl = np.where(over, t.r.normal(0, 1, N).astype(F)[i % N], t.r.normal(0, 1, N).astype(F)[j % N]); return q.astype(F), sl.astype(F)


def fabric(name, n, seed, stops, mean, extra=None):
    t = Tile(n, 1, seed); q, sl = weave(t); a = t.fbm(.35, None, 4); fold = t.noise(.5, .14); fz = t.noise(.004); slub = np.clip(t.noise(.08, .0022) - 1.4, 0, 1) + np.clip(t.noise(.0022, .08) - 1.4, 0, 1); fade = ss(.2, 1.7, fold + .4 * a); col = ramp(.52 + .040 * a + .045 * sl + .11 * (q - .6) + .02 * fz + .10 * slub + .06 * fade, stops); h = .00055 * q + .00012 * sl + .0022 * fold + .0003 * slub
    if extra: col, h = extra(t, col, h, q)
    save(name, t, col, h, .93 - .04 * q, mean=mean, ns=.8)


def cloth_canvas(n):
    t = Tile(n, 1, 55); N = 200; x, y = t.u * N, t.v * N; i, j = np.floor(x).astype(int), np.floor(y).astype(int); over = (i + j) % 2 == 0; r1, r2 = t.r.normal(0, 1, N).astype(F)[i % N], t.r.normal(0, 1, N).astype(F)[j % N]; q = np.where(over, np.sin(np.pi * (x % 1)) ** .7, np.sin(np.pi * (y % 1)) ** .7).astype(F); sl = np.where(over, r1, r2)      # plain weave of hand spun hemp
    slub = np.clip(t.noise(.10, .003) - 1.3, 0, 1) + np.clip(t.noise(.003, .10) - 1.3, 0, 1); a, fold = t.fbm(.4, None, 4), t.noise(.4, .10) * .6 + t.noise(.12, .3) * .5; stain = ss(.8, 1.9, t.fbm(.3, None, 4)); col = ramp(.55 + .04 * a + .045 * sl + .14 * (q - .7) + .10 * slub + .03 * fold, [(0, '7b6e58'), (.35, 'a89a7e'), (.6, 'c6b99c'), (1, 'e2d8c0')]); col = mix(col, rgb('8d7a5c'), .22 * stain)
    save('cloth_canvas', t, col, (.0006 * q + .0004 * slub + .0024 * fold).astype(F), .94, mean='bfb298', ns=.8)


def paper_washi(n):
    t = Tile(n, 1, 56); H, I, X = t.strands(2200, .07, .0011, 0, 1.6, .5); f = t.blur((I >= 0).astype(F), .0006); H2, I2, X2 = t.strands(170, .17, .0022, 0, 1.6, .7); g = t.blur((I2 >= 0).astype(F), .0008); cl, cr = t.fbm(.12, None, 4), t.fbm(.05, None, 3); lay = np.sin(2 * np.pi * t.v * 60) * np.ones_like(cl)      # long kozo fibres, clouds of pulp, faint laid lines of the bamboo mould
    col = ramp(.58 + .10 * cl + .07 * f - .12 * g + .014 * lay + .02 * cr, [(0, 'd8cbae'), (.4, 'e8dec8'), (.65, 'f2ebdb'), (1, 'faf6ea')]); save('paper_washi', t, col, .0004 * cl + .0002 * f + .0004 * g + .00005 * lay + .0004 * cr, .90, mean='efe7d6')


def ceramic_glaze(n):
    t = Tile(n, 1, 57); a, b = t.fbm(.35, None, 4), t.fbm(.08, .16, 4); bd, I, A = t.cells(38, 38, .9, du=t.noise(.03) * .003, dv=t.noise(.03) * .003); cr = (1 - ss(.0002, .0011, bd)) * ss(-.2, .8, t.noise(.2)); iron = np.clip(t.noise(.005) - 2.3, 0, 1); run = ss(.3, 1.8, t.fbm(.05, .45, 4)); pin = np.clip(t.noise(.007) - 2.7, 0, 1)      # fine crackle, iron specks, runs of thicker glaze. Light neutral: tint it with COLOR_0
    col = ramp(.56 + .05 * a + .05 * b - .13 * run, [(0, '8a968f'), (.35, 'b5beb4'), (.6, 'd2d6cb'), (1, 'ece9dc')]); col = mix(col, rgb('6d6355'), .30 * cr); col = mix(col, rgb('4d3626'), np.clip(.8 * iron, 0, 1)); save('ceramic_glaze', t, col, .0012 * a + .0006 * run - .00012 * cr - .0006 * pin, .17 + .04 * b + .25 * cr + .3 * pin, mean='cbd0c5', ns=.8)


def bamboo_culm(n):
    t = Tile(n, 1, 58); f = np.abs((t.v * 2) % 1 - .5) / 2 + 0 * t.u; d = f + .0; s = (t.v * 2) % 1 - .5; ring = np.exp(-((s * .5) / .0040) ** 2) + .7 * np.exp(-((s * .5 - .011) / .0035) ** 2); seg = np.floor(t.v * 2).astype(int); dust = np.exp(-np.clip(-(s * .5) - .004, 0, 9) / .022) * (s < 0); tn = t.r.uniform(-1, 1, 2).astype(F)[seg % 2]      # a double ring, white bloom under it
    fib, a, sun = t.noise(.0022, .30), t.fbm(.16, .5, 3), ss(-.2, 1.4, t.fbm(.3, .8, 3)); blot = ss(1.9, 2.8, t.fbm(.04, .07, 4)); x = .52 + .05 * a + .035 * fib + .05 * tn; col = ramp(x, [(0, '4c5a2c'), (.35, '6b7a3d'), (.6, '86914c'), (1, 'a9ad68')]); col = mix(col, rgb('b3a45c') * (.85 + .3 * x[..., None]), .55 * sun); col = mix(col, rgb('c5cbb0'), np.clip(.5 * dust, 0, 1)); col = mix(col, rgb('5a4c2c'), .4 * blot); col = mix(col, rgb('4d4526'), np.clip(.55 * np.exp(-((s * .5 - .0055) / .0022) ** 2), 0, 1) + 0 * a)
    save('bamboo_culm', t, col.astype(F), (.0042 * ring + .00012 * fib + .0005 * a).astype(F), .40 + .05 * a + .3 * np.clip(dust, 0, 1) + .2 * blot, mean='7d7f52')


def moss(n):
    t = Tile(n, 1, 59); h = np.zeros((n, n), F); tn = np.zeros((n, n), F)
    for c, w in ((7, 1.), (13, .8), (27, .5)):
        for q in range(2): bd, I, A = t.cells(c, c, .95, du=t.noise(.05) * .10 / c, dv=t.noise(.05) * .10 / c); r = .62 / c * tone(t, I, c * c, .6, 1.15); d = np.hypot(A[..., 0], A[..., 1]) / r; b = w / c * .55 * np.sqrt(np.clip(1 - d * d, 0, 1)); tn = np.where(b > h, tone(t, I, c * c), tn); h = np.maximum(h, b)      # round cushions grown into each other
    h = t.blur(h, .003); H, S, X = t.strands(15000, .009, .0020, 0, 1.6, .8, 2.2); st = tone(t, S, 15000); a = t.fbm(.35, None, 4); dry = ss(.7, 2., t.fbm(.18, None, 4)); hn = (h - h.mean()) / (h.std() + 1e-9); fz = t.noise(.0035); x = .45 + .10 * np.clip(hn, -2.2, 1.6) + .05 * tn + .10 * st + .04 * a + .03 * fz; col = ramp(x, [(0, '1a2213'), (.3, '32421f'), (.55, '53652d'), (.8, '78873e'), (1, 'a3a95c')]); col = mix(col, rgb('8a7a42'), .28 * dry)
    save('moss', t, col, .8 * h.astype(F) + 1.0 * H + .0004 * fz, .96, mean='4b5433', ns=.6, radii=(.004, .015, .05))


def fabric_red(n): fabric('fabric_red', n, 51, [(0, '5e120e'), (.4, '8e1e18'), (.65, 'aa271f'), (1, 'c8412f')], '9f251d')
def fabric_indigo(n): fabric('fabric_indigo', n, 52, [(0, '121b2e'), (.4, '212e48'), (.65, '2d3c5b'), (1, '4a5c7e')], '27354f')


def fabric_kotatsu(n):
    def flowers(t, col, h, q):
        S = t.S; W = lambda c, x: (x - c + S / 2) % S - S / 2; lit = (.86 + .22 * q)[..., None]; e = t.px * 1.2; jx, jy = t.noise(.05) * .0016, t.noise(.05) * .0016; r = t.r
        def put(m, c): nonlocal col; col = mix(col, rgb(c) * lit, np.clip(m, 0, 1))
        def pol(cx, cy, rot): x, y = W(cx, t.u + jx), W(cy, t.v + jy); return np.hypot(x, y), np.arctan2(y, x) + rot
        def aa(d): return np.clip(d / e + .5, 0, 1)                                       # d > 0 inside
        def leaf(cx, cy, a, l, c):
            x, y = W(cx, t.u + jx), W(cy, t.v + jy); p, s = (x * np.cos(a) + y * np.sin(a)) / l, (-x * np.sin(a) + y * np.cos(a)) / l; w = .34 * np.clip(1 - p * p, 0, 1) * (1 - .3 * p); d = (w - np.abs(s)) * l; put(aa(d) * (np.abs(p) < 1), 'b98d4a'); put(aa(d - .0032) * (np.abs(p) < 1), c); put(aa(.0011 - np.abs(s) * l) * (np.abs(p) < .8), 'b98d4a')
        def mum(cx, cy, R, c1, c2, rot, n1=16):
            for lay, (k, c) in enumerate(((1., c1), (.70, c2), (.44, c1))):
                p, a = pol(cx, cy, rot + lay * np.pi / n1); m = n1 if lay < 2 else n1 // 2; f = (a / (2 * np.pi) * m) % 1 - .5; rad = R * k; tip = np.sqrt(np.clip(1 - (2 * f) ** 2 * .9, 0, 1)); d = np.minimum(rad * (.80 + .20 * tip) - p, (.5 - np.abs(f)) * 2 * np.pi * np.maximum(p, .001) / m - .0009); put(aa(rad * (.80 + .20 * tip) - p + .0028), 'a97a38'); put(aa(d), c)
            p, a = pol(cx, cy, 0); put(aa(R * .17 - p), 'c9973f'); put(aa(R * .09 - p), '7a3a20')
        def plum(cx, cy, R, c, rot):
            p, a = pol(cx, cy, rot); f = (a / (2 * np.pi) * 5) % 1 - .5; rad = R * (.70 + .30 * np.sqrt(np.clip(1 - (2 * f) ** 2, 0, 1))); put(aa(rad - p + .0022), 'b98d4a'); put(aa(rad - p), c); put(aa(.0009 - np.abs(p - R * .45) + 0) * (np.abs(f) < .33), 'c9973f'); put(aa(R * .20 - p), 'c9973f')
        for x, y, a in ((.05, .12, .6), (.56, .62, .6), (.30, .52, 2.4), (.80, .02, 2.4)):                 # curling stems under the flowers
            for s in range(2): p, g = pol(x + .10 * s, y + .06 * s, a + s * np.pi); put(aa(.0016 - np.abs(p - .11)) * (np.sin(g) > -.2), 'a97a38')
        for cx, cy, R, c1, c2 in ((.25, .27, .135, 'e4cfae', 'd9a28e'), (.75, .77, .135, 'd9a28e', 'e4cfae'), (.77, .25, .088, 'd8a850', 'e6cf9a'), (.24, .77, .088, 'd8a850', 'e6cf9a')):
            for k in range(3): a = r.uniform(0, 6.28) if k == 0 else a + 2.1; leaf(cx + np.cos(a) * R * 1.25, cy + np.sin(a) * R * 1.25, a, R * .48, ('47573a', '5b6a45', '3b4c46')[k])
            mum(cx, cy, R, c1, c2, r.uniform(0, 1))
        for cx, cy, R, c in ((.50, .50, .046, 'e4cfae'), (.505, .025, .050, 'cf7f78'), (.0, .52, .048, 'cf7f78'), (.02, .0, .040, 'e4cfae'), (.52, .20, .026, 'd8a850'), (.93, .56, .026, 'e4cfae'), (.40, .93, .026, 'e4cfae'), (.06, .36, .024, 'd8a850')): plum(cx, cy, R, c, r.uniform(0, 1))
        quilt = np.exp(-(np.minimum(W(0, t.u) ** 2, W(0, t.v) ** 2)) / .02 ** 2); return col, h - .004 * quilt
    fabric('fabric_kotatsu', n, 53, [(0, '4b0f14'), (.4, '741a1f'), (.65, '8b2226'), (1, 'a83a36')], None, flowers)


def straw(n):
    t = Tile(n, 1, 54); H, I, X = t.strands(3600, .42, .0075, 0, .030, .02, 1.6); tn = tone(t, I, 3600); big = t.fbm(.4, .2, 3); fib = t.noise(.08, .0014); node = 0
    x = .54 + .17 * tn + .03 * big + .035 * fib - .10 * X * X; col = ramp(x, [(0, '745a31'), (.3, '9a7d49'), (.55, 'b99a60'), (.8, 'd2b67c'), (1, 'e4cf9c')]); col *= (.50 + .50 * np.clip(H / .0075, 0, 1))[..., None]; save('straw', t, col, H, .78 - .05 * tn, mean='b4965c', ns=.7)


# ------------------------------------------------------------------ snow, bark, ground
def sparkle(t, d=.0016):
    """isolated crystals"""
    a = (t.r.random((t.n, t.n)) < d).astype(F); return np.clip(t.blur(a, t.px * .55) * 3.2, 0, 1)


def snow_cap(n):
    t = Tile(n, 4, 61); a, b, c = t.fbm(1.3, None, 3), t.fbm(.35, None, 3), t.noise(.016); sp = sparkle(t); lump = np.maximum(t.noise(.05) - 1.5, 0)
    col = ramp(.55 + .13 * a + .07 * b + .03 * c, [(0, 'd3deeb'), (.4, 'e1e9f2'), (.7, 'ebf1f7'), (1, 'f5f8fb')]); save('snow_cap', t, col, .012 * a + .0045 * b + .0004 * c + .0022 * lump, .80 + .03 * b - .50 * sp, mean='e5ecf4', ns=.9)


def ground_snow(n):
    t = Tile(n, 6, 62); a, b, c = t.fbm(1.8, None, 3), t.fbm(.5, None, 3), t.noise(.022); w = t.fbm(1.6, .9, 3, .4); ph = (t.v * 3 + t.u) * 24 / 6 / 1 * .5 + 1.05 * w; f = ph % 1; rip = np.where(f < .7, ss(0, .7, f), 1 - ss(.7, 1, f)); amp = ss(-.5, 1.3, t.noise(1.3)); rip = t.blur(rip.astype(F), .02); ph2 = (t.v * 5 + t.u * 1) * 6 / 6 * 2 + .8 * t.fbm(.7, .5, 3, .4); f2 = ph2 % 1; r2 = t.blur(np.where(f2 < .72, ss(0, .72, f2), 1 - ss(.72, 1, f2)).astype(F), .012) * ss(-.2, 1.2, t.noise(.9)); crust = t.fbm(.12, None, 3) * ss(.2, 1.4, t.noise(.8)); sp = sparkle(t, .0022)      # soft lee side, short wind side
    col = ramp(.54 + .12 * a + .06 * b + .09 * (rip - .5) * amp + .02 * c, [(0, 'd0dcea'), (.4, 'dfe8f1'), (.7, 'eaf0f7'), (1, 'f5f8fb')]); save('ground_snow', t, col, .020 * a + .007 * b + .016 * rip * amp + .006 * r2 + .0022 * crust + .0005 * c, .82 + .03 * b - .55 * sp, mean='e4ebf3', ns=.9, radii=(.03, .1, .25))


def stones(t, count, lo, hi):
    """flattened pebbles pressed into the ground: height, id"""
    n, p = t.n, t.px; H = np.zeros((n, n), F); I = np.full((n, n), -1, np.int32); r = t.r
    for k in range(count):
        a, q, g = lo * (hi / lo) ** (r.random() ** 2.2), r.uniform(.6, .95), r.uniform(0, 3.14); e = a * 1.25; cx, cy = r.uniform(0, t.S, 2); i, j = np.arange(int((cx - e) / p), int((cx + e) / p) + 1), np.arange(int((cy - e) / p), int((cy + e) / p) + 1); x, y = ((i + .5) * p - cx)[None], ((j + .5) * p - cy)[:, None]; u, v = (x * np.cos(g) + y * np.sin(g)) / a, (-x * np.sin(g) + y * np.cos(g)) / (a * q); th = np.arctan2(v, u); d = (np.abs(u) ** 2.5 + np.abs(v) ** 2.5) ** .4 * (1 + .07 * np.sin(3 * th + k) + .05 * np.sin(5 * th + 2 * k)); h = a * .55 * np.clip(1 - d ** 3, 0, 1) ** .5; s = np.ix_(j % n, i % n)
        if (I[s][d < 1] >= 0).mean() > .06 if (d < 1).any() else True: continue
        o = H[s]; m = d < 1; o[m] = h[m]; H[s] = o; o = I[s]; o[m] = k; I[s] = o
    return H, I


def earth(t, stops): a, b, c = t.fbm(.7, None, 5, .6), t.fbm(.09, None, 4, .6), t.noise(.010); return ramp(.5 + .06 * a + .11 * b + .05 * c, stops), .006 * a + .0045 * b + .0007 * c


def ground_path(n):
    t = Tile(n, 4, 63); col, h = earth(t, [(0, '2b2826'), (.4, '3e3a37'), (.65, '514c48'), (1, '6d6761')]); H, I = stones(t, 1900, .009, .050); tn = tone(t, I, 1900); g = t.noise(.008); st = (I >= 0).astype(F); col = mix(col, ramp(.5 + .3 * tn + .05 * g, [(0, '4a4f55'), (.5, '6c7278'), (1, '949899')]), st); h = h + .8 * H      # frozen gravel; the snow on it is laid by the shader, by height
    bd, J, A = t.cells(11, 8, .9, False, t.fbm(.3) * .03, t.fbm(.3) * .03); foot = t.blur((np.hypot(A[..., 0] / .06, A[..., 1] / .14) < 1).astype(F) * (tone(t, J, 90) > .1), .016); ice = ss(.9, 1.6, t.fbm(.4, None, 4)); col = mix(col * (1 - .10 * foot)[..., None], rgb('77828e'), .35 * ice * (1 - .7 * st))      # packed by feet, thin ice in the hollows
    save('ground_path', t, col, h - .010 * foot, .92 - .50 * ice * (1 - st) - .10 * st, ns=.9, radii=(.008, .03, .1))


def ground_dirt(n):
    t = Tile(n, 4, 64); col, h = earth(t, [(0, '231d19'), (.4, '382e27'), (.65, '4a3e34'), (1, '625446')]); H, I, X = t.strands(8500, .085, .0046, 0, 2.2, .12, 2.5); dens = ss(-1.0, .5, t.fbm(.6, None, 4)); on = (I >= 0) & (tone(t, I, 8500, 0, 1) < .15 + .85 * dens); nd = ramp(.5 + .5 * tone(t, I, 8500), [(0, '4a3322'), (.45, '6f4e30'), (.75, '8a6a42'), (1, '6b6d48')]); col = mix(col * (.72 + .28 * (1 - dens))[..., None], nd * (.70 + .30 * (1 - X ** 2))[..., None], on.astype(F)); h = h + H * on * 1.1
    S, J = stones(t, 160, .012, .045); st = (J >= 0) & (S > H); col = mix(col, ramp(.5 + .4 * tone(t, J, 160), [(0, '43474c'), (1, '84888a')]), st.astype(F)); h = np.where(st, h + .6 * S, h); fr = ss(.6, 1.9, t.fbm(.22, None, 5, .68)) * (.45 + .55 * t.noise(.012).clip(-.5, 1)); fr = np.clip(fr, 0, 1); col = mix(col, rgb('c3cedb'), .50 * fr)      # frost
    save('ground_dirt', t, col, h.astype(F), .92 - .10 * fr, ns=.85, radii=(.005, .02, .08))


def bark_a(n):
    t = Tile(n, 2, 65); lean = t.noise(.5, .9) * .012; n1, n2, n3 = (t.warp(t.noise(*q), lean, 0) for q in ((.042, .62), (.020, .34), (.0075, .16))); fib = t.noise(.0035, .16); a = t.fbm(.25, .7, 3)      # long lens shaped strips of cedar bark between fissures
    e, e2 = ss(.02, .34, np.abs(n1)), ss(.0, .30, np.abs(n2)); tn, tn2, curl = np.tanh(n1 * 1.3), np.tanh(n2), n3 * .5; peel = ss(.9, 1.5, t.warp(t.noise(.03, .22), lean, 0)); mos = ss(1.0, 2.1, t.fbm(.2, .5, 4) + .5 * (1 - e)); x = .46 + .07 * tn + .08 * tn2 + .04 * a + .06 * fib + .05 * n3 + .13 * (e - .6) + .09 * peel; col = ramp(x, [(0, '221a16'), (.3, '3b2f28'), (.55, '544439'), (.8, '6f5c4e'), (1, '8d7a6a')]); col = mix(col, rgb('6b6d6c'), .26 * ss(.2, 1.9, a + .5 * fib)); col = mix(col, rgb('56604a'), .42 * mos); col *= (.40 + .60 * e)[..., None] * (.72 + .28 * e2)[..., None]
    save('bark_a', t, col, .013 * e + .0035 * e2 + .003 * curl * e + .0025 * tn2 + .0006 * fib + .0018 * peel + .001 * mos, .92, mean='4b3e36', ns=.8)


DETAIL = ('wood', 'stone', 'weave', 'plaster', 'rush', 'snow', 'skin', 'metal')      # one layer covers .30 m of wood, stone, plaster, rush, snow ; .12 m of cloth ; .06 m of skin


def detail(n):
    m = 512; out = []
    def lay(h, tn, amp):
        """h in units of the layer, normalised to a mean slope"""
        h = h.astype(F); gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, -1, 0) - np.roll(h, 1, 0)); k = amp / (np.sqrt((gx * gx + gy * gy).mean()) + 1e-9); gx, gy = gx * k, gy * k; l = 1 / np.sqrt(1 + gx * gx + gy * gy); tn = tn - tn.mean(); out.append(np.stack([-gx * l * .5 + .5, -gy * l * .5 + .5, np.clip(.5 + .16 * tn / (tn.std() + 1e-9), 0, 1)], -1))
    t = Tile(m, 1, 70); a, b, c = t.noise(.9, .010), t.noise(.35, .022), checks(t, 26, .2, .9, .006); lay(.5 * a + .6 * b - 2.2 * c, .6 * a + .6 * b - 2.5 * c, .16)
    a, b, c = t.noise(.012), t.noise(.035), np.clip(t.noise(.03) - 1.6, 0, 9); lay(.35 * a + .9 * b - 2.4 * c, .6 * a + .5 * b - 1.2 * c + .8 * np.clip(t.noise(.016) - 1.5, 0, 9), .20)
    N = 64; x, y = t.u * N, t.v * N; i, j = np.floor(x).astype(int), np.floor(y).astype(int); ov = ((i + j) % 4) < 2; q = np.where(ov, np.sin(np.pi * (x % 1)), .85 * np.sin(np.pi * (y % 1))); sl = np.where(ov, t.r.normal(0, 1, N)[i % N], t.r.normal(0, 1, N)[j % N]); lay(q + .12 * sl + .15 * t.noise(.01), 1.2 * q + .25 * sl, .22)
    a, b, c = t.noise(.014), t.noise(.05), np.clip(t.noise(.022) - 2.0, 0, 9); lay(.5 * a + .7 * b - 1.8 * c, .4 * a + .6 * b - 2. * c, .13)
    H, I, X = t.strands(900, .8, .022, 0, .05, .04, 1.6); lay(t.blur(H, .002) * 60, tone(t, I, 900) + .5 * t.noise(.2, .004), .20)
    a, b = t.fbm(.045, None, 3, .7), np.clip(t.noise(.02) - 1.2, 0, 9); lay(a + .9 * b, a * .5 + b, .15)
    bd, I, A = t.cells(34, 34, .95); lay(np.minimum(bd * 30, .5) + .25 * t.noise(.03), np.minimum(bd * 30, .5), .12)
    a, b = t.noise(.6, .006), checks(t, 30, .15, .8, .004); lay(.5 * a - 1.5 * b, a - b, .10)
    with tempfile.TemporaryDirectory() as d: f = os.path.join(d, 'd.png'); png(f, np.concatenate([o[::1] for o in out[::-1]], 0)); subprocess.check_call([CWEBP, '-quiet', '-m', '4', '-q', '92', '-sharp_yuv', f, '-o', os.path.join(TEX, 'detail.webp')])


ALL = {f.__name__: (f, n) for f, n in ((wood_dark, 2048), (wood_red, 2048), (wood_light, 2048), (wood_floor, 2048), (plaster_white, 1024), (plaster_ochre, 1024), (tile_roof, 2048), (thatch, 1024), (shoji, 1024), (tatami, 2048), (stone_block, 2048), (stone_paving, 2048), (rock_a, 2048), (metal_dark, 1024), (metal_gold, 1024),
                                       (fabric_red, 1024), (fabric_indigo, 1024), (fabric_kotatsu, 1024), (straw, 1024), (snow_cap, 1024), (bark_a, 2048), (ground_snow, 1024), (ground_path, 1024), (ground_dirt, 1024), (stone_dressed, 1024), (cloth_canvas, 1024), (paper_washi, 1024), (ceramic_glaze, 1024), (bamboo_culm, 1024), (moss, 1024), (detail, 512))}
# these sets now come from scans: blender/scans.py writes them (and calls the functions above for the layouts it keeps). They are refused here, unless TEX_OUT sends them to another folder.
SCANNED = {'wood_dark', 'wood_red', 'wood_light', 'wood_floor', 'plaster_white', 'plaster_ochre', 'stone_dressed', 'stone_block', 'stone_paving', 'rock_a', 'tile_roof', 'thatch', 'straw', 'bark_a', 'tatami', 'shoji', 'cloth_canvas', 'snow_cap', 'ground_snow', 'ground_path', 'ground_dirt'}
if __name__ == '__main__':
    for k in ONLY or ALL:
        if k in SCANNED and not os.environ.get('TEX_OUT'): print(f'[surfaces] {k}: scanned set, left alone (blender/scans.py)'); continue
        f, n = ALL[k]; t0 = time.time(); f(512 if FAST else n); print(f'[surfaces] {k} {time.time() - t0:.1f}s', flush=True)
