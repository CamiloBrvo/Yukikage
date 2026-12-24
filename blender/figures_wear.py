"""Clothes of the people kit (see figures_core.py). Cloth is woven in neutral greys with its pattern in light and dark: the game multiplies the zones MAIN / SECOND / ACCENT / INNER by a colour.
The shapes of figures_kit are captured as dense grids, get large folds, crumples and seams, then become light meshes with normal maps in three levels.
items: out_<name> (OUTFITS), hands"""
import math, os, sys, types
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_lib as H, hero_kit as K, hero_face as FA, hero_cloth as HC, hero_shoulder as SHO, hero_gear as HG, hero_hand as HD, figures_core as Q, figures_kit as FK
from human_lib import V, F, ss, mix, bump, rgb, unit, TAU, spline, project, noise, fbm, curve
from hero_kit import v2
from figures_core import gp, tp, fp, KP, FREE, MAIN, SECOND, ACCENT, HAIR, SKIN, INNER, CL, SK
BODY = H.Body(); FACE = FA.HeroFace(); FK.use(FACE, BODY, None)
torso = lambda P: BODY(np.array(P, F), arms=False); one = lambda b: (lambda P: H.one(P, b)); w_sl = lambda P: SHO.w_sh(P, True); w_bd = lambda P: SHO.w_sh(P)


# ---------------------------------------------------------------- capture of the shapes of figures_kit
class Cap:
    def __init__(s, P, closed, w, out, isl, disp, caps): s.P0, s.closed, s.w, s.out, s.isl, s.disp, s.caps, s.mir = np.asarray(P, float), closed, w, out, isl, disp, caps, False; s.P, s.T = s.P0.reshape(-1, 3), np.zeros((0, 3), int)
    def mirror(s): c = Cap(s.P0, s.closed, s.w, s.out, s.isl, s.disp, s.caps); c.mir = True; return c
def capture(fn, *a, **k):
    old, ob = FK.sheet, H.share_normals; FK.sheet = lambda P, mat, paint=None, closed=False, th=0, hem=None, w=None, out=None, isl=None, crease=50, dens=1, caps=(False, False), disp=None, uvscale=1, tint=1: Cap(P, closed, w, out, isl, disp, caps); H.share_normals = lambda q, *z: q
    try: r = fn((1, 1, 1), *a, **k)
    finally: FK.sheet, H.share_normals = old, ob
    r = r[0] if isinstance(r, tuple) else r; return r if isinstance(r, list) else [r]


def up1(G, n, ax, closed=False):
    """smooth resampling along one axis (Catmull-Rom)"""
    m = G.shape[ax]
    if m >= n: return G
    G = np.moveaxis(G, ax, 0); x = np.arange(n) * m / n if closed else np.linspace(0, m - 1, n); i = np.minimum(np.floor(x).astype(int), m - 1 if closed else m - 2); t = (x - i)[(slice(None),) + (None,) * (G.ndim - 1)]
    g = (lambda j: G[j % m]) if closed else (lambda j: np.where(((j < 0) | (j > m - 1))[(slice(None),) + (None,) * (G.ndim - 1)], 2 * G[np.clip(j, 0, m - 1)] - G[np.clip(np.where(j < 0, 1, m - 2), 0, m - 1)], G[np.clip(j, 0, m - 1)]))
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return np.moveaxis(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3), 0, ax)
def dense(G, r=90, c=110, closed=False): return up1(up1(G, r, 0), c, 1, closed)
def outw(G, ref): r = G.mean(1, keepdims=True) if ref is None else ref(G) if callable(ref) else np.asarray(ref, float); N = H._grid_normals(G, False); return N * (1 if ((G - r) * N).sum() > 0 else -1)
def crumple(G, closed=False, ref=None, amp=.004, f=(16, 5), seed=1, edge=.0, fine=.0010):
    """irregular folds: ridged noise stretched along the fall of the cloth, plus fine wrinkles that only the normal map keeps"""
    U, W = Q.cum(G, closed, 1)[:G.shape[1]], Q.cum(G, closed, 0); u, v = np.meshgrid(U, W); L = U[-1] * (1 + 1 / len(U)) if closed else 1.; X = np.stack([np.sin(u / L * TAU) * L / TAU, np.cos(u / L * TAU) * L / TAU, v], -1).reshape(-1, 3) if closed else np.stack([u, u * 0, v], -1).reshape(-1, 3); wv = .035 * noise(X, 6, seed + 9)[:, None] * V(1, .3, .5)
    a = 1 - np.abs(noise(X + wv, V(f[0], f[0], f[1]), seed)) * 1.8; b = 1 - np.abs(noise(X + wv, V(f[0] * 2.3, f[0] * 2.3, f[1] * 1.9), seed + 3)) * 1.8; c = 1 - np.abs(noise(X + wv * 2, V(75, 75, 42), seed + 5)) * 2; h = amp * (np.clip(a, -.2, 1) ** 2 * 1.2 + .5 * np.clip(b, -.2, 1) ** 2 - .5) + fine * np.clip(c, 0, 1); h = h.reshape(G.shape[:2]); e = 1.
    if edge: e = ss(0, edge, W)[:, None] * ss(0, edge, W[-1] - W)[:, None]
    return G + outw(G, ref) * (h * e)[..., None]


Z0 = dict(bodice=MAIN, eri=ACCENT, eri2=ACCENT, under=INNER, under2=INNER, sash=ACCENT, knot2=ACCENT, end0=ACCENT, end1=ACCENT, obi=SECOND)
RC = dict(bodice=((17, 9), (8, 5), (5, 3)), eri=((22, 5), (9, 3), None), eri2=((22, 5), (9, 3), None), under=((20, 5), None, None), under2=((20, 5), None, None), robe=((21, 44), (9, 20), (5, 10)), skirt=((11, 38), (6, 20), (3, 10)), coat=((18, 9), (9, 5), (5, 3)), obi=((9, 34), (4, 16), (2, 9)), sash=((5, 30), (3, 14), (2, 7)), end0=((7, 4), (3, 2), None), end1=((7, 4), (3, 2), None), hakP=((6, 36), (4, 18), (3, 9)), hakL=((17, 22), (9, 13), (5, 7)), shawl=((14, 38), (7, 18), (4, 9)), scarfA=((13, 32), (6, 15), (3, 8)), scarfB=((9, 28), (5, 14), None), shin=((14, 14), (6, 8), (3, 5)), garter=((5, 12), None, None), tail=((10, 7), (5, 3), None))
def nape(G, over):
    """the two halves of a collar meet behind the neck without a notch"""
    G = up1(G, 40, 0).copy(); i = np.arange(len(G)); k = np.exp(-(i / 4.) ** 2)[:, None]; G -= V(0, .9, .3) * (k * .005 * over)[..., None]; m = np.exp(-(i / 3.) ** 2)[:, None]; G[..., 0] -= m * G[0, :, 0]; return G
def hide(L):
    """the shirt under a coat keeps only what the opening shows"""
    for k in L:
        for p in k.each():
            if p.isl == 'bodice': c = p.P[p.T].mean(1); p.cull((c[:, 1] < -.03) & (np.abs(c[:, 0]) < .105))
    return L
def conv(L, p, zone=None, rc=None, amp=.0035, f=(16, 5), th=.0045, seed=1, dens=None, fine=.0009, isl=None, w=None, hem=1, edge=.0, nd=None, cav=1.2):
    """captured shapes -> KP. p: painter or {island: painter}"""
    out = []
    for c in L:
        if isinstance(c, Cap) and not c.mir and c.isl in ('eri', 'eri2', 'under', 'under2'): c.P0 = nape(c.P0, c.isl[-1] == '2')
        if not isinstance(c, Cap): c.mat = CL; out.append(KP([c], (zone if isinstance(zone, int) else (zone or {}).get(c.isl, Z0.get(c.isl, ACCENT))))); continue
        if c.mir: out.append(out[-1].mirror() if out[-1] is not None else None); continue
        G = c.P0
        if c.isl == 'scarfB': c.out = lambda P: P.mean(0, keepdims=True)
        if c.disp is not None: G = G + outw(G, c.out) * np.asarray(c.disp)[..., None]
        if c.isl in ('robe', 'skirt'): t = np.linspace(0, 1, len(G))[:, None] * np.abs(G[0, 0, 2] - G[-1].mean(0)[2]); k = 1 - .13 * ss(.055, 0, t); G = np.stack([G[..., 0] * k, .008 + (G[..., 1] - .008) * k, G[..., 2]], -1)
        if c.isl == 'skirt_': c.isl = 'skirt'
        if SAYA and c.isl == 'skirt': G = FK.clear_saya(G, .034)
        if c.isl == 'bodice': G = G.copy(); m = (G[:, 0, 1] > 0) * ss(1.495, 1.475, G[:, 0, 2]); G[:, 0, 0] = G[:, 0, 0] * (1 - m) - .001 * m
        n = nd or {'eri': (60, 5), 'eri2': (60, 5), 'under': (40, 5), 'under2': (40, 5), 'end0': (24, 9), 'end1': (24, 9), 'garter': (9, 40), 'sash': (12, 110), 'obi': (34, 130), 'robe': (120, 170), 'skirt': (80, 160), 'hakL': (120, 84), 'hakP': (50, 120)}.get(c.isl, (80, 84)); G = dense(G, *n, c.closed); band = c.isl[:3] in ('eri', 'und', 'end', 'sas', 'gar'); G = crumple(G, c.closed, c.out, amp * (.22 if band else 1), f, seed, edge, fine * (.4 if band else 1)); P = p.get(c.isl, p.get('*')) if isinstance(p, dict) else p; r = (rc or {}).get(c.isl) or RC.get(c.isl) or RC['bodice']
        if P is None: continue
        z = zone if isinstance(zone, int) else (zone or {}).get(c.isl, Z0.get(c.isl, MAIN)); out.append(gp(G, P, r, z, c.closed, th=0 if band or c.isl in ('hakL', 'hakP', 'obi') else th, hem=hem, w=w or (w_bd if c.isl in ('bodice', 'coat', 'eri', 'eri2', 'under', 'under2') else c.w), out=c.out, isl=isl or c.isl, dens=dens or .85, caps=c.caps, cav=cav))
    return [o for o in out if o is not None]


# ---------------------------------------------------------------- cloth and patterns (neutral)
def fab(base='cfcfcf', dark='5e5e5e', fade='f4f4f4', pat=None, wv=1., scale=8, hemc=None, dirt=.0, rough=.9, pitch=.0032, cavk=1.25):
    def ex(q, c, h):
        if pat is not None: c, h = pat(q, c, h)
        if hemc is not None: e = np.minimum(q.st[:, 1].max() - q.st[:, 1], np.minimum(q.st[:, 0], q.st[:, 0].max() - q.st[:, 0]) * 1.); c = c * (1 - .28 * bump(e, hemc, .0016))[:, None]; h = h - .0005 * bump(e, hemc, .0015)
        if dirt: c = mix(c, c * V(.62, .54, .46), dirt * ss(.75, .15, q.P[:, 2]) * np.clip(.55 + .7 * fbm(q.P, 14, 8), 0, 1))
        return c, h
    return HC.fabric(rgb(base), rgb(dark), rgb(fade), None, ex, scale=scale, wv=wv, cavk=cavk, rough=rough, pitch=pitch)
uv = lambda q: q.st.T
def lay(c, m, k): return c * (1 + (k - 1) * np.clip(m, 0, 1))[:, None]
def stripes(pitch=.022, w=.30, k=.45, ax=0, double=False):
    def f(q, c, h): x = q.st[:, ax] / pitch; d = np.abs(x % 1 - .5); m = ss(w * .5 + .03, w * .5 - .03, d); m = np.maximum(m, ss(.05, .02, np.abs(d - .36)) * .7) if double else m; return lay(c, m, k), h
    return f
