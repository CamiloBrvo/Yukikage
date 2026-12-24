"""Contact sheets of an exported trees GLB: each species with its LODs next to a 1.78 m silhouette.  Blender -b --factory-startup -P blender/trees_preview.py -- glb out_dir name[,name] [close]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common as C
glb, out, names, *rest = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); sc = bpy.context.scene
for m in bpy.data.materials:
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: continue
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(vc.outputs[0], mx.inputs[7]); s = b.inputs['Base Color']; f = os.path.join(C.TEX, m.name + '_col.webp')
    tx = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' or l.to_node.type == 'MIX' for l in n.outputs[0].links)), None)
    if tx: nt.links.new(tx.outputs[0], mx.inputs[6])
    elif os.path.exists(f): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); nt.links.new(t.outputs[0], mx.inputs[6])
    else: mx.inputs[6].default_value = (*C.lin(C.SHARED.get(m.name, ('888888',))[0]), 1)
    nt.links.new(mx.outputs[2], s); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15
attr = {a.name for me in bpy.data.meshes for a in me.color_attributes}; print('colour attributes', attr)
for m in bpy.data.materials:
    for n in m.node_tree.nodes:
        if n.type == 'VERTEX_COLOR' and attr: n.layer_name = sorted(attr)[0]
tops = {o.name: o for o in sc.objects if o.parent is None}; allo = list(sc.objects)
def show(keep):
    for o in allo: r = o; 
    for o in allo:
        r = o
        while r.parent: r = r.parent
        o.hide_render = r.name not in keep
me = bpy.data.meshes.new('g'); me.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); gm = bpy.data.materials.new('gm'); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.62, .70, .82, 1); me.materials.append(gm)
bpy.ops.mesh.primitive_cylinder_add(radius=.22, depth=1.5, location=(0, 0, .75)); man = bpy.context.object; bpy.ops.mesh.primitive_uv_sphere_add(radius=.14, location=(0, 0, 1.64)); head = bpy.context.object; hm = bpy.data.materials.new('hm'); hm.use_nodes = True; next(n for n in hm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs[0].default_value = (.01, .01, .015, 1); [o.data.materials.append(hm) for o in (man, head)]; head.parent = man; head.matrix_parent_inverse = man.matrix_world.inverted()
for n in names.split(','):
    show({n}); H = max((o.matrix_world @ Vector(c)).z for o in allo if not o.hide_render and o.type == 'MESH' for c in o.bound_box)
    if 'close' in rest: man.location = (1.6, -1.2, .75); C.preview('../../' + os.path.relpath(out, C.ROOT) + f'/{n}_close', (0, 0, H * .55), H * .75, 25, -6, (900, 1000), 35, 2.6, ('8fa6c4', .8), 16) if False else C.preview(os.path.relpath(out, C.RENDERS) + f'/{n}_close', (0, 0, 1.75 + H * .16), 6.5, 25, -4, (900, 1000), 32, 2.6, ('8fa6c4', .8), 16); continue
    off = []; show({n, n + '_lod1', n + '_lod2'}); w = max(H * .72, 6.) if H < 12 else H * .6
    for i, k in enumerate((n, n + '_lod1', n + '_lod2')): tops[k].location.x = (i - 1) * w
    if n + '_col' in tops: pass
    man.location = (-1.5 * w + 1.2, -1.5, .75); C.preview(os.path.relpath(out, C.RENDERS) + f'/{n}', (0, 0, H * .47), max(H, 7.5) * 4.6, 0, 6, (1280, 560), 60, 2.6, ('8fa6c4', .8), 16)
    for k in (n, n + '_lod1', n + '_lod2'): tops[k].location.x = 0
