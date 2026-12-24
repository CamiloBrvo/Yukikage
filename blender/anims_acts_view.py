"""Pictures and films of the acts clips on the real samurai.glb, without Blender or Chrome (numpy + PIL, no machine slot): the skinned mesh is posed by the numbers of the clips and drawn with its own colours, with the tools as simple shapes.
/usr/bin/python3 blender/anims_acts_view.py sheet name1,name2 [--n 8] [--range .1-.5] [--az 38] [--out folder] [--body proxy]     rows: three-quarter view and side view
... film name1,name2 [--slow 2]                          mp4 at 30 fps, the displacement of the root applied, loops played three times
... --glb                                               poses read back from public/models/anims_acts.glb instead of the solver (proof of the exported file)"""
import os, sys, json, struct, io, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anims_acts as M, anims_acts_base as B
import numpy as np, anim_kit as K
from anim_kit import A, F, HEAD, REST, ORDER, PAR, KEYED
from PIL import Image, ImageDraw
rgb = lambda h: A([int(h[i:i + 2], 16) for i in (0, 2, 4)], float); COL = dict(wood='8a6239', dark='2a2226', steel='b9c4cc', straw='c9a55c', paper='f1e3bd', red='b03a2a', stone='8b919a', snow='eef3fa', water='6f9fc0', hay='c9ab5e', fish='8b98a0', fire='ffb347', rice='f6f2e6', arrow='e8e0d0')


# ------------------------------------------------------------------ the hero
def glb(path):
    d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); b = d[20 + n + 8:]; TY = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(TY[a['componentType']]); c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or t.itemsize * c
        x = np.lib.stride_tricks.as_strided(np.frombuffer(b, 'u1', offset=o, count=s * (a['count'] - 1) + t.itemsize * c), (a['count'], t.itemsize * c), (s, 1)).copy().view(t); return x / np.iinfo(t).max if a.get('normalized') else x
    return J, b, acc
