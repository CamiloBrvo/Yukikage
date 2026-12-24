"""All the clips of the game, baked on blender/rig.py -> public/models/anims.glb + anims.json.
blender -b --factory-startup -P blender/anims.py                        bake, check, export
... -P blender/anims.py -- --check [clip ...]                           numbers only
... -P blender/anims.py -- --sheet walk,attack1 [--frames 8] [--body samurai|proxy] [--el 8]   contact sheets in docs/shots/anim_<clip>.jpg
How it works: anim_kit.py (pose channels, IK, gaits, splines), anim_clips_*.py (the clips), here: bake + GLB writer + quality checks + pictures."""
import os, sys, json, math, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import common as C, rig, anim_kit as K
import anim_clips_move, anim_clips_climb, anim_clips_combat, anim_clips_social      # noqa: they register themselves
from anim_kit import CLIPS, HEAD, REST, KEYED, PAR, ORDER, A
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d
WANT = 'idle idle_look walk jog sprint walk_back strafe_l strafe_r turn_l turn_r jump fall land land_hard roll slide_snow climb_idle climb_up climb_down climb_l climb_r hang_idle hang_l hang_r mantle vault climb_jump drop swim_idle swim draw sheathe c_idle c_walk c_run c_back c_left c_right attack1 attack2 attack3 heavy block parry block_hit dodge_b hit_f hit_b death stagger e_attack1 e_attack2 finisher sit_down sit stand_up interact push_door pet pray ring drink talk talk2 sweep warm_hands sit_bench hat_tip idle_hero idle_cold idle_snow idle_stretch idle_adjust stop skid pivot limp carry bench_down bench_up bow talk3 noto c_pivot taunt death_b death_f c_sprint'.split()


AUTO = 'draw sheathe attack1 attack2 attack3 heavy e_attack1 e_attack2 finisher parry block_hit dodge_b hit_f hit_b stagger sweep pet ring hat_tip pray interact push_door idle_cold idle_snow idle_adjust noto taunt'.split()
def bake(name):
    c = CLIPS[name]; sols = []
    if name in AUTO: K.autopoles(name)
    for i in range(c['n'] + 1): t = i / 30; sols.append(K.solve(K.pose_at(name, t % c['dur'] if c['loop'] else min(t, c['dur'])), name, t))
    Q = {b: [] for b in KEYED}; T = []
    for s in sols:
        q, h = K.local(s); T.append(h)
        for b in KEYED: v = q[b]; Q[b].append(-v if Q[b] and v @ Q[b][-1] < 0 else v)
    Q = {b: np.array(v) for b, v in Q.items()}
    for b in ('toe_L', 'toe_R'):                                           # the front of the foot is soft: it takes three frames to straighten when the ground lets it go
        q = Q[b]; e = np.concatenate([q[-2:-1], q, q[1:2]] if c['loop'] else [q[:1], q, q[-1:]]); e = np.array([v * (1 if v @ q[0] >= 0 else -1) for v in e]); q = .25 * e[:-2] + .5 * e[1:-1] + .25 * e[2:]; Q[b] = q / np.linalg.norm(q, axis=1, keepdims=True)
    return sols, Q, np.array(T)


