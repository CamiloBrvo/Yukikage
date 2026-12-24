"""Putting the katana away: noto (slow), noto_walk (upper body), noto_quick; and the reverse, the drawing cut (iai)."""
from anims_combat_base import *

D0, D1 = (.86, -.34, .24), (.55, -.62, -.56); ROLL_IN, ROLL_HOME = 90, 50                               # blade lying on the left hand; blade when its tip finds the mouth (relative to the hips)
K.RIB[0] = 700.
class Noto:
    """times: free (left hand leaves the hilt), lay (the back of the blade touches the left hand), tip (the tip is at the mouth), home (the guard meets the scabbard), rest (right hand leaves), end.
    body: Keys of the whole body; air: keys of the sword before it touches the left hand; thumb: seconds of the last slow centimetres"""
    def __init__(s, body, air, free, lay, tip, home, rest, end, last=.05, slow=.30, exit=(-.10, .05, -.10), lead=.6): s.lead = lead; s.__dict__.update(body=Keys(body), air=air, t=(free, lay, tip, home, rest, end), last=last, slow=slow, exit=exit, A=None)
    def blade(s, t):
        """the sword from the moment it touches the left hand"""
        free, lay, tip, home, rest, end = s.t; b = s.body(t); hp, hr = b['hp'], b['hr']; d0, d1 = turned(D0, hr), turned(D1, hr); up = A([0, 0, 1.])
        if t < tip: u = sm(lay, tip, t) * .75 + .25 * (t - lay) / (tip - lay); w = sm5(0, 1, u); m = slerp(frame(d0, rolled(d0, up, 80)), frame(d1, rolled(d1, up, ROLL_IN)), w); return through(.17 + (.835 - .17) * u, m[:, 1], m[:, 2], hp, hr, m[:, 2] * .020 * (1 - sm(.80, 1., u)))
        go = home - s.slow; pull = .72 * (1 - (1 - s.last / .72) * (.75 * sm(tip, go, t) + .25 * (t - tip) / (go - tip))) if t < go else s.last * (1 - sm(go + .35 * s.slow, home, t)); return entering(pull, d1, rolled(d1, up, ROLL_IN), hp, hr, ROLL_HOME + (ROLL_IN - ROLL_HOME) * sm(.02, .30, pull))
    def hang(s, b):
        """palm, orientation and elbow direction of the right arm hanging free in the pose b"""
        o = solve(P(b, rw=(0,), two=(0,)), '_fit'); R, p = o['hand_R']; C = o['chest'][0]; a, e, w = o['upperarm_R'][1], o['forearm_R'][1], p; return tuple(F(p + R @ (PALM['R'] - HEAD['hand_R']))), tuple(m2q(R)), tuple(F(C.T @ unit(e - (a + w) / 2)))
    def __call__(s, t):
        free, lay, tip, home, rest, end = s.t; b = s.body(t); hp, hr = b['hp'], b['hr']; lh = on_saya(hp, hr, .025)
        if s.A is None: s.A = Keys(fitted([*s.air, (lay, P(s.body(lay), two=(0,), **s.blade(lay)))], 44))
        r = tup(s.A(t)) if t < lay else s.blade(t); two = 1 - sm(free, free + .45 * min(1, (lay - free)), t); off = 1 - sm(rest, end - .06, t); lw = 1 - sm(rest + .08, end - .02, t)
        if t > rest: h = s.hang(b); u = sm5(rest, end - .10, t); v = sm5(rest, rest + s.lead * (end - .10 - rest), t); k = math.sin(PI * u); r = dict(rp=tuple(x + (y - x) * u + e * k for x, y, e in zip(r['rp'], h[0], s.exit)), rq=tuple(m2q(slerp(q2m(r['rq']), q2m(h[1]), v))), rw=(1 - sm(end - .14, end, t),), rs=(1 - v,))
        w = sm(home - .02, home + .10, t); g = P(b, **{**lh, 'lw': (lw,), 'ls': (lw,)}); air = s.A(min(t, lay)); return P(g, two=(two,), re=tuple(x + (y - x) * sm(lay - .2, lay + .1, t) for x, y in zip(air['re'], (-.8, -.25, -.45))) if t <= rest else tuple(x + (y - x) * v for x, y in zip((-.8, -.25, -.45), h[2])), le=tuple(x + (y - x) * two for x, y in zip(lh['le'], GUARD['le'])), gl=(.62 + .24 * two + .20 * bump(t, home, .16) - .32 * (1 - lw),), gr=(.86 - .22 * w - .34 * (1 - off),), **r)


