"""Chores and trades. Heights of the work are written in the scene of each clip: kitchen boards .80, dough board .75, anvil .55, plane beam .70, low desks .30, loom breast beam .72, drum 1.20."""
from anims_home_base import *

def tab(f, z, hx=.35, hf=.20, m='wood'): return ('box', (0, f, z - .02), (hx, hf, .02), m)
ELB = (.75, -.45, -.5)

# ---------------- kitchen, standing
RIM = H('L', (.235, .325, .93), (.1, .1, -1), (.35, .9, -.15), .30, (.8, -.4, -.4))
def ladle_at(x, f, z, tx=0., tf=0.): return T('R', (x, f, z), (-.10 + tx, -.22 + tf, 1), (.75, .60, .2), .80, (.8, -.3, -.4))
def cook_stir(t, T_=8.):
    """slow turns of unequal width; tastes once, thinks, goes back to it"""
    a = 2 * PI * (t / 1.6); r = .040 + .012 * sn(t / T_, 1, .1); w = plateau(t, 4.95, 7.75, .55); st_ = P(WORK, hp=(.012 * math.cos(a), .02, -.03), hr=(7, 2 + 1.5 * math.cos(a), 0), sp=(12, 3 + 2 * math.cos(a), 1.5 * sn(t / T_)), hd=(30, 4 + 2 * math.cos(a), 0), **RIM, **ladle_at(-.05 + r * math.cos(a), .345 + .8 * r * math.sin(a), 1.13, -.09 * math.cos(a), -.07 * math.sin(a)))
    if w <= 0: return alive(st_, t / T_, 3, .7)
    b = KT(t); p = mix(st_, b, w); return alive(p, t / T_, 3, .7)
_tst = P(WORK, hp=(0, -.02, -.03), hr=(8, 0, 0), sp=(15, -4, 0), hd=(20, -5, 0), **RIM); _mo = spot(_tst, 'head', (0, -.125, 1.605)); _tst = P(_tst, **T('R', (_mo[0] - .29, _mo[1] + .185, _mo[2] + .195), (-.76, .36, .54), (.45, .88, .05), .80, (.75, -.1, -.65)))      # the ladle slopes from the hand to the lips
KT = Keys([(4.6, P(_tst, sp=(12, 0, 0), hd=(28, 0, 0), **ladle_at(-.03, .42, 1.22))), (5.45, moved(P(_tst, sp=(14, 0, 0), hd=(26, 0, 0)), rp=(-.02, .05, -.16))), (5.95, _tst), (6.35, moved(_tst, hd=(-3, 0, 2))), (6.75, P(_tst, sp=(8, 0, 0), hr=(4, 0, 0), hd=(-4, 14, 4), **ladle_at(-.12, .42, 1.36, -.2, .3))), (7.2, P(_tst, sp=(9, 0, 0), hr=(5, 0, 0), hd=(6, 8, 2), **ladle_at(-.10, .40, 1.28))), (8.0, P(_tst, sp=(12, 0, 0), hd=(28, 0, 0), **ladle_at(-.03, .42, 1.16)))])
home('cook_stir', 8., cook_stir, R='ladle', posture='stand', child=True, events=[(.2, 'stir'), (5.95, 'taste')], scene=[('rod', (0, .43, .66), (0, .43, .88), .14, 'black'), tab(.45, .66, .4, .25)])
def hearth_stir(t, T_=6.4):
    """the pot hangs over the irori"""
    a = 2 * PI * t / 1.6; w = plateau(t, 3.3, 5.6, .5); p = P(lean(SZ, 16, 14, 34), hp=(.006 * math.cos(a), -.28, -.632), sp=(20, 2 * math.cos(a), 0), **H('L', (.20, .10, .30), (0, 0, -1), (.2, .9, -.3), .15, ELB), **T('R', (-.05 + .045 * math.cos(a), .275 + .035 * math.sin(a), .56), (-.12 - .1 * math.cos(a), -.45 - .1 * math.sin(a), 1), (.75, .6, .3), .80, (.8, -.3, -.4)))
    return alive(add(p, hd=(-16 * w, 22 * w, 0), sp=(-4 * w, 3 * w, 0)), t / T_, 2)
home('hearth_stir', 6.4, hearth_stir, R='ladle', posture='seiza', child=True, events=[(.2, 'stir')], scene=[('rod', (0, .44, .10), (0, .44, .30), .12, 'black')])
CHOP = (.10, .42, .74, 1.06, 1.38, 1.70); CT = 3.8
def cook_chop(t):
    """six quick cuts while the left hand walks back, then the slices are pushed aside"""
    dn = max(bump(((t - c + CT / 2) % CT) - CT / 2, 0, .16) for c in CHOP); w = 1 - plateau(t, 1.95, 3.65, .28); k = min(1, max(0, (t - .1) / 1.6)) if t < 3.2 else 0; k = curve([(0, 0.), (1.75, 1.), (3.1, .1)], t, CT); push = plateau(t, 2.05, 3.2, .4)
    z = .895 + .05 * (1 - dn); p = P(WORK, hp=(0, .03, -.035), sp=(15, 2, 0), hd=(35, 2, 0), hr=(9, 0, 0), **H('L', (.085 + .055 * k, .335, .845), (.15, -.35, -1), (.55, .75, -.55), .62, ELB), **T('R', (-.085 + .045 * k * w - .07 * push, .300 + .02 * (1 - dn) - .02 * push, z - .03 * push), (.38 + .25 * push, .90, -.12 + .16 * (1 - dn)), (.05, .1, -1), .80, (.75, -.5, -.4)))
    return alive(add(p, hp=(0, 0, -.004 * dn * w), hd=(-8 * push, -8 * push, 0)), t / CT, 1, .8)
