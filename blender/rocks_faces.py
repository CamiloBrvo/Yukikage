"""The two skins that LOD0 of the walls wears, embedded in rocks.glb: cliff_face (6 m, 2048 px) and basalt_face (3 m, 1024 px): about 341 px/m.
Both are cut from public/textures/rock_a (the rock of the ground), so the wall and the ground are the same stone, plus what a close look asks for: long fractures with a worn lip, hair cracks,
frost in the hollows, lichen; on basalt also cooling joints across the column and chisel marks. Not a shared material on purpose: shared ones get "snow blown against the foot", which draws a white outline
wherever a wall stands in a steep slope.   Run by rocks_out.write, or alone: Blender -b --factory-startup -P blender/rocks_faces.py -- <folder>"""
import os, sys, subprocess; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, surfaces as S
from surfaces import Tile, ss, mix, rgb, F
METRES = dict(cliff_face=6., basalt_face=3.)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-6) ** (1 / 2.4) - .055)


def load(k, n):
    """rock_a_<k> as n x n, V up, 0..1"""
    exe = S.CWEBP.replace('cwebp', 'dwebp'); b = subprocess.run([exe, '-quiet', '-ppm', '-scale', str(n), str(n), os.path.join(S.ROOT, 'public', 'textures', f'rock_a_{k}.webp'), '-o', '-'], capture_output=True, check=True).stdout
    return (np.frombuffer(b.split(b'\n', 3)[3], np.uint8, n * n * 3).reshape(n, n, 3)[::-1] / 255.).astype(F)


def crack(t, bd, w, on):
    """distance to a line -> depth 0..1 of the crack and the worn lip beside it"""
    return (1 - ss(w * .25, w, bd)) * on, (1 - ss(w, w * 4.5, bd)) * ss(w * .4, w * 1.2, bd) * on


def lichen(t, thr, su=.16):
    """colonies with ragged edges: cover and tone"""
    return ss(thr, thr + .22, t.fbm(su, None, 6, .68) + .55 * np.clip(t.noise(1.1), -1.5, 1.5)), np.clip(t.fbm(.012, None, 3), -1.5, 1.5)


def finish(name, t, h, dark, lip, frost, colony, d, ao=.5):
    c, n, o = load('col', t.n), load('nrm', t.n) * 2 - 1, load('orm', t.n); L = lin(c); mean = L.reshape(-1, 3).mean(0); L = L * (1 - ao * (1 - o[..., :1])); rel = t.blur(o[..., 2], t.px * 2); rel = (rel - np.median(rel)) * 2
    L = mix(L, L * .34, dark * .9); L = mix(L, L * 1.55 + mean * .12, lip * .8); tl, m = colony; L = mix(L, np.array([.33, .34, .29], F) * (.72 + .3 * tl)[..., None], m * .42)
    lum = L.mean(2); fine = (lum - t.blur(lum, .03)) / (lum.std() + 1e-6); f = np.clip(frost * ss(-.9, 1.7, .75 * t.fbm(.09, None, 6, .75) - .8 * rel + .9 * fine), 0, 1); L = mix(L, np.array([.34, .41, .50], F) * (1 + .22 * np.clip(fine, -1.5, 1.5))[..., None], f * .42); L = L * (mean / L.reshape(-1, 3).mean(0))
    gx, gy = ((np.roll(h, -1, a) - np.roll(h, 1, a)) / (2 * t.px) for a in (1, 0)); k = 1 / np.sqrt(1 + (gx * gx + gy * gy) / 2.); q = np.stack([n[..., 0] / np.maximum(n[..., 2], .2) * .95 - gx * k, n[..., 1] / np.maximum(n[..., 2], .2) * .95 - gy * k, np.ones_like(h)], -1); q /= np.linalg.norm(q, axis=2)[..., None]; out = {}
    for s, a, qu in (('col', srgb(L), 78), ("nrm", q * .5 + .5, 66)): p = os.path.join(d, f'{name}_{s}'); S.png(p + '.png', a); subprocess.run([S.CWEBP, '-quiet', '-m', '5', '-sharp_yuv', '-q', str(qu), p + '.png', '-o', p + '.webp'], check=True); os.remove(p + '.png'); out[s] = p + '.webp'
    return out


def cliff_face(d):
    t = Tile(2048, 6., 31); w = [t.fbm(1.1, None, 7, .55) * .085 for _ in range(2)]; bd, I, _ = t.cells(4, 5, .95, True, *w); a, la = crack(t, bd, .013, ss(-.35, .45, t.noise(.8))); w = [t.fbm(.5, None, 6, .55) * .035 for _ in range(2)]; bd, I2, _ = t.cells(13, 17, .95, True, *w); b, lb = crack(t, bd, .0065, ss(.35, 1.1, t.noise(.7)))
    st = S.tone(t, I, 20) * .006 * (1 - ss(0, .05, 0 * bd)); m, tl = lichen(t, 1.75); h = -.014 * a - .006 * b + .003 * la + st + .0012 * m; return finish('cliff_face', t, h, np.clip(a + .8 * b, 0, 1), np.clip(la * ss(-.5, 1., t.noise(.2)) + .5 * lb, 0, 1), ss(.0, 1.3, t.noise(1.3)), (tl, m), d)


def basalt_face(d):
    t = Tile(1024, 3., 32); a = la = 0; r = t.r
    for k in range(15):                                # cooling joints: across the column, jagged, 0.4 to 1.4 m long
        cu, cv, l = *r.uniform(0, t.S, 2), r.uniform(.4, 1.4) / 2; du = (t.u - cu + t.S / 2) % t.S - t.S / 2; wv = t.fbm(.35, None, 5, .55) * .016; dv = np.abs((t.v + wv + r.normal(0, .1) * du - cv + t.S / 2) % t.S - t.S / 2); q, lq = crack(t, dv, .013, 1 - ss(l * .75, l, np.abs(du))); a, la = np.maximum(a, q), np.maximum(la, lq)
    w = [t.fbm(.4, None, 5, .55) * .03 for _ in range(2)]; bd, I2, _ = t.cells(9, 6, .95, True, *w); b, lb = crack(t, bd, .007, ss(.5, 1.2, t.noise(.5))); ch = t.fbm(.45, .035, 3) * ss(-.6, .8, t.noise(.6)); ves = ss(1.7, 2.2, t.noise(.018) + .4 * t.noise(.15)); m, tl = lichen(t, 1.85)
    h = -.013 * a - .005 * b + .003 * la + .0016 * ch - .003 * ves + .0012 * m; return finish('basalt_face', t, h, np.clip(a + .8 * b + .5 * ves, 0, 1), np.clip(la * ss(-.5, 1., t.noise(.2)) + .5 * lb, 0, 1), ss(.1, 1.3, t.noise(.7)), (tl, m), d)


if __name__ == '__main__': d = sys.argv[sys.argv.index('--') + 1]; os.makedirs(d, exist_ok=True); print(cliff_face(d), basalt_face(d))
