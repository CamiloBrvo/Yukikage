"""Helpers shared by the asset scripts: scene reset, export, shared materials with palette fallback, box UVs in metres, AO bake, preview renders.
Usage at the top of a script:  import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common as C"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS, TEX, RENDERS = (os.path.join(ROOT, *p) for p in (('public', 'models'), ('public', 'textures'), ('docs', 'renders')))
for d in (MODELS, TEX, RENDERS): os.makedirs(d, exist_ok=True)
# Shared tileable materials. The engine loads public/textures/<name>_{col,nrm,orm}.webp by material NAME: never embed them in a GLB.
# name: (sRGB fallback colour, metres covered by one texture tile)
SHARED = {
    'wood_dark': ('3b2c24', 2), 'wood_red': ('b02a1e', 2), 'wood_light': ('93734f', 2), 'wood_floor': ('6b4c35', 2), 'plaster_white': ('d9d4c8', 3), 'plaster_ochre': ('b08a5c', 3),
    'tile_roof': ('2e3743', 2), 'thatch': ('7c6748', 2), 'shoji': ('efe4c8', 1), 'tatami': ('b5a56e', 2), 'stone_block': ('7d838b', 2), 'stone_paving': ('6f757e', 3), 'rock_a': ('5d636c', 4),
    'metal_dark': ('2b2d31', 1), 'metal_gold': ('c79a3e', 1), 'fabric_red': ('a3231d', 1), 'fabric_indigo': ('26334f', 1), 'fabric_kotatsu': ('8c2226', 1), 'straw': ('b89a5e', 1), 'snow_cap': ('e6edf5', 4), 'bark_a': ('4a3d35', 2),
    'stone_dressed': ('828990', 2), 'cloth_canvas': ('bfb298', 1), 'paper_washi': ('efe7d6', 1), 'ceramic_glaze': ('cbd0c5', 1), 'bamboo_culm': ('7d7f52', 1), 'moss': ('4b5433', 1), 'ice': ('c4dcec', 1),
}
GLOW = {'glow_paper': 'ffbb66', 'glow_red': 'ff5a2a', 'glow_fire': 'ff9a3c'}      # emissive, plain colour * COLOR_0


def lin(hexa): return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name):
    """shared or glow material by name (created once). In Blender it shows the texture when it exists, else the palette colour. Exported without images."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); hexa = GLOW.get(name) or SHARED[name][0]; col = (*lin(hexa), 1)
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = .85; m.diffuse_color = col
    if name in GLOW: b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = 3
    return m


def textured_preview():
    """call just before preview renders and AFTER export: plugs the shared textures (when present) and COLOR_0 into the materials"""
    for m in bpy.data.materials:
        if m.name not in SHARED and m.name not in GLOW: continue
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
        nt.links.new(vc.outputs['Color'], mix.inputs['B']); f = os.path.join(TEX, m.name + '_col.webp')
        if os.path.exists(f): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); nt.links.new(t.outputs['Color'], mix.inputs['A'])
        else: mix.inputs['A'].default_value = m.diffuse_color
        nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])


def box_uv(ob, name=None):
    """box-projected UVs in the object's own space, scaled so that one texture tile covers the metres given in SHARED. Unwrap along the grain by hand where it matters."""
    me = ob.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); out = np.empty((len(me.loops), 2))
    for p in me.polygons:
        s = SHARED.get(name or (me.materials[p.material_index].name if me.materials else ''), ('', 2))[1]; n = np.abs(p.normal); ax = int(np.argmax(n)); a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for li in p.loop_indices: v = co[me.loops[li].vertex_index]; out[li] = v[a] / s, v[b] / s
    uv.data.foreach_set('uv', out.ravel())


def set_color(ob, rgb=(1, 1, 1)):
    """makes sure COLOR_0 ('Color', float corner colour, multiplicative tint * AO) exists, filled with rgb if new"""
    a = ob.data.color_attributes.get('Color')
    if a is None: a = ob.data.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.tile([*rgb, 1.], len(ob.data.loops)))
    ob.data.color_attributes.active_color = a; ob.data.color_attributes.render_color_index = list(ob.data.color_attributes).index(a); return a


