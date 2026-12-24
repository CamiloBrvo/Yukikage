"""Four wild animals beyond those of figures_fauna.py: serow, boar, whooper swan, black kite. Same rig, tools and file form as animals.glb -> public/models/wild.glb + wild.json (used by src/life/beasts.js).
Blender -b --factory-startup -P blender/wild.py -- [item <species ...>] [show <out.jpg> <columns> <species:view[:clip[:time]][:lod] ...>] [pack <folder>]       env YKP = a private folder for the tiles"""
import sys, os, math, re, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import figures_beasts as B, figures_fauna as FA, human_lib as H
from human_lib import V, ss, mix, bump, fbm, noise, unit, chain, smin, spline
from figures_core import gp, tp
from hero_kit import v2
c_, F, sn, blink, keys, add = FA.c_, H.F, B.sn, B.blink, B.keys, B.add
FA.SPECIES.clear()                                   # only ours in this file


# ================================================================ serow (kamoshika): stocky mountain goat-antelope, grey shaggy coat, pale ruff, two short horns
HD = V(0, .03, -.075)
SS = [V(0, .30, .655), V(0, .14, .665), V(0, -.04, .65), V(0, -.20, .665), V(0, -.29, .705), V(0, -.355, .775), V(0, -.425, .905) + HD, V(0, -.635, .815) + HD]
serow_pr = [('e', (0, .04, .565), (.165, .33, .165), None, .06), ('e', (0, -.20, .565), (.145, .17, .18), None, .07), ('e', (0, .27, .60), (.150, .17, .155), None, .07), lambda P, d: smin(d, chain(P * V(1.1, 1, 1).astype(F), [(0, -.22, .66, .150), (0, -.32, .745, .125), (0, -.385, .815, .092)]) * .92, .09), ('e', (.070, -.25, .54), (.055, .09, .14), None, .05), ('e', (.075, .26, .52), (.064, .12, .15), (-10, 0, 0), .05),
            ('c', [(0, -.405, .830, .068), (0, -.505, .787, .048), (0, -.582, .748, .034)], .045), ('e', (0, -0.41, 0.863), (.050, .055, .036), None, .03), ('e', (0.026, -0.445, 0.795), (.030, .06, .045), (20, 0, 0), .03), ('e', (0, -0.598, 0.747), (.033, .028, .028), None, .015), ('c', [(0, -.48, .760, .031), (0, -.585, .722, .020)], .012), ('-', (0.018, -0.623, 0.753), (.007, .010, .006), None, .004)]
def serow_coat(P, N):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = fbm(P, 8, 3) * .05; c = mix(c_('7d766c'), c_('3b3631'), np.clip(.35 + ss(.62, .80, z + n) * .55 * (y > -.28) + .7 * fbm(P, 6, 2), 0, 1)); c = mix(c, c_('28231f'), ss(.40, .26, z + n)); c = mix(c, c_('b4a998'), .55 * ss(.50, .43, z + n) * (np.abs(y) < .24) * (z > .38)); hd = ss(-.375, -.41, y) * ss(.60, .68, z)
    c = mix(c, c_('cfc6b5'), .85 * bump(y + .5 * (z - .75), -.335, .060) * ss(.84, .78, z + n) * ss(.03, .07, x)); c = mix(c, c_('57504a'), hd); c = mix(c, c_('b9ae9f'), hd * ss(.770, .740, z - .35 * (y + .47)) * .7); return mix(c, c_('2a2522'), hd * bump(x, 0, .022) * .7 * (N[:, 2] > .2))
