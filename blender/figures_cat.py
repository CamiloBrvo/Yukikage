"""The calico cat (own skeleton, own clips cat_*) and the straw broom -> public/models/figures.glb.   Blender -b --factory-startup -P blender/figures_cat.py
Space: metres, z up, the cat faces -Y, +X = its left. Rest pose: standing."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Matrix, Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, human_lib as H, figures_kit as K
from human_lib import V, ss, mix, bump, rgb, unit, TAU, sheet, tube, curve, spline, project, fbm, noise, ell, smin, smax, rcone, chain, rotm
FU, SK = 'fur_cat', 'skin_cat'; F = np.float32
EYE = V(.0225, -.2415, .2990); ER = .0125
# ---------------------------------------------------------------- skeleton: name -> (head, tail, parent, radius used for skinning)
J = {'root': (V(0, 0, 0), V(0, 0, .05), None, 0), 'hips': (V(0, .150, .222), V(0, .075, .232), 'root', .062), 'spine1': (V(0, .075, .232), V(0, -.005, .234), 'hips', .062), 'spine2': (V(0, -.005, .234), V(0, -.080, .226), 'spine1', .060), 'chest': (V(0, -.080, .226), V(0, -.135, .238), 'spine2', .056), 'neck': (V(0, -.135, .238), V(0, -.175, .274), 'chest', .042), 'head': (V(0, -.175, .274), V(0, -.250, .285), 'neck', .046)}
T_ = [V(0, .195, .232), V(0, .255, .236), V(0, .315, .236), V(0, .375, .233), V(0, .430, .229), V(0, .480, .226)]
for i in range(5): J[f'tail{i + 1}'] = (T_[i], T_[i + 1], f'tail{i}' if i else 'hips', .024)
for s, m in (('L', 1), ('R', -1)):
    q = lambda x, y, z: V(m * x, y, z)
    J[f'ear_{s}'] = (q(.032, -.196, .322), q(.044, -.186, .368), 'head', .010); J[f'lid_{s}'] = (EYE * V(m, 1, 1), EYE * V(m, 1, 1) + V(0, -.02, 0), 'head', 0)
    J[f'uarm_{s}'] = (q(.042, -.108, .186), q(.046, -.086, .112), 'chest', .024); J[f'farm_{s}'] = (q(.046, -.086, .112), q(.044, -.100, .034), f'uarm_{s}', .015); J[f'paw_{s}'] = (q(.044, -.100, .034), q(.044, -.128, .012), f'farm_{s}', .014)
    J[f'thigh_{s}'] = (q(.046, .140, .200), q(.056, .092, .128), 'hips', .036); J[f'shin_{s}'] = (q(.056, .092, .128), q(.050, .158, .070), f'thigh_{s}', .018); J[f'hock_{s}'] = (q(.050, .158, .070), q(.048, .142, .022), f'shin_{s}', .013); J[f'foot_{s}'] = (q(.048, .142, .022), q(.048, .100, .012), f'hock_{s}', .014)
BN = list(J); BI = {n: i for i, n in enumerate(BN)}; H.BN, H.BI = BN, BI; H.SWAP = np.array([BI[n[:-2] + ('_R' if n[-1] == 'L' else '_L')] if n[-2:] in ('_L', '_R') else BI[n] for n in BN])


HS, HC = 1.26, V(0, -.172, .262)                                              # the head grows around the neck joint once painted: big head, small body
def headk(P): return ss(-.158, -.185, P[..., 1]) * ss(.225, .262, P[..., 2])
def big(parts):
    for p in parts: k = np.maximum(headk(p.P), p.W[:, [BI[n] for n in ('head', 'ear_L', 'ear_R', 'lid_L', 'lid_R')]].sum(1) ** 2) if p.isl != 'whisk' else np.ones(len(p.P)); p.P = p.P + (p.P - HC) * (HS - 1) * k[:, None]


def rig():
    for n in ('ear_L', 'ear_R', 'lid_L', 'lid_R'): h, t, p, r = J[n]; J[n] = (HC + (h - HC) * HS, HC + (t - HC) * HS, p, r / HS if r else 0)
    a = bpy.data.armatures.new('cat'); o = bpy.data.objects.new('cat', a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p, _) in J.items(): b = a.edit_bones.new(n); b.head, b.tail = Vector(h), Vector(t); b.parent = a.edit_bones[p] if p else None; b.align_roll(Vector((0, 0, 1)) if n not in ('root',) and abs(unit(t - h)[2]) < .8 else Vector((0, -1, 0)))
    bpy.ops.object.mode_set(mode='OBJECT'); [setattr(b, 'rotation_mode', 'QUATERNION') for b in o.pose.bones]; return o


def weights(P, k=.0085):
    P = np.asarray(P, float); D = np.full((len(P), len(BN)), 9.)
    for n, (h, t, p, r) in J.items():
        if not r: continue
        d = t - h; u = np.clip((P - h) @ d / (d @ d), 0, 1); D[:, BI[n]] = np.linalg.norm(P - h - u[:, None] * d, axis=1) - r
        if n[-2:] == '_L': D[:, BI[n]] += np.maximum(0, .012 - P[:, 0]) * 4
        if n[-2:] == '_R': D[:, BI[n]] += np.maximum(0, .012 + P[:, 0]) * 4
        if n.startswith('tail'): D[:, BI[n]] += np.maximum(0, .200 - P[:, 1]) * 4
        if n.startswith(('uarm', 'thigh')): D[:, BI[n]] += np.maximum(0, P[:, 2] - .20) * .8
    W = np.exp(-(D - D.min(1, keepdims=True)) / k); return W / W.sum(1, keepdims=True)


# ---------------------------------------------------------------- shape
def legs(P):
    L = lambda n: J[n + '_L']; d = chain(P, [(*L('uarm')[0], .030), (*L('uarm')[1], .0205), (*L('farm')[1], .0135)]); d = smin(d, chain(P, [(*L('paw')[0], .0135), (.044, -.108, .018, .0155)]), .012); d = smin(d, ell(P, (.044, -.120, .0135), (.0185, .0245, .0135)), .010)
    e = smin(ell(P, (.044, .128, .172), (.030, .058, .064), rotm(-18)), chain(P, [(*L('thigh')[1], .024), (.054, .120, .102, .0195), (*L('shin')[1], .0130)]), .03); e = smin(e, chain(P, [(*L('hock')[0], .0125), (*L('hock')[1], .0135)]), .010); e = smin(e, ell(P, (.048, .118, .0135), (.0185, .0300, .0135)), .012); return smin(d, e, .01)
def head_f(P):
    d = ell(P, (0, -.204, .2960), (.0535, .0500, .0465)); d = smin(d, ell(P, (.0275, -.2210, .2790), (.0270, .0260, .0235)), .020); d = smin(d, ell(P, (0, -.2360, .2800), (.0210, .0240, .0190)), .018)
    d = smin(d, ell(P, (.0095, -.2560, .2770), (.0125, .0110, .0095)), .007); d = smin(d, ell(P, (0, -.2520, .2670), (.0105, .0105, .0075)), .006); d = smin(d, ell(P, (0, -.2635, .2865), (.0062, .0050, .0045)), .005)
    d = smin(d, chain(P, [(0, -.2550, .2900, .0055), (0, -.2400, .3120, .0070)]), .012); d = d + .0020 * bump(P[:, 0], 0, .0016) * bump(P[:, 2], .2760, .0060) * (P[:, 1] < -.245)
    c = V(EYE[0], EYE[1], EYE[2]); d = smin(d, np.linalg.norm(P - c.astype(F), axis=1) - ER * 1.10, .008); e = ell(P, c + V(.0008, -.013, 0), (.0106, .020, .0098), rotm(0, -14, 0)); return smax(d, -e, .0022)
def body_f(P):
    P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); d = ell(P, (0, -.075, .212), (.056, .080, .066)); d = smin(d, ell(P, (0, .035, .206), (.058, .110, .060)), .04); d = smin(d, ell(P, (0, .140, .205), (.056, .068, .064)), .04); d = smin(d, chain(P, [(0, -.105, .222, .050), (0, -.150, .252, .041), (0, -.180, .280, .036)]), .035); d = smin(d, ell(P, (0, -.128, .205), (.040, .036, .050)), .03)
    d = smin(d, legs(P), .018); return smin(d, head_f(P), .016)


# ---------------------------------------------------------------- coat: white, orange and near-black
WH, OR, BK, OR2 = rgb('efe9df'), rgb('b8763c'), rgb('392d26'), rgb('86502a')
def calico(P):
    x, y, z = P.T; n = noise(P * V(1.1, 1, 1), 10, 4) + .3 * noise(P, 30, 6); m = noise(P * V(1, .9, 1), 9, 21) + .25 * noise(P, 26, 9); o = mix(OR[None], OR2[None], .6 * ss(-.2, .7, noise(P * V(1, 1, 1), 46, 2))); c = mix(o, BK[None] * (1 + .25 * noise(P, 60, 3))[:, None], ss(-.10, .06, m)); head = y < -.165
    w = ss(.205, .170, z + .035 * n) * (y < .19); w = np.maximum(w, ss(-.085, -.125, y + .02 * n) * (z < .272) * (1 - head)); w = np.maximum(w, ss(-.02, .10, bump(y, -.03, .035) * .55 + n * .5 - .33)); tail = y > .195; w = np.where(tail, 0, w); hz = np.maximum(bump(x, .002, .0075 + .030 * np.clip(.300 - z, 0, .05) / .05), ss(.283, .276, z + .012 * np.abs(x) / .03)); hc = mix(np.repeat(OR[None], len(P), 0) * (1 - .30 * ss(.2, .8, np.sin((x * 1.5 + z) * 380)) * (z > .305))[:, None], BK[None], ss(-.004, .010, -x + .018 * noise(P, 40, 7)) * ss(.285, .30, z)); c = np.where(head[:, None], hc, c); w = np.where(head & (y < -.150), np.maximum(ss(.35, .65, hz), ss(.262, .255, z)), w)
    c = np.where(tail[:, None], mix(BK[None] * 1.25, OR2[None], .6 * ss(.0, .5, np.sin(y * 85 + 2 * noise(P, 20, 3)))), c); return mix(c, WH[None], np.clip(w, 0, 1))
def coat(P, N, st):
    c = calico(P); s = noise(P * V(1, .28, .45), 420, 5) * .5 + noise(P * V(1, .3, .5), 210, 8) * .5; c = c * (1 + .16 * s)[:, None]; ax = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; hd = y < -.2
    pink = rgb('d58a80'); c = mix(c, pink[None], ss(.0058, .0044, np.hypot(ax * .95, (z - .2872) * 1.25)) * (y < -.258)); dk = rgb('4a2f28'); mz = .2690 + .10 * np.maximum(0, .0085 - ax) * 0 + .35 * np.abs(ax - .0085); c = mix(c, dk[None], .75 * ss(.0012, .0004, np.abs(z - mz)) * (ax < .0165) * (y < -.245) + .7 * ss(.0009, .0003, ax) * (z < .284) * (z > .2715) * (y < -.25))
    e = np.linalg.norm((P * V(np.sign(P[:, 0])[0] * 0 + 1, 1, 1))[:, :] * 0 + np.stack([ax, y, z], 1) - EYE, axis=1); q = np.stack([ax, z], 1) - EYE[[0, 2]]; r = np.hypot(q[:, 0] / 1.10, q[:, 1]); c = mix(c, rgb('1b1411')[None], hd * (y < -.225) * ss(.0116, .0108, r) * .8); c = mix(c, np.clip(c * 1.25 + .06, 0, 1), hd * (y < -.22) * bump(r, .0150, .0020) * .5)
    toes = (z < .022) * (y < -.112) ; g = np.abs(((ax - .0441) / .0098 + .5) % 1 - .5); return np.clip(mix(c, c * .55, toes * ss(.07, .0, np.abs(g - .5)) * ss(.024, .014, z) * .8), 0, 1)
lin = lambda c: np.where(c < .04045, c / 12.92, ((np.clip(c, 0, 1) + .055) / 1.055) ** 2.4)


def make():
    f = body_f; X = H.axis(-.095, .095, .0050, [(-.05, .05, .0036)]); Y = H.axis(-.275, .225, .0056, [(-.275, -.215, .0030)]); Z = H.axis(-.004, .352, .0050, [(.255, .325, .0032)]); P, T = H.surface_nets(f, X, Y, Z); P, T = H.decimate(P, T, 8000); keep = .45 + .55 * np.clip(.85 * (P[:, 1] < -.225) * (P[:, 2] > .255) + .25 * (P[:, 1] < -.16) + .22 * (P[:, 2] < .06), 0, 1); P, T = H.decimate(P, T, 3000, keep)
    print('bb', P.min(0), P.max(0), len(T))
    def st(P, T): c = P[T].mean(1); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); hd = (c[:, 1] < -.16) & (c[:, 2] > .235); a = np.arctan2(P[:, 0], -(P[:, 1] + .200)); A = a[T]; A = np.where((A.max(1) - A.min(1))[:, None] > math.pi, np.where(A < 0, A + TAU, A), A); u = np.where(hd[:, None], A * .050 + .9, np.where((n[:, 0] > 0)[:, None], P[T][:, :, 1], .55 + .0 - P[T][:, :, 1] + 1.0)); return np.stack([u, P[T][:, :, 2]], -1)
    b = H.field_part(f, P, T, FU, coat, st, isl='body', dens=1.); b.W = weights(b.P); parts = [b]; fur = []; r = np.random.default_rng(5)
    # ---- tail core
    t = np.linspace(0, 1, 11); c = spline([V(0, .165, .226)] + T_, 11); R = np.interp(t, [0, .15, .5, .8, 1], [.020, .024, .030, .026, .006]); parts.append(tube(np.c_[c, R], 9, FU, coat, w=weights, isl='tail', dens=.8, caps=(False, True)))
    # ---- tufts: positions on the skin, flow direction, length
    A = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); streak = lambda P, N, st: np.clip(np.ones(3)[None] * (.80 + .20 * ss(0, .10, st[:, 1]) + .13 * noise(np.stack([st[:, 0] * 900, st[:, 1] * 12, st[:, 0] * 0], 1), 1, 3) - .10 * bump(st[:, 0], .025, .004))[:, None], 0, 1)
    def tufts(cnt, sel, flow, L, w, lift=.35, seed=0, sp=.012):
        g = np.random.default_rng(seed); i = np.flatnonzero(sel(P[T].mean(1))); got = []
        for k in g.choice(i, size=cnt * 14, p=A[i] / A[i].sum()):
            u, v = g.random(2); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); p = P[T[k]] @ np.eye(3) if False else P[T[k, 0]] * (1 - u - v) + P[T[k, 1]] * u + P[T[k, 2]] * v
            if any(((p - q) ** 2).sum() < sp ** 2 for q in got): continue
            got.append(p)
            if len(got) == cnt: break
        for p in got:
            n = unit(H.grad(f, F([p]), .002)[0]); d = flow(p, n); d = unit(d - n * (d @ n) + V(*g.uniform(-.22, .22, 3))); l = (L(p) if callable(L) else L) * g.uniform(.8, 1.25); q = K.spike([p - n * .003 - d * l * .10, p + (d + n * lift * .9) * l * .35, p + (d + n * lift * .7 + V(0, 0, -.10)) * l * .70, p + (d + n * lift * .25 + V(0, 0, -.22)) * l], w * g.uniform(.85, 1.2), streak, 4, w * .42, weights, root=.75, nrm=n, mat=FU, isl='tuft', p=2.2); q.W = np.repeat(weights(p[None]) * .7, len(q.P), 0) + q.W * .3; q.tint = lin(np.clip(calico((p + d * l * .15)[None])[0] * g.uniform(.96, 1.04), 0, 1)); q.N = unit(.72 * H.grad(f, q.P.astype(F), .004) + .28 * n + .15 * d); fur.append(q)
    back = lambda p, n: unit(V(0, 1., -.55 - 1.2 * max(0, .5 - n[2]) * .6)); y, z = 1, 2
    tufts(120, lambda c: (c[:, 1] > -.10) & (c[:, 1] < .20) & (c[:, 2] > .150), back, .044, .0135, .22, 1, .0135)
    tufts(46, lambda c: (c[:, 1] > -.11) & (c[:, 1] < .14) & (c[:, 2] > .130) & (c[:, 2] < .175) & (np.abs(c[:, 0]) < .06), lambda p, n: V(np.sign(p[0]) * .15, .7, -1.), .050, .0135, .25, 2, .014)
    tufts(62, lambda c: (c[:, 1] < -.075) & (c[:, 1] > -.185) & (c[:, 2] > .150) & (c[:, 2] < .262), lambda p, n: unit(V(p[0] * 6, -.05 + (p[1] + .13) * 4, -1.)), .054, .0140, .40, 3, .0125)      # ruff
    tufts(26, lambda c: (c[:, 1] > .115) & (c[:, 1] < .20) & (c[:, 2] > .09) & (c[:, 2] < .19), lambda p, n: V(0, .9, -.8), .046, .0125, .30, 4, .014)
    tufts(34, lambda c: (np.abs(c[:, 0]) > .034) & (c[:, 1] < -.180) & (c[:, 1] > -.232) & (c[:, 2] > .252) & (c[:, 2] < .305), lambda p, n: V(np.sign(p[0]) * .9, .85, -.55), .027, .0080, .28, 5, .0085)                                    # cheeks
    tufts(16, lambda c: (c[:, 1] > -.205) & (c[:, 1] < -.165) & (c[:, 2] > .315), lambda p, n: V(p[0] * 5, 1, .0), .026, .0095, .25, 6, .010); tufts(18, lambda c: (c[:, 1] > .10) & (c[:, 2] > .045) & (c[:, 2] < .10), lambda p, n: V(0, .7, -.8), .022, .0080, .2, 7, .010)
    tufts(44, lambda c: (c[:, 1] < -.085) & (c[:, 1] > -.172) & (c[:, 2] > .225), lambda p, n: unit(V(p[0] * 5, 1., -.35 - 4 * abs(p[0]))), .050, .0150, .30, 8, .0125); tufts(18, lambda c: (np.abs(c[:, 0]) > .03) & (c[:, 1] < .12) & (c[:, 1] > .0) & (c[:, 2] > .15) & (c[:, 2] < .22), lambda p, n: V(np.sign(p[0]) * .3, .7, -.9), .056, .0150, .40, 9, .018)
    for i in range(104):                                                      # tail plume
        t_ = (i + .5) / 104; a = i * 2.39996; k = .06 + .94 * t_; p = np.array([np.interp(k, np.linspace(0, 1, 11), c[:, j]) for j in range(3)]); rr = np.interp(k, t, R); n = V(math.cos(a), 0, math.sin(a)); q0 = p + n * rr * .85; l = np.interp(k, [0, .3, .7, 1], [.040, .064, .070, .060]) * r.uniform(.8, 1.2); d = unit(V(0, 1, -.10) + n * .45); q = K.spike([q0 - V(0, .006, 0), q0 + (d + n * .25) * l * .4, q0 + d * l * .75, q0 + unit(d - n * .15) * l], .0135 * r.uniform(.8, 1.2), streak, 4, .006, weights, root=.75, nrm=n, mat=FU, isl='tuft', p=2.2); q.N = np.repeat(unit(n + V(0, .25, 0))[None], len(q.P), 0); q.W = np.repeat(weights(q0[None]), len(q.P), 0) * .5 + q.W * .5; q.tint = lin(np.clip(calico((q0 + V(0, .01, 0))[None])[0] * r.uniform(.94, 1.06), 0, 1)); fur.append(q)
    # ---- ears
    for s in (1, -1):
        b0, tip = V(.0325, -.199, .324), V(.0450, -.188, .3720); up = tip - b0; side = unit(V(.86, .30, -.22)); fw = unit(np.cross(side, up)) ; fw = fw if fw[1] < 0 else -fw; rows = []
        for t_ in np.linspace(0, 1, 6): wd = .0205 * (1 - t_ ** 1.35) + .0006; cc = b0 + up * t_ - fw * .002; an = np.linspace(-1, 1, 7); rows.append([cc + side * wd * u - fw * (.0125 * (1 - u * u) * (1 - .55 * t_) - .004) for u in an])
        G = np.array(rows) * V(s, 1, 1); earc = lambda P, N, st: mix(calico(P * V(1, 1, 1) + V(0, 0, 0)), rgb('d9a496')[None], 0) * (1 + .15 * noise(P * V(1, 1, .3), 500, 4))[:, None]; w = lambda X, s=s: (lambda k: H.one(X, 'head') * (1 - k)[:, None] + H.one(X, 'ear_L' if s > 0 else 'ear_R') * k[:, None])(ss(.318, .334, X[:, 2]))
        ear = sheet(G, FU, earc, w=w, out=G.mean((0, 1)) + fw * V(s, 1, 1) * .05, isl=f'ear{s}', dens=1.3); G2 = G * 1.; G2[:, 1:-1] += fw * V(s, 1, 1) * .0022; pk = lambda P, N, st: mix(rgb('cf9484')[None], rgb('efd9cc')[None], np.clip(ss(.35, 1., np.abs(st[:, 0] / st[:, 0].max() * 2 - 1)) + .2 * noise(P, 300, 3), 0, 1)); inn = sheet(G2, FU, pk, w=w, out=G.mean((0, 1)) - fw * V(s, 1, 1) * .05, isl=f'earin{s}', dens=1.); parts += [ear, inn]
        for u, l in ((-.5, .030), (-.15, .034), (.2, .026)): p = (b0 + side * u * .018 + fw * .003) * V(s, 1, 1); q = K.spike([p, p + (up * .3 + fw * .008) * V(s, 1, 1), p + (up * .45 + fw * .012 + side * u * .01) * V(s, 1, 1), p + unit(up + side * u * .02 + fw * .02) * V(s, 1, 1) * l], .0042, streak, 4, .002, w, root=.8, nrm=fw * V(s, 1, 1), mat=FU, isl='tuft'); q.tint = lin(rgb('eee4d6')); fur.append(q)
        # ---- eye and lid
        ce = EYE * V(s, 1, 1); az, el = np.meshgrid(np.linspace(-1.25, 1.25, 11), np.linspace(-1.1, 1.1, 9)); out = unit(V(s * .16, -1, .03)); sd = unit(np.cross(V(0, 0, 1), out)); u3 = np.cross(out, sd); q = ce + ER * (np.stack([np.sin(az) * np.cos(el)], -1) * sd + np.sin(el)[..., None] * u3 + (np.cos(az) * np.cos(el))[..., None] * out)
        def eye(P, N, st, ce=ce, sd=sd, u3=u3):
            a, b = (P - ce) @ sd, (P - ce) @ u3; d = np.hypot(a, b); c = mix(rgb('d8b04a')[None], rgb('7f9a45')[None], ss(.0095, .0040, d)); c = c * (1 + .12 * np.sin(np.arctan2(b, a) * 29))[:, None]; c = mix(c, rgb('241a12')[None], ss(.0092, .0108, d)); c = mix(c, rgb('0b0908')[None], ss(1.04, .92, np.sqrt((a / .0050) ** 2 + (b / .0074) ** 2))); c = c * (1 - .45 * ss(.002, .0095, b))[:, None]; c = mix(c, np.ones((1, 3)), np.maximum(ss(.0025, .0018, np.hypot(a - .0030, b - .0040)), .6 * ss(.0013, .0008, np.hypot(a + .0030, b + .0030)))); return np.clip(c, 0, 1)
        parts.append(sheet(q, SK, eye, w=lambda X: H.one(X, 'head'), out=ce, isl=f'eye{s}', dens=4.)); el2, az2 = np.meshgrid(np.linspace(.62, 2.35, 6), np.linspace(-1.35, 1.35, 9), indexing='ij'); q = ce + ER * 1.055 * (np.sin(az2)[..., None] * sd + (np.cos(az2) * np.sin(el2))[..., None] * u3 + (np.cos(az2) * np.cos(el2))[..., None] * out)
        lidc = lambda P, N, st: mix(calico(P + V(0, -.012, .010) * 0 + V(0, 0, .014)) * 1.04, rgb('17100d')[None], ss(.0040, .0022, st[:, 1])); parts.append(sheet(q, FU, lidc, w=lambda X, s=s: H.one(X, 'lid_L' if s > 0 else 'lid_R'), out=ce, isl=f'lid{s}', dens=1.6))
        for i, (dz, dx, l) in enumerate(((.003, .9, .052), (0, 1., .056), (-.003, .95, .050))): p = V(s * .015, -.262, .2765 + dz); parts.append(K.spike([p, p + V(s * dx * .5, .10, dz * 14) * l, p + V(s * dx * .85, .30, dz * 20) * l, p + V(s * dx, .55, dz * 22 - .12) * l], .00085, rgb('f4f1ea'), 5, .0004, lambda X: H.one(X, 'head'), root=1., nrm=V(0, 0, 1), mat=FU, isl='whisk'))
    print('  base', sum(len(p.T) for p in parts), 'fur', len(fur), sum(len(p.T) for p in fur)); return parts, fur


# ---------------------------------------------------------------- posing
RX = lambda d: np.array(Matrix.Rotation(math.radians(d), 3, 'X')); RY = lambda d: np.array(Matrix.Rotation(math.radians(d), 3, 'Y')); RZ = lambda d: np.array(Matrix.Rotation(math.radians(d), 3, 'Z'))
def R3(p=0, y=0, r=0): return RZ(y) @ RX(-p) @ RY(r)                          # pitch up, yaw to the left, roll
def align(a, b): return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
P0 = dict(hp=V(0, .150, .222), hr=(0, 0, 0), s1=(0, 0, 0), s2=(0, 0, 0), ch=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0), headabs=1., tail=[(8, 0), (-16, 0), (-8, 0), (4, 0), (12, 0)], fL=V(.040, -.104, 0), fR=V(-.040, -.104, 0), hL=V(.048, .130, 0), hR=V(-.048, .130, 0), pw=(0, 0), hk=(0, 0), ht=(0, 0), ear=(0, 0), lid=.08, kn=.35)
def lerp(a, b, t):
    o = {}
    for k in P0: x, y = a.get(k, P0[k]), b.get(k, P0[k]); o[k] = (np.asarray(x, float) * (1 - t) + np.asarray(y, float) * t)
    return o
def ik(a, c, l1, l2, pole):
    d = c - a; L = np.linalg.norm(d); L2 = np.clip(L, abs(l1 - l2) + .012, l1 + l2 - .0015); u = d / max(L, 1e-6); c = a + u * L2; x = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = math.sqrt(max(0, l1 * l1 - x * x)); n = pole - u * (pole @ u); return a + u * x + unit(n) * h, c
def solve(q):
    """pose dict -> bone matrices (rotation delta, head position). feet: point under the paw; pw: lift angle of the front paws, hk: angle of the hocks from vertical (90 = lying on the ground)"""
    q = {**P0, **q}; M = {'root': (np.eye(3), V(0, 0, 0))}; ln = lambda n: np.linalg.norm(J[n][1] - J[n][0])
    def fk(n, p, R): Rp, hp = M[p]; M[n] = (R, hp + Rp @ (J[n][0] - J[p][0]))
    M['hips'] = (R3(*q['hr']), np.asarray(q['hp'], float)); R = M['hips'][0]
    for n, p, k in (('spine1', 'hips', 's1'), ('spine2', 'spine1', 's2'), ('chest', 'spine2', 'ch'), ('neck', 'chest', 'nk')): R = R @ R3(*q[k]); fk(n, p, R)
    A = float(q['headabs']); Rh = Matrix(R.tolist()).to_quaternion().slerp(Matrix(R3(*q['hd']).tolist()).to_quaternion(), A) if A else Matrix((R @ R3(*q['hd'])).tolist()).to_quaternion(); fk('head', 'neck', np.array(Rh.to_matrix())); R = M['hips'][0]
    for i in range(5): R = R @ RZ(q['tail'][i][1]) @ RX(q['tail'][i][0]); fk(f'tail{i + 1}', f'tail{i}' if i else 'hips', R)
    for j, s in enumerate('LR'):
        m = 1 - 2 * j; fk('ear_' + s, 'head', M['head'][0] @ RY(q['ear'][j] * m) @ RX(abs(q['ear'][j]) * .4)); fk('lid_' + s, 'head', M['head'][0] @ RX(float(q['lid']) * 80))
        def seg(n, p, a, b): Rp = M[p][0]; d0 = Rp @ (J[n][1] - J[n][0]); M[n] = (align(d0, b - a) @ Rp, a)
        fp = np.asarray(q['f' + s], float); a = math.radians(float(q['pw'][j])); w = fp + V(0, .0, .034) if a == 0 else fp + V(0, .028 - .028 * math.cos(a) , .034 * math.cos(a) + .028 * math.sin(a)); fk('uarm_' + s, 'chest', M['chest'][0]); sh = M['uarm_' + s][1]; e, w = ik(sh, w, ln('uarm_' + s), ln('farm_' + s), M['chest'][0] @ V(.10 * m, 1, .15)); seg('uarm_' + s, 'chest', sh, e); seg('farm_' + s, 'uarm_' + s, e, w); M['paw_' + s] = (RX(math.degrees(a)), w)
        hp = np.asarray(q['h' + s], float); k = math.radians(float(q['hk'][j])); ft = math.radians(float(q['ht'][j])); an = hp + V(0, .012 + 0 * k, .022 + .028 * math.sin(ft)); L = ln('hock_' + s); hk = an + V(0, L * math.sin(k + .32), L * math.cos(k + .32)); fk('thigh_' + s, 'hips', M['hips'][0]); th = M['thigh_' + s][1]; kn, h2 = ik(th, hk, ln('thigh_' + s), ln('shin_' + s), V(m * float(q['kn']), -1, .25)); seg('thigh_' + s, 'hips', th, kn); seg('shin_' + s, 'thigh_' + s, kn, h2); an = an + h2 - hk; seg('hock_' + s, 'shin_' + s, h2, an); M['foot_' + s] = (RX(math.degrees(ft)), an)
    return M


def act(arm, name, dur, fn, fps=30):
    a = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = a; n = round(dur * fps); prev = {}; rest = {b: np.array(arm.data.bones[b].matrix_local) for b in BN}
    for f in range(n + 1):
        M = solve(fn(f / n * dur)); W = {b: np.block([[M[b][0] @ rest[b][:3, :3], M[b][1][:, None]], [np.zeros((1, 3)), np.ones((1, 1))]]) for b in BN}
        for b in BN:
            p = J[b][2]; L = np.linalg.inv(rest[b]) @ rest[p] @ np.linalg.inv(W[p]) @ W[b] if p else np.linalg.inv(rest[b]) @ W[b]; pb = arm.pose.bones[b]; q = Matrix(L[:3, :3].tolist()).to_quaternion(); q = -q if b in prev and prev[b].dot(q) < 0 else q; prev[b] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
            if b == 'hips': pb.location = Vector(L[:3, 3]); pb.keyframe_insert('location', frame=f)
    t = arm.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 0, a); arm.animation_data.action = None; print('  clip', name, n + 1)


sn = lambda x: math.sin(TAU * x)
def blink(t, at, w=.11): return max(0., max(1 - abs(t - a) / w for a in at)) ** .6
SIT = dict(hp=V(0, .095, .092), hr=(38, 0, 0), s1=(16, 0, 0), s2=(6, 0, 0), ch=(-26, 0, 0), nk=(-16, 0, 0), hd=(0, 0, 0), fL=V(.024, -.078, 0), fR=V(-.024, -.078, 0), hL=V(.060, .000, 0), hR=V(-.060, .000, 0), hk=(72, 72), kn=.75, lid=.10, tail=[(36, 14), (10, 44), (2, 48), (0, 46), (0, 38)])
def cat_sit(t):
    T = 6.; u = t / T; b = sn(u * 3); fl = bump(t, 3.1, .22) * 24 + bump(t, 3.65, .25) * -16; q = dict(SIT); q['hp'] = SIT['hp'] + V(0, 0, .0008 * b); q['s2'] = (6 + 1.0 * b, 0, 0); lk = 17 * (ss(.9, 1.4, t) - ss(2.5, 3.1, t)) - 14 * (ss(3.9, 4.4, t) - ss(5.1, 5.7, t)); q['hd'] = (2 * sn(u * 2) - 4 * bump(t, 4.6, .5), lk, .18 * lk); q['nk'] = (-16 + .8 * b, .25 * lk, 0)
    q['tail'] = [(36, 14), (10, 44), (2, 48), (0 - .5 * fl, 42 + .5 * fl + 5 * sn(u * 2)), (-.9 * abs(fl) - 3, 34 + fl + 9 * sn(u * 2 + .1))]; q['ear'] = (22 * bump(t, 1.9, .07) + 22 * bump(t, 2.08, .07), 16 * bump(t, 4.9, .08)); q['lid'] = max(.10, blink(t, (1.3, 3.8, 4.1))); return q
LOAF = dict(hp=V(0, .085, .080), hr=(17, 4, 0), s1=(4, 4, 0), s2=(-17, 4, 0), ch=(-12, 3, 0), nk=(-36, 6, 0), hd=(-6, 24, 10), headabs=1., fL=V(.040, -.255, 0), fR=V(-.012, -.262, 0), hL=V(.066, .000, 0), hR=V(-.062, .005, 0), hk=(74, 74), kn=.9, tail=[(14, 34), (4, 58), (0, 52), (0, 40), (0, 26)], lid=1.)
def cat_sleep(t):
    b = .5 - .5 * math.cos(TAU * t / 3.6); s = b ** 1.3; q = dict(LOAF); q['hp'] = LOAF['hp'] + V(0, 0, .0030 * s); q['s1'] = (4 + 3.2 * s, 4, 0); q['s2'] = (-17 - 3.4 * s, 4, 0); q['ch'] = (-12 - 1.4 * s, 3, 0); q['hd'] = (-6 + 1.4 * s, 24, 10); q['ear'] = (12 * bump(t, 5.2, .07) + 14 * bump(t, 5.4, .06), 0); q['tail'] = [(14, 34), (4, 58), (0, 52), (0, 40 + 3 * sn(t / 7.2)), (0, 26 + 8 * sn(t / 7.2))]; return q
def step(ph, duty, L, lift):
    """foot: forward offset (positive = ahead) and height"""
    ph %= 1.
    if ph < duty: return L * (.5 - ph / duty), 0., 0.
    k = (ph - duty) / (1 - duty); e = k * k * (3 - 2 * k); return L * (e - .5), lift * math.sin(math.pi * k) ** .9, math.sin(math.pi * k)
def cat_walk(t, T=.72, v=.5):
    u = t / T; D = .62; L = v * T * D; q = dict(P0); q['tail'] = [(-30, 5 * sn(u)), (-20, 5 * sn(u - .1)), (-4, 7 * sn(u - .2)), (18, 8 * sn(u - .3)), (26, 9 * sn(u - .4))]; pw, ht, hk = [], [], []
    for s, m, o in (('L', 1, 0.), ('R', -1, .5)): a, h, k = step(u + o, D, L, .030); q['h' + s] = V(m * .040, .125 - a, h); ht.append(38 * k + 18 * ss(D - .16, D, (u + o) % 1) * (((u + o) % 1) < D)); hk.append(-10 + 60 * (.5 - a / L) * .5 + 22 * k); a, h, k = step(u + o - .22, D, L, .034); q['f' + s] = V(m * .030, -.110 - a, h); pw.append(62 * k)
    q.update(pw=pw, ht=ht, hk=hk, hp=V(.004 * sn(u), .150, .214 + .0035 * sn(2 * u + .1)), hr=(0, 3.5 * sn(u + .1), 3 * sn(u)), s1=(0, -2 * sn(u + .1), 0), s2=(1.5 * sn(2 * u), -2.5 * sn(u + .1), -2.5 * sn(u)), ch=(-1, 0, 0), nk=(-6 + 1.5 * sn(2 * u + .3), 0, 0), hd=(-3 + 1.5 * sn(2 * u + .2), 0, 0)); return q
def cat_run(t, T=.40, v=2.4):
    u = t / T; D = .30; L = .27; q = dict(P0); fx = sn(u + .05); pw, ht, hk = [], [], []
    for s, m, o in (('L', 1, .0), ('R', -1, .07)): a, h, k = step(u + o, D, L, .055); q['h' + s] = V(m * .040, .115 - a - .02 * fx, h); ht.append(50 * k); hk.append(10 + 60 * (.5 - a / L) + 15 * k); a, h, k = step(u + o + .46, D, L, .060); q['f' + s] = V(m * .032, -.125 - a, h); pw.append(75 * k)
    q.update(pw=pw, ht=ht, hk=hk, hp=V(0, .150, .212 + .020 * sn(u - .22)), hr=(9 * sn(u + .28), 0, 0), s1=(-9 * fx, 0, 0), s2=(-9 * fx, 0, 0), ch=(4 * fx, 0, 0), nk=(-14 + 5 * fx, 0, 0), hd=(-4 + 3 * sn(u + .3), 0, 0), tail=[(-6 + 8 * sn(u), 0), (-6 + 8 * sn(u - .1), 3), (2 + 8 * sn(u - .2), 0), (6 + 9 * sn(u - .3), -3), (8 + 10 * sn(u - .4), 0)], ear=(-14, -14)); return q
BOW_ = dict(hp=V(0, .165, .226), hr=(-22, 0, 0), s1=(-14, 0, 0), s2=(-4, 0, 0), ch=(20, 0, 0), nk=(20, 0, 0), hd=(12, 0, 0), fL=V(.044, -.225, 0), fR=V(-.044, -.215, 0), hL=V(.048, .140, 0), hR=V(-.048, .140, 0), tail=[(-46, 0), (-26, 6), (-10, 8), (16, 8), (26, 6)], lid=1., ear=(-16, -16))
ARCH = dict(hp=V(0, .125, .232), hr=(-14, 0, 0), s1=(24, 0, 0), s2=(16, 0, 0), ch=(-22, 0, 0), nk=(-12, 0, 0), hd=(-16, 0, 0), tail=[(-40, 0), (-20, 0), (-8, 0), (4, 0), (10, 0)], lid=.6)
def keys(K_, t):
    for (a, p), (b, q) in zip(K_[:-1], K_[1:]):
        if t <= b: return lerp(p, q, float(ss(a, b, t)))
    return K_[-1][1]
def cat_stretch(t):
    q = keys([(0, P0), (.75, BOW_), (1.75, {**BOW_, 'hr': (-25, 0, 0), 'hp': BOW_['hp'] + V(0, .012, -.002), 'ch': (23, 0, 0)}), (2.35, ARCH), (2.7, ARCH), (3.3, P0)], t); q['lid'] = min(1., q['lid']); return q
PET = {**SIT, 'hd': (17, 6, 14), 'nk': (2, 0, 4), 's2': (9, 0, 2), 'lid': 1., 'ear': (-14, -14)}
def cat_pet(t, T=2.6): u = t / T; r = sn(u); q = {k: np.array(v, float) for k, v in lerp(SIT, PET, 1.).items()}; q['hd'] += (5 * sn(u + .15), 9 * r, 12 * r); q['nk'] += (4 * sn(u + .1), 3 * r, 4 * r); q['s2'] += (1.5 * r, 0, 2.5 * r); q['tail'] = [(36, 14), (8, 42), (0, 44), (-6 - 5 * r, 34 + 6 * r), (-14 - 8 * sn(u + .1), 24 + 14 * r)]; return q
CLIPS = (('cat_sit', 6., cat_sit), ('cat_sleep', 7.2, cat_sleep), ('cat_walk', .72, cat_walk), ('cat_run', .40, cat_run), ('cat_stretch', 3.3, cat_stretch), ('cat_pet', 2.6, cat_pet))


def broom():
    """twig broom held with both hands: origin in the right palm, +Z here (= +Y in the engine, the blade axis of the weapon socket) towards the short end"""
    r = np.random.default_rng(2); out = [tube([(0, 0, -.98, .0125), (.003, .002, -.5, .0120), (0, 0, 0, .0115), (.001, 0, .17, .0110)], 7, 'wood_light', up=(0, 1, 0), caps=(True, True), tint=V(.75, .66, .56))]; one = lambda X: np.zeros((len(X), 1))
    for z in (-.985, -.945, -.905): out.append(tube([(.026 * math.cos(a), .021 * math.sin(a), z, .0048) for a in np.linspace(0, TAU, 11)], 4, 'straw', tint=V(.42, .33, .24)))
    for i in range(70): a = i * 2.39996; q = math.sqrt((i + .5) / 70); d = V(math.cos(a), math.sin(a) * .6, 0); e = V(d[0] * .125 * q + .02, d[1] * .10 * q, -1.40 + .05 * q * q + r.uniform(-.03, .02)); p = d * .017 * q + V(0, 0, -.88); s = K.spike([p, p + V(0, 0, -.08) + d * .012 * q, (p + e) / 2 + d * .018 * q, e], .0085, (1, 1, 1), 5, .004, lambda X: np.zeros((len(X), len(BN))), root=.8, nrm=unit(d + V(0, 0, .2)), mat='straw', p=5); s.tint = V(.62, .50, .36) * r.uniform(.6, 1.2); s.W = None; out.append(s)
    return out


if __name__ == '__main__':
    t0 = time.time(); C.reset(); arm = rig(); parts, fur = make(); allp = parts + fur; print('[cat]', sum(len(p.T) for p in allp), 'tris'); im = H.paint_atlas(allp, 1024, 'cat_atlas'); M = {FU: H.material(FU, im, rough=.92), SK: H.material(SK, im, rough=.35)}; big(allp)
    for p in fur: p.occ = False
    H.bake_ao(allp, dist=.10, strength=.75, floor=.42)
    for p in parts:
        if p.isl.startswith('lid'): p.tint = 1.
    H.assemble('cat_body', allp, arm, M); br = broom(); H.bake_ao(br, dist=.08, strength=.7); bo = H.assemble('broom', br, None, {})
    for c in CLIPS: act(arm, *c)
    [setattr(b, 'matrix_basis', Matrix.Identity(4)) for b in arm.pose.bones]; C.export('figures', [arm, bo], anim=True, embed=True, export_skins=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_optimize_animation_size=True); print(f'done {time.time() - t0:.1f}s')
