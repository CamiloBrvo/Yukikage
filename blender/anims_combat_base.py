"""Shared ground of the fight clips: the guard (same numbers as c_idle of anims.glb), registry with weapon / partner, edge alignment, scabbard geometry. Spaces and channels: anims_combat_kit.py."""
from anims_combat_kit import *
import anims_combat_kit as K
MINE = []
S2 = lambda pos, blade, edge: dict(two=(1,), **sword(pos, blade, edge)); S1 = lambda pos, blade, edge: dict(two=(0,), **sword(pos, blade, edge))
ARM = dict(al=(3, 14, 10, 18, 12, 8, 0), ar=(3, 14, 10, 18, 12, 8, 0))
REST_POSE = P(STAND, hp=(.018, .004, -.007), hr=(0, 4, -1.6), sp=(1.5, -3, 2.2), fl=(.125, .055, 0, 14, 0, 0, 0), fr=(-.105, -.045, 0, -14, 0, 0, 0), kl=(4,), **ARM)
GUARD = fit(P(STAND, hp=(0, -.02, -.105), hr=(4, 14, 0), sp=(5, -9, 0), hd=(1, 0, 0), fl=(.13, -.27, 0, 30, 9, 0, 0), fr=(-.10, .24, 0, -4, 0, 0, 0), kl=(6,), kr=(6,), gl=(.86,), gr=(.86,), re=(-.62, -.45, -.65), le=(.55, -.35, -.75), cl=(-2, 4), cr=(-2, 4), lp=(.1, .2, .9), lw=(0,), **S2((-.025, .345, .985), (.05, .90, .43), (0, .43, -.90))), roll=0)
FR = lambda y, z=0., yaw=-4., p=0., x=-.10, toe=0.: (x, y, z, yaw, p, toe, 0); FL = lambda y, z=0., yaw=30., p=0., x=.13, toe=0.: (x, y, z, yaw, p, toe, 0)
ROLL = 34; LAG = dict(hr=-.022, hp=-.015, sp=-.008)                         # hips lead the hands


def reg(name, dur, fn, loop=False, speed=0., events=(), root=None, *, weapon='katana', hand=True, pair=None, auto=None, **extra):
    """clip() of the kit + what the pictures and the checks need. hand: True, False or t -> bool (weapon in the hand); pair: { with, at (left, forward, yaw) } the partner seen from this clip"""
    clip(name, dur, fn, loop, speed, sorted(events), root); MINE.append(name)
    CLIPS[name].update(rib=K.RIB[0], weapon=weapon, hand=hand if callable(hand) else (lambda t: hand), pair=pair, auto=not loop if auto is None else auto, solve=lambda t: solve(pose_at(name, t), name, t), move=extra.pop('move', (0, -1)), **extra)
def at(p, f, x=0.): return relative(p, (-f, 0, 0, -x))
def lunge(d, a, b): return lambda t: (d * sm(a, b, t), 0)
def steps(*k): return lambda t: (curve(k, t), 0)
def seq(keys, roll=ROLL, lag=LAG, edges=(), free=1., easy=True):
    """key poses -> clip function: edges written on the path of the blade, hands eased, elbows chosen. The first and the last pose are never touched"""
    if edges: f = honed(Keys(keys), edges); keys = [(t, P(p, rq=f(t)['rq']) if any(a - .03 < t < b + .03 for a, b in edges) else p) for t, p in keys]; roll = 0
    if easy: keys = [(t, ease(p) if 0 < i < len(keys) - 1 and p['rw'][0] > .5 else p) for i, (t, p) in enumerate(keys)]
    f = glide(Keys(fitted(keys, roll, free), lag=lag)); return honed(f, edges) if edges else f
def glide(f):
    """a foot that changes place skims the ground instead of rubbing on it"""
    def g(t):
        p = f(t); a, b = f(t - 1 / 60), f(t + 1 / 60); o = {}
        for c in ('fl', 'fr'): v = math.hypot(b[c][0] - a[c][0], b[c][1] - a[c][1]) * 30; x = p[c]; o[c] = (x[0], x[1], max(x[2], .010 * sm(.03, .12, v) + .018 * sm(.2, 1.2, v)), *x[3:]) if x[4] < 90 else x
        return P(p, **o)
    return g
def still(p, roll=24): return fit(ease(p, 1.3), roll=0)                        # a pose that is held: hands and elbows at ease
def on_blade(p, s=.62): return A(p['rp']) + s * F(q2m(p['rq']) @ GRIP_REST['R'][:, 1])
def honed(f, windows, soft=.05, most=48):
    """inside the cutting windows the edge looks exactly where the blade goes: the roll of the sword is taken from the velocity of its cutting part"""
    def g(t):
        p = f(t); w = max(plateau(t, a - soft, b + soft, soft) for a, b in windows)
        if w <= 0: return p
        h = 1 / 90; v = on_blade(f(t + h)) - on_blade(f(t - h)); M = q2m(p['rq']) @ GRIP_REST['R']; y, z = M[:, 1], M[:, 2]; v = F(v); v = v - y * (v @ y); n = np.linalg.norm(v)
        if n < .012: return p
        a = math.degrees(math.atan2(y @ np.cross(z, v / n), z @ v / n)); a = max(-most, min(most, a)) * w * sm(.012, .05, n); return P(p, rq=tuple(m2q(axis(y, a) @ q2m(p['rq']))))
    return g