home('cook_chop', CT, cook_chop, R='knife', posture='stand', events=[(c, 'chop') for c in CHOP], scene=[tab(.42, .80), ('box', (0, .42, .81), (.2, .13, .012), 'white'), ('rod', (-.02, .43, .845), (.12, .43, .845), .025, 'green')])
def knead(t, T_=4.4):
    """push with the heel of both hands and the whole back, fold, a quarter turn; the third push is the lazy one"""
    a = curve([(0, 0.), (.45, 1.), (.85, .15), (1.45, 0.), (1.90, 1.), (2.3, .15), (2.9, 0.), (3.35, .75), (3.8, .1)], t, T_); f = curve([(0, 0.), (.6, 0.), (1.05, 1.), (1.4, 0.), (2.05, 0.), (2.5, 1.), (2.85, 0.), (3.5, 0.), (3.95, 1.), (4.35, .0)], t, T_)
    return alive(P(WORK, hp=(0, .0 + .075 * a, -.05 - .015 * a), hr=(9 + 6 * a, 0, 0), sp=(17 + 5 * a, 2 * f, 0), hd=(36, 0, 0), fl=(.13, .10, 0, 12, 0, 0, 0), fr=(-.14, -.16, 0, -16, 6 + 8 * a, 0, 0), **H('L', (.060 + .02 * f, .325 + .125 * a, .835 + .05 * f), (.12, -.10 - .25 * a, -1), (.30, .92, .10 + .3 * a - .5 * f), .22 + .4 * f, ELB), **H('R', (-.060 - .02 * f, .325 + .125 * a, .835 + .05 * f), (.12, -.10 - .25 * a, -1), (.30, .92, .10 + .3 * a - .5 * f), .22 + .4 * f, ELB)), t / T_, 1, .8)
home('knead', 4.4, knead, posture='stand', child=True, events=[(.35, 'press'), (1.80, 'press'), (3.25, 'press')], scene=[tab(.45, .75), ('ball', (0, .43, .79), .075, 'white')])
WB = P(lean(SZ, 24, 18, 48), hp=(0, -.265, -.628))
def wash_bowls(t, T_=6.6):
    """rubs the inside of the bowl round and round over the tub, rinses it, looks at it, takes the next"""
    a = 2 * PI * t * 1.5; w = plateau(t, .15, 3.2, .3); dip = plateau(t, 3.3, 4.5, .35); see = plateau(t, 4.6, 5.8, .4); zz = .345 - .10 * dip + .10 * see; b = (.075, .245 - .03 * see, zz)
    return alive(P(WB, sp=(24 - 7 * see, 0, 0), hd=(48 - 10 * see, 4, 5 * see), **H('L', b, (.55, -.25, .8), (.65, .75, -.1), .36, ELB), **H('R', (-.035 + .026 * math.cos(a) * w - .05 * see - .02 * dip, .255 + .02 * math.sin(a) * w - .04 * see, zz + .055 + .012 * math.sin(a) * w - .03 * see), (.45, .1, -1), (.75, .6, -.35), .30, ELB)), t / T_, 2)
home('wash_bowls', 6.6, wash_bowls, R='cloth', L='bowl', posture='seiza', child=True, events=[(.3, 'scrub'), (3.6, 'water')], scene=[('rod', (0, .32, .02), (0, .32, .20), .19, 'wood')])
SCR = P(TWOK, hp=(0, .02, -.44), hr=(52, 0, 0), sp=(16, 0, 0), hd=(48, 0, 0), kl=(6,), kr=(6,))
_w = P(SCR, hp=(0, -.18, -.50), hr=(14, 0, 0), sp=(16, 0, 0), hd=(12, -4, 0), **H('L', (.14, .10, .40), (0, 0, -1), (.3, .85, -.35), .14, ELB)); _b = spot(_w, 'head', (0, -.115, 1.715))
WIPE0, WIPE1 = (P(_w, hd=(12, y, 0), **H('R', (_b[0] + x, _b[1] + .08, _b[2] + .005), (.25, -1, .1), (.90, .05, .35), .30, (.9, .25, -.35))) for x, y in ((-.035, -5), (-.095, 6)))
def scrub(t, T_=5.):
    """both hands on the floor cloth, long pushes; sits back once to wipe the brow"""
    a = curve([(0, 0.), (.40, 1.), (.85, 0.), (1.25, 1.), (1.7, 0.), (2.1, 1.), (2.6, 0.)], t, T_) if t < 2.7 else 0.; w = plateau(t, 2.65, 4.9, .70); q = math.sin(2 * PI * t / .85) * (1 - w)
    p = P(SCR, hp=(0, -.035 + .07 * a, -.462), hr=(57 + 3 * a, 0, 0), **H('L', (.075 + .02 * q, .36 + .17 * a, .045), (.05, 0, -1), (.25, .95, 0), .08, (.9, -.3, .1)), **H('R', (-.075 + .02 * q, .36 + .17 * a, .045), (.05, 0, -1), (.25, .95, 0), .08, (.9, -.3, .1)))
    r = mix(p, mix(WIPE0, WIPE1, sm(3.55, 4.05, t)), w); k = 4 * w * (1 - w); return moved(r, rp=(-.05 * k, .02 * k, .04 * k), lp=(.03 * k, -.04 * k, .05 * k))
home('scrub', 5., scrub, both='cloth', posture='kneel', child=True, events=[(.1, 'rub'), (.95, 'rub'), (1.8, 'rub')])

