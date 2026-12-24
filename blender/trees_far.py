"""Last LOD of the trees: LOD0 photographed from three sides (unlit colour + normals) into leaf_far / leaf_far_nrm, shown on three crossed upright cards
cut to the outline. 50 triangles and one draw call per species; the engine lights them through the normal map, so they match the near trees."""
import bpy, os, math, numpy as np
import trees_tex as T, trees_core as K
from trees_core import A, UP, pol, unit
N, GAP = 2048, 6; TEXD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'public', 'textures')
AZ = [math.radians(a) for a in (-90, -30, 30)]          # directions from which the three cards are photographed (Blender, -90 = the front)
SNOW = A([.80, .855, .93]) * 1.12                       # what the engine multiplies snow_cap with

def pack(items):
    """shelf packing at one scale for all, small trees a little finer. items: [(key, w m, h m, k)] -> scale, {key: (x, y, w, h) px}"""
    lo, hi = 2., 80.
    for _ in range(24):
        s = (lo + hi) / 2; out, x, y, sh = {}, GAP, GAP, 0
        for key, w, h, k in sorted(items, key=lambda i: -i[2] * i[3]):
            pw, ph = int(math.ceil(w * s * k)), int(math.ceil(h * s * k))
            if x + pw + GAP > N: x, y, sh = GAP, y + sh + GAP, 0
            out[key] = (x, y, pw, ph); x += pw + GAP; sh = max(sh, ph)
        if y + sh + GAP <= N and all(v[0] + v[2] <= N for v in out.values()): lo, best = s, out
        else: hi = s
    return lo, best

