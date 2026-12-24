"""Standing people: guards, parents scolding and comforting, things carried. "upper" clips have a walk underneath and are meant for the upper layer over idle or walk (they also play alone, at 1.5 m/s)."""
from anims_home_base import *
RP = REST_POSE; WT = 28 / 30; STEPS = lambda n: [e for i in range(n) for e in ((i * WT + .02, 'step_l'), ((i + .5) * WT + .02, 'step_r'))]

# ---------------- guards. The butt of the spear stands on the ground: the hand never moves while the body shifts
SPR = T('R', (-.335, .250, 1.15), (.0, .03, 1), (.60, .78, 0), .80, (.55, -.45, -.70)); GB = P(RP, hp=(0, 0, -.012), hr=(0, 0, 0), sp=(-1, 0, 0), hd=(-1, 0, 0), fl=(.145, .02, 0, 18, 0, 0, 0), fr=(-.145, -.01, 0, -18, 0, 0, 0), al=(4, 15, 8, 18, 10, 6, 0), **SPR)
BELT = H('L', (.135, .165, 1.02), (.25, -.9, -.1), (.80, .15, -.35), .5, (.8, -.5, -.3)); BLT0 = {**BELT, 'lw': (0,)}
GK = LK(12., [(0, P(GB, **BLT0)), (1.6, P(GB, **BLT0, hp=(.028, 0, -.016), hr=(0, 2, -2.6), sp=(-1, 0, 3), hd=(-1, 24, 0))), (3.2, P(GB, **BLT0, hp=(.032, 0, -.017), hr=(0, 2, -3), sp=(-1, 0, 3.4), hd=(0, 30, 1))), (4.4, P(GB, **BLT0, hp=(.02, 0, -.014), hr=(0, 0, -2), sp=(-1, 0, 2), hd=(-1, 4, 0))), (5.4, P(GB, **BELT, hp=(-.012, .0, -.014), hr=(-1, 0, 1), sp=(-3, 0, -1), hd=(-2, -4, 0))), (7.0, P(GB, **BELT, hp=(-.030, 0, -.016), hr=(-1, -3, 2.8), sp=(-2, -4, -3), hd=(0, -34, -1))), (8.4, P(GB, **BELT, hp=(-.032, 0, -.017), hr=(-1, -3, 3), sp=(-2, -4, -3), hd=(1, -30, 0))), (9.4, P(GB, **BLT0, hp=(-.01, 0, -.012), hd=(4, -6, 0)))], lag=dict(hd=-.08, hp=.05))
home('guard_stand', 12., lambda t: alive(GK(t), t / 12, 4, .9, .5), R='spear', posture='stand')
_g0 = alive(GK(0), 0., 4, .9, .5); SAL = T('R', (-.42, .30, 1.17), (-.10, .28, 1), (.75, .62, 0), .80, (.8, -.45, -.4))
ATT = P(GB, **BLT0, hp=(0, 0, -.004), sp=(-3, 0, 0), hd=(-3, 0, 0), cl=(2, -3), cr=(2, -3))
GS = Keys([(0, _g0), (.35, ATT), (.70, P(ATT, **SAL)), (.95, P(ATT, **SAL, hr=(3, 0, 0), sp=(3, 0, 0), hd=(17, 0, 0))), (1.30, P(ATT, **SAL, hr=(3, 0, 0), sp=(3, 0, 0), hd=(18, 0, 0))), (1.60, P(ATT, **SAL)), (1.95, ATT), (2.4, _g0)])
home('guard_salute', 2.4, GS, False, R='spear', posture='stand', events=[(.70, 'salute'), (1.95, 'butt')])
def _on(p, k, t): return add(p, hp=(0, 0, 0))
def guard_walk(t):
    """spear on the right shoulder, straight back, the left arm swings"""
    p = walk(t); u = t / WT; b = .006 * cs(u, 2, .1); d = unit(A((-.16, -.80, .58))); g = A((-.235, .285, 1.20 + b)); return P(p, sp=(-1, p['sp'][1] * .5, p['sp'][2] * .6), cr=(3, 0), **T('R', tuple(g), (.16 * 0 - .10, -.80, .58), (.55, .45, .70), .82, (.75, -.55, -.5)))
