"""Locomotion, air, swimming. Channels and spaces: see anim_kit.py."""
from anim_kit import *

ARM = dict(al=(3, 14, 10, 18, 12, 8, 0), ar=(3, 14, 10, 18, 12, 8, 0))
REST_POSE = P(STAND, hp=(.018, .004, -.007), hr=(0, 4, -1.6), sp=(1.5, -3, 2.2), fl=(.125, .055, 0, 14, 0, 0, 0), fr=(-.105, -.045, 0, -14, 0, 0, 0), kl=(4,), **ARM)


def breath(u, n=1):
    """0 empty .. 1 full: quick in, slow out, a short rest"""
    x = (u * n) % 1; return sm5(0, .38, x) * (1 - sm5(.42, .95, x))
def idle(t, T=5.0):
    """neutral stand of everybody: the weight wanders from one leg to the other"""
    u = t / T; br = breath(u, 2) - .4; w = sn(u, 1, .30); w2 = sn(u, 1, .38)
    return add(REST_POSE, hp=(.017 * w, .005 * sn(u, 1, .1), -.007 - .004 * br), hr=(.4 * br, 1.6 * w, -1.5 * w), sp=(-2.0 * br, -1.8 * w2, 1.8 * w2), hd=(1.2 * br - .5, 3.5 * sn(u, 1, .12) + 1.2 * sn(u, 2, .4), .9 * w2), cl=(3.2 * br, -1.2 * br), cr=(3.2 * br, -1.2 * br),
               al=(-1.6 * br - 1.2 * w2, 2 * br + 1 * w, 0, 2 * sn(u, 2, .25), 0, 2 * sn(u, 1, .4), 0), ar=(-1.6 * br + 1.2 * w2, 2 * br - 1 * w, 0, 2 * sn(u, 2, .3), 0, 2 * sn(u, 1, .45), 0), gl=(.06 * sn(u, 1, .3),), gr=(.07 * sn(u, 2, .4),))


# the hero at rest: hip out over the right leg, left hand on the mouth of the scabbard, thumb on the guard
HERO = P(REST_POSE, hp=(-.032, .0, -.020), hr=(1, 9, 3.0), sp=(1.0, -7, -4.2), hd=(1, 1, -1.0), fl=(.150, .095, 0, 24, 0, 0, 0), fr=(-.100, -.050, 0, -12, 0, 0, 0), kl=(9,), kr=(0,), ar=(1, 16, 10, 22, 10, 8, 0), gl=(.82,), gr=(.34,), cl=(1, -2), cr=(-1.5, 0))
def on_hero(p, back=.035): return P(p, **on_saya(p['hp'], p['hr'], back))
def hero_breath(p, u, n, k=1.):
    b = (breath(u, n) - .4) * k; return add(p, hp=(0, 0, -.004 * b), sp=(-2.2 * b, 0, 0), hd=(1.0 * b, 0, 0), cl=(3.4 * b, -1.4 * b), cr=(3.4 * b, -1.4 * b), ar=(-1.6 * b, 2.2 * b, 0, 0, 0, 0, 0), hr=(.4 * b, 0, 0))
def idle_hero(t, T=6.0):
    u = t / T; w, w2 = sn(u, 1, .22), sn(u, 1, .30); p = add(HERO, hp=(.012 * w, .006 * sn(u, 1, .05), -.002 * w), hr=(0, 1.3 * w, -1.0 * w), sp=(0, -1.0 * w2, 1.3 * w2), hd=(.8 * sn(u, 2, .1), 7 * sn(u, 1, .05) + 2 * sn(u, 2, .3), .8 * w2), ar=(1.6 * w2, 0, 0, 2.4 * sn(u, 1, .4), 0, 2.4 * sn(u, 1, .48), 0), gr=(.08 * sn(u, 2, .4),)); return on_hero(hero_breath(p, u, 2), .035 + .006 * w2)


def rare(name, dur, keys, lag, saya=lambda t: 1., br=2.6, more=None):
    """a one-shot variation of the hero's idle: starts and ends in idle_hero at t = 0; saya(t) = how much the left hand stays on the scabbard"""
    memo = {}
    def fn(t):
        if 'k' not in memo: a = idle_hero(0); memo['k'] = Keys([(0, a), *[(x, q(a) if callable(q) else q) for x, q in keys], (dur, a)], lag=lag)
        p = memo['k'](t); e = plateau(t, 0, dur, .5); p = hero_breath(p, t / br, 1, e) if more is None else more(hero_breath(p, t / br, 1, e), t); w = saya(t)
        if w > 0: s = on_saya(p['hp'], p['hr'], .035); p = P(p, lp=tuple(x + (y - x) * w for x, y in zip(p['lp'], s['lp'])), lq=tuple(m2q(slerp(q2m(p['lq']), q2m(s['lq']), w))), le=tuple(x + (y - x) * w for x, y in zip(p['le'], s['le'])), ls=(w,), lw=(max(w, p['lw'][0]),))
        return p
    clip(name, dur, fn)