def build(trees):
    """trees: [(name, nodes)] with lod0, lod1, col -> the same lists with lod2 added; writes the two pictures"""
    items, frames = [], {}
    for name, nodes in trees:
        parts = nodes[0][1]; X = np.concatenate([p[0] for p in parts.values()]); lo = -.55 if name.startswith('bamboo') else -.28; X = X[X[:, 2] > lo]; H = X[:, 2].max() + .05; k = (18. / max(H, 5.)) ** .5
        for i, az in enumerate(AZ): r = np.cross(UP, pol(az)); u = X @ r; a, b = u.min() - .05, u.max() + .05; frames[(name, i)] = (r, UP, pol(az), a, lo); items.append(((name, i), b - a, H - lo, k))
    s, rect = pack(items); size = {i[0]: i[1:3] for i in items}; print(f'[far] {len(items)} views at {s:.1f} px/m')
    sc = bpy.data.scenes.new('far'); mats = {}
    def material(m, ps):
        if (m, ps) in mats: return mats[(m, ps)]
        q = bpy.data.materials.new(f'{m}_{ps}'); q.use_nodes = True; nt = q.node_tree; nt.nodes.clear(); L = nt.links.new; out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = ps; f = os.path.join(T.OUT, m + '.png'); f = f if os.path.exists(f) else os.path.join(TEXD, m + '_col.webp'); sh = em.outputs[0]
        if os.path.exists(f): tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(f, check_existing=True)
        if ps == 'col' and os.path.exists(f): mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(at.outputs[0], mx.inputs[7]); L(tx.outputs[0], mx.inputs[6]); L(mx.outputs[2], em.inputs[0])
        else: L(at.outputs[0], em.inputs[0])
        if m.startswith('leaf_'): tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .42; L(tx.outputs[1], gt.inputs[0]); L(gt.outputs[0], ms.inputs[0]); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2]); sh = ms.outputs[0]; q.surface_render_method = 'DITHERED'
        L(sh, out.inputs[0]); mats[(m, ps)] = q; return q
    obs = []
    for name, nodes in trees:
        bk = [p[0] for m, p in nodes[0][1].items() if m.startswith('bark')]; bk = bk[0][(bk[0][:, 2] > .6) & (bk[0][:, 2] < 2.2)] if bk else np.zeros((0, 3)); bole = max(.40, 1.15 * float(np.percentile(np.linalg.norm(bk[:, :2] - np.median(bk[:, :2], 0), axis=1), 60))) if len(bk) else .40; bole = bole if bole < 1.6 else .40          # the slice must hold the whole stem, or a thick one comes out hollow
        for v in range(3):
            r, u, d, a, b = frames[(name, v)]; x, y, pw, ph = rect[(name, v)]; w, h = size[(name, v)]
            for m, (P, F, UV, Nn, C, W) in nodes[0][1].items():
                g = P[F].mean(1); near = np.stack([np.abs(g @ pol(z)) for z in AZ], -1); F = F[near[:, v] <= near.min(1) + (bole if m.startswith('bark') else (9. if name.startswith('plum_camellia') else .6 if name.startswith(('cedar', 'pine')) else .32))]          # each card only shows the slice of the tree around it: together they hold the tree once, not three times
                if not len(F): continue
                Q = np.stack([(P @ r - a) / w * pw + x, (P @ u - b) / h * ph + y, (P @ d) * pw / w], -1) / N; me = bpy.data.meshes.new('far'); me.from_pydata(Q.tolist(), [], F.tolist()); ix = F.ravel(); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', UV[ix].astype(np.float32).ravel())
                n = np.stack([Nn @ r, Nn @ u, Nn @ d], -1); n[:, 2] = np.abs(n[:, 2]) * .85 + .15; n = unit(n) * .5 + .5; c = np.clip(C, 0, 1) * (SNOW if m == 'snow_cap' else 1.)
                for nm, val in (('col', c), ('nrm', n)): ca = me.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT'); q = np.ones((len(P), 4), np.float32); q[:, :3] = val; ca.data.foreach_set('color', q.ravel())
                me.materials.append(material(m, 'col')); ob = bpy.data.objects.new('far', me); sc.collection.objects.link(ob); obs.append((ob, m))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1; cam.location = (.5, .5, 5); cam.data.clip_end = 20; sc.collection.objects.link(cam); sc.camera = cam; rd = sc.render; rd.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; rd.film_transparent = True; rd.resolution_x = rd.resolution_y = N; rd.filter_size = 1.; w = bpy.data.worlds.new('far'); w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = 0; sc.world = w
    rd.image_settings.file_format = 'OPEN_EXR'; rd.image_settings.color_mode = 'RGBA'; rd.image_settings.color_depth = '32'; px = {}
    for ps in ('col', 'nrm'):
        for ob, m in obs: ob.data.materials[0] = material(m, ps)
        f = os.path.join(T.OUT, f'_far_{ps}_{os.getpid()}.exr'); rd.filepath = f; bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(f); q = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(q); px[ps] = q.reshape(N, N, 4); bpy.data.images.remove(im); os.remove(f)
    bpy.data.scenes.remove(sc); al = np.clip(px['col'][..., 3], 0, 1); out = {}
    for ps in px: q = px[ps]; rgb = q[..., :3] / np.maximum(q[..., 3:], 1e-3); out[ps] = T.bleed(rgb, (al > .3) * al)
    alpha = np.clip(al * 1.35, 0, 1)
    for ps, nm in (('col', 'leaf_far'), ('nrm', 'leaf_far_nrm')):
        q = np.ones((N, N, 4), np.float32); q[..., :3] = T.lin2s(np.clip(out[ps], .004, .92)) if ps == 'col' else unit(out[ps] * 2 - 1) * .5 + .5; q[..., 3] = alpha if ps == 'col' else 1; im = bpy.data.images.new(nm, N, N, alpha=True); im.pixels.foreach_set(q.ravel()); im.file_format = 'PNG'; im.filepath_raw = os.path.join(T.OUT, nm + '.png'); im.save()
    res = []
    for name, nodes in trees:
        B = K.Buf(); parts = nodes[0][1]; X = np.concatenate([p[0] for p in parts.values()]); H = X[:, 2].max(); wmax = np.concatenate([p[5] for p in parts.values()]).max(); wd = lambda z: np.clip(.4 * wmax * (z / H) ** 1.5, 0, 1)
        for v in range(3):
            r, u, d, a, b = frames[(name, v)]; x, y, pw, ph = rect[(name, v)]; w, h = size[(name, v)]; m = al[y:y + ph, x:x + pw] > .25; rows = 7; Lx, Rx = [], []
            for i in range(rows + 1):
                k = m[max(0, int((i - 1) / rows * ph)):max(2, int(math.ceil((i + 1) / rows * ph)))].any(0).nonzero()[0]; Lx.append(max(0, k[0] - 2) if len(k) else pw / 2); Rx.append(min(pw, k[-1] + 3) if len(k) else pw / 2 + 1)
            t = np.arange(rows + 1) / rows; Lx, Rx = A(Lx, float), A(Rx, float); P = np.vstack([r * (a + q / pw * w)[:, None] + UP * (b + t * h)[:, None] for q in (Lx, Rx)]); uv = np.vstack([np.stack([(x + q) / N, (y + t * ph) / N], -1) for q in (Lx, Rx)]); k = rows + 1
            B.add(P, [f for i in range(rows) for f in ((i, k + i, k + i + 1), (i, k + i + 1, i + 1))], uv, np.tile(unit(A(d, float) + UP * .45), (2 * k, 1)), np.ones((2 * k, 3)), wd(np.maximum(P[:, 2], 0)))
        n = 8; th = (np.arange(n) + .5) / n * 2 * math.pi; Y = X[X[:, 2] > np.percentile(X[:, 2], 30)]; c = (np.percentile(Y[:, :2], 4, 0) + np.percentile(Y[:, :2], 96, 0)) / 2; e = (np.percentile(Y[:, :2], 96, 0) - np.percentile(Y[:, :2], 4, 0)) / 2; P = np.stack([c[0] + np.cos(th) * e[0], c[1] + np.sin(th) * e[1], np.full(n, np.percentile(X[:, 2], 70))], -1)
        B.add(P, [(0, i, i + 1) for i in range(1, n - 1)], np.full((n, 2), 1.5 / N), np.tile(UP, (n, 1)), np.ones((n, 3)), np.zeros(n))          # a lid on empty texels: never drawn, but the engine's map of the canopies (weather.js) is taken from above without the pictures
        res.append((name, [nodes[0], nodes[1], (name + '_lod2', {'leaf_far': B.get()}), nodes[2]]))
    return res
