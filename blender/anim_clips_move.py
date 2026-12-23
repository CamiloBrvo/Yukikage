"""Locomotion, air, swimming. Channels and spaces: see anim_kit.py."""
from anim_kit import *

ARM = dict(al=(3, 14, 10, 18, 12, 8, 0), ar=(3, 14, 10, 18, 12, 8, 0))
REST_POSE = P(STAND, hp=(.018, .004, -.007), hr=(0, 4, -1.6), sp=(1.5, -3, 2.2), fl=(.125, .055, 0, 14, 0, 0, 0), fr=(-.105, -.045, 0, -14, 0, 0, 0), kl=(4,), **ARM)


def idle(t, T=4.0):
    u = t / T; b = sn(u, 1, .05); br = .5 - .5 * cs(u, 1); w = sn(u, 1, .30)                                                # one deep breath, slow sway of the weight
    return add(REST_POSE, hp=(.006 * w, .004 * sn(u, 1, .1), -.004 - .004 * b), hr=(.3 * b, .5 * w, -.5 * w), sp=(-1.6 * br, -.5 * w, .6 * w), hd=(1.0 * br - .5, .8 * w, .3 * w), cl=(2.4 * br, -.8 * br), cr=(2.4 * br, -.8 * br),
               al=(-1.2 * br, 1.6 * br, 0, 1.6 * sn(u, 1, .2), 0, 1.2 * sn(u, 1, .28), 0), ar=(-1.2 * br, 1.6 * br, 0, 1.6 * sn(u, 1, .22), 0, 1.2 * sn(u, 1, .30), 0), gl=(.05 * sn(u, 1, .3),), gr=(.05 * sn(u, 1, .4),))


LOOK = None
def idle_look(t):
    global LOOK
    if LOOK is None:
        a = REST_POSE; on = on_saya(a['hp'], a['hr'], .03); h1 = dict(on); L = P(a, hp=(.03, .01, -.02), hr=(0, 9, -2.4), sp=(-1, 12, 2), hd=(-4, 46, 3), gl=(.75,), **h1); Rr = P(a, hp=(-.028, .005, -.02), hr=(0, -4, 2), sp=(-1, -11, -2), hd=(-7, -40, -3), gl=(.75,), **h1)
        LOOK = Keys([(0, a), (.55, P(mix(a, L, .35), hd=(6, 8, 0))), (1.15, L), (2.0, add(L, hd=(-2, 5, 0), hp=(.004, 0, .004))), (2.75, Rr), (3.6, add(Rr, hd=(-3, -5, 0))), (4.35, P(mix(a, Rr, .2), hd=(5, 0, 0), lw=(0,), gl=(.35,))), (5.0, a)], lag=dict(sp=.05, hp=.10, hr=.08, lp=.1, lq=.1, lw=.02))
    p = LOOK(t); br = .5 - .5 * cs(t / 2.5); return add(p, sp=(-1.4 * br, 0, 0), cl=(2 * br, 0), cr=(2 * br, 0))


def walk(t, T=28 / 30, V=1.5):
    u = t / T; d = .59; st = V * T * d; s = lambda x, k=1: cs(u, k, x)
    return P(STAND, hp=(.024 * s(.31), .008 * sn(u, 2, .1), -.046 - .018 * s(.045, 2)), hr=(2.2 + .8 * sn(u, 2, .05), -5.5 * s(.02), -2.6 * s(.20)), sp=(1.5 - 1.2 * sn(u, 2, .10), 10 * s(.05), 3.6 * s(.22)), hd=(1.2 + .9 * s(.12, 2), .8 * s(.05), .5 * s(.25)),
        fl=step(u, d, st, (.085, -.03), 1, .08, yaw=7, out=.012, off=60, heeloff=.5, fold=24), fr=step(u + .5, d, st, (-.085, -.03), -1, .08, yaw=-7, out=.012, off=60, heeloff=.5, fold=24), cl=(.8 * s(.1, 2), -3 * s(.04)), cr=(.8 * s(.1, 2), 3 * s(.04)),
        al=(2 - 17 * s(.05), 15, 12, 20 - 9 * s(.12), 14, 8 - 6 * s(.17), 0), ar=(2 + 19 * s(.05), 13, 12, 20 + 10 * s(.12), 14, 8 + 6 * s(.17), 0), gl=(.32 + .05 * s(.2),), gr=(.32 - .05 * s(.2),))