# ---------------- the fire
TF = P(lean(SZ, 22, 16, 38), **H('L', (.17, .11, .29), (0, 0, -1), (.2, .85, -.35), .15, ELB)); TNG = lambda x, f, z, dn=.55: T('R', (x, f, z), (.12, .85, -dn), (.85, -.05, .1), .78, (.8, -.4, -.4))
BLOW = P(TF, hp=(0, -.17, -.585), hr=(50, 0, 0), sp=(30, 0, 0), hd=(60, 0, 0), **H('L', (.20, .20, .066), (0, 0, -1), (.1, .95, 0), .08, (.9, -.3, .1)), **TNG(-.22, .24, .13, .2))
TF_ = LK(9.6, [(0, P(TF, **TNG(-.13, .20, .33))), (.6, P(TF, **TNG(-.10, .24, .30))), (1.0, P(TF, **TNG(-.05, .25, .29))), (1.5, P(TF, **TNG(-.11, .26, .31))), (2.0, P(TF, **TNG(-.04, .23, .29))), (2.7, P(TF, **TNG(-.12, .20, .35), hd=(30, 0, 0))), (3.8, BLOW), (4.2, moved(BLOW, hd=(3, 0, 0), sp=(2, 0, 0))), (4.8, moved(BLOW, hd=(-3, 0, 0), sp=(-3, 0, 0))), (5.2, moved(BLOW, hd=(3, 0, 0), sp=(2, 0, 0))), (5.8, BLOW), (7.0, P(SZ, sp=(5, 0, 0), hd=(12, 0, 0), **H('L', (.17, .06, .30), (0, 0, -1), (.2, .85, -.35), .15, ELB), **TNG(-.17, .12, .36))), (8.2, P(SZ, sp=(6, 0, 0), hd=(10, 14, 3), **H('L', (.17, .06, .30), (0, 0, -1), (.2, .85, -.35), .15, ELB), **TNG(-.17, .12, .36)))])
home('tend_fire', 9.6, lambda t: alive(TF_(t), t / 9.6, 3, .7), R='tongs', posture='kneel', events=[(1.0, 'poke'), (2.0, 'poke'), (4.0, 'blow'), (5.1, 'blow')], scene=[('box', (0, .62, .03), (.18, .16, .03), 'glow')])
def fan_fire(t, T_=5.):
    """quick beats from the wrist, the face turned from the smoke, a rest to look whether it takes"""
    w = 1 - plateau(t, 3.3, 4.6, .4); q = math.sin(2 * PI * 3 * t) * w; p = P(lean(SZ, 12, 12, 20), hd=(22, 14 * w - 4, 5 * w), **H('L', (.155, .05, .295), (0, 0, -1), (.3, .85, -.35), .14, ELB), **T('R', (-.12 + .008 * q, .15 + .035 * q, .46 + .015 * q - .06 * (1 - w)), (.35, .90 - .06 * q, .02 + .42 * q), (.90, -.35, 0), .80, (.8, -.4, -.4))); return alive(add(p, sp=(.8 * q, 0, 0), cr=(1.5 * q, 0)), t / T_, 2)
home('fan_fire', 5., fan_fire, R='fan', posture='seiza', child=True, events=[(.1, 'fan')], scene=[('box', (0, .62, .10), (.15, .15, .10), 'black'), ('box', (0, .62, .205), (.10, .10, .008), 'glow')])