# ------------------------------------------------------------------ checks
SOLE = {s: dict(heel=HEAD['foot_' + s] * [1, 1, 0] + [0, .055, 0], ball=HEAD['toe_' + s] * [1, 1, 0], tip=A([HEAD['toe_' + s][0], -.185, 0])) for s in 'LR'}
def pt(sol, bone, p): R, h = sol[bone]; return h + R @ (p - HEAD[bone])
def soles(sol): return {s: {k: pt(sol, 'toe_' + s if k == 'tip' else 'foot_' + s, p) for k, p in SOLE[s].items()} for s in 'LR'}
WALLCLIPS = ('climb', 'hang', 'mantle', 'drop'); AIRBORNE = ('swim', 'jump', 'fall', 'climb', 'hang', 'drop')
def check(name, sols, Q, T):
    c = CLIPS[name]; out = []; S = [soles(s) for s in sols]; n = c['n']; low = min(min(p[2] for f in s.values() for p in f.values()) for s in S); foot = min(min(s[b][1][2] for b in ORDER if b.split('_')[0] in ('shin', 'forearm', 'hand', 'head', 'hips', 'fingers2')) for s in sols)
    if not name.startswith(AIRBORNE) and name != 'mantle':
        if low < -.012: out.append(f'sole {low * 100:.1f} cm under the ground')
        if foot < .02: out.append(f'joint at {foot * 100:.1f} cm')
    v = c['speed']; root = c['root'] or c.get('path')                                     # drift of planted soles against the declared motion
    dr = {'strafe_l': (1, 0), 'c_left': (1, 0), 'strafe_r': (-1, 0), 'c_right': (-1, 0), 'walk_back': (0, 1), 'c_back': (0, 1)}.get(name, (0, -1)); worst = 0.; where = []
    if not name.startswith(AIRBORNE) and name not in ('slide_snow', 'mantle', 'roll', 'vault'):
        for i in range(n):
            for s in 'LR':
                for k in ('ball', 'heel'):
                    a, b = S[i][s][k], S[i + 1][s][k]
                    if max(a[2], b[2]) > .006: continue
                    if root: r0, r1 = root(i / 30), root((i + 1) / 30); ya, yb = (math.radians((r + (0, 0, 0))[2]) for r in (tuple(r0), tuple(r1))); a, b = K.Rz(ya) @ a + [0, -r0[0], 0], K.Rz(yb) @ b + [0, -r1[0], 0]; d = b - a
                    else: d = b - a + A([dr[0], dr[1], 0]) * v / 30
                    sl = np.hypot(*d[:2]) * 30; worst = max(worst, sl); where = [*where, f'{s}{k[0]}{i}:{sl:.2f}'] if sl > .12 else where
        if worst > .12: out.append(f'planted sole slides up to {worst:.2f} m/s [' + ' '.join(where) + ']')
    if c['loop']:
        gap = max(2 * math.degrees(math.acos(min(1, abs(Q[b][0] @ Q[b][-1])))) for b in KEYED)
        st = lambda i, j: {b: K.unit(Q[b][i]) * np.sign(Q[b][i] @ Q[b][j]) - Q[b][j] for b in KEYED}; v0, v1 = st(1, 0), st(n, n - 1); kink, kb = max((np.linalg.norm(v0[b] - v1[b]) * 2 * 57.3, b) for b in KEYED)
        if gap > .1 or np.linalg.norm(T[0] - T[-1]) > .001: out.append(f'loop gap {gap:.2f} deg')
        if kink > 6: out.append(f'loop kink {kink:.1f} deg/frame {kb}')
    worstj = (0, '', 0)                                                    # acceleration spikes: pops
    for b in KEYED:
        q = Q[b]; ac = np.linalg.norm(q[2:] - 2 * q[1:-1] + q[:-2], axis=1) * 2 * 57.3 if len(q) > 2 else np.zeros(1); i = int(ac.argmax())
        if ac[i] > worstj[0]: worstj = (float(ac[i]), b, i + 1)
    out.append(f'jerk {worstj[0]:.0f} {worstj[1]}@{worstj[2]}'); lim = {'leg reach L': .004, 'leg reach R': .004, 'arm reach L': .01, 'arm reach R': .01, 'wrist twist L': 95, 'wrist twist R': 95, 'wrist bend L': 68, 'wrist bend R': 68, 'hand off target L': 14, 'hand off target R': 14, 'knee L': 158, 'knee R': 158, 'head/chest': 82}
    for (cn, w), (val, t) in K.REP.items():
        if cn == name and val > lim[w]: out.append(f'{w} {val:.3g} @{t:.2f}')
    return out


