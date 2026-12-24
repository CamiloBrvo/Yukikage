"""Shoulders of the hero: one weight law for every layer around the arm root, the closed under-kimono, sculpted folds and torn edges with real thickness."""
import math
import numpy as np
import human_lib as H, hero_kit as K
from human_lib import V, F, ss, mix, bump, unit, TAU, spline, project, smin, rcone, ell
BALL = .0505                                                                        # radius of the sleeve over the head of the humerus


def field(body, grow=0.):
    """torso + the ball of the shoulder, without the arm: what the layers of the chest are laid on"""
    return lambda P: smin(body(P, arms=False), _ball(P, BALL + grow), .040)
def _ball(P, r): P = np.array(P, F); P[:, 0] = np.abs(P[:, 0]); return rcone(P, tuple(H.SH + V(-.045, 0, .004)), tuple(H.SH + V(.004, 0, -.004)), r * .98, r)


def w_sh(P, sleeve=False):
    """skin weights around the shoulder. On top the arm takes over progressively from the neck to the point of the shoulder (13 cm), so that the cap turns as a ball instead of folding in two; in the armpit it starts later.
    sleeve: the points belong to the arm; otherwise (bodices) its influence dies out under the armpit"""
    W = H.w_torso(P); s, o = H.arm_s(P); h = ss(-.045, .035, o); a = (1 - h) * ss(-.045, .075, s) + h * ss(-.112, .018, s); m = 1. if sleeve else 1 - ss(.030, .100, -o); a = a * m; side = P[:, 0] > 0
    cl = (1 - a) * ss(.03, .13, np.abs(P[:, 0])) * ss(1.24, 1.42, P[:, 2]) * .8 * (1 - ss(1.50, 1.56, P[:, 2])); W *= (1 - a - cl)[:, None]; b, w = ss(.230, .320, s), ss(.505, .548, s)
    for S, sel in (('L', side), ('R', ~side)): W[:, H.BI['clavicle_' + S]] += cl * sel; W[:, H.BI['upperarm_' + S]] += a * (1 - b) * sel; W[:, H.BI['forearm_' + S]] += a * b * (1 - w) * sel; W[:, H.BI['hand_' + S]] += a * b * w * sel
    return W


def follow(body, off=.007):
    """weights of an outer layer = weights of the point of the kimono right under it, so that the two never cross"""
    f = field(body)
    def w(P):
        W = w_sh(project(f, P, off, 6))
        for S in 'LR': k = .35 * W[:, H.BI['upperarm_' + S]]; W[:, H.BI['upperarm_' + S]] -= k; W[:, H.BI['clavicle_' + S]] += k          # the edge of the coat lags behind the arm
        return W
    return w


def shell(body, mat, paint, R=11, C_=11):
    """closed under-kimono: from the side seam up to the shoulder, into the root of the sleeve and across the back"""
    out = []; f = field(body); ph = np.radians(np.linspace(32, 180, C_)); rows = []
    for v in np.linspace(0, 1, R):
        z = np.interp(v, [0, .60, .80, 1], [.99, 1.36, 1.455, 1.492]); k = np.interp(v, [0, .60, .80, 1], [1, 1.02, .86, .50]); rows.append(np.stack([.165 * k * np.sin(ph), .010 - .118 * k * np.cos(ph), np.full(C_, z)], 1))
    G = project(f, np.array(rows), .0055, 12); G[:, -1, 0] = 0; p = H.sheet(G, mat, paint, w=w_sh, out=V(0, .01, 1.3), isl='shell', dens=.55, crease=180); return [p, p.mirror()]


# ---------------------------------------------------------------- folds
def ridges(S, N, lines, zfix=None):
    """adds folds to a dense grid. lines: (points (row, column) in 0..1, height, soft half width, sharp half width); the sharp side lies to the left of the line"""
    R, C_ = S.shape[:2]; D = np.zeros((R, C_)); X = S.reshape(-1, 3); Nn = N.reshape(-1, 3)
    for pts, A, wa, wb in lines:
        q = spline(np.c_[np.asarray(pts, float), np.zeros(len(pts))], 40)[:, :2]; L = K._sample(S, np.clip(q[:, 0], 0, 1) * (R - 1), np.clip(q[:, 1], 0, 1.) * (C_ - 1), False) ; over = np.clip(q[:, 1] - 1, 0, 1)
        d = np.linalg.norm(X[:, None] - L[None], axis=2); j = np.argmin(d, 1); e = X - L[j]; T = unit(np.gradient(L, axis=0))[j]; sg = (np.cross(Nn, T) * e).sum(1); e = e - T * (e * T).sum(1, keepdims=True); r = np.linalg.norm(e, axis=1); t = j / 39; tp = ss(-.02, .22, t) * ss(1.02, .72, t); w = np.where(sg > 0, wa, wb) * (.8 + .5 * t); h = A * tp * (np.exp(-(r / w) ** 2) - .30 * np.exp(-((r - w * 1.9) / (w * .8)) ** 2) * (sg < 0)); D += h.reshape(R, C_)
    return S + N * D[..., None]


def tear(S, depth):
    """moves the last column of a grid inwards by depth(row) metres: the torn outline becomes geometry"""
    R, C_ = S.shape[:2]; o = np.empty_like(S)
    for i in range(R): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[i], axis=0), axis=1))]; u = np.linspace(0, 1, C_) * (s[-1] - min(depth[i], s[-1] * .6)); o[i] = np.stack([np.interp(u, s, S[i, :, k]) for k in range(3)], 1)
    return o


def solid_rim(p, inset=.010):
    """the turned edge and the underside read texels a little inside the border, never the transparent ones"""
    lo, hi = p.ST.reshape(-1, 2).min(0), p.ST.reshape(-1, 2).max(0); p.ST[p.skip] = np.clip(p.ST[p.skip], lo + inset, hi - inset); return p


def fringe(E, dirn, N, mat, paint, wfun, length, isl):
    """loose threads along a torn edge: E n x 3 edge points, dirn outward in the cloth, N normals"""
    d = unit(dirn); G = np.stack([E - d * .004, E + d * length[:, None] * .5, E + d * length[:, None] * .9 - V(0, 0, 1) * length[:, None] * .45], 0) + N * .0006; p = H.sheet(G, mat, paint, w=wfun, out=lambda P: P - N[None] * .05, isl=isl, crease=180, dens=1.3); p.occ = False; return p
