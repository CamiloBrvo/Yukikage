"""The hero's hands: distance field built phalanx by phalanx with its own blend at every joint, relaxed curl at rest so that the fist closes on the grip."""
import math
import numpy as np
import human_lib as H, hero_kit as K
from human_lib import V, F, ss, mix, bump, rgb, unit, smin, smax, ell, rcone, chain, rotm, noise, fbm
# finger: (f across the hand, knuckle s, proximal, middle, distal length, radius)
L = [(.0242, .0890, .0380, .0240, .0205, .0078), (.0078, .0925, .0400, .0268, .0215, .0081), (-.0085, .0900, .0385, .0250, .0212, .0077), (-.0236, .0865, .0360, .0205, .0190, .0069)]
# degrees of each phalanx below the hand plane. Fitted on the grip of the clips (fingers1 72 deg, fingers2 157 deg): with these three angles the pads land on the wrap of the handle, all along
SPREAD = (.07, .01, -.04, -.10); CURL = ((14, 35, 46), (15, 36, 48), (15, 36, 47), (15, 40, 47))
THUMB = [(.016, .019, -.006, .0132), (.047, .0365, -.0035, .0106), (.069, .0460, -.0040, .0090), (.0915, .0430, -.0065, .0074)]       # base, knuckle, joint, tip (s, f, o, radius)
THUMB_W = (0, .62, .42, .24)                                                      # share of the thumb bone: the clips swing it 52 deg out of the palm; a partial share lays it along the handle, pad on the wrap, beside the index


def bones(i, lift):
    f, k0, a, b, c, r = L[i]; p = V(k0 - .012, f, lift + .0010); o = [p, V(k0, f, lift + .0014)]
    for l, d in zip((a, b, c * .82), CURL[i]): d = math.radians(d); o.append(o[-1] + l * V(math.cos(d) * math.cos(SPREAD[i]), math.cos(d) * math.sin(SPREAD[i]), -math.sin(d)))
    return o, r


def hand_field(size=1., lift=.009, iron=False):
    B = [bones(i, lift) for i in range(4)]
    def f(P):
        d = ell(P, (.050, .0005, lift + .0005), (.048, .0350 * size, .0118)); d = smin(d, rcone(P, (-.03, 0, .001), (.014, 0, lift * .7), .0235, .0215), .020); d = smin(d, ell(P, (.030, .021, lift - .009), (.028, .0150, .0120), rotm(0, 0, 24)), .012); d = smin(d, ell(P, (.044, -.021, lift - .0075), (.036, .0115, .0100)), .012); d = smin(d, ell(P, (.082, .001, lift - .0065), (.013, .031, .0085)), .008)
        d = smax(d, -ell(P, (.050, .001, lift - .0200), (.024, .014, .0100)), .012); fing = np.full(len(P), 9, F)                              # hollow of the palm
        for (q, r) in B:
            e = rcone(P, q[0], q[1], r * 1.16, r * 1.12); k = [(r * 1.12, r * 1.00), (r * 1.02, r * .93), (r * .92, r * .74)]
            for a, b, (ra, rb) in zip(q[1:-1], q[2:], k): e = smin(e, rcone(P, a, b, ra * .97, rb), .0022)
            for j in (2, 3): e = smin(e, ell(P, q[j] + V(0, 0, r * .30), (r * .95, r * .86, r * .80)), .003)                                    # joints
            for a, b, w in ((1, 2, .62), (2, 3, .60)): m = q[a] * .45 + q[b] * .55; e = smin(e, ell(P, m - V(0, 0, r * .40), (r * 1.35, r * .84, r * .74)), .003)  # pads
            if iron: e = np.minimum(e, 9) + .0004
            fing = smin(fing, e, .0014 if iron else .0005); d = smin(d, ell(P, q[1] + V(-.001, 0, .0052 if iron else .0074), (.0085, .0062, .0058) if iron else (.0092, .0064, .0064)), .006 if iron else .0045); d = smin(d, chain(P, [(*(q[1] + V(-.006, 0, .0062)), .0026), (.030, q[1][1] * .45, lift + .0098, .0020)]), .006)      # knuckle, tendon
        d = smin(d, fing, .0055); T_ = [V(*q[:3]) for q in THUMB]; R_ = [q[3] for q in THUMB]; th = rcone(P, T_[0], T_[1], R_[0], R_[1] * .97); th = smin(th, rcone(P, T_[1], T_[2], R_[1] * .95, R_[2] * .92), .004); th = smin(th, rcone(P, T_[2], T_[3], R_[2] * .97, R_[3]), .003); th = smin(th, ell(P, T_[2] * .35 + T_[3] * .65 - V(0, .0006, .0022), (.0105, R_[3] * .98, R_[3] * .90)), .003)
        web = ell(P, (.046, .0265, lift - .0060), (.020, .0110, .0060), rotm(0, 0, 32)); return smin(d, web, .009), th
    return f