def serow_nose(P, N, c): return mix(mix(c, c_('12100f'), ss(-.610, -.619, P[:, 1])), c_('1a1513'), .7 * ss(.003, .001, np.abs(P[:, 2] - .726 - .12 * (P[:, 1] + .58))) * (P[:, 1] < -.51))
def serow_parts(b, cn, col):
    hp = v2(lambda q: dict(col=np.clip(mix(c_('2c2725'), c_('151211'), q.r) * (1 + .35 * np.sin(q.st[:, 1] * 520) * ss(.75, .4, q.r))[:, None], 0, 1), rough=.45)); X = spline([(.021, -.422, .880), (.027, -.412, .925), (.034, -.382, .965), (.038, -.345, .985)], 14); h = tp(np.c_[X, np.interp(np.linspace(0, 1, 14), [0, .6, 1], [.0155, .0105, .0022])], 8, hp, 3, 0, b.one('head'), 'horn', step=2, dens=1.2)
    t = [b.J['tail1'][0], b.J['tail2'][0], b.J['tail2'][1]]; return [h, h.mirror(), tp(np.c_[spline(t, 10), np.interp(np.linspace(0, 1, 10), [0, .4, 1], [.030, .034, .008])], 8, B.coat(lambda P, N: np.broadcast_to(c_('3b3631'), (len(P), 3)), 200, .2), 3, 0, b.w, 'stail', step=3)]
def serow_clips(b, s):
    G = dict(hp=(0, 0, -.01), hr=(-3, 0, 0), chest=(-10, 0, 0), neck1=(-52, 0, 0), neck2=(-26, 0, 0), head=(-34, 0, 0), fL=(.01, -.06, 0), fR=(-.01, .05, 0), fc=(-10, 12), lid=.25); C = FA.hoof_clips(b, s, T=(.90, .44), L=(.78, 1.05), D=(.64, .32), lift=(.13, .24), graze=G, wander=1.3)
    def stare(t):                                    # what a serow does best: it stands on its rock and looks at you
        ST = dict(hr=(1.5, 0, 0), neck1=(9, 0, 0), neck2=(4, 0, 0), head=(2, 0, 0), ear=(14, 14), lid=.05); L = {**ST, 'head': (3, 38, 0), 'neck2': (4, 16, 0)}; R = {**ST, 'head': (3, -34, 0), 'neck2': (4, -14, 0)}; q = keys([(0, ST), (2.4, ST), (3., L), (5.2, L), (5.9, ST), (7.4, R), (9., R), (10., ST)], t); q['lid'] = max(.05, blink(t, (1.3, 4.1, 6.4, 8.3), .12)); return add(q, ear=(-34 * bump(t, 1.9, .16), -34 * bump(t, 6.8, .16)), hp=(0, 0, .002 * sn(t / 2.5)))
    C['alert'] = (10., stare, 0); return C
def serow_flow(P, N): d = np.tile(V(0, .75, -.75), (len(P), 1)); d[P[:, 2] < .42] = V(0, .2, -1); d[P[:, 1] < -.27] = V(0, .45, -1); return d
FA.hoofed('serow', SS, [(.085, -.26, .53), (.092, -.20, .41), (.084, -.225, .235), (.082, -.22, .080), (.082, -.255, 0)], [(.082, .28, .57), (.10, .20, .42), (.086, .355, .275), (.084, .325, .085), (.084, .29, 0)], [(0, .425, .665), (0, .450, .62), (0, .455, .56)], serow_pr, (-.21, .21, -.66, .47, -.01, .95), .0074, dict(hips=.14, spine1=.15, spine2=.15, chest=.14, neck1=.11, neck2=.085, head=.055, tail=.025, fu=.055, fl=.036, fc=.028, ff=.026, hu=.07, hl=.042, hc=.030, hf=.026),
          ((0.044, -0.385, 0.86), (0.128, -0.365, 0.91), .030, (.25, -1, .1), 'a59a8b'), (V(.0465, -.475, .817), .0128, (1, -.45, .12), '3a2410'), dict(grey=serow_coat), serow_clips, (1024, 512), .92, 1.15, .22, dict(f=(.060, .046, .031, .0225, .0270, .0265), h=(.072, .052, .033, .0235, .0275, .0265), col='15110f'), mid=-.05, nose=serow_nose, parts=serow_parts, soft=.045, cloven=True, tris=(4600, 1150, 360),
          after=lambda b: lambda nm: FA.furry(b, nm, 1500, lambda P: np.where(P[:, 1] < -.27, .062, np.where(P[:, 2] < .40, .026, .044)), .0135, serow_flow, where=lambda P: (P[:, 1] > -.40) * (P[:, 2] > .28) * (P[:, 2] < .855) * (1 + 1.2 * (P[:, 1] < -.26)), lift=.26, seed=5))


