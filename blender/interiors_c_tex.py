"""The painted atlas `cloth_c` of the interiors c (2048 x 2048): scrolls, two folding screens, banners, umbrella papers, patched blanket, armour lames, drum skin, map, letters, seals, noren.
Everything is painted here with numpy strokes; glyphs come from the system Mincho face and are turned into brush writing (dojo_tex.brush)."""
import hashlib, math, os, sys, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from dojo_tex import fbm, ss, mix, lin2, brush, blur
N = 2048
CELL = dict(s_snow=(0, 0, 256, 704), s_moon=(256, 0, 256, 704), s_crane=(512, 0, 256, 704), s_bamboo=(768, 0, 256, 704), b_crest=(1024, 0, 160, 704), b_guard=(1184, 0, 160, 704), b_tomoe=(1344, 0, 160, 704), b_fest=(1504, 0, 160, 704), map=(1664, 0, 384, 320),
            wave=(1664, 320, 192, 192), hemp=(1856, 320, 192, 192), rings=(1664, 512, 192, 192), stripe=(1856, 512, 192, 192), scr_ink=(0, 704, 1024, 512), scr_gold=(1024, 704, 1024, 512),
            wagasa=(0, 1216, 512, 512), patch=(512, 1216, 512, 512), big=(1024, 1216, 320, 512), drum=(1344, 1216, 256, 256), scale=(1344, 1472, 256, 256), lame_r=(1600, 1216, 448, 96), lame_b=(1600, 1312, 448, 96), lame_k=(1600, 1408, 448, 96), braid=(1600, 1504, 448, 64), fan=(1600, 1568, 256, 144), kid=(1856, 1568, 192, 144),
            **{f'p{i}': (128 * i, 1728, 128, 192) for i in range(8)}, **{f'l{i}': (128 * i, 1920, 128, 128) for i in range(8)}, **{f'n{i}': (1024 + 192 * i, 1728, 192, 320) for i in range(5)}, **{f'd{i}': (1984 + 32 * (i % 2), 1728 + 32 * (i // 2), 32, 32) for i in range(6)}, **{f'c{i}': (1984 + 32 * (i % 2), 1824 + 48 * (i // 2), 32, 48) for i in range(4)})
INK, GOLD, RED, PAPER, WHITE = map(lin2, ('16130f', 'c9993f', 'b3281c', 'ece2cb', 'f1ece0'))


class Cv:
    """a small canvas; coordinates in pixels, y down"""
    def __init__(s, w, h, bg, grain=.1, seed=0): s.w, s.h = w, h; s.a = np.ones((h, w, 3)) * (lin2(bg) if isinstance(bg, str) else bg) * (1 - grain / 2 + grain * fbm(h, w, 6, 6 * h / w, seed))[..., None]; s.y, s.x = np.mgrid[0:h, 0:w].astype(float); s.seed = seed; s.k = 0
    def put(s, m, col, al=1.): s.a = mix(s.a, lin2(col) if isinstance(col, str) else np.asarray(col), np.broadcast_to(np.clip(m, 0, 1) * al, s.a.shape[:2])); return s
    def line(s, p, wd, col=INK, al=1., dry=0., soft=1.2, closed=False, smooth=True):
        """brush stroke through points with interpolated widths"""
        p = np.asarray(p, float); p = np.r_[p, p[:1]] if closed else p; n = len(p); wd = np.ones(n) * wd if np.isscalar(wd) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wd)), wd)
        if smooth and n > 2: t = np.linspace(0, n - 1, (n - 1) * 7 + 1); i = np.clip(t.astype(int), 0, n - 2); f = (t - i)[:, None]; g = lambda k: p[np.clip(k, 0, n - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); q = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3); wd = np.interp(t, np.arange(n), wd); p = q
        R = wd.max() / 2 + soft + 1; x0, y0 = np.floor(np.maximum(p.min(0) - R, 0)).astype(int); x1, y1 = np.ceil(np.minimum(p.max(0) + R, (s.w, s.h))).astype(int)
        if x1 <= x0 or y1 <= y0: return s
        m = np.zeros((s.h, s.w))
        for a, b, r0, r1 in zip(p, p[1:], wd / 2, wd[1:] / 2):
            r = max(r0, r1) + soft + 1; u0, v0 = np.floor(np.clip(np.minimum(a, b) - r, 0, None)).astype(int); u1, v1 = np.ceil(np.minimum(np.maximum(a, b) + r, (s.w, s.h))).astype(int)
            if u1 <= u0 or v1 <= v0: continue
            X, Y = s.x[v0:v1, u0:u1], s.y[v0:v1, u0:u1]; d = b - a; L = d @ d + 1e-9; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L, 0, 1); D = np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]) - (r0 + (r1 - r0) * t); m[v0:v1, u0:u1] = np.maximum(m[v0:v1, u0:u1], ss(soft / 2, -soft / 2, D))
        if dry: s.k += 1; m = m * (1 - dry * ss(.5, .7, fbm(s.h, s.w, 14, 60, s.seed + s.k, 2)))
        return s.put(m, col, al)
    def disc(s, x, y, r, col, al=1., r1=0., soft=1.2): d = np.hypot(s.x - x, s.y - y); return s.put(ss(r + soft / 2, r - soft / 2, d) * (ss(r1 - soft / 2, r1 + soft / 2, d) if r1 else 1), col, al)
    def poly(s, p, col, al=1., soft=0):
        p = np.asarray(p, float); m = np.zeros((s.h, s.w), bool)
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
            if y0 != y1: m ^= ((s.y < y0) != (s.y < y1)) & (s.x < (x1 - x0) * (s.y - y0) / (y1 - y0) + x0)
        m = m.astype(float); return s.put(blur(m, soft) if soft else m, col, al)
    def text(s, chars, x, y, n, col=INK, seed=0, fat=.03, dry=.4, gap=1., al=1.):
        for i, ch in enumerate(chars):
            m = brush(ch, n, seed + i * 7 + 3, fat, dry); y0, x0 = int(y + i * n * gap), int(x); q = s.a[y0:y0 + n, x0:x0 + n]; s.a[y0:y0 + n, x0:x0 + n] = mix(q, lin2(col) if isinstance(col, str) else col, m[:q.shape[0], :q.shape[1]] * al)
        return s
    def seal(s, x, y, n, ch='雪'): s.put(((np.abs(s.x - x) < n / 2) & (np.abs(s.y - y) < n / 2)).astype(float), RED); return s.text(ch, x - n * .43, y - n * .43, int(n * .86), PAPER, 5, .02, 0)
    def rect(s, x0, x1, y0, y1, col, al=1.): return s.put(((s.x >= x0) & (s.x < x1) & (s.y >= y0) & (s.y < y1)).astype(float), col, al)


