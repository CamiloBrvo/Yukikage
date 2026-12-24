"""The species for figures_beasts.py: joints, volumes, coats, loops. Each entry of SPECIES: beast (rig), build(coat) -> parts, coats, clips {name: (seconds, pose function, metres per second or 0)}."""
import math
import numpy as np
import figures_beasts as B, human_lib as H, hero_kit as K, figures_core as Q
from figures_beasts import Beast, body, ear, eyeball, ball, coat, locks, eyes, gait, keys, add, mixp, sn, blink, stp
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, noise, fbm, ell, chain, smin, smax, rotm, spline
from hero_kit import v2
from figures_core import gp, tp, KP, CL, SK
c_ = lambda h: rgb(h)[None]
N_ = lambda P, f, s=0: noise(P, f, s)
class Sp:
    ao, size, extra, after, rigid, mid, face, pose = .12, (512, 512), {}, None, (), 0., .16, {}
    def __init__(s, beast, **k): s.beast, s.xsize = beast, {}; [setattr(s, a, v) for a, v in k.items()]
SPECIES = {}
QN = ['hips', 'spine1', 'spine2', 'chest', 'neck1', 'neck2', 'head']


# ================================================================ dog, fox, tanuki
def canine(name, leg=1., fat=1., muz=1., hd=1., earp=None, tail=None, tailr=None, coats=None, clips=None, eyec='4a2c18', shaggy=None, tl=(300, .035), height=.55, span=.62, eyek=1., extra=None, tris=(4200, 1000, 330), nk=1., ho=(0, 0, 0)):
    dz = .20 * (leg - 1); D = V(0, 0, dz); hx = V(0, -.215, .475 + dz); ho = np.array(ho, float)
    def L(p): return [(x, y, z * leg if z < .2 else z + dz) for x, y, z in p]
    def hp(p): return hx + ho + (np.array(p, float) + D - hx) * hd * V(1, 1 + (muz - 1) * float(ss(-.28, -.35, p[1])), 1)
    ear0, ear1, ew = earp or ((.040, -.218, .528), (.055, -.222, .606), .030); ec, er = hp((.0315, -.283, .4955)), .0098 * hd * eyek
    fore = L([(.055, -.135, .30), (.062, -.085, .205), (.055, -.100, .085), (.055, -.108, .028), (.055, -.145, .0)]); hind = L([(.055, .165, .32), (.068, .105, .205), (.060, .205, .105), (.058, .185, .030), (.058, .150, .0)]); tail = [np.array(p) + D for p in tail]
    b = Beast(name, [V(0, .17, .345) + D, V(0, .08, .355) + D, V(0, -.02, .35) + D, V(0, -.11, .345) + D, V(0, -.165, .385) + D + ho * .3, V(0, -.195, .435) + D + ho * .7, hx + ho, hp((0, -.365, .475))], QN, fore, hind, tail, dict(hips=.075, spine1=.075, spine2=.08, chest=.08, neck1=.062, neck2=.058, head=.055 * hd, tail=.03, fu=.036, fl=.020, fc=.016, ff=.018, hu=.045, hl=.022, hc=.015, hf=.018), ear=(hp(ear0), hp(ear1)), eye=(ec,), soft=.028)
    e = lambda c, r, rot=None, k=.03: ('e', V(*c) + D, V(*r) * V(fat, 1, fat), rot, k); he = lambda c, r, rot=None, k=.02: ('e', hp(c), V(*r) * hd, rot, k); hc = lambda P, k=.02: ('c', [(*hp(p[:3]), p[3] * hd) for p in P], k)
    q = lambda P, k=.02: ('c', P, k); fo, hi = fore, hind
    prims = [e((0, -.085, .300), (.080, .120, .100), (-8, 0, 0)), e((0, .040, .312), (.070, .130, .078)), e((0, .150, .318), (.074, .082, .082)), ('c', [(0, -.120, .345 + dz, .078 * nk), (*(V(0, -.175, .405 + dz) + ho * .5), .068 * nk), (*(V(0, -.205, .455 + dz) + ho), .058 * hd * nk)], .04), e((.050, -.120, .285), (.038, .055, .080), (12, 0, 0)), e((.052, .150, .270), (.040, .062, .085), (-14, 0, 0)),
             q([(*fo[0], .030), (*fo[1], .027), (*fo[2], .0165)], .03), q([(*fo[2], .0165), (*fo[3], .0150)], .01), ('e', V(*fo[4]) + V(0, .018, .016), (.021, .031, .017), None, .010), q([(*hi[0], .040), (*hi[1], .034)], .03), q([(*hi[1], .030), (*hi[2], .0150)], .02), q([(*hi[2], .0155), (*hi[3], .0145)], .008), ('e', V(*hi[4]) + V(0, .018, .016), (.021, .032, .017), None, .010),
             he((0, -.225, .497), (.064, .060, .052)), he((.036, -.245, .470), (.034, .046, .034)), hc([(0, -.270, .478, .034), (0, -.345, .470, .0205)], .022), hc([(0, -.262, .452, .024), (0, -.330, .4535, .0135)], .012), he((0, -.352, .4795), (.0150, .0120, .0110), None, .008), eyes(ec, er, (.52, -1, .10))]
    prims.append(lambda P, d: d + .0025 * hd * bump(P[:, 2], hp((0, -.32, .4575))[2] + .10 * np.maximum(P[:, 0] - .010, 0), .0022) * (P[:, 1] < hp((0, -.288, 0))[1]))
    R = tailr; Tc = spline([tail[0] + V(0, -.03, 0)] + tail, 40)
    def build(cn):
        co = coats[cn]
        def col(P, N): c, dk = co(P, N, D, hp); zz = P[:, 2]; nz = np.linalg.norm((P - hp((0, -.363, .480))) / V(.0135, .012, .0105) / hd, axis=1); r = np.linalg.norm(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - ec, axis=1); c = mix(c, c_('1c1512'), .85 * ss(er * 1.45, er * 1.12, r)); ml = hp((0, -.32, .4575))[2] + .10 * np.maximum(np.abs(P[:, 0]) - .010, 0); return mix(c, c_('1a1312'), .85 * ss(.0024, .0010, np.abs(zz - ml)) * (P[:, 1] < hp((0, -.292, 0))[1]) * (P[:, 1] > hp((0, -.5, 0))[1]))
        P0 = [body(b, prims, (-.13 * fat, .13 * fat, hp((0, -.375, 0))[1] - .02, .26, -.005, hp((0, 0, .56))[2]), .0052, tris, coat(col, 330, .17), keep=lambda P: .45 + .55 * ss(-.20, -.26, P[:, 1]) + .15 * (P[:, 2] < .06), eye=(ec, er * 1.7))]
        a = np.arange(26) / 26 * TAU; t = np.linspace(0, 1, 40); rr = np.interp(t, *R); up = unit(np.gradient(Tc, axis=0)); sd = V(1, 0, 0); G = Tc[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * sd + np.sin(a)[None, :, None] * np.cross(up, sd)[:, None]); G *= 1; P0.append(gp(G, coat(col, 330, .2), ((12, 9), (7, 6), (4, 4)), 0, True, w=b.w, isl='tail', dens=.7, caps=(False, True)))
        inn = lambda P: c_('cfae9a') * (1 + .12 * noise(P * V(1, 1, .3), 300, 3))[:, None]; P0 += ear(b, hp(ear0), hp(ear1), ew * hd, (.42, -1, .05), lambda P, N: col(P, N), inn, th=.004) + eyeball(b, ec - unit(V(.52, -1, .1)) * er * .05, er, (.52, -1, .10), eyec, lid=lambda P, N: col(P, N)) + ball(b, hp((0, -.3645, .4805)), V(.0125, .0095, .0100) * hd, '15110f'); return P0
    def flow(P, N):
        d = np.tile(V(0, 1., -.45), (len(P), 1)); hd_ = P[:, 1] < -.215; d[hd_] = V(0, .9, -.25); d[:, 0] += np.sign(P[:, 0]) * np.where(hd_, .55, .1); lg = P[:, 2] < .22 * leg; d[lg] = V(0, .35, -1); i = np.argmin(((P[:, None] - Tc[None]) ** 2).sum(-1), 1); tn = unit(np.gradient(Tc, axis=0))[i]; tt = np.linalg.norm(P - Tc[i], axis=1) < rr_(i) * 1.15; tt &= i > 6; return np.where(tt[:, None], tn * 1. + N * .35, d)
    rr_ = lambda i: np.interp(i / 39, *R)
    def length(P): i = np.argmin(((P[:, None] - Tc[None]) ** 2).sum(-1), 1); tt = (np.linalg.norm(P - Tc[i], axis=1) < rr_(i) * 1.2) & (i > 6); s = shaggy or 1.; L_ = .024 + .012 * bump(P[:, 1], -.17, .06) + .010 * ss(.27, .24, P[:, 2] - dz) * ss(.17, .24, P[:, 2]) + .012 * ss(.15, .22, P[:, 1]); L_ = np.where(P[:, 2] < .16 * leg, .010, L_); L_ = np.where(P[:, 1] < hp((0, -.245, 0))[1], .009, L_); return np.where(tt, tl[1], L_ * s)
    def where(P): i = np.argmin(((P[:, None] - Tc[None]) ** 2).sum(-1), 1); tt = (np.linalg.norm(P - Tc[i], axis=1) < rr_(i) * 1.2) & (i > 6); r = np.linalg.norm(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - ec, axis=1); return np.where(tt, 2.2, 1.) * ss(er * 2., er * 3.4, r) * (P[:, 1] > hp((0, -.30, 0))[1]) * np.where(P[:, 2] < .1 * leg, .25, 1.)
    s = SPECIES[name] = Sp(b, build=build, coats=coats, clips={}, height=height, span=span, face=.16 * hd, after=lambda nm: locks(nm, b, tl[0] + 520, 0, .0085, flow, where, .32, 4) if False else locks(nm, b, tl[0] + 520, length, .0085, flow, where, .32, 4)); s.hp = hp; s.dz = dz
    s.clips = clips(b, s); return s


def shiba_coat(base, dark, light, mask=1.):
    def f(P, N, D, hp):
        P = P - D; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise(P, 14, 3) * .02 + noise(P, 40, 6) * .008; c = mix(c_(base), c_(dark), ss(.32, .43, z + n * 1.5) * .55 * (y > -.2)); hz = hp((0, -.27, .478))[2] - D[2]
        w = ss(.248, .225, z + n) * (y > -.2) + ss(-.150, -.172, y + n) * ss(.40, .36, z + n) * (y > -.215) + ss(.205, .19, z) * ss(.034, .030, np.abs(x - .060) * 0 + .0) * 0; w = np.maximum(w, ss(.13, .10, z + n) * .85); hd_ = ss(-.205, -.225, y)
        wf = np.maximum(ss(hz + .004, hz - .010, z + n * .6 - .30 * np.maximum(x - .030, 0)), ss(.022, .030, x) * ss(hz + .012, hz, z)); wf = np.maximum(wf, np.exp(-(((x - .024) / .0095) ** 2 + ((z - hz - .042) / .0055) ** 2)) * (y < -.25) * .28); w = np.clip(np.where(hd_ > .5, wf, w), 0, 1) * mask; tl = (y > .185) & (z > .36); w = np.where(tl, ss(.0, .5, -N[:, 1] * .3 + N[:, 2] * .2 - .1 + n * 9 + (y < .21) * .4) * mask, w); return mix(c, c_(light), w * (1 - .0)), None
    return f
def tan_points(P, N, D, hp):
    c, _ = shiba_coat('1d1a1b', '141213', 'efe6d8')(P, N, D, hp); Q_ = P - D; z, y = Q_[:, 2], Q_[:, 1]; n = noise(Q_, 22, 3) * .02; w = c.mean(1) > .45; t = ss(.20, .17, z + n) * (1 - ss(.10, .07, z + n)); return mix(c, c_('a4622e'), np.where(w, 0, t)), None
def dog_clips(b, s):
    P0 = {}; H0 = dict(lid=.12)
    def wag(t, f, a, n=b.nt, up=0): return [(up + 0 * i, a * (.5 + .22 * i) * sn(t * f - .10 * i)) for i in range(n)]
    def idle(t): T = 6.; u = t / T; lk = 20 * (ss(1., 1.4, t) - ss(2.6, 3.1, t)) - 24 * (ss(3.9, 4.3, t) - ss(5.1, 5.6, t)); br = sn(u * 8); return dict(hp=(.004 * sn(u), 0, .0015 * br), spine2=(.8 * br, 0, 0), chest=(-.5 * br, .15 * lk, 0), neck1=(2, .2 * lk, 0), head=(3 * sn(u * 2) - 5 * bump(t, 4.7, .4), lk, .25 * lk + 9 * bump(t, 2.1, .5)), tail=wag(t, 1., 9), ear=(-16 * bump(t, 1.2, .12) - 18 * bump(t, 4.0, .1), -16 * bump(t, 1.35, .12)), lid=max(.1, blink(t, (.8, 2.9, 5.2))))
    def walk(t): T = .72; u = t / T; q = gait(b, t, T, .62, .30, .045, (.22, .72, 0, .5), .012); q.update(hp=(.004 * sn(u), 0, -.004 + .004 * sn(2 * u)), hr=(0, 3 * sn(u), 2.5 * sn(u + .1)), spine2=(0, -3 * sn(u), 0), chest=(0, -1.5 * sn(u), 0), neck1=(-4 + 2 * sn(2 * u + .2), 0, 0), head=(-2 + 2 * sn(2 * u + .3), 0, 0), tail=wag(u, 1, 10), lid=.1); return q
    def run(t): T = .42; u = t / T; q = gait(b, t, T, .32, .34, .075, (.50, .58, 0, .10), .015, 80, 45, 55, hy=-.02); f = sn(u + .02); q.update(hp=(0, 0, -.012 + .024 * sn(u - .20)), hr=(8 * sn(u + .30), 0, 0), spine1=(-8 * f, 0, 0), spine2=(-8 * f, 0, 0), chest=(5 * f, 0, 0), neck1=(-10 + 6 * f, 0, 0), head=(-4 + 3 * sn(u + .3), 0, 0), tail=[(-10 + 8 * sn(u - .1 * i), 3 * sn(u)) for i in range(b.nt)], ear=(-30, -30), lid=.15); return q
    BOW = dict(hp=(0, .02, .015), hr=(-24, 0, 0), spine1=(-7, 0, 0), chest=(10, 0, 0), neck1=(20, 0, 0), neck2=(8, 0, 0), head=(8, 0, 0), fL=(.012, -.095, 0), fR=(-.012, -.095, 0), fc=(-52, -52), fp=(-4, -4), lid=.05)
    def bow(t):
        q = keys([(0, P0), (.35, BOW), (.62, {**BOW, 'hr': (-20, 0, 0)}), (.9, BOW), (1.9, {**BOW, 'head': (4, 14, 16)}), (2.35, {**BOW, 'head': (4, -12, -14)}), (2.6, dict(hp=(0, 0, .055), hr=(6, 0, 0), fL=(0, 0, .06), fR=(0, 0, .055), fc=(40, 40), fp=(30, 30))), (2.8, BOW), (3.4, P0)], t); q['tail'] = wag(t, 5, 26); return q
    SIT = dict(hp=(0, .035, -.195), hr=(41, 0, 0), spine1=(2, 0, 0), spine2=(-6, 0, 0), chest=(-14, 0, 0), neck1=(-12, 0, 0), neck2=(-6, 0, 0), hL=(.02, -.075, 0), hR=(-.02, -.075, 0), hc=(-52, -52), hp_=0, fL=(0, .045, 0), fR=(0, .045, 0), hk=(.8, -.6, 0))
    SIT['hp'] = (0, .035, -.200)
    def sit(t): T = 5.; u = t / T; br = sn(u * 6); lk = 16 * sn(u) + 6 * sn(2 * u); q = add(SIT, spine2=(br, 0, 0), chest=(-br, .1 * lk, 0)); q.update(head=(2 + 3 * sn(u * 2), lk, .4 * lk), tail=wag(t, 1.6, 20), lid=max(.1, blink(t, (.7, 3.2, 3.45))), ear=(-15 * bump(t, 2., .1), -15 * bump(t, 2.1, .1))); return q
    LIE = dict(hp=(0, .02, -.205), hr=(6, 0, 0), spine1=(-2, 6, 0), spine2=(-4, 8, 0), chest=(-4, 10, 0), neck1=(-28, 14, 0), neck2=(-26, 14, 0), head=(-14, 42, 14), hL=(.045, -.09, 0), hR=(-.02, -.09, 0), hc=(-62, -62), hk=(1., -.3, 0), fL=(.01, -.10, .004), fR=(-.005, -.09, .004), fc=(-74, -74), fp=(-6, -6), fk=(.8, .4, 0), lid=1.)
    def sleep(t): T = 5.; br = .5 - .5 * math.cos(TAU * t / T); q = add(LIE, hp=(0, 0, .003 * br), spine2=(-2 * br, 0, 0), head=(1.5 * br, 0, 0)); q['tail'] = [(-6, 16 - 0 * i) for i in range(b.nt)]; q['ear'] = (-14 * bump(t, 3.2, .1), 0); return q
    return dict(idle=(6., idle, 0), walk=(.72, walk, .30 / (.72 * .62)), run=(.42, run, .34 / (.42 * .32)), bow=(3.4, bow, 0), sit=(5., sit, 0), sleep=(5., sleep, 0))
CURL = [(0, .205, .385), (0, .240, .425), (.012, .232, .475), (.028, .185, .497), (.040, .140, .478)]
canine('dog', fat=1.12, muz=.74, hd=1.12, nk=1.13, ho=(0, .022, -.022), earp=((.041, -.210, .530), (.055, -.216, .582), .027), tail=CURL, tailr=([0, .12, .35, .6, .85, 1], [.020, .027, .036, .037, .028, .006]), coats=dict(red=shiba_coat('b5652f', '7e4320', 'f0e4d2'), blacktan=tan_points, white=shiba_coat('ebe3d4', 'd8c7ab', 'f6f1e8'), grey=shiba_coat('77726e', '4a4644', 'd9d4cb')), clips=dog_clips, tl=(300, .032))


