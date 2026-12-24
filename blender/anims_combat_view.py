"""Quick look at the fight clips without Blender (numpy + PIL, one or two seconds per sheet, no machine slot needed): contact sheets and films of a mannequin.
/usr/bin/python3 blender/anims_combat_view.py sheet la1,la2 [--n 8] [--range .1-.5] [--az 38] [--out folder]     rows: three-quarter view and side view
... film la1,la2 [--az 38] [--slow 2]          mp4 with the displacement of the root applied      (a clip with a partner is always drawn with him)
... check [clip ...]                           numbers only"""
import sys, os, math, types
if 'bpy' not in sys.modules:                                               # outside Blender: rig.py only needs a vector class
    class V(tuple):
        __new__ = lambda c, v: tuple.__new__(c, (float(x) for x in v)); __add__ = lambda a, b: V(x + y for x, y in zip(a, b)); __sub__ = lambda a, b: V(x - y for x, y in zip(a, b)); __mul__ = lambda a, k: V(x * k for x in a); __rmul__ = __mul__
        x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
        def normalized(s): l = math.sqrt(sum(x * x for x in s)); return V(x / l for x in s)
    sys.modules['bpy'] = types.ModuleType('bpy'); m = types.ModuleType('mathutils'); m.Vector = V; sys.modules['mathutils'] = m
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anims_combat_kit as K
from anims_combat_kit import A, HEAD, REST


def ball(r, n=10, m=7, s=(1, 1, 1)):
    v = [(0, 0, r)] + [(r * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), r * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), r * math.cos(math.pi * j / m)) for j in range(1, m) for i in range(n)] + [(0, 0, -r)]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(m - 2): f += [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for i in range(n)]
    e = len(v) - 1; f += [(e, e - n + (i + 1) % n, e - n + i) for i in range(n)]; return A(v) * s, f
def tube(a, b, ra, rb, flat=1., side=None, n=10):
    a, b = A(a, float), A(b, float); d = K.unit(b - a); x = K.unit(np.cross(d, side if side is not None else (0, 1, .01))); y = np.cross(d, x); R = lambda c, r: [c + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n) * flat) * r for i in range(n)]
    v = [a - d * ra * .5] + R(a - d * ra * .25, ra * .75) + R(a, ra) + R(b, rb) + R(b + d * rb * .25, rb * .75) + [b + d * rb * .5]; f = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(3): f += [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for i in range(n)]
    e = len(v) - 1; f += [(e, e - n + i, e - n + (i + 1) % n) for i in range(n)]; return A(v), f
def proxy_parts():
    """(material, bone, vertices, faces) of a simple mannequin in the rest pose"""
    P = []; T = K.TAIL; ad = lambda m, b, vf: P.append((m, b, *vf)); fr = A((0, 1., 0))
    ad('robe', 'hips', tube((0, .0, .86), (0, .0, 1.06), .165, .150, .72)); ad('robe', 'spine1', tube((0, 0, 1.05), (0, 0, 1.18), .15, .155, .70)); ad('robe', 'spine2', tube((0, 0, 1.17), (0, 0, 1.30), .155, .175, .68)); ad('robe', 'chest', tube((0, .005, 1.29), (0, .01, 1.42), .178, .15, .66)); ad('skin', 'neck', tube(HEAD['neck'], T['neck'], .055, .05))
    v, f = ball(.108, 14, 9, (.86, 1.0, 1.15)); ad('skin', 'head', (v + [0, -.012, 1.665], f)); v, f = ball(.03, 8, 5); ad('skin', 'head', (v + [0, -.125, 1.65], f)); v, f = ball(.055, 8, 6); ad('dark', 'head', (v + [0, .07, 1.77], f)); v, f = ball(.111, 14, 9, (.88, .95, 1.1)); ad('dark', 'head', (v + [0, .012, 1.69], f))
    for s in 'LR':
        l = 'navy' if s == 'L' else 'navy2'; h = lambda b: HEAD[f'{b}_{s}']; ad('robe', f'clavicle_{s}', tube(HEAD[f'clavicle_{s}'] + (h('upperarm') - h('clavicle')) * .4, h('upperarm'), .06, .066)); ad('robe', f'upperarm_{s}', tube(h('upperarm'), h('forearm'), .062, .048)); ad('skin' if s == 'L' else 'skin2', f'forearm_{s}', tube(h('forearm'), h('hand'), .043, .032))
        ad('skin' if s == 'L' else 'skin2', f'hand_{s}', tube(h('hand'), h('fingers1'), .030, .040, .45, (0, 1, 0))); ad('skin', f'fingers1_{s}', tube(h('fingers1'), h('fingers2'), .038, .034, .4, (0, 1, 0))); ad('skin', f'fingers2_{s}', tube(h('fingers2'), T[f'fingers2_{s}'], .033, .022, .4, (0, 1, 0))); ad('skin', f'thumb_{s}', tube(h('thumb'), T[f'thumb_{s}'], .015, .011))
        ad(l, f'thigh_{s}', tube(h('thigh'), h('shin'), .092, .062)); ad(l, f'shin_{s}', tube(h('shin'), h('foot'), .060, .040)); ad('dark', f'foot_{s}', tube(h('foot') + [0, .045, -.045], h('toe') + [0, 0, .012], .042, .044, .55, (1, 0, 0))); ad('dark', f'toe_{s}', tube(h('toe') + [0, 0, .008], T[f'toe_{s}'] + [0, 0, .004], .042, .034, .5, (1, 0, 0)))
    y = REST['saya'][:, 1]; ad('dark', 'saya', tube(HEAD['saya'], HEAD['saya'] + y * .76, .021, .014)); return P