# ---------------- cloth
def fl(x, f, z, y=.9, curl=.55): return H('L', (x, f, z), (.15, -.1, -1), (.35, y, -.35), curl, ELB)
def fr(x, f, z, y=.9, curl=.55): return H('R', (x, f, z), (.15, -.1, -1), (.35, y, -.35), curl, ELB)
FC = P(lean(SZ, 18, 14, 38)); FD = P(lean(SZ, 30, 20, 50), hp=(0, -.262, -.622))
FK = LK(9., [(0, P(FD, **fl(.20, .28, .09), **fr(-.20, .28, .09))), (.6, P(FC, **fl(.20, .19, .34), **fr(-.20, .19, .34))), (.8, P(FC, **fl(.21, .22, .29), **fr(-.21, .22, .29))), (1.0, P(FC, **fl(.20, .19, .35), **fr(-.20, .19, .35))), (1.6, P(FD, **fl(.20, .17, .10), **fr(-.20, .17, .10))), (2.3, P(FD, **fl(.20, .20, .10), **fr(-.20, .20, .10))), (2.8, P(FC, **fl(.10, .20, .26), **fr(-.19, .20, .13))), (3.3, P(FD, **fl(-.02, .22, .09), **fr(-.19, .20, .10))), (3.9, P(FC, **fl(.15, .20, .13, curl=.2), **fr(-.06, .20, .25))), (4.4, P(FD, **fl(.14, .22, .08, curl=.1), **fr(.045, .22, .09))), (5.0, P(FD, **fl(.09, .24, .065, curl=.08), **fr(-.05, .23, .065, curl=.08))), (5.5, P(FD, **fl(.17, .27, .065, curl=.08), **fr(-.14, .28, .065, curl=.08))), (6.0, P(FD, **fl(.09, .22, .065, curl=.08), **fr(-.05, .21, .065, curl=.08))), (6.8, P(FC, **fl(.13, .19, .22, curl=.35), **fr(-.12, .19, .22, curl=.35))), (7.6, P(FD, sp=(24, 16, 4), hd=(44, 26, 0), **fl(.34, .15, .12, curl=.3), **fr(.09, .20, .12, curl=.3))), (8.3, P(FC, sp=(18, -4, 0), hd=(34, -10, 0), **fl(.15, .19, .22), **fr(-.22, .22, .18)))])
home('fold_cloth', 9., lambda t: alive(FK(t), t / 9, 2, .8), both='cloth', posture='kneel', child=True, events=[(.8, 'flap'), (5.2, 'smooth')], scene=[('box', (0, .30, .03), (.17, .12, .015), 'cloth')])
SW = P(SZ, sp=(13, 0, 0), hd=(34, 3, 3), **H('L', (.060, .055, .505), (.75, -.35, -.15), (.55, .55, .5), .58, (.8, -.3, -.5))); ND = lambda x, f, z, d=(.85, .1, .15): T('R', (x, f, z), (.10, .35, .9), d, .66, (.85, -.25, -.45), 0.)
SWK = LK(8.8, [(0, P(SW, **ND(-.095, .085, .530))), (.45, P(SW, **ND(-.055, .080, .520))), (.75, P(SW, **ND(-.060, .085, .540))), (1.65, P(SW, sp=(12, -5, -1), hd=(30, -8, 0), **ND(-.340, .120, .700, (.6, .2, -.5)))), (1.85, P(SW, sp=(12, -5, -1), hd=(31, -6, 0), **ND(-.345, .120, .705, (.6, .2, -.5)))), (2.6, P(SW, **ND(-.095, .085, .530))), (3.0, P(SW, **ND(-.055, .080, .520))), (3.3, P(SW, **ND(-.060, .085, .540))), (4.15, P(SW, sp=(12, -5, -1), hd=(30, -8, 0), **ND(-.320, .110, .690, (.6, .2, -.5)))), (5.0, P(SW, **ND(-.095, .085, .530))), (5.6, P(SW, sp=(19, 0, 0), hd=(26, 3, 0), lp=(.050, .005, .735), **ND(-.075, .02, .745))), (5.85, P(SW, sp=(19, 0, 0), hd=(24, -5, 5), lp=(.050, .005, .738), **ND(-.095, .02, .745))), (6.6, P(SW, sp=(8, 0, 0), hd=(22, 6, 8), lp=(.080, .11, .570), **ND(-.13, .10, .540))), (7.6, P(SW, sp=(8, 0, 0), hd=(23, 4, -3), lp=(.080, .11, .570), **ND(-.13, .10, .540)))])
home('sew', 8.8, lambda t: alive(SWK(t), t / 8.8, 3, .8), R='needle', L='cloth', posture='seiza', events=[(.6, 'stitch'), (3.1, 'stitch'), (5.8, 'bite')])
# ---------------- the loom: seat .35, feet on two treadles
LMB = P(BEN, hp=(0, -.26, -.480), hr=(2, 0, 0), sp=(12, 0, 0), hd=(24, 0, 0), fl=(.11, .24, .05, 4, -8, 0, 0), fr=(-.11, .24, .05, -4, -8, 0, 0))
def weave(t, T_=4.4):
    """left foot down, shuttle from the right to the left, beam pulled twice; then the other way"""
    h = T_ / 2; k = 0 if t < h else 1; x = t - k * h; th = plateau(x, .02, .95, .22); bt = plateau(x, .98, 2.10, .22); pull = bump(x, 1.40, .24) + .8 * bump(x, 1.80, .22); go = sm(.30, .48, x); s = 1 if k else -1      # s: hand that throws (-1 right)
    fly = bump(x, .34, .20); fL, fR = (0, 1) if k else (1, 0); d = sm(0, .22, x) - 0
    thr = lambda S, on: H(S, ((1 if S == 'L' else -1) * (.265 - .075 * (fly if on else bump(x, .55, .16) * -.3)), .235, .800), (.25, -.15, -1), (.80, .55, -.2), .5, ELB); bm = lambda S: H(S, ((1 if S == 'L' else -1) * .17, .305 - .115 * pull, .905), (.0, .35, -1), (.10, .95, -.25), .72, ELB)
    a = P(LMB, **thr('L', s > 0), **thr('R', s < 0)); b = P(LMB, **bm('L'), **bm('R')); p = mix(a, b, bt); lft = (1 - sm(0, .22, x)) if k == 0 else sm(0, .22, x); u = t / T_
    return add(p, hp=(0, 0, 0), sp=(-3.5 * pull, -s * 4 * fly, 0), hr=(0, 0, 0), hd=(0, (-1 if s < 0 else 1) * -14 * (1 - 2 * go) * th, 0), fl=(0, 0, .035 * lft, 0, -5 * lft, 0, 0), fr=(0, 0, .035 * (1 - lft), 0, -5 * (1 - lft), 0, 0))
home('weave', 4.4, weave, seat=.35, posture='seat', events=[(.02, 'treadle'), (.38, 'shuttle'), (1.42, 'beat'), (1.82, 'beat'), (2.22, 'treadle'), (2.58, 'shuttle'), (3.62, 'beat'), (4.02, 'beat')], scene=lambda t, h: [('box', (0, -.28, .31), (.35, .13, .03), 'wood'), ('box', (0, .17, .70), (.45, .02, .03), 'wood'), ('box', (0, .40, .74), (.34, .22, .004), 'white'), ('box', (0, (h('R')[1] + h('L')[1]) / 2 if (t % 2.2) > 1.2 and (t % 2.2) < 1.95 else .33, .86), (.38, .012, .05), 'wood'), ('box', (.11, .22, .02), (.05, .16, .02), 'wood'), ('box', (-.11, .22, .02), (.05, .16, .02), 'wood')])

# ---------------- brush and book. Low desk: top at .30, near edge at .13
DESK = [tab(.33, .30, .38, .19), ('box', (0, .30, .303), (.12, .15, .003), 'white'), ('box', (-.24, .30, .315), (.04, .06, .015), 'black')]
WRT = P(SZ, sp=(13, 0, 0), hd=(34, 0, 0), hr=(0, 0, 0), **H('L', (.150, .185, .335), (.1, 0, -1), (.45, .88, 0), .08, (.85, -.4, -.3))); BRU = lambda x, f, z, tl=0.: T('R', (x, f, z), (-.10 + tl, -.05, 1), (.80, .60, .05), .55, (.90, -.15, -.35), 0.)
def brush_path(t):
    """tip of the brush on the paper: columns written from top to bottom with lifts between the strokes"""
    K_ = [(0, (-.02, .26, 1)), (.35, (-.02, .27, 0)), (.75, (.05, .275, 0)), (.95, (.03, .265, .6)), (1.15, (.015, .285, 0)), (1.75, (.010, .195, 0)), (1.95, (0, .20, .7)), (2.2, (-.025, .225, 0)), (2.6, (-.05, .195, .1)), (2.85, (.03, .225, .7)), (3.05, (.025, .225, 0)), (3.5, (.065, .185, 0)), (3.9, (.02, .20, 1.2)), (4.7, (-.22, .20, 1.6)), (5.0, (-.225, .20, .7)), (5.3, (-.215, .215, .7)), (5.6, (-.23, .20, .8)), (6.2, (-.10, .20, 2.0)), (7.6, (-.09, .20, 2.1)), (8.3, (-.035, .215, .8)), (8.55, (-.035, .215, 0)), (9.0, (.03, .22, 0)), (9.3, (.0, .22, .7)), (9.5, (.0, .21, 0)), (10.0, (-.045, .155, 0)), (10.4, (-.03, .20, 1))]; return spline([k[0] for k in K_], [k[1] for k in K_], t, 11.)
