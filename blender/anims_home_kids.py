"""Children (the same skeleton scaled .6 to .8, heads a little bigger: hands keep 3 cm more distance from the face). Speeds are in metres of the full-size skeleton: multiply by the scale of the child."""
from anims_home_base import *
from anim_clips_social import FOLD
RP = REST_POSE; ELB = (.75, -.45, -.5)
def fwd(p, d, u=0.):
    """pose moved forward by d, up by u (author space)"""
    q = dict(p)
    for k in ('hp', 'lp', 'rp'): q[k] = (p[k][0], p[k][1] + d, p[k][2] + u)
    for k in ('fl', 'fr'): q[k] = (p[k][0], p[k][1] + d, p[k][2] + u, *p[k][3:])
    return q

# ---------------- running and skipping
RT, RV = 16 / 30, 3.0
def child_run(t):
    u = t / RT; p = runner(u, .35, RV * RT * .35, RV, lean=9, bob=.040, z=-.085, ctr=-.075, lift=.27, yaw=8, hy=10, cy=12, arm=26, el=58, off=64, strike=-8, fold=62, side=.06, roll=4.5, abd=40, tw=4, fist=.25); return add(p, hd=(-6, 0, 3 * cs(u, 1, .05)), cl=(4, 0), cr=(4, 0))
def run_play(t, T_=4 * RT):
    """four strides: arms like wings, one laughing look over the left shoulder"""
    w = plateau(t, .25, 1.45, .4); return add(child_run(t), hd=(2 * w, 46 * w, 5 * w), sp=(0, 16 * w, 0), al=(0, 14 * w, 0, -20 * w, 0, 0, 0))
home('run_play', 4 * RT, run_play, speed=RV, posture='run', child=True, events=[e for i in range(4) for e in ((i * RT + .02, 'step_l'), ((i + .5) * RT + .02, 'step_r'))])
ST, SV = 28 / 30, 1.9
def _hopfoot(p, m):
    """step, hop on the same foot, then a high knee. p: phase of this leg"""
    p %= 1; D = SV * ST; A_, B_, C_ = .22, .35, .50; f0, f1 = .17, .055
    if p < A_: x = f0 - D * p; z = 0; a = -8 * (1 - sm(0, .3, p / A_)) + 34 * sm(.55, 1, p / A_)
    elif p < B_: s = (p - A_) / (B_ - A_); x0 = f0 - D * A_; x = x0 + (f1 - x0) * sm(0, 1, s); z = .055 * math.sin(PI * s); a = 34 * (1 - s) + 6 * s
    elif p < C_: s = (p - B_) / (C_ - B_); x = f1 - D * (p - B_); z = 0; a = 6 * (1 - s) + 48 * sm(.3, 1, s)
    else: s = (p - C_) / (1 - C_); x1 = f1 - D * (C_ - B_); x = curve([(0, x1), (.12, x1 - .05), (.5, .10), (.82, .24), (1, f0)], s); z = curve([(0, 0.), (.5, .30), (.75, .22), (1, 0.)], s); a = curve([(0, 48.), (.25, 62.), (.6, 8.), (1, -8.)], s)
    return (m * .075, x, z, 6 * m, a, 0., 0.)
def skip(t):
    u = t / ST; q = (2 * u) % 1; z = curve([(0, -.040), (.16, -.085), (.56, .035), (.80, -.070), (.93, -.05)], q, 1.); s = lambda x: cs(u, 1, x)
    return P(STAND, hp=(.018 * s(.2), -.01, z), hr=(3, -9 * s(.05), -3 * s(.2)), sp=(1, 17 * s(-.06), 5 * s(.22)), hd=(-5, 0, 6 * s(.2)), fl=_hopfoot(u, 1), fr=_hopfoot(u + .5, -1), al=(4 - 40 * s(-.13), 24, 8, 30 - 12 * s(-.11), 10, 0, 0), ar=(4 + 40 * s(-.13), 24, 8, 30 + 12 * s(-.11), 10, 0, 0), gl=(.25,), gr=(.25,), cl=(3, 0), cr=(3, 0))      # the arms lead the step: the opposite hand is in front when the knee is up
home('skip', ST, skip, speed=SV, posture='run', child=True, events=[(.02, 'step_l'), (.35 * ST, 'step_l'), (.5 * ST + .02, 'step_r'), (.85 * ST, 'step_r')])

