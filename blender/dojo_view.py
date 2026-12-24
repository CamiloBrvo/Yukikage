"""Preview renders of a cached part of the dojo: blender -b --factory-startup -P blender/dojo_view.py -- <part> <object[,object]> name:tx,ty,tz,dist,az,el[,lens[,mood]] ...   or name:@x,y,z>lx,ly,lz[,lens[,mood]] (eye > look)
--cull shows back faces as holes, --open slides the doors. Files go to $DOJO_TMP."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, common as C, dojo as D, dojo_tex as T
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; op = [x for x in a if x.startswith('--')]; a = [x for x in a if not x.startswith('--')]; C.reset(); T.materials(); D.load(a[0]); at = {n.split('@')[0]: tuple(map(float, (n.split('@') + ['0;0;0'])[1].split(';'))) for n in a[1].split(',')}; names = list(at); sc = bpy.context.scene
for o in list(sc.objects):
    r = o
    while r.parent: r = r.parent
    if r.name not in names: bpy.data.objects.remove(o)
for n, p in at.items(): sc.objects[n].location = p
if '--open' in op:
    for o in sc.objects:
        if 'slide' in o: o.location += o.rotation_euler.to_matrix() @ Vector((o['slide'], 0, 0))
C.SHARED.pop('cloth_dojo'), C.SHARED.pop('skin_dojo_floor')
if not names[0].endswith('_col'): C.textured_preview()
for n in ('cloth_dojo', 'skin_dojo_floor'):
    m = bpy.data.materials.get(n); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); l = b.inputs['Base Color'].links[0]; src = l.from_socket; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; nt.links.new(src, mx.inputs['A']); nt.links.new(v.outputs['Color'], mx.inputs['B']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
if '--cull' in op: [setattr(m, 'use_backface_culling', True) for m in bpy.data.materials]
me = bpy.data.meshes.new('g'); me.from_pydata([(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); gm = bpy.data.materials.new('gm'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.6, .7, .82, 1); me.materials.append(gm); sc.collection.objects.link(g)
for i, l in enumerate([o for o in sc.objects if o.name.startswith('anchor_lamp')]): d = bpy.data.lights.new('l%d' % i, 'POINT'); d.color = (1, .58, .26); d.shadow_soft_size = .2; p = bpy.data.objects.new('l%d' % i, d); p.location = l.matrix_world.translation - Vector((0, 0, .5 if l.location.z > 3 else 0)); sc.collection.objects.link(p)
C.RENDERS = os.environ['DOJO_TMP']
for s in a[2:]:
    n, p = s.split(':'); 
    if p[0] == '@': e, q = p[1:].split('>'); q = q.split(','); e = Vector(map(float, e.split(','))); t = Vector(map(float, q[:3])); d = e - t; v = [*t, d.length, math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(d.z / d.length))]; r = q[3:]
    else: q = p.split(','); v = list(map(float, q[:6])); r = q[6:]
    mood = r[1] if len(r) > 1 else 'day'; sun, sky, el = {'day': (3., ('9fb8d4', .9), 60), 'in': (3.5, ('9fb8d4', 1.2), 260), 'dusk': (.8, ('5b86b8', .8), 220), 'night': (.25, ('28456e', .55), 320)}[mood]
    for l in bpy.data.lights:
        if l.type == 'POINT': l.energy = el
    C.preview(n, v[:3], v[3], v[4], v[5], size=(1200, 800), lens=float(r[0]) if r else 50, sun=sun, sky=sky, samples=20); 