def plaid(pitch=.034, k=.55):
    def f(q, c, h): u, v = uv(q); a, b = [ss(.21, .17, np.abs(x / pitch % 1 - .5)) for x in (u, v)]; t = [bump(np.abs(x / pitch % 1 - .5), .36, .02) for x in (u, v)]; return lay(lay(lay(c, a, k), b, k), np.maximum(*t), .8), h
    return f
def kasuri(k=1.55, s=.030):
    """splashed crosses"""
    def f(q, c, h): u, v = uv(q); i = np.floor(v / s); x, y = (u / s + .5 * (i % 2)) % 1 - .5, v / s % 1 - .5; j = .02 * noise(np.stack([u * 900, v * 60, u * 0], 1), 1, 3); m = np.maximum(ss(.24, .20, np.abs(x) + j) * ss(.055, .035, np.abs(y)), ss(.055, .035, np.abs(x)) * ss(.24, .20, np.abs(y) + j)); return lay(c * .78, m, k), h
    return f
def dots(s=.022, r=.24, k=1.5):
    def f(q, c, h): u, v = uv(q); i = np.floor(v / s); d = np.hypot((u / s + .5 * (i % 2)) % 1 - .5, v / s % 1 - .5); return lay(c * .8, ss(r + .03, r - .03, d), k), h
    return f
def waves(s=.040, k=1.5):
    """seigaiha"""
    def f(q, c, h):
        u, v = uv(q); m = np.zeros(len(u))
        done = np.zeros(len(u), bool)
        for dj in (1, 0, -1): j = np.floor(v / (s * .25)) + dj; x = (u / s + .5 * (j % 2)) % 1 - .5; y = v / s - j * .25; r = np.hypot(x, y); a = (r < .5) & (y > -.5) & ~done; m = np.where(a, np.maximum.reduce([bump(r, z, .028) for z in (.47, .33, .19)]), m); done |= a
        return lay(c * .78, m, k), h
    return f
def leaves(s=.044, k=1.5):
    """asanoha, hemp leaf"""
    def f(q, c, h):
        u, v = uv(q); m = 0; a = [V(math.cos(t), math.sin(t)) for t in (math.pi / 6, math.pi / 2, 5 * math.pi / 6)]; p = np.stack([u, v], 1) / s
        for d in a: m = np.maximum(m, ss(.055, .025, np.abs((p @ d) % 1 - .5)))
        for t in (0, math.pi / 3, -math.pi / 3): m = np.maximum(m, .8 * ss(.05, .022, np.abs((p @ V(math.cos(t), math.sin(t)) * 1.732) % 1 - .5)))
        return lay(c * .8, m, k), h
    return f
def quilt(s=.030):
    def f(q, c, h): u, v = uv(q); g, e = np.abs((u + v) / s % 1 - .5) * 2, np.abs((u - v) / s % 1 - .5) * 2; m = np.maximum(ss(.90, .98, g) * (np.sin((u - v) * 1200) > -.3), ss(.90, .98, e) * (np.sin((u + v) * 1200) > -.3)); return lay(c, m, 1.35), h + .0016 * (np.minimum(1 - g ** 4, 1 - e ** 4)) - .0004 * m
    return f
def sprays(s=.13, k=1.65, seed=1, zlo=None):
    """scattered plum blossoms on twigs, denser towards the hem when zlo is given"""
    def f(q, c, h):
        st = q.st / s; i = np.floor(st); M = np.zeros(len(st)); L = np.zeros(len(st)); tw = bump(np.abs(noise(np.c_[q.st * 9, q.st[:, :1] * 0], 1, seed + 6)), 0, .022) * ss(.0, .25, noise(np.c_[q.st * 5, q.st[:, :1] * 0], 1, seed + 8)); dn = 1. if zlo is None else ss(zlo, .10, q.P[:, 2]) * .9 + .1
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                j = i + V(dx, dy); r_ = lambda n: .5 + .5 * noise(np.c_[j * 3.71 + n, j[:, :1] * 0 + seed], 1.13, seed + n)
                for b in range(2): o = st - j - V(.5, .5) - (np.stack([r_(2 + b), r_(5 + b)], 1) - .5) * 1.4; r = np.hypot(*o.T); a = np.arctan2(o[:, 1], o[:, 0]) + r_(8) * 9; R = (.13 + .13 * r_(9 + b)) * (.70 + .30 * np.abs(np.cos(a * 2.5))); on = r_(12 + b) < .35 + .4 * dn; M = np.maximum(M, ss(R, R * .85, r) * on * (1 - .45 * bump(np.cos(a * 5), -1, .5) * ss(.02, .1, r))); L = np.maximum(L, ss(.045, .025, r) * on)
        c = lay(c * .74, np.maximum(M, tw * .5 * dn), k); return lay(c, L, .62), h + .00015 * M
    return f
def patches(k=.62, seed=3, s=.17, thr=.35):
    def f(q, c, h): i = np.floor(q.st / s + .18 * np.sin(q.st[:, ::-1] * 40)); r_ = noise(np.c_[i * 3.3, i[:, :1] * 0 + seed], 1.1, seed); on = r_ > thr; g = np.abs((q.st / s + .18 * np.sin(q.st[:, ::-1] * 40)) % 1 - .5).max(1); m = on * ss(.42, .40, g); t = on * bump(g, .385, .010) * (np.sin(q.st.sum(1) * 900) > 0); return lay(lay(c, m, k + .5 * np.abs(r_)), t, 1.7), h + .0006 * m
    return f
def both(*fs):
    def f(q, c, h):
        for g in fs: c, h = g(q, c, h)
        return c, h
    return f
def strawp(tone='c2a266', dark='5b4524', frayd=.16, rows=0, dens=230):
    """bundles of rice straw hanging down; broken ends"""
    t, d = rgb(tone), rgb(dark)
    @v2
    def p(q):
        u, v = q.st.T; X = lambda a, b, s: noise(np.stack([u * a, v * b, u * 0], 1), 1, s); n, m, l = X(dens, 5, 1), X(dens * 2.4, 9, 2), X(45, 4, 3); c = t[None] * (.72 + .30 * n + .14 * m + .16 * l)[:, None]; c = mix(c, d[None], .65 * ss(-.05, -.55, n + .3 * l)); r = q.r; e = 1.
        if rows: k = q.r * rows; r = k % 1; c = c * (1 - .45 * ss(.10, .0, r) * (k > .5))[:, None]
        c = c * (1 - .30 * ss(.12, .0, q.r))[:, None]; a = np.where(q.r > 1 - frayd * np.clip(.45 + .75 * X(dens * 1.3, .1, 7) + .3 * X(60, .1, 8), 0, 1), 0., 1.) if frayd else 1.
        return dict(col=np.clip(c, 0, 1), h=.0011 * n + .0006 * m, rough=.85, a=a)
    return p
def leather(tone='6b4a30'):
    @v2
    def p(q): n = fbm(q.P, 18, 3); c = rgb(tone)[None] * (1 + .30 * n + .16 * q.cav)[:, None]; b = ss(.25, .75, fbm(q.P, 32, 9)) * .55; c = mix(c, rgb('1c130d')[None], b); return dict(col=np.clip(c, 0, 1), h=.0003 * fbm(q.P, 420, 2), rough=.55 + .2 * b)
    return p
def fur(tone='6a5038', tip='b79c74', dark='22180f', under=False, shag=.030):
    t, tp_, d = rgb(tone), rgb(tip), rgb(dark)
    @v2
    def p(q):
        u, v = q.st.T; w = .012 * noise(np.stack([u * 14, v * 14, u * 0], 1), 1, 5); n = noise(np.stack([(u + w) * 520, v * 26, u * 0], 1), 1, 1); m = noise(np.stack([(u + w * 2) * 130, v * 20, u * 0], 1), 1, 2); k = (v / shag + 1.5 * noise(np.stack([u * 38, v * 9, u * 0], 1), 1, 4) + .5 * noise(np.stack([u * 150, v * 6, u * 0], 1), 1, 6)) % 1; c = mix(t[None] * (1 + .3 * n + .2 * m)[:, None], tp_[None], np.clip(ss(.45, .95, k) * (.5 + .7 * n), 0, .9)); c = mix(c, d[None], np.clip(ss(.30, .0, k) * .8 - .3 * n, 0, .8)); e = np.minimum.reduce([v, v.max() - v, u, u.max() - u]); a = 1. if under else np.where((n * .5 + .5 * m) > .10 - .5 * ss(.2, .9, k) + .8 * ss(.012, 0., e), 1., 0.); return dict(col=np.clip(c, 0, 1), h=.0012 * n + .0010 * m + .002 * k, rough=.88, a=a)
    return p
def lacquer(tone='26262b', lace='a63a2c', rows=6, cell=.022, gold=None):
    """rows of lacquered scales tied with silk cords"""
    t, l = rgb(tone), rgb(lace)
    @v2
    def p(q):
        u, v = q.st.T; k = q.r * rows; r = k % 1; x = np.abs(u / cell % 1 - .5) * 2; n = fbm(q.P, 45, 2); c = t[None] * (1 + .5 * n)[:, None]; m = (ss(.62, .55, np.abs(x - .5) * 2.6) * ss(.94, .88, r) * ss(.40, .46, r)); c = mix(c, l[None] * (.75 + .5 * np.abs(np.sin(v * 1500)))[:, None], m); w = ss(.955, .99, r) * np.clip(.5 + 1.2 * fbm(q.P, 90, 7), 0, 1); c = mix(c, rgb('8c6a48')[None], w * .6); c = c * (1 - .55 * ss(.09, 0, r) * (k > .3))[:, None]; mt = np.zeros(len(u))
        if gold: e = np.minimum.reduce([q.st[:, 0], u.max() - u, v, v.max() - v]); g = ss(.007, .006, e); c = mix(c, rgb(gold)[None], g); mt = g * .8
        return dict(col=np.clip(c, 0, 1), rough=np.clip(.34 + .45 * m + .3 * w, 0, 1), metal=mt, h=.0030 * ss(0, 1, r) * (r < .97) - .0006 * ss(.93, 1, x) * (1 - m) + .0010 * m)
    return p


SAYA, LQ = False, lacquer                                                           # figures_foes: room for a scabbard at the left hip; other lacquer
# ---------------------------------------------------------------- pieces
def robe(p, zone=MAIN, amp=.0035, seed=1, rc=None, isl='robe', **k): return conv(capture(FK.robe, n=120, m=70, isl='robe', **k), p, zone, rc and {'robe': rc}, amp, (13, 3.2), th=.0055, seed=seed, isl=isl)
def lap(o, line):
    """a collar crossed at the throat: the lower band disappears under the upper one instead of coming out on the other side"""
    for k in o if line else ():
        for p in k.each():
            if p.isl in ('eri', 'under', 'under2'): p.cull(p.P[p.T].mean(1)[:, 2] > (1.372 if p.isl == 'eri' else 1.395))
    return o
def deeper(o, d=.0055):
    """the under layer (zone INNER) sits deeper in the front, so that the collars do not cut through each other"""
    done = set()
    for k in o:
        if k.zone != INNER: continue
        for q in k.lods:
            if q is None or id(q) in done: continue
            done.add(id(q)); P = q.P = np.array(q.P, float); P[:, 1] += d * ss(.02, -.05, P[:, 1]) * ss(1.50, 1.44, P[:, 2])
    return o