# ---------------- tag: ready, away, stop
def TG(x=0., low=0., **k): return P(RP, hp=(x, -.05, -.13 - low), hr=(16, -10 * x / .1, 0), sp=(12, 0, 0), hd=(2, 0, 0), fl=(.19, .05, 0, 16, 10, 0, 0), fr=(-.19, -.02, 0, -16, 10, 0, 0), kl=(6,), kr=(6,), al=(26, 44, -4, 48, 10, 0, 0), ar=(26, 44, -4, 48, 10, 0, 0), gl=(.15,), gr=(.15,), **k)
TGK = LK(4.2, [(0, TG(.0)), (.35, add(TG(.09, .03), hd=(0, 14, 0), al=(8, 10, 0, -14, 0, 0, 0))), (.62, TG(.02)), (.95, add(TG(-.09, .03), hd=(0, -14, 0), ar=(8, 10, 0, -14, 0, 0, 0))), (1.22, TG(-.02)), (1.50, add(TG(.09, .03), hd=(0, 12, 0))), (2.0, add(TG(.05), hd=(2, 8, 0))), (2.5, add(TG(0, -.03), sp=(-4, 0, 0), hd=(-6, 0, 6))), (3.3, add(TG(-.02, -.03), sp=(-4, 0, 0), hd=(-4, -10, -5))), (3.75, TG(-.09, .02))], lag=dict(al=.05, ar=.05))
def play_tag(t):
    """from one foot to the other, ready to dodge; the free heel leaves the ground, the toes stay"""
    p = TGK(t); x = p['hp'][0]; b = abs(sn(t / 4.2, 7)) * .018; g = plateau(t, 2.2, 3.5, .3) * math.sin(2 * PI * 5 * t); return add(p, hp=(0, 0, b), fl=(0, 0, 0, 0, max(0, -x) * 260, 0, 0), fr=(0, 0, 0, 0, max(0, x) * 260, 0, 0), sp=(1.2 * g, 0, 0), cl=(2 * g, 0), cr=(2 * g, 0))
home('play_tag', 4.2, play_tag, posture='stand', child=True, events=[(2.3, 'giggle')])
GX = lambda t: (0. if t < .16 else .5 * (RV / .64) * (min(t, .80) - .16) ** 2 + max(0, t - .80) * RV, 0.)
_e = GX(.80)[0]
GO = Keys([(0, TG()), (.16, P(TG(), hp=(0, .02, -.20), hr=(26, 6, 0), sp=(16, -4, 0), hd=(-4, 0, 0), fr=(-.17, -.02, 0, -12, 34, 0, 0), al=(-10, 34, 0, 60, 10, 0, 0), ar=(40, 30, 0, 66, 10, 0, 0))), (.30, P(TG(), hp=(0, .14, -.155), hr=(28, 10, 0), sp=(12, -14, 0), hd=(-4, 0, 0), fl=(.17, .05, 0, 14, 34, 0, 0), fr=(-.11, .22, .13, -6, 22, 0, 0), al=(44, 30, 0, 66, 10, 0, 0), ar=(-34, 34, 0, 56, 10, 0, 0))), (.44, P(TG(), hp=(0, .33, -.135), hr=(24, 6, 0), sp=(10, -8, 0), hd=(-4, 0, 0), fl=(.12, .06, .10, 8, 70, 0, 0), fr=(-.09, .52, 0, -6, 0, 0, 0), al=(26, 34, 2, 60, 10, 0, 0), ar=(-16, 36, 2, 56, 10, 0, 0))), (.62, P(TG(), hp=(0, .54 + .05, -.095), hr=(16, -8, 0), sp=(8, 12, 0), hd=(-4, 0, 0), fl=(.08, .72, .20, 8, 26, 0, 0), fr=(-.09, .52, 0, -6, 44, 0, 0), al=(-24, 38, 4, 50, 14, 0, 0), ar=(32, 38, 4, 62, 14, 0, 0))), (.80, fwd(child_run(0), _e))])
home('tag_go', .80, GO, False, posture='run', child=True, root=GX, events=[(.18, 'push'), (.44, 'step_r'), (.79, 'step_l')])
SD = .52; SX = lambda t: (RV * min(t, SD) - .5 * RV / SD * min(t, SD) ** 2, 0.); _s = SX(SD)[0]; _r0 = child_run(0); _lf = _r0['fl'][1]
SP = Keys([(0, _r0), (.13, P(_r0, hp=(.02, .30, -.15), hr=(-4, -6, 0), sp=(4, 6, 0), hd=(0, 0, 0), fl=(.06, _lf, 0, 8, 0, 0, 0), fr=(-.10, .34, .16, -10, 10, 0, 0), al=(-14, 52, 0, 40, 10, 0, 0), ar=(30, 52, 0, 40, 10, 0, 0))), (.26, P(_r0, hp=(.0, .52, -.235), hr=(-8, 10, 0), sp=(10, -8, 0), hd=(4, 0, 0), fl=(.06, _lf, 0, 8, 38, 0, 0), fr=(-.13, .86, 0, -18, -8, 0, 0), al=(30, 62, -8, 34, 10, 0, 0), ar=(10, 62, -8, 34, 10, 0, 0))), (.42, P(_r0, hp=(-.02, .74, -.21), hr=(6, 10, -2), sp=(18, -8, 2), hd=(4, 0, 0), fl=(.12, .62, .10, 14, 30, 0, 0), fr=(-.13, .86, 0, -18, 0, 0, 0), al=(40, 58, -8, 30, 10, 0, 0), ar=(44, 58, -8, 30, 10, 0, 0))), (.60, P(_r0, hp=(.0, .82, -.12), hr=(16, 2, 0), sp=(12, 0, 0), hd=(0, 0, 0), fl=(.19, .05 + _s, 0, 16, 6, 0, 0), fr=(-.13, .86, 0, -18, 14, 0, 0), al=(20, 60, -8, 34, 10, 0, 0), ar=(24, 60, -8, 34, 10, 0, 0))), (.84, fwd(P(TG(), fr=(-.19, -.02, .0, -16, 10, 0, 0), hd=(0, 30, 0)), _s)), (1.15, fwd(TG(), _s))], lag=dict(al=.04, ar=.04))
home('tag_stop', 1.15, SP, False, posture='run', child=True, root=SX, events=[(.02, 'step_l'), (.26, 'skid'), (.60, 'step_l')])

