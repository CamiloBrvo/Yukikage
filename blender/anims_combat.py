"""The fight clips -> public/models/anims_combat.glb + anims_combat.json (same skeleton, same formats as anims.glb / anims.json; loaded next to them).
blender -b --factory-startup -P blender/anims_combat.py                     bake, check, export (staged, then moved in place)
Pictures, films and checks without Blender: blender/anims_combat_view.py.
Files: anims_combat_kit.py (solver, frozen), _base (guard, registry, scabbard), _noto (sheathing, iai), _cuts (player), _pairs (finishers, blade lock), _foes (enemies, wounds, deaths).
JSON of a clip: { duration, loop, speed, events, root?: [[t, forward, up, yaw left deg, left], ...], pair?: { with, at: [left, forward, yaw deg] } (where the partner's root stands in the frame of this one at t = 0), weapon?, upper? }"""
import os, sys, json, math, struct, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import anims_combat_kit as K
from anims_combat_kit import CLIPS, HEAD, REST, KEYED, PAR, ORDER, A
import anims_combat_base as B
for _m in ('noto', 'cuts', 'pairs', 'foes'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'anims_combat_{_m}.py')): importlib.import_module('anims_combat_' + _m)
MINE = B.MINE


def prepare(name):
    q = CLIPS[name]['pair']
    for n in (name, q['with']) if q else (name,):
        if CLIPS[n].get('auto') and 'poles' not in CLIPS[n]: K.RIB[0] = CLIPS[n]['rib']; K.autopoles(n)
def bake(name):
    prepare(name); c = CLIPS[name]; sols = [c['solve'](t % c['dur'] if c['loop'] else min(t, c['dur'])) for t in (i / 30 for i in range(c['n'] + 1))]; Q = {b: [] for b in KEYED}; T = []
    for s in sols:
        q, h = K.local(s); T.append(h)
        for b in KEYED: v = q[b]; Q[b].append(-v if Q[b] and v @ Q[b][-1] < 0 else v)
    return sols, {b: np.array(v) for b, v in Q.items()}, np.array(T)


# ------------------------------------------------------------------ checks
SOLE = {s: dict(heel=HEAD['foot_' + s] * [1, 1, 0] + [0, .055, 0], ball=HEAD['toe_' + s] * [1, 1, 0], tip=A([HEAD['toe_' + s][0], -.185, 0])) for s in 'LR'}
def pt(sol, bone, p): R, h = sol[bone]; return h + R @ (p - HEAD[bone])
def soles(sol): return {s: {k: pt(sol, 'toe_' + s if k == 'tip' else 'foot_' + s, p) for k, p in SOLE[s].items()} for s in 'LR'}
BODY = [('hips', (0, .0, .90), (0, .0, 1.08), .125), ('spine2', (0, 0, 1.12), (0, 0, 1.30), .125), ('chest', (0, .01, 1.30), (0, .01, 1.40), .135), ('head', (0, -.01, 1.63), (0, -.01, 1.70), .10)] + [(f'{b}_{s}', HEAD[f'{b}_{s}'], HEAD[f'{e}_{s}'], r) for s in 'LR' for b, e, r in (('upperarm', 'forearm', .045), ('forearm', 'hand', .034), ('thigh', 'shin', .075), ('shin', 'foot', .045))]
def seg(p0, p1, a, b):
    """smallest distance between two segments, sampled on the first"""
    s = np.linspace(0, 1, 15)[:, None]; X = p0 + (p1 - p0) * s; d = b - a; u = np.clip((X - a) @ d / (d @ d), 0, 1)[:, None]; return float(np.linalg.norm(X - a - d * u, axis=1).min())