def runner(u, d, st, V, *, lean, bob, z, ctr, lift, yaw, hy, cy, arm, el, off, strike, fold, side=.05, roll=3., abd=15, tw=22, fist=.55, peak=.44):
    """jog and sprint. Left contact at u = 0; lowest just after midstance, highest in the middle of the flight"""
    s = lambda x, k=1: cs(u, k, x); mid = d / 2 + .015
    f = lambda q, m: step(q, d, st, (m * side, ctr), m, lift, strike=strike, off=off, fold=fold, yaw=yaw * m, out=.01, peak=peak, heeloff=.42, flat=.22)
    return P(STAND, hp=(.014 * s(mid), .012 * sn(u, 2, .05), z - bob * s(mid, 2)), hr=(lean * .55 + 2.5 * sn(u, 2, mid - .04), -hy * s(.0), -roll * s(mid - .02)), sp=(lean * .45 - 2.2 * sn(u, 2, mid + .02), (hy + cy) * s(.03), roll * 1.2 * s(mid)), hd=(lean * .22 + 1.6 * s(mid + .05, 2), 1.5 * s(.05), .8 * s(mid)),
        fl=f(u, 1), fr=f(u + .5, -1), cl=(2 + 1.5 * s(mid + .04, 2), -5 * s(.03)), cr=(2 + 1.5 * s(mid + .04, 2), 5 * s(.03)),
        al=(-8 - arm * s(.04), abd + 4, tw - 6 * s(.06), el - 16 * s(.10), 22, 4 - 7 * s(.16), 0), ar=(-8 + arm * s(.04), abd, tw + 6 * s(.06), el + 16 * s(.10), 22, 4 + 7 * s(.16), 0), gl=(fist,), gr=(fist,))


JOG_T, SPR_T = 20 / 30, 18 / 30
def jog(t): return runner(t / JOG_T, .34, 3.6 * JOG_T * .34, 3.6, lean=11, bob=.034, z=-.068, ctr=-.06, lift=.24, yaw=5, hy=8, cy=9, arm=27, el=62, off=64, strike=-9, fold=54)
def sprint(t): return runner(t / SPR_T, .215, 6.6 * SPR_T * .215, 6.6, lean=24, bob=.040, z=-.092, ctr=-.125, lift=.40, yaw=3, hy=11, cy=12, arm=43, el=78, off=68, strike=4, fold=70, side=.04, roll=3.5, fist=.8, abd=17)


def walk_back(t, T=32 / 30, V=1.3):
    u = t / T; d = .64; st = V * T * d; s = lambda x, k=1: cs(u, k, x)
    return P(STAND, hp=(.024 * s(.32), -.004, -.062 - .012 * s(.05, 2)), hr=(4, 5 * s(.02), -2 * s(.22)), sp=(3, -8 * s(.05), 2.6 * s(.22)), hd=(3, 0, 0), fl=step(u, d, st, (.10, -.02), 1, .07, (0, -1), strike=24, off=-13, fold=6, yaw=9, heeloff=.7), fr=step(u + .5, d, st, (-.10, -.02), -1, .07, (0, -1), strike=24, off=-13, fold=6, yaw=-9, heeloff=.7),
        al=(3 + 11 * s(.05), 16, 12, 24 + 5 * s(.1), 14, 8, 0), ar=(3 - 11 * s(.05), 14, 12, 24 - 5 * s(.1), 14, 8, 0))


def strafe_l(t, T=1.0, V=1.5):
    """the pelvis turns into the direction of travel, the chest and the eyes stay on the front"""
    u = t / T; d = .62; st = V * T * d; s = lambda x, k=1: cs(u, k, x); y = 52; a = math.radians(y); c, n = math.cos(a), math.sin(a); L = (c * .085, n * -.0 + .085 * -n); R = (-c * .085, .085 * n)
    return P(STAND, hp=(.0, .018 * s(.31) * -1 * .5, -.068 - .015 * s(.045, 2)), hr=(2, y - 5 * s(.02), -2.4 * s(.2)), sp=(3, -34 + 8 * s(.05), 3 * s(.22) - 2), hd=(1, 3, 0), fl=step(u, d, st, L, 1, .08, (1, 0), yaw=66, off=40), fr=step(u + .5, d, st, R, -1, .08, (1, 0), yaw=52, off=40),
        al=(6 - 13 * s(.05), 18, 12, 28 - 8 * s(.12), 14, 8, 0), ar=(6 + 13 * s(.05), 16, 12, 28 + 8 * s(.12), 14, 8, 0))