# ---------------- in the snow
SQ = P(SQUAT, **H('L', (.150, .310, .365), (.6, -.3, -.4), (.35, .75, -.55), .30, (.75, .45, -.3)))
def draw_ground(t, T_=9.):
    x, f, l = spline([0, .5, 1.0, 1.5, 2.0, 2.3, 2.6, 2.9, 3.3, 3.7, 4.1, 4.6, 6.8, 7.4, 7.6, 7.9, 8.2], [(-.16, .36, 0), (-.06, .43, 0), (.05, .40, 0), (.02, .31, 0), (-.12, .31, 0), (-.13, .33, .7), (-.06, .37, .5), (-.06, .37, 0), (-.05, .36, .6), (.0, .38, .5), (-.01, .39, 0), (-.08, .34, 1.4), (-.10, .33, 1.4), (-.04, .34, .4), (-.03, .33, 0), (.0, .335, 0), (-.10, .34, .8)], t, T_)
    see = plateau(t, 4.5, 7.1, .6); up = plateau(t, 5.5, 6.8, .4); return alive(P(SQ, hp=(.01 * sn(t / T_), -.17, -.665), sp=(26 - 6 * see, 30 * x * .5, 0), hd=(38 - 8 * see - 26 * up, 60 * x + 26 * up, 14 * see * (1 - up)), **T('R', (x - .02, f - .03, .236 + .05 * l), (-.10, -.12, 1), (.70, .65, .1), .62, (.85, -.2, -.45), 0.)), t / T_, 3, .8)
