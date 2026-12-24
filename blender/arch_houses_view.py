"""Preview renders of the houses (EEVEE) to docs/renders/houses_<name>_<view>.jpg. Used by houses.py --view name:front,eave,in"""
import bpy, math, os
from mathutils import Vector
import common as C
VIEWS = {'front': ((5.5, -12.5, 3.2), (0, 0, 3.), 35), 'street': ((-3.4, -9.5, 1.7), (.4, -1.5, 3.1), 26), 'back': ((-8, 11, 4.5), (0, 0, 2.8), 35), 'eave': ((2.6, -6.6, 1.8), (.3, -3.3, 3.2), 30), 'top': ((7, -9, 11), (0, 0, 4.5), 35), 'far': ((14, -34, 6), (0, 0, 3), 50),
         'in1': ((2.2, -2.9, 1.9), (-1.6, 2.2, 1.1), 20), 'in2': ((-1.4, 2.9, 2.), (1.4, -2.2, 1.1), 20), 'in3': ((2.6, 3.0, 2.), (-2.4, -1.6, 1.1), 20), 'in4': ((-2.4, -2.6, 2.), (2.4, 2.6, 1.0), 20), 'col': ((6.5, -10.5, 7), (0, 0, 3), 35)}


OWN = {('teahouse_a', 'in1'): ((-2.3, 2.0, 1.9), (1.4, -1.9, 1.15), 20), ('teahouse_a', 'in2'): ((2.4, -1.7, 2.1), (-1.2, 2.2, 1.35), 20), ('teahouse_a', 'in3'): ((.4, 2.5, 1.35), (.9, -2.3, 1.2), 22), ('teahouse_a', 'eave'): ((5.2, -5.4, 1.9), (1.2, -2.6, 2.9), 26), ('teahouse_a', 'in4'): ((1.9, 2.3, 2.), (-2.4, -.6, 1.3), 20), ('minka_a', 'in1'): ((3.6, -2.4, 2.0), (-1.8, 1.6, 1.2), 20), ('minka_a', 'in2'): ((3.4, 1.4, 2.), (-3, -1.4, 1.3), 20)}


def light(name, kind, loc, energy, col, **k):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; [setattr(l, a, b) for a, b in k.items()]; return o


def shoot(n, d, views, assemble):
    C.reset(); sc = bpy.context.scene; tops = assemble(n, d); o, co = tops[0], tops[-1]; l1 = tops[-2]; [setattr(q, 'hide_render', True) for q in tops[1:]]; C.textured_preview(); night = 'night' in views; views = [v for v in views if v != 'night']
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.eevee.use_raytracing = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = 1200, 800; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); bg.inputs[0].default_value = (*C.lin('5f86b5' if night else 'a9c0da'), 1); bg.inputs[1].default_value = .3 if night else .8
    s = light('sun', 'SUN', (0, 0, 9), .5 if night else 2.6, C.lin('b9d0ff' if night else 'ffe9cf'), angle=.03); s.rotation_euler = (math.radians(48), 0, math.radians(38)); g = bpy.data.meshes.new('g'); g.from_pydata([(-60, -60, -.02), (60, -60, -.02), (60, 60, -.02), (-60, 60, -.02)], [], [(0, 1, 2, 3)]); g.materials.append(bpy.data.materials.new('gr')); g.materials[0].diffuse_color = (.8, .85, .92, 1); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
    for c in o.children:
        if c.name.startswith(('anchor_lamp', 'anchor_fire')): light('L', 'POINT', c.matrix_basis.translation, 45 if night else 28, C.lin('ffab5d'), shadow_soft_size=.12)
        if c.name.startswith('door_') and 'open' in views: c.location += c.matrix_basis.to_3x3() @ Vector((c['slide'], 0, 0))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .03
    for v in views:
        if v == 'open': continue
        p, t, f = OWN[(n, v)] if (n, v) in OWN else VIEWS[v] if v in VIEWS else [x if i == 2 else tuple(x) for i, x in enumerate(eval(v))]; o.hide_render = v in ('far', 'col'); [setattr(c, 'hide_render', v in ('col',)) for c in o.children]; l1.hide_render = v != 'far'; co.hide_render = v != 'col'; cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f
        sc.render.filepath = os.path.join(C.RENDERS, f'houses_{n}_{v if v in VIEWS else "x"}{"_n" if night else ""}.jpg'); bpy.ops.render.render(write_still=True); print('[view]', sc.render.filepath)
VIEWS.update({'near1': ((-7.5, 7.5, 7.2), (-1.5, 3.6, 5.2), 35), 'near2': ((-6, 8, 5.2), (-2.6, 4.2, 3.2), 45)})
