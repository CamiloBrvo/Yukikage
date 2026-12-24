"""Builds public/models/play_props.glb: everything the hero can take, carry, throw, cut, break, eat, read or row (docs/ACTS.md, section 5).
blender -b --factory-startup -P blender/play_props.py -- [name ...] [--out dir] [--force] [--view "sheet" ...]
  no option: builds what changed (cache in $TMPDIR/yukikage_play) and exports; --out writes elsewhere than public/models.   sheet: "a+b.node+c:az=30,el=15,zoom=1,out=name"  (a.node shows only that state)
Conventions for the code
- A held thing has its origin in the palm and its body along +Y, fingers and edge towards +Z, like the katana node: parent it to weapon_R (or to its mirror under hand_L) without any offset. `anchor_grip` (right) and `anchor_grip_L` say so for each prop, also for pails, bowls and jars whose hold is not the origin: matrix in the hand = inverse of the anchor's.
- Grips are fitted to the clips of anims_acts.glb (both hands within 1 cm on rod, axe, mallet, flute, letter, book, fortune box, bow). Left hand socket: Object3D under hand_L at (0, .075, .026), quaternion (0, .7071, .7071, 0). `hold` 'both' with one body: parent to weapon_R; big loads (jar_a, wood_armful_a): put the middle of the two grips at the middle of the two hands, upright.
- letter_a, book_a, omikuji_paper_a: the anchors hold the open sheet, writing towards the reader; `folded` / `closed` have their centre at the origin. ema_one_a: anchor_grip = carried by its foot, anchor_grip_L = lying in the left palm for write_ema.
- Materials in the hand: actorMaterial, not gameMaterial (which lets snow settle on them). Lantern paper and flame shine only near an entry of W.lamps: power and radius are in the userData of anchor_lamp_1 / anchor_flame, low because the light hangs half a metre from the face.
- userData: hold 'R' | 'L' | 'both', foot = metres from the origin down to the ground when it is put down upright, plus sizes named after what they are.
- Children: moving parts and states are nodes with their own pivot (`lid` has `open` in degrees). States of one thing (whole / cracked, open / closed, shape_1..3) all come visible: the code hides what it does not want.
- mortar_bare_a = mortar_a of props_b.glb without its mallet and rice, for the time the hero pounds: hide the mortar_a, put this one at the same matrix and mochi_a at its `anchor_dough` (tools/play-props-test.mjs shows the swap).
- Shape keys: bow_a and its `string` "draw", rod_a "bend", fish "flex" (-1..1).
Geometry: play_props_hand.py, play_props_world.py, kit in play_props_kit.py + props_kit.py."""
import hashlib, inspect, os, pickle, re, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, math, numpy as np
from mathutils import Matrix, Vector
import common as C, props_kit as K, play_props_kit as PK, play_props_hand, play_props_world
from play_props_kit import P_, A, unit

ORDER = '''hand_lantern_a torch_a torch_rack_a umbrella_hand_a towel_a clothes_pile_a sword_stand_a axe_a log_a log_half_a wood_armful_a kine_a mochi_a mochi_plate_a hammer_a plank_a bucket_full_a jar_a jar_broken_a barrel_broken_a crate_broken_a
rod_a float_a fish_a fish_b fish_c fish_d fish_e fish_grilled_a boot_old_a bottle_a bow_a arrow_a target_a target_b bow_rack_a flute_a brush_a ink_a ema_one_a omikuji_box_a omikuji_paper_a incense_a letter_a book_a chest_a
bowl_noodles_a bowl_rice_a bowl_soup_a chopsticks_a dango_a yakiimo_a feed_bowl_a bento_a persimmon_one_a apple_a toy_top_a kite_a snow_slab_a snowball_a snowball_big_a snowman_a snowman_bits_a icicle_a icicle_b icicle_c ice_plate_a pebble_flat_a
bamboo_stump_a bamboo_top_a mat_roll_a paper_tear_a paper_hole_a rope_load_a chime_rail_a bridge_foot_a boat_row_a mortar_bare_a'''.split()
FAR = dict(target_a=420, bow_rack_a=500, chest_a=300, bridge_foot_a=1100, boat_row_a=760, snowman_a=600, rope_load_a=800)      # these stand in the landscape: LOD1 and its triangle budget
BUILD = {n: getattr(play_props_hand, n, None) or getattr(play_props_world, n) for n in ORDER}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; view = args[args.index('--view') + 1:] if '--view' in args else []; force = '--force' in args; opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_play'); os.makedirs(CACHE, exist_ok=True); SRC = {m: open(m.__file__).read() for m in (K, PK, play_props_hand, play_props_world)}
SRC[play_props_world] += '\n' + inspect.getsource(play_props_world.props_life.mortar_a)      # borrowed by mortar_bare_a
_cat = open(os.path.join(HERE, '..', 'src', 'core', 'catalog.js')).read(); play_props_world.MORTAR_SEED = [m for f in ('props', 'props_b') for l in _cat.splitlines() for m in re.findall(r"(\w+): A\('%s'" % f, l)].index('mortar_a') + 1      # as props.py seeds it


