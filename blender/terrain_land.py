"""The land of the big valley, 1024 m: takes the ground of version 1 (world1.py) and the plan (terrain_plan.py) and returns the final height field.
  plan surface -> mountains (stream-power erosion of an uplifted ring) -> rain on the slopes (droplets) -> talus -> rock ledges, wind drifts
  -> the fixed grounds (old valley, pads, paths, river, marsh) joined by a Poisson fill -> cuts (gorge, fall, cave, castle, terraces, mill race).
The result is kept in the temp folder under a hash of the inputs: placement runs of level.py do not pay for it again."""
import hashlib, heapq, math, os, tempfile, time
import numpy as np
import terrain_plan as TP
from terrain_kit import PI, sm, lerp, noise, fbm, blur, spread, solve, grid
globals().update(grid(1025, 1024.0))
HERE = os.path.dirname(os.path.abspath(__file__)); O = 192                                        # cells between the edge of the big grid and the old one
AZ = np.degrees(np.arctan2(X, -Z)) % 360
WIND = (.70, .71)                                                                                # the wind blows towards the south-east
ridged = lambda x, z, k: (1 - np.abs(noise(x, z, k))) ** 2
smax = lambda a, b, w: b + np.log1p(np.exp(np.clip((a - b) / w, -30, 30))) * w

def ring(tab):
    """table by azimuth -> smooth field"""
    t = np.array(tab, float); f = np.interp(np.arange(360), np.r_[t[-1, 0] - 360, t[:, 0], t[0, 0] + 360], np.r_[t[-1, 1], t[:, 1], t[0, 1]]); k = np.exp(-np.linspace(-2, 2, 13) ** 2); k /= k.sum()
    f = np.convolve(np.r_[f[-6:], f, f[:6]], k, 'valid'); return np.interp(AZ, np.arange(361), np.r_[f, f[0]])
RIM_R, RIM_H = ring(TP.RIM_R), ring(TP.RIM_H)

# ------------------------------------------------------------------ erosion
OFF = [(dj, di) for dj in (-1, 0, 1) for di in (-1, 0, 1) if dj or di]
def drain(E, sink, rng, jitter):
    """receiver, step length and order (low first) of every cell. Pits are filled first, so every drop reaches a sink."""
    n = E.shape[0]; e = E.ravel().tolist(); done = np.zeros(n * n, bool); idx = np.arange(n * n).reshape(n, n); s = sink.copy(); s[0] = s[-1] = s[:, 0] = s[:, -1] = True; edge = s & ~(np.pad(s, 1, constant_values=True)[2:, 1:-1] & np.pad(s, 1, constant_values=True)[:-2, 1:-1] & np.pad(s, 1, constant_values=True)[1:-1, 2:] & np.pad(s, 1, constant_values=True)[1:-1, :-2])
    dn = s.ravel().tolist(); hq = [(e[k], k) for k in idx[edge | (s & (idx % n == 0)) | (s & (idx < n))].tolist()]; heapq.heapify(hq); f = list(e); par = list(range(n * n)); push, pop = heapq.heappush, heapq.heappop; nb = (-n - 1, -n, -n + 1, -1, 1, n - 1, n, n + 1)
    while hq:
        h, k = pop(hq)
        for o in nb:
            m = k + o
            if 0 <= m < n * n and not dn[m]: dn[m] = True; v = e[m]; v = v if v > h + 1e-3 else h + 1e-3; f[m] = v; par[m] = k; push(hq, (v, m))
    return np.array(f).reshape(n, n), np.array(par)
def erode(E, uplift, sink, cell, steps, k, talus, seed=1):
    """implicit stream-power erosion; the slope that picks the way down is shaken a little, so the valleys do not follow the grid"""
    n = E.shape[0]; rng = np.random.default_rng(seed); ids = np.arange(n * n).reshape(n, n); s = sink.copy(); s[0] = s[-1] = s[:, 0] = s[:, -1] = True; fx = s.ravel().tolist(); up_ = uplift.ravel(); T = np.broadcast_to(talus, E.shape).ravel()
    for st in range(steps):
        if st % 4 == 0: filled, par = drain(E, sink, rng, .3); 
        F_ = np.maximum(filled, E) if st % 4 == 0 else E; g = np.pad(F_, 1, constant_values=1e9); ip = np.pad(ids, 1); best = np.zeros((n, n)); rec = par.reshape(n, n).copy(); L = np.full((n, n), float(cell))
        for dj, di in OFF:
            q = (slice(1 + dj, n + 1 + dj), slice(1 + di, n + 1 + di)); l = cell * math.hypot(dj, di); sl = (F_ - g[q]) / l * (.72 + .56 * rng.random((n, n))); m = sl > best; best[m] = sl[m]; rec[m] = ip[q][m]; L[m] = l
        rc = rec.ravel().tolist(); Lr = L.ravel(); order = np.argsort(F_, axis=None, kind='stable').tolist(); A = [1.0] * (n * n)
        for i in reversed(order):
            r = rc[i]
            if r != i: A[r] += A[i]
        F = (k * np.sqrt(np.array(A)) * cell / Lr).tolist(); e = (E.ravel() + up_).tolist(); lim = (T * Lr).tolist()
        for i in order:
            if fx[i]: e[i] -= up_[i]; continue
            r = rc[i]
            if r != i: v = (e[i] + F[i] * e[r]) / (1 + F[i]) if e[i] > e[r] else e[i]; w = e[r] + lim[i]; e[i] = v if v < w else w
        E = np.array(e).reshape(n, n)
    return E, np.array(A).reshape(n, n)