home('draw_ground', 9., draw_ground, R='twig', posture='squat', child=True, events=[(.1, 'draw'), (2.9, 'draw'), (7.6, 'draw')])
def two(x, f, z, tilt=0., curl=.55): return {**H('L', (x, f, z), (1, -.1 + tilt, -.2), (.1, .8, -.6), curl, (.8, -.2, -.5)), **H('R', (-x, f, z), (1, -.1 - tilt, -.2), (.1, .8, -.6), curl, (.8, -.2, -.5))}
PK_ = P(SQUAT, kl=(38,), kr=(38,), hp=(0, -.16, -.60), hr=(42, 0, 0), sp=(28, 0, 0), hd=(48, 0, 0)); PAK = P(RP, hp=(0, -.02, -.05), hr=(4, 0, 0), sp=(10, 0, 0), hd=(24, 0, 0), fl=(.15, .04, 0, 14, 0, 0, 0), fr=(-.15, -.02, 0, -14, 0, 0, 0))
SNF = dict(fl=(.15, .04, 0, 14, 0, 0, 0), fr=(-.15, -.02, 0, -14, 0, 0, 0))
THR = P(RP, hp=(-.05, -.09, -.07), hr=(-6, -34, -3), sp=(-8, -22, -4), hd=(-2, 6, 0), fl=(.15, .26, .03, 8, -6, 0, 0), fr=SNF['fr'], **H('R', (-.42, -.14, 1.60), (.1, .75, .65), (.1, -.60, .80), .60, (.9, -.3, .1), 0.), **H('L', (.18, .50, 1.36), (.2, .1, -1), (.1, .95, .2), .15, (.8, -.3, -.4)))
REL = P(RP, hp=(.03, .15, -.09), hr=(12, 14, 2), sp=(12, 20, 2), hd=(2, 0, 0), fl=(.15, .30, 0, 8, 0, 0, 0), fr=(*SNF['fr'][:4], 40, 0, 0), **H('R', (-.18, .60, 1.58), (.1, .92, -.35), (.1, .35, .93), .20, (.9, -.1, -.3), 0.), **H('L', (.34, .06, 1.02), (.5, 0, -.8), (.1, .8, -.3), .3, (.8, -.5, -.3)))
FOL = P(REL, hp=(.04, .19, -.12), hr=(24, 18, 2), sp=(22, 24, 2), hd=(6, 0, 0), fr=(*SNF['fr'][:4], 50, 0, 0), **H('R', (.08, .52, .94), (.15, -.30, -.92), (.35, .88, -.25), .25, (.9, -.1, -.3), 0.))
TS_ = Keys([(0, P(RP, **two(.20, .20, .95, curl=.3), )), (.13, P(PK_, hp=(0, -.05, -.18), hr=(24, 0, 0), sp=(14, 0, 0), hd=(26, 0, 0), **SNF, **two(.25, .42, .76, curl=.25))), (.25, P(PK_, hp=(0, -.09, -.36), hr=(34, 0, 0), sp=(20, 0, 0), hd=(34, 0, 0), **SNF, **two(.19, .40, .46, curl=.2))), (.58, P(PK_, **SNF, **two(.13, .38, .075, curl=.15))), (.80, P(PK_, **SNF, **two(.065, .38, .085))), (1.20, P(PAK, **two(.055, .23, 1.05))), (1.40, P(PAK, **two(.050, .23, 1.07, .5))), (1.58, P(PAK, **two(.050, .23, 1.04, -.5))), (1.76, P(PAK, **two(.050, .23, 1.07, .5))), (1.92, P(PAK, hd=(4, 0, 0), **two(.050, .23, 1.06))), (2.28, THR), (2.40, moved(THR, rp=(.0, -.02, .0))), (2.60, REL), (2.74, P(mix(REL, FOL, .5), **H('R', (-.07, .74, 1.28), (.1, .45, -.9), (.2, .85, .42), .20, (.9, -.1, -.3), 0.))), (2.92, FOL), (3.22, P(FOL, hr=(12, 8, 0), sp=(8, 6, 0), hp=(.03, .15, -.06), hd=(-4, 0, 0))), (3.8, P(RP, hp=(.018, .004, -.007), rw=(0,), lw=(0,), rp=(-.25, .2, .9), lp=(.25, .2, .9)))], lag=dict(gr=-.02))
TS0 = P(RP, **two(.24, .12, .86, curl=.3))
for k in ('lw', 'rw'): TS_.C[k][0] = A([0.])
home('throw_snow', 3.8, TS_, False, auto=True, R='snowball', posture='stand', child=True, events=[(.70, 'grab'), (1.4, 'pack'), (1.76, 'pack'), (2.60, 'release')])