# ================================================================ boar
BS = [V(0, .34, .56), V(0, .18, .60), V(0, -.02, .62), V(0, -.20, .60), V(0, -.30, .575), V(0, -.38, .55), V(0, -.44, .53), V(0, -.82, .345)]
boar_pr = [('e', (0, .06, .475), (.172, .37, .185), None, .07), ('e', (0, -.17, .495), (.178, .22, .222), None, .08), ('e', (0, .30, .475), (.150, .18, .170), None, .07), ('c', [(0, -.27, .505, .172), (0, -.42, .475, .135)], .08), ('c', [(0, -.46, .478, .112), (0, -.60, .415, .076), (0, -.74, .360, .049), (0, -.80, .338, .044)], .05), ('e', (0, -.812, .334), (.046, .017, .042), (18, 0, 0), .010), ('c', [(0, -.50, .395, .062), (0, -.74, .316, .026)], .03), ('e', (.050, -.50, .455), (.055, .09, .075), None, .05), ('e', (.085, .27, .41), (.070, .13, .16), (-8, 0, 0), .06), ('e', (.09, -.22, .43), (.062, .10, .15), None, .05), ('-', (.0165, -.834, .336), (.008, .012, .010), None, .004)]
def boar_coat(P, N):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = fbm(P, 8, 3) * .06; c = mix(c_('5b4a3b'), c_('2a221d'), np.clip(.35 + .8 * fbm(P, 7, 2) + .45 * ss(.52, .70, z + n), 0, 1)); c = mix(c, c_('1c1715'), ss(.26, .16, z + n)); c = mix(c, c_('8f7c66'), .5 * ss(.02, .3, noise(P * V(1, .3, 1), 120, 4)) * ss(.45, .62, z)); hd = ss(-.48, -.56, y); c = mix(c, c_('3a2f28'), hd * .7); return mix(c, c_('9c8b77'), hd * bump(z - .42 * (y + .66), .345, .022) * .55)
def boar_nose(P, N, c): d = np.linalg.norm((np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - V(.0165, -.831, .336)) / V(.010, .02, .012), axis=1); return mix(mix(c, c_('4a3a36'), ss(-.800, -.812, P[:, 1])), c_('0c0909'), ss(1.1, .8, d))
def boar_parts(b, cn, col):
    iv = v2(lambda q: dict(col=np.clip(mix(c_('cfc3a6'), c_('efe8d4'), q.r) * (1 + .1 * noise(q.P, 200, 2))[:, None], 0, 1), rough=.35)); X = spline([(.030, -.700, .325), (.050, -.722, .335), (.056, -.728, .368), (.050, -.712, .398)], 10); t = tp(np.c_[X, np.interp(np.linspace(0, 1, 10), [0, .5, 1], [.0085, .0070, .0012])], 6, iv, 3, 0, b.one('head'), 'tusk', step=2, dens=1.5); T_ = [b.J['tail1'][0], b.J['tail2'][0], b.J['tail2'][1]]; p = FA.hairp('1b1613', '3a2e26'); o = [t, t.mirror(), tp(np.c_[spline(T_, 10), np.interp(np.linspace(0, 1, 10), [0, .5, 1], [.016, .009, .006])], 6, B.coat(col, 200), 3, 0, b.w, 'btail', step=3)]
    r = np.random.default_rng(8)
    for i in range(30):                              # the crest of bristles from the brow to the middle of the back
        k = i / 29; y = -.47 + .52 * k; z = float(np.interp(y, [-.50, -.38, -.20, 0., .10], [.565, .605, .705, .665, .655])) - .012; s = r.uniform(-.016, .016); L = .075 * (.6 + .6 * math.sin(math.pi * min(1, k * 1.2 + .1))); o.append(FA.ribbon([V(s, y, z), V(s * 1.3, y + .025, z + L * .6), V(s * 1.8, y + .065, z + L)], .013, V(1, 0, .2), p, b.w, 'crest' + 'ab'[i % 2], ((4, 3), (3, 2), (2, 2) if i % 3 == 0 else None)))
    for i in range(6): a = i * 1.05; d = V(math.cos(a), math.sin(a), 0) * .010; o.append(FA.ribbon([T_[2] + V(0, 0, .02), T_[2] + d + V(0, 0, -.03), T_[2] + d * .8 + V(0, 0, -.085)], .009, unit(d), p, b.w, 'btuft'))
    return o
