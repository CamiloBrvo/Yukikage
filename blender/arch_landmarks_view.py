"""Preview renders of cached landmarks: blender -b --factory-startup -P blender/arch_landmarks_view.py -- asset[:_lod1|:_col] name,tx,ty,tz,dist,az,el[,lens[,mood]] ...    mood: day | dusk | night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, tempfile, common as C, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; C.reset(); n, _, suf = a[0].partition(':')
with bpy.data.libraries.load(os.path.join(tempfile.gettempdir(), 'yukikage_landmarks', n + '.blend')) as (src, dst): dst.objects = [o for o in src.objects if o == n + suf or (o.startswith('anchor') and not suf)]
lamps = []
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    for s in o.material_slots:
        if s.material: s.material = C.mat(s.material.name.split('.')[0])
    if o.name.startswith('anchor_lamp'): lamps.append(o)
me = bpy.data.meshes.new('g'); me.from_pydata([(-150, -150, 0), (150, -150, 0), (150, 150, 0), (-150, 150, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); gm = bpy.data.materials.new('gm'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.55, .65, .78, 1); me.materials.append(gm); bpy.context.scene.collection.objects.link(g)
if 'bridge' in n: g.location.z = -.4
if suf != '_col': C.textured_preview()
if '--cull' in a: a.remove('--cull'); [setattr(m, 'use_backface_culling', True) for m in bpy.data.materials]
for i, l in enumerate(lamps): d = bpy.data.lights.new('l%d' % i, 'POINT'); d.color = (1, .55, .22); d.shadow_soft_size = .15; p = bpy.data.objects.new('l%d' % i, d); p.location = l.location; bpy.context.scene.collection.objects.link(p)
for s in a[1:]:
    p = s.split(','); mood = p[8] if len(p) > 8 else 'day'; sun, sky, e = {'day': (3., ('9fb8d4', .9), 0), 'dusk': (.8, ('5b86b8', .8), 60), 'night': (.25, ('28456e', .55), 110)}[mood]
    for l in bpy.data.lights:
        if l.type == 'POINT': l.energy = e
    bpy.context.scene.eevee.use_shadows = True; v = list(map(float, p[1:7])); C.preview('landmarks_' + p[0], v[:3], v[3], v[4], v[5], size=(960, 960) if '--sq' in a else (900, 1000), lens=float(p[7]) if len(p) > 7 else 50, sun=sun, sky=sky)