def katana():
    v1, f1 = tube((0, -.15, 0), (0, .10, 0), .015, .016); v2, f2 = tube((0, .108, 0), (0, .112, 0), .042, .042); bl = A([(0, .115, .014), (.004, .115, -.012), (-.004, .115, -.012), (0, .80, .006), (.003, .80, -.014), (-.003, .80, -.014), (0, .835, -.012)]); return [('red', v1, f1), ('gold', v2, f2), ('steel', bl, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6), (0, 2, 1)])]

def tri(f): return [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]
def rgb(h): return A([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def stick(a, b, r, m='pole', k=9): ts = np.linspace(0, 1, k); a, b = A(a, float), A(b, float); return [(m, *tube(a + (b - a) * s, a + (b - a) * t, r, r, n=6)) for s, t in zip(ts, ts[1:])]
COL = dict(robe='a3231d', skin='d9a57c', skin2='c08458', dark='1d1a20', navy='3b5487', navy2='223052', red='6b1a1a', gold='c79a3e', steel='eef4fa', pole='6b4a2c', robe2='4a5a49', bow='2a1a12', arrow='e8e0d0')
def long_blade():
    o = katana()[:2]
    for s in np.linspace(.115, .80, 9)[:-1]: h = (.80 - .115) / 8; f = [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (0, 2, 1), (3, 4, 5)]; o.append(('steel', A([(0, s, .014), (.005, s, -.012), (-.005, s, -.012), (0, s + h, .014), (.005, s + h, -.012), (-.005, s + h, -.012)]), f))
    return o
WEAPON = dict(katana=long_blade(), spear=stick((0, -.75, 0), (0, 1.35, 0), .016, k=16) + stick((0, 1.35, 0), (0, 1.62, 0), .012, 'steel', 4), club=stick((0, -.16, 0), (0, .45, 0), .02, k=6) + stick((0, .45, 0), (0, .95, 0), .05, k=6), none=[], bow=[])
def bow(pull):
    """in the space of the left palm: +Y thumb side, +Z knuckles. The hand holds the lower third"""
    p = [A([.0, y, -.02 + .55 * (((y - .25) / 1.0) ** 2) * -1 - .0]) for y in np.linspace(-.70, 1.25, 17)]; o = [s for a, b in zip(p, p[1:]) for s in stick(a, b, .012, 'bow', 2)]; return o, p[0], p[-1]
PARTS = proxy_parts()
def figure(name, t, robe=None):
    """triangles of one character: vertices n x 3 x 3, colours"""
    c = K.CLIPS[name]; sol = c['solve'](t); T, Cc = [], []
    def put(v, f, m): v = A(v); f = A(tri(f)); T.append(v[f]); Cc.append(np.tile(rgb(COL[robe if m == 'robe' and robe else m]), (len(f), 1)))
    for m, b, v, f in PARTS:
        if b == 'hips' and False: pass
        if b == 'saya' and c['weapon'] not in ('katana',): continue
        R, h = sol[b]; put((v - HEAD[b]) @ R.T + h, f, m)
    hand = c['hand'](t); wb = 'weapon_R' if hand else 'saya'; R, h = sol[wb]; M = R @ REST[wb]; o = h if hand else h + M[:, 1] * K.GRIP_IN_SAYA
    for m, v, f in WEAPON[c['weapon']] if hand is not None else []: put(v @ M.T + o, f, m)
    if c['weapon'] == 'bow':
        R, h = sol['hand_L']; M = R @ K.GRIP_REST['L']; o = h + R @ (K.PALM['L'] - HEAD['hand_L']); B, a, b = bow(0)
        for m, v, f in B: put(v @ M.T + o, f, m)
        a, b = M @ a + o, M @ b + o; hr = sol['hand_R']; n = hr[1] + hr[0] @ (K.PALM['R'] - HEAD['hand_R']); on = c['string'](t) if 'string' in c else 0; mid = n if on else (a + b) / 2
        for x, y in ((a, mid), (mid, b)): [put(v, f, 'arrow') for _, v, f in stick(x, y, .003, 'arrow', 5)]
        if on: [put(v, f, 'arrow') for _, v, f in stick(n, n + K.unit(o + M[:, 1] * .03 - n) * .92, .006, 'arrow', 7)]
    return np.concatenate(T), np.concatenate(Cc)
def place(T, x, y, yaw):
    """author space placement: x left, y forward, yaw left (degrees)"""
    return T @ K.Rz(math.radians(yaw)).T + A([x, -y, 0])
def world(name, t, root=True, robe=None):
    c = K.CLIPS[name]; T, Cc = figure(name, t, robe); r = (tuple(c['root'](t)) + (0, 0, 0))[:4] if root and c['root'] else (0, 0, 0, 0); return place(T, r[3], r[0], r[2]) + A([0, 0, r[1]]), Cc
def scene(name, t, root=True):
    """the character, and his partner when the clip has one"""
    c = K.CLIPS[name]; T, Cc = world(name, t, root or bool(c['pair'])); q = c['pair']
    if q: T2, C2 = world(q['with'], t % K.CLIPS[q['with']]['dur'] if c['loop'] else min(t, K.CLIPS[q['with']]['dur']), True, 'robe2'); T2 = place(T2, *q['at']); T, Cc = np.concatenate([T, T2]), np.concatenate([Cc, C2])
    return T, Cc
L_ = K.unit(A([-.45, -.6, .8]))
def draw(img, T, Cc, az, el, cx, cy, s, fx=0., fy=0.):
    """painter's algorithm, orthographic. (cx, cy) = pixel of the author point (fx, fy, 0)"""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img); R = K.Rx(math.radians(el)) @ K.Rz(math.radians(-az)); P_ = (T - A([fx, -fy, 0])) @ R.T; n = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-12; n = n / l[:, None]; ok = n[:, 1] < 0; L = R @ L_; sh = .42 + .58 * np.clip(n @ L, 0, 1) + .12 * n[:, 2]
    X = np.stack([cx + P_[..., 0] * s, cy - P_[..., 2] * s], -1); c = np.clip(Cc * sh[:, None], 0, 255).astype(int)
    for i in np.argsort(-P_[:, :, 1].mean(1)):
        if ok[i]: d.polygon([tuple(p) for p in X[i]], fill=tuple(int(q) for q in c[i]))
def ground(img, az, el, cx, cy, s, off=0., r=1.):
    from PIL import ImageDraw
    d = ImageDraw.Draw(img); R = K.Rx(math.radians(el)) @ K.Rz(math.radians(-az)); q = lambda x, y: (cx + (R @ A([x, -y, 0]))[0] * s, cy - (R @ A([x, -y, 0]))[2] * s)
    d.polygon([q(-r, -r), q(r, -r), q(r, r), q(-r, r)], fill=(176, 192, 208))
    k = math.ceil((off - r) / .5) * .5
    while k <= off + r: d.line([q(-r, k - off), q(r, k - off)], fill=(150, 168, 188)); k += .5
def sheet(name, n, out, rng=None, az=38, s=100, w=None):
    from PIL import Image, ImageDraw
    c = K.CLIPS[name]; t0, t1 = rng or (0, c['dur']); pair = bool(c['pair']); w = w or (330 if pair else 200); H = 250; img = Image.new('RGB', (w * n, H * 2), (143, 164, 190)); d = ImageDraw.Draw(img); mid = (0., c['pair']['at'][1] / 2) if pair else (0., 0.)
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n if c['loop'] and not rng else n - 1); T, Cc = scene(name, t, pair)
        for row, a in enumerate((az, 90)): cx, cy = w * (i + .5), H * row + H - 26; ground(img, a, 8, cx, cy, s, mid[1] if pair else 0, 1.); draw(img, T, Cc, a, 8, cx, cy, s, *mid)
        d.text((w * i + 4, 2), f'{name} {t:.2f}', fill=(20, 20, 40))
    p = os.path.join(out, f'{name}.png'); img.save(p); return p
