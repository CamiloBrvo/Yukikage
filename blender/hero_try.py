"""Fast look at one part of the hero before the full build.  Blender -b --factory-startup -P blender/hero_try.py -- <out.jpg> <what> [views]      what: head | (see TRY)"""
import bpy, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, hero_kit as K
from human_lib import V
OUT, WHAT, *VW = sys.argv[sys.argv.index('--') + 1:]
VIEWS = {'front': ((0, -.02, 1.665), 1.0, 0, 0, 80), 'q': ((0, -.01, 1.675), 1.0, 40, 3, 74), 'side': ((0, .02, 1.685), 1.0, 90, 1, 70), 'q2': ((0, -.01, 1.675), 1.0, -40, 3, 74), 'back': ((0, .03, 1.70), 1.0, 160, 16, 66), 'eye': ((.02, -.08, 1.645), .55, 14, 0, 110), 'top': ((0, .03, 1.72), 1., 60, 40, 66), 'under': ((0, -.02, 1.62), 1.0, 20, -22, 80),
         'bf': ((0, 0, .95), 3.5, 0, 4, 60), 'bq': ((0, 0, .95), 3.5, 38, 7, 60), 'bb': ((0, 0, .95), 3.5, 172, 12, 60), 'bl': ((0, 0, .95), 3.5, 90, 6, 60), 'tf': ((0, 0, 1.28), 2., 12, 6, 74), 'tq': ((0, 0, 1.28), 2., -40, 10, 74), 'tb': ((0, 0, 1.28), 2., 195, 14, 74), 'lq': ((0, 0, .45), 2., 30, 8, 74), 'lb': ((0, 0, .45), 2., 200, 8, 74), 'armL': ((.42, 0, 1.18), 1.3, 60, 22, 64), 'armR': ((-.42, 0, 1.18), 1.3, -50, 12, 64), 'handL': ((.60, 0, 1.0), .8, 60, 35, 70), 'sode': ((.27, 0, 1.34), .8, 70, 25, 70)}
t0 = time.time(); C.reset(); import samurai as S; parts = S.TRY[WHAT]() if WHAT in S.TRY else S.gather(WHAT.split(',')); print('  tris', sum(len(p.T) for p in parts), f'{time.time() - t0:.1f}s'); ob = S.finish('try', parts, None, int(os.environ.get('ATLAS', 2048))); print(f'  painted {time.time() - t0:.1f}s'); K.preview_materials(); A = []
f = bpy.data.objects.new('fill', bpy.data.lights.new('fill', 'SUN')); bpy.context.scene.collection.objects.link(f); f.rotation_euler = (math.radians(65), 0, math.radians(-60)); f.data.energy = .7; f.data.color = (.7, .82, 1); g = bpy.data.objects.new('rim', bpy.data.lights.new('rim', 'SUN')); bpy.context.scene.collection.objects.link(g); g.rotation_euler = (math.radians(-60), 0, math.radians(20)); g.data.energy = 1.4
sz = tuple(int(v) for v in os.environ.get('SIZE', '560x680').split('x'))
for v in VW or ['front', 'q', 'side']:
    t, d, az, el, ln = VIEWS[v]; C.preview('_try%d' % os.getpid(), target=t, dist=d, az=az, el=el, lens=ln, size=sz, samples=16, sun=3.2, sky=('8fa9c9', .7)); p = os.path.join(C.RENDERS, '_try%d.jpg' % os.getpid()); im = bpy.data.images.load(p); a = np.empty(sz[0] * sz[1] * 4, np.float32); im.pixels.foreach_get(a); A.append(a.reshape(sz[1], sz[0], 4)); bpy.data.images.remove(im); os.remove(p)
o = np.concatenate(A, 1); im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o.ravel()); im.file_format = 'JPEG'; im.filepath_raw = OUT; im.save(quality=90); print(f'  done {time.time() - t0:.1f}s')
