"""Shared by the clips of life at home (anims_home_*.py): posing helpers on top of anim_kit.py, basic postures, registry with the props each clip expects.
Hands are written once for both sides: vectors of H() are (inwards, forward, up), so the same numbers work left and right. Positions are author space (left, forward, up)."""
import os, sys, math, types
if 'bpy' not in sys.modules:
    try: import bpy                                                        # noqa inside Blender
    except ImportError:                                                    # outside: rig.py only needs a vector class
        class V(tuple):
            __new__ = lambda c, v: tuple.__new__(c, (float(x) for x in v)); __add__ = lambda a, b: V(x + y for x, y in zip(a, b)); __sub__ = lambda a, b: V(x - y for x, y in zip(a, b)); __mul__ = lambda a, k: V(x * k for x in a); __rmul__ = __mul__
            x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
            def normalized(s): l = math.sqrt(sum(x * x for x in s)); return V(x / l for x in s)
        sys.modules['bpy'] = types.ModuleType('bpy'); _m = types.ModuleType('mathutils'); _m.Vector = V; sys.modules['mathutils'] = _m
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_kit as K
from anim_kit import *
from anim_clips_move import REST_POSE, walk, runner, breath
from anim_clips_social import SEIZA, ONEK, TWOK, SDK, SUK, FEET, BEN, LOWC, CHEST, MOUTH, shins, THIGH

MINE = {}
def home(name, dur, fn, loop=True, events=(), speed=0., R='', L='', both='', seat=0., upper=False, child=False, posture='', auto=False, root=None, scene=()):
    """R, L, both = prop held in the right, left, both hands; seat = height of the seat in metres (0 = floor); scene = props drawn in the pictures only"""
    clip(name, dur, fn, loop, speed, events, root); CLIPS[name]['auto'] = auto; MINE[name] = dict(R=R, L=L, both=both, seat=seat, upper=upper, child=child, posture=posture, scene=scene)


def _v(s, a): return (a[0] * (-1 if s == 'L' else 1), a[1], a[2])
def H(s, pos, palm, fi, curl=.3, el=(.8, -.35, -.55), hold=0., w=1.):
    """channels of one hand: palm position, where the palm looks, where the knuckles point, curl of the fingers, elbow (outwards, forward, up)"""
    f = unit(F(_v(s, fi))); p = F(_v(s, palm)); p = unit(p - f * (p @ f)); t = np.cross(f, p) if s == 'R' else np.cross(p, f); l = s.lower()
    return {l + 'p': tuple(pos), l + 'q': grip(s, F(t), F(f)), l + 'e': (-el[0] if s == 'R' else el[0], el[1], el[2]), l + 'w': (w,), 'g' + l: (curl,), l + 's': (hold,)}
def T(s, pos, axis_, edge, curl=.82, el=(.8, -.35, -.55), hold=1., w=1.):
    """a hand closed on a handle: axis_ = the way out of the fist on the thumb side (local +Y of the prop), edge = where the knuckles point (local +Z)"""
    l = s.lower(); return {l + 'p': tuple(pos), l + 'q': grip(s, _v(s, axis_), _v(s, edge)), l + 'e': (-el[0] if s == 'R' else el[0], el[1], el[2]), l + 'w': (w,), 'g' + l: (curl,), l + 's': (hold,)}
def E(M): return euler_of(M)
def foot(s, pos, M):
    """foot channel from the ankle joint and a full orientation (blender space): lying and cross-legged feet"""
    y, p, r = (lambda e: (e[1], e[0], e[2]))(euler_of(M)); m = 1 if s == 'L' else -1; Y = eul(0, y); FR = Y @ eul(p, 0, r); piv = (BALL if p > 0 else HEEL) * [m, 1, 1]; ref = F(pos) - Y @ piv - FR @ (A([0, 0, HEAD['foot_L'][2]]) - piv); return (ref[0], .022 - ref[1], ref[2], y, p, 0., r)
def LK(T, keys, lag=None):
    """looping key poses"""
    return Keys(keys, loop=T, lag=lag)
