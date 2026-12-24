"""Rock, ice and snow of the mountains -> public/models/rocks.glb   (kit: rocks_sdf, rocks_form, rocks_look, rocks_bake, rocks_snow, rocks_ice)
Every rock is sculpted as a volume (joint blocks, columns or core stones), covered with snow, reduced to 2-3 LODs, and its skin (normals, occlusion, seams, wash,
rust, lichen, moss) is baked into one of two shared atlases (2048 x 2048 each). The names in rocks_tint.SKIN wear a tiling close range face at LOD0 (rocks_faces.py) and use the atlas from LOD1 on. The GLB is packed by tools/rocks-pack.mjs.
Run: Blender -b --factory-startup -P blender/rocks.py -- only=rock_a,cliff_a      sculpts are cached in $TMPDIR/yukikage_rocks2
     Blender -b --factory-startup -P blender/rocks.py -- pack [out=<file.glb>]    writes the GLB from the cache (default public/models/rocks.glb)
     without arguments: everything, then pack"""
import os, sys, math, tempfile, time, json, subprocess; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
from rocks_sdf import *; from rocks_form import *; from rocks_snow import *; from rocks_extra import icicles, collar
import rocks_look as LK, rocks_bake as BK, rocks_tint as TI
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OPT = dict(a.split('=', 1) for a in ARGS if '=' in a); CACHE = os.environ.get('ROCKS_CACHE') or os.path.join(tempfile.gettempdir(), 'yukikage_rocks2'); os.makedirs(CACHE, exist_ok=True)
ROOT = os.path.dirname(HERE); TILE = {'rock_granite': 2., 'rock_slate': 4., 'rock_basalt': 2.5}
# block of pixels of every asset in its atlas (width, height); a = cliffs, b = stones
ATLAS = {'a': {n: (512, 1024) for n in ('cliff_a', 'cliff_b', 'cliff_c', 'cliff_d', 'basalt_wall_a', 'gorge_wall_a')} | dict(cave_a=(512, 512), basalt_wall_b=(256, 512), arch_a=(256, 512)),
         'b': dict(rock_a=(1024, 512), rock_b=(512, 512), rock_c=(512, 512), rock_d=(512, 512), basalt_stub_a=(256, 512), boulder_river_a=(512, 512), boulder_giant_a=(512, 512), scree_a=(256, 512), scree_b=(512, 512), riverstones_a=(512, 256), pebbles_a=(512, 256))}
BLOCK = {n: (a, *s) for a, d in ATLAS.items() for n, s in d.items()}


def finish(name, v, mat, look, thick, seed, tris, k=1., share=.3, sink=.25, col=300, crumbs=.12, minslope=.45, ragged=.5, bare=None, dens=(1, .34, .2), weight=None, nosnow=None, coloff=0., snowcol=True, anchors=None, extra=(), least=None):
    """v: sculpted volume. look(skin) -> function of rocks_look. tris per LOD (rock + snow). share: part of the snow. weight(centre, normal) -> pixel density of a chart"""
    t0 = time.time(); v.zmin, v.kk = -sink, k; v.d = np.maximum(v.d, -sink - v.z).astype(F4); v.d = np.maximum(v.d, (.27 - v.blur(v.blur(v.occ(), v.h * 1.5), v.h * 1.5)) * v.h * 8)
    q = v.d[:, :, v.z.ravel() > .1] < 0; cut = [round(float(b.sum()) * v.h ** 2, 2) for b in (q[1], q[-2], q[:, 1], q[:, -2])]; print(f'  {name} cut by the box -x +x -y +y m2: {cut}', flush=True)
    sn = snow_field(v, thick, seed, minslope, ragged, bare) if thick else np.full(v.n, 9., F4); solid = np.minimum(v.d, sn); out = {}; hp, ht = to_mesh(v)
    if thick: sp, st = grid_mesh(v, sn); keep = v.sample(v.d, sp) > -max(.10 * k ** .5, v.h * 1.5); keep &= True if nosnow is None else ~nosnow(sp); st = st[keep[st].any(1)]; sp, st = compact(sp, st); st, gone = drop_small(sp, st, crumbs); sp, st = compact(sp, st)
    lods = []; print(f'  {name} volume {v.n} meshes {time.time() - t0:.1f}s', flush=True)
    for lod, b in enumerate(tris):
        nb = int(b * share) if thick else 0; src = (hp, ht)
        if lod == 2: c = Vol(v.lo, v.lo, v.h * 2); d = v.blur(v.d, v.h * 2)[::2, ::2, ::2] + v.h * .4; c.n = np.array(d.shape); c.d = d; src = to_mesh(c)
        p, t = decimate(*src, b if lod else int(b * 1.12), eps=min(.003, v.h * .12))
        if thick: hid = v.sample(sn, p) < -.03 * k ** .5; hid[hid] = nearest(sp, p[hid]) < nearest(gone, p[hid]); t = t[~hid[t].all(1)]; p, t = compact(p, t)
        t = t[~(p[t][:, :, 2] < -sink + .01).all(1)]; p, t = compact(p, t)                                                 # no floor under the stone
        if len(t) > b - nb: p, t = decimate(p, t, b - nb, eps=.002)
        n = smooth_normals(p, t, 58); uv, ch, N3, U, V = region_uv(p, t, TILE[mat], lam=1.6, seed=seed, full=True, least=(least or (.10 * k, .6 * k, 2. * k))[lod]); m = ch.max() + 1; fn, ar = fnormals(p, t); w = np.ones(m)
        if weight is not None: c = np.stack([np.bincount(ch, p[t].mean(1)[:, a] * ar, m) for a in range(3)], 1) / np.maximum(np.bincount(ch, ar, m), 1e-9)[:, None]; q = np.stack([np.bincount(ch, fn[:, a] * ar, m) for a in range(3)], 1); w = weight(c, q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None])
        lods.append(dict(P=p, T=t, N=n, chart=ch, N3=N3, U=U, V=V, w=np.asarray(w, float))); out.update({f'{lod}_rp': p, f'{lod}_rt': t, f'{lod}_rn': n, f'{lod}_ru': uv})
        if thick: P, T = decimate(sp, st, nb, eps=min(.004, v.h * .2)); out.update({f'{lod}_sp': P, f'{lod}_st': T, f'{lod}_sn': smooth_normals(P, T, 80), f'{lod}_su': region_uv(P, T, 4., seed=seed + 9), f'{lod}_sc': shade_snow(P, vnormals(P, T), v, solid, k)})
        print(f'  {name} lod{lod} rock {len(t)} snow {len(out[f"{lod}_st"]) if thick else 0} charts {m}  {time.time() - t0:.1f}s', flush=True)
    a, W, H = BLOCK[name]; skin = look(LK.Skin(v, solid, sn, k)); near = name in TI.SKIN
    if near: L = lods[0]; img = BK.bake(lods[:1], 1024, 1024, v, skin, dens[:1]); out['0_rc'] = TI.corners(img[0], L['P'], L['T'], L['N'], L['uv1']).astype(F4)
    img = BK.bake(lods[near:], W, H, v, skin, (1, .6) if near else dens); out['col'], out['nrm'] = img[:2]; print(f'  {name} skin {img[2]:.0f} px/m  {time.time() - t0:.1f}s', flush=True)
    for i, L in enumerate(lods): out[f'{i}_ra'] = L['uv1']
    if col: v2 = Vol(v.lo, v.lo, v.h); v2.n, v2.ax, v2.x, v2.y, v2.z = v.n, v.ax, v.x, v.y, v.z; v2.d = v.blur(solid if snowcol else v.d, v.h) - coloff; p, t = to_mesh(v2); p, t = decimate(p, t, col, eps=.004); out['c_p'], out['c_t'] = p, t
    if anchors: out['anchors'] = json.dumps(anchors)
    for i in range(len(lods)):
        for j, (p, t, n, uv, c, m) in enumerate(q for f in extra for q in f(v, solid, seed, i, k)): q = f'{i}_x{j}_'; out.update({q + 'p': p, q + 't': t, q + 'n': n, q + 'u': uv, q + 'c': c, q + 'm': m}); print(f'  {name} lod{i} {m} {len(t)}', flush=True)
    out['mat'], out['atlas'] = mat, a; save(name, out)