def rain(H, soft, drops=30000, batches=10, steps=44, seed=2):
    """hydraulic erosion by many droplets at once, 1 m cells. soft 0..1: how much of it a place takes"""
    rng = np.random.default_rng(seed); n = H.shape[0]; H = H.copy(); w = soft.ravel() / soft.sum(); cdf = np.cumsum(w)
    for b in range(batches):
        s = np.searchsorted(cdf, rng.random(drops)); p = np.c_[s % n, s // n] + rng.random((drops, 2)); p = np.clip(p, 1, n - 3); d = np.zeros((drops, 2)); v = np.ones(drops); wa = np.ones(drops); sed = np.zeros(drops); alive = np.ones(drops, bool)
        for t in range(steps):
            i, j = p[:, 0].astype(int), p[:, 1].astype(int); a, c = p[:, 0] - i, p[:, 1] - j; k = j * n + i; h = H.ravel(); h00, h10, h01, h11 = h[k], h[k + 1], h[k + n], h[k + n + 1]; gx = (h10 - h00) * (1 - c) + (h11 - h01) * c; gz = (h01 - h00) * (1 - a) + (h11 - h10) * a; y = h00 * (1 - a) * (1 - c) + h10 * a * (1 - c) + h01 * (1 - a) * c + h11 * a * c
            d = d * .25 - np.c_[gx, gz] * .75; l = np.hypot(d[:, 0], d[:, 1]) + 1e-9; d = d / l[:, None]; q = np.clip(p + d, 1, n - 3); i2, j2 = q[:, 0].astype(int), q[:, 1].astype(int); a2, c2 = q[:, 0] - i2, q[:, 1] - j2; k2 = j2 * n + i2; y2 = h[k2] * (1 - a2) * (1 - c2) + h[k2 + 1] * a2 * (1 - c2) + h[k2 + n] * (1 - a2) * c2 + h[k2 + n + 1] * a2 * c2; dy = y2 - y
            cap = np.maximum(-dy, .012) * v * wa * 5; put = np.where(dy > 0, np.minimum(dy, sed), np.where(sed > cap, (sed - cap) * .3, 0)); take = np.where((dy <= 0) & (sed <= cap), np.minimum((cap - sed) * .28, -dy * .8), 0) * soft.ravel()[k]; ch = (put - take) * alive; sed = np.where(alive, sed - ch, sed)
            for o, wgt in ((0, (1 - a) * (1 - c)), (1, a * (1 - c)), (n, (1 - a) * c), (n + 1, a * c)): H += np.clip(np.bincount(k + o, ch * wgt, n * n), -.09, .09).reshape(n, n)
            v = np.sqrt(np.maximum(v * v - dy * 1.6, .05)); v = np.minimum(v, 5); wa *= .982; p = q; alive &= (l > 1e-4) & (p[:, 0] > 2) & (p[:, 1] > 2) & (p[:, 0] < n - 4) & (p[:, 1] < n - 4)
    return H
def slump(H, talus, it=40, keep=None):
    """loose snow and scree slide until no slope is steeper than talus (m per m, may be a field)"""
    H = H.copy(); T = np.broadcast_to(talus, H.shape)
    for _ in range(it):
        for ax_ in (0, 1):
            d = np.diff(H, axis=ax_); t = np.minimum(T[1:], T[:-1]) if ax_ == 0 else np.minimum(T[:, 1:], T[:, :-1]); m = np.sign(d) * np.maximum(np.abs(d) - t, 0) * .25
            if ax_ == 0: H[:-1] += m; H[1:] -= m
            else: H[:, :-1] += m; H[:, 1:] -= m
    return H

def drifts(amp=1.0):
    """what the wind does to deep snow: long low waves across it with a soft windward side and a steeper lee, and small ribs"""
    u, v = X * WIND[0] + Z * WIND[1], -X * WIND[1] + Z * WIND[0]; warp = 5 * noise(X / 31, Z / 31, 301)
    def wave(l, k): p = (u + warp + 6 * noise(v / 23, u / 60, k)) / l; f = p - np.floor(p); return np.where(f < .72, sm(0, .72, f), 1 - sm(.72, 1, f)) * np.clip(.4 + .9 * noise(v / 19, u / 30, k + 1), 0, 1)
    return amp * (.62 * wave(17, 302) + .16 * wave(5.2, 305) + .5 * fbm(X / 24, Z / 24, 308, 3))

def build(w1, verbose=True):
    src = b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('terrain_kit.py', 'terrain_plan.py', 'terrain_land.py')) + w1.H.astype('<f4').tobytes() + w1.M.tobytes(); f = os.path.join(tempfile.gettempdir(), 'yukikage-land-' + hashlib.md5(src).hexdigest()[:12] + '.npz')
    if os.path.exists(f):
        try: z = np.load(f, allow_pickle=True); return {k: z[k].item() if z[k].dtype == object else z[k] for k in z.files}
        except Exception: pass
    t = time.time(); r = make(w1, (lambda s: print(f'  [land] {time.time() - t:5.1f} s  {s}', flush=True)) if verbose else lambda s: None)
    np.savez_compressed(f + '.tmp.npz', **{k: ((v.astype('f4') if v.dtype == float and k != 'H' else v) if isinstance(v, np.ndarray) else np.array(v, dtype=object)) for k, v in r.items()}); os.replace(f + '.tmp.npz', f); return r