def fox_coat(base, dark, light, sock):
    def f(P, N, D, hp):
        P = P - D; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise(P, 14, 3) * .02 + noise(P, 44, 6) * .008; c = mix(c_(base), c_(dark), ss(.35, .42, z + n) * .45 * (y > -.2)); w = ss(.262, .240, z + n) * (y > -.2) * (z > .2) + ss(-.150, -.172, y + n) * ss(.39, .35, z + n) * (y > -.215); hz = hp((0, -.27, .478))[2] - D[2]; hd_ = y < -.215
        w = np.where(hd_, np.maximum(ss(hz + .002, hz - .008, z + n * .5 - .35 * np.maximum(x - .026, 0)), 0), w); w = np.where(y > .54, ss(.545, .575, y + n * 2), w); c = mix(c, c_(light), np.clip(w, 0, 1)); s = ss(.19, .13, z + n) * (y < .3); s = np.maximum(s, hd_ * bump(x - .55 * (-.262 - y) * 0, .021 + .20 * np.maximum(y + .345, 0), .006) * (z > hz - .004) * (z < hz + .016) * (y < -.285) * .8); return mix(c, c_(sock), np.clip(s, 0, 1)), None
    return f
def fox_clips(b, s):
    C = dog_clips(b, s); tl = lambda t, a=5: [(a * .3 * sn(t - .1 * i), a * sn(t - .12 * i)) for i in range(b.nt)]; f0, w0, r0 = C['idle'][1], C['walk'][1], C['run'][1]
    def idle(t): q = f0(t); q['tail'] = tl(t / 6, 6); return q
    def walk(t): q = w0(t); q['tail'] = [(4 + 2 * sn(t / .72 - .1 * i), 5 * sn(t / .72 - .12 * i)) for i in range(b.nt)]; q['neck1'] = np.add(q['neck1'], (-8, 0, 0)); return q
    def run(t): q = r0(t); q['tail'] = [(6 + 7 * sn(t / .42 - .12 * i), 0) for i in range(b.nt)]; return q
    LI = dict(neck1=(4, 0, 0), head=(-26, 0, 12), ear=(14, 14), hp=(0, 0, 0)); CR = dict(hp=(0, .03, -.075), hr=(-4, 0, 0), chest=(0, 0, 0), neck1=(-6, 0, 0), head=(-18, 0, 0), ear=(10, 10), hc=(16, 16), fc=(6, 6))
    UP = dict(hp=(0, -.16, .30), hr=(8, 0, 0), chest=(-10, 0, 0), neck1=(-22, 0, 0), head=(-46, 0, 0), fL=(0, -.10, .34), fR=(0, -.10, .34), fc=(70, 70), fp=(60, 60), hL=(0, -.02, .22), hR=(0, -.02, .22), hc=(20, 20), hp_=0, hpk=0); DN = dict(hp=(0, -.30, .10), hr=(-38, 0, 0), chest=(-8, 0, 0), neck1=(-26, 0, 0), neck2=(-14, 0, 0), head=(-74, 0, 0), fL=(0, -.42, .02), fR=(0, -.42, .02), fc=(20, 20), hL=(0, -.20, .0), hR=(0, -.20, .0)); BK = dict(hp=(0, -.12, 0), neck1=(-30, 0, 0), head=(-60, 18, 0), fL=(0, -.12, 0), fR=(0, -.12, 0), hL=(0, -.12, 0), hR=(0, -.12, 0))
    def pounce(t): q = keys([(0, {}), (.5, LI), (1.2, {**LI, 'head': (-30, 10, -14)}), (1.7, {**LI, 'head': (-34, -6, 10)}), (2.2, CR), (2.5, CR), (2.72, UP), (2.98, DN), (3.5, {**DN, 'head': (-78, 14, 0)}), (4.2, BK), (5., {})], t); q['tail'] = [(6 + (30 * bump(t, 2.75, .25) + 12 * bump(t, 3.2, .4)) * (i < 2), 6 * sn(t * 1.4 - .1 * i)) for i in range(b.nt)]; return q
    def sleep(t): q = C['sleep'][1](t); q['tail'] = [(-9, 27), (-3, 30), (0, 27), (0, 22), (0, 16)][:b.nt]; return q
    return dict(idle=(6., idle, 0), walk=C['walk'][:1] + (walk,) + C['walk'][2:], run=C['run'][:1] + (run,) + C['run'][2:], pounce=(5., pounce, 0), sit=C['sit'], sleep=(5., sleep, 0))
canine('fox', leg=1.0, fat=.80, muz=1.28, hd=.86, earp=((.037, -.215, .528), (.058, -.218, .628), .031), tail=[(0, .20, .36), (0, .29, .335), (0, .39, .29), (0, .50, .265), (0, .60, .275)], tailr=([0, .15, .45, .75, .92, 1], [.020, .034, .052, .055, .036, .008]), coats=dict(red=fox_coat('b4551f', '8a3a14', 'efe6da', '1b1412'), white=fox_coat('eee9e0', 'd8cfc0', 'fbf8f2', 'd9cdbc')), clips=fox_clips, eyec='b8782a', tl=(420, .046), span=.80, eyek=.95)


def tanuki_coat(P, N, D, hp):
    P = P - D; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = noise(P, 14, 3) * .02 + noise(P, 44, 6) * .01; c = mix(c_('8a735a'), c_('4b3d31'), np.clip(ss(.33, .42, z + n) * .7 + .35 * noise(P * V(1, .4, .6), 60, 2), 0, 1)); hz = hp((0, -.27, .478))[2] - D[2]; hd_ = y < -.21; c = mix(c, c_('1f1916'), np.maximum(ss(.225, .195, z + n), bump(y, -.125, .035) * .7) * (~hd_)); h = mix(c_('a8937a'), c_('d8c9b2'), ss(hz + .026, hz + .034, z + n * .5) * ss(.004, .012, x) + ss(-.29, -.31, y) * .8); e = np.hypot((x - .040) / .034, (z - hz - .012 + .32 * (x - .03)) / .021); h = mix(h, c_('1c1614'), ss(1.15, .8, e + n * 4) * (y > -.335)); c = np.where(hd_[:, None], h, c); return mix(c, c_('241d19'), ss(.36, .42, y + n)), None
def tanuki_clips(b, s):
    C = fox_clips(b, s); UPR = dict(hp=(0, .07, -.165), hr=(56, 0, 0), spine1=(8, 0, 0), chest=(-4, 0, 0), neck1=(-26, 0, 0), neck2=(-22, 0, 0), hL=(.045, -.09, 0), hR=(-.045, -.09, 0), hk=(.7, -.6, .3), hc=(-20, -20), fL=(-.015, .055, .165), fR=(.015, .055, .165), fc=(10, 10), fp=(30, 30), tail=[(-30, 0)] + [(-6, 0)] * (b.nt - 1))
    def drum(t):
        q = keys([(0, {}), (.7, UPR), (4.4, UPR), (5.2, {})], t); k = float(ss(.7, .95, t) * ss(4.4, 4.1, t)); a, c = max(0, sn(t * 2.5)) * k, max(0, -sn(t * 2.5)) * k; q = add(q, fL=(.05 * a, -.055 * a, .015 * a), fR=(-.05 * c, -.055 * c, .015 * c), head=(10 * k + 4 * k * sn(t * 2.5), 0, 9 * k * sn(t * 1.25)), chest=(3 * (a + c), 0, 0)); q['lid'] = .1 + .9 * k; return q
    def nose(t): q = C['idle'][1](t); return q
    return dict(idle=C['idle'], walk=C['walk'], run=C['run'], drum=(5.2, drum, 0), sleep=C['sleep'], sit=C['sit'])
canine('tanuki', leg=.62, fat=1.22, muz=.80, hd=1.02, earp=((.046, -.222, .524), (.062, -.224, .566), .028), tail=[(0, .20, .34), (0, .27, .30), (0, .33, .26), (0, .39, .235), (0, .43, .23)], tailr=([0, .2, .55, .85, 1], [.028, .042, .050, .040, .008]), coats=dict(brown=tanuki_coat), clips=tanuki_clips, eyec='2a1a10', shaggy=1.55, tl=(300, .042), height=.45, span=.62)


# ================================================================ horse, ox, deer
def hoofed(name, spine, fore, hind, tail, prims, box, step, r, earp, eyes_, coats, clips, size, height, span, face, hoof, mid=0., nose=None, parts=None, extra=None, xsize=None, after=None, soft=.07, tris=(5200, 1250, 380), hw=1., cloven=False, legr=1., keep=None, rigid=()):
    ec, er, eo, ic = eyes_; b = Beast(name, spine, QN, fore, hind, tail, r, ear=earp[:2], eye=(ec,), soft=soft); fo, hi = b.J, b.J; g = legr
    def lg(k, R): J_ = [b.J[f'{k}{c}_L'][0] for c in 'ulcf'] + [b.J[f'{k}f_L'][1]]; return [('c', [(*J_[0], R[0]), (*J_[1], R[1])], soft * .9), ('c', [(*J_[1], R[1]), (*J_[2], R[2])], soft * .4), ('c', [(*J_[2], R[2]), (*(J_[2] * .85 + J_[3] * .15), R[3]), (*(J_[2] * .2 + J_[3] * .8), R[3]), (*J_[3], R[4])], soft * .2), ('c', [(*J_[3], R[4]), (*(J_[3] * .35 + J_[4] * .65 + V(0, 0, R[4] * .4)), R[5])], soft * .15)]
    pr = prims + lg('f', hoof['f']) + lg('h', hoof['h']) + [eyes(ec, er, eo)]
    def hoofs():
        o = []
        for k in 'fh':
            J_ = b.J[f'{k}f_L']; R = hoof[k][5] * hw; c = J_[1]; a = np.arange(30) / 30 * TAU; z = np.linspace(0, 1, 12); hh = hoof[k][5] * 1.65; rr = R * np.interp(z, [0, .1, 1], [1.28, 1.26, .98]); cy = c[1] + .10 * R - np.interp(z, [0, 1], [0, -.45 * R]); notch = (1 - .30 * np.exp(-((np.cos(a) - 0) / .22) ** 2) * (np.sin(a) < 0)) if cloven else 1.; G = np.stack([c[0] + rr[:, None] * np.cos(a) * notch, cy[:, None] + rr[:, None] * np.sin(a) * 1.12, (z * hh)[:, None] + 0 * a], -1)
            p = v2(lambda q: dict(col=np.clip(c_(hoof['col']) * (1 + .25 * noise(q.P * V(1, 1, 6), 30, 2) + .2 * noise(q.P * V(3, 3, .3), 60, 5))[:, None] * (.75 + .4 * ss(0, .6, q.r))[:, None], 0, 1), rough=.6)); w = b.one(f'{k}f_L'); kp = gp(G, p, ((4, 10), (3, 7), (2, 5)), 0, True, w=w, isl='hoof' + k, dens=.8, caps=(True, False)); o += [kp, kp.mirror()]
        return o
    def build(cn):
        co = coats[cn]
        def col(P, N): c = co(P, N); r_ = np.linalg.norm(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - ec, axis=1); c = mix(c, c_('17100d'), .8 * ss(er * 1.5, er * 1.1, r_)); return nose(P, N, c) if nose else c
        o = [body(b, pr, box, step, tris, coat(col, 170 if height > 1.2 else 260, .11, h=.0009), keep=keep or (lambda P: .35 + .65 * ss(spine[-2][1] + .02, spine[-2][1] - .06, P[:, 1]) + .25 * (P[:, 2] < spine[0][2] * .5)), eye=(np.array(ec), er * 1.7))] + hoofs()
        o += ear(b, earp[0], earp[1], earp[2], earp[3], lambda P, N: col(P, N), earp[4], th=.006) + eyeball(b, np.array(ec), er, eo, ic, 'bar', lid=lambda P, N: col(P, N)); return o + (parts(b, cn, col) if parts else [])
    s = SPECIES[name] = Sp(b, build=build, coats=coats, size=size, height=height, span=span, face=face, mid=mid, ao=.22, extra=extra(b) if extra else {}, after=after(b) if after else None, rigid=rigid); s.xsize = xsize or {}; s.clips = clips(b, s); return s


def ribbon(X, w, N, paint, wf, isl, rc=((6, 3), (4, 2), None), tw=0.):
    """flat hair lock along X, half width w(t)"""
    X = spline(np.asarray(X, float), 16); t = np.linspace(0, 1, 16); T = unit(np.gradient(X, axis=0)); N = np.broadcast_to(np.asarray(N, float), X.shape); S = unit(np.cross(T, N)); N = np.cross(S, T); ww = w * np.interp(t, [0, .15, .6, 1], [.7, 1., .85, .08]); u = np.linspace(-1, 1, 5); G = X[:, None] + S[:, None] * (ww[:, None] * u)[..., None] + N[:, None] * (ww[:, None] * .35 * (1 - u ** 2))[..., None]; k = gp(G, paint, rc, 0, w=wf, out=X.mean(0) - N.mean(0) * .5, isl=isl, dens=.6, occ=False); return k
def hairp(col, tip=None):
    @v2
    def p(q): s = noise(np.c_[q.st[:, 0] * 420, q.st[:, 1] * 9, 0 * q.r], 1, 3); return dict(col=np.clip(mix(rgb(col)[None], rgb(tip or col)[None], ss(.3, 1, q.r)) * (1 + .45 * s)[:, None] * (.62 + .5 * q.r)[:, None], 0, 1), h=.0009 * s, rough=.7)
    return p


def horse_parts(b, cn, col):
    r = np.random.default_rng(4); hc, ht = dict(chestnut=('5a3220', '8a5a38'), bay=('17120f', '2a1e18'), dun=('2e2620', '6a5a48'))[cn]; o = []; p = hairp(hc, ht); f = b.f
    crest = spline([(0, -.40, 1.36), (0, -.55, 1.47), (0, -.70, 1.62), (0, -.83, 1.74), (0, -.92, 1.77)], 40)
    for i in range(34):
        t = (i + r.uniform(-.3, .3)) / 33; k = int(np.clip(t * 39, 0, 39)); c = crest[k]; s = 1 if i % 4 else -1; L = r.uniform(.17, .27) * (.8 + .4 * math.sin(math.pi * t)); q = [c + V(0, 0, .012), c + V(s * .05, .012, .020), c + V(s * .085, .02, -L * .45), c + V(s * .10, .04 + r.uniform(-.03, .03), -L)]; X = np.array(q); Y = spline(X, 8); Y[2:] = H.project(f, Y[2:], .018); o.append(ribbon(Y, r.uniform(.030, .046), V(s, -.1, .35), p, b.w, 'mane' + 'ab'[i % 2]))
    for i in range(7): x = (i - 3) * .016; c = V(x * .6, -.925, 1.755); Y = spline([c, c + V(x * .5, -.05, .02), V(x * 1.5, -1.02 - r.uniform(0, .02), 1.68), V(x * 1.9, -1.07, 1.58 - r.uniform(0, .05))], 8); o.append(ribbon(Y, .020, V(x * 3, -1, .5), p, b.one('head'), 'fore'))
    T_ = [b.J[f'tail{i}'][0] for i in (1, 2, 3)] + [b.J['tail3'][1]]
    for i in range(30):
        a = i * 2.4; q = math.sqrt((i + .5) / 30); d = V(math.cos(a) * .055, math.sin(a) * .05, 0) * q; L = r.uniform(.75, 1.02); X = [T_[0] + d * .5, T_[1] + d * 1.1 + V(0, .01, 0), T_[2] + d * 1.5, T_[2] + (T_[3] - T_[2]) * L + d * 1.3]; o.append(ribbon(X, r.uniform(.022, .034), unit(d + V(0, .02, 0)), p, b.w, 'tl' + 'ab'[i % 2], ((6, 3), (4, 2) if i % 2 else None, None)))
    a = np.arange(16) / 16 * TAU; Tc = spline(T_, 14); G = Tc[:, None] + np.interp(np.linspace(0, 1, 14), [0, .3, .8, 1], [.035, .055, .045, .01])[:, None, None] * np.stack([np.cos(a), np.sin(a), 0 * a], 1)[None]; o.append(gp(G, p, ((6, 7), (5, 5), (4, 4)), 0, True, w=b.w, isl='tlc', dens=.35, caps=(False, True), occ=False)); return o
def horse_coat(base, dark, points, blaze=1.):
    def f(P, N):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = fbm(P, 5, 3) * .06; c = mix(c_(base), c_(dark), np.clip(.35 + .5 * fbm(P, 3, 7) + .4 * ss(.95, .75, z), 0, 1) * .6); c = mix(c, c_(points), ss(.60, .42, z + n) * .85); c = mix(c, c_('ece4d8'), ss(.27, .23, z + n * .5 + .06 * (y > 0)) * (z > .05) * (y > 0) * .9 * blaze + blaze * ss(.030, .020, x + .15 * n - .012 * ss(1.6, 1.4, z)) * (y < -1.) * ss(1.36, 1.42, z) * ss(1.70, 1.62, z) * (N[:, 2] > .1)); return mix(c, c_('3a2a24'), .8 * ss(1.40, 1.33, z) * (y < -1.10))
    return f