def write_brush(t, T_=11.):
    x, f, l = brush_path(t); think = plateau(t, 5.9, 8.2, .5); ink = plateau(t, 4.2, 5.9, .4); p = P(WRT, **BRU(x - .045, f - .02, .455 + .030 * l), hd=(35 - 20 * think, 60 * x * .4 + 10 * think, 4 * think), sp=(14 - 5 * think, -5 * ink, 0)); return alive(p, t / T_, 3, .7)
home('write_brush', 11., write_brush, R='brush', posture='seiza', child=True, events=[(.4, 'stroke'), (1.2, 'stroke'), (3.1, 'stroke'), (4.9, 'dip'), (8.6, 'stroke')], scene=DESK)
def paint(t, T_=10.):
    """broad arcs from the shoulder on a sheet laid on the floor, then sits back, tilts the head, adds one dot"""
    x, f, l = spline([0, .6, 1.3, 2.0, 2.4, 3.0, 3.8, 4.4, 5.4, 7.2, 7.9, 8.1, 8.3, 9.3], [(-.16, .20, 0), (-.05, .30, 0), (.08, .26, 0), (.12, .20, .5), (.02, .20, .5), (.0, .30, 0), (-.13, .27, 0), (-.16, .20, 1.2), (-.20, .13, 4), (-.18, .13, 4), (-.02, .24, .6), (-.02, .245, 0), (-.02, .24, .7), (-.18, .21, .8)], t, T_); back = plateau(t, 4.6, 7.5, .7)
    p = mix(P(lean(SZ, 30, 20, 50), hp=(0, -.262, -.622)), P(SZ, sp=(-1, 0, 0), hd=(20, 0, 0)), back); p = P(p, **H('L', (.185, .10 + .05 * (1 - back), .16 + .13 * back), (0, 0, -1), (.35, .9, -.2), .10, ELB), **BRU(x, f, .195 + .030 * l, .1), sp=(p['sp'][0], 30 * x * (1 - back), 0), hd=(p['hd'][0], 40 * x * (1 - back) - 3 * back, 10 * back * math.sin(PI * min(1, max(0, (t - 4.9) / 2.4))))); return alive(p, t / T_, 3, .8)
home('paint', 10., paint, R='brush', posture='seiza', child=True, events=[(.1, 'stroke'), (2.7, 'stroke'), (8.1, 'dot')], scene=[('box', (0, .34, .006), (.26, .17, .006), 'white'), ('ball', (-.32, .22, .03), .04, 'black')])
def read_scroll(t, T_=12.):
    """a small scroll held open; the eyes go down the columns from right to left, a nod, both hands roll it on"""
    col = t / T_ * 3 % 1; roll = pulses(t, T_, (4.0, 8.0, 12.0), .35); u = t / T_; look = plateau(t, 8.6, 10.4, .5); y = -8 + 16 * ((t / 4) % 1); y = curve([(0, -9.), (3.7, 9.), (4.2, -9.), (7.7, 9.), (8.2, -8.), (8.8, -4.), (11.6, 7.)], t, T_)
    nod = bump(t, 2.6, .3) + bump(t, 6.9, .28); return alive(P(SZ, sp=(9, 0, 0), hd=(27 + 5 * nod - 24 * look, y * .7 * (1 - look) + 12 * look, 2 * sn(u) + 4 * look), **T('L', (.155 - .02 * roll, .065, .560 + .012 * roll), (.05, -.45, .9), (.75, .55, .2 + .25 * roll), .62, (.8, -.3, -.5), 0.), **T('R', (-.155 + .02 * roll, .065, .560 + .008 * roll), (.05, -.45, .9), (.75, .55, .2 + .25 * roll), .62, (.8, -.3, -.5), 0.)), u, 3, .9)
