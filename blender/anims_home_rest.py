"""Sleep, meals, prayer, company: people lying or sitting on the floor."""
from anims_home_base import *

def hands_like(p, a, b, w):
    """p with the difference between the hands of a and b added with weight w: joins clips whose resting hands differ a little"""
    if w <= 0: return p
    q = dict(p)
    for k in ('lp', 'rp'): q[k] = tuple(x + (u - v) * w for x, u, v in zip(p[k], a[k], b[k]))
    for k in ('lq', 'rq'): q[k] = tuple(m2q(slerp(np.eye(3), q2m(a[k]) @ q2m(b[k]).T, w) @ q2m(p[k])))
    return q
def rise(t): return hands_like(SUK(t), SZ, SEIZA, 1 - sm(0, .35, t))

# ---------------- lying. Root = middle of the futon, head towards the back (author -forward), feet forward
SB = eul(0, 90, 90)                                                        # on the left side, facing the author's left
def side_pose(b=0., tw=0.):
    M = SB @ eul(6, 0, 0); return P(STAND, hp=(.0, .06, -.795), hr=E(M), sp=(20 - 3.0 * b, 0, -2 + 1.0 * b), hd=E(SB @ eul(18 - 1.2 * b, 2, 5)), kl=(0,), kr=(-6,), fl=foot('L', (.13, .60, .060), SB @ eul(34)), fr=foot('R', (.235, .50, .110), SB @ eul(28)), cl=(4, 12), cr=(2 + 3.5 * b, 12),
        **H('L', (.345, -.60, .040), (.25, .10, 1), (-.20, -.9, .12), .28, (-.35, .9, -.45)), **H('R', (.375 + .008 * b, -.335 + .008 * tw, .060 + .003 * b), (0, 0, -1), (.95, -.35, -.18), .34 + .10 * tw, (.55, .75, -.3)))
def sleep_side(t, T_=10.):
    b = loops(T_, [(0, 0.), (1.9, 1.), (2.5, .92), (4.6, .05), (5.3, 0.), (7.0, .85), (7.5, .80), (9.3, .02)], t); tw = pulses(t, T_, (8.1, 8.5), .22); return side_pose(b, tw)
BK = eul(-86, 0, 0)
def back_pose(b=0., sn_=0., roll=0.):
    return P(STAND, hp=(0, .06, -.815), hr=(-87, 0, 0), sp=(5 - 4.5 * b, 0, 0), hd=E(eul(-76 - 2 * b + 3 * sn_, 0, 0) @ eul(0, 24 + roll, 0)), kl=(4,), kr=(46,), fl=_leg('L', (.15, .885, .075), 24), fr=_leg('R', (-.20, .70, .070), -38), cl=(2 + 4 * b, 0), cr=(2 + 4 * b, 4),
        **H('L', (.015, -.130, .285 + .026 * b), (.05, .15, -1), (.90, .30, .05), .22, (.8, -.55, -.35)), **H('R', (-.60, -.50, .045), (.1, .1, 1), (-.75, -.60, .10), .42 + .06 * sn_, (.3, -.6, -.7)))
def _leg(s, pos, yaw): return foot(s, pos, eul(-62, 0, 0) @ eul(0, 0, yaw * (1 if s == 'L' else 1)))
def sleep_back(t, T_=9.):
    """two big breaths: the second one catches, holds, and goes off like a saw"""
    b = loops(T_, [(0, 0.), (1.5, 1.), (1.9, .95), (3.7, .05), (4.3, 0.), (4.9, .42), (5.15, .40), (5.9, 1.12), (6.3, 1.05), (7.4, .25), (8.4, .02)], t); s = pulses(t, T_, (.7, 1.0, 1.3), .16) * .4 + pulses(t, T_, (4.75, 5.35, 5.6, 5.85), .15); return back_pose(b, s, 3 * sn(t / T_))
home('sleep_side', 10., sleep_side, posture='lie', child=True, events=[(.2, 'breath'), (5.4, 'breath')], scene=[('box', (.06, -.68, .03), (.17, .14, .03), 'white')])
home('sleep_back', 9., sleep_back, posture='lie', child=True, events=[(.3, 'snore'), (4.4, 'snore'), (5.4, 'snore')], scene=[('box', (0, -.72, .03), (.18, .12, .03), 'white')])