def boar_clips(b, s):
    G = dict(hp=(0, 0, -.01), hr=(-4, 0, 0), chest=(-8, 0, 0), neck1=(-20, 0, 0), neck2=(-12, 0, 0), head=(-20, 0, 0), fL=(.01, -.08, 0), fR=(-.01, .06, 0), lid=.3); C = FA.hoof_clips(b, s, T=(.62, .36), L=(.80, 1.25), D=(.62, .36), lift=(.09, .18), graze=G, tailf=2., wander=.7)
    def dig(t): q = dict(G); k = sn(t * 1.6); return add(q, head=(9 * k, 5 * sn(t * .4), 0), neck1=(4 * k, 5 * sn(t * .4 + .1), 0), hp=(0, .012 * k, 0), tail=[(0, 26 * sn(t * 1.5))] * b.nt, ear=(-20 * bump(t, 1.7, .2), -22 * bump(t, 3.4, .2)))
    C['graze'] = (5., dig, 0); return C
FA.hoofed('boar', BS, [(.105, -.24, .40), (.110, -.17, .30), (.100, -.20, .17), (.098, -.195, .055), (.098, -.235, 0)], [(.100, .28, .43), (.115, .19, .30), (.100, .335, .195), (.098, .305, .060), (.098, .27, 0)], [(0, .465, .555), (0, .500, .47), (0, .505, .37)], boar_pr, (-.22, .22, -.86, .50, -.01, .76), .0078, dict(hips=.15, spine1=.17, spine2=.18, chest=.18, neck1=.15, neck2=.12, head=.08, tail=.015, fu=.06, fl=.036, fc=.026, ff=.026, hu=.075, hl=.045, hc=.028, hf=.026),
          ((.066, -.435, .565), (.122, -.425, .665), .040, (.3, -1, .1), '5a463c'), (V(.0700, -.578, .464), .0115, (1, -.5, .25), '1c0f08'), dict(brown=boar_coat), boar_clips, (1024, 512), .80, 1.30, .26, dict(f=(.066, .046, .029, .0215, .0250, .0245), h=(.080, .054, .031, .0220, .0255, .0245), col='17120f'), mid=-.12, nose=boar_nose, parts=boar_parts, soft=.05, cloven=True, tris=(4600, 1150, 360),
          after=lambda b: lambda nm: FA.furry(b, nm, 1100, lambda P: np.where(P[:, 2] < .32, .018, .036), .0085, lambda P, N: np.tile(V(0, 1., -.45), (len(P), 1)), where=lambda P: (P[:, 1] > -.56) * (P[:, 2] > .24) * (1 + ss(.5, .62, P[:, 2])), lift=.30, seed=6))