OTHER = lambda a: P(a, hp=(.034, .008, -.022), hr=(1, -7, -3.2), sp=(1, 6, 4.4), fl=(.118, .055, 0, 16, 0, 0, 0), fr=(-.150, .055, 0, -26, 0, 0, 0), kl=(0,), kr=(8,))      # the weight on the left leg
RUBL, RUBR = grip('L', (0, -.45, .9), (-.12, .9, .4)), grip('R', (0, -.45, .9), (.12, .9, .4)); CUPL, CUPR = grip('L', (.1, -.95, .25), (-.35, .25, .9)), grip('R', (-.1, -.95, .25), (.35, .25, .9))
HANDS = dict(lw=(1,), rw=(1,), le=(.8, -.25, -.6), re=(-.8, -.25, -.6))
def cold():
    rub = lambda a: P(a, hp=(-.01, .0, -.030), hr=(3, 2, 1), sp=(9, -1, 0), hd=(14, 0, 0), cl=(7, 5), cr=(7, 5), lp=(.020, .27, 1.19), rp=(-.020, .27, 1.19), lq=RUBL, rq=RUBR, gl=(.12,), gr=(.12,), **HANDS); blow = lambda a: P(rub(a), sp=(12, 0, 0), hd=(13, 0, 0), lp=(.036, .235, 1.475), rp=(-.036, .235, 1.475), lq=CUPL, rq=CUPR, gl=(.34,), gr=(.34,), cl=(12, 9), cr=(12, 9))
    def more(p, t): r = plateau(t, .75, 1.75, .12) + plateau(t, 3.55, 4.55, .12); q = math.sin(2 * PI * 4.2 * t) * r; return add(p, lp=(0, .032 * q, .008 * q), rp=(0, -.032 * q, -.008 * q), sp=(0, 1.3 * q, 0), hp=(0, 0, .002 * abs(q)))
    rare('idle_cold', 5.6, [(.70, rub), (1.75, rub), (2.15, blow), (2.55, lambda a: add(blow(a), sp=(-4, 0, 0), hd=(-5, 0, 0), cl=(4, 0), cr=(4, 0))), (3.05, lambda a: add(blow(a), sp=(2, 0, 0), hd=(3, 0, 0))), (3.45, rub), (4.60, rub), (5.0, lambda a: P(OTHER(a), rw=(.3,), rp=(-.24, .24, 1.0), rq=RUBR, gr=(.5,)))], dict(hd=-.03), lambda t: 1 - sm(.0, .30, t) * (1 - sm(4.75, 5.35, t)), more=more)
def snow():
    G = dict(rw=(1,), re=(-.75, -.1, -.6)); up = lambda a: P(OTHER(a), sp=(-7, 4, 3), hd=(-30, -12, -3)); palm = lambda a: P(up(a), sp=(-5, -2, 3), hd=(-26, -16, -3), rp=(-.27, .40, 1.19), rq=grip('R', (-.98, .10, .05), (.05, .98, .06)), gr=(.16,), cr=(3, 6), **G)
    see = lambda a: P(palm(a), sp=(3, -8, 2), hd=(22, -26, -4)); br0 = lambda a: P(a, sp=(5, 14, 2), hd=(22, 34, 6), rp=(.115, .205, 1.455), rq=grip('R', (.15, .25, .95), (.93, .12, -.18)), gr=(.12,), cr=(3, 22), **G); br1 = lambda a: P(br0(a), rp=(.245, .185, 1.33), rq=grip('R', (.15, .25, .95), (.80, .12, -.58)), sp=(5, 17, 1))
    rare('idle_snow', 7.0, [(.55, lambda a: P(br0(a), rp=(.10, .24, 1.40))), (.78, br0), (.98, br1), (1.20, lambda a: P(br0(a), rp=(.12, .26, 1.44))), (1.38, br0), (1.58, br1), (2.15, lambda a: P(OTHER(a), rw=(.25,), rp=(-.22, .30, 1.05), rq=grip('R', (-.6, .6, .3), (.3, .9, .1)))), (2.85, palm), (4.2, lambda a: add(palm(a), hd=(2, 6, 1), hp=(-.004, 0, 0))), (4.75, see), (5.55, lambda a: add(see(a), hd=(2, 2, 0), gr=(.05,))), (5.95, lambda a: P(see(a), gr=(.85,), rp=(-.26, .36, 1.12), hd=(14, -16, 0))), (6.45, lambda a: P(a, rw=(.2,), rp=(-.26, .22, .98), rq=grip('R', (-.2, .8, .4), (.3, .5, -.7)), gr=(.6,)))], dict(hd=-.05, sp=.03, hp=.05, hr=.04))