def horse_nose(P, N, c): x = np.abs(P[:, 0]); d = np.linalg.norm((np.stack([x, P[:, 1], P[:, 2]], 1) - V(.036, -1.262, 1.335)) / V(.012, .02, .017), axis=1); m = np.abs(P[:, 2] - 1.283 - .15 * (P[:, 1] + 1.25)); return mix(mix(c, c_('0f0b0a'), ss(1.1, .8, d)), c_('120d0c'), .8 * ss(.005, .002, m) * (P[:, 1] < -1.15))
HS = [V(0, .50, 1.20), V(0, .25, 1.18), V(0, -.05, 1.15), V(0, -.33, 1.17), V(0, -.50, 1.25), V(0, -.70, 1.46), V(0, -.87, 1.64), V(0, -1.26, 1.32)]
horse_pr = [('e', (0, .05, .985), (.275, .56, .300), None, .1), ('e', (0, -.36, 1.02), (.215, .27, .29), (-12, 0, 0), .12), ('e', (0, .47, 1.06), (.235, .28, .245), None, .12), ('e', (0, -.27, 1.24), (.07, .22, .09), None, .12), lambda P, d: smin(d, chain(P * V(1.45, 1, 1).astype(F), [(0, -.42, 1.12, .23), (0, -.66, 1.40, .165), (0, -.86, 1.62, .118)]) * .8, .14), ('e', (.10, -.44, .94), (.095, .15, .22), (12, 0, 0), .08), ('e', (.12, .44, .93), (.105, .20, .25), (-14, 0, 0), .08),
            ('c', [(0, -.90, 1.635, .092), (0, -1.06, 1.49, .070), (0, -1.20, 1.36, .055)], .06), ('e', (.030, -.95, 1.545), (.045, .10, .105), (35, 0, 0), .05), ('e', (0, -1.235, 1.325), (.056, .058, .058), (30, 0, 0), .04), ('c', [(.0, -1.10, 1.40, .040), (0, -1.225, 1.285, .032)], .03), ('e', (.055, -1.01, 1.60), (.020, .055, .02), (40, 0, 0), .03), ('-', (.040, -1.285, 1.338), (.010, .020, .013), (0, 0, 20), .01)]
def hoof_clips(b, s, T=(1.1, .52), L=(.86, 1.0), D=(.62, .38), lift=(.10, .17), wander=1., runoff=None, tailf=1., neck0=0., graze=None):
    h = s.height if hasattr(s, 'height') else 1.; k0 = h / 1.7
    tl = lambda t, a, up=0: [(up * (i == 0) + a * .4 * sn(t - .13 * i), a * sn(t - .13 * i)) for i in range(b.nt)]
    def idle(t): T_ = 7.; u = t / T_; br = sn(u * 4); lk = 12 * wander * (ss(1.2, 1.9, t) - ss(3.2, 4., t)) - 14 * wander * (ss(4.6, 5.2, t) - ss(6., 6.7, t)); return dict(hp=(.012 * k0 * sn(u), 0, .003 * k0 * br), hr=(0, 0, 1.2 * sn(u)), neck1=(-6 + 2 * sn(u), .5 * lk, 0), neck2=(-3, .4 * lk, 0), head=(-4 + 3 * sn(2 * u), lk, .15 * lk), tail=[(0 + 2 * sn(u), tailf * (14 * bump(t, 2.2, .3) - 16 * bump(t, 2.8, .3) + 12 * bump(t, 5.6, .35)) * (.6 + .4 * i)) for i in range(b.nt)], ear=(-34 * bump(t, 1.4, .2) - 30 * bump(t, 5., .25), -34 * bump(t, 3.4, .22)), lid=max(.12, blink(t, (.9, 3.9, 6.1), .13)))
    def walk(t): u = t / T[0]; q = gait(b, t, T[0], D[0], L[0] * k0, lift[0] * k0, (.22, .72, 0, .5), .02 * k0, 70, 35, 50, push=26); q.update(hp=(.008 * k0 * sn(u), 0, .008 * k0 * sn(2 * u)), hr=(0, 2 * sn(u), 1.6 * sn(u + .1)), spine2=(0, -1.6 * sn(u), 0), neck1=(-8 + 4 * sn(2 * u + .15) + neck0, 0, 0), neck2=(-3, 0, 0), head=(-6 + 3 * sn(2 * u + .3), 0, 0), tail=tl(u, 7), ear=(-10, -10), lid=.15); return q
    def run(t):
        u = t / T[1]; q = gait(b, t, T[1], D[1], L[1] * k0, lift[1] * k0, runoff or (.42, .60, .0, .16), .03 * k0, 95, 45, 60, push=30); f = sn(u + .05); q.update(hp=(0, 0, k0 * (-.01 + .045 * sn(u - .22))), hr=(5 * sn(u + .3), 0, 0), spine1=(-4 * f, 0, 0), spine2=(-4 * f, 0, 0), chest=(3 * f, 0, 0), neck1=(-14 + 7 * f + neck0, 0, 0), neck2=(-4, 0, 0), head=(4 + 4 * sn(u + .3), 0, 0), tail=[((26 if i == 0 else 6) + 8 * sn(u - .1 * i), 4 * sn(u)) for i in range(b.nt)], ear=(-40, -40), lid=.12); return q
    G = graze
    def gz(t): T_ = 6.; u = t / T_; q = dict(G); return add(q, neck2=(2.5 * sn(u * 6), 5 * sn(u), 0), head=(4 * sn(u * 6 + .2), 6 * sn(u), 3 * sn(u * 3)), hp=(.008 * k0 * sn(u), 0, 0), tail=[(0, tailf * (12 * sn(u * 2) if .2 < u < .7 else 0) * (.5 + .4 * i)) for i in range(b.nt)], ear=(-24 * bump(t, 2.3, .2), -26 * bump(t, 4.1, .2)), lid=(.35 + .6 * blink(t, (1.5, 4.4), .15)))
    return dict(idle=(7., idle, 0), walk=(T[0], walk, L[0] * k0 / (T[0] * D[0])), run=(T[1], run, L[1] * k0 / (T[1] * D[1])), graze=(6., gz, 0))
HGR = dict(hp=(0, -.02, -.02), hr=(-3, 0, 0), chest=(-8, 0, 0), neck1=(-62, 0, 0), neck2=(-22, 0, 0), head=(-18, 0, 0), fL=(.02, -.14, 0), fR=(-.02, .12, 0), fc=(-10, 14), lid=.3)
def horse_clips(b, s):
    C = hoof_clips(b, s, graze=HGR)
    def toss(t):
        q = C['idle'][1](0.); UP = dict(neck1=(18, 0, 0), neck2=(8, 0, 0), head=(16, 8, 0)); DN = dict(neck1=(-20, 0, 0), neck2=(-6, 0, 0), head=(-26, -8, 0)); q = mixp(q, keys([(0, {}), (.35, UP), (.62, DN), (.9, {**UP, 'head': (12, -10, 0)}), (1.2, DN), (1.6, {}), (4., {})], t), float(ss(0, .2, t) * ss(4., 3.7, t))); k = float(ss(1.7, 2., t) * ss(3.8, 3.4, t)); ph = (t - 1.9) * 1.5
        a = -.20 * k * sn(ph) - .08 * k; q['fL'] = V(0, a, k * (.05 + .12 * max(0, -math.cos(TAU * ph)))); q['fc'] = (k * (35 + 30 * -math.cos(TAU * ph)), 0); q['fp'] = (k * 35, 0); q['neck1'] = np.add(q.get('neck1', (0, 0, 0)), (-16 * k, 0, 0)); q['ear'] = (-30 * k, -30 * k); q['tail'] = [(4, 22 * sn(t * 1.3 - .12 * i) * (.5 + .4 * i)) for i in range(b.nt)]; return q
    C['toss'] = (4., toss, 0); return C


def saddle(b):
    """wooden pack saddle (ni-gura) with rice bales, girth and breast rope, on spine2"""
    import figures_tools as FT, figures_wear as W
    w = b.w; wd = FT.wood('6e4a2c'); ws = lambda P: H.one(P, 'spine2'); o = []
    for y in (-.22, .16): a = np.linspace(-1.15, 1.15, 30); X = np.stack([.30 * np.sin(a), 0 * a + y, 1.02 + .27 * np.cos(a) + .02], 1); G = np.stack([X + V(0, dy, 0) + np.stack([np.sin(a), 0 * a, np.cos(a)], 1) * dz for dy, dz in ((-.022, 0), (.022, 0), (.022, .055), (-.022, .055))], 1); o.append(gp(G, wd, ((12, 4), (7, 4), (4, 4)), 0, True, w=ws, isl='arch', caps=(True, True), crease=30, dens=.8))
    for s in (1, -1):
        for a in (.45, 1.0): p = V(s * .31 * math.sin(a), 0, 1.03 + .29 * math.cos(a)); o.append(tp(np.array([(p[0], y, p[2], .017) for y in np.linspace(-.27, .21, 5)]), 6, wd, 2, 0, ws, 'bar', caps=(True, True), step=2))
    pad = W.fab('6a5a48', '2c241c'); a = np.linspace(-1.32, 1.32, 40); y = np.linspace(-.26, .22, 24); G = np.stack([.272 * np.sin(a)[None] + 0 * y[:, None], y[:, None] + 0 * a[None], 1.0 + .285 * np.cos(a)[None] + 0 * y[:, None]], -1); G = H.project(b.f, G, .018); G[..., 0] += 0; o.append(gp(G, pad, ((5, 14), (3, 8), (2, 5)), 0, th=.012, w=w, isl='pad', dens=.5, out=lambda P: P * 0 + V(0, 0, 1.0)))
    st = W.strawp()
    for s in (1, -1):
        a_ = np.arange(26) / 26 * TAU; t = np.linspace(-1, 1, 22); rr = .150 * (1 - .10 * np.abs(t) ** 6) * (1 + .03 * np.sin(t * 14)); G = np.stack([s * .43 + rr[:, None] * np.cos(a_), t[:, None] * .30 - .03 + 0 * a_, 1.10 + rr[:, None] * np.sin(a_)], -1); k = gp(G, st, ((8, 12), (5, 8), (3, 5)), 0, True, w=ws, isl='bale', caps=(True, True), dens=.6, crease=60); o.append(k)
        for y in (-.20, -.03, .14): o.append(tp(np.array([(s * .43 + .157 * math.cos(q), y, 1.10 + .157 * math.sin(q), .009) for q in np.linspace(0, TAU, 13)]), 5, W.ropep('c0a066'), 1, 0, ws, 'brope'))
        o.append(tp(np.array([(s * .05, -.06, 1.355, .010), (s * .22, -.06, 1.31, .010), (s * .40, -.06, 1.265, .010)]), 5, W.ropep('c0a066'), 1, 0, ws, 'brope'))
    a = np.arange(40) / 40 * TAU; X = np.stack([.30 * np.cos(a), 0 * a - .16, 1.0 + .32 * np.sin(a)], 1); X = H.project(b.f, X, .010); X = np.r_[X, X[:1]]; o.append(tp(np.c_[X, np.full(41, .012), np.full(41, .012)], 5, W.ropep('8a6a3c'), 1, 0, w, 'girth'))
    X = spline([(.25, -.20, 1.12), (.23, -.46, 1.06), (.12, -.62, 1.02), (0, -.66, 1.01), (-.12, -.62, 1.02), (-.23, -.46, 1.06), (-.25, -.20, 1.12)], 25); X = H.project(b.f, X, .012); o.append(tp(np.c_[X, np.full(25, .011)], 5, W.ropep('9c2c22'), 1, 0, w, 'breast'))
    # halter and lead
    for P in ([(.062, -1.16, 1.40), (.035, -1.215, 1.445), (-.035, -1.215, 1.445), (-.062, -1.16, 1.40), (-.03, -1.12, 1.33), (.03, -1.12, 1.33), (.062, -1.16, 1.40)], [(.062, -1.16, 1.40), (.085, -.98, 1.60), (.065, -.88, 1.72), (-.065, -.88, 1.72), (-.085, -.98, 1.60), (-.062, -1.16, 1.40)]): X = H.project(b.f, spline(P, 22), .006); o.append(tp(np.c_[X, np.full(22, .008)], 4, W.ropep('9c2c22'), 1, 0, b.one('head'), 'halter'))
    return o
hoofed('horse', HS, [(.15, -.46, 1.0), (.155, -.38, .76), (.145, -.42, .42), (.14, -.415, .15), (.14, -.475, 0)], [(.15, .46, 1.03), (.17, .34, .76), (.145, .60, .49), (.145, .565, .16), (.145, .51, 0)], [(0, .70, 1.17), (0, .79, .98), (0, .80, .72), (0, .78, .44)], horse_pr, (-.33, .33, -1.34, .80, -.01, 1.80), .0125, dict(hips=.24, spine1=.25, spine2=.25, chest=.22, neck1=.17, neck2=.13, head=.10, tail=.06, fu=.10, fl=.055, fc=.045, ff=.045, hu=.13, hl=.065, hc=.05, hf=.045),
       ((.050, -.885, 1.735), (.068, -.900, 1.865), .036, (.6, -1, .1), '8a7060'), (V(.082, -1.005, 1.572), .021, (1, -.45, .12), '2a160c'), dict(chestnut=horse_coat('8a4a28', '5e2f1a', '5a2f1c'), bay=horse_coat('5a3620', '38200f', '15100e', 0.)), horse_clips, (1024, 1024), 1.7, 2.0, .34, dict(f=(.085, .068, .048, .031, .038, .040), h=(.12, .080, .052, .034, .040, .040), col='2a221e'), mid=-.2, nose=horse_nose, parts=horse_parts, extra=lambda b: dict(saddle=lambda: saddle(b)), xsize=dict(saddle=(512, 512)))


# ---- ox
OS = [V(0, .55, 1.14), V(0, .28, 1.14), V(0, -.03, 1.12), V(0, -.34, 1.14), V(0, -.52, 1.16), V(0, -.70, 1.19), V(0, -.87, 1.22), V(0, -1.27, .94)]
ox_pr = [('e', (0, .05, .92), (.30, .62, .33), None, .1), ('e', (0, -.38, .94), (.25, .30, .34), None, .12), ('e', (0, .50, .98), (.26, .29, .28), None, .12), ('e', (0, -.32, 1.21), (.10, .22, .13), None, .12), ('e', (.12, .62, 1.13), (.06, .08, .05), None, .08), lambda P, d: smin(d, chain(P * V(1.25, 1, 1).astype(F), [(0, -.45, 1.04, .24), (0, -.70, 1.12, .18), (0, -.86, 1.17, .14)]) * .88, .14), ('e', (0, -.62, .86), (.045, .22, .16), (15, 0, 0), .10), ('e', (.12, -.47, .84), (.105, .16, .22), None, .08), ('e', (.14, .46, .84), (.115, .20, .25), None, .08),
         ('c', [(0, -.90, 1.205, .115), (0, -1.08, 1.06, .088), (0, -1.22, .955, .072)], .06), ('e', (.045, -.97, 1.09), (.05, .11, .10), (35, 0, 0), .05), ('e', (0, -1.265, .945), (.082, .058, .066), (30, 0, 0), .04), ('c', [(0, -1.08, .99, .05), (0, -1.225, .895, .045)], .03), ('e', (0, -.92, 1.295), (.085, .06, .045), None, .05), ('e', (.075, -1.03, 1.17), (.022, .055, .02), (40, 0, 0), .03), ('-', (.045, -1.325, .965), (.013, .02, .012), (0, 0, 25), .01)]
def ox_coat(base, dark):
    def f(P, N): y, z = P[:, 1], P[:, 2]; c = mix(c_(base), c_(dark), np.clip(.4 + .6 * fbm(P, 3, 2) + .5 * ss(.8, .5, z), 0, 1)); c = mix(c, c_('6a5a4c'), .5 * ss(.3, .7, fbm(P, 9, 4)) * ss(.9, 1.2, z)); return mix(c, c_('8a7a6c'), .55 * ss(-1.17, -1.21, y) * ss(-1.285, -1.26, y) + 0 * z)
    return f
def ox_nose(P, N, c): x = np.abs(P[:, 0]); d = np.linalg.norm((np.stack([x, P[:, 1], P[:, 2]], 1) - V(.043, -1.312, .962)) / V(.014, .022, .014), axis=1); c = mix(c, c_('1a1514'), ss(-1.27, -1.29, P[:, 1])); m = np.abs(P[:, 2] - .905 - .2 * (P[:, 1] + 1.27)); return mix(mix(c, c_('080606'), ss(1.15, .8, d)), c_('0d0a09'), .8 * ss(.006, .002, m) * (P[:, 1] < -1.15))
def ox_parts(b, cn, col):
    o = []; bone = v2(lambda q: dict(col=np.clip(mix(c_('8e8070'), c_('1c1715'), ss(.45, .9, q.r)) * (1 + .25 * noise(np.c_[q.st[:, 0] * 200, q.st[:, 1] * 12, 0 * q.r], 1, 2) + .15 * np.sin(q.st[:, 1] * 190) * ss(.5, .2, q.r))[:, None], 0, 1), rough=.45)); X = spline([(.070, -.925, 1.305), (.150, -.945, 1.335), (.215, -.985, 1.395), (.225, -1.03, 1.475)], 24); k = tp(np.c_[X, np.interp(np.linspace(0, 1, 24), [0, .5, 1], [.034, .025, .003])], 9, bone, 3, 0, b.one('head'), 'horn', step=3, dens=.8); o += [k, k.mirror()]; r = np.random.default_rng(2); p = hairp('241a15', '3a2c22'); T_ = [b.J[f'tail{i}'][0] for i in (1, 2, 3)] + [b.J['tail3'][1]]; o.append(tp(np.c_[spline(T_, 12), np.interp(np.linspace(0, 1, 12), [0, .2, .8, 1], [.034, .022, .014, .012])], 7, coat(col, 170), 3, 0, b.w, 'otail', step=3))
    for i in range(12): a = i * 2.4; d = V(math.cos(a), math.sin(a), 0) * .018; o.append(ribbon([T_[3] + V(0, 0, .06), T_[3] + d + V(0, 0, 0), T_[3] + d * 1.6 + V(0, 0, -.09), T_[3] + d * .8 + V(0, 0, -.19)], .017, unit(d), p, b.w, 'otuft'))
    for i in range(16): x = (i - 7.5) * .011; o.append(ribbon([V(x, -.925, 1.335), V(x * 1.2, -.985, 1.335), V(x * 1.4 + r.uniform(-.01, .01), -1.02, 1.26), V(x * 1.5, -1.05, 1.20 - r.uniform(0, .05))], .013, V(x * 2, -1, .6), p, b.one('head'), 'otop'))
    return o
