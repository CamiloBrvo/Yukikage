"""Poses of the hero as plain numpy: every clip of anims.glb sampled at 8 frames, as skinning matrices (rest -> posed) in Blender space, cached in $TMPDIR. Used to fit the grip, to test the weights without an export, and by hero_try.py.
skin(P, W, M) is linear blend skinning, the same as in the engine (4 influences)."""
import bpy, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H
N = 8; SRC = os.path.join(C.MODELS, 'anims.glb')


def clips():
    """{clip: N x bones x 4 x 4}, bones ordered as H.BN"""
    f = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'yk_poses_{int(os.path.getmtime(SRC))}.npz')
    if os.path.exists(f): return dict(np.load(f))
    keep = set(bpy.data.objects); acts = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=SRC); new = [o for o in bpy.data.objects if o not in keep]; arm = next(o for o in new if o.type == 'ARMATURE'); sc = bpy.context.scene; arm.animation_data_create(); [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]; out = {}
    rest = {b.name: np.linalg.inv(np.array(b.matrix_local)) for b in arm.data.bones}
    for a in [a for a in bpy.data.actions if a not in acts]:
        arm.animation_data.action = a
        if a.slots: arm.animation_data.action_slot = a.slots[0]
        M = []
        for i in range(N): t = a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * i / (N - 1); sc.frame_set(int(t), subframe=t % 1); M.append([np.array(arm.pose.bones[n].matrix) @ rest[n] for n in H.BN])
        out[a.name.split('.')[0]] = np.array(M)
    [bpy.data.objects.remove(o) for o in new]; [bpy.data.actions.remove(a) for a in list(bpy.data.actions) if a not in acts]; np.savez(f, **out); return out


def top4(W): W = W.copy(); i = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, i, 0, 1); W[W < .012] = 0; return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def skin(P, W, M): A = np.einsum('nb,bij->nij', W, M); return np.einsum('nij,nj->ni', A[:, :3, :3], P) + A[:, :3, 3], A[:, :3, :3]
