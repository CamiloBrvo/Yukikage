"""Tools of the hero on top of human_lib: cloth simulation on grids, detail transferred from the simulated grid to the light mesh as a normal map, torn edges in the alpha channel,
painters that return colour + height + roughness + metal + alpha, two atlases with normal and ORM maps, export with tangents.

A v2 painter is a function paint(q) decorated with @v2. q has P N st (as in human_lib) and, for parts made by grid(): r, c = position in the grid 0..1 (rows, columns), cav = fold cavity (-1 deep .. +1 ridge).
It returns an sRGB array or a dict: col, h (height, metres), rough, metal, ao, a (alpha)."""
import bpy, hashlib, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H, common as C
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, noise, fbm
DRAFT = float(os.environ.get('DRAFT', 1)); CACHE = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'yk_cloth'); os.makedirs(CACHE, exist_ok=True)      # settled cloth is kept between runs, keyed by its inputs


def v2(f): f.v2 = True; return f


class Q:
    def __init__(s, **k): s.__dict__.update(k)


# ---------------------------------------------------------------- simulation
def _ob(name, P, F_):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(P).tolist(), [], np.asarray(F_).tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def quads(R, K, closed):
    c = K if closed else K - 1; r, j = (a.ravel() for a in np.meshgrid(np.arange(R - 1), np.arange(c), indexing='ij')); k = (j + 1) % K; return np.stack([r * K + j, r * K + k, (r + 1) * K + k, (r + 1) * K + j], 1)


def field_mesh(f, lo, hi, h):
    P, T = H.surface_nets(f, *[H.axis(a, b, h) for a, b in zip(lo, hi)], band=h * 6); return P, T


def simulate(G, pin, colliders, closed=False, frames=40, grow=0., mass=.25, tension=12., bend=.35, damp=6., air=2., selfc=False, gap=.004, gravity=9.8, quality=6, extra=None, shear=4., cut=None):
    """G: rows x cols x 3 start shape (also the rest shape, enlarged by `grow`). pin: rows x cols, 0..1. colliders: [(P, T)]. Returns the settled grid. extra: (faces) quads added to the topology. cut: (rows - 1) x (cols - 1), True where the cloth is slit"""
    key = hashlib.md5(b''.join(np.ascontiguousarray(np.round(np.asarray(x, float), 5)).tobytes() for x in [G, pin] + [q for c in colliders for q in c]) + repr((closed, frames, grow, mass, tension, bend, damp, air, selfc, gap, gravity, quality, shear) + (() if cut is None else (np.flatnonzero(cut).tolist(),))).encode()).hexdigest()[:16]; cf = os.path.join(CACHE, key + '.npy')
    if os.path.exists(cf): return np.load(cf)
    t0 = time.time(); sc = bpy.context.scene; R, K = G.shape[:2]; f = quads(R, K, closed); f = f if cut is None else f[~np.asarray(cut).ravel()]; f = f if extra is None else np.vstack([f, extra]); o = _ob('_cloth', G.reshape(-1, 3), f); g = o.vertex_groups.new(name='pin'); pin = np.asarray(pin, float).ravel()
    for lv in np.unique(np.round(pin, 2)):
        if lv > 0: g.add(np.flatnonzero(np.abs(np.round(pin, 2) - lv) < 1e-6).tolist(), float(lv), 'REPLACE')
    cols = []
    for P, T in colliders: c = _ob('_col', P, T); m = c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = gap; c.collision.thickness_inner = .02; c.collision.cloth_friction = 12; c.collision.damping = .6; c.collision.use_culling = False; cols.append(c)
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.air_damping = air; s.tension_stiffness = s.compression_stiffness = tension; s.shear_stiffness = shear; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = damp; s.bending_damping = .5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.shrink_min = s.shrink_max = -grow
    k = m.collision_settings; k.use_collision = True; k.collision_quality = 3; k.distance_min = gap; k.use_self_collision = selfc; k.self_distance_min = gap * .8; k.self_friction = 3
    keep = tuple(sc.gravity); sc.gravity = (0, 0, -gravity); sc.frame_start, sc.frame_end = 1, frames; m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for i in range(1, frames + 1): sc.frame_set(i)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; out = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', out); sc.gravity = keep; sc.frame_set(1)
    for b in [o] + cols: me = b.data; bpy.data.objects.remove(b); bpy.data.meshes.remove(me)
    out = out.reshape(R, K, 3).astype(float); print(f'    [sim] {R}x{K} {time.time() - t0:.1f}s, moved {np.linalg.norm(out - G, axis=2).mean():.3f} m, longest edge {np.linalg.norm(np.diff(out, axis=0), axis=2).max():.3f}', flush=True); np.save(cf, out); return out