home('guard_walk', WT, guard_walk, R='spear', speed=1.5, posture='walk', upper=True, events=STEPS(1))
def LANT(z=1.22, f=.42, x=-.22): return T('R', (x, f, z), (.05, .93, .36), (.62, .25, -.60), .82, (.75, -.55, -.5))
def carry_lantern(t):
    p = walk(t); u = t / WT; b = .008 * cs(u, 2, .15); return P(p, sp=(p['sp'][0], p['sp'][1] * .55, p['sp'][2] * .8), **LANT(1.16 + b, .40))
home('carry_lantern', WT, carry_lantern, R='lantern', speed=1.5, posture='walk', upper=True, child=True, events=STEPS(1))
def guard_round(t, T_=8 * WT):
    """night round: eight steps a side, the lantern goes where the eyes go, slower than a walk in the street (1.2 m/s)"""
    p = walk(t, WT, 1.2); u = t / WT; y = curve([(0, 0.), (1.2, 24.), (2.4, 26.), (3.6, 0.), (4.7, -28.), (5.9, -26.)], t, T_); up = curve([(0, 0.), (1.4, 1.), (2.4, .9), (3.6, 0.), (4.9, 1.), (5.9, .8)], t, T_); b = .008 * cs(u, 2, .15); a = math.radians(y * .8); x, f = -.20, .40
    return P(p, sp=(p['sp'][0], p['sp'][1] * .5 + y * .35, p['sp'][2] * .7), hd=(1, y, 0), **T('R', (x * math.cos(a) + .55 * f * math.sin(a), f * math.cos(a) - x * math.sin(a) * .4, 1.18 + .16 * up + b), (.05 + math.sin(a), .93, .36 + .1 * up), (.62, .25 - .2 * math.sin(a), -.60), .82, (.75, -.55, -.5)))
home('guard_round', 8 * WT, guard_round, auto=True, R='lantern', speed=1.2, posture='walk', events=STEPS(8))
def carry_tray(t):
    p = walk(t); u = t / WT; b = .006 * cs(u, 2, .1); return P(p, hr=(1, *p['hr'][1:]), sp=(-2, p['sp'][1] * .3, p['sp'][2] * .5), hd=(5, 0, 0), **H('L', (.205, .335, 1.135 + b), (.75, 0, .7), (.10, .95, .05), .35, (.6, -.75, -.4)), **H('R', (-.205, .335, 1.135 + b), (.75, 0, .7), (.10, .95, .05), .35, (.6, -.75, -.4)))
home('carry_tray', WT, carry_tray, both='tray', speed=1.5, posture='walk', upper=True, events=STEPS(1), scene=lambda t, h: [('box', tuple((a + b) / 2 for a, b in zip(h('R', 0, 0), h('L', 0, 0))), (.21, .14, .010), 'red'), ('ball', (0, .33, 1.19), .045, 'white')])
def carry_box(t):
    p = walk(t); u = t / WT; b = .010 * cs(u, 2, .1); return P(p, hr=(-3, *p['hr'][1:]), sp=(-6, p['sp'][1] * .3, p['sp'][2] * .8), hp=(p['hp'][0], p['hp'][1] + .03, p['hp'][2] - .012), hd=(3, 0, 2), **H('L', (.17, .370, .985 + b), (.15, -.35, .9), (.65, .75, .05), .30, (.6, -.75, -.3)), **H('R', (-.17, .370, .985 + b), (.15, -.35, .9), (.65, .75, .05), .30, (.6, -.75, -.3)), cl=(-2, 5), cr=(-2, 5))
home('carry_box', WT, carry_box, both='box', speed=1.5, posture='walk', upper=True, child=True, events=STEPS(1), scene=lambda t, h: [('box', (0, .335, h('L')[2] + .175), (.20, .16, .15), 'wood')])
def baby_hold(t, T_=4 * WT):
    """baby lying in the left arm, the right hand under its legs or patting; the face goes from the way to the child. Over idle or walk"""
    p = walk(t); u = t / WT; b = .008 * cs(u, 2, .1); w = plateau(t, 1.1, 3.2, .4); pat = pulses(t, T_, (1.6, 2.1, 2.6), .2); return P(p, sp=(-2 + 5 * w, p['sp'][1] * .35, p['sp'][2] * .7), hd=(3 + 22 * w, 16 * w, 6 * w), **H('L', (-.075, .290, 1.150 + b), (.05, -.65, .8), (.95, .20, .05), .30, (.75, .15, -.65)), **H('R', (-.135, .325 - .02 * pat, 1.240 + b + .02 * pat), (.25, -.75, -.55), (.85, .45, .1), .24, (.85, -.05, -.5)))
