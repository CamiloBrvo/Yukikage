"""Locked cameras for the hero, rendered from the EXPORTED glb with the real clips, so that two versions can be compared.
Blender -b --factory-startup -P blender/hero_view.py -- <samurai.glb> <out dir> [shot ...]    (no shot = the whole acceptance set). SCALE=.5 for drafts."""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from mathutils import Matrix, Vector
GLB, OUT, *SHOTS = sys.argv[sys.argv.index('--') + 1:]; SC = float(os.environ.get('SCALE', 1)); os.makedirs(OUT, exist_ok=True)
FULL = dict(target=(0, 0, .95), dist=3.5, lens=52, size=(720, 960))
# name: camera + clip and time (0..1). drawn: katana in the hand
CAM = {
    'silhouette_front': dict(FULL, az=0, el=4, black=1), 'silhouette_back': dict(FULL, az=180, el=8, black=1), 'silhouette_34': dict(FULL, az=40, el=6, black=1),
    'full_front': dict(FULL, az=0, el=4), 'full_34': dict(FULL, az=38, el=7), 'full_back': dict(FULL, az=172, el=12), 'full_34r': dict(FULL, az=-42, el=6), 'full_left': dict(FULL, az=90, el=5),
    'torso': dict(target=(0, 0, 1.30), dist=2.0, az=22, el=6, lens=62, size=(900, 900)), 'torso_back': dict(target=(0, 0, 1.28), dist=2.0, az=200, el=12, lens=62, size=(900, 900)),
    'face_front': dict(target=(0, -.02, 1.665), dist=1.0, az=0, el=0, lens=85, size=(900, 900), head=1), 'face_34': dict(target=(0, -.01, 1.665), dist=1.0, az=40, el=3, lens=85, size=(900, 900), head=1), 'face_34r': dict(target=(0, -.01, 1.665), dist=1.0, az=-40, el=3, lens=85, size=(900, 900), head=1), 'face_profile': dict(target=(0, .01, 1.675), dist=1.1, az=90, el=1, lens=85, size=(900, 900), head=1), 'head_back': dict(target=(0, .02, 1.70), dist=1.2, az=165, el=14, lens=80, size=(900, 900), head=1),
    'hand_grip': dict(clip='c_idle', az=-35, el=12, dist=.62, lens=60, size=(900, 900), hand='hand_R', drawn=1), 'hand_grip2': dict(clip='c_idle', az=60, el=5, dist=.62, lens=60, size=(900, 900), hand='hand_R', drawn=1), 'hand_L': dict(clip='idle', az=40, el=25, dist=.62, lens=60, size=(900, 900), hand='hand_L'), 'legs': dict(target=(0, 0, .38), dist=2.0, az=28, el=8, lens=62, size=(900, 900)), 'sode': dict(clip='idle', az=75, el=12, dist=.95, lens=60, size=(900, 900), hand='forearm_L'),
    'hip_R': dict(clip='idle', target=(0, 0, .90), az=-140, el=6, dist=1.5, lens=60, size=(900, 900)), 'rest_hip_R': dict(clip=None, target=(0, 0, .90), az=-140, el=6, dist=1.5, lens=60, size=(900, 900)),
    'rest_front': dict(FULL, az=0, el=4, clip=None), 'rest_34': dict(FULL, az=38, el=7, clip=None), 'rest_back': dict(FULL, az=180, el=8, clip=None),
}
STRIP = ('idle', 'walk', 'jog', 'sprint', 'attack1', 'attack2', 'attack3', 'heavy', 'climb_up', 'climb_idle', 'hang_idle', 'mantle', 'sit', 'roll', 'block', 'swim', 'sit_bench', 'death', 'draw', 'vault', 'fall', 'pray', 'c_idle', 'c_run', 'land_hard', 'drink')
DEFAULT = ['silhouette_front', 'silhouette_back', 'full_front', 'full_34', 'full_back', 'torso', 'face_front', 'face_34', 'face_profile', 'hand_grip'] + ['strip_' + s for s in ('idle', 'walk', 'sprint', 'attack1', 'climb_up', 'sit')]
SHOTS = SHOTS or DEFAULT
DRAWN = ('attack', 'heavy', 'block', 'c_')
C.reset(); bpy.ops.import_scene.gltf(filepath=GLB); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); kat = next(o for o in bpy.data.objects if o.name.startswith('katana')); hat = next(o for o in bpy.data.objects if o.name.startswith('hat')); keep = set(bpy.data.objects); kat.parent = None
bpy.ops.import_scene.gltf(filepath=os.path.join(C.MODELS, 'anims.glb'))
for o in list(set(bpy.data.objects) - keep): bpy.data.objects.remove(o)
sc = bpy.context.scene; arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Icosphere'): o.hide_render = True
ACT = {a.name.split('.')[0]: a for a in bpy.data.actions}
for m in bpy.data.materials:                                                     # COLOR_0 * texture, as the engine does
    if not m.node_tree: continue
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: continue
    s = b.inputs['Base Color']; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; nt.links.new(v.outputs['Color'], x.inputs['B']); tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name in ('Base Color', 'A', 'B', 'Color1', 'Color2', 'Vector') and l.to_node.type != 'NORMAL_MAP' for l in n.outputs['Color'].links)), None)
    n0 = m.name.split('.')[0]
    if tex and n0 not in C.SHARED: nt.links.new(tex.outputs['Color'], x.inputs['A'])
    else:
        f = os.path.join(C.TEX, n0 + '_col.webp')
        if n0 in C.SHARED and os.path.exists(f): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); nt.links.new(t.outputs['Color'], x.inputs['A'])
        else: x.inputs['A'].default_value = (*C.lin(C.SHARED[n0][0]), 1) if n0 in C.SHARED else tuple(s.default_value)
    nt.links.new(x.outputs['Result'], s)