def smooth(G, it, closed=False, keep=None):
    S = H.smooth_grid(G, it, closed); return S if keep is None else S + (G - S) * keep[..., None]


# ---------------------------------------------------------------- light grid part with the detail of a dense one
def pick(n, k, ends=True):
    """k indices spread over 0..n-1"""
    return np.unique(np.round(np.linspace(0, n - 1, k)).astype(int)) if ends else np.unique(np.round(np.arange(k) * n / k).astype(int))


def grid(G, mat, paint, rows, cols, closed=False, low=None, cav=1., cavw=2, soft=0., **kw):
    """G dense grid -> Part with rows x cols vertices (counts or index arrays), its smooth normals and fold cavity are sampled by the painter / the normal map. low: other positions for the light mesh. soft: 0..1, the shading of the large folds is turned towards the calm surface, against stripes of rim light"""
    R, K = G.shape[:2]; ri = pick(R, rows) if np.isscalar(rows) else np.asarray(rows); ci = pick(K, cols, not closed) if np.isscalar(cols) else np.asarray(cols); L = (G if low is None else low)[ri][:, ci]; p = H.sheet(L, mat, paint, closed=closed, **kw)
    us = kw.get('uvscale', 1.); W = np.concatenate([L, L[:, :1]], 1) if closed else L; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=1), axis=2).mean(0))] * us; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=2).mean(1))] * us; N = H._grid_normals(G, closed)
    X = p.P[p.T[~p.skip]]; fn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ct = X.mean(1); n0 = N[ri][:, ci].reshape(-1, 3); k = np.argmin(((ct[::7, None] - L.reshape(1, -1, 3)) ** 2).sum(-1), 1); N = N if (n0[k] * fn[::7]).sum() > 0 else -N
    A, B = G, G                                                                                              # cavity: how far the surface sits above / below its own smoothed version
    for _ in range(cavw): B = H.smooth_grid(B, 5, closed)
    cv = np.clip(((A - B) * N).sum(-1) / .0035 * cav, -1, 1); N = _calm(G, N, soft, closed) if soft else N; p.hi = (u, v, np.asarray(ri, float), np.r_[ci, K].astype(float) if closed else np.asarray(ci, float), N, cv, closed, R, K); return p


def _calm(G, N, k, closed):
    B = G
    for _ in range(12): B = H.smooth_grid(B, 6, closed)
    M = H._grid_normals(B, closed); M = M * np.where((M * N).sum(-1, keepdims=True) < 0, -1, 1); return unit(N * (1 - k) + M * k)


def _sample(A, r, c, closed):
    R, K = A.shape[:2]; r0 = np.clip(np.floor(r).astype(int), 0, R - 2); c0 = np.floor(c).astype(int); c0 = c0 % K if closed else np.clip(c0, 0, K - 2); c1 = (c0 + 1) % K; a, b = r - r0, c - np.floor(c) if closed else c - c0; sh = (slice(None),) + (None,) * (A.ndim - 2); a, b = a[sh], b[sh]; return (A[r0, c0] * (1 - a) + A[r0 + 1, c0] * a) * (1 - b) + (A[r0, c1] * (1 - a) + A[r0 + 1, c1] * a) * b


