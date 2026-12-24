"""The clips of life at home -> public/models/anims_home.glb + anims_home.json (same skeleton as anims.glb, loaded next to it).
blender -b --factory-startup -P blender/anims_home.py       bake, check, export (staged, then moved in place). Plain python with numpy works as well: Blender itself is not used.
Pictures, films, checks: blender/anims_home_view.py. Clips: anims_home_rest.py (sleep, meals, talk), _work.py (chores and trades), _trades.py (bellows, polish, wheel, glue, biwa), _kids.py (children), _guard.py (standing people, guards, things carried).
JSON of a clip: { duration, loop, speed, events, root?, upper?, child?, seat, posture, props: {R, L, both} }. upper = made for the upper layer over idle or walk.
Props: right hand = bone weapon_R (origin in the palm, +Y out of the fist on the thumb side, +Z along the knuckles). Left hand = in the space of hand_L, position LEFT[0] and quaternion LEFT[1] (printed by an export), same axes."""
import os, sys, json, math, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from anims_home_base import K, A, HEAD, REST, KEYED, PAR, ORDER, CLIPS, MINE
import anims_home_rest, anims_home_work, anims_home_trades, anims_home_kids, anims_home_guard   # noqa: they register themselves
MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'public', 'models')


def prepare(name):
    if CLIPS[name]['auto'] and 'poles' not in CLIPS[name]: K.autopoles(name)
def bake(name):
    prepare(name); c = CLIPS[name]; sols = [K.solve(K.pose_at(name, t % c['dur'] if c['loop'] else min(t, c['dur'])), name, t) for t in (i / 30 for i in range(c['n'] + 1))]; Q = {b: [] for b in KEYED}; T = []
    for s in sols:
        q, h = K.local(s); T.append(h)
        for b in KEYED: v = q[b]; Q[b].append(-v if Q[b] and v @ Q[b][-1] < 0 else v)
    return sols, {b: np.array(v) for b, v in Q.items()}, np.array(T)