# ================================================================ whooper swan
SN = ['hips', 'chest', 'neck1', 'neck2', 'neck3', 'head']
sw_sp = [V(0, .19, .365), V(0, -.11, .378), V(0, -.28, .445), V(0, -.365, .60), V(0, -.345, .78), V(0, -.335, .93), V(0, -.53, .895)]
sw_pr = [('e', (0, .055, .338), (.200, .405, .180), (6, 0, 0), .06), ('e', (0, -.20, .355), (.160, .175, .165), None, .08), ('c', [(0, .32, .395, .11), (0, .52, .455, .035)], .10), ('c', [(0, -.25, .420, .118), (0, -.345, .550, .066), (0, -.367, .680, .050), (0, -.350, .820, .0455), (0, -.342, .925, .046)], .08), ('e', (0, -.378, .945), (.047, .075, .048), None, .03), ('c', [(0, -.41, .938, .034), (0, -.46, .920, .026)], .02)]
def sw_coat(P, N): y, z = P[:, 1], P[:, 2]; c = mix(c_('f2f0ec'), c_('d8d8d6'), np.clip(.4 + fbm(P, 5, 2), 0, 1) * .5); c = mix(c, c_('e6dcc6'), .35 * ss(.82, .92, z) * (y < -.2)); return mix(c, c_('14110f'), ss(-.437, -.447, y + .25 * (z - .93)) * (z > .85))
sw_coat.k = None
W_ = lambda r: mix(c_('f4f2ee'), c_('dedddb'), r)
def sw_plume(b, co):
    o = []
    for i in range(9): a = (i - 4) / 4; o.append(FA.feather(b, [V(.055 * a, .40, .435), V(.10 * a, .53, .455), V(.12 * a, .64, .455 + .01 * abs(a))], .042, unit(V(a * .7, -.1, 1)), W_, b.w, 'st'))
    for i in range(9):
        z = .480 - i * .030; X = np.array([(.130, -.15 + .014 * i, z), (.205, .05, z - .016), (.200, .25, z - .004 + .008 * i), (.095, .485 - i * .030, z + .030 + .010 * i)]); k = FA.feather(b, X, .043, V(1, .05, .5), W_, b.one('fold_L'), 'sw' + 'abc'[i % 3], ((5, 3), (4, 2), (3, 2) if i in (1, 4, 7) else None)); o += [k, k.mirror()]
    return o
def sw_beak(b, co): return [FA.cone(b, [(0, -.437, .935, .0300, .0290), (0, -.480, .915, .0245, .0190), (0, -.520, .902, .0225, .0125)], ('d9a728', 'b98a1c'), isl='beaka', n=9), FA.cone(b, [(0, -.505, .908, .0232, .0150), (0, -.545, .897, .0235, .0100), (0, -.572, .891, .0140, .0045)], ('17130f', '0c0a09'), isl='beakb', n=9)]
SIT = dict(hp=(0, 0, -.150), hL=(0, .02, 0), hR=(0, .02, 0))
TUCK = {**SIT, 'neck1': (34, 24, 0), 'neck2': (62, 26, 0), 'neck3': (74, 34, 0), 'head': (-8, 168, 0), 'level': .92, 'lid': 1.}
def sw_clips(b):
    C = FA.fowl_clips(b, .8, (.95, .60), (.24, .40), (.62, .5), hdbob=.010)
    def sleep(t): return add(TUCK, hp=(0, 0, .004 * sn(t / 3.)), chest=(.8 * sn(t / 3.), 0, 0))
    def sit(t): T = 7.; lk = 40 * (ss(1.2, 1.9, t) - ss(3.3, 4., t)) - 46 * (ss(4.6, 5.3, t) - ss(6., 6.7, t)); return add(SIT, neck1=(-2 + 2 * sn(t / T), .15 * lk, 0), neck2=(0, .2 * lk, 0), head=(3 * sn(t / T * 2), lk, 0), lid=max(.02, blink(t, (.8, 2.9, 5.8), .1)))
    def preen(t): A = {**SIT, 'neck1': (10, 40, 0), 'neck2': (-34, 66, 0), 'neck3': (-66, 40, 0), 'head': (-52, 150, 0), 'level': .7, 'lid': .5}; q = keys([(0, dict(SIT)), (1.1, A), (4.4, A), (5.6, dict(SIT))], t); k = float(ss(1., 1.4, t) * ss(4.4, 4., t)); return add(q, head=(9 * k * sn(t * 2.6), 6 * k * sn(t * 1.1), 0))
    def swim(t): T = 3.2; u = t / T; q = dict(hp=(0, 0, -.20 + .004 * sn(2 * u)), hr=(1. * sn(u), 0, 1.2 * sn(u + .2)), neck1=(2 * sn(u * 2), 0, 0), head=(0, 10 * sn(u), 0)); q['hL'] = V(0, .06 + .09 * sn(t / 1.6), -.03); q['hR'] = V(0, .06 - .09 * sn(t / 1.6), -.03); return q
    def fly(t): T = .7; q = B.flap(t / T, 1, 36) if hasattr(B, 'flap') else FA.flap(t / T, 1, 36); q.update(hp=(0, 0, -.025 * sn(t / T)), hr=(3, 0, 0), chest=(-4, 0, 0), neck1=(-40, 0, 0), neck2=(-26, 0, 0), neck3=(6, 0, 0), head=(4, 0, 0), hL=(0, .40, .28), hR=(0, .40, .28), hc=(-85, -85)); return q
    def flp(t): k = float(ss(0, .4, t) * ss(2.6, 2.1, t)); q = dict(hp=(0, 0, .02 * k), hr=(30 * k, 0, 0), neck1=(10 * k, 0, 0), head=(6 * k, 0, 0)); q.update(FA.flap(t, 2.2, 38) if .2 < t < 2.4 else dict(open=0., flap=(0, 0, 0), sweep=(0, 0, 0))); return q
    C.update(sleep=(6., sleep, 0), sit=(7., sit, 0), preen=(5.6, preen, 0), swim=(3.2, swim, .5), fly=(.7, fly, 14.), flap=(2.6, flp, 0)); return C
