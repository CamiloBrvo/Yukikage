"""Third correction of the big valley, run by level.py after world_cuts.py and before the masks: level_fill.apply(globals()).
Open snow next to dense places gets medium shapes. Own random numbers: nothing that stood before moves sideways.
  terraces  every riser is one clean step with a continuous dry stone wall, a low dyke on its edge, dykes across the paddies, rows of rice stubble, short stairs
  shrine    a trodden path from the lake trail to the well, a fallen trunk, stones, drifts, a deer that crossed
  elsewhere the emptiest spots along the trails: drifts of the wind with a trunk, a bough, stones or dry grass in their lee; lines of tracks
Pieces: blender/ground.py -> ground.glb"""
import math, random
import numpy as np
from terrain_kit import sm, lerp, noise, blur, PI
import world_cuts

def contours(F, level, X, Z, inside):
    """lines where F crosses the level inside a mask, as arrays of points, higher ground on the left or right (not sorted)"""
    seg = {}; G = F - level; js, is_ = np.nonzero(inside[:-1, :-1])
    def cut(a, b): t = G[a] / (G[a] - G[b]); return (X[a] + (X[b] - X[a]) * t, Z[a] + (Z[b] - Z[a]) * t)
    for j, i in zip(js, is_):
        c = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; e = [tuple(sorted((c[k], c[(k + 1) % 4]))) for k in range(4) if (G[c[k]] > 0) != (G[c[(k + 1) % 4]] > 0)]
        if len(e) == 2: seg.setdefault(e[0], []).append(e[1]); seg.setdefault(e[1], []).append(e[0])
    out, seen = [], set()
    for start in sorted(seg, key=lambda k: (len(seg[k]), k)):
        if start in seen: continue
        line = [start]; seen.add(start)
        while True:
            n = next((q for q in seg[line[-1]] if q not in seen), None)
            if n is None: break
            line.append(n); seen.add(n)
        out.append(np.array([cut(*e) for e in line]))
    return out

def side(q, px, pz):
    """signed distance to a polyline (+ on its left) and arc index"""
    D = np.full(np.shape(px), 1e9); Sg = np.zeros_like(D); T = np.zeros_like(D)
    for i in range(len(q) - 1):
        ax, az = q[i]; bx, bz = q[i + 1] - q[i]; l = bx * bx + bz * bz + 1e-9; t = np.clip(((px - ax) * bx + (pz - az) * bz) / l, 0, 1); dx, dz = px - ax - t * bx, pz - az - t * bz; d = np.hypot(dx, dz); m = d < D
        D = np.where(m, d, D); Sg = np.where(m, np.sign(bx * dz - bz * dx), Sg); T = np.where(m, i + t, T)
    return D * Sg, T