def save(name, out): f = os.path.join(CACHE, name + '.tmp.npz'); np.savez(f, **out); os.replace(f, os.path.join(CACHE, name + '.npz'))


def volume(lo, hi, h, k=1., thick=.3): return Vol(np.array(lo) - .1 * k, np.array(hi) + np.array([.1, .1, .1 + thick * 1.6 / k]) * k, h)


def carved(v, env, J, r, gap=0., jit=.04, tilt=.03, fill_r=0., seam=(.06, .05, .6), small=None):
    """envelope -> joint blocks in the volume. seam = (depth, width, share) of open joints; small = (Joints, depth) second scale"""
    idx, P = fill(v, env, 1.5 * max(np.mean(h) for h in J.half) * 2 ** .5); d, i = J.field(P, r, gap, jit, tilt); v.d[idx] = np.where(np.abs(d) > 8, 1, d)
    if seam[0]: j, Q = v.band(-.5, .12); e, _, _ = J.seams(Q, seam[1], seam[2]); v.d[j] += (seam[0] * e).astype(F4)
    if small: j, Q = v.band(-.5, .12); q, i = rough_cells(small[0], Q, small[1], 77); g = smooth01(-.5, .5, pnoise(Q, .55, small[0].seed + 3)); v.d[j] += (q * g).astype(F4)


def roughen(v, amp, f, seed): j, Q = v.band(-.4, .12); v.d[j] += (amp * fbm(Q, f, seed, 3)).astype(F4)


def debris(v, r, spots, cham=.03):
    """fallen blocks at the foot: (x, y, size)"""
    for i, (x, y, s) in enumerate(spots): p = stone((s * r.uniform(1., 1.6), s * r.uniform(.8, 1.2), s * r.uniform(.6, .95)), r, 5, .12, (.78, .97), (*r.uniform(-.35, .35, 2), r.uniform(0, 3)), (x, y, s * .16)); put(v, lambda P, p=p, s=s: rounded(P, p, s * .10), ((x, y, s * .16), (s * 1.3,) * 3))


import rocks_list as RL
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); RL.setup(globals()); only = OPT['only'].split(',') if 'only' in OPT else None
    if only or 'pack' not in ARGS:
        for n, f in RL.ALL.items():
            if not only or n in only: t0 = time.time(); f(); print(f'[rocks] {n} {time.time() - t0:.1f}s', flush=True)
    if 'pack' in ARGS or not only: import rocks_out; rocks_out.write(CACHE, ATLAS, RL.ALL, OPT.get('out') or os.path.join(ROOT, 'public', 'models', 'rocks.glb'), ROOT)