FA.bird('swan', sw_sp, SN, [(.100, .095, .257), (.116, .013, .189), (.100, .095, .113), (.100, .060, .022), (.100, -.068, 0)], [(0, .38, .43), (0, .62, .46)], dict(hips=.18, chest=.17, neck1=.085, neck2=.052, neck3=.046, head=.046, tail=.06, hu=.055, hl=.035, hc=.020, hf=.018), sw_pr, (-.24, .24, -.51, .58, .13, 1.02), .0098, lambda co: FA.feathers(co, .040, .0010, .07), (V(.0400, -.408, .956), .0070, (1, -.35, .08)), [(.145, -.135, .450), (.42, -.19, .475), (.78, -.13, .475), (1.10, .05, .470), 'chest', 20, (.42, .046), lambda co: (lambda t, r: mix(c_('f4f2ee'), c_('d6d6d5'), np.asarray(r, float))), .062], sw_plume, sw_clips, dict(white=sw_coat), .99, 1.35, .24, legr=(.0170, .0130), legc='1c1a19', toes=.13, thighr=.055, web=True, beak=sw_beak, tris=(3000, 800, 260), soft=.045, iris='1a0f08', lidc=lambda co: (lambda P, N: np.broadcast_to(c_('dcdad5'), (len(P), 3))))


# ================================================================ black kite (tobi): long wings held a little up, pale patch under the hand, forked tail
KN = ['hips', 'chest', 'neck1', 'head']
ki_sp = [V(0, .12, .28), V(0, -.02, .285), V(0, -.13, .295), V(0, -.165, .303), V(0, -.25, .298)]
ki_pr = [('e', (0, .02, .278), (.058, .175, .052), None, .03), ('e', (0, -.055, .278), (.064, .105, .058), None, .04), ('c', [(0, -.11, .288, .047), (0, -.175, .303, .033)], .03), ('e', (0, -.192, .306), (.0300, .043, .0295), None, .015), ('c', [(0, .15, .278, .038), (0, .25, .276, .014)], .04)]
def ki_coat(P, N): y, z = P[:, 1], P[:, 2]; c = mix(c_('6a4a30'), c_('35251a'), np.clip(.5 + .9 * noise(P * V(1, .5, 1), 60, 3), 0, 1)); c = mix(c, c_('b09a7c'), .55 * ss(-.14, -.19, y)); return mix(c, c_('2b1e16'), .8 * bump(np.hypot(y + .185, z - .306), .0, .018) * (np.abs(P[:, 0]) > .018))
ki_coat.k = None
def ki_plume(b, co):
    o = []; bar = lambda r: mix(c_('6d4f35'), c_('3a291d'), ss(.0, .5, np.sin(np.asarray(r) * 34)) * .6 + .2)
    for i in range(12): a = (i - 5.5) / 5.5; L = .235 + .075 * abs(a) ** 1.3; o.append(FA.feather(b, [V(.014 * a, .20, .277), V(.055 * a, .20 + L * .5, .276), V(.105 * a, .20 + L, .274 - .004 * (i % 2))], .024, unit(V(a * .15, 0, 1)), bar, b.w, 'kt' + 'ab'[i % 2], ((4, 3), (3, 2), (3, 2) if i % 2 == 0 else None)))
    k = FA.feather(b, np.array([(.055, -.09, .305), (.070, .02, .300), (.062, .12, .290), (.030, .22, .284)]), .030, V(1, 0, .5), bar, b.one('fold_L'), 'kf'); return o + [k, k.mirror()]
