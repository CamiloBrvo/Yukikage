"""Landmarks: pagoda, lake pavilion, shrine hall, great gate, torii, well shelter, bell tower, bridges -> public/models/landmarks.glb
blender -b --factory-startup -P blender/landmarks.py -- [asset ...] [--shots] [--noexport]
Named assets are rebuilt, the others come from the cache ($TMPDIR/yukikage_landmarks/*.blend) when it exists. Without names everything is rebuilt."""
import os, sys, time, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, tempfile, numpy as np
import common as C
import arch_landmarks_kit as K
MODS = {'pagoda_a': 'pagoda', 'pavilion_lake': 'pavilion', 'hall_a': 'hall', 'gate_a': 'gate', 'torii_a': 'torii', 'torii_small': 'torii', 'shrine_well': 'shrine', 'belltower_a': 'shrine', 'bridge_section': 'bridges', 'bridge_koi': 'bridges'}
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; names = [a for a in argv if not a.startswith('--')] or list(MODS); CACHE = os.path.join(tempfile.gettempdir(), 'yukikage_landmarks'); os.makedirs(CACHE, exist_ok=True)

def make(n):
    m = importlib.import_module('arch_landmarks_' + MODS[n]); f = lambda a, d=None: getattr(m, f'{a}_{n}', getattr(m, a, d)); t = time.time(); o = dict(f('AO', {}))
    main = f('build')(0).finish(n, paintf=f('paintf'), **o); lod = f('build')(1).finish(n + '_lod1', paintf=f('paintf'), **{**o, 'samples': 12}); col = f('col')().finish_col(n + '_col')
    for a, loc, ex in f('ANCHORS', []): ex = dict(ex); C.empty(a, loc, main, half=ex.pop('half', None), rot_z=ex.pop('rot', 0), **ex)
    objs = [main, lod, col, *main.children]; bpy.data.libraries.write(os.path.join(CACHE, n + '.blend'), set(objs)); print(f'[time] {n} {time.time() - t:.1f} s'); return objs

if __name__ == '__main__':
    C.reset(); tops = []
    for n in MODS:
        p = os.path.join(CACHE, n + '.blend')
        if n in names: tops += [o for o in make(n) if not o.parent]
        elif os.path.exists(p) and '--noexport' not in argv:
            with bpy.data.libraries.load(p) as (src, dst): dst.objects = src.objects
            for o in dst.objects: bpy.context.scene.collection.objects.link(o)
            for o in dst.objects:
                if o.data:
                    for s in o.material_slots:
                        if s.material: s.material = C.mat(s.material.name.split('.')[0])
            tops += [o for o in dst.objects if not o.parent]
    if '--noexport' not in argv: K.compact_glb(C.export('landmarks', tops))