# ---------------------------------------------------------------- painting helpers
def lines(x, pitch, w): f = np.abs((x / pitch) % 1 - .5) * pitch; return ss(w, w * .4, f)                              # thin lines every pitch metres
def rug(x, f, seed, o=3): return fbm(np.stack([x * f, x * 0 + seed * 3.7, x * 0], 1), 1, seed, o)                      # 1D noise


def fray(e, along, amp=.012, big=0., f=26, seed=1, thread=.0016, fringe=.010, bigf=7.):
    """alpha of a torn border. e: distance from the border (m), along: coordinate along it (m). big: depth of large V-shaped rips"""
    j = amp * (.5 + .5 * rug(along, f, seed)) + amp * .6 * np.abs(rug(along, f * 4, seed + 1)); r = 1 - np.abs(rug(along, bigf, seed + 2, 2)) * 5.; j = j + big * np.clip(r, 0, 1) ** 1.3 * (.6 + .4 * np.sign(rug(along, bigf * .37, seed + 5, 1)))
    th = np.sin(along * TAU / thread + 3 * rug(along + .05 * e, 40, seed + 3)) > .15; ln = fringe * np.clip(.35 + .9 * rug(along, 210, seed + 4, 1) + 1.1 * rug(along, 23, seed + 6, 2), 0, 1.3); return np.where(e > j, 1., np.where(th & (e > j - ln), 1., 0.)), e - j


def weave(st, pitch=.0032, amp=.00007):
    u, v = st.T; return amp * (np.sin(u * TAU / pitch) * np.sin(v * TAU / pitch) + .5 * noise(np.stack([u * 1100, v * 90, u * 0], 1), 1, 2) + .5 * noise(np.stack([u * 90, v * 1100, u * 0], 1), 1, 4))


# ---------------------------------------------------------------- atlases
DEF = {'skin': (.58, 0), 'hair': (.42, 0), 'cloth': (.88, 0)}
def _raster(p, uv, size):
    Is, Bs, Fs = [], [], []; tri = np.flatnonzero(~p.skip); lo = np.clip(np.floor(uv.min(1) - 1).astype(int), 0, size - 1); hi = np.clip(np.ceil(uv.max(1) + 1).astype(int), 0, size - 1)
    for i in tri:
        a, b, c = uv[i]; gx, gy = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1), np.arange(lo[i, 1], hi[i, 1] + 1)); px, py = gx.ravel() + .5, gy.ravel() + .5; det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9: continue
        l1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / det; l2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / det; e = 1.2 / math.sqrt(abs(det)); k = (l1 > -e) & (l2 > -e) & (l1 + l2 < 1 + e)
        if k.any(): l1, l2 = l1[k], l2[k]; Is.append(gy.ravel()[k] * size + gx.ravel()[k]); Bs.append(np.stack([1 - l1 - l2, l1, l2], 1)); Fs.append(np.full(k.sum(), i))
    if not Is: return None
    I, B, T = np.concatenate(Is), np.concatenate(Bs), np.concatenate(Fs); o = np.argsort(np.minimum(B.min(1), 0), kind='stable')[::-1]; I, B, T = I[o], B[o], T[o]; u, k = np.unique(I, return_index=True); return u, B[k].astype(F), T[k]


