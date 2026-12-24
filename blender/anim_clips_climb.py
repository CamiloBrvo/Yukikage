"""Parkour. The wall plane is .42 m in front of the root, the ledge 1.95 above it, hands about 2.0 above when hanging."""
from anim_kit import *
from anim_clips_move import REST_POSE, FALL, APEX, jog, sprint, SQ

WALL = .42; HF = WALL - .028; FF = .222                                     # palm centre and sole reference when touching the wall
QL, QR = grip('L', (-1, 0, .15), (-.12, .22, 1)), grip('R', (1, 0, .15), (.12, .22, 1))        # palms on the wall
LL, LR = grip('L', (-1, -.10, .0), (0, .92, .42)), grip('R', (1, -.10, .0), (0, .92, .42))        # fingers hooked over a ledge
WB = P(STAND, hp=(0, -.10, -.02), hr=(4, 0, 0), sp=(6, 0, 0), hd=(-20, 0, 0), kl=(33,), kr=(33,), lw=(1,), rw=(1,), lq=QL, rq=QR, le=(.75, -.45, -.65), re=(-.75, -.45, -.65), gl=(.22,), gr=(.22,), cl=(4, 0), cr=(4, 0))
def wfoot(x, z, m, pitch=-6): return (x, FF, z, m * 16, pitch, 0, 0)


def limb(u, duty, travel, lift):
    """climbing contact: returns (offset along the travel, distance from the wall). stance slides back at constant speed"""
    u %= 1; h = travel / 2
    if u < duty: return h - travel * u / duty, 0.
    s = (u - duty) / (1 - duty); v = -travel / duty * (1 - duty); s2, s3 = s * s, s * s * s; e = sm5(0, 1, s)
    return (2 * s3 - 3 * s2 + 1) * -h + (s3 - 2 * s2 + s) * v * .6 + (3 * s2 - 2 * s3) * h + (s3 - s2) * v * .6, lift * math.sin(PI * s) ** 1.2


CT, CV = 28 / 30, .95
def climb_up(t, k=1):
    """diagonal rhythm: left hand with right foot, then the other pair; the pelvis moves over the pushing foot"""
    u = t / CT if k > 0 else -t / CT; d = .62; tr = CV * CT * d; s = lambda x, n=1: cs(u, n, x)
    a, al = limb(u, d, tr, .11); b, bl = limb(u + .5, d, tr, .11); c, cl = limb(u + .46, d, tr, .08); e, el = limb(u - .04, d, tr, .08)
    ra, rb = sm(-.05, .22, a), sm(-.05, .22, b)                                 # 1 when that hand is high: the shoulder goes up with it, then the pull brings the chest to it
    return P(WB, hp=(.060 * s(.80), -.090 + .022 * s(.14, 2), -.050 + .034 * s(.14, 2)), hr=(5 - 3 * s(.14, 2), -10 * s(.02), 8 * s(.02)), sp=(5 + 4 * s(.18, 2), 14 * s(.05), -12 * s(.05)), hd=(-25 + 4 * s(.1, 2), 11 * s(.0), 3 * s(.05)), cl=(3 + 17 * ra, 3 * ra), cr=(3 + 17 * rb, 3 * rb),
        lp=(.23, HF - al, 1.70 + a), rp=(-.23, HF - bl, 1.70 + b), fl=(.165, FF - cl, .27 + c, 12, -6 + 260 * cl, 0, 0), fr=(-.165, FF - el, .27 + e, -12, -6 + 260 * el, 0, 0), gl=(.40 - 2.6 * al,), gr=(.40 - 2.6 * bl,))
def climb_down(t): p = climb_up(t, -1); return P(p, hd=(p['hd'][0] + 30, p['hd'][1] * 2 - 14, 0), hr=(2, *p['hr'][1:]))