# ---------------- down on the futon and up again: over the left hip, propped on the left hand
def prop_hand(x, f): return H('L', (x, f, .045), (0, 0, -1), (-.8, .35, -.1), .12, (.15, -.9, .45))
SIDE_SIT = P(SZ, hp=(.05, -.20, -.760), hr=(-6, 14, 13), sp=(12, 4, -16), hd=(14, 12, 2), kl=(24,), kr=(20,), fl=foot('L', (-.14, .12, .075), eul(0, -48, 0) @ eul(140)), fr=foot('R', (-.35, .02, .075), eul(0, -40, 0) @ eul(140)), **prop_hand(.40, -.38), **H('R', (-.09, .06, .315), (0, 0, -1), (.4, .8, -.2), .14, (.7, -.3, -.5)))
M1 = eul(0, 52, 44); PROPPED = P(SIDE_SIT, hp=(.03, -.06, -.785), hr=E(M1), sp=(14, 0, -14), hd=E(M1 @ eul(16, 6, -30)), fl=foot('L', (.10, .42, .062), eul(0, 40, 55) @ eul(50)), fr=foot('R', (.05, .34, .085), eul(0, 30, 50) @ eul(46)), kl=(10,), kr=(6,), **H('L', (.44, -.46, .045), (0, 0, -1), (-.9, -.30, -.05), .12, (-.1, -.9, .45)), **H('R', (.42, -.09, .075), (0, 0, -1), (.9, .1, -.2), .16, (.6, .7, .1)))
MID = P(mix(SIDE_SIT, PROPPED, .5), hp=(.045, -.12, -.750), fl=foot('L', (-.02, .30, .13), eul(0, -6, 26) @ eul(76)), fr=foot('R', (-.14, .20, .17), eul(0, -6, 22) @ eul(74)), rp=(.12, .16, .66))
TUCK = P(mix(PROPPED, side_pose(.3), .5), **H('L', (.43, -.50, .10), (1, 0, .1), (-.35, -.9, .1), .2, (-.2, .3, .8)))
SWAP = P(mix(SIDE_SIT, SZ, .5), hp=(.03, -.235, -.585), hr=(12, 8, 7), sp=(16, 4, -10), hd=(20, 14, 0), **H('L', (.42, -.13, .13), (.1, 0, -1), (-.5, .6, -.5), .15, (.7, -.7, .0)), **H('R', (-.21, .10, .33), (0, 0, -1), (.4, .8, -.2), .14, (.7, -.3, -.5)))
OVER = P(mix(SIDE_SIT, MID, .5), rp=(.02, .20, .60))      # the right hand goes round the raised knee
LD = Keys([(0, SZ), (.45, P(SZ, hp=(.02, -.25, -.625), hr=(6, 6, 5), sp=(14, 4, -6), hd=(18, 20, 0), **H('L', (.36, -.16, .16), (0, 0, -1), (-.4, .7, -.3), .12, (.9, -.2, .2)))), (.77, SWAP), (1.10, SIDE_SIT), (1.27, OVER), (1.45, MID), (1.85, PROPPED), (2.18, TUCK), (2.55, P(side_pose(.3), hd=E(SB @ eul(8, 2, -8)), hp=(.02, .03, -.79))), (2.95, side_pose(.8)), (3.6, side_pose(0.))], lag=dict(hd=.05))
home('lie_down', 3.6, LD, False, posture='lie', child=True, events=[(1.05, 'touch'), (2.6, 'rustle')])
YAWN = P(SZ, hp=(0, -.295, -.630), hr=(-7, 0, 0), sp=(-14, 0, 0), hd=(-24, 0, 0), cl=(20, -6), cr=(20, -6), **H('L', (.29, -.22, 1.41), (.3, .5, .6), (.35, -.1, .9), .45, (.85, -.1, .3)), **H('R', (-.26, -.24, 1.45), (.3, .5, .6), (.35, -.1, .9), .70, (.85, -.1, .3)))
RUB = P(SZ, sp=(12, 0, 0), hd=(18, 6, 3), **H('R', (-.075, -.055, .905), (.35, -.95, 0), (.45, .1, .85), .80, (.8, .1, -.6)))
_T = 2.05; UP0 = [(0, side_pose(0.)), (.50, P(side_pose(.9), hd=E(SB @ eul(4, 0, -6)))), (.85, TUCK), (1.15, PROPPED), (1.47, MID), (1.66, OVER), (1.85, SIDE_SIT), (2.15, SWAP), (2.45, P(SZ, sp=(20, 0, 2), hd=(26, 0, 6), hp=(.01, -.285, -.640), lp=(.20, -.02, .33))), (2.80, RUB), (3.05, moved(RUB, rp=(-.012, 0, -.004))), (3.3, RUB), (3.55, moved(RUB, rp=(-.012, 0, -.004))), (4.05, P(SZ, hd=(4, 0, 0), sp=(2, 0, 0), **H('L', (.20, .02, .84), (.5, -.7, 0), (.2, 0, .9), .6, (.9, .1, -.2)), **H('R', (-.20, .0, .86), (.5, -.7, 0), (.2, 0, .9), .7, (.9, .1, -.2)))), (4.75, YAWN), (5.35, moved(YAWN, sp=(-4, 0, 3), hd=(-3, 0, 2), hp=(0, 0, .008))), (5.95, P(SZ, sp=(8, 0, 0), hd=(8, 0, 0), **H('L', (.40, .06, .52), (.2, .2, -1), (-.3, .8, -.3), .3, (.9, -.1, -.1)), **H('R', (-.40, .06, .52), (.2, .2, -1), (-.3, .8, -.3), .3, (.9, -.1, -.1)))), (6.45, SZ)]
GU = Keys(UP0, lag=dict(hd=.04))
def get_up(t): return GU(t) if t <= 6.45 else rise(t - 6.45)
home('get_up', 6.45 + 1.45, get_up, False, posture='lie', child=True, events=[(1.2, 'rustle'), (4.6, 'yawn')])
home('wake_sit', 6.45, GU, False, posture='lie', child=True, events=[(1.2, 'rustle'), (4.6, 'yawn')])

