"""Builds public/models/props.glb (street goods, walls, lanterns) and props_b.glb (the lived-in village).
blender -b --factory-startup -P blender/props.py -- [name ...] [--file props|props_b] [--force] [--bake] [--view sheet[:opt] ...]
--bake only fills the cache (use it with a few names to stay under a minute); --out <dir> exports elsewhere than public/models.
Geometry: props_kit.py (kit), props_street.py, props_goods.py, props_life.py, props_stone.py, props_craft.py. Every prop is built and baked separately and cached in $TMPDIR/yukikage_props under a hash of its sources."""
import hashlib, inspect, os, pickle, re, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
import common as C, props_kit as K, props_street, props_goods, props_life, props_stone, props_craft
MODS = (props_street, props_goods, props_life, props_stone, props_craft)
CAT = open(os.path.join(HERE, '..', 'src', 'core', 'catalog.js')).read(); FILES = {f: [m for l in CAT.splitlines() for m in re.findall(r"(\w+): A\('%s'" % f, l)] for f in ('props', 'props_b')}; NAMES = FILES['props'] + FILES['props_b']
BUILD = {n: next((getattr(m, n) for m in MODS if hasattr(m, n)), None) for n in NAMES}; todo = [n for n in NAMES if not BUILD[n]]; BUILD = {n: b for n, b in BUILD.items() if b}
if todo: print('[missing]', *todo)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; view = args[args.index('--view') + 1:] if '--view' in args else []; force = '--force' in args
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_props'); os.makedirs(CACHE, exist_ok=True); KIT = open(K.__file__).read()
BUDGET = dict(wall_gate=900, stall_a=800, stall_b=700, boat_a=640, palanquin_a=560, forge_a=560, stupa_a=660, komainu_a=560, komainu_b=560)      # LOD1 triangles, 490 by default


def digest(n):
    """kit + the builder + every module level helper it mentions"""
    mod = sys.modules[BUILD[n].__module__]; seen, todo, src = set(), [n], KIT + repr(BUDGET.get(n))
    while todo:
        q = todo.pop(); f = getattr(mod, q, None)
        if q in seen: continue
        seen.add(q)
        if inspect.isfunction(f) and f.__module__ != K.__name__: s = inspect.getsource(f); src += s; todo += sorted(set(re.findall(r'\w+', s)))
        elif isinstance(f, (tuple, list, dict, str, float, int)): src += q + repr(f)
    return hashlib.md5(src.encode()).hexdigest()


def build(n):
    f = os.path.join(CACHE, n + '.pkl'); h = digest(n)
    if os.path.exists(f) and not force:
        d = pickle.load(open(f, 'rb'))
        if d['hash'] == h: return d
    t = time.time(); seed = NAMES.index(n) + 1; K.begin(0, seed); BUILD[n](); m0, col, anchors = K.stack(K.weather(K.S.ops)), K.S.col, K.S.anchors; K.bake(m0, dist=.7, n=24)
    K.begin(1, seed); BUILD[n](); m1 = K.stack(K.thin(K.weather(K.S.ops), BUDGET.get(n, 490))); K.bake(m1, dist=.8, n=16); d = dict(hash=h, lod0=m0, lod1=m1, col=col, anchors=anchors); pickle.dump(d, open(f, 'wb'))
    if len(m0['pos']) > 7500: print('    heavy:', {m: int((m0['mat'] == i).sum()) for i, m in enumerate(m0['names'])})
    p = m0['pos'].reshape(-1, 3); print(f"[build] {n}: {len(m0['pos'])} / {len(m1['pos'])} tris, col {sum(len(c[1]) for c in col)}, {len(m0['names'])} mats, {np.round(np.ptp(p, axis=0), 2)} z {p[:, 2].min():.2f}..{p[:, 2].max():.2f}, {time.time() - t:.1f} s", flush=True); return d


def merge(m, most=8):
    """no more than 8 draw calls: the smallest plain materials become tinted plaster"""
    ids, k = np.array(m['mat']), {x: i for i, x in enumerate(m['names'])}; lin = lambda x: np.array(C.lin(C.SHARED[x][0]))[:3]
    if len(k) <= most or K.PLAIN not in k: return m
    small = sorted((int((ids == i).sum()), x) for x, i in k.items() if x.split('_')[0] in ('metal', 'fabric', 'bark', 'straw', 'tatami', 'tile', 'wood')); col = np.array(m['col'], float)
    for _, x in small[:len(k) - most]: q = ids == k[x]; col[q] *= lin(x) / lin(K.PLAIN); ids[q] = k[K.PLAIN]
    use = sorted(set(ids.tolist())); return dict(m, mat=np.searchsorted(use, ids), names=[m['names'][i] for i in use], col=col)


def assemble(n, d, lods=True):
    d = dict(d, lod0=merge(d['lod0']), lod1=merge(d['lod1'])); o = K.to_mesh(n, d['lod0']); tops = [o]
    for name, p, rz, half, x in d['anchors']: C.empty(name, p, o, half=half, rot_z=rz, **x)
    if lods:
        tops.append(K.to_mesh(n + '_lod1', d['lod1']))
        if d['col']: tops.append(K.col_object(n + '_col', d['col']))
    return tops


C.reset()
if view: import props_view as V; V.run(view, BUILD, build, assemble)
elif '--bake' in args: [build(n) for n in [a for a in args if a in BUILD] or FILES[opt('--file', 'props_b')] if n in BUILD]
else:
    K.CSCALE = 2.5; C.MODELS = opt('--out', C.MODELS)
    for file in ([opt('--file')] if '--file' in args else FILES):
        C.reset(); tops = []; D = {n: build(n) for n in FILES[file] if n in BUILD}; print(file, 'tris', sum(len(d[k]['pos']) for d in D.values() for k in ('lod0', 'lod1')), 'max tint', max(float(d[k]['col'].max()) for d in D.values() for k in ('lod0', 'lod1')))
        for n in D: tops += assemble(n, D[n])
        K.finish(C.export(file, tops, export_normals=True))
