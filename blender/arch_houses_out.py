"""Turns numpy pieces into finished assets: build + bake (cached), meshes, and the GLB with normals as int8 and colours as float RGB.
For the houses themselves (houses.py) and for whoever furnishes them:

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import arch_houses_out as O
    from arch_houses_kit import *; from arch_houses_props import *; from arch_houses_detail import *
    def in_machiya_a_1(): ...          # draws with box(), kamado(), tansu() ... in the house's own Blender frame; cbox() = collision, anchor() = lamps, seats, fire
    def fa_machiya_a_1(): ...          # outside; also called with S.lod = 1 for its light LOD
    O.dress('interiors_a', dict(in_machiya_a_1=in_machiya_a_1, fa_machiya_a_1=fa_machiya_a_1), files=[__file__])

dress() bakes the AO with the shell of the house as occluder, so furniture is grounded and corners are dark, writes public/models/<file>.glb.tmp and moves it into place when it is complete."""
import hashlib, json, os, pickle, re, struct, sys, tempfile, time
import bpy, numpy as np
import common as C, arch_houses_kit as K
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_houses'); os.makedirs(CACHE, exist_ok=True)
KITS = ['arch_houses_kit', 'arch_houses_roof', 'arch_houses_props', 'arch_houses_detail']


def digest(n, files):
    src = b''.join(open(f if os.path.isabs(f) else os.path.join(HERE, f + '.py'), 'rb').read() for f in files); return hashlib.md5(src + n.encode()).hexdigest()[:12]


def build(n, fn, seed, files, force=False, keep=False, shell=None, lods=2, col=True):
    """lods: 1 near only, 2 near + far, 3 near + middle + far. shell: arrays that only cast occlusion. keep: take whatever is cached"""
    f = os.path.join(CACHE, n + '.pkl'); h = digest(n, files)
    if os.path.exists(f) and not force:
        d = pickle.load(open(f, 'rb'))
        if d['hash'] == h or keep: return d
    t = time.time(); K.begin(0, seed); fn(); ops, co, anchors, doors = K.S.ops, K.S.col, K.S.anchors, K.S.doors; m0 = K.stack(ops); dm = []; sh = [shell] if shell else []
    if K.PROFILE: print('[profile]', sorted(K.PROFILE.items(), key=lambda x: -x[1])[:28]); K.PROFILE.clear()
    for name, p, rz, slide, o, pair in doors:   # doors are baked in place, then moved back to their own origin
        q = K.stack(o); c, s = np.cos(rz), np.sin(rz); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); q['pos'] = q['pos'] @ R.T + p; q['nor'] = q['nor'] @ R.T; dm.append((name, p, rz, slide, pair, q, R))
    K.bake(m0, [x[5] for x in dm] + sh); out = []
    for name, p, rz, slide, pair, q, R in dm: K.bake(q, [m0], dist=.5); q['pos'] = (q['pos'] - p) @ R; q['nor'] = q['nor'] @ R; out.append((name, p.tolist(), rz, slide, pair, q))
    mm = m1 = None
    if lods > 2: K.begin(0, seed, mid=True); fn(); mm = K.stack(K.S.ops); K.bake(mm, [x[5] for x in dm][:0], dist=1.2, n=14)
    if lods > 1: K.begin(1, seed); fn(); m1 = K.stack(K.S.ops); K.bake(m1, sh, dist=1.4)
    d = dict(hash=h, lod0=m0, mid=mm, lod1=m1, col=co, anchors=anchors, doors=out); pickle.dump(d, open(f, 'wb')); tri = lambda m: len(m['pos']) if m else '-'
    print(f"[build] {n}: {tri(m0)} + doors {sum(tri(x[5]) for x in out)} / {tri(mm)} / {tri(m1)} tris, col {sum(len(c[1]) for c in co)}, {len(m0['names'])} materials, {time.time() - t:.1f} s", flush=True); return d


def assemble(n, d):
    o = K.to_mesh(n, d['lod0']); tops = [o]
    for name, p, rz, slide, pair, q in d['doors']:
        c = K.to_mesh(name, q); c.location = p; c.rotation_euler.z = rz; c.parent = o; c['slide'] = float(slide)
        if pair: c['pair'] = pair
    for name, p, rz, half, x in d['anchors']: C.empty(name, p, o, half=half, rot_z=rz, **x)
    far = [m for m in (d.get('mid'), d['lod1']) if m]; tops += [K.to_mesh(f'{n}_lod{i + 1}', m) for i, m in enumerate(far)]
    if d['col']: tops.append(K.col_object(n + '_col', d['col']))
    return tops