# ---------------- toys
def ring(a, r=.035, z=.36): return dict(rp=(-.055 + .0 + r * math.cos(a), .215 + .012, z + r * math.sin(a)))
SQK = P(SQUAT, kl=(30,), kr=(30,), **H('L', (.060, .335, .400), (.85, -.3, .2), (.45, .70, -.35), .35, (.85, .25, -.5)), **H('R', (-.060, .325, .385), (.85, -.3, .2), (.45, .70, -.35), .35, (.85, .25, -.5)))      # elbows inside the knees, hands together
TPB = P(SQUAT, kl=(30,), kr=(30,), hp=(0, -.17, -.665), hd=(32, 0, 0), **H('L', (.045, .235, .43), (.8, -.2, .4), (.55, .75, .1), .50, (.95, .1, -.2)), **H('R', (-.055, .247, .43), (.6, .1, -.7), (.6, .7, .1), .55, (.85, -.2, -.45)))
TPK = LK(9., [(0, TPB), (1.9, TPB), (2.25, P(TPB, sp=(20, -12, 0), hd=(24, 0, 0), **H('R', (-.12, .34, .68), (.6, .3, -.6), (.2, .8, .5), .55, (.9, .0, -.35)))), (2.50, P(TPB, hr=(30, 0, 0), sp=(28, 10, 0), hd=(34, 0, 0), **H('R', (-.10, .42, .20), (.3, -.2, -.9), (.2, .9, -.4), .15, (.85, -.2, -.4)))), (2.75, P(TPB, sp=(26, 2, 0), hd=(32, 0, 0), **H('R', (-.14, .38, .36), (.3, -.2, -.9), (.2, .9, -.2), .3, (.80, .1, -.5)))), (3.4, P(SQK, hd=(36, -6, 0))), (4.4, P(SQK, hd=(37, 9, 4))), (5.3, P(SQK, hd=(36, -5, -4))), (6.0, P(SQK, hr=(22, 0, 0), sp=(18, 0, 0), hd=(24, 0, 0), **two(.09, .26, .62, curl=.06))), (7.4, P(SQK, hr=(22, 0, 0), sp=(18, 0, 0), hd=(26, 0, 0), **two(.09, .26, .62, curl=.06))), (8.1, P(SQK, hr=(34, 0, 0), hd=(36, 0, 0), **H('R', (-.03, .45, .10), (.3, -.2, -.9), (.3, .85, -.45), .35, (.85, -.2, -.4))))])
def play_top(t, T_=9.):
    p = TPK(t); w = plateau(t, .15, 1.85, .2); a = 2 * PI * 2.2 * t; p = add(p, rp=(.0, .012 * math.cos(a) * w, .035 * math.sin(a) * w)); c = plateau(t, 6.0, 7.4, .2); k = max(bump(t, x, .16) for x in (6.25, 6.6, 6.95, 7.3)) * c; k = k if c > 0 else 0; return alive(add(p, lp=(-.058 * k, 0, 0), rp=(.058 * k, 0, 0)), t / T_, 3, .8)
home('play_top', 9., play_top, R='top', posture='squat', child=True, events=[(.2, 'wind'), (2.5, 'throw'), (6.25, 'clap'), (6.6, 'clap'), (6.95, 'clap'), (8.1, 'grab')], scene=lambda t, h: [('ball', (-.03, .60, .03), .03, 'gold')] if 2.5 < t < 8.1 else [])
BP = .55; NB = 6
def _tap(t):
    """height of the tapping hand: down with the ball, up to meet it"""
    u = (t / BP) % 1; return curve([(0, .0), (.22, -.13), (.62, .03), (.86, .035)], u, 1.)
def ball_at(t):
    if t < NB * BP: u = (t / BP) % 1; top, r = .86, .07; g = u / .5 if u < .5 else (1 - u) / .5; return (-.16, .42, r + (top - r) * (1 - g ** 1.7))
    return None
BLL = P(RP, hp=(-.01, -.02, -.06), hr=(8, 0, 0), sp=(12, 0, 0), hd=(30, -10, 0), fl=(.13, .05, 0, 14, 0, 0, 0), fr=(-.14, -.03, 0, -14, 0, 0, 0), **H('L', (.18, .36, 1.0), (.6, -.3, .3), (.3, .8, -.2), .3, (.8, -.4, -.4), w=0.))
TAPH = lambda z: H('R', (-.16, .38, .955 + z), (.05, .1, -1), (.15, .95, -.1), .14, (.85, -.3, -.35)); HOLD = P(BLL, hd=(4, 8, 4), sp=(4, 0, 0), hr=(3, 0, 0), **two(.085, .30, 1.10, curl=.25))
def play_ball(t, T_=4.8):
    """six taps while the knees keep the beat, then the ball is caught in both hands, a proud look, off again"""
    w = plateau(t, 3.22, 4.72, .30); b = P(BLL, **TAPH(_tap(t)), sp=(12, -3, 0)); k = cs(t / BP, 1, .2); p = add(b, hp=(0, 0, .014 * k), hd=(-5 * k, 0, 0), sp=(1.5 * k, 0, 0)) if t < 3.6 else b; return alive(mix(p, HOLD, w), t / T_, 2, .7)