# 1. slow. 0-.5 the point stays on the enemy, .9 the blade is shaken, a breath, 1.8 back of the blade on the left hand, 2.55 the tip finds the mouth, 4.1 the guard clicks, the hand stays a moment
Z = dict(fr=FR(.24), fl=FL(-.27, 0, 30, 9)); TURNED = dict(hr=(6, 8, 0), sp=(13, 40, 3))
NB = [(0, GUARD), (.45, add(GUARD, hp=(0, 0, .02), sp=(-3, -2, 0))), (.72, P(GUARD, hp=(-.01, -.03, -.08), sp=(-3, -20, -2), hd=(0, -4, 0))), (.90, P(GUARD, hp=(-.012, -.01, -.13), hr=(6, 12, 0), sp=(8, -14, -3), hd=(3, -3, 0))), (1.32, P(GUARD, hp=(-.012, -.01, -.11), hr=(5, 12, 0), sp=(5, -12, -2), hd=(2, -2, 0))),
      (1.85, P(GUARD, hp=(0, -.01, -.085), hr=(5, 12, 0), sp=(9, 4, 2), hd=(20, 16, 2))), (2.50, P(GUARD, hp=(0, 0, -.085), hd=(16, 14, 2), **TURNED)), (2.85, P(GUARD, hp=(0, 0, -.085), hd=(15, 13, 2), hr=(6, 8, 0), sp=(12, 33, 3))), (3.7, P(GUARD, hp=(0, 0, -.075), hr=(4, 10, 0), sp=(7, 8, 1), hd=(14, 10, 1))),
      (4.1, P(GUARD, hp=(0, 0, -.075), hr=(4, 10, 0), sp=(6, 4, 1), hd=(16, 10, 1))), (4.45, P(GUARD, hp=(0, .0, -.055), hr=(3, 10, 0), sp=(2, 0, 0), hd=(2, 0, 0))), (4.53, P(GUARD, hp=(-.01, .02, -.05), hr=(3, 10, 0), sp=(2, 0, 0), hd=(1, 0, 0), fl=FL(-.27, .02, 30, 16))), (4.75, P(REST_POSE, hp=(-.04, .10, -.035), fl=FL(.06, .06, 22, 6), fr=FR(.24, 0, -8))), (4.93, P(at(REST_POSE, .18), hp=(0, .16, -.016), fr=FR(.24, 0, -8))), (5.2, at(REST_POSE, .18))]
NA = [(0, GUARD), (.45, P(GUARD, **S2((-.035, .37, 1.0), (.03, .93, .36), (0, .36, -.93)))), (.72, P(GUARD, re=(-.9, -.2, .1), **S1((-.30, .20, 1.44), (.10, -.42, .90), (-.35, .82, .42)))), (.80, P(GUARD, re=(-.9, -.3, -.2), **S1((-.40, .38, 1.24), (-.38, .50, .78), (-.45, .62, -.62)))), (.90, P(GUARD, **S1((-.50, .16, .92), (-.22, .80, -.55), (-.60, -.56, -.58)))),
      (1.30, P(GUARD, **S1((-.485, .17, .935), (-.20, .82, -.53), (-.60, -.56, -.58)))), (1.56, P(GUARD, **S1((-.16, .42, 1.12), (.42, .68, .30), (-.35, .05, .94))))]
NOTO = Noto(NB, NA, 1.0, 1.85, 2.55, 4.10, 4.62, 5.45, last=.055, slow=.42, lead=.8)
reg('noto', 5.45, NOTO, root=lambda t: (.18 * sm(4.45, 5.0, t), 0), events=[(.86, 'chiburi'), (1.85, 'lay'), (2.55, 'insert'), (4.10, 'click'), (4.10, 'sheathed'), (4.95, 'step_l'), (4.5, 'cancel')], lay=1.7, hand=lambda t: t < 4.10, auto=True)

