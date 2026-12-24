"""Atlas of the rocks: charts of all LODs of one asset are packed into its block of pixels; every texel is thrown back onto the sculpted volume and asks it
for its normal, its occlusion and its colour. No Cycles: the volume and the functions of rocks_look.py are the high model."""
import numpy as np
from rocks_sdf import *
PAD = 2


def shelves(wh, W, H):
    """skyline packing, tallest first, always at the lowest place. returns positions or None"""
    o = np.lexsort((-wh[:, 0], -wh[:, 1])); pos = np.zeros_like(wh); sky = np.zeros(W, np.int64)
    if wh[:, 0].max() > W or (wh[:, 0] * wh[:, 1]).sum() > W * H: return None
    for i in o:
        w, h = wh[i]; m = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(m.argmin()); y = int(m[x])
        if y + h > H: return None
        pos[i] = x, y; sky[x:x + w] = y + h
    return pos


def layout(lods, W, H, dens):
    """lods: [dict(P, T, chart, N, U, V, w = weight per chart)]. dens: relative pixel density of each LOD. fills corner pixel coordinates 'px' and per triangle 'rot', 'k' (px per metre)"""
    box, ref = [], []
    for li, L in enumerate(lods):
        C = L['P'][L['T']]; a, b = (C * L['U'][:, None]).sum(2), (C * L['V'][:, None]).sum(2); n = L['chart'].max() + 1; lo, hi = np.full((n, 2), 9e9), np.full((n, 2), -9e9)
        for k, q in enumerate((a, b)): np.minimum.at(lo[:, k], L['chart'], q.min(1)); np.maximum.at(hi[:, k], L['chart'], q.max(1))
        L['ab'], L['lo'] = np.stack([a, b], 2), lo; box.append((hi - lo) * (L['w'] * dens[li])[:, None]); ref += [(li, c) for c in range(n)]
    box = np.concatenate(box); rot = box[:, 1] > box[:, 0]; bx = np.where(rot[:, None], box[:, ::-1], box); k0, k1 = .5, 1000.
    for _ in range(17):
        k = (k0 * k1) ** .5; p = shelves(np.ceil(bx * k).astype(int) + 1 + 2 * PAD, W, H); k0, k1 = (k0, k) if p is None else (k, k1)
    k = k0; pos = shelves(np.ceil(bx * k).astype(int) + 1 + 2 * PAD, W, H); i0 = 0
    for li, L in enumerate(lods):
        n = len(L['w']); c = L['chart']; kk = (L['w'] * dens[li] * k)[c]; r = rot[i0:i0 + n][c]; q = (L['ab'] - L['lo'][c][:, None]) * kk[:, None, None]; e = np.ceil(box[i0:i0 + n, 0] * k)[c]
        L['px'] = np.where(r[:, None, None], np.stack([q[..., 1], e[:, None] - q[..., 0]], 2), q) + pos[i0:i0 + n][c][:, None] + PAD + .5; L['rot'], L['k'] = r, kk; i0 += n      # turned by a quarter: u = b, v = -a keeps the handedness
    return k


def raster(px, W, H):
    """triangle index per pixel (-1 = none) and barycentric weights"""
    tid = np.full((H, W), -1, np.int32); bc = np.zeros((H, W, 2), F4); lo = np.maximum(np.floor(px.min(1) - .5).astype(int), 0); hi = np.minimum(np.ceil(px.max(1) + .5).astype(int), [W - 1, H - 1])
    e1, e2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]; det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    for i in range(len(px)):
        if abs(det[i]) < 1e-9: continue
        (x0, y0), (x1, y1) = lo[i], hi[i]; X = np.arange(x0, x1 + 1) + .5 - px[i, 0, 0]; Y = (np.arange(y0, y1 + 1) + .5 - px[i, 0, 1])[:, None]; u = (X * e2[i, 1] - Y * e2[i, 0]) / det[i]; v = (Y * e1[i, 0] - X * e1[i, 1]) / det[i]; ok = (u >= -.002) & (v >= -.002) & (u + v <= 1.002)
        if ok.any(): t = tid[y0:y1 + 1, x0:x1 + 1]; b = bc[y0:y1 + 1, x0:x1 + 1]; t[ok] = i; b[ok] = np.stack([u, v], -1)[ok]
    return tid, bc


def grow(img, ok, n):
    """spreads the charts over their borders"""
    img, ok = img.copy(), ok.copy()
    for _ in range(n):
        s, c = np.zeros_like(img), np.zeros(ok.shape, F4)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): r = np.roll(ok, (dy, dx), (0, 1)); s += np.roll(img, (dy, dx), (0, 1)) * r[..., None]; c += r
        m = ~ok & (c > 0); img[m] = s[m] / c[m][:, None]; ok |= m
    return img, ok