def bake_ao(objs, dist=1.2, samples=24, strength=.75, floor=.35, ground=True, seed=1):
    """ray-traced ambient occlusion multiplied into COLOR_0 of the given objects (they all occlude each other). Objects must have an identity transform."""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for o in objs: k = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[i + k for i in p.vertices] for p in o.data.polygons]
    if ground: k = len(vs); vs += [Vector((x, y, -.02)) for x, y in ((-60, -60), (60, -60), (60, 60), (-60, 60))]; fs.append([k, k + 1, k + 2, k + 3])
    tree = BVHTree.FromPolygons(vs, fs); rng = np.random.default_rng(seed); u, w = rng.random(samples), rng.random(samples); r, t = np.sqrt(u), 2 * math.pi * w; H = [Vector((a * math.cos(b), a * math.sin(b), math.sqrt(1 - c))) for a, b, c in zip(r, t, u)]
    for o in objs:
        me = o.data; att = set_color(o); col = np.empty(len(me.loops) * 4); att.data.foreach_get('color', col); col = col.reshape(-1, 4); cache = {}; cn = me.corner_normals
        for li, l in enumerate(me.loops):
            n = Vector(cn[li].vector); k = (l.vertex_index, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if k not in cache:
                q = n.to_track_quat('Z', 'Y'); p = me.vertices[l.vertex_index].co + n * .012; occ = 0.
                for h in H: hit = tree.ray_cast(p, q @ h, dist); occ += 0 if hit[0] is None else 1 - (hit[3] / dist) ** 1.5
                cache[k] = max(floor, 1 - strength * occ / samples)
            col[li, :3] *= cache[k]
        att.data.foreach_set('color', col.ravel())


def empty(name, loc, parent, half=None, rot_z=0, **extras):
    """anchor exported as a node. half = half extents for anchor_room (Blender x, y, z)"""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc; e.rotation_euler.z = rot_z; e.parent = parent
    if half: e.scale = half
    for k, v in extras.items(): e[k] = v
    return e


def export(name, objs, anim=False, embed=False, **kw):
    """writes public/models/<name>.glb with the given top-level objects and their children. embed=True keeps the images of non-shared materials (leaf cards, faces)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive: c.select_set(True)
    path = os.path.join(MODELS, name + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=not anim, export_animations=anim, export_attributes=True, export_extras=True, export_lights=False, export_cameras=False,
                              export_vertex_color='NAME', export_vertex_color_name='Color', export_image_format='WEBP' if embed else 'NONE', export_image_quality=88, export_tangents=False, **kw)
    print(f'[export] {path} {os.path.getsize(path) / 1e6:.2f} MB'); return path


def preview(name, target=(0, 0, 1), dist=8, az=35, el=14, size=(960, 720), lens=50, sun=3.2, sky=('9fb8d4', .9), samples=24):
    """quick EEVEE render to docs/renders/<name>.jpg. az 0 looks at the front (-Y side)."""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in sc.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples = samples; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*lin(sky[0]), 1); bg.inputs[1].default_value = sky[1]
    s = bpy.data.objects.get('_sun')
    if not s: s = bpy.data.objects.new('_sun', bpy.data.lights.new('_sun', 'SUN')); sc.collection.objects.link(s); s.rotation_euler = (math.radians(50), 0, math.radians(35)); s.data.angle = .02
    s.data.energy = sun; c = bpy.data.objects.get('_cam')
    if not c: c = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); sc.collection.objects.link(c)
    a, e = math.radians(az), math.radians(el); t = Vector(target); c.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 2000; sc.camera = c
    sc.render.filepath = os.path.join(RENDERS, name + '.jpg'); bpy.ops.render.render(write_still=True); print('[preview]', sc.render.filepath)
