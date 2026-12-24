"""Pictures, films and checks of the clips of life at home, without Blender (numpy + PIL, no machine slot needed).
/usr/bin/python3 blender/anims_home_view.py sheet eat_bowl,sew [--n 8] [--range 0-2] [--az 38] [--out folder] [--s 150]     rows: three-quarter view, side view
... film eat_bowl [--az 38]      mp4, loops shown twice, displacement of the root applied        ... check [clip ...]      numbers only
Clips for children are drawn with a head 1.25 times bigger."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import anims_home as M
from anims_home_base import K, A, F, HEAD, REST, MINE


def ball(r, n=10, m=7, s=(1, 1, 1)):
    v = [(0, 0, r)] + [(r * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), r * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), r * math.cos(math.pi * j / m)) for j in range(1, m) for i in range(n)] + [(0, 0, -r)]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(m - 2): f += [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for i in range(n)]
    e = len(v) - 1; f += [(e, e - n + (i + 1) % n, e - n + i) for i in range(n)]; return A(v) * s, f
def tube(a, b, ra, rb, flat=1., side=None, n=10):
    a, b = A(a, float), A(b, float); d = K.unit(b - a); x = K.unit(np.cross(d, side if side is not None else (0, 1, .01))); y = np.cross(d, x); R = lambda c, r: [c + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n) * flat) * r for i in range(n)]
    v = [a - d * ra * .5] + R(a - d * ra * .25, ra * .75) + R(a, ra) + R(b, rb) + R(b + d * rb * .25, rb * .75) + [b + d * rb * .5]; f = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for j in range(3): f += [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for i in range(n)]
    e = len(v) - 1; f += [(e, e - n + i, e - n + (i + 1) % n) for i in range(n)]; return A(v), f
def box(c, h):
    c, h = A(c, float), A(h, float); v = A([c + h * [x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]); return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def body(big):
    P = []; T = K.TAIL; ad = lambda m, b, vf: P.append((m, b, *vf))
    ad('robe', 'hips', tube((0, .0, .86), (0, .0, 1.06), .165, .150, .72)); ad('robe', 'spine1', tube((0, 0, 1.05), (0, 0, 1.18), .15, .155, .70)); ad('robe', 'spine2', tube((0, 0, 1.17), (0, 0, 1.30), .155, .175, .68)); ad('robe', 'chest', tube((0, .005, 1.29), (0, .01, 1.42), .178, .15, .66)); ad('skin', 'neck', tube(HEAD['neck'], T['neck'], .055, .05))
    o = A([0, .01, 1.56]); hd = lambda m, v, f: ad(m, 'head', ((A(v) - o) * (1.25 if big else 1) + o, f)); v, f = ball(.108, 14, 9, (.86, 1.0, 1.15)); hd('skin', v + [0, -.012, 1.665], f); v, f = ball(.016, 8, 5); hd('skin', v + [0, -.125, 1.65], f); hd('dark', v * [1, .6, .8] + [.035, -.108, 1.68], f); hd('dark', v * [1, .6, .8] + [-.035, -.108, 1.68], f); hd('red', v * [1.4, .5, .5] + [0, -.112, 1.603], f); v, f = ball(.055, 8, 6); hd('dark', v + [0, .07, 1.77], f); v, f = ball(.111, 14, 9, (.88, .95, 1.1)); hd('dark', v + [0, .02, 1.70], f)
    for s in 'LR':
        l = 'navy' if s == 'L' else 'navy2'; h = lambda b: HEAD[f'{b}_{s}']; sk = 'skin' if s == 'L' else 'skin2'; ad('robe', f'clavicle_{s}', tube(HEAD[f'clavicle_{s}'] + (h('upperarm') - h('clavicle')) * .4, h('upperarm'), .06, .066)); ad('robe', f'upperarm_{s}', tube(h('upperarm'), h('forearm'), .062, .048)); ad(sk, f'forearm_{s}', tube(h('forearm'), h('hand'), .043, .032))
        ad(sk, f'hand_{s}', tube(h('hand'), h('fingers1'), .030, .040, .45, (0, 1, 0))); ad('skin', f'fingers1_{s}', tube(h('fingers1'), h('fingers2'), .038, .034, .4, (0, 1, 0))); ad('skin', f'fingers2_{s}', tube(h('fingers2'), T[f'fingers2_{s}'], .033, .022, .4, (0, 1, 0))); ad('skin', f'thumb_{s}', tube(h('thumb'), T[f'thumb_{s}'], .015, .011))
        ad(l, f'thigh_{s}', tube(h('thigh'), h('shin'), .092, .062)); ad(l, f'shin_{s}', tube(h('shin'), h('foot'), .060, .040)); ad('dark', f'foot_{s}', tube(h('foot') + [0, .045, -.045], h('toe') + [0, 0, .012], .042, .044, .55, (1, 0, 0))); ad('dark', f'toe_{s}', tube(h('toe') + [0, 0, .008], T[f'toe_{s}'] + [0, 0, .004], .042, .034, .5, (1, 0, 0)))
    return P
BODY = {b: body(b) for b in (False, True)}
COL = dict(robe='a3231d', skin='d9a57c', skin2='c08458', dark='1d1a20', navy='3b5487', navy2='223052', red='8b2a2a', gold='c79a3e', steel='eef4fa', wood='7d5a36', white='f4f1e6', black='2a2826', green='5c7a4a', cloth='c9b8d8', glow='ffc060', grey='8c8f96')
# ---------------- props drawn in the hand: local +Y = thumb side, +Z = knuckles, +X = away from the palm (R) / into it is mirrored (L)
def st(a, b, r, m='wood', r2=None): return [(m, *tube(a, b, r, r2 or r, n=7))]
def bx(c, h, m='wood'): return [(m, *box(c, h))]
def bl(c, r, m='white', s=(1, 1, 1)): v, f = ball(r, 9, 6, s); return [(m, v + A(c), f)]
SHAPE = dict(blade=st((0, -.12, 0), (0, .06, 0), .013, 'black') + bx((0, .42, 0), (.004, .34, .014), 'steel'), chopsticks=st((0, .02, -.03), (0, .0, .20), .004, 'black') + st((.010, .015, -.03), (.004, -.005, .20), .004, 'black'), bowl=lambda s: bl((0, 0, 0), .06, 'red'), cup=st((0, -.035, 0), (0, .035, 0), .033, 'white'), ladle=st((0, .10, 0), (0, -.36, 0), .009) + bl((0, -.38, .02), .035), knife=bx((0, .16, .015), (.002, .09, .022), 'steel') + st((0, -.05, 0), (0, .07, 0), .013), tongs=st((0, -.05, 0), (0, .40, 0), .006, 'black'), fan=st((0, -.06, 0), (0, .10, 0), .008) + bx((0, .20, 0), (.003, .10, .10), 'white'),
    needle=st((0, 0, 0), (0, -.02, .10), .003, 'steel'), brush=st((0, .12, .03), (0, -.10, .03), .006) + st((0, -.10, .03), (0, -.14, .03), .008, 'black', .002), hammer=st((0, -.06, 0), (0, .32, 0), .013) + bx((0, .30, 0), (.028, .028, .06), 'black'), plectrum=bx((0, .0, .10), (.003, .04, .04), 'white'), stick=st((0, -.05, 0), (0, .75, 0), .013), drumstick=st((0, -.04, 0), (0, .34, 0), .012), comb=bx((0, 0, .07), (.004, .05, .02), 'gold'), spear=st((0, -1.15, 0), (0, .95, 0), .016) + st((0, .95, 0), (0, 1.2, 0), .014, 'steel', .003), lantern=st((0, -.05, 0), (0, .25, 0), .010) + bl((0, .26, 0), .012, 'black'), snowball=bl((-.02, 0, .03), .045), coin=bl((0, .0, .07), .014, 'gold'), top=bl((0, -.02, .07), .03, 'red'), cloth=bl((0, 0, .03), .06, 'cloth', (.3, 1, 1)), twig=st((0, .10, .0), (0, -.24, .04), .006), beads=bl((0, 0, .03), .03, 'black', (.5, 1, 1)), chisel=st((0, .06, 0), (0, -.14, 0), .010) + st((0, -.14, 0), (0, -.2, 0), .008, 'steel', .003), pestle=st((0, .1, 0), (0, -.22, 0), .02), pinch=bl((0, 0, .08), .012, 'green'), scale=st((0, .03, -.10), (0, .03, .24), .006, 'black'), scroll=st((0, -.13, 0), (0, .13, 0), .018, 'white'), pole=st((0, .5, 0), (0, -1.1, 0), .018), shuttle=st((0, -.10, .03), (0, .10, .03), .014, 'wood', .008), teapot=bl((0, -.02, .08), .065, 'black') + st((0, .0, .13), (0, .035, .20), .012, 'black'), bokken=st((0, -.1, 0), (0, .8, 0), .014))


def tri(f): return [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]
def rgb(h): return A([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def socket(sol, s):
    if s == 'R': R, h = sol['weapon_R']; return h, R @ REST['weapon_R']
    if s == 'L': R, h = sol['hand_L']; return h + R @ (K.PALM['L'] - HEAD['hand_L']), R @ K.GRIP_REST['L']
    R, h = sol[s]; return h, R
def figure(name, t):
    sol = K.solve(K.pose_at(name, t)); T, C = [], []; m_ = MINE[name]
    def put(v, f, m): v = A(v); f = A(tri(f)); T.append(v[f]); C.append(np.tile(rgb(COL[m]), (len(f), 1)))
    for m, b, v, f in BODY[m_['child']]: R, h = sol[b]; put((v - HEAD[b]) @ R.T + h, f, m)
    for s in 'RL':
        o, M_ = socket(sol, s)
        for n in filter(None, m_[s].split('+')):
            q = SHAPE.get(n)
            for m, v, f in (q(s) if callable(q) else q or []): put(v @ M_.T + o, f, m)
            if n == 'lantern': e = o + M_[:, 1] * .26; put(*tube(e, e - A([0, 0, .08]), .003, .003), 'black'); v, f = ball(.09, 10, 7, (1, 1, 1.25)); put(v + e - A([0, 0, .19]), f, 'glow')
    sc = m_['scene']; sc = sc(t, lambda s, y=0., z=0., x=0.: (lambda o, M_: F(o + M_ @ A([x, y, z])))(*socket(sol, s))) if callable(sc) else sc
    for q in sc:                                                           # world props in author space: ('box', c, half, colour) ('rod', a, b, r, colour) ('ball', c, r, colour)
        if q[0] == 'box': v, f = box(F(q[1]), q[2]); put(v, f, q[3])
        elif q[0] == 'rod': v, f = tube(F(q[1]), F(q[2]), q[3], q[3]); put(v, f, q[4])
        else: v, f = ball(q[2]); put(v + F(q[1]), f, q[3])
    T, C = np.concatenate(T), np.concatenate(C); r = K.CLIPS[name]['root']
    if r: q = (tuple(r(t)) + (0, 0, 0))[:4]; T = T @ K.Rz(math.radians(q[2])).T + A([q[3], -q[0], q[1]])
    return T, C
L_ = K.unit(A([-.45, -.6, .8]))
def draw(img, T, Cc, az, el, cx, cy, s, fy=0.):
    from PIL import ImageDraw
    d = ImageDraw.Draw(img); R = K.Rx(math.radians(el)) @ K.Rz(math.radians(-az)); P_ = (T - A([0, -fy, 0])) @ R.T; n = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-12; n = n / l[:, None]; ok = n[:, 1] < 0; L = R @ L_; sh = .42 + .58 * np.clip(n @ L, 0, 1) + .12 * n[:, 2]
    X = np.stack([cx + P_[..., 0] * s, cy - P_[..., 2] * s], -1); c = np.clip(Cc * sh[:, None], 0, 255).astype(int)
    for i in np.argsort(-P_[:, :, 1].mean(1)):
        if ok[i]: d.polygon([tuple(p) for p in X[i]], fill=tuple(int(q) for q in c[i]))
def ground(img, az, el, cx, cy, s, off=0., r=1.):
    from PIL import ImageDraw
    d = ImageDraw.Draw(img); R = K.Rx(math.radians(el)) @ K.Rz(math.radians(-az)); q = lambda x, y: (cx + (R @ A([x, -y, 0]))[0] * s, cy - (R @ A([x, -y, 0]))[2] * s); d.polygon([q(-r, -r), q(r, -r), q(r, r), q(-r, r)], fill=(176, 192, 208))
    for k in np.arange(-r, r + .01, .5): d.line([q(-r, k), q(r, k)], fill=(150, 168, 188)); d.line([q(k, -r), q(k, r)], fill=(150, 168, 188))
def layout(name):
    c = K.CLIPS[name]; z = max(K.solve(K.pose_at(name, t))['head'][1][2] for t in np.linspace(0, c['dur'] * .99, 9)) + .35; lie = z < .9; return (max(1.0, z), lie)
def sheet(name, n, out, rng=None, az=38, s=None, el=10):
    from PIL import Image, ImageDraw
    c = K.CLIPS[name]; t0, t1 = rng or (0, c['dur']); z, lie = layout(name); w = 1560 // n; s = s or min(w / (1.9 if lie else 1.15), 330 / z); H_ = int(z * s + .30 * s + 12); img = Image.new('RGB', (w * n, H_ * 2), (143, 164, 190)); d = ImageDraw.Draw(img); fy = 0.
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n if c['loop'] and not rng else n - 1); T, C = figure(name, min(t, c['dur'] - 1e-4))
        for row, a in enumerate((az, 90)): cx, cy = w * (i + .5), H_ * (row + 1) - .30 * s; ground(img, a, el, cx, cy, s, r=.55 if not lie else .8); draw(img, T, C, a, el, cx, cy, s, fy)
        d.text((w * i + 4, 2), f'{name} {t:.2f}', fill=(20, 20, 40))
    p = os.path.join(out, f'{name}.png'); img.save(p); return p
def film(name, out, az=38, s=230, W=960, H_=520):
    from PIL import Image
    import subprocess
    c = K.CLIPS[name]; p = os.path.join(out, f'{name}.mp4'); ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H_}', '-r', '30', '-i', '-', '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    for i in range(c['n'] * (2 if c['loop'] else 1)): img = Image.new('RGB', (W, H_), (143, 164, 190)); T, C = figure(name, i / 30 % c['dur']); [(ground(img, a, 10, x, H_ - 80, s), draw(img, T, C, a, 10, x, H_ - 80, s)) for a, x in ((az, W * .27), (90, W * .73))]; ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait(); return p


if __name__ == '__main__':
    argv = sys.argv[1:]; opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d; cmd = argv[0]; out = opt('--out', os.environ.get('TMPDIR', '/tmp')); names = [n for a in argv[1:2] if not a.startswith('--') for n in a.split(',')]; names = list(MINE) if names in ([], ['all']) else names
    for n in names:
        M.prepare(n)
        if cmd == 'sheet': r = opt('--range'); print(sheet(n, int(opt('--n', 8)), out, tuple(float(x) for x in r.split('-')) if r else None, float(opt('--az', 38)), float(opt('--s', 0)) or None, float(opt('--el', 10))))
        if cmd == 'film': print(film(n, out, float(opt('--az', 38))))
        if cmd in ('check', 'sheet'): print(M.report(n))
    K.save_memo()
