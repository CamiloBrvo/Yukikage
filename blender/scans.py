"""Scanned materials (Poly Haven, CC0) -> public/textures/<name>_{col,nrm,orm}.webp, same names and channels as blender/surfaces.py
Run: "/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13" blender/scans.py [only=wood_dark,rock_a]     (bpy is not used; `Blender -b --factory-startup -P blender/scans.py -- only=...` works too)
     SCAN_CACHE=<dir> keeps the downloads between runs, else they go to a temporary folder that is removed at the end ; TEX_OUT=<dir> writes elsewhere than public/textures
Downloads: 2K images only, from api.polyhaven.com and dl.polyhaven.org, md5 checked. The list with the authors is in docs/CREDITS.md.
col sRGB albedo, baked light and hue cast taken out | nrm OpenGL (+Y = up in the image = +V in Blender) | orm R occlusion, G roughness, B relief 0 (joints, hollows) .. 1 (crests): snow, water, frost and moss read it
Every tile is periodic. A scan is laid at its real size (metres in SCANS), then crossed with shifted copies of itself along its own relief, so that no landmark comes back at the pace of the tile.
Orientation as in surfaces.py: wood grain along U, straw along U, bark and thatch along V (V+ up), tatami ribs along U, joints of stone_block and wood_floor on the lattice that the models know."""
import os, sys, json, time, shutil, hashlib, tempfile, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import surfaces as SF
from surfaces import Tile, ss, rgb, half, tone
import OpenImageIO as oiio
F = np.float32
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ONLY = next((a[5:].split(',') for a in ARGS if a.startswith('only=')), None)
UA = 'asset-fetcher/1.0'; CACHE = os.environ.get('SCAN_CACHE'); TMP = None if CACHE else tempfile.mkdtemp(); CACHE = CACHE or TMP; os.makedirs(CACHE, exist_ok=True)
WD, WL, WF = '6a635c', '8b765c', '50473f'      # average colours: weathered boards, furniture, floors
# asset: metres covered by the scan (U, V), from its page
SCANS = {'rough_wood': (.5, .5), 'wood_trunk_wall': (1.3, 1.3), 'old_planks_02': (2, 2), 'japanese_cedar_bark': (1, 2), 'rock_face_03': (2.7, 2.7), 'rock_boulder_dry': (1.8, 1.8), 'rock_08': (1.5, 1.5), 'lichen_rock': (2, 2),
         'grey_stone_path': (1.8, 1.8), 'reed_roof_04': (2.5, 2.5), 'thatch_roof_angled': (.5, .5), 'clay_plaster': (2, 2), 'plastered_wall_04': (3.2, 3.2), 'worn_mossy_plasterwall': (1.8, 1.8), 'tatami_mat_borderless': (1.8, 1.8), 'snow_02': (2, 2), 'rocky_trail': (2, 2), 'mud_forest': (2.3, 2.3),
         'rough_linen': (.3, .3), 'dark_rock_02': (2, 2), 'japanese_cedar_planks': (1.13, 1.13), 'wood_peeling_paint_weathered': (.76, .76)}


# ------------------------------------------------------------------ download
def curl(url, out=None):
    if not url.startswith(('https://api.polyhaven.com/', 'https://dl.polyhaven.org/')): raise RuntimeError('address refused: ' + url)
    r = subprocess.run(['curl', '-sS', '--fail', '--proto', '=https', '--retry', '5', '--retry-all-errors', '-m', '90', '-A', UA, url, *(['-o', out] if out else [])], capture_output=True)
    if r.returncode: raise RuntimeError(url + ' ' + r.stderr.decode()[:200])
    return r.stdout


def fetch(asset):
    """the five images of an asset at 2K: colour, OpenGL normal, roughness, height (16 bits), occlusion"""
    d = os.path.join(CACHE, asset); os.makedirs(d, exist_ok=True); want = {'col': (('Diffuse', 'diff', 'col1'), 'jpg'), 'nrm': (('nor_gl',), 'jpg'), 'rgh': (('Rough', 'rough'), 'jpg'), 'hgt': (('Displacement', 'disp'), 'png'), 'ao': (('AO', 'ao'), 'jpg')}
    if all(os.path.exists(os.path.join(d, k + '.' + e)) for k, (_, e) in want.items()): return d
    J = json.loads(curl('https://api.polyhaven.com/files/' + asset))
    for k, (names, e) in want.items():
        f = os.path.join(d, k + '.' + e); q = next((J[n] for n in names if n in J), None)
        if os.path.exists(f): continue
        if not q: raise RuntimeError(f'{asset}: no {k}')
        q = q['2k'][e]; curl(q['url'], f + '.part')
        if hashlib.md5(open(f + '.part', 'rb').read()).hexdigest() != q['md5']: raise RuntimeError(f'{asset} {k}: wrong md5')
        os.replace(f + '.part', f)
    return d