def strafe_r(t): return mirror(strafe_l((t + .5) % 1.0))


TURN = (0., 0., 90., 0.)
def turn_root(t): return (0, 0, 90 * sm(.06, .52, t))
TK = None
def turn_l(t):
    """two steps on the spot, the eyes lead"""
    global TK
    if TK is None:
        a = REST_POSE; Z = P(relative(a, (0, 0, -90, 0)), lp=a['lp'], rp=a['rp'], lq=a['lq'], rq=a['rq'])
        q1 = P(a, hp=(-.045, 0, -.03), hr=(2, 24, 2), sp=(2, 16, -2), hd=(2, 52, 0), fl=(.13, .0, .055, 46, 16, 0, 0)); q2 = P(a, hp=(.02, -.01, -.035), hr=(2, 62, -1), sp=(2, 14, 1), hd=(1, 88, 0), fl=(.105, -.11, 0, 100, 0, 0, 0), fr=(-.08, .01, .02, 6, 26, 0, 0)); q3 = P(a, hp=(.055, -.03, -.028), hr=(1, 84, -2), sp=(1, 6, 1), hd=(1, 92, 0), fl=(.09, -.13, 0, 103, 0, 0, 0), fr=(.0, .16, .05, 60, 12, 0, 0))
        TK = Keys([(0, a), (.14, q1), (.28, q2), (.42, q3), (.60, Z)])
    return TK(t)
TR = None
def turn_r(t):
    """the same steps to the right, from and to the idle stance (which is not symmetrical)"""
    global TR
    if TR is None: turn_l(0); a = REST_POSE; TR = Keys([(0, a), (.14, mirror(TK.K[1])), (.28, mirror(TK.K[2])), (.42, mirror(TK.K[3])), (.60, relative(a, (0, 0, 90, 0)))])
    return TR(t)


# ------------------------------------------------------------------ air
AIR = P(STAND, hp=(0, 0, .02), hr=(6, 0, 0), sp=(4, 0, 0), hd=(6, 0, 0), kl=(6,), kr=(6,), gl=(.3,), gr=(.3,))
UPJ = P(AIR, hp=(0, .02, .03), hr=(4, -8, 0), sp=(-4, 10, 0), hd=(-6, 0, 0), fl=(.10, -.16, -.02, 3, 50, 0, 0), fr=(-.10, .22, .30, -3, 20, 0, 0), al=(48, 26, 10, 48, 10, 0, 0), ar=(-28, 26, 14, 36, 10, 0, 0), cl=(8, 6), cr=(4, -4), gl=(.5,), gr=(.5,))
APEX = P(AIR, hp=(0, 0, .02), hr=(10, -5, 0), sp=(8, 6, 0), hd=(4, 0, 0), fl=(.11, -.20, .20, 5, 48, 0, 0), fr=(-.11, .20, .34, -5, 12, 0, 0), al=(26, 48, 6, 40, 6, 0, 0), ar=(2, 48, 8, 40, 6, 0, 0), cl=(8, 0), cr=(8, 0))
FALL = P(AIR, hp=(0, 0, .0), hr=(8, -3, 0), sp=(6, 3, 0), hd=(14, 0, 0), fl=(.13, -.10, .16, 6, 34, 0, 0), fr=(-.12, .16, .24, -6, 22, 0, 0), al=(18, 62, 0, 34, 0, -6, 0), ar=(4, 60, 0, 38, 0, -6, 0), cl=(11, 0), cr=(11, 0))
JK = Keys([(0, P(AIR, hp=(0, -.01, -.13), hr=(16, -2, 0), sp=(12, 0, 0), hd=(2, 0, 0), fl=(.11, -.10, 0, 5, 14, 0, 0), fr=(-.11, .06, 0, -5, 4, 0, 0), al=(-38, 18, 8, 30, 10, 0, 0), ar=(-38, 18, 8, 30, 10, 0, 0))),
           (.12, UPJ), (.30, mix(UPJ, APEX, .5)), (.52, APEX), (.60, APEX)], lag=dict(hd=.02, al=.015, ar=.025))
