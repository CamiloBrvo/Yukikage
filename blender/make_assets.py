"""Builds the editable Blender files of assets/ from the exported models: one .blend per family, objects laid out in rows,
with their materials and the shared textures of public/textures (relative paths), low detail and collision meshes in hidden collections.

  blender -b --factory-startup -P blender/make_assets.py -- [name ...] [--noview]
"""
import bpy, os, sys, math, json
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOD, TEX, OUT = (os.path.join(ROOT, *p) for p in (('public', 'models'), ('public', 'textures'), ('assets',)))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; view = '--noview' not in argv
names = [a for a in argv if not a.startswith('--')] or sorted(f[:-4] for f in os.listdir(MOD) if f.endswith('.glb'))
PLAIN = {'glow_paper': (1, .72, .36, 3), 'glow_red': (1, .18, .06, 3), 'glow_fire': (1, .35, .06, 6)}

def shared(m):
    """hooks the shared textures up to a material known only by its name in the exported file"""
    n = m.name.split('.')[0]; m.use_nodes = True; nt = m.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    if n in PLAIN: c = PLAIN[n]; b.inputs['Emission Color'].default_value = (*c[:3], 1); b.inputs['Emission Strength'].default_value = c[3]; return
    if any(x.type == 'TEX_IMAGE' for x in nt.nodes) or not os.path.exists(os.path.join(TEX, n + '_col.webp')): return
    def img(s, data):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, f'{n}_{s}.webp'), check_existing=True)
        if data: t.image.colorspace_settings.name = 'Non-Color'
        return t
    col = img('col', False); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1
    nt.links.new(col.outputs[0], mix.inputs[6]); nt.links.new(vc.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    if os.path.exists(os.path.join(TEX, n + '_nrm.webp')): t = img('nrm', True); k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal'])
    if os.path.exists(os.path.join(TEX, n + '_orm.webp')): t = img('orm', True); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])

def tree(o): return [o] + [c for k in o.children for c in tree(k)]
def bounds(objs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        if o.type == 'MESH':
            for c in o.bound_box: p = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return (lo, hi) if lo.x < 1e8 else (Vector((-.3, -.3, 0)), Vector((.3, .3, .5)))

def build(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(MOD, name + '.glb'), disable_bone_shape=True); bpy.context.preferences.filepaths.save_version = 0; bpy.context.view_layer.update()
    for m in list(bpy.data.materials): shared(m)
    cols = {}
    def coll(k, hide=False):
        if k not in cols: c = cols[k] = bpy.data.collections.new(k); sc.collection.children.link(c); c.hide_render = hide; bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = hide
        return cols[k]
    roots = [o for o in sc.objects if not o.parent]; base = lambda n: n.replace('_col', '').split('_lod')[0]; rows, place = [], {}
    main = [o for o in roots if o.name == base(o.name) or base(o.name) not in {r.name for r in roots}]
    for o in main: lo, hi = bounds(tree(o)); rows.append((o, lo, hi))
    width = max(12, math.sqrt(sum((h.x - l.x + 1.5) * (h.y - l.y + 1.5) for _, l, h in rows)) * 1.5); x = y = deep = 0
    for o, lo, hi in sorted(rows, key=lambda r: -(r[2].z - r[1].z)):
        gap = .5 + .12 * (hi.z - lo.z); w, d = hi.x - lo.x + gap, hi.y - lo.y + gap
        if x and x + w > width: x = 0; y -= deep; deep = 0
        place[base(o.name)] = Vector((x - lo.x, y - hi.y, 0)); x += w; deep = max(deep, d)
    for o in roots:
        o.location += place.get(base(o.name), Vector()); kind = 'collision' if o.name.endswith('_col') else 'detail_reduit' if '_lod' in o.name else 'modeles'; c = coll(kind, kind != 'modeles')
        for k in tree(o):
            for u in list(k.users_collection): u.objects.unlink(k)
            c.objects.link(k)
            if k.type == 'EMPTY': k.empty_display_size = .15; k.hide_render = True
        if o.name in place and len(main) > 1 and hasattr(o, 'asset_mark') and o.type == 'MESH': o.asset_mark()
    for a in bpy.data.actions: a.use_fake_user = True
    bpy.context.view_layer.update(); lo, hi = bounds([o for o in cols['modeles'].objects if o.type == 'MESH' and not o.hide_render]) if 'modeles' in cols else (Vector((0,) * 3), Vector((1,) * 3))
    w = sc.world = bpy.data.worlds.new('ciel'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .66, .82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    s = bpy.data.objects.new('soleil', bpy.data.lights.new('soleil', 'SUN')); s.data.energy = 3.2; s.data.color = (1, .9, .78); s.data.angle = .02; s.rotation_euler = (math.radians(52), 0, math.radians(35)); sc.collection.objects.link(s)
    c = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.clip_end = 2000; c.rotation_euler = (math.radians(66), 0, math.radians(-14)); bpy.context.view_layer.update()
    R = c.matrix_world.to_3x3(); pts = [R.inverted() @ Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]; a = Vector(min(p[i] for p in pts) for i in range(3)); b = Vector(max(p[i] for p in pts) for i in range(3))
    sx, sy = b.x - a.x, b.y - a.y; ar = min(2.2, max(.7, sx / max(sy, .01))); sc.render.resolution_x, sc.render.resolution_y = (1400, int(1400 / ar)) if ar >= 1 else (int(1100 * ar), 1100); c.data.ortho_scale = max(sx, sy * ar if ar >= 1 else sy) * 1.06; mid = (a + b) / 2; c.location = R @ Vector((mid.x, mid.y, b.z + 60))
    sc.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} or e == 'BLENDER_EEVEE_NEXT'); sc.view_settings.view_transform = 'AgX'
    os.makedirs(os.path.join(OUT, 'apercus'), exist_ok=True); dst = os.path.join(OUT, name + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    if view: sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 84; sc.render.filepath = os.path.join(OUT, 'apercus', name + '.jpg'); bpy.ops.render.render(write_still=True)
    print('ASSET', name, len(main), 'objects', round(os.path.getsize(dst) / 1e6, 1), 'MB')

for n in names: build(n)
