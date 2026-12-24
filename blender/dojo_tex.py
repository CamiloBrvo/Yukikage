"""Own textures of the dojo, painted with numpy: `skin_dojo_floor` (wide polished boards: colour, normal, occlusion-roughness-metal) and the atlas `cloth_dojo`
(boards with writing, scroll, name plaques, targets, drum skin, crest, armour lames, straw section, plain weave). The writing is set with the system's Mincho face and turned into brush strokes here."""
import bpy, math, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import common as C

W, H = 2048, 1024
CELL = dict(sign=(0, 0, 320, 480), crest=(0, 480, 320, 544), name=(320, 0, 160, 640), lame=(320, 640, 448, 128), lame2=(320, 768, 448, 128), braid=(320, 896, 448, 128), scroll=(480, 0, 288, 640), target=(1536, 0, 512, 512), drum=(768, 416, 352, 352), wood=(1120, 416, 352, 352),
            straw=(768, 768, 256, 256), sake=(1024, 768, 256, 256), poem=(1280, 768, 192, 256), weave=(1472, 512, 576, 256), sand=(1472, 768, 448, 256), plank=(1920, 768, 128, 256), **{f'p{i}': (768 + 64 * (i % 12), 208 * (i // 12), 64, 208) for i in range(24)})
NAMES = ['山本', '佐藤', '高橋', '小林', '石川', '森田', '長谷川', '上杉', '北村', '松尾', '岩崎', '藤原', '白石', '黒田', '川口', '杉山', '立花', '柴田', '村上', '桜井', '大野', '冬木', '雪村', '影山']


def lin2(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def fbm(h, w, fx, fy, seed=0, oct=4):
    """tileable value noise, 0..1. fx, fy = cells across"""
    r = np.random.default_rng(seed); out = np.zeros((h, w)); s = 0
    for o in range(oct):
        nx, ny = max(1, int(fx * 2 ** o)), max(1, int(fy * 2 ** o)); g = r.random((ny, nx)); u, v = np.arange(w) / w * nx, np.arange(h) / h * ny; i, j = u.astype(int), v.astype(int); a, b = u - i, (v - j)[:, None]; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); i1, j1 = (i + 1) % nx, (j + 1) % ny
        out += ((g[j][:, i] * (1 - a) + g[j][:, i1] * a) * (1 - b) + (g[j1][:, i] * (1 - a) + g[j1][:, i1] * a) * b) / 2 ** o; s += 1 / 2 ** o
    return out / s
def blur(m, r):
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum(); f = lambda a: np.apply_along_axis(lambda x: np.convolve(np.pad(x, 3 * r, mode='edge'), k, 'valid'), 0, a); return f(f(m).T).T


_font = None
def glyph(ch, n):
    """one character as a mask n x n (row 0 = top)"""
    import blf, imbuf
    global _font
    if _font is None: _font = blf.load('/System/Library/Fonts/ヒラギノ明朝 ProN.ttc')
    im = imbuf.new((n, n)); blf.size(_font, n * .92); w, h = blf.dimensions(_font, ch); blf.color(_font, 1, 1, 1, 1)
    with blf.bind_imbuf(_font, im): blf.position(_font, (n - w) / 2, n * .13, 0); blf.draw_buffer(_font, ch)
    with im.with_buffer() as b: a = np.asarray(b).reshape(n, n, -1)[::-1].astype(float) / 255
    return a[..., :3].max(-1)
def brush(ch, n, seed, fat=.03, dry=.5):
    """the glyph as if written with a loaded brush: swollen strokes, soft wobble, dry streaks at the ends"""
    N = n * 2; m = blur(glyph(ch, N), max(1, int(N * fat * .5))); a, b = fbm(N, N, 5, 5, seed) - .5, fbm(N, N, 5, 5, seed + 1) - .5; y, x = np.mgrid[0:N, 0:N]; xs, ys = np.clip(x + a * N * .05 - (y - N / 2) * .05, 0, N - 1).astype(int), np.clip(y + b * N * .04 + (x - N / 2) * -.035, 0, N - 1).astype(int); m = m[ys, xs]
    edge = fbm(N, N, 60, 60, seed + 2, 2) - .5; g = ss(.18, .30, m + edge * .10); st = fbm(N, N, 5, 90, seed + 3, 2); lo = fbm(N, N, 3, 3, seed + 4, 2); g *= 1 - dry * ss(.58, .72, st) * ss(.50, .68, lo); return g.reshape(n, 2, n, 2).mean((1, 3))


def wood(h, w, base, seed, grain=1.):
    """plank with the grain running down"""
    a = fbm(h, w, 26, 1.2, seed, 3); b = fbm(h, w, 90, 3, seed + 1, 2); c = fbm(h, w, 2, 1, seed + 2, 3); q = np.abs(np.sin((a * 5 + np.linspace(0, 6, w)[None]) * math.pi)); return base[None, None] * (.80 + .20 * grain * q + .16 * (b - .5) + .28 * (c - .5))[..., None]


def atlas():
    A = np.ones((H, W, 3)) * .5; ink = lin2('15120f'); gold = lin2('d9ac55')
    def put(c, im): x, y, w, h = CELL[c]; assert im.shape[:2] == (h, w), (c, im.shape); A[y:y + h, x:x + w] = im
    def write(im, chars, x, y, n, col=ink, seed=0, fat=.03, dry=.5, gap=1.):
        for i, ch in enumerate(chars):
            m = brush(ch, n, seed + i * 7, fat, dry); y0, x0 = int(y + i * n * gap), int(x); im[y0:y0 + n, x0:x0 + n] = mix(im[y0:y0 + n, x0:x0 + n], col, m)
    im = wood(480, 320, lin2('3a2a20'), 3); write(im, '道場', 48, 14, 224, gold, 11, .035, .35); put('sign', im)
    im = wood(640, 160, lin2('b98f5f'), 9); write(im, '白鶴館', 10, 40, 140, ink, 31, .035, .45, 1.3); put('name', im)
    # hanging scroll: brocade mount, paper, three large characters, signature and seal
    h, w = 640, 288; y, x = np.mgrid[0:h, 0:w]; br = np.abs(np.sin(x * .24) * np.sin(y * .24)); im = lin2('2c3b52')[None, None] * (.85 + .35 * ss(.55, .8, br))[..., None]; pap = lin2('ece2cb')[None, None] * (.92 + .12 * fbm(h, w, 6, 12, 5))[..., None]; m = ((x > 30) & (x < w - 30) & (y > 84) & (y < h - 66)).astype(float); fr = ((x > 24) & (x < w - 24) & (y > 78) & (y < h - 60)).astype(float); im = mix(im, lin2('b7913f'), fr * .8); im = im * (1 - m[..., None]) + pap * m[..., None]
    write(im, '不動心', 60, 92, 160, ink, 51, .045, .8, .98); write(im, '雪翁', 206, 480, 34, ink, 71, .03, .3, 1.); yy, xx = slice(554, 570), slice(208, 230); im[yy, xx] = lin2('b32a1f'); put('scroll', im)
    for i, n in enumerate(NAMES): im = wood(208, 64, lin2('c39a66') * (.82 + .3 * np.random.default_rng(i).random()), 100 + i, .7); s = 60 if len(n) == 2 else 52; write(im, n, (64 - s) / 2, 28 if len(n) == 2 else 18, s, ink, 200 + i * 5, .03, .2, 1.15); im[:6] *= .6; im[-6:] *= .6; put(f'p{i}', im)
    # archery target: paper with three black rings (kasumi-mato)
    n = 512; y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2, y - n / 2) / (n / 2); pap = lin2('e9e0cc')[None, None] * (.93 + .10 * fbm(n, n, 8, 8, 21))[..., None]; k = fbm(n, n, 40, 40, 22) - .5; q = r + k * .008; bl = ss(.195, .205, q) * ss(.405, .395, q) + ss(.60, .61, q) * ss(.72, .71, q) + ss(.86, .87, q); im = mix(pap, ink * 1.4, np.clip(bl, 0, 1) * (.86 + .12 * k))
    rg = np.random.default_rng(4)
    for i in range(11): a, d = rg.random() * 6.28, rg.random() ** .7 * .6; c = np.hypot(x / n * 2 - 1 - d * math.cos(a), y / n * 2 - 1 - d * math.sin(a)); im = mix(im, lin2('4a3a28'), ss(.020, .012, c)); im = mix(im, lin2('8d7a5c'), ss(.036, .02, c) * .5)
    put('target', im)
    # drum skin with three commas
    n = 352; y, x = np.mgrid[0:n, 0:n]; X, Y = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2); r = np.hypot(X, Y); im = lin2('dfcfae')[None, None] * (.86 + .2 * fbm(n, n, 7, 7, 33) - .22 * ss(.7, 1., r))[..., None]; tm = np.zeros((n, n))
    for i in range(3):
        a = i * 2.0944 - 1.2; cx, cy = .26 * math.cos(a), .26 * math.sin(a); tm = np.maximum(tm, ss(.165, .150, np.hypot(X - cx, Y - cy))); t = np.linspace(0, 1, 60)
        for u in t: q = a - .12 - u * 2.5; R = .26 + .21 * u ** .7; tm = np.maximum(tm, ss(.02 + .135 * (1 - u) ** 1.1, .004 + .125 * (1 - u) ** 1.1, np.hypot(X - R * math.cos(q), Y - R * math.sin(q))))
    im = mix(im, ink * 1.5, np.clip(tm, 0, 1) * .92); im = mix(im, lin2('a88f68'), ss(.18, .02, r) * .35); put('drum', im)
    # wooden target: red heart, cuts of many blades
    im = wood(n, n, lin2('b08a5c'), 41); im = mix(im, lin2('a5281c'), (ss(.24, .22, r + .02 * (fbm(n, n, 30, 30, 5) - .5)) + ss(.62, .60, r) * ss(.50, .52, r)) * .85 * (.6 + .4 * fbm(n, n, 60, 8, 6)))
    for i in range(16): a, d, l = rg.random() * 3.14, rg.normal(0, .3), rg.uniform(.15, .5); u, v = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a) - d; m = ss(.012, .004, np.abs(v)) * ss(l, l * .7, np.abs(u - rg.normal(0, .2))); im = mix(im, lin2('4a3423'), m * .85); im = mix(im, lin2('d8b98a'), ss(.012, .004, np.abs(v - .018)) * ss(l, l * .7, np.abs(u)) * .3)
    put('wood', im)
    # crest on indigo cloth: snow ring (yukiwa) round a six-armed crystal
    h, w = 544, 320; y, x = np.mgrid[0:h, 0:w]; X, Y = (x - w / 2) / 120, (y - h * .42) / 120; r = np.hypot(X, Y); a = np.arctan2(Y, X); we = .92 + .12 * np.sin(x * 2.2) * np.sin(y * 2.2) + .15 * (fbm(h, w, 5, 9, 61) - .5); im = lin2('22304c')[None, None] * we[..., None]; ro = 1 - .10 * np.abs(np.cos(a * 3)) ** .4 * 0 + .055 * np.cos(a * 6); m = ss(ro + .0, ro - .02, r) * ss(ro - .15, ro - .13, r); s = np.zeros_like(r)
    for i in range(6):
        q = a - i * math.pi / 3 - math.pi / 6; u, v = r * np.cos(q), r * np.sin(q); s = np.maximum(s, ss(.045, .03, np.abs(v)) * ss(-.02, 0, u) * ss(.74, .72, u))
        for d, l in ((.30, .17), (.50, .14)):
            for g in (-1, 1): p = (u - d) * .5 + g * v * .866; o = -(u - d) * .866 * g + v * .5; s = np.maximum(s, ss(.036, .022, np.abs(o)) * ss(-.01, .01, p) * ss(l + .01, l - .01, p))
    im = mix(im, lin2('e6e2d6'), np.clip(m + s, 0, 1) * we); 
    for t in (w * .0, w * .999): im = mix(im, lin2('e6e2d6'), ss(9, 7, np.abs(x - t)))
    put('crest', im)
    # armour: one row of lacquered scales with its lacing (two colours), and a flat braid
    h, w = 128, 448; y, x = np.mgrid[0:h, 0:w]
    for c, lace in (('lame', 'a5261c'), ('lame2', '2f4c7a')):
        p = (x / 16) % 1; v = y / h; pl = lin2('1d1b1f')[None, None] * (.8 + 1.1 * ss(.25, .02, np.abs(v - .62)) * .5 + .8 * ss(.9, .99, v))[..., None]; pl = pl * (1 - .5 * ss(.42, .5, np.abs(p - .5)) * ss(.5, .6, v))[..., None]; tw = .75 + .35 * np.sin((v * 26 + np.abs(p - .5) * 5) * math.pi); la = ss(.36, .30, np.abs(p - .5)) * ss(.56, .52, v); im = mix(pl, lin2(lace) * 1., la) * np.where(la > .5, tw, 1)[..., None]; hx = ss(.10, .06, np.hypot((p - .5), (v - .60) * 8 * .5 * .5)); im = mix(im, lin2(lace), hx); put(c, im)
    u, v = x / 22, y / 22; q = np.abs(((u + v) % 1) - .5) + np.abs(((u - v) % 1) - .5); put('braid', lin2('d8cdb4')[None, None] * (.55 + .6 * q)[..., None])
    # section of a rolled mat: spiral of rushes
    n = 256; y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2, y - n / 2) / (n / 2); a = np.arctan2(y - n / 2, x - n / 2) / 6.2832; s = (r * 9 - a) % 1; d = fbm(n, n, 70, 70, 8, 2); put('straw', lin2('cdb277')[None, None] * np.clip(.42 + .75 * ss(.0, .22, s) * ss(1., .8, s) + .55 * (d - .5), .15, 1.2)[..., None])
    im = lin2('c9b184')[None, None] * (.8 + .4 * fbm(256, 256, 20, 60, 12))[..., None]; m = np.hypot(x - 128, y - 128); im = mix(im, lin2('efe8d6'), ss(112, 109, m)); im = mix(im, lin2('b32a1f'), ss(112, 109, m) * ss(98, 101, m)); write(im, '酒', 48, 48, 160, ink, 81, .04, .3); put('sake', im)
    im = lin2('e6dbc2')[None, None] * (.92 + .1 * fbm(256, 192, 6, 6, 14))[..., None]; [write(im, t, 140 - i * 42, 18, 34, ink, 300 + i * 40, .03, .3, 1.08) for i, t in enumerate(('礼節忍耐', '清心一刀', '雪中不動', '日々精進'))]; put('poem', im)
    put('plank', wood(256, 128, lin2('4b392e'), 77, .8)); h, w = 256, 576; y, x = np.mgrid[0:h, 0:w]; s = .62 + .30 * fbm(h, w, 10, 5, 95) + .22 * (fbm(h, w, 288, 128, 96, 1) - .5) + .05 * np.sin(y * .33 + 2 * fbm(h, w, 6, 4, 97)); put('sand', (lin2('a08a66')[None, None] * s[..., None])[:, :448]); put('weave', lin2('e8e8e8')[None, None] * (.90 + .10 * np.sin(x * math.pi / 3) * np.sin(y * math.pi / 3) + .10 * (fbm(h, w, 9, 8, 90) - .5) + .10 * (fbm(h, w, 90, 4, 91, 2) - .5))[..., None]); return np.clip(A, 0, 1)