ST, SV = 26 / 30, .8; HT_, HV_ = 22 / 30, .6
def side(t, hang):
    """to the left: the left hand and the right foot open, then the others close"""
    T, V = (HT_, HV_) if hang else (ST, SV); u = t / T; d = .62; tr = V * T * d; s = lambda x, n=1: cs(u, n, x); a, al = limb(u, d, tr, .07 if not hang else .05); b, bl = limb(u + .5, d, tr, .07 if not hang else .05); c, cl = limb(u + .02, d, tr, .06); e, el = limb(u + .52, d, tr, .06); up = lambda q: q * .8
    if hang: return P(HANG, hp=(.045 * s(.55), HANG['hp'][1] - .010 + .012 * s(.1, 2), HANG['hp'][2] + .010 + .022 * s(.05, 2)), hr=(3, 7 + 4 * s(.3), -9 * s(.16)), sp=(2, 4 - 4 * s(.3), 7 * s(.14)), hd=(-10, 34, 0), cl=(12 + 7 * s(.98), 0), cr=(12 - 7 * s(.98), 0), lp=(.23 + a, HANG['lp'][1] - al * .4, HANG['lp'][2] + up(al)), rp=(-.23 + b, HANG['rp'][1] - bl * .4, HANG['rp'][2] + up(bl)), fl=(.15 + c * .9, FF - cl, .22 + .4 * cl, 14, -4 + 160 * cl, 0, 0), fr=(-.15 + e * .9, FF - el, .17 + .4 * el, -14, -4 + 160 * el, 0, 0), gl=(.62 - 3 * al,), gr=(.62 - 3 * bl,))
    return P(WB, hp=(.050 * s(.55), -.088 + .012 * s(.1, 2), -.045 + .022 * s(.05, 2)), hr=(4, 5 + 4 * s(.3), -8 * s(.14)), sp=(6, 4 - 4 * s(.3), 7 * s(.14)), cl=(5 + 6 * s(.98), 2), cr=(5 - 6 * s(.98), 2), hd=(-8, 36, 0), lp=(.25 + a, HF - al, 1.66 + .5 * al), rp=(-.25 + b, HF - bl, 1.60 + .5 * bl), fl=(.24 + c, FF - cl, .20 + .4 * cl, 18, -6 + 200 * cl, 0, 0), fr=(-.24 + e, FF - el, .12 + .4 * el, -18, -6 + 200 * el, 0, 0), gl=(.24 - 1.5 * al,), gr=(.24 - 1.5 * bl,))


CI = P(WB, hp=(-.02, -.10, -.10), hr=(4, -4, -3), sp=(6, 3, 4), hd=(-16, 10, 0), lp=(.24, HF, 1.80), rp=(-.25, HF, 1.52), fl=wfoot(.155, .10, 1), fr=wfoot(-.175, .30, -1))
def climb_idle(t, T=3.2):
    u = t / T; b = sn(u); return add(CI, hp=(.022 * sn(u, 1, .25), -.010 * b, .014 * b), sp=(2.5 * b, 0, 2.2 * sn(u, 1, .3)), hd=(-3 * b, 15 * sn(u, 1, .1), 2 * sn(u, 1, .2)), cl=(3 * b, 0), cr=(3 * b, 0), hr=(0, 0, .8 * sn(u, 1, .25)))
HANG = P(WB, hp=(0, -.015, .015), hr=(2, 0, 0), sp=(2, 0, 0), hd=(-22, 0, 0), lp=(.23, WALL + .015, 1.965), rp=(-.23, WALL + .015, 1.965), lq=LL, rq=LR, le=(.62, -.35, -.75), re=(-.62, -.35, -.75), gl=(.62,), gr=(.62,), fl=(.13, FF, .24, 12, -4, 0, 0), fr=(-.12, FF, .17, -12, -4, 0, 0), kl=(30,), kr=(30,), cl=(13, 0), cr=(13, 0))
def hang_idle(t, T=3.2):
    u = t / T; b = sn(u); return add(HANG, hp=(.026 * sn(u, 1, .2), .012 * b, .010 * b), hr=(1.6 * b, 3 * sn(u, 1, .3), 3.0 * sn(u, 1, .26)), cl=(2.5 * b, 0), cr=(2.5 * b, 0), sp=(1.6 * b, 0, -2.2 * sn(u, 1, .2)), hd=(-1.5 * b, 9 * sn(u, 1, .1), 0))


