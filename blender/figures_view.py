"""Contact sheets of the figures from their exported GLBs, with the real clips.
Blender -b --factory-startup -P blender/figures_view.py -- <out.jpg> <columns> <name>:<shot>[:<clip>[:<time 0..1>]] ...     env S = pixels per tile height (default 640)
shots: front q ql back side face face3 faces low up"""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Matrix, Vector
OUT, COLS, *SPEC = sys.argv[sys.argv.index('--') + 1:]; S = int(os.environ.get('PX', 640))
SH = {'front': (0, 4), 'q': (36, 7), 'ql': (-38, 7), 'back': (172, 12), 'backq': (140, 12), 'side': (90, 5), 'low': (30, -4), 'up': (30, 40), 'face': (0, 1), 'face3': (38, 3), 'face3l': (-38, 3), 'faces': (90, 2), 'faceb': (160, 15), 'torso': (20, 6), 'torsob': (195, 12), 'feet': (35, 14)}
def load(p): im = bpy.data.images.load(p); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def tint_all():
    for m in bpy.data.materials:
        if not m.node_tree or m.get('_done'): continue
        m['_done'] = 1; nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b is None: continue
        s = b.inputs['Base Color']; n0 = m.name.split('.')[0]; tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; nt.links.new(v.outputs['Color'], x.inputs['B'])
        f = os.path.join(C.TEX, n0 + '_col.webp')
        if tex and n0 not in C.SHARED: nt.links.new(tex.outputs['Color'], x.inputs['A'])
        elif n0 in C.SHARED and os.path.exists(f): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); nt.links.new(t.outputs['Color'], x.inputs['A'])
        else: x.inputs['A'].default_value = (*C.lin(C.SHARED[n0][0]), 1) if n0 in C.SHARED else tuple(s.default_value)
        nt.links.new(x.outputs['Result'], s)
C.reset(); sc = bpy.context.scene; R = {}; bpy.ops.import_scene.gltf(filepath=os.path.join(C.MODELS, 'anims.glb')); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; ACT = {a.name.split('.')[0]: a for a in bpy.data.actions}
def get(name):
    if name in R: return R[name]
    k = set(bpy.data.objects); f = 'figures' if name == 'cat' else name; bpy.ops.import_scene.gltf(filepath=os.path.join(C.MODELS, f + '.glb')); new = [o for o in bpy.data.objects if o not in k]; arm = next(o for o in new if o.type == 'ARMATURE'); kat = next((o for o in new if o.name.startswith('katana')), None)
    if name == 'cat': [ACT.__setitem__(a.name.split('.')[0], a) for a in bpy.data.actions if a.name.startswith('cat_')]
    for o in new:
        if o.name.startswith('Icosphere') or o.name.startswith('broom') : bpy.data.objects.remove(o)
    new = [o for o in new if o.name in bpy.data.objects] if False else [o for o in bpy.data.objects if o not in k]; arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]; arm.animation_data.action = None; tint_all(); R[name] = (arm, kat, new); return R[name]
def sun(n, rot, e, col): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); sc.collection.objects.link(l); l.rotation_euler = [math.radians(a) for a in rot]; l.data.energy = e; l.data.color = col
T = []
for sp in SPEC:
    name, shot, clip, t = (sp.split(':') + ['', ''])[:4] if sp.count(':') < 3 else sp.split(':'); arm, kat, objs = get(name)
    for n, (_, _, os_) in R.items():
        for o in os_: o.hide_render = n != name or (o.name.startswith('hat') and shot.endswith('h'))
    shot = shot.removesuffix('h')
    for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)
    a = ACT.get(clip); arm.animation_data.action = a
    if a:
        if a.slots: arm.animation_data.action_slot = a.slots[0]
        f = a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * float(t or 0); sc.frame_set(int(f), subframe=f % 1)
    bpy.context.view_layer.update()
    if kat: hand = clip.startswith(('attack', 'heavy', 'block', 'c_', 'e_')); b = arm.pose.bones['weapon_R' if hand else 'saya']; kat.parent = None; kat.matrix_world = arm.matrix_world @ b.matrix @ Matrix.Translation((0, 0 if hand else -.115, 0)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    if '_fill' not in bpy.data.objects: sun('_fill', (65, 0, -60), .7, (.7, .82, 1)); sun('_rim', (-60, 0, 20), 1.6, (.75, .85, 1))
    az, el = SH[shot]; sq = name == 'cat' or shot.startswith(('face', 'feet', 'torso')); k = dict(az=az, el=el, lens=50)
    if name == 'cat': k.update(target=(0, .06, .17), dist=1.15 if not shot.startswith('face') else .62, lens=60); k['target'] = tuple(arm.matrix_world @ arm.pose.bones['head'].matrix @ Vector((0, .02, 0))) if shot.startswith('face') else k['target']
    elif shot.startswith('face'): h = arm.pose.bones['head']; k.update(target=tuple(arm.matrix_world @ (h.matrix @ h.bone.matrix_local.inverted() @ Vector((0, 0, 1.675)))), dist=1.25, lens=85)
    elif shot.startswith('torso'): k.update(target=(0, 0, 1.33), dist=2., lens=58)
    elif shot == 'feet': k.update(target=(0, 0, .22), dist=1.5, lens=60)
    else: hp = arm.matrix_world @ arm.pose.bones['hips'].head; k.update(target=(hp.x * .6, hp.y * .6, .94 * arm.scale[0] + (hp.z - .955 * arm.scale[0]) * .7), dist=2.95 * arm.scale[0])
    C.preview('_fig_tmp', size=(S, S) if sq else (int(S * .72), S), samples=16, sun=3.4, sky=('8fa9c9', .75), **k); T.append(load(os.path.join(C.RENDERS, '_fig_tmp.jpg')))
os.remove(os.path.join(C.RENDERS, '_fig_tmp.jpg')); c = int(COLS); W = max(a.shape[1] for a in T); Hh = max(a.shape[0] for a in T); rows = -(-len(T) // c); o = np.ones((rows * Hh, c * W, 4), np.float32)
for i, a in enumerate(T): y, x = i // c * Hh, i % c * W + (W - a.shape[1]) // 2; o[y:y + a.shape[0], x:x + a.shape[1]] = a
im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o[::-1].ravel()); im.file_format = 'JPEG'; im.filepath_raw = OUT; im.save(quality=90)
