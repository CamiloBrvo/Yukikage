"""Skin of the rocks, asked texel by texel: small relief (metres) and albedo (sRGB 0..1). One function per kind of stone, shared weathering on top."""
import numpy as np
from rocks_sdf import *
from rocks_form import fbm
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F4)
mix = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]


def ramp(x, stops):
    x = np.clip(x, 0, 1); q = np.array([s for s, _ in stops]); c = np.array([rgb(h) for _, h in stops]); return np.stack([np.interp(x, q, c[:, k]) for k in range(3)], -1).astype(F4)


class Skin:
    """measures shared by every kind: occlusion at four scales, worn edges, distance to the snow"""
    def __init__(s, v, solid, snow, k):
        s.v, s.k, s.snow = v, k, snow; o = np.maximum(np.maximum(np.clip(.5 - v.d / v.h, 0, 1), .35 * np.clip(.5 - snow / v.h, 0, 1)), .5 * (v.z < 0)).astype(F4); oc = np.clip(.5 - v.d / v.h, 0, 1).astype(F4); B = lambda a, r: v.blur(v.blur(a, r * .6), r * .6)
        s.R = [max(r, v.h * 1.3) for r in (.05 * k ** .5, .16 * k ** .5, .5 * k ** .5, 1.3 * k ** .5)]; s.O = [B(o, r) for r in s.R]; s.C = B(oc, max(.045 * k ** .5, v.h * 1.4)); s.C2 = B(oc, max(.16 * k ** .5, v.h * 2.5))
    def __call__(s, P, n):
        a = 1.
        for r, O, w in zip(s.R, s.O, (.45, .55, .65, .6)): a = a * (1 - w * np.clip((s.v.sample(O, P + n * r * .75) - .16) / .62, 0, 1))
        c, c2 = s.v.sample(s.C, P), s.v.sample(s.C2, P); return a, np.clip((c - .56) / .2, 0, 1), np.clip((.43 - c) / .16, 0, 1), np.clip((c2 - .5) / .3, -1, 1)


def weather(S, P, n, px, c, h, seed, seam, wet=1., rust=1., lich=1., moss=1., foot=.5, streak=1.):
    """dark wet seams, wash and rust running down from them, lichen on faces in the light, moss where it stays damp, worn edges"""
    ao, cav, edge, hollow = S(P, n); k = S.k; steep = np.clip(1.25 - 1.5 * np.abs(n[:, 2]), 0, 1); up = np.clip(n[:, 2], 0, 1); q = P + .10 * k ** .5 * np.stack([pnoise(P, 1.1 / k ** .5, seed + i) for i in range(3)], -1)
    run = np.array([2.6, 2.6, .22]) / k ** .5; s1, s2 = fbm(q, run, seed + 21, 3), fbm(q, run * 2.3, seed + 22, 2); big = fbm(P, .35 / k ** .5, seed + 23, 2)
    w = smooth01(.35, 1.25, s1 + .5 * big + .5 * hollow) * steep * streak; c = c * (1 - .36 * w)[:, None]; c = mix(c, c * np.array([.92, .98, 1.06], F4), w)                      # water marks, dark
    pale = smooth01(.9, 1.7, s2 - .4 * big) * steep * streak; c = mix(c, rgb('8d9294'), .16 * pale)
    ru = smooth01(1.05, 1.9, .8 * fbm(q, run * 1.5, seed + 31, 3) + .6 * fbm(P, .5 / k ** .5, seed + 32, 2) + .7 * seam) * np.clip(steep + .1, 0, 1) * rust; c = mix(c, c * .62 + rgb('7a5a44') * .30, .36 * ru)
    f = 3.2 / k ** .35; bl = fbm(P, f, seed + 41, 4, .62); pt = smooth01(.2, 1.2, fbm(P, .6 / k ** .5, seed + 42, 2) + .5 * edge + .3 * n[:, 2] - .5 * w); l = smooth01(.66, .80, bl * .75 + .50 * pt - .25) * pt * (1 - cav) * lich; ring = .82 + .18 * smooth01(.62, 1.1, bl)
    c = mix(c, (rgb('9aa09c') * .75 + c * .4) * ring[:, None], .55 * l); h = h + .0025 * k ** .3 * l; oc = smooth01(1.5, 1.7, fbm(P, f * 1.9, seed + 43, 3, .6) + .35 * pt) * (1 - cav) * lich; c = mix(c, rgb('8e8157'), .15 * oc)
    m = smooth01(.42, .95, .80 * up + .28 * fbm(P, 1.6 / k ** .4, seed + 51, 3) + .40 * np.maximum(cav, .6 * np.maximum(hollow, 0)) + .22 * smooth01(1.6 * k ** .5, 0, P[:, 2]) - .50) * np.clip(n[:, 2] + .35, 0, 1) * moss; mt = fbm(P, 9 / k ** .4, seed + 52, 2); c = mix(c, mix(np.broadcast_to(rgb('2f3a28'), c.shape), rgb('56613c'), np.clip(.5 + .35 * mt, 0, 1)), .80 * m); h = h + (.012 + .006 * mt) * m * k ** .3
    c = mix(c, c * .30 + rgb('0c0f13') * .3, np.clip(.75 * cav * wet + .55 * seam, 0, .9)); c = c * (1 + .30 * edge * (1 - m))[:, None]; ft = smooth01(foot * 1.3, foot * .2, P[:, 2] + .12 * k ** .5 * s1) if foot else 0.; c = c * (1 - .40 * np.asarray(ft) * wet)[..., None]
    return h, np.clip(c * (ao ** .62)[:, None], .012, .95)