def bodice(p, eri, under=None, zones=None, amp=.0032, off=.008, seed=2, fold=.004, line=None, wd=.019): return lap(deeper(conv(capture(lambda c: FK.bodice(c, c, c if under is not None else None, off=off, rows=66, cols=30, fold=fold, line=line, wd=wd)), {'bodice': p, 'eri': eri, 'eri2': eri, 'under': under, 'under2': under}, zones, None, amp, (15, 9), th=0, seed=seed)), line)
SL = dict(short=[(.205, .0640), (.232, .066), (.246, .0650)], long=[(.22, .0625), (.275, .0610), (.32, .0615), (.37, .0625), (.42, .0620), (.46, .0620), (.492, .0630)], tight=[(.23, .056), (.275, .0535), (.32, .052), (.37, .049), (.42, .043), (.46, .038), (.510, .035)], wide=[(.22, .0650), (.275, .0680), (.32, .0720), (.37, .0760), (.42, .0790), (.455, .0800), (.492, .0800)])
def sleeves(p, kind='wide', zone=MAIN, pocket=None, grow=0., seed=1, end=None, isl='sleeve', amp=1., rc=((15, 16), (7, 9), (4, 6)), lining=True):
    """soft tube with rings at the elbow and a hanging pocket"""
    k = np.array([(-.055, .034), (-.030, .0475), (.0, .0565), (.03, .0605), (.07, .0625), (.12, .0635), (.17, .0625)] + SL[kind]); pk = pocket if pocket is not None else dict(short=.006, long=.012, tight=0, wide=.070)[kind]; e = end or k[-1, 0]; S = np.linspace(k[0, 0], e, 110); C_ = 96; r = up1(np.interp(S, k[:, 0], k[:, 1])[:, None], 110, 0); r = np.convolve(np.pad(r[:, 0], 6, 'edge'), np.ones(13) / 13, 'valid')[:, None] + grow * ss(-.06, -.02, S)[:, None]; a = np.arange(C_) / C_ * TAU; s = S[:, None]
    ph = s * 58 + 1.6 * np.sin(a + 1 + seed) + 1.2 * np.sin(2 * a + s * 22 + seed * 2); f = amp * ((np.abs(np.sin(ph * .5)) ** .7 - .6) * .0085 * ss(0, .06, s - k[0, 0]) * (.40 + .60 * np.cos(a - 2.5) ** 2) * (1 + .7 * bump(s, .27, .06)) + .0024 * np.sin(a * 5 - s * 60 + seed)); f *= ss(e + .002, e - .035, s) * .8 + .2; f = f + pk * ss(.20, .40, s) * np.maximum(-np.cos(a - .25), 0) ** 1.35
    if grow > .003 and kind != 'tight': grow = grow
    G = HG._tube(S, r + f, a); q = gp(crumple(G, True, None, .0022, (16, 9), seed, fine=.0010), p, rc, zone, True, th=.0045, hem=2, th1=True, w=w_sl, isl=isl, dens=.85, caps=(True, False), cav=1.2); return [q, q.mirror()] + core(p, zone) + (bare_arm(e - .07) if e < .45 else [])
def obi(p, z0=.955, z1=1.075, off=.034, turns=3, zone=SECOND, seed=1, rows=34):
    n = 140; a = np.arange(n) / n * TAU; t = np.linspace(0, 1, rows); fo = np.array([.0050 * (np.abs(np.sin(math.pi * (turns * t_ + .30 * np.sin(a * 2 + seed) + .16 * np.sin(a * 5 + 4 * t_)))) ** .6 - .4) for t_ in t]) if turns else .0012 * np.sin(a * 3 + t[:, None] * 7); o = off + .004 * np.sin(t * math.pi)[:, None] ** .5 + fo; o[0] = o[-1] = off - .012; G = FK.ring(np.linspace(z0, z1, rows), o, n); G[..., 2] += .006 * np.sin(a - .6); return [gp(G, p, ((10, 34), (4, 16), (2, 9)), zone, True, w=H.w_torso, isl='obi', dens=.9, cav=1.2)]
def sash(p, zone=ACCENT, **k): return conv(capture(FK.sash, **k), p, zone)
def rope(z=1.012, off=.044, tone='b39458', knot=True):
    a = np.linspace(0, TAU, 41); o = []; pr = ropep(tone)
    for dz in (-.008, .008): q = FK.ring(np.array([z + dz]), np.array([off]), 40)[0]; q = np.vstack([q, q[:1]]); q[:, 2] += .008 * np.sin(a + .9); o.append(tp(np.c_[q, np.full(41, .0080)], 6, pr, 2 if dz > 0 else 1, FREE, H.w_torso, 'rope', n1=4))
    c = V(.045, -.178, z)
    if knot: o += [tp([(*(c + V(-.02, .006, 0)), .006), (*(c + V(-.008, -.006, .003)), .015), (*(c + V(.010, -.006, -.003)), .015), (*(c + V(.02, .006, 0)), .006)], 7, pr, 2, FREE, one('hips'), 'rknot', step=1)] + [tp(np.c_[spline([c, c + V(sx * .5, -.012, -.05), c + V(sx, -.012, -L)], 7), np.r_[np.full(6, .0070), .010]], 6, pr, 2, FREE, lambda P: H.w_coat(P, .15), 'rend', up=(0, 1, 0), caps=(False, True)) for sx, L in ((-.02, .14), (.026, .17))]
    return o
def ropep(tone='b39458'):
    @v2
    def p(q): u, v = q.st.T; x = np.sin((v * 210 + q.c * TAU)); n = noise(np.stack([u * 500, v * 120, u * 0], 1), 1, 2); return dict(col=np.clip(rgb(tone)[None] * (.86 + .22 * x + .15 * n)[:, None], 0, 1), h=.0012 * x, rough=.9)
    return p
def trousers(p, kind='straight', zone=SECOND, grow=0., amp=.0035, seed=4, sc=1.):
    sh = dict(straight=FK.STRAIGHT, lean=FK.LEAN, balloon=FK.BALLOON)[kind]; return conv(capture(FK.trousers, sh, M=40, IN=9, saya=False, grow=grow, amp=sc), p, zone, None, amp, (15, 5.5), seed=seed, dens=.7)
def hakama(p, zone=SECOND, hem=.10, spread=1.):
    """wide pleated trousers: seven knife pleats in front, open legs"""
    n = 132; a = np.arange(n) / n * TAU; t = np.linspace(0, 1, 84)[:, None]; z = 1.055 - (1.055 - hem) * t; saw = lambda x: (x % 1) - .5; pl = np.where(np.cos(a) > 0, saw(np.sin(a) * 4.0 + .5 * np.sign(np.sin(a)) * 0), .6 * saw(np.sin(a) * 2.5)); k = ss(.05, 1, t) ** .7; rx, ry = .150 + .034 * bump(t, .16, .15) + .098 * k * spread, .116 + .028 * bump(t, .16, .15) + .092 * k * spread; d = (.006 + .020 * k) * pl + .006 * k * np.sin(a * 6 + 1) - .030 * k * ss(.35, 1, t) * (bump(np.sin(a), 0, .13))
    G = np.stack([(rx + d) * np.sin(a) , .010 - (ry + d) * np.cos(a), np.broadcast_to(z, (84, n)) - .012 * np.cos(a) * t], -1); w = lambda P: FK.w_robe(P, .055, .13); q = gp(crumple(G, True, None, .0030, (12, 2.6), 6), p, ((17, 44), (8, 22), (4, 11)), zone, True, th=.005, hem=1, w=w, isl='hakama', dens=.8, cav=1.2); z = np.linspace(1.030, 1.085, 14); W = FK.ring(z, np.r_[.022, np.full(12, .038), .022] + .0016 * np.sin(np.arange(14) * 1.4), 100); o = [q, gp(W, p, ((4, 30), (2, 14), None), zone, True, w=H.w_torso, isl='hakw', dens=.8)]; c = V(0, -.172, 1.055)
    for s in (1, -1): b = spline([c, c + V(s * .040, -.012, .012), c + V(s * .058, -.004, -.004), c + V(s * .034, -.012, -.010), c], 13); o.append(gp(b[:, None] + np.stack([0 * np.linspace(-1, 1, 5), .003 * np.cos(np.linspace(-1, 1, 5) * 3), .012 * np.linspace(-1, 1, 5)], -1)[None], p, ((13, 4), (5, 2)), zone, w=one('hips'), isl='hakb', out=V(0, 0, 1.05)))
    for s, L in ((1, .30), (-1, .27)): b = spline([c, c + V(s * .022, -.016, -L * .4), c + V(s * .030, -.034, -L)], 14); o.append(gp(b[:, None] + np.stack([.013 * np.linspace(-1, 1, 5), .003 * np.cos(np.linspace(-1, 1, 5) * 3), 0 * np.linspace(-1, 1, 5)], -1)[None], p, ((7, 3), (3, 2)), zone, w=lambda P: H.w_coat(P, .3), isl='hake', out=V(0, 0, .9)))
    return o
def core(p, zone=MAIN):
    """what one sees through the gap under the armpit"""
    f = lambda P: BODY(np.array(P, F)) + .0025; P, T = H.surface_nets(f, H.axis(.03, .30, .012), H.axis(-.16, .16, .012), H.axis(1.10, 1.52, .012)); k = P[T].mean(1); T = T[(k[:, 0] > .095) & (k[:, 0] < .285) & (k[:, 2] < 1.475) & (k[:, 2] > 1.12) & ~((k[:, 2] > 1.44) & (k[:, 0] < .12))]; st = lambda P, T: np.stack([np.where(P[T][:, :, 1].mean(1)[:, None] > 0, .45, 0) + P[T][:, :, 0], P[T][:, :, 2]], -1); q = fp(f, P, T, (190, 90, None), p, st, lambda P: SHO.w_sh(P), zone, isl='core', dens=.5); return [q, q.mirror()]
def bare_arm(s0=.16):
    a = np.arange(40) / 40 * TAU; S = np.linspace(s0, .385, 40); r = curve([(.0, .054), (.12, .050), (.20, .046), (.275, .0415), (.31, .0432), (.35, .0438), (.385, .0408)])(S)[:, :1] + 0 * a; q = gp(HG._tube(S, r, a), skinp(dirt=0), ((9, 12), (4, 7), (3, 5)), SKIN, True, w=w_sl, isl='arm', dens=.45, mat=SK); return [q, q.mirror()]
def waist(off, *a, **k):
    """the skirt of a coat leaves the chest without a step"""
    L = capture(*a, **k)
    for c in L: P = c.P0; m = ss(.90, 1.0, P[..., 2])[..., None]; q = project(torso, P, off + .005, 8); q[..., 2] = P[..., 2]; c.P0 = P * (1 - m) + q * m; c.isl = 'skirt_' if off < .05 else c.isl
    return L
