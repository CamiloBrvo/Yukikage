"""The architecture of the new places (docs/WORLD2.md) -> landmarks_b.glb.
blender -b --factory-startup -P blender/sites.py -- [name ...] [--view name:view,view ...] [--publish DIR] [--force]
Names: build (and cache) these. --view: pictures into $SITES_OUT. --publish: every asset from the cache into DIR/landmarks_b.glb; then tools/sites-pack.mjs compresses it and moves it into place.
Pieces of a building that move: wheel_1 (custom property spin = turns per second about its local x), gap_1 (hidden = 1), door_<n> (slide)."""
import importlib, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
import common as C, arch_houses_kit as K, arch_houses_out as O
O.CACHE = os.environ.get('SITES_TMP', os.path.join(O.CACHE, 'sites')); os.makedirs(O.CACHE, exist_ok=True)
MODS = [m for m in ('sites_castle', 'sites_hamlet', 'sites_water', 'sites_road') if os.path.exists(os.path.join(HERE, m + '.py'))]
BUILD = {}
for m in MODS:
    for n, (fn, lods) in importlib.import_module(m).ASSETS.items(): BUILD[n] = (fn, lods, m)
PROPS = {'wheel_1': ('spin', .045), 'gap_1': ('hidden', 1)}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def build(n, keep=False): fn, lods, m = BUILD[n]; return O.build(n, fn, 300 + sum(map(ord, n)), O.KITS + ['sites_kit', m], force='--force' in args, keep=keep, lods=lods)
def assemble(n, d):
    tops = O.assemble(n, d)
    for c in tops[0].children:
        for k, (p, v) in PROPS.items():
            if c.name.split('.')[0] == k: del c['slide']; c[p] = v
    for m, r in (('water_hot', .12), ('water_run', .15)):
        if m in bpy.data.materials: next(q for q in bpy.data.materials[m].node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value = r
    return tops


if '--publish' in args:
    dst = args[args.index('--publish') + 1]; C.reset(); K.CSCALE = 2.5; tops = [o for n in BUILD for o in assemble(n, build(n, keep=True))]; C.MODELS_KEEP = C.MODELS
    # finish() exports into a folder of its own, then writes to C.MODELS
    C.MODELS = dst; O.finish('landmarks_b', tops)
elif '--view' in args:
    import sites_view as W
    v = args[args.index('--view') + 1:]
    for q in v:
        n, w = q.split(':', 1); W.shoot(n, build(n), w.split(';'), assemble)
else:
    for n in [a for a in args if a in BUILD] or BUILD: build(n)
