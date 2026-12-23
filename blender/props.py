"""Builds public/models/props.glb.   blender -b --factory-startup -P blender/props.py -- [name ...] [--force] [--view sheet[:opt] ...]
Geometry: props_kit.py (kit), props_street.py, props_goods.py. Every prop is built and baked separately and cached in $TMPDIR/yukikage_props under a hash of its sources."""
import hashlib, inspect, os, pickle, re, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
import common as C, props_kit as K, props_street as A_, props_goods as B_
CAT = open(os.path.join(HERE, '..', 'src', 'core', 'catalog.js')).read(); NAMES = [m for l in CAT.splitlines() for m in re.findall(r"(\w+): A\('props'", l)]
BUILD = {n: getattr(A_, n, None) or getattr(B_, n) for n in NAMES}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; view = args[args.index('--view') + 1:] if '--view' in args else []; force = '--force' in args
CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_props'); os.makedirs(CACHE, exist_ok=True); KIT = open(K.__file__).read()


def digest(n):
    """kit + the builder + every module level helper it mentions"""
    mod = sys.modules[BUILD[n].__module__]; seen, todo, src = set(), [n], KIT
    while todo:
        q = todo.pop(); f = getattr(mod, q, None)
        if q in seen: continue
        seen.add(q)
        if inspect.isfunction(f) and f.__module__ == mod.__name__: s = inspect.getsource(f); src += s; todo += sorted(set(re.findall(r'\w+', s)))
        elif isinstance(f, (tuple, list, dict, str, float, int)): src += q + repr(f)
    return hashlib.md5(src.encode()).hexdigest()


def build(n):
    f = os.path.join(CACHE, n + '.pkl'); h = digest(n)
    if os.path.exists(f) and not force:
        d = pickle.load(open(f, 'rb'))
        if d['hash'] == h: return d
    t = time.time(); seed = NAMES.index(n) + 1; K.begin(0, seed); BUILD[n](); m0, col, anchors = K.stack(K.S.ops), K.S.col, K.S.anchors; K.bake(m0, dist=.7, n=24)
    K.begin(1, seed); BUILD[n](); m1 = K.stack(K.S.ops); K.bake(m1, dist=.8, n=16); d = dict(hash=h, lod0=m0, lod1=m1, col=col, anchors=anchors); pickle.dump(d, open(f, 'wb'))
    p = m0['pos'].reshape(-1, 3); print(f"[build] {n}: {len(m0['pos'])} / {len(m1['pos'])} tris, col {sum(len(c[1]) for c in col)}, {len(m0['names'])} mats, {np.round(np.ptp(p, axis=0), 2)} z {p[:, 2].min():.2f}..{p[:, 2].max():.2f}, {time.time() - t:.1f} s", flush=True); return d


def assemble(n, d, lods=True):
    o = K.to_mesh(n, d['lod0']); tops = [o]
    for name, p, rz, half, x in d['anchors']: C.empty(name, p, o, half=half, rot_z=rz, **x)
    if lods:
        tops.append(K.to_mesh(n + '_lod1', d['lod1']))
        if d['col']: tops.append(K.col_object(n + '_col', d['col']))
    return tops


C.reset()
if view: import props_view as V; V.run(view, BUILD, build, assemble)
else:
    K.CSCALE = 2.5; tops = []; D = {n: build(n) for n in BUILD}
    print('max tint', max(float(d[k]['col'].max()) for d in D.values() for k in ('lod0', 'lod1')))
    for n in BUILD: tops += assemble(n, D[n])
    K.finish(C.export('props', tops, export_normals=True))