def sun(n, rot, e, col): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); sc.collection.objects.link(l); l.rotation_euler = [math.radians(a) for a in rot]; l.data.energy = e; l.data.color = col; return l
sun('fill', (65, 0, -60), .7, (.7, .82, 1)); sun('rim', (-60, 0, 20), 1.6, (.75, .85, 1))
def pose(clip, t):
    if clip is None: arm.animation_data.action = None; [setattr(b, 'matrix_basis', Matrix.Identity(4)) for b in arm.pose.bones]; bpy.context.view_layer.update(); return
    a = ACT[clip]; arm.animation_data.action = a
    if hasattr(arm.animation_data, 'action_slot') and a.slots: arm.animation_data.action_slot = a.slots[0]
    f = a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * t; sc.frame_set(int(f), subframe=f % 1)
def weapon(hand):
    b = arm.pose.bones['weapon_R' if hand else 'saya']; kat.matrix_world = arm.matrix_world @ b.matrix @ Matrix.Translation((0, 0 if hand else -.115, 0)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
def shoot(path, black=0, **k):
    """black: flat silhouette"""
    if black: sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'SINGLE'; sc.display.shading.single_color = (0, 0, 0); sc.display.shading.background_type = 'WORLD' if False else 'VIEWPORT'; sc.display.shading.background_color = (.8, .85, .9)
    k['size'] = tuple(int(s * SC) for s in k['size']); C.preview('_hero_tmp', samples=16, sun=3.4, sky=('8fa9c9', .75), **k) if not black else flat(**k); os.replace(os.path.join(C.RENDERS, '_hero_tmp.jpg'), path)
def flat(target, dist, az, el, lens, size):
    bpy.data.worlds[0].color = (.8, .85, .9) if bpy.data.worlds else None; C_ = bpy.data.objects.get('_cam') or bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam'))
    if C_.name not in sc.collection.objects: sc.collection.objects.link(C_)
    a, e = math.radians(az), math.radians(el); t = Vector(target); C_.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist; C_.rotation_euler = (t - C_.location).to_track_quat('-Z', 'Y').to_euler(); C_.data.lens = lens; sc.camera = C_; sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = os.path.join(C.RENDERS, '_hero_tmp.jpg'); bpy.ops.render.render(write_still=True)
if not bpy.data.worlds: sc.world = bpy.data.worlds.new('w')
def load(p): im = bpy.data.images.load(p); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def save(o, p): im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o[::-1].ravel()); im.file_format = 'JPEG'; im.filepath_raw = p; im.save(quality=88); bpy.data.images.remove(im)
for n in SHOTS:
    hat.hide_render = not n.endswith('_hat'); tk = bpy.data.objects.get('topknot')
    if tk: tk.hide_render = not hat.hide_render
    key = n.removesuffix('_hat')
    if key.startswith('strip'):
        clip = key.split('_', 1)[1]; T = []; tmp = os.path.join(OUT, '_t.jpg')
        for i in range(8):
            pose(clip, i / 8 if clip in ('idle', 'walk', 'jog', 'sprint', 'climb_up', 'sit') else i / 7); weapon(clip.startswith(DRAWN) or clip == 'block'); hp = arm.pose.bones['hips'].head; shoot(tmp, target=(hp.x * .7, hp.y * .7, .95 + (hp.z - .95) * .8 + .15 * clip.startswith(('climb', 'hang', 'attack', 'heavy'))), dist=4.1, az=(150 if clip.startswith(('climb', 'hang')) else 48), el=8, lens=50, size=(320, 420)); T.append(load(tmp))
        os.remove(tmp); save(np.concatenate([np.concatenate(T[:4], 1), np.concatenate(T[4:], 1)], 0), os.path.join(OUT, key + '.jpg')); continue
    if '@' in key:                                                               # free shot: clip@time@bone@azimuth@elevation@distance[@d = drawn]
        q = key.split('@'); k = dict(clip=q[0], t=float(q[2 - 1]), hand=q[2], az=float(q[3]), el=float(q[4]), dist=float(q[5]), lens=60, size=(800, 800), drawn=len(q) > 6)
    else: k = dict(CAM[key])
    pose(k.pop('clip', 'idle'), k.pop('t', 0.)); weapon(k.pop('drawn', 0)); h = k.pop('hand', None)
    if h: b = arm.pose.bones[h]; k['target'] = tuple(b.tail)
    if k.pop('head', 0): b = arm.pose.bones['head']; k['target'] = tuple(b.matrix @ b.bone.matrix_local.inverted() @ Vector(k['target']))
    shoot(os.path.join(OUT, n + '.jpg'), **k)
