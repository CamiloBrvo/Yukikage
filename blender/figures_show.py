"""Contact sheets of kit people made straight from the stored tiles.   Blender -b --factory-startup -P blender/figures_show.py -- <out.jpg> <columns> <spec> ...
spec = part+part+...[~zone=hex,...][@body][^scale[,headscale]]:shot[:clip[:time]][:lod]     env PX = tile height; shots: see SH"""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, hero_kit as K, figures_core as Q, rig as RIG
from mathutils import Matrix, Vector
TMP = '_show_%d' % os.getpid()
SH = {'front': (0, 4), 'q': (36, 7), 'ql': (-38, 7), 'back': (172, 12), 'backq': (140, 12), 'side': (90, 5), 'game': (150, 14), 'face': (0, 1), 'face3': (38, 3), 'face3l': (-38, 3), 'faces': (90, 2), 'faceb': (160, 15), 'torso': (24, 6), 'torsob': (195, 12), 'feet': (35, 14), 'hand': (-35, 12)}
TINT = {'main': 1, 'second': 2, 'accent': 3, 'hair': 4, 'skin': 5, 'inner': 6}


def tile_material(name, A):
    im = A['img'].astype(np.float32) / 255; I = {'col': K._image(name + '_c', im[..., :4], False), 'nrm': K._image(name + '_n', im[..., 4:7], True), 'orm': K._image(name + '_o', im[..., 7:10], True)}; m = K.material('m_' + name, I, alpha=True); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color']; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; nt.links.new(v.outputs['Color'], x.inputs['B']); nt.links.new(s.links[0].from_socket, x.inputs['A']); nt.links.new(x.outputs['Result'], s); return m


CACHE = {}; V_ = lambda *a: np.array(a)
def mesh(name, l, tint, body, arm, hs=1.):
    A = CACHE.get(name) or CACHE.setdefault(name, Q.load(name)); A = {"I0": 0, **A}; mt = bpy.data.materials.get('m_' + name) or tile_material(name, A)
    while f'P{l}' not in A and l: return None
    P = A[f'P{l}'].copy()
    if A['rigid']: n = len(P); A = dict(A); k = name.split('_')[1]; o = arm.data.bones['weapon_R']; P = P + V_(-.42, -.25, 1.05); A[f'I{l}'] = np.zeros((n, 1), int); A[f'W{l}'] = np.ones((n, 1))
    Z = A[f'Z{l}'].astype(int); I, W = A[f'I{l}'], A[f'W{l}']; P = Q.girth(P, I, W, Q.BODIES.get(body, {}))
    if hs != 1: k = (W * (np.isin(I, [H.BI[b] for b in ('head', 'hair1', 'hair2')]))).sum(1); h = np.array(RIG.CENTER['head'][0]); P += (P - h) * ((hs - 1) * k)[:, None]
    T = A[f'T{l}']; me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], T.tolist()); me.materials.append(mt); me.uv_layers.new(name='UVMap').data.foreach_set('uv', A[f'U{l}'].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); c = np.ones((len(T) * 3, 4)); tc = Q.colours({k: v for k, v in tint.items()})
    c[:, :3] = (A[f'C{l}'] * tc[Z][T]).reshape(-1, 3); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', c.ravel().astype(np.float32)); me.update(); me.normals_split_custom_set(A[f'N{l}'].reshape(-1, 3).tolist()); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for b in np.unique(I[W > 0]): g = ob.vertex_groups.new(name=H.BN[b]); m = (I == b) & (W > 0); [g.add([int(i)], float(w), 'REPLACE') for i, w in zip(np.nonzero(m)[0], W[m])]
    ob.parent = arm; ob.modifiers.new('A', 'ARMATURE').object = arm; return ob, len(T)


def load(p): im = bpy.data.images.load(p); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]