home('read_scroll', 12., read_scroll, R='scroll', L='scroll', posture='seiza', child=True, events=[(4., 'paper'), (8., 'paper')], scene=lambda t, h: [('box', tuple((a + b) / 2 for a, b in zip(h('R', 0, .02), h('L', 0, .02))), (.13, .003, .11), 'white')])
def flick(x, f, z, c=.45): return H('R', (x, f, z), (.1, -.15, -1), (.35, .85, -.40), c, (.85, -.35, -.35))
AB = P(SZ, sp=(12, 0, 0), hd=(34, 3, 0), **H('L', (.175, .185, .345), (.5, .1, -.8), (.55, .8, -.1), .35, ELB)); AK = [(0, -.10, .205), (.30, -.07, .225), (.52, -.04, .20), (.80, -.04, .225), (1.02, -.005, .205), (1.25, .03, .225), (1.55, -.06, .20), (1.80, -.03, .22), (2.10, .0, .205), (2.32, .035, .222)]
AKK = LK(8.2, [(t, P(AB, **flick(x, f, .385 + .012 * (i % 2)))) for i, (t, x, f) in enumerate(AK)] + [(2.8, P(AB, **flick(-.02, .20, .43))), (3.4, P(AB, sp=(6, 0, 0), hd=(-6, -10, 3), **flick(-.10, .15, .43, .3))), (4.4, P(AB, sp=(6, 0, 0), hd=(-8, -14, 4), **flick(-.10, .15, .435, .3))), (5.0, P(AB, hd=(32, -8, 0), **flick(-.22, .20, .40, .6))), (5.3, P(AB, hd=(33, -9, 0), **flick(-.23, .215, .385, .6))), (5.6, P(AB, hd=(33, -9, 0), **flick(-.21, .19, .385, .6))), (5.95, P(AB, hd=(33, -9, 0), **flick(-.235, .185, .385, .6))), (6.6, P(AB, **flick(-.11, .205, .40))), (6.85, P(AB, **flick(-.08, .225, .385))), (7.1, P(AB, **flick(-.05, .205, .395))), (7.35, P(AB, **flick(-.02, .225, .385))), (7.7, P(AB, **flick(-.05, .20, .41)))])
home('count_beads', 8.2, lambda t: alive(AKK(t), t / 8.2, 3, .8), posture='seiza', events=[(x, 'bead') for x in (.3, .8, 1.25, 1.8, 2.32, 6.85, 7.35)], scene=[tab(.33, .30, .38, .19), ('box', (.02, .29, .318), (.17, .07, .016), 'dark')])
CN = P(SZ, sp=(12, 0, 0), hd=(33, 0, 0), **H('L', (.115, .165, .375), (.1, -.1, 1), (.75, .65, 0), .30, ELB)); PCK = lambda x, f, z, c=.62: H('R', (x, f, z), (.15, -.1, -1), (.45, .75, -.5), c, (.85, -.35, -.35))
def _coins():
    k = []
    for i, (t0, x, f) in enumerate(((0, -.20, .23), (1.25, -.17, .25), (2.45, -.22, .20))): k += [(t0, P(CN, hd=(33, -10, 0), **PCK(x, f, .385, .45))), (t0 + .16, P(CN, hd=(33, -10, 0), **PCK(x, f, .368, .66))), (t0 + .62, P(CN, hd=(33, 5, 0), **PCK(.055, .165, .465, .66))), (t0 + .78, P(CN, hd=(33, 6, 0), **PCK(.060, .165, .455, .42)))]
    return LK(6.8, k + [(3.8, P(CN, hd=(28, 8, 4), lp=(.105, .150, .43), **PCK(-.02, .15, .52, .4))), (4.05, P(CN, hd=(29, 8, 4), lp=(.105, .150, .405), **PCK(-.02, .15, .52, .4))), (4.3, P(CN, hd=(28, 8, 4), lp=(.105, .150, .43), **PCK(-.02, .15, .52, .4))), (5.1, P(CN, sp=(5, 0, 0), hd=(2, -12, 2), lp=(.10, .12, .45), **PCK(-.06, .13, .46, .3))), (6.0, P(CN, sp=(6, 0, 0), hd=(5, 12, 0), lp=(.10, .12, .45), **PCK(-.08, .14, .45, .3)))])
CNK = _coins()
home('count_coins', 6.8, lambda t: alive(CNK(t), t / 6.8, 2, .8), R='coin', posture='seiza', events=[(.78, 'coin'), (2.03, 'coin'), (3.23, 'coin'), (4.05, 'coins')], scene=[tab(.33, .30, .38, .19), ('ball', (-.20, .30, .30), .035, 'gold')])
WH = P(SZ, sp=(7, 0, 0), hd=(8, -5, 0)); SCA = lambda z, x=-.10: T('L', (.13 + x * 0, .175, z), (0, .05, 1), (.85, .5, .1), .70, (.85, -.2, -.45), 0.)
WHK = LK(9., [(0, P(WH, **SCA(.80), **PCK(-.13, .20, .60))), (.5, P(WH, hd=(12, -4, 0), **SCA(.80), **PCK(-.075, .215, .575, .7))), (.75, P(WH, hd=(12, -4, 0), **SCA(.795), **PCK(-.075, .215, .575, .4))), (1.6, P(WH, hd=(5, -2, 5), sp=(9, 0, 0), **SCA(.81), **PCK(-.17, .17, .50, .3))), (2.6, P(WH, hd=(5, 0, 6), sp=(10, 0, 0), **SCA(.812), **PCK(-.17, .17, .49, .3))), (3.5, P(WH, sp=(17, -6, 0), hd=(32, -16, 0), **SCA(.77), **PCK(-.20, .235, .365, .4))), (3.75, P(WH, sp=(17, -6, 0), hd=(32, -16, 0), **SCA(.77), **PCK(-.20, .24, .35, .68))), (4.6, P(WH, hd=(12, -4, 0), **SCA(.80), **PCK(-.075, .215, .585, .7))), (4.95, P(WH, hd=(12, -4, 0), **SCA(.80), **PCK(-.080, .215, .585, .62))), (5.2, P(WH, hd=(12, -4, 0), **SCA(.795), **PCK(-.075, .215, .580, .4))), (6.2, P(WH, sp=(9, 0, 0), hd=(5, -2, -4), **SCA(.81), **PCK(-.17, .17, .50, .3))), (7.6, P(WH, sp=(5, 0, 0), hd=(12, -2, 0), **SCA(.79), **PCK(-.17, .16, .47, .3)))])
home('weigh_herbs', 9., lambda t: alive(WHK(t), t / 9, 3, .8), R='pinch', L='scale', posture='seiza', events=[(.75, 'pinch'), (5.2, 'pinch')], scene=lambda t, h: [tab(.33, .30, .38, .19), ('ball', (-.20, .32, .31), .04, 'green'), ('box', (-.075, .22, h('L')[2] - .30), (.05, .05, .006), 'gold'), ('rod', (-.09, .20, h('L')[2] + .03), (-.075, .22, h('L')[2] - .29), .002, 'black')])