def bb(t, h): a = A(h('L', 0, -.02)); return [('rod', tuple(a + [.03, -.025, .075]), tuple(a + [.21, -.035, .115]), .062, 'white'), ('ball', tuple(a + [.285, -.045, .155]), .062, 'skin')]
home('baby_hold', 4 * WT, baby_hold, both='baby', speed=1.5, posture='walk', upper=True, events=STEPS(4), scene=bb)
def baby_back(t, T_=2 * WT):
    p = walk(t); u = t / WT; b = .012 * cs(u, 2, .15); return P(p, hr=(6, *p['hr'][1:]), sp=(12, p['sp'][1] * .4, p['sp'][2] * .8), hd=(4, 7 * sn(t / T_), 3), **H('L', (.115, -.215, .985 + b), (.2, -.75, .6), (.85, -.25, -.3), .30, (.75, -.7, -.2)), **H('R', (-.085, -.225, .960 + b), (.2, -.75, .6), (.85, -.25, -.3), .30, (.75, -.7, -.2)))
home('baby_back', 2 * WT, baby_back, both='baby', speed=1.5, posture='walk', upper=True, child=True, events=STEPS(2), scene=lambda t, h: [('rod', (0, -.17, 1.06), (0, -.17, 1.22), .085, 'white'), ('ball', (.02, -.17, 1.36), .065, 'skin')])
def lead_child(t, T_=4 * WT):
    """the left hand low and a little outwards, holding the hand of a child (hand_walk); looks down at him now and then. Child's root .57 m to the left for a scale of .65"""
    p = walk(t); u = t / WT; w = plateau(t, .9, 2.6, .45); return add(P(p, **H('L', (.305, .055 + .010 * cs(u, 1, .1), .820 + .005 * cs(u, 2, .3)), (.1, -.75, .5), (.15, .35, -.9), .55, (.7, -.6, -.4))), sp=(1 * w, 5 * w, 2.5), hd=(16 * w, 34 * w, 3 * w))
home('lead_child', 4 * WT, lead_child, speed=1.5, posture='walk', upper=True, events=STEPS(4))

# ---------------- parents
HIP = H('L', (.215, .045, 1.02), (.75, -.25, -.5), (.35, .55, -.72), .20, (.8, -.55, -.1)); WAG = lambda x, f, z, tl=0.: H('R', (x, f, z), (.35 + tl, .85, .1), (tl * -.4, .28, .95), .62, (.75, -.35, -.55))
SC = P(RP, hp=(.02, .02, -.02), hr=(7, 0, -1), sp=(11, 0, 2), hd=(18, 0, 0), fl=(.135, .07, 0, 14, 0, 0, 0), fr=(-.12, -.05, 0, -14, 0, 0, 0), **HIP)
SCK = LK(6.4, [(0, P(SC, **WAG(-.19, .36, 1.27))), (.22, P(SC, hd=(20, 0, 0), **WAG(-.19, .39, 1.22))), (.44, P(SC, **WAG(-.19, .36, 1.28))), (.66, P(SC, hd=(20, 0, 0), **WAG(-.19, .39, 1.22))), (.88, P(SC, **WAG(-.19, .36, 1.28))), (1.12, P(SC, hd=(21, 0, 0), **WAG(-.18, .40, 1.21))), (1.8, P(SC, sp=(5, 0, 2), hd=(10, 0, -4), **WAG(-.20, .33, 1.26))), (2.5, P(SC, sp=(4, -8, 0), hd=(12, -4, 0), hp=(-.02, .0, -.02), **H('R', (-.36, .40, 1.10), (.25, .35, .85), (-.1, .92, -.3), .12, (.75, -.5, -.5)))), (3.1, P(SC, sp=(5, -8, 0), hd=(8, -30, 0), hp=(-.02, .0, -.02), **H('R', (-.38, .42, 1.08), (.25, .35, .85), (-.1, .92, -.3), .12, (.75, -.5, -.5)))), (3.8, P(SC, sp=(8, 0, 0), hd=(19, 0, 0), **H('R', (-.215, .045, 1.02), (.75, -.25, -.5), (.35, .55, -.72), .20, (.8, -.55, -.1)))), (5.0, P(SC, sp=(2, 0, 0), hd=(10, 0, 5), cl=(4, 0), cr=(4, 0), **H('R', (-.215, .045, 1.025), (.75, -.25, -.5), (.35, .55, -.72), .20, (.8, -.55, -.1)))), (5.6, P(SC, sp=(9, 0, 0), hd=(17, 0, 0), **H('R', (-.21, .10, 1.05), (.75, .0, -.5), (.2, .6, .3), .4, (.8, -.55, -.1))))], lag=dict(hd=-.03))
home('scold', 6.4, lambda t: alive(SCK(t), t / 6.4, 3, .8), auto=True, posture='stand', events=[(.22, 'word'), (.66, 'word'), (1.12, 'word'), (4.9, 'sigh')])
CO = P(ONEK, hp=(.0, -.14, -.42), hr=(8, 0, 0), sp=(11, 0, 0), hd=(6, 0, 5), **H('L', (.155, .43, .905), (.75, .35, -.3), (.25, .75, .55), .26, (.75, -.35, -.5)))
def comfort(t, T_=7.):
    """one knee on the floor, a hand on the child's shoulder, the other strokes the hair, then wipes a cheek"""
    s = (t % 1.4) / 1.4; w = 1 - plateau(t, 4.2, 6.6, .5); a = curve([(0, 0.), (.55, 1.), (.8, .6)], s, 1.); st_ = H('R', (-.055 - .05 * a, .39 - .01 * a, 1.225 - .17 * a), (.35 + .5 * a, .15, -1 + .75 * a), (.35 - .2 * a, .9, -.05 + .1 * a), .20, (.8, -.3, -.4)); q = math.sin(2 * PI * 1.1 * (t - 4.7)) * plateau(t, 4.8, 6.0, .2)
    p = P(CO, **st_); r = P(CO, hd=(4, 0, -6), **H('R', (-.115 - .010 * q, .37, 1.035 + .014 * q), (.85, .45, 0), (.25, .55, .75), .28, (.8, -.3, -.5))); return alive(add(mix(r, p, w), hd=(1.5 * sn(t / T_, 2), 0, 0)), t / T_, 2)
