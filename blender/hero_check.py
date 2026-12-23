"""Numeric skin check of a hero GLB: every clip of anims.glb at 8 frames. For each frame: share of triangles whose area falls under 12 % (collapse), and edges stretched more than 2.6 times.  -- <glb>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, common as C
GLB = sys.argv[sys.argv.index('--') + 1]
C.reset(); bpy.ops.import_scene.gltf(filepath=GLB); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); body = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers) and len(o.data.vertices) > 9000][0]; keep = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(C.MODELS, 'anims.glb')); [bpy.data.objects.remove(o) for o in list(set(bpy.data.objects) - keep)]
me = body.data; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); R = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', R); R = R.reshape(-1, 3); arm.animation_data_create(); sc = bpy.context.scene
area = lambda P: np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); E = np.vstack([T[:, [0, 1]], T[:, [1, 2]]]); ln = lambda P: np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); a0, l0 = area(R), ln(R); ok, okl = a0 > 1e-7, l0 > .004; out = []
for a in sorted(bpy.data.actions, key=lambda a: a.name):
    arm.animation_data.action = a
    if a.slots: arm.animation_data.action_slot = a.slots[0]
    w = []
    for i in range(8):
        f = a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * i / 7; sc.frame_set(int(f), subframe=f % 1); ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.empty(len(R) * 3); ev.vertices.foreach_get('co', P); P = P.reshape(-1, 3); k = ln(P)[okl] / l0[okl]; j = np.argmax(k); w.append(((area(P)[ok] / a0[ok] < .12).mean() * 100, (k > 2.6).mean() * 100, k[j], *R[E[okl][j, 0]], i))
    m = max(w, key=lambda r: r[1]); out.append((m[1], f'{a.name:16s} collapsed {max(r[0] for r in w):5.2f} %  stretched {m[1]:5.2f} %  worst x{m[2]:.1f} at rest point ({m[3]:.2f} {m[4]:.2f} {m[5]:.2f}) frame {m[6]}/7'))
print(len(out), 'clips'); [print(s) for _, s in sorted(out, reverse=True)]