def big(a, fill): b = np.full((N, N), fill, a.dtype); b[O:O + a.shape[0], O:O + a.shape[1]] = a; return b

def make(w1, log):
    OLD, OM, OPD, OPM = big(w1.H, 0.0), big(w1.M, False), big(w1.PD, 60.0), big(w1.PMASK, 0.0); has = big(np.ones_like(w1.M), False)
    at_old = lambda x, z: float(bil(OLD, x, z)); Q = {}
    for n, (hw, pts) in TP.PATH.items(): Q[n] = (hw, resample([(x, z, at_old(x, z) if y is None else y) for x, z, y in pts], 1, 4))
    river = resample(TP.RIVER, 1, 1); marsh = resample(TP.MARSH, 1, 3)
    # ---- how much of the old ground stays
    keep = 1 - sm(150, 182, RAD)
    for sd, fade in ((rect_sd(0, 185, 31, 21.4), 9), (rect_sd(-60, 152, 13, 10, .15), 8), (np.hypot(X - 140, Z + 135) - 13, 9), (np.hypot(X + 115, Z + 105) - 20, 9), (rect_sd(119, -112, 34, 11, math.radians(46.8)), 9)): keep = np.maximum(keep, 1 - sm(0, fade, sd))
    keep = np.maximum(keep, 1 - sm(.5, 10, spread(OM, 12)))                                          # streets and trails of the old valley, wherever they are
    rD, rT = along(river, 60); keep = keep * (1 - (1 - sm(9, 20, rD)) * (Z < -112) * (RAD > 112))
    mD, mT = along(marsh, 90); mW = np.interp(mT, np.arange(len(marsh)), marsh[:, 2]); msd = mD - mW - 2.4 * noise(X / 13, Z / 13, 9) * sm(70, 90, X) * (1 - sm(262, 276, X)); keep = keep * (1 - (1 - sm(20, 50, msd)) * sm(97, 108, X)); keep[~has] = 0
    # ---- the old valley gets relief where nothing was fixed: banks, drifts, small gullies
    far_ = spread(OM | (keep < .5), 14); free = sm(0, 10, rect_sd(0, 105, 36, 74)) * sm(1.5, 9, far_) * sm(1.2, 4, big(w1.SD, 99.0)); osl = np.hypot(*np.gradient(blur(OLD, 3))); sd1 = big(w1.SD, 99.0)
    bank = 1.05 * sm(2.2, 3.6, sd1 + 1.2 * noise(X / 7, Z / 7, 311)) * (1 - sm(9, 17, sd1)) * sm(-.05, .3, noise(X / 27, Z / 27, 312))                 # in places the lake has cut a low bank into the snow
    old2 = OLD + free * (bank + drifts(.8) * (1 - .5 * sm(.3, .7, osl)) + sm(.12, .4, osl) * (ridged(X / 13, Z / 13, 313) - .45) * 2.2 + fbm(X / 34, Z / 34, 314, 3) * 1.8 * sm(24, 60, sd1)); old2 = np.where(OM, OLD, np.maximum(old2, np.minimum(OLD, .75)))
    # ---- 1 plan surface: a smooth sheet through the control points
    cp = [tuple(c) for c in TP.CTRL]
    for n, (hw, q) in Q.items(): cp += [tuple(q[k]) for k in range(0, len(q), 14)] + [tuple(q[-1])]
    cp += [(p[1], p[2], p[6]) for p in TP.PAD] + [(x, z, y + 1.5) for x, z, y, w in TP.RIVER if z > -262 or z < -280] + [(x, z + s * (w + 9), 1.6) for x, z, w in TP.MARSH for s in (-1, 1)] + [(TP.UPPER[0] + a, TP.UPPER[1] + b, 52.8) for a in (-40, 0, 40) for b in (-12, 12)]
    cp += [(145 * math.sin(a), -145 * math.cos(a), at_old(145 * math.sin(a), -145 * math.cos(a))) for a in np.arange(0, 2 * PI, PI / 15)] + [(402 * math.sin(a), -402 * math.cos(a), 62) for a in np.arange(0, 2 * PI, PI / 18)]; cc = []
    for c in cp:
        if all(math.hypot(c[0] - s[0], c[1] - s[1]) > 7 for s in cc): cc.append(c)
    cp = np.array(cc); n = len(cp); A = np.zeros((n + 1, n + 1)); A[:n, :n] = np.hypot(cp[:, None, 0] - cp[None, :, 0], cp[:, None, 1] - cp[None, :, 1]) - np.eye(n) * 6; A[:n, n] = A[n, :n] = 1; w = np.linalg.solve(A, np.r_[cp[:, 2], 0])
    g = np.linspace(-S / 2, S / 2, 129); gx, gz = np.meshgrid(g, g); plan = up(np.hypot(gx[..., None] - cp[:, 0], gz[..., None] - cp[:, 1]) @ w[:n] + w[n]); plan = np.maximum(plan, 1.2)
    base = plan + fbm(X / 62, Z / 62, 20, 4) * 8 + ridged(X / 27, Z / 27, 33) * 2.0
    for c, sl in TP.RIDGE:
        q = resample(c, 2, 2); d, T = along(q, 130); wob = 8 * noise(X / 21, Z / 21, 69); y = np.interp(T, np.arange(len(q)), q[:, 2]) + 7 * noise(X / 24, Z / 24, 70) + 3 * noise(X / 9, Z / 9, 71); base = np.where(d < 129, smax(y - sl * np.maximum(d + wob * sm(4, 20, d), 0), base, 3), base)
    log('plan surface')
    # ---- 2 mountains: uplift outside the rim, rivers cut it, the crest is then scaled to the plan
    rr = RIM_R + 12 * fbm(X / 60, Z / 60, 40, 3); d = RAD - rr; st = slice(None, None, 2); c2 = lambda a: a[st, st]
    foot = base * (1 - sm(-10, 60, d)) + np.minimum(base, 62) * sm(-10, 60, d); edge = (np.abs(X) ** 5 + np.abs(Z) ** 5) ** .2; upl = sm(0, 46, d) * (.35 + .65 * np.minimum(RIM_H, 90) / 90) * (.8 + .5 * fbm(X / 70, Z / 70, 50, 3)) * 3.0; sink = c2(d) < 0
    E0 = np.where(c2(d) < 0, 0, .05 * np.maximum(c2(d), 0)) + np.random.default_rng(5).random((513, 513)) * 1.5 * (c2(d) > 0); E, area = erode(E0, c2(upl), sink, 2.0, 40, .20, np.clip(.95 + .5 * c2(noise(X / 40, Z / 40, 55)), .65, 1.35)); log(f'mountains {E.max():.0f} m')
    pk = E.copy()
    for _ in range(5): pk = np.maximum(pk, blur(np.maximum.reduce([np.roll(pk, s, a) for s in (-6, 0, 6) for a in (0, 1)]), 6))
    want = RIM_H * (.86 + .28 * noise(X / 55, Z / 55, 56)); gain = np.clip(want / np.maximum(up(pk), 12), 0, 1.5); rim = np.maximum(up(E), 0) * gain
    crag = sm(8, 40, rim) * np.minimum(RIM_H / 60, 1); rim = rim + crag * (ridged(X / 16, Z / 16, 57) * 5 + ridged(X / 7, Z / 7, 58) * 2.0)
    base = foot + rim
    # ---- 3 water and weather over everything that is new
    soft = (1 - .85 * keep) * (1 - sm(484, 500, edge)); inner = c2(base); E2, a2 = erode(inner, np.zeros_like(inner), c2((keep > .97) | (msd < 0) | (np.hypot((X - TP.UPPER[0]) / TP.UPPER[2], (Z - TP.UPPER[1]) / TP.UPPER[3]) < 1)), 2.0, 5, .03, 1.5, 7); cut = np.clip(up(inner - E2), 0, 9); base = base - blur(cut, 1) * soft; log(f'valleys cut, mean {cut.mean():.2f} m'); base = rain(base, soft * (.25 + sm(.15, .7, np.hypot(*np.gradient(blur(base, 2)))))); log('rain')
    sl = np.hypot(*np.gradient(blur(base, 3))); hi = sm(.62, 1.0, sl)                                                              # rock ledges: the steep parts break into steps that hold snow
    ph = base / 15 + 1.7 * noise(X / 52, Z / 52, 72) + .3 * noise(X / 13, Z / 13, 73); base = base + 15 * .82 / (2 * PI) * np.sin(2 * PI * ph) * hi * np.clip(.7 + .7 * noise(X / 35, Z / 35, 74), .15, 1); ph = base / 5.2 + 1.2 * noise(X / 24, Z / 24, 75); base = base + 5.2 * .6 / (2 * PI) * np.sin(2 * PI * ph) * hi * np.clip(.5 + .9 * noise(X / 17, Z / 17, 76), 0, 1)
    base = slump(base, np.where(sl > .85, 3.2, 1.05), 26)
    # ---- 4 forms of the plan: moraine that dams the upper lake, fan below the gorge, benches of the marsh
    ue = (np.hypot((X - TP.UPPER[0]) / TP.UPPER[2], (Z - TP.UPPER[1]) / TP.UPPER[3]) - 1) * 38 + 5 * noise(X / 23, Z / 23, 6) + 1.5 * noise(X / 8, Z / 8, 7); base = base + 3.4 * np.exp(-((ue - 19 - 4 * noise(X / 18, Z / 18, 77)) / 6.5) ** 2) * sm(-352, -336, Z) * np.clip(.7 + .8 * noise(X / 12, Z / 12, 78), .1, 1.3)
    ax_, az_ = -38, -200; fr, fa = np.hypot(X - ax_, Z - az_), np.arctan2(X - ax_, Z - az_); fan = 17.5 - .118 * fr + .5 * fbm(X / 15, Z / 15, 79, 3) - .8 * sm(.5, 1, np.abs(fa)); base = lerp(base, fan, sm(6, 22, fr) * (1 - sm(62, 88, fr)) * (1 - sm(.75, 1.15, np.abs(fa + .05))) * .85)
    b_ = msd + 3 * noise(X / 21, Z / 21, 80); bench = 1.0 + .3 * noise(X / 9, Z / 9, 8) + 1.6 * sm(11, 15, b_) + 1.9 * sm(27, 32, b_) + 2.2 * sm(43, 49, b_) + .035 * np.maximum(b_, 0); m = (msd < 70) & (X > 70); base = np.where(m, np.minimum(base, lerp(bench, base, np.clip(sm(48, 68, msd) + 1 - sm(72, 92, X), 0, 1))), base)
    base = lerp(base, old2, keep)
    openk = (1 - keep) * (1 - sm(.35, .8, sl)); base = base + openk * drifts(1.0 + .9 * sm(44, 60, base)); base = np.where(msd > 1, np.maximum(base, .8), base)
    base = lerp(base, 1.0, sm(468, 511, edge + 9 * noise(X / 40, Z / 40, 89))); log('forms')
    # ---- 5 the fixed grounds
    C, M = np.zeros_like(X), np.zeros_like(X, bool)
    def fix(m, v): v = np.broadcast_to(v, X.shape); C[m] = v[m]; M[m] = True
    kept = (keep > .985); fix(kept, old2)
    fix((msd < np.where(OM, 1.2, 9)) & (X > 74) & (X < 284), np.clip(-.5 + (msd + 2) * .42, -.55, 1.0) + .14 * noise(X / 6, Z / 6, 8) * (msd > 1.8))
    for x, z, r in ((151, -17, 3.4), (156, -11, 2.2), (211, -12.5, 4.2), (217, -17, 2.4)): e = np.hypot((X - x) / 1.5, Z - z) - r + .7 * noise(X / 3, Z / 3, 81); m = e < 1.6; C[m] = np.maximum(C[m], np.clip(.55 - e * .5, -.55, .6)[m])                         # snowy islets
    fix(ue < 0, 52.0); fix((ue >= 0) & (ue < 4), 52.0 + ue * .38)
    PADS = np.zeros_like(M)
    for nm, x, z, deg, hw, hd, y in TP.PAD: e = rect_sd(x, z, hw, hd, math.radians(deg)); sharp = nm in ('honmaru', 'ninomaru'); m = e < (1.0 if sharp else 1.2 + 1.6 * noise(X / 6, Z / 6, 82)); fix(m, y); PADS |= m
    pinned = (kept & OM) | PADS; PM, PD, W_, HW_ = np.zeros_like(X), np.full_like(X, 60.0), np.zeros_like(X), np.zeros_like(X); names = {}
    dist = {n: along(q, 26) for n, (hw, q) in Q.items()}
    def prof(n):
        """height along a path: as planned, bent onto the grounds it meets, never steeper than 28 %"""
        hw, q = Q[n]; h = q[:, 2].copy(); i, j = np.clip(np.round(q[:, 0] + S / 2).astype(int), 0, N - 1), np.clip(np.round(q[:, 1] + S / 2).astype(int), 0, N - 1); pin = pinned[j, i]; tv = C[j, i]
        for k in (0, -1):
            if not pin[k]:                                                                       # starts on another path
                for o in names:
                    dd = np.hypot(Q[o][1][:, 0] - q[k, 0], Q[o][1][:, 1] - q[k, 1]); a = int(dd.argmin())
                    if dd[a] < 2.5: pin[k] = True; tv[k] = names[o][a]; break
        if pin.any():
            ks = np.where(pin)[0]; df = tv[ks] - h[ks]; gap_ = np.abs(np.arange(len(h))[:, None] - ks[None]).min(1); h = h + np.interp(np.arange(len(h)), ks, df) * np.exp(-gap_ / 26); h[pin] = tv[pin]
        for _ in range(1500):
            gr = np.diff(h); ex = np.clip(gr, -.27, .27) - gr
            if np.abs(ex).max() < 1e-3: break
            h[1:] += ex * .5; h[:-1] -= ex * .5; h[pin] = tv[pin]
        s_ = np.convolve(np.pad(h, 3, mode='edge'), np.ones(7) / 7, 'valid'); return np.where(pin, h, s_)
    order = ['moulin', 'gorge', 'lacets', 'lac_haut', 'sources', 'crete_nord', 'crete', 'corniche', 'rizieres', 'hameau_bas', 'grues', 'grotte', 'passerelle', 'route_col', 'col_dehors', 'route_sud', 'ancetres', 'renard', 'ote_michi', 'bois_sud', 'bois_noir', 'poterne', 'charbon', 'guet', 'pont_ouest']; assert set(order) == set(Q)
    for n in order: names[n] = prof(n)
    # where two paths share ground their heights are mixed by distance: no step at the fork
    for n in order: hw, q = Q[n]; D, T = dist[n]; h = np.interp(T, np.arange(len(q)), names[n]); k = np.clip(1 - D / (hw + 3.2), 0, 1) ** 2; W_ += k; HW_ += k * h; PM = np.maximum(PM, (1 - sm(hw - .45, hw + .9, D + noise(X / 3.1, Z / 3.1, 90) * .5)) * (.82 if hw > 1.7 else .74)); PD = np.minimum(PD, D - hw)
    m = np.zeros_like(M)
    for n in order: m |= dist[n][0] < Q[n][0] + .7
    fix(m & ~pinned, HW_ / np.maximum(W_, 1e-9)); lane = m
    # the river: pools and small falls, bed .45 under the water, gravel banks
    RV = river_line(river); rv = np.array(RV); D, T = along(rv, 40); k_ = np.arange(len(rv)); ry, rw = np.interp(T, k_, rv[:, 2]), np.interp(T, k_, rv[:, 3]); e = D - rw; bed = np.where(e < 0, ry - .45 + .30 * sm(-1.6, 0, e), ry - .15 + e * .55) + .10 * noise(X / 2.7, Z / 2.7, 83) * (e < 1); m = (e < 1.7) & (Z < -103.5) & (Z > -322); fix(m, bed)
    bset = (Z > -112) & m; C[bset] = np.minimum(C[bset], np.maximum(bed[bset], -.6)); H = solve(base, C, M, 9.0, 520); H = np.where(M, H, lerp(H, blur(H, 1), .5)); log('grounds joined')
    band = sm(.9, 2.2, PD) * (1 - sm(7, 12, PD)) * (1 - PADS); H = lerp(H, slump(H, 1.25, 60), band)                     # the slope beside a path rests at the angle of loose snow: no saw teeth
    # ---- 6 cuts: walls a fill cannot make
    guard = sm(.6, 2.2, np.minimum(PD, 9)) * (1 - np.clip(blur(PADS.astype(float), 1), 0, 1))
    q = river[(river[:, 1] < -196) & (river[:, 1] > -272)]; D, T = along(q, 60); fl = 11 + 4 * sm(-246, -262, Z) + 1.4 * noise(X / 7, Z / 7, 84); top = 46 + 3 * noise(X / 17, Z / 17, 12); wall = sm(0, 1, (D - fl) / 5); gm = (1 - sm(20, 34, D)) * sm(-200, -222, Z) * (Z < -190); HG = np.where(D < fl, H, lerp(H, np.maximum(H, top), wall)); H = np.where(D < fl, H, lerp(H, HG, gm * guard))
    hz = sm(-271, -277.5, Z) * (np.abs(X + 48) < 30) * sm(30, 20, np.abs(X + 48)); lip = np.abs(X + 48) < 4.6; ht = np.where(lip, 50.4, 51.5 + 1.4 * noise(X / 5, Z / 5, 85)); H = np.where((Z > -290) & (hz > 0) & (rD > np.where(Z < -279, 6, -1)), lerp(H, np.maximum(H, ht), hz * guard), H)
    for ly, z0, z1 in ((31, -240, -226), (38, -240, -226)): m = (Z > z0) & (Z < z1) & (X < -40) & (np.abs(H - ly) < 1.8) & (D > fl) & (D < fl + 7); H[m] = ly                        # two ledges for a climber
    d = rect_sd(292, -25, 17, 10); d = np.where(d > 0, np.maximum(d + (3.2 * noise(X / 11, Z / 11, 91) + 1.2 * noise(X / 4.5, Z / 4.5, 92)) * sm(0, 2, d), .1), d); t = sm(.5, 6, d) * (X > 288) * (1 - sm(12, 28, d)); H = lerp(H, np.maximum(H, 17 + 3 * noise(X / 6, Z / 6, 5) + .5 * np.maximum(d - 6, 0)), t * guard); H = np.where((X > 286) & (d > 1), lerp(H, slump(H, 1.5, 30), sm(8, 16, d) * guard), H)
    e = rect_sd(-300, 66, 22, 22); H = np.where(e < .4, np.where(guard + (e < 0) > 0, 70.0, H), H)
    a = sm(210, 216, X) * (1 - sm(258, 264, X)) * sm(56, 62, Z) * (1 - sm(134, 141, Z)) * sm(2, 3.4, PD) * sm(1.5, 3, rect_sd(270, 116, 14, 9)); stp = 2.0; smooth_ = blur(H, 70); v = smooth_ / stp + .22 * noise(X / 26, Z / 26, 86); fv = v - np.floor(v); lev = stp * (np.floor(v) + sm(.84, 1.0, fv)) + .5; H = lerp(H, lev, a); rice = a * (1 - sm(.70, .82, fv))
    gu, gv = X * .8 + Z * .6, -X * .6 + Z * .8; H = H + rice * .26 * np.maximum(np.exp(-(((gu + 3 * noise(gv / 14, gu / 50, 87)) % 11.5 - 5.7) / .42) ** 2), 0)                      # low banks between the paddies
    for x, z, r in ((188, -249, 0), (199, -240, 1), (209, -241, 1)): lx, lz = local(x, z, .3 if r == 0 else 0); e = np.hypot(lx / (3.6 if r == 0 else 1.9), lz / (2.2 if r == 0 else 1.4)); H = np.where(e < 1.25, np.minimum(H, 46.8 + 1.2 * sm(1, 1.25, e)), H)
    for x0, z0, dx, dz, n_, y0, dy in ((315.4, 90, 1, 0, 4, 24.0, 1), (-298, 28.6, 0, 1, 6, 64.0, 1)):                                      # ground under the two new stairs
        u, v = (X - x0) * dx + (Z - z0) * dz, np.abs((X - x0) * dz) + np.abs((Z - z0) * dx); st_ = (v < 2.4) & (u > -1.2) & (u < n_ * 2.4 + .2); H = np.where(st_, y0 + np.clip(u / 2.4, 0, n_) * dy - .15 * (u > .2), H)
    m = (np.abs(X + 53.6) < 1.0) & (Z > -161.5) & (Z < -152); H = np.where(m, np.minimum(H, 8.9), H); lo = (H < .62) & (msd > 3) & (big(w1.SD, 99.0) > 2) & ~OM & (D * 0 + e * 0 + along(rv, 14)[0] > 8); H[lo] = .62; log('cuts')
    # ---- 7 broken rock: a slope that only rests at one angle is a plank. Everything steep and new gets ribs, gullies that run down it and ledges
    B = blur(H, 14); gz_, gx_ = np.gradient(B); sl = np.hypot(gx_, gz_); a = sm(.72, 1.0, sl) * sm(1.6, 8, PD) * (1 - keep) * (1 - np.clip(blur(PADS.astype(float), 6) * 2, 0, 1)) * sm(6, 11, along(rv, 14)[0]) * (1 - sm(20, 60, RAD - rr)) * (1 - rice) * sm(6, 14, rect_sd(-300, 78, 24, 38))
    dirs = np.stack([np.cos(np.arange(6) * PI / 6), np.sin(np.arange(6) * PI / 6)]); nx, nz = gx_ / (sl + 1e-6), gz_ / (sl + 1e-6); num = den = 0                              # ribs: noise stretched along the fall line, blended over six fixed directions so nothing swirls
    for k in range(6): c, s_ = dirs[:, k]; wk = np.maximum(np.abs(nx * c + nz * s_) - .72, 0) ** 2; u, v = X * c + Z * s_, -X * s_ + Z * c; num = num + wk * (ridged(v / 31 + 7 * k, u / 120, 99) * 7.5 + ridged(v / 13 + 3 * k, u / 46, 93) * 6.5 + ridged(v / 5.2 + 5 * k, u / 21, 94) * 2.4); den = den + wk
    rib = num / np.maximum(den, 1e-6); H = H + a * np.clip(sl, 1, 2.3) * (rib - 6.4 + 2.6 * noise(X / 17, Z / 17, 95)); ph = H / 6.4 + 1.1 * noise(X / 27, Z / 27, 96) + .25 * noise(X / 7, Z / 7, 97); H = H + a * 6.4 * .78 / (2 * PI) * np.sin(2 * PI * ph) * np.clip(.65 + .8 * noise(X / 15, Z / 15, 98), .1, 1); H = np.where(a > .02, lerp(H, slump(H, 3.4, 12), .8), H); log('broken rock')
    # ---- 8 the ground comes up to both ends of every bridge
    for x, z, ry, L_, deck, hw in TP.BRIDGE: lx, lz = local(x, z, ry); al = np.abs(lz); k = sm(L_ / 2 - 1.3, L_ / 2 - .7, al) * (1 - sm(L_ / 2 + 1.6, L_ / 2 + 5, al)) * (1 - sm(hw + .4, hw + 2.6, np.abs(lx))); H = lerp(H, deck - .05, k)
    d = np.hypot(X - 290, Z + 118); u = ((290 - X) * .95 + (Z + 118) * .31) / np.maximum(d, 1); k = sm(.62, .8, u) * sm(5, 9, d) * (1 - sm(80, 110, d)) * sm(1.2, 6, PD); H = lerp(H, np.minimum(H, 85.6 - .34 * np.maximum(d - 7, 0) + .8 * noise(X / 9, Z / 9, 100)), k)   # nothing stands up in the view of the lookout
    st_ = (np.abs(X + 300) < 4.6) & (Z > 78.6) & (Z < 107.5); H = np.where(st_, np.minimum(H, np.maximum(58 + 12 * (106.6 - Z) / 29 - .7, 57.9)), H)                          # the great stair of the castle climbs in a trench of the terrace
    k = sm(3.2, 1.6, np.abs(X - 58)) * (Z > -313) * (1 - sm(-306, -304, Z)); H = lerp(H, 52.1 + 1.9 * np.clip((Z + 312.5) / 6.5, 0, 1), k)                          # way down to the ice beside the old jetty
    H = np.clip(H, -7.9, 246); return dict(H=H, PD=PD, PMASK=np.clip(PM, 0, 1), KEEP=keep, OM=OM, OPD=OPD, OPM=OPM, RICE=rice, MSD=np.minimum(msd, 99), UE=ue, RIVERD=np.minimum(along(rv, 40)[0], 60), RIMD=RAD - rr, LANE=lane, paths={n: (np.c_[Q[n][1][:, :2], names[n]], Q[n][0]) for n in order}, river=RV)