def nails(q):
    """mask and height of the nails for points in hand coordinates (s, f, o) with normals"""
    m = np.zeros(len(q))
    for i in range(4): b, r = bones(i, .009); a, e = b[3], b[4]; u = unit(e - a); up = V(-u[2] * -1, 0, 0) * 0 + unit(np.cross(u, np.cross(V(0, 0, 1), u))); d = q - (a + (e - a) * .92); s, t, o = d @ u, d @ np.cross(up, u), d @ up; m = np.maximum(m, ss(1.05, .92, np.sqrt((s / .0062) ** 4 + (t / (r * .66)) ** 4)) * (o > 0))
    a, e = V(*THUMB[2][:3]), V(*THUMB[3][:3]); u = unit(e - a); up = unit(V(-.1, .45, .9) - u * (V(-.1, .45, .9) @ u)); d = q - (a + (e - a) * .90); s, t, o = d @ u, d @ np.cross(up, u), d @ up; return np.maximum(m, ss(1.05, .92, np.sqrt((s / .0070) ** 4 + (t / .0056) ** 4)) * (o > 0))


def paint(tone='b98767'):
    t0 = rgb(tone)
    @K.v2
    def f(q):
        side = 'L' if q.P[:, 0].mean() > 0 else 'R'; X, _ = H._hand_xf(side); p = X(q.P); s = p[:, 0]; n = fbm(q.P, 45, 2); up = q.N @ (H.OUT * (V(1, 1, 1) if side == 'L' else H.MIRROR)); c = t0[None] * (1 + .06 * n)[:, None]; k = [(bones(i, .009)[0]) for i in range(4)]; kn = np.zeros(len(s)); cr = np.zeros(len(s))
        for b in k:
            for j, w in ((1, .0075), (2, .0062), (3, .0050)): d = np.linalg.norm(p - b[j], axis=1); kn = np.maximum(kn, ss(w * 2.1, w * .8, d) * np.clip(up, 0, 1)); cr = np.maximum(cr, ss(w * 1.5, w * .6, d) * np.abs(np.sin((s - b[j][0]) * 2600)) ** 4 * (.4 + .6 * np.abs(up)))
        c = mix(c, (t0 * V(1.0, .72, .64))[None], .62 * kn + .22 * ss(.13, .18, s) + .22 * ss(.2, -.6, up)); c = mix(c, (t0 * V(.72, .55, .49))[None], .16 * cr); pl = ss(-.3, -.7, up) * np.maximum(bump(p[:, 1] - .30 * (s - .03), .004, .0011), bump(p[:, 1] + .35 * (s - .06), -.004, .0011)) * ss(.02, .03, s) * ss(.085, .075, s); c = mix(c, (t0 * V(.66, .46, .42))[None], .5 * pl); nl = nails(p); c = mix(c, rgb('c79a83')[None], nl * .75); D_ = np.sort(np.stack([np.minimum.reduce([_seg(p, b[j], b[j + 1])[0] for j in range(1, 4)]) for b in k], 1), 1); gap = ss(.0042, .0006, D_[:, 1] - D_[:, 0]) * ss(.086, .098, s) * ss(.016, .0085, D_[:, 0]); c = mix(c, (t0 * V(.42, .26, .22))[None], .80 * gap)      # shadow and dirt between the fingers
        dirt = ss(.3, .8, fbm(q.P, 90, 5)); c = mix(c, (t0 * .55)[None], .22 * dirt)
        return dict(col=np.clip(c, 0, 1), h=.00005 * noise(q.P, 1300, 3) - .00035 * cr - .0004 * pl + .0003 * nl - .0006 * gap, rough=.58 - .25 * nl)
    return f