# ---------------- mantle: pull, chest over the edge, press on the hands, one foot on the roof, stand up
MD = 1.1
def mantle_root(t): return (.75 * sm(.42, .98, t), 1.95 * sm(.06, .78, t))          # published in anims.json
MA = Z = None
def mantle(t):
    global MA
    if MA is None:
        U, W = 1.95, .75; E = relative(REST_POSE, (-W, -U)); hands = dict(lw=(1,), rw=(1,)); flatL, flatR = grip('L', (-.75, .65, 0), (.65, .75, -.05)), grip('R', (.75, .65, 0), (-.65, .75, -.05)); top = U + .03; f0 = -.115
        pull = P(HANG, hp=(0, -.02, .46), hr=(6, 0, 0), sp=(6, 0, 0), hd=(-14, 0, 0), fl=(.13, FF, .46, 12, 2, 0, 0), fr=(-.13, FF, .74, -12, 2, 0, 0), kl=(42,), kr=(42,), le=(.75, -.6, -.35), re=(-.75, -.6, -.35), cl=(2, 0), cr=(2, 0))
        over = P(HANG, hp=(.01, .13, .98), hr=(26, 0, 0), sp=(22, 0, 0), hd=(6, 0, 0), lp=(.25, WALL + .10, top), rp=(-.25, WALL + .10, top), lq=flatL, rq=flatR, fl=(.14, FF - .07, 1.04, 10, 28, 0, 0), fr=(-.15, FF - .02, 1.24, -12, 12, 0, 0), kl=(30,), kr=(44,), gl=(.05,), gr=(.05,), le=(.8, -.6, .2), re=(-.8, -.6, .2), cl=(-4, 0), cr=(-4, 0))
        press = P(over, hp=(.03, .30, 1.42), hr=(42, 5, 3), sp=(20, 0, 0), hd=(8, 0, 0), fl=(.14, FF - .16, 1.42, 8, 48, 0, 0), fr=(-.14, .60, 1.955, -10, 0, 0, 0), kl=(14,), kr=(34,), lp=(.27, WALL + .13, top), rp=(-.29, WALL + .13, top))
        push = P(over, hp=(-.02, .55, 1.62), hr=(34, 8, 0), sp=(18, -4, 0), hd=(6, 0, 0), fl=(.13, WALL + .02, 2.12, 8, 48, 0, 0), fr=(-.12, .68, 1.95, -12, 0, 0, 0), kl=(10,), kr=(14,), lp=(.30, WALL + .30, top + .20), rp=(-.31, WALL + .26, top + .18), lw=(.12,), rw=(.2,), al=(10, 22, 10, 30, 10, 0, 0), ar=(-4, 22, 10, 30, 10, 0, 0))
        rise = P(E, hp=(-.01, .70, 1.86), hr=(12, 4, 0), sp=(9, -2, 0), hd=(5, 0, 0), fl=(.12, .80, 1.97, 12, 4, 0, 0), fr=(-.107, .702, 1.95, -14, 0, 0, 0), lp=push['lp'], rp=push['rp'], lq=flatL, rq=flatR, al=(8, 20, 10, 26, 10, 0, 0), ar=(-6, 20, 10, 26, 10, 0, 0))
        E = P(E, lp=push['lp'], rp=push['rp'], lq=flatL, rq=flatR); MA = Keys([(0, HANG), (.07, add(HANG, hp=(0, -.02, -.03), hd=(-4, 0, 0))), (.30, pull), (.47, over), (.63, press), (.78, push), (.94, rise), (1.1, E)], lag=dict(hd=.0, al=.0, ar=.0))
    return MA(t)


# ---------------- vault over a low obstacle (.9 m): left hand on top, both legs pass on the right, running out
VD = .8
def vault_root(t): return (2.4 * t / VD, 0.)
def vault(t):
    y = 2.4 * t / VD; hand = (.24, 1.02, .93); hz = curve([(0, -.05), (.12, -.10), (.28, .27), (.48, .24), (.68, -.10), (.8, -.06)], t); k = plateau(t, .06, .66, .2); kk = plateau(t, .12, .60, .18)
    p = P(STAND, hp=(-.10 * k, y + .02 * k, hz), hr=(14 + 14 * k, 22 * k, 34 * k), sp=(10 - 2 * k, -16 * k, -18 * k), hd=(7, 0, 4 * k), al=(20, 24, 0, 40, 0, 0, 0), ar=(-12 + 34 * k, 22 + 46 * k, 10, 60 - 22 * k, 10, 0, 0), lp=hand, lq=grip('L', (-.4, .9, 0), (.9, .4, -.05)), lw=(plateau(t, .08, .54, .11),), le=(.8, -.6, .0), gl=(.1,), gr=(.4,), kl=(4,), kr=(10,))
    a, b = on_hips(p, 'L', (-.12, .34, -.44 + .22 * (1 - sm(.24, .42, t))), 14), on_hips(p, 'R', (-.16, .52, -.44 + .26 * (1 - sm(.24, .42, t))), 4); s0 = dict(fl=(.09, .02, 0, 4, 10 + 200 * min(t, .2), 0, 0), fr=(-.09, .10 + 1.6 * t, .08 + 1.2 * t, -4, 30, 0, 0)); s1 = dict(fl=(.09, 1.95 + 2.6 * max(0, t - .5), .10 + .34 * max(0, t - .56), 4, 30, 0, 0), fr=(-.09, 2.22, 0, -4, 60 * max(0, t - .66), 0, 0))
    wi = 1 - sm(.10, .22, t); wl, wr = sm(.50, .74, t), sm(.42, .60, t); m = lambda x, y, w: tuple(i + (j - i) * w for i, j in zip(x, y)); return P(p, fl=m(m(a, s0['fl'], wi), s1['fl'], wl), fr=m(m(b, s0['fr'], 1 - sm(.02, .16, t)), s1['fr'], wr))


