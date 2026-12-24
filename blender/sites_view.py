"""Preview renders of the sites (EEVEE) into $SITES_OUT/<name>_<view>.jpg. View = front back side top eave far col mid, or px,py,pz/tx,ty,tz/lens; night and open are switches"""
import bpy, math, os
from mathutils import Vector
import common as C
OUT = os.environ.get('SITES_OUT', C.RENDERS)
VIEWS = {'front': (22, 9, 1.55), 'back': (205, 12, 1.55), 'side': (62, 8, 1.6), 'top': (30, 42, 1.6), 'far': (28, 8, 3.2), 'col': (30, 22, 1.7), 'mid': (24, 9, 2.), 'low': (-28, 2, 1.25)}


def light(name, kind, loc, energy, col, **k):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; [setattr(l, a, b) for a, b in k.items()]; return o


def shoot(n, d, views, assemble):
    C.reset(); sc = bpy.context.scene; tops = assemble(n, d); o = tops[0]; by = {t.name: t for t in tops}; co = by.get(n + '_col'); l1 = by.get(n + '_lod2') or by.get(n + '_lod1'); mid = by.get(n + '_lod1'); [setattr(q, 'hide_render', True) for q in tops[1:]]; C.textured_preview(); night = 'night' in views
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = 1100, 780; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 86
    w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); bg.inputs[0].default_value = (*C.lin('5f86b5' if night else 'a9c0da'), 1); bg.inputs[1].default_value = .3 if night else .75
    s = light('sun', 'SUN', (0, 0, 9), .5 if night else 2.8, C.lin('b9d0ff' if night else 'ffe9cf'), angle=.03); s.rotation_euler = (math.radians(48), 0, math.radians(38)); s.data.shadow_maximum_resolution = .002
    bb = [Vector(v) for v in o.bound_box]; lo = Vector(min(v[i] for v in bb) for i in range(3)); hi = Vector(max(v[i] for v in bb) for i in range(3)); c = (lo + hi) / 2; R = (hi - lo).length
    if 'noground' not in views:
        g = bpy.data.meshes.new('g'); g.from_pydata([(-90, -90, -.02), (90, -90, -.02), (90, 90, -.02), (-90, 90, -.02)], [], [(0, 1, 2, 3)]); g.materials.append(bpy.data.materials.new('gr')); g.materials[0].diffuse_color = (.8, .85, .92, 1); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
    for k in o.children:
        if k.name.startswith(('anchor_lamp', 'anchor_fire')): light('L', 'POINT', k.matrix_basis.translation, 60 if night else 26, C.lin('ffab5d'), shadow_soft_size=.12)
        if k.name.startswith('door_') and 'open' in views: k.location += k.matrix_basis.to_3x3() @ Vector((k['slide'], 0, 0))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .03; cam.data.clip_end = 900; i = 0
    if co:
        cm = bpy.data.materials.new('colview'); cm.use_nodes = True; nt = cm.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.75, .3, .12, 1); co.data.materials.clear(); co.data.materials.append(cm)
    for v in views:
        if v in ('open', 'night', 'noground'): continue
        if v in VIEWS: a, e, k = VIEWS[v]; f = 42; t = c.copy(); a, e = math.radians(a), math.radians(e); p = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R * k; nm = v
        else: p, t, f = v.split('/'); p, t, f = Vector(eval(p)), Vector(eval(t)), float(f); nm = f'x{i}'; i += 1
        o.hide_render = v in ('far', 'col', 'mid'); [setattr(k, 'hide_render', v == 'col' or (v in ('far', 'mid') and not k.name.startswith('door'))) for k in o.children]
        for t_ in tops[1:]: t_.hide_render = True
        if v == 'far' and l1: l1.hide_render = False
        if v == 'mid' and mid: mid.hide_render = False
        if v == 'col' and co: co.hide_render = False
        cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = os.path.join(OUT, f'{n}_{nm}{"_n" if night else ""}.jpg'); bpy.ops.render.render(write_still=True); print('[view]', sc.render.filepath, flush=True)
