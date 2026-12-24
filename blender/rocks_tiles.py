"""Fine grain of the rocks, laid over their atlas by materials.js: public/textures/rock_{granite,slate,basalt}_{col,nrm,orm}.webp
col is NEUTRAL (linear mean .5 per channel): the shader multiplies the baked colour by 2 * col. nrm, orm as in surfaces.py.
Run: Blender's own python (or Blender -b -P) blender/rocks_tiles.py [-- out=<dir>] [only=rock_slate]"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, surfaces as S
from surfaces import Tile, ss, mix, rgb, F
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; O = dict(a.split('=', 1) for a in A if '=' in a)
if 'out' in O: S.TEX = O['out']; os.makedirs(S.TEX, exist_ok=True)


def neutral(c):
    """scales the colour so that its mean in linear light is .5"""
    l = np.where(c <= .04045, c / 12.92, ((np.clip(c, 0, 4) + .055) / 1.055) ** 2.4); l = l * (.5 / l.reshape(-1, 3).mean(0)); return np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-6) ** (1 / 2.4) - .055).astype(F)


def rock_granite(n):
    """interlocked crystals: pale feldspar, grey quartz, black mica; pitted, no direction. 2 m"""
    t = Tile(n, 2., 11); w = [t.noise(.03) * .006 for _ in range(4)]; bd, I, _ = t.cells(190, 190, .95, False, w[0], w[1]); r = S.tone(t, I, 190 * 190, 0, 1); bd2, I2, _ = t.cells(330, 330, .95, False, w[2], w[3]); r2 = S.tone(t, I2, 330 * 330, 0, 1); a, b = t.fbm(.5, None, 4), t.fbm(.07, None, 4)
    mica = ss(.84, .90, r2 + .05 * b); fel = ss(.55, .75, r); x = .60 + .10 * (r - .5) + .14 * fel + .05 * a + .05 * b; c = np.repeat(x[..., None], 3, 2) * np.array([1.0, .99, .97], F); c = mix(c, np.full_like(c, .34), mica * .7); pit = ss(1., 1.9, t.fbm(.045, None, 3)); c *= (1 - .35 * pit)[..., None]
    h = .0011 * (r - .5) + .0009 * fel - .0010 * mica - .0045 * pit + .0022 * b + .004 * a + .0005 * t.noise(.006); S.save('rock_granite', t, neutral(c), h, .84 - .10 * fel + .05 * pit, ns=1., radii=(.006, .02, .07))


def rock_slate(n):
    """split andesite and bedded stone: conchoidal flakes with parallel edges, faint laminae along U, hair cracks. 4 m"""
    t = Tile(n, 4., 12); h = 0; q = 0
    for k, (cx, cy, amp) in enumerate(((7, 11, .016), (17, 26, .008), (38, 60, .0035))):
        d = .05 / 2 ** k; bd, I, V = t.cells(cx, cy, .9, True, t.fbm(1. / 2 ** k, None, 4) * d, t.fbm(1. / 2 ** k, None, 4) * d * .5); m = cx * cy; o, sx, sy = S.tone(t, I, m), S.tone(t, I, m), S.tone(t, I, m); g = ss(-.4, .8, t.noise(.7)); h = h + g * (amp * o * .6 + .05 / (k + 1) * (sx * V[..., 0] + sy * V[..., 1])); q = q + g * o * (.4, .3, .25)[k]
    la = t.fbm(1.4, .035, 3) * ss(-.5, .9, t.noise(.8)); a, b, f = t.fbm(.8, None, 4), t.fbm(.12, None, 5, .6), t.noise(.010); h = t.blur(np.asarray(h, F), .004) + .0022 * la + .0030 * b + .0009 * f; x = .55 + .055 * q + .05 * la + .035 * a + .06 * b + .035 * f
    pit = ss(1.3, 2., t.fbm(.05, None, 3)); h -= .003 * pit; c = np.repeat(x[..., None], 3, 2); c = mix(c, c * np.array([1.05, 1., .93], F), ss(0, 1.6, t.fbm(.5, None, 3))) * (1 - .3 * pit)[..., None]; S.save('rock_slate', t, neutral(c), h, .80 + .05 * b, ns=1., radii=(.006, .025, .09))


def rock_basalt(n):
    """fine dark stone: vesicles, soft pecking, hair cracks across the column. 2.5 m"""
    t = Tile(n, 2.5, 13); a, b, f = t.fbm(.6, None, 4), t.fbm(.09, None, 5, .62), t.noise(.007); ves = ss(1.55, 2.1, t.noise(.016) + .4 * t.noise(.12)); pk = np.abs(t.fbm(.05, .035, 3)); bd, I, _ = t.cells(5, 9, .95, True, t.fbm(.3, None, 4) * .06, t.fbm(.3, None, 4) * .06); cr = (1 - ss(0, .0045, bd)) * ss(.1, 1., t.noise(.35))
    h = .0028 * b + .0018 * pk + .0007 * f - .0032 * ves - .006 * cr + .003 * a; x = .52 + .05 * a + .075 * b + .035 * f + .03 * pk; c = np.repeat(x[..., None], 3, 2) * (1 - .45 * ves - .5 * cr)[..., None]; c = mix(c, c * np.array([1.08, 1., .90], F), ss(.2, 1.6, t.fbm(.35, None, 4))); S.save('rock_basalt', t, neutral(c), h, .74 + .06 * b + .1 * ves, ns=1., radii=(.006, .02, .07))


for f in (rock_granite, rock_slate, rock_basalt):
    if f.__name__ in O.get('only', f.__name__).split(','): f(1024); print('[tiles]', f.__name__, flush=True)