# ---------------- leap straight up from hold to hold (1.0 m), and letting go
JD = .7
def cj_root(t): return (0., 1.0 * sm(.16, .50, t))
CJ = None
def climb_jump(t):
    global CJ
    if CJ is None:
        a = CI; up = lambda p: relative(p, (0, -1.0)); low = P(CI, hp=(0, -.16, -.30), hr=(8, 0, 0), sp=(2, 0, 0), hd=(-34, 0, 0), lp=(.24, HF, 1.78), rp=(-.25, HF, 1.52), le=(.8, -.6, -.2), re=(-.8, -.6, -.2), kl=(42,), kr=(42,))
        ext = P(CI, hp=(0, -.10, .34), hr=(-2, 0, 0), sp=(-3, 0, 0), hd=(-26, 0, 0), lp=(.21, HF - .06, 2.24), rp=(-.21, HF - .07, 2.22), fl=(.17, FF - .02, .12, 10, 46, 0, 0), fr=(-.18, FF - .02, .34, -10, 46, 0, 0), kl=(20,), kr=(20,), cl=(14, 0), cr=(14, 0), gl=(.1,), gr=(.1,))
        fly = P(ext, hp=(0, -.10, .84), lp=(.22, HF - .02, 2.80), rp=(-.22, HF - .02, 2.78), fl=(.15, FF - .06, .72, 10, 40, 0, 0), fr=(-.16, FF - .08, .90, -10, 36, 0, 0), kl=(34,), kr=(34,))
        cat = P(up(CI), hp=(0, -.10, .80), hr=(6, 0, 0), sp=(10, 0, 0), hd=(-22, 0, 0), lp=(.24, HF, 2.82), rp=(-.25, HF, 2.70), fl=(.16, FF, 1.10, 12, 2, 0, 0), fr=(-.175, FF, 1.30, -12, 2, 0, 0), kl=(36,), kr=(36,), cl=(14, 0), cr=(14, 0))
        end = up(CI); CJ = Keys([(0, CI), (.15, low), (.27, ext), (.38, fly), (.47, cat), (.58, mix(cat, end, .6)), (.70, end)])
    return CJ(t)
DR = Keys([(0, HANG), (.10, P(HANG, hp=(0, -.12, .02), hr=(-2, 0, 0), sp=(4, 0, 0), hd=(6, 10, 0), kl=(40,), kr=(40,))), (.24, P(HANG, hp=(0, -.10, -.02), hr=(4, 0, 0), sp=(8, 0, 0), hd=(24, 6, 0), lp=(.32, .30, 1.78), rp=(-.32, .28, 1.76), lw=(.5,), rw=(.5,), gl=(.1,), gr=(.1,), fl=(.14, .06, .16, 8, 26, 0, 0), fr=(-.13, .10, .22, -8, 26, 0, 0), al=(80, 50, 0, 50, 0, 0, 0), ar=(70, 50, 0, 50, 0, 0, 0))), (.5, P(FALL, lp=(.32, .30, 1.7), rp=(-.32, .28, 1.7), lq=LL, rq=LR))], lag=dict(al=.02))

clip('climb_idle', 3.2, climb_idle, True); clip('climb_up', CT, climb_up, True, CV, [(.01, 'grab_l'), (CT / 2, 'grab_r')]); clip('climb_down', CT, climb_down, True, CV, [(.20, 'grab_l'), (.66, 'grab_r')])
clip('climb_l', ST, lambda t: side(t, False), True, SV, [(.01, 'grab_l'), (ST / 2, 'grab_r')]); clip('climb_r', ST, lambda t: mirror(side(t, False)), True, SV, [(.01, 'grab_r'), (ST / 2, 'grab_l')])
clip('hang_idle', 3.2, hang_idle, True); clip('hang_l', HT_, lambda t: side(t, True), True, HV_, [(.01, 'grab_l'), (HT_ / 2, 'grab_r')]); clip('hang_r', HT_, lambda t: mirror(side(t, True)), True, HV_, [(.01, 'grab_r'), (HT_ / 2, 'grab_l')])
clip('mantle', MD, mantle, root=mantle_root, events=[(.08, 'pull'), (.62, 'step_r'), (.94, 'step_l')]); clip('vault', VD, vault, root=vault_root, events=[(.17, 'hand'), (.60, 'step_r')]); clip('climb_jump', JD, climb_jump, root=cj_root, events=[(.17, 'push'), (.46, 'grab_l'), (.48, 'grab_r')]); clip('drop', .5, DR, events=[(.12, 'release')])