def mount(seed, silk, band='b7913f', paper='ece2cb', top=100, bot=70, side=26):
    """hanging scroll: woven silk mount, gold band, paper. Returns the canvas"""
    c = Cv(256, 704, silk, .15, seed); q = np.abs(np.sin(c.x * .2 + np.sin(c.y * .1)) * np.sin(c.y * .2)); c.a *= (.86 + .34 * ss(.5, .8, q))[..., None]; c.rect(side - 6, 256 - side + 6, top - 12, 704 - bot + 12, band, .85)
    p = Cv(256, 704, paper, .12, seed + 1).a; m = (c.x >= side) & (c.x < 256 - side) & (c.y >= top) & (c.y < 704 - bot); c.a[m] = p[m]; [c.rect(x, x + 9, 0, top - 14, band, .7) for x in (74, 173)]; return c


def hills(c, y0, h, col, al, seed, x0=0, x1=None, foot=60):
    """a mountain in washed ink: sharp crest, fading into mist below"""
    x1 = x1 or c.w; r = fbm(4, c.w, 1, 3, seed, 5)[0]; r = (r - r.min()) / (np.ptp(r) + 1e-6); e = np.sin(np.clip((np.arange(c.w) - x0) / (x1 - x0), 0, 1) * math.pi) ** .6; top = y0 - h * r * e; d = c.y - top[None]; al = al * ss(0, .3, np.clip(e, 0, 1))[None]; tex = .7 + .6 * fbm(c.h, c.w, 26, 8, seed + 1, 3); c.put(ss(-.8, .8, d) * ss(foot * 1.6, 0, d) * tex, col, al); c.put(ss(-.8, .8, d) * ss(5, 0, d), INK, np.asarray(al) * .6); return top


def pine(c, x, y, s, col='24402f', trunk='3a2a20', seed=0, al=1., lean=1., pads=7):
    """old pine: leaning trunk and flat needle pads"""
    r = np.random.default_rng(seed); t = [(x, y), (x + lean * s * .10, y - s * .28), (x - lean * s * .04, y - s * .5), (x + lean * s * .16, y - s * .74), (x + lean * s * .10, y - s * .95)]; c.line(t, [s * .10, s * .075, s * .055, s * .035, s * .02], trunk, al)
    for i in range(pads):
        k = (i + .6) / pads; j = min(int(k * 4), 3); f = k * 4 - j; b = np.array(t[j]) * (1 - f) + np.array(t[j + 1]) * f; sd = 1 if i % 2 else -1; e = b + np.array([sd * s * (.36 - .22 * k) * (.8 + .5 * r.random()), -s * .05 * r.random()]); c.line([b, (b + e) / 2 + (0, s * .02), e], [s * .03, s * .018, s * .008], trunk, al)
        w = s * (.24 - .1 * k); X, Y = (c.x - e[0]) / w, (c.y - e[1] + s * .02) / (w * .34); d = np.hypot(X, Y) + .16 * np.sin(X * 14 + i) * (Y < 0) + .1 * fbm(c.h, c.w, c.w / 30, c.h / 30, seed + i, 2); c.put(ss(1.05, .9, d), col, al); c.put(ss(1.05, .9, d) * ss(.1, -.7, Y), np.minimum(lin2(col) * 1.9 + .03, 1), al * .55)