# ---------------- meals
def bowl(x, f, z, tilt=0.): return H('L', (x, f, z), (0, -.25 - tilt, 1), (.80, .55, 0), .34, (.75, -.35, -.55))
def sticks(x, f, z, d=(.93, .02, -.12)): return T('R', (x, f, z), (.10, -.30, .95), d, .55, (.72, -.30, -.70), 0.)
E0 = P(SZ, sp=(7, 0, 0), hd=(12, 0, 0), **bowl(.075, .020, .600), **sticks(-.150, .030, .650)); EM = P(SZ, sp=(8, 0, 0), hd=(9, 0, 0), **bowl(.045, -.055, .815, .25), **sticks(-.150, -.050, .895, (.93, -.18, -.05)))
EA = LK(8.4, [(0, E0), (.75, EM), (.95, moved(EM, rp=(.014, -.026, .014))), (1.15, moved(EM, rp=(0, .01, -.010))), (1.35, moved(EM, rp=(.014, -.026, .014))), (1.60, EM), (2.2, P(E0, hd=(4, 0, 0))), (3.0, P(E0, hd=(6, 30, 2), sp=(6, 6, 0))), (4.0, P(E0, hd=(8, 26, 0), sp=(6, 5, 0), **sticks(-.17, .06, .62))), (4.7, P(E0, hd=(26, -12, 0), sp=(18, -5, 0), hr=(4, 0, 0), **sticks(-.17, .16, .42, (.60, .50, -.62)))), (5.0, P(E0, hd=(27, -12, 0), sp=(19, -5, 0), hr=(4, 0, 0), **sticks(-.16, .17, .395, (.60, .50, -.62)))), (5.8, P(EM, hd=(5, 0, 0))), (6.05, moved(EM, rp=(.014, -.026, .014))), (6.3, EM), (7.0, P(E0, hd=(3, -8, 0), **sticks(-.16, .04, .64))), (7.8, P(E0, hd=(9, -4, 0)))], lag=dict(hd=-.03))
def eat_bowl(t): chew = (plateau(t, 1.7, 4.4, .3) + plateau(t, 6.5, 8.3, .3)) * math.sin(2 * PI * 1.6 * t); return alive(add(EA(t), hd=(.9 * chew, 0, 0)), t / 8.4, 2)
home('eat_bowl', 8.4, eat_bowl, R='chopsticks', L='bowl', posture='seiza', child=True, events=[(.95, 'eat'), (1.35, 'eat'), (6.05, 'eat')])
TEA = {k: LOWC[k] for k in ()}
TS = LK(10., [(0, LOWC), (1.2, CHEST), (2.6, add(CHEST, hd=(8, 0, 0), sp=(3, 0, 0), lp=(0, -.02, .02), rp=(0, -.02, .02))), (3.4, P(MOUTH, hd=(4, 0, 0), lq=LOWC['lq'], rq=LOWC['rq'])), (3.75, MOUTH), (4.5, add(MOUTH, hd=(-4, 0, 0))), (5.1, CHEST), (6.0, add(CHEST, sp=(-3, 0, 0), hd=(-8, 6, 0))), (7.2, P(LOWC, hd=(4, 14, 2), sp=(6, 2, 0))), (8.8, P(LOWC, hd=(8, 10, 2), sp=(8, 2, 0)))], lag=dict(hd=-.03))
home('tea_sip', 10., lambda t: alive(TS(t), t / 10, 3, .7), both='cup', posture='seiza', events=[(3.8, 'sip'), (4.3, 'sip')], scene=lambda t, h: [('rod', tuple((a + b) / 2 - c for a, b, c in zip(h('R'), h('L'), (0, 0, .035))), tuple((a + b) / 2 + c for a, b, c in zip(h('R'), h('L'), (0, 0, .035))), .03, 'white')])
POT = lambda x, f, z, tip=0.: T('R', (x, f, z), (math.sin(tip) + .1, .15, math.cos(tip)), (math.cos(tip), .45, -math.sin(tip)), .72, (.85, -.3, -.4)); LID = lambda x, f, z: H('L', (x, f, z), (.1, .1, -1), (.8, .5, -.1), .30, (.8, -.3, -.4))
_L = lean(SZ, 15, 12, 30)
TP = Keys([(0, SZ), (.65, P(_L, **POT(-.20, .20, .17), **LID(.10, .10, .34))), (.85, P(_L, **POT(-.20, .20, .17), **LID(-.01, .22, .25))), (1.35, P(_L, **POT(-.13, .23, .285), **LID(.045, .22, .35))), (1.75, P(_L, **POT(-.115, .24, .285, .75), **LID(.055, .21, .315))), (2.75, P(_L, **POT(-.115, .24, .305, .9), **LID(.055, .21, .335), hd=(31, 0, 3))), (3.05, P(_L, **POT(-.13, .23, .30), **LID(.045, .22, .365))), (3.6, P(_L, **POT(-.20, .20, .17), **LID(-.01, .22, .25))), (4.1, P(lean(SZ, 2, 4, 8), **H('R', (-.17, .08, .30), (0, 0, -1), (.4, .8, -.2), .15), **H('L', (.15, .06, .31), (0, 0, -1), (.4, .8, -.2), .15))), (4.6, SZ)])
home('tea_pour', 4.6, TP, False, R='teapot', posture='seiza', events=[(.85, 'touch'), (1.75, 'pour'), (3.65, 'put')], scene=[('rod', (.07, .33, .0), (.07, .33, .07), .035, 'white')])