def coat(p, front=.075, hem=.62, zone=MAIN, grow=.012, wide=.62, off=.024, eri=None, top=True, sewn=True, seed=5, erizone=ACCENT, fold=.8, ew=.024):
    """open jacket: bodice, short skirt, collar band down to the hem"""
    L = capture(FK.coat_top, off=off, front=front, th=.005, tear=0, rows=66, cols=30, arm_out=-.004 if sewn else .006)
    if sewn: G = L[0].P0; u = np.linspace(0, 1, 30)[None]; d = BODY(G.reshape(-1, 3).astype(F)).reshape(66, 30); L[0].P0 = project(BODY, G, np.minimum(d, off + (.006 - off) * ss(.45, 1, u) + 0 * d), 6)
    L[1] = L[0].mirror(); o = conv(L, p, zone, None, .0034, (14, 8), th=.0055, seed=seed); a0 = math.degrees(math.asin(min(.95, front / .19))); o += conv(waist(off, FK.coat_skirt, a0=a0, a1=360 - a0, hem=hem, rise=0, torn=0, n=120, m=50, grow=grow + off * .55, wide=wide, saya=False, k=11, z0=1.045, fold=fold, follow=.92), p, zone, None, .0034, (12, 3.5), th=.006, seed=seed + 1)
    if eri is not None:
        L = [(0, .098, 1.492), (.050, .072, 1.496), (.077, .010, 1.484), (.080, -.050, 1.432), (front + .004, -.10, 1.30), (front + .002, -.11, 1.15), (front + .004, -.11, 1.03)]; N = FK.band.__globals__; c = project(BODY, spline(L, 50), off + .009); c = np.vstack([c[:3], [c[i - 3:i + 4].mean(0) for i in range(3, 47)], c[47:]]); Nn = unit(H.grad(BODY, c.astype(np.float32))); T = unit(np.gradient(c, axis=0)); B = unit(np.cross(T, Nn)); k = np.linspace(-1, 1, 7); pr = np.array([-.008, .001, .003, .0035, .003, .001, -.008]); G = c[:, None] + B[:, None] * (ew * k)[None, :, None] + Nn[:, None] * pr[None, :, None]; z = np.linspace(1.02, hem + .012, 26); tt = np.clip((1.045 - z) / .55, 0, 1); a = math.radians(a0); rx, ry = .166 + grow + off * .55 + .108 * wide * tt ** .62 + .016 * bump(tt, .18, .15), .124 + grow + off * .55 + .124 * wide * tt ** .8; g2 = np.stack([(rx + .008) * math.sin(a), .006 - (ry + .012 + .016 * tt) * math.cos(a), z], 1); E = V(1, 0, 0) * .9 + V(0, -.3, 0); g2 = np.vstack([c[-1] + (g2[0] - c[-1]) * V(1, 1, 0) * ss(0, .1, 0), g2[1:]]) if False else g2; G2 = g2[:, None] + unit(E)[None, None] * (ew * k)[None, :, None] * -1 + V(0, -1, 0)[None, None] * pr[None, :, None]
        q = gp(np.concatenate([G[:-1], G2]), eri, ((24, 5), (9, 3), (5, 2)), erizone, w=lambda P: np.where((P[:, 2] > 1.035)[:, None], w_bd(P), H.w_coat(P, .92)), isl='cer', out=V(0, .01, 1.2), th=0); o += [q, q.mirror()]
    return o
def panel(p, z0, z1, a=70, off=.0, zone=INNER, isl='apron', gx=.016, seed=7, th=.003, fold=.7, rc=((14, 18), (6, 8), (3, 4)), wide=1., w=None):
    """apron: front part of a robe a little further out"""
    G = capture(FK.robe, hem=z1, top=z0, n=70, m=60, a0=-a, over=2 * a - 360, rx=(.170 + gx, .204 + gx, .186 * wide + gx, .182 * wide + gx), ry=(.128 + gx, .154 + gx, .154 + gx, .156 + gx), k=7, fold=fold, slit=0)[0].P0; return [gp(crumple(dense(G, 80, 90), False, V(0, 0, .8), .0030, (12, 3.4), seed), p, rc, zone, th=th, hem=1, w=w or (lambda P: FK.w_robe(P)), out=lambda P: P * V(0, 0, 1), isl=isl, dens=.85, cav=1.2)]
def bib(p, z0=1.03, z1=1.36, wx=.10, off=.030, zone=INNER, isl='bib', straps=True):
    x = np.linspace(-1, 1, 40); z = np.linspace(z1, z0, 50); W = np.interp(z, [z0, z0 + .12, z1], [wx * 1.25, wx * 1.1, wx * .72]); G = np.stack([W[:, None] * x, np.full((50, 40), -.13), np.broadcast_to(z[:, None], (50, 40))], -1); G = project(torso, G, off, 8); G[..., 2] = z[:, None]; o = [gp(crumple(G, False, V(0, 0, 1.2), .0028, (14, 7), 3), p, ((10, 11), (5, 5), (3, 3)), zone, th=.003, hem=1, w=lambda P: H.w_torso(P), out=V(0, 0, 1.2), isl=isl, dens=.85)]
    if straps:
        q = spline([(wx * .68, -.12, z1 - .006), (.085, -.07, 1.435), (.088, .0, 1.482), (.075, .07, 1.450), (.0, .13, 1.28), (-.05, .13, 1.08), (-.07, .12, .99)], 28); c = project(BODY, q, off + .004); N = unit(H.grad(BODY, c.astype(F))); T = unit(np.gradient(c, axis=0)); B = np.cross(T, N); k = np.linspace(-1, 1, 3); s = gp(c[:, None] + B[:, None] * (.012 * k)[None, :, None] + N[:, None] * np.array([-.003, .002, -.003])[None, :, None], p, ((18, 3), (8, 2), None), zone, w=w_bd, out=V(0, 0, 1.25), isl='strap'); o += [s, s.mirror()]
    return o
def tasuki(p, zone=ACCENT):
    """cord that ties the sleeves back: crosses between the shoulders"""
    q = spline([(-.150, -.02, 1.33), (-.140, -.085, 1.40), (-.105, -.055, 1.475), (-.06, .06, 1.478), (.02, .13, 1.36), (.10, .095, 1.28), (.152, .02, 1.26), (.155, -.05, 1.33), (.140, -.085, 1.40), (.105, -.055, 1.475), (.06, .06, 1.478), (-.02, .135, 1.36), (-.10, .095, 1.28), (-.152, .02, 1.26), (-.150, -.02, 1.33)], 90); c = project(BODY, q, .020)
    for _ in range(3): c = (np.roll(c[:-1], 1, 0) + 2 * c[:-1] + np.roll(c[:-1], -1, 0)) / 4; c = np.vstack([c, c[:1]])
    N = unit(H.grad(BODY, c.astype(F))); T = unit(np.gradient(c, axis=0)); B = unit(np.cross(T, N)); k = np.linspace(-1, 1, 3); return [gp(c[:, None] + B[:, None] * (.011 * k)[None, :, None] + N[:, None] * np.array([-.005, .003, -.005])[None, :, None], p, ((56, 3), (24, 2), None), zone, w=w_bd, out=V(0, 0, 1.36), isl='tasuki')]


def shins(p=None, zone=FREE, z0=.392, garter=None):
    a = np.arange(64) / 64 * TAU; rows = []; pitch = .033
    for z in np.linspace(z0, .062, 110): rx, ry, oy = FK.CALF(z); c = FK.KN + (FK.AN - FK.KN) * (FK.KN[2] - z) / (FK.KN[2] - FK.AN[2]); d = .0042 + (HG.wrap_h(np.full(64, z0 - z), a, pitch, 11) if p is None else .002 + .0018 * np.sin(z * 170 + 2 * np.sin(a + 1)) * ss(.2, .08, z)); rows.append(np.stack([c[0] + (rx + d) * np.sin(a), c[1] + oy - (ry + d) * np.cos(a), np.full(64, z)], 1))
    q = gp(np.array(rows), p or HG.wrap_paint(pitch, 11, z0 - .062), ((14, 14), (6, 8), (3, 5)), zone, True, w=lambda P: H.w_leg(P, knee=.05), isl='shin', dens=.7); o = [q, q.mirror()]
    if garter is not None: g = np.array([np.stack([.105 + (.060 + d + .0014 * np.sin(a * 7 + i)) * np.sin(a), .015 - (.067 + d + .0014 * np.sin(a * 7 + i)) * np.cos(a), np.full(64, z) + .003 * np.sin(a * 2)], 1) for i, (z, d) in enumerate(((z0 - .004, -.005), (z0 - .008, .005), (z0 - .015, .0075), (z0 - .022, .005), (z0 - .027, -.005)))]); q = gp(g, garter, ((5, 14), None, None), ACCENT, True, w=lambda P: H.w_leg(P, knee=.05), isl='garter'); o += [q, q.mirror()]
    return o
def skinp(nail=True, dirt=.12):
    """bare skin, white base: tinted by the tone of the face"""
    @v2
    def p(q): n = fbm(q.P, 40, 2); c = V(1, 1, 1)[None] * (.95 + .06 * n)[:, None]; k = bump(q.P[:, 2], .50, .05) * .5 + ss(.03, .0, q.P[:, 2]) * .6 + ss(-.10, -.18, q.P[:, 1]) * .4; c = mix(c, V(.95, .70, .60)[None], np.clip(k, 0, 1) * .7); c = mix(c, V(.5, .42, .36)[None], dirt * np.clip(.4 + fbm(q.P, 22, 6), 0, 1) * ss(.2, .02, q.P[:, 2])); return dict(col=np.clip(c, 0, 1), h=.00005 * noise(q.P, 900, 3), rough=.60)
    return p
def bare_leg(top=.62):
    f = lambda P: H.smin(H.smin(H.rcone(P, (.094, .002, .75), (.098, -.010, .505), .074, .050), H.rcone(P, (.098, -.006, .505), (.101, .020, .33), .047, .051), .03), H.smin(H.rcone(P, (.101, .020, .33), (.104, .024, .10), .048, .031), H.ell(P, (.098, -.044, .500), (.030, .020, .034)), .03), .03); rows = []; a = np.arange(48) / 48 * TAU
    for z in np.linspace(top, .085, 60): k = np.clip((z - .1) / .4, 0, 1); c = V(.103 - .006 * k, .016 - .02 * k, z); d = np.stack([np.sin(a), -np.cos(a), a * 0], 1); r = np.full(48, .05); [r.__iadd__(-np.clip(f((c + d * r[:, None]).astype(F)), -.02, .02) * .9) for _ in range(14)]; rows.append(c + d * r[:, None])
    q = gp(np.array(rows), skinp(), ((12, 12), (5, 7), (3, 5)), SKIN, True, w=lambda P: H.w_leg(P), isl='leg', dens=.45, mat=SK); return [q, q.mirror()]
def bare_field(P):
    d = FK.foot_field(P) if False else H.smin(H.smin(H.rcone(P, (.104, .024, .135), (.104, .022, .060), .029, .032), H.ell(P, (.104, .047, .046), (.029, .034, .034)), .02), H.rcone(P, (.105, .005, .060), (.108, -.085, .034), .030, .017), .03); d = H.smin(d, H.ell(P, (.110, -.090, .033), (.040, .055, .017)), .022)
    for i, (x, y, r) in enumerate(((.086, -.158, .0125), (.1035, -.160, .0095), (.1175, -.153, .0088), (.130, -.143, .0082), (.141, -.130, .0078))): d = H.smin(d, H.rcone(P, (x + .004 * (i > 0), y + .04, .033), (x, y, .0275), r * .95, r), .006)
    return H.smax(d, .0195 - P[:, 2], .006)