def floor(n=2048, m=4.):
    """boards along U, .25 m wide, over m metres: hand-planed. Boards 0-7 are polished by bare feet (roughness about .25), boards 8-15 are the dull ones along the walls (about .5)"""
    B = 16; bh = n // B; r = np.random.default_rng(12); col = np.zeros((n, n, 3)); hgt = np.zeros((n, n)); rough = np.zeros((n, n)); ao = np.ones((n, n)); A0, A1, A2 = lin2('775f43'), lin2('68523a'), lin2('846a4a'); tilt = np.zeros((n, n))
    for b in range(B):
        g1 = fbm(bh, n, 2, 7, 100 + b, 4); g2 = fbm(bh, n, 5, 46, 300 + b, 2); warp = fbm(bh, n, 4, 2, 500 + b, 3); v = (np.arange(bh) / bh)[:, None]; cen = r.uniform(.2, .8); ring = np.sqrt((v - cen) ** 2 * 9 + .15) + warp * .55; q = .5 + .5 * np.sin(ring * 34 + r.random() * 6); j0 = r.integers(0, n // 2 - 80) + 40; joints = [j0, j0 + int(r.uniform(.40, .52) * n)]; u = np.arange(n); seg = np.searchsorted(joints, u) % 2; k = r.random(2)[seg]; kh = r.random(2)[seg]
        c = A0[None] * (1 - k[:, None]) + (A1 if b % 3 else A2)[None] * k[:, None]; c = c[None] * (.84 + .16 * q + .26 * (g1 - .5) + .10 * (g2 - .5))[..., None]; c = c * (1 + .10 * (kh[None, :, None] - .5)); d = np.minimum(v, 1 - v)[:, :] * bh; gap = ss(1.9, .7, np.broadcast_to(d, (bh, n)))
        for j in joints: gap = np.maximum(gap, ss(1.7, .6, np.abs(u - j))[None])
        for j in joints:                                                    # square pegs beside the butt joints
            for o in (-34, 34):
                for vv in (.25, .75): px, py = (u - j - o)[None], (v - vv) * bh; pg = ss(8, 6.5, np.maximum(np.abs(px), np.abs(py))); c = mix(c, c * .70, pg * .3)
        col[b * bh:(b + 1) * bh] = mix(c, c * .46, gap) * (1 if b < 8 else .93); ao[b * bh:(b + 1) * bh] = 1 - .4 * gap; wv = (fbm(bh, n, 3, 3, 700 + b, 2) - .5); hgt[b * bh:(b + 1) * bh] = -gap * 2.2 + (1 - (2 * v - 1) ** 2) * 1.6 + q * .16 + wv * 5 + (g2 - .5) * .25; rough[b * bh:(b + 1) * bh] = (.19 if b < 8 else .44) + .05 * q + .08 * (g1 - .5) + .35 * gap + .03 * k[None]
    wear = fbm(n, n, 4, 4, 900, 4); rough = np.clip(rough + .07 * ss(.40, .75, wear) - .04, .10, .9); col *= (1 - .05 * ss(.4, .8, wear))[..., None]; dx, dy = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * .5, (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * .5; s = .16; N = np.stack([-dx * s, dy * s, np.ones_like(dx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return np.clip(col, 0, 1), N * .5 + .5, np.stack([ao, rough, .30 * ao ** 2], -1)                  # B is the strength of the shine in the game: wax, not metal


def image(name, a, data=False):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, is_data=data)
    if data: im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1))], -1).astype('f4').ravel()); im.pack(); return im