def crane(c, x, y, s, fl=1, seed=0, colour=True, al=1.):
    """flying crane: white body, black flight feathers, red cap"""
    P = lambda u, v: (x + fl * u * s, y - v * s); W = '9a9587' if not colour else 'f4f0e6'
    for k in range(9): a = 1.05 + k * .135; c.line([P(-.05, .05), P(-.05 + .55 * math.cos(a), .05 + .5 * math.sin(a)), P(-.12 + .95 * math.cos(a + .18), .9 * math.sin(a + .06))], [s * .05, s * .085, s * .012], W if colour else '5a564d', al * (1 if colour else .35)); c.line([P(-.1 + .62 * math.cos(a + .1), .62 * math.sin(a + .02)), P(-.12 + .97 * math.cos(a + .18), .92 * math.sin(a + .06))], [s * .055, s * .012], INK, al * (.95 if colour else .6))
    c.line([P(-.42, -.05), P(-.1, .02), P(.18, .04), P(.42, .10), (P(.66, .22))], [s * .05, s * .17, s * .15, s * .055, s * .035], W, al); c.line([P(.36, .09), P(.52, .15), P(.68, .235)], [s * .02, s * .05, s * .035], INK, al * .9); c.disc(*P(.70, .245), s * .036, W, al); c.disc(*P(.705, .272), s * .024, RED if colour else INK, al); c.line([P(.72, .245), P(.87, .27)], [s * .022, s * .006], '4d463a', al); [c.line([P(-.4, -.06 - .03 * i), P(-.62, -.10 - .05 * i), P(-.95, -.10 - .055 * i)], [s * .015, s * .012, s * .01], INK, al) for i in (0, 1)]; c.line([P(-.55, -.02), P(-.33, -.05)], [s * .02, s * .09], INK, al * .9)