home('comfort', 7., comfort, posture='kneel', events=[(.1, 'stroke'), (1.5, 'stroke'), (2.9, 'stroke')], scene=[('rod', (0, .53, .10), (0, .53, .88), .10, 'cloth'), ('ball', (0, .52, 1.06), .115, 'dark')])

# ---------------- strangers
DOOR = H('R', (-.46, .36, 1.14), (.35, .55, .75), (-.35, .85, -.3), .08, (.75, -.55, -.45))
SHO = Keys([(0, P(RP, **{**DOOR, 'rp': (-.26, .24, .98), 'rw': (0,)}, **{**HIP, 'lp': (.06, .19, 1.04), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq'], 'lw': (0,)})), (.45, P(RP, hd=(4, 0, 0), sp=(3, 0, 0), **{**DOOR, 'rp': (-.22, .33, 1.12), 'rw': (.9,)}, **{**HIP, 'lp': (.05, .19, 1.05), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq']})), (.95, P(RP, hp=(-.02, .0, -.018), hr=(2, -10, 0), sp=(3, -12, 0), hd=(3, -36, 0), **DOOR, **{**HIP, 'lp': (.05, .19, 1.05), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq']})), (1.45, P(RP, hp=(-.02, .0, -.018), hr=(2, -10, 0), sp=(3, -12, 0), hd=(3, 4, 0), **DOOR, **{**HIP, 'lp': (.05, .19, 1.05), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq']})), (2.05, P(RP, hp=(-.01, -.08, -.025), hr=(20, -8, 0), sp=(16, -8, 0), hd=(34, 0, 0), **{**DOOR, 'rp': (-.45, .44, 1.04)}, **{**HIP, 'lp': (.05, .28, 1.00), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq']})), (2.45, P(RP, hp=(-.01, -.08, -.025), hr=(20, -8, 0), sp=(16, -8, 0), hd=(35, 0, 0), **{**DOOR, 'rp': (-.45, .44, 1.04)}, **{**HIP, 'lp': (.05, .28, 1.00), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq']})), (3.05, P(RP, hd=(2, 0, 0), **{**DOOR, 'rp': (-.36, .32, 1.10), 'rw': (.8,)}, **{**HIP, 'lp': (.05, .19, 1.05), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq']})), (3.6, P(RP, **{**DOOR, 'rp': (-.26, .24, .98), 'rw': (0,)}, **{**HIP, 'lp': (.06, .19, 1.04), 'lq': H('L', (0, 0, 0), (0, -1, 0), (.95, .1, -.2))['lq'], 'lw': (0,)}))], lag=dict(hd=-.04))
home('show_out', 3.6, SHO, False, auto=True, posture='stand', events=[(.95, 'show'), (2.05, 'bow')])
SHL = lambda f, z, c=.12: {**H('L', (.15, f, z), (.1, .95, .1), (.15, -.1, .95), c, (.8, -.3, -.5)), **H('R', (-.15, f - .02, z - .03), (.1, .95, .1), (.15, -.1, .95), c, (.8, -.3, -.5))}
BX = lambda t: (-.62 * sm(.14, 1.02, t), 0.)
_h0 = {**SHL(.22, 1.05), 'lw': (0,), 'rw': (0,)}
SBK = Keys([(0, P(RP, **_h0)), (.14, P(RP, hp=(0, -.03, -.05), hr=(-4, 0, 0), sp=(-6, 0, 0), hd=(-6, 0, 0), cl=(12, 0), cr=(12, 0), **SHL(.27, 1.30))), (.32, P(RP, hp=(0, -.15, -.10), hr=(4, 6, 0), sp=(4, 0, 0), hd=(-2, 0, 0), cl=(12, 0), cr=(12, 0), fl=(.125, .055, 0, 14, -4, 0, 0), fr=(-.12, -.24, .07, -16, 14, 0, 0), **SHL(.17, 1.34))), (.48, P(RP, hp=(-.02, -.30, -.12), hr=(6, 4, 0), sp=(8, 0, 0), hd=(0, 0, 0), cl=(12, 0), cr=(12, 0), fr=(-.13, -.44, 0, -18, 0, 0, 0), **SHL(.02, 1.32))), (.68, P(RP, hp=(-.02, -.45, -.12), hr=(8, -2, 0), sp=(10, 0, 0), hd=(0, 0, 0), cl=(12, 0), cr=(12, 0), fl=(.13, -.30, .06, 14, 12, 0, 0), fr=(-.13, -.44, 0, -18, 0, 0, 0), **SHL(-.12, 1.30))), (.88, P(RP, hp=(.0, -.60, -.13), hr=(10, 0, 0), sp=(14, 0, 0), hd=(0, 0, 0), cl=(12, 0), cr=(12, 0), fl=(.13, -.62, 0, 14, 0, 0, 0), fr=(-.13, -.44, 0, -18, -6, 0, 0), **SHL(-.24, 1.28))), (1.2, P(RP, hp=(0, -.67, -.14), hr=(12, 0, 0), sp=(18, 0, 0), hd=(2, 0, 0), cl=(12, 0), cr=(12, 0), fl=(.13, -.62, 0, 14, 0, 0, 0), fr=(-.13, -.68, 0, -18, 0, 0, 0), **SHL(-.32, 1.24))), (1.7, P(RP, hp=(0, -.66, -.13), hr=(12, 0, 0), sp=(17, 0, 0), hd=(2, 0, 0), cl=(12, 0), cr=(12, 0), fl=(.13, -.62, 0, 14, 0, 0, 0), fr=(-.13, -.68, 0, -18, 0, 0, 0), **SHL(-.32, 1.23)))])
home('scared_back', 1.7, SBK, False, auto=True, posture='stand', child=True, root=BX, events=[(.08, 'gasp'), (.48, 'step_r'), (.88, 'step_l')])
def scared(t, T_=3.2): b = (breath(t / T_, 3) - .4); q = math.sin(2 * PI * 7.5 * t) * .5; p = fwd_(SBK(1.7), .62); return add(p, sp=(-1.6 * b, 0, .3 * q), cl=(2 * b, 0), cr=(2 * b, 0), hd=(0, 7 * sn(t / T_), 0), lp=(.0015 * q, 0, .003 * b), rp=(.0015 * q, 0, .003 * b))
def fwd_(p, d):
    q = dict(p)
    for k in ('hp', 'lp', 'rp'): q[k] = (p[k][0], p[k][1] + d, p[k][2])
    for k in ('fl', 'fr'): q[k] = (p[k][0], p[k][1] + d, *p[k][2:])
    return q
home('scared', 3.2, scared, auto=True, posture='stand', child=True)