def digest(n):
    """kits + the builder and every function or value of our two files that it mentions"""
    text = {}
    for m in (play_props_hand, play_props_world):
        for b in re.split(r'\n(?=def |class |[A-Z_]+[ ,=])', SRC[m]): k = re.match(r'(?:def |class )?(\w+)', b); text.setdefault(k.group(1) if k else '', b)
    seen, todo, out = set(), [n], SRC[K] + SRC[PK] + str(FAR.get(n)) + open(__file__).read().split('def digest')[1].split('def assemble')[0]
    while todo:
        q = todo.pop()
        if q in seen or q not in text: continue
        seen.add(q); out += text[q]; todo += sorted(set(re.findall(r'\w+', text[q])))
    return hashlib.md5(out.encode()).hexdigest()


def shaded(ops, others, size, floor=None, like=None):
    """ambient occlusion at the scale of the object (the kit's distances are made for things of a metre)"""
    m = K.stack(ops)
    if like: return K.bake(m, dist=like, n=24)      # twin of a prop of props.py: shaded as over there
    s = np.clip(1. / size, .5, 9.); up = lambda q: dict(q, pos=q['pos'] * s); r = K.bake(up(m), [up(K.stack(o)) for o in others if o], dist=.42, n=20, ground=-99 if floor is None else floor * s - .02); m['col'] = r['col']; return m


def make(n, lod):
    """-> main ops (may be empty), parts, anchors, shapes, extras"""
    PK.begin(lod, ORDER.index(n) + 1); BUILD[n](); ops = K.weather(K.S.ops); ops = ops if '_bake' in P_.extras else PK.clean(ops); allp = np.concatenate([o[1].reshape(-1, 3) for o in ops + [q for p in P_.parts for q in p['ops']]]); size = float(np.linalg.norm(np.ptp(allp, axis=0))) * .6; foot = P_.extras.get('foot'); floor = 0. if foot == 0 else None
    solid = [p for p in P_.parts if not p['alone']]; parts = []
    for p in P_.parts: others = [] if p['alone'] else [ops, *[q['ops'] for q in solid if q is not p]]; parts.append(dict(p, mesh=shaded(PK.clean(p['ops']), others, size, None if p['alone'] else floor), ops=None))
    return dict(main=shaded(ops, [p['ops'] for p in solid], size, floor, P_.extras.get('_bake')) if ops else None, parts=parts, anchors=P_.anchors, col=K.S.col, extras=P_.extras, shapes=P_.shapes, links=P_.links)