def pack(parts, size, pad=4):
    """skyline packing, one rectangle per island, tallest first: fills far more of the sheet than shelves, so every part gets more texels. Same result as human_lib.pack"""
    I = {}
    for p in parts:
        if p.shared or not H.own(p.mat): continue
        s = p.ST.reshape(-1, 2); lo, hi = s.min(0), s.max(0); q = I.get(p.isl); I[p.isl] = (np.minimum(lo, q[0]), np.maximum(hi, q[1]), p.dens) if q else (lo, hi, p.dens)
    def fit(k, key):
        sky = np.zeros(size, int); o = {}
        for n, lo, (w, h), sc in sorted(((n, lo, np.ceil((hi - lo) * d * k).astype(int) + 2 * pad, d * k) for n, (lo, hi, d) in I.items()), key=key):
            if w > size or h > size: return None
            xs = np.unique(np.r_[0, np.flatnonzero(np.diff(sky)) + 1, np.clip(np.flatnonzero(np.diff(sky)) + 1 - w, 0, None)]); xs = xs[xs + w <= size]; tops = np.array([sky[x:x + w].max() for x in xs]); waste = np.array([(t - sky[x:x + w]).sum() / w for x, t in zip(xs, tops)]); i = np.argmin(tops + .6 * waste); x, y = int(xs[i]), int(tops[i])
            if y + h > size: return None
            sky[x:x + w] = y + h; o[n] = (x + pad, y + pad, sc, lo, w, h)
        return o
    best = (0, None)
    for key in (lambda r: -r[2][1], lambda r: -r[2][0] * r[2][1], lambda r: -max(r[2]), lambda r: -r[2][0]):
        a, b = 100., 6000.
        for _ in range(18): m = (a + b) / 2; o = fit(m, key); a, b, best = (m, b, max(best, (m, o), key=lambda q: q[0])) if o else (a, m, best)
    print(f'[atlas] {len(I)} islands {best[0]:.0f} px/m'); return best[1]


def atlas(parts, size, name):
    """paints the parts into one atlas; returns images {col (RGBA), nrm, orm}"""
    size = int(size * DRAFT); O = pack(parts, size); n = size * size; col = np.zeros((n, 4), F); nt = np.zeros((n, 2), F); hh = np.zeros(n, F); orm = np.tile(np.array([1, .85, 0], F), (n, 1)); done = np.zeros(n, np.int32); scl = np.zeros(n, F)
    for ip_, p in enumerate(parts):
        x, y, sc, lo, *_ = O[p.isl]; uv = (p.ST - lo) * sc + V(x, y); p.UV = uv / size
        if p.shared: continue
        N = H.corner_normals(p); X = p.P[p.T]; q = _raster(p, uv, size)
        if q is None: continue
        u, B, Fi = q; ip = lambda A: (A[Fi] * B[..., None]).sum(1); PP, NN, ST = ip(X), unit(ip(N)), ip(p.ST); mx = np.maximum(p.ST.reshape(-1, 2).max(0), 1e-9); a = Q(P=PP, N=NN, st=ST, r=ST[:, 1] / mx[1], c=ST[:, 0] / mx[0], cav=np.zeros(len(u)), sc=sc)
        if hasattr(p, 'hi'):
            uu, vv, ri, ci, hn, cv, closed, R, K = p.hi; c = np.interp(ST[:, 0], uu, ci); r = np.interp(ST[:, 1], vv, ri); a.cav = _sample(cv, r, c, closed); a.r, a.c = r / (R - 1), c / (K if closed else K - 1); nh = unit(_sample(hn, r, c, closed))
            d1, d2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; s1, s2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; det = s1[:, 0] * s2[:, 1] - s2[:, 0] * s1[:, 1]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]; T = ((d1 * s2[:, 1:] - d2 * s1[:, 1:]) / det)[Fi]; Bt = ((d2 * s1[:, :1] - d1 * s2[:, :1]) / det)[Fi]
            T = unit(T - NN * (T * NN).sum(1, keepdims=True)); Bs = np.cross(NN, T); Bs *= np.sign((Bs * Bt).sum(1, keepdims=True)); z = np.maximum((nh * NN).sum(1), .3); nt[u, 0] = (nh * T).sum(1) / z; nt[u, 1] = (nh * Bs).sum(1) / z
        a.P = a.P.astype(np.float64); o = p.paint(a) if getattr(p.paint, 'v2', False) else p.paint(PP, NN, ST) if callable(p.paint) else np.broadcast_to(np.asarray(p.paint, float), (len(u), 3)); o = o if isinstance(o, dict) else dict(col=o); ro, me = DEF[p.mat.split('_')[0]]
        col[u, :3] = o['col']; col[u, 3] = o.get('a', 1.); hh[u] = o.get('h', 0.); orm[u] = np.stack(np.broadcast_arrays(np.clip(o.get('ao', 1.), 0, 1), np.clip(o.get('rough', ro), .05, 1), np.clip(o.get('metal', me), 0, 1), np.zeros(len(u)))[:3], 1); done[u] = ip_ + 1; scl[u] = sc
    D = done.reshape(size, size); Hh = hh.reshape(size, size); g = []                                       # slopes of the painted height, inside each island only
    for ax in (1, 0): a, b = np.roll(Hh, -1, ax), np.roll(Hh, 1, ax); ka, kb = np.roll(D, -1, ax) == D, np.roll(D, 1, ax) == D; g.append((np.where(ka, a, Hh) - np.where(kb, b, Hh)) / np.maximum(ka.astype(F) + kb, 1))
    nx, ny = nt[:, 0] - g[0].ravel() * scl, nt[:, 1] - g[1].ravel() * scl; l = np.sqrt(nx * nx + ny * ny + 1); nrm = np.stack([nx / l, ny / l, 1 / l], 1) * .5 + .5; ok = (done > 0).reshape(size, size); M = np.concatenate([col, nrm, orm], 1).reshape(size, size, -1); print(f'  [atlas] {name} {size}: {ok.mean() * 100:.0f} % used')
    for _ in range(6):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(ok, s, ax); m = r & ~ok; M[m] = np.roll(M, s, ax)[m]; ok |= m
    M[~ok] = [*M[ok][:, :3].mean(0), 1, .5, .5, 1, 1, .85, 0]; return {k: _image(f'{name}_{k}', v, k != 'col') for k, v in (('col', M[..., :4]), ('nrm', M[..., 4:7]), ('orm', _half(M[..., 7:10])))}