def feet(kind='tabi', zone=INNER, sole='zori'):
    """kind: tabi (split sock, zone), bare; sole: zori, waraji (straw ropes), geta (wood), boot (straw snow boots)"""
    o = []; w = lambda P: H.w_leg(P)
    if sole != 'boot':
        f = bare_field if kind == 'bare' else FK.foot_field; P, T = H.surface_nets(f, H.axis(.05, .17, .004), H.axis(-.21, .10, .004), H.axis(.0, .14, .0035)); lst = lambda P, T: np.stack([P[T][:, :, 1] + 1, P[T][:, :, 2] + np.where(P[T][:, :, 0].mean(1) > .106, .2, 0)[:, None]], -1); seam = fab('dedede', '8a8a8a', pat=lambda q, c, h: (lay(c, bump(q.P[:, 0], .1065, .0018) * (q.P[:, 1] < -.10), .35), h)); q = fp(f, P, T, (400 if kind == 'bare' else 260, 100, 36), skinp() if kind == 'bare' else seam, lst, w, SKIN if kind == 'bare' else zone, mat=SK if kind == 'bare' else CL, isl='foot', dens=.55)
        for l in q.each(): l.cull(l.P[l.T][:, :, 2].max(1) < .128)
        o.append(q)
        n = 36; a = np.arange(n) / n * TAU; y = -.064 + .150 * np.cos(a); hw = curve([(-.214, .012), (-.200, .038), (-.150, .050), (-.09, .048), (-.02, .041), (.04, .038), (.075, .028), (.086, .010)]); wd = sole == 'geta'; x = .1065 + np.sign(np.sin(a)) * (hw(y)[:, 0] if not wd else np.full(n, .046)) * np.abs(np.sin(a)) ** (.35 if not wd else .22); c = V(.108, -.064, 0); prof = ((.95, .000), (1.05, .004), (1.07, .010), (1.05, .017), (.94, .0205)); dz = 0; rows = np.array([np.stack([c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * (1 + (k - 1) * .5), np.full(n, z + dz)], 1) for k, z in prof]); wood = v2(lambda q: dict(col=np.clip(rgb('9b7448')[None] * (1 + .25 * noise(q.P * V(260, 9, 60), 1, 2) + .15 * noise(q.P * V(60, 4, 20), 1, 4))[:, None], 0, 1), rough=.6)); st = ropep('b99a5c') if sole == 'waraji' else v2(lambda q: dict(col=np.clip(rgb('b7995e')[None] * (.85 + .2 * np.sin(q.P[:, 1] * 900) + .12 * noise(q.P, 300, 1))[:, None], 0, 1), h=.0006 * np.sin(q.P[:, 1] * 900), rough=.9)); o.append(gp(rows, wood if wd else st, ((5, 18), (3, 10), None), FREE, True, w=w, isl='sole', dens=.4, caps=(True, True), crease=50))
        rp = lambda pts, r, m, col, z=ACCENT, lv=1: o.append(tp(np.c_[project(f, spline(pts, m), .0035, 6), np.full(m, r)], 5, col, lv, z, w, 'thong', up=(0, .3, 1))); col = ropep('c4a565') if sole == 'waraji' else (.8, .8, .8); z = FREE if sole == 'waraji' else ACCENT
        rp([(.0965, -.132, .042), (.092, -.100, .058), (.076, -.055, .056), (.066, -.022, .022)], .0055, 7, col, z); rp([(.0965, -.132, .042), (.114, -.098, .058), (.136, -.055, .052), (.146, -.030, .022)], .0055, 7, col, z)
        if sole == 'waraji': rp([(.143, .030, .024), (.140, .010, .075), (.120, -.022, .104), (.090, -.022, .104), (.069, .010, .078), (.070, .050, .070), (.104, .083, .068), (.138, .050, .072), (.140, .015, .080)], .0048, 14, col, FREE)
    else:
        f = lambda P: H.smax(H.smin(H.smin(H.rcone(P, (.104, .020, .34), (.104, .022, .075), .066, .050), H.rcone(P, (.105, .02, .062), (.110, -.120, .048), .050, .044), .05), H.ell(P, (.110, -.145, .040), (.044, .050, .034)), .03), .004 - P[:, 2], .01); g = lambda P: f(P) - .0022 * np.sin(P[:, 2] * 260) * ss(.06, .1, P[:, 2]); P, T = H.surface_nets(g, H.axis(.02, .19, .0045), H.axis(-.23, .11, .0045), H.axis(-.01, .33, .0045)); lst = lambda P, T: np.stack([np.where(np.abs(P[T][:, :, 0] - .106).mean(1)[:, None] > .018, P[T][:, :, 1] + 1 + .4 * (P[T][:, :, 0].mean(1) > .106)[:, None], P[T][:, :, 0] + 1.7 + .12 * (P[T][:, :, 1].mean(1) > 0)[:, None]), P[T][:, :, 2] + np.where((P[T][:, :, 2].max(1) < .035), P[T][:, :, 1].mean(1) * 0, 0)[:, None]], -1)
        @v2
        def bp(q): z = q.P[:, 2]; a = np.arctan2(q.P[:, 0] - .105, q.P[:, 1] - .02); s = np.sin(z * 620 + 1.2 * np.sign(np.sin(a * 24))); n = noise(np.stack([a * 40, z * 26, a * 0], 1), 1, 2); return dict(col=np.clip(rgb('b99a5e')[None] * (.80 + .16 * s + .22 * n)[:, None], 0, 1), h=.0012 * s + .0006 * n, rough=.9)
        q = fp(g, P, T, (420, 130, 44), bp, lst, w, FREE, isl='boot', dens=.45)
        for l in q.each(): l.cull(l.P[l.T][:, :, 2].min(1) < .318)
        o.append(q); a = np.linspace(0, TAU, 21); o.append(tp(np.stack([.104 + .072 * np.sin(a), .020 - .072 * np.cos(a), .318 + .004 * np.sin(a * 9), np.full(21, .010)], 1), 6, strawp(frayd=0), 2, FREE, w, 'brim', n1=4)); o += [tp(np.stack([.104 + .063 * np.sin(a), .021 - .063 * np.cos(a), .205 + .004 * np.sin(a * 3), np.full(21, .0048)], 1), 4, ropep('8f7142'), 1, FREE, w, 'btie')]
    return o + [q.mirror() for q in o]
def cape(p, reach=.20, zf=1.05, zb=1.02, zone=MAIN, off=.034, a0=0, a1=360, amp=1., seed=5, isl='shawl', top=1.505, rc=None, th=.004, folds=9, yf=.16, yb=.175, crumb=.0035, pw=3., w=None):
    return conv(capture(FK.mantle, reach=reach, zf=zf, zb=zb, off=off, n=130, m=70, a0=a0, a1=a1, amp=amp, seed=seed, top=top, folds=folds, yf=yf, yb=yb, pw=pw, w=w), p, zone, rc and {'shawl': rc}, crumb, (12, 4.5), th=th, seed=seed, isl=isl)
def scarf(p, zone=ACCENT, **k): return conv(capture(FK.roll, n=90, m=40, **k), p, zone, None, .003, (14, 14))
def bigbow(p, zone=SECOND, tails=0., z=1.115, s=1.):
    w = H.w_torso; g = np.array([[V(x * s, .122 + d + q * .004 - .10 * abs(x) ** 1.5, z + h * k * s) for k, q in ((-1, 0), (-.5, 2), (0, 3), (.5, 2), (1, 0))] for x, h, d in ((-.112, .066, .006), (-.085, .076, .024), (-.035, .050, .026), (0, .032, .020), (.035, .050, .026), (.085, .076, .024), (.112, .066, .006))]); o = [gp(crumple(dense(g, 60, 40), False, V(0, 0, z), .0035, (14, 14), 4), p, ((13, 7), (6, 3), (3, 2)), zone, th=.012, hem=1, th1=True, w=w, out=V(0, 0, z), isl='bow')]; o.append(tp([(0, .120, z - .055, .018, .012), (0, .152, z - .042, .022, .012), (0, .165, z, .022, .010), (0, .152, z + .042, .022, .012), (0, .120, z + .055, .018, .012)], 8, p, 2, zone, w, 'bowk', up=(0, 1, 0), step=1))
    for sd in ((1, -1) if tails else ()): q = spline([(sd * .020, .150, z), (sd * .045, .185, z - tails * .35), (sd * .052, .190, z - tails)], 40); k = np.linspace(-1, 1, 24); o.append(gp(crumple(q[:, None] + np.stack([.046 * k, .006 * np.cos(k * 5), k * 0], -1)[None], False, V(0, 0, .8), .002, (14, 5), 5), p, ((9, 6), (4, 3), (2, 2)), zone, th=.004, w=lambda P: H.w_coat(P, .55), out=V(0, 0, .8), isl='bowt'))
    return o
def blob(c, r, p, zone=FREE, w=one('chest'), isl='blob', e=.55, rc=((9, 14), (5, 8), (3, 5)), amp=.004, seed=1, rot=0., dens=.7):
    """soft box: bundle, basket, box"""
    u, v = np.meshgrid(np.arange(72) / 72 * TAU, np.linspace(-1.45, 1.45, 48)); s = lambda x: np.sign(x) * np.abs(x) ** e; X = np.stack([s(np.cos(v)) * s(np.sin(u)) * r[0], -s(np.cos(v)) * s(np.cos(u)) * r[1], -s(np.sin(v)) * r[2]], -1); R = H.rotm(rot, 0, 0); G = X @ R.T + V(*c); return gp(crumple(G, True, None, amp, (13, 13), seed) if amp else G, p, rc, zone, True, w=w, isl=isl, dens=dens, caps=(True, True), out=V(*c))


# ---------------------------------------------------------------- outfits
PL = fab(); PLd = fab('b4b4b4', '4a4a4a', 'e2e2e2')
def farmer():
    """quilted jacket, patched trousers, straw raincoat, straw boots"""
    o = hide(bodice(fab(pat=quilt(.034), hemc=.012), fab('9a9a9a', '404040'), None, off=.020)) + sleeves(fab(pat=quilt(.034), hemc=.012), 'long', grow=.010) + coat(fab(pat=quilt(.034), hemc=.012, dirt=.3), front=.012, hem=.70, off=.024)[2:] + rope() + trousers(fab(pat=both(stripes(.012, .4, .82), patches()), dirt=.6)) + feet(sole='boot'); s = strawp(frayd=.22); w = lambda P: H.w_arm(P)
    return o + cape(strawp(frayd=.20), .235, .99, .93, FREE, .044, amp=1.5, seed=3, isl='mino1', rc=((8, 30), (5, 16), (3, 9)), th=0, folds=17, crumb=.007) + cape(strawp('d0b174', frayd=.35), .13, 1.24, 1.20, FREE, .060, amp=1.2, seed=8, isl='mino2', rc=((7, 30), (4, 15), None), th=0, folds=21, crumb=.007) + scarf(ropep('c9aa68'), FREE, h=1.508, r=(.018, .018), rad=(.090, .098))
def merchant():
    """silk kimono under an open jacket with cords"""
    return hide(bodice(fab(pat=stripes(.010, .45, .72)), fab('8a8a8a', '3c3c3c'), fab('ececec', '9a9a9a'), {'eri': SECOND, 'eri2': SECOND, 'bodice': SECOND}, off=.008)) + robe(fab(pat=stripes(.010, .45, .72), hemc=.010), SECOND, hem=.085, k=9) + obi(fab('c8c8c8', '555555', pat=plaid(.020, .6)), .955, 1.03, .030, 2, ACCENT) + coat(fab(hemc=.012), .072, .50, MAIN, .016, .75, .024, PLd) + sleeves(fab(hemc=.012), 'wide', pocket=.085, grow=.004) + haorihimo() + feet('tabi', INNER, 'zori')
def haorihimo():
    c = V(0, -.182, 1.165); o = [tp(np.c_[spline([(s * .070, -.150, 1.20), (s * .045, -.180, 1.165), (s * .012, -.186, 1.160)], 7), np.full(7, .0042)], 5, ropep('d8d8d8'), 1, ACCENT, H.w_torso, 'himo') for s in (1, -1)]; return o + [tp([(0, -.186, 1.172, .004), (0, -.189, 1.160, .0095), (0, -.187, 1.148, .005), (0, -.185, 1.110, .0065), (0, -.184, 1.075, .0085)], 6, ropep('e6e6e6'), 2, ACCENT, H.w_torso, 'tassel', step=1, up=(0, 1, 0))]