def ox_clips(b, s):
    C = hoof_clips(b, s, T=(1.5, .62), L=(.86, .95), D=(.66, .42), lift=(.07, .12), wander=.7, tailf=1.6, neck0=4, runoff=(.5, 0., 0., .5), graze=dict(hp=(0, 0, -.01), chest=(-6, 0, 0), neck1=(-40, 0, 0), neck2=(-24, 0, 0), head=(-20, 0, 0), fL=(.02, -.12, 0), fR=(-.02, .10, 0), fc=(-10, 12), lid=.3))
    def chew(t): T = 6.; u = t / T; q = C['idle'][1](0.); return add(q, head=(2 * sn(u * 9), 4 * sn(u) , 5 * sn(u * 9 + .25)), neck1=(1.5 * sn(u * 2), 6 * sn(u), 0), ear=(-26 * bump(t, 1.6, .2) - 26 * bump(t, 2.1, .2), -30 * bump(t, 4.2, .25)), tail=[(2, (24 * sn(t * .9) if 2.2 < t < 4.4222 else 0) * (.5 + .5 * i)) for i in range(b.nt)], lid=.35 + .6 * blink(t, (1.1, 3.6, 5.2), .2))
    C['chew'] = (6., chew, 0); return C


def cartp(): import figures_tools as FT; return FT.wood('7a5a3a'), FT.wood('57402a'), FT.steel('3c3a3a', .55, .7)
def yoke_harness(b):
    """neck yoke, collar rope and nose rope: goes with the ox, whichever cart"""
    import figures_wear as W; wd = cartp()[0]; X = np.array([(x, -.50, 1.345 - .10 * abs(x / .42) ** 1.6 + .02 * math.cos(x * 9), .036) for x in np.linspace(-.44, .44, 11)]); r = W.ropep('9a7a48'); w = b.one('chest'); o = [tp(X, 7, wd, 3, 0, w, 'yk', caps=(True, True), up=(0, 1, 0))]; Y = H.project(b.f, spline([(.27, -.50, 1.24), (.27, -.52, 1.0), (.15, -.60, .74), (0, -.62, .68), (-.15, -.60, .74), (-.27, -.52, 1.0), (-.27, -.50, 1.24)], 25), .014); o.append(tp(np.c_[Y, np.full(25, .013)], 5, r, 2, 0, b.w, 'ykr', step=2)); Z = H.project(b.f, spline([(.045, -1.325, .965), (.10, -1.24, 1.0), (.115, -1.05, 1.13), (.10, -.93, 1.27), (-.10, -.93, 1.27), (-.115, -1.05, 1.13), (-.10, -1.24, 1.0), (-.045, -1.325, .965)], 25), .007); o.append(tp(np.c_[Z, np.full(25, .008)], 4, W.ropep('9c2c22'), 1, 0, b.one('head'), 'ohalt')); return o