def jump(t): return JK(t)
def fall(t, T=.8):
    u = t / T; s = lambda x, k=1: sn(u, k, x)
    return add(FALL, hr=(1.2 * s(.1), 1.5 * s(.3), 0), sp=(-1.5 * s(.2), 0, 1.2 * s(.4)), hd=(1 * s(.3), 0, 0), al=(9 * s(0), 7 * s(.25), 0, 6 * s(.1), 0, 5 * s(.2), 0), ar=(9 * s(.45), 7 * s(.75), 0, 6 * s(.5), 0, 5 * s(.6), 0), fl=(0, .035 * s(.1), .02 * s(.3), 0, 5 * s(.2), 0, 0), fr=(0, .035 * s(.6), .02 * s(.8), 0, 5 * s(.7), 0, 0))
SQ = P(REST_POSE, hp=(.01, -.05, -.26), hr=(24, 2, 0), sp=(16, 0, 0), hd=(8, 0, 0), fl=(.14, .07, 0, 14, 0, 0, 0), fr=(-.13, -.05, 0, -16, 6, 0, 0), kl=(10,), kr=(10,), al=(-14, 30, 10, 34, 10, 0, 0), ar=(-10, 30, 10, 34, 10, 0, 0), cl=(3, 0), cr=(3, 0))
LK = Keys([(0, P(SQ, hp=(.005, -.01, -.06), hr=(9, 0, 0), sp=(6, 0, 0), hd=(12, 0, 0), fl=(.13, .07, 0, 12, 12, 0, 0), fr=(-.12, -.03, 0, -14, 16, 0, 0), al=(12, 52, 4, 32, 4, 0, 0), ar=(6, 52, 4, 32, 4, 0, 0))), (.10, SQ), (.17, add(SQ, hp=(0, 0, .015), al=(8, -4, 0, 4, 0, 0, 0), ar=(8, -4, 0, 4, 0, 0, 0))), (.36, add(REST_POSE, hp=(0, 0, -.018), sp=(4, 0, 0), hd=(3, 0, 0))), (.50, REST_POSE)], lag=dict(sp=.015, hd=.03, al=.03, ar=.035))
def land(t): return LK(t)
KN = P(REST_POSE, hp=(.0, -.12, -.52), hr=(30, 16, 0), sp=(24, 6, -6), hd=(6, -4, 0), fl=(.17, .20, 0, 14, 0, 0, 0), fr=(-.15, -.36, 0, -6, 52, 0, 0), kl=(12,), kr=(16,), rp=(-.23, .28, .05), rq=grip('R', (.75, .55, 0), (-.55, .75, -.12)), rw=(1,), re=(-.7, -.5, .1), al=(-40, 38, 0, 28, 0, 0, 0), gr=(.05,), gl=(.4,), cl=(4, -6), cr=(0, 6))
HK = Keys([(0, P(SQ, hp=(.005, -.05, -.12), hr=(10, 0, 0), sp=(6, 0, 0), hd=(12, 0, 0), fl=(.17, .20, 0, 14, 0, 0, 0), fr=(-.15, -.36, 0, -6, 40, 0, 0), al=(12, 56, 4, 32, 4, 0, 0), ar=(6, 52, 4, 32, 4, 0, 0), rp=KN['rp'], rq=KN['rq'], re=KN['re'])), (.12, KN), (.20, add(KN, hp=(0, 0, .015), sp=(3, 0, 0), hd=(8, 0, 0))), (.42, add(KN, hp=(0, 0, .02), sp=(-4, 0, 0), hd=(-16, 0, 0), al=(12, -8, 0, 0, 0, 0, 0))), (.62, P(SQ, hp=(.02, 0, -.24), hd=(4, 0, 0), fr=(-.14, -.20, 0, -10, 24, 0, 0), rp=(-.24, .30, .55), rq=KN['rq'], rw=(0,))), (.86, add(REST_POSE, hp=(0, 0, -.02), sp=(4, 0, 0))), (1.0, REST_POSE)], lag=dict(hd=.02, al=.03))
def land_hard(t): return HK(t)