# ---------------- service: kneels with a tray, sets it down with both hands, bows, gets up without it
def tray(f, z, x=.17, tilt=0.): return {**H('L', (x, f, z), (0, 0, 1), (.35, .9, tilt), .22, (.6, -.7, -.3)), **H('R', (-x, f, z), (0, 0, 1), (.35, .9, tilt), .22, (.6, -.7, -.3))}
def side_tray(f, z, x=.20): return {**H('L', (x, f, z), (.95, 0, .3), (.1, .9, -.35), .35, (.75, -.55, -.3)), **H('R', (-x, f, z), (.95, 0, .3), (.1, .9, -.35), .35, (.75, -.55, -.3))}
def sit_with(t, f):
    p = SDK(t); return P(p, **f(p))
def _sv(t):
    if t < 1.7: p = SDK(t); return P(p, sp=(3, 0, 0), hd=(8, 0, 0), **side_tray(p['hp'][1] + .335 - .02 * sm(0, 1.7, t), 1.02 + p['hp'][2] + .07 * sm(.5, 1.7, t)))
    return SVK(t)
_b = SDK(1.7); _s = P(_b, sp=(3, 0, 0), hd=(8, 0, 0), **side_tray(_b['hp'][1] + .315, 1.09 + _b['hp'][2])); FLAT = {**H('L', (.10, .22, .045), (0, 0, -1), (.45, .85, -.1), .08, (.9, -.3, .1)), **H('R', (-.10, .22, .045), (0, 0, -1), (.45, .85, -.1), .08, (.9, -.3, .1))}
SBOW = P(lean(SZ, 40, 26, 78), hp=(0, -.25, -.625), **FLAT)
SVK = Keys([(1.7, _s), (2.35, P(lean(SZ, 36, 22, 50), **side_tray(.32, .085))), (2.6, P(lean(SZ, 36, 22, 50), **side_tray(.33, .072))), (2.95, P(lean(SZ, 27, 18, 34), **side_tray(.24, .13, .23))), (3.5, lean(SZ, 14, 13, 28)), (3.95, lean(SZ, 21, 20, 50)), (4.3, lean(SZ, 21, 21, 51)), (5.0, SZ)])
def serve(t): return _sv(t) if t < 5.0 else rise(t - 5.0)
home('serve', 6.45, serve, False, both='tray', posture='kneel', events=[(.60, 'knee'), (2.45, 'put'), (3.95, 'bow')], scene=lambda t, h: [('box', tuple((a + b) / 2 for a, b in zip(h('R'), h('L'))) if t < 2.6 else (0, .33, .072), (.19, .14, .012), 'red'), ('ball', tuple((a + b) / 2 + c for a, b, c in zip(h('R'), h('L'), (0, 0, .05))) if t < 2.6 else (0, .33, .122), .05, 'white')])
BWK = Keys([(0, SZ), (.45, P(lean(SZ, 12, 10, 26), **H('L', (.12, .16, .18), (0, 0, -1), (.45, .85, -.3), .08, (.9, -.3, .1)), **H('R', (-.12, .16, .18), (0, 0, -1), (.45, .85, -.3), .08, (.9, -.3, .1)))), (1.0, SBOW), (1.75, moved(SBOW, sp=(1.5, 0, 0), hd=(1, 0, 0))), (2.35, P(lean(SZ, 10, 9, 14), **H('L', (.13, .13, .24), (0, 0, -1), (.4, .85, -.3), .08, (.9, -.3, .1)), **H('R', (-.13, .13, .24), (0, 0, -1), (.4, .85, -.3), .08, (.9, -.3, .1)))), (2.9, SZ)], lag=dict(hd=.04))
home('bow_sit', 2.9, BWK, False, posture='seiza', child=True, events=[(1.0, 'bow')])

