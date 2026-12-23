"""The one skeleton shared by every human in the game (player, bandits, villagers), and by blender/anims.py.
Blender space, metres, facing -Y, +X = the character's LEFT, z up, feet on z=0. Height 1.78. Rest pose: A-pose, arms 45 degrees down, fingers relaxed.
Never edit a rest position or a name: meshes are skinned on it and clips are baked on it."""
import bpy, math
from mathutils import Vector as V

S = math.sqrt(.5)
SH, EL, WR = V((.178, .012, 1.435)), V((.178 + .275 * S, .024, 1.435 - .275 * S)), V((.178 + .53 * S, -.004, 1.435 - .53 * S))
PALM = WR + V((S * .075, -.006, -S * .075))
D = V((S, 0, -S))                     # direction of the hanging hand
# name: (head, tail, parent, z-axis hint). Bone +Y runs head -> tail; +Z is aligned as closely as possible to the hint.
CENTER = {
    'root':   (V((0, 0, 0)), V((0, 0, .18)), None, V((0, -1, 0))),
    'hips':   (V((0, .005, .955)), V((0, .005, 1.06)), 'root', V((0, -1, 0))),
    'spine1': (V((0, .005, 1.06)), V((0, .000, 1.18)), 'hips', V((0, -1, 0))),
    'spine2': (V((0, .000, 1.18)), V((0, .005, 1.30)), 'spine1', V((0, -1, 0))),
    'chest':  (V((0, .005, 1.30)), V((0, .018, 1.475)), 'spine2', V((0, -1, 0))),
    'neck':   (V((0, .018, 1.475)), V((0, .002, 1.565)), 'chest', V((0, -1, 0))),
    'head':   (V((0, .002, 1.565)), V((0, .002, 1.78)), 'neck', V((0, -1, 0))),
    # secondary motion: never keyed by clips, simulated with springs in the engine
    'hair1':  (V((0, .075, 1.745)), V((0, .135, 1.80)), 'head', V((0, -1, 0))),
    'hair2':  (V((0, .135, 1.80)), V((0, .20, 1.735)), 'hair1', V((0, -1, 0))),
    'scarf1': (V((.03, .115, 1.45)), V((.04, .175, 1.27)), 'chest', V((0, 1, 0))),
    'scarf2': (V((.04, .175, 1.27)), V((.045, .205, 1.08)), 'scarf1', V((0, 1, 0))),
    'scarf3': (V((.045, .205, 1.08)), V((.05, .22, .88)), 'scarf2', V((0, 1, 0))),
    'coatB1': (V((0, .125, .97)), V((0, .165, .74)), 'hips', V((0, 1, 0))),
    'coatB2': (V((0, .165, .74)), V((0, .20, .50)), 'coatB1', V((0, 1, 0))),
    'coatF1': (V((0, -.125, .97)), V((0, -.15, .74)), 'hips', V((0, -1, 0))),
    'coatF2': (V((0, -.15, .74)), V((0, -.17, .52)), 'coatF1', V((0, -1, 0))),
    # koiguchi (mouth of the scabbard) at the left hip; +Y runs from the mouth to the tip of the scabbard, +Z is up (edge up)
    'saya':   (V((.165, -.10, 1.0)), V((.165, -.10, 1.0)) + V((.12, .86, -.40)).normalized() * .25, 'hips', V((0, 0, 1))),
}
SIDE = {
    'clavicle': (V((.025, .0, 1.425)), SH, 'chest', V((0, -1, 0))),
    'upperarm': (SH, EL, 'clavicle', V((0, -1, 0))),
    'forearm':  (EL, WR, 'upperarm', V((0, -1, 0))),
    'hand':     (WR, WR + D * .09, 'forearm', V((0, -1, 0))),
    'fingers1': (WR + D * .09 + V((0, -.004, 0)), WR + D * .13 + V((0, -.006, 0)), 'hand', V((0, -1, 0))),
    'fingers2': (WR + D * .13 + V((0, -.006, 0)), WR + D * .175 + V((0, -.004, 0)), 'fingers1', V((0, -1, 0))),
    'thumb':    (WR + D * .025 + V((0, -.022, 0)), WR + D * .075 + V((0, -.055, 0)), 'hand', V((0, -1, 0))),
    'coatS1':   (V((.145, .01, .97)), V((.18, .015, .74)), 'hips', V((1, 0, 0))),
    'coatS2':   (V((.18, .015, .74)), V((.205, .02, .51)), 'coatS1', V((1, 0, 0))),
    'thigh':    (V((.092, .005, .925)), V((.098, -.012, .505)), 'hips', V((0, -1, 0))),
    'shin':     (V((.098, -.012, .505)), V((.104, .022, .088)), 'thigh', V((0, -1, 0))),
    'foot':     (V((.104, .022, .088)), V((.110, -.105, .022)), 'shin', V((0, 0, 1))),
    'toe':      (V((.110, -.105, .022)), V((.112, -.18, .018)), 'foot', V((0, 0, 1))),
}
# Weapon socket in the right palm. +Y = blade direction (forward in rest pose), +Z = cutting edge (= along the fingers).
WEAPON_R = (V((-PALM.x, PALM.y - .02, PALM.z)), V((-PALM.x, PALM.y - .22, PALM.z)), 'hand_R', V((-S, 0, -S)))
UPPER = ['spine1', 'spine2', 'chest', 'neck', 'head'] + [f'{b}_{s}' for s in 'LR' for b in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')] + ['weapon_R']
SECONDARY = ['hair1', 'hair2', 'scarf1', 'scarf2', 'scarf3', 'coatB1', 'coatB2', 'coatF1', 'coatF2', 'coatS1_L', 'coatS2_L', 'coatS1_R', 'coatS2_R']


def bones():
    """name -> (head, tail, parent, z hint), parents first"""
    B = dict(CENTER)
    for s, m in (('L', 1), ('R', -1)):
        f = lambda v: V((v.x * m, v.y, v.z))
        for n, (h, t, p, z) in SIDE.items(): B[f'{n}_{s}'] = (f(h), f(t), f'{p}_{s}' if p in SIDE else p, f(z))
    B['weapon_R'] = WEAPON_R
    return B


def build(name='rig'):
    """creates the armature object in the current scene and returns it (rest pose, no animation)"""
    arm = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, arm); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p, z) in bones().items():
        b = arm.edit_bones.new(n); b.head, b.tail = h, t; b.parent = arm.edit_bones[p] if p else None; b.use_connect = False; b.align_roll(z)
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in ob.pose.bones: b.rotation_mode = 'QUATERNION'
    return ob