def fine(P, px, f, seed, n=3): return fbm(P, f, seed, n) * np.clip((.55 / px) / f - .6, 0, 1)      # only what the texels can hold


def granite(S, J, seed, **kw):
    """pale core stone: grain in the tile, scales peeling off, few open joints"""
    def look(P, n, px):
        k = S.k ** .5; e, i, _ = J.seams(P, .035 * k, .55); a = fbm(P, 1.1 / k, seed + 1, 3); sc = fbm(P * [1, 1, 1.3], .9 / k, seed + 2, 3); st = smooth01(-.05, .05, sc - .55) * .5 + smooth01(-.04, .04, sc + .75) * .5; pit = smooth01(.8, 1.7, fine(P, px, 13., seed + 3)); g = fine(P, px, 30., seed + 4)
        h = .020 * k * st - .030 * k * e - .005 * pit + .0016 * g + .004 * a; c = ramp(.52 + .11 * a + .07 * (st - .5) + .05 * g - .10 * pit + .05 * fbm(P, 4., seed + 5, 2), [(0, '4a4d52'), (.3, '686b6f'), (.55, '86888a'), (.8, 'a2a19e'), (1, 'b8b5ae')]); c = mix(c, c * np.array([1.07, 1., .92], F4), smooth01(-.3, 1.2, fbm(P, .5, seed + 6, 2)))
        return weather(S, P, n, px, c, h, seed + 7, e * .9, **kw)
    return look


def slate(S, J, seed, pal=None, bands=.8, **kw):
    """bedded or platy stone: laminae along the bedding coordinate, small blocks of the same joints"""
    pal = pal or [(0, '3a3f46'), (.3, '555b63'), (.52, '6b7179'), (.75, '858990'), (1, 'a3a4a3')]
    def look(P, n, px):
        k = S.k ** .5; e, i, s = J.seams(P, .05 * k, .55); e = e * smooth01(-.5, .7, fbm(P, .55 / k, seed + 9, 3)); z = np.zeros(len(P), F4); q = np.stack([z + s, .12 * P[:, 0], .12 * P[:, 1]], -1); la = pnoise(q * [1, .4, .4], 2.2 / k, seed + 1); lb = pnoise(q, 7. / k, seed + 2); lc = pnoise(q, 22. / k, seed + 3) * np.clip(.5 / px / (22 / k) - .5, 0, 1); side = np.clip(1.2 - 1.3 * np.abs(n[:, 2]), 0, 1)
        t = hash01(i, 5) - .5; big = fbm(P, .8 / k, seed + 4, 3); g = fine(P, px, 12., seed + 5); w = .5 + .5 * smooth01(-.6, .8, fbm(P, .7 / k, seed + 6, 2)); h = k * side * w * bands * (.018 * lb + .010 * lc + .014 * np.round(la * 1.5)) - .045 * k * e + .003 * g + .006 * big
        c = ramp(.50 + .20 * t + bands * (.10 * la + .055 * lb * w + .03 * lc) + .06 * big + .03 * g, pal); return weather(S, P, n, px, c, h, seed + 7, e * .95, **kw)
    return look


def basalt(S, v, lean, seed, seg=.75, **kw):
    """columns: rings of cooling joints across the axis, chisel marks, one tone per column, brown joint faces"""
    from rocks_form import column_id
    def look(P, n, px):
        i = column_id(v, P, lean); t = P @ v.axis.astype(F4); a, b = hash01(i, 1), hash01(i, 2); sg = seg * (.75 + .5 * b); r = (t + a * 3 + .10 * pnoise(P, 1.2, seed)) / sg; j = np.floor(r).astype(int); f = r - j; on = hash01(i * 97 + j, 3) < .8; onb = hash01(i * 97 + j + 1, 3) < .8; dist = np.where(f < .5, np.where(on, f, 1), np.where(onb, 1 - f, 1)) * sg; e = np.clip(1 - dist / .035, 0, 1); hs = hash01(i * 31 + j, 4)
        side = np.clip(1.2 - 1.3 * np.abs(n @ v.axis.astype(F4)), 0, 1); ch = pnoise(np.stack([t + a * 9, i * 3.1, .7 * (P[:, 0] + P[:, 1])], -1) * [1, 1, .5], 6.5, seed + 1) * np.clip(.5 / px / 6.5 - .3, 0, 1); g = fine(P, px, 14., seed + 2); big = fbm(P, .7, seed + 3, 3)
        h = side * (.012 * (hs - .5) + .007 * ch - .030 * e) + .0035 * g + .004 * big; c = ramp(.42 + .26 * (a - .5) + .12 * (hs - .5) + .06 * ch + .07 * big + .04 * g, [(0, '2a2e34'), (.3, '40464e'), (.55, '565c65'), (.8, '73777c'), (1, '918f8a')]); c = mix(c, c * np.array([1.10, 1., .91], F4), smooth01(.1, 1.3, fbm(P, .45, seed + 4, 2) + b - .4))
        return weather(S, P, n, px, c, h, seed + 7, e * .8 * side, **kw)
    return look