def loops(T, K_, t): return curve(K_, t, T)
def alive(p, u, n=2, k=1., sway=1.):
    """breath and tiny shifts of balance on any seated or standing pose; the hands stay where the work is"""
    b = (breath(u, n) - .4) * k; return add(p, sp=(-1.8 * b, .5 * sway * sn(u, 1, .2), .7 * sway * sn(u, 1, .05)), hd=(1.2 * b, 1.1 * sway * sn(u, 2, .13), .6 * sway * sn(u, 1, .1)), cl=(2.8 * b, -.8 * b), cr=(2.8 * b, -.8 * b), hp=(.004 * sway * sn(u, 1), 0, -.002 * b))
def moved(p, **kw): return P(p, **{k: tuple(a + b for a, b in zip(p[k], v)) for k, v in kw.items()})
def pulses(t, T, times, w):
    """sum of short bumps at given instants of a loop"""
    return sum(bump(((t - c + T / 2) % T) - T / 2, 0, w) for c in times)


def spot(p, bone, q): R, h = solve(p, '_fit')[bone]; return F(h + R @ (A(q, float) - HEAD[bone]))      # author position of a rest point of the body in a pose


# ---------------- postures
KNEE = dict(**H('L', (.145, -.012, .262), (0, 0, -1), (.36, .80, -.42), .12, (.75, -.45, -.5)), **H('R', (-.145, -.012, .262), (0, 0, -1), (.36, .80, -.42), .12, (.75, -.45, -.5)))
SZ = P(SEIZA, **KNEE)
def lean(p, a, b=0., head=None):
    """leans a kneeling pose forward by a (hips) + b (spine)"""
    return P(p, hr=(p['hr'][0] + a, *p['hr'][1:]), sp=(p['sp'][0] + b, *p['sp'][1:]), hd=p['hd'] if head is None else head if isinstance(head, tuple) else (head, 0, 0), hp=(p['hp'][0], p['hp'][1] + .0010 * a, p['hp'][2] + .0008 * a))
_f = lambda s, x, f, z, yaw, roll, p=0.: foot(s, (x, f, z), eul(p, yaw, roll))
CROSS = P(STAND, hp=(0, -.12, -.790), hr=(-9, 0, 0), sp=(17, 0, 0), hd=(4, 0, 0), fl=_f('L', -.115, .165, .062, -72, 58, 18), fr=_f('R', .105, .285, .062, 70, -58, 18), kl=(80,), kr=(74,),
          **H('L', (.300, .060, .235), (0, -.2, -1), (.05, .85, -.40), .16, (.8, -.4, -.4)), **H('R', (-.300, .070, .235), (0, -.2, -1), (.05, .85, -.40), .16, (.8, -.4, -.4)))
KUP = P(STAND, hp=(0, -.16, -.805), hr=(-10, 0, 0), sp=(38, 0, 0), hd=(8, 0, 0), fl=(.10, .36, 0, 6, 0, 0, 0), fr=(-.10, .34, 0, -6, 0, 0, 0), kl=(0,), kr=(0,),
        **H('L', (.030, .285, .300), (0, -1, 0), (.9, .1, -.25), .45, (.9, .1, -.3)), **H('R', (-.055, .270, .315), (0, -1, 0), (.9, .1, -.25), .45, (.9, .1, -.3)))
SQUAT = P(STAND, hp=(0, -.17, -.665), hr=(26, 0, 0), sp=(26, 0, 0), hd=(26, 0, 0), fl=(.15, .04, 0, 20, 30, 0, 0), fr=(-.15, .02, 0, -20, 32, 0, 0), kl=(16,), kr=(16,),
          **H('L', (.20, .20, .42), (.1, -.2, -1), (.2, .8, -.5), .2, (.8, -.3, -.5)), **H('R', (-.20, .20, .42), (.1, -.2, -1), (.2, .8, -.5), .2, (.8, -.3, -.5)))
WORK = P(REST_POSE, hp=(0, -.02, -.03), hr=(6, 0, 0), sp=(12, 0, 0), hd=(26, 0, 0), fl=(.13, .06, 0, 12, 0, 0, 0), fr=(-.13, -.06, 0, -14, 0, 0, 0))      # standing at a table