# ------------------------------------------------------------------ checks
SOLE = {s: dict(heel=HEAD['foot_' + s] * [1, 1, 0] + [0, .055, 0], ball=HEAD['toe_' + s] * [1, 1, 0], tip=A([HEAD['toe_' + s][0], -.185, 0])) for s in 'LR'}
def pt(sol, bone, p): R, h = sol[bone]; return h + R @ (A(p, float) - HEAD[bone])
def soles(sol): return {s: {k: pt(sol, 'toe_' + s if k == 'tip' else 'foot_' + s, p) for k, p in SOLE[s].items()} for s in 'LR'}
TRUNK = [('hips', (0, .0, .90), (0, .0, 1.08), .105), ('spine2', (0, 0, 1.12), (0, 0, 1.30), .105), ('chest', (0, .01, 1.30), (0, .01, 1.40), .115), ('head', (0, -.01, 1.63), (0, -.01, 1.70), .095)] + [(f'{b}_{s}', HEAD[f'{b}_{s}'], HEAD[f'{e}_{s}'], r) for s in 'LR' for b, e, r in (('thigh', 'shin', .062), ('shin', 'foot', .042))]
def dist(p, a, b): d = b - a; u = min(1, max(0, (p - a) @ d / (d @ d))); return float(np.linalg.norm(p - a - d * u))
def report(name, baked=None):
    c = CLIPS[name]; sols, Q, T = baked or bake(name); out = []; S = [soles(s) for s in sols]; n = c['n']; root = c['root'] or (lambda t: (0, 0)); low = min(min(p[2] for f in s.values() for p in f.values()) for s in S); lying = MINE[name]['posture'] in ('lie', 'cross', 'seiza', 'kneel')
    if low < (-.03 if lying else -.014): out.append(f'sole {low * 100:.1f} cm under the ground')
    j = min((s[b][1][2], b, i) for i, s in enumerate(sols) for b in ORDER if b.split('_')[0] in ('shin', 'forearm', 'hand', 'head', 'hips', 'fingers2', 'upperarm', 'chest')); j[0] < .018 and out.append(f'{j[1]} at {j[0] * 100:.1f} cm @{j[2] / 30:.2f}'); worst = 0.; where = []; up = MINE[name]['upper']
    for i in range(n):
        r0, r1 = ((tuple(root(x / 30)) + (0, 0, 0))[:4] for x in (i, i + 1))
        for s in 'LR':
            for k in ('ball', 'heel'):
                a, b = S[i][s][k], S[i + 1][s][k]
                if max(a[2] + r0[1], b[2] + r1[1]) > .006 or up: continue
                a, b = (K.Rz(math.radians(r[2])) @ p + [r[3], -r[0], 0] for r, p in ((r0, a), (r1, b))); d = b - a + A([0, -1, 0]) * c['speed'] / 30; sl = np.hypot(*d[:2]) * 30; worst = max(worst, sl); sl > .14 and where.append(f'{s}{k[0]}{i}:{sl:.2f}')
    if worst > .14: out.append(f'planted sole slides {worst:.2f} m/s [' + ' '.join(where[:8]) + ']')
    if c['loop']:
        gap = max(2 * math.degrees(math.acos(min(1, abs(Q[b][0] @ Q[b][-1])))) for b in KEYED); step = lambda i, k: {b: Q[b][i] * np.sign(Q[b][i] @ Q[b][k]) - Q[b][k] for b in KEYED}; v0, v1 = step(1, 0), step(n, n - 1); kink = max(np.linalg.norm(v0[b] - v1[b]) * 2 * 57.3 for b in KEYED)
        if gap > .1 or np.linalg.norm(T[0] - T[-1]) > .001: out.append(f'LOOP GAP {gap:.2f}')
        if kink > 5: out.append(f'loop kink {kink:.1f}')
    wj = max((float(a.max()), b, int(a.argmax()) + 1) for b in KEYED for a in [np.linalg.norm(Q[b][2:] - 2 * Q[b][1:-1] + Q[b][:-2], axis=1) * 2 * 57.3]); out.append(f'jerk {wj[0]:.0f} {wj[1]}@{wj[2] / 30:.2f}')
    lim = {'leg reach L': .006, 'leg reach R': .006, 'arm reach L': .012, 'arm reach R': .012, 'wrist twist L': 100, 'wrist twist R': 100, 'wrist bend L': 68, 'wrist bend R': 68, 'hand off target L': 14, 'hand off target R': 14, 'knee L': 162, 'knee R': 162, 'head/chest': 70}
    for (cn, w), (val, t) in K.REP.items():
        if cn == name and val > lim[w]: out.append(f'{w} {val:.3g} @{t:.2f}')
    bad = {}
    for i, s in enumerate(sols):                                           # hands and forearms against the body
        for h in 'LR':
            pts = dict(palm=(pt(s, 'hand_' + h, K.PALM[h]), .012), tips=(pt(s, 'fingers2_' + h, K.TAIL['fingers2_' + h]), .008), wrist=(s['hand_' + h][1], .025), fore=((s['hand_' + h][1] + s['forearm_' + h][1]) / 2, .035), elbow=(s['forearm_' + h][1], .035))
            for bone, p, q, r in TRUNK:
                p, q = pt(s, bone, p), pt(s, bone, q)
                for k, (x, rr) in pts.items():
                    if k == 'elbow' and bone in ('spine2', 'chest'): rr = 0
                    d = dist(x, p, q) - r - rr
                    if d < -.012 and d < bad.get((k + h, bone), (0,))[0]: bad[k + h, bone] = (d, i / 30)
        for x, y in ((a, b) for a in ('palm', 'wrist') for b in ('palm', 'wrist')):
            g = lambda k, h: pt(s, 'hand_' + h, K.PALM[h]) if k == 'palm' else s['hand_' + h][1]; d = np.linalg.norm(g(x, 'L') - g(y, 'R')) - .036
            if d < 0 and d < bad.get(('hands', ''), (0,))[0]: bad['hands', ''] = (d, i / 30)
    bad and out.append('THROUGH ' + ', '.join(f'{k[0]}>{k[1]} {v[0] * 100:.1f}cm@{v[1]:.2f}' for k, v in sorted(bad.items(), key=lambda q: q[1][0])[:6]))
    return f'{name:14s} {c["dur"]:.2f}s ' + ' | '.join(out)


# ------------------------------------------------------------------ GLB
def thin(a, tol):
    """indices of the keys needed so that linear interpolation stays within tol of the 30 fps curve (first and last always kept)"""
    keep = [0]; i, n = 0, len(a) - 1
    while i < n:
        j = min(n, i + 1); step = 1
        while i + step * 2 <= n and fits(a, i, i + step * 2, tol): step *= 2
        lo, hi = i + step, min(n, i + step * 2)
        while lo < hi:
            m = (lo + hi + 1) // 2
            if fits(a, i, m, tol): lo = m
            else: hi = m - 1
        i = max(j, lo); keep.append(i)
    return keep
def fits(a, i, j, tol):
    if j - i < 2: return True
    u = (np.arange(i + 1, j) - i)[:, None] / (j - i); return np.abs(a[i] + (a[j] - a[i]) * u - a[i + 1:j]).max() < tol