CARTW = .62                                                                    # wheel radius
def cart():
    """two-wheeled ox cart without wheels: axle at y 1.75 behind the ox, shafts up to the yoke; load of bales, a barrel and firewood"""
    import figures_wear as W, figures_tools as FT; a, d, ir = cartp(); o = []; ax = 1.95; z0 = .86; box = lambda x0, x1, y0, y1, z, h, p, isl, lv=2, dens=.6: gp(np.array([[(x, y, zz) for x, zz in ((x0, z), (x1, z), (x1, z + h), (x0, z + h))] for y in np.linspace(y0, y1, 6)], float), p, ((2, 4), (2, 4) if lv > 1 else None, (2, 4) if lv > 2 else None), 0, True, isl=isl, caps=(True, True), crease=20, dens=dens)
    for s in (1, -1): X = spline([(s * .42, 2.85, z0), (s * .42, 1.5, z0), (s * .41, .72, z0 + .03), (s * .40, .1, 1.02), (s * .39, -.50, 1.30)], 20); o.append(tp(np.c_[X, np.interp(np.linspace(0, 1, 20), [0, 1], [.042, .032])], 7, a, 3, 0, None, 'shaft', step=3, caps=(True, True)))
    for i in range(9): y = 1.12 + i * .20; o.append(box(-.52, .52, y, y + .185, z0 + .045, .028, a, f'pl{i % 3}', 1))
    o.append(box(-.52, .52, 1.12, 2.905, z0 + .040, .030, a, 'deck', 3)); o[-1].lods[0] = None if False else o[-1].lods[0]
    for y in (1.14, 2.86): o.append(box(-.55, .55, y, y + .06, z0 - .02, .06, d, 'beam', 2))
    for s in (1, -1):
        for y in (1.16, 1.72, 2.28, 2.84): o.append(tp(np.array([(s * .50, y, z0 + .05, .02), (s * .52, y, z0 + .25, .019), (s * .535, y, z0 + .43, .018)]), 6, d, 2, 0, None, 'post', caps=(True, True), step=1))
        for z in (.24, .40): o.append(tp(np.array([(s * (.505 + .06 * z), y, z0 + z + .02, .016) for y in np.linspace(1.10, 2.90, 5)]), 6, a, 3, 0, None, 'rail', caps=(True, True), step=2))
    o.append(tp(np.array([(x, ax, CARTW, .045) for x in np.linspace(-.86, .86, 5)]), 8, d, 3, 0, None, 'axle', caps=(True, True), step=2, up=(0, 0, 1)))
    for s in (1, -1): o.append(box(s * .42 - .035, s * .42 + .035, ax - .10, ax + .10, CARTW, z0 - CARTW, d, 'block', 2))
    st = W.strawp()
    def bale(c, ang, L=.40, R=.165):
        a_ = np.arange(26) / 26 * TAU; t = np.linspace(-1, 1, 22); rr = R * (1 - .10 * np.abs(t) ** 6) * (1 + .03 * np.sin(t * 14)); G = np.stack([t[:, None] * L + 0 * a_, rr[:, None] * np.cos(a_), rr[:, None] * np.sin(a_)], -1) @ rotm(0, 0, ang).T + np.array(c); o.append(gp(G, st, ((7, 12), (4, 8), (3, 5)), 0, True, isl='bale', caps=(True, True), dens=.6, crease=60)); [o.append(tp(np.c_[np.stack([np.full(13, x), (R + .006) * np.cos(np.linspace(0, TAU, 13)), (R + .006) * np.sin(np.linspace(0, TAU, 13))], 1) @ rotm(0, 0, ang).T + np.array(c), np.full(13, .009)], 5, W.ropep('c0a066'), 1, 0, None, 'brope')) for x in (-.26, 0, .26)]
    for i, (y, z) in enumerate(((1.36, 0), (1.70, 0), (2.04, 0), (1.53, .29), (1.87, .29))): bale((.01 * (-1) ** i, y, z0 + .245 + z), 2 * (-1) ** i)
    a_ = np.arange(34) / 34 * TAU; t = np.linspace(0, 1, 26); rr = .235 * (1 + .10 * np.sin(math.pi * t)); G = np.stack([-.22 + rr[:, None] * np.cos(a_), 2.55 + rr[:, None] * np.sin(a_), z0 + .075 + t[:, None] * .55 + 0 * a_], -1); hoop = lambda q: (bump(q.r, .14, .03) + bump(q.r, .30, .03) + bump(q.r, .82, .03)).clip(0, 1); wp = FT.wood('9a7448')
    @v2
    def bp(q): w = wp(q); c = w['col'] if isinstance(w, dict) else w; g = np.abs((q.c * 17) % 1 - .5) * 2; h = hoop(q); return dict(col=mix(c * (1 - .6 * ss(.9, 1., g))[:, None], c_('8a7340') * (1 + .2 * np.sin(q.c * 700))[:, None], h), h=.004 * h - .003 * ss(.9, 1, g), rough=.7)
    o.append(gp(G, bp, ((7, 14), (4, 9), (3, 6)), 0, True, isl='cask', caps=(True, True), dens=.7, crease=60)); r = np.random.default_rng(3)
    for i in range(9): x, z = .12 + (i % 4) * .095 + (i // 4) * .045, z0 + .12 + (i // 4) * .085; o.append(tp(np.array([(x + r.uniform(-.01, .01), y, z, .046) for y in np.linspace(2.28, 2.84, 3)]), 6, FT.wood('5a4634'), 2, 0, None, f'log{i % 2}', caps=(True, True), step=1))
    return o
def wheel():
    """spoked wheel, axle through the origin along x"""
    import figures_tools as FT; a, d, ir = cartp(); o = []; R = CARTW; n = 48; t = np.arange(n) / n * TAU
    def ring(r0, r1, w, p, isl, rc, dens=.7): G = np.stack([np.stack([np.full(n, x), r * np.cos(t), r * np.sin(t)], 1) for x, r in ((-w, r0), (w, r0), (w, r1), (-w, r1))], 1); return gp(np.concatenate([G, G[:1]]), p, rc, 0, True, isl=isl, crease=40, dens=dens, out=lambda P: P.mean(1, keepdims=True))
    o.append(ring(R - .105, R - .012, .036, a, 'felloe', ((25, 4), (17, 4), (11, 4)))); o.append(ring(R - .014, R, .032, ir, 'tyre', ((25, 4), (17, 4), None))); o.append(gp(np.stack([np.stack([np.full(24, x), r * np.cos(np.arange(24) / 24 * TAU), r * np.sin(np.arange(24) / 24 * TAU)], 1) for x, r in zip((-.14, -.135, -.05, .05, .135, .14), (.055, .065, .095, .095, .065, .055))]), d, ((6, 10), (4, 7), (3, 5)), 0, True, isl='hub', caps=(True, True), crease=50))
    for i in range(12): q = i / 12 * TAU; u = V(0, math.cos(q), math.sin(q)); o.append(tp(np.array([(*(u * r), w, w * 1.4) for r, w in ((.08, .022), (.3, .017), (R - .09, .020))]), 5, a, 3 if i % 2 == 0 else 2, 0, None, f'spoke{i % 3}', step=1, up=(1, 0, 0)))
    return o
hoofed('ox', OS, [(.17, -.46, .90), (.175, -.38, .68), (.165, -.42, .37), (.16, -.41, .14), (.16, -.465, 0)], [(.17, .52, .95), (.20, .40, .70), (.17, .66, .46), (.165, .625, .15), (.165, .57, 0)], [(0, .83, 1.14), (0, .88, .95), (0, .87, .72), (0, .86, .52)], ox_pr, (-.38, .38, -1.38, .90, -.01, 1.42), .0135, dict(hips=.27, spine1=.29, spine2=.29, chest=.26, neck1=.20, neck2=.17, head=.12, tail=.03, fu=.11, fl=.065, fc=.05, ff=.05, hu=.14, hl=.075, hc=.055, hf=.05),
       ((.100, -.900, 1.245), (.245, -.880, 1.215), .052, (.1, -1, -.1), '8a7060'), (V(.105, -1.055, 1.135), .022, (1, -.55, .12), '1c100a'), dict(black=ox_coat('2e2520', '15110f'), brown=ox_coat('6e4a30', '3c2618')), ox_clips, (1024, 1024), 1.45, 2.05, .36, dict(f=(.10, .078, .056, .040, .047, .046), h=(.13, .088, .058, .042, .049, .046), col='241d1a'), mid=-.2, nose=ox_nose, parts=ox_parts, extra=lambda b: dict(yoke=lambda: yoke_harness(b), cart=cart, wheel=wheel), xsize=dict(cart=(512, 512), wheel=(256, 256), yoke=(256, 256)), rigid=('cart', 'wheel'), cloven=True)


# ---- sika deer
DS = [V(0, .33, .80), V(0, .16, .795), V(0, -.03, .775), V(0, -.22, .785), V(0, -.32, .85), V(0, -.40, 1.00), V(0, -.445, 1.13), V(0, -.68, 1.05)]
deer_pr = [('e', (0, .05, .70), (.125, .34, .145), None, .06), ('e', (0, -.23, .71), (.112, .16, .165), (-10, 0, 0), .07), ('e', (0, .31, .735), (.118, .17, .135), None, .07), lambda P, d: smin(d, chain(P * V(1.2, 1, 1).astype(F), [(0, -.27, .78, .115), (0, -.37, .95, .074), (0, -.44, 1.10, .058)]) * .9, .08), ('e', (.055, -.27, .66), (.050, .08, .13), None, .05), ('e', (.062, .29, .63), (.055, .115, .15), (-10, 0, 0), .05), ('c', [(0, -.465, 1.135, .058), (0, -.565, 1.09, .040), (0, -.645, 1.058, .027)], .04), ('e', (0, -.47, 1.165), (.045, .055, .035), None, .03), ('e', (.022, -.50, 1.09), (.026, .06, .042), (20, 0, 0), .03), ('e', (0, -.665, 1.056), (.027, .026, .024), None, .015), ('c', [(0, -.55, 1.06, .024), (0, -.655, 1.032, .015)], .012), ('-', (.016, -.690, 1.062), (.006, .010, .005), None, .004)]
def deer_coat(P, N):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = fbm(P, 9, 3) * .03; c = mix(c_('7a6048'), c_('4c3a2c'), np.clip(ss(.78, .90, z + n) * .6 * (y > -.3) + .4 * fbm(P, 6, 2), 0, 1)); c = mix(c, c_('b8a48a'), ss(.60, .555, z + n) * (np.abs(y) < .28) * (z > .5)); c = mix(c, c_('5a4636'), ss(.42, .3, z)); sp = np.maximum(0, 1 - np.linalg.norm(((np.stack([y, z], 1) / .062 + .3 * noise(P, 9, 3)[:, None]) % 1 - .5) * 2.6, axis=1)); c = mix(c, c_('d8c8ac'), .36 * ss(.1, .5, sp) * (z > .68) * (y > -.22) * (y < .4)); c = mix(c, c_('f0ebe2'), ss(.455, .475, y - .15 * np.abs(z - .74) + .4 * n) * (z > .62) * (z < .86)); hd = y < -.43; c = np.where(hd[:, None], mix(mix(c_('86705a'), c_('5c4838'), ss(1.15, 1.18, z)), c_('d9cbb8'), ss(1.055, 1.035, z) * .8 + .6 * bump(np.hypot(x - .045, z - 1.118), .026, .006)), c); return c
def deer_nose(P, N, c): return mix(mix(c, c_('16110f'), ss(-.681, -.689, P[:, 1])), c_('201815'), .7 * ss(.003, .001, np.abs(P[:, 2] - 1.036 - .12 * (P[:, 1] + .66))) * (P[:, 1] < -.58))
def deer_parts(b, cn, col): t = [b.J['tail1'][0], b.J['tail2'][0], b.J['tail2'][1]]; w = v2(lambda q: dict(col=mix(c_('5c4838'), c_('f3eee6'), ss(-.2, .4, q.N[:, 1] * 0 - q.N[:, 1] * .2 + (q.P[:, 1] < .5) * .5 + ss(.4, .6, np.abs(q.c * 2 - 1)))) * (1 + .1 * noise(q.P, 200, 2))[:, None])); return [tp(np.c_[spline(t, 12), np.interp(np.linspace(0, 1, 12), [0, .4, 1], [.022, .032, .006]), np.interp(np.linspace(0, 1, 12), [0, .4, 1], [.014, .016, .004])], 8, w, 3, 0, b.w, 'dtail', step=3)]
def antlers(b):
    p = v2(lambda q: dict(col=np.clip(mix(c_('5a4632'), c_('cdbb9c'), ss(.6, 1., q.r)) * (1 + .3 * noise(np.c_[q.st[:, 0] * 260, q.st[:, 1] * 14, 0 * q.r], 1, 2))[:, None], 0, 1), rough=.6)); o = []; w = b.one('head')
    for X, r in (([(.026, -.455, 1.185), (.060, -.425, 1.28), (.115, -.38, 1.40), (.135, -.36, 1.53), (.105, -.38, 1.65)], .0135), ([(.048, -.438, 1.245), (.060, -.49, 1.275), (.066, -.525, 1.335)], .008), ([(.112, -.383, 1.395), (.135, -.44, 1.44), (.140, -.465, 1.50)], .008), ([(.135, -.36, 1.53), (.165, -.33, 1.58), (.170, -.33, 1.64)], .007)): S = spline(X, 13); k = tp(np.c_[S, np.interp(np.linspace(0, 1, 13), [0, .7, 1], [r, r * .7, .0015])], 7, p, 3, 0, w, 'antler', step=3); o += [k, k.mirror()]
    return o
def deer_clips(b, s):
    G = dict(hp=(0, 0, -.01), hr=(-3, 0, 0), chest=(-10, 0, 0), neck1=(-66, 0, 0), neck2=(-30, 0, 0), head=(-34, 0, 0), fL=(.01, -.07, 0), fR=(-.01, .06, 0), fc=(-10, 12), lid=.25); C = hoof_clips(b, s, T=(.95, .46), L=(.80, 1.25), D=(.62, .26), lift=(.12, .24), graze=G, runoff=(.46, .54, 0., .06), tailf=2.2)
    AL = dict(neck1=(14, 0, 0), neck2=(6, 0, 0), head=(4, 0, 0), ear=(16, 16), tail=[(60, 0), (20, 0)], lid=0.)
    def alert(t):
        q = keys([(0, G), (.9, G), (1.15, AL), (1.8, AL), (2.05, {**AL, 'head': (4, 34, 0), 'neck2': (6, 14, 0)}), (3., {**AL, 'head': (4, 34, 0), 'neck2': (6, 14, 0)}), (3.3, {**AL, 'head': (4, -26, 0), 'neck2': (6, -12, 0)}), (4., {**AL, 'head': (4, -26, 0), 'neck2': (6, -12, 0)}), (4.4, AL), (4.9, AL), (6., G)], t); k = bump(t, 4.62, .14) + bump(t, 2.5, .14); q = add(q, fL=(0, -.03 * k, .11 * k), fc=(55 * k, 0), fp=(40 * k, 0)); return q
    C['alert'] = (6., alert, 0)
    def bowd(t): q = keys([(0, {}), (.5, dict(neck1=(-34, 0, 0), neck2=(-12, 0, 0), head=(-52, 0, 0), ear=(-16, -16), lid=.6)), (.95, dict(neck1=(-34, 0, 0), neck2=(-12, 0, 0), head=(-52, 0, 0), ear=(-16, -16), lid=.6)), (1.5, dict(neck1=(4, 0, 0), head=(4, 0, 0))), (2.1, dict(neck1=(-30, 0, 0), neck2=(-10, 0, 0), head=(-46, 0, 0), lid=.6)), (3., {})], t); return q
    C['bow'] = (3., bowd, 0); return C
hoofed('deer', DS, [(.078, -.29, .66), (.084, -.225, .52), (.076, -.25, .29), (.074, -.245, .095), (.074, -.28, 0)], [(.075, .31, .71), (.092, .225, .53), (.078, .405, .345), (.076, .372, .105), (.076, .335, 0)], [(0, .475, .80), (0, .505, .745), (0, .510, .68)], deer_pr, (-.17, .17, -.72, .53, -.01, 1.25), .0078, dict(hips=.12, spine1=.12, spine2=.12, chest=.11, neck1=.08, neck2=.06, head=.05, tail=.02, fu=.05, fl=.03, fc=.022, ff=.022, hu=.065, hl=.036, hc=.024, hf=.022),
       ((.040, -.445, 1.170), (.125, -.425, 1.235), .034, (.25, -1, .1), 'cbb49c'), (V(.043, -.527, 1.120), .0135, (1, -.45, .12), '1a0f0a'), dict(sika=deer_coat), deer_clips, (1024, 512), 1.3, 1.35, .22, dict(f=(.048, .034, .021, .0145, .0180, .0190), h=(.060, .042, .023, .0160, .0190, .0190), col='1c1614'), mid=-.05, nose=deer_nose, parts=deer_parts, extra=lambda b: dict(antlers=lambda: antlers(b)), xsize=dict(antlers=(128, 256)), soft=.04, cloven=True)


# ================================================================ hare
RS = [V(0, .125, .155), V(0, .065, .185), V(0, .0, .185), V(0, -.055, .165), V(0, -.085, .180), V(0, -.105, .205), V(0, -.115, .225), V(0, -.205, .215)]
hare_b = Beast('hare', RS, QN, [(.028, -.075, .125), (.034, -.045, .085), (.030, -.070, .035), (.030, -.076, .012), (.030, -.098, 0)], [(.036, .120, .130), (.052, .040, .110), (.046, .140, .050), (.044, .115, .016), (.044, .055, 0)], [(0, .165, .150), (0, .195, .165)], dict(hips=.068, spine1=.066, spine2=.060, chest=.048, neck1=.035, neck2=.032, head=.032, tail=.02, fu=.012, fl=.010, fc=.010, ff=.010, hu=.018, hl=.006, hc=.012, hf=.012), ear=((.013, -.112, .252), (.030, -.045, .360)), eye=(V(.0265, -.150, .234),), soft=.014)
hare_pr = [('e', (0, .095, .135), (.062, .085, .078), None, .03), ('e', (0, .01, .145), (.052, .085, .062), None, .04), ('e', (0, -.055, .135), (.042, .055, .055), None, .04), ('c', [(0, -.07, .165, .040), (0, -.11, .215, .032)], .03), ('e', (.038, .085, .110), (.028, .062, .055), (-20, 0, 0), .025), ('c', [(.028, -.07, .125, .020), (.034, -.045, .085, .016), (.030, -.070, .035, .0105), (.030, -.078, .012, .010), (.030, -.098, .010, .011)], .015), ('c', [(.048, .05, .085, .024), (.046, .135, .045, .014), (.044, .115, .015, .0125), (.044, .045, .0125, .0140)], .015), ('e', (0, -.135, .225), (.031, .042, .034), (-8, 0, 0), .02), ('e', (0, -.180, .213), (.020, .026, .021), None, .02), ('e', (.012, -.190, .207), (.011, .013, .010), None, .010), ('e', (0, .185, .162), (.020, .022, .022), None, .01), eyes(V(.0265, -.150, .234), .0078, (1, -.35, .15))]
def hare_coat(base, dark, tip):
    def f(P, N): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; c = mix(c_(base), c_(dark), np.clip(.5 * fbm(P, 20, 3) + .5 * ss(.14, .21, z) * (y > -.09), 0, 1)); c = mix(c, c_('f7f3ec'), ss(.10, .075, z) * .7 + (y > .165) * .8); c = mix(c, c_(tip), ss(.335, .350, z + .02 * noise(P, 60, 2))); r = np.linalg.norm(np.stack([x, y, z], 1) - V(.0265, -.150, .234), axis=1); c = mix(c, c_('1a1310'), .8 * ss(.0115, .0088, r)); c = mix(c, np.clip(c * 1.2 + .05, 0, 1), bump(r, .0155, .0025) * .6); return mix(c, c_('c99a8c'), ss(.0085, .006, np.hypot(x * 1.1, z - .218)) * (y < -.197))
    return f
def hare_build(cn):
    co = dict(white=hare_coat('f0ece4', 'd6cdc0', '1c1614'), brown=hare_coat('9a7a56', '5c4530', '1c1614'))[cn]; b = hare_b; return [body(b, hare_pr, (-.09, .09, -.215, .215, -.005, .275), .0036, (3000, 800, 260), coat(co, 420, .13, h=.0005), keep=lambda P: .4 + .6 * ss(-.10, -.13, P[:, 1]))] + ear(b, (.013, -.112, .250), (.030, -.040, .362), .0165, (.75, -.7, -.3), lambda P, N: co(P, N), 'd8b3a2', cup=.5, th=.0025, pt=2.6) + eyeball(b, V(.0262, -.1495, .234), .0078, (1, -.35, .15), '4a2a14', lid=lambda P, N: co(P, N))
def hop(b, T, D, L, lift, low=0.):
    def f(t): u = t / T; q = gait(b, t, T, D, L, lift, (.52, .58, .0, .03), 0., 60, 30, 40, hl=1.2); k = sn(u + .02); q.update(hp=(0, 0, low + lift * .8 * max(0, sn(u - .30)) - .004), hr=(12 * sn(u + .30), 0, 0), spine1=(-12 * k, 0, 0), spine2=(-10 * k, 0, 0), chest=(8 * k, 0, 0), neck1=(4 * k, 0, 0), head=(3 * k, 0, 0), ear=(0, 0), lid=.1); return q
    return f
def hare_clips(b):
    UP = dict(hp=(0, .020, -.01), hr=(48, 0, 0), spine1=(14, 0, 0), spine2=(-4, 0, 0), chest=(-6, 0, 0), neck1=(-20, 0, 0), neck2=(-10, 0, 0), hc=(-14, -14), fL=(-.010, .012, .115), fR=(.010, .012, .115), fc=(30, 30), fp=(50, 50), lid=.05)
    def idle(t): T = 5.; u = t / T; br = sn(u * 12); return dict(hp=(0, 0, .0008 * br), spine2=(1.2 * br, 0, 0), head=(2 * sn(2 * u) + .8 * sn(u * 30), 16 * (ss(1., 1.2, t) - ss(2.4, 2.7, t)), 0), ear=(26 * bump(t, .9, .25) - 10 * sn(u), 22 * bump(t, 3.2, .3) + 10 * sn(u)), lid=max(.05, blink(t, (2., 4.3))))
    def wash(t):
        q = keys([(0, {}), (.45, UP), (1.5, {**UP, 'head': (4, 24, 0)}), (2., {**UP, 'head': (4, -20, 0)}), (2.4, {**UP, 'head': (-24, 0, 0), 'fL': (-.008, -.012, .175), 'fR': (.008, -.012, .175)}), (4.2, {**UP, 'head': (-24, 0, 0), 'fL': (-.008, -.012, .175), 'fR': (.008, -.012, .175)}), (4.6, UP), (5.2, {})], t); k = float(ss(2.3, 2.5, t) * ss(4.3, 4.1, t)); s = sn(t * 3); return add(q, fL=(0, .012 * k * s, .022 * k * s), fR=(0, .012 * k * s, .022 * k * s), head=(8 * k * s, 10 * k * sn(t * .75), 0), ear=(20 * k * max(0, s) + 8 * bump(t, 1.3, .2), 20 * k * max(0, s)))
    return dict(idle=(5., idle, 0), walk=(.55, hop(b, .55, .5, .16, .045), .16 / (.55 * .5)), run=(.30, hop(b, .30, .28, .26, .09), .26 / (.30 * .28)), wash=(5.2, wash, 0))
def furry(b, nm, n, L, w, flow=None, where=None, lift=.3, seed=2): locks(nm, b, n, (lambda P: np.full(len(P), L)) if np.isscalar(L) else L, w, flow or (lambda P, N: np.tile(V(0, 1., -.5), (len(P), 1))), where, lift, seed)
SPECIES['hare'] = Sp(hare_b, build=hare_build, coats=dict(white=0, brown=0), clips=hare_clips(hare_b), height=.36, span=.42, face=.10, ao=.07, after=lambda nm: furry(hare_b, nm, 520, .014, .0055, where=lambda P: (P[:, 1] > -.115) * (P[:, 2] > .03) * (P[:, 2] < .235)))


# ================================================================ snow monkey
MS = [V(0, .155, .37), V(0, .07, .395), V(0, -.03, .405), V(0, -.115, .41), V(0, -.175, .435), V(0, -.195, .460), V(0, -.205, .480), V(0, -.315, .490)]
mk_b = Beast('monkey', MS, QN, [(.072, -.145, .385), (.098, -.090, .240), (.085, -.140, .085), (.080, -.150, .028), (.080, -.205, 0)], [(.062, .145, .34), (.092, .060, .215), (.082, .150, .085), (.080, .140, .026), (.080, .055, 0)], [(0, .235, .375), (0, .285, .365), (0, .32, .34)], dict(hips=.085, spine1=.09, spine2=.09, chest=.085, neck1=.06, neck2=.055, head=.06, tail=.02, fu=.036, fl=.026, fc=.020, ff=.018, hu=.05, hl=.03, hc=.022, hf=.018), ear=((.062, -.215, .520), (.080, -.205, .535)), eye=(V(.0185, -.2905, .5210),), soft=.032)
ME = V(.0185, -.2905, .5210)
mk_pr = [('e', (0, .06, .335), (.090, .150, .095), None, .05), ('e', (0, -.075, .345), (.092, .095, .100), None, .06), ('e', (0, .145, .330), (.086, .075, .085), None, .05), ('c', [(0, -.13, .40, .072), (0, -.20, .475, .058)], .05), ('c', [(.072, -.145, .375, .046), (.098, -.090, .240, .032), (.085, -.140, .085, .023), (.080, -.150, .030, .0175)], .035), ('e', (.080, -.190, .013), (.020, .034, .0125), None, .012), ('c', [(.062, .145, .33, .062), (.092, .060, .215, .042), (.082, .150, .085, .024), (.080, .140, .026, .018)], .035), ('e', (.080, .090, .013), (.020, .046, .0125), None, .012),
         ('e', (0, -.215, .530), (.066, .066, .062), None, .03), ('e', (0, -.262, .503), (.040, .040, .042), None, .025), ('e', (0, -.300, .488), (.0235, .023, .021), None, .018), ('e', (0, -.278, .5365), (.036, .018, .010), None, .014), ('e', (0, -.312, .5035), (.010, .008, .0075), None, .008), ('e', (.033, -.262, .500), (.018, .02, .022), None, .02), lambda P, d: d + .0022 * bump(P[:, 2], .4845 - .12 * np.maximum(P[:, 0] - .008, 0), .0018) * (P[:, 1] < -.292) * (P[:, 0] < .023), eyes(ME, .0078, (.28, -1, .02), (1., .62))]
def mk_coat(P, N):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; c = mix(c_('8f7f6c'), c_('6a5c4e'), np.clip(.5 + .7 * fbm(P, 12, 3) + .3 * ss(.3, .45, z), 0, 1)); c = mix(c, c_('c4b7a4'), ss(.30, .26, z + .02 * noise(P, 20, 2)) * (np.abs(y) < .2) * (z > .22) * .7); fr = np.sqrt((x / .042) ** 2 + ((z - .508) / .046) ** 2); sk = mix(c_('b8483c'), c_('d47a66'), np.clip(.5 + noise(P, 60, 4) * .6 + .4 * ss(.50, .485, z), 0, 1)); sk = mix(sk, c_('7c2a26'), .5 * bump(z, .5365, .008) + .5 * bump(z, .5085, .003) * (x > .01) + .8 * ss(.0020, .0008, np.abs(z - .4845 + .12 * np.maximum(x - .008, 0))) * (y < -.292) * (x < .023)); sk = mix(sk, c_('4a1814'), ss(.0030, .0018, np.hypot(x - .0045, (z - .5005) * 1.3)) * (y < -.312)); c = mix(c, sk, ss(1.10, .95, fr + .06 * noise(P, 90, 5)) * (y < -.245)); hs = (z < .035) & (np.abs(x - .08) < .05); c = mix(c, c_('6a4038'), hs * ss(.036, .022, z)); return mix(c, c_('b04a3e'), .8 * ss(.205, .222, y) * (y < .245) * (z > .29) * (z < .35) * (x < .05))
def mk_build(cn): b = mk_b; return [body(b, mk_pr, (-.15, .15, -.335, .235, -.005, .605), .0056, (4000, 1000, 330), coat(mk_coat, 260, .2, h=.001), keep=lambda P: .4 + .6 * ss(-.24, -.27, P[:, 1]) + .2 * (P[:, 2] < .05))] + [k for s in (1,) for k in ball(b, (.064, -.212, .518), (.008, .013, .017), 'b0584a', 'head', 'mear', .8, mirror=True, mat=CL)] + eyeball(b, ME, .0078, (.28, -1, .02), '8a5420', lid=lambda P, N: mix(mk_coat(P, N), c_('c98a78'), .6)) + [tp(np.c_[spline([(0, .215, .372), (0, .265, .375), (0, .305, .350), (0, .322, .325)], 10), np.interp(np.linspace(0, 1, 10), [0, .5, 1], [.026, .024, .006])], 8, coat(mk_coat, 260, .2), 3, 0, b.w, 'mtail', step=3)]
def mk_clips(b):
    SIT = dict(hp=(0, .02, -.255), hr=(62, 0, 0), spine1=(-4, 0, 0), spine2=(-10, 0, 0), chest=(-10, 0, 0), neck1=(-22, 0, 0), neck2=(-10, 0, 0), hL=(.055, -.10, 0), hR=(-.055, -.10, 0), hc=(-20, -20), hk=(.9, -.6, .6), fL=(.018, .040, .125), fR=(-.018, .040, .125), fc=(-40, -40), fp=(-10, -10), fk=(.35, .9, -.3), tail=[(-30, 0), (0, 0)])
    def idle(t): T = 6.; u = t / T; lk = 26 * (ss(.8, 1.2, t) - ss(2.6, 3., t)) - 30 * (ss(3.8, 4.1, t) - ss(5.2, 5.6, t)); return add(SIT, spine2=(1.2 * sn(u * 4), 0, 0), chest=(0, .15 * lk, 0), head=(2 + 3 * sn(u * 2), lk, .15 * lk), lid=max(.05, blink(t, (.7, 2.5, 3.9, 5.)) - .0))
    def walk(t): T = .8; u = t / T; q = gait(b, t, T, .62, .30, .05, (.25, .75, 0, .5), .02, 30, 30, 35); q.update(hp=(.006 * sn(u), 0, .005 * sn(2 * u)), hr=(2, 5 * sn(u), 3 * sn(u)), spine2=(0, -5 * sn(u), 0), neck1=(2, 0, 0), head=(0 + 2 * sn(2 * u), 0, 0), tail=[(10, 6 * sn(u)), (0, 6 * sn(u))], lid=.08); return q
    def run(t): q = hop(b, .44, .34, .42, .09)(t); q['ear'] = (0, 0); return q
    SO = dict(SIT); SO.update(fL=(.035, .030, .150), fR=(-.035, .030, .150), fc=(-55, -55), lid=1.)
    def soak(t): T = 8.; u = t / T; br = sn(u * 3); q = add(SO, hp=(0, 0, .004 * br), spine2=(1.5 * br, 0, 0), head=(-6 + 4 * sn(u) - 16 * ss(3.6, 5.2, t) * ss(6.4, 5.5, t), 6 * sn(u), 8 * sn(u)), fL=(0, 0, .006 * sn(u * 3 + .2)), fR=(0, 0, .006 * sn(u * 3 + .4))); q['lid'] = 1. - .85 * (ss(5.6, 5.8, t) - ss(7., 7.4, t)); return q
    def groom(t): T = 4.; u = t / T; s = sn(u * 8); q = add(SIT, head=(-22 + 2 * s, 14, 6), neck1=(-6, 0, 0)); q['fL'] = V(-.03, -.09 + .012 * s, .25 + .010 * s); q['fR'] = V(.03, -.10 - .012 * s, .23 - .010 * s); q['fc'] = (-60, -60); q['lid'] = max(.35, blink(t, (1.2, 3.1))); return q
    return dict(idle=(6., idle, 0), walk=(.8, walk, .30 / (.8 * .62)), run=(.44, run, .42 / (.44 * .34)), soak=(8., soak, 0), groom=(4., groom, 0))
def mk_flow(P, N): d = np.tile(V(0, 1., -.55), (len(P), 1)); h = P[:, 1] < -.19; d[h] = V(0, .9, -.1); d[:, 0] += np.sign(P[:, 0]) * np.where(h, .9, .25); d[P[:, 2] < .27] = V(0, .3, -1); return d
SPECIES['monkey'] = Sp(mk_b, build=mk_build, coats=dict(snow=0), clips=mk_clips(mk_b), height=.62, span=.66, face=.15, after=lambda nm: furry(mk_b, nm, 1000, lambda P: np.where(P[:, 2] < .1, .012, .030 + .010 * bump(P[:, 1], -.19, .05)), .0095, mk_flow, lambda P: (P[:, 2] > .055) * (np.sqrt((P[:, 0] / .048) ** 2 + ((P[:, 2] - .508) / .052) ** 2) + 9 * (P[:, 1] > -.235) > 1.05), .3))


# ================================================================ birds
def feathers(col, s=.03, h=.0012, k=.22):
    """overlapping scales: rows along st, each with a pale or dark lip"""
    @v2
    def p(q):
        u, v = q.st[:, 0] / s, q.st[:, 1] / s; r = np.floor(v); a = (u + .5 * (r % 2)) % 1 - .5; b_ = v % 1; e = b_ + a * a * 1.6; m = ss(.0, .22, np.abs(((e) % 1))); sh = noise(np.c_[np.floor(u + .5 * (r % 2)), np.floor(v + a * a * 1.6), 0 * u], 1.7, 3); f = .5 + .5 * np.cos(a * 60); return dict(col=np.clip(col(q.P, q.N) * (1 + k * sh - k * (1 - m) + .05 * f)[:, None], 0, 1), h=h * m, rough=.8)
    return p
def bird(name, spine, names, hind, tail, r, prims, box, step, paint, eye, wing, plume, clips, coats, height, span, face, size=(512, 512), legr=(.012, .007), legc='3a3a36', toes=.05, web=False, tris=(3000, 800, 260), extra=None, xsize=None, beak=None, iris='c8861e', soft=.02, mid=0., keep=None, more=None, pupil='round', lidc=None, thighr=.03):
    """wing: 4 joints of the open left wing + parent bone; plume(b, coat) -> tail and folded wings ; the open wings are ribbons on wing1..3"""
    b = Beast(name, spine, names, None, hind, tail, r, eye=(eye[0],), wing=wing, soft=soft); e0, er, eo = eye
    hh = [np.array(p, float) for p in hind]; tr = thighr; thigh = [('c', [(*hh[0], tr), (*hh[1], tr * .72), (*(hh[1] * .45 + hh[2] * .55), legr[0] * 1.15)], tr * .5)]; box = (*box[:4], hh[2][2] * .9, box[5])
    def legs():
        J_ = [b.J[f'h{c}_L'][0] for c in 'ulcf'] + [b.J['hf_L'][1]]; sc = v2(lambda q: dict(col=np.clip(c_(legc) * (1 + .35 * np.sin(q.st[:, 1] * 900) * .4 + .2 * noise(q.P, 200, 2))[:, None], 0, 1), rough=.55)); o = []; X = np.array([J_[1] * .35 + J_[2] * .65, J_[2], J_[2] * .5 + J_[3] * .5, J_[3]]); k = tp(np.c_[X, [legr[0], legr[0] * .95, legr[1], legr[1] * 1.15]], 7, sc, 3, 0, b.w, 'tars', step=1); o += [k, k.mirror()]
        for i, a in enumerate((-32, 0, 32, 180)):
            d = B.RZ(a) @ V(0, -1, 0); L = toes * (1 if a != 180 else .5); X = np.array([J_[3] + V(0, 0, 0), J_[3] * V(1, 1, 0) + d * L * .4 + V(0, 0, legr[1] * 1.3), J_[3] * V(1, 1, 0) + d * L * .8 + V(0, 0, legr[1] * .9), J_[3] * V(1, 1, 0) + d * L + V(0, 0, .001)]); k = tp(np.c_[X, [legr[1] * 1.1, legr[1] * .9, legr[1] * .75, .0012]], 5, sc, 2, 0, b.one('hf_L'), f'toe{i}', step=1); o += [k, k.mirror()]
        if web: c = J_[3] * V(1, 1, 0); a = np.radians(np.linspace(-34, 34, 9)); G = np.stack([c + V(0, 0, .005) + np.stack([np.sin(a), -np.cos(a), 0 * a], 1) * toes * t * (.86 + .12 * np.cos(a * 5.3))[:, None] for t in np.linspace(.05, 1, 5)]); k = gp(G, sc, ((3, 5), (2, 3), None), 0, w=b.one('hf_L'), out=c - V(0, 0, 1), isl='web', dens=1.); o += [k, k.mirror()]
        return o
    def openw(co):
        q = [np.array(p) for p in wing[:4]]; o = []; n = wing[5]; S = spline(q, 40); le = np.linspace(0, 1, 40); col = wing[7](co)
        for i in range(n):
            t = i / (n - 1); k = min(39, int(t * 39)); p = S[k]; fan = np.interp(t, [0, .55, .8, 1], [0, 8, 34, 74]); d = B.RZ(-fan * -1) @ V(0, 1, 0); d = V(math.sin(math.radians(fan)), math.cos(math.radians(fan)), 0); L = wing[6][0] * np.interp(t, [0, .5, .8, 1], [.62, .72, 1., .92]); w = wing[6][1] * (1.15 if t < .6 else 1.); X = np.array([p + V(0, -.01, .0025 * (i % 2)), p + d * L * .5 + V(0, 0, -.01 * L), p + d * L * .85 + V(0, 0, -.02 * L), p + d * L + V(0, 0, -.045 * L)]); bn = 'wing1_L' if t < .33 else 'wing2_L' if t < .62 else 'wing3_L'
            def f(q, i=i, t=t): s = np.abs(q.c * 2 - 1); return dict(col=np.clip(col(t, q.r)[None] * np.ones((len(q.r), 1)) if np.ndim(col(t, q.r)) == 1 else col(t, q.r), 0, 1) * (1 + .12 * np.sin((q.c * 40 + q.r * 30)) - .25 * ss(.10, .03, s) - .2 * ss(.85, 1., s))[:, None], h=.0006 * ss(.1, .02, s), rough=.8)
            X = spline(X, 12); w_ = w * np.interp(np.linspace(0, 1, 12), [0, .2, .8, .95, 1], [.5, .9, 1., .8, .3]); sd = unit(np.cross(V(0, 0, 1), d)); u = np.linspace(-1, 1, 5); G = X[:, None] + sd * (w_[:, None] * u)[..., None] + V(0, 0, 1) * (w * .12 * (1 - u ** 2))[None, :, None]; k = gp(G, v2(f), ((4, 3), (3, 2) , (2, 2) if i % 2 == 0 else None), 0, w=b.one(bn), out=X.mean(0) - V(0, 0, 1), isl=f'pr{i}', dens=.55, occ=False); o += [k, k.mirror()]
        a = np.arange(16) / 16 * TAU; R = np.interp(le, [0, .3, .7, 1], [1.3, 1., .7, .3]) * wing[8]; G = S[:, None] + np.stack([0 * a, .8 * np.cos(a) + .25, .35 * np.sin(a)], 1)[None] * R[:, None, None]; cv = feathers(lambda P, N: np.broadcast_to(col(.2, np.full(len(P), .2)), (len(P), 3)), s=.018); k = gp(G, cv, ((9, 7), (6, 5), (4, 4)), 0, True, w=lambda P: H.ladder(P, P[:, 0], ['wing1_L', 'wing2_L', 'wing3_L'], [q[1][0], q[2][0]], [.02, .02]), isl='warm', dens=.7, caps=(False, True), occ=False); return o + [k, k.mirror()]
    def build(cn):
        co = coats[cn]; o = [body(b, prims + thigh + [eyes(e0, er, eo)], box, step, tris, paint(co), keep=keep or (lambda P: .4 + .6 * ss(spine[-2][2] - .03, spine[-2][2], P[:, 2])))] + legs() + openw(co) + plume(b, co) + eyeball(b, np.array(e0), er, eo, iris, pupil, lid=lidc(co) if lidc else (lambda P, N: np.broadcast_to(c_('b8aca0'), (len(P), 3)))); return o + (beak(b, co) if beak else [])
    s = SPECIES[name] = Sp(b, build=build, coats=coats, size=size, height=height, span=span, face=face, mid=mid, extra=extra(b) if extra else {}); s.xsize = xsize or {}; s.clips = clips(b); return s
def beakp(col, tip='1a1512'): return v2(lambda q: dict(col=np.clip(mix(c_(col), c_(tip), ss(.75, 1., q.r)) * (1 + .12 * noise(q.P, 300, 2))[:, None] * (1 - .5 * bump(q.c, .0, .03) - .0)[:, None], 0, 1), rough=.35))
def cone(b, X, col, isl='beak', n=8, up=(0, 0, 1), bone='head'): return tp(np.asarray(X, float), n, beakp(*col), 3, 0, b.one(bone), isl, step=1, up=up, caps=(False, True))
def feather(b, X, w, N, colf, wf, isl, rc=((4, 3), (3, 2), (2, 2)), cur=.12, dens=.6):
    X = spline(np.asarray(X, float), 12); T = unit(np.gradient(X, axis=0)); N = np.broadcast_to(np.asarray(N, float), X.shape); S = unit(np.cross(T, N)); N = np.cross(S, T); u = np.linspace(-1, 1, 5); w_ = w * np.interp(np.linspace(0, 1, 12), [0, .2, .75, .94, 1], [.45, .9, 1., .75, .25]); G = X[:, None] + S[:, None] * (w_[:, None] * u)[..., None] + N[:, None] * (w * cur * 2 * (1 - u ** 2))[None, :, None]
    @v2
    def p(q): s = np.abs(q.c * 2 - 1); c = colf(q.r); c = c[None] * np.ones((len(q.r), 1)) if np.ndim(c) == 1 else c; return dict(col=np.clip(c * (1 + .10 * np.sin(q.c * 44 + q.r * 26) - .22 * ss(.10, .03, s) - .25 * ss(.85, 1., s))[:, None], 0, 1), h=.0006 * ss(.1, .02, s), rough=.75)
    return gp(G, p, rc, 0, w=wf, out=X.mean(0) - N.mean(0), isl=isl, dens=dens, occ=False)
def flap(t, f, a, o=0.): s = sn(t * f + o); c = sn(t * f + o - .16); return dict(open=1., flap=(a * s, a * .55 * c, a * .5 * c), sweep=(6 + 6 * s, 4 - 8 * min(c, 0), 6 - 14 * min(c, 0)))


# ---- hen and cock
HB = ['hips', 'chest', 'neck1', 'neck2', 'head']
hen_sp = [V(0, .06, .225), V(0, -.03, .235), V(0, -.085, .275), V(0, -.100, .330), V(0, -.105, .365), V(0, -.165, .365)]
hen_pr = [('e', (0, .015, .215), (.074, .118, .080), (-10, 0, 0), .03), ('e', (0, -.055, .225), (.062, .065, .070), None, .04), ('c', [(0, .09, .255, .050), (0, .15, .300, .022)], .05), ('c', [(0, -.06, .26, .052), (0, -.095, .33, .030), (0, -.105, .365, .0225)], .04), ('e', (0, -.115, .372), (.0215, .027, .0225), None, .01), ('e', (.035, .03, .165), (.028, .042, .045), None, .03)]
def hen_coat(cn):
    B_ = dict(brown=('8a4e28', '4e2a17', 'c07a3c', '2a1a12'), white=('ece6da', 'cfc5b4', 'f5f0e6', 'd8cebe'), speckled=('4a4643', '2a2726', 'c9c3b8', '1c1a1a'), cock=('9a3c18', '3c1a10', 'd98a2c', '12201c'))[cn]
    def f(P, N): y, z = P[:, 1], P[:, 2]; c = mix(c_(B_[0]), c_(B_[1]), np.clip(.4 + .5 * fbm(P, 14, 2) + .5 * ss(.05, .15, y), 0, 1)); c = mix(c, c_(B_[2]), ss(.27, .31, z) * (y < 0) * .8); c = mix(c, c_(B_[3]), ss(.21, .15, z) * .5) if cn != 'speckled' else mix(c, c_(B_[2]), .8 * ss(.25, .4, np.sin((y + z) * 420) * noise(P, 90, 3))); x = np.abs(P[:, 0]); return mix(c, c_('b8241c'), ss(.023, .018, np.hypot(y + .125, z - .366)) * (z < .385))
    f.k = B_; f.cn = cn; return f
def hen_plume(b, co):
    o = []; t = b.w; K_ = 1.
    for i in range(9): a = (i - 4) / 4; X = [V(.012 * a, .12, .285), V(.035 * a, .17, .335 - .02 * abs(a)), V(.055 * a, .205, .375 - .045 * abs(a)), V(.062 * a, .222, .402 - .07 * abs(a))]; o.append(feather(b, X, .018, unit(V(a * 1.2, -.6, .6)), lambda r: mix(c_(co.k[1]), c_(co.k[3]), r), t, 'ht' + 'ab'[i % 2]))
    def wingf(q): c = co(q.P, q.N); return c * (1 - .25 * ss(.5, 1., q.r))[:, None]
    for i in range(7): z = .275 - i * .017; X = np.array([(.052, -.045 + i * .006, z), (.078, .01, z - .012), (.078, .06, z - .012 + .004 * i), (.052, .115 - i * .006, z + .006 * i - .004)]); X[:, 0] = X[:, 0] * (1 - .02 * i) + .004; k = feather(b, X, .0165, V(1, .05, .35), lambda r, i=i: mix(c_(co.k[2] if i < 2 else co.k[0]), c_(co.k[1]), r), b.one('fold_L'), 'hw' + 'abc'[i % 3], ((5, 3), (3, 2), (2, 2) if i in (1, 4) else None)); o += [k, k.mirror()]
    red = v2(lambda q: dict(col=np.clip(c_('b51f18') * (1 + .25 * noise(q.P, 160, 2))[:, None], 0, 1), rough=.55)); y = np.linspace(-.150, -.085, 22); hh = K_ * (.010 + .013 * np.abs(np.sin((y + .15) / .065 * math.pi * 3.5))) * np.sin(np.linspace(.35, 2.9, 22)); G = np.array([[(0 + .0012, a, .385 + h * s) for a, h in zip(y, hh)] for s in np.linspace(0, 1, 5)]); o += [gp(G, red, ((3, 14), (2, 9), (2, 5)), 0, th=.0035, hem=None, w=b.one('head'), out=V(-1, -.12, .39), isl='comb', dens=1.4)]; k = ball(b, (.010, -.138, .335 - .008 * (K_ - 1)), (.005, .009, .016 * K_), red, 'head', 'wattle', mirror=True, mat=CL); return o + k
def cocktail(b):
    """what makes a cock of a hen: sickle feathers and a big comb (use with the coat `cock`)"""
    o = []; t = b.w; red = v2(lambda q: dict(col=np.clip(c_('b51f18') * (1 + .25 * noise(q.P, 160, 2))[:, None], 0, 1), rough=.55))
    for i in range(12): a = (i - 5.5) / 5.5; k = (1 - .25 * abs(a)) * (.72 + .28 * abs(math.sin(i * 2.4))); X = [V(.012 * a, .11, .28), V(.03 * a, .165, .36 * k + .06), V(.055 * a, .25, .40 * k + .04), V(.08 * a, .315, .31 * k), V(.085 * a, .325, .22 * k + .01)]; o.append(feather(b, X, .013, unit(V(a * 1.5, .3, .8)), lambda r: mix(c_('10221c'), c_('1c4a3c'), np.sin(np.asarray(r) * 9) * .5 + .5), t, 'hs' + 'ab'[i % 2], ((6, 3), (4, 2), (3, 2) if i % 3 == 0 else None)))
    y = np.linspace(-.158, -.078, 22); hh = 1.7 * (.012 + .013 * np.abs(np.sin((y + .15) / .065 * math.pi * 3.5))) * np.sin(np.linspace(.35, 2.9, 22)); G = np.array([[(.0022, a, .385 + h * s) for a, h in zip(y, hh)] for s in np.linspace(0, 1, 5)]); o.append(gp(G, red, ((3, 14), (2, 9), (2, 5)), 0, th=.0045, hem=None, w=b.one('head'), out=V(-1, -.12, .39), isl='comb', dens=1.)); return o + ball(b, (.011, -.140, .326), (.006, .010, .024), red, 'head', 'wattle', mirror=True, mat=CL)
def hen_beak(b, co): return [cone(b, [(0, -.132, .371, .0095, .0085), (0, -.150, .369, .0065, .006), (0, -.165, .362, .0012, .0012)], ('b8893c', '6a4a20'))]
def fowl_clips(b, h=.4, T=(.62, .30), L=(.13, .24), D=(.6, .42), peck=None, hdbob=.022, gest='peck', low=0.):
    def bob(u, a): p = (u * 2) % 1; k = (p / .7 if p < .7 else 1 - (p - .7) / .3); return a * (k - .5)
    def idle(t): T_ = 5.; u = t / T_; lk = [0, 24, 24, -30, -30, 8, 0][int(u * 6)] ; nx = [0, 24, 24, -30, -30, 8, 0][int(u * 6) + 1 if u < 1 else 6]; k = float(ss(.82, 1., (u * 6) % 1)) if u < 1 else 0; y = lk + (nx - lk) * k if u < 1 else 0; return dict(hp=(0, 0, .0012 * sn(u * 5)), chest=(1.2 * sn(u * 5), 0, 0), head=(4 * sn(u * 2), y, .3 * y), neck2=(0, .2 * y, 0), tail=[(3 * sn(u * 2), 8 * bump(t, 3., .2))] * b.nt, lid=max(.02, blink(t, (.9, 2.3, 4.), .06)))
    def walk(t): u = t / T[0]; q = gait(b, t, T[0], D[0], L[0], .035 * h / .4, (0, 0, 0, .5), .02 * h / .4, 0, 30, 45, push=30); a = bob(u, 1.); q.update(hp=(.008 * sn(u + .25), 0, .004 * sn(2 * u)), hr=(0, 5 * sn(u), 4 * sn(u + .25)), neck1=(26 * a * hdbob / .022, 0, 0), neck2=(-20 * a * hdbob / .022, 0, 0), tail=[(2 * sn(2 * u), 0)] * b.nt); return q
    def run(t): u = t / T[1]; q = gait(b, t, T[1], D[1], L[1], .055 * h / .4, (0, 0, 0, .5), .025 * h / .4, 0, 30, 55, push=35); q.update(hp=(.010 * sn(u + .25), 0, .008 * sn(2 * u)), hr=(-10, 0, 6 * sn(u + .25)), neck1=(-16, 0, 0), neck2=(4 * sn(2 * u), 0, 0), head=(0, 0, 0), tail=[(12, 0)] * b.nt); return q
    return dict(idle=(5., idle, 0), walk=(T[0], walk, L[0] / (T[0] * D[0])), run=(T[1], run, L[1] / (T[1] * D[1])))
def hen_clips(b):
    C = fowl_clips(b); DN = dict(hp=(0, 0, -.012), hr=(-30, 0, 0), chest=(-16, 0, 0), neck1=(-52, 0, 0), neck2=(-34, 0, 0), head=(-56, 0, 0), tail=[(12, 0)] * b.nt); UPP = {**DN, 'neck1': (-40, 0, 0), 'neck2': (-22, 0, 0)}
    def peck(t): q = keys([(0, {}), (.3, UPP), (.42, DN), (.54, UPP), (.68, DN), (.8, UPP), (1.3, {**UPP, 'head': (-40, 24, 0)}), (1.42, {**DN, 'head': (-54, 12, 0)}), (1.55, UPP), (2.0, UPP), (2.12, DN), (2.3, UPP), (2.7, {})], t); return q
    def scratch(t): q = keys([(0, {}), (.3, dict(hr=(-14, 0, 0), neck1=(10, 0, 0))), (1.7, dict(hr=(-14, 0, 0), neck1=(10, 0, 0))), (2., {})], t); k = float(ss(.25, .4, t) * ss(1.75, 1.6, t)); s = (t - .3) / .35; a = sn(s); m = 'hL' if t < 1. else 'hR'; q[m] = V(0, k * (.03 + .06 * a), k * .03 * max(0, math.cos(TAU * s))); q['hc'] = (0, 0); return q
    def flp(t): k = float(ss(0, .25, t) * ss(1.5, 1.25, t)); q = dict(hp=(0, 0, .012 * k), hr=(26 * k, 0, 0), neck1=(12 * k, 0, 0), head=(4 * k, 0, 0)); q.update(flap(t, 5, 42) if .12 < t < 1.38 else dict(open=0., flap=(0, 0, 0), sweep=(0, 0, 0))); return q
    C.update(peck=(2.7, peck, 0), scratch=(2., scratch, 0), flap=(1.5, flp, 0)); return C
hen_wing = [(.055, -.05, .265), (.12, -.06, .275), (.185, -.045, .275), (.245, -.02, .272), 'chest', 13, (.135, .017), lambda co: (lambda t, r: mix(c_(co.k[0]), c_(co.k[1]), np.asarray(r))), .022]
bird('hen', hen_sp, HB, [(.036, .02, .175), (.045, -.012, .125), (.036, .024, .075), (.036, .016, .010), (.036, -.03, 0)], [(0, .10, .27), (0, .20, .35)], dict(hips=.075, chest=.07, neck1=.04, neck2=.026, head=.022, tail=.03, hu=.03, hl=.022, hc=.008, hf=.008, fold=.0), hen_pr, (-.10, .10, -.155, .185, .09, .405), .0040, lambda co: feathers(co, .017), (V(.0170, -.126, .378), .0046, (1, -.35, .05)), hen_wing, hen_plume, hen_clips, dict(brown=hen_coat('brown'), white=hen_coat('white'), speckled=hen_coat('speckled'), cock=hen_coat('cock')), .42, .46, .09, legr=(.0085, .0055), legc='b8923c', toes=.045, beak=hen_beak, tris=(2200, 650, 220), soft=.018, extra=lambda b: dict(cock=lambda: cocktail(b)), xsize=dict(cock=(256, 256)))


# ---- red-crowned crane
CB = ['hips', 'chest', 'neck1', 'neck2', 'neck3', 'head']
cr_sp = [V(0, .10, .80), V(0, -.09, .83), V(0, -.205, .87), V(0, -.275, 1.00), V(0, -.270, 1.15), V(0, -.265, 1.29), V(0, -.40, 1.29)]
cr_pr = [('e', (0, .03, .795), (.115, .245, .128), (-8, 0, 0), .05), ('e', (0, -.115, .810), (.085, .11, .095), None, .06), ('c', [(0, .18, .78, .07), (0, .30, .735, .03)], .06), ('c', [(0, -.16, .84, .068), (0, -.245, .92, .038), (0, -.283, 1.01, .027), (0, -.272, 1.15, .0225), (0, -.262, 1.27, .0225)], .05), ('e', (0, -.285, 1.300), (.0265, .044, .0275), None, .02), ('e', (.045, .02, .725), (.036, .055, .06), None, .04)]
def cr_coat(P, N):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = .02 * noise(P, 20, 3); c = mix(c_('f1eee8'), c_('d9d6d0'), np.clip(.5 + fbm(P, 8, 2), 0, 1) * .5); fr = np.where(y < -.262, ss(.93, .97, z + n), ss(1.0, 1.05, z + n) * ss(1.262, 1.245, z + n)); c = mix(c, c_('1a1a1d'), fr * (y < -.17)); c = mix(c, c_('f1eee8'), ss(1.262, 1.275, z + n * .3) * (y > -.292)); return mix(c, c_('b01e1a'), ss(1.306, 1.312, z) * (y < -.272) * (y > -.325))
cr_coat.k = None
def cr_plume(b, co):
    o = []
    for i in range(12): a = (i - 5.5) / 5.5; X = [V(.045 * a, .17, .865 - .03 * a * a), V(.075 * a, .27, .855 - .05 * a * a), V(.085 * a, .36, .765 - .05 * a * a), V(.075 * a, .41, .64 + .03 * abs(a))]; k = feather(b, X, .026, unit(V(a * 1.4, .4, .9)), lambda r: mix(c_('26262a'), c_('121215'), r), lambda P, a=a: H.one(P, 'fold_L') * .5 + H.one(P, 'fold_R') * .5, 'cb' + 'ab'[i % 2], ((6, 3), (4, 2), (3, 2) if i % 3 == 0 else None)); o.append(k)
    for i in range(7): a = (i - 3) / 3; o.append(feather(b, [V(.02 * a, .24, .775), V(.04 * a, .31, .745), V(.055 * a, .38, .705)], .024, unit(V(a * .8, .3, 1)), lambda r: c_('ece8e1')[0], b.w, 'ct'))
    for i in range(8): z = .895 - i * .021; X = np.array([(.062, -.13 + i * .008, z), (.106, -.02, z - .015), (.110, .10, z - .012 + .004 * i), (.075, .24 - i * .012, z + .005 * i)]); k = feather(b, X, .025, V(1, .05, .4), lambda r, i=i: mix(c_('f3f0ea'), c_('e2ded6'), r), b.one('fold_L'), 'cw' + 'ab'[i % 2], ((5, 3), (3, 2), (2, 2) if i in (1, 5) else None)); o += [k, k.mirror()]
    return o
def cr_beak(b, co): return [cone(b, [(0, -.315, 1.297, .0125, .0125), (0, -.36, 1.292, .0090, .0085), (0, -.425, 1.283, .0055, .005), (0, -.475, 1.273, .0010, .0010)], ('8a8a6a', '5a5a48'), n=7)]
def cr_clips(b):
    C = fowl_clips(b, 1.2, (1.25, .62), (.55, .85), (.6, .45), hdbob=.012); w0 = C['walk'][1]
    def feed(t): T = 6.; D = dict(hp=(0, 0, -.02), hr=(-34, 0, 0), chest=(-26, 0, 0), neck1=(-62, 0, 0), neck2=(-26, 0, 0), neck3=(10, 0, 0), head=(-62, 0, 0), tail=[(20, 0)] * b.nt); q = keys([(0, {}), (1.1, {**D, 'neck1': (-50, 0, 0)}), (1.35, D), (1.6, {**D, 'neck1': (-52, 0, 0), 'head': (-50, 10, 0)}), (1.9, D), (2.6, {**D, 'neck1': (-48, 14, 0)}), (2.9, {**D, 'neck1': (-62, 12, 0)}), (3.4, {**D, 'neck1': (-50, 0, 0)}), (4.4, dict(neck1=(4, 0, 0), head=(12, 0, 0))), (6., {})], t); return q
    def dance(t):
        T = 6.4; UP = dict(hp=(0, 0, .02), hr=(24, 0, 0), chest=(6, 0, 0), neck1=(22, 0, 0), neck2=(4, 0, 0), head=(52, 0, 0)); BW = dict(hp=(0, .02, -.10), hr=(-22, 0, 0), chest=(-10, 0, 0), neck1=(-22, 0, 0), neck2=(-20, 0, 0), neck3=(-20, 0, 0), head=(-30, 0, 0)); J_ = {**UP, 'hp': (0, 0, .42), 'hL': (0, .06, .36), 'hR': (0, -.04, .40), 'hc': (30, 10), 'hpk': 0}; J_.pop('hpk'); CR = dict(hp=(0, .02, -.13), hr=(-6, 0, 0), neck1=(-10, 0, 0))
        q = keys([(0, {}), (.6, BW), (1.05, UP), (1.5, BW), (1.9, CR), (2.25, J_), (2.65, CR), (3.0, UP), (3.5, CR), (3.85, {**J_, 'hL': (0, -.04, .40), 'hR': (0, .06, .36)}), (4.25, CR), (4.9, {**UP, 'head': (60, 0, 0)}), (5.7, {**UP, 'head': (60, 0, 0)}), (6.4, {})], t); f = .8 if t < 1.7 else 1.7 if t < 4.4 else .7
        if .25 < t < 6.05: s = sn(t * f); q.update(open=1., flap=(24 + 34 * s, 10 + 20 * sn(t * f - .16), 6 + 18 * sn(t * f - .2)), sweep=(4, 6, 8))
        else: q.update(open=0., flap=(0, 0, 0), sweep=(0, 0, 0))
        return q
    def fly(t): T = 1.0; u = t / T; q = flap(u, 1, 34); q.update(hp=(0, 0, -.02 * sn(u)), hr=(2, 0, 0), chest=(-4, 0, 0), neck1=(-52, 0, 0), neck2=(-26, 0, 0), neck3=(-6, 0, 0), head=(4, 0, 0), hL=(-.02, .62, .62), hR=(.02, .62, .62), hc=(-98, -98), hp_=0, tail=[(4, 0)] * b.nt); q['hp'] = (0, 0, -.02 * sn(u)); return q
    def sleep(t): T = 6.; u = t / T; return dict(hp=(-.035, 0, .004 * sn(u * 2)), hr=(2, 0, 3), neck1=(16, 0, 0), neck2=(40, 26, 0), neck3=(36, 60, 0), head=(-20, 150, 0), level=.9, hR=(.02, .02, .30), hc=(0, 55), lid=1.)
    C.update(feed=(6., feed, 0), dance=(6.4, dance, 0), fly=(1., fly, 9.), sleep=(6., sleep, 0)); return C
def cr_wc(co):
    def f(t, r): r = np.asarray(r, float); return c_('1b1b1f') * np.ones((np.size(r), 1)) if t < .58 else c_('f1eee8') * (1 - .1 * np.reshape(r, (-1, 1)))
    return f
bird('crane', cr_sp, CB, [(.050, .03, .715), (.062, -.045, .625), (.048, .045, .365), (.046, .015, .022), (.046, -.075, 0)], [(0, .22, .77), (0, .38, .70)], dict(hips=.11, chest=.09, neck1=.045, neck2=.027, neck3=.023, head=.027, tail=.05, hu=.04, hl=.022, hc=.012, hf=.012), cr_pr, (-.13, .13, -.345, .335, .64, 1.345), .0062, lambda co: feathers(co, .030, .0010, .10), (V(.0215, -.305, 1.303), .0062, (1, -.35, .02)), [(.085, -.11, .87), (.36, -.15, .90), (.68, -.08, .90), (.95, 0., .895), 'chest', 22, (.42, .034), cr_wc, .055], cr_plume, cr_clips, dict(crane=cr_coat), 1.35, 1.45, .17, legr=(.0125, .0085), legc='2e2d2c', toes=.10, thighr=.036, beak=cr_beak, tris=(3400, 850, 280), soft=.03, iris='5a2a14')


# ---- ducks
DB = ['hips', 'chest', 'neck1', 'neck2', 'head']
dk_sp = [V(0, .07, .135), V(0, -.04, .140), V(0, -.105, .165), V(0, -.130, .215), V(0, -.135, .255), V(0, -.24, .245)]
dk_pr = [('e', (0, .02, .125), (.078, .150, .066), (6, 0, 0), .03), ('e', (0, -.075, .135), (.062, .065, .062), None, .04), ('c', [(0, .12, .145, .045), (0, .20, .170, .016)], .04), ('c', [(0, -.095, .155, .046), (0, -.128, .205, .029), (0, -.135, .245, .025)], .035), ('e', (0, -.152, .262), (.0275, .036, .0285), None, .015)]
def dk_coat(cn):
    def f(P, N):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = .01 * noise(P, 40, 3)
        if cn == 'drake': c = mix(c_('b9b4aa'), c_('8f8a82'), .5 + .5 * np.sin(z * 900 + 6 * noise(P, 40, 2))); c = mix(c, c_('55301f'), ss(-.055, -.085, y + n) * ss(.21, .195, z + n)); c = mix(c, c_('16181a'), ss(.115, .135, y + n)); c = mix(c, c_('f2efe8'), bump(z, .204, .006) * (y < -.08)); c = mix(c, mix(c_('0f3d2c'), c_('1d6a4c'), .5 + .5 * noise(P, 50, 5)), ss(.210, .214, z) * (y < -.08)); return c
        c = mix(c_('8a6a48'), c_('4a3524'), np.clip(.5 + .9 * noise(P * V(1, .7, 1), 60, 3), 0, 1)); c = mix(c, c_('b79a74'), ss(.22, .235, z) * .6); return mix(c, c_('3a2a1e'), .7 * bump(z, .268, .005) * (y < -.12))
    f.cn = cn; return f
def dk_plume(b, co):
    o = []; d = co.cn == 'drake'; c0, c1 = (('8f867a', '5c554d') if d else ('6a4e36', 'a88a66'))
    for i in range(7): a = (i - 3) / 3; o.append(feather(b, [V(.02 * a, .15, .165), V(.035 * a, .20, .175), V(.045 * a, .245, .182 + (.02 if d and abs(a) < .4 else 0))], .015, unit(V(a * .7, -.1, 1)), lambda r: mix(c_('e8e3da' if d else c0), c_('d5cfc4' if d else c1), r), b.w, 'dt'))
    for i in range(7):
        z = .178 - i * .0125; X = np.array([(.050, -.055 + .006 * i, z), (.078, .02, z - .006), (.076, .09, z - .002 + .003 * i), (.040, .175 - i * .012, z + .010 + .004 * i)]); f = (lambda r: mix(c_(c0), c_(c1), r)) if i != 3 else (lambda r: mix(mix(c_('f0ede6'), c_('26409a'), bump(r, .55, .22) > .3), c_(c1), ss(.85, .9, r))); k = feather(b, X, .015, V(1, .05, .45), f, b.one('fold_L'), 'dw' + ('s' if i == 3 else 'ab'[i % 2]), ((5, 3), (3, 2), (2, 2) if i in (1, 4) else None)); o += [k, k.mirror()]
    return o
def dk_beak(b, co): return [cone(b, [(0, -.180, .258, .0165, .0150), (0, -.200, .250, .0150, .0080), (0, -.218, .2455, .0165, .0055), (0, -.231, .2435, .0110, .0028)], ('c2a23a' if co.cn == 'drake' else '9a6a34', '4a3a1c'))]
def dk_clips(b):
    C = fowl_clips(b, .3, (.5, .30), (.10, .15), (.6, .5), hdbob=.008); W0 = dict(hp=(0, 0, -.085), hL=(0, .05, -.015), hR=(0, .05, -.015))
    def padl(t, T, a): u = t / T; q = dict(W0); q['hL'] = V(0, .05 + a * sn(u), -.02 + .012 * math.cos(TAU * u)); q['hR'] = V(0, .05 - a * sn(u), -.02 - .012 * math.cos(TAU * u)); q['hc'] = (20 * sn(u), -20 * sn(u)); return q
    def swim(t): T = 2.4; q = padl(t, .8, .045); u = t / T; q.update(hp=(.004 * sn(u), 0, -.085 + .003 * sn(2 * u)), hr=(1.5 * sn(u), 0, 2 * sn(u + .2)), neck1=(2 * sn(u * 3), 0, 0), head=(0, 10 * sn(u), 0), tail=[(0, 14 * bump(t, 1.4, .1) - 14 * bump(t, 1.6, .1))] * b.nt); return q
    def dabble(t): D = dict(hp=(0, -.03, -.07), hr=(-72, 0, 0), chest=(-10, 0, 0), neck1=(-20, 0, 0), neck2=(-10, 0, 0), head=(-96, 0, 0), hL=(0, .06, .03), hR=(0, .06, .03), hc=(-40, -40)); q = keys([(0, W0), (.8, D), (3.2, D), (3.9, {**W0, 'head': (18, 0, 0)}), (5., W0)], t); k = float(ss(.8, 1., t) * ss(3.2, 3., t)); q = add(q, hr=(4 * k * sn(t * 1.2), 5 * k * sn(t * .8), 0), tail=[(0, 24 * k * sn(t * 3))] * b.nt, hL=(0, .02 * k * sn(t * 2), .02 * k * sn(t * 2 + .2)), hR=(0, -.02 * k * sn(t * 2), 0)); return q
    def flp(t): k = float(ss(0, .3, t) * ss(1.8, 1.5, t)); q = dict(hp=(0, 0, -.085 * 0 + .02 * k), hr=(38 * k, 0, 0), neck1=(16 * k, 0, 0), head=(6 * k, 0, 0)); q.update(flap(t, 6, 46) if .16 < t < 1.64 else dict(open=0., flap=(0, 0, 0), sweep=(0, 0, 0))); return q
    def fly(t): T = .25; q = flap(t / T, 1, 46); q.update(hr=(4, 0, 0), chest=(-4, 0, 0), neck1=(-44, 0, 0), neck2=(-20, 0, 0), head=(2, 0, 0), hL=(0, .14, .10), hR=(0, .14, .10), hc=(-80, -80)); return q
    C.update(swim=(2.4, swim, .45), dabble=(5., dabble, 0), flap=(1.8, flp, 0), fly=(.25, fly, 11.)); return C
def dk_wc(co): return lambda t, r: mix(c_('7a7268'), c_('4a443e'), np.asarray(r, float)) if t > .55 else mix(mix(c_('8a8276'), c_('26409a'), (bump(np.asarray(r, float), .60, .10) > .4) * (t > .10) * (t < .36)), c_('ece8e0'), (np.asarray(r, float) > .9) * (t < .36))
bird('duck', dk_sp, DB, [(.038, .035, .095), (.044, .005, .070), (.038, .035, .042), (.038, .022, .008), (.038, -.025, 0)], [(0, .14, .155), (0, .23, .18)], dict(hips=.07, chest=.065, neck1=.036, neck2=.027, head=.029, tail=.03, hu=.022, hl=.016, hc=.008, hf=.008), dk_pr, (-.10, .10, -.20, .23, .05, .30), .0040, lambda co: feathers(co, .015, .0007, .14), (V(.0232, -.163, .2700), .0048, (1, -.30, .10)), [(.055, -.05, .165), (.15, -.07, .175), (.27, -.05, .175), (.38, .02, .173), 'chest', 16, (.155, .016), dk_wc, .024], dk_plume, dk_clips, dict(drake=dk_coat('drake'), hen=dk_coat('hen')), .30, .46, .10, legr=(.0070, .0055), legc='c06a24', toes=.052, thighr=.024, web=True, beak=dk_beak, tris=(2200, 650, 220), soft=.018, iris='2a1a10')


# ---- ural owl
OB = ['hips', 'chest', 'neck1', 'head']
ow_sp = [V(0, .04, .14), V(0, .005, .235), V(0, -.005, .315), V(0, -.010, .345), V(0, -.10, .375)]
ow_pr = [('e', (0, .010, .205), (.090, .080, .125), (12, 0, 0), .03), ('e', (0, .000, .255), (.094, .078, .080), None, .05), ('e', (0, -.008, .372), (.082, .072, .068), None, .035), ('c', [(0, .05, .12, .055), (0, .10, .05, .025)], .05), ('e', (.034, -.010, .115), (.030, .036, .05), None, .03), lambda P, d: smax(d, -(ell(P, (.034, -.128, .378), (.052, .070, .056)) + .004), .012), ('e', (0, -.066, .385), (.007, .018, .042), None, .012)]
OE = V(.0315, -.0560, .386)
def ow_coat(P, N):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; st = np.sin(x * 330 + 3 * noise(P, 26, 2)); c = mix(c_('d6cbba'), c_('5e4c3c'), np.where(y < .0, ss(.70, .92, st) * .8 * ss(-.45, .0, noise(P * V(1, 1, .6), 34, 6)) * ss(.33, .30, z), np.clip(.55 + .8 * noise(P * V(1, 1, .5), 46, 3), 0, 1))); r = np.hypot(x - .036, z - .380); disc = (y < -.030) * (z > .315); c = np.where(disc[:, None] > 0, mix(mix(c_('cfc3b0'), c_('9a8a76'), .5 + .5 * np.sin(np.arctan2(z - .38, x - .036) * 46)), c_('5a4636'), np.maximum(ss(.048, .054, r) * ss(.066, .058, r), .8 * ss(.022, .013, r))), c); return mix(c, c_('efe8dc'), disc * ss(.010, .005, x - .1 * np.abs(z - .385)) * .8)
ow_coat.k = None
def ow_plume(b, co):
    o = []; bar = lambda a, c: (lambda r: mix(c_(a), c_(c), ss(.2, .5, np.sin(np.asarray(r) * 26))))
    for i in range(9): a = (i - 4) / 4; o.append(feather(b, [V(.030 * a, .085, .13), V(.040 * a, .115, .07), V(.046 * a, .135, -.02)], .018, unit(V(a * .8, 1, .4)), bar('8a745c', '4a392c'), b.w, 'ot' + 'ab'[i % 2]))
    for i in range(8): y = -.035 + i * .0165; X = np.array([(.075 - .02 * max(0, (i - 4) / 3), y * .6, .300), (.103 - .05 * (i / 7) ** 2, y, .235), (.100 - .055 * (i / 7) ** 2, y + .022, .145), (.062 - .035 * i / 7, y * .7 + .050, .045 + .004 * i)]); k = feather(b, X, .019, unit(V(1, -.35 + .22 * i, .1)), bar('9c866c', '4f3e30'), b.one('fold_L'), 'ow' + 'abc'[i % 3], ((5, 3), (3, 2), (3, 2) if i % 3 == 1 else None)); o += [k, k.mirror()]
    return o
def ow_beak(b, co): return [cone(b, [(0, -.066, .378, .0070, .0070), (0, -.082, .370, .0062, .0065), (0, -.086, .354, .0040, .0040), (0, -.080, .344, .0008, .0008)], ('c9a83e', '8a7026'), up=(0, 1, 0), n=7)]
def ow_clips(b):
    def idle(t): T = 7.; u = t / T; y = 60 * (ss(1., 1.25, t) - ss(3., 3.3, t)) - 75 * (ss(4., 4.3, t) - ss(6., 6.3, t)); return dict(hp=(0, 0, .0015 * sn(u * 4)), chest=(1.5 * sn(u * 4), 0, 0), head=(0, y, 0), lid=max(.12, blink(t, (.8, 2.2, 3.7, 5.), .16)))
    def walk(t): T = .7; u = t / T; k = max(0, sn(u)); s = stp(u + .5, .5, .16, 0)[0]; h = .07 * k; return dict(hp=(0, 0, h - .012 * max(0, -sn(u))), hr=(-8 + 10 * sn(u + .1), 0, 0), hL=(0, -s, h), hR=(0, -s, h), hc=(20 * k, 20 * k), head=(0, 0, 0), lid=.1)
    def fly(t): T = .62; u = t / T; q = flap(u, 1, 42); q.update(wp=-72., hp=(0, 0, .02 - .02 * sn(u)), hr=(-66, 0, 0), chest=(-6, 0, 0), neck1=(20, 0, 0), head=(0, 0, 0), hL=(0, .10, .09), hR=(0, .10, .09), hc=(-60, -60), tail=[(-8, 0)] * b.nt, lid=.05); return q
    def turn(t): T = 6.; y = keys([(0, dict(head=(0, 0, 0))), (.8, dict(head=(0, 95, 0))), (1.4, dict(head=(0, 95, 0))), (2.4, dict(head=(-6, 158, 0), neck1=(0, 14, 0))), (3.4, dict(head=(-6, 158, 0), neck1=(0, 14, 0))), (4.4, dict(head=(0, 0, 0))), (4.8, dict(head=(0, 0, 58))), (5.4, dict(head=(0, 0, 58))), (6., dict(head=(0, 0, 0)))], t); y['level'] = 0.; y['lid'] = max(.1, blink(t, (1.1, 2.9, 3.1, 5.1), .15)); return y
    return dict(idle=(7., idle, 0), walk=(.7, walk, .16 / .35), run=(.62, fly, 6.), fly=(.62, fly, 6.), turn=(6., turn, 0))
ow_wc = lambda co: (lambda t, r: mix(c_('a8947a'), c_('54432f'), ss(.1, .5, np.sin(np.asarray(r, float) * 24 + t * 9))))
bird('owl', ow_sp, OB, [(.034, .0, .13), (.040, -.028, .085), (.034, .008, .045), (.034, -.002, .012), (.034, -.035, 0)], [(0, .085, .125), (0, .135, -.02)], dict(hips=.08, chest=.085, neck1=.06, head=.07, tail=.03, hu=.03, hl=.026, hc=.02, hf=.01), ow_pr, (-.11, .11, -.10, .135, .02, .45), .0042, lambda co: feathers(co, .017, .0008, .16), (OE, .0128, (.24, -1, 0)), [(.075, .0, .29), (.20, -.03, .30), (.36, -.01, .30), (.50, .05, .298), 'chest', 18, (.23, .023), ow_wc, .035], ow_plume, ow_clips, dict(ural=ow_coat), .45, .50, .15, legr=(.017, .009), legc='b0a084', toes=.032, beak=ow_beak, tris=(2600, 700, 240), soft=.02, iris='2a1608', lidc=lambda co: (lambda P, N: np.broadcast_to(c_('b5a48e'), (len(P), 3))))


# ================================================================ cats: the sculpture and the poses of figures_cat.py, new coats, longer fur, three levels
class CatRig(Beast):
    """same interface as Beast on the skeleton of figures_cat.py"""
    def __init__(s):
        import figures_cat as FC; s.FC = FC; s.name = 'cat'; import bpy; o = FC.rig(); bpy.data.objects.remove(o); s.J = {n: (np.array(h, float), np.array(t, float), p) for n, (h, t, p, _) in FC.J.items()}; s.BN, s.BI = FC.BN, FC.BI; s.col = ['hips', 'head']; s.legs = []; s.nt = 5; s.rest = {}; s.wing = None
        for n, (h, t, _) in s.J.items(): d = unit(t - h); x = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(0, 1, 0))); M = np.eye(4); M[:3, :3] = np.stack([x, d, np.cross(x, d)], 1); M[:3, 3] = h; s.rest[n] = M
    def solve(s, q): return s.FC.solve(q), {}
