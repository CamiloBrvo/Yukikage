"""COPY of blender/anim_kit.py (pass 2, 23 December) used by blender/anims_combat.py, so that the fight clips stay reproducible while anim_kit.py evolves. New here: ease(), RIB, `free` per clip, arm_costs for every candidate at once.
Procedural animation toolkit for blender/anims.py: pose = dict of channels, solved into bone rotations of blender/rig.py.
AUTHOR SPACE used by every clip: (left, forward, up) in metres, root at the origin, angles in degrees.
Rotations are triples (pitch, yaw, roll): + pitch leans forward, + yaw turns left, + roll leans to the left.
Channels of a pose (see STAND):
  hp hips offset from rest | hr hips rotation | sp spine rotation relative to the hips, shared by spine1 spine2 chest | hd head rotation relative to the ROOT (the gaze stays stable)
  fl fr foot = (left, forward, up, yaw, pitch, toe, roll) of the sole under the ankle. + pitch lifts the heel about the ball, - lifts the toes about the heel | kl kr knee outward (deg)
  cl cr clavicle (raise, forward)
  al ar arm by angles relative to the chest = (swing forward, abduction, humerus twist inwards, elbow flexion, pronation, wrist flexion, wrist deviation)
  lp lq le lw / rp rq re rw hand by IK: palm position, orientation (quaternion made by grip()), elbow pole in chest space, weight 0..1
  ls rs 0..1 the hand holds a round handle: the grip may lie across the palm (up to SLACK degrees) so that the wrist stays straight; for the right hand the bone weapon_R carries the difference
  two 0..1 left hand on the katana grip | gl gr finger curl 0..1 | by body yaw applied on top of everything but the feet (rarely used)"""
import math, os, pickle, hashlib, tempfile
import numpy as np
import rig

