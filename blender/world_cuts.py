"""Second correction of the big valley, run by level.py when everything is placed and before the masks are painted: world_cuts.apply(globals()).
Nothing random of level.py is touched, so the rest of the level stays where it was. What it does:
  gorge     the ground leaves the columns free: floor in front of every basalt face, plateau behind it; the walls stand in one line on both sides and round the pool
  castle    the ground at the foot of the honmaru walls goes down to the foot of the stones
  corniche  the trail is a shelf of the mountain: filled to the wall on the uphill side, a sloping shoulder on the open side
  things    loose objects follow the ground; scree and stones lie at the foot of faces, no tree hangs on a wall, the two long sights are clear"""
import math, random
import numpy as np
from terrain_kit import sm, lerp, noise, blur, solve, PI

# basalt: x, z, yaw, name, scale. The pivot is the foot of the face, the body goes 4.8 m back and 23.2 m up.
WALLS = [(-44.6, -206, PI / 2 - .06, 'basalt_wall_b', 1.1), (-43.2, -215.6, PI / 2 + .10, 'basalt_wall_a', 1.02), (-47.4, -227.2, PI / 2 - .22, 'basalt_wall_a', 1.05), (-52.8, -238.4, PI / 2 - .34, 'basalt_wall_a', 1.0), (-58.6, -249.4, PI / 2 - .36, 'basalt_wall_a', 1.03), (-63.2, -260.6, PI / 2 - .2, 'basalt_wall_a', 1.05), (-61.6, -271.6, .78, 'basalt_wall_a', 1.1),
         (-48, -282.4, 0, 'basalt_wall_a', 1.1), (-34.4, -271.6, -.78, 'basalt_wall_a', 1.1), (-31.6, -261, -PI / 2 + .06, 'basalt_wall_a', 1.04), (-32.4, -250, -PI / 2 + .24, 'basalt_wall_a', 1.05), (-27.2, -239, -PI / 2 + .34, 'basalt_wall_a', 1.0), (-22.4, -228, -PI / 2 + .26, 'basalt_wall_a', 1.04), (-19.0, -216.6, -PI / 2 + .1, 'basalt_wall_a', 1.02), (-18.6, -206, -PI / 2 - .05, 'basalt_wall_b', 1.1)]
FILL = [(-46.6, -221.4, PI / 2 - .05, 'basalt_wall_b', 1.3), (-51.0, -232.6, PI / 2 - .3, 'basalt_wall_b', 1.22), (-57.4, -277.8, .3, 'basalt_wall_b', 1.42), (-38.6, -277.8, -.3, 'basalt_wall_b', 1.42)]      # close the joints
FALL = (-48, -276.5)

