"""Collects the cached rocks into two atlases and hands meshes and images to tools/rocks-pack.mjs, which writes the GLB."""
import json, os, struct, subprocess, tempfile, zlib
import numpy as np
import rocks_tint as TI, rocks_faces as FC
TILE = {'rock_granite': 2., 'rock_slate': 4., 'rock_basalt': 2.5}
CSCALE = 2.                                       # colours are stored as sqrt(value / 2): a corner may be brighter than its texture
SIZE = {'a': (2048, 2048), 'b': (2048, 2048)}


def png(path, a):
    h, w, c = a.shape; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(); ch = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d)); open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 1)) + ch(b'IEND', b''))


def webp(a, q, d, name): f = os.path.join(d, name); png(f + '.png', a); subprocess.run([next((p for p in ('/opt/homebrew/bin/cwebp', '/usr/local/bin/cwebp') if os.path.exists(p)), 'cwebp'), '-quiet', '-m', '5', '-sharp_yuv', '-q', str(q), f + '.png', '-o', f + '.webp'], check=True); os.remove(f + '.png'); return f + '.webp'


def places(blocks, W, H):
    """blocks have power of two sides: simple shelves, tallest and widest first"""
    out, x, y, sh = {}, 0, 0, 0
    for n, (w, h) in sorted(blocks.items(), key=lambda q: (-q[1][1], -q[1][0])):
        if x + w > W: x, y, sh = 0, y + sh, 0
        out[n] = x, y; x += w; sh = max(sh, h); assert y + h <= H, f'atlas full at {n}'
    return out


def verts(P, T, N, uv, uv1, col):
    """corner arrays -> welded vertices, Y up. everything on an integer grid: 1/1024 m, int8 normals"""
    y = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1); p = np.round(y(P[T].reshape(-1, 3)) * 1024).astype(np.int64); n = np.round(np.clip(y(N.reshape(-1, 3)), -1, 1) * 127).astype(np.int64); cols = [p, n, np.round(uv.reshape(-1, 2) * 4096).astype(np.int64)]
    if uv1 is not None: cols.append(np.round(uv1.reshape(-1, 2) * 65535).astype(np.int64))
    c = np.full((len(p), 3), round(255 / CSCALE ** .5), np.int64) if col is None else np.round(np.sqrt(np.clip(np.reshape(col, (-1, 3)) / CSCALE, 0, 1)) * 255).astype(np.int64); cols.append(c); a = np.concatenate(cols, 1); u, inv = np.unique(a, axis=0, return_inverse=True); ix = inv.reshape(-1, 3)
    t = u[:, :3][ix]; ok = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).astype(float), axis=1) > 2; return u, ix[ok]


def ground_mean(root):
    """mean linear colour of the rock of the ground"""
    f = next(p for p in ('/opt/homebrew/bin/dwebp', '/usr/local/bin/dwebp') if os.path.exists(p)); b = subprocess.run([f, '-quiet', '-ppm', os.path.join(root, 'public', 'textures', 'rock_a_col.webp'), '-o', '-'], capture_output=True, check=True).stdout
    h = b.split(b'\n', 3); w, k = map(int, h[1].split()); return TI.lin(np.frombuffer(h[3], np.uint8, w * k * 3).reshape(-1, 3)[::7] / 255.).mean(0)


def write(cache, atlas, names, out, root):
    G = ground_mean(root); print('[out] ground rock', G.round(3))
    d = tempfile.mkdtemp(); blob = open(os.path.join(d, 'data.bin'), 'wb'); pos = 0; nodes, images = [], {}
    def add(a):
        nonlocal pos; b = a.tobytes(); blob.write(b); r = [pos, a.size]; pos += len(b); return r
    images.update(cliff_face=FC.cliff_face(d), basalt_face=FC.basalt_face(d))
    for k, bl in atlas.items():
        W, H = SIZE[k]; pl = places(bl, W, H); C = np.zeros((H, W, 3), np.uint8); C[:] = 70; M = np.zeros((H, W, 3), np.uint8); M[:] = 128, 128, 255; used = False
        for n, (x, y) in pl.items():
            f = os.path.join(cache, n + '.npz')
            if n not in names or not os.path.exists(f): continue
            z = np.load(f); w, h = bl[n]; C[y:y + h, x:x + w], M[y:y + h, x:x + w] = TI.atlas(z['col'], n, G), z['nrm']; used = True
        if used: images[k] = dict(col=webp(C, 76, d, k + '_col'), nrm=webp(M, 70, d, k + '_nrm'))
        atlas[k] = {n: (*pl[n], *bl[n]) for n in bl}
    def prim(P, T, N, uv, uv1, col, mat):
        u, ix = verts(P, T, N, uv, uv1, col); q = dict(mat=mat, n=len(u), pos=add((u[:, :3] / 1024).astype('<f4')), nor=add(u[:, 3:6].astype('i1')), uv=add((u[:, 6:8] / 4096).astype('<f4')), idx=add(ix.astype('<u4').ravel())); o = 8
        if uv1 is not None: q['uv1'] = add(u[:, 8:10].astype('<u2')); o = 10
        q['col'] = add(u[:, o:o + 3].astype('u1')); return q
    for n in names:
        f = os.path.join(cache, n + '.npz')
        if not os.path.exists(f): print('[out] missing', n); continue
        z = np.load(f); lod = 0
        while f'{lod}_rp' in z or f'{lod}_x0_p' in z:
            pr = []
            if not lod and '0_rc' in z: fc = TI.face(n); pr.append(prim(z['0_rp'], z['0_rt'], z['0_rn'], z['0_ru'] * TILE[str(z['mat'])] / FC.METRES[fc] * [1, -1], None, np.clip(TI.relative(z['0_rc'].astype(float), 1., n), .05, 1.98), f'{fc}:{fc}'))      # v runs down, as in every other file
            elif f'{lod}_rp' in z: a = str(z['atlas']); x, y, w, h = atlas[a][n]; pr.append(prim(z[f'{lod}_rp'], z[f'{lod}_rt'], z[f'{lod}_rn'], z[f'{lod}_ru'], (z[f'{lod}_ra'] * [w, h] + [x, y]) / SIZE[a], None, f"{z['mat']}:{a}"))
            if f'{lod}_sp' in z and len(z[f'{lod}_st']): t = z[f'{lod}_st']; pr.append(prim(z[f'{lod}_sp'], t, z[f'{lod}_sn'], z[f'{lod}_su'], None, z[f'{lod}_sc'][t].reshape(-1, 3), 'snow_cap'))
            i = 0
            while f'{lod}_x{i}_p' in z: q = f'{lod}_x{i}_'; pr.append(prim(z[q + 'p'], z[q + 't'], z[q + 'n'], z[q + 'u'], None, z[q + 'c'], str(z[q + 'm']))); i += 1          # more primitives: ice, water; colour per corner
            nodes.append(dict(name=n + (f'_lod{lod}' if lod else ''), prims=pr, kids=json.loads(str(z['anchors'])) if 'anchors' in z and not lod else [])); lod += 1
        if 'c_p' in z: p = z['c_p']; nodes.append(dict(name=n + '_col', prims=[dict(mat=None, n=len(p), pos=add(np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1).astype('<f4')), idx=add(z['c_t'].astype('<u4').ravel()))], kids=[]))
    blob.close(); json.dump(dict(color=CSCALE, nodes=nodes, images=images, out=out), open(os.path.join(d, 'scene.json'), 'w')); subprocess.run(['/bin/zsh', '-lc', f'cd "{root}" && node tools/rocks-pack.mjs "{d}"'], check=True)