def build(n):
    """meshes from the cache or fresh; the shape keys are functions and cannot be stored, so those props are always made again"""
    f = os.path.join(CACHE, n + '.pkl'); h = digest(n)
    if os.path.exists(f) and not force:
        d = pickle.load(open(f, 'rb'))
        if d['hash'] == h and not d['keys']: return d
    t = time.time(); d = make(n, 0); d['hash'] = h; d['keys'] = bool(d['shapes'])
    if n in FAR: e = make(n, 1); m = [q for q in [e['main'], *[p['mesh'] for p in e['parts'] if not p['alone'] and not p['name'].startswith('broken')]] if q]; d['far'] = merge(m); print(f"    {n} lod1 {len(d['far']['pos'])} tris (budget {FAR[n]})")
    pickle.dump(dict(d, shapes=[]), open(f, 'wb')); ms = [m for m in [d['main'], *[p['mesh'] for p in d['parts']]] if m]; p = np.concatenate([m['pos'].reshape(-1, 3) for m in ms]); tris = [len(m['pos']) for m in ms]; print(f"[build] {n}: {sum(tris)} tris, {len({x for m in ms for x in m['names']})} mats, x {p[:, 0].min():.3f}..{p[:, 0].max():.3f} y {p[:, 1].min():.3f}..{p[:, 1].max():.3f} z {p[:, 2].min():.3f}..{p[:, 2].max():.3f}  {' '.join(q['name'] for q in d['parts'])}  {time.time() - t:.1f} s", flush=True); return d


def merge(ms):
    names = sorted({x for m in ms for x in m['names']}); return dict(names=names, mat=np.concatenate([np.array([names.index(x) for x in m['names']])[m['mat']] for m in ms]), **{k: np.concatenate([m[k] for m in ms]) for k in ('pos', 'nor', 'uv', 'col', 'ao', 'wind')})


def assemble(n, d):
    sc = bpy.context.scene.collection
    if n == 'snowman_bits_a' and 'snowman_a' in bpy.data.objects:      # the very same bits: share their meshes
        d = dict(d, parts=[dict(p, like=bpy.data.objects['snowman_a']) for p in d['parts']])
    if d['main']: root = K.to_mesh(n, d['main'])
    else: root = bpy.data.objects.new(n, None); sc.objects.link(root)
    node = {None: root}; off = {None: np.zeros(3)}
    for p in d['parts']: m = dict(p['mesh'], pos=p['mesh']['pos'] - p['o']); o = K.to_mesh(p['name'], m) if 'like' not in p else bpy.data.objects.new(p['name'], next(c.data for c in p['like'].children if c.name.split('.')[0] == p['name'])); 'like' in p and sc.objects.link(o); o.parent = root; o.location = p['o']; node[p['name']] = o; off[p['name']] = p['o']; [o.__setitem__(k, v) for k, v in p['extras'].items()]
    for who, key, f in d['shapes']:
        o = node[who]; o.data.shape_keys or o.shape_key_add(name='Basis'); k = o.shape_key_add(name=key); q = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', q); k.data.foreach_set('co', (f(q.reshape(-1, 3) + off[who]) - off[who]).ravel()); k.value = 0
    for q in d['links']:
        src, _, sub = q['asset'].partition('.')
        if src and src not in bpy.data.objects: [setattr(t, 'hide_render', True) for r in assemble(src, build(src)) for t in (r, *r.children)]
        a = node[sub] if sub else bpy.data.objects[src]; o = bpy.data.objects.new(q['name'], a.data); sc.objects.link(o); o.parent = root; o.matrix_local = Matrix(q['m'].tolist()); [o.__setitem__(k, v) for k, v in q['extras'].items()]
        for c in [] if sub else a.children:      # moving parts of the other prop come along (the string of a bow), not its marks nor its flame
            if c.type == 'MESH' and not c.name.startswith('flame'): e = bpy.data.objects.new(c.name.split('.')[0], c.data); sc.objects.link(e); e.parent = o; e.location = c.location
    for a in d['anchors']:      # Blender axes of an empty whose glTF +Y is y and +Z is z
        e = bpy.data.objects.new(a['name'], None); sc.objects.link(e); e.parent = node[a['part']]; y, z = unit(a['y']), a['z']; z = unit(z - y * (z @ y)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, z), -z, y, a['p'] - off[a['part']]; e.matrix_local = Matrix(M.tolist()); [e.__setitem__(k, v) for k, v in a['extras'].items()]
    for k, v in d['extras'].items(): k.startswith('_') or root.__setitem__(k, v)
    tops = [root]
    if 'far' in d: tops.append(K.to_mesh(n + '_lod1', d['far']))
    if d['col']: tops.append(K.col_object(n + '_col', d['col']))
    if '_fix' in d['extras']: tops.append(K.col_object(n + '_fix_col', d['extras']['_fix']))
    return tops


