"""Atlas of plants.glb (leaf_plants, 2048 px, 4 x 4 cells of 512 px): azalea sprigs and snowy twigs modelled in 3D and rendered under a soft dome, plus front views of the
near models (grass, reeds, flowers...) that serve as their far cards. Called by plants.py (-- tex). Reuses the drawing helpers of trees_tex.py."""
import bpy, os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'plants_tex'); N = 2048
sys.path.insert(0, HERE); import trees_tex as T
A = np.array; hx = T.hx; lerp = T.lerp; CELL = .5
CELLS = 'azalea0 azalea1 azalea2 azalea3 twig0 twig1 twig2 leafy grass_a grass_b reeds_a flower_violet_a flower_red_a berries_a fern_a white'.split()
def rect(name, m=.004): k = CELLS.index(name); x, y = (k % 4) / 4, (k // 4) / 4; return x + m, y + m, x + .25 - m, y + .25 - m          # u0 v0 u1 v1, v up
def uv(name, u, v): a, b, c, d = rect(name); return np.stack([a + (c - a) * np.asarray(u, float), b + (d - b) * np.asarray(v, float)], -1)
class Lim(T.Lim):
    def __init__(s, x, y, m=.010): s.a = A([x + m, y + m]); s.b = A([x + CELL - m, y + CELL - m])

LEAF = [hx(c) for c in ('2f4a38', '385440', '446048', '53694a', '33503f', '5c6446')]; BRONZE = [hx(c) for c in ('5f4038', '6a4a3a', '54443c')]
def oval(S, p, a, L, W, z, col, rng, lift=.3):
    """small leathery leaf: folded along a pale midrib, tip slightly down"""
    d, n = A([math.cos(a), math.sin(a)]), A([-math.sin(a), math.cos(a)]); V, C, F = [], [], []; pr = (.12, .72, 1., .82, .04)
    for i, w in enumerate(pr):
        t = i / 4; q = A(p) + d * L * t; zz = z + lift * L * math.sin(t * 2.6)
        for k in (-1, 0, 1): V.append((*(q + n * W * w * k), zz + (0 if k else -.10 * W) + abs(k) * .12 * W)); C.append(col * (1.5 if k == 0 else lerp(.70, 1.15, t) * (1.08 if k > 0 else .9)))
    for i in range(4):
        for j in (0, 1): b = 3 * i + j; F.append((b, b + 1, b + 4, b + 3))
    S.add(V, F, C)
def rosette(S, lim, p, a, r, z, rng, col, snow):
    n = rng.integers(6, 9)
    for ring, (k, rr, dz) in enumerate(((n, 1., 0), (n - 2, .66, .012))):
        for i in range(k):
            aa = a + (i + .5 * ring) / k * 6.283 + rng.uniform(-.2, .2); L = r * rr * rng.uniform(.85, 1.1)
            if lim.ok(A(p) + A([math.cos(aa), math.sin(aa)]) * L * 1.02): oval(S, p, aa, L, L * .25, z + dz + rng.uniform(0, .006), col * rng.uniform(.75, 1.2) * (1. if ring else .82), rng)
    if snow > rng.random():
        m = r * lerp(.45, .85, min(1, snow)); q = A(p) + A([0, r * .22])
        for j in range(rng.integers(3, 6)):
            c = q + A([rng.uniform(-.7, .7), rng.uniform(-.35, .4)]) * m * .8; s = m * rng.uniform(.42, .8)
            if lim.ok(c + s) and lim.ok(c - s): T.blob(S, A([*c, z + .035 + rng.uniform(0, .01)]), s, s * .72, s * .6, rng.uniform(-.3, .3), rng)
def azalea(S, x, y, rng, snow):
    lim = Lim(x, y); root = A([x + .25, y + .012]); tips = []
    for i in range(11):
        a = math.pi / 2 + lerp(-.92, .92, i / 10) + rng.uniform(-.08, .08); L = rng.uniform(.26, .42) * (1 - .22 * abs(i - 5) / 5); c = T.path_fit(lim, root, a, L, rng.uniform(-.25, .25), 8, .06, rng)
        if c is None: continue
        T.stem(S, c, .0050, .0026, 0, *T.TW); tips += [(c[-1], a, 1.)] + [(c[j] + rng.uniform(-.045, .045, 2), a, kk) for j, kk in ((6, .93), (5, .86), (4, .78), (3, .70), (2, .62))]
    tips.sort(key=lambda t: t[2])
    for p, a, k in tips:
        r = rng.uniform(.044, .060); p = np.clip(p, lim.a + r, lim.b - r) if k == 1. else p; col = BRONZE[rng.integers(3)] if rng.random() < .07 else LEAF[rng.integers(6)]
        rosette(S, lim, p, a, r, .02 + k * .05 + rng.uniform(0, .02), rng, col * lerp(.62, 1.1, (k - .6) / .4), snow * k)
def twig(S, x, y, rng, snow=1.):
    """fine upright twigs with snow resting on them"""
    lim = Lim(x, y); out = []; col = hx('2a1c18'), hx('75543f')
    def grow(p, a, L, w, d):
        c = T.path_fit(lim, p, a, L, rng.uniform(-.35, .35), max(5, int(L / .02)), .13, rng)
        if c is None: return
        T.stem(S, c, w, max(w * .62, .0019), .004 + .003 * d, *col); out.append((c, d))
        if d > 3: return
        for i, t in enumerate((.42, .7, 1., 1.) if d < 2 else (.55, 1.)):
            q, a1 = T.at(c, t); s = 1 if (i + d) % 2 else -1; b = a1 + s * rng.uniform(.28, .75); grow(q, lerp(b, math.pi / 2, .18), L * rng.uniform(.50, .76), max(w * .62, .0019), d + 1)
    for k in range(3): grow(A([x + .25 + .02 * (k - 1), y + .012]), math.pi / 2 + (k - 1) * .38 + rng.uniform(-.1, .1), rng.uniform(.13, .18), .0058, 0)
    for c, d in out:
        T.snow_line(S, c + A([0, .003]), lerp(.0095, .0060, d / 4), lerp(.0068, .0042, d / 4), rng, lerp(.52, .28, d / 4) * snow, .02, .8)
        if d in (1, 2) and rng.random() < .30: r = rng.uniform(.011, .018); q = c[0] + A([0, r * .35]); lim.ok(q + r) and lim.ok(q - r) and T.blob(S, A([*q, .05]), r, r * .65, r * .6, rng.uniform(-.3, .3), rng)
def leafy(S, x, y, rng):
    """opaque: the shaded inside of a clipped bush"""
    S.add([(x, y, -.25), (x + .5, y, -.25), (x + .5, y + .5, -.25), (x, y + .5, -.25)], [(0, 1, 2, 3)], hx('16261f')); lim = Lim(x, y, .001)
    for i in range(330): p = A([x, y]) + rng.uniform(.02, .48, 2); rosette(S, lim, p, rng.uniform(0, 6), rng.uniform(.040, .056), -.22 + i * .0004, rng, LEAF[rng.integers(6)] * rng.uniform(.45, .85), 0)
def view(S, x, y, soup):
    """orthographic front view of a model (x right, z up). soup: P, F, C, half width, height"""
    P, F, C, hw, h = soup; k = min((CELL - .016) / (2 * hw), (CELL - .016) / h); S.add(np.stack([x + CELL / 2 + P[:, 0] * k, y + .006 + P[:, 2] * k, -P[:, 1] * k * .9 - .3], -1), F.tolist(), C); return (CELL - .016) / k

def build(views, seed=7):
    """views: {cell: soup}; writes plants_tex/leaf_plants.png and the alpha used to cut the cards"""
    os.makedirs(OUT, exist_ok=True); S = T.Soup(); T.CUR[0] = None
    for k, n in enumerate(CELLS):
        x, y = (k % 4) * CELL, (k // 4) * CELL; r = np.random.default_rng(seed * 100 + k)
        if n.startswith('azalea'): azalea(S, x, y, r, (.12, .35, .8, 1.15)[k])
        elif n.startswith('twig'): twig(S, x, y, r)
        elif n == 'leafy': leafy(S, x, y, r)
        elif n in views: view(S, x, y, views[n])
    sc = bpy.data.scenes.new('atlas'); me = bpy.data.meshes.new('atlas'); V = np.vstack(S.v); me.from_pydata(V.tolist(), [], S.f); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(V), 4), np.float32); c[:, :3] = np.vstack(S.c); ca.data.foreach_set('color', c.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); print('[atlas] plants', len(me.polygons), 'faces')
    ob = bpy.data.objects.new('atlas', me); sc.collection.objects.link(ob); m = bpy.data.materials.new('atlas'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; df = nt.nodes.new('ShaderNodeBsdfDiffuse'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(vc.outputs[0], df.inputs[0]); nt.links.new(df.outputs[0], o.inputs[0]); me.materials.append(m)
    w = bpy.data.worlds.new('atlas'); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.94, .97, 1, 1); bg.inputs[1].default_value = .85; sc.world = w
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 1.0; s.data.angle = .6; s.rotation_euler = (math.radians(-48), 0, 0); sc.collection.objects.link(s)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2; cam.location = (1, 1, 5); sc.collection.objects.link(cam); sc.camera = cam; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2; r.film_transparent = True; r.resolution_x = r.resolution_y = N; r.filter_size = 1.1
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; sc.view_settings.view_transform = 'Standard'; p = os.path.join(OUT, '_raw.png'); r.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name)
    im = bpy.data.images.load(p); px = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(N, N, 4); bpy.data.images.remove(im); os.remove(p); bpy.data.scenes.remove(sc)
    a = px[..., 3]; rgb = T.bleed(px[..., :3], (a > .6) * a); al = np.clip((a - .42) * 1.6 + .5, 0, 1) * (a > .02); q = N // 4
    def block(n): k = CELLS.index(n); return slice(k // 4 * q, (k // 4 + 1) * q), slice(k % 4 * q, (k % 4 + 1) * q)
    for n in views: k = block(n); al[k] = np.clip((a[k] - .5) * 1.5 + .42, 0, 1) * (a[k] > .05); rgb[k] = np.minimum(rgb[k] * 1.25, 1)
    al[block('leafy')] = 1; al[block('white')] = 1; rgb = np.clip(rgb, .004, .94); rgb[block('white')] = 1
    out = np.ones((N, N, 4), np.float32); out[..., :3] = T.lin2s(rgb); out[..., 3] = al; im = bpy.data.images.new('leaf_plants', N, N, alpha=True); im.pixels.foreach_set(out.ravel()); im.file_format = 'PNG'; im.filepath_raw = os.path.join(OUT, 'leaf_plants.png'); im.save(); print('[atlas] coverage', round(float((al > .5).mean()), 3))
def webp(q=90):
    import tempfile; sc = bpy.context.scene; im = bpy.data.images.load(os.path.join(OUT, 'leaf_plants.png')); st = sc.render.image_settings; st.file_format = 'WEBP'; st.color_mode = 'RGBA'; st.quality = q; sc.view_settings.view_transform = 'Standard'; f = os.path.join(tempfile.gettempdir(), 'leaf_plants_yk.webp'); im.save_render(f, scene=sc); b = open(f, 'rb').read(); os.remove(f); print(f'[texture] {len(b) // 1024} KB'); return b
