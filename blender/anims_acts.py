"""What the hero does with the world (docs/ACTS.md) -> public/models/anims_acts.glb + anims_acts.json: same skeleton and same formats as anims.glb / anims.json, loaded next to them.
/usr/bin/python3 blender/anims_acts.py                 bake, check, export (numpy only, no Blender needed; blender -b --factory-startup -P works too)
... anims_acts.py --check [clip ...]                   numbers only
Pictures and films on samurai.glb: blender/anims_acts_view.py.
Files: anim_kit.py (solver, imported as it is), anims_acts_base.py (registry, hands), anims_acts_work.py (carry, take, effort, boat), anims_acts_quiet.py (fishing, bow, music, meals, bed, bath).
JSON of a clip: { duration, loop, speed, events, hand 'R'|'L'|'RL', at?: [left, forward, up] of the contact in metres from the root, upper?: made for the upper layer too, root?: [[t, forward, up, yaw left], ...] }
Handles: right hand = bone weapon_R (+Y thumb side, +Z knuckles); left hand = an Object3D under hand_L, its place is printed at the end of a bake."""
import os, sys, json, math, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anims_acts_base as B
import numpy as np, anim_kit as K
from anim_kit import CLIPS, HEAD, REST, KEYED, PAR, ORDER, A
import anims_acts_work, anims_acts_quiet      # noqa: they register themselves
MINE = B.MINE; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MODELS = os.path.join(ROOT, 'public', 'models')


SEEN = {}
def solve(name, t):
    """solver, keeping its remarks only for hands that are really held where the pose says"""
    p = K.pose_at(name, t); K.REP.clear(); r = K.solve(p, name, t)
    for (_, w), (v, at) in K.REP.items():
        if w[:4] in ('arm ', 'hand', 'wris') and p['rl'[w[-1] == 'L'] + 'w'][0] < .9 and not (w[-1] == 'L' and p['two'][0] > .5): continue
        if v > SEEN.get((name, w), (0, 0))[0]: SEEN[name, w] = (v, at)
    return r
def bake(name):
    B.prepare(name); c = CLIPS[name]; sols = [solve(name, t % c['dur'] if c['loop'] else min(t, c['dur'])) for t in (i / 30 for i in range(c['n'] + 1))]; Q = {b: [] for b in KEYED}; T = []
    for s in sols:
        q, h = K.local(s); T.append(h)
        for b in KEYED: v = q[b]; Q[b].append(-v if Q[b] and v @ Q[b][-1] < 0 else v)
    return sols, {b: np.array(v) for b, v in Q.items()}, np.array(T)


# ------------------------------------------------------------------ checks (those of anims.py)
SOLE = {s: dict(heel=HEAD['foot_' + s] * [1, 1, 0] + [0, .055, 0], ball=HEAD['toe_' + s] * [1, 1, 0], tip=A([HEAD['toe_' + s][0], -.185, 0])) for s in 'LR'}
def pt(sol, bone, p): R, h = sol[bone]; return h + R @ (p - HEAD[bone])
def soles(sol): return {s: {k: pt(sol, 'toe_' + s if k == 'tip' else 'foot_' + s, p) for k, p in SOLE[s].items()} for s in 'LR'}
def check(name, sols, Q, T):
    c = CLIPS[name]; out = []; S = [soles(s) for s in sols]; n = c['n']; root = c['root'] or (lambda t: (0, 0)); free = c.get('free')
    if not free:
        low = min(min(p[2] for f in s.values() for p in f.values()) for s in S); low < -.012 and out.append(f'sole {low * 100:.1f} cm under the ground')
        j = min((s[b][1][2], b, i) for i, s in enumerate(sols) for b in ORDER if b.split('_')[0] in ('shin', 'forearm', 'hand', 'head', 'hips', 'fingers2')); j[0] < .02 and out.append(f'{j[1]} at {j[0] * 100:.1f} cm @{j[2] / 30:.2f}')
        worst = 0.; where = []
        for i in range(n):
            r0, r1 = ((tuple(root(x / 30)) + (0, 0, 0))[:4] for x in (i, i + 1))
            for s in 'LR':
                for k in ('ball', 'heel'):
                    a, b = S[i][s][k], S[i + 1][s][k]
                    if max(a[2], b[2]) > .006: continue
                    d = b - a + A([0, -(r1[0] - r0[0]) - c['speed'] / 30, 0]); sl = np.hypot(*d[:2]) * 30; worst = max(worst, sl); sl > .12 and where.append(f'{s}{k[0]}{i}:{sl:.2f}')
        worst > .12 and out.append(f'planted sole slides up to {worst:.2f} m/s [' + ' '.join(where[:6]) + ']')
    if c['loop']:
        gap = max(2 * math.degrees(math.acos(min(1, abs(Q[b][0] @ Q[b][-1])))) for b in KEYED); st = lambda i, j: {b: Q[b][i] * np.sign(Q[b][i] @ Q[b][j]) - Q[b][j] for b in KEYED}; v0, v1 = st(1, 0), st(n, n - 1); kink = max(np.linalg.norm(v0[b] - v1[b]) * 2 * 57.3 for b in KEYED)
        if gap > .1 or np.linalg.norm(T[0] - T[-1]) > .001: out.append(f'loop gap {gap:.2f} deg')
        if kink > 3: out.append(f'loop kink {kink:.1f} deg/frame')
    wj = max((float(a.max()), b, int(a.argmax()) + 1) for b in KEYED for a in [np.linalg.norm(Q[b][2:] - 2 * Q[b][1:-1] + Q[b][:-2], axis=1) * 2 * 57.3]); out.append(f'jerk {wj[0]:.0f} {wj[1]}@{wj[2] / 30:.2f}')
    lim = {'leg reach L': .010, 'leg reach R': .010, 'arm reach L': .01, 'arm reach R': .01, 'wrist twist L': 95, 'wrist twist R': 95, 'wrist bend L': 68, 'wrist bend R': 68, 'hand off target L': 14, 'hand off target R': 14, 'knee L': 158, 'knee R': 158, 'head/chest': 82}
    for (cn, w), (val, t) in SEEN.items():
        if cn == name and val > lim[w]: out.append(f'{w} {val:.3g} @{t:.2f}')
    if c['touch']:                                                          # where the hand or the tool really is at the contact, against what the clip declares
        for t, who, want in c['touch']: d = B.where(sols[round(t * 30)], who) - A(want); np.linalg.norm(d) > .022 and out.append(f'contact {who[0]}@{t:.2f} misses by {np.linalg.norm(d) * 100:.1f} cm {np.round(d, 3)}')
    return out