def stretch():
    A_ = lambda a: P(a, hp=(-.02, .012, -.014), hr=(-2, 4, 1), sp=(-9, -2, 0), hd=(-10, 0, 0), cl=(12, -14), cr=(12, -14), ar=(-34, 26, -18, 30, 0, -8, 0), gr=(.9,)); B_ = lambda a: P(a, sp=(-5, -2, 0), hd=(-3, 0, 0), cl=(-3, -13), cr=(-3, -13), ar=(-20, 20, -8, 20, 0, 0, 0), gr=(.5,))
    rare('idle_stretch', 5.2, [(.45, lambda a: P(a, sp=(6, -4, 0), hd=(6, 0, 0), cl=(4, 12), cr=(4, 12), ar=(12, 16, 24, 26, 10, 0, 0), gr=(.5,))), (1.0, A_), (1.35, lambda a: add(A_(a), sp=(-2, 0, 0))), (1.75, B_), (2.25, lambda a: P(OTHER(a), hd=(3, 4, 27), sp=(1, 5, 1), cr=(-3, 0))), (2.7, lambda a: P(OTHER(a), hd=(6, 4, 30), sp=(1, 5, 1), cr=(-3, 0))), (3.25, lambda a: P(OTHER(a), hd=(12, 0, 2), sp=(2, 4, 3))), (3.75, lambda a: P(OTHER(a), hd=(3, -4, -26), sp=(1, 5, 6), cl=(-3, 0))), (4.15, lambda a: P(OTHER(a), hd=(6, -4, -28), sp=(1, 5, 6), cl=(-3, 0))), (4.7, lambda a: P(a, hd=(2, 0, 0)))], dict(hd=.02, ar=.05, sp=.02, hp=.06, hr=.05))
def adjust():
    W = dict(rw=(1,), re=(-.8, -.5, -.35)); r = lambda a: P(a, hp=(-.012, .012, -.028), hr=(-2, 5, 1), sp=(12, -3, 0), hd=(24, 10, 2), rp=(-.075, .185, 1.045), rq=grip('R', (.30, -.2, .9), (.90, .15, -.35)), gr=(.55,), cr=(0, 7), **W)
    rare('idle_adjust', 3.8, [(.55, r), (.80, lambda a: add(r(a), hp=(.010, .010, .012), hr=(-3, -5, -2), rp=(-.045, .010, .0), sp=(-3, -4, 0))), (1.10, lambda a: add(r(a), hp=(-.006, 0, -.004), hr=(1, 3, 1))), (1.42, lambda a: add(r(a), hp=(.012, .010, .012), hr=(-3, -6, -2), rp=(-.055, .010, .004), sp=(-4, -4, 0))), (1.85, r), (2.35, lambda a: P(OTHER(a), hd=(3, 16, 0), rw=(.2,), rp=(-.24, .16, .95), rq=grip('R', (.1, .5, .8), (.6, .3, -.7)))), (3.0, lambda a: P(OTHER(a), hd=(-1, -14, 0)))], dict(hd=-.03, sp=.03))


LOOK = None
def idle_look(t):
    global LOOK
    if LOOK is None:
        a = REST_POSE; on = on_saya(a['hp'], a['hr'], .03); h1 = dict(on); L = P(a, hp=(.03, .01, -.02), hr=(0, 9, -2.4), sp=(-1, 12, 2), hd=(-4, 46, 3), gl=(.75,), **h1); Rr = P(a, hp=(-.028, .005, -.02), hr=(0, -4, 2), sp=(-1, -11, -2), hd=(-7, -40, -3), gl=(.75,), **h1)
        LOOK = Keys([(0, a), (.55, P(mix(a, L, .35), hd=(6, 8, 0))), (1.15, L), (2.0, add(L, hd=(-2, 5, 0), hp=(.004, 0, .004))), (2.75, Rr), (3.6, add(Rr, hd=(-3, -5, 0))), (4.35, P(mix(a, Rr, .2), hd=(5, 0, 0), lw=(0,), gl=(.35,))), (5.0, a)], lag=dict(sp=.05, hp=.10, hr=.08, lp=.1, lq=.1, lw=.02))
    p = LOOK(t); br = .5 - .5 * cs(t / 2.5); return add(p, sp=(-1.4 * br, 0, 0), cl=(2 * br, 0), cr=(2 * br, 0))