def apply(g):
    G = type('G', (), g); X, Z, OBJ, SIZE, NEWP = G.X, G.Z, G.OBJ, G.SIZE, G.NEWP; H0 = G.H; H = H0.copy(); local, along, rect_sd = G.local, G.along, G.rect_sd; S = G.S; rnd = random.Random(77); PD = np.minimum(G.L_['PD'], G.L_['OPD'])
    # ---------------------------------------------------------------- gorge
    rv = np.array(G.RIVER)[:, :5]; seg = rv[(rv[:, 1] < -196) & (rv[:, 1] > -272)]; D, T = along(seg, 60); wl = np.interp(T, np.arange(len(seg)), seg[:, 2]); wd = np.interp(T, np.arange(len(seg)), seg[:, 3])
    qg = NEWP['gorge'][0]; Dg, Tg = along(qg, 40); yg = np.interp(Tg, np.arange(len(qg)), qg[:, 2]); floor = wl + 1.0 + .07 * np.maximum(D - wd, 0) + .28 * noise(X / 5, Z / 5, 401); k = 1 - sm(2.5, 8, Dg); floor = lerp(floor, yg - .05 + .12 * noise(X / 3, Z / 3, 402), k)
    floor = np.where(Z < -262, np.minimum(floor, 24.9 + .3 * noise(X / 4, Z / 4, 403)), floor); front = np.full_like(X, 99.0)
    for x, z, a, n, s in WALLS:                                                                    # front: metres before (+) or behind (-) the nearest face, inside the span of the walls
        lx, lz = local(x, z, a); w = SIZE[n][0] / 2 * s + 1.2; m = (np.abs(lx) < w) & (lz > -9) & (lz < 14); front = np.where(m & (np.abs(lz) < np.abs(front)), lz, front)
    inside = np.zeros_like(X, bool)                                                                # the room between the walls: everything on the river side of the polygon of the faces
    P = [(x - 2.3 * math.sin(a), z - 2.3 * math.cos(a)) for x, z, a, n, s in WALLS]; P = [(-46.4, -201.6)] + P + [(-16.8, -201.6)]
    px, pz = np.array(P).T; j = len(P) - 1
    for i in range(len(P)): c = ((pz[i] > Z) != (pz[j] > Z)) & (X < (px[j] - px[i]) * (Z - pz[i]) / (pz[j] - pz[i] + 1e-9) + px[i]); inside ^= c; j = i
    path = (PD > .9).astype(float); edge = sm(-200.5, -206, Z)       # south end: opens into the old slope
    H = np.where(inside, lerp(H, np.minimum(H, floor), path * edge), H)
    back = np.where(front < -1.7, front, 99.0); m = (back < 0) & ~inside & (Z < -203); top = 45.6 + 1.3 * noise(X / 6, Z / 6, 404); H = np.where(m & (back > -7) & (Z < -211) & (PD > 1.2), np.maximum(H, top * 1.0), H)      # and the plateau stands right behind the columns
    m = m & (PD > 1.0); H = np.where(m, np.minimum(H, 45.9 + .5 * noise(X / 4, Z / 4, 405) + np.maximum(-back - 5.5, 0) * .9), H)
    m = ~inside & (D < 44) & (Z < -206) & (Z > -281) & (PD > 1.0); H = np.where(m, np.minimum(H, 47.6 + 1.1 * noise(X / 7, Z / 7, 409) + .55 * np.maximum(D - 17, 0)), H)       # no blades of ground above the columns
    lip = (np.abs(X - FALL[0]) < 8.6) & (Z < FALL[1] - 5.2) & (Z > -291); H = np.where(lip, np.maximum(np.minimum(H, 52.2), np.where(np.abs(X - FALL[0]) < 4.4, 49.3, 50.6)), H)       # the river comes over the edge above the ice
    w_ = rv[(rv[:, 1] < -104) & ~((rv[:, 1] < -272.6) & (rv[:, 1] > -281))]                          # the bed stays open under the water, the pool of the fall included
    for part in (w_[w_[:, 1] <= -281], w_[w_[:, 1] > -272.6]):
        Dr, Tr = along(part, 20); kk = np.arange(len(part)); ry, rw = np.interp(Tr, kk, part[:, 2]), np.interp(Tr, kk, part[:, 3]); e_ = Dr - np.minimum(rw, 7.4); H = np.where((Dr < 19) & (e_ < .8) & ((PD > 1.3) | (e_ < -.5)), np.minimum(H, ry - .42 + .30 * sm(-1.4, 0, e_) + .5 * np.maximum(e_, 0)), H)
    for n in ('basalt_wall_a', 'basalt_wall_b'): OBJ[n] = []
    OBJ['waterfall_ice_a'] = [[FALL[0], 23.6, FALL[1], 0, 1.0]]                                       # between the head wall and the pool, where the ground is cut for it
    ix = lambda x, z: (int(np.clip(round(z + S / 2), 0, G.N - 1)), int(np.clip(round(x + S / 2), 0, G.N - 1)))
    for x, z, a, n, s in WALLS + FILL:
        f = [H[ix(*G.world(x, z, a, p, q))] for p in (-4, 0, 4) for q in (1, 2)]; y = min(f) - .8; hh = 23.2 if n[-1] == 'a' else 16.9
        if abs(z + 236.5 + (x + 37.5) * .166) < 8.6 and n[-1] == 'a': y = min(y, 44.35 - hh * s)   # stays under the rope bridge
        if z < -280: y = 24.0
        OBJ[n].append([x, round(y, 3), z, round((a + PI) % (2 * PI) - PI, 4), s])
    for p in G.RIVER:                                                                              # the water that falls is a model: speed above 3 = no ribbon here
        if -281 < p[1] < -271.6: p[4] = 4.0; p[2] = max(p[2], 24.0)
        elif -271.6 <= p[1] < -262: p[2] = min(p[2], 24.0)
    # ---------------------------------------------------------------- castle
    e = rect_sd(-300, 66, 22, 22); qp = NEWP['poterne'][0]; Dp, Tp = along(qp, 40); yp = np.interp(Tp, np.arange(len(qp)), qp[:, 2]); ramp = np.where(Dp < 39, yp - 1.15 * np.maximum(Dp - 2.0, 0), -99)
    lim = np.maximum(57.2 + .35 * noise(X / 5, Z / 5, 406) + .62 * np.maximum(e - 13, 0), ramp); st = (np.abs(X + 298) < 3) & (Z < 45) & (Z > 26); st |= (np.abs(X + 300) < 4.7) & (Z > 78) & (Z < 108); south = (Z > 87.4) & (np.abs(X + 295) < 30.5) & (Z < 128); lim = np.where(south, np.maximum(lim, 58.0), lim)
    m = (e > -.5) & (e < 34) & ~st; H = np.where(m, np.minimum(H, lim), H)
    # ---------------------------------------------------------------- corniche
    q = NEWP['corniche'][0]; q = q[(q[:, 1] > -86) & (q[:, 1] < 40)]; D, T = along(q, 60); L = len(q); y = np.interp(T, np.arange(L), q[:, 2]); i = np.clip(T.astype(int), 0, L - 2); tx, tz = q[i + 1, 0] - q[i, 0], q[i + 1, 1] - q[i, 1]; up_ = (X - q[i, 0]) * tz - (Z - q[i, 1]) * tx > 0                                                          # the mountain is on the east
    ends = sm(0, 9, T) * sm(L - 1, L - 13, T); u = D - 1.5; w1 = noise(X / 7, Z / 7, 407); w2 = noise(X / 3.2, Z / 3.2, 408)
    wall = y + .05 + .10 * np.maximum(u, 0) + 1.55 * np.maximum(u - 1.7 - .9 * w1, 0) + .5 * w2 * sm(2, 5, u); H = np.where(up_ & (u > -.2) & (D < 58), lerp(H, np.maximum(H, np.minimum(wall, y + 34)), ends), H)
    drop = y - .02 - .12 * np.maximum(u, 0) - (1.25 + .35 * w1) * np.maximum(u - 1.3 - .8 * w1 - .3 * w2, 0); H = np.where(~up_ & (u > -.2) & (D < 58), lerp(H, np.maximum(H, drop), ends), H)
    m = (np.abs(u - 6) < 9) & (u > .6) & (D < 58); H = np.where(m, lerp(H, blur(H, 1), .7), H)
    H = np.where((X > 278) & (X < 332) & (Z > -40) & (Z < -10) & (H0 < 5), H0, H)                             # the cave of the dragon under the corniche stays hollow
    H = -8 + np.round((np.clip(H, -7.9, 246) + 8) * 256) / 256; g['H'] = H; gy, gx = np.gradient(H); SL = np.degrees(np.arctan(np.hypot(gx, gy))); g['gxx'], g['gyy'], g['SLOPE'] = gx, gy, SL
    # ---------------------------------------------------------------- what stood on the ground goes with it
    G = type('G', (), g); h, slope = g['h'], g['slope']; h0 = lambda x, z: float(G.bil(H0, x, z)); fixed = re_fixed(OBJ); log = dict(moved=0, gone=0); TREES = G.TREES
    B = [(x, z, a, SIZE[n][0] / 2 * s, 5.0) for x, z, a, n, s in WALLS + FILL] + [(FALL[0], FALL[1], 0, 7.6, 3.2)]
    def in_wall(x, z, r):
        for bx, bz, a, w, d in B:
            c, s = math.cos(a), math.sin(a); dx, dz = x - bx, z - bz; lx, lz = c * dx - s * dz, s * dx + c * dz
            if abs(lx) < w + r and -d - .3 < lz < 1.7 + r: return True
        return False
    for n in list(OBJ):
        if n in fixed: continue
        out = []
        for o in OBJ[n]:
            x, z = o[0], o[2]; d = h(x, z) - h0(x, z)
            if in_wall(x, z, .5 * min(SIZE[n][0], SIZE[n][2]) * o[4] if n not in TREES else .6): log['gone'] += 1; continue
            if abs(d) > .12:
                sl = slope(x, z); big = n.startswith('cliff')
                if big: o = [x, round(min(h(*G.world(x, z, o[3], a * SIZE[n][0] * .4 * o[4], 3)) for a in (-1, 0, 1)) - 2.4 * o[4], 3), *o[2:]]
                elif sl > (40 if n in TREES else 34): log['gone'] += 1; continue
                else:
                    o = [x, round(o[1] + d, 3), *o[2:]]
                    if len(o) > 5: tx_, tz_ = G.tilt_of(x, z, o[3], .8); o[5:7] = [round(tx_, 4), round(tz_, 4)]
                log['moved'] += 1
            out.append(o)
        OBJ[n] = out
    lo_ = go_ = 0
    for n in ('cliff_a', 'cliff_b', 'cliff_c', 'cliff_d'):                                         # a crag stands on the ground in front of it, or it is not there
        out = []
        for o in OBJ[n]:
            w, hh, d = [v * o[4] for v in SIZE[n]]; gr = min(h(*G.world(o[0], o[2], o[3], a * w, d * .5)) for a in (-.4, 0, .4)); air = o[1] - .9 * o[4] - gr
            f0, f1 = h(*G.world(o[0], o[2], o[3], 0, d * .5)), h(*G.world(o[0], o[2], o[3], 0, d * .5 + 4)); near = float(G.bil(PD, o[0], o[2])) < 45
            if near and f0 - f1 > 5.2 and math.hypot(o[0] - 310, o[2] + 25) > 32 or math.hypot(o[0] + 110, o[2] - 272.9) < 3 or math.hypot(o[0] + 109.7, o[2] - 261) < 3: go_ += 1; print('   hung', n, o[:3]); continue                      # its foot is the lip of the next wall: a lump in mid air
            if air > .4:
                if o[1] + hh - air < h(o[0], o[2]) + 1.5 or slope(*G.world(o[0], o[2], o[3], 0, d * .5 + 1)) > 62: go_ += 1; continue
                o = [o[0], round(o[1] - air, 3), *o[2:]]; lo_ += 1
            out.append(o)
        OBJ[n] = out
    print(f'  crags set down {lo_}, removed {go_}')
    # scree and loose stones: down the slope to the foot of the face
    def foot(x, z, lo, hi, reach=26):
        for _ in range(reach * 2):
            s = slope(x, z)
            if s < hi: return (x, z, s) if s > lo else None
            a, b = float(G.bil(gx, x, z)), float(G.bil(gy, x, z)); l = math.hypot(a, b) or 1; x -= a / l * .5; z -= b / l * .5
        return None
    for n, hi, keep in (('scree_a', 36, 38), ('rock_c', 34, 48), ('rock_a', 34, 50), ('rock_b', 34, 52)):
        out = []; a_, b_ = 0, 0
        for o in OBJ[n]:
            mean = max(slope(o[0], o[2]), np.mean([slope(o[0] + p, o[2] + r) for p, r in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6))])) if n == 'scree_a' else slope(o[0], o[2])
            if mean <= keep and not (n == 'scree_a' and mean < 9): out.append(o); continue
            f = foot(o[0], o[2], 8 if n == 'scree_a' else 0, hi); w = SIZE[n][0] * o[4]
            if not f or float(G.bil(PD, f[0], f[1])) < 1.2 + w * .35 or in_wall(f[0], f[1], 1) or any(math.hypot(f[0] - p[0], f[1] - p[2]) < w * .8 for p in out): b_ += 1; continue
            a = math.atan2(-float(G.bil(gx, f[0], f[1])), -float(G.bil(gy, f[0], f[1]))); s = o[4]; tx_, tz_ = G.tilt_of(f[0], f[1], a, 1.0, 1.6); y = h(f[0], f[1]); hang = max(y + math.tan(tz_) * p * SIZE[n][0] * s - math.tan(tx_) * r * SIZE[n][2] * s - h(*G.world(f[0], f[1], a, p * SIZE[n][0] * s, r * SIZE[n][2] * s)) for p in (-.4, 0, .4) for r in (-.4, 0, .4))
            out.append([round(f[0], 3), round(y - min(max(0, hang), .5) - (.02 if n == 'scree_a' else .15), 3), round(f[1], 3), round(a, 4), s, round(tx_, 4), round(tz_, 4)]); a_ += 1
        OBJ[n] = out; print(f'  {n}: {a_} taken down to the foot of a face, {b_} dropped, {len(out)} stand')
    c = 0
    for n in TREES & set(OBJ):
        l = [o for o in OBJ[n] if slope(o[0], o[2]) < 47 and max(h(o[0] + p, o[2] + r) for p, r in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))) - min(h(o[0] + p, o[2] + r) for p, r in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))) < 2.6]; c += len(OBJ[n]) - len(l); OBJ[n] = l
    print('  trees that hung on a wall, removed:', c)
    # the two long sights: nothing taller than the line from the eye to the foot of the landmark
    for (ex, ey, ez), (tx, ty, tz), w0, w1 in (((0, 2.9, 20), (-306, 76, 58), 2.5, 17), ((60, 3.2, 2), (296, 25.5, 92), 2, 19), ((-120, 9, 52), (-306, 80, 58), 2, 14)):
        dx, dz = tx - ex, tz - ez; Ln = math.hypot(dx, dz); c = 0
        for n in TREES & set(OBJ) - {'cedar_sacred'}:                                              # the shrine keeps its tree
            l = []
            for o in OBJ[n]:
                t = ((o[0] - ex) * dx + (o[2] - ez) * dz) / Ln; q_ = abs((o[0] - ex) * dz - (o[2] - ez) * dx) / Ln
                if 2 < t < Ln - 16 and q_ < w0 + (w1 - w0) * t / Ln + SIZE[n][0] * .3 * o[4] and o[1] + SIZE[n][1] * o[4] > ey + (ty - ey) * t / Ln: c += 1
                else: l.append(o)
            OBJ[n] = l
        gmax = max((h(ex + dx * t, ez + dz * t) - ey - (ty - ey) * t, round(t * Ln)) for t in np.linspace(.03, .93, 90)); print(f'  sight to {tx, tz}: {c} trees out of the way, ground above the line by {gmax[0]:.1f} m at {gmax[1]} m')
    # the corniche: crags and stones break the line of the drop
    def free(x, z, r): return float(G.bil(PD, x, z)) > r
    n_ = 0
    for i in range(6, L - 8, 9):
        t = q[i + 1] - q[i - 1]; l = math.hypot(t[0], t[1]); ox, oz = -t[1] / l, t[0] / l                                               # away from the path; side by side test below
        for sg in (1, -1):
            x, z = q[i][0] + sg * ox * 5.6, q[i][1] + sg * oz * 5.6; low = h(x, z) < q[i][2] - 1.5
            if low and i % 2 == 0 and free(x, z, 3.2) and h(x + sg * ox * 2.6, z + sg * oz * 2.6) > q[i][2] - 9.5: a = math.atan2(sg * ox, sg * oz) + rnd.uniform(-.3, .3); s = rnd.uniform(.5, .62); OBJ['cliff_c'].append([round(x, 3), round(q[i][2] - 16.1 * s + rnd.uniform(-.7, .15), 3), round(z, 3), round(a, 4), round(s, 3)]); n_ += 1
            elif low and free(x, z, 2): x, z = q[i][0] + sg * ox * rnd.uniform(3.4, 4.0), q[i][1] + sg * oz * rnd.uniform(3.4, 4.0); s = rnd.uniform(.5, .8); OBJ['rock_b'].append([round(x, 3), round(h(x, z) - .5 * s, 3), round(z, 3), round(rnd.uniform(0, 6.2) - PI, 4), round(s, 3)]); n_ += 1
    print('  objects moved with the ground', log['moved'], 'removed', log['gone'], '| corniche', n_)

def re_fixed(OBJ):
    import re
    return {n for n in OBJ if re.match(r'(castle|ishigaki|basalt_wall|waterfall|rope_bridge|bridge|gassho|watermill|sluice|cave|altar|ice_curtain|bathhouse|onsen|jetty|machiya|minka|teahouse|storehouse|pagoda|pavilion|hall|gate|belltower|torii|steps|shrine|dojo|wall_|terrace|lookout|checkpoint|guard_hut|inari|fisher|watchtower|boardwalk)', n)}