def sheet(text):
    """props in a row at true scale before a calm backdrop, front three quarters"""
    C.reset(); names, _, op = text.partition(':'); o = dict(x.split('=') for x in op.split(',') if x); f = lambda k, d: float(o.get(k, d)); x = 0.; hi = lo = 0.; deep = 0.; sc = bpy.context.scene; K.CSCALE = 1.
    for q in names.split('+'):
        n, *only = q.split('.'); d = build(n); tops = assemble(n, d); r = tops[0]; far = len(tops) > 1 and 'far' in d and f('lod', 0); [setattr(t, 'hide_render', True) for t in tops[1:]]; show = [r, *r.children_recursive]
        if far: [setattr(t, 'hide_render', True) for t in show]; tops[1].hide_render = False; show = [tops[1]]
        if only: [setattr(c, 'hide_render', c.name.split('.')[0] not in only) for c in r.children]
        for c in [r, *r.children]:
            if c.type == 'MESH' and c.data.shape_keys: [setattr(k, 'value', f('key', 0)) for k in c.data.shape_keys.key_blocks[1:]]
        for c in r.children:
            if c.name.startswith('lid'): c.rotation_euler.x = math.radians(f('lid', 0))
            if c.name.startswith('bit_') and f('burst', 0): c.location = Vector(c.location) * (1 + f('burst', 0))
        bpy.context.view_layer.update(); P = np.array([(c.matrix_world @ v.co)[:] for c in show if c.type == 'MESH' and not c.hide_render for v in c.data.vertices]); g = f('gap', .06); dx = x - P[:, 0].min(); [setattr(t, 'location', (t.location.x + dx, t.location.y, t.location.z)) for t in tops[:2]]; x += np.ptp(P[:, 0]) + g; hi, lo, deep = max(hi, P[:, 2].max()), min(lo, P[:, 2].min()), max(deep, np.ptp(P[:, 1]))
    C.textured_preview(); me = bpy.data.meshes.new('g'); me.from_pydata([(-30, -30, lo), (30, -30, lo), (30, 30, lo), (-30, 30, lo)], [], [(0, 1, 2, 3)]); mt = bpy.data.materials.new('gr'); mt.use_nodes = True; next(q for q in mt.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.32, .37, .45, 1); me.materials.append(mt); sc.collection.objects.link(bpy.data.objects.new('g', me))
    W = x - f('gap', .06); el = f('el', 16); vh = max((hi - lo) * 1.12 + deep * math.sin(math.radians(el)), W / 1.5 * 1.08) / f('zoom', 1); sc.view_settings.look = 'None'; C.preview('play_' + o.get('out', names.split('+')[0].replace('.', '_')), (f('tx', W / 2), f('ty', 0), f('tz', (hi + lo) / 2)), vh / .3 + deep * .5, f('az', 22), el, size=(int(f('w', 1200)), int(f('h', 800))), lens=80, sun=2.7, sky=('a9c0da', .8), samples=16)


if __name__ == '__main__':
    if view:
        for v in view:
            try: sheet(v)
            except Exception: import traceback; traceback.print_exc()
    else:
        only = [a for a in args if a in BUILD]
        if only: [build(n) for n in only]
        else:
            D = {n: build(n) for n in ORDER}; C.reset(); K.CSCALE = 2.5; C.MODELS = opt('--out', C.MODELS); tops = [t for n in ORDER for t in assemble(n, D[n])]; mx = max(float(m['col'].max()) for d in D.values() for m in [d['main'], *[p['mesh'] for p in d['parts']]] if m); print('tris', sum(len(m['pos']) for d in D.values() for m in [d['main'], d.get('far'), *[p['mesh'] for p in d['parts']]] if m), 'max tint', round(mx, 2))
            K.finish(C.export('play_props', tops, anim=True, export_normals=True, export_morph_normal=False, export_try_sparse_sk=False))