home('play_ball', 4.8, play_ball, both='temari', posture='stand', child=True, events=[((i + .5) * BP, 'bounce') for i in range(NB)] + [(3.45, 'catch')], scene=lambda t, h: [('ball', ball_at(t) or tuple((a + b) / 2 for a, b in zip(h('R'), h('L'))), .07, 'gold')])
def stk(pos, blade, edge): return dict(sword(pos, blade, edge), two=(1,), gl=(.8,), gr=(.8,), re=(-.8, -.3, -.5), le=(.8, -.3, -.5), ls=(1,))
SF0 = P(RP, hp=(0, -.02, -.10), hr=(6, -8, 0), sp=(6, 6, 0), hd=(2, 0, 0), fl=(.12, -.14, 0, 24, 0, 0, 0), fr=(-.12, .16, 0, -8, 0, 0, 0), kl=(6,), kr=(6,), lp=(.05, .3, .9), lq=grip('L', (0, .4, .9), (-.5, .8, 0)), **stk((-.02, .34, 1.02), (.05, .62, .78), (.02, .78, -.62)))
UPS = P(SF0, hp=(0, -.06, -.07), hr=(-3, -4, 0), sp=(-8, 2, 0), hd=(0, 0, 0), cl=(12, 0), cr=(12, 0), **stk((-.05, .24, 1.66), (.12, -.55, .80), (.02, .80, .55))); DWN = P(SF0, hp=(0, .06, -.17), hr=(18, -4, 0), sp=(20, 4, 0), hd=(8, 0, 0), fl=(.12, -.14, 0, 24, 24, 0, 0), **stk((.0, .46, .88), (.02, .94, -.30), (.0, -.30, -.94)))
SID = P(SF0, hp=(-.03, -.03, -.09), hr=(2, -24, 0), sp=(4, -22, -3), hd=(2, 6, 0), **stk((-.17, .31, 1.22), (-.42, .10, .90), (.30, .90, .05))); SWP = P(SF0, hp=(.04, .03, -.14), hr=(10, 14, 0), sp=(10, 26, 3), hd=(4, 10, 0), **stk((.05, .47, .98), (.38, .92, -.05), (.30, -.18, -.93)))
SFK = LK(6., [(0, SF0), (.40, UPS), (.62, UPS), (.86, DWN), (1.10, moved(DWN, sp=(3, 0, 0))), (1.35, P(mix(DWN, UPS, .5), rp=(-.02, .46, 1.24))), (1.6, UPS), (1.8, UPS), (2.02, DWN), (2.3, DWN), (2.75, SID), (2.95, SID), (3.22, SWP), (3.45, moved(SWP, sp=(0, 6, 2), hp=(.02, 0, 0))), (3.95, P(SF0, sp=(0, 4, 0), hd=(-6, 0, 6))), (4.5, P(SF0, hp=(0, 0, -.03), fl=SF0['fl'], sp=(-3, 6, 0), hd=(-8, 0, 0), **stk((-.02, .28, .94), (.05, .45, .9), (.02, .9, -.45)))), (4.95, P(SF0, hp=(0, -.09, -.05), hr=(26, -6, 0), sp=(18, 4, 0), hd=(42, 0, 0), **stk((-.02, .40, .86), (.05, .72, .66), (.02, .66, -.72)))), (5.3, P(SF0, hp=(0, -.09, -.05), hr=(26, -6, 0), sp=(18, 4, 0), hd=(43, 0, 0), **stk((-.02, .40, .86), (.05, .72, .66), (.02, .66, -.72))))])
home('stick_fight', 6., SFK, R='stick', posture='stand', child=True, auto=True, events=[(.74, 'swing'), (1.92, 'swing'), (3.08, 'swing'), (4.95, 'bow')])