def load(path):
    """[(vertices in blender space, faces, colour per face, joints names, weights, node)]"""
    J, b, acc = glb(path); tex = {}; out = []
    def image(m):
        t = J['materials'][m].get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if not t: return None
        t = J['textures'][t['index']]; i = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = J['bufferViews'][J['images'][i]['bufferView']]
        if i not in tex: tex[i] = np.asarray(Image.open(io.BytesIO(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB'), float)
        return tex[i]
    names = [J['nodes'][j]['name'] for j in J['skins'][0]['joints']]; base = dict(hair_hero='241d1f', straw='c4a266', metal_steel='c3ccd4', metal_gold='b98f43', metal_dark='3a3a40', cloth_hero='8f8f8f', skin_hero='c99a76')
    for n in J['nodes']:
        if 'mesh' not in n or n['name'] == 'hat': continue
        for p in J['meshes'][n['mesh']]['primitives']:
            at = p['attributes']; v = acc(at['POSITION']); v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); f = acc(p['indices']).reshape(-1, 3).astype(int); c = np.clip(acc(at['COLOR_0'])[:, :3], 0, 1)[f].mean(1) ** (1 / 2.2); im = image(p['material']); m = J['materials'][p['material']]['name']
            if im is not None: uv = acc(at['TEXCOORD_0'])[f].mean(1) % 1; q = im[(uv[:, 1] * (im.shape[0] - 1)).astype(int), (uv[:, 0] * (im.shape[1] - 1)).astype(int)]
            else: q = np.tile(rgb(base.get(m, '888888')), (len(f), 1))
            jw = (acc(at['JOINTS_0']).astype(int), acc(at['WEIGHTS_0'])) if 'JOINTS_0' in at else None; out.append((v, f, np.clip(q * (c if c.max() > .05 else 1), 0, 255), jw))
    return out, names
HERO = None
def ibm_free(sol, names): return np.stack([np.concatenate([sol[b][0], (sol[b][1] - sol[b][0] @ HEAD[b])[:, None]], 1) if b in sol else np.eye(4)[:3] for b in names])
def hero(sol):
    global HERO
    if HERO is None: HERO = load(os.path.join(M.MODELS, 'samurai.glb'))
    parts, names = HERO; T, C_ = [], []; X = ibm_free(sol, names); R, h = sol['saya']; W = R @ REST['saya']; o = h + W[:, 1] * K.GRIP_IN_SAYA
    for v, f, c, jw in parts:
        if jw: j, w = jw; Y = (X[j] * w[..., None, None]).sum(1); x = np.einsum('nij,nj->ni', Y[:, :, :3], v) + Y[:, :, 3]
        else: x = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) @ W.T + o             # the katana, sheathed: node space is glTF, +Y along the blade
        T.append(x[f]); C_.append(c)
    return T, C_
def read_back(name):
    J, b, acc = GL; an = next(a for a in J['animations'] if a['name'] == name); tr = {(J['nodes'][c['target']['node']]['name'], c['target']['path']): (acc(an['samplers'][c['sampler']]['input'])[:, 0], acc(an['samplers'][c['sampler']]['output'])) for c in an['channels']}
    def at(k, t): x, y = tr[k]; i = min(max(int(np.searchsorted(x, t + 1e-6)) - 1, 0), len(x) - 2); u = min(1, max(0, (t - x[i]) / (x[i + 1] - x[i]))); q = y[i] + (y[i + 1] * (np.sign(y[i] @ y[i + 1]) if len(y[i]) == 4 else 1) - y[i]) * u; return q
    def sol(t):
        W, H = {'root': REST['root']}, {'root': np.zeros(3)}
        for n in ORDER[1:]:
            p = PAR[n]; loc = REST[p].T @ (HEAD[n] - HEAD[p])
            if n == 'hips': loc = at((n, 'translation'), t)
            q = at((n, 'rotation'), t) if (n, 'rotation') in tr else None; W[n] = W[p] @ (K.q2m(q[[3, 0, 1, 2]]) if q is not None else REST[p].T @ REST[n]); H[n] = H[p] + W[p] @ loc
        return {n: (W[n] @ REST[n].T, H[n]) for n in ORDER}
    return sol
GL = None
OVER = None
def pose(name, t):
    if not OVER: return pose_(name, t)
    a, b = K.solve(K.pose_at(OVER, t % K.CLIPS[OVER]['dur']), OVER, t), pose_(name, t); R, H = {'root': np.eye(3)}, {'root': np.zeros(3)}      # the upper layer of the game: spine and arms of this clip over the legs of another
    for n in ORDER[1:]: s = a if n.split('_')[0] in ('hips', 'thigh', 'shin', 'foot', 'toe', 'saya') or n.startswith(('coat', 'hair', 'scarf')) else b; p = PAR[n]; R[n] = R[p] @ s[p][0].T @ s[n][0]; H[n] = a['hips'][1] if n == 'hips' else H[p] + R[p] @ (HEAD[n] - HEAD[p])
    return {n: (R[n], H[n]) for n in ORDER}
def pose_(name, t):
    c = K.CLIPS[name]; t = t % c['dur'] if c['loop'] else min(max(t, 0), c['dur'])
    if GL: c.setdefault('_rb', read_back(name)); return c['_rb'](t)
    return K.solve(K.pose_at(name, t), name, t)


# ------------------------------------------------------------------ simple shapes, blender space
def tri(f): return [(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]
def tube(a, b, ra, rb=None, n=10):
    a, b = A(a, float), A(b, float); rb = ra if rb is None else rb; d = K.unit(b - a); x = K.unit(np.cross(d, (0, 1, .01) if abs(d[1]) < .9 else (1, 0, 0))); y = np.cross(d, x); an = [2 * math.pi * i / n for i in range(n)]; v = [a, *(a + (x * math.cos(q) + y * math.sin(q)) * ra for q in an), *(b + (x * math.cos(q) + y * math.sin(q)) * rb for q in an), b]
    return A(v), [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i) for i in range(n)] + [(2 * n + 1, 1 + n + i, 1 + n + (i + 1) % n) for i in range(n)]
def rodk(a, b, r, r2=None, k=6): a, b = A(a, float), A(b, float); r2 = r if r2 is None else r2; return [tube(a + (b - a) * i / k, a + (b - a) * (i + 1) / k, r + (r2 - r) * i / k, r + (r2 - r) * (i + 1) / k, 7) for i in range(k)]
def ball(c, r, sq=1., n=14, m=9): v = [(0, 0, r)] + [(r * math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n), r * math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n), r * math.cos(math.pi * j / m)) for j in range(1, m) for i in range(n)] + [(0, 0, -r)]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [q for j in range(m - 2) for q in [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for i in range(n)]]; e = len(v) - 1; f += [(e, e - n + (i + 1) % n, e - n + i) for i in range(n)]; return A(v) * [1, 1, sq] + c, f
def boxv(c, h, ax=None): ax = np.eye(3) if ax is None else ax; v = A([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h @ ax.T + c; return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def shape(s, sol, name, t):
    """[(colour, (vertices, faces))] in the space of the hand (+Y, +Z) or of the world for the shapes of 'W'"""
    k = s[0]; a = s[1:]; W = lambda col, *p: [(col, x) for x in p]
    if k == 'torch': return W('wood', *rodk((0, -.12, 0), (0, .45, 0), .014, .018)) + W('dark', tube((0, .44, 0), (0, .55, 0), .035, .04)) + W('fire', ball(A([0, .60, 0]), .055))
    if k == 'umbrella': return W('wood', *rodk((0, -.12, 0), (0, .98, 0), .010, k=8)) + [('red', (A([(0, 1.0, 0)] + [(.60 * math.cos(q), .78, .60 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)[:-1]]), [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)] + [(0, 1 + (i + 1) % 16, 1 + i) for i in range(16)]))]
    if k == 'umbrella0': return W('wood', *rodk((0, -.12, 0), (0, .98, 0), .010, k=8)) + W('red', tube((0, .18, 0), (0, .98, 0), .035, .018))
    if k == 'broom': return W('wood', *rodk((0, -.35, 0), (0, .75, 0), .012)) + W('straw', tube((0, .75, 0), (0, 1.1, 0), .03, .13))
    if k == 'axe': return W('wood', *rodk((0, -.20, 0), (0, .57, 0), .014)) + W('steel', boxv(A([0, .55, .0]), (.018, .035, .09)))
    if k == 'kine': return W('wood', *rodk((0, -.20, 0), (0, .64, 0), .015)) + W('straw', tube((0, .62, -.13), (0, .62, .13), .062))
    if k == 'hammer': return W('wood', *rodk((0, -.08, 0), (0, .28, 0), .012, k=3)) + W('dark', tube((0, .27, -.05), (0, .27, .06), .024))
    if k == 'rod': return W('wood', *rodk((0, -.28, 0), (0, 2.9, 0), .013, .003, 18))
    if k == 'oar': return W('wood', *rodk((0, -1.9, 0), (0, .35, 0), .020, k=14)) + W('wood', boxv(A([0, -2.2, 0]), (.07, .35, .012)))
    if k == 'bow': y = np.linspace(-.80, 1.40, 23); z = -.02 - .28 * (((y - .3) / 1.1) ** 2) + .02; p = [A([0, u, w]) for u, w in zip(y, z)]; return W('dark', *(q for u, w in zip(p, p[1:]) for q in rodk(u, w, .011, k=1)))
    if k == 'flute': return W('straw', *rodk((0, -.16, 0), (0, .36, 0), .017, .014, 5))
    if k == 'stick': return W('wood', *rodk((0, a[0], 0), (0, a[1], 0), .015))
    if k == 'ball0': return W('snow', ball(A([0, .0, .03]), a[0] if a else .045))
    if k == 'drum0': return W('straw', tube((0, -.02, .02), (0, .06, .02), a[0]))
    if k == 'bowl': return [('red', (np.stack([-bowl_[0][:, 2], bowl_[0][:, 1], bowl_[0][:, 0]], 1), [q[::-1] for q in bowl_[1]]))]      # the bowl opens along -X of the left hand, away from the palm
    if k == 'sticks': return W('dark', *rodk((.004, -.06, 0), (.004, .17, 0), .0035, k=3), *rodk((-.006, -.06, .008), (-.003, .17, .004), .0035, k=3))
    if k == 'brush': return W('wood', *rodk((0, -.09, 0), (0, .12, 0), .005, k=3))
    if k == 'dango': return W('wood', *rodk((0, -.05, 0), (0, .2, 0), .003, k=3)) + W('rice', *(ball(A([0, u, 0]), .021) for u in (.10, .14, .18)))
    if k == 'box': return W('wood', tube((0, -.12, .055), (0, .16, .055), .045, n=6))
    if k == 'ema': return W('straw', boxv(A([0, 0, 0]), (.006, .0, .0)))
    if k == 'fish': return W('fish', ball(A([0, 0, 0]), .001))
    return []
def bowl_v():
    n = 16; an = np.linspace(0, 2 * math.pi, n + 1)[:-1]; r = lambda R, z: [(R * math.cos(q), R * math.sin(q), z) for q in an]; v = r(.034, .005) + r(.068, .062) + r(.062, .058) + [(0, 0, .035), (0, 0, .005)]; f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [(3 * n, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)] + [(3 * n + 1, (i + 1) % n, i) for i in range(n)]; return A(v), f
bowl_ = bowl_v()
def props(name, t, sol):
    c = K.CLIPS[name]; t = t % c['dur'] if c['loop'] else t; out = []; b = lambda v: F(v); r = (tuple(c['root'](t)) + (0, 0))[:3] if c['root'] else (0, 0, 0); off = A([0, r[0], -r[1]])       # world things do not follow the root (blender: forward = -y)
    put = lambda col, vf, o=None, Mx=None: out.append((col, (vf[0] @ Mx.T + o if o is not None else vf[0] + off, vf[1]))); Wd = lambda col, *p: [put(col, x) for x in p]
    for who, s, *w in c['props']:
        if w and not w[0] <= t < w[1]: continue
        k, a = s[0], s[1:]
        (oL, ML), (oR, MR) = B.socket(sol, 'L'), B.socket(sol, 'R'); mid = (oL + oR) / 2; x = oL - oR
        if who in 'LR':
            o, Mx = (oL, ML) if who == 'L' else (oR, MR)
            if k == 'lantern': [put('wood', q, o, Mx) for q in rodk((0, -.12, 0), (0, .26, 0), .010)]; tip = o + Mx[:, 1] * .26; [out.append((col, vf)) for col, vf in (('dark', tube(tip, tip - [0, 0, .06], .004)), ('paper', tube(tip - [0, 0, .06], tip - [0, 0, .32], .085)), ('dark', tube(tip - [0, 0, .32], tip - [0, 0, .335], .07)))]
            elif k == 'bucket': [out.append(('dark', q)) for q in rodk(o - Mx[:, 1] * .13, o + Mx[:, 1] * .13, .008, k=3)]; [out.append(('dark', q)) for s_ in (-1, 1) for q in rodk(o + Mx[:, 1] * .14 * s_, o + Mx[:, 1] * .14 * s_ - [0, 0, .17], .006, k=3)]; out.append(('wood', tube(o - [0, 0, .17], o - [0, 0, .40], .15, .12)))
            elif k == 'fish': out.append(('fish', (ball(A([0, 0, 0]), .15)[0] * [.12, .25, 1] + o - [0, 0, .14], ball(A([0, 0, 0]), .15)[1])))
            elif k == 'ema': n = K.unit(np.cross(Mx[:, 1], [0, 0, 1])); e = F(B.where(sol, 'L')); q = b(c['at']); out.append(('straw', boxv(e * 0 + q + [0, .012, 0], (.085, .006, .06), K.Rx(math.radians(-20)))))
            else: [put(col, vf, o, Mx) for col, vf in shape(s, sol, name, t)]
        elif who == 'hands':
            if k == 'jar': out.append(('dark', ball(mid + [0, -.02, -.0], .145, 1.2)))
            if k == 'logs': [out.append(('wood', tube(mid + [-.27, y, z], mid + [.27, y, z], .042))) for y, z in ((-.06, .06), (.03, .06), (-.015, .13), (-.10, .13), (.065, .13), (-.03, .20))]
            if k == 'tile': out.append(('straw', boxv(mid + [0, 0, -.09], (.09, .008, .07))))
            if k == 'ball': out.append(('snow', ball(mid + [0, 0, .01], max(.03, min(.05, np.linalg.norm(x) / 2 - .012)))))
            if k == 'bigball': out.append(('snow', ball(mid + [0, .0, .02], .185)))
            if k == 'paper': y = K.unit(ML[:, 1] + MR[:, 1]); z = K.unit(np.cross(K.unit(x), y)); out.append(('paper', boxv(mid + y * .03, (.115, .002, .10), np.stack([K.unit(x), z, y], 1))))
        elif who == 'chest': Rm, h = sol['chest']; q = h + Rm @ (A([-.20, 0, 1.545]) - HEAD['chest']); out.append(('wood', boxv(q, (.10, 1.0, .015), Rm)))
        elif who == 'pour': d = oL - oR; d = K.unit(d); side = MR[:, 1]; out.append(('wood', tube(oR + d * .17, oR + d * .40, .15, .12)))
        elif who == 'arrow': d = K.unit(oL + [0, 0, .02] - oR); [out.append(('arrow', q)) for q in rodk(oR, oR + d * .95, .005, k=6)]; [out.append(('arrow', q)) for y, z in ((-.80, -.26), (1.40, -.28)) for q in rodk(oL + ML @ A([0, y, z]), oR, .002, k=5)]
        elif who == 'lid': y, z, R_ = a; f_, z_ = [(q[1], q[2]) for q in [(B.where(sol, 'L') + B.where(sol, 'R')) / 2]][0]; an = math.atan2(z_ - z, y - f_) if t > .5 else 0; an = max(0, an); an = an if t < 1.15 else math.radians(80); d = A([0, 1, 0]) * math.cos(an) + A([0, 0, 1]) * math.sin(an); out.append(('wood', boxv(A([0, -y, z]) + d * R_ / 2 + np.cross([1, 0, 0], d) * .015, (.40, R_ / 2, .012), np.stack([[1, 0, 0], d, np.cross([1, 0, 0], d)], 1))))
        elif who == 'W':
            if k == 'drum': Wd('stone' if a[4] > .4 else 'wood', tube(b((a[0], a[1], a[2])), b((a[0], a[1], a[3])), a[4], n=16))
            if k == 'post': Wd('wood', *rodk(b((a[0], a[1], a[2])), b((a[0], a[1], a[3])), .015))
            if k == 'heap': Wd('snow', ball(b((a[0], a[1], 0)), .30, a[2] / .30))
            if k == 'sph': Wd('snow', ball(b(a[:3]), a[3], n=18, m=12))
            if k == 'rope': Wd('straw', *rodk(b(a[0]), b(a[1]), .011, k=10))
            if k == 'slab': Wd('wood', boxv(b((a[0], a[1], a[2] / 2)), (a[3], a[4], a[2] / 2)))
            if k == 'box': Wd('wood', boxv(b((a[0], a[1], (a[2] + a[3]) / 2)), (a[4], a[5], (a[3] - a[2]) / 2)))
            if k == 'tilew': Wd('straw', boxv(b(a), (.09, .008, .07)))
            if k == 'seat': Wd('wood', boxv(b((0, -.30, .43)), (.55, .17, .02)))
            if k == 'mat': Wd('paper', boxv(b((0, -.35, -.05)), (.45, 1.0, .05))); Wd('snow', boxv(b((0, -1.0, .02)), (.2, .12, .04)))
            if k == 'dock': Wd('wood', boxv(b((0, a[0] , -.05)), (.6, .55, .05)))
            if k == 'dock2': Wd('wood', boxv(b((0, a[0] + .55, a[1] - .03)), (.6, .55, .03)))
            if k == 'deck': Wd('straw', boxv(b((0, .5 if a[0] == 0 else .95, a[0] - .02)), (.45, .6 if a[0] else .3, .02)))
            if k == 'bath': f0, h0 = (0, .85) if a[0] == 0 else (0, 0); y0 = -.62 if a[0] == 0 else 0; Wd('stone', boxv(b((0, y0 - .30, h0 - .45)), (.6, .30, .45)), boxv(b((0, y0 + .22, h0 - .85 + .09)), (.4, .20, .09)))
    return out


# ------------------------------------------------------------------ drawing
L_ = K.unit(A([-.45, -.6, .8]))
def figure(name, t, body='samurai'):
    sol = pose(name, t); T, C_ = hero(sol) if body == 'samurai' else ([], [])
    for col, (v, f) in props(name, t, sol): f = A(tri(f)); T.append(A(v)[f]); C_.append(np.tile(rgb(COL[col]), (len(f), 1)))
    return np.concatenate(T), np.concatenate(C_)
def draw(img, T, Cc, az, el, cx, cy, s, look=(0, 0, 0)):
    d = ImageDraw.Draw(img); R = K.Rx(math.radians(el)) @ K.Rz(math.radians(-az)); P_ = (T - F(look)) @ R.T; n = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-12; n = n / l[:, None]; ok = n[:, 1] < .02; Lr = R @ L_; sh = .50 + .62 * np.clip(n @ Lr, 0, 1) + .10 * n[:, 2]; X = np.stack([cx + P_[..., 0] * s, cy - P_[..., 2] * s], -1); c = np.clip(Cc * sh[:, None], 0, 255).astype(int)
    idx = np.nonzero(ok & (l > 1e-9))[0]; idx = idx[np.argsort(-P_[idx, :, 1].mean(1))]
    for q, k in zip(X[idx].reshape(-1, 6).tolist(), c[idx].tolist()): d.polygon(q, fill=tuple(k))
def ground(img, az, el, cx, cy, s, look=(0, 0, 0), z=0., r=1.):
    d = ImageDraw.Draw(img); R = K.Rx(math.radians(el)) @ K.Rz(math.radians(-az)); q = lambda x, y: (lambda v: (cx + v[0] * s, cy - v[2] * s))(R @ (F((x, y, z)) - F(look))); d.polygon([q(-r, -r), q(r, -r), q(r, r), q(-r, r)], fill=(176, 192, 208)); k = -r
    while k <= r + .01: d.line([q(-r, k), q(r, k)], fill=(150, 168, 188)); d.line([q(k, -r), q(k, r)], fill=(150, 168, 188)); k += .5
NOFLOOR = ('boat', 'bath_in', 'bath_out')
def sheet(name, n, out, rng=None, az=38, s=170, body='samurai', w=250, H=370, look=(0, .15, 0)):
    c = K.CLIPS[name]; t0, t1 = rng or (0, c['dur']); img = Image.new('RGB', (w * n, H * 2), (143, 164, 190)); d = ImageDraw.Draw(img)
    if name in ('bed_down', 'sleep', 'wake_up'): look = (0, -.3, 0)
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n if c['loop'] and not rng else n - 1); t = t if not OVER else i * K.CLIPS[OVER]['dur'] / n; T, Cc = figure(name, t, body)
        for row, a in enumerate((az, 90)):
            im = Image.new('RGB', (w, H), (143, 164, 190)); cy = H - 44 - (70 if name.startswith('bath_in') else 0); name.startswith(NOFLOOR) or ground(im, a, 8, w / 2, cy, s, look); draw(im, T, Cc, a, 8, w / 2, cy, s, look); img.paste(im, (w * i, H * row))
        d.text((w * i + 4, 2), f'{name} {t:.2f}', fill=(20, 20, 40))
    p = os.path.join(out, f'{name}.png'); img.save(p); return p