def ki_beak(b, co): return [FA.cone(b, [(0, -.228, .306, .0100, .0100), (0, -.246, .304, .0080, .0085), (0, -.256, .297, .0045, .0055), (0, -.256, .287, .0010, .0010)], ('4a4a40', '14110f'), up=(0, 1, 0), n=7)]
def ki_clips(b):
    LG = dict(open=1., hr=(0, 0, 0), hL=(0, .17, .20), hR=(0, .17, .20), hc=(-85, -85), lid=.05)
    def glide(t): T = 6.; u = t / T; return {**LG, 'hp': (0, 0, .004 * sn(u)), 'flap': (9 + 2.2 * sn(u), 1.5 + 1.5 * sn(u * 2 + .2), 5 + 2 * sn(u * 3)), 'sweep': (-2, 3, 5 + 3 * sn(u * 2)), 'tail': [(0, 9 * sn(u * 2))] * b.nt, 'head': (-14, 16 * sn(u + .3), 0)}
    def fly(t): T = .8; q = FA.flap(t / T, 1, 28); q.update({k: v for k, v in LG.items() if k != 'open'}); q.update(hp=(0, 0, -.02 * sn(t / T)), head=(-6, 0, 0)); return q
    return dict(idle=(6., glide, 0), glide=(6., glide, 9.), walk=(6., glide, 1.), run=(.8, fly, 9.), fly=(.8, fly, 9.))
def ki_wc(co):
    def f(t, r): r = np.asarray(r, float); c = mix(c_('5e4430'), c_('2a1d15'), np.clip(.35 + .5 * ss(-.2, .6, np.sin(r * 30 + t * 5)) + .4 * (t > .75), 0, 1)); return mix(c, c_('d8cbb2'), .85 * bump(t, .72, .12) * bump(r, .30, .20))
    return f
FA.bird('kite', ki_sp, KN, [(.030, .06, .245), (.034, .03, .195), (.030, .07, .115), (.030, .060, .012), (.030, .02, 0)], [(0, .19, .278), (0, .42, .275)], dict(hips=.055, chest=.06, neck1=.036, head=.030, tail=.05, hu=.028, hl=.018, hc=.010, hf=.010), ki_pr, (-.09, .09, -.27, .28, .20, .36), .0042, lambda co: FA.feathers(co, .017, .0008, .18), (V(.0265, -.203, .3125), .0056, (1, -.45, .05)), [(.045, -.075, .298), (.25, -.135, .305), (.48, -.10, .306), (.68, -.015, .304), 'chest', 22, (.265, .031), ki_wc, .030], ki_plume, ki_clips, dict(brown=ki_coat), .36, 1.25, .13, legr=(.0085, .0060), legc='b59a3c', toes=.03, thighr=.026, beak=ki_beak, tris=(1800, 600, 220), soft=.02, iris='3a2410', lidc=lambda co: (lambda P, N: np.broadcast_to(c_('6a5038'), (len(P), 3))))


FA.add_cat = lambda: None                            # no cat in this file
PACK = inspect.getsource(B.pack)
def pack(outd):
    """the pack of figures_beasts.py with our names, a smaller atlas and no cart"""
    s = PACK.replace("'animals.glb'", "'wild.glb'").replace("'animals.json'", "'wild.json'").replace("file='animals'", "file='wild'").replace('W, Hh = 4096, 3072', 'W, Hh = 2048, 1024'); s = re.sub(r"J\['ox'\]\['cart'\] = dict\(.*?wheelRadius'\); ", '', s, flags=re.S); d = dict(vars(B)); exec(s, d); d['pack'](outd)
B.pack = pack
B.LOOP = (*B.LOOP, 'glide', 'alert')
if __name__ == '__main__': B.main(sys.argv[sys.argv.index('--') + 1:])