# ---------------- music
SHA = P(SZ, sp=(5, 0, 0), hd=(12, 8, -4)); ST = (.05, .65, 1.25, 1.55, 1.85, 2.45, 3.05, 3.35, 3.65, 4.25, 4.85)
def play_shamisen(t, T_=5.4):
    """the body of the instrument on the right thigh, the neck up to the left; the plectrum strikes, the left hand slides"""
    q = max(bump(((t - c + T_ / 2) % T_) - T_ / 2, 0, .15) for c in ST); s = curve([(0, 0.), (.6, .1), (1.2, .5), (1.8, .35), (2.4, 1.), (3.0, .9), (3.6, .45), (4.2, .5), (4.8, .15)], t, T_); vib = math.sin(2 * PI * 6 * t) * plateau(t, 2.5, 3.0, .15); u = t / T_; n = unit(A((.62, .12, .60))); o = A((-.15, -.015, .335)); g = o + n * (.68 - .22 * s) + A((0, -.005, -.030)); return alive(P(SHA, sp=(5 + 1.5 * sn(u, 2), 2 * sn(u), 2.0 * sn(u, 2, .1)), hd=(13 + 4 * q * .5 + 3 * sn(u, 2, .1), 12 + 5 * s, -4 + 3 * sn(u, 1, .2)), **T('L', tuple(g + n * .006 * vib), (-.62, .12, .60), (.25, .90, .10), .66, (.75, -.1, -.65), 0.), **T('R', (-.175, .050, .470 - .065 * q), (.35, .55, .55), (.55, -.15, -.85), .60, (.9, -.1, -.3), 0.)), u, 2, .6, .4)
home('play_shamisen', 5.4, play_shamisen, R='plectrum', both='shamisen', posture='seiza', events=[(c, 'note') for c in ST], scene=[('box', (-.15, -.015, .335), (.095, .045, .095), 'white'), ('rod', (-.09, -.005, .395), (.43, .095, .895), .014, 'black')])
DR = P(REST_POSE, hp=(0, -.04, -.12), hr=(4, 0, 0), sp=(5, 0, 0), hd=(0, 0, 0), fl=(.20, .10, 0, 16, 0, 0, 0), fr=(-.20, -.12, 0, -18, 0, 0, 0), kl=(8,), kr=(8,)); DB = [(0., 'R', 1.), (.6, 'L', 1.), (1.2, 'R', .7), (1.5, 'L', .7), (1.8, 'R', 1.), (2.4, 'R', .6), (2.7, 'L', .6), (3.0, 'R', .6), (3.3, 'L', .8), (3.6, 'R', 1.2)]; DT = 4.8
def play_drum(t):
    """big drum on its stand, skin upright at arm's length; the whole back throws the sticks"""
    def arm(S):
        k = 0.; z = 0.
        for c, w, a in DB:
            if w == S: d = ((t - c + DT / 2) % DT) - DT / 2; k = max(k, bump(d, 0, .15)); z = max(z, a * bump(d, -.26, .24))
        return k, z
    (kr, zr), (kl, zl) = arm('R'), arm('L'); u = t / DT; hit = max(kr, kl); up = max(zr, zl); f = lambda S, k, z, m: T(S, (m * (.20 + .05 * z - .05 * k), .30 - .13 * z + .05 * k, 1.20 + .30 * z), (.25, .95 - 1.1 * z * (1 - k), .15 + 1.0 * z * (1 - k)), (.12, -.2 + 1.2 * z * (1 - k), -1 + .9 * z * (1 - k)), .80, (.85, -.2, -.45), 1.)
    return add(P(DR, **f('L', kl, zl, 1), **f('R', kr, zr, -1)), hp=(.015 * (zl - zr), -.015 * up, .015 * up - .02 * hit), sp=(-4 * up + 5 * hit, 8 * (zl - zr) - 6 * (kl - kr), 0), hd=(4 * hit - 3 * up, 0, 0))
home('play_drum', DT, play_drum, R='drumstick', L='drumstick', posture='stand', events=[(c, 'hit') for c, _, _ in DB], scene=[('rod', (0, .72, 1.20), (0, 1.15, 1.20), .32, 'red'), ('rod', (0, .70, 1.20), (0, .73, 1.20), .30, 'white')])

# ---------------- wood and iron
ANV = P(REST_POSE, hp=(-.01, -.06, -.17), hr=(20, -6, 0), sp=(22, 4, 0), hd=(38, 2, 0), fl=(.17, .20, 0, 14, 0, 0, 0), fr=(-.17, -.16, 0, -26, 4, 0, 0), kl=(10,), kr=(10,), **T('L', (.10, .27, .64), (.15, .95, -.15), (.75, 0, -.6), .82, (.75, -.5, -.4)))
def hammer_anvil(t, T_=1.6):
    """one heavy blow, a dry bounce of the hammer, up again; the iron is turned a little between two blows"""
    z = curve([(0, 0.), (.10, .06), (.24, .10), (.80, .98), (1.05, 1.), (1.38, .72)], t, T_); k = pbump(t / T_, 0, .06); turn = bump(t, .75, .4); pos = np.array((-.10, .285, .655)) + np.array((-.19, -.03, .52)) * z; ax = (.18 - .1 * z, .95 - .75 * z, .02 + .9 * z)
    return add(P(ANV, **T('R', tuple(pos), ax, (.05, .1 + .8 * z, -1 + .9 * z), .84, (.85, -.40, -.35))), hp=(-.012 * z, -.02 * z, .035 * z), hr=(-6 * z, -5 * z, 0), sp=(-9 * z, -7 * z, 0), hd=(-4 * z + 2 * k, 0, 0), lp=(0, 0, .012 * turn), cr=(8 * z, 0))