# ---------------- brazier, company, laughter
WS = P(lean(SZ, 6, 10, 14), **H('L', (.105, .215, .47), (.1, .35, -1), (.05, .9, .35), .10, (.85, -.2, -.5)), **H('R', (-.105, .215, .47), (.1, .35, -1), (.05, .9, .35), .10, (.85, -.2, -.5)))
RUBH = P(WS, **H('L', (.021, .13, .56), (1, 0, 0), (0, .85, .5), .06, (.9, -.1, -.4)), **H('R', (-.021, .13, .56), (1, 0, 0), (0, .85, .5), .06, (.9, -.1, -.4)))
def warm_sit(t, T_=8.):
    r = plateau(t, 4.4, 6.9, .55); q = math.sin(2 * PI * 2.6 * t) * plateau(t, 4.9, 6.5, .25); turn = plateau(t, 1.6, 3.6, .5); a = P(WS, **H('L', (.105, .215, .47 + .03 * turn), (.1, .35 + 1.0 * turn * 0, -1 + 0 * turn), (.05, .9, .35), .10 + .12 * turn, (.85, -.2, -.5)), hd=(14 - 8 * turn, 16 * turn, 0)); p = mix(a, RUBH, r); return alive(add(p, lp=(0, .022 * q, .012 * q), rp=(0, -.022 * q, -.012 * q)), t / T_, 2)
home('warm_sit', 8., warm_sit, posture='seiza', child=True, scene=[('box', (0, .30, .15), (.17, .15, .15), 'wood'), ('box', (0, .30, .305), (.12, .10, .01), 'glow')])
OPEN = lambda s, x, f, z, c=.14: H(s, (x, f, z), (.35, -.25, .9), (.05, .95, .12), c, (.7, -.55, -.45)); ON = lambda s: {k: v for k, v in KNEE.items() if k[0] == s.lower() or k == 'g' + s.lower()}
T1 = LK(7., [(0, SZ), (.7, P(SZ, sp=(7, 3, 2), hd=(6, 3, 2), **OPEN('R', -.20, .12, .56))), (1.15, P(SZ, sp=(8, 4, 2), hd=(-1, 4, 2), **OPEN('R', -.25, .17, .52))), (1.6, P(SZ, sp=(7, 3, 2), hd=(7, 3, 0), **OPEN('R', -.18, .12, .55, .25))), (2.3, P(SZ, sp=(5, 0, 1), hd=(3, -3, 0), **H('R', (-.15, .06, .33), (0, 0, -1), (.4, .8, -.2), .15))), (3.2, P(SZ, hd=(9, -5, -3))), (3.7, P(SZ, hd=(1, -5, -3))), (4.2, P(SZ, hd=(8, -2, 0))), (5.1, P(SZ, sp=(9, -3, -2), hd=(4, 8, 0), **OPEN('L', .22, .14, .53))), (5.6, P(SZ, sp=(9, -4, -2), hd=(8, 6, 0), **OPEN('L', .26, .15, .49))), (6.4, P(SZ, hd=(1, 2, 0)))], lag=dict(hd=-.05, sp=.04))
home('sit_talk1', 7., lambda t: alive(T1(t), t / 7, 2, .8), auto=True, posture='seiza', child=True)
FAR = P(SZ, sp=(10, -6, -2), hd=(0, -12, 0), **H('R', (-.30, .26, .72), (.3, -.1, -.9), (-.05, .95, .25), .42, (.7, -.5, -.4)))
T2 = LK(7.6, [(0, SZ), (.6, P(SZ, sp=(-1, 0, 0), hd=(-5, 4, 4), hp=(0, -.305, -.640))), (1.3, FAR), (2.0, moved(FAR, rp=(-.03, .02, .03), hd=(-2, -5, 0))), (2.6, P(SZ, sp=(9, 0, 0), hd=(8, 4, 0), **OPEN('R', -.13, .13, .50, .3))), (3.3, P(SZ, sp=(10, 2, 0), hd=(4, 6, 3), **H('R', (-.05, .055, .56), (.2, -1, .1), (.85, .1, .35), .16, (.8, -.3, -.6)))), (4.1, P(SZ, sp=(11, 2, 0), hd=(12, 4, 4), **H('R', (-.05, .05, .555), (.2, -1, .1), (.85, .1, .35), .16, (.8, -.3, -.6)))), (5.0, P(SZ, hd=(3, 0, 0))), (5.7, P(SZ, hd=(1, 14, 0))), (6.1, P(SZ, hd=(1, -10, 0))), (6.5, P(SZ, hd=(2, 8, 0)))], lag=dict(hd=-.05, sp=.04))
home('sit_talk2', 7.6, lambda t: alive(T2(t), t / 7.6, 2, .8), posture='seiza', child=True)
CHIN = P(SZ, sp=(13, 6, 5), hd=(12, 2, 9), **H('R', (-.012, -.085, .822), (.05, -.85, .5), (.45, .10, .88), .62, (.15, .45, -.9)), **H('L', (-.075, .0, .555), (.0, -.25, .95), (.97, .05, .1), .30, (.8, .1, -.6)))
T3 = LK(8., [(0, CHIN), (1.0, P(CHIN, hd=(16, 2, 9))), (1.5, P(CHIN, hd=(10, 2, 8))), (2.1, P(CHIN, hd=(16, 1, 8))), (3.0, P(CHIN, hd=(10, 14, 4))), (3.9, P(CHIN, sp=(9, 3, 1), hd=(-2, 6, 2), **OPEN('R', -.20, .10, .62, .2))), (4.5, P(CHIN, sp=(8, 3, 0), hd=(3, 4, 0), **OPEN('R', -.27, .16, .55))), (5.1, P(CHIN, sp=(9, 3, 1), hd=(-3, 4, -3), **OPEN('R', -.22, .12, .58))), (6.3, P(CHIN, hd=(14, 0, 8))), (7.1, P(CHIN, hd=(9, -2, 10)))], lag=dict(hd=-.05))
home('sit_talk3', 8., lambda t: alive(T3(t), t / 8, 2, .8), auto=True, posture='seiza')
LA = P(SZ, sp=(-9, 0, 3), hd=(-20, 6, 5), hp=(0, -.305, -.638), **H('L', (.035, -.145, .510), (.1, -1, 0), (.95, .1, -.1), .22, (.9, -.3, -.4))); LF = P(SZ, sp=(27, 0, -3), hr=(4, 0, 0), hd=(26, 0, -4), **H('L', (.040, -.105, .470), (.1, -1, 0), (.95, .1, -.1), .22, (.9, -.3, -.4))); RUP = H('R', (-.21, .10, .52), (0, 0, -1), (.35, .85, .1), .14, (.8, -.3, -.4))
WIPE = P(SZ, sp=(10, 0, 0), hd=(14, 0, 4), **H('R', (-.075, -.03, .895), (.4, -.9, 0), (.5, .1, .85), .55, (.8, .1, -.6)))
LK_ = LK(6.4, [(0, LA), (.9, P(LA, **RUP)), (1.25, P(LF, **RUP)), (1.40, LF), (1.62, P(LF, **RUP)), (1.80, LF), (2.02, P(LF, **RUP)), (2.2, LF), (2.9, P(LF, sp=(20, 0, 0), hd=(16, 0, 0))), (3.6, WIPE), (3.9, moved(WIPE, rp=(-.02, .004, 0))), (4.2, WIPE), (5.0, P(SZ, sp=(5, 0, 0), hd=(4, 8, 3))), (5.7, P(LA, sp=(-4, 0, 1), hd=(-10, 6, 4)))])
def laugh(t):
    k = .4 + .6 * plateau(t, .2, 3.1, .5) + .5 * (1 - sm(0, .4, t)) + .6 * sm(5.6, 6.4, t); q = math.sin(2 * PI * 5 * t) * min(1, k); return add(LK_(t), sp=(1.5 * q, 0, 0), cl=(3 * q, 0), cr=(3 * q, 0), hd=(1.3 * q, 0, 0), hp=(0, 0, .003 * q))