# ------------------------------------------------------------------ layers: colour, slopes dh/du dh/dv, roughness, relief 0..1, occlusion. Row 0 = bottom (V = 0)
class M:
    K = ('c', 's', 'r', 'h', 'o')
    def __init__(s, c, sl, r, h, o): s.c, s.s, s.r, s.h, s.o = c, sl, r, h, o
    def each(s, f): return M(*(f(getattr(s, k)) for k in s.K))
    def roll(s, u, v): n = s.h.shape; return s.each(lambda a: np.roll(a, (int(v * n[0]), int(u * n[1])), (0, 1)))
    def mirror(s): m = s.each(lambda a: a[:, ::-1].copy()); m.s[..., 0] *= -1; return m
    def turn(s):
        """quarter turn: what ran along V runs along U"""
        m = s.each(lambda a: np.rot90(a, 1).copy()); gx, gy = m.s[..., 0].copy(), m.s[..., 1].copy(); m.s = np.stack([gy, -gx], -1); return m


def read(f):
    b = oiio.ImageBuf(f); a = b.get_pixels(oiio.FLOAT)
    if a is None or a.ndim != 3: raise RuntimeError('unreadable image ' + f)
    return a[::-1, :, :3].astype(F)


def resize(a, w, h):
    """periodic resize"""
    H, W = a.shape[:2]
    if (H, W) == (h, w): return a
    p = 16; q = np.pad(a, ((p * H // h + 1,) * 2, (p * W // w + 1,) * 2, (0, 0)), 'wrap'); pv, pu = p * H // h + 1, p * W // w + 1; x, y = (np.arange(w) + .5) * W / w + pu, (np.arange(h) + .5) * H / h + pv
    def axis(q, x, r, ax):      # tent (enlarging) or area weighted tent (reducing), one axis at a time
        r = max(r, 1.); k = int(np.ceil(r)); i0 = np.floor(x - .5).astype(int); out = 0; tw = 0
        for o in range(-k, k + 2):
            i = i0 + o; t = np.clip(1 - np.abs(i + .5 - x) / r, 0, 1).astype(F); t = t[:, None, None] if ax == 0 else t[None, :, None]; out = out + np.take(q, np.clip(i, 0, q.shape[ax] - 1), ax) * t; tw = tw + t
        return out / tw
    return axis(axis(q, y, H / h, 0), x, W / w, 1)


CACHED = {}
def scan(asset, n, S, turn=False, reps=None, crop=None):
    """the scan on a canvas of n pixels and S metres, repeated a whole number of times (the scale moves a little to fit). turn: its grain runs along V, we want it along U"""
    key = (asset, n, S, turn, reps, crop)
    if key in CACHED: return CACHED[key]
    d = fetch(asset); get = lambda k, e: read(os.path.join(d, f'{k}.{e}')); c, nr, r, h, o = get('col', 'jpg'), get('nrm', 'jpg'), get('rgh', 'jpg')[..., :1], get('hgt', 'png')[..., :1], get('ao', 'jpg')[..., :1]; mu, mv = SCANS[asset]
    nr = nr * 2 - 1; sl = -nr[..., :2] / np.maximum(nr[..., 2:], .2); A = np.concatenate([c, sl, r, h, o], -1)
    if crop: A, mu, mv = crop(A, mu, mv)
    if turn: B = np.rot90(A, 1).copy(); B[..., 3], B[..., 4] = np.rot90(A, 1)[..., 4], -np.rot90(A, 1)[..., 3]; A = B; mu, mv = mv, mu
    ku, kv = reps or (max(1, round(S / mu)), max(1, round(S / mv))); A = resize(A, n // ku, n // kv); A = np.tile(A, (kv, ku, 1))
    if A.shape[0] != n or A.shape[1] != n: A = resize(np.concatenate([A], 0), n, n)
    lo, hi = np.percentile(A[::4, ::4, 6], (1, 99)); m = M(A[..., :3], A[..., 3:5], A[..., 5], np.clip((A[..., 6] - lo) / (hi - lo + 1e-9), 0, 1), A[..., 7]); print(f'   {asset}: {mu:g} x {mv:g} m laid {ku} x {kv} times on {S:g} m (scale {S / ku / mu:.2f}, {S / kv / mv:.2f})', flush=True); CACHED[key] = m; return m


def seamless(f=.12):
    """crop that drops the ridge at the top of a scan and joins the new edges: cross fade over f of the height"""
    def go(A, mu, mv, top=.13):
        H = A.shape[0]; k = int(H * f); L = int(H * (1 - top)) - k; w = ss(0, 1, np.linspace(0, 1, k, dtype=F))[:, None, None]; B = A[:L].copy(); B[:k] = A[:k] * w + A[L:L + k] * (1 - w); return B, mu, mv * L / H
    return go


def lum(c): return c @ np.array([.3, .59, .11], F)
def e3(m): return m[..., None]
def lay(a, b, m, k=0., w=.18):
    """b over a where the mask m (0..1) says so; k: how much the higher of the two reliefs wins, which gives a natural, ragged border"""
    if k: m = ss(.5 - w, .5 + w, m + k * (b.h - a.h) * (4 * m * (1 - m)))
    return M(*(x + (y - x) * (e3(m) if x.ndim == 3 else m) for x, y in ((getattr(a, q), getattr(b, q)) for q in M.K)))


def shuffle(t, m, su, sv=None, turns=((.37, .43), (.71, .19)), mirror=True, k=.8):
    """crosses a scan with shifted (and mirrored) copies of itself through masks of size su x sv metres"""
    for i, (a, b) in enumerate(turns): q = m.mirror() if mirror and i % 2 == 0 else m; m = lay(m, q.roll(a, b), ss(-.35, .35, t.noise(su, sv)), k)
    return m


def even(t, c, s=.35, p=.75, aniso=1):
    """takes out the light and the stains larger than s metres (p = 1: all of it), luminance only so that the hue of moss and rust stays"""
    L = np.maximum(lum(c), .004); b = t.blur(L, s * .4 * aniso, s * .4); return c * e3((L.mean() / np.maximum(b, .01)) ** p)


def grade(c, mean, sat=.4, gain=1., lo=.02, hi=.97):
    """moves the average colour on `mean`, keeps `sat` of the differences of hue and `gain` of the contrast"""
    L = np.maximum(lum(c), .004); T = rgb(mean); tl = float(lum(T)); ch = c / e3(L); av = (ch * e3(L)).mean((0, 1)) / L.mean(); x = (L / L.mean()) ** gain; out = 0
    q = (T / tl) * (1 + sat * (ch / np.maximum(av, .05) - 1)); q = np.clip(q, .2, 2.4); out = tl * e3(x) * q
    for _ in range(3): out = np.clip(out * (T / out.mean((0, 1))), lo, hi)
    return out.astype(F)


def heal(t, m, thr=1.1, w=.012, shifts=8):
    """hides the joints of a planked scan (they run along U): our boards are modelled one by one, the wood on them must be whole"""
    for step in range(2):
        L = lum(m.c) * (.4 + .6 * m.o) * (.5 + .5 * m.h); p = np.percentile(L, 40, 1); n = len(p); k = int(.05 / t.px); med = np.median(np.stack([np.roll(p, i) for i in range(-k, k + 1, 4)]), 0); d = (med - p) / med.mean(); g = d > max(.06, thr * d.std())
        r = max(1, int(w / t.px)); g = np.any(np.stack([np.roll(g, i) for i in range(-r, r + 1)]), 0).astype(F); 
        for _ in range(3): g = np.mean(np.stack([np.roll(g, i) for i in range(-r // 2, r // 2 + 1)]), 0)
        g = np.clip(g * 1.6, 0, 1); c = [(float((g * np.roll(g, int(n * a))).sum()), a) for a in np.linspace(.04, .96, 93)]; a = min(c)[1]; m = lay(m, m.roll(.37 + .2 * step, a), np.broadcast_to(g[:, None], m.h.shape).astype(F))
    row = lum(m.c).mean(1); q = np.fft.irfft(np.fft.rfft(row) * np.exp(-2 * np.pi ** 2 * (np.fft.rfftfreq(len(row), t.px) * .02) ** 2), len(row)); m.c = m.c * (row.mean() / q)[:, None, None].astype(F) ** .55; return m


def calm(t, m, score, share=.03, grow=.012, shifts=((.37, .17), (.19, .59), (.53, .83))):
    """takes the few marks that the eye would recognise (notches, twigs) out of a scan, by laying a quiet part of the same scan over them"""
    q = t.blur(score, grow); g = t.blur((q > np.quantile(q[::4, ::4], 1 - share)).astype(F), grow * 1.3); g = np.clip(g * 2.6, 0, 1)
    for a, b in shifts: k = np.roll(g, (int(b * t.n), int(a * t.n)), (0, 1)); m = lay(m, m.roll(a, b), g); g = np.minimum(g, k)      # what is still marked comes from the next place
    return m


def scatter(m, I, k, r, flip=True):
    """every stone or board (id I, k of them) takes its own piece of the scan"""
    n = m.h.shape[0]; ou, ov = r.integers(0, n, k), r.integers(0, n, k); f = np.where(r.random(k) < .5, -1, 1) if flip else np.ones(k, int); y, x = np.mgrid[0:n, 0:n]; i, j = (x * f[I] + ou[I]) % n, (y + ov[I]) % n; q = m.each(lambda a: a[j, i]); q.s = q.s.copy(); q.s[..., 0] *= f[I]; return q


def painted(name, n):
    """the hand made set of surfaces.py, before it is written: its layout of joints, tiles and crests is kept where the models or Japan need it"""
    box = {}; old = SF.save
    def grab(nm, t, col, h, rough, metal=0., ao=1., ns=1., mean=None, radii=(.006, .025, .08)):
        if mean: col = col * (rgb(mean) / np.clip(col.reshape(-1, 3).mean(0), .01, 1))
        g = [(np.roll(h, -1, a) - np.roll(h, 1, a)) / (2 * t.px) * ns for a in (1, 0)]; q = 1 / np.sqrt(1 + (g[0] ** 2 + g[1] ** 2) / 2.6); occ = sum(np.clip((t.blur(h, r) - h) / r, 0, 1) for r in radii if r > t.px * .7); lo, hi = np.percentile(h[::4, ::4], (2, 98))
        box['m'] = M(col.astype(F), np.stack([g[0] * q, g[1] * q], -1).astype(F), np.broadcast_to(np.asarray(rough, F), h.shape).copy(), np.clip((h - lo) / (hi - lo + 1e-9), 0, 1).astype(F), np.clip(1 - ao * 1.5 * occ / len(radii) ** .5, .15, 1).astype(F))
    SF.save = grab
    try: SF.ALL[name][0](n)
    finally: SF.save = old
    return box['m']


def write(name, t, m, mean, rough, sat=.4, gain=1., ns=1., rg=1., q=(82, 80, 80), ao=1., relief=None, graded=False):
    """rough = average roughness, rg = how much of its variation is kept, ns = strength of the relief"""
    c = np.clip(m.c, 0, 1) if graded else grade(m.c, mean, sat, gain); s = m.s * ns; k = 1 / np.sqrt(1 + (s ** 2).sum(-1) / 2.6); s = s * e3(k); l = 1 / np.sqrt(1 + (s ** 2).sum(-1)); nr = np.stack([-s[..., 0] * l, -s[..., 1] * l, l], -1) * .5 + .5
    r = np.clip(rough + (m.r - m.r.mean()) * rg, .06, 1); h = m.h if relief is None else relief; lo, hi = np.percentile(h[::4, ::4], (2, 98)); h = np.clip((h - lo) / (hi - lo + 1e-9), 0, 1); o = np.clip(1 - (1 - m.o) * ao, .12, 1); orm = np.stack([o, r, h], -1)
    if t.n > 1024: orm = half(orm)
    with tempfile.TemporaryDirectory() as d:
        ps = []
        for x, a, qq in (('col', c, q[0]), ('nrm', nr, q[1]), ('orm', orm, q[2])):
            f = os.path.join(d, x + '.png'); SF.png(f, a); g = os.path.join(d, x + '.webp'); ps.append((subprocess.Popen([SF.CWEBP, '-quiet', '-m', '5', '-q', str(qq), *(['-sharp_yuv'] if x != 'orm' else []), f, '-o', g]), g, os.path.join(SF.TEX, f'{name}_{x}.webp')))
        for p, g, out in ps:
            if p.wait(): raise RuntimeError('cwebp ' + name)
            tmp = out + '.new'; shutil.copyfile(g, tmp); os.replace(tmp, out)      # the game never loads half a file
    L = lum(c); low = t.blur(L, t.S * .06); print(f'   -> {name}: mean {"".join("%02x" % int(v * 255 + .5) for v in c.mean((0, 1)))} contrast {L.std() / L.mean():.2f} stains {low.std() / L.mean():.3f} slope {np.sqrt((s ** 2).sum(-1).mean()):.2f} rough {r.mean():.2f} seam {abs(L[0] - L[-1]).mean() / abs(L[1] - L[0]).mean():.2f} {abs(L[:, 0] - L[:, -1]).mean() / abs(L[:, 1] - L[:, 0]).mean():.2f} | ' + ' '.join(f'{os.path.getsize(o) // 1024}' for _, _, o in ps) + ' KB', flush=True)


# ------------------------------------------------------------------ wood
def aged(t, n, k=.8, paint=True):
    """old grey timber without joints: planks of a wall for the length of the grain, a split beam for the cracks"""
    a = heal(t, scan('old_planks_02', n, t.S, turn=True)); b = heal(t, scan('wood_trunk_wall', n, t.S, turn=True, reps=(2, 2))); c = scan('rough_wood', n, t.S, turn=True, reps=(4, 4)).each(np.copy)
    for m in (a, b, c): m.c = grade(even(t, m.c, .3, .8, 3), '6a5f56', .5, 1.)
    c = calm(t, c, np.abs(c.s[..., 0]), .05); c = shuffle(t, c, .9, .16, ((.13, .29), (.31, .11), (.07, .41))); m = lay(a, b, ss(-.3, .5, t.noise(1.1, .15)), k) if paint else a; return lay(m, c, ss(-.6, .5, t.noise(1.2, .14)), k)


def bands(t, su, sv, k, o=2):
    """slow change of tone across the grain. Our boards each start at a random place of the tile, so it reads as one board paler than the next"""
    return e3(np.clip(1 + k * t.fbm(su, sv, o), .45, 1.7)).astype(F)


def wood_dark(n=2048):
    t = Tile(n, 2, 111); m = shuffle(t, aged(t, n), 1.3, .2, ((.43, .31),)); m.c = grade(even(t, m.c, .5, .6, 2), WD, .6, 1.25); silver = ss(-.3, 1.5, t.fbm(1.8, .17, 2)); L = lum(m.c); L = e3(L / L.mean()); m.c = m.c + (rgb('8b8884') * L ** .8 - m.c) * e3(.55 * silver)      # silvered boards beside brown ones
    m.c = m.c * np.minimum(bands(t, 2.2, .19, .20), 1.14); write('wood_dark', t, m, WD, .86, .8, 1.1, ns=1.7, rg=.9, ao=1.3)


def clear(t, n):
    """clear grained cedar (sugi) without knots or joints: the wood of furniture and of floors. The scan is varnished orange with hardly any blue left, so only its light and dark is kept: late wood a little redder"""
    m = heal(t, scan('japanese_cedar_planks', n, t.S, turn=True)); L = lum(even(t, m.c, .25, .8, 4)); q = np.clip(L / L.mean(), .3, 2); m.c = (.5 * e3(L) * np.stack([np.ones_like(q), q ** .12, q ** .28], -1)).astype(F); L = lum(m.c); m = calm(t, m, np.clip(t.blur(L, .05, .02) - t.blur(L, .006), 0, None), .035, .010); return shuffle(t, m, 1.3, .16, ((.43, .27), (.77, .61)))


def wood_light(n=2048):
    t = Tile(n, 2, 113); m = clear(t, n); m.c = grade(m.c, WL, .45, 1.15) * bands(t, 1.8, .15, .09); r = scan('rough_wood', n, 2, turn=True, reps=(4, 4)); r = calm(t, r, np.abs(r.s[..., 0]), .05); r = shuffle(t, r, .9, .16); r.c = grade(even(t, r.c, .3, .8, 3), WL, .3, .7); m = lay(m, r, ss(.0, 1.6, t.noise(1., .12)) * .45, .5)      # use has roughened it here and there
    write('wood_light', t, m, WL, .70, .8, 1.05, ns=2., rg=.7)


def wood_floor(n=2048):
    t = Tile(n, 2, 14); rows = 10; cuts = [[(q * .7 + t.r.uniform(-.15, .15)) % 2] for q in range(rows)]; dh, dw, I, k = t.bricks(rows, cuts); P = painted('wood_floor', n); w = Tile(n, 2, 114)      # first draws of the same seed as the painted floor: same joints
    a = clear(w, n); r = scan('rough_wood', n, 2, turn=True, reps=(4, 4)); r = shuffle(w, calm(w, r, np.abs(r.s[..., 0]), .05), .9, .16); a.c = grade(a.c, WF, .3, 1.2); r.c = grade(even(w, r.c, .3, .8, 3), WF, .3, 1.); m = scatter(lay(a, r, ss(-.7, .9, w.noise(1.2, .3)), .6), I, k, w.r)
    tone = w.r.normal(0, .12, k).astype(F)[I]; grey = w.r.random(k).astype(F)[I]; L = lum(m.c); m.c = m.c + (rgb('5b5753') * e3(L / L.mean()) - m.c) * e3(.6 * grey); gap = ss(.0045, .0012, np.minimum(dh, dw)); m.c = m.c * e3((1 + tone) * (1 - .72 * gap)); m.s = m.s * .8 + P.s * .75; m.o = np.minimum(m.o, P.o); m.r = P.r + (m.r - m.r.mean()) * .6; m.h = m.h * .35 * (1 - gap) + .65 * P.h; write('wood_floor', t, m, WF, .52, .9, 1.1, ns=1.3, rg=1.)


def wood_red(n=2048):
    """vermilion paint over old timber. The way it flakes comes from the scan of a peeling board; colours: fresh paint, chalky bloom, bare grey wood"""
    t = Tile(n, 2, 12); P = painted('wood_red', n); w = Tile(n, 2, 112); g = aged(w, n); q = scan('wood_peeling_paint_weathered', n, 2, reps=(3, 3)); bare = ss(-.02, .10, w.blur(q.c[..., 0] - q.c[..., 2], .0012)); q = M(np.stack([bare] * 3, -1), q.s, q.r, q.h, q.o); q = shuffle(w, q, .8, .25, ((.37, .43), (.71, .19), (.13, .61)), k=.4)
    L = lum(g.c); L = np.clip(L / w.blur(L, .10), .4, 1.6); zone = ss(-.4, 1.4, w.fbm(1.0, .30, 3)); worn = q.c[..., 0] * (.12 + .88 * zone); chalk = ss(-.6, 1.5, w.fbm(.8, .34, 5, .6) + 1.1 * (1 - L) + .25 * w.noise(.12, .008)); pl = lum(P.c); pl = np.clip(pl / w.blur(pl, .05), .8, 1.15)
    red = rgb('9f2f24') + (rgb('a9584a') - rgb('9f2f24')) * e3(.75 * chalk); red = red * e3(pl * np.clip(1 + (L - 1) * .36, .70, 1.22)) * bands(w, 1.4, .3, .06); wood = grade(g.c, '867a6d', .35, .8); c = red + (wood - red) * e3(.70 * worn)
    m = M(c, P.s * .25 + g.s * (.50 + .45 * e3(worn)) + q.s * .9 * e3(zone), .56 + .28 * worn + .10 * chalk + (g.r - g.r.mean()) * .4, g.h, np.minimum(g.o * .7 + .3, .5 + .5 * q.o)); write('wood_red', t, m, '99463a', .62, 1., 1., rg=1., graded=True)


# ------------------------------------------------------------------ plaster
def plaster(name, n, seed, main, mean, stain, sat):
    t = Tile(n, 3, seed); a = scan(*main[:1], n, 3, reps=main[1]); a = shuffle(t, a, .8, .6, k=.5); a.c = even(t, a.c, .6, .85); w = scan('worn_mossy_plasterwall', n, 3, reps=(2, 2)); w = shuffle(t, w, 1.1, .8, k=.4); wl = lum(w.c); wl = np.clip(wl / t.blur(wl, .5), .3, 1.4); p = painted(name, n)
    a.c = grade(a.c, mean, sat, .9); d = ss(.85, .50, wl) * ss(-1.6, 1.2, t.noise(.45)); a.c = a.c * (1 - stain * d)[..., None] * np.array([1, 1 - .02 * stain, 1 - .06 * stain], F); a.s = a.s * .8 + w.s * .35 * e3(.3 + .7 * d) + p.s * .35; a.o = np.minimum(a.o, 1 - .4 * (1 - w.o)); a.h = .6 * a.h + .4 * w.h; write(name, t, a, mean, .89, 1., 1., ns=1.7, rg=.6)


def plaster_white(n=2048): plaster('plaster_white', n, 121, ('plastered_wall_04', (1, 1)), 'd3cec2', .17, .35)
def plaster_ochre(n=2048): plaster('plaster_ochre', n, 122, ('clay_plaster', (2, 2)), 'a88559', .24, .5)


# ------------------------------------------------------------------ stone
def face(t, n, S, seed=0):
    """weathered grey stone, whole"""
    a = scan('rock_boulder_dry', n, S); b = scan('rock_08', n, S); a, b = (M(even(t, q.c, .35, .85), q.s, q.r, q.h, q.o) for q in (a, b)); a.c = grade(a.c, '7b8189', .45, .75); b.c = grade(b.c, '7b8189', .45, 1.); return lay(shuffle(t, a, .5, k=.6), shuffle(t, b, .5, k=.6), ss(-.7, .5, t.noise(.6)), .7)


def lichen(t, m, n, S, amount, tint='8f9788'):
    q = scan('lichen_rock', n, S); L = lum(q.c); d = ss(1.25, 1.9, L / L.mean()) * ss(1.0 - amount, 2.0 - amount, t.noise(.22)); m.c = m.c + (rgb(tint) * e3(np.clip(L / L[d > .5].mean() if (d > .5).any() else L, .6, 1.3)) - m.c) * e3(.5 * d); m.s = m.s + q.s * e3(.5 * d); m.r = m.r + .06 * d; return m


def stone_dressed(n=2048):
    t = Tile(n, 2, 134); m = face(t, n, 2); p = painted('stone_dressed', n); m.c = m.c * e3(np.clip(1 + .5 * (lum(p.c) / lum(p.c).mean() - 1), .6, 1.3)); m.s = m.s * .8 + p.s * .45; m = lichen(t, m, n, 2, .5); write('stone_dressed', t, m, '7d838a', .84, .7, 1., ns=1.05, rg=.8)


def stone_block(n=2048):
    t = Tile(n, 2, 31); wa, wb = t.fbm(.35, None, 4, .55) * .006, t.fbm(.35, None, 4, .55) * .006; cuts = [[.30, .98, 1.62], [.02, .68, 1.30], [.40, 1.12, 1.78], [.10, .84, 1.52]]; dh, dw, I, k = t.bricks(4, cuts, wa, wb); P = painted('stone_block', n); w = Tile(n, 2, 131); m = scatter(face(w, n, 2), I, k, w.r)
    d = np.minimum(dh, dw) + .0035 * w.noise(.03) + .002 * w.noise(.010); jt = ss(.010, .002, d); m.c = m.c * e3((1 + w.r.normal(0, .07, k).astype(F)[I]) * (1 - .62 * jt)); mo = jt * ss(-.2, 1.2, w.fbm(.5, None, 3)); m.c = m.c + (rgb('4a5138') * .8 - m.c) * e3(.6 * mo)      # earth and a little moss in the joints
    m.s = m.s * .85 + P.s * .8; m.o = np.minimum(m.o, P.o); m.h = .72 * P.h + .28 * m.h; m.r = m.r + .08 * jt; m = lichen(w, m, n, 2, .35); write('stone_block', t, m, '737980', .82, .75, 1., rg=.8)


def stone_paving(n=2048):
    t = Tile(n, 3, 132); m = scan('grey_stone_path', n, 3, reps=(1, 1)).each(np.copy); m.c = even(t, m.c, .8, .8); f = face(t, n, 3); L = lum(f.c); m.c = m.c * e3(np.clip(L / L.mean(), .6, 1.4) ** .35); st = ss(.35, .6, m.h); m.s = m.s * 1.15 + f.s * .3; m.r = m.r - .10 * st; write('stone_paving', t, m, '676d75', .60, .55, 1.05, rg=1., ao=1.1)      # flagstones laid 1.67 times larger than the scan: 25 to 60 cm, as in the street of a village


def rock_a(n=2048):
    t = Tile(n, 4, 133); a = scan('rock_face_03', n, 4, reps=(1, 1)); a = M(even(t, a.c, .8, .8), a.s, a.r, a.h, a.o); a.c = grade(a.c, '5b626b', .35, 1.1); b = face(t, n, 4); b.c = grade(b.c, '5b626b', .4, 1.); m = shuffle(t, a, 1.1, k=1., turns=((.47, .39),)); m = lay(m, b, ss(.1, 1.4, t.noise(.9)) * .8, 1.); m = lichen(t, m, n, 4, .6, '8a9184')
    write('rock_a', t, m, '5b626b', .86, .7, 1.05, ns=1.25, rg=.8, ao=1.1)


# ------------------------------------------------------------------ roofs
def tile_roof(n=2048):
    P = painted('tile_roof', n); t = Tile(n, 2, 123); m = face(t, n, 2); d = scan('dark_rock_02', n, 2); L = lum(m.c); L = np.clip(L / L.mean(), .5, 1.6) ** .55; D = lum(d.c); D = np.clip(D / t.blur(D, .3), .6, 1.5) ** .5; c = P.c * e3(L * D); c = grade(c, '2f3842', .6, .92)      # fired clay: grain and stains of stone on the tiles of the painter
    m = M(c, P.s + m.s * .40 + d.s * .25, P.r + (m.r - m.r.mean()) * .6, .8 * P.h + .2 * m.h, np.minimum(P.o, 1 - .5 * (1 - m.o))); m = lichen(t, m, n, 2, .1, '6d7568'); write('tile_roof', t, m, '333b45', float(P.r.mean()) + .02, 1., 1., rg=1.)


def thatch(n=2048):
    t = Tile(n, 2, 124); m = scan('reed_roof_04', n, 2, reps=(1, 1), crop=seamless()); m = shuffle(t, m, .5, .6, k=.7); m.c = even(t, m.c, .5, .8); y = (t.v / .5 + .02 * t.noise(.10, .5) + .03 * t.noise(.02, .5)) % 1; m.c = m.c * e3(.86 + .14 * ss(0, .10, y)); m.h = np.clip(m.h * .8 + .2 * (1 - y) * ss(0, .12, y), 0, 1); write('thatch', t, m, '75634a', .93, .6, 1., ns=.95, rg=.6)      # courses of 50 cm


def straw(n=1024):
    t = Tile(n, 1, 154); m = scan('thatch_roof_angled', n, 1, turn=True, reps=(2, 2)); m = shuffle(t, m, .5, .2, k=.9); m.c = even(t, m.c, .3, .8); write('straw', t, m, 'ae915a', .80, .5, .85, ns=.8, rg=.6)


# ------------------------------------------------------------------ bark, moss, mats, cloth
def bark_a(n=2048):
    t = Tile(n, 2, 165); m = scan('japanese_cedar_bark', n, 2); m = shuffle(t, m, .16, .9, ((.27, .43), (.61, .23)), k=1.); m.c = even(t, m.c, .4, .7); g = ss(.8, 2.2, t.fbm(.25, .6, 4)); c = grade(m.c, '4b3e36', .6, 1.25); c = c + (rgb('58604a') * e3(lum(c) / lum(c).mean()) - c) * e3(.4 * g); m.c = c; write('bark_a', t, m, '4b3f37', .92, .9, 1., ns=1.35, rg=.6, ao=1.2)


def tatami(n=2048):
    t = Tile(n, 2, 126); m = scan('tatami_mat_borderless', n, 2, turn=True).each(np.copy); m.c = even(t, m.c, .16, .9); m.c = m.c * e3(1 + .015 * t.fbm(.6, .06, 3)); write('tatami', t, m, 'ae9b66', .72, .6, 1.1, ns=1.6, rg=.5)


def shoji(n=1024):
    """washi. No paper exists on Poly Haven: the long kozo fibres are drawn, the clouds of the pulp and the cockle of the sheet come from a scanned plaster. The light behind the pane reads the same colours (see the patch in docs/REALISM.md)"""
    t = Tile(n, 1, 25); f = 0; h = 0
    for count, l, w_, k in ((1500, .055, .0014, .05), (420, .11, .0017, .09), (90, .19, .0023, .12)): H, I, X = t.strands(count, l, w_, 0, 1.6, .28); a = t.blur((I >= 0).astype(F) * np.clip(1 - X * X, 0, 1) * tone(t, I, count), .0007); f = f + a * k; h = h + a * .00016
    q = scan('clay_plaster', n, 1, reps=(1, 1)); q = shuffle(t, q, .35, k=0); cl = lum(q.c); cl = cl / t.blur(cl, .25) - 1; cl = np.clip(cl / cl.std(), -2, 2) * .5 + .5 * t.fbm(.07, None, 4); fleck = ss(3.1, 3.6, t.noise(.006, .003)); sag = t.noise(.42) * .0032 + t.noise(.16) * .0007
    L = 1 - f + .026 * cl; c = rgb('e9dfca') * e3(L) * np.stack([1 + .10 * f, np.ones_like(f), 1 - .35 * f], -1); c = c + (rgb('8a6a45') - c) * e3(.55 * fleck); g = [(np.roll(h + sag, -1, a) - np.roll(h + sag, 1, a)) / (2 * t.px) for a in (1, 0)]
    write('shoji', t, M(c.astype(F), np.stack(g, -1).astype(F) + q.s * .10, np.full((n, n), .88, F) - .1 * f, np.clip(.5 + 2 * f + .1 * cl, 0, 1).astype(F), np.ones((n, n), F)), 'e6dbc5', .88, 1., 1., rg=1., graded=True)


def cloth_canvas(n=1024):
    t = Tile(n, 1, 155); P = painted('cloth_canvas', n); m = scan('rough_linen', n, 1); m = shuffle(t, m, .3, k=0); c = lum(m.c); c = np.clip(c / t.blur(c, .05), .6, 1.4); m.c = even(t, P.c, .2, .8) * e3(c); m.s = m.s * 3. + (P.s - np.stack([P.s[..., i] - t.blur(P.s[..., i], .02) for i in (0, 1)], -1)); write('cloth_canvas', t, m, 'bfb298', .94, 1., 1., rg=.5)


# ------------------------------------------------------------------ ground
def snow(name, n, S, seed, reps, ns, tint, crust=1.):
    """scanned snow: its relief, a wind crust that breaks in places, and a few clods; the tone stays within a few percent so that the snow is clean"""
    t = Tile(n, S, seed); a = scan('snow_02', n, S, reps=reps); L = lum(a.c); a = calm(t, a, np.maximum(t.blur(L, S * .03) - L, 0), .12, S / reps[0] * .012); a = shuffle(t, a, S * .22, k=0, turns=((.37, .43), (.71, .19), (.23, .67))); P = painted(name, n)
    cr = t.fbm(.16, .11, 4, .6); part = ss(-.3, 1.0, t.noise(S * .16)); plate = ss(.05, .55, cr) * part; lump = np.maximum(t.noise(.055) - 1.75, 0) * ss(-.2, .9, t.noise(S * .11)) + .6 * np.maximum(t.noise(.10) - 2.0, 0) * ss(0, 1, t.noise(S * .15)); grit = t.noise(max(.012, 1.6 * t.px)); h = .0045 * plate + .016 * np.minimum(lump, 1.3) + .0007 * grit + .003 * cr * part; h = h * crust; g = np.stack([(np.roll(h, -1, k) - np.roll(h, 1, k)) / (2 * t.px) for k in (1, 0)], -1).astype(F)
    L = lum(a.c); L = np.clip(L / t.blur(L, .08), .94, 1.04); hol = np.clip((t.blur(h, .035) - h) / .006, -.6, 1); m = M(P.c * e3(L * (1 - tint * hol) * (1 + .10 * tint * grit)), a.s * ns + P.s * .5 + g, P.r + .4 * (a.r - a.r.mean()), .4 * P.h + .35 * a.h + .25 * np.clip(.5 - .5 * hol, 0, 1), np.clip(1 - .6 * (1 - a.o) - .18 * np.clip(hol, 0, 1), 0, 1)); write(name, t, m, 'e4ebf3', float(P.r.mean()), 1., 1., rg=1., q=(84, 82, 78))      # the dark twigs of the scan are left out


def snow_cap(n=1024): snow('snow_cap', n, 4, 161, (2, 2), 1.1, .032)
def ground_snow(n=1024): snow('ground_snow', n, 6, 162, (3, 3), 2.2, .20, 1.7)      # the terrain keeps less than half of this contrast


def ground_path(n=1024):
    t = Tile(n, 4, 163); m = shuffle(t, scan('rocky_trail', n, 4), .9, k=1.); m.c = even(t, m.c, .6, .85); wetc = ss(.2, 1.8, t.noise(.35)) * ss(.6, .3, m.h); m.c = grade(m.c, '4b4a49', .45, 1.15) * e3(1 - .16 * wetc); m.r = m.r - .35 * wetc; write('ground_path', t, m, '4b4a49', .88, .9, 1., ns=1.15, rg=1.)


def ground_dirt(n=1024):
    t = Tile(n, 4, 164); m = shuffle(t, scan('mud_forest', n, 4), .9, k=1.); P = painted('ground_dirt', n); m.c = grade(even(t, m.c, .6, .8), '433a32', .6, .9); nd = ss(.35, .9, P.h) * ss(-.6, .9, t.fbm(.6, None, 3)); P.c = grade(P.c, '4b4035', .6, 1.); m = lay(m, P, nd * .6, .3); write('ground_dirt', t, m, '433a33', .91, .8, 1., ns=1.1, rg=1.)


ALL = {f.__name__: f for f in (wood_dark, wood_red, wood_light, wood_floor, plaster_white, plaster_ochre, stone_dressed, stone_block, stone_paving, rock_a, tile_roof, thatch, straw, bark_a, tatami, shoji, cloth_canvas, snow_cap, ground_snow, ground_path, ground_dirt)}
if __name__ == '__main__':
    try:
        for k in ONLY or ALL: t0 = time.time(); print('[scans]', k, flush=True); ALL[k](); CACHED.clear(); print(f'   {time.time() - t0:.1f}s', flush=True)
    finally:
        if TMP: shutil.rmtree(TMP, ignore_errors=True)