# ------------------------------------------------------------------ GLB
def write(baked):
    """the armature and the proxy mesh come from Blender's exporter, the clips are appended here (exact 30 fps keys, nothing resampled, every clip has every track so that blends are complete)"""
    C.reset(); arm = rig.build('rig'); me = bpy.data.meshes.new('proxy'); v = []; f = []; names = []
    for b in KEYED: i = len(v); h, t = HEAD[b], K.TAIL[b]; x = REST[b][:, 0] * .012; v += [tuple(h - x), tuple(h + x), tuple(t)]; f.append((i, i + 1, i + 2)); names += [b] * 3
    me.from_pydata(v, [], f); ob = bpy.data.objects.new('proxy', me); bpy.context.scene.collection.objects.link(ob); ob.parent = arm
    for b in KEYED: ob.vertex_groups.new(name=b).add([i for i, n in enumerate(names) if n == b], 1, 'REPLACE')
    md = ob.modifiers.new('a', 'ARMATURE'); md.object = arm; m = bpy.data.materials.new('proxy'); me.materials.append(m); C.set_color(ob)
    path = C.export('anims', [arm], anim=False, export_def_bones=False, export_skins=True); raw = open(path, 'rb').read(); jl = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + jl]); bin_ = bytearray(raw[20 + jl + 8:]); idx = {n['name']: i for i, n in enumerate(J['nodes'])}
    for b in KEYED:                                                        # the numbers of anim_kit must be those of the exported skeleton
        r = J['nodes'][idx[b]].get('rotation', [0, 0, 0, 1]); q = K.m2q(REST[PAR[b]].T @ REST[b]); d = abs(q[0] * r[3] + q[1] * r[0] + q[2] * r[1] + q[3] * r[2]); assert d > .99999, (b, d)
    def acc(arr, typ):
        while len(bin_) % 4: bin_.append(0)
        a = np.asarray(arr, '<f4'); o = len(bin_); bin_.extend(a.tobytes()); J['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=a.nbytes)); d = dict(bufferView=len(J['bufferViews']) - 1, componentType=5126, count=len(a), type=typ)
        if typ == 'SCALAR': d['min'], d['max'] = [float(a.min())], [float(a.max())]
        J['accessors'].append(d); return len(J['accessors']) - 1
    times = {}; J['animations'] = []
    for n, (Q, T) in baked.items():
        N = len(T); full = times.setdefault(N, None)
        if full is None: full = times[N] = acc(np.arange(N) / 30, 'SCALAR'); times[-N] = acc(np.array([0, (N - 1) / 30]), 'SCALAR')
        S, H = [], []
        def ch(node, p, a, typ):
            still = np.abs(a - a[0]).max() < 1e-5; a = a[[0, -1]] if still else a; S.append(dict(input=times[-N] if still else full, output=acc(a, typ), interpolation='LINEAR')); H.append(dict(sampler=len(S) - 1, target=dict(node=idx[node], path=p)))
        ch('hips', 'translation', T, 'VEC3')
        for b in KEYED: ch(b, 'rotation', Q[b][:, [1, 2, 3, 0]], 'VEC4')
        J['animations'].append(dict(name=n, samplers=S, channels=H))
    while len(bin_) % 4: bin_.append(0)
    J['buffers'][0]['byteLength'] = len(bin_); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_))
    print(f'[export] {path} {os.path.getsize(path) / 1e6:.2f} MB, {len(baked)} clips'); meta = {}
    for n in baked:
        c = CLIPS[n]; meta[n] = dict(duration=round(c['dur'], 4), loop=c['loop'], speed=c['speed'], events=c['events']); r = c['root'] or c.get('path')
        if r:                                                              # displacement of the root the clip was made for: [t, forward m, up m, yaw left deg]
            rows = []
            for i in range(c['n'] + 1): q = (tuple(r(i / 30)) + (0, 0))[:4]; rows.append([round(i / 30, 4), round(q[0], 4), round(q[1], 4), round(q[2], 2)])
            meta[n]['root'] = rows
    json.dump(meta, open(os.path.join(C.MODELS, 'anims.json'), 'w'), separators=(',', ':')); print('[json] anims.json')


# ------------------------------------------------------------------ pictures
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
ARMED = ('c_', 'attack', 'heavy', 'block', 'parry', 'dodge', 'hit', 'death', 'stagger', 'e_', 'finisher', 'taunt')
def in_hand(name, t):
    if name == 'draw': return t >= .28
    if name == 'sheathe': return t < 1.06
    if name == 'noto': return t < 2.85
    return name.startswith(ARMED)
COL = dict(robe='a3231d', skin='d9a57c', skin2='c08458', dark='1d1a20', navy='3b5487', navy2='223052', red='6b1a1a', gold='c79a3e', steel='dfe8f0', floor='9fb0c4', wall='8a7a68')


CU = {}
def colours(me, lo, f):
    """per triangle corner: vertex colour and uv"""
    a = me.color_attributes[0]; c = np.empty(len(a.data) * 4); a.data.foreach_get('color', c); c = c.reshape(-1, 4)[lo if a.domain == 'CORNER' else f.ravel()]; u = np.zeros(len(me.loops) * 2); me.uv_layers and me.uv_layers[0].data.foreach_get('uv', u); return a.name, c, me.uv_layers[0].name if me.uv_layers else 'UVMap', u.reshape(-1, 2)[lo]
def load_body(name):
    """skinned meshes of a finished character as numpy arrays: [(material colour, vertices, faces, [bones], weights)]"""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(C.MODELS, name + '.glb')); new = [o for o in bpy.data.objects if o not in before]; out = []; kat = []
    for o in new:
        if o.type != 'MESH' or o.name.startswith(('hat', 'Icosphere')): continue
        me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); mw = A(o.matrix_world); v = v @ mw[:3, :3].T + mw[:3, 3]; f = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); lo = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('loops', lo); CU[o.name] = colours(me, lo, f); mi = np.empty(len(me.loop_triangles), 'i4'); me.loop_triangles.foreach_get('material_index', mi)
        if not o.vertex_groups or any(p.name.startswith('katana') for p in (o, o.parent) if p): kat.append((o, v, f, mi)); continue
        gs = [g.name for g in o.vertex_groups]; W = np.zeros((len(v), len(gs)))
        for i, x in enumerate(me.vertices):
            for g in x.groups: W[i, g.group] = g.weight
        W /= np.maximum(W.sum(1, keepdims=True), 1e-6); out.append((o, v, f, mi, gs, W))
    for o in new: o.hide_render = True
    return out, kat