home('laugh', 6.4, laugh, posture='seiza', child=True, events=[(.1, 'laugh'), (1.40, 'slap'), (1.80, 'slap'), (2.2, 'slap')])
def clp(g, z=.66, f=.12): return {**H('L', (.020 + g, f, z), (1, .0, .0), (0, .75, .65), .06, (.9, -.2, -.4)), **H('R', (-.020 - g, f - .01, z), (1, .0, .0), (0, .70, .7), .06, (.9, -.2, -.4))}
def clap(t, T_=3.6):
    """six claps, the last two softer"""
    ts = (.30, .75, 1.20, 1.65, 2.10, 2.75); hit = max(bump(((t - c + 1.8) % T_) - 1.8, 0, .22) for c in ts); g = .125 * (1 - hit) ** 1.3; u = t / T_; b = sn(u, 8, .1); return alive(P(SZ, sp=(6 + 1.2 * b, 0, 1.5 * sn(u)), hd=(-2 + 2.0 * b, 8 * sn(u, 1, .2), 3 * sn(u)), cl=(3, 6), cr=(3, 6), **clp(g, .66 + .012 * b)), u, 1, .5)
home('clap', 3.6, clap, posture='seiza', child=True, events=[(x, 'clap') for x in (.30, .75, 1.20, 1.65, 2.10, 2.75)])
PR = P(SZ, sp=(11, 0, 0), hd=(24, 0, 0), **H('L', (.0205, .045, .69), (1, 0, 0), (0, .35, .95), .02, (.9, -.1, -.5)), **H('R', (-.0205, .045, .69), (1, 0, 0), (0, .35, .95), .02, (.9, -.1, -.5)))
PK = LK(9., [(0, PR), (2.2, PR), (3.3, P(PR, hr=(12, 0, 0), sp=(20, 0, 0), hd=(48, 0, 0), lp=(.0205, .115, .60), rp=(-.0205, .115, .60))), (4.1, P(PR, hr=(12, 0, 0), sp=(21, 0, 0), hd=(50, 0, 0), lp=(.0205, .115, .60), rp=(-.0205, .115, .60))), (5.4, PR), (7.4, P(PR, hd=(20, 0, 0)))])
def kneel_pray(t): r = plateau(t, 5.6, 8.8, .5) * math.sin(2 * PI * 1.5 * t); return alive(add(PK(t), rp=(0, .006 * r, .006 * r), lp=(0, -.006 * r, -.006 * r)), t / 9, 2, .8, .6)
home('kneel_pray', 9., kneel_pray, L='beads', posture='seiza', child=True, events=[(3.4, 'bow')])
def pet_lap(t, T_=7.2):
    """the cat sleeps across the thighs, its head at the left hand; long strokes with a scratch between two"""
    a = curve([(0, 0.), (1.3, 1.), (1.75, 1.), (2.3, 0.), (3.6, 1.), (4.1, .9), (4.7, .0), (5.0, .06), (5.25, 0.), (5.5, .06), (5.75, 0.), (6.6, .06)], t, T_); up = curve([(0, 0.), (1.2, .0), (1.8, .055), (2.3, 0.), (3.5, 0.), (4.2, .055), (4.7, 0.), (7.1, 0.)], t, T_); return alive(P(SZ, sp=(13, 0, 0), hd=(30, 6 - 8 * a, 5), **H('R', (.07 - .25 * a, .055 + .015 * a, .452 + up - .02 * a), (-.1 - .3 * a, .0, -1), (.75, .65, -.1), .20 + .12 * (a < .1), (.85, -.3, -.3)), **H('L', (.215, .035, .400), (.55, -.1, -.75), (.25, .9, -.3), .30, (.85, -.3, -.4))), t / T_, 2)