def _half(A): return (A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]) / 4
def _image(name, A, data):
    h, w = A.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=A.shape[2] == 4); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; px = np.ones((h, w, 4), F); px[..., :A.shape[2]] = np.clip(A, 0, 1); im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im


def material(name, im, alpha=False, double=True):
    """standard glTF set: base colour (+ alpha mask), normal, occlusion-roughness-metal"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = not double; nt = m.node_tree; L = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = {}
    for k, i in im.items(): t[k] = nt.nodes.new('ShaderNodeTexImage'); t[k].image = i
    L(t['col'].outputs['Color'], b.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); L(t['nrm'].outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], b.inputs['Normal']); s = nt.nodes.new('ShaderNodeSeparateColor'); L(t['orm'].outputs['Color'], s.inputs['Color']); L(s.outputs['Green'], b.inputs['Roughness']); L(s.outputs['Blue'], b.inputs['Metallic'])
    if alpha: g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; L(t['col'].outputs['Alpha'], g.inputs[0]); L(g.outputs[0], b.inputs['Alpha'])
    ng = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not ng.interface.items_tree: ng.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    q = nt.nodes.new('ShaderNodeGroup'); q.node_tree = ng; L(s.outputs['Red'], q.inputs['Occlusion']); return m


def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive: c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_skins=True, export_attributes=True, export_extras=True, export_lights=False, export_cameras=False, export_vertex_color='NAME', export_vertex_color_name='Color', export_image_format='WEBP', export_image_quality=82, export_tangents=True, export_influence_nb=4); print(f'[export] {path} {os.path.getsize(path) / 1e6:.2f} MB')


def preview_materials():
    """COLOR_0 on every material and the shared textures, for previews made from the scene (never before an export)"""
    C.textured_preview()
    for m in bpy.data.materials:
        if m.name in C.SHARED or m.name in C.GLOW or not m.node_tree: continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b is None: continue
        s = b.inputs['Base Color']; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; nt.links.new(v.outputs['Color'], x.inputs['B'])
        if s.is_linked: nt.links.new(s.links[0].from_socket, x.inputs['A'])
        else: x.inputs['A'].default_value = s.default_value
        nt.links.new(x.outputs['Result'], s)
