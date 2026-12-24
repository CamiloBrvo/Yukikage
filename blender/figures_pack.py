"""Puts the painted items (figures_core.build -> $YKP/*.npz) into GLBs.   figures_people.py -- pack people | villager_m villager_f monk bandit_a bandit_b bandit_chief     env OUT = folder (default public/models)
people.glb: ONE armature `people` (rig.py) with every part skinned to it, <part>, <part>_lod1, <part>_lod2 ; tool_* are rigid nodes ; one atlas. The other files are ready-made persons of the first contract (one node, no levels)."""
import bpy, json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, rig as RIG, figures_core as Q, figures_out as O, figures_faces as FF, figures_hair as FH, figures_wear as W, figures_tools as FT
OUTD = os.environ.get('OUT') or C.MODELS
CELL = dict(out=(1024, 768), face=(512, 512))
def names(): return ['face_' + k for k in FF.FACES], ['hair_' + k for k in FH.STYLES], ['hat_' + k for k in FH.HATS], ['out_' + k for k in W.OUTFITS], ['tool_' + k for k in FT.TOOLS] + ['add_' + k for k in FT.WORN]


class Atlas:
    def __init__(s, w, h): s.w, s.h = w, h; s.A = np.zeros((h, w, 11), np.float32); s.A[..., :4] = [.3, .3, .3, 1]; s.A[..., 4:7] = [.5, .5, 1]; s.A[..., 7:10] = [1, .85, 0]
    def add(s, img, x, y, tint=None):
        img = np.pad(img, ((0, 0), (0, 0), (0, 11 - img.shape[2]))); h, w = img.shape[:2]; a = img.astype(np.float32) / 255; a[..., 10] = 0
        if tint is not None: z = img[..., 10].astype(int); t = tint[z]; c = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4) * t; a[..., :3] = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
        s.A[y:y + h, x:x + w] = a; return lambda U: (U * [w, h] + [x, y]) / [s.w, s.h]
    def images(s, S, name, half=(2, 2), q=(88, 86, 80)):
        n = s.A[..., 4:7]; o = s.A[..., 7:10]
        def red(A, k):
            while k > 1: A = (A[::2, ::2] + A[1::2, ::2] + A[::2, 1::2] + A[1::2, 1::2]) / 4; k //= 2
            return A
        n = red(n, half[0]) * 2 - 1; n = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6) * .5 + .5; return dict(col=S.image(name + '_col', s.A[..., :4], False, q[0]), nrm=S.image(name + '_nrm', n, True, q[1]), orm=S.image(name + '_orm', red(o, half[1]), True, q[2]))