home('hammer_anvil', 1.6, hammer_anvil, R='hammer', L='tongs', posture='stand', events=[(0.0, 'hit')], scene=[('box', (.02, .68, .49), (.10, .15, .06), 'black'), ('box', (.02, .68, .22), (.13, .16, .21), 'wood'), ('box', (.02, .62, .57), (.025, .09, .015), 'glow')])
def plane_wood(t, T_=5.2):
    """Japanese plane: pulled towards the belly, the weight falls back on the rear leg; every second pull he blows and feels the wood"""
    a = curve([(0, 0.), (.75, 1.), (1.0, 1.), (1.55, 0.), (1.75, 0.), (2.5, 1.), (2.8, 1.), (4.75, 0.)], t, T_); lift = pbump((t - 1.28) / T_, 0, .06) * .05; w = plateau(t, 2.85, 4.75, .45); f = .60 - .27 * a; z = .775 + lift
    p = P(REST_POSE, hp=(0, .10 - .17 * a, -.13 - .02 * a), hr=(26 - 10 * a, 0, 0), sp=(20 - 6 * a, -3, 0), hd=(42 - 6 * a, 0, 0), fl=(.14, .24, 0, 12, 0, 0, 0), fr=(-.14, -.26, 0, -26, 10 - 8 * a, 0, 0), kl=(8,), kr=(10,), **H('L', (.035, f + .055, z + .012), (.15, -.2, -1), (.65, .75, -.2), .42, (.85, -.3, -.3)), **H('R', (-.045, f - .04, z + .012), (.15, -.2, -1), (.65, .75, -.2), .42, (.85, -.3, -.3)))
    q = P(p, hp=(0, .0, -.10), hr=(22, 0, 0), sp=(22, -2, 0), hd=(44, 0, 0), **H('L', (.05, .37, .79), (.15, -.2, -1), (.65, .75, -.2), .42, (.85, -.3, -.3)), **H('R', (-.10 + .02 * math.sin(2 * PI * 1.2 * t), .45 + .10 * math.sin(2 * PI * .6 * (t - 3.0)), .735), (0, 0, -1), (.3, .95, 0), .06, (.85, -.3, -.3))); return mix(p, q, w)
home('plane_wood', 5.2, plane_wood, both='plane', posture='stand', events=[(.15, 'shave'), (1.9, 'shave'), (3.5, 'blow')], scene=lambda t, h: [('box', (0, .66, .67), (.06, .40, .03), 'wood'), ('box', (0, h('L')[1] - .05, .73), (.035, .12, .018), 'dark')])
CRV = P(CROSS, sp=(24, 0, 0), hd=(38, 4, 3), hr=(-4, 0, 0), **H('L', (.075, .085, .360), (.75, -.2, .3), (.45, .75, .3), .52, (.85, -.3, -.4)))
def carve(t, T_=6.):
    ps = (.4, 1.0, 1.6, 2.2, 2.8); q = max(bump(t, c, .24) for c in ps); see = plateau(t, 3.4, 5.6, .5); blow = bump(t, 4.0, .35); return alive(P(CRV, lp=(.075 - .02 * see, .085 - .01 * see, .360 + .13 * see), sp=(24 + 2 * blow, 0, 0), hd=(38 - 8 * see + 3 * blow, 4 - 10 * plateau(t, 4.4, 5.6, .4), 3 + 8 * plateau(t, 4.4, 5.6, .4)), **T('R', (-.085 + .035 * q - .05 * see, .115 - .02 * q, .435 - .03 * q - .02 * see), (-.55, .10, .80), (.60, .65, .2), .78, (.85, -.3, -.4), 0.)), t / T_, 2, .8)
home('carve', 6., carve, R='chisel', L='block', posture='cross', events=[(c, 'chip') for c in (.4, 1.0, 1.6, 2.2, 2.8)] + [(4.0, 'blow')], scene=lambda t, h: [('box', h('L', 0, .05), (.04, .035, .055), 'white')])
def pound(t, T_=4.8):
    """circles that grind, then five short blows"""
    w = sm(2.3, 2.55, t) * (1 - sm(4.45, 4.75, t)); a = 2 * PI * t / .8; b = max(bump(t, c, .17) for c in (2.65, 3.05, 3.45, 3.85, 4.25)); x, f = .028 * math.cos(a) * (1 - w), .028 * math.sin(a) * (1 - w); z = .335 + w * (.06 * (1 - b))
    return alive(P(lean(SZ, 22, 16, 44), hp=(x * .3, -.27, -.630), sp=(22 + 2 * f * 20, x * 60, 0), **H('L', (.115, .205, .145), (.75, .2, .1), (.35, .9, -.1), .30, (.85, -.4, -.2)), **T('R', (-.02 + x, .235 + f, z), (-x * 4, -.12 - f * 4, 1), (.8, .55, 0), .84, (.85, -.2, -.35), 1.)), t / T_, 2, .7)
home('pound', T_ := 4.8, pound, R='pestle', posture='seiza', child=True, events=[(.1, 'grind')] + [(c, 'pound') for c in (2.65, 3.05, 3.45, 3.85, 4.25)], scene=[('rod', (0, .25, .0), (0, .25, .13), .095, 'grey')])
def stir_vat(t, T_=3.6):
    """long pole in a chest-high vat: wide circles that start in the hips; the pole passes to the right of the head"""
    u = t / T_ + .035 * sn(t / T_); c, s = cs(u), sn(u); b = A([.07 + .15 * c, .72 + .11 * s, .45]); g = A([-.10 + .10 * c, .47 + .08 * s, 1.02 + .015 * s]); d = unit(g - b); lo = g; hi = g + d * .27
    return P(REST_POSE, hp=(.045 * cs(u, 1, .06), .02 + .045 * sn(u, 1, .06), -.085), hr=(9 + 4 * s, 7 * c, 0), sp=(9 + 4 * sn(u, 1, .04), 5 * c, -2 * c), hd=(28, 5 * c, 0), fl=(.18, .14, 0, 16, 0, 0, 0), fr=(-.17, -.14, 0, -20, 3 + 3 * s, 0, 0), kl=(8,), kr=(8,), **T('L', tuple(lo), (-d[0], d[1], d[2]), (.55, .8, 0), .84, (.85, -.3, -.35)), **T('R', tuple(hi), d, (.7, .7, 0), .84, (.9, -.1, -.45)))
home('stir_vat', 3.6, stir_vat, R='pole', posture='stand', events=[(.2, 'stir'), (2.0, 'stir')], scene=[('rod', (0, .80, .0), (0, .80, .80), .34, 'wood')])
