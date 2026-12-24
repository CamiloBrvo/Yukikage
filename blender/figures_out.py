"""Writes skinned, animated GLBs straight from numpy arrays: a folder with scene.json + data.bin + webp images -> tools/figures-pack.mjs (meshopt, 16-bit positions and UVs, 8-bit weights).
Everything comes in Blender space (z up, facing -Y) and leaves in glTF space (y up, facing +Z)."""
import bpy, json, math, os, subprocess, tempfile
import numpy as np
from mathutils import Matrix
import human_lib as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CONV = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); cv = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)
SCALE = 4.                                                                           # stored positions = metres / SCALE (the skin puts them back)


class Scene:
    def __init__(s, out): s.out, s.dir, s.raw, s.off = out, tempfile.mkdtemp(prefix='yk_glb_'), [], 0; s.S = dict(out=out, scale=SCALE, nodes=[], meshes=[], skins=[], anims=[], materials={}, images={})
    def put(s, a): a = np.ascontiguousarray(a); b = a.tobytes(); b += b'\0' * (-len(b) % 4); r = [s.off, int(a.size), a.dtype.name]; s.raw.append(b); s.off += len(b); return r
    def image(s, name, A, data=True, q=88):
        """A: h x w x 3/4 floats 0..1, row 0 at v = 0"""
        h, w = A.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=A.shape[2] == 4); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; px = np.ones((h, w, 4), np.float32); px[..., :A.shape[2]] = np.clip(A, 0, 1); im.pixels.foreach_set(px.ravel()); im.update(); f = os.path.join(s.dir, name + '.webp'); im.file_format = 'WEBP'; im.save(filepath=f, quality=q); bpy.data.images.remove(im); s.S['images'][name] = f; return name
    def material(s, name, col=None, nrm=None, orm=None, alpha=False, double=True, **k): s.S['materials'][name] = dict(col=col, nrm=nrm, orm=orm, alpha=alpha, double=double, **k); return name
    def node(s, name, parent=None, t=None, r=None, sc=None, **k): s.S['nodes'].append(dict(name=name, parent=parent, t=None if t is None else [float(v) for v in t], r=None if r is None else [float(v) for v in r], s=sc, **k)); return len(s.S['nodes']) - 1

    def armature(s, arm, name=None, parent=None, prefix=''):
        """bones of a Blender armature as nodes; returns (top node, skin index, {bone: node})"""
        top = s.node(name or arm.name, parent); N = {}; M = {}; J = []; ib = []
        for b in arm.data.bones:
            W = CONV @ np.array(b.matrix_local); M[b.name] = W; L = np.linalg.inv(M[b.parent.name]) @ W if b.parent else W; q = Matrix(L[:3, :3].tolist()).to_quaternion(); N[b.name] = s.node(prefix + b.name, N[b.parent.name] if b.parent else top, L[:3, 3], (q.x, q.y, q.z, q.w)); J.append(N[b.name]); I = np.linalg.inv(W) @ np.diag([SCALE, SCALE, SCALE, 1.]); ib.append(I.T.ravel())
        o = [arm.data.bones.find(n) for n in H.BN]; J, ib = [J[i] for i in o], [ib[i] for i in o]          # the painters number the bones like human_lib, Blender in tree order
        s.S['skins'].append(dict(name=arm.name, joints=J, ibm=s.put(np.array(ib, np.float32)), top=top)); return top, len(s.S['skins']) - 1, N

    def mesh(s, name, P, T, N, U, C, W=None, I=None, Z=None, mat=None, mats=('cloth_people',), skin=None, parent=None, **extras):
        """T n x 3 ; N, U, C per corner n x 3 x k ; W, I per vertex ; mat: material index per triangle"""
        mat = np.zeros(len(T), int) if mat is None else mat; prims = []
        X = (np.round(P / (SCALE if skin is not None else 1.) * 32767) if skin is not None else P * 1e5)[T]; ok = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) > .5; T, N, U, C, mat = T[ok], N[ok], U[ok], C[ok], mat[ok]          # triangles that the 16-bit grid flattens
        for m in np.unique(mat):
            t = T[mat == m]; n = np.round(cv(N[mat == m].reshape(-1, 3)) * 127).astype(np.int16); u = U[mat == m].reshape(-1, 2) * [1, -1] + [0, 1]; u = np.round(np.clip(u, 0, 1) * 65535).astype(np.int32) if mats[m] not in s.S.get('tiled', ()) else np.round(U[mat == m].reshape(-1, 2) * 4096).astype(np.int32); c = np.round(np.sqrt(np.clip(C[mat == m].reshape(-1, 3), 0, 1)) * 255).astype(np.int16); v = t.reshape(-1)
            k = np.concatenate([v[:, None].astype(np.int32), n.astype(np.int32), u, (c >> 1).astype(np.int32)], 1); _, i, j = np.unique(k, axis=0, return_index=True, return_inverse=True); v0 = v[i]; d = dict(mat=mats[m], n=len(i), idx=s.put(j.reshape(-1).astype(np.uint32)), pos=s.put(np.round(cv(P[v0]) / (SCALE if skin is not None else 1.) * (32767 if skin is not None else 1)).astype(np.int16) if skin is not None else cv(P[v0]).astype(np.float32)), nor=s.put(n[i].astype(np.int8)), col=s.put(np.round((c[i] / 255.) ** 2 * 65535).astype(np.uint16)))
            d['uv'] = s.put(u[i].astype(np.uint16)) if mats[m] not in s.S.get('tiled', ()) else s.put((u[i] / 4096).astype(np.float32))
            if skin is not None:
                w = np.round(W[v0] * 255).astype(int); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1); d['jnt'] = s.put(np.where(w > 0, I[v0], 0).astype(np.uint8)); d['wgt'] = s.put(w.astype(np.uint8))
            if Z is not None: d['zone'] = s.put(Z[v0].astype(np.uint8))
            prims.append(d)
        s.S['meshes'].append(dict(name=name, prims=prims)); return s.node(name, parent, mesh=len(s.S['meshes']) - 1, skin=skin, extras=extras or None)

    def anim(s, name, tracks, times):
        """tracks: [(node, 'rotation' | 'translation', values n x k)]"""
        s.S['anims'].append(dict(name=name, t=s.put(np.asarray(times, np.float32)), tracks=[dict(node=n, path=p, v=s.put(np.asarray(v, np.float32))) for n, p, v in tracks]))
    def anim2(s, name, tracks):
        """tracks: [(node, path, values, times)]"""
        T = {}; key = lambda t: (len(t), round(float(t[-1]), 5)); [T.setdefault(key(t), s.put(np.asarray(t, np.float32))) for *_, t in tracks]; s.S['anims'].append(dict(name=name, t=None, tracks=[dict(node=n, path=p, t=T[key(t)], v=s.put(np.asarray(v, np.float32))) for n, p, v, t in tracks]))
    def write(s):
        open(os.path.join(s.dir, 'data.bin'), 'wb').write(b''.join(s.raw)); json.dump(s.S, open(os.path.join(s.dir, 'scene.json'), 'w')); node = next((p for p in ('/opt/homebrew/bin/node', '/usr/local/bin/node') if os.path.exists(p)), 'node'); r = subprocess.run([node, os.path.join(ROOT, 'tools', 'figures-pack.mjs'), s.dir], cwd=ROOT, capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-3000:], flush=True)
        if r.returncode: raise SystemExit('pack failed')
