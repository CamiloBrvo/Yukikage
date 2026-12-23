"""Builds public/models/houses.glb.   blender -b --factory-startup -P blender/houses.py -- [name ...] [--force] [--view name:view[,view]]
Every house is built and baked separately and cached (pickle in $TMPDIR/yukikage_houses) under a hash of the sources; the GLB is assembled from the cache."""
import hashlib, os, pickle, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
import common as C, arch_houses_kit as K, arch_houses_town as T, arch_houses_country as Y
BUILD = {'machiya_a': T.machiya_a, 'machiya_b': T.machiya_b, 'machiya_c': T.machiya_c, 'storehouse_a': T.storehouse_a, 'minka_a': Y.minka_a, 'teahouse_a': Y.teahouse_a}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; force = '--force' in args; view = args[args.index('--view') + 1:] if '--view' in args else []; names = [a for a in args if a in BUILD]
CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_houses'); os.makedirs(CACHE, exist_ok=True)


def digest(n):
    files = ['arch_houses_kit', 'arch_houses_roof', 'arch_houses_props'] + (['arch_houses_town'] if BUILD[n].__module__.endswith('town') else ['arch_houses_country']); src = b''.join(open(os.path.join(HERE, f + '.py'), 'rb').read() for f in files)
    return hashlib.md5(src + n.encode()).hexdigest()[:12]


def build(n):
    f = os.path.join(CACHE, n + '.pkl'); h = digest(n)
    if os.path.exists(f) and not force:
        d = pickle.load(open(f, 'rb'))
        if d['hash'] == h or (names and n not in names): return d
    t = time.time(); seed = sorted(BUILD).index(n) + 1; K.begin(0, seed); BUILD[n](); ops, col, anchors, doors = K.S.ops, K.S.col, K.S.anchors, K.S.doors; m0 = K.stack(ops); dm = []
    if K.PROFILE: print('[profile]', sorted(K.PROFILE.items(), key=lambda x: -x[1])[:28]); K.PROFILE.clear()
    for name, p, rz, slide, o in doors:   # doors are baked in place, then moved back to their own origin
        q = K.stack(o); c, s = np.cos(rz), np.sin(rz); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); q['pos'] = q['pos'] @ R.T + p; q['nor'] = q['nor'] @ R.T; dm.append((name, p, rz, slide, q, R))
    K.bake(m0, [x[4] for x in dm]); out = []
    for name, p, rz, slide, q, R in dm: K.bake(q, [m0], dist=.5); q['pos'] = (q['pos'] - p) @ R; q['nor'] = q['nor'] @ R; out.append((name, p.tolist(), rz, slide, q))
    K.begin(1, seed); BUILD[n](); m1 = K.stack(K.S.ops); K.bake(m1, dist=1.4)
    d = dict(hash=h, lod0=m0, lod1=m1, col=col, anchors=anchors, doors=out); pickle.dump(d, open(f, 'wb')); tri = lambda m: len(m['pos']); print(f"[build] {n}: {tri(m0)} + doors {sum(tri(x[4]) for x in out)} / {tri(m1)} tris, col {sum(len(c[1]) for c in col)}, {len(m0['names'])} materials, {time.time() - t:.1f} s"); return d


def assemble(n, d, lods=True):
    o = K.to_mesh(n, d['lod0']); tops = [o]
    for name, p, rz, slide, q in d['doors']: c = K.to_mesh(name, q); c.location = p; c.rotation_euler.z = rz; c.parent = o; c['slide'] = float(slide)
    for name, p, rz, half, x in d['anchors']: C.empty(name, p, o, half=half, rot_z=rz, **x)
    if lods: tops += [K.to_mesh(n + '_lod1', d['lod1']), K.col_object(n + '_col', d['col'])]
    return tops


C.reset()
if view:
    import arch_houses_view as W
    todo = [v.split(':') for v in view if ':' in v]
    for n, v in todo: W.shoot(n, build(n), v.split(','), assemble)
else:
    K.CSCALE = 2.5; tops = []
    for n in BUILD: tops += assemble(n, build(n))
    path = C.export('houses', tops, export_normals=True)
    # Blender names are unique per file: give the children of every house their plain names back (door_1.003 -> door_1)
    import json, re, struct
    # ... and rewrite two attributes: normals as int8 (KHR_mesh_quantization), colours as float RGB so that tints above 1 survive
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); blob = b[28 + n:]
    for q in [*j['nodes'], *j['meshes']]: q['name'] = re.sub(r'\.\d{3}$', '', q['name'])
    prims = [p for m in j['meshes'] for p in m['primitives']]; NO, CO = ({p['attributes'][k] for p in prims if k in p['attributes']} for k in ('NORMAL', 'COLOR_0')); out, views = bytearray(), []
    for i, a in enumerate(j['accessors']):
        v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); d = blob[o:o + v['byteLength']]; w = {'buffer': 0, 'byteOffset': len(out), **({'target': v['target']} if 'target' in v else {})}; cnt = a['count']
        if i in NO: q = np.frombuffer(d, '<f4', cnt * 3).reshape(-1, 3); r = np.zeros((cnt, 4), 'i1'); r[:, :3] = np.round(np.clip(q, -1, 1) * 127); d = r.tobytes(); a.update(componentType=5120, normalized=True); w['byteStride'] = 4; a.pop('min', 0); a.pop('max', 0)
        elif i in CO: q = np.frombuffer(d, '<u2', cnt * 4).reshape(-1, 4)[:, :3] / 65535 * K.CSCALE; d = q.astype('<f4').tobytes(); a.update(componentType=5126, type='VEC3'); a.pop('normalized', 0); a.pop('min', 0); a.pop('max', 0)
        a.pop('byteOffset', 0); a['bufferView'] = len(views); w['byteLength'] = len(d); views.append(w); out += d; out += b'\0' * (-len(out) % 4)
    j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]; j['extensionsUsed'] = sorted({*j.get('extensionsUsed', []), 'KHR_mesh_quantization'}); j['extensionsRequired'] = sorted({*j.get('extensionsRequired', []), 'KHR_mesh_quantization'})
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + bytes(out)); print(f'[final] {os.path.getsize(path) / 1e6:.2f} MB')