def apply(g):
    G = type('G', (), g); X, Z, OBJ, SIZE, S, N = G.X, G.Z, G.OBJ, G.SIZE, G.S, G.N; rnd = random.Random(4242); R = rnd.uniform; H = G.H.copy(); H0 = G.H; h0 = lambda x, z: float(G.bil(H0, x, z)); PDm = np.minimum(G.L_['PD'], G.L_['OPD']); log = {}
    onp = G.onpath; world = G.world; IG = ('terrace',)
    def commit():
        q = -8 + np.round((np.clip(H, -7.9, 246) + 8) * 256) / 256; g['H'] = q; gy, gx = np.gradient(q); g['gxx'], g['gyy'], g['SLOPE'] = gx, gy, np.degrees(np.arctan(np.hypot(gx, gy))); return q
    def put(n, x, z, a, s=1.0, tilt=1.0, sink=0.0, y=None, book=None):
        o = G.put(n, x, z, a, s, y=y, tilt=0 if y is not None else tilt, sink=sink, bookit=False)
        if book: G.book(x, z, book[0], book[1], a, 'fill')
        log[n] = log.get(n, 0) + 1; return o
    # --------------------------------------------------------------- terraces, the ground first
    a_ = sm(210, 216, X) * (1 - sm(258, 264, X)) * sm(56, 62, Z) * (1 - sm(134, 141, Z)) * sm(2, 3.4, PDm) * sm(1.5, 3, G.rect_sd(270, 116, 14, 9)); w = (slice(int(S / 2 + 54), int(S / 2 + 144)), slice(int(S / 2 + 206), int(S / 2 + 268))); xs, zs, aw = X[w], Z[w], a_[w]; Hw = H[w].copy(); B = blur(H, 2)[w]; LINES = []
    for lo in np.arange(4.5, 26, 2.0):
        for q in contours(B, lo + 1, xs, zs, aw > .72):
            if len(q) < 7: continue
            q = G.resample(q, .8, 2.2); c = q[len(q) // 2]; t = q[min(len(q) // 2 + 1, len(q) - 1)] - q[len(q) // 2 - 1]; l = math.hypot(*t); n_ = np.array([-t[1], t[0]]) / l
            if G.bil(H0, *(c + n_ * 1.6)) < G.bil(H0, *(c - n_ * 1.6)): q = q[::-1]                    # high side on the left
            if np.hypot(*np.diff(q, axis=0).T).sum() > 5.5: LINES.append((lo, q))
    for lo, q in LINES:                                                                          # one clean step: flat, up within a metre, flat again
        d, t = side(q, xs, zs); e = sm(-.2, 1.6, t) * sm(len(q) - .8, len(q) - 2.6, t); m = sm(3.4, 2.2, np.abs(d)) * e * sm(.4, .8, aw); Hw = lerp(Hw, lo + 2.0 * sm(0, .9, d), m)
    H[w] = Hw; H = np.where(PDm < 1.9, H0, H); commit(); h = g['h']
    # --------------------------------------------------------------- terraces, stone and straw
    old = {(round(o[0], 2), round(o[2], 2)) for o in OBJ['terrace_wall_a']}; OBJ['terrace_wall_a'] = [o for o in OBJ['terrace_wall_a'] if not (208 < o[0] < 266 and 54 < o[2] < 143)]
    DY, stairs, patches = [], [], []
    def at(q, s):                                                                                # point and direction at arc length s
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; p = np.array([np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])]); u = np.array([np.interp(s + .7, L, q[:, 0]), np.interp(s + .7, L, q[:, 1])]) - np.array([np.interp(s - .7, L, q[:, 0]), np.interp(s - .7, L, q[:, 1])]); u /= np.hypot(*u) + 1e-9; return p, u, np.array([-u[1], u[0]])
    ends = []
    for lo, q in LINES:
        Lq = np.hypot(*np.diff(q, axis=0).T).sum(); n = max(1, round(Lq / 5.5))
        for k in range(n):
            s0, s1 = Lq * k / n, Lq * (k + 1) / n; pa, pb = at(q, s0)[0], at(q, s1)[0]; mid = (at(q, (s0 + s1) / 2)[0] + (pa + pb) / 2) / 2; u = (pb - pa) / (np.hypot(*(pb - pa)) + 1e-9); nn = np.array([-u[1], u[0]]); a = math.atan2(-nn[0], -nn[1])
            if min(onp(*(mid + u * 3.0)), onp(*(mid - u * 3.0)), onp(*mid)) < 1.5: continue
            put('terrace_wall_a', *mid, a, 1.0, y=lo - .12 + R(-.05, .05)); G.book(*mid, 3, .5, a, 'terrace2')
        ends += [(lo, *(at(q, .2)[0])), (lo, *(at(q, Lq - .2)[0]))]
        s = 1.6
        while s < Lq - 1.2:                                                                     # the edge of the paddy behind the wall
            p, u, nn = at(q, s); p = p + nn * .92
            if onp(*p) > 1.9 and rnd.random() < .93: put('dyke_a', *p, math.atan2(nn[0], nn[1]), 1.0, y=lo + 1.97, book=(1.4, .5)); DY.append(tuple(p))
            s += 2.95
    def flat(x, z, lv, r=1.3): return all(abs(h(x + r * c, z + r * s_) - lv) < .22 for c, s_ in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)))
    for lo, q in sorted(LINES, key=lambda l: -len(l[1])):                                       # two steps of stone where people climb from field to field
        Lq = np.hypot(*np.diff(q, axis=0).T).sum(); best = None
        for s in np.arange(3, Lq - 3, 1.0):
            p, u, nn = at(q, s); far_ = min([math.hypot(p[0] - a, p[1] - b) for a, b in stairs] + [99])
            f1, f2 = p - nn * 1.6, p - nn * 4.0
            if onp(*p) < 2.6 or onp(*f2) < 3.2 or far_ < 9 or abs(h(*f2) - lo) > .35 or G.gap(*f1, 1.2, IG + ('terrace2', 'fill')) < 0 or G.gap(*f2, 1.2, IG + ('terrace2', 'fill')) < 0: continue
            v = onp(*p) + .02 * s
            if best is None or v < best[0]: best = (v, p, nn, f1, f2, u)
        if best and len(stairs) < 7:
            _, p, nn, f1, f2, u_ = best; a = math.atan2(-nn[0], -nn[1]); stairs.append(tuple(p)); put('steps_c', *f1, a, 1.0, y=lo + .98, book=(1.3, 1.3)); put('steps_c', *f2, a, 1.0, y=lo, book=(1.3, 1.3))
            dx, dz = X[w] - p[0], Z[w] - p[1]; out_ = -(dx * nn[0] + dz * nn[1]); lat = np.abs(dx * u_[0] + dz * u_[1]); H[w] = np.where((out_ > -.6) & (out_ < 6.5) & (lat < 4.5), lerp(H[w], np.maximum(H[w], lo + 2 - np.clip((out_ - .35) / 2.45, 0, 2) - .10 - .95 * np.maximum(lat - 1.7, 0)), sm(1.2, 2.4, PDm[w])), H[w])      # the logs lie on a bank of earth
            OBJ['dyke_a'] = [o for o in OBJ['dyke_a'] if math.hypot(o[0] - p[0], o[2] - p[1]) > 2.0]
    commit()
    for lo, q in LINES:                                                                          # dykes across, then rows of stubble along the edge
        Lq = np.hypot(*np.diff(q, axis=0).T).sum(); lv = lo + 2.0
        for s in np.arange(R(5, 9), Lq - 4, 13.0):
            p, u, nn = at(q, s)
            for k in range(6):
                c = p + nn * (2.7 + 2.9 * k)
                if onp(*c) < 2 or not flat(*c, lv, 1.0) or G.gap(*c, .5, IG + ('fill',)) < .1: break
                put('dyke_a', *c, math.atan2(u[0], u[1]), .9, y=lv - .05, book=(1.4, .5)); DY.append(tuple(c))
        bare = R(-1, 1)
        for k in range(7):
            for s in np.arange(1.7 + .8 * (k % 2), Lq - 1.2, 3.1):
                p, u, nn = at(q, s); c = p + nn * (3.15 + 3.0 * k); a = math.atan2(nn[0], nn[1])
                if onp(*c) < 1.9 or not flat(*c, lv, 1.45) or any(math.hypot(c[0] - a1, c[1] - b1) < 2.75 for a1, b1 in patches) or G.gap(*c, 1.25, IG) < 0: continue
                if noise(np.array(c[0] / 9), np.array(c[1] / 9), 501) > .42: continue
                patches.append(tuple(c)); rnd.random(); put('stubble_a', *c, a + (PI if rnd.random() < .5 else 0), 1.0, tilt=1.0); G.book(*c, 1.4, 1.2, a, 'plant')
    for lo, x, z in ends:                                                                        # where a wall stops at the lane: a few stones, dry grass
        for k in range(3):
            b, r = R(0, 6.28), R(.2, 1.6); u_, v_ = x + r * math.cos(b), z + r * math.sin(b)
            if onp(u_, v_) > 1.1 and G.gap(u_, v_, .45, IG + ('terrace2', 'plant')) > 0: put('rock_c', u_, v_, R(0, 6), R(.4, .75), .5, .30, book=(.5, .5))
    c = 0
    for _ in range(3000):                                                                        # the banks of the lane
        if c >= 60: break
        x, z = R(208, 268), R(56, 140)
        if not 1.0 < onp(x, z) < 4.2 or G.gap(x, z, .4) < 0: continue
        n = rnd.choice(['grass_susuki_a', 'grass_b', 'grass_b', 'rock_c', 'shrub_bare_a']); v_ = (R(0, 6.28), R(.45, .8) if n == 'rock_c' else R(.7, 1.05)); G.book(x, z, .45, .45, v_[0], 'fill'); c += 1
        if c % 3: put(n, x, z, *v_, .7, .24 if n == 'rock_c' else 0)
    for n, x, z, a, s_ in (('shrub_bare_a', 228.0, 92.0, 1.1, .9), ('grass_susuki_a', 228.6, 93.9, .4, 1.0), ('grass_susuki_a', 229.7, 92.9, 2.6, .85), ('grass_b', 230.0, 91.7, 2.0, 1.0), ('grass_b', 226.9, 93.0, .9, .9), ('grass_susuki_a', 232.3, 92.2, 1.7, .9)):      # the slope below the jizo, by hand
        if onp(x, z) > 1.0: put(n, x, z, a, s_, .7)
        else: print('   on the lane:', n, x, z)
    print(f'  terraces: {len(LINES)} risers, {log.get("terrace_wall_a")} walls instead of {len(old)}, {log.get("dyke_a")} dykes, {len(patches)} rows of stubble, {len(stairs)} stairs')
    for o in list(OBJ['dyke_a']):                                                                # a dyke without a neighbour on one side runs out into the snow
        if any(not any(q_ is not o and math.hypot(q_[0] - o[0] - sg * 2.9 * math.cos(o[3]), q_[2] - o[2] + sg * 2.9 * math.sin(o[3])) < 1.1 for q_ in OBJ['dyke_a'] + OBJ.get('dyke_b', [])) for sg in (1, -1)): OBJ.setdefault('dyke_b', []).append(o); OBJ['dyke_a'].remove(o)
    log['dyke_b'] = len(OBJ.get('dyke_b', [])); log['dyke_a'] = len(OBJ['dyke_a'])
    # --------------------------------------------------------------- the path to the well
    wp = [(-65.8, 31.9), (-70, 31.0), (-75.4, 31.6), (-80.4, 32.9), (-84.8, 36.6), (-87.0, 40.4), (-89.6, 43.2)]; G.foot(*wp, w=.62, k=.82); G.foot((-84.8, 36.6), (-89.0, 37.2), (-93.4, 40.0), w=.4, k=.74); q = G.resample(np.array(wp, float), 1, 1); d, _ = side(q, X[540:560, 440:452], Z[540:560, 440:452]) if False else (None, None)
    v = (slice(int(S / 2 + 26), int(S / 2 + 50)), slice(int(S / 2 - 98), int(S / 2 - 60))); d, _ = side(q, X[v], Z[v]); d = np.abs(d); H[v] += -.13 * sm(1.2, .5, d) + .15 * sm(.8, 1.3, d) * sm(2.6, 1.5, d) * np.clip(.7 + noise(X[v] / 3, Z[v] / 3, 502), 0, 1.3)
    # --------------------------------------------------------------- where is it empty?
    ffl = lambda x, z: float(G.bil(G.FF, x, z)); PADS_ = [(p[1], p[2], math.radians(p[3]), p[4] + 1, p[5] + 1) for p in G.TP.PAD]
    def wild(x, z):
        return h(x, z) > 1.0 and G.bil(G.RIMD, x, z) < 0 and G.bil(G.UE, x, z) > 3 and G.bil(G.RIVERD, x, z) > 6 and G.bil(G.LSD, x, z) > 2.5 and (x < 70 or G.bil(G.MSD, x, z) > 2) and G.vil(x, z) > 1 and not G.ingarden(x, z) and not G.dojo_(x, z) and G.rect_sd(0, 185, 31, 22, 0, x, z) > 1 and not (206 < x < 266 and 54 < z < 143) \
            and not (-70 < x < -10 and -290 < z < -200) and not any(abs(a) < c and abs(b) < e for a0, b0, r, c, e in PADS_ for a, b in [G.local(a0, b0, r, x, z)])
    DR = []                                                                                      # drifts: x, z, direction the wind goes, length, height
    SPOT = []
    MUST = [(-80.6, 28.0), (-73.6, 27.4), (-84.4, 30.6), (-77.6, 35.4), (-90.6, 33.4), (-73.0, 32.9)]
    for k in range(60000):
        if len(SPOT) >= 170: break
        x, z = MUST[k] if k < len(MUST) else (R(-400, 400), R(-400, 400)); o_ = onp(x, z)
        if k >= len(MUST) and (not 3.2 < o_ < 17 or g['SLOPE'][int(z + S / 2), int(x + S / 2)] > 19 or not wild(x, z) or G.gap(x, z, 0) < 2.9 or any(math.hypot(x - a, z - b) < 7.5 for a, b in SPOT)): continue
        SPOT.append((x, z)); dr = .78 + .5 * float(noise(np.array(x / 60), np.array(z / 60), 503))                       # the wind blows from the north-west, a little different in every valley
        DR.append((x, z, dr, R(2.6, 4.2), R(.26, .46)))
        for _ in range(2 if k >= len(MUST) else 0): DR.append((x + R(-6, 6), z + R(-6, 6), dr + R(-.3, .3), R(2, 3.6), R(.16, .34)))
    far_ = np.full_like(X, 9.0)
    for bx, bz, hw, hd, ry, r, tag in G.BOOK:                                                    # nothing that stands on the ground is buried
        if tag in ('plant', 'fill') or abs(bx) > 500 or abs(bz) > 500: continue
        i, j, n = int(bx + S / 2), int(bz + S / 2), int(r + 3); u = (slice(max(j - n, 0), j + n + 2), slice(max(i - n, 0), i + n + 2)); far_[u] = np.minimum(far_[u], G.rect_sd(bx, bz, hw, hd, ry, X[u], Z[u]))
    free = sm(.5, 2.0, far_) * sm(1.5, 2.8, PDm); D_ = np.zeros_like(H)
    fd = side(q, X[v], Z[v])[0]; free[v] *= sm(1.2, 2.4, np.abs(fd))
    for x, z, dr, L, a in DR:                                                                    # a crescent: long back to the wind, short steep face behind the crest
        i, j, n = int(x + S / 2), int(z + S / 2), int(L * 1.7 + 2); u = (slice(max(j - n, 0), j + n + 2), slice(max(i - n, 0), i + n + 2)); dx, dz = X[u] - x, Z[u] - z; f = dx * math.sin(dr) + dz * math.cos(dr); s_ = dx * math.cos(dr) - dz * math.sin(dr); f = f - .13 * s_ * s_ / L * 1.6 * -1
        D_[u] = np.maximum(D_[u], a * np.exp(-(s_ / (L * .62)) ** 2) * np.where(f < 0, np.exp(-(f / (L * .55)) ** 2), sm(1.5, 0, f)))
    H = H + D_ * free; commit()
    # --------------------------------------------------------------- what lies there
    def ok(x, z, r): return G.gap(x, z, r) > 0 and onp(x, z) > r + .5 and abs(side(q, np.array(x), np.array(z))[0]) > r + .7
    def one(n, x, z, s, tilt=.8, sink=0.0, r=.5, a=None):
        if ok(x, z, r): put(n, x, z, R(0, 6.28) if a is None else a, s, tilt, sink, book=(r, r)); return True
    # by the well: composed by hand
    one('log_snow_a', -82.0, 27.6, .92, .9, .26, 1.6, .55); one('rock_a', -73.2, 26.9, .62, .4, .42, 1.0, 1.0); one('rock_c', -72.0, 25.4, .85, .5, .2, .7); one('rock_c', -84.9, 31.6, 1.0, .5, .22, .8); one('rock_c', -86.2, 32.9, .55, .5, .1, .5); one('bough_a', -78.4, 29.4, 1.0, 1, .11, .8, 2.2); one('bough_a', -76.2, 35.2, .9, 1, .11, .8, .5); one('stump_moss_a', -89.8, 34.4, .75, .4, .1, .9)
    for x, z, n in ((-79.4, 30.9, 'grass_b'), (-78.7, 31.0, 'grass_susuki_a'), (-83.2, 32.0, 'grass_b'), (-74.4, 29.7, 'grass_b'), (-72.0, 28.6, 'grass_susuki_a'), (-80.0, 35.6, 'grass_b'), (-83.6, 38.4, 'grass_susuki_a'), (-85.6, 33.9, 'grass_b'), (-81.2, 29.9, 'fern_bracken_a'), (-86.9, 30.2, 'fern_a'), (-73.4, 33.6, 'grass_b'), (-71.0, 33.4, 'fern_a')): one(n, x, z, R(.75, 1.05), .7, 0, .35)
    n_ = 0
    for x, z in SPOT[len(MUST):]:
        dark = ffl(x, z) > .10; b = R(0, 6.28); k = rnd.random(); n_ += 1; near = lambda r0, r1: (lambda t, r: (x + r * math.cos(t), z + r * math.sin(t)))(R(0, 6.28), R(r0, r1))
        if dark or h(x, z) > 60 and k < .3:
            if k < .30: one('log_snow_a', x, z, R(.55, .85), .9, .25, 1.4)
            elif k < .72: one('bough_a', x, z, R(.8, 1.25), 1, .11, .8); one('bough_a', *near(1.8, 3), R(.6, .9), 1, .10, .6)
            else: one('stump_moss_a', x, z, R(.55, .85), .5, .12, .9)
            for _ in range(rnd.randint(2, 4)): one(rnd.choice(['fern_a', 'fern_bracken_a', 'grass_b', 'bough_a']), *near(1.2, 3.4), R(.65, 1), .8, 0, .4)
        else:
            if k < .6: one('rock_a' if k < .16 else 'rock_c', x, z, R(.5, .7) if k < .16 else R(.7, 1.15), .5, .34, .8)
            for _ in range(rnd.randint(3, 6)): one(rnd.choice(['grass_susuki_a', 'grass_susuki_a', 'grass_b', 'shrub_bare_a']) if h(x, z) < 60 else rnd.choice(['grass_b', 'bush_pine_a']), *near(.8, 3.6), R(.65, 1.05), .7, 0, .4)
        if rnd.random() < .6: one('rock_c', *near(1.6, 3.4), R(.35, .7), .5, .2, .5)
    # --------------------------------------------------------------- who went by
    def trail(kind, x, z, a, n, bend=.10):
        c = 0
        for _ in range(n):
            if not (h(x, z) > .8 and float(G.bil(g['SLOPE'], x, z)) < 24 and onp(x, z) > 1.0 and G.gap(x, z, .7) > 0 and G.bil(G.UE, x, z) > 2 and G.bil(G.RIVERD, x, z) > 5): a += .5; x += math.sin(a) * .8; z += math.cos(a) * .8; continue
            put(kind, x, z, a, 1.0, 1.0); o = OBJ[kind][-1]; o[1] = round(max(o[1], h(x, z) - .01) + .004, 3); c += 1; b = a + rnd.gauss(0, bend); x += (math.sin(a) + math.sin(b)) * .8; z += (math.cos(a) + math.cos(b)) * .8; a = b
        return c
    trail('tracks_deer_a', -72.4, 24.8, -.62, 13, .05); trail('tracks_hare_a', -86.0, 28.0, 1.25, 11, .16); trail('tracks_fox_a', -74.2, 34.2, -1.0, 8)
    for x, z, a in ((222, 86, .4), (232, 104, 1.2), (246, 92, -1.0), (238, 74, 2.4), (224, 112, 0)): trail(rnd.choice(['tracks_hare_a', 'tracks_fox_a']), x, z, a, 10, .14)
    for x, z in rnd.sample(SPOT[len(MUST):], min(62, len(SPOT) - len(MUST))): trail(rnd.choice(['tracks_hare_a', 'tracks_hare_a', 'tracks_fox_a', 'tracks_deer_a']), x + R(-3, 3), z + R(-3, 3), R(0, 6.28), rnd.randint(5, 11))
    # --------------------------------------------------------------- everything loose follows the ground; two old traps for walkers go
    fixed = world_cuts.re_fixed(OBJ); hn = g['H']; mv = 0; new = set(log)
    for n in OBJ:
        if n in fixed or n in new and n in ('stubble_a', 'stubble_b', 'dyke_a', 'dyke_b') or n[:6] == 'tracks': continue
        for o in OBJ[n][:len(OBJ[n]) - log.get(n, 0)] if n in new else OBJ[n]:
            d = float(G.bil(hn, o[0], o[2])) - h0(o[0], o[2])
            if abs(d) > .02: o[1] = round(o[1] + d, 3); mv += 1
    for n, x, z in (('sled_a', -19.2, 93.0), ('sled_a', 3.5, 123.4), ('baskets_a', 295, 97.2), ('baskets_a', -61.8, 149.6)): OBJ[n] = [o for o in OBJ[n] if math.hypot(o[0] - x, o[2] - z) > .6]
    for n, k in (('log_snow_a', 1.2), ('bough_a', .8)):                                           # a trunk that a steep bank swallows is not worth placing
        w_, d_ = SIZE[n][0], SIZE[n][2]; first = len(OBJ[n]) - log.get(n, 0)
        OBJ[n] = [o for i, o in enumerate(OBJ[n]) if i < first or min(o[1] + math.tan(o[6]) * a * w_ * o[4] - math.tan(o[5]) * b * d_ * o[4] - G.bil(hn, *world(o[0], o[2], o[3], a * w_ * o[4], b * d_ * o[4])) for a in (-.4, 0, .4) for b in (-.4, .4)) > -k]
    print(f'  open snow: {len(SPOT)} spots, {len(DR)} drifts, moved with the ground {mv} |', {k: v for k, v in sorted(log.items())})