def monk():
    """black robe, ochre kesa over the left shoulder, prayer beads"""
    g = FK.cloth; p = fab(hemc=.012, dirt=.25); o = bodice(p, PLd, fab('ececec', '9a9a9a'), off=.012) + robe(p, hem=.095, rx=(.166, .200, .196, .196), ry=(.124, .148, .160, .170), k=10) + sleeves(p, 'wide', pocket=.10, grow=.006)
    grid_ = lambda q, c, h: (lay(c, np.maximum(bump(np.abs(q.st[:, 0] / .115 % 1 - .5), .5, .035), bump(np.abs(q.st[:, 1] / .150 % 1 - .5), .5, .028)), .5), h - .0008 * np.maximum(bump(np.abs(q.st[:, 0] / .115 % 1 - .5), .5, .012), bump(np.abs(q.st[:, 1] / .150 % 1 - .5), .5, .010))); och = fab(pat=grid_, hemc=.012); o += robe(och, SECOND, hem=.40, top=1.075, a0=-62, over=30, rx=(.182, .226, .230, .232), ry=(.153, .180, .194, .200), k=9, slit=.05, z_keys=(1.07, .80, .45, .38), isl='kesa', rc=((13, 40), (6, 20), (3, 10)), seed=4)
    path = [(-.150, .0, 1.085), (-.110, -.105, 1.130), (-.020, -.130, 1.235), (.070, -.105, 1.370), (.105, -.020, 1.490), (.085, .070, 1.440), (.0, .125, 1.290), (-.100, .105, 1.150), (-.150, .0, 1.085)]; n = 130; c = spline(path, n + 1)[:-1]
    for _ in range(4): c = project(torso, c, .037); c = (np.roll(c, 4, 0) + np.roll(c, 2, 0) + 2 * c + np.roll(c, -2, 0) + np.roll(c, -4, 0)) / 6
    T = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); N = unit(H.grad(BODY, c.astype(F))); B = unit(np.cross(T, N)); k = np.linspace(-1, 1, 40); G = c[:, None] + B[:, None] * (k * .080)[None, :, None]; G = project(torso, G, .037, 5); G += N[:, None] * (.0055 * np.sin(k * 8 + np.arange(n)[:, None] * .04) + .0045 * np.sin(k * 15 + np.arange(n)[:, None] * .02))[..., None]; G[:, [0, -1]] -= N[:, None] * .016; o.append(gp(crumple(np.swapaxes(G, 0, 1), True, V(0, .01, 1.28), .003, (12, 14), 6), och, ((9, 40), (4, 20), (3, 10)), SECOND, True, w=lambda P: H.w_arm(P, shoulder=(.02, .16)), out=V(0, .01, 1.28), isl='kband', cav=1.2))
    q = spline([(0, .085, 1.505), (.070, .040, 1.512), (.088, -.050, 1.440), (.072, -.120, 1.330), (.030, -.150, 1.215), (0, -.155, 1.185), (-.030, -.150, 1.215), (-.072, -.120, 1.330), (-.088, -.050, 1.440), (-.070, .040, 1.512), (0, .085, 1.505)], 93)[:-1]; q = project(BODY, q, .050, 5)
    for _ in range(6): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    r = .0055 + .0052 * np.abs(np.sin(np.arange(92) * math.pi / 2 + .5)) ; b = np.c_[q, r]; bead = v2(lambda q: dict(col=np.clip(rgb('5a2c18')[None] * (.75 + .5 * np.abs(np.sin(q.r * 46 * math.pi)))[:, None], 0, 1), rough=.3)); o.append(tp(np.vstack([b, b[:1]]), 6, bead, 2, FREE, lambda P: H.w_arm(P, shoulder=(.05, .20)), 'beads', n1=3, step=4)); return o + feet('tabi', INNER, 'zori')
def miko():
    p = fab('f0f0f0', 'a2a6b4', hemc=.012); return bodice(p, fab('f0f0f0', 'a2a6b4'), fab('c43a2e', '7c1f1a'), {'under': FREE, 'under2': FREE, 'eri': MAIN, 'eri2': MAIN}, off=.010) + sleeves(p, 'wide', pocket=.125, grow=.006) + redcord() + hakama(fab(pat=lambda q, c, h: (c, h), hemc=.014), SECOND) + feet('tabi', MAIN, 'zori')
def redcord():
    a = np.arange(40) / 40 * TAU; o = []
    for s in (1,): G = HG._tube(np.array([.462, .470]), .0885 + .125 * np.maximum(-np.cos(a - .25), 0) ** 1.35 + 0 * np.ones((2, 1)) * a[None], a)[0]; o.append(tp(np.c_[np.vstack([G, G[:1]]), np.full(41, .0026)], 4, (1, 1, 1), 1, SECOND, w_sl, 'cord'))
    return o + [q.mirror() for q in o]
def fisherman():
    """short open jacket, belly band, bare legs, straw skirt, waraji"""
    p = fab(pat=waves(.044, 1.55), hemc=.012, dirt=.3); return hide(conv(capture(lambda c: FK.bodice(c, c, None, off=.006, rows=66, cols=30)), {'bodice': fab('e0e0e0', '8c8c8c', pat=stripes(.05, .06, .8, 1)), 'eri': None}, INNER, None, .003, (15, 9), th=0)) + coat(p, .058, .66, MAIN, .010, .55, .022, fab('9a9a9a', '3c3c3c', pat=stripes(.026, .5, .55, 1))) + sleeves(p, 'long', grow=.008, end=.43) + rope(1.0, .050) + panel(strawp(frayd=.3), 1.0, .56, 100, gx=.004, zone=FREE, isl='koshi', th=0, fold=.8, rc=((8, 22), (4, 11), (2, 6)), w=lambda P: H.w_coat(P, .95)) + trousers(fab('d8d8d8', '707070', dirt=.3), 'lean', SECOND, sc=.8) + shins(garter=PLd) + feet('bare', INNER, 'waraji')
def innkeeper():
    """working kimono with tied sleeves, long apron"""
    p = fab(pat=kasuri(1.6), hemc=.012); return bodice(p, fab('8c8c8c', '3a3a3a'), fab('ececec', '9a9a9a'), None, off=.008) + sleeves(p, 'wide', pocket=.030, end=.37, grow=.004) + robe(p, hem=.085, k=9) + obi(fab('c0c0c0', '4c4c4c', pat=stripes(.030, .3, .6, 1)), .985, 1.115, .028, 2) + panel(fab('e4e4e4', '8f8f8f', pat=stripes(.004, .5, .94), hemc=.012), 1.02, .33, 72, gx=.016) + tasuki(fab('d6d6d6', '6a6a6a')) + bigbow(fab('c0c0c0', '4c4c4c', pat=stripes(.030, .3, .6, 1)), SECOND, 0, 1.06, .8) + feet('tabi', INNER, 'zori')
def blacksmith():
    """short sleeves, scorched leather apron with bib, wrapped shins"""
    p = fab('b8b8b8', '3e3e3e', dirt=.3, hemc=.010); return bodice(p, PLd, None, off=.008) + sleeves(p, 'short', grow=.002, seed=3) + trousers(fab(pat=patches(.7, 6), dirt=.7), 'straight') + shins(garter=PLd) + panel(leather(), 1.045, .42, 66, gx=.034, fold=.5, seed=9, zone=FREE, th=.005) + bib(leather(), 1.0, 1.35, .105, .024, FREE) + obi(fab('c0c0c0', '4c4c4c'), .965, 1.05, .031, 3) + sash(PLd, z=1.0, off=.041, h=.010) + feet('tabi', INNER, 'waraji')
def guard():
    """village guard: lacquered breastplate, shoulder plates, short skirt of plates, sash of office, wrapped shins"""
    p = fab(hemc=.012); lq = LQ(); o = bodice(p, PLd, None, off=.008) + sleeves(p, 'tight', grow=.004) + trousers(fab('c4c4c4', '505050', pat=dots(.030, .16, 1.4), dirt=.5), 'balloon') + shins(garter=PLd) + feet('tabi', INNER, 'waraji'); z = np.linspace(1.335, .985, 56); st = np.abs((np.linspace(0, 6, 56)) % 1); rf = .026 + .006 * st + .010 * bump(z, 1.20, .12); rf[0] = .012; G = FK.ring(z, np.array([rf + .008 * bump(z, 1.0, .03)] * 1)[0], 120); a = np.arange(120) / 120 * TAU; o.append(gp(G, LQ(rows=6), ((13, 34), (6, 18), (3, 10)), FREE, True, w=lambda P: H.w_torso(P), isl='dou', dens=.8))
    for s, y0 in ((1, -.13), (-1, .13)): x = np.linspace(-1, 1, 40); zz = np.linspace(1.425, 1.31, 30); W = np.interp(zz, [1.31, 1.36, 1.425], [.135, .112, .088]); g = np.stack([W[:, None] * x, np.full((30, 40), y0), np.broadcast_to(zz[:, None], (30, 40))], -1); g = project(torso, g, .030, 8); g[..., 2] = zz[:, None]; o.append(gp(g, LQ(rows=2, gold='b08d4a'), ((6, 12), (3, 6), (2, 4)), FREE, th=.006, w=lambda P: H.w_torso(P), out=V(0, 0, 1.36), isl='mune' + 'fb'[s < 0], dens=.8))
    q = spline([(.070, -.12, 1.418), (.092, -.06, 1.47), (.094, .01, 1.492), (.088, .07, 1.465), (.072, .12, 1.418)], 20); c = project(BODY, q, .026); N = unit(H.grad(BODY, c.astype(F))); B = unit(np.cross(unit(np.gradient(c, axis=0)), N)); k = np.linspace(-1, 1, 5); sp = gp(c[:, None] + B[:, None] * (.017 * k)[None, :, None] + N[:, None] * np.array([-.006, .003, .004, .003, -.006])[None, :, None], fab('b0b0b0', '404040'), ((9, 5), (5, 3), None), ACCENT, w=w_bd, out=V(0, 0, 1.3), isl='wata'); o += [sp, sp.mirror()]
    for i, d in enumerate((0, 58, 122, 180, 238, 302)): aa = np.radians(np.linspace(d - 25, d + 25, 26)); t = np.linspace(0, 1, 36)[:, None]; r = np.stack([(.182 + .052 * t) * np.sin(aa), .008 - (.146 + .058 * t) * np.cos(aa), np.broadcast_to(1.0 - .235 * t, (36, 26))], -1); o.append(gp(FK.clear_saya(r, .034) if SAYA else r, LQ(rows=4), ((9, 7), (4, 4), (2, 3)), FREE, th=.005, w=lambda P: H.w_coat(P, .9), out=V(0, 0, .88), isl='kusa', dens=.7))
    A = np.radians(np.linspace(-78, 78, 40)); S = np.linspace(-.045, .165, 44); G = HG._tube(S, .083 + .010 * np.linspace(0, 1, 44)[:, None] + .004 * (np.linspace(0, 5, 44) % 1)[:, None] + .006 * (1 - np.cos(A)), A); sd = gp(G, LQ(rows=5, gold='b08d4a'), ((11, 11), (5, 6), (3, 4)), FREE, th=.005, w=lambda P: H.w_arm(P, True) * .55 + H.w_arm(P) * .45, isl='sode', dens=.8, out=lambda P: np.repeat(HG._tube(S, np.zeros((44, 1)), A[:1])[:, :1], 2, 1)[:P.shape[0]].mean(1, keepdims=True) if P.shape[0] == 44 else P.mean((0, 1), keepdims=True) - H.OUT * .12); o += [sd, sd.mirror()]
    return o + sash(fab('d6d6d6', '6a6a6a'), z=1.005, off=.052, h=.024, ends=((-.030, .24), (.014, .30)))