A = np.array; PI = math.pi
def F(v): return A([v[0], -v[1], v[2]], float)                       # author <-> blender
def unit(v): v = A(v, float); return v / (np.linalg.norm(v) + 1e-12)
def Rx(a): c, s = math.cos(a), math.sin(a); return A([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return A([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return A([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(p, y=0., r=0.): p, y, r = math.radians(p), math.radians(y), math.radians(r); return Rz(y) @ Rx(p) @ Ry(r)
def euler_of(M):
    """inverse of eul: (pitch, yaw, roll)"""
    return tuple(math.degrees(x) for x in (math.asin(max(-1, min(1, M[2, 1]))), math.atan2(-M[0, 1], M[1, 1]), math.atan2(-M[2, 0], M[2, 2])))
def axis(v, deg):
    x, y, z = unit(v); a = math.radians(deg); K = A([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def m2q(m):
    """matrix -> quaternion (w, x, y, z)"""
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0: s = math.sqrt(t + 1) * 2; q = (s / 4, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s)
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]: s = math.sqrt(max(1e-12, 1 + m[0, 0] - m[1, 1] - m[2, 2])) * 2; q = ((m[2, 1] - m[1, 2]) / s, s / 4, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s)
    elif m[1, 1] > m[2, 2]: s = math.sqrt(max(1e-12, 1 + m[1, 1] - m[0, 0] - m[2, 2])) * 2; q = ((m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, s / 4, (m[1, 2] + m[2, 1]) / s)
    else: s = math.sqrt(max(1e-12, 1 + m[2, 2] - m[0, 0] - m[1, 1])) * 2; q = ((m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, s / 4)
    return unit(q)
def q2m(q):
    w, x, y, z = unit(q); return A([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def slerp(a, b, t):
    """between two rotation matrices"""
    if t <= 0: return a
    if t >= 1: return b
    p, q = m2q(a), m2q(b); d = float(p @ q)
    if d < 0: q, d = -q, -d
    if d > .9995: return q2m(p + (q - p) * t)
    o = math.acos(d); return q2m((p * math.sin((1 - t) * o) + q * math.sin(t * o)) / math.sin(o))
def angle(R): return math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2))))
def frame(y, z): y = unit(y); z = unit(A(z) - y * (y @ A(z))); return np.stack([np.cross(y, z), y, z], 1)

# ------------------------------------------------------------------ the rig as numbers
B = rig.bones(); ORDER = list(B); HEAD = {n: A(b[0], float) for n, b in B.items()}; TAIL = {n: A(b[1], float) for n, b in B.items()}; PAR = {n: b[2] for n, b in B.items()}
REST = {n: frame(TAIL[n] - HEAD[n], A(b[3], float)) for n, b in B.items()}             # bone axes at rest
SIDES = (('L', 1.), ('R', -1.)); KEYED = [n for n in ORDER if n not in rig.SECONDARY and n not in ('root', 'saya')]
PALM = {'R': HEAD['weapon_R'], 'L': HEAD['weapon_R'] * [-1, 1, 1]}
GRIP_REST = {'R': frame((0, -1, 0), (-rig.S, 0, -rig.S)), 'L': frame((0, -1, 0), (rig.S, 0, -rig.S))}      # thumb side = +Y, fingers = +Z
def hinge(a, b, c): return unit(np.cross(HEAD[b] - HEAD[a], HEAD[c] - HEAD[b]))
NARM = {s: hinge('upperarm_' + s, 'forearm_' + s, 'hand_' + s) for s, _ in SIDES}; NLEG = {s: hinge('thigh_' + s, 'shin_' + s, 'foot_' + s) for s, _ in SIDES}
BEND0 = {s: angle_ for s, angle_ in ((s, math.degrees(math.acos(unit(HEAD[f'forearm_{s}'] - HEAD[f'upperarm_{s}']) @ unit(HEAD[f'hand_{s}'] - HEAD[f'forearm_{s}'])))) for s, _ in SIDES)}
BALL, HEEL = A([.006, -.127, .022]), A([0, .055, 0])
SAYA_R, SAYA_P = REST['saya'], HEAD['saya']; GRIP_IN_SAYA = -.115; LEFT_GRIP = -.112     # the handle ends at -.14: the two fists nearly touch


def grip(side, thumb, fingers):
    """orientation of a hand from the direction of its thumb side (= the blade for a held sword) and of its knuckles (= the cutting edge)"""
    return tuple(m2q(frame(F(thumb), F(fingers)) @ GRIP_REST[side].T))
def sword(pos, blade, edge):
    """channels of the right hand holding the katana: grip centre, blade direction, edge direction"""
    return dict(rp=tuple(pos), rq=grip('R', blade, edge), rw=1., rs=1.)
def sheathed(pull=0., hp=(0, 0, 0), hr=(0, 0, 0), roll=0.):
    """right hand on the grip of the katana inside the scabbard, drawn by `pull` metres along the scabbard and turned by `roll` degrees (edge from up to outwards, as iaido does with the scabbard), for a given pose of the hips"""
    H = eul(*hr); P = HEAD['hips'] + F(hp); o = P + H @ (SAYA_P - HEAD['hips'] + SAYA_R[:, 1] * (GRIP_IN_SAYA - pull)); return dict(rp=tuple(F(o)), rq=tuple(m2q(H @ axis(SAYA_R[:, 1], roll) @ SAYA_R @ GRIP_REST['R'].T)), rw=1., rs=1.)
def on_saya(hp=(0, 0, 0), hr=(0, 0, 0), back=.06):
    """left hand around the mouth of the scabbard"""
    H = eul(*hr); P = HEAD['hips'] + F(hp); o = P + H @ (SAYA_P - HEAD['hips'] + SAYA_R[:, 1] * back + A([.02, 0, -.0])); t = H @ -SAYA_R[:, 1]; f = H @ unit(A([-.55, .0, -.8])); return dict(lp=tuple(F(o)), lq=tuple(m2q(frame(t, f) @ GRIP_REST['L'].T)), lw=1., ls=1., le=(.7, -.75, .1))


STAND = dict(hp=(0, 0, -.012), hr=(0, 0, 0), sp=(0, 0, 0), hd=(0, 0, 0), fl=(.112, .02, 0, 10, 0, 0, 0), fr=(-.112, -.02, 0, -12, 0, 0, 0), kl=(0,), kr=(0,), cl=(0, 0), cr=(0, 0),
             al=(4, 13, 8, 16, 8, 8, 0), ar=(4, 13, 8, 16, 8, 8, 0), lp=(.3, .1, .9), lq=(1, 0, 0, 0), le=(.45, -.5, -.75), lw=(0,), rp=(-.3, .1, .9), rq=(1, 0, 0, 0), re=(-.45, -.5, -.75), rw=(0,), two=(0,), ls=(0,), rs=(0,), gl=(.3,), gr=(.3,))
QUATS = ('lq', 'rq')
def carry(p, base):
    """moves the hands with the hips: for poses written by displacing `base`"""
    d = [a - b for a, b in zip(p['hp'], base['hp'])]; return P(p, **{k: tuple(a + b for a, b in zip(p[k], d)) for k in ('rp', 'lp')})
def P(base, **kw):
    d = dict(base)
    for k, v in kw.items(): assert k in STAND, k; d[k] = tuple(v) if isinstance(v, (tuple, list, np.ndarray)) else (v,)
    return d
def add(base, **kw):
    """adds to channels"""
    d = dict(base)
    for k, v in kw.items(): v = v if isinstance(v, (tuple, list, np.ndarray)) else (v,); d[k] = tuple(a + b for a, b in zip(d[k], v))
    return d
def mix(a, b, t): return {k: tuple(m2q(slerp(q2m(a[k]), q2m(b[k]), t))) if k in QUATS else tuple(x + (y - x) * t for x, y in zip(a[k], b[k])) for k in STAND}
def mirror(p):
    d = {}
    for k, v in p.items():
        s = {'l': 'r', 'r': 'l'}; k2 = k
        if k in ('fl', 'fr', 'kl', 'kr', 'cl', 'cr', 'al', 'ar', 'gl', 'gr'): k2 = k[0] + s[k[1]]
        elif k in ('lp', 'lq', 'le', 'lw', 'ls', 'rp', 'rq', 're', 'rw', 'rs'): k2 = s[k[0]] + k[1]
        if k in ('hp', 'lp', 'rp', 'le', 're'): v = (-v[0], v[1], v[2])
        elif k in ('hr', 'sp', 'hd'): v = (v[0], -v[1], -v[2])
        elif k in ('fl', 'fr'): v = (-v[0], v[1], v[2], -v[3], v[4], v[5], -v[6])
        elif k in QUATS: v = (v[0], v[1], -v[2], -v[3])
        d[k2] = v
    return d


# ------------------------------------------------------------------ curves
def sm(a, b, x): x = min(1., max(0., (x - a) / (b - a + 1e-12))); return x * x * (3 - 2 * x)
def sm5(a, b, x): x = min(1., max(0., (x - a) / (b - a + 1e-12))); return x * x * x * (x * (6 * x - 15) + 10)
def eout(a, b, x, k=3.): x = min(1., max(0., (x - a) / (b - a))); return 1 - (1 - x) ** k
def ein(a, b, x, k=2.): x = min(1., max(0., (x - a) / (b - a))); return x ** k
def bump(x, c, w): return 1 - sm(0, 1, abs(x - c) / w)
def pbump(u, c, w): return bump(((u - c + .5) % 1) - .5, 0, w)
def plateau(x, a, b, e): return sm(a, a + e, x) * (1 - sm(b - e, b, x))
def sn(u, k=1, p=0.): return math.sin(2 * PI * k * (u - p))
def cs(u, k=1, p=0.): return math.cos(2 * PI * k * (u - p))
def spline(T, Y, t, loop=None):
    """monotone cubic through keys (no overshoot); periodic when loop = period"""
    T = list(T); Y = [A(y, float) for y in Y]
    if loop: T = [T[-1] - loop] + T + [T[0] + loop]; Y = [Y[-1]] + Y + [Y[0]]; t = t % loop
    n = len(T)
    if n == 1 or t <= T[0]: return Y[0]
    if t >= T[-1]: return Y[-1]
    i = max(j for j in range(n - 1) if T[j] <= t); d = lambda j: (Y[j + 1] - Y[j]) / (T[j + 1] - T[j])
    def tan(j):
        if j == 0 or j == n - 1: return (d(0) if j == 0 else d(n - 2)) * (1. if loop else 0.)
        a, b, h0, h1 = d(j - 1), d(j), T[j] - T[j - 1], T[j + 1] - T[j]; w1, w2 = 2 * h1 + h0, h1 + 2 * h0; ok = a * b > 0
        return np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
    h = T[i + 1] - T[i]; s = (t - T[i]) / h; m0, m1 = tan(i), tan(i + 1); s2, s3 = s * s, s * s * s
    return (2 * s3 - 3 * s2 + 1) * Y[i] + (s3 - 2 * s2 + s) * h * m0 + (3 * s2 - 2 * s3) * Y[i + 1] + (s3 - s2) * h * m1
def curve(K, t, loop=None): return spline([k[0] for k in K], [np.atleast_1d(k[1]) for k in K], t, loop)[0]


class Keys:
    """key poses [(time, pose)] blended with splines; lag = {channel: seconds} delays channels for overlapping action"""
    def __init__(self, keys, loop=None, lag=None):
        self.T = [k[0] for k in keys]; self.K = [k[1] for k in keys]; self.loop = loop; self.lag = lag or {}; self.C = {}
        for c in STAND:
            v = [A(p[c], float) for p in self.K]
            if c in QUATS:
                v = [unit(x) for x in v]
                for i in range(1, len(v)):
                    if v[i] @ v[i - 1] < 0: v[i] = -v[i]
            self.C[c] = v
    def __call__(self, t):
        p = {c: tuple(spline(self.T, v, t - self.lag.get(c, 0.), self.loop)) for c, v in self.C.items()}
        if not self.loop:                                                  # a foot leaves the ground before it travels and stops before it lands: it never slides between two keys
            i = max(0, min(len(self.T) - 2, sum(x <= t for x in self.T) - 1)); s = (t - self.T[i]) / (self.T[i + 1] - self.T[i])
            for c in ('fl', 'fr'):
                a, b = self.C[c][i], self.C[c][i + 1]; d = math.hypot(a[0] - b[0], a[1] - b[1]); dy = abs(a[3] - b[3]); ga, gb = a[2] < .008, b[2] < .008
                if not 0 < s < 1 or (d < .012 and dy < 6) or not (ga or gb) or max(a[4], b[4]) > 90: continue
                g = sm5(.16, .86, s) if ga and gb else max(0., (s - .16) / .84) ** 1.7 if ga else 1 - max(0., (.86 - s) / .86) ** 1.7; f = p[c]; h = .014 + .20 * min(d, .25) + .0004 * dy; up = min(1., s / .16) if ga else 1.; dn = min(1., (1 - s) / .14) if gb else 1.; w = up * dn * (3 - 2 * up * dn) * up * dn; k = (4 * s * (1 - s)) ** .7 * h * (1. if ga and gb else .35)
                p[c] = (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, max(f[2], a[2] + (b[2] - a[2]) * s) + max(k, .010 * w), a[3] + (b[3] - a[3]) * g, f[4] + (min(16, 60 * d) * 4 * s * (1 - s) if ga and gb and f[4] < 30 else 0), *f[5:])
        return p


# ------------------------------------------------------------------ solver
class Report(dict):
    def note(self, clip, what, v, t):
        k = (clip, what)
        if v > self.get(k, (0, 0))[0]: self[k] = (round(float(v), 3), round(t, 3))
REP = Report()


def two_bone(S, W, la, lb, pole):
    """returns the middle joint and how far the target was out of reach"""
    v = W - S; dist = np.linalg.norm(v); mx = (la + lb) * .9985; soft = mx * .97
    d = dist if dist < soft else soft + (mx - soft) * (1 - math.exp(-(dist - soft) / (mx - soft))); d = max(d, abs(la - lb) + .02); u = v / max(dist, 1e-6)
    pole = pole - u * (pole @ u); pole = unit(pole); a = (la * la - lb * lb + d * d) / (2 * d); h = math.sqrt(max(0., la * la - a * a)); return S + u * a + pole * h, S + u * d, dist - d


def arm_ik(s, S0, wr, tq, pole):
    """upper arm and forearm rotations for a wrist target; twist and bend left to the wrist"""
    ua, fa, ha = 'upperarm_' + s, 'forearm_' + s, 'hand_' + s; fd = unit(HEAD[ha] - HEAD[fa]); e, w2, miss = two_bone(S0, wr, np.linalg.norm(HEAD[fa] - HEAD[ua]), np.linalg.norm(HEAD[ha] - HEAD[fa]), pole)
    n = unit(np.cross(e - S0, w2 - e)); Iu = frame(e - S0, n) @ frame(HEAD[fa] - HEAD[ua], NARM[s]).T; If = frame(w2 - e, n) @ frame(HEAD[ha] - HEAD[fa], NARM[s]).T
    D = If.T @ tq; q = m2q(D); tws = 2 * math.degrees(math.atan2(q[1:] @ fd, q[0])); tws = (tws + 180) % 360 - 180; sw = axis(fd, tws).T @ D; return Iu, If, miss, tws, angle(sw), e, sw       # pronation is shared by the forearm, the rest is the wrist


SLACK = {'n': (30., 24.), 'h': 30.}                                         # how far a handle may lie across the palm / roll inside the fist
def rotvec(M):
    q = m2q(M); q = -q if q[0] < 0 else q; n = np.linalg.norm(q[1:]); return q[1:] / max(n, 1e-9) * math.degrees(2 * math.atan2(n, q[0]))
def slack(s, sw):
    """part of a wrist bend that a hand closed on a handle does not need"""
    G = GRIP_REST[s]; v = rotvec(sw); a, b = float(v @ G[:, 0]), float(v @ G[:, 1]); m = SLACK['n'][0 if a * (1 if s == 'R' else -1) > 0 else 1]; w = G[:, 0] * m * math.tanh(a / m) + G[:, 1] * SLACK['h'] * math.tanh(b / SLACK['h']); n = np.linalg.norm(w); return axis(w, n) if n > 1e-6 else np.eye(3)
WRIST = (50., 66.); PLAY = 16.                                             # soft limit of a wrist; how much more a handle turns inside the fist when the wrist is at its limit, so that the blade keeps its line
def soft_wrist(a): lo, hi = WRIST; return a if a < lo else lo + (hi - lo) * (1 - math.exp(-(a - lo) / (hi - lo)))
def turn(M, most=None, k=1.):
    """rotation M reduced to k of its angle, at most `most` degrees"""
    v = rotvec(M); n = np.linalg.norm(v); return np.eye(3) if n < 1e-6 else axis(v, min(n * k, 999. if most is None else most))
def held(s, S0, tp, tq, pole, k):
    """arm for a palm at tp holding something of orientation tq; k: how much of a handle it holds. Returns the arm (its wrist bend before the limit), the hand, the rotation of the handle inside the hand and what is left over (deg).
    The palm stays at tp whatever the wrist can do"""
    S = np.eye(3); ha = 'hand_' + s; fd = unit(HEAD[ha] - HEAD['forearm_' + s]); wr = tp - tq @ (PALM[s] - HEAD[ha])
    for i in range(6):
        r = arm_ik(s, S0, wr, tq @ S.T, pole)
        if k > 0 and i < 5: S = turn(turn(slack(s, r[6] @ S), None, k) @ S.T, None, .75) @ S; r = arm_ik(s, S0, wr, tq @ S.T, pole)
        M = turn(r[6], soft_wrist(r[4])); th = r[1] @ axis(fd, r[3]) @ M; w2 = tp - th @ (PALM[s] - HEAD[ha])
        if np.linalg.norm(w2 - wr) < 2e-4 and i > 1: break
        wr = wr + (w2 - wr) * .8
    E = M.T @ r[6]; off = r[4] - soft_wrist(r[4]); return r, th, turn(E, PLAY * min(1, k)) @ S, max(0., off - PLAY * min(1, k))


_DIRS = [unit((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) for b in (-1.35, -.95, -.55, -.15, .25, .6) for a in np.linspace(0, 2 * PI, 14, endpoint=False)]
_DA = np.array(_DIRS); _MEMO = {}; _MF = os.path.join(tempfile.gettempdir(), 'yukikage_anim_combat_fit.pickle')
try:
    with open(_MF, 'rb') as _f: _MEMO = pickle.load(_f)
except Exception: pass
_SRC = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()
def fit(p, prev=None, roll=0., free=1.):
    """_fit remembered between runs (the search takes about .1 s per pose)"""
    k = hashlib.md5(repr((_SRC, RIB[0], sorted((a, tuple(float(x) for x in b)) for a, b in p.items()), prev and (tuple(map(float, prev['le'])), tuple(map(float, prev['re']))), roll, free)).encode()).hexdigest()
    if k not in _MEMO: _MEMO[k] = _fit(p, prev, roll, free); _MEMO['new'] = 1
    return _MEMO[k]
def save_memo():
    """keeps what other runs have found meanwhile"""
    if _MEMO.pop('new', 0):
        try:
            with open(_MF, 'rb') as f: _MEMO.update({k: v for k, v in pickle.load(f).items() if k not in _MEMO})
        except Exception: pass
        t = f'{_MF}.{os.getpid()}'
        with open(t, 'wb') as f: pickle.dump(_MEMO, f)
        os.replace(t, _MF)

def qmul(a, b): w, x, y, z = (a[..., i] for i in range(4)); p, q, r, s = (b[..., i] for i in range(4)); return np.stack([w * p - x * q - y * r - z * s, w * q + x * p + y * s - z * r, w * r - x * s + y * p + z * q, w * s + x * r - y * q + z * p], -1)
def loosened(s, D, tw, fd):
    """slack() for many wrists: angle (rad) that is left to the wrist once the handle has settled in the fist"""
    q = np.array([m2q(m) for m in D]); t = np.concatenate([np.cos(tw / 2)[:, None], -np.sin(tw / 2)[:, None] * fd], 1); q = qmul(t, q); q = q * np.where(q[:, :1] < 0, -1, 1); n = np.linalg.norm(q[:, 1:], axis=1); v = q[:, 1:] / np.maximum(n, 1e-9)[:, None] * np.degrees(2 * np.arctan2(n, q[:, 0]))[:, None]; G = GRIP_REST[s]; a, b = v @ G[:, 0], v @ G[:, 1]; m = np.where(a * (1 if s == 'R' else -1) > 0, *SLACK['n'])
    w = np.outer(m * np.tanh(a / m), G[:, 0]) + np.outer(SLACK['h'] * np.tanh(b / SLACK['h']), G[:, 1]); n = np.radians(np.linalg.norm(w, axis=1)); u = w / np.maximum(np.linalg.norm(w, axis=1), 1e-9)[:, None]; c = np.concatenate([np.cos(n / 2)[:, None], -np.sin(n / 2)[:, None] * u], 1); r = qmul(q, c); return 2 * np.arccos(np.clip(np.abs(r[:, 0]), 0, 1))
RIB = [0.]                                                                      # weight of 'the upper arm does not enter the ribs', chosen clip by clip (slow clips afford more than fast ones)
def arm_costs(p, sol, s, want, free=1., b0=42, t0=60, k0=1., turns=False):
    """discomfort of every candidate elbow direction for one arm"""
    k = s.lower(); m = 1 if s == 'L' else -1; C, cp = sol['chest']; S0 = sol['upperarm_' + s][1]; hR = q2m(p[k + 'q']); hP = F(p[k + 'p']) - hR @ (PALM[s] - HEAD['hand_' + s]); out = np.full(len(_DIRS), 1e4)
    if s == 'L' and p['two'][0] > .5: W = sol['weapon_R'][0] @ GRIP_REST['R']; hR = W @ GRIP_REST['L'].T; hP = sol['weapon_R'][1] + W[:, 1] * LEFT_GRIP - hR @ (PALM['L'] - HEAD['hand_L'])
    ua, fa, ha = 'upperarm_' + s, 'forearm_' + s, 'hand_' + s; la, lb = np.linalg.norm(HEAD[fa] - HEAD[ua]), np.linalg.norm(HEAD[ha] - HEAD[fa]); fd = (HEAD[ha] - HEAD[fa]) / lb; X = _DA @ np.diag([1, -1, 1]) @ C.T      # every candidate at once
    v = hP - S0; dist = np.linalg.norm(v); mx = (la + lb) * .9985; soft = mx * .97; d = dist if dist < soft else soft + (mx - soft) * (1 - math.exp(-(dist - soft) / (mx - soft))); d = max(d, abs(la - lb) + .02); u = v / max(dist, 1e-6)
    X = X - np.outer(X @ u, u); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-12; a = (la * la - lb * lb + d * d) / (2 * d); h = math.sqrt(max(0., la * la - a * a)); e = S0 + u * a + X * h; y = S0 + u * d - e; y /= np.linalg.norm(y, axis=1, keepdims=True); z = np.cross(e - S0, y); z /= np.linalg.norm(z, axis=1, keepdims=True) + 1e-12
    If = np.stack([np.cross(y, z), y, z], 2) @ frame(HEAD[ha] - HEAD[fa], NARM[s]).T; D = np.transpose(If, (0, 2, 1)) @ hR; sw = np.degrees(np.arccos(np.clip((D @ fd) @ fd, -1, 1))); ax = np.stack([D[:, 2, 1] - D[:, 1, 2], D[:, 0, 2] - D[:, 2, 0], D[:, 1, 0] - D[:, 0, 1]], 1); tw = np.degrees(2 * np.arctan2(ax @ fd, 1 + np.trace(D, axis1=1, axis2=2))); tw = (tw + 180) % 360 - 180
    if s == 'L' and p['two'][0] > .5 or p[k + 's'][0] > .5: sw = np.degrees(loosened(s, D, np.radians(tw), fd))      # a handle lies across the palm as it likes
    out = k0 * np.maximum(0, sw - b0) ** 1.5 + k0 * np.maximum(0, np.abs(tw) - t0) ** 1.5 + 30 * np.maximum(0, np.abs(tw) - 95) + 26 * free * (1 - _DA @ want) + 4000 * max(0, dist - d - .004)
    for x in (e, (e + hP) / 2, np.broadcast_to(hP, e.shape)): l = (x - cp) @ C; out = out + 500 * np.maximum(0, 1 - np.hypot(l[:, 0] / .165, l[:, 1] / .145)) * (l[:, 2] < .16)
    for x, g in ((S0 * .4 + e * .6, RIB[0]), (e, RIB[0] * .6), ((e + hP) / 2, RIB[0] * .5)): l = (x - cp) @ C; out = out + g * np.maximum(0, 1 - np.hypot(l[:, 0] / .150, l[:, 1] / .130)) * (l[:, 2] < .16)      # nor through the ribs
    l = (e - S0) @ C; out = out + 60 * np.maximum(0, -m * l[:, 0] - .05) + 420 * np.maximum(0, l[:, 2] + .04)      # neither across the chest nor above the shoulder
    if not turns: return out
    U = np.stack([m2q(C.T @ frame(q - S0, n) @ frame(HEAD[fa] - HEAD[ua], NARM[s]).T) for q, n in zip(e, z)]); return out, U, np.stack([m2q(C.T @ f @ axis(fd, max(-100, min(100, t)) * .6)) for f, t in zip(If, tw)])
def _sides(p): return [s for s in 'RL' if p[s.lower() + 'w'][0] > .5 or (s == 'L' and p['two'][0] > .5)]
def _fit(p, prev=None, roll=0., free=1.):
    """finds the elbow directions (and up to `roll` degrees of roll of the blade) that keep wrists, elbows and ribs comfortable"""
    best = None
    for ro in ((0,) if not roll else (0, -.5 * roll, .5 * roll, -roll, roll)):
        q = dict(p)
        if ro: M = q2m(p['rq']); q['rq'] = tuple(m2q(axis(M @ GRIP_REST['R'][:, 1], ro) @ M))
        sol = solve(q, '_fit'); tot = abs(ro) * .5; got = {}
        for s in _sides(p): k = s.lower() + 'e'; c = arm_costs(q, sol, s, unit(p[k]), free); c = c + (14 * (1 - np.array(_DIRS) @ unit(prev[k])) if prev else 0); i = int(c.argmin()); tot += c[i]; got[k] = tuple(_DIRS[i])
        if best is None or tot < best[0]: best = (tot, q, got)
    return {**best[1], **best[2]}
def ease(p, span=1., steps=(.05, 9., 9.), n=140, seed=3):
    """moves the hands (up to about 8 cm), the blade (18 deg) and the chest (12 deg) of a two-handed key pose a little so that both wrists are comfortable; the edge keeps its direction as far as possible"""
    k = 'ease' + hashlib.md5(repr((_SRC, RIB[0], span, steps, n, sorted((a, tuple(float(x) for x in b)) for a, b in p.items()))).encode()).hexdigest()
    if k in _MEMO: return _MEMO[k]
    M0 = q2m(p['rq']) @ GRIP_REST['R']; r = np.random.default_rng(seed); W = {s: unit(p[s.lower() + 'e']) for s in 'LR'}
    def make(x): y = unit(axis((1, 0, 0), x[3]) @ axis((0, 0, 1), x[4]) @ M0[:, 1]); M = frame(y, M0[:, 2]) ; M = axis(y, x[5]) @ M; return P(p, rp=tuple(A(p['rp']) + x[:3]), rq=tuple(m2q(M @ GRIP_REST['R'].T)), sp=(p['sp'][0], p['sp'][1] + x[6], p['sp'][2]))
    def cost(x):
        q = make(x); sol = solve(q, '_fit'); return sum(arm_costs(q, sol, s, W[s], .3, 72, 78, 2.).min() for s in _sides(q)) + ((x[:3] / .03) ** 2).sum() * 4 + ((x[3:5] / 5) ** 2).sum() * 5 + (x[5] / 7) ** 2 * 6 + (x[6] / 6) ** 2 * 3
    sc = A([.03, .03, .03, 7, 7, 4, 5]) * span; x = np.zeros(7); c = cost(x)
    for i in range(n):
        y = x + r.normal(size=7) * sc * (1 if i < n * .5 else .35) * (r.random(7) < .5); d = cost(y)
        if d < c: x, c = y, d
    _MEMO[k] = make(x); _MEMO['new'] = 1; return _MEMO[k]
JOIN = {('bow_draw', 0): 'bow_idle', ('bow_draw', 1): 'bow_aim', ('bow_shoot', 0): 'bow_aim', ('bow_shoot', 1): 'bow_idle', ('hv_charge_in', 1): 'hv_charge', ('hv_release', 0): 'hv_charge', ('sp_thrust', 0): 'sp_idle', ('sp_thrust', 1): 'sp_idle', ('sp_sweep', 0): 'sp_idle', ('sp_sweep', 1): 'sp_idle', ('club_smash', 0): 'club_idle', ('club_smash', 1): 'club_idle'}      # moves that begin or end on a loop take its elbows
def autopoles(name, lo=4.):
    """elbow directions of a whole clip: cheapest path through the candidates (dynamic programming), then smoothed. The elbows follow the sword and never pop"""
    c = CLIPS[name]; n = c['n']; P_ = [pose_at(name, i / 30) for i in range(n + 1)]; ends = [P_[0], P_[-1]]
    for e in (0, 1):
        if (name, e) in JOIN and not c['loop']:
            o = JOIN[name, e]; 'poles' in CLIPS[o] or autopoles(o); ends[e] = pose_at(o, 0)
    P_ = P_[:-1] * 3 + P_[:1] if c['loop'] else P_; key = hashlib.md5(repr((_SRC, RIB[0], c.get('free', .6), name, [[tuple(round(float(x), 6) for x in v) for v in p.values()] for p in P_ + ends])).encode()).hexdigest()
    if key not in _MEMO:
        _MEMO['new'] = 1; sols = [solve(p, '_fit') for p in P_]; D = np.array(_DIRS); J = 200 * (1 - D @ D.T); res = {}
        for s in 'RL':
            k = s.lower() + 'e'; G = [arm_costs(p, q, s, unit(p[k]), c.get('free', .6), turns=True) if s in _sides(p) else (60 * (1 - D @ unit(p[k])), None, None) for p, q in zip(P_, sols)]; pin = 0 if c['loop'] else 1; G[0] = (G[0][0] + pin * 3000 * (1 - D @ unit(ends[0][k])), *G[0][1:]); G[-1] = (G[-1][0] + pin * 3000 * (1 - D @ unit(ends[1][k])), *G[-1][1:]); T = G[0][0]; B_ = []; ang = lambda a, b: np.degrees(2 * np.arccos(np.clip(np.abs(a @ b.T), 0, 1)))
            for a, b in zip(G, G[1:]): X = T[:, None] + J + (0 if a[1] is None or b[1] is None else .05 * ang(a[1], b[1]) ** 2 + .05 * ang(a[2], b[2]) ** 2); j = X.argmin(0); B_.append(j); T = X[j, range(len(D))] + b[0]
            i = int(T.argmin()); path = [i]
            for j in reversed(B_): i = int(j[i]); path.append(i)
            Y = D[path[::-1]]; w = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2); w /= w.sum(); Y = np.array([(w[:, None] * Y[np.clip(np.arange(i - 4, i + 5), 0, len(Y) - 1)]).sum(0) for i in range(len(Y))]); 
            if pin:                                                       # every clip starts and ends on the elbows its first and last poses were written with, the same ones in every clip
                for j in range(min(5, n // 2)): u = 1 - j / 5; u = u * u * (3 - 2 * u); Y[j] += (unit(ends[0][k]) - Y[j]) * u; Y[n - j] += (unit(ends[1][k]) - Y[n - j]) * u
            Y = Y[n:2 * n + 1] if c['loop'] else Y; Y = np.concatenate([Y[:-1], Y[:1]]) if c['loop'] else Y; res[k] = Y / np.linalg.norm(Y, axis=1, keepdims=True)
        _MEMO[key] = res
    c['poles'] = _MEMO[key]
def fitted(keys, roll=0., free=1.):
    """key list with comfortable arms"""
    out = []
    for t, p in keys: out.append((t, fit(p, out[-1][1] if out else None, roll, free)))
    return out


def solve(p, clip='', t=0.):
    """pose -> {bone: (world rotation relative to rest, head position)} in blender space"""
    R, H = {'root': np.eye(3)}, {'root': np.zeros(3)}
    def fk(n, r): R[n] = r; q = PAR[n]; H[n] = H[q] + R[q] @ (HEAD[n] - HEAD[q])
    H['hips'] = HEAD['hips'] + F(p['hp']); R['hips'] = eul(*p['hr'])
    r = R['hips']
    for n, w in (('spine1', .28), ('spine2', .34), ('chest', .38)): r = r @ eul(*(x * w for x in p['sp'])); fk(n, r)
    G = eul(*p['hd']); fk('neck', slerp(R['chest'], G, .42)); fk('head', G); C = R['chest']; REP.note(clip, 'head/chest', angle(C.T @ G), t)
    for s, m in SIDES:
        l = s.lower(); f = p['f' + l]; Y = eul(0, f[3]); FR = Y @ eul(f[4], 0, f[6]); piv = (BALL if f[4] > 0 else HEEL) * [m, 1, 1]; ref = A([f[0], .022 - f[1], f[2]]); an = ref + Y @ piv + FR @ (A([0, 0, HEAD['foot_L'][2]]) - piv)
        S0 = H['hips'] + R['hips'] @ (HEAD['thigh_' + s] - HEAD['hips']); la, lb = (np.linalg.norm(HEAD[b] - HEAD[a]) for a, b in ((f'thigh_{s}', f'shin_{s}'), (f'shin_{s}', f'foot_{s}')))
        hy = math.degrees(math.atan2(R['hips'][0, 1] * -1, R['hips'][1, 1])); d = (f[3] - hy + 180) % 360 - 180; ky = math.radians(hy + .55 * d + m * p['k' + l][0]); pole = A([math.sin(ky), -math.cos(ky), .22]); far = (la + lb) * .985
        if f[2] < .02 and -1 < f[4] < 80 and (an - S0) @ A([math.sin(ky), -math.cos(ky), 0]) < -.05 and np.linalg.norm(an - S0) > far:                                               # the leg is too short: the heel comes off the ground, the ball stays planted
            piv = BALL * [m, 1, 1]; rel = A([0, 0, HEAD['foot_L'][2]]) - piv; base_ = ref + Y @ piv; lo, hi = max(0., f[4]), 82.
            for _ in range(9):
                md = (lo + hi) / 2
                if np.linalg.norm(base_ + Y @ eul(md, 0, f[6]) @ rel - S0) > far: lo = md
                else: hi = md
            FR = Y @ eul(hi, 0, f[6]); an = base_ + FR @ rel; f = (*f[:4], hi, *f[5:])
        kn, an2, miss = two_bone(S0, an, la, lb, pole)
        if miss > .004: REP.note(clip, 'leg reach ' + s, miss, t)
        n = unit(np.cross(kn - S0, an2 - kn)) if np.linalg.norm(np.cross(unit(kn - S0), unit(an2 - kn))) > 1e-3 else R['hips'] @ NLEG[s]
        fk('thigh_' + s, frame(kn - S0, n) @ frame(HEAD['shin_' + s] - HEAD['thigh_' + s], NLEG[s]).T); fk('shin_' + s, frame(an2 - kn, n) @ frame(HEAD['foot_' + s] - HEAD['shin_' + s], NLEG[s]).T)
        fk('foot_' + s, FR); bz = H['foot_' + s][2] + (FR @ (HEAD['toe_' + s] - HEAD['foot_' + s]))[2]; free = f[4] - f[5]; most = math.degrees(math.asin(max(0., min(1., (bz - .019) / .078))))      # the toes stay flat under a lifted heel and straighten as the ball leaves the ground
        if free > 100: tp_ = max(free, 180 - most) if free > 130 else most + (max(free, 180 - most) - most) * sm(100, 130, free)
        elif most >= 89.9: tp_ = free
        else: x = (most - free) / 2; tp_ = most - 2 * math.log1p(math.exp(min(40., x))) if x < 40 else free; tp_ = max(tp_, free - 75)
        fk('toe_' + s, FR if clip == '_fit' else Y @ eul(tp_, 0, f[6]))
        REP.note(clip, 'knee ' + s, math.degrees(math.acos(max(-1, min(1, unit(kn - S0) @ unit(an2 - kn))))), t)
    two = p['two'][0]
    for s, m in (('R', -1.), ('L', 1.)):
        l = s.lower(); up, fw = p['c' + l]; ua, fa, ha = 'upperarm_' + s, 'forearm_' + s, 'hand_' + s; w = p[l + 'w'][0]; sl = p[l + 's'][0]; tq, tp = q2m(p[l + 'q']), F(p[l + 'p']); pole = C @ F(p[l + 'e'])
        if s == 'L' and two > 0:                                          # second hand on the grip, slightly behind the right one
            W = R['weapon_R'] @ GRIP_REST['R']; o = H['weapon_R'] + W[:, 1] * LEFT_GRIP; tp = tp + (o - tp) * (two if w > .5 else 1.); g = W @ GRIP_REST['L'].T; tq = slerp(tq, g, two if w > .5 else 1.); w = max(w, two); sl = max(sl, two)
        base = C @ axis((0, 1, 0), -up * m) @ axis((0, 0, 1), -fw * m); fk('clavicle_' + s, base); wr = tp - tq @ (PALM[s] - HEAD[ha])
        if w > 0:                                                         # the shoulder follows a far reach
            c0 = H['clavicle_' + s]; d0 = unit(C @ (HEAD[ua] - HEAD['clavicle_' + s])); d1 = unit(wr - c0); ax = np.cross(d0, d1); sa = np.linalg.norm(ax); an = math.degrees(math.atan2(sa, d0 @ d1)); far = sm(.36, .60, np.linalg.norm(wr - H[ua] if ua in H else wr - (c0 + base @ (HEAD[ua] - HEAD['clavicle_' + s]))))
            if sa > 1e-4: fk('clavicle_' + s, axis(ax, min(34, an * (.10 + .27 * far)) * w) @ base)
        S0 = H['clavicle_' + s] + R['clavicle_' + s] @ (HEAD[ua] - HEAD['clavicle_' + s])
        sw, ab, tw, el, pr, wf, wd = (math.radians(x) for x in p['a' + l]); hang = Ry(m * PI / 4); dn = A([0, 0, -1.])
        Ru = C @ Rx(-sw) @ Ry(-m * ab) @ axis(dn, m * math.degrees(tw)) @ hang; Rf = Ru @ axis(NARM[s], math.degrees(el) - BEND0[s]); fd = unit(HEAD[ha] - HEAD[fa]); hinge_y = A([0, 1., 0])
        Rh = Rf @ axis(fd, m * math.degrees(pr)) @ axis(hinge_y, m * math.degrees(wf)) @ axis(A([m * rig.S, 0, rig.S]), m * math.degrees(wd)); Rf = Rf @ axis(fd, m * math.degrees(pr) * .55)
        if w > 0:
            (Iu, If, miss, tws, swg, e, M), tq, S, off = held(s, S0, tp, tq, pole, sl) if clip != '_fit' else (arm_ik(s, S0, wr, tq, pole), tq, np.eye(3), 0.); swg = soft_wrist(swg)      # searches only need the hands where they are asked
            if w > .95: REP.note(clip, 'hand off target ' + s, off, t)
            if miss > .006 and w > .95: REP.note(clip, 'arm reach ' + s, miss, t)
            if w > .95: REP.note(clip, 'wrist twist ' + s, abs(tws), t); REP.note(clip, 'wrist bend ' + s, swg, t)
            If = If @ axis(fd, max(-100, min(100, tws)) * .6); Ru, Rf, Rh = slerp(Ru, Iu, w), slerp(Rf, If, w), slerp(Rh, tq, w)
        fk(ua, Ru); fk(fa, Rf); fk(ha, Rh); c = p['g' + l][0]; ay = A([0, m, 0]); fk('fingers1_' + s, Rh @ axis(ay, 8 + 80 * c)); fk('fingers2_' + s, R['fingers1_' + s] @ axis(ay, 10 + 102 * c)); fk('thumb_' + s, Rh @ axis(ay, 46 * c) @ axis(A([m * rig.S, 0, -rig.S]), m * 44 * c))
        if s == 'R': fk('weapon_R', Rh @ (slerp(np.eye(3), S, w) if w > 0 and sl > 0 else np.eye(3)))
    for n in ORDER:
        if n not in R: fk(n, R[PAR[n]])
    return {n: (R[n], H[n]) for n in ORDER}


def local(sol):
    """bone rotations relative to the parent (quaternion wxyz, as stored in glTF and Blender-independent) + translation of the hips"""
    q = {n: m2q(REST[PAR[n]].T @ sol[PAR[n]][0].T @ sol[n][0] @ REST[n]) for n in KEYED}; return q, REST['root'].T @ (sol['hips'][1] - HEAD['root'])


# ------------------------------------------------------------------ gaits
def step(u, duty, stance, ctr, side, lift, dirn=(0., 1.), strike=-14., off=46., fold=30., yaw=0., out=0., peak=.42, ease=1., flat=.14, heeloff=.58, z0=0.):
    """one foot. stance: the sole is fixed to the ground, which slides back at constant speed (stance = metres covered); swing: carried forward with matched speed.
    ctr = (left, forward) centre of the stance path, dirn = travel direction in author space (left, forward)"""
    u %= 1; h = stance / 2; fwd = max(-1, min(1, dirn[1] * 4))
    if u < duty:
        s = u / duty; x = h - stance * s; a = strike * (1 - sm(0, flat, s)) + off * ein(heeloff, 1, s, 1.9); z = z0; o = 0
    else:
        s = (u - duty) / (1 - duty); v = stance / duty * (1 - duty); m = -v * ease; s2, s3 = s * s, s * s * s; x = (2 * s3 - 3 * s2 + 1) * -h + (s3 - 2 * s2 + s) * m + (3 * s2 - 2 * s3) * h + (s3 - s2) * m
        z = z0 + lift * curve([(0, 0), (peak, 1), (.80, .30), (1, 0)], s); a = curve([(0, off), (.22, off + fold * .55), (.5, fold * .35), (.82, strike * 1.15), (1, strike)], s); o = out * math.sin(PI * s)
    toe = 0 if u < duty else 14 * math.sin(PI * min(1, (u - duty) / (1 - duty) * 1.6)) * (off > 20)
    return (ctr[0] + dirn[0] * x + side * o, ctr[1] + dirn[1] * x, z, yaw, a, toe, 0.)


def lowest(sol):
    """height of the lowest point of the body (joints with their thickness)"""
    z = [sol[b][1][2] - r for b, r in (('hips', .145), ('spine1', .135), ('spine2', .13), ('chest', .13), ('neck', .09), ('upperarm_L', .075), ('upperarm_R', .075), ('forearm_L', .05), ('forearm_R', .05), ('fingers1_L', .025), ('fingers1_R', .025), ('shin_L', .07), ('shin_R', .07), ('foot_L', .05), ('foot_R', .05), ('toe_L', .03), ('toe_R', .03))]
    R, h = sol['head']; z += [(h + R @ (A(q) - HEAD['head']))[2] - r for q, r in (((0, -.02, 1.66), .115), ((0, .03, 1.71), .11), ((0, .09, 1.50), .06), ((0, .10, 1.38), .06))[:2]]; R, h = sol['chest']; z.append((h + R @ (A([0, .11, 1.38]) - HEAD['chest']))[2] - .03); return min(z)
def ankle(side, pos, yaw=0., pitch=0., toe=0.):
    """foot channel from the position of the ANKLE JOINT in author space (for feet that are not standing: tucked, kneeling, swimming)"""
    m = 1 if side == 'L' else -1; Y = eul(0, yaw); FR = Y @ eul(pitch); piv = (BALL if pitch > 0 else HEEL) * [m, 1, 1]; ref = F(pos) - Y @ piv - FR @ (A([0, 0, HEAD['foot_L'][2]]) - piv); return (ref[0], .022 - ref[1], ref[2], yaw, pitch, toe, 0.)
def on_hips(p, side, off, pitch=0., toe=0.):
    """foot placed relative to the pelvis: off = ankle from the hips joint in the pelvis frame (left, forward, up); only pitch rotations of the pelvis"""
    pos = F(HEAD['hips'] + F(p['hp']) + eul(*p['hr']) @ F(off)); return ankle(side, pos, p['hr'][1], p['hr'][0] + pitch, toe)


# ------------------------------------------------------------------ registry
CLIPS = {}
def clip(name, dur, fn, loop=False, speed=0., events=(), root=None, plant=None):
    """fn(t) -> pose. dur in s, snapped to 30 fps. root(t) -> (forward, up, yaw left deg, left) displacement that the ENGINE applies while the clip plays (published in anims.json);
    when given, fn works in the frame of the first instant and the displacement is removed here."""
    n = max(1, math.ceil(dur * 30 - 1e-6)); CLIPS[name] = dict(n=n, dur=n / 30, fn=fn, loop=loop, speed=speed, events=[dict(t=round(a, 3), name=b) for a, b in events], root=root)
def relative(p, r):
    """removes a root displacement from a pose authored in the frame of the clip's start"""
    f, u, y, x = (tuple(r) + (0, 0, 0))[:4]; o = A([x, f, u]); a = math.radians(-y); c, s = math.cos(a), math.sin(a)
    def pt(v): v = A(v, float) - o; X, Y = v[0], -v[1]; X, Y = c * X - s * Y, s * X + c * Y; return (X, -Y, v[2])
    d = dict(p); h = pt((p['hp'][0], p['hp'][1] - HEAD['hips'][1], p['hp'][2])); d['hp'] = (h[0], h[1] + HEAD['hips'][1], h[2])
    for k in ('hr', 'hd'): d[k] = (p[k][0], p[k][1] - y, p[k][2])
    for k in ('fl', 'fr'): q = pt((p[k][0], p[k][1] - .022, p[k][2])); d[k] = (q[0], q[1] + .022, q[2], p[k][3] - y, *p[k][4:])
    for k in ('lp', 'rp'): d[k] = pt(p[k])
    for k in QUATS: d[k] = tuple(m2q(Rz(a) @ q2m(p[k])))
    return d
def pose_at(name, t):
    c = CLIPS[name]; p = c['fn'](t); p = relative(p, c['root'](t)) if c['root'] else p
    if 'poles' in c:
        i = min(int(t * 30), c['n'] - 1); f = t * 30 - i; p = dict(p)
        for k, v in c['poles'].items(): p[k] = tuple(v[i] + (v[i + 1] - v[i]) * min(1, f))
    return p