# ---------------- hiding, sulking, joy
PH0 = P(RP, hp=(-.12, -.17, -.29), hr=(12, 0, 0), sp=(8, 0, 0), hd=(4, 0, 0), fl=(.10, -.07, 0, 14, 8, 0, 0), fr=(-.20, -.19, 0, -12, 16, 0, 0), kl=(6,), kr=(6,), **H('L', (.12, .208, .99), (0, 1, 0), (.25, .1, .95), .12, (.6, -.4, -.8)), **H('R', (-.18, .208, 1.00), (0, 1, 0), (.1, .05, .95), .12, (.6, -.4, -.8)))
PH1 = P(PH0, hp=(.03, -.15, -.26), hr=(11, -4, 8), sp=(8, -6, 20), hd=(4, -10, 24), **H('L', (.150, .208, .960), (0, 1, 0), (.40, .08, .9), .12, (.6, -.3, -.8)), **H('R', (-.075, .208, 1.045), (0, 1, 0), (.45, .02, .85), .10, (.6, -.3, -.8))); GIG = P(PH0, hp=(-.13, -.19, -.33), sp=(18, 0, 0), hd=(22, 14, 0), **H('R', (-.06, .15, 1.10), (.25, -.95, .1), (.70, .15, .60), .22, (.8, .1, -.6)))
PHK = LK(7., [(0, PH0), (.55, PH0), (1.25, PH1), (2.0, moved(PH1, hd=(0, 6, 2))), (2.25, moved(PH1, hd=(-2, -4, 2))), (2.55, P(PH0, hp=(-.15, -.17, -.34), sp=(13, 0, 0))), (3.2, GIG), (4.3, GIG), (4.9, PH0), (5.6, mix(PH0, PH1, .75)), (6.1, mix(PH0, PH1, .85)), (6.5, P(PH0, hp=(-.14, -.17, -.32)))], lag=dict(hd=-.05))
def peek_hide(t): g = plateau(t, 3.1, 4.4, .2) * math.sin(2 * PI * 5.5 * t); return alive(add(PHK(t), sp=(1.2 * g, 0, 0), cl=(2.4 * g, 0), cr=(2.4 * g, 0)), t / 7, 3, .8)
home('peek_hide', 7., peek_hide, auto=True, posture='squat', child=True, events=[(1.2, 'peek'), (3.2, 'giggle'), (5.6, 'peek')], scene=[('box', (-.40, .275, .75), (.56, .02, .75), 'white')])
HB = P(RP, hp=(0, -.03, -.05), hr=(6, 0, 0), sp=(8, 0, 0), hd=(2, 0, 0), fl=(.10, .0, 0, 8, 0, 0, 0), fr=(-.10, -.03, 0, -8, 0, 0, 0), **H('L', (.14, .27, 1.14), (.85, .25, -.4), (.1, .95, .2), .85, (.75, -.4, -.5)), **H('R', (-.14, .27, 1.12), (.85, .25, -.4), (.1, .95, .2), .85, (.75, -.4, -.5)))
HBK = LK(6.4, [(0, HB), (.7, P(HB, hp=(.09, -.03, -.06), sp=(6, -8, 20), hr=(6, 0, 7), hd=(0, -6, 20))), (2.2, P(HB, hp=(.095, -.03, -.06), sp=(6, -8, 21), hr=(6, 0, 7), hd=(3, -2, 22))), (2.6, P(HB, hp=(0, -.02, -.09), sp=(14, 0, 0), hd=(14, 0, 0))), (3.5, P(HB, hp=(0, -.02, -.08), sp=(13, 0, 0), hd=(12, 0, 0))), (4.2, P(HB, hp=(-.09, -.03, -.06), sp=(6, 8, -20), hr=(6, 0, -7), hd=(0, 6, -20))), (5.4, P(HB, hp=(-.09, -.03, -.06), sp=(6, 8, -20), hr=(6, 0, -7), hd=(2, 0, -22)))], lag=dict(hd=-.06))
home('hide_behind', 6.4, lambda t: alive(HBK(t), t / 6.4, 4, .9), auto=True, posture='stand', child=True, scene=[('rod', (0, .43, .75), (0, .43, 1.6), .13, 'cloth')])
SK = P(FOLD, hp=(-.02, -.01, -.02), sp=(12, 2, -2), hd=(27, 22, 3), cl=(6, 8), cr=(6, 8))
def sulk(t, T_=8.):
    """arms crossed, chin down, the toe scuffs the ground twice, a big sigh, one look to see whether anybody noticed"""
    k = plateau(t, .7, 2.3, .22); q = math.sin(2 * PI * 1.45 * (t - .9)) * k; sigh = curve([(0, 0.), (2.9, 0.), (3.7, 1.), (4.1, .9), (5.0, -.5), (6.2, 0.)], t, T_); look = plateau(t, 5.4, 6.9, .28); p = P(SK, hp=(.03 * k - .02, -.01, -.02 - .01 * k)); f = p['fr']
    p = P(p, fr=(f[0], f[1] + .03 * k + .055 * q, .018 * k, f[3], 30 * k + 6 * q, 0, 0)); return add(p, sp=(-5 * sigh, 0, 0), cl=(8 * sigh, 0), cr=(8 * sigh, 0), hd=(-7 * sigh - 12 * look, -58 * look, -3 * look), hp=(0, 0, .006 * sigh), lp=(0, .002, .014 * sigh), rp=(0, .002, .014 * sigh))