def musician():
    """long silk kimono with plum branches, dark collar set back, wide stiff belt with a drum bow and long ends"""
    p = fab('d8d8d8', '6e6e6e', pat=sprays(.12, 1.7, 2, 1.1), hemc=.010, wv=.5, rough=.72); b = fab('b8b8b8', '5a5a5a', pat=both(leaves(.034, 1.5), stripes(.09, .10, 1.5, 1)), wv=.6, rough=.62); return bodice(p, fab('f0f0f0', 'a0a0a0'), fab('c23a34', '7a1c1c'), {'eri': INNER, 'eri2': INNER, 'under': FREE, 'under2': FREE}, off=.009) + sleeves(p, 'wide', pocket=.150, grow=.002, seed=2) + robe(p, hem=.040, k=8, rx=(.158, .190, .172, .196), ry=(.120, .146, .146, .176), slit=.03, seed=3) + robe(fab('c23a34', '7a1c1c'), FREE, hem=.030, top=.42, rx=(.15, .15, .160, .186), ry=(.13, .13, .136, .166), z_keys=(1.02, .8, .45, .03), k=6, rc=((6, 30), (3, 14), None), isl='juban') + obi(b, .985, 1.175, .028, 0) + sash(fab('d43a30', '8c1f1a'), ACCENT, z=1.085, off=.036, h=.007, knot=(.0, -.165), ends=((-.02, .05), (.02, .06))) + bigbow(b, SECOND, .46, 1.10, 1.12) + feet('tabi', INNER, 'zori')
def traveller():
    """striped travelling cape, tucked trousers, bundle and rolled mat on the back, gourd"""
    p = fab(pat=stripes(.026, .32, .42, 0, True), hemc=.012, dirt=.2); w = one('chest'); o = bodice(PLd, PL, None, {'bodice': SECOND, 'eri': INNER, 'eri2': INNER}, off=.008) + sleeves(PLd, 'tight', SECOND) + trousers(fab(pat=stripes(.010, .4, .8), dirt=.6), 'lean', SECOND) + coat(PLd, .02, .68, SECOND, .004, .5, .012)[2:] + sash(PL, z=1.0, off=.040) + shins(garter=PLd) + feet('tabi', INNER, 'waraji') + cape(p, .30, .86, .80, MAIN, .036, amp=1.2, seed=5, a0=10, a1=350, rc=((17, 38), (8, 19), (4, 10)), folds=11, yf=.175, yb=.20) + scarf(fab('c8c8c8', '505050', hemc=.01), ACCENT, h=1.515, r=(.024, .028))
    f = fab('d0d0d0', '585858', pat=dots(.036, .20, 1.5)); o += [blob((0, .245, 1.30), (.155, .082, .105), f, ACCENT, w, 'pack', .72, amp=.007), tp(np.c_[np.array([(-.20, .235, 1.435), (-.19, .235, 1.435), (0, .238, 1.435), (.19, .235, 1.435), (.20, .235, 1.435)]), [.030, .044, .046, .044, .030]], 12, strawp('b89a5c', frayd=0, dens=120), 2, FREE, w, 'mat', step=1, n1=7)]
    for s in (1, -1): o += [tp(np.c_[spline([(s * .13, .235, 1.40), (s * .12, .13, 1.50), (s * .098, .01, 1.530), (s * .085, -.11, 1.44), (s * .03, -.196, 1.31), (0, -.205, 1.29)], 14), np.full(14, .011)], 6, f, 2, ACCENT, lambda P: H.w_arm(P, shoulder=(.05, .2)), 'strap2', up=(0, .3, 1)), tp([(s * .012, -.205, 1.29, .012), (s * .04, -.225, 1.275, .014), (s * .072, -.215, 1.235, .006)], 6, f, 1, ACCENT, H.w_torso, 'ears')]
    return o
def woodcutter():
    """fur vest, thick shirt, leather belt, fur leg wraps"""
    p = fab(pat=stripes(.02, .5, .86, 1), dirt=.2, hemc=.01); o = hide(bodice(p, PLd, None, off=.008)) + sleeves(p, 'long', grow=.004, end=.47) + trousers(fab(pat=patches(.7, 8), dirt=.6), 'balloon') + feet(sole='boot'); u = coat(fur(under=True), .050, .74, FREE, .010, .52, .026, sewn=False); s = coat(fur(shag=.036), .046, .735, FREE, .021, .54, .037, seed=8, sewn=False)
    for q in s: q.lods[2] = None
    for q in s:
        for l in q.each(): l.isl = 'sh_' + l.isl; l.occ = False
    r = conv(capture(FK.roll, n=90, m=40, h=1.500, r=(.030, .032), rad=(.092, .100)), fur('5a4330', 'a78d68', under=True), FREE, None, .006, (30, 30)); return o + u + s + r + obi(leather('4d3420'), .985, 1.035, .048, 0, FREE) + [blob((-.150, -.075, .955), (.034, .024, .046), leather('7a5534'), FREE, one('hips'), 'pouch', .8, ((7, 10), (4, 6), None))]
def yukata():
    p = fab('e6e6e6', '8f8f8f', pat=waves(.075, .42), hemc=.010, wv=.7); o = bodice(p, p, None, {'eri': MAIN, 'eri2': MAIN}, off=.006) + sleeves(p, 'wide', pocket=.075) + robe(p, hem=.125, k=8, fold=.8) + obi(fab('c8c8c8', '555555', pat=stripes(.026, .3, .6, 1)), .965, 1.03, .026, 2) + sash(fab('c8c8c8', '555555'), SECOND, z=1.0, off=.030, h=.008, knot=(-.05, -.15)) + bare_leg(.40) + feet('bare', INNER, 'geta'); return o + [tp(np.c_[spline([(.128, .02, 1.455), (.118, -.03, 1.460), (.098, -.075, 1.40), (.085, -.12, 1.31), (.09, -.13, 1.26)], 10), np.linspace(.018, .026, 10), np.full(10, .008)], 8, fab('f0f0f0', 'a0a0a0', pat=stripes(.08, .12, .55, 1)), 2, INNER, w_bd, 'towel', up=(1, 0, 0))]
def slope(o, dx=.006, dz=.014):
    """narrower, softer shoulders: everything around the head of the arm moves towards the neck, the elbow stays"""
    done = set()
    for k in o:
        for p in k.each():
            if id(p) in done: continue
            done.add(id(p)); P = np.array(p.P, float); a, _ = H.arm_s(P); m = ss(.055, .150, np.abs(P[:, 0])) * ss(.27, .08, a) * ss(1.16, 1.32, P[:, 2]); P[:, 0] -= np.sign(P[:, 0]) * dx * m; P[:, 2] -= dz * m; p.P = P
    return o
STR = lambda: fab(pat=stripes(.030, .26, 1.45, 0, True), hemc=.012)
OBI = lambda pat: fab('c0c0c0', '4c4c4c', pat=pat)
def kim(p, obip, bow=.9, pocket=.055, sl=True, under=True, z1=1.13, kind='wide', off=.027, line=None):
    """the kimono of the village women, without anything over it"""
    return bodice(p, fab('dcdcdc', '7c7c7c'), fab('ececec', '9a9a9a') if under else None, {'eri': INNER, 'eri2': INNER}, off=.008, line=line) + (sleeves(p, kind, pocket=pocket, grow=-.004) if sl else []) + robe(p, hem=.080, rx=(.158, .192, .168, .162), ry=(.120, .146, .142, .144), k=8) + obi(obip, .985, z1, off, 1) + (bigbow(obip, SECOND, 0, 1.07, bow) if bow else []) + feet('tabi', INNER, 'zori')
def under_cape(o):
    """what a cape hides is taken away, so that nothing can come through it at the shoulder"""
    for k in o:
        for p in k.each():
            if p.isl in ('eri', 'eri2', 'under', 'under2'): p.cull(p.P[p.T].mean(1)[:, 2] > 1.27)
            if p.isl == 'sleeve': p.cull(H.arm_s(p.P[p.T].mean(1))[0] > .095)
    return [k for k in o if k.each()[0].isl != 'core']
def fall(o):
    """a cape falls in one line from the neck over the point of the shoulder, without pads"""
    done = set()
    for k in o:
        for p in k.each():
            if id(p) in done: continue
            done.add(id(p)); P = np.array(p.P, float); x = np.abs(P[:, 0]); L = 1.522 - .30 * np.maximum(x - .080, 0) - 1.7 * np.maximum(x - .080, 0) ** 2; d = P[:, 2] - L; P[:, 2] -= .5 * (d + np.sqrt(d * d + .012 ** 2)) * ss(.075, .11, x); p.P = P
    return o
def tuck(o):
    """the dark filling of the armpit must not come out on the chest"""
    for k in o:
        for p in k.each():
            if p.isl == 'core': c = p.P[p.T].mean(1); p.cull(~((c[:, 1] < -.045) & (np.abs(c[:, 0]) < .150)))
    return o
def front(o, x=.09, names=('obi',)):
    """a belt under a jacket: only what the opening shows"""
    for k in o:
        for p in k.each():
            if p.isl in names: c = p.P[p.T].mean(1); p.cull((c[:, 1] < -.03) & (np.abs(c[:, 0]) < x))
    return o
def kimono():
    """plain wrap: crossed close at the throat, small checks, printed belt with a cord"""
    p = fab(pat=dots(.020, .15, 1.45), hemc=.012); b = OBI(leaves(.03, 1.4)); return slope(tuck(kim(p, b, line=FK.CLOSED)) + sash(fab('d8d8d8', '7a7a7a'), z=1.06, off=.036, h=.006, knot=(.0, -.165), ends=((-.012, .035), (.014, .045))))
def shawl():
    """old women: kimono under a thick checked wool shawl that lies out over the sleeves"""
    sh = fab(pat=both(plaid(.075, .62)), wv=2.2, pitch=.0045); return under_cape(slope(kim(STR(), OBI(stripes(.030, .3, .6, 1)), z1=1.09))) + fall(cape(sh, .175, 1.215, 1.19, ACCENT, .043, amp=1.0, seed=5, th=.006, w=w_bd) + scarf(sh, ACCENT, h=1.503, r=(.026, .028), rad=(.086, .094)))
def haori():
    """townswoman: long open jacket with a printed hem over the kimono, dark collar, cord at the breast"""
    p = STR(); q = fab(pat=sprays(.15, 1.5, 4, .85), hemc=.012, wv=.7, rough=.8); return slope(front(hide(kim(p, OBI(leaves(.03, 1.4)), 0, sl=False, z1=1.10, off=.022)), .082) + coat(q, .066, .46, ACCENT, .010, .52, .022, fab('e2e2e2', '8a8a8a'), erizone=ACCENT, ew=.021) + sleeves(q, 'wide', ACCENT, pocket=.070, grow=.001) + [k for k in haorihimo() if k])
