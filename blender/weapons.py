"""Weapons of the bandits: spear, club, bow, arrow, quiver, knife -> public/models/weapons.glb
Blender -b --factory-startup -P blender/weapons.py [-- preview]
Same socket convention as the katana: origin = middle of the right palm (bow: LEFT palm, arrow: its nock, quiver: the chest bone, back side), glTF +Y (Blender +Z) = towards the point (bow: upper limb), glTF +Z (Blender -Y) = cutting edge (bow: towards the target)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math, random, numpy as np, common as C
from mathutils import Vector as V, Matrix
random.seed(7); C.reset(); PI2 = 2 * math.pi
STEEL = bpy.data.materials.new('metal_steel'); STEEL.use_nodes = True; _b = next(n for n in STEEL.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); _b.inputs['Base Color'].default_value = (*C.lin('b9c3cd'), 1); _b.inputs['Metallic'].default_value = .85; _b.inputs['Roughness'].default_value = .28
M = lambda n: STEEL if n == 'metal_steel' else C.mat(n)


def mesh(name, vs, fs, mat, col=(1, 1, 1), smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(M(mat)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = smooth
    C.set_color(ob, col); return ob


def tube(mat, pts, n=8, col=(1, 1, 1), flat=1., grain=1.0, cap=True, smooth=True):
    """pts: [(centre, radius)] ; flat squashes the section along Blender Y"""
    vs, fs = [], []
    for i, (c, r) in enumerate(pts):
        a, b = V(pts[max(0, i - 1)][0]), V(pts[min(len(pts) - 1, i + 1)][0]); z = (b - a).normalized(); x = V((1, 0, 0)); x = (x - z * x.dot(z)).normalized(); y = z.cross(x)
        for k in range(n): t = PI2 * (k + .5) / n; vs.append(V(c) + x * math.cos(t) * r + y * math.sin(t) * r * flat)
    for i in range(len(pts) - 1):
        for k in range(n): j = (k + 1) % n; fs.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    if cap: fs += [tuple(range(n - 1, -1, -1)), tuple(range((len(pts) - 1) * n, len(pts) * n))]
    ob = mesh('t', vs, fs, mat, col, smooth); return ob


def blade(L, w, t, z0=0., curve=0., both=False, col=(1, 1, 1), y0=0.):
    """steel blade along +Z, edge towards -Y (both: double edge). Diamond section, rows closer near the point"""
    vs, fs = [], []; ks = [0, .25, .5, .7, .82, .91, .97, 1.0]
    for k in ks:
        z = z0 + L * k; tip = max(0.02, 1 - max(0, (k - .7) / .3) ** 1.7) if not both else max(.02, math.sin(math.pi * min(1, .28 + .72 * k)) ** .8 if k > .3 else .78 + .22 * k / .3); c = y0 + curve * k * k
        e, b = c - w * .55 * tip, c + w * .45 * (tip if both else 1 - max(0, (k - .86) / .14) * .9); m = (e + b) / 2; h = t * (.35 + .65 * tip) / 2
        vs += [(0, e, z), (h, m + (b - m) * .35, z), (h * .55 if not both else 0, b, z), (-h * .55 if not both else 0, b, z), (-h, m + (b - m) * .35, z)]
    n = 5
    for i in range(len(ks) - 1):
        for k in range(n): j = (k + 1) % n; fs.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    fs += [tuple(range(n - 1, -1, -1)), tuple(range((len(ks) - 1) * n, len(ks) * n))]; return mesh('b', vs, fs, 'metal_steel', col, False)


def wrap(mat, z0, z1, r, n=7, col=(1, 1, 1), tight=.018, ec=lambda z: (0, 0)):
    """rings of cord"""
    out = []; z = z0
    while z < z1: c = ec(z); out.append(tube(mat, [((c[0], c[1], z), r * .97), ((c[0], c[1], z + tight * .5), r * 1.09), ((c[0], c[1], z + tight * .98), r * .97)], n, col, cap=False)); z += tight
    return out


def join(name, obs, sharp=38):
    """one mesh per material under one node, grain along the length"""
    for o in obs:
        me = o.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); s = C.SHARED.get(me.materials[0].name, ('', 1))[1]
        for p in me.polygons:
            for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; a = math.atan2(v.y, v.x + 1e-6); uv.data[li].uv = (v.z / s * 1.0, (a / PI2 + .5) * .35)
            us = [uv.data[li].uv.y for li in p.loop_indices]
            if max(us) - min(us) > .175:
                for li in p.loop_indices:
                    if uv.data[li].uv.y < .175: uv.data[li].uv.y += .35
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.object; ob.name = ob.data.name = name
    b = ob.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); bpy.ops.mesh.customdata_custom_splitnormals_clear() if ob.data.has_custom_normals else None; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sharp)); C.bake_ao([ob], dist=.12, samples=20, strength=.7, floor=.45, ground=False); return ob


def spear():
    """yari: 2.35 m, oak shaft, long straight blade under a red tassel"""
    w = .0145; P = [((0, 0, z), w * (1 + .02 * math.sin(z * 9))) for z in np.linspace(-.78, 1.18, 15)]; o = [tube('wood_dark', P, 10, (1.25, 1.12, 1.0))]
    o += [tube('metal_dark', [((0, 0, -.86), .010), ((0, 0, -.845), .017), ((0, 0, -.75), .0175)], 10), tube('metal_dark', [((0, 0, 1.12), .0172), ((0, 0, 1.24), .0165), ((0, 0, 1.262), .021), ((0, 0, 1.275), .012)], 10)]
    o += wrap('fabric_red', 1.02, 1.12, .0165, 8, (.8, .8, .8)) + wrap('straw', .42, .60, .0158, 8, (.55, .5, .45)) + wrap('straw', -.10, .10, .0158, 8, (.55, .5, .45)); o.append(blade(.31, .036, .014, 1.265, 0, True))
    for i in range(16):      # tassel
        a = PI2 * i / 16; r = .017; q = [(V((math.cos(a) * (r + .018 * k + .010 * math.sin(i * 5)), math.sin(a) * (r + .018 * k), 1.115 - .115 * k - .012 * math.sin(i * 2.3) * k)), .0062 * (1 - .45 * k)) for k in (0, .35, .7, 1)]; o.append(tube('fabric_red', q[::-1], 5, (1, .85, .85)))
    return join('spear', o)


def club():
    """kanabo: octagonal oak, iron bands and studs, 1.32 m"""
    prof = [(-.40, .020), (-.385, .031), (-.355, .031), (-.34, .0205), (.12, .0215), (.18, .026), (.34, .036), (.58, .046), (.80, .052), (.90, .052), (.925, .044)]; o = [tube('wood_dark', [((0, 0, z), r) for z, r in prof], 8, (1.05, .95, .88), smooth=False)]
    R = lambda z: float(np.interp(z, [p[0] for p in prof], [p[1] for p in prof]))
    for z in (.30, .60, .87): o.append(tube('metal_dark', [((0, 0, z - .017), R(z) * .99), ((0, 0, z - .014), R(z) + .006), ((0, 0, z + .014), R(z) + .006), ((0, 0, z + .017), R(z) * .99)], 8, cap=False, smooth=False))
    o.append(tube('metal_dark', [((0, 0, .918), .046), ((0, 0, .935), .040), ((0, 0, .945), .02)], 8, smooth=False)); o += wrap('fabric_indigo', -.32, .10, .0215, 8, (.8, .8, .85), .022)
    for zi, z in enumerate((.38, .45, .52, .67, .735, .80)):
        for k in range(8):
            if (k + zi) % 2: continue
            a = PI2 * (k + 0.) / 8 + PI2 / 16 * 0; r = R(z) * .97; d = V((math.cos(a), math.sin(a), 0)); c = d * r * .96 + V((0, 0, z)); u = V((0, 0, 1)); s = d.cross(u); vs = [c + (u * math.cos(t) + s * math.sin(t)) * .0125 for t in [PI2 * i / 6 for i in range(6)]] + [c + d * .010 + (u * math.cos(t) + s * math.sin(t)) * .008 for t in [PI2 * i / 6 for i in range(6)]] + [c + d * .021]
            o.append(mesh('s', vs, [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)] + [(i + 6, 12, (i + 1) % 6 + 6) for i in range(6)], 'metal_dark', (1.2, 1.2, 1.2)))
    return join('club', o)


def bow_curve(z):
    """offset towards the archer (Blender +Y): asymmetric, tips turned forward"""
    k = z / 1.18 if z > 0 else -z / .80; return .20 * k ** 1.75 - .075 * max(0, (k - .80) / .20) ** 2


def bow():
    zs = np.concatenate([np.linspace(-.80, 0, 12), np.linspace(0, 1.18, 16)[1:]]); r = lambda z: .0145 - .0070 * (z / 1.18 if z > 0 else -z / .80) ** 1.5; o = [tube('wood_dark', [((0, bow_curve(z), z), r(z)) for z in zs], 8, (.62, .40, .34), flat=.72)]
    at = lambda z: (0, bow_curve(z)); o += wrap('fabric_red', -.065, .065, .0165, 8, (.7, .7, .7), .016, at)
    for z in (-.60, -.36, .30, .55, .82, 1.02): o += wrap('straw', z, z + .034, r(z) * 1.06, 8, (.9, .85, .75), .0115, at)
    for z in (-.80, 1.18): o.append(tube('straw', [((0, bow_curve(z), z - .012), .0085), ((0, bow_curve(z), z + .012), .0075)], 6, (.8, .75, .7)))
    b = join('bow', o); b['tip_top'] = [0, 1.18, -bow_curve(1.18)]; b['tip_low'] = [0, -.80, -bow_curve(.80 * -1)]; return b


def feathers(z0, z1, col, n=3):
    out = []
    for i in range(n):
        a = PI2 * i / n + .5; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)) * .0009; q = [(z0, .004), (z0 + .012, .017), (z1 - .03, .014), (z1, .004)]
        for e in (1, -1):
            vs = [d * .003 + V((0, 0, z)) + s * e for z, _ in q] + [d * w + V((0, 0, z)) + s * e for z, w in q]; k = len(q); fs = [(j, j + 1, j + 1 + k, j + k) if e < 0 else (j, j + k, j + 1 + k, j + 1) for j in range(k - 1)]; out.append(mesh('f', vs, fs, 'plaster_white', col, False))
    return out


def arrow(name='arrow'):
    o = [tube('wood_light', [((0, 0, z), .0040) for z in (0, .2, .4, .6, .84)], 6, (1.1, 1, .9)), tube('metal_dark', [((0, 0, .835), .0046), ((0, 0, .852), .0046)], 6), tube('fabric_red', [((0, 0, .185), .0046), ((0, 0, .20), .0046)], 6)] + feathers(.03, .18, (.95, .92, .86)); o.append(blade(.055, .016, .007, .848, 0, True)); return join(name, o)


def quiver():
    """on the back: lacquered case with seven arrows. Origin at the middle of the case; it leans over the right shoulder in the engine"""
    o = [tube('wood_dark', [((0, 0, -.27), .036), ((0, 0, -.26), .042), ((0, 0, .10), .050), ((0, 0, .115), .054), ((0, 0, .13), .050)], 10, (.55, .42, .4)), tube('metal_dark', [((0, 0, .128), .046), ((0, 0, .129), .002)], 10, (.2, .2, .2), cap=False)] + wrap('fabric_red', -.17, -.13, .0455, 10, (.8, .8, .8), .013) + wrap('fabric_red', .03, .07, .0495, 10, (.8, .8, .8), .013)
    for i in range(7):
        a = i * 2.4; r = .010 + .028 * (i / 7) ** .5; x, y = math.cos(a) * r, math.sin(a) * r; lean = V((x * 1.6, y * 1.6, 0)); L = .235 + .02 * math.sin(i * 3.1); parts = [tube('wood_light', [((0, 0, 0), .004), ((0, 0, L), .004)], 5, (1.1, 1, .9))] + feathers(L - .15, L - .01, (.95, .92, .86))
        T = Matrix.Translation(V((x, y, .09))) @ V((0, 0, 1)).rotation_difference(V((lean.x, lean.y, .45)).normalized()).to_matrix().to_4x4()
        for p in parts: p.data.transform(T)
        o += parts
    return join('quiver', o)


def knife():
    """tanto"""
    o = [blade(.27, .028, .0065, .062, .012), tube('metal_gold', [((0, 0, .040), .014), ((0, 0, .063), .0135)], 8, flat=1.3), tube('metal_dark', [((0, 0, .030), .024), ((0, 0, .037), .025), ((0, 0, .041), .023)], 12, flat=1.15), tube('metal_dark', [((0, 0, -.095), .008), ((0, 0, -.088), .0145), ((0, 0, -.070), .0135)], 8, flat=1.25)] + wrap('fabric_indigo', -.074, .028, .0132, 8, (.75, .75, .8), .0145)
    return join('knife', o)


objs = [spear(), club(), bow(), arrow(), quiver(), knife()]
if '--' in sys.argv and 'preview' in sys.argv:
    C.textured_preview()
    for i, o in enumerate(objs): o.location.x = (i - 2.5) * .42
    C.preview('weapons_a', (0, 0, .2), 4.6, 30, 8, (1280, 900)); C.preview('weapons_b', (.4, 0, .05), 1.7, 25, 14, (1280, 800), 45); C.preview('weapons_c', (-.85, 0, .95), 1.5, 25, 6, (1280, 800), 45)
else:
    out = os.environ.get('OUT', C.MODELS); C.MODELS = out; C.export('weapons', objs)