def main():
    OUT, COLS, *SPEC = sys.argv[sys.argv.index('--') + 1:]; S = int(os.environ.get('PX', 640)); C.reset(); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(C.MODELS, 'anims.glb')); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    if any(':home' in s or s.split(':')[2:3] and s.split(':')[2].startswith('h_') for s in SPEC) and os.path.exists(C.MODELS + '/anims_home.glb'): bpy.ops.import_scene.gltf(filepath=C.MODELS + '/anims_home.glb'); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    ACT = {a.name.split('.')[0]: a for a in bpy.data.actions}; arm = RIG.build('rig'); arm.animation_data_create()
    def sun(n, rot, e, col): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); sc.collection.objects.link(l); l.rotation_euler = [math.radians(a) for a in rot]; l.data.energy = e; l.data.color = col
    sun('_fill', (65, 0, -60), .7, (.7, .82, 1)); sun('_rim', (-60, 0, 20), 1.6, (.75, .85, 1)); T = []
    for sp in SPEC:
        q = sp.split(':'); who, shot, clip, t, l = (q + [''] * 4)[:5]; l = int(l or 0); who, *sc_ = who.split('^'); who, *bd = who.split('@'); who, *tn = who.split('~'); sc_ = [float(v) for v in sc_[0].split(',')] if sc_ else [1.]; tint = dict(v.split('=') for v in tn[0].split(',')) if tn else {}; tint.setdefault('skin', next((Q.tone(n[5:]) for n in who.split('+') if n.startswith('face_')), 'd3a488')); tint['shave'] = 'monk' if not 'hair_' in who or 'keshi' in who else 'crown' if 'hair_chonmage' in who else ''
        obs = [mesh(n, l, tint, bd[0] if bd else 'usual', arm, sc_[1] if len(sc_) > 1 else 1.) for n in who.split('+')]; obs = [o for o in obs if o]; print('[show]', sp[:70], [o[1] for o in obs], sum(o[1] for o in obs)); arm.scale = [sc_[0]] * 3
        for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)
        a = ACT.get(clip or ''); arm.animation_data.action = a
        if a:
            if a.slots: arm.animation_data.action_slot = a.slots[0]
            f = a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * float(t or 0); sc.frame_set(int(f), subframe=f % 1)
        bpy.context.view_layer.update(); az, el = SH[shot]; sq = shot.startswith(('face', 'feet', 'torso', 'hand')); k = dict(az=az, el=el, lens=50); s = sc_[0]; hs = sc_[1] if len(sc_) > 1 else 1.
        if shot.startswith('face'): h = arm.pose.bones['head']; k.update(target=tuple(arm.matrix_world @ (h.matrix @ h.bone.matrix_local.inverted() @ Vector((0, 0, 1.565 + .11 * hs)))), dist=1.05 * s * hs, lens=85)
        elif shot.startswith('torso'): k.update(target=(0, 0, 1.30 * s), dist=2. * s, lens=62)
        elif shot == 'feet': k.update(target=(0, 0, .28 * s), dist=1.7 * s, lens=60)
        elif shot == 'hand': k.update(target=tuple(arm.matrix_world @ arm.pose.bones['hand_R'].tail), dist=.62, lens=60)
        else: hp = arm.matrix_world @ arm.pose.bones['hips'].head; k.update(target=(hp.x * .6, hp.y * .6, .96 * s + (hp.z - .955 * s) * .7), dist=2.85 * s * (1 if shot != 'game' else 1))
        C.preview(TMP, size=(S, S) if sq else (int(S * .62), S), samples=16, sun=3.4, sky=('8fa9c9', .75), **k); T.append(load(os.path.join(C.RENDERS, TMP + '.jpg'))); [bpy.data.objects.remove(o[0]) for o in obs]
    c = int(COLS); W = max(a.shape[1] for a in T); Hh = max(a.shape[0] for a in T); rows = -(-len(T) // c); o = np.ones((rows * Hh, c * W, 4), np.float32)
    for i, a in enumerate(T): y, x = i // c * Hh, i % c * W + (W - a.shape[1]) // 2; o[y:y + a.shape[0], x:x + a.shape[1]] = a
    os.remove(os.path.join(C.RENDERS, TMP + '.jpg')); im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o[::-1].ravel()); im.file_format = 'JPEG'; im.filepath_raw = OUT; im.save(quality=90)


if __name__ == '__main__': main()