ROLL_D = .8
def roll_root(t): return (4.5 * (.55 * t / ROLL_D + .45 * sm(0, ROLL_D * .94, t)), 0)
def roll_pose(t, z):
    """dive on the hands, round back on the ground, feet back under the body, out into a run"""
    a = 360 * sm(-.02, .60, t) ** 1.12; k = sm(.0, .16, t) * (1 - sm(.52, .80, t)); o = sm(.40, .56, t); g = 1 - sm(.0, .2, t)
    p = P(STAND, hp=(-.02 * k, -.02 * k, z), hr=(a + 8 * (1 - k), 0, 10 * k * (1 - o)), sp=(8 + 78 * k * (1 - .45 * o), 0, -8 * k), hd=(a + 6 + k * (112 - 66 * o), 0, 0), al=(-10 * (1 - k) + 96 * k - 40 * o * k, 20, 30 * k, 40 + 36 * k + 14 * o * k, 20, 0, 0), ar=(20 * (1 - k) + 96 * k - 40 * o * k, 22, 30 * k, 40 + 36 * k + 14 * o * k, 20, 0, 0), cl=(4 * k, 16 * k), cr=(4 * k, 16 * k), gl=(.35,), gr=(.35,), kl=(10,), kr=(10,))
    q = P(p, fl=on_hips(p, 'L', (.10, .27, -.40), 16), fr=on_hips(p, 'R', (-.10, .20, -.36), 22)); i, e = 1 - sm(.05, .20, t), sm(.44, .57, t); w = max(i, e)
    if w > 0:                                                              # feet on the ground before and after the turn; the ground runs back under them
        v = 4.9; x = max(0., t - .57)
        G = dict(fl=(.09, .10 - v * t, .0, 4, min(78, 480 * t), 0, 0), fr=(-.09, .32 - v * t, 0., -4, min(60, 380 * max(0, t - .04)), 0, 0)) if t < .35 else dict(fl=(.09, .05 + 2.2 * (t - .57), .02 + 1.1 * x * (t > .57), 4, 360 + 24 + 90 * x, 0, 0), fr=(-.09, .30 - v * .72 * (t - .57), 0, -4, 360 + max(0, t - .60) * 170, 0, 0))
        for f in ('fl', 'fr'): q[f] = tuple(x + (y - x) * w for x, y in zip(q[f], G[f]))
    for f in ('fl', 'fr'):
        if q[f][4] > 270: q[f] = (*q[f][:4], q[f][4] - 360, *q[f][5:])
    return q
RZ = None
def roll(t):
    """the height of the pelvis comes from the contact of the body with the ground"""
    global RZ
    if RZ is None:
        raw = []
        for i in range(25): x = i / 30; k = sm(.07, .17, x) * (1 - sm(.50, .60, x)); c = curve([(0, -.10), (.10, -.33), (.17, -.45), (.5, -.55), (.60, -.36), (.70, -.17), (.8, -.075)], x); low = lowest(solve(roll_pose(x, c), '_fit')); raw.append(c - k * low)
        w = np.array([.06, .24, .4, .24, .06]); RZ = [float((w * [raw[min(24, max(0, i + j))] for j in range(-2, 3)]).sum()) if 0 < i < 24 else raw[i] for i in range(25)]
    return roll_pose(t, spline([i / 30 for i in range(25)], [[z] for z in RZ], t)[0])


def slide_snow(t, T=1.2):
    u = t / T; s = lambda x, k=1: sn(u, k, x)
    return P(STAND, hp=(.02 + .012 * s(.1), -.13, -.30 + .012 * s(.2, 2)), hr=(4, -42 + 2 * s(.3), 0), sp=(20 + 1.5 * s(.1, 2), 22, 4 + 2 * s(.2)), hd=(4, -4, 0), fl=(.10, .36, 0, -12, -5, 0, 0), fr=(-.12, -.32, 0, -62, 2, 0, 0), kl=(6,), kr=(4,),
        al=(48 + 6 * s(.1), 44 + 5 * s(.3), 0, 32 + 5 * s(.2), 0, -8, 0), ar=(-20 + 7 * s(.5), 62 + 6 * s(.7), 0, 30 + 5 * s(.6), 0, -8, 0), cl=(6, 4), cr=(8, 0), gl=(.15,), gr=(.15,))