def film(name, out, az=38, slow=1., s=210, W=900, H=520):
    c = K.CLIPS[name]; p = os.path.join(out, f'{name}.mp4'); ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(30 / slow), '-i', '-', '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    for i in range(c['n'] * (2 if c['dur'] > 2.5 else 3) if c['loop'] else c['n'] + 1):
        t = i / 30; T, Cc = figure(name, t); r = c['root'](min(t, c['dur'])) if c['root'] else (0, 0); lk = (0, .15 - r[0], -r[1]); img = Image.new('RGB', (W, H), (143, 164, 190))
        for a, x in ((az, W * .27), (90, W * .75)): name.startswith(NOFLOOR) or ground(img, a, 8, x, H - 60, s, lk); draw(img, T, Cc, a, 8, x, H - 60, s, lk)
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait(); return p


if __name__ == '__main__':
    argv = sys.argv[1:]; opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d; cmd = argv[0]; out = opt('--out', os.environ.get('TMPDIR', '/tmp')); names = M.MINE if argv[1] == 'all' else argv[1].split(',')
    OVER = opt('--over')
    if '--glb' in argv: GL = glb(os.path.join(M.MODELS, 'anims_acts.glb'))
    if cmd == 'wall':                                                      # five clips per picture, both views on one line: [three-quarter x n][side x n]
        N_ = int(opt('--n', 6)); ims = []
        for i, n in enumerate(names):
            GL or B.prepare(n); im = Image.open(sheet(n, N_, out, w=150, H=222, s=100)); r_ = Image.new('RGB', (im.width * 2 + 8, im.height // 2)); r_.paste(im.crop((0, 0, im.width, im.height // 2)), (0, 0)); r_.paste(im.crop((0, im.height // 2, im.width, im.height)), (im.width + 8, 0)); ims.append(r_)
            if len(ims) == 5 or i == len(names) - 1: big = Image.new('RGB', (r_.width, sum(q.height for q in ims))); y = 0; [(big.paste(q, (0, sum(z.height for z in ims[:j])))) for j, q in enumerate(ims)]; f = os.path.join(out, f'wall_{opt("--tag", "a")}{i // 5}.png'); big.save(f); print(f, names[i - len(ims) + 1:i + 1], flush=True); ims = []
        sys.exit()
    for n in names:
        GL or B.prepare(n); r = opt('--range')
        print(sheet(n, int(opt('--n', 8)), out, tuple(float(x) for x in r.split('-')) if r else None, float(opt('--az', 38)), float(opt('--s', 170)), opt('--body', 'samurai'), look=(0, float(opt('--f', .15)), float(opt('--z', 0)))) if cmd == 'sheet' else film(n, out, float(opt('--az', 38)), float(opt('--slow', 1))), flush=True)
    K.save_memo()
