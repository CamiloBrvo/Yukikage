"""Fast look at some parts of the hero, at rest or in any frame of any clip, without an export.
Blender -b --factory-startup -P blender/hero_try.py -- <out.jpg> <what> [shot ...]
what: groups of samurai.py joined by commas, or a key of samurai.TRY.   shot: view | clip:frame(0-7):view | clip:frame:bone/az/el/dist (camera aimed at the tail of a bone)"""
import bpy, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, hero_kit as K, hero_pose as HP, rig as RIG
from human_lib import V
OUT, WHAT, *VW = sys.argv[sys.argv.index('--') + 1:]
VIEWS = {'front': ((0, -.02, 1.665), 1.0, 0, 0, 80), 'q': ((0, -.01, 1.675), 1.0, 40, 3, 74), 'side': ((0, .02, 1.685), 1.0, 90, 1, 70), 'q2': ((0, -.01, 1.675), 1.0, -40, 3, 74), 'back': ((0, .03, 1.70), 1.0, 160, 16, 66), 'eye': ((.02, -.08, 1.645), .55, 14, 0, 110), 'top': ((0, .03, 1.72), 1., 60, 40, 66), 'under': ((0, -.02, 1.62), 1.0, 20, -22, 80), 'sf': ((0, 0, 1.47), 1.1, 0, 4, 70), 'sq': ((0, 0, 1.47), 1.1, 40, 8, 70), 'sl': ((0, .03, 1.45), 1.2, 92, 8, 70), 'sb': ((0, .03, 1.42), 1.3, 190, 14, 60), 'sr': ((0, .03, 1.45), 1.2, -80, 8, 70),
         'pl': ((0, 0, 1.25), 1.6, 90, 3, 64), 'pq': ((0, 0, 1.25), 1.6, 42, 4, 64), 'pf': ((0, 0, 1.25), 1.6, 0, 3, 64), 'pr': ((0, 0, 1.25), 1.6, -58, 4, 64),
         'kb': ((0, 0, .76), 1.9, 172, 10, 60), 'kq': ((0, 0, .76), 1.9, 135, 10, 60), 'kr': ((0, 0, .76), 1.9, -125, 10, 60), 'kl': ((0, 0, .76), 1.9, 90, 5, 60), 'kf': ((0, 0, .76), 1.9, 35, 5, 60),
         'bf': ((0, 0, .95), 3.5, 0, 4, 60), 'bq': ((0, 0, .95), 3.5, 38, 7, 60), 'bb': ((0, 0, .95), 3.5, 172, 12, 60), 'bl': ((0, 0, .95), 3.5, 90, 6, 60), 'tf': ((0, 0, 1.28), 2., 12, 6, 74), 'tq': ((0, 0, 1.28), 2., -40, 10, 74), 'tl': ((0, 0, 1.28), 2., 60, 6, 74), 'tb': ((0, 0, 1.28), 2., 195, 14, 74), 'tbr': ((0, 0, 1.28), 2., -140, 10, 74), 'hole': ((-.14, 0, 1.36), .9, -60, -6, 74), 'lq': ((0, 0, .45), 2., 30, 8, 74), 'lb': ((0, 0, .45), 2., 200, 8, 74), 'armL': ((.42, 0, 1.18), 1.3, 60, 22, 64), 'armR': ((-.42, 0, 1.18), 1.3, -50, 12, 64), 'handL': ((.60, 0, 1.0), .8, 60, 35, 70), 'sode': ((.27, 0, 1.34), .8, 70, 25, 70)}
t0 = time.time(); C.reset(); POSES = HP.clips() if any(':' in v for v in VW) else {}; import samurai as S; parts = S.TRY[WHAT]() if WHAT in S.TRY else S.gather(WHAT.split(',')); print('  tris', sum(len(p.T) for p in parts), f'{time.time() - t0:.1f}s'); MT = S.paint_all(parts, int(os.environ.get('ATLAS', 2048))); print(f'  painted {time.time() - t0:.1f}s')
if not os.environ.get('NOAO'): H.bake_ao(parts, dist=.2, strength=.9, samples=int(os.environ.get('AO', 14)))
A = []; W0 = {id(p): None if p.W is None else HP.top4(p.W) for p in parts}; P0 = {id(p): (p.P, p.N) for p in parts}; mat = False
def sun(n, rot, e, col): f = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); bpy.context.scene.collection.objects.link(f); f.rotation_euler = [math.radians(a) for a in rot]; f.data.energy = e; f.data.color = col
sun('fill', (65, 0, -60), .7, (.7, .82, 1)); sun('rim', (-60, 0, 20), 1.4, (1, 1, 1)); sz = tuple(int(v) for v in os.environ.get('SIZE', '560x680').split('x')); last = None; ob = None
for v in VW or ['front', 'q', 'side']:
    clip, fr, view = v.split(':') if ':' in v else (None, 0, v); M = POSES[clip][int(fr)] if clip else None; hand = clip and clip.startswith(('attack', 'heavy', 'block', 'c_')); key = (clip, fr)
    if key != last:
        if ob: bpy.data.objects.remove(ob)
        for p in parts:
            P, N = P0[id(p)]
            if W0[id(p)] is None:                                                    # katana: rigid, in the right hand or in the scabbard (local axes -> socket)
                B = np.array(S.ARM.data.bones['weapon_R' if hand else 'saya'].matrix_local); L = np.stack([P[:, 0], P[:, 2] + (0 if hand else -.115), -P[:, 1]], 1); Q = L @ B[:3, :3].T + B[:3, 3]; W = HP.H.one(P, 'weapon_R' if hand else 'saya')
            else: Q, W = P, W0[id(p)]
            if M is None: p.P = Q; continue
            p.P, R = HP.skin(Q, W, M)
            if N is not None: p.N = H.unit(np.einsum('nij,nj->ni', R, N))
        ob = H.assemble('try', parts, None, MT); last = key
        if not mat: K.preview_materials(); mat = True
    if '/' in view: b, az, el, d = view.split('/'); m = M if M is not None else np.tile(np.eye(4), (len(H.BN), 1, 1)); q = m[H.BI[b]] @ np.r_[np.array(H.BONES[b][1]), 1]; t, d, az, el, ln = tuple(q[:3]), float(d), float(az), float(el), 60
    else:
        t, d, az, el, ln = VIEWS[view]
        if M is not None: b = M[H.BI['chest' if t[2] < 1.55 else 'head']]; t = tuple((b @ np.r_[t, 1])[:3]) if t[2] > 1.2 else (M[H.BI['hips']] @ np.r_[t, 1])[:3]
    C.preview('_try%d' % os.getpid(), target=t, dist=d, az=az, el=el, lens=ln, size=sz, samples=16, sun=3.2, sky=('8fa9c9', .7)); p = os.path.join(C.RENDERS, '_try%d.jpg' % os.getpid()); im = bpy.data.images.load(p); a = np.empty(sz[0] * sz[1] * 4, np.float32); im.pixels.foreach_get(a); A.append(a.reshape(sz[1], sz[0], 4)); bpy.data.images.remove(im); os.remove(p)
k = 4 if len(A) > 4 else len(A); A += [np.zeros_like(A[0])] * (-len(A) % k); o = np.concatenate([np.concatenate(A[i:i + k], 1) for i in range(0, len(A), k)][::-1], 0); im = bpy.data.images.new('m', o.shape[1], o.shape[0]); im.pixels.foreach_set(o.ravel()); im.file_format = 'JPEG'; im.filepath_raw = OUT; im.save(quality=90); print(f'  done {time.time() - t0:.1f}s')