def finish(file, tops):
    """Blender names are unique per file: gives the children of every house their plain names back (door_1.003 -> door_1); normals as int8 (KHR_mesh_quantization), colours as 8-bit square roots and UVs in 16 bits, both unpacked by loadModel() of world.js (tints above 1 survive)"""
    for m in bpy.data.materials: m.use_backface_culling = not re.match(r'fabric|leaf|cloth|hair|fur', m.name)      # single-sided: back faces seen edge-on would catch the snow dusting as white hairlines
    keep = C.MODELS; C.MODELS = tempfile.mkdtemp(); path = C.export(file, tops, export_normals=True); C.MODELS = keep
    b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); blob = b[28 + n:]
    for q in [*j['nodes'], *j['meshes']]: q['name'] = re.sub(r'\.\d{3}$', '', q['name'])
    prims = [p for m in j['meshes'] for p in m['primitives']]; NO, CO = ({p['attributes'][k] for p in prims if k in p['attributes']} for k in ('NORMAL', 'COLOR_0')); UV = {p['attributes']['TEXCOORD_0'] for p in prims if 'TEXCOORD_0' in p['attributes']}; out, views = bytearray(), []
    raw = lambda i: (lambda a: blob[j['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0):][:a['count'] * 8])(j['accessors'][i]); US = max([1., *(float(np.abs(np.frombuffer(raw(i), '<f4')).max()) for i in UV)])
    for i, a in enumerate(j['accessors']):
        v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); d = blob[o:o + v['byteLength']]; w = {'buffer': 0, 'byteOffset': len(out), **({'target': v['target']} if 'target' in v else {})}; cnt = a['count']
        if i in NO: q = np.frombuffer(d, '<f4', cnt * 3).reshape(-1, 3); r = np.zeros((cnt, 4), 'i1'); r[:, :3] = np.round(np.clip(q, -1, 1) * 127); d = r.tobytes(); a.update(componentType=5120, normalized=True); w['byteStride'] = 4; a.pop('min', 0); a.pop('max', 0)
        elif i in CO:      # sqrt of the colour in 8 bits; world.js opens it again (asset.extras.pack)
            q = np.frombuffer(d, '<u2', cnt * 4).reshape(-1, 4)[:, :3] / 65535; r = np.full((cnt, 4), 255, 'u1'); r[:, :3] = np.round(np.sqrt(np.clip(q, 0, 1)) * 255); d = r.tobytes(); a.update(componentType=5121, normalized=True, type='VEC4'); a.pop('min', 0); a.pop('max', 0)
        elif i in UV: q = np.frombuffer(d, '<f4', cnt * 2); d = np.round((q / US * .5 + .5) * 65535).astype('<u2').tobytes(); a.update(componentType=5123, normalized=True); a.pop('min', 0); a.pop('max', 0)
        a.pop('byteOffset', 0); a['bufferView'] = len(views); w['byteLength'] = len(d); views.append(w); out += d; out += b'\0' * (-len(out) % 4)
    j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]
    j['asset']['extras'] = dict(pack=1, color=K.CSCALE, uv=US)
    for k in ('extensionsUsed', 'extensionsRequired'): j[k] = sorted({*j.get(k, []), 'KHR_mesh_quantization'})
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); dst = os.path.join(C.MODELS, file + '.glb'); tmp = dst + '.tmp'
    open(tmp, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(out)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(out), 0x004E4942) + bytes(out)); os.replace(tmp, dst); print(f'[final] {dst} {os.path.getsize(dst) / 1e6:.2f} MB')


def shell_of(house):
    """baked arrays of a house shell (from the cache of houses.py), to cast occlusion on what is put into it"""
    f = os.path.join(CACHE, house + '.pkl')
    if not os.path.exists(f): print(f'[dress] no cached shell for {house}: run houses.py once; AO without walls'); return None
    return pickle.load(open(f, 'rb'))['lod0']


def dress(file, fns, files=(), only=None, force=False):
    """fns: {'in_<house>_<n>' | 'fa_<house>_<n>': function}. only: names to rebuild (the others come from the cache)"""
    data = {}
    for i, (n, fn) in enumerate(fns.items()):
        house = re.match(r'(?:in|fa)_(.+)_\d+$', n)[1]; data[n] = build(n, fn, 100 + sum(map(ord, n)), [*KITS, *files], force=force and (not only or n in only), keep=bool(only) and n not in only, shell=shell_of(house), lods=2 if n.startswith('fa_') else 1)
    C.reset(); K.CSCALE = 2.5; finish(file, [o for n, d in data.items() for o in assemble(n, d)])
