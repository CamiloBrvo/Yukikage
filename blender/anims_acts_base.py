"""Shared ground of the acts clips: registry with hands, contacts and props for the pictures; hands given by palm and fingers. Spaces and channels: anim_kit.py."""
import sys, math, types
if 'bpy' not in sys.modules:
    try: import bpy                                                         # noqa
    except ImportError:                                                     # outside Blender: rig.py only needs a vector class
        class V(tuple):
            __new__ = lambda c, v: tuple.__new__(c, (float(x) for x in v)); __add__ = lambda a, b: V(x + y for x, y in zip(a, b)); __sub__ = lambda a, b: V(x - y for x, y in zip(a, b)); __mul__ = lambda a, k: V(x * k for x in a); __rmul__ = __mul__
            x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
            def normalized(s): l = math.sqrt(sum(x * x for x in s)); return V(x / l for x in s)
        sys.modules['bpy'] = types.ModuleType('bpy'); m = types.ModuleType('mathutils'); m.Vector = V; sys.modules['mathutils'] = m
from anim_kit import *
import anim_kit as K
from anim_clips_move import REST_POSE, breath
from anim_clips_social import SEIZA, BEN, ONEK, TWOK, CROUCH                # noqa
K._MF = os.path.join(tempfile.gettempdir(), 'yukikage_anim_acts_fit.pickle')   # own memo of the elbow searches
try:
    with open(K._MF, 'rb') as _f: K._MEMO.clear(); K._MEMO.update(pickle.load(_f))
except Exception: pass
MINE = []; _P = K.P
def P(base, *more, **kw):
    """P of the kit that also takes dicts of channels, the later wins"""
    for m in more: base = _P(base, **m)
    return _P(base, **kw)


def reg(name, dur, fn, loop=False, speed=0., events=(), root=None, *, hand='R', at=None, upper=False, touch=(), props=(), free=False, auto=True):
    """clip() of the kit + hand that acts, contact point, checks [(t, 'R'|'L'|('R', metres along +Y, metres along +Z), point)] and props of the pictures [(where 'R'|'L'|'W'|bone, shape, t0, t1)]"""
    clip(name, dur, fn, loop, speed, sorted(events), root); MINE.append(name); CLIPS[name].update(hand=hand, at=at, upper=upper, touch=touch, props=props, free=free, auto=auto)
def prepare(name):
    c = CLIPS[name]
    if not c['auto'] or 'poles' in c: return
    if c['loop'] and c['auto'] != 'full': q = K.fit(pose_at(name, 0)); c['poles'] = {k: np.tile(np.array(q[k], float), (c['n'] + 1, 1)) for k in ('le', 're')}      # a held pose: one comfortable elbow for the whole loop
    else: K.autopoles(name)
    if c['auto'] == 'L': c['poles'] = {'le': c['poles']['le']}               # the right elbow stays where the clip says
    K.save_memo()
def socket(sol, s):
    """(origin, axes) of the thing held in a hand, blender space: columns X, +Y thumb side, +Z knuckles"""
    if s == 'R': R, h = sol['weapon_R']; return h, R @ REST['weapon_R']
    R, h = sol['hand_L']; return h + R @ (PALM['L'] - HEAD['hand_L']), R @ GRIP_REST['L']
def where(sol, who):
    s, y, z = who if isinstance(who, tuple) else (who, 0, 0); o, M = socket(sol, s); return F(o + M[:, 1] * y + M[:, 2] * z)


# ------------------------------------------------------------------ hands
def pg(side, palm, fingers):
    """orientation of an open hand: where the palm looks, where the fingers point"""
    f = unit(F(fingers)); p = F(palm); p = unit(p - f * (p @ f)); t = np.cross(f, p) if side == 'R' else np.cross(p, f); return grip(side, F(t), F(f))
def RH(pos, q, g=.3, w=1., e=None, s=0.): d = dict(rp=tuple(pos), rq=q, rw=(w,), gr=(g,), rs=(s,)); d.update(re=e) if e else None; return d
def LH(pos, q, g=.3, w=1., e=None, s=0.): d = dict(lp=tuple(pos), lq=q, lw=(w,), gl=(g,), ls=(s,)); d.update(le=e) if e else None; return d
def tool(pos, axis_, edge, g=.86): return RH(pos, grip('R', axis_, edge), g, s=1.)
def back(tip, axis_, length): return tuple(A(tip) - unit(axis_) * length)           # where the grip is when the end of a tool touches `tip`
def spot(p, bone, q): R, h = solve(p, '_fit')[bone]; return F(h + R @ (A(q, float) - HEAD[bone]))
def lips(p, off=(0, 0, 0)): return tuple(spot(p, 'head', (0, -.128, 1.603)) + A(off))
def hide(p, q):
    """p without its hands, which start or end where q has them: the arm leaves by itself, never through the body"""
    return P(p, lp=q['lp'], lq=q['lq'], rp=q['rp'], rq=q['rq'], le=q['le'], re=q['re'], lw=(0,), rw=(0,), ls=(0,), rs=(0,))
def living(base, T=2., k=1., hands='', sway=.004):
    """a held pose that breathes: chest and shoulders rise, the hands follow a little late"""
    def f(t):
        u = t / T; b = sn(u, 1, .0); b2 = sn(u, 1, .12); p = add(base, sp=(-1.1 * k * b, 0, .35 * k * sn(u, 1, .3)), cl=(1.6 * k * b, 0), cr=(1.6 * k * b, 0), hd=(.7 * k * b2, .8 * k * sn(u, 1, .4), 0))
        for h in hands or 'lr': p = add(p, **{h + 'p': (.3 * sway * sn(u, 1, .3), .4 * sway * b2, sway * b2)})
        return p
    return f