def river_line(q):
    """the water surface, a point every metre: [x, z, y, half width, speed]. Flat pools joined by short drops, white under them"""
    rng = np.random.default_rng(11); y = q[:, 2]; n = len(q); out = y.copy(); k = 0
    while k < n:
        L = int(rng.integers(6, 10)); e = min(k + L, n - 1)
        if y[k] - y[min(k + 1, n - 1)] > 3 or -279 < q[k, 1] < -268: k += 1; continue                 # the great fall stays as drawn
        lvl = y[e]; j = range(k + 1, e + 1)
        for i in j: out[i] = lvl
        out[k + 1:min(k + 2, n)] = lerp(out[k], lvl, .5); k = e + 1 if e > k else k + 1
    out = np.minimum.accumulate(out); g = np.r_[0, -np.diff(out)]; w = q[:, 3] * (1 + .16 * noise(np.arange(n) / 6.5, 0 * y, 88)) + .3 * (g < .02); w = np.minimum(w, 3.9 - .7 * np.exp(-((q[:, 1] + 129) / 8) ** 2) - .5 * np.exp(-((q[:, 1] + 168.5) / 5) ** 2) + 9 * sm(5, 9, np.minimum(np.abs(q[:, 1] + 129), np.abs(q[:, 1] + 168.5)))); sp = np.clip(.45 + 2.2 * np.convolve(g, np.ones(5) / 5, 'same'), .3, 4) * np.where(q[:, 1] < -165, 1.25, .9)
    return [[round(float(a), 2), round(float(b), 2), round(float(c), 3), round(float(d_), 2), round(float(e_), 2)] for a, b, c, d_, e_ in zip(q[:, 0], q[:, 1], out, w, sp)]