# 2. upper body over walking legs: everything is relative to the hips, the legs here only stand
WU = P(REST_POSE, hp=(0, 0, -.02), hr=(3, 0, 0), sp=(2, 0, 0))
WS = P(WU, le=GUARD['le'], re=GUARD['re'], gl=(.86,), gr=(.86,), sp=(6, 4, 0), **S2((-.05, .345, 1.05), (.05, .90, .43), (0, .43, -.90)))
WB = [(0, WS), (.24, P(WS, sp=(0, -12, -2))), (.36, P(WS, sp=(6, -10, -3), hd=(2, -2, 0))), (.58, P(WS, sp=(5, -9, -2), hd=(3, 0, 0))), (.90, P(WS, sp=(9, 16, 2), hd=(18, 16, 1))), (1.24, P(WS, sp=(14, 46, 4), hd=(14, 13, 1))), (1.45, P(WS, sp=(12, 38, 3), hd=(12, 11, 1))), (1.85, P(WS, sp=(6, 10, 1), hd=(8, 6, 0))), (2.1, P(WU, sp=(3, 2, 0), hd=(2, 0, 0))), (2.4, WU)]
WA = [(0, WS), (.24, P(WS, re=(-.9, -.3, .1), **S1((-.28, .28, 1.34), (.05, -.05, 1.), (-.35, .92, .1)))), (.36, P(WS, **S1((-.49, .16, .97), (-.22, .80, -.53), (-.60, -.56, -.58)))), (.56, P(WS, **S1((-.48, .17, .98), (-.20, .82, -.52), (-.60, -.56, -.58)))), (.74, P(WS, **S1((-.18, .42, 1.14), (.40, .66, .34), (-.35, .05, .94))))]
reg('noto_walk', 2.6, Noto(WB, WA, .28, .92, 1.28, 1.92, 2.05, 2.6, last=.04, slow=.18, exit=(-.10, .10, 0), lead=.7), events=[(.33, 'chiburi'), (.92, 'lay'), (1.28, 'insert'), (1.92, 'click'), (1.92, 'sheathed'), (2.05, 'cancel')], lay=.84, hand=lambda t: t < 1.92, auto=True, upper=True)

# 3. in a hurry: one flick, in it goes
QB = [(0, GUARD), (.12, P(GUARD, hp=(-.01, -.02, -.12), sp=(5, -17, -3))), (.22, P(GUARD, hp=(-.005, -.01, -.11), sp=(7, -4, -1), hd=(6, 5, 0))), (.36, P(GUARD, hp=(0, 0, -.10), hr=(6, 10, 0), sp=(12, 22, 3), hd=(12, 12, 1))), (.50, P(GUARD, hp=(0, 0, -.10), hr=(6, 10, 0), sp=(14, 46, 4), hd=(10, 10, 1))), (.60, P(GUARD, hp=(0, 0, -.10), hr=(6, 10, 0), sp=(12, 36, 3), hd=(8, 8, 0))), (.80, P(GUARD, hp=(0, 0, -.09), hr=(4, 12, 0), sp=(5, 2, 0), hd=(2, 0, 0))), (.93, P(REST_POSE, hp=(-.03, .06, -.045), fl=FL(.02, .05, 20, 8), fr=FR(.24, 0, -8))), (1.07, P(at(REST_POSE, .18), hp=(0, .15, -.02), fr=FR(.24, 0, -8))), (1.2, at(REST_POSE, .18))]
QA = [(0, GUARD), (.12, P(GUARD, **S1((-.48, .17, .95), (-.22, .80, -.52), (-.60, -.56, -.58)))), (.24, P(GUARD, **S1((-.14, .42, 1.12), (.45, .66, .26), (-.35, .05, .94))))]
reg('noto_quick', 1.33, Noto(QB, QA, .02, .34, .50, .80, .86, 1.33, last=.02, slow=.08, lead=.8), root=lambda t: (.18 * sm(.82, 1.12, t), 0), events=[(.10, 'chiburi'), (.50, 'insert'), (.80, 'click'), (.80, 'sheathed'), (.88, 'cancel'), (1.1, 'step_l')], lay=.28, hand=lambda t: t < .80, auto=True)