def bake(lods, W, H, v, look, dens=(1, .34, .2), reach=None):
    """fills uv1 (0..1 inside the block) for every LOD and returns col, nrm as uint8 (H, W, 3) plus px per metre"""
    k = layout(lods, W, H, dens); col, nrm, done = np.zeros((H, W, 3), F4), np.zeros((H, W, 3), F4), np.zeros((H, W), bool); reach = reach or v.h * 3
    for L in lods:
        L['uv1'] = (L['px'] / [W, H]).astype(F4); tid, bc = raster(L['px'], W, H); iy, ix = np.nonzero(tid >= 0); t = tid[iy, ix]; u = bc[iy, ix]; w = np.stack([1 - u[:, 0] - u[:, 1], u[:, 0], u[:, 1]], 1)[..., None]
        P = (L['P'][L['T'][t]] * w).sum(1).astype(F4); N = (L['N'][t] * w).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; fn = fnormals(L['P'], L['T'])[0][t]; Q = P.copy(); go = np.zeros(len(P), F4)
        for _ in range(4): d = np.clip(v.sample(v.d, Q), -reach, reach); go = np.clip(go - d * .8, -reach, reach); Q = (P + N * go[:, None]).astype(F4)
        e = v.h * .75; g = np.stack([v.sample(v.d, Q + np.eye(3, dtype=F4)[a] * e) - v.sample(v.d, Q - np.eye(3, dtype=F4)[a] * e) for a in range(3)], -1); gl = np.linalg.norm(g, axis=1); bad = (gl < .3 * e) | ((g * N).sum(1) < .15 * gl); g[bad] = N[bad]; g /= np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]
        px = 1 / L['k'][t]; h, c = look(Q, g, px); hm = np.zeros((H, W, 1), F4); hm[iy, ix, 0] = h; hm, _ = grow(hm, tid >= 0, 2); hm = hm[..., 0]; du = (hm[iy, np.minimum(ix + 1, W - 1)] - hm[iy, ix - 1]) / 2; dv = (hm[np.minimum(iy + 1, H - 1), ix] - hm[iy - 1, ix]) / 2          # per pixel
        r = L['rot'][t]; ma, mb = np.where(r, -dv, du) / px, np.where(r, du, dv) / px; A, Bx, Z = L['U'][t], L['V'][t], L['N3'][t]; nz = np.maximum((fn * Z).sum(1), .2)[:, None]; Pa = A - Z * ((fn * A).sum(1)[:, None] / nz); Pb = Bx - Z * ((fn * Bx).sum(1)[:, None] / nz)
        den = np.maximum((fn * np.cross(Pa, Pb)).sum(1), .2)[:, None]; gr = (ma[:, None] * np.cross(Pb, fn) + mb[:, None] * np.cross(fn, Pa)) / den; m = np.linalg.norm(gr, axis=1)[:, None]; gr *= 1 / np.sqrt(1 + (m / 1.3) ** 2); n = g - gr; n /= np.linalg.norm(n, axis=1)[:, None]
        X, Y = np.cross(Pb, N), np.cross(N, Pa); T = np.where(r[:, None], Y, X); B = np.where(r[:, None], -X, Y)        # the frame three.js derives from the UVs; u = a, v = b, or turned: u = b, v = -a
        s = 1 / np.sqrt(np.maximum(np.maximum((T * T).sum(1), (B * B).sum(1)), 1e-9)); T, B = T * s[:, None], B * s[:, None]; D = (T * np.cross(B, N)).sum(1); D = np.where(np.abs(D) < 1e-4, 1e-4, D); q = np.stack([(n * np.cross(B, N)).sum(1), (n * np.cross(N, T)).sum(1), (n * np.cross(T, B)).sum(1)], 1) / D[:, None]
        q[:, 2] = np.maximum(q[:, 2], .12); q /= np.linalg.norm(q, axis=1)[:, None]; col[iy, ix], nrm[iy, ix] = c, q; done[iy, ix] = True
    mean = np.median(col[done], 0); col, ok = grow(col, done, 4); nrm, _ = grow(nrm, done, 4); col[~ok] = mean; nrm[~ok] = 0, 0, 1; nrm /= np.maximum(np.linalg.norm(nrm, axis=2), 1e-6)[..., None]
    return (np.clip(col, 0, 1) * 255 + .5).astype(np.uint8), (np.clip(nrm * .5 + .5, 0, 1) * 255 + .5).astype(np.uint8), k