def _seg(p, a, b): ab = b - a; t = np.clip((p - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(p - a - t[:, None] * ab, axis=1), t


def weights(P, side=None, thumb=None):
    """skin weights of the hand from the bone chain of the OWNING finger only. thumb: mask 0..1 (None: nearest chain; plates of the gauntlet)"""
    side = side or ('L' if P[:, 0].mean() > 0 else 'R'); X, _ = H._hand_xf(side); p = X(P); s = p[:, 0]; D_ = np.stack([np.minimum.reduce([_seg(p, b[j], b[j + 1])[0] for j in range(4)]) for b, _ in (bones(i, .009) for i in range(4))], 1); k = 1 / np.maximum(D_ - D_.min(1, keepdims=True) + .0012, 1e-5) ** 3; k /= k.sum(1, keepdims=True)
    kn = k @ np.array([q[1] for q in L]); ps = k @ np.array([min(.131, bones(i, .009)[0][2][0] + .003) for i in range(4)]); h = ss(.505, .548, s + .53); f1 = ss(kn - .016, kn + .013, s); f2 = ss(ps - .007, ps + .007, s); f1 = np.maximum(f1, f2)
    T_ = [V(*q[:3]) for q in THUMB]; d, t = zip(*[_seg(p, T_[j], T_[j + 1]) for j in range(3)]); d, t = np.array(d), np.array(t); j = np.argmin(d, 0); u = t[j, np.arange(len(p))]; w0, w1 = np.array(THUMB_W)[j], np.array(THUMB_W)[j + 1]; th = w0 + (w1 - w0) * ss(0, 1, u); own = (d.min(0) < D_.min(1)).astype(float) * (s > .02) if thumb is None else thumb; th = th * own
    W = np.zeros((len(P), len(H.BN)))
    for b, w in (('forearm', 1 - h), ('hand', h * (1 - f1 * (1 - own)) - th * h), ('fingers1', h * (f1 - f2) * (1 - own)), ('fingers2', h * f2 * (1 - own)), ('thumb', th * h)): W[:, H.BI[f'{b}_{side}']] = w
    return W


def hand(side, paint, tris=1500, mat='skin_x', grow=0., iron=False, start=-.02, isl=None, h=.0019):
    """skinned hand from the wrist to the fingertips. grow: thickness added (gloves)"""
    pr = hand_field(iron=iron); g = lambda q: (lambda a: smin(a[0], a[1], .0095 - .0080 * ss(.042, .058, q[:, 0])) - grow)(pr(q)); P, T = H.surface_nets(g, H.axis(-.04, .19, h), H.axis(-.055, .075, h), H.axis(-.050, .045, h)); P, T = H.decimate(P, T, tris, .15 + .60 * np.maximum(ss(.08, .13, P[:, 0]), ss(.034, .042, P[:, 1]))); T = T[P[T][:, :, 0].min(1) > start]; d, t = pr(P.astype(F)); N = unit(H.grad(g, P.astype(F), .0006)); th = ss(.0035, -.0025, t - d) * ss(.020, .040, P[:, 0])
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); back = unit(N[T].mean(1))[:, 2] > -.05
    # unfolded: s runs along the curled fingers, so that the fingertips are not squeezed in the atlas
    lay = lambda q: np.stack([q[..., 1], q[..., 0] + .75 * np.clip(-.002 - q[..., 2], 0, .06) * ss(.095, .115, q[..., 0])], -1); st = lay(P[T]); st[~back, :, 0] = .15 - st[~back, :, 0]; _, inv = H._hand_xf(side); W3 = inv(P); Nw = inv(N + 0) - inv(N * 0); fw = np.cross(W3[T[:, 1]] - W3[T[:, 0]], W3[T[:, 2]] - W3[T[:, 0]])
    if (fw * Nw[T].mean(1)).sum() < 0: T, st = T[:, ::-1], st[:, ::-1]
    p = H.Part(W3, T, st, mat, paint, None, Nw, isl or f'hand{side}{mat}', dens=1.15); p.W = weights(p.P, side, th); return p.cull(np.ones(len(T), bool))


H.hand_field = hand_field                                                       # helpers of human_lib in this process see this hand