# ------------------------------------------------------------------ water: the surface is 1.42 above the root in both clips
def swim_idle(t, T=1.6):
    u = t / T; p = P(STAND, hp=(0, -.02, .035 + .022 * sn(u, 2, .1)), hr=(10, 3 * sn(u), 0), sp=(6, -3 * sn(u), 0), hd=(-3 + 2 * sn(u, 2, .2), 0, 0), gl=(.08,), gr=(.08,), cl=(8, 0), cr=(8, 0))
    a = lambda q: (30 + 14 * sn(q, 1), 52 + 16 * cs(q, 1), 0, 46 + 14 * sn(q, 1, .2), 60 + 30 * sn(q, 1, .25), 0, 0); f = lambda m, q: (m * .15 + m * .07 * sn(q), -.05 + .12 * cs(q), .14 + .09 * sn(q, 1, .1), m * 14, 52 + 12 * sn(q, 1, .3), 0, 0)
    return P(p, al=a(u), ar=a(u + .5), fl=f(1, u), fr=f(-1, u + .5), kl=(14,), kr=(14,))
SW = None
def swim(t, T=1.4):
    """breaststroke, the head stays out of the water"""
    global SW
    if SW is None:
        def K(z, pit, back, head, arm, leg, spread, fp, knee, fist=.05):
            p = P(STAND, hp=(0, -.10, z), hr=(pit, 0, 0), sp=(back, 0, 0), hd=(head, 0, 0), gl=(fist,), gr=(fist,), cl=(6, 6), cr=(6, 6), al=arm, ar=arm, kl=(knee,), kr=(knee,)); return P(p, fl=on_hips(p, 'L', (.092 + spread, leg[0], leg[1]), fp), fr=on_hips(p, 'R', (-.092 - spread, leg[0], leg[1]), fp))
        glide = K(.36, 80, -18, 22, (158, 8, 0, 8, 60, 0, 0), (-.06, -.83), .0, 62, 4); catch = K(.35, 78, -18, 20, (138, 40, 0, 20, 70, 10, 0), (-.05, -.82), .02, 62, 4); pull = K(.40, 68, -20, 6, (78, 62, 20, 84, 50, 10, 0), (.0, -.66), .06, 50, 20); gather = K(.40, 66, -16, 4, (62, 14, 40, 112, 40, 0, 0), (.08, -.44), .14, 0, 42); kick = K(.36, 76, -16, 16, (128, 8, 10, 40, 50, 0, 0), (-.02, -.70), .26, 14, 20)
        SW = Keys([(0, glide), (.22, catch), (.52, pull), (.74, gather), (.98, kick), (1.16, glide)], loop=T)
    return SW(t)


clip('idle', 4.0, idle, True); clip('idle_look', 5.0, idle_look); clip('walk', 28 / 30, walk, True, 1.5, [(.02, 'step_l'), (.487, 'step_r')]); clip('jog', JOG_T, jog, True, 3.6, [(.02, 'step_l'), (.353, 'step_r')]); clip('sprint', SPR_T, sprint, True, 6.6, [(.015, 'step_l'), (.315, 'step_r')])
clip('walk_back', 32 / 30, walk_back, True, 1.3, [(.02, 'step_l'), (.553, 'step_r')]); clip('strafe_l', 1.0, strafe_l, True, 1.5, [(.02, 'step_l'), (.52, 'step_r')]); clip('strafe_r', 1.0, strafe_r, True, 1.5, [(.02, 'step_l'), (.52, 'step_r')])
clip('turn_l', .6, turn_l, root=turn_root, events=[(.28, 'step_l'), (.52, 'step_r')]); clip('turn_r', .6, lambda t: turn_r(t), root=lambda t: (0, 0, -90 * sm(.06, .52, t)), events=[(.28, 'step_r'), (.52, 'step_l')])
clip('jump', .6, jump); clip('fall', .8, fall, True); clip('land', .5, land, events=[(0., 'step_l')]); clip('land_hard', 1.0, land_hard, events=[(0., 'step_l')]); clip('roll', ROLL_D, roll, root=None, speed=0, events=[(.10, 'ground'), (.62, 'step_l')]); CLIPS['roll']['path'] = roll_root
clip('slide_snow', 1.2, slide_snow, True, 5.0); clip('swim_idle', 1.6, swim_idle, True); clip('swim', 1.4, swim, True, 1.4, [(.40, 'stroke')])