# ------------------------------------------------------------------ iai: low, the left hand on the scabbard, the right hand waits above the hilt; the draw is the cut
IB = P(REST_POSE, hp=(0, -.03, -.15), hr=(8, 16, 0), sp=(13, 10, 0), hd=(1, 0, 0), fl=FL(-.27, 0, 30, 10), fr=FR(.24), kl=(8,), kr=(6,), cl=(0, 6), cr=(0, 10), gl=(.72,), re=(-.8, -.25, -.45))
def on_hilt(b, pull=0., roll=ROLL_HOME, off=(0, 0, 0), g=.86): return P(b, **on_saya(b['hp'], b['hr'], .03), **{k: v for k, v in tup(P(b, **sheathed(pull, b['hp'], b['hr'], roll))).items() if k != 'rp'}, rp=tuple(A(sheathed(pull, b['hp'], b['hr'], roll)['rp']) + off), gr=(g,), two=(0,))
def iai_idle(t, T=2.4): u = t / T; b = sn(u, 1, .05); w = sn(u, 1, .2); return on_hilt(add(IB, hp=(.006 * sn(u, 1, .3), .005 * b, -.007 * b), sp=(-1.1 * b, .5 * w, 0), hr=(.3 * b, .5 * w, 0)), off=(-.030 + .003 * w, .035, .030 + .004 * b), g=.42 + .06 * w)
reg('iai_idle', 2.4, iai_idle, True, hand=False, auto=False)
IG = P(IB, hp=(0, .0, -.18), hr=(9, 20, 0), sp=(15, 22, 0)); IO = P(GUARD, hp=(0, .40, -.20), hr=(9, 22, 0), sp=(14, 36, 2), hd=(3, 0, 0), fr=FR(.92, .05, -4, -8), fl=FL(-.26, 0, 32, 30), cr=(0, 24), re=(-.8, -.25, -.45))
IE = P(GUARD, hp=(-.02, .10, -.25), hr=(11, -4, 0), sp=(8, -30, -3), hd=(2, 0, 0), re=(-.9, -.4, .0), **S1((-.42, .46, 1.22), (-.86, .50, .06), (-.50, -.86, 0)))
IT, IP = (.09, .235), .64
def iai_keys():
    at_ = lambda t: Keys([(0, IB), (.09, IG), (.235, IO)])(t); out = on_hilt(IO, IP, ROLL_IN); f = lambda p: at(p, .75)
    body = Keys([(0, IB), (.09, IG), (IT[1], IO), (.29, P(IE, hp=(0, .60, -.22), hr=(10, 16, 0), sp=(12, 10, 0), fr=FR(1.02), fl=FL(-.10, .02, 32, 44))), (.34, P(IE, hp=(-.01, .76, -.24), hr=(11, 6, 0), sp=(10, -12, -1), fr=FR(1.02), fl=FL(.14, .012, 32, 44))), (.40, P(f(IE), fr=FR(1.02), fl=FL(.28, 0, 32, 40))), (.60, P(f(add(IE, hp=(0, 0, .012))), fr=FR(1.02), fl=FL(.28, 0, 32, 38))), (.80, P(f(GUARD), hp=(0, .74, -.15), sp=(6, -14, 0), fr=FR(1.02), fl=FL(.40, .03, 30, 16))), (1.05, f(GUARD))])
    sw = seq([(IT[1], P(out)), (.285, P(body(.285), **S1((.02, 1.10, 1.24), (.80, .60, .05), (-.60, .80, 0)))), (.335, P(body(.335), **S1((-.20, 1.32, 1.24), (.02, 1., .02), (-1., .02, 0)))), (.395, f(IE)), (.60, f(add(IE, rp=(0, 0, .01)))), (.80, P(body(.80), **S1((-.16, 1.12, 1.20), (-.08, .55, .83), (0, .83, -.55)))), (1.05, f(GUARD))], edges=[(.29, .41)], lag={}); return body, sw
IBODY = None
def iai_cut(t):
    global IBODY
    if IBODY is None: IBODY = iai_keys()
    b = IBODY[0](t); p0, p1 = IT
    if t <= p1: w = sm(.0, p0, t); return on_hilt(b, IP * ein(p0, p1, t, 1.6), ROLL_HOME + (ROLL_IN - ROLL_HOME) * sm(p0, p1 - .04, t), tuple(x * (1 - w) for x in (-.030, .035, .030)), .42 + .46 * w)
    k = IBODY[1](t); two = sm(.68, .88, t); lh = on_saya(b['hp'], b['hr'], .03 + .05 * plateau(t, .2, .6, .1)); return P(b, **lh, rp=k['rp'], rq=k['rq'], rw=(1,), two=(two,), re=k['re'], gl=(.72,), gr=(.86,))
cut('iai_cut', 1.05, glide(iai_cut), lunge(.75, .12, .38), .24, .28, .42, .60, (.09, 'grab'), (.235, 'drawn'), (.26, 'step_r'), hand=lambda t: t >= .09)