def write(baked, folder=MODELS):
    """skeleton and proxy mesh are those of anims.glb (exported by Blender from rig.py), its clips are replaced by ours. Rotations as normalised 16-bit integers, keys on the 30 fps grid, those that a straight line replaces left out"""
    raw = open(os.path.join(MODELS, 'anims.glb'), 'rb').read(); jl = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + jl]); src = raw[20 + jl + 8:]; bin_ = bytearray(); idx = {n['name']: i for i, n in enumerate(J['nodes'])}; J.pop('animations', None); used = sorted({v for m in J['meshes'] for p in m['primitives'] for v in [*p['attributes'].values(), p.get('indices', -1)] if v >= 0} | {s['inverseBindMatrices'] for s in J.get('skins', []) if 'inverseBindMatrices' in s}); acs, bvs = [], []
    for k in used:
        a = dict(J['accessors'][k]); v = dict(J['bufferViews'][a['bufferView']])
        while len(bin_) % 4: bin_.append(0)
        o = v.get('byteOffset', 0); v['byteOffset'] = len(bin_); bin_.extend(src[o:o + v['byteLength']]); bvs.append(v); a['bufferView'] = len(bvs) - 1; acs.append(a)
    new = {k: i for i, k in enumerate(used)}
    for m in J['meshes']:
        for p in m['primitives']: p['attributes'] = {k: new[v] for k, v in p['attributes'].items()}; 'indices' in p and p.update(indices=new[p['indices']])
    for s in J.get('skins', []): 'inverseBindMatrices' in s and s.update(inverseBindMatrices=new[s['inverseBindMatrices']])
    J['accessors'], J['bufferViews'] = acs, bvs
    for b in KEYED: r = J['nodes'][idx[b]].get('rotation', [0, 0, 0, 1]); q = K.m2q(REST[PAR[b]].T @ REST[b]); d = abs(q[0] * r[3] + q[1] * r[0] + q[2] * r[1] + q[3] * r[2]); assert d > .99999, (b, d)
    def acc(arr, typ, short=False):
        while len(bin_) % 4: bin_.append(0)
        a = np.round(np.asarray(arr) * 32767).astype('<i2') if short else np.asarray(arr, '<f4'); o = len(bin_); bin_.extend(a.tobytes()); bvs.append(dict(buffer=0, byteOffset=o, byteLength=a.nbytes)); d = dict(bufferView=len(bvs) - 1, componentType=5122 if short else 5126, count=len(a), type=typ)
        if short: d['normalized'] = True
        if typ == 'SCALAR': d['min'], d['max'] = [float(a.min())], [float(a.max())]
        acs.append(d); return len(acs) - 1
    times = {}; J['animations'] = []; kept = total = 0
    for n, (Q, T) in baked.items():
        S, H_ = [], []
        def ch(node, p, a, typ, tol, short):
            nonlocal kept, total
            k = [0, len(a) - 1] if np.abs(a - a[0]).max() < 1e-5 else thin(a, tol); kept += len(k); total += len(a); key = tuple(k)
            if key not in times: times[key] = acc(np.array(k) / 30, 'SCALAR')
            S.append(dict(input=times[key], output=acc(a[k], typ, short), interpolation='LINEAR')); H_.append(dict(sampler=len(S) - 1, target=dict(node=idx[node], path=p)))
        ch('hips', 'translation', T, 'VEC3', .0004, False)
        for b in KEYED: ch(b, 'rotation', Q[b][:, [1, 2, 3, 0]], 'VEC4', .0007, True)      # .08 degrees
        J['animations'].append(dict(name=n, samplers=S, channels=H_))
    while len(bin_) % 4: bin_.append(0)
    J['buffers'][0]['byteLength'] = len(bin_); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); path = os.path.join(folder, 'anims_home.glb'); meta = {}
    open(path + '.tmp', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_))
    for n in baked:
        c, m = CLIPS[n], MINE[n]; meta[n] = dict(duration=round(c['dur'], 4), loop=c['loop'], speed=c['speed'], events=sorted(c['events'], key=lambda e: e['t']), seat=m['seat'], posture=m['posture'], props={k: m[k] for k in ('R', 'L', 'both') if m[k]}); m['upper'] and meta[n].update(upper=True); m['child'] and meta[n].update(child=True)
        if c['root']: meta[n]['root'] = [[round(i / 30, 4), *(round(x, 4) for x in (tuple(c['root'](i / 30)) + (0, 0))[:4])] for i in range(c['n'] + 1)]
    json.dump(meta, open(os.path.join(folder, 'anims_home.json.tmp'), 'w'), separators=(',', ':')); os.replace(path + '.tmp', path); os.replace(os.path.join(folder, 'anims_home.json.tmp'), os.path.join(folder, 'anims_home.json')); print(f'[export] {path} {os.path.getsize(path) / 1e6:.2f} MB, {len(baked)} clips, {kept} of {total} keys')


if __name__ == '__main__':
    out = {}
    for n in MINE: b = bake(n); print('[clip]', report(n, b)); out[n] = b[1:]
    K.save_memo(); write(out, sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else MODELS)            # --out DIR: leaves the live files alone