home('pet_lap', 7.2, pet_lap, posture='seiza', child=True, events=[(.2, 'purr'), (3.0, 'purr')], scene=[('rod', (.10, .02, .355), (-.13, .02, .345), .062, 'black'), ('ball', (.165, .03, .37), .045, 'black')])

# ---------------- the baby in the arms (seated), comforting, combing, telling
def cradle(dz=0., dx=0., h=0., pat=0.):
    """the left forearm carries the back and the head lies in the elbow; the right hand under the legs, or patting"""
    return {**H('L', (-.075 + dx, .115 + h, .545 + dz), (.05, -.65, .8), (.95, .20, .05), .30, (.75, .15, -.65)), **H('R', (-.135 + dx, .155 + h - .02 * pat, .635 + dz + .02 * pat), (.25, -.75, -.55), (.85, .45, .1), .24, (.85, -.05, -.5))}
def baby_scene(t, h, o=(0, 0, 0)): a = h('L', 0, -.02); return [('rod', tuple(A(a) + [.03, -.025, .075]), tuple(A(a) + [.21, -.035, .115]), .062, 'white'), ('ball', tuple(A(a) + [.285, -.045, .155]), .062, 'skin')]
def baby_rock(t, T_=6.4):
    u = t / T_; s = sn(u, 2); pat = pulses(t, T_, (3.5, 4.1, 4.7, 5.3), .22); return alive(P(SZ, hp=(.012 * s, -.305, -.645), hr=(-3, 2.5 * s, 2.2 * s), sp=(9, 4 * s, 1.5 * s), hd=(27 + 2 * sn(u), 14 + 3 * s, 7), **cradle(.006 * sn(u, 4, .1), .022 * s, 0, pat)), u, 2, .7, .5)