def sheet(names, nf, body, el):
    C.reset(); bodies = load_body(body) if body != 'proxy' else None; parts = proxy_parts(); kat = katana(); mats = {}
    def material(n, m=None):
        if m: return m
        if n not in mats: x = bpy.data.materials.new('s_' + n); x.use_nodes = True; b = next(q for q in x.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*C.lin(COL[n]), 1); b.inputs['Roughness'].default_value = .4 if n == 'steel' else .8; mats[n] = x
        return mats[n]
    def obj(name, V, Fa, M, mat):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in V], [], [tuple(x) for x in Fa]); slots = []
        for m in M:
            if m not in slots: slots.append(m); me.materials.append(mat(m))
        me.polygons.foreach_set('material_index', [slots.index(m) for m in M]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    if bodies: C.textured_preview()
    for name in names:
        c = CLIPS[name]; name in AUTO and K.autopoles(name); made = []; tall = name.startswith(('climb', 'hang', 'mantle', 'drop')); dx = float(opt('--dx', 1.9 if name.startswith(('attack', 'heavy', 'e_', 'finisher', 'swim', 'death', 'dodge', 'draw', 'sheathe', 'c_', 'stagger', 'taunt', 'noto', 'roll', 'vault', 'mantle')) else 1.35)); zoom = opt('--range'); t0, t1 = (float(x) for x in zoom.split('-')) if zoom else (0., c['dur']); H = 2.75 if tall else 2.45
        if name.startswith(('attack', 'heavy', 'e_', 'hang', 'climb_j', 'drop')): H = 2.75
        close = float(opt('--close', 0)); az0 = 215 if tall else 38
        if close: dx = .95
        for row, (az, _) in enumerate(((float(opt('--az', az0)), 0), (90, 0))):
            Rv = K.Rz(math.radians(-az)); V, Fa, M, CC, UU = [], [], [], [], []; cnt = 0
            for i in range(nf):
                t = t0 + (t1 - t0) * (i / nf if c['loop'] and not zoom else i / (nf - 1)); sol = K.solve(K.pose_at(name, t)); off = A([(i - (nf - 1) / 2) * dx, 0, -row * H]) if not close else A([(i + row * nf - (2 * nf - 1) / 2) * dx, 0, 0]); hand = in_hand(name, t); wr, wh = sol['weapon_R'] if hand else sol['saya']; wb = 'weapon_R' if hand else 'saya'; WM = wr @ REST[wb]; wo = wh + (0 if hand else WM[:, 1] * K.GRIP_IN_SAYA)
                r = (c['root'](t) if c['root'] else (0, 0)); ctr = A([0, 0, 0.])
                def put(v, f, m):
                    nonlocal cnt; v = (v - ctr) @ Rv.T + off; V.append(v); Fa.extend([tuple(int(k) + cnt for k in q) for q in f]); M.extend(m if isinstance(m, list) else [m] * len(f)); cnt += len(v); s_ = CU.get(m[0][0]) if isinstance(m, list) else None; k3 = sum(len(q) for q in f); CC.append(s_[1] if s_ else np.ones((k3, 4))); UU.append(s_[3] if s_ else np.zeros((k3, 2)))
                if bodies:
                    for o, v, f, mi, gs, W in bodies[0]:
                        x = np.zeros_like(v)
                        for g, b in enumerate(gs):
                            if b in sol: R, h = sol[b]; x += W[:, g:g + 1] * ((v - HEAD[b]) @ R.T + h)
                        put(x, f, [(o.name, int(k)) for k in mi])
                    for o, v, f, mi in bodies[1]: mw = A(o.matrix_world); put((v @ mw[:3, :3] if False else katana_local(o, v)) @ WM.T + wo, f, [(o.name, int(k)) for k in mi])
                else:
                    for m, b, v, f in parts: R, h = sol[b]; put((v - HEAD[b]) @ R.T + h, f, m)
                    for m, v, f in kat: put(v @ WM.T + wo, f, m)
                q = .62; put(A([(-q, -q, -.004), (q, -q, -.004), (q, q, -.004), (-q, q, -.004)]), [(0, 1, 2, 3)], 'floor') if not tall and not name.startswith('swim') else None
                if tall:
                    yy = -(K.HEAD['root'][1] + .42) + r[0]; z0 = -r[1]; top = 1.95 - r[1] if name[0] in 'hmd' else 2.9; yy = -.42 + r[0]; z0 = -.1 - r[1]; put(A([(-.55, yy, z0), (.55, yy, z0), (.55, yy, top), (-.55, yy, top), (-.55, yy - .8, top), (.55, yy - .8, top)]), [(0, 1, 2, 3), (3, 2, 5, 4)], 'wall')
                if name == 'vault': yy = -.70 + r[0]; put(A([(-.8, yy, 0), (.8, yy, 0), (.8, yy, .90), (-.8, yy, .90), (-.8, yy - .55, .90), (.8, yy - .55, .90), (.8, yy - .55, 0), (-.8, yy - .55, 0)]), [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)], 'wall')
            made.append(obj(f'row{row}', np.concatenate(V), Fa, M, lambda m: material(m) if isinstance(m, str) else (bpy.data.objects[m[0]].data.materials[m[1]])))
            if bodies: me = made[-1].data; q = next(iter(CU.values())); me.color_attributes.new(q[0], 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.concatenate(CC).ravel()); me.uv_layers.new(name=q[2]).data.foreach_set('uv', np.concatenate(UU).ravel()); me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
        sc = bpy.context.scene; W = nf * dx; HH = H * 2; px = min(1500, int(190 * nf)); cam = bpy.data.objects.get('_cam') or bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam'))
        if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(W, HH); e = math.radians(el); cz = -H / 2 + (1.0 if not tall else 1.1) + (.12 if H > 2.6 else 0); cam.location = (0, -20 * math.cos(e), cz + 20 * math.sin(e)); cam.rotation_euler = (math.pi / 2 - e, 0, 0); sc.camera = cam
        if close: W = 2 * nf * dx; HH = .95; px = int(opt('--px', 1500)); cam.data.ortho_scale = W; cam.location = (0, -20 * math.cos(e), close + 20 * math.sin(e))
        s = bpy.data.objects.get('_sun') or bpy.data.objects.new('_sun', bpy.data.lights.new('_sun', 'SUN'))
        if s.name not in sc.collection.objects: sc.collection.objects.link(s)
        s.data.energy = 3.4; s.rotation_euler = (math.radians(42), 0, math.radians(-28)); s.data.angle = .1; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*C.lin('9fb8d4'), 1); bg.inputs[1].default_value = .8
        sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = px; sc.render.resolution_y = int(px * HH / W); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; d = os.path.join(C.ROOT, 'docs', 'shots'); os.makedirs(d, exist_ok=True); sc.render.filepath = os.path.join(d, f'anim_{name}.jpg'); bpy.ops.render.render(write_still=True); print('[sheet]', name)
        for o in made: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def katana_local(o, v):
    """vertices of the katana in its own node space, glTF axes (+Y blade)"""
    n = o
    while n.parent and not n.name.startswith('katana'): n = n.parent
    m = A(n.matrix_world.inverted()); l = v @ m[:3, :3].T + m[:3, 3]; return np.stack([l[:, 0], l[:, 2], -l[:, 1]], 1)


if __name__ == '__main__':
    if '--sheet' in argv: K.save_memo(); sheet([x for x in opt('--sheet').split(',')], int(opt('--frames', 8)), opt('--body', 'proxy'), float(opt('--el', 6))); K.save_memo(); sys.stdout.flush(); os._exit(0)
    missing = [n for n in WANT if n not in CLIPS]; assert not missing, missing; only = [a for a in argv[argv.index('--check') + 1:]] if '--check' in argv else None; baked = {}
    for n in only or list(CLIPS):
        sols, Q, T = bake(n); r = check(n, sols, Q, T); print(f'[clip] {n:12s} {CLIPS[n]["dur"]:.3f}s', ' | '.join(r)); baked[n] = (Q, T)
    K.save_memo()
    if only is None:                                                       # built aside; --out DIR leaves it there, else both files are moved in place
        import tempfile, shutil; live = C.MODELS; C.MODELS = opt('--out') or tempfile.mkdtemp(); write(baked)
        if not opt('--out'):
            for x in ('glb', 'json'): shutil.copy(os.path.join(C.MODELS, f'anims.{x}'), os.path.join(live, f'.anims.{x}.new')); os.replace(os.path.join(live, f'.anims.{x}.new'), os.path.join(live, f'anims.{x}'))