def hanten():
    """padded work jacket to the hip, quilted, black collar, over a short apron"""
    p = fab(pat=kasuri(1.5, .034), hemc=.012); q = fab(pat=both(quilt(.040), stripes(.080, .22, .72)), hemc=.012); return slope(front(hide(kim(p, OBI(stripes(.030, .3, .6, 1)), 0, sl=False, z1=1.05, off=.022)), .07) + panel(fab('e4e4e4', '8f8f8f', pat=stripes(.004, .5, .94), hemc=.012), .97, .36, 50, gx=.010) + coat(q, .040, .74, ACCENT, .014, .55, .026, fab('2c2a2e', '141316', '39363c'), erizone=FREE, ew=.023) + sleeves(q, 'long', ACCENT, pocket=.020, grow=.007))
def mino():
    """kimono under a short cape of rice straw, towel at the neck"""
    p = STR(); return under_cape(slope(kim(p, OBI(stripes(.030, .3, .6, 1)), 0, z1=1.07) + panel(fab('d0d0d0', '6f6f6f', pat=patches(.8, 5), hemc=.012), 1.02, .34, 70, gx=.016))) + fall(cape(strawp(frayd=.24), .200, 1.09, 1.04, FREE, .046, amp=1.4, seed=3, isl='mino1', rc=((8, 30), (5, 16), (3, 9)), th=0, folds=17, crumb=.006, w=w_bd) + cape(strawp('d0b174', frayd=.35), .10, 1.29, 1.26, FREE, .060, amp=1.1, seed=8, isl='mino2', rc=((7, 30), (4, 15), None), th=0, folds=21, crumb=.006, w=w_bd) + scarf(fab('c8c8c8', '585858', pat=dots(.030, .22, 1.5)), ACCENT, h=1.505, r=(.019, .021), rad=(.086, .096)))
def uchikake():
    """lady of the castle: ivory silk with a gold belt, two coloured under collars, a long embroidered mantle with a padded red hem that trails"""
    sk = dict(wv=.35, rough=.70, cavk=.9); iv = fab('f0ece2', 'b4aa9c', pat=leaves(.060, 1.12), **sk); m = fab('d6d6d6', '707070', pat=sprays(.17, 1.75, 6, 1.25), hemc=.010, **sk); red = fab('b8322a', '701814', wv=.4, rough=.55); go = fab('c9a45a', '6e4f1e', pat=both(leaves(.034, 1.35), stripes(.09, .10, 1.4, 1)), wv=.6, rough=.45)
    o = bodice(iv, fab('efe9dc', 'a89c8c', wv=.4), red, {'bodice': FREE, 'eri': FREE, 'eri2': FREE, 'under': FREE, 'under2': FREE}, off=.008) + robe(iv, FREE, hem=.050, k=8, rx=(.158, .188, .170, .186), ry=(.120, .144, .144, .168)) + obi(go, .985, 1.150, .028, 0, FREE) + sash(red, FREE, z=1.07, off=.036, h=.007, knot=(.0, -.165), ends=((-.02, .05), (.02, .06))) + feet('tabi', INNER, 'zori')
    front(o, .10, ('obi', 'sash')); top = coat(m, .078, .60, MAIN, .012, .5, .026, fab('d6d6d6', '707070', **sk), erizone=SECOND, ew=.026); n = len(top) - 2; top = [k for k in top if k.each()[0].isl != 'cer' and k.each()[0].isl != 'skirt'] ; path = [(0, .098, 1.492), (.050, .072, 1.496), (.077, .010, 1.484), (.084, -.050, 1.432), (.088, -.10, 1.30), (.090, -.11, 1.15), (.092, -.105, 1.00)]
    k = np.linspace(-1, 1, 7); c = project(BODY, spline(path, 60), .036); N = unit(H.grad(BODY, c.astype(F))); T = unit(np.gradient(c, axis=0)); B = unit(np.cross(T, N)); G = c[:, None] + B[:, None] * (.025 * k)[None, :, None] + N[:, None] * np.array([-.008, .002, .005, .006, .005, .002, -.008])[None, :, None]; e = gp(G, fab('d6d6d6', '707070', **sk), ((22, 5), (9, 3), (5, 2)), SECOND, w=w_bd, out=V(0, .01, 1.2), isl='cer'); top += [e, e.mirror()]
    G = capture(FK.robe, hem=.012, top=1.06, n=150, m=80, a0=27, over=-54, rx=(.200, .222, .232, .262), ry=(.158, .180, .196, .262), z_keys=(1.06, .80, .45, .012), k=11, fold=.9, slit=0)[0].P0; t = np.linspace(0, 1, 80)[:, None]; b = ss(.0, .5, (G[..., 1] - .02) / .24); G[..., 1] += .10 * b * ss(.62, 1, t) ** 1.5
    top.append(gp(crumple(dense(G, 90, 160), False, lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), .003, (12, 2.8), 9), m, ((18, 42), (8, 20), (4, 10)), MAIN, th=.007, hem=1, w=lambda P: FK.w_robe(P), out=lambda P: np.stack([P[..., 0] * 0, P[..., 1] * 0, P[..., 2]], -1), isl='uchi', dens=.9, cav=1.2)); h = tp(np.c_[G[-1, ::5] + V(0, 0, .008), np.full(len(G[-1, ::5]), .013)], 6, red, 3, FREE, lambda P: FK.w_robe(P), 'fuki', n1=4, step=2, up=(0, 0, 1)); top.append(h)
    for cs, sg in ((slice(0, 7), 1), (slice(-7, None), -1)): q = G[:, cs].copy(); q[..., 1] -= .007 + .004 * np.cos(np.linspace(-1.4, 1.4, 7))[None]; top.append(gp(q, fab('d6d6d6', '707070', **sk), ((16, 4), (7, 3), (4, 2)), SECOND, w=lambda P: FK.w_robe(P), out=lambda P: P * V(0, 0, 1) + V(0, .1, 0), isl='uedge'))
    return slope(o) + slope(top + sleeves(m, 'wide', MAIN, pocket=.165, grow=.004, seed=3))
def happi():
    """townsman, craftsman: short coat with a crest on the back, close trousers"""
    def crest(q, c, h): x, z = q.P[:, 0], q.P[:, 2]; r = np.hypot(x, z - 1.335); m = (q.P[:, 1] > .03) * np.maximum(ss(.074, .072, r) * ss(.062, .064, r), ss(.050, .048, np.abs(x) + np.abs(z - 1.335)) * (1 - ss(.026, .024, np.abs(x) + np.abs(z - 1.335)))); m = np.maximum(m, bump(q.st[:, 1] * 0 + z, .70, .012) * 1.); return lay(c * .86, m, 1.75), h
    p = fab(pat=crest, hemc=.012); return hide(bodice(PLd, PL, None, {'bodice': INNER, 'eri': INNER, 'eri2': INNER}, off=.007)) + coat(p, .052, .63, MAIN, .008, .55, .018, fab('e4e4e4', '808080', pat=stripes(.030, .5, .45, 1))) + sleeves(p, 'wide', pocket=.012, grow=.004, end=.44) + trousers(fab('b0b0b0', '3c3c3c', dirt=.5)) + sash(fab(pat=stripes(.02, .4, .6, 1)), z=1.0, off=.040, h=.020) + feet('tabi', INNER, 'waraji')
KID = dict(line=FK.CLOSED, wd=.022)
def small(o): return slope(tuck(o), .014, .024)
def boy():
    """short padded kimono closed at the throat, cord belt, leggings, straw sandals"""
    p = fab(pat=kasuri(1.6, .036), hemc=.012); return small(bodice(p, fab('d2d2d2', '6a6a6a'), None, off=.014, **KID) + sleeves(p, 'long', pocket=.022, grow=-.002, end=.455) + robe(p, hem=.47, rx=(.168, .206, .222, .224), ry=(.126, .160, .184, .186), z_keys=(1.02, .80, .5, .47), k=8, rc=((13, 40), (6, 18), (3, 9))) + sash(fab('d6d6d6', '6a6a6a'), z=.995, off=.040, h=.018) + trousers(fab('c2c2c2', '5a5a5a', pat=patches(.72, 4), dirt=.4), 'lean') + shins(garter=PLd) + feet('tabi', INNER, 'waraji'))
def girl():
    """bright kimono with blossoms, thick collar crossed under the chin, soft sash tied in a large bow"""
    p = fab('dadada', '727272', pat=sprays(.11, 1.6, 5), hemc=.012); s = fab('d8d8d8', '7a7a7a', wv=.6); return small(bodice(p, fab('e0e0e0', '808080', pat=dots(.016, .20, .72)), None, off=.013, **KID) + sleeves(p, 'wide', pocket=.060, grow=-.004, seed=4) + robe(p, hem=.150, rx=(.166, .198, .186, .188), ry=(.126, .150, .152, .160), k=9) + obi(s, .975, 1.10, .032, 4) + bigbow(s, SECOND, .26, 1.06, 1.15) + feet('tabi', INNER, 'zori'))
def kidcoat():
    """small ones: quilted coat as round as a dumpling, wool scarf, trousers in straw boots"""
    p = fab(pat=both(quilt(.048), dots(.096, .11, 1.5)), hemc=.014); o = bodice(p, fab('c4c4c4', '555555'), None, off=.026, **KID) + sleeves(p, 'long', pocket=.018, grow=.006, end=.47) + coat(p, -.035, .66, MAIN, .022, .72, .030)[2:]
    return small(o + sash(fab('d6d6d6', '6a6a6a'), SECOND, z=1.0, off=.050, h=.016) + trousers(fab('b8b8b8', '4c4c4c', dirt=.4), 'balloon') + feet(sole='boot') + scarf(fab('d0d0d0', '686868', pat=stripes(.060, .30, .62, 0), wv=2., pitch=.0045), ACCENT, h=1.500, r=(.025, .028), rad=(.078, .086)))
OUTFITS = {k: f for k, f in dict(farmer=farmer, merchant=merchant, monk=monk, miko=miko, fisherman=fisherman, innkeeper=innkeeper, blacksmith=blacksmith, guard=guard, musician=musician, traveller=traveller, woodcutter=woodcutter, yukata=yukata, kimono=kimono, happi=happi, boy=boy, girl=girl, shawl=shawl, haori=haori, hanten=hanten, mino=mino, uchikake=uchikake, kidcoat=kidcoat).items()}


TILE = dict(boy=(768, 512), girl=(768, 512))
def hands():
    pt = HD.paint('f4f0ee'); L = []
    for t, h in ((500, .0019), (150, .0024), (48, .003)): p = HD.hand('L', pt, tris=t, mat=SK, start=-.075, isl='hand', h=h); p.occ = False; L.append(p)
    for p in L[1:]: p.shared = False
    k = KP(L, SKIN); a = np.arange(48) / 48 * TAU; S = np.linspace(.36, .535, 40); r = curve([(.31, .0435), (.35, .0440), (.40, .0395), (.46, .0320), (.50, .0275), (.535, .0262)])(S)[:, :1] + 0 * a; G = HG._tube(S, r, a); f = gp(G, skinp(dirt=0), ((7, 12), (3, 7), (2, 5)), SKIN, True, w=lambda P: H.w_arm(P, True), isl='wrist', dens=.5, mat=SK); return [k, k.mirror(), f, f.mirror()]


def build(names):
    for n in names:
        if n == 'hands': Q.build(n, hands(), (512, 512), ao=.05, strength=.5)
        elif n.startswith('out_'): X, T = H.surface_nets(lambda P: H.smin(FACE(P), BODY(P), .02), H.axis(-.13, .13, .012), H.axis(-.14, .14, .012), H.axis(1.46, 1.80, .012)); Q.build(n, OUTFITS[n[4:]](), TILE.get(n[4:], (1024, 768)), ao=.20, strength=.85, extra=[H.Part(X, T, np.zeros((len(T), 3, 2)), CL)])
        else: import figures_tools as FT; FT.build([n])
