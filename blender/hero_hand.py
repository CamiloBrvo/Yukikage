"""The hero's hands: distance field built phalanx by phalanx with its own blend at every joint, relaxed curl at rest so that the fist closes on the grip."""
import math
import numpy as np
import human_lib as H, hero_kit as K
from human_lib import V, F, ss, mix, bump, rgb, unit, smin, smax, ell, rcone, chain, rotm, noise, fbm
# finger: (f across the hand, knuckle s, proximal, middle, distal length, radius)
L = [(.0242, .0880, .0360, .0235, .0205, .0078), (.0078, .0925, .0400, .0268, .0215, .0081), (-.0085, .0895, .0370, .0250, .0212, .0077), (-.0236, .0830, .0290, .0195, .0185, .0067)]
SPREAD = (.10, .02, -.04, -.12); CURL = ((3, 17, 40), (3, 19, 43), (3, 19, 43), (3, 20, 44))                                # degrees of each phalanx below the hand plane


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
            fing = smin(fing, e, .0014); d = smin(d, ell(P, q[1] + V(-.001, 0, .0052), (.0085, .0062, .0058)), .006); d = smin(d, chain(P, [(*(q[1] + V(-.006, 0, .0062)), .0026), (.030, q[1][1] * .45, lift + .0098, .0020)]), .006)      # knuckle, tendon
        d = smin(d, fing, .0055); th = chain(P, [(.016, .019, lift - .006, .0130), (.040, .0360, lift - .0095, .0108)]); th = smin(th, chain(P, [(.040, .0360, lift - .0095, .0104), (.066, .0500, lift - .0125, .0090)]), .004); th = smin(th, chain(P, [(.066, .0500, lift - .0125, .0092), (.087, .0560, lift - .0165, .0072)]), .004); web = ell(P, (.050, .0275, lift - .0040), (.022, .0120, .0062), rotm(0, 0, 32)); return smin(d, web, .009), th
    return f


def nails(q):
    """mask and height of the nails for points in hand coordinates (s, f, o) with normals"""
    m = np.zeros(len(q))
    for i in range(4): b, r = bones(i, .009); a, e = b[3], b[4]; u = unit(e - a); up = V(-u[2] * -1, 0, 0) * 0 + unit(np.cross(u, np.cross(V(0, 0, 1), u))); d = q - (a + (e - a) * .92); s, t, o = d @ u, d @ np.cross(up, u), d @ up; m = np.maximum(m, ss(1.05, .92, np.sqrt((s / .0062) ** 4 + (t / (r * .66)) ** 4)) * (o > 0))
    a, e = V(.066, .0500, -.0035), V(.087, .0560, -.0075); u = unit(e - a); up = unit(V(-.1, .45, .9) - u * (V(-.1, .45, .9) @ u)); d = q - (a + (e - a) * .90); s, t, o = d @ u, d @ np.cross(up, u), d @ up; return np.maximum(m, ss(1.05, .92, np.sqrt((s / .0070) ** 4 + (t / .0056) ** 4)) * (o > 0))


def paint(tone='b98767'):
    t0 = rgb(tone)
    @K.v2
    def f(q):
        side = 'L' if q.P[:, 0].mean() > 0 else 'R'; X, _ = H._hand_xf(side); p = X(q.P); s = p[:, 0]; n = fbm(q.P, 45, 2); up = q.N @ (H.OUT * (V(1, 1, 1) if side == 'L' else H.MIRROR)); c = t0[None] * (1 + .06 * n)[:, None]; k = [(bones(i, .009)[0]) for i in range(4)]; kn = np.zeros(len(s)); cr = np.zeros(len(s))
        for b in k:
            for j, w in ((1, .0075), (2, .0062), (3, .0050)): d = np.linalg.norm(p - b[j], axis=1); kn = np.maximum(kn, ss(w * 2.1, w * .8, d) * np.clip(up, 0, 1)); cr = np.maximum(cr, ss(w * 1.5, w * .6, d) * np.abs(np.sin((s - b[j][0]) * 2600)) ** 4 * (.4 + .6 * np.abs(up)))
        c = mix(c, (t0 * V(1.0, .72, .64))[None], .50 * kn + .22 * ss(.13, .18, s) + .22 * ss(.2, -.6, up)); c = mix(c, (t0 * V(.62, .45, .40))[None], .35 * cr); pl = ss(-.3, -.7, up) * np.maximum(bump(p[:, 1] - .30 * (s - .03), .004, .0011), bump(p[:, 1] + .35 * (s - .06), -.004, .0011)) * ss(.02, .03, s) * ss(.085, .075, s); c = mix(c, (t0 * V(.66, .46, .42))[None], .5 * pl); nl = nails(p); c = mix(c, rgb('c79a83')[None], nl * .75); dirt = ss(.3, .8, fbm(q.P, 90, 5)); c = mix(c, (t0 * .55)[None], .22 * dirt)
        return dict(col=np.clip(c, 0, 1), h=.00005 * noise(q.P, 1300, 3) - .00035 * cr - .0004 * pl + .0003 * nl, rough=.58 - .25 * nl)
    return f


H.hand_field = hand_field                                                       # H.hand() of this process builds this hand