def people():
    t0 = time.time(); C.reset(); S = O.Scene(os.path.join(OUTD, 'people.glb')); face, hair, hat, out, tool = names(); at = Atlas(4096, 5376); place = {}
    full = [n for n in out if n[4:] not in W.TILE]; half = [n for n in out if n[4:] in W.TILE]; first = face[:11]          # rows of full outfits: four at the top, one at the bottom
    assert len(full) <= 20 and len(half) <= 2 and len(face) <= 13
    for i, n in enumerate(full): place[n] = (i % 4 * 1024, i // 4 * 768 if i < 16 else 4608)
    for i, n in enumerate(half): place[n] = (1536 + 768 * i, 4096)
    for i, n in enumerate(face[11:]): place[n] = (3072 + 512 * i, 4096)
    for i, n in enumerate(first + ['hair']): place[n] = (i % 6 * 512, 3072 + i // 6 * 512)
    place['tool'] = (3072, 3072); place['hands'] = (0, 4096); x = [(3072, 3840), (3584, 3840), (512, 4096), (512, 4352), (1024, 4096), (1024, 4352)]
    big = [n for n in hat if FH.SIZE[n][0] == 512]; small = [n for n in hat if n not in big]
    for n, p in zip(big + small, x): place[n] = p
    xf = {}
    for n, p in place.items(): f = 'hair_' + FH_first if n == 'hair' else tool[0] if n == 'tool' else n; xf[n] = at.add(Q.load(f)['img'], *p)
    im = at.images(S, 'people', (2, 4)); S.material('cloth_people', **im, alpha=True); S.material('skin_people', **im); arm = RIG.build('people'); top, sk, N = S.armature(arm); rep = {}
    for n in face + hair + hat + out + ['hands'] + tool:
        A = Q.load(n); u = xf['hair' if n.startswith('hair_') else 'tool' if n.startswith(('tool_', 'add_')) else n]; rigid = bool(A['rigid']); rep[n] = []
        for l in range(3):
            if f'P{l}' not in A: rep[n].append(0); continue
            S.mesh(n + ('' if not l else f'_lod{l}'), A[f'P{l}'], A[f'T{l}'], A[f'N{l}'], u(A[f'U{l}']), A[f'C{l}'], None if rigid else A[f'W{l}'], None if rigid else A[f'I{l}'], A[f'Z{l}'], A[f'M{l}'].astype(int), ('cloth_people', 'skin_people'), None if rigid else sk, None if rigid else top); rep[n].append(len(A[f'T{l}']))
    import figures_core as Q_; f = lambda n: os.path.join(O.ROOT, 'blender', n); json.dump({k: Q_.tone(k) for k in FF.FACES}, open(f('figures_tones.json'), 'w')); json.dump({n: [[round(float(x), 5) for x in O.cv(Q_.AX[n][0])], [round(float(x), 5) for x in O.cv(Q_.AX[n][1])]] for n in H.BN}, open(f('figures_axes.json'), 'w'))
    S.write(); json.dump(rep, open(os.path.join(os.path.dirname(Q.STORE), 'people_tris.json'), 'w')); print(f'[people] {time.time() - t0:.0f}s')
FH_first = 'chonmage'


ONE = {
    'villager_m': dict(parts='face_man hair_chonmage out_farmer hands', hat='hat_suge', body='usual', tint=dict(hair='201c1c', main='3a4f78', accent='6a6a70', inner='b9b2a4', second='8a8478')),
    'villager_f': dict(parts='face_maid hair_bun_low out_kimono hands', body='woman', tint=dict(hair='17151a', main='8a3350', second='a8843c', accent='e4ded2', inner='e4ded2')),
    'monk': dict(parts='face_elder out_monk hands', body='old', tint=dict(shave='monk', main='34323a', second='b06f28', accent='26242a', inner='dcd6c8')),
    'bandit_a': dict(parts='face_rough hair_crop hair_beard hat_hachimaki foe_a hands', sword='foe_a', body='usual', tint=dict(hair='1c1815', main='5f6470', second='3f4250', accent='6a4a34', inner='6a604e')),
    'bandit_b': dict(parts='face_man hair_ponytail hat_hachimaki foe_b hands', sword='foe_b', body='fine', tint=dict(hair='16151a', main='39435c', second='2c2f3a', accent='9c2c22', inner='38334a')),
    'bandit_chief': dict(parts='face_rough foe_chief hands', sword='foe_chief', masked=True, body='strong', scale=1.12, tint=dict(hair='b03a1c', main='2e2c34', second='34313c', accent='a02a20', inner='2a262e', skin='2a1c1a')),
}
def single(name):
    import figures_foes as FO, figures_kit as FK
    o = ONE[name]; C.reset(); S = O.Scene(os.path.join(OUTD, name + '.glb')); P = o['parts'].split(); L = P + ([o['hat']] if o.get('hat') else []); tint = {**o['tint']}; tint.setdefault('skin', Q.tone(P[0][5:])); tc = Q.colours(tint); at = Atlas(2048, 1024); xf = {}; free = [(1536, 512), (1536, 768)]
    for n in L:
        k = n.split('_')[0]; p = {'out': (0, 0), 'foe': (0, 0), 'face': (1024, 0), 'hair': (1536, 0), 'hands': (1024, 512)}.get(k) or free.pop(0)
        if not (k == 'hair' and 'hair' in xf): A = Q.load(n); xf[k] = at.add(A['img'], *p, tint=tc)
    arm = RIG.build(name); kat = None
    if o.get('sword'):
        FK.use(W.FACE, W.BODY, arm); kat = FK.katana(**FO.SWORD[o['sword']]); g = [q for q in kat if H.own(q.mat)]; q = [Q.KP([p]) for p in g]; M = Q.paint_tile(q, 256, 128); u = at.add(np.round(np.clip(M, 0, 1) * 255).astype(np.uint8), 1536, 896)
        for p in g: p.UV = u(p.UV)
        H.bake_ao(kat, dist=.05, strength=.6)
    im = at.images(S, name, (1, 2)); m = [S.material(k + name, **im, alpha=k != 'skin_') for k in ('cloth_', 'skin_', 'hair_')]; top, sk, N = S.armature(arm); S.S['nodes'][top]['s'] = o.get('scale'); tot = 0
    def add(ns, node):
        nonlocal tot; B = {k: [] for k in 'PTNUCWIM'}; off = 0
        for n in ns:
            A = Q.load(n); W_, I = A['W0'], A['I0']; pad = lambda a: np.pad(a, ((0, 0), (0, 4 - a.shape[1]))) if a.shape[1] < 4 else a; W_, I = pad(W_), pad(I); Z = A['Z0'].astype(int); vz = np.where(Z >= Q.CROWN, Z, 0); X = Q.girth(A['P0'], I, W_, Q.BODIES[o['body']]); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
            if n.startswith('face_'): V0 = A['P0']; X = X.copy(); X[:, 1] += .015 * sm(1.475, 1.43, V0[:, 2]) * sm(1., 1.05, V0[:, 2]) * sm(.17, .13, np.abs(V0[:, 0])) * sm(.02, -.05, V0[:, 1])          # skin stays under the cloth that the build moved
            B['P'].append(X); B['T'].append(A['T0'] + off); B['N'].append(A['N0']); B['U'].append(xf[n.split('_')[0]](A['U0'])); c0 = A['C0'] * tc[vz][A['T0']]
            if o.get('masked') and n.startswith('face_'): V_ = A['P0'][A['T0']]; eyes = (np.abs(V_[..., 0]) < .058) & (V_[..., 1] < -.05) & (np.abs(V_[..., 2] - 1.655) < .030); c0 = c0 * np.where(eyes, 1., .07)[..., None]          # black hood under the mask
            B['C'].append(c0); B['W'].append(W_); B['I'].append(I); B['M'].append(np.where(A['M0'] == 1, 1, 2 if n.startswith('hair_') else 0)); off += len(X)
        B = {k: np.concatenate(v) for k, v in B.items()}; tot += len(B['T']); S.mesh(node, B['P'], B['T'], B['N'], B['U'], B['C'], B['W'], B['I'], None, B['M'], m, sk, top)
    add(P, name + '_body')
    if o.get('hat'): add([o['hat']], 'hat')
    if kat:
        S.S['tiled'] = ['metal_steel', 'metal_gold', 'metal_dark']; [S.material(k, double=False, rough=.4, metal=.9, color=c) for k, c in (('metal_steel', (.5, .54, .58)), ('metal_gold', (.57, .33, .05)), ('metal_dark', (.03, .03, .035)))]; ms = [m[0]] + S.S['tiled']; X = {k: [] for k in 'PTNUCM'}; off = 0
        for p in kat: X['P'].append(p.P); X['T'].append(p.T + off); X['N'].append(H.corner_normals(p)); X['U'].append(p.UV if H.own(p.mat) else p.ST); X['C'].append(H._tint(p)); X['M'].append(np.full(len(p.T), 0 if H.own(p.mat) else ms.index(p.mat))); off += len(p.P)
        X = {k: np.concatenate(v) for k, v in X.items()}; A_ = X['P'][X['T']]; ok = np.linalg.norm(np.cross(A_[:, 1] - A_[:, 0], A_[:, 2] - A_[:, 0]), axis=1) > 2e-9; X = {k: v if k == 'P' else v[ok] for k, v in X.items()}; tot += len(X['T']); S.mesh('katana', X['P'], X['T'], X['N'], X['U'], X['C'], mat=X['M'], mats=ms)
    S.write(); print(f'[single] {name} {tot} tris')


def main(A):
    for n in A:
        if n == 'people': people()
        elif n in ('animals', 'cat'): import figures_beasts as B; B.pack(OUTD)
        else: single(n)
