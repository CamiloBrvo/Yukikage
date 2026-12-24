"""More trades of the households: bellows, polishing, potter's wheel, paste on a frame, biwa."""
from anims_home_base import *
from anims_home_work import LMB, ELB, tab

def bellows(t, T_=6.4):
    """box bellows: the bar comes back with the whole trunk and goes away with its weight; the third pull is short, a look at the fire"""
    a = curve([(0, 0.), (.95, 1.), (1.9, 0.), (2.9, 1.), (3.9, .0), (4.6, .55), (5.3, .5)], t, T_); w = plateau(t, 4.3, 6.1, .45); f = .345 - .235 * a; z = .345 + .02 * a
    bar = lambda S: T(S, ((1 if S == 'L' else -1) * .085, f, z), (1, 0, 0), (0, .75, -.65), .84, (.85, -.35, -.4)); u = t / T_
    return alive(P(lean(SZ, 26 - 24 * a, 19 - 12 * a), hd=(30 - 10 * a - 14 * w, 20 * w, 3 * w), **bar('L'), **bar('R')), u, 2, .7, .5)
home('bellows', 6.4, bellows, both='bellows bar', posture='seiza', child=True, events=[(.05, 'air_in'), (1.0, 'air'), (2.0, 'air_in'), (2.95, 'air')], scene=lambda t, h: [('box', (0, .74, .24), (.13, .22, .24), 'wood'), ('rod', h('L'), h('R'), .012, 'wood'), ('rod', (0, h('L')[1], h('L')[2]), (0, .54, .35), .010, 'wood')])

PB = P(SZ, sp=(13, 0, 0), hd=(32, 0, 0)); PST = [(0, 0.), (.75, 1.), (1.25, .15), (1.95, 1.), (2.5, .1), (3.25, 1.), (3.7, .8)]
def polish(t, T_=8.4):
    """a blade across the knees: three long strokes from the guard to the point, then it is lifted and turned to the light"""
    a = curve(PST + [(6.4, .1), (7.6, .0)], t, T_); see = plateau(t, 3.9, 7.4, .75); turn = plateau(t, 4.9, 6.6, .4); back = curve([(0, 0.), (.85, 0.), (1.05, 1.), (1.3, 0.), (2.05, 0.), (2.25, 1.), (2.55, 0.)], t, T_)
    L_ = (.265 - .02 * see, .060 + .02 * see, .385 + .19 * see); d = unit(A((1, .06 + .10 * see, .06 + .42 * see))); x = .10 + .30 * a; p = A((L_[0], L_[1], L_[2])) + A((-d[0], d[1], d[2])) * x + A((0, .0, .028 + .035 * back))
    q = P(PB, hd=(32 - 16 * see, 10 - 22 * a * (1 - see) - 4 * see, 9 * turn), sp=(13 - 6 * see, 4 - 9 * a * (1 - see), 0), **T('L', L_, d, (.10, .85 - .5 * turn, -.35 - .5 * turn), .84, (.85, -.35, -.4)), **H('R', tuple(p), (.05, -.05, -1), (.25, .92, -.12), .30, ELB)); r = P(q, **H('R', (-.145, .02, .285), (0, 0, -1), (.36, .8, -.42), .16, (.75, -.45, -.5))); return alive(mix(q, r, see), t / T_, 2, .8)
home('polish', 8.4, polish, R='cloth', L='blade', posture='seiza', events=[(.1, 'rub'), (1.3, 'rub'), (2.55, 'rub')])

PW = P(LMB, hp=(0, -.25, -.480), hr=(12, 0, 0), sp=(20, 0, 0), hd=(38, 0, 0), fl=(.215, -.06, 0, 14, 0, 0, 0), fr=(-.27, .16, 0, -26, 0, 0, 0), kl=(20,), kr=(20,))
WHEEL = .43
def potter_wheel(t, T_=9.6):
    """palms on the wall of the bowl, its foot twice pressed, the wall drawn up to the lip twice; rests the left hand on the knee and looks at the lip. Wheel .43 in front of the root (WHEEL in src/life/hand.js)"""
    z = curve([(0, .492), (1.6, .478), (2.4, .490), (4.0, .540), (4.5, .496), (6.1, .548), (6.7, .548), (9.0, .496)], t, T_); g = float(np.interp(z, [.46, .52, .56], [.106, .151, .166])) + .010; w = plateau(t, 6.5, 8.9, .55); k = math.sin(2 * PI * 1.875 * t) * .0015; u = t / T_
    h_ = lambda S, f=0.: H(S, ((1 if S == 'L' else -1) * (g + k), WHEEL + f, z), (1, .12, .42), (.12, .90, -.32), .30, (.86, -.25, -.45)); p = P(PW, hd=(40 - 8 * w, 0, 4 * sn(u)), sp=(31 - 60 * (z - .51), 0, 1.5 * sn(u, 1, .2)), **h_('L', -.012), **h_('R', -.012))
    wet = P(p, sp=(33, 9, 0), hd=(33, 20, 0), **H('L', (.33, .20, .615), (0, 0, -1), (.2, .90, -.25), .34, (.8, -.3, -.4))); return alive(mix(p, wet, plateau(t, 6.6, 8.6, .75)), u, 3, .5, .3)
