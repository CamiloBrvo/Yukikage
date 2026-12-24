"""Heads of children for the people kit: the sculpt of the adults is painted first, then its space is bent (warp) into the proportions of a child: features low and close together, big eyes, short round jaw, high domed forehead, short neck.
The k_* hair styles of figures_hair.py go through the same bend, so that every child style fits every child face. Straw hats and `under` stay as they are."""
import numpy as np
from human_lib import V, ss, bump, unit
EYE = V(.0312, 0, 1.6520)
# eye: magnification; low: how far the features sink (1 = usual); chub: cheeks; chin: narrowing of the chin; drop: head sunk into the collar (m); brow: extra forehead
K0 = dict(eye=1.26, low=1., chub=1., chin=1., drop=.018, dome=1., nose=1.)
ZK = np.array([1.40, 1.500, 1.5450, 1.5820, 1.6060, 1.6300, 1.6520, 1.6720, 1.7000, 1.7450, 1.8000, 1.95])
ZD = np.array([0, 0, .0120, .0040, -.0010, -.0070, -.0110, -.0110, -.0060, .0030, .0080, .008])


def warp(P, **k):
    k = {**K0, **k}; P = np.array(P, float); x, y, z = P.T; ax, sg = np.abs(x), np.sign(x); fr = ss(-.02, -.06, y); hd = ss(1.500, 1.555, z)
    # the eyes, lids and lashes grow around the pupils, more in height than in width
    dx, dz = ax - EYE[0], z - EYE[2]; r = np.hypot(dx * .75, dz); m = (k['eye'] - 1) * ss(.036, .011, r) * fr; ax1, z1 = ax + dx * m * .62, z + dz * m * 1.5
    # vertical: chin up, eyes and brows down, crown up
    fine = np.linspace(1.40, 1.95, 200); d = np.interp(fine, ZK, ZD); d = np.convolve(np.pad(d, 6, 'edge'), np.hanning(15)[1:-1] / np.hanning(15).sum(), 'valid'); z2 = z1 + k['low'] * np.interp(z1, fine, d)
    # round cheeks that run into the jaw, wide temples
    w = 1 + .075 * k['chub'] * bump(z, 1.5930, .034) * ss(.0, .035, ax) + .065 * ss(1.65, 1.71, z) - .05 * k['chin'] * bump(z, 1.5480, .015) * fr; ax2 = ax1 * (1 + (w - 1) * hd); g = lambda cx, wx, cz, wz: np.exp(-((ax - cx) / wx) ** 2 - ((z - cz) / wz) ** 2)
    # forward: cheeks, forehead, the hollow beside the root of the nose; backward: chin, bridge and tip of the nose, brow ridge
    y2 = y + hd * fr * (-.0045 * k['chub'] * g(.040, .018, 1.5980, .022) - .0050 * k['dome'] * bump(z, 1.7080, .026) * ss(.060, .030, ax) - .0035 * g(.0165, .0095, 1.6650, .0085) + .0050 * k['chin'] * g(0, .026, 1.552, .013) + k['nose'] * (.0065 * g(0, .012, 1.6420, .017) + .0040 * g(0, .013, 1.6130, .012)) + .0012 * g(.026, .024, 1.6780, .007))
    y2 = y2 - hd * .0022 * g(0, .019, 1.5830, .0095) * fr          # the lips stand out of the cheeks
    return np.stack([sg * ax2, y2, z2 - k['drop'] * hd], 1)


def bend(parts, **k):
    """warp every level of every KP, normals included"""
    done = set()
    for q in parts:
        for p in q.each():
            if id(p) in done: continue
            done.add(id(p)); P = np.asarray(p.P, float)
            if p.N is not None and len(p.N) == len(P):
                h = 2e-4; J = np.stack([(warp(P + e * h, **k) - warp(P - e * h, **k)) / (2 * h) for e in np.eye(3)], 2); p.N = unit(np.einsum('nji,nj->ni', np.linalg.inv(J), np.asarray(p.N, float)))
            p.P = warp(P, **k)
    return parts


CHILD = dict(jaw=.93, short=.6, smile=.0030, fill=.8, fat=.2, puff=1., brow_soft=1.8, chinw=.96, chin=.001, nose=.60, nosew=.92, nosel=.0025, lips=1.05, mouth=.80, open=1.20, slant=1, eye=1.10, neck=.74)
SOFT = dict(lash=0., shave=.30, shadow='a8705a')
FACES = {
    # Kenta: 8 to 11, sunburnt, scraped nose
    'boy': (dict(CHILD, jaw=.97, open=1.15), dict(SOFT, tone='d29c78', lip='c07a68', blush=.55, brow=dict(inner=.0055, w=1.35, c='33251e', up=.0035, lift=-.004, n=300, a=.75), scar=(((.004, 1.630), (.010, 1.618), .0009),))),
    # Hana: 7 to 11, light and rosy
    'girl': (dict(CHILD, jaw=.90, open=1.25, slant=2, nosew=.86, mouth=.76), dict(SOFT, tone='dfb294', lip='c67f70', blush=.70, brow=dict(inner=.0055, w=1.05, c='3a2a22', up=.0045, lift=-.005, n=280, a=.62))),
    # 3 to 6, boys and girls: all cheeks
    'tot': (dict(CHILD, jaw=.95, fat=.5, puff=1.5, nose=.50, nosew=.88, mouth=.70, open=1.28, eye=1.12), dict(SOFT, tone='e3b698', lip='cc8272', blush=.95, brow=dict(inner=.0055, w=1.05, c='4a362b', up=.0055, lift=-.006, n=240, a=.50))),
    # 12 to 14: the face begins to lengthen, freckles
    'lad': (dict(CHILD, jaw=.98, short=.2, fill=.6, fat=0., puff=.3, brow_soft=1.1, nose=.78, nosew=1.0, mouth=.88, open=1.02, eye=1.06), dict(SOFT, tone='c98f6b', lip='b46f5e', blush=.50, spots=.45, brow=dict(inner=.0030, w=1.45, c='2c201a', up=.0015, lift=-.003, n=320, a=.85))),
}
BEND = {'boy': dict(), 'girl': dict(eye=1.28, chub=.8, chin=1.1), 'tot': dict(eye=1.34, low=1.30, chub=1.2, chin=1.0, dome=1.5, drop=.020), 'lad': dict(eye=1.12, low=.60, chub=.45, chin=.6, nose=.4, drop=.013)}
IRIS = {'boy': '3f2614', 'girl': '4a2b17', 'tot': '3a2212', 'lad': '46301c'}