# ------------------------------------------------------------------ GLB: the skeleton and the proxy mesh of anims.glb, with these clips instead
def write(baked):
    raw = open(os.path.join(MODELS, 'anims.glb'), 'rb').read(); jl = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + jl]); old = raw[20 + jl + 8:]; idx = {n['name']: i for i, n in enumerate(J['nodes'])}; bin_ = bytearray()
    for b in KEYED:                                                         # the numbers of anim_kit must be those of the exported skeleton
        r = J['nodes'][idx[b]].get('rotation', [0, 0, 0, 1]); q = K.m2q(REST[PAR[b]].T @ REST[b]); d = abs(q[0] * r[3] + q[1] * r[0] + q[2] * r[1] + q[3] * r[2]); assert d > .99999, (b, d)
    used = sorted({a for m in J['meshes'] for p in m['primitives'] for a in [*p['attributes'].values(), p['indices']]} | {s['inverseBindMatrices'] for s in J['skins']}); new = {}; acs, views = [], []
    def view(data):
        while len(bin_) % 4: bin_.append(0)
        o = len(bin_); bin_.extend(data); views.append(dict(buffer=0, byteOffset=o, byteLength=len(data))); return len(views) - 1
    for a in used: x = dict(J['accessors'][a]); v = J['bufferViews'][x['bufferView']]; o = v.get('byteOffset', 0); assert not x.get('byteOffset') and 'byteStride' not in v; x['bufferView'] = view(old[o:o + v['byteLength']]); 'target' in v and views[-1].update(target=v['target']); new[a] = len(acs); acs.append(x)
    for m in J['meshes']:
        for p in m['primitives']: p['attributes'] = {k: new[a] for k, a in p['attributes'].items()}; p['indices'] = new[p['indices']]
    for s in J['skins']: s['inverseBindMatrices'] = new[s['inverseBindMatrices']]
    def acc(arr, typ):
        a = np.asarray(arr, '<f4'); d = dict(bufferView=view(a.tobytes()), componentType=5126, count=len(a), type=typ)
        if typ == 'SCALAR': d['min'], d['max'] = [float(a.min())], [float(a.max())]
        acs.append(d); return len(acs) - 1
    times = {}; J['animations'] = []
    for n, (Q, T) in baked.items():
        N = len(T)
        if N not in times: times[N] = acc(np.arange(N) / 30, 'SCALAR'), acc(np.array([0, (N - 1) / 30]), 'SCALAR')
        S, H = [], []
        def ch(node, p, a, typ):
            still = np.abs(a - a[0]).max() < 1e-5; S.append(dict(input=times[N][int(still)], output=acc(a[[0, -1]] if still else a, typ), interpolation='LINEAR')); H.append(dict(sampler=len(S) - 1, target=dict(node=idx[node], path=p)))
        ch('hips', 'translation', T, 'VEC3')
        for b in KEYED: ch(b, 'rotation', Q[b][:, [1, 2, 3, 0]], 'VEC4')
        J['animations'].append(dict(name=n, samplers=S, channels=H))
    while len(bin_) % 4: bin_.append(0)
    J['accessors'], J['bufferViews'] = acs, views; J['buffers'][0]['byteLength'] = len(bin_); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); path = os.path.join(MODELS, 'anims_acts.glb')
    with open(path + '.tmp', 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_))
    meta = {}
    for n in baked:
        c = CLIPS[n]; m = meta[n] = dict(duration=round(c['dur'], 4), loop=c['loop'], speed=c['speed'], events=c['events'], hand=c['hand'])
        if c['at'] is not None: m['at'] = [round(float(x), 3) for x in c['at']]
        if c['upper']: m['upper'] = True
        if c['root']: m['root'] = [[round(i / 30, 4), *(round(float(x), 4) for x in (tuple(c['root'](i / 30)) + (0, 0))[:3])] for i in range(c['n'] + 1)]
    jp = os.path.join(MODELS, 'anims_acts.json'); json.dump(meta, open(jp + '.tmp', 'w'), separators=(',', ':')); os.replace(path + '.tmp', path); os.replace(jp + '.tmp', jp)
    print(f'[export] {path} {os.path.getsize(path) / 1e6:.2f} MB, {len(baked)} clips')


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; only = [a for a in argv if not a.startswith('--')] if '--check' in argv else None; baked = {}
    for n in only or MINE: sols, Q, T = bake(n); print(f'[clip] {n:15s} {CLIPS[n]["dur"]:.2f}s', ' | '.join(check(n, sols, Q, T)), flush=True); baked[n] = (Q, T)
    K.save_memo()
    if only is None:
        write(baked); r = REST['hand_L'].T; q = K.m2q(r @ K.GRIP_REST['L']); print('[socket L] under hand_L: position', np.round(r @ (K.PALM['L'] - HEAD['hand_L']), 4), 'quaternion xyzw', np.round(q[[1, 2, 3, 0]], 4))