def walk(t, T=28 / 30, V=1.5):
    u = t / T; d = .59; st = V * T * d; s = lambda x, k=1: cs(u, k, x)
    return P(STAND, hp=(.026 * s(.31), .010 * sn(u, 2, .1), -.055 - .020 * s(.045, 2)), hr=(2.4 + 1.0 * sn(u, 2, .05), -7.5 * s(.02), -3.4 * s(.20)), sp=(1.6 - 1.4 * sn(u, 2, .10), 13 * s(.05), 4.6 * s(.22)), hd=(1.2 + .9 * s(.12, 2), .8 * s(.05), .5 * s(.25)),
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
def jog(t): return runner(t / JOG_T, .34, 3.6 * JOG_T * .34, 3.6, lean=12, bob=.032, z=-.082, ctr=-.085, lift=.25, yaw=5, hy=9, cy=11, arm=29, el=66, off=66, strike=-7, fold=54)
def sprint(t): return runner(t / SPR_T, .215, 6.6 * SPR_T * .215, 6.6, lean=25, bob=.036, z=-.108, ctr=-.150, lift=.40, yaw=3, hy=11, cy=12, arm=43, el=78, off=68, strike=4, fold=70, side=.04, roll=3.5, fist=.8, abd=17)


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


STOP = Keys([(0, P(STAND, hp=(.01, -.06, -.135), hr=(-7, 10, 0), sp=(2, -12, 0), hd=(2, 0, 0), fl=(.12, .36, .02, 10, -14, 0, 0), fr=(-.11, -.30, 0, -12, 34, 0, 0), kl=(4,), kr=(6,), al=(-26, 24, 14, 44, 14, 0, 0), ar=(34, 26, 14, 52, 14, 0, 0), gl=(.5,), gr=(.5,))), (.09, P(STAND, hp=(.02, .05, -.215), hr=(-2, 12, -2), sp=(12, -10, 2), hd=(5, 0, 0), fl=(.12, .36, 0, 10, 0, 0, 0), fr=(-.11, -.30, 0, -12, 46, 0, 0), kl=(6,), kr=(8,), al=(6, 36, 8, 46, 10, 0, 0), ar=(44, 34, 8, 50, 10, 0, 0), gl=(.3,), gr=(.3,), cl=(5, 2), cr=(5, 4))),
    (.20, P(STAND, hp=(.03, .125, -.205), hr=(9, 12, -2), sp=(15, -9, 2), hd=(4, 0, 0), fl=(.12, .36, 0, 10, 0, 0, 0), fr=(-.11, -.22, .05, -12, 40, 0, 0), kl=(8,), kr=(8,), al=(24, 36, 8, 40, 10, 0, 0), ar=(30, 34, 8, 40, 10, 0, 0), gl=(.3,), gr=(.3,))), (.38, P(REST_POSE, hp=(.03, .13, -.075), hr=(1, 8, -1), sp=(-3, -4, 1), hd=(1, 0, 0), fl=(.12, .36, 0, 10, 2, 0, 0), fr=(-.12, .16, 0, -14, 0, 0, 0), al=(-6, 20, 10, 22, 12, 0, 0), ar=(-8, 20, 10, 22, 12, 0, 0))),
    (.60, P(REST_POSE, hp=(-.028, .07, -.035), sp=(3, -2, 0), hd=(2, 0, 0), fl=(.125, .10, 0, 14, 0, 0, 0), fr=(-.12, .16, 0, -14, 0, 0, 0))), (.86, P(REST_POSE, hp=(.022, .0, -.018)))], lag=dict(hd=-.02, al=.04, ar=.05, sp=.015))
def turned(p, dy=0.): return P(p, fr=(-.105, -.045, 0, -14, 0, 0, 0), fl=(.125, .055, 0, 14, 0, 0, 0))
SKID = Keys([(0, P(STAND, hp=(.0, -.05, -.19), hr=(17, -14, -5), sp=(8, 6, -4), hd=(6, 8, 0), fl=(.17, -.30, 0, 34, 34, 0, 0), fr=(-.15, .16, 0, -22, 0, 0, 0), kl=(6,), kr=(8,), al=(-24, 40, 8, 52, 10, 0, 0), ar=(36, 48, 0, 60, 10, 0, 0), gl=(.4,), gr=(.4,), cl=(4, -4), cr=(6, 6))), (.12, P(STAND, hp=(.0, .02, -.245), hr=(27, -10, -4), sp=(13, 4, -2), hd=(5, 4, 0), fl=(.17, -.30, 0, 34, 44, 0, 0), fr=(-.15, .16, 0, -22, 0, 0, 0), kl=(6,), kr=(8,), al=(-40, 34, 8, 62, 10, 0, 0), ar=(46, 36, 6, 74, 10, 0, 0), gl=(.5,), gr=(.5,), cl=(3, -6), cr=(4, 8))),
    (.27, P(STAND, hp=(.0, .16, -.15), hr=(26, 8, 2), sp=(10, -8, 0), hd=(6, 0, 0), fl=(.09, .16, .22, 6, 10, 0, 0), fr=(-.15, -.10, 0, -16, 44, 0, 0), kl=(4,), kr=(6,), al=(20, 22, 16, 72, 14, 0, 0), ar=(-24, 26, 16, 66, 14, 0, 0), gl=(.6,), gr=(.6,))), (.42, P(STAND, hp=(.0, .16, -.10), hr=(18, 9, 1), sp=(8, -14, 0), hd=(5, 0, 0), fl=(.06, .44, .0, 4, -6, 0, 0), fr=(-.10, -.34, .06, -8, 66, 0, 0), al=(-24, 20, 18, 64, 14, 0, 0), ar=(24, 20, 18, 70, 14, 0, 0), gl=(.6,), gr=(.6,)))], lag=dict(al=.02, ar=.02))
def pivot(t, T=.70, base=None, k=1.):
    """steps on the spot while the body turns; the engine keeps the planted foot where it is"""
    u = t / T; b = base or REST_POSE; s = lambda x, n=1: cs(u, n, x); f = lambda q: (lambda x: (.055 * k * math.sin(PI * x) ** 1.3, 22 * k * math.sin(PI * min(1, x * 1.5)) * (x < .667)) if 0 < x < 1 else (0., 0.))(((q % 1) - .62) / .38)
    (zl, pl), (zr, pr) = f(u), f(u + .5); return add(b, hp=(-.026 * k * s(.81), 0, -.026 * k - .008 * k * s(.31, 2)), hr=(1, 0, 2.2 * k * s(.81)), sp=(1.5, 0, -2.6 * k * s(.84)), fl=(0, 0, zl, 0, pl, 0, 0), fr=(0, 0, zr, 0, pr, 0, 0), al=(4 * k * s(.3), 3, 0, 3, 0, 0, 0), ar=(-4 * k * s(.3), 3, 0, 3, 0, 0, 0))
def limp(t, T=1.2, V=.95):
    """the right leg is hurt: quick, stiff and short under the weight, the trunk throws itself over it, the hand presses the thigh"""
    u = t / T; s = lambda x, k=1: cs(u, k, x); hz = curve([(0, -.075), (.18, -.050), (.42, -.070), (.55, -.115), (.70, -.082), (.86, -.105)], u, 1.0); st = V * T
    p = P(STAND, hp=(.030 * s(.30), .012 * sn(u, 1, .55), hz), hr=(6 + 3 * s(.62), 6 * s(.55), -4 * s(.28)), sp=(9 + 5 * s(.60), -8 * s(.58), 8 * s(.70)), hd=(6 + 4 * s(.64), 0, 2 * s(.66)), fl=step(u, .70, st * .70, (.10, -.03), 1, .07, yaw=9, off=50, strike=-11, fold=20), fr=step(u + .47, .50, st * .50, (-.11, -.06), -1, .045, yaw=-20, off=26, strike=3, fold=8, out=.04), kr=(-3,), al=(4 + 22 * s(.60), 26, 6, 34 + 8 * s(.6), 10, 0, 0), gl=(.4,), cl=(3, 0), cr=(2, 6))
    h = eul(*p['hr']); th = F(HEAD['hips'] + F(p['hp']) + h @ F((-.135, .135, -.155))); return P(p, rp=tuple(th), rq=grip('R', (.75, .35, .35), (.10, .35, -.93)), rw=(1,), re=(-.85, -.45, -.2), gr=(.35,))
def carry_load(t, T=28 / 30):
    """arms around a crate or a sack, the trunk leans back against the weight (use its upper half over any walk)"""
    p = walk(t, T, 1.5); u = t / T; b = .010 * cs(u, 2, .10); return P(p, hr=(-2, *p['hr'][1:]), sp=(-5, p['sp'][1] * .35, p['sp'][2] * .8), hp=(p['hp'][0], p['hp'][1] + .03, p['hp'][2] - .012), lp=(.195, .335, 1.02 + b), rp=(-.195, .335, 1.02 + b), lq=grip('L', (-.10, .35, .93), (-.42, .88, -.30)), rq=grip('R', (.10, .35, .93), (.42, .88, -.30)), lw=(1,), rw=(1,), le=(.55, -.8, -.4), re=(-.55, -.8, -.4), gl=(.30,), gr=(.30,), cl=(-2, 5), cr=(-2, 5))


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
    turn = lambda x: -360 if a + x > 270 else 0                              # past three quarters of the turn the soles are counted from the ground again
    q = P(p, fl=on_hips(p, 'L', (.10, .27, -.40), 16 + turn(16)), fr=on_hips(p, 'R', (-.10, .20, -.36), 22 + turn(22))); i, e = 1 - sm(.05, .20, t), sm(.44, .57, t); w = max(i, e)
    if w > 0:                                                              # feet on the ground before and after the turn; the ground runs back under them
        v = 4.9; x = max(0., t - .57)
        G = dict(fl=(.09, .10 - v * t, .0, 4, min(78, 480 * t), 0, 0), fr=(-.09, .32 - v * t, 0., -4, min(60, 380 * max(0, t - .04)), 0, 0)) if t < .35 else dict(fl=(.09, .05 + 2.2 * (t - .57), .02 + 1.1 * x * (t > .57), 4, 24 + 90 * x, 0, 0), fr=(-.09, .30 - v * .72 * (t - .57), 0, -4, max(0, t - .60) * 170, 0, 0))
        for f in ('fl', 'fr'): q[f] = tuple(x + (y - x) * w for x, y in zip(q[f], G[f]))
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


clip('idle', 5.0, idle, True); clip('idle_look', 5.0, idle_look); clip('walk', 28 / 30, walk, True, 1.5, [(.02, 'step_l'), (.487, 'step_r')]); clip('jog', JOG_T, jog, True, 3.6, [(.02, 'step_l'), (.353, 'step_r')]); clip('sprint', SPR_T, sprint, True, 6.6, [(.015, 'step_l'), (.315, 'step_r')])
clip('walk_back', 32 / 30, walk_back, True, 1.3, [(.02, 'step_l'), (.553, 'step_r')]); clip('strafe_l', 1.0, strafe_l, True, 1.5, [(.02, 'step_l'), (.52, 'step_r')]); clip('strafe_r', 1.0, strafe_r, True, 1.5, [(.02, 'step_l'), (.52, 'step_r')])
clip('turn_l', .6, turn_l, root=turn_root, events=[(.28, 'step_l'), (.52, 'step_r')]); clip('turn_r', .6, lambda t: turn_r(t), root=lambda t: (0, 0, -90 * sm(.06, .52, t)), events=[(.28, 'step_r'), (.52, 'step_l')])
clip('jump', .6, jump); clip('fall', .8, fall, True); clip('land', .5, land, events=[(0., 'step_l')]); clip('land_hard', 1.0, land_hard, events=[(0., 'step_l')]); clip('roll', ROLL_D, roll, root=None, speed=0, events=[(.10, 'ground'), (.62, 'step_l')]); CLIPS['roll']['path'] = roll_root
clip('slide_snow', 1.2, slide_snow, True, 5.0); clip('swim_idle', 1.6, swim_idle, True); clip('swim', 1.4, swim, True, 1.4, [(.40, 'stroke')])

clip('idle_hero', 6.0, idle_hero, True); cold(); snow(); stretch(); adjust(); clip('stop', .86, STOP, events=[(.0, 'step_l'), (.38, 'step_r'), (.60, 'step_l')]); clip('skid', .42, SKID, events=[(0., 'step_l'), (.40, 'step_l')]); clip('pivot', .70, pivot, True, events=[(.01, 'step_l'), (.36, 'step_r')]); clip('limp', 1.2, limp, True, .95, [(.02, 'step_l'), (.64, 'step_r')]); clip('carry', 28 / 30, carry_load, True, 1.5, [(.02, 'step_l'), (.487, 'step_r')])