home('sulk', 8., sulk, posture='stand', child=True, events=[(1.0, 'scuff'), (1.7, 'scuff'), (4.2, 'sigh')])
JT = .60
def jump_joy(t, T_=3 * JT):
    """three jumps, fists up; the last one is the highest"""
    i = int(t / JT) % 3; u = (t / JT) % 1; h = (.17, .17, .24)[i]; a, b = .24, .86; air = (u - a) / (b - a); z = 4 * h * air * (1 - air) if 0 < air < 1 else 0.; cr_ = curve([(0, .55), (.10, 1.), (.24, 0.), (.86, 0.)], u, 1.); tuck = math.sin(PI * min(1, max(0, air))) ** 2; up = curve([(0, .35), (.10, .15), (.34, 1.), (.62, 1.), (.90, .5)], u, 1.)
    ft = lambda m: (m * .11, -.02 - .05 * tuck, z * 1. + .07 * tuck, 10 * m, 40 * sm(.17, .25, u) * (1 - sm(.80, .88, u)) if True else 0, 0., 0.)
    arm = lambda S: H(S, ((1 if S == 'L' else -1) * (.32 - .02 * up), .16 - .06 * up, 1.18 + .72 * up + z), (.5, .4, .1), (.15, .2, .9), .85, (.9, -.1, -.3)); return P(RP, hp=(0, -.02 - .05 * cr_, z - .012 - .16 * cr_ - .02 * (1 - cr_)), hr=(12 * cr_, 0, 0), sp=(14 * cr_ - 6 * up, 6 * sn(t / T_), 0), hd=(-6 * up, 0, 5 * sn(t / T_, 1, .1)), fl=ft(1), fr=ft(-1), kl=(8,), kr=(8,), cl=(6 * up, 0), cr=(6 * up, 0), **arm('L'), **arm('R'))
home('jump_joy', 3 * JT, jump_joy, posture='stand', child=True, events=[(i * JT + .86 * JT, 'land') for i in range(3)] + [(i * JT + .24 * JT, 'jump') for i in range(3)])
HWT = 24 / 30
def hand_walk(t, T_=4 * HWT, V=1.7):
    """the right hand up in the hand of the parent on his right; quick springy steps, looks up at the parent, then at the world"""
    p = walk(t, HWT, V); u = t / HWT; w = plateau(t, .3, 1.7, .4); b = cs(u, 2, .30); return add(P(p, **H('R', (-.40, .10 + .012 * cs(u, 1, .1), 1.27 + .008 * b), (.05, .85, -.35), (-.15, .35, .9), .62, (.45, -.35, -.85))), hp=(-.012, 0, .008 * b), sp=(0, 0, -4), hd=(-3 - 17 * w, -34 * w + 14 * (1 - w) * sn(t / T_, 1, .5), -4), cr=(9, 0), al=(-9 * cs(u, 1, .05), 6, 0, 6, 0, 0, 0))
home('hand_walk', 4 * HWT, hand_walk, auto=True, speed=1.7, posture='walk', child=True, events=[e for i in range(4) for e in ((i * HWT + .02, 'step_l'), ((i + .5) * HWT + .02, 'step_r'))])