def film(name, out, az=38, slow=1., s=190, W=1000, H=520):
    from PIL import Image
    import subprocess
    c = K.CLIPS[name]; p = os.path.join(out, f'{name}.mp4'); ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(30 / slow), '-i', '-', '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE); m = c['pair']['at'][1] / 2 if c['pair'] else (c['root'](c['dur'])[0] / 2 if c['root'] else 0)
    for i in range(c['n'] * (3 if c['loop'] else 1)): img = Image.new('RGB', (W, H), (143, 164, 190)); T, Cc = scene(name, i / 30 % c['dur']); [(ground(img, a, 8, x, H - 60, s, m, 1.6), draw(img, T, Cc, a, 8, x, H - 60, s, 0, m)) for a, x in ((az, W * .27), (90, W * .73))]; ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait(); return p


if __name__ == '__main__':
    import anims_combat as M
    argv = sys.argv[1:]; opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d; cmd = argv[0]; out = opt('--out', os.environ.get('TMPDIR', '/tmp')); names = [n for a in argv[1:2] if not a.startswith('--') for n in a.split(',')] or list(M.MINE)
    if names == ['all']: names = list(M.MINE)
    for n in names:
        M.prepare(n)
        if cmd == 'sheet': r = opt('--range'); print(sheet(n, int(opt('--n', 8)), out, tuple(float(x) for x in r.split('-')) if r else None, float(opt('--az', 38))))
        if cmd == 'film': print(film(n, out, float(opt('--az', 38)), float(opt('--slow', 1))))
        if cmd == 'check': print(M.report(n))
    K.save_memo()