def blade_of(sol): R, h = sol['weapon_R']; M = R @ REST['weapon_R']; return h, M
REACH = dict(katana=(.13, .83), spear=(.55, 1.6), club=(.4, .95))
def report(name, baked=None):
    c = CLIPS[name]; sols, Q, T = baked or bake(name); out = []; S = [soles(s) for s in sols]; n = c['n']; root = c['root'] or (lambda t: (0, 0)); low = min(min(p[2] for f in s.values() for p in f.values()) for s in S)
    if low < -.014: out.append(f'sole {low * 100:.1f} cm under the ground')
    j = min((s[b][1][2], b, i) for i, s in enumerate(sols) for b in ORDER if b.split('_')[0] in ('shin', 'forearm', 'hand', 'head', 'hips', 'fingers2', 'upperarm', 'chest')); j[0] < .018 and out.append(f'{j[1]} at {j[0] * 100:.1f} cm @{j[2] / 30:.2f}')
    worst = 0.; where = []
    if not c.get('upper'):
        for i in range(n):
            r0, r1 = ((tuple(root(x / 30)) + (0, 0, 0))[:4] for x in (i, i + 1))
            for s in 'LR':
                for k in ('ball', 'heel'):
                    a, b = S[i][s][k], S[i + 1][s][k]
                    if max(a[2] + r0[1], b[2] + r1[1]) > .006: continue
                    a, b = (K.Rz(math.radians(r[2])) @ p + [r[3], -r[0], 0] for r, p in ((r0, a), (r1, b))); d = b - a + A([c['move'][0], c['move'][1], 0]) * c['speed'] / 30; sl = np.hypot(*d[:2]) * 30; worst = max(worst, sl); sl > .14 and where.append(f'{s}{k[0]}{i}:{sl:.2f}')
        if worst > .14: out.append(f'planted sole slides {worst:.2f} m/s [' + ' '.join(where[:8]) + (' ...' if len(where) > 8 else '') + ']')
    if c['loop']:
        gap = max(2 * math.degrees(math.acos(min(1, abs(Q[b][0] @ Q[b][-1])))) for b in KEYED); st = lambda i, k: {b: Q[b][i] * np.sign(Q[b][i] @ Q[b][k]) - Q[b][k] for b in KEYED}; v0, v1 = st(1, 0), st(n, n - 1); kink = max(np.linalg.norm(v0[b] - v1[b]) * 2 * 57.3 for b in KEYED)
        if gap > .1: out.append(f'loop gap {gap:.2f}')
        if kink > 6: out.append(f'loop kink {kink:.1f}')
    wj = max((float(a.max()), b, int(a.argmax()) + 1) for b in KEYED for a in [np.linalg.norm(Q[b][2:] - 2 * Q[b][1:-1] + Q[b][:-2], axis=1) * 2 * 57.3]); out.append(f'jerk {wj[0]:.0f} {wj[1]}@{wj[2] / 30:.2f}')
    lim = {'leg reach L': .006, 'leg reach R': .006, 'arm reach L': .012, 'arm reach R': .012, 'wrist twist L': 100, 'wrist twist R': 100, 'wrist bend L': 66.5, 'wrist bend R': 66.5, 'hand off target L': 14, 'hand off target R': 14, 'knee L': 158, 'knee R': 158, 'head/chest': 82}
    for (cn, w), (val, t) in K.REP.items():
        if cn == name and val > lim[w]: out.append(f'{w} {val:.3g} @{t:.2f}')
    if c['weapon'] in REACH:                                               # blade against the body
        a, b = REACH[c['weapon']]; bad = {}
        for i, s in enumerate(sols):
            if not c['hand'](i / 30) or ('lay' in c and c['lay'] <= i / 30) or name.startswith('iai') and i / 30 < .27: continue
            h, M = blade_of(s)
            for bone, p, q, r in BODY:
                d = seg(h + M[:, 1] * a, h + M[:, 1] * b, pt(s, bone, A(p, float)), pt(s, bone, A(q, float))) - r
                if d < .0 and d < bad.get(bone, (0,))[0]: bad[bone] = (d, i / 30)
        bad and out.append('BLADE in ' + ' '.join(f'{k} {v[0] * 100:.1f}cm@{v[1]:.2f}' for k, v in bad.items()))
    ev = [(e['name'], e['t']) for e in c['events']]
    for a, b in (('hit_start', 'hit_end'), ('hit1_start', 'hit1_end')):    # angle between the edge and the path of the blade while it cuts
        t0, t1 = dict(ev).get(a), dict(ev).get(b)
        if t0 is None or c['weapon'] != 'katana' or c.get('blunt'): continue
        an, sp = [], []
        for i in range(max(1, round(t0 * 30)), min(n - 1, round(t1 * 30)) + 1):
            f = lambda k: (lambda h, M: h + M[:, 1] * .62 + A([(tuple(root(k / 30)) + (0, 0, 0))[3], -root(k / 30)[0], root(k / 30)[1]]))(*blade_of(sols[k])); v = (f(i + 1) - f(i - 1)) * 15; h, M = blade_of(sols[i]); v = v - M[:, 1] * (v @ M[:, 1]); s_ = np.linalg.norm(v); sp.append(s_); s_ > 2 and an.append(math.degrees(math.acos(np.clip(v @ M[:, 2] / s_, -1, 1))))
        out.append(f'edge {max(an):.0f} deg, {max(sp):.0f} m/s' if an else 'blade never moves in the hit window')
    return f'{name:14s} {c["dur"]:.2f}s ' + ' | '.join(out)


