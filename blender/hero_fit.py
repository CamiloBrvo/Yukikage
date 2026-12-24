"""How the coat skirt lives with the trousers: in every frame of every clip, the share of the skirt that has trouser cloth OUTSIDE it (a ray from the coat outwards meets a leg within 12 cm: what the eye sees as a leg through the coat), how deep, and how much its edges stretch. No render, no export.
Blender -b --factory-startup -P blender/hero_fit.py -- [table ...]     a table is thigh shares by angle, e.g. 0:.96,90:.8,180:.4 (default: the one in hero_coat.py)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, hero_pose as HP, hero_coat as CO
from mathutils.bvhtree import BVHTree
TAB = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; sys.argv = ['x', '--', 'none']; C.reset(); POSES = HP.clips(); import samurai as S; S.gather(['hakama']); pants = S.PANTS; sk = next(p for p in S.gather(['haori']) if p.isl == 'skirt')
KEY = ('run', 'sprint', 'c_run', 'walk', 'jog', 'attack', 'sit', 'mantle', 'roll', 'vault', 'climb', 'heavy', 'idle')
P0 = np.concatenate([p.P for p in pants]); W0 = HP.top4(np.concatenate([p.W for p in pants])); o = np.cumsum([0] + [len(p.P) for p in pants]); T0 = np.vstack([p.T + k for p, k in zip(pants, o)]); X = sk.P; T = sk.T; E = np.vstack([T[:, [0, 1]], T[:, [1, 2]]]); l0 = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); ok = l0 > .006
an = np.degrees(np.arctan2(X[:, 0], -(X[:, 1] - .008))) % 360; z = X[:, 2]; low = z < .97
POSES = {'REST': np.tile(np.eye(4), (8, len(H.BN), 1, 1)), **POSES}
rd = H.unit((X - np.array((0, .008, 0))) * np.array((1, 1, 0))); fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); fn *= np.where((fn * rd[T[:, 0]]).sum(1) < 0, -1, 1)[:, None]; VN = np.zeros_like(X); [np.add.at(VN, T[:, i], fn) for i in range(3)]; VN = H.unit(H.unit(VN) + .5 * rd)
def run(show):
    W = HP.top4(CO.w_skirt(X)); R = []; heat = np.zeros((6, 6)); cnt = np.zeros((6, 6)); ia = np.clip(((an - 36) / 48).astype(int), 0, 5); iz = np.clip(((.97 - z) / .09).astype(int), 0, 5)
    for clip, M in POSES.items():
        for f in range(8):
            Q, _ = HP.skin(P0, W0, M[f]); Y, RM = HP.skin(X, W, M[f]); Nn = H.unit(np.einsum('nij,nj->ni', RM, VN)); b = BVHTree.FromPolygons(Q.tolist(), T0.tolist()); d = np.zeros(len(Y))
            for i in np.flatnonzero(low): r = b.ray_cast((Y[i] + Nn[i] * .002).tolist(), Nn[i].tolist(), .12)[3]; d[i] = 0 if r is None else r + .002
            k = np.linalg.norm(Y[E[:, 0]] - Y[E[:, 1]], axis=1)[ok] / l0[ok]; ins = (d > .002) & low; R.append((clip, f, 100 * ins.sum() / low.sum(), d.max() * 100, (k > 2.2).mean() * 100, k.max())); np.add.at(heat, (iz[low], ia[low]), ins[low]); np.add.at(cnt, (iz[low], ia[low]), 1)
    a = np.array([r[2:] for r in R]); key = np.array([r[0].startswith(KEY) for r in R]); print(f'  all frames: inside {a[:, 0].mean():.2f} %  stretched {a[:, 2].mean():.3f} % (worst x{a[:, 3].max():.1f})   |  key clips: inside {a[key, 0].mean():.2f} %  stretched {a[key, 2].mean():.3f} %')
    print('  worst frame, inside %:', '  '.join(f'{c} {max(r[2] for r in R if r[0] == c):.1f}' for c in ('REST', 'attack1', 'attack3', 'heavy', 'jog', 'sprint', 'c_run', 'sit', 'sit_bench', 'mantle', 'roll', 'climb_up', 'swim') if c in POSES))
    if show:
        print('  inside %, rows = down the skirt, columns = angle 36..324'); print(np.round(100 * heat / np.maximum(cnt, 1), 1)); W_ = {}
        print('  at rest', R[0][2]); [W_.__setitem__(r[0], max(W_.get(r[0], (0,)), (r[2], r[1], r[3]))) for r in R]
        for r in []: W_[r[0]] = max(W_.get(r[0], (0,)), (r[2], r[1], r[3]))
        [print('  ', c, ' '.join(f'{r[2]:.1f}' for r in R if r[0] == c)) for c in ('attack3', 'mantle', 'sit_bench', 'sprint')]
        for c, v in sorted(W_.items(), key=lambda q: -q[1][0])[:16]: print(f'  {c:16s} inside {v[0]:5.1f} % at frame {v[1]}/7, depth {v[2]:.1f} cm')
for t in TAB or ['']:
    if t: q = [tuple(float(v) for v in p.split(':')) for p in t.split(',')]; CO.SH_ANG = tuple(zip(*q)); print(t)
    run(len(TAB) < 2)
for q in filter(None, os.environ.get('SPLITS', '').split()): CO.SPLIT = float(q); print('split', q); run(False)
for q in filter(None, os.environ.get('SAGS', '').split()): CO.SAG = tuple(float(v) for v in q.split(',')); print('sag', q); run(False)