def material(name, col, nrm=None, orm=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = col; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8
    if nrm: t = nt.nodes.new('ShaderNodeTexImage'); t.image = nrm; q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs['Color'], q.inputs['Color']); nt.links.new(q.outputs['Normal'], b.inputs['Normal'])
    if orm: t = nt.nodes.new('ShaderNodeTexImage'); t.image = orm; q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs['Color'], q.inputs['Color']); nt.links.new(q.outputs['Green'], b.inputs['Roughness']); nt.links.new(q.outputs['Blue'], b.inputs['Metallic'])
    return m

CACHE = os.path.join(os.environ.get('DOJO_TMP') or bpy.app.tempdir, 'dojo_tex.npz')
def materials(which=('floor', 'atlas'), fresh=False):
    """creates the two materials (pixels cached in DOJO_TMP between runs)"""
    if fresh or not os.path.exists(CACHE): c, n, o = floor(); np.savez_compressed(CACHE, a=(atlas() * 255).astype('u1'), c=(c * 255).astype('u1'), n=(n * 255 + .5).astype('u1'), o=(o * 255).astype('u1'))
    z = np.load(CACHE); f = lambda k: z[k] / 255.
    if 'atlas' in which: i = image('dojo_atlas', f('a')); material('cloth_dojo', i); material('skin_dojo_straw', i)      # the second one never gathers snow
    if 'floor' in which: material('skin_dojo_floor', image('dojo_floor_col', f('c')), image('dojo_floor_nrm', f('n'), True), image('dojo_floor_orm', f('o'), True))

if __name__ == '__main__':
    import sys; C.reset(); materials(fresh=True)
    for n in ('dojo_atlas', 'dojo_floor_col', 'dojo_floor_nrm'): im = bpy.data.images[n]; im.scale(im.size[0] // (1 if 'atlas' in n else 2), im.size[1] // (1 if 'atlas' in n else 2)); im.filepath_raw = os.path.join(os.path.dirname(CACHE), n + '.png'); im.file_format = 'PNG'; im.save()