# ------------------------------------------------------------------ files
def write(baked, folder):
    """armature + proxy triangle per bone from Blender's exporter, clips appended here with exact 30 fps keys (as in anims.py)"""
    import bpy, common as C, rig
    C.MODELS = folder; C.reset(); arm = rig.build('rig'); me = bpy.data.meshes.new('proxy'); v = []; f = []; names = []
    for b in KEYED: i = len(v); h, t = HEAD[b], K.TAIL[b]; x = REST[b][:, 0] * .012; v += [tuple(h - x), tuple(h + x), tuple(t)]; f.append((i, i + 1, i + 2)); names += [b] * 3
    me.from_pydata(v, [], f); ob = bpy.data.objects.new('proxy', me); bpy.context.scene.collection.objects.link(ob); ob.parent = arm
    for b in KEYED: ob.vertex_groups.new(name=b).add([i for i, n in enumerate(names) if n == b], 1, 'REPLACE')
    md = ob.modifiers.new('a', 'ARMATURE'); md.object = arm; me.materials.append(bpy.data.materials.new('proxy')); C.set_color(ob)
    path = C.export('anims_combat', [arm], anim=False, export_def_bones=False, export_skins=True); raw = open(path, 'rb').read(); jl = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + jl]); bin_ = bytearray(raw[20 + jl + 8:]); idx = {n['name']: i for i, n in enumerate(J['nodes'])}
    for b in KEYED: r = J['nodes'][idx[b]].get('rotation', [0, 0, 0, 1]); q = K.m2q(REST[PAR[b]].T @ REST[b]); d = abs(q[0] * r[3] + q[1] * r[0] + q[2] * r[1] + q[3] * r[2]); assert d > .99999, (b, d)
    def acc(arr, typ):
        while len(bin_) % 4: bin_.append(0)
        a = np.asarray(arr, '<f4'); o = len(bin_); bin_.extend(a.tobytes()); J['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=a.nbytes)); d = dict(bufferView=len(J['bufferViews']) - 1, componentType=5126, count=len(a), type=typ)
        if typ == 'SCALAR': d['min'], d['max'] = [float(a.min())], [float(a.max())]
        J['accessors'].append(d); return len(J['accessors']) - 1
    times = {}; J['animations'] = []
    for n, (Q, T) in baked.items():
        assert np.isfinite(T).all() and all(np.isfinite(q).all() for q in Q.values()), n; N = len(T); S, H = [], []
        if N not in times: times[N] = acc(np.arange(N) / 30, 'SCALAR'); times[-N] = acc(np.array([0, (N - 1) / 30]), 'SCALAR')
        def ch(node, p, a, typ): still = np.abs(a - a[0]).max() < 1e-5; a = a[[0, -1]] if still else a; S.append(dict(input=times[-N] if still else times[N], output=acc(a, typ), interpolation='LINEAR')); H.append(dict(sampler=len(S) - 1, target=dict(node=idx[node], path=p)))
        ch('hips', 'translation', T, 'VEC3')
        for b in KEYED: ch(b, 'rotation', Q[b][:, [1, 2, 3, 0]], 'VEC4')
        J['animations'].append(dict(name=n, samplers=S, channels=H))
    while len(bin_) % 4: bin_.append(0)
    J['buffers'][0]['byteLength'] = len(bin_); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_))
    json.dump({n: meta(n) for n in baked}, open(os.path.join(folder, 'anims_combat.json'), 'w'), separators=(',', ':')); print(f'[export] {path} {os.path.getsize(path) / 1e6:.2f} MB, {len(baked)} clips')
def meta(n):
    c = CLIPS[n]; m = dict(duration=round(c['dur'], 4), loop=c['loop'], speed=c['speed'], events=[dict(name=e['name'], t=round(e['t'], 4)) for e in c['events']])
    if c['root']: m['root'] = [[round(i / 30, 4), *(round(float(x), 4) for x in (tuple(c['root'](i / 30)) + (0, 0, 0))[:4])] for i in range(c['n'] + 1)]
    if c['pair']: m['pair'] = {'with': c['pair']['with'], 'at': list(c['pair']['at'])}
    if c['weapon'] != 'katana': m['weapon'] = c['weapon']
    if c.get('upper'): m['upper'] = True
    return m


if __name__ == '__main__':
    import tempfile, shutil
    baked = {n: bake(n)[1:] for n in MINE}; tmp = tempfile.mkdtemp(); write(baked, tmp); live = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'public', 'models')
    if '--out' in sys.argv: live = sys.argv[sys.argv.index('--out') + 1]
    for x in ('json', 'glb'): shutil.copy(os.path.join(tmp, f'anims_combat.{x}'), os.path.join(live, f'.anims_combat.{x}.new')); os.replace(os.path.join(live, f'.anims_combat.{x}.new'), os.path.join(live, f'anims_combat.{x}'))
    print('[live]', live)