def atlas():
    A = np.ones((N, N, 3)) * .5
    def put(k, c): x, y, w, h = CELL[k]; im = c.a if isinstance(c, Cv) else c; assert im.shape[:2] == (h, w), (k, im.shape); A[y:y + h, x:x + w] = im
    # ---- scrolls
    c = mount(1, '2b3a50'); c.text('雪月花', 52, 112, 152, INK, 11, .05, .75, 1.08); c.seal(196, 610, 22); put('s_snow', c)
    c = mount(5, '5a4632', 'a88343', 'e4d8bc'); hills(c, 380, 190, '51606b', .55, 7, 26, 230, 120); hills(c, 470, 130, '2f3a41', .75, 8, 26, 200, 70); hills(c, 560, 60, '20272b', .9, 12, 90, 240, 40); c.disc(168, 178, 27, 'f7f0dc'); c.disc(168, 178, 30, '8a8574', .5, 27); pine(c, 66, 606, 110, '1f2a26', '1c1a17', 3, .9); c.text('静', 190, 540, 26, INK, 2, .03, .2); c.seal(203, 584, 16); q = mount(5, '5a4632', 'a88343', 'e4d8bc'); m = (c.x < 26) | (c.x >= 230) | (c.y < 100) | (c.y >= 634); c.a[m] = q.a[m]; put('s_moon', c)
    c = mount(9, '6b2422', 'c09a4c', 'e9dfc6'); c.disc(150, 240, 58, 'c33a26', .95); crane(c, 122, 330, 98, 1, 1); crane(c, 112, 470, 70, 1, 2); [c.line([(30, 560 + 16 * i), (80, 548 + 16 * i), (130, 566 + 15 * i), (180, 550 + 16 * i), (226, 562 + 16 * i)], [4, 7, 5, 7, 3], '3f5a70', .55) for i in range(4)]; put('s_crane', c)
    c = mount(13, '3c4a3a', 'b0924f', 'ebe3cc')
    for x, b, al in ((92, 14, .85), (150, -18, .55), (190, 6, .3)):
        for k in range(6): c.line([(x + b * k * .5, 632 - k * 92), (x + b * (k + .5) * .5 + 1, 590 - k * 92), (x + b * (k + 1) * .5, 548 - k * 92)], [16, 12, 15], INK, al, .5)
    r = np.random.default_rng(3)
    for i in range(34): x, y = 60 + r.random() * 140, 130 + r.random() * 330; a = .5 + r.random() * 1.1 + (math.pi * .45 if i % 2 else 0); l = 40 + 26 * r.random(); c.line([(x, y), (x + l * .5 * math.cos(a), y + l * .5 * math.sin(a)), (x + l * math.cos(a + .1), y + l * math.sin(a + .1))], [2, 11, .8], INK, .4 + .55 * r.random())
    q = mount(13, '3c4a3a', 'b0924f', 'ebe3cc'); m = (c.x < 26) | (c.x >= 230) | (c.y < 100) | (c.y >= 634); c.a[m] = q.a[m]; c.seal(60, 610, 18, '竹'); put('s_bamboo', c)
    # ---- banners
    def cloth(w, h, col, seed): c = Cv(w, h, col, .22, seed); c.a *= (.95 + .1 * np.sin(c.x * 2.1) * np.sin(c.y * 2.1))[..., None]; return c
    def snow(c, x, y, r, col):
        c.disc(x, y, r, col, 1, r * .84)
        for i in range(6): a = i * math.pi / 3 + .5236; e = lambda d, o=0.: (x + r * (d * math.cos(a) - o * math.sin(a)), y + r * (d * math.sin(a) + o * math.cos(a))); c.line([e(0), e(.7)], r * .09, col, smooth=False); [c.line([e(d), e(d + .15, s * .17)], r * .075, col, smooth=False) for d in (.28, .47) for s in (-1, 1)]
    def tomoe(c, x, y, R, col, al=1.):
        for i in range(3): a = i * 2.0944 - 1.2; t = np.linspace(0, 1, 22); q = a - 2.4 * t; k = R * (.42 + .34 * t ** .7); p = np.stack([x + k * np.cos(q), y + k * np.sin(q)], 1); c.disc(x + R * .42 * math.cos(a), y + R * .42 * math.sin(a), R * .25, col, al); c.line(p, R * np.linspace(.46, .03, 22), col, al, smooth=False)
    c = cloth(160, 704, '1f2d4a', 21); snow(c, 80, 130, 56, WHITE); c.text('雪守', 24, 230, 112, WHITE, 31, .05, .35, 1.12); [c.rect(0, 160, y, y + 14, WHITE, .9) for y in (560, 590, 620)]; put('b_crest', c)
    c = cloth(160, 704, 'a02a1f', 22); c.rect(0, 160, 0, 60, INK, .9); c.text('守護', 18, 110, 124, 'f0e6cf', 41, .06, .4, 1.15); tomoe(c, 80, 500, 52, WHITE); c.rect(0, 160, 640, 704, INK, .9); put('b_guard', c)
    c = cloth(160, 704, 'ddd4bf', 23); [tomoe(c, 80, y, 46, INK) for y in (120, 262, 404)]; c.rect(0, 160, 520, 704, '24395c'); [c.line([(0, 560 + 34 * i), (40, 545 + 34 * i), (80, 565 + 34 * i), (120, 545 + 34 * i), (160, 560 + 34 * i)], 7, WHITE) for i in range(4)]; put('b_tomoe', c)
    c = cloth(160, 704, 'c6452a', 24); [c.disc(80 + 58 * math.cos(a), 150 + 58 * math.sin(a), 27, WHITE) for a in np.arange(5) * 1.2566 - 1.57]; c.disc(80, 150, 22, 'e0a93c'); c.text('祭', 12, 260, 136, INK, 51, .06, .3); [c.rect(0, 160, 440 + 44 * i, 462 + 44 * i, ('24395c', 'e0a93c', 'f1ece0', '4d6b45', '24395c', 'e0a93c')[i]) for i in range(6)]; put('b_fest', c)
    # ---- map of the valley: lake with island, village street, forest, pass, red marks
    c = Cv(384, 320, 'd8c49a', .3, 30); c.a *= (1 - .3 * ss(.55, 1.05, np.maximum(np.abs(c.x / 192 - 1), np.abs(c.y / 160 - 1))))[..., None]; t = np.linspace(0, 2 * math.pi, 26)[:-1]; R = 1 + .12 * np.sin(t * 3 + 1) + .07 * np.sin(t * 5); lk = np.stack([176 + 82 * R * np.cos(t), 122 + 54 * R * np.sin(t)], 1); c.poly(lk, '7f9aa6', .6, 2); c.line(lk, 3, INK, .9, closed=True); c.line(176 + (lk - (176, 122)) * .9 + (0, 0) if 0 else (lk - (176, 122)) * .86 + (176, 122), 1.3, INK, .5, closed=True); c.disc(176, 118, 11, 'd8c49a'); c.disc(176, 118, 12, INK, .9, 10); c.line([(176, 130), (176, 178)], 2.5, INK, smooth=False)
    c.line([(176, 178), (170, 210), (186, 240), (178, 276), (190, 300)], 4, INK, .85); [c.rect(x - 6, x + 6, y - 4, y + 4, INK, .8) for x, y in ((158, 200), (192, 206), (156, 226), (202, 232), (164, 256), (200, 262), (166, 282))]; c.line([(186, 240), (230, 236), (286, 246), (330, 230)], 2.4, INK, .8)
    for i, (x, y, h) in enumerate(((40, 60, 46), (78, 36, 34), (120, 30, 26), (250, 34, 34), (300, 46, 50), (346, 78, 44), (30, 130, 38), (356, 150, 40), (24, 292, 34), (350, 300, 40))): c.line([(x - h * .6, y + h * .4), (x - h * .15, y - h * .4), (x, y - h * .5), (x + h * .2, y - h * .25), (x + h * .6, y + h * .4)], [2, 4, 3, 2, 1.5], INK, .85); [c.line([(x + h * (.02 + .1 * k), y - h * (.35 - .16 * k)), (x + h * (.12 + .12 * k), y + h * (.1 + .08 * k))], 1.4, INK, .6) for k in range(3)]
    r = np.random.default_rng(5); [c.line([(x, y + 6), (x, y - 5)], [7, 1], '2f4a3a', .85, smooth=False) for x, y in ((40 + 70 * r.random(), 180 + 90 * r.random()) for _ in range(30))]; c.line([(60, 250), (90, 214), (112, 170), (96, 120), (60, 96)], 3, RED, .95); [c.line([(x - 8, y - 8), (x + 8, y + 8)], 4, RED, smooth=False).line([(x + 8, y - 8), (x - 8, y + 8)], 4, RED, smooth=False) for x, y in ((60, 96), (330, 230))]; c.disc(60, 250, 8, RED, 1, 4); [c.text(q, x, y, 22, INK, 3, .02, .1) for q, x, y in (('湖', 212, 106), ('峠', 316, 190), ('森', 98, 268), ('城', 254, 60))]; put('map', c)
    # ---- woven patterns
    c = cloth(192, 192, '2a4166', 31); g = np.zeros((192, 192))
    for j in range(-1, 10):
        for i in range(-1, 6): cx, cy = 38.4 * i + (19.2 if j % 2 else 0), 24 * j + 12; d = np.hypot(c.x - cx, (c.y - cy)); m = d < 21; g = np.where(m & (c.y <= cy + 6), sum(ss(1.6, .6, np.abs(d - q)) for q in (19.5, 13, 6.5)), g)
    c.put(g, 'd9dfe4', .9); put('wave', c)
    c = cloth(192, 192, '7d2230', 32); 
    for j in range(-1, 5):
        for i in range(-1, 5):
            for o in (0, 1):
                x, y = 48 * i + 24 * o + 24, 83.1 * j / 2 * 2 / 1.731 + 24 * 1 + (24 if o else 0); [c.line([(x, y), (x + 24 * math.cos(a), y + 24 * math.sin(a))], 1.8, 'e6d3b0', .9, smooth=False) for a in np.arange(6) * math.pi / 3 + .5236]; p = [(x + 24 * math.cos(a), y + 24 * math.sin(a)) for a in np.arange(6) * math.pi / 3 + .5236]; c.line(p, 1.4, 'e6d3b0', .7, closed=True, smooth=False)
    put('hemp', c)
    c = cloth(192, 192, '4f5a3a', 33); [c.disc(32 * i, 32 * j, 32, 'e2d9b8', .85, 29.6) for i in range(0, 7) for j in range(0, 7) if (i + j) % 1 == 0 and i % 2 == j % 2]; [c.disc(32 * i, 32 * j, 4, 'd8a83e', .9) for i in range(7) for j in range(7) if (i + j) % 2]; put('rings', c)
    c = cloth(192, 192, 'b9ab8d', 34); [c.rect(x, x + w, 0, 192, q, .9) for x, w, q in ((8, 14, '3a4c63'), (26, 3, '3a4c63'), (56, 14, '7a3b2c'), (74, 3, '7a3b2c'), (104, 14, '3a4c63'), (122, 3, '3a4c63'), (152, 14, '4b4a42'), (170, 3, '4b4a42'))]; c.a *= (.93 + .1 * np.sin(c.x * 1.6) * np.sin(c.y * 1.6))[..., None]; put('stripe', c)
    # ---- the great unfinished screen: a dragon in washed ink out of the storm, coloured on the right, only charcoal lines on the left
    c = Cv(1024, 512, 'e6dcc4', .12, 40); cl = fbm(512, 1024, 7, 5, 41, 5); cl2 = fbm(512, 1024, 12, 5, 43, 4); fin = ss(330, 560, c.x + 60 * np.sin(c.y / 70)); c.put(ss(.50, .72, cl) * fin * ss(430, 330, c.y), '4c5660', .85); c.put(ss(.52, .66, cl2) * fin * ss(300, 180, c.y), '2a3138', .7)
    t = np.linspace(0, 1, 34); bx = 60 + 800 * t; by = 250 + 105 * np.sin(t * 8.2 + .5) * (1 - .2 * t); w = 22 + 58 * np.sin(np.clip(t * 1.02, 0, 1) * math.pi) ** .7; body = np.stack([bx, by], 1); L = Cv(1024, 512, 'e6dcc4', .12, 40)
    L.line(body, w + 8, INK, 1); L.line(body, w, '3f7466'); L.line(body + (0, 1) * np.array([[0, 1]]) * w[:, None] * .22, w * .42, 'd9c48c'); d = np.gradient(body, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    for i in range(0, 33):
        for f in (0, .5): p = body[i] * (1 - f) + body[i + 1] * f; q = nn[i]; r_ = w[i] / 2; L.line([p - q * r_ * 1.0, p - q * r_ * .3 + d[i] * .28, p + q * r_ * .12], [3, 2, 1], INK, .8); L.line([p - q * r_, p - q * (r_ + 13) - d[i] * .3], [9, 1], 'a8402c', 1, smooth=False)
        L.line([body[i] + nn[i] * w[i] * .06, body[i] + nn[i] * w[i] * .44], 2, '8a7440', .9)
    hx, hy = body[-1]; H = lambda u, v: (hx + u, hy + v)
    L.line([H(-20, 0), H(30, -18), H(80, -4), H(128, 10)], [62, 84, 56, 30], INK); L.line([H(-20, 0), H(30, -18), H(80, -4), H(128, 10)], [54, 76, 48, 22], '4a8271'); L.line([H(20, 38), H(66, 48), H(108, 44)], [30, 22, 8], INK); L.line([H(20, 37), H(66, 46), H(106, 43)], [23, 15, 4], '4a8271'); L.line([H(40, 24), H(78, 26), H(116, 26)], [10, 18, 6], '8c2a1e'); [L.line([H(56 + 13 * k, 14), H(59 + 13 * k, 27)], [6, 1], WHITE, smooth=False) for k in range(5)]; L.disc(hx + 58, hy - 24, 12, WHITE); L.disc(hx + 58, hy - 24, 13.5, INK, 1, 11); L.disc(hx + 61, hy - 23, 5, INK); L.line([H(38, -42), H(62, -40), H(84, -28)], [10, 8, 3], INK)
    for s_ in (0, 16): L.line([H(10 + s_, -46), H(-30 + s_, -88), H(-78 + s_, -104), H(-92 + s_, -132)], [15, 11, 7, 2], 'c9a558'); L.line([H(-28 + s_, -86), H(-34 + s_, -120)], [7, 1], 'c9a558')
    for k in range(9): L.line([H(-10 - 3 * k, -34 + 9 * k), H(-60 - 4 * k, -50 + 13 * k), H(-112 + 5 * k, -36 + 15 * k)], [15, 10, 1], 'b0452e' if k % 2 else 'cf7a3c')
    for s_, q in ((-1, 0), (1, 14)): L.line([H(122, 4 + q), H(150, -34 * s_ + q), H(120, -78 * s_ + 14), H(150, -104 * s_ + 20)], [6, 5, 3, 1], 'c9a558')
    for i, sg in ((8, 1), (15, -1), (24, 1)):
        p = body[i]; e = p + (30, 92 * sg); L.line([p, p + (34, 44 * sg), e], [34, 26, 17], INK); L.line([p, p + (34, 44 * sg), e], [27, 19, 11], '4a8271'); [L.line([e, e + (32 * math.cos(a), 32 * math.sin(a) * sg)], [11, 2], 'd9c48c', smooth=False) for a in (.0, .7, 1.4, 2.3)]
    hit = np.abs(L.a - Cv(1024, 512, 'e6dcc4', .12, 40).a).sum(-1) > .02; ed = ss(.25, .75, blur(np.pad(np.abs(np.gradient(L.a.mean(-1))[0]) + np.abs(np.gradient(L.a.mean(-1))[1]), 0) * 6, 1)); c.a = np.where(hit[..., None], mix(c.a, L.a, fin * ss(.86, .7, cl)), c.a); c.put(ed * (1 - fin), '5a4f44', .75); c.put(ss(.60, .74, cl) * fin, 'c9c4b4', .75)
    for k in range(5): xs = np.linspace(330 + 40 * k, 1024, 12); c.line(np.stack([xs, 440 + 17 * k + 14 * np.sin(xs / 38 + k * 1.9)], 1), 11 - k, ('6f8fa0', '4e7086', '34566e', '24435a', '1b3448')[k], .9)
    [c.disc(470 + 57 * i, 418 + 14 * math.sin(i * 2.1), 5 + 3 * (i % 3), WHITE, .9) for i in range(10)]; put('scr_ink', c)
    # ---- gold screen of the treasury: old pines, irises, river of deep blue
    c = Cv(1024, 512, 'c79a45', .1, 50); u, v = c.x % 85.3, c.y % 85.3; c.a *= (1 - .16 * np.maximum(ss(2.5, 0, u), ss(2.5, 0, v)) + .10 * (fbm(512, 1024, 12, 6, 51, 1) - .5))[..., None]; ys = 356 + 52 * np.sin(c.x / 175 + .6) + 14 * np.sin(c.x / 60); d = c.y - ys; c.put(ss(-1, 1, d) * ss(118, 112, d + 12 * np.sin(c.x / 90)), '1f3f66'); [c.line(np.stack([np.linspace(0, 1024, 26), 372 + 18 * k + 52 * np.sin(np.linspace(0, 1024, 26) / 175 + .6) + 5 * np.sin(np.linspace(0, 1024, 26) / 21 + k * 2)], 1), 2.4, 'c9a558', .9) for k in range(5)]
    pine(c, 190, 372, 390, '2c5136', '53301f', 4, 1, 1.4, 9); pine(c, 800, 400, 300, '2f5a3c', '53301f', 8, 1, -1.3, 8); r = np.random.default_rng(9)
    for i in range(30): x = 330 + 330 * r.random() + (i % 2) * 40; y = 505 - 20 * r.random(); h = 60 + 50 * r.random(); c.line([(x, y), (x + 5, y - h * .6), (x + 12 * (r.random() - .5) * 3, y - h)], [8, 7, 1], ('3f6f45', '2d5636')[i % 2]); i % 2 and [c.line([(x + 2, y - h), (x + 2 + 13 * math.cos(a), y - h - 11 * math.sin(a))], [5, 13], ('3b4c9a', '5c6cc0')[i % 4 > 1], smooth=False) for a in (.1, 1.57, 3.0)]
    cl = fbm(512, 1024, 4, 5, 55, 4); c.put(ss(.60, .62, cl) * ss(210, 120, np.abs(c.y - 90)), 'e0bd6c', .95); c.disc(560, 92, 44, 'b3311f'); crane(c, 470, 200, 74, 1, 3); crane(c, 640, 250, 56, 1, 4); put('scr_gold', c)
    # ---- umbrella paper seen from above: red, white ring, cranes and plum for the wedding
    c = Cv(512, 512, 'b02a1c', .16, 60); r = np.hypot(c.x - 256, c.y - 256); a = np.arctan2(c.y - 256, c.x - 256); fb = fbm(512, 512, 40, 40, 61, 2); c.a *= (.9 + .2 * fb)[..., None]; c.put(ss(118, 121, r) * ss(166, 163, r), 'f1e6cf'); c.put(ss(44, 40, r), '1d1714'); c.put(ss(238, 241, r), '1d1714')
    for i in range(7): q = i * .8976; x, y = 256 + 200 * math.cos(q), 256 + 200 * math.sin(q); [c.disc(x + 11 * math.cos(b + q), y + 11 * math.sin(b + q), 8.5, 'f6ead6' if i % 2 else 'e3b04a') for b in np.arange(5) * 1.2566]; c.disc(x, y, 4, 'b02a1c')
    c.a *= (1 - .22 * ss(.10, .03, np.abs(((a / (2 * math.pi) * 40) % 1) - .5)))[..., None]; put('wagasa', c)
    # ---- patched blanket: indigo scraps, sashiko stitches, one red scrap
    c = Cv(512, 512, '2c3f5e', .2, 70); r = np.random.default_rng(7); cols = ['2c3f5e', '40597c', '1e2b42', '6d7f93', '8a7a5e', '54606a', '33496b', 'a9a08a']
    for i in range(22): w, h = r.integers(80, 190, 2); x, y = r.integers(-30, 460), r.integers(-30, 460); q = lin2(cols[i % 8]); wv = .9 + .2 * np.sin(c.x * 1.7) * np.sin(c.y * 1.7); m = (c.x > x) & (c.x < x + w) & (c.y > y) & (c.y < y + h); c.a[m] = (q * wv[..., None] * (.9 + .2 * r.random()))[m]; c.put(m & ((np.minimum(np.minimum(c.x - x, x + w - c.x), np.minimum(c.y - y, y + h - c.y)) - 7) ** 2 < 2) & (((c.x + c.y) // 6) % 2 == 0), 'e6dfcc', .95); k = i % 4; st = [(c.x % 14 < 1.8) & (c.y % 8 < 5), (c.y % 14 < 1.8) & (c.x % 8 < 5), ((c.x + c.y) % 18 < 1.8) & (c.x % 7 < 4), np.zeros_like(m)][k]; c.put(m & st, 'd8d2c0', .7)
    x, y = 300, 190; m = (c.x > x) & (c.x < x + 96) & (c.y > y) & (c.y < y + 84); c.a[m] = lin2('a8362a'); c.put(m & ((np.minimum(np.minimum(c.x - x, x + 96 - c.x), np.minimum(c.y - y, y + 84 - c.y)) - 7) ** 2 < 2) & (((c.x + c.y) // 6) % 2 == 0), 'f0e6d0'); put('patch', c)
    # ---- one huge character, still wet
    c = Cv(320, 512, 'f0ead9', .06, 80); c.text('寿', 18, 70, 288, INK, 91, .075, .85); r = np.random.default_rng(2); [c.disc(60 + 220 * r.random(), 40 + 420 * r.random(), 1 + 3 * r.random(), INK, .9) for _ in range(12)]; c.text('青嵐', 262, 400, 30, INK, 3, .03, .2); c.seal(277, 476, 22, '青'); put('big', c)
    c = Cv(256, 256, 'dcc9a2', .22, 81); q = np.hypot(c.x - 128, c.y - 128) / 128; c.a *= (1 - .2 * ss(.7, 1, q))[..., None]; tomoe(c, 128, 128, 86, INK, .94); c.put(ss(.2, .0, q), 'b0966c', .35); put('drum', c)
    c = Cv(256, 256, '2f6b58', .2, 82)
    for j in range(13):
        for i in range(-1, 11): cx, cy = 25.6 * i + (12.8 if j % 2 else 0), 256 - 21.3 * j; d_ = np.hypot((c.x - cx) / 1.0, (c.y - cy) / 1.15); m = ss(16, 14.8, d_) * (c.y > cy - 4); c.a = mix(c.a, lin2('2f6b58') * (.55 + .55 * np.clip(1 - d_ / 18, 0, 1))[..., None] * 1.6, m); c.put(ss(1.8, .6, np.abs(d_ - 14.4)) * (c.y > cy - 4), 'd8b04e', .95)
    put('scale', c)
    # ---- armour: lacquered lames with lacing
    for k, lace, pl in (('lame_r', 'b03322', '1c1a1e'), ('lame_b', '34568a', '2a1713'), ('lame_k', 'c99a3e', '1d1b1f')):
        c = Cv(448, 96, pl, .1, 90); p = (c.x / 16) % 1; v = c.y / 96; c.a *= (.8 + .9 * ss(.2, .02, np.abs(v - .66)) + .8 * ss(.9, .99, v))[..., None]; c.a *= (1 - .5 * ss(.42, .5, np.abs(p - .5)) * ss(.5, .6, v))[..., None]; la = ss(.37, .31, np.abs(p - .5)) * ss(.58, .54, v); tw = .72 + .38 * np.sin((v * 20 + np.abs(p - .5) * 5) * math.pi); c.a = mix(c.a, lin2(lace)[None, None] * tw[..., None], la); put(k, c)
    c = Cv(448, 64, 'c79a3e', .1, 95); u, v = c.x / 18, c.y / 18; q = np.abs(((u + v) % 1) - .5) + np.abs(((u - v) % 1) - .5); c.a *= (.5 + .65 * q)[..., None]; put('braid', c)
    # ---- fan, child's drawing
    c = Cv(256, 144, 'e8dcc0', .1, 96); hills(c, 120, 70, '4e6a80', .8, 97, foot=50); c.disc(196, 40, 17, RED); [c.line([(x, 60), (x + 9, 54), (x + 18, 60)], 2.4, INK) for x in (60, 84, 72)]; put('fan', c)
    c = Cv(192, 144, 'efe7d3', .08, 98); c.line([(20, 120), (180, 122)], 3, INK, dry=.5); c.disc(58, 52, 11, INK, 1, 8); c.line([(58, 63), (58, 100)], 6, INK); c.line([(34, 78), (82, 70)], 4, INK); c.line([(58, 98), (44, 120)], 4, INK); c.line([(58, 98), (72, 120)], 4, INK); c.line([(84, 92), (112, 44)], 4, '4a5a78'); c.disc(118, 78, 9, INK, 1, 6.5); c.line([(118, 88), (118, 106)], 5, INK); c.line([(82, 72), (118, 92)], 3, INK); c.poly([(108, 104), (128, 104), (134, 120), (102, 120)], RED); c.line([(150, 120), (148, 100), (166, 98), (168, 120)], 4, '6b5a48'); c.disc(172, 88, 7, '6b5a48'); put('kid', c)
    # ---- sheets
    for i, t in enumerate(('雪', '友', '風', '永')): c = Cv(128, 192, 'efe8d6', .08, 100 + i); c.text(t, 10, 28, 108, INK, 110 + i * 9, .055, .7); c.seal(108, 172, 14); put(f'p{i}', c)
    for i, cols_ in ((4, ('雪深山静', '一人聴風', '君未帰来')), (5, ('米十俵也', '塩五袋入', '金三両済', '油二樽也'))): c = Cv(128, 192, 'e9dfc6', .1, 120 + i); [c.text(t, 98 - (28 if i == 5 else 36) * k, 10 + 6 * (k % 2), 27 if i == 4 else 24, INK, 130 + 20 * i + k * 5, .03, .3, 1.5 if i == 4 else 1.7) for k, t in enumerate(cols_)]; put(f'p{i}', c)
    c = Cv(128, 192, 'e6dcc2', .1, 126); [c.text('正', 8 + 29 * (k % 4), 8 + 30 * (k // 4), 25, INK, 200 + k, .03, .2) for k in range(22)]; put('p6', c)
    c = Cv(128, 192, 'f0ead9', .08, 127); [c.text(t, 14 + 0 * k, 6 + 60 * k, 58, INK, 230 + k * 3, .05, .1) for k, t in enumerate('雪米父')]; [c.disc(98, 34 + 60 * k, 13, RED, .9, 10) for k in range(3)]; put('p7', c)
    # ---- labels
    for i, (t, bg, ring) in enumerate((('酒', 'd9c69c', 'b3281c'), ('米', 'dccfae', '2c3a55'), ('酢', 'd9c69c', '4d6b45'), ('塩', 'e3dcc8', '16130f'), ('祭', 'c2402a', 'f1ece0'), ('封', 'efe6cf', 'b3281c'), ('音', '6b1f33', 'f1e6cf'), ('傘', 'efe6cf', 'b3281c'))): c = Cv(128, 128, bg, .16, 140 + i); c.disc(64, 64, 58, ring, 1, 52); c.text(t, 22, 22, 84, 'f1ece0' if i in (4, 6) else INK, 150 + i * 5, .055, .2); put(f'l{i}', c)
    # ---- noren (shop curtains), one cell per house of the group
    for i, (bg, t, fg) in enumerate((('e9e2d0', '書', INK), ('6b1f33', '音', 'f1e2c4'), ('b3301f', '傘', 'f4ead4'), ('2a3a4a', '米', 'e6dcc0'), ('3d2a22', '蔵', 'd9b25a'))): c = cloth(192, 320, bg, 160 + i); c.text(t, 26, 96, 140, fg, 170 + i * 9, .06, .5); c.rect(0, 192, 0, 12, '1c1814', .8); (i == 2) and c.disc(96, 166, 84, fg, 1, 74); (i == 1) and [c.rect(0, 192, 268 + 12 * k, 272 + 12 * k, fg, .9) for k in range(3)]; (i == 0) and c.seal(150, 268, 34, '青'); put(f'n{i}', c)
    PIPS = {0: [(16, 16)], 1: [(9, 9), (23, 23)], 2: [(8, 8), (16, 16), (24, 24)], 3: [(9, 9), (23, 9), (9, 23), (23, 23)], 4: [(8, 8), (24, 8), (16, 16), (8, 24), (24, 24)], 5: [(9, 7), (23, 7), (9, 16), (23, 16), (9, 25), (23, 25)]}
    for i, p in PIPS.items(): c = Cv(32, 32, 'eee4cc', .05, 180); [c.disc(x, y, 5.5 if i == 0 else 3.2, RED if i == 0 else INK) for x, y in p]; put(f'd{i}', c)
    for i, q in enumerate(('b3281c', '24395c', '2f6b58', 'c79a3e')): c = Cv(32, 48, 'efe4c8', .05, 190); c.rect(0, 32, 0, 3, INK).rect(0, 32, 45, 48, INK).rect(0, 3, 0, 48, INK).rect(29, 32, 0, 48, INK).rect(6, 26, 30, 42, q).disc(16, 17, 8, q); put(f'c{i}', c)
    return np.clip(A, 0, 1)


def webp():
    """bytes of the atlas, painted once per version of this file"""
    import bpy, shutil
    src = open(__file__, 'rb').read(); d = os.path.join(tempfile.gettempdir(), 'yukikage_interiors_c'); os.makedirs(d, exist_ok=True); f = os.path.join(d, hashlib.md5(src).hexdigest()[:12] + '.webp')
    if not os.path.exists(f):
        a = atlas(); im = bpy.data.images.new('cloth_c', N, N, alpha=False); im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((N, N, 1))], -1).astype('f4').ravel()); im.filepath_raw = f + '.tmp'; im.file_format = 'WEBP'; im.save(filepath=f + '.tmp', quality=86); shutil.move(f + '.tmp', f); bpy.data.images.remove(im)
    return open(f, 'rb').read(), f


if __name__ == '__main__': b, f = webp(); print('[atlas]', f, len(b))