home('potter_wheel', 9.6, potter_wheel, both='clay', seat=.35, posture='seat', events=[(.1, 'wheel'), (4.8, 'wheel'), (7.5, 'cloth')], scene=[('box', (0, -.28, .31), (.16, .13, .03), 'wood'), ('rod', (0, .43, .0), (0, .43, .37), .05, 'wood'), ('rod', (0, .43, .375), (0, .43, .40), .175, 'grey'), ('rod', (0, .43, .42), (0, .43, .55), .12, 'wood'), ('rod', (.36, .17, .0), (.36, .17, .17), .11, 'black')])

GC = A((.050, .150, .610))
def glue_brush(t, T_=9.):
    """paste on a paper frame held by its handle: long soft strokes, a small turn of the left hand after each, the pot at his right"""
    ts = (.15, 1.25, 2.35, 5.9, 7.0); s = 0.
    ph = curve([(0, 0.), (.75, 1.), (1.2, 0.), (1.9, 1.), (2.35, 0.), (3.05, 1.), (3.6, .4), (5.8, 0.), (6.5, 1.), (6.95, 0.), (7.7, 1.), (8.4, .7)], t, T_); off = curve([(0, .0), (.75, 0.), (.98, 1.), (1.2, 0.), (1.9, 0.), (2.12, 1.), (2.35, 0.), (3.05, 0.), (3.4, 1.), (5.5, 1.), (5.8, 0.), (6.5, 0.), (6.72, 1.), (6.95, 0.), (7.7, 0.), (8.2, 1.), (8.7, .7)], t, T_)
    tw = curve([(0, 0.), (.75, 0.), (1.15, 9.), (1.9, 9.), (2.3, 18.), (3.1, 18.), (5.6, 2.), (6.5, 2.), (6.9, 11.), (7.7, 11.), (8.8, 0.)], t, T_); dip = plateau(t, 3.2, 5.7, .75); see = plateau(t, 7.9, 8.95, .35); a = math.radians(-24 + tw)
    tip = GC + A((-.105, -.01, .070 - .145 * ph)) + A((-.035 * off, -.01 * off, .01 * off)); hnd = tip + A((.115, 0, .085)) * A((-1, 1, 1)); u = t / T_
    p = P(SZ, sp=(11, -2, 0), hd=(26 - 5 * see, 4 - 6 * ph, 5 * see), **T('L', (.050, .145, .440), (0, .06, 1), (math.cos(a), .75 + math.sin(a), 0), .84, (.85, -.3, -.45)), **T('R', tuple(hnd), (-.80, .05, .60), (.55, .75, .35), .60, (.85, -.25, -.45), 0.))
    q = P(p, sp=(17, -9, 0), hd=(34, -24, 0), **T('R', (-.265, .150 + .012 * math.sin(2 * PI * 1.3 * t), .315 - .02 * plateau(t, 3.9, 5.0, .3)), (-.15, -.05, 1), (.70, .70, .05), .60, (.85, -.25, -.45), 0.)); return alive(mix(p, q, dip), u, 3, .8)
home('glue_brush', 9., glue_brush, R='brush', L='frame', posture='seiza', events=[(.1, 'stroke'), (1.25, 'stroke'), (2.4, 'stroke'), (4.3, 'dip'), (5.9, 'stroke'), (7.0, 'stroke')], scene=lambda t, h: [('ball', tuple(GC), .092, 'white'), ('rod', h('L', -.05), h('L', .11), .010, 'wood'), ('rod', (-.27, .19, .0), (-.27, .19, .12), .065, 'black')])

BST = (.10, 1.55, 1.95, 2.35, 3.90, 5.30, 5.60, 5.90); BO = A((-.02, .085, .375)); BN = unit(A((.20, .02, .98)))
def play_biwa(t, T_=7.4):
    """a blind man's music: the lute stands on the crossed legs, wide strokes with the whole forearm, the chin up, silences"""
    q = max(bump(((t - c + T_ / 2) % T_) - T_ / 2, 0, .20) for c in BST); up = max(bump(((t - c + T_ / 2) % T_) - T_ / 2, -.34, .28) for c in BST); s = curve([(0, 0.), (1.4, .1), (1.9, .7), (3.6, .6), (3.95, 1.), (5.1, .9), (5.6, .25)], t, T_); u = t / T_; g = BO + BN * (.40 - .10 * s) + A((.012, -.012, 0)); vib = math.sin(2 * PI * 5.5 * t) * plateau(t, 4.0, 5.1, .25)
    return alive(P(CROSS, sp=(12 + 2.5 * q, 3 * sn(u), 2.5 * sn(u, 1, .1)), hd=(-7 + 4 * q, 9 * sn(u, 1, .15), 6 * sn(u, 2, .05)), **T('L', tuple(g + BN * .006 * vib), (-BN[0], BN[1], BN[2]), (.45, .85, .0), .66, (.75, -.25, -.65), 0.), **T('R', (-.105 - .01 * up, .165, .455 + .075 * up - .085 * q), (.30, .50, .65), (.60, -.10, -.80), .60, (.9, -.15, -.3), 0.)), u, 2, 1.)
home('play_biwa', 7.4, play_biwa, R='plectrum', both='biwa', posture='cross', events=[(c, 'note') for c in BST], scene=[('ball', tuple(BO), .115, 'wood'), ('rod', tuple(BO), tuple(BO + BN * .52), .016, 'black')])