home('baby_rock', 6.4, baby_rock, both='baby', posture='seiza', scene=baby_scene, events=[(.1, 'hum')])
CB = P(SZ, sp=(9, 0, 0), hd=(16, 0, 0), **H('L', (.115, .215, .66), (.75, .1, -.3), (.2, .9, .1), .22, (.85, -.3, -.4)))
def comb(z, f, tilt=0.): return H('R', (-.075, f, z), (.35, .10, -.85), (.75, .55 + tilt, -.10), .42, (.85, -.3, -.3))
CK = LK(6., [(0, P(CB, **comb(.80, .235))), (.35, P(CB, **comb(.80, .250))), (1.35, P(CB, **comb(.50, .205), hd=(24, 0, 2))), (1.65, P(CB, **comb(.50, .145), hd=(23, 0, 2))), (2.2, P(CB, **comb(.80, .20))), (2.5, P(CB, **comb(.80, .25))), (3.1, P(CB, **comb(.66, .225), hd=(22, 0, 4))), (3.25, P(CB, **comb(.675, .22), hd=(24, 0, 6))), (3.4, P(CB, **comb(.65, .225), hd=(24, 0, 6))), (4.3, P(CB, **comb(.48, .205), hd=(26, 0, 2))), (4.6, P(CB, **comb(.48, .145), hd=(22, 0, 0))), (5.4, P(CB, **comb(.74, .18), hd=(12, 12, 6), sp=(7, 5, 2)))])
home('comb_hair', 6., lambda t: alive(CK(t), t / 6, 2, .8), R='comb', posture='seiza', events=[(.4, 'comb'), (2.6, 'comb')], scene=[('rod', (0, .35, .15), (0, .37, .48), .10, 'cloth'), ('ball', (0, .37, .64), .10, 'dark')])
TELL = P(SZ, sp=(10, 0, 0), hd=(6, 0, 0), **OPEN('L', .20, .14, .56), **OPEN('R', -.20, .14, .56)); BIG = P(SZ, hp=(0, -.295, -.628), sp=(-4, 0, 0), hd=(-8, 0, 0), cl=(8, -4), cr=(8, -4), **H('L', (.50, .08, .92), (.5, .5, .4), (-.35, .5, .75), .06, (.8, -.4, -.4)), **H('R', (-.50, .08, .92), (.5, .5, .4), (-.35, .5, .75), .06, (.8, -.4, -.4)))
HUSH = P(SZ, hr=(4, 0, 0), sp=(22, 0, 0), hd=(12, 0, 0), **H('R', (-.055, .085, .80), (.65, -.7, 0), (.25, .15, .95), .50, (.7, .1, -.7)), **H('L', (.18, .17, .42), (.1, .1, -1), (.2, .9, .1), .1, (.8, -.4, -.4)))
TK = LK(11., [(0, TELL), (.8, moved(TELL, lp=(.05, .04, .03), rp=(-.05, .04, .03), hd=(-3, 6, 0))), (1.6, moved(TELL, hd=(3, 10, 0))), (2.4, P(lean(SZ, 6, 12, 8), **OPEN('R', -.10, .24, .50, .5), **ON('L'))), (3.2, P(lean(SZ, 7, 13, 6), **OPEN('R', -.18, .28, .56), hd=(4, -14, 0), **ON('L'))), (4.2, BIG), (5.0, moved(BIG, hd=(-3, 6, 0), lp=(.02, .0, .02), rp=(-.02, 0, .02))), (6.0, HUSH), (7.6, moved(HUSH, hd=(-2, 16, 0))), (8.1, moved(HUSH, hd=(-2, -14, 0))), (9.0, P(TELL, hd=(2, 0, 3))), (10., P(TELL, hd=(8, 0, 0), **clp(.12, .55, .12)))], lag=dict(hd=-.05))
home('tell_story', 11., lambda t: alive(TK(t), t / 11, 3, .8), auto=True, posture='seiza', events=[(4.2, 'big'), (6.1, 'hush')])

# ---------------- at ease on the floor
CR = LK(9., [(0, CROSS), (2.4, P(CROSS, hd=(3, 16, 2), sp=(16, 3, 1))), (3.6, P(CROSS, hd=(5, 14, 0), sp=(17, 3, 1))), (4.1, P(CROSS, hd=(9, 8, 5), sp=(18, 2, 2), cr=(3, 0), **H('R', (-.27, .02, .66), (.9, -.3, .1), (.15, .35, .92), .30, (.75, .3, -.5)))), (4.6, P(CROSS, hd=(12, 6, 8), sp=(19, 2, 3), cr=(4, 0), **H('R', (-.105, -.175, .735), (1, .1, -.1), (.35, -.60, .70), .45, (.75, .6, -.25)))), (5.9, P(CROSS, hd=(12, 6, 8), sp=(19, 2, 3), cr=(4, 0), **H('R', (-.105, -.175, .735), (1, .1, -.1), (.35, -.60, .70), .45, (.75, .6, -.25)))), (6.35, P(CROSS, hd=(9, 8, 5), sp=(18, 2, 2), cr=(3, 0), **H('R', (-.27, .02, .66), (.9, -.3, .1), (.15, .35, .92), .30, (.75, .3, -.5)))), (7.0, P(CROSS, hd=(2, -6, 0))), (8.0, P(CROSS, hd=(5, -10, -1)))], lag=dict(hd=-.05))
def sit_cross(t): q = math.sin(2 * PI * 3 * t) * plateau(t, 4.7, 5.8, .2); return alive(add(CR(t), rp=(.004 * q, 0, .010 * q), gr=(.10 * q,)), t / 9, 2, 1.2, 1.5)
home('sit_cross', 9., sit_cross, posture='cross')
def sit_knees(t, T_=8.): u = t / T_; s = sn(u, 2, .1); return alive(P(KUP, hp=(0, -.16 + .008 * s, -.805), hr=(-10 + 2.2 * s, 0, 0), sp=(38, 0, 1.5 * sn(u)), hd=(6 + 2 * s, loops(T_, [(0, 0.), (1.6, 0.), (2.4, 22.), (4.2, 20.), (5.0, -8.), (7.0, -4.)], t), 5 * sn(u, 1, .2)), lp=(.030, .285, .300), rp=(-.055, .270, .315)), u, 2, .8, .5)
home('sit_knees', 8., sit_knees, posture='floor', child=True)