def cat_coat(k):
    n_ = lambda P, f, s: noise(P, f, s)
    def white(P, a): return np.clip(ss(.205, .170, P[:, 2] + .02 * n_(P, 12, 4)) * (P[:, 1] < .19) + ss(-.085, -.125, P[:, 1]) * (P[:, 2] < .272) * (P[:, 1] > -.165) + (P[:, 1] < -.165) * np.maximum(ss(.283, .272, P[:, 2] + .012 * np.abs(P[:, 0]) / .03), ss(.012, .004, np.abs(P[:, 0])) * (P[:, 2] < .33)), 0, 1) * a
    def tabby(a, b, lite, w):
        def f(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hd = y < -.165; st = np.where(hd, np.sin(x * 620 + .6) * ss(.292, .304, z), np.where((y > .195), np.sin(y * 95), np.sin(y * 150 + 2.2 * n_(P, 16, 3) + 14 * np.maximum(.17 - z, 0)))); c = mix(rgb(a)[None], rgb(b)[None], ss(.1, .6, st) * np.where(hd, .6, .85) * ss(.13, .17, z + .02 * n_(P, 20, 2)) + .5 * ss(.255, .275, z) * (y > -.12) * (y < .19)); c = mix(c, rgb(lite)[None], ss(.170, .145, z) * (y < .19) * .8 + hd * ss(.282, .270, z) * .9); return mix(c, rgb('f2ede4')[None], white(P, w))
        return f
    plain = lambda a, b, w=0.: (lambda P: mix(mix(rgb(a)[None], rgb(b)[None], np.clip(.5 + .5 * fbm(P, 14, 2), 0, 1)), rgb('f2ede4')[None], white(P, w)))
    def patched(P): n = n_(P * V(1, .8, .4), 9, 11) + .3 * n_(P, 30, 3); return mix(rgb('f0ebe1')[None], rgb('7d7f84')[None], np.maximum(ss(.215, .235, P[:, 2] + .03 * n) * (P[:, 1] > -.12) * (P[:, 1] < .2), np.maximum((P[:, 1] > .195) * 1., (P[:, 1] < -.165) * ss(.300, .306, P[:, 2]) * ss(.006, .014, np.abs(P[:, 0])))))
    import figures_cat as FC; return dict(calico=_CAL[0], black=plain('1c1a1b', '2a2624'), white=plain('f1ede5', 'e4ddd0'), grey=plain('74777c', '5c5f64'), tabby=tabby('8a7458', '3a2d22', 'cbb894', 0.), orange=tabby('c8813e', '9a5320', 'edd3ac', .55), greyback=patched)[k]
_CAL = [None]
def cat_make(nm0):
    import figures_cat as FC, os
    b = SPECIES['cat'].beast; b.use(); _CAL[0] = _CAL[0] or FC.calico; arm_ = None
    for i, c in enumerate(SPECIES['cat'].coats):
        FC.calico = cat_coat(c); parts, fur = FC.make(); P, T = parts[0].P, parts[0].T; pt = parts[0].paint; ch = B.Charts(False, (-.165, .03, .12)); ch.eye = (FC.EYE, FC.ER * 2.2); ch.flat = True; K_ = [Q.fp(FC.body_f, P, T, (2900, 900, 300), v2(lambda q: (lambda s: dict(col=np.clip(pt(q.P, q.N, q.st) * (1 + .10 * s)[:, None], 0, 1), h=.0006 * s, rough=.9))(noise(q.P * V(1, .25, .4), 420, 5))), ch, FC.weights, 0, isl='cbody')]
        for p in parts[1:]:
            if p.isl.startswith('eye'): f0 = p.paint; p.paint = v2(lambda q, f0=f0: dict(col=f0(q.P, q.N, q.st), rough=.12))
            sk = p.mat == FC.SK; p.mat = SK if sk else CL; low = p.isl == 'tail' or p.isl.startswith('ear') and not p.isl.startswith('earin'); K_.append(KP([p, p if low else None, p if p.isl == 'tail' else None], 0))
        nm = 'an_cat' + (f'.{c}' if i else ''); M = Q.paint_tile(K_, 512, 512)
        if i: np.savez(os.path.join(Q.STORE, nm + '.npz'), img=np.round(np.clip(M, 0, 1) * 255).astype(np.uint8), size=np.array((512, 512))); continue
        from mathutils.kdtree import KDTree
        base = [K_[0].lods[0], next(p for p in parts[1:] if p.isl == 'tail')]; X = np.concatenate([p.P for p in base]); U = np.concatenate([(lambda u: (u.__setitem__(p.T.ravel(), p.UV.reshape(-1, 2)), u)[1])(np.zeros((len(p.P), 2))) for p in base]); t = KDTree(len(X)); [t.insert(v, j) for j, v in enumerate(X)]; t.balance()
        for p in []: r = p.P[p.P[:, 1].argmin() if len(p.P) < 4 else 0]; j = t.find(p.P[:4].mean(0))[1]; p.UV = np.broadcast_to(U[j], (len(p.T), 3, 2)).copy(); p.mat = CL; p.occ = False; p.tint = 1.; K_.append(KP([p], 0))
        seen = set(); L = [p for k in K_ for p in k.each() if id(p) not in seen and not seen.add(id(p))]; FC.big(L); Q.finish(nm, K_, M, (512, 512), .10, .75, .42)
    FC.calico = _CAL[0]; b.use(); furry(b, 'an_cat', 1700, lambda P: np.where(P[:, 1] < -.16, .009, np.where(P[:, 1] > .2, .034, .017 + .010 * bump(P[:, 1], -.13, .04) * (P[:, 2] < .26))), .0040, lambda P, N: np.where((P[:, 2] < .1)[:, None], V(0, .2, -1), V(0, 1, -.35)) + np.sign(P[:, :1]) * V(.3, 0, 0) * (P[:, 1:2] < -.17), lambda P: (P[:, 2] > .06) * (P[:, 1] > -.225) * np.where(P[:, 1] > .2, 2.6, 1.), .26, 6)
def cat_clips(b):
    import figures_cat as FC; lp = dict(FC.P0); C = {n[4:]: (d, f, 0) for n, d, f in FC.CLIPS}; C['walk'] = (.72, FC.cat_walk, .5); C['run'] = (.40, FC.cat_run, 2.4)
    def idle(t): T = 6.; u = t / T; lk = 20 * (ss(1., 1.5, t) - ss(2.8, 3.3, t)) - 22 * (ss(3.9, 4.4, t) - ss(5.2, 5.7, t)); q = dict(FC.P0); q.update(hp=V(.002 * sn(u), .150, .222 + .0008 * sn(u * 4)), nk=(-4, .3 * lk, 0), hd=(2 * sn(2 * u), lk, .2 * lk), ear=(18 * bump(t, 1.2, .1), 18 * bump(t, 4.1, .1)), lid=max(.08, blink(t, (.8, 3.1, 5.)))); q['tail'] = [(26, 4 * sn(u)), (10, 6 * sn(u - .1)), (6, 8 * sn(u - .2)), (-10, 12 * sn(u * 2 - .1)), (-24, 16 * sn(u * 2 - .2))]; return q
    def groom(t):
        T = 4.; k = float(ss(0, .5, t) * ss(4., 3.5, t)); q = FC.lerp(FC.SIT, {**FC.SIT, 'hd': (-26, 16, 12), 'nk': (-26, 6, 0), 'lid': .75}, k); s = sn(t * 2.); h = np.array(FC.SIT['fL'], float); q['fL'] = h + k * (V(-.006, -.075, .135) + V(0, .004, .014) * s); q['pw'] = (k * (62 + 8 * s), 0); q['hd'] = np.asarray(q['hd'], float) + (7 * k * s, 0, 3 * k * s); return q
    C.update(idle=(6., idle, 0), groom=(4., groom, 0)); return C
def add_cat():
    if 'cat' in SPECIES: return
    b = CatRig(); SPECIES['cat'] = Sp(b, build=None, coats=dict(calico=0, black=0, white=0, grey=0, tabby=0, orange=0, greyback=0), clips=cat_clips(b), height=.42, span=.56, face=.13, pose=dict(b.FC.P0)); SPECIES['cat'].make = cat_make
