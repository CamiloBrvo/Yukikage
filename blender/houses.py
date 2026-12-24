"""Builds public/models/houses.glb (the shells).   blender -b --factory-startup -P blender/houses.py -- [name ...] [--force] [--only-build] [--out <folder>] [--view name:view[,view]]
Every house is built and baked separately and cached (pickle in $TMPDIR/yukikage_houses) under a hash of the sources; the GLB is assembled from the cache. See arch_houses_out.py for the furniture and the facades."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import common as C, arch_houses_kit as K, arch_houses_town as T, arch_houses_country as Y, arch_houses_out as O
BUILD = {'machiya_a': T.machiya_a, 'machiya_b': T.machiya_b, 'machiya_c': T.machiya_c, 'storehouse_a': T.storehouse_a, 'minka_a': Y.minka_a, 'teahouse_a': Y.teahouse_a}
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; view = args[args.index('--view') + 1:] if '--view' in args else []; names = [a for a in args if a in BUILD]


def build(n): return O.build(n, BUILD[n], sorted(BUILD).index(n) + 1, O.KITS + ['arch_houses_sides', 'arch_houses_town' if BUILD[n].__module__.endswith('town') else 'arch_houses_country'], force='--force' in args, keep=bool(names) and n not in names, lods=3)


C.reset()
if '--out' in args: C.MODELS = os.path.abspath(args[args.index('--out') + 1]); os.makedirs(C.MODELS, exist_ok=True)      # a test build that leaves the game alone
if view:
    import arch_houses_view as W
    for n, v in [v.split(':') for v in view if ':' in v]: W.shoot(n, build(n), v.split(','), O.assemble)
elif '--only-build' in args: [build(n) for n in names or BUILD]
else: K.CSCALE = 2.5; O.finish('houses', [o for n in BUILD for o in O.assemble(n, build(n))])