def cut(name, dur, fn, root, sw, h0, h1, cancel, *more, **kw): reg(name, dur, fn, root=root, events=[(sw, 'swing'), (h0, 'hit_start'), (h1, 'hit_end'), (cancel, 'cancel'), *more], **kw)


# ------------------------------------------------------------------ bodies on the ground
def grounded(fn, dur):
    """the ground carries whatever part of the body is lowest"""
    L = []
    def g(t):
        if not L:
            n = round(dur * 30); z = [0.] * (n + 1)
            for i in range(n + 1):                                         # raising the hips bends the legs another way: a few rounds
                for _ in range(4):
                    d = max(0., -lowest(solve(add(fn(i / 30), hp=(0, 0, z[i])), '_fit')) + .004); z[i] += d
                    if d < .002: break
            L.extend([max(z[max(0, i - 1):i + 2])] for i in range(n + 1))
        return add(fn(t), hp=(0, 0, float(spline([i / 30 for i in range(len(L))], L, min(t, dur))[0])))
    return g
def down(z, f): return dict(fl=ankle('L', (.13, f, z), 4, 165), fr=ankle('R', (-.12, f - .03, z), -6, 165))
LOOSE = dict(two=(0,), lw=(0,), rw=(0,), rs=(0,), ls=(0,), gl=(.25,), gr=(.35,))
KNEEL = P(STAND, hp=(.0, -.10, -.50), hr=(-2, 4, 0), sp=(26, 0, -4), hd=(44, 0, -6), kl=(8,), kr=(8,), al=(4, 12, 6, 14, 10, 0, 0), ar=(6, 14, 6, 14, 10, 0, 0), rp=(-.34, .10, .5), lp=(.05, .20, .9), **{**LOOSE, **down(.075, -.46)})
PRONE = P(KNEEL, hp=(-.03, .33, -.815), hr=(84, 0, 5), sp=(4, 6, -4), hd=euler_of(Rx(math.radians(82)) @ Rz(math.radians(58))), fl=ankle('L', (.15, -.45, .085), -12, 158), fr=ankle('R', (-.13, -.43, .075), 8, 163), kl=(12,), kr=(6,), al=(-6, 34, -70, 46, -40, 0, 0), ar=(8, 138, 0, 22, -70, 0, 0), cl=(6, 0), cr=(10, 0))
SUPINE = P(KNEEL, hp=(.0, -.30, -.82), hr=(-86, 0, 2), sp=(-3, 3, 2), hd=euler_of(Rx(math.radians(-74)) @ Rz(math.radians(-24))), fl=ankle('L', (.17, .48, .09), 18, -58), fr=ankle('R', (-.15, .40, .10), -14, -50), kl=(14,), kr=(16,), al=(4, 58, -20, 30, -40, 0, 0), ar=(10, 74, -10, 38, -40, 0, 0), cl=(4, 0), cr=(4, 0))


# ------------------------------------------------------------------ scabbard
def mouth(hp, hr):
    """(mouth of the scabbard, direction from the mouth to its tip, edge side) in author space for a pose of the hips"""
    H = eul(*hr); return F(HEAD['hips'] + F(hp) + H @ (SAYA_P - HEAD['hips'])), F(H @ SAYA_R[:, 1]), F(H @ SAYA_R[:, 2])
def through(s, D, E, hp, hr, up=(0, 0, 0)):
    """right hand holding the katana whose blade passes through the mouth `s` metres in front of the grip, with the direction D (in author space, relative to the hips) and the edge E"""
    M, ax, ez = mouth(hp, hr); D = unit(D); return dict(rp=tuple(M + A(up) - D * s), rq=grip('R', D, E), rw=(1,), rs=(1,))
def turned(v, hr): return F(eul(*hr) @ F(v))
def entering(pull, D1, E1, hp, hr, roll=0., full=.72, straight=.36):
    """the tip is in: the blade slides through the mouth and lines up with the scabbard as it goes in. roll: how far the scabbard and the sword are turned outwards together (degrees, edge up = 0), as iaido does to spare the wrist"""
    M, ax, ez = mouth(hp, hr); w = 1 - sm(straight, full, pull); a, b = frame(D1, E1), frame(ax, F(axis(F(ax), roll) @ F(ez))); m = slerp(a, b, w); D, E = m[:, 1], m[:, 2]; return dict(rp=tuple(M - D * (-GRIP_IN_SAYA + pull)), rq=grip('R', D, E), rw=(1,), rs=(1,))
def rolled(D, up, deg):
    """edge direction: `up` turned by deg about the blade (author space)"""
    y, z = unit(D), unit(up); return F(axis(F(y), deg) @ frame(F(y), F(z))[:, 2])
def blend(a, b, w):
    """between two hand targets of the right hand"""
    return dict(rp=tuple(x + (y - x) * w for x, y in zip(a['rp'], b['rp'])), rq=tuple(m2q(slerp(q2m(a['rq']), q2m(b['rq']), w))), rw=(a['rw'][0] + (b['rw'][0] - a['rw'][0]) * w,))
def tup(p): return dict(rp=p['rp'], rq=p['rq'], rw=(np.atleast_1d(p['rw'])[0],), rs=(np.atleast_1d(p.get('rs', 1.))[0],))
