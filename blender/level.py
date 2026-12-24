"""Yukikage level: the whole valley of Yukimori, 1024 m -> public/layout.json + public/field.bin + docs/renders/level_map.png
Pure numpy, no bpy:  /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 blender/level.py     (OUT=<folder> writes there instead)
  world1.py        ground, house pads and streets of version 1, unchanged to the millimetre
  terrain_plan.py  data of the new land (docs/WORLD2.md): river, paths, pads, ridges, rim
  terrain_land.py  builds the final height field from both (1.5 minutes, then kept in the temp folder)
  level.py         places everything: samples the final ground and books every footprint so nothing overlaps."""
import json, math, os, random, re, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import world1, terrain_land, terrain_plan as TP
from terrain_kit import PI, sm, lerp, noise, fbm, blur, grid
globals().update({k: v for k, v in vars(world1).items() if not k.startswith('__') and k not in ('X', 'Z', 'RAD', 'SD', 'BASE', 'C', 'M', 'PSD', 'H', 'Hs')})      # names of the old village: ST_W, LANE, PATHS, HOUSES, street_at ...
globals().update(grid(1025, 1024.0))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get('OUT', ROOT)
L_ = terrain_land.build(world1); H, PD, NEWP, RIVER = L_['H'], np.minimum(L_['PD'], L_['OPD']), L_['paths'], L_['river']
# trails are trodden into the snow and have low banks on both sides; between lake and trail the shore rolls. Nothing moves under buildings, streets, stairs, bridges and level grounds.
def _calm():
    m = np.minimum(rect_sd(0, 105, 36, 74), np.minimum(rect_sd(GX, GZ, GH, GH), rect_sd(56, 122, 14, 12))); m = np.minimum(m, np.minimum(rect_sd(0, 185, 31, 22), rect_sd(-60, 152, 14, 11, .15)))
    for ho in HOUSES: m = np.minimum(m, np.hypot(X - ho['x'], Z - ho['z']) - .6 * math.hypot(ho['w'], ho['d']))
    for x, z, r in ((*SHR, 11), (*CAMP, 19), (*LEDGE, 12), (0, -40, 20), (0, 38, 12), (119, -112, 36)): m = np.minimum(m, np.hypot(X - x, Z - z) - r)
    for p in TP.PAD: m = np.minimum(m, rect_sd(p[1], p[2], p[4], p[5], math.radians(p[3])))
    for b in TP.BRIDGE: m = np.minimum(m, np.hypot(X - b[0], Z - b[1]) - b[3] * .5 - 2)
    return sm(1, 6, m) * sm(3, 9, L_['RIVERD']) * sm(1, 6, L_['UE']) * (1 - sm(0, .1, L_['RICE'])) * (1 - sm(0, 30, L_['RIMD']))
CALM = _calm(); LS0 = lake_sd(X, Z); _pd = np.minimum(L_['PD'], L_['OPD'])
H = H + CALM * (-.13 * (1 - sm(-.9, .3, _pd)) + .26 * sm(.1, .9, _pd) * (1 - sm(1.3, 3.0, _pd)) * np.clip(.55 + .9 * noise(X / 6, Z / 6, 330), 0, 1.2)) * sm(2.5, 4, LS0)
H = H + CALM * sm(1.6, 5, _pd) * sm(2.4, 5, LS0) * (.75 * sm(.05, .6, noise(X / 10, Z / 10, 331)) - .3 * sm(.1, .6, noise(X / 13, Z / 13, 332))) * (1 - sm(22, 32, np.degrees(np.arctan(np.hypot(*np.gradient(blur(H, 2)))))))
H = -8 + np.round((H + 8) * 256) / 256                                                           # exactly what field.bin can store: props stand on the ground of the game
PMASK = np.maximum(L_['PMASK'], L_['OPM'] * sm(.2, .8, L_['KEEP'])); RIMD, MSD, UE, RIVERD, RICE, KEEP = [L_[k] for k in ('RIMD', 'MSD', 'UE', 'RIVERD', 'RICE', 'KEEP')]
for n_, (q_, hw_) in NEWP.items(): PATHS.append((n_, q_[:, :2], hw_))
gyy, gxx = np.gradient(H); SLOPE = np.degrees(np.arctan(np.hypot(gxx, gyy)))
h = lambda x, z: float(bil(H, x, z)); slope = lambda x, z: float(bil(SLOPE, x, z))

HOUSES = [ho for ho in HOUSES if ho is not DOJO]                                                 # dojo_a stands there now (docs/DOJO.md); the farm becomes minka_a number 3

# ------------------------------------------------------------------ placement
GRID = {}
LSD, CL26, KI48, CL15 = lake_sd(X, Z), noise(X / 26, Z / 26, 120), noise(X / 48, Z / 48, 121), noise(X / 15, Z / 15, 130)            # sampled once: the scalar noise is slow
# sizes of assets that are planned but not in the catalogue yet (docs/WORLD2.md 9.4): placed here, written to the layout as soon as their line exists
CAT = set(SIZE)
for nme, fl, sz in re.findall(r"(\w+): A\('(\w+)', \[([\d., ]+)\]", open(os.path.join(ROOT, 'docs/WORLD2.md')).read()): SIZE.setdefault(nme, [float(v) for v in sz.split(',')])
# measured on the real models (tools/level-probe.mjs), in the house frame: half width of the walls, back line, front line where props can stand, front door x, back door x, eave lamps [(x, z, underside of the eave)]
HM = dict(machiya_a=(3.4, -3.85, 3.95, 1.5, 1.7, [(-2.9, 4.3, 2.9), (2.95, 4.3, 2.9)]), machiya_b=(4.4, -3.45, 3.9, -.6, -2.1, [(-3.5, 3.85, 2.9), (3.5, 3.85, 2.9)]), machiya_c=(2.6, -3.9, 4.45, 1.0, -1.05, [(-1.9, 4.45, 2.8), (1.9, 4.45, 2.8)]),
          minka_a=(5.0, -3.4, 3.65, 2.75, -1.9, [(-3.4, 3.85, 3.02), (4.7, 3.85, 3.02)]), teahouse_a=(4.7, -4.3, 4.55, 0, None, [(-3.6, 4.05, 3.0), (3.6, 4.05, 3.0)]), storehouse_a=(2.55, -3.2, 3.3, 0, None, []))
FZ = lambda ho: HM[ho['name']][2] if ho['name'] in HM else ho['d'] / 2
BACKX = dict(machiya_a=-1.9, machiya_b=2.0, machiya_c=1.5, minka_a=2.6)
def book(x, z, hw, hd, ry=0.0, tag=''):
    """reserves an oriented rectangle"""
    r = math.hypot(hw, hd); it = (x, z, hw, hd, ry, r, tag); BOOK.append(it)
    for i in range(int((x - r) // 8), int((x + r) // 8) + 1):
        for j in range(int((z - r) // 8), int((z + r) // 8) + 1): GRID.setdefault((i, j), []).append(it)
def gap(x, z, r=0.0, ignore=()):
    """metres from a disc to the nearest booking (capped at 8)"""
    best = 8.0; seen = set()
    for i in range(int((x - r - 8) // 8), int((x + r + 8) // 8) + 1):
        for j in range(int((z - r - 8) // 8), int((z + r + 8) // 8) + 1):
            for it in GRID.get((i, j), ()):
                if id(it) in seen or it[6] in ignore: continue
                seen.add(id(it)); c, s = math.cos(it[4]), math.sin(it[4]); dx, dz = x - it[0], z - it[1]; a, b = abs(c * dx - s * dz) - it[2], abs(s * dx + c * dz) - it[3]; d = math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) - r
                if d < best: best = d
    return best
def tilt_of(x, z, ry, k=1.0, e=.6):
    nx, ny, nz = h(x - e, z) - h(x + e, z), 2 * e, h(x, z - e) - h(x, z + e); l = math.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / l * k, ny / l, nz / l * k; c, s = math.cos(ry), math.sin(ry); lx, lz = c * nx - s * nz, s * nx + c * nz
    l = math.sqrt(lx * lx + ny * ny + lz * lz); return math.atan2(lz / l, ny / l), -math.asin(lx / l)
def put(name, x, z, ry=0.0, s=1.0, y=None, tilt=0.0, bookit=True, sink=0.0, lift=0.0, tag=None):
    x, z, ry = float(x), float(z), float(ry); w, hh, d = [v * s for v in SIZE[name]]
    if y is None:
        if tilt >= .5: y = h(x, z)
        else: r = .5 if name in TREES else 1; pts = [world(x, z, ry, a * w * .42 * r, b * d * .42 * r) for a in (-1, 0, 1) for b in (-1, 0, 1)] if name not in TREES else [(x + a * .45, z + b * .45) for a in (-1, 0, 1) for b in (-1, 0, 1)]; hs = [h(*q) for q in pts]; y = min(hs) * .8 + h(x, z) * .2
        y -= sink
    tx, tz = tilt_of(x, z, ry, tilt, max(.6, min(w, d) * .4)) if tilt else (0, 0)
    if tilt:                                                                                   # settle until no corner hangs in the air
        up_ = max(y + math.tan(tz) * a * w - math.tan(tx) * b * d - h(*world(x, z, ry, a * w, b * d)) for a in (-.4, 0, .4) for b in (-.4, 0, .4)); y -= min(max(0, up_ - .08), hh * .22 if name[:4] == 'rock' else 9)
    if name[:4] == 'rock': y = max(y, h(x, z) - .58 * hh)
    elif name in TREES: y = max(y, h(x, z) - .85)
    row = [round(x, 3), round(y + lift, 3), round(z, 3), round((ry + PI) % (2 * PI) - PI, 4), round(s, 3)]
    if tilt: row += [round(tx, 4), round(tz, 4)]
    OBJ.setdefault(name, []).append(row)
    if bookit: book(x, z, w / 2, d / 2, ry, tag or name)
    return row
TREES = {n for n in SIZE if re.match('(pine|cedar|bare|maple|persimmon|plum|bamboo)_', n)} - {'bamboo_stump_a', 'bamboo_top_a'}
def pick(tab):
    r = random.random() * sum(tab.values())
    for k, v in tab.items():
        r -= v
        if r < 0: return k
    return k
def tree(name, x, z, s=1.0, ry=None, clear=.36):
    if gap(x, z, SIZE[name][0] * clear * s) < 0: print('  tree refused', name, round(x), round(z)); return
    put(name, x, z, R(0, 2 * PI) if ry is None else ry, s, bookit=False, sink=.03); book(x, z, .5, .5, 0, 'tree')
def fits(name, x, z, ry, s=1.0, r=None):
    """is the footprint free? tested with discs along the long axis"""
    w, _, d = SIZE[name]; w, d = w * s, d * s
    if r is not None: return gap(x, z, r * .85) >= 0
    q = min(w, d) / 2; L = max(w, d) / 2 - q; n = max(1, math.ceil(L / max(q, .2))) if L > .05 else 0
    return all(gap(*(world(x, z, ry, L * k / n, 0) if w > d else world(x, z, ry, 0, L * k / n)), q * .92) >= 0 for k in range(-n, n + 1)) if n else gap(x, z, q * .92) >= 0
MISS = []                                                                                       # what a scene asked for and did not get: printed with MISS=1
UPRIGHT = re.compile('shrub_|bush_row|flower_peony|lantern|noticeboard|signpost|hokora|komainu|kitsune|stupa|banner|weaponrack|armour|ema|omikuji|parasol|ladder|broom|shovel|mino|stall|tsukubai|drum|kamakura|coop|fence_kennin|umbrella_closed|brazier|cloth|tobacco|nobori|palisade')
def small(name, x, z, ry=None, s=1.0, tilt=None, r=None, force=False, **k):
    """a small prop; skipped when its place is taken. Tall things stand upright, low ones lie on the slope"""
    ry = R(0, 2 * PI) if ry is None else ry
    if tilt is None: tilt = 0.0 if UPRIGHT.match(name) else 1.0
    if not force and not fits(name, x, z, ry, s, r): MISS.append((name, round(float(x), 1), round(float(z), 1))); return None
    return put(name, x, z, ry, s, tilt=tilt, **k)
def wall_line(a, b, skip=(), name='wall_a', L=4.0, y=None):
    """chains straight 4 m walls from a to b (the length should be a multiple of 4)"""
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.hypot(*(b - a)) / L)); f = (b - a) / n; ry = math.atan2(-f[1], f[0])
    for i in range(n):
        if i in skip: continue
        c = a + f * (i + .5); lo = min(h(*(c - f * .48)), h(*c), h(*(c + f * .48))); put(name, *c, ry, 1, y=(lo + .02) if y is None else y)

FA = json.load(open(os.path.join(ROOT, 'blender/level_fa.json')))                               # measured by tools/level-fa.mjs
# keep-free zones that are not objects
for ho in HOUSES:
    if ho['name'] in HM:
        hw, zb, zf, dx, bx, _ = HM[ho['name']]; book(*world(ho['x'], ho['z'], ho['ry'], 0, (zb + zf) / 2), hw, (zf - zb) / 2, ho['ry'], ho['name']); book(*world(ho['x'], ho['z'], ho['ry'], dx, zf + 1.1), 1.0, 1.1, ho['ry'], 'door')
        if bx is not None: book(*world(ho['x'], ho['z'], ho['ry'], bx, zb - 1.4), .95, 1.4, ho['ry'], 'door')
        id_ = f"{ho['name']}_{sum(o['name'] == ho['name'] for o in HOUSES[:HOUSES.index(ho)]) + 1}"; ho['id'] = id_
        for x0_, z0_, x1_, z1_ in FA.get(id_, ()): book(*world(ho['x'], ho['z'], ho['ry'], (x0_ + x1_) / 2, (z0_ + z1_) / 2), (x1_ - x0_) / 2, (z1_ - z0_) / 2, ho['ry'], 'fa')   # what the interiors team stood in front of this house
    else:
        book(ho['x'], ho['z'], ho['w'] / 2, ho['d'] / 2, ho['ry'], ho['name'])
        if ho['name'] == 'hall_a': book(*world(ho['x'], ho['z'], ho['ry'], 0, 7.4), 3.2, 2.0, ho['ry'], 'door')
        if ho['name'] == 'pagoda_a': book(*world(ho['x'], ho['z'], ho['ry'], 0, 6.8), 2.2, 2.0, ho['ry'], 'door')
    OBJ.setdefault(ho['name'], []).append([round(ho['x'], 3), round(ho['y'] - (.07 if ho['name'][:7] == 'machiya' else 0), 3), round(ho['z'], 3), round((ho['ry'] + PI) % (2 * PI) - PI, 4), .86 if ho['name'] == 'gate_a' else 1])                # a slightly smaller gate leaves the pagoda visible above it
for x, z, ry, y in STAIRS: OBJ.setdefault('steps_a', []).append([round(float(x), 3), round(float(y), 3), round(float(z), 3), round((float(ry) + PI) % (2 * PI) - PI, 4), 1]); book(x, z, 1.7, 1.2, ry, 'steps')
OBJ['pavilion_lake'] = [[0, 1.0, -40, 0, 1]]; book(0, -40, 7.5, 7.5, 0, 'pavilion_lake')
OBJ['bridge_section'] = [[0, 0, 30.5 - 6 * i, 0, 1] for i in range(9)]; book(0, 6.5, 1.7, 27, 0, 'bridge')
OBJ['bridge_koi'] = [[round(BK[0], 3), .6, round(BK[1], 3), round(BKD, 4), 1]]; book(*BK, 1.4, 4.5, BKD, 'bridge_koi')
onpath = lambda x, z: float(bil(PD, x, z))

# ---- helpers relative to a house: lx to its left/right, lz from its FRONT wall outwards (negative = towards the back)
def by(ho, name, lx, lz, ry=0.0, s=1.0, side=None, **k):
    """side=None: in front; side=+1/-1: along that side wall, lx = distance from the wall, lz = position along the depth"""
    if side is None: x, z = world(ho['x'], ho['z'], ho['ry'], lx, FZ(ho) + lz * .8)
    else: x, z = world(ho['x'], ho['z'], ho['ry'], side * ((HM[ho['name']][0] + .1 if lx < 1 and ho['name'] in HM else ho['w'] / 2) + lx), lz)
    return small(name, x, z, ho['ry'] + ry, s, **k)
def stack(x, z, ry, n=2, s=1.0, y=None):
    """crates piled as a stair for the climber: n at the back, n-1 in front"""
    c0 = None
    for i in range(n):
        for lv in range(n - i):
            px, pz = world(x, z, ry, i * .98 * s, R(-.04, .04)); 
            if lv == 0:
                if gap(px, pz, .4 * s) < 0: return
                c0 = put('crate_a', px, pz, ry + R(-.1, .1), s, tag='crate_a')
            else: put('crate_a', px, pz, ry + R(-.25, .25), s, y=c0[1] + lv * .8 * s, bookit=False)
LDROP = SIZE['lantern_red'][1] - .02                                                             # no paper lanterns are hung here: every shell and every facade dressing carries its own
# ---- a yard for every house. All helpers skip what does not fit, so that doors, facades and climbing stacks stay free
def item(name, x, z, ry, s=1.0, **k):
    """one thing of a yard, never on a street or trail"""
    w, _, d = SIZE[name]; r = min(w, d) * .5 * s
    if name in TREES:
        if gap(x, z, .7) < 0 or onpath(x, z) < SIZE[name][0] * .2 * s: MISS.append((name, round(x, 1), round(z, 1))); return None
        o = put(name, x, z, ry, s, bookit=False, sink=.04); book(x, z, .55, .55, 0, 'tree'); return o
    if onpath(x, z) < r * .8: MISS.append((name, round(x, 1), round(z, 1))); return None
    return small(name, x, z, ry, s, **k)
CUT = {'coop_a', 'chopblock_a', 'mortar_a', 'ladder_a', 'planks_a', 'jar_a', 'shovel_a', 'boots_a', 'umbrella_closed_a', 'millstone_a', 'weaponrack_a', 'stump_moss_a', 'nets_a', 'pottery_a', 'dummy_a', 'banner_stand_a'}   # every kind of thing in sight costs draw calls: what a facade already shows, or what is seen elsewhere, is left out in the village
def split(n):
    """'cart_a!' lies along the wall instead of standing square to it; 'barrel_a*.9' is scaled"""
    turn = '!' in n; n = n.replace('!', ''); n, _, s = n.partition('*'); return n, float(s or 1) * R(.95, 1.05), turn
def along_wall(ho, side, names, start=.5, off=.1):
    """things in a row against a side wall (side = +-1 seen from the house) or the back wall (side = 0)"""
    hw, zb, zf = HM[ho['name']][:3]; c = -hw + .3 if side == 0 else zb + start; end = hw - .3 if side == 0 else zf - .7
    for n in names:
        if re.split('[!*]', n)[0] in CUT: continue
        n, s, turn = split(n); w, _, d = [v * s for v in SIZE[n]]; w, d = (d, w) if turn else (w, d); t = c
        while t + w <= end:
            m = t + w / 2; lx, lz, a = (m, zb - off - d / 2, PI) if side == 0 else (side * (hw + off + d / 2), m, side * PI / 2); x, z = world(ho['x'], ho['z'], ho['ry'], lx, lz); a += ho['ry'] + (PI / 2 if turn else 0) + R(-.09, .09)
            if fits(n, x, z, a, s) and onpath(x, z) > d * .4 and item(n, x, z, a, s): c = t + w + R(.08, .45); break
            t += .2
def yard(ho, names, box=None, tries=70):
    """things standing free in the back yard (or in another box x0, x1, z0, z1 of the house frame)"""
    hw, zb, zf = HM[ho['name']][:3]; x0, x1, z0, z1 = box or (-hw - .8, hw + .8, zb - 6.3, zb - 1.9)
    for n in names:
        if re.split('[!*]', n)[0] in CUT: continue
        n, s, turn = split(n); w, _, d = [v * s for v in SIZE[n]]; r = .5 if n in TREES else 0
        for k in range(tries):
            x, z = world(ho['x'], ho['z'], ho['ry'], R(x0, x1), R(z0, z1)); a = ho['ry'] + PI + (R(-.7, .7) if not turn else PI / 2 + R(-.2, .2))
            if (gap(x, z, .9) > .5 if r else fits(n, x, z, a, s) and gap(x, z, min(w, d) * .45) > .5) and onpath(x, z) > .6 and slope(x, z) < 26: item(n, x, z, a, s); break
        else: MISS.append((n, ho.get('id'), 'yard'))
def front(ho, names):
    """beside the front door: corners first, then further out"""
    hw, zb, zf = HM[ho['name']][:3]
    for i, n in enumerate(names):
        if re.split('[!*]', n)[0] in CUT: continue
        n, s, turn = split(n); w, _, d = [v * s for v in SIZE[n]]; w, d = (d, w) if turn else (w, d); ok = False
        for lz in (.05, .3, .6, .95, 1.3):
            for k in np.arange(w / 2 - .25, hw * 1.1, .3):
                for sd in ((-1, 1) if i % 2 else (1, -1)):
                    x, z = world(ho['x'], ho['z'], ho['ry'], sd * (hw - k), zf - .35 + lz + d / 2); a = ho['ry'] + (PI / 2 if turn else 0) + R(-.12, .12)
                    if not ok and fits(n, x, z, a, s) and onpath(x, z) > d * .45 + .05: ok = item(n, x, z, a, s)
        if not ok: MISS.append((n, ho.get('id'), 'front'))
def pair(name, ho, lx, lz, s=1.0):
    cx = HM[ho['name']][3] if ho['name'] in HM else 0; z0 = FZ(ho) if ho['name'] in HM else ho['d'] / 2
    for q in range(48):
        p = [world(ho['x'], ho['z'], ho['ry'], cx + k * (lx + .15 * (q % 8)), z0 + lz + .2 * (q // 8)) for k in (-1, 1)]
        if all(gap(*c, .36) >= 0 for c in p): [put(name, *c, ho['ry'], s) for c in p]; return
    MISS.append((name, ho.get('id', ho['name']), 'pair'))
def ivy(ho, side, zs, s=1.0):
    """climbing leaves flat on a blind side wall"""
    hw = HM[ho['name']][0] - (.35 if ho['name'] == 'storehouse_a' else .1)
    for q in zs: x, z = world(ho['x'], ho['z'], ho['ry'], side * hw, q); put('fern_ivy_wall_a', x, z, ho['ry'] + side * PI / 2, s, y=h(x, z) - .08, bookit=False)
def fence_run(name, a, b, skip=(), L=3.0):
    """garden fence in straight 3 m panels; leaves out what would stand in something"""
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.hypot(*(b - a)) / L)); f = (b - a) / np.hypot(*(b - a)) * L; ry = math.atan2(-f[1], f[0])
    for i in range(n):
        c = a + f * (i + .5)
        if i in skip or onpath(*c) < 1.2 or abs(h(*(c + f * .45)) - h(*(c - f * .45))) > 1.3: continue
        if fits(name, *c, ry): put(name, *c, ry, 1, tilt=1.0 if 'kennin' not in name else 0)
FOOT = []                                                                                       # narrow footpaths, painted into the path mask at the end
def foot(*pts, w=.5, k=.72): FOOT.append(([tuple(map(float, p)) for p in pts], w, k))
HAY = lambda ho, lx, lz, side: by(ho, 'haypile_a', lx, lz, side=side)

# ---- lakeside square: torii on the axis of the bridge, pines that frame the pavilion
put('torii_a', 0, 38.6, 0, 1, y=h(0, 38.6) - .05, bookit=False); [book(sx * 2.8, 38.6, .5, .5, 0, 'torii') for sx in (-1, 1)]; book(0, 38, 2.4, 6, 0, 'door')
for x, z in ((12.9, 45.0), (-7.4, 45.9), (15.0, 94.0)): book(x, z, .5, .5, 0, 'npc')             # people stand here
for sx in (-1, 1): put('lantern_stone_a', sx * 5.0, 41.4, 0 if sx < 0 else PI)
tree('pine_c', -9.6, 34.8, 1.05, 2.6); tree('pine_d', -15.4, 36.6, .95); tree('pine_c', 10.4, 35.4, .95, .3); tree('pine_a', 19.6, 35.4, 1.05); tree('plum_a', 7.8, 40.0, .85); tree('maple_a', -17.4, 56.6, .9)
STALLS = [put('stall_a', 15.2, 44.6, -PI / 2 - .12), put('stall_b', 14.8, 48.9, -PI / 2 + .1)]
put('campfire_a', -8.2, 47.2, .4); put('bench_a', -8.6, 49.6, PI, 1); put('bench_a', -10.8, 46.4, PI / 2 + .1, 1); put('bench_a', 5.8, 42.6, PI, 1)
put('signpost_a', 5.6, 52.6, -2.6); put('nobori_a', 17.9, 46.8, -.4); put('nobori_a', 12.4, 51.2, -2.4); put('cart_a', -12.8, 52.9, 1.9); put('noticeboard_a', 9.0, 52.9, PI + .25)
by(SQ['minka'], 'haypile_a', 2.0, 1.5, side=-1); by(SQ['east'], 'haypile_a', 1.9, .5, side=1)
for x, z, ry in ((-6.4, 30.4, 1.25), (7.0, 30.2, -1.2)): put('boat_a', x, z, ry, 1, tilt=.8)
stack(12.0, 40.0, .3, 2); put('barrel_a', 17.0, 51.3, 0); put('barrel_a', 17.8, 51.8, 0); put('sacks_a', 12.9, 46.9, 1.2)
put('parasol_a', -5.9, 43.5, .3, .9, bookit=False); book(-5.9, 43.5, .2, .2, 0, 'pole'); put('bench_a', -6.9, 43.6, PI / 2 + .15); small('teaset_a', -6.9, 43.75, .4, y=h(-6.9, 43.75) + .5, force=True, bookit=False, tilt=0)
put('mortar_a', -14.6, 43.0, 1.2); small('baskets_a', 17.3, 43.0, -1.8); small('bucket_a', -10.4, 48.6, .5); small('firewood_a', -11.9, 48.4, 1.9, .7); small('yukidaruma_a', 9.6, 42.0, -2.7); small('yukidaruma_a', 10.5, 42.4, -2.5, .62); small('sled_a', 11.4, 37.7, .7)
for x, z, ry in ((-13.6, 40.4, .5), (19.6, 39.6, 2.0), (3.9, 35.4, 1.2), (-3.9, 35.2, 2.0)): small('bush_round_a' if x > 0 else 'bush_pine_a', x, z, ry, .8, r=.7)

# ---- the street: lanterns, things to climb, snow piles
ALL = ST_W + ST_E
for k, z in enumerate(np.arange(55.5, 144, 9.0)):
    for sd in ((-1, 1) if k % 3 == 2 else ((-1,) if k % 2 else (1,))):
        for dz in (0, .8, -.8, 1.6, -1.6, 2.4, -2.4, 3.2, -3.2, 4):
            x, t = street_at(z + dz); px, pz = x + sd * math.cos(t) * 4.75, z + dz - sd * math.sin(t) * 4.75
            if gap(px, pz, .62) > .1 and not 90.8 < pz < 97.6 and not 97.8 < pz < 109: put('lantern_post_a' if k % 2 else 'lantern_stone_a', px, pz, t - sd * PI / 2); break
# hay, snow and crates behind the houses: soft landings and stairs for the climber
for i, ho in enumerate(ALL):
    kit = i % 6; a = 1 if i % 2 else -1; e = ho['w'] / 2
    if kit == 1: stack(*world(ho['x'], ho['z'], ho['ry'], a * (e - .3), FZ(ho) + .75), ho['ry'] + (PI if a > 0 else 0), 2)
    x, z = world(ho['x'], ho['z'], ho['ry'], BACKX.get(ho['name'], 0) + R(-.2, .3), -ho['d'] / 2 - 1.75)
    if kit in (0, 2, 4): small('haypile_a', x, z, ho['ry'], r=1.15)
    elif kit == 1: small('snowpile_a', x, z, ho['ry'], r=1.2)
    else: stack(x, z, ho['ry'], 3 if kit == 5 else 2)
for sx, z in ((-1, 66.4), (1, 65.4), (-1, 118.8), (1, 121.2), (1, 131.6), (-1, 129.0), (-1, 76.6)): x, t = street_at(z); small('snowpile_a', x + sx * 6.6, z, PI / 2 + R(-.3, .3), .8, r=.9)
nob = [(1, 58.0), (-1, 87.6), (1, 88.4), (-1, 110.6), (1, 110.6)]
for sx, z in nob: x, t = street_at(z); small('nobori_a', x + sx * 4.9, z, t + (PI if sx > 0 else 0) + PI / 2 * sx, r=.4)
# gate: walls to both sides join it to the houses, so the roofs, the wall tops and the gate make one climbing line
gc = np.array([GATE['x'], GATE['z']]); gd = np.array([math.cos(gt), -math.sin(gt)])
for sx in (-1, 1):
    a = gc + gd * sx * 5.6; b = a + gd * sx * 8.0; wall_line(a, b); put('wall_corner', *(b + gd * sx * .4), gt)
    put('lantern_stone_a', *(gc + gd * sx * 5.4 + np.array([math.sin(gt), math.cos(gt)]) * -5.0), gt + PI)
for q in range(30):
    p = [gc + gd * sx * (3.6 + .15 * (q % 10)) + np.array([math.sin(gt), math.cos(gt)]) * -(3.4 + .5 * (q // 10)) for sx in (-1, 1)]
    if all(gap(*c, .4) >= 0 for c in p): [put('shrub_kadomatsu_a', *c, gt + PI, .95) for c in p]; break
stack(*(gc + gd * 8.4 + np.array([0, 1.15])), gt, 2); stack(*(gc - gd * 8.6 + np.array([0, -1.3])), gt + PI, 2)

# the plaza with the well: the old zelkova holds the middle, the village meets below it
put('well_a', -14.5, 98.0, .1); tree('bare_keyaki', -20.6, 90.0, .92, .7); put('bench_a', -16.6, 89.6, .1); put('bench_a', -11.6, 89.2, 0); put('lantern_post_a', -9.2, 97.6, PI / 2); put('cart_a', -21.6, 96.4, .5); put('jizo_a', -18.6, 98.8, PI); put('jizo_a', -19.3, 98.9, PI, .85); by(ST[2], 'haypile_a', 2.0, 0, side=1)
small('bucket_a', -12.8, 98.7, .4); small('bucket_a', -16.2, 99.0, 1.6, .9); small('hokora_a', -17.4, 98.9, PI); small('umbrella_open_a', -20.4, 99.0, .8); small('sled_a', -19.2, 93.0, 1.1); small('yukidaruma_a', -26.2, 91.4, 1.2); small('yukidaruma_a', -26.9, 92.2, 1.4, .7); small('grass_moss_a', -21.6, 90.6, 0, .9, r=.3); small('grass_litter_a', -19.2, 88.6, 0, r=.3); small('grass_litter_a', -22.6, 88.4, 1, r=.3)
tree('plum_camellia', -26.6, 89.0, .95); tree('persimmon_a', -8.9, 88.7, .72); small('bush_row_a', -14.2, 87.6, 0); small('bush_camellia_a', -25.8, 97.4, 1, .9)

# ---- lane houses and storehouses: climbing lines first
for ho, lx, lz, sd in ((LH[3], 1.9, 0, -1), (LH[1], 1.9, -1, 1)): HAY(ho, lx, lz, sd)
by(LH[2], 'haypile_a', 1.4, -LH[2]['d'] - 1.8)
for x, z, r in ((13, 97.4, 0), (29.2, 97.0, PI), (43.6, 89.2, 0), (57, 90.4, PI), (68.2, 82.2, 0)): put('lantern_post_a', x, z, r)
for i, ho in enumerate(ST):
    a = 1 if i % 2 else -1; stack(*world(ho['x'], ho['z'], ho['ry'], -a * (ho['w'] / 2 + .7), -.6), ho['ry'] + PI / 2, 3)
    if i != 2: by(ho, 'haypile_a', 0, -ho['d'] - 1.8)
# back-yard walls behind both rows of houses, open in front of the storehouses: a second, lower line for the climber
for a, b, sk in (((-19.5, 57), (-19.5, 85), (2,)), ((19.6, 57), (19.6, 77), (2, 3)), ((-21.7, 110), (-21.7, 122), (1,)), ((19.6, 110), (19.6, 138), (2, 3))): wall_line(a, b, sk)
# bamboo fences between neighbours
fence_run('fence_kennin_a', (-12.8, 75.4), (-15.8, 75.4)); fence_run('fence_kennin_a', (-18.4, 119.0), (-21.4, 119.0)); fence_run('fence_kennin_a', (13.0, 130.4), (16.0, 130.4)); fence_run('fence_kennin_a', (28.6, 79.6), (28.6, 88.6)); fence_run('fence_kennin_a', (29.2, 98.6), (29.2, 107.6), skip=(0,)); fence_run('fence_kennin_a', (40.8, 81.6), (40.8, 90.6)); fence_run('fence_kennin_a', (17.6, 81.4), (17.6, 90.4))

# ---- who lives here shows outside (docs/HOUSEHOLDS.md). h_ = house by its number
hid = {ho['id']: ho for ho in HOUSES if 'id' in ho}; H_ = lambda k: hid[k]
yard(H_('machiya_b_1'), ['bare_young', 'bush_aoki_a', 'pottery_a', 'stump_moss_a*.7']); along_wall(H_('machiya_b_1'), -1, ['firewood_a', 'firewood_a']); along_wall(H_('machiya_b_1'), 0, ['pottery_a', 'pottery_a*.8', 'jar_a']); front(H_('machiya_b_1'), ['pottery_a*.8', 'shrub_pot_bonsai_a'])                      # the potter: a wall of wood for the kiln, seconds in the snow
book(41.8, 111, 1.4, 2.2, 0, 'dojo'); yard(H_('machiya_c_2'), ['bare_young', 'chopblock_a', 'stump_moss_a*.6']); along_wall(H_('machiya_c_2'), 1, ['firewood_a', 'planks_a!']); along_wall(H_('machiya_c_2'), 0, ['crate_a', 'broom_a']); front(H_('machiya_c_2'), ['shrub_pot_plum_a'])                                                                            # the mask carver: blocks of cypress
along_wall(H_('machiya_a_1'), 1, ['barrel_a', 'barrel_a', 'barrel_a*.9', 'barrel_a']); along_wall(H_('machiya_a_1'), -1, ['sacks_a', 'ladder_a']); along_wall(H_('machiya_a_1'), 0, ['barrel_a', 'crate_a']); yard(H_('machiya_a_1'), ['shrub_nandina_a', 'tsukubai_a*.8', 'bush_row_a']); pair('shrub_kadomatsu_a', H_('machiya_a_1'), 1.35, .15, .8)   # the sake shop
along_wall(H_('machiya_a_2'), 1, ['bucket_a', 'barrel_a', 'barrel_a']); along_wall(H_('machiya_a_2'), 0, ['bucket_a']); yard(H_('machiya_a_2'), ['cloth_a', 'cloth_a*.9', 'barrel_a', 'bush_yatsude_a', 'plum_a*.8']); front(H_('machiya_a_2'), ['shrub_pot_bamboo_a'])                                                                      # the dyer: cloth on racks, vats
yard(H_('machiya_c_3'), ['plum_a*.75', 'tsukubai_a', 'rock_c*.7', 'bush_pine_a*.8', 'grass_moss_a*.8']); ivy(H_('machiya_c_3'), -1, (-1.2,)); front(H_('machiya_c_3'), ['shrub_pot_bonsai_a'])                                                                                                                                                   # the calligrapher: one stone, one basin, one tree
along_wall(H_('machiya_b_2'), 1, ['firewood_a', 'sacks_a', 'barrel_a']); along_wall(H_('machiya_b_2'), 0, ['bucket_a', 'baskets_a', 'millstone_a']); yard(H_('machiya_b_2'), ['coop_a', 'mortar_a', 'bare_young', 'shrub_nandina_a']); front(H_('machiya_b_2'), ['bench_a', 'barrel_a'])                                                           # the noodle house
front(H_('machiya_a_3'), ['yukidaruma_a', 'yukidaruma_a*.65', 'shrub_pot_bamboo_a']); along_wall(H_('machiya_a_3'), 1, ['sled_a!', 'broom_a', 'umbrella_closed_a']); along_wall(H_('machiya_a_3'), -1, ['bush_yatsude_a']); along_wall(H_('machiya_a_3'), 0, ['shrub_nandina_a', 'boots_a'])                                                           # the school: pupils leave snowmen and sledges
along_wall(H_('machiya_b_3'), -1, ['baskets_a', 'pottery_a', 'bucket_a']); along_wall(H_('machiya_b_3'), 0, ['baskets_a', 'jar_a']); front(H_('machiya_b_3'), ['flower_chrysanthemum_a*.8', 'baskets_a*.9']); along_wall(H_('machiya_b_3'), 1, ['shrub_nandina_a', 'flower_hydrangea_a'])                                                             # the herbalist
along_wall(H_('machiya_c_4'), -1, ['bush_camellia_a', 'shrub_nandina_a']); ivy(H_('machiya_c_4'), 1, (-1.6, .6)); front(H_('machiya_c_4'), ['shrub_pot_plum_a', 'umbrella_closed_a'])                                                                                                                                                                                                  # the blind musician: things that smell and rustle
yard(H_('machiya_b_4'), ['plum_a*.85', 'bush_row_a', 'cloth_a']); along_wall(H_('machiya_b_4'), 0, ['crate_a', 'crate_a', 'crate_a*.9']); along_wall(H_('machiya_b_4'), 1, ['bush_row_a', 'crate_a']); front(H_('machiya_b_4'), ['shrub_pot_bonsai_a', 'shrub_pot_bonsai_a'])                                                              # the silk merchant: a client came in a palanquin
yard(H_('machiya_a_4'), ['kamakura_a', 'yukidaruma_a', 'chopblock_a', 'sled_a']); along_wall(H_('machiya_a_4'), 1, ['planks_a!', 'ladder_a']); along_wall(H_('machiya_a_4'), 0, ['planks_a!']); front(H_('machiya_a_4'), ['bucket_a', 'sled_a!'])                                                                                                                                       # the carpenter's children own the yard
yard(H_('machiya_c_5'), ['dummy_a', 'snowpile_a*.8', 'flower_narcissus_a*.8']); along_wall(H_('machiya_c_5'), 1, ['firewood_a*.7']); front(H_('machiya_c_5'), ['broom_a'])                                                                                                                                                                                                           # the ronin: almost nothing, kept very tidy
yard(H_('minka_a_1'), ['persimmon_a*.9', 'coop_a', 'chopblock_a', 'nets_a']); along_wall(H_('minka_a_1'), 1, ['firewood_a', 'firewood_a']); along_wall(H_('minka_a_1'), 0, ['fishrack_a', 'boat_a!*.8']); front(H_('minka_a_1'), ['bucket_a', 'barrel_a'])                                                                                             # the house on the shore
along_wall(H_('machiya_c_1'), -1, ['firewood_a', 'barrel_a', 'barrel_a']); along_wall(H_('machiya_c_1'), 0, ['sacks_a', 'sacks_a*.9']); yard(H_('machiya_c_1'), ['log_stack_a*.8', 'stump_moss_a*.6', 'weaponrack_a', 'bare_young']); front(H_('machiya_c_1'), ['barrel_a'])                                                                         # the smith: charcoal, water, wood
along_wall(H_('machiya_a_5'), -1, ['crate_a', 'baskets_a', 'baskets_a']); yard(H_('machiya_a_5'), ['bamboo_b*.7', 'bamboo_b*.8', 'bush_aoki_a', 'baskets_a']); front(H_('machiya_a_5'), ['shrub_pot_bamboo_a', 'crate_a'])                                                                                                                       # the lantern maker grows his own bamboo
along_wall(H_('machiya_b_5'), 1, ['fishrack_a', 'barrel_a']); along_wall(H_('machiya_b_5'), -1, ['fishrack_a', 'nets_a']); along_wall(H_('machiya_b_5'), 0, ['barrel_a', 'barrel_a', 'bucket_a']); yard(H_('machiya_b_5'), ['fishrack_a', 'sled_a', 'bush_aoki_a']); front(H_('machiya_b_5'), ['barrel_a', 'bucket_a'])                                    # the fishmonger
yard(H_('machiya_c_6'), ['umbrella_open_a', 'umbrella_open_a', 'umbrella_open_a*.9', 'umbrella_open_a', 'bamboo_b*.7', 'bench_a']); along_wall(H_('machiya_c_6'), 1, ['crate_a', 'baskets_a']); along_wall(H_('machiya_c_6'), -1, ['bush_camellia_a'])                                                                                                                                            # red umbrellas drying on the snow
yard(H_('minka_a_2'), ['tsukubai_a', 'plum_camellia', 'firewood_a', 'bush_row_a', 'parasol_a*.9']); along_wall(H_('minka_a_2'), 1, ['firewood_a', 'sled_a!']); front(H_('minka_a_2'), ['bench_a', 'shrub_pot_bamboo_a']); pair('shrub_kadomatsu_a', H_('minka_a_2'), 1.45, .35, .85); x, z = world(LH[3]['x'], LH[3]['z'], LH[3]['ry'], -7.4, 3.4); item('palanquin_a', x, z, LH[3]['ry'] + .3); x, z = world(LH[3]['x'], LH[3]['z'], LH[3]['ry'], -7.6, -1.6); item('cart_a', x, z, .4)   # the inn
along_wall(H_('storehouse_a_1'), 1, ['sacks_a', 'sacks_a', 'sacks_a*.9']); front(H_('storehouse_a_1'), ['cart_a!']); along_wall(H_('storehouse_a_1'), 0, ['ladder_a', 'baskets_a'])                                                                                                                                                            # rice
along_wall(H_('storehouse_a_2'), 1, ['weaponrack_a', 'crate_a']); front(H_('storehouse_a_2'), ['brazier_a', 'bench_a']); yard(H_('storehouse_a_2'), ['dummy_a', 'banner_stand_a'], box=(-3.6, 3.6, 4.4, 7.0))                                                                                                                                                       # the guards
along_wall(H_('storehouse_a_3'), -1, ['barrel_a', 'barrel_a', 'barrel_a']); along_wall(H_('storehouse_a_3'), 0, ['barrel_a', 'bucket_a', 'barrel_a']); front(H_('storehouse_a_3'), ['bucket_a'])                                                                                                                                               # the brewery
front(H_('storehouse_a_4'), ['drum_a']); along_wall(H_('storehouse_a_4'), 1, ['crate_a', 'crate_a', 'baskets_a']); yard(H_('storehouse_a_4'), ['banner_stand_a'], box=(-3.4, 3.4, 3.8, 5.0))                                                                                                                                                                     # festival things
ivy(H_('storehouse_a_5'), 1, (-1.2, 1.2)); along_wall(H_('storehouse_a_5'), -1, ['bush_yatsude_a', 'jar_a']); front(H_('storehouse_a_5'), ['crate_a'])                                                                                                                                                                                         # what the merchant does not talk about
# tidy greenery along the back lanes and the lane to the east
for x, z, r_ in ((21.8, 74.4, PI / 2), (-21.2, 80.6, PI / 2), (-21.2, 76.8, PI / 2), (45.4, 96.6, .28), (49.6, 87.0, .3), (62.6, 90.0, .28), (70.4, 88.0, .1), (39.6, 97.2, .1), (18.4, 98.0, 0)): small('bush_row_a', x, z, r_, R(.85, 1.0), r=.7)
for n_, x, z, s_ in (('bush_camellia_a', 17.8, 91.0, .9), ('shrub_nandina_a', 46.8, 87.6, 1), ('bush_yatsude_a', 30.0, 90.2, .9), ('bush_aoki_a', 41.2, 97.0, 1), ('shrub_nandina_a', -8.6, 90.6, 1), ('bush_camellia_a', -14.6, 109.0, .85), ('bush_yatsude_a', 14.0, 109.4, .9), ('bush_camellia_a', 8.0, 142.6, .9), ('bush_camellia_a', -8.8, 142.8, .95), ('shrub_nandina_a', 10.4, 143.4, 1), ('shrub_nandina_a', -11.2, 143.0, 1)): small(n_, x, z, None, s_, r=.6)
tree('plum_a', 28.4, 63.0, .9); tree('plum_camellia', 29.6, 75.4, 1); tree('persimmon_a', 30.6, 112.0, .95); tree('bare_young', -29.6, 74.0, 1.2); tree('persimmon_a', -34.6, 64.6, .95); tree('plum_cherry', -29.8, 122.0, .9); tree('bare_young', 46.6, 101.4, 1.1); tree('maple_a', 13.6, 104.0, .6)
# crossing of the lane and the road to the dojo: a roadside god, a place to wait
small('hokora_a', 45.6, 94.4, -.4); small('signpost_a', 50.6, 94.8, 2.6); [small('jizo_a', 44.4 - i * .7, 94.9 + i * .05, -.2, R(.75, 1)) for i in range(3)]; small('bench_a', 53.4, 92.6, PI + .3); small('offering_a', 45.4, 93.2, -.4, .6)
# west gate of the village: six stone children in the snow, and somebody gave them his umbrella
for i in range(6): x, z = world(-33.4, 97.2, .55, (i - 2.5) * .72, 0); small('jizo_a', x, z, .55 + PI + R(-.08, .08), R(.82, 1.02), r=.3)
x, z = world(-33.4, 97.2, .55, 1.0, -.65); small('umbrella_open_a', x, z, .3, r=.3); small('signpost_a', -30.0, 96.2, 2.2); x, z = world(-33.4, 97.2, .55, -3.4, -.5); small('lantern_stone_a', x, z, .5)
foot((-20, 96), (-14.5, 94)); foot((-24.2, 100.4), (-19, 96), (-14, 95))

# ---- grand stairs and the terrace of the pagoda
for i in range(4):
    for sx in (-1, 1): z = 145.6 + i * 5.1; put('lantern_stone_a', sx * 6.2, z, -sx * PI / 2, 1.0, sink=.04)
for sx in (-1, 1): wall_line((sx * 7.6, 165.2), (sx * 27.6, 165.2)); put('wall_corner', sx * 28.1, 165.2); put('wall_corner', sx * 7.1, 165.2); wall_line((sx * 28.1, 165.8), (sx * 28.1, 169.8)); wall_line((sx * 28.1, 174), (sx * 28.1, 202)); put('lantern_post_a', sx * 5.6, 170.6, -sx * PI / 2); put('lantern_stone_a', sx * 7.4, 176.4, PI); put('lantern_post_a', sx * 10.4, 189.0, -sx * PI / 2); wall_line((sx * 28.1, 204.2), (sx * 4.1, 204.2)); put('nobori_a', sx * 7.6, 167.4, PI)
wall_line((-4, 204.2), (4, 204.2)); put('komainu_a', -4.9, 166.8, PI); put('komainu_b', 4.9, 166.8, PI)
put('offering_a', 0, 173.6, PI, 1.1); put('jizo_a', 13.0, 168.0, PI, 1); [put('jizo_a', 14.2 + i * .85, 167.6, PI + R(-.1, .1), R(.85, 1.05)) for i in range(6)]; put('lantern_stone_a', 24.4, 178.6, -PI / 2); put('lantern_stone_a', -10.9, 178.4, PI / 2); put('bench_a', 15.6, 178.8, -PI / 2); put('bench_a', -12, 168.6, 0); put('well_a', -22.5, 170.2, 0)
tree('bare_ginkgo', 16.4, 187.4, 1.05); tree('pine_c', 23.2, 183.6, .9); tree('maple_a', 23.4, 169.6, .95); tree('plum_cherry', -16.2, 172.8, .85); tree('plum_a', 11.8, 180.6, .9); tree('cedar_c', 23.6, 198.0, 1.05); tree('cedar_a', 13.2, 199.4, 1.15); tree('cedar_c', -13.6, 199.8, 1.1); tree('cedar_a', -23.4, 198.6, 1.2); tree('cedar_d', 3.6, 199.2, 1.1); tree('cedar_b', -4.6, 199.6, 1.05); tree('plum_camellia', 25.4, 193.0, 1.1); tree('plum_camellia', -9.4, 201.4, 1); tree('plum_camellia', 8.4, 201.8, 1.05)
stack(-24.4, 194.4, 0, 3); small('haypile_a', 24.6, 189, 0)
for n_, x, z, r_, s_ in (('ema_a', -10.8, 173.2, PI / 2 + .1, 1), ('omikuji_a', -9.6, 166.9, PI, 1), ('tsukubai_a', 9.2, 168.6, PI + .2, 1), ('drum_a', -12.0, 189.4, PI / 2, 1), ('stupa_a', 19.0, 192.6, -.6, 1.15), ('stupa_a', 20.8, 193.6, -.5, .8), ('stupa_a', 17.4, 194.4, -.5, .7), ('incense_a', 0, 0, 0, 1), ('broom_a', -7.0, 172.6, .4, 1), ('bush_row_a', 11.4, 166.4, 0, .9), ('bush_row_a', -14.4, 166.4, 0, .9), ('bush_row_a', -18.2, 166.4, 0, .9), ('bush_row_a', -22.0, 166.4, 0, .9), ('bush_row_a', 26.8, 181.0, PI / 2, .9), ('flower_hydrangea_a', 8.4, 190.6, 0, 1), ('flower_hydrangea_a', -8.2, 191.0, 1, 1), ('bush_camellia_a', -25.6, 176.6, 1, .9), ('grass_litter_a', 15.0, 189.6, 0, 1), ('grass_litter_a', 18.6, 186.0, 2, 1), ('grass_litter_a', 14.4, 184.8, 2, 1), ('grass_litter_a', 17.6, 189.8, 1, 1), ('grass_moss_a', 17.2, 187.0, 1, 1), ('rock_c', 21.4, 190.4, .3, .7), ('grass_moss_a', 22.4, 191.6, 1, .8)):
    if n_ != 'incense_a': small(n_, x, z, r_, s_, **({'r': .5} if n_[:5] in ('grass', 'bush_') else {}))
for sx in (-1, 1): put('bush_yukitsuri_a', sx * 12.6, 162.6 if False else 170.6, .4 * sx, .9) if gap(sx * 12.6, 170.6, .8) > 0 else None
for sx in (-1, 1):
    for i, z in enumerate((146.5, 151.5, 157, 161.5)): tree(('cedar_c', 'cedar_a', 'cedar_d', 'cedar_b')[i], sx * (12 + (i % 3) * 1.6), z, R(.95, 1.15))
    for z in (148.4, 153.6, 158.8): small('bush_round_b' if z > 150 else 'bush_camellia_a', sx * 8.6, z, None, .85, r=.8)

# ---- koi garden
gx0, gx1, gz0, gz1 = GX - GH, GX + GH, GZ - GH, GZ + GH
wall_line((gx0, gz0), (gx1, gz0)); wall_line((gx1, gz0), (gx1, gz1)); wall_line((gx1, gz1), (gx0, gz1)); wall_line((gx0, gz1), (gx0, gz0), skip=(3,)); put('wall_gate', gx0, 84, PI / 2, 1, y=1.15)
for x in (gx0, gx1):
    for z in (gz0, gz1): put('wall_corner', x, z)
sdp = lambda x, z: float(pond_sd(x, z))
for x, z, r in ((86.2, 80.6, .5), (107.4, 84.2, PI), (96.2, 66.2, 0), (82.4, 65.0, 1.2), (77.2, 87.4, PI / 2)): put('lantern_stone_a', x, z, r)
tree('maple_a', 80.6, 74.6, .95); tree('maple_a', 108.8, 69.6, .9); tree('plum_cherry', 91.4, 91.6, .8); tree('plum_a', 79.4, 61.8, .95); tree('pine_c', 94.6, 62.6, 1.0, .4); tree('pine_c', 110.2, 80.4, .9, 1.9); tree('persimmon_a', 80.0, 92.8, .95); tree('bare_young', 109.4, 61.8, 1.2); tree('plum_a', 109.6, 93.6, .85); tree('plum_camellia', 76.6, 78.6, .95); tree('plum_camellia', 86.0, 60.6, 1); tree('plum_camellia', 111.2, 74.6, 1); tree('pine_lean', 81.4, 71.4, .72, .1)
def tent_pine(x, z, s):
    """a garden pine under its umbrella of straw ropes"""
    if gap(x, z, 1.6 * s) < 0: print('  rope tent refused', x, z); return
    a = R(0, 6.28); put('pine_young', x, z, a, 1.95 * s, bookit=False, sink=.05); put('shrub_yukitsuri_a', x, z, a, .84 * s, bookit=False, sink=.05); book(x, z, 1.3 * s, 1.3 * s, 0, 'tent_pine')
tent_pine(87.4, 94.2, 1.0); tent_pine(105.4, 63.6, .92); tent_pine(78.4, 69.0, .8)
put('bench_a', 84.2, 88.2, PI, 1); by(TEA, 'barrel_a', 4.4, .6)
small('tsukubai_a', 95.4, 88.0, PI + .5, 1); small('grass_moss_a', 94.0, 89.0, .4, .8, r=.4); small('grass_moss_a', 96.6, 86.7, 1.4, .7, r=.4); small('flower_fukujuso_a', 93.4, 87.4, 0, .9, r=.4); small('umbrella_closed_a', 96.0, 90.4, 1.2, r=.2); small('parasol_a', 105.2, 86.4, 0, .95, r=.3, bookit=False); small('bench_a', 104.2, 86.6, PI); small('bench_a', 106.3, 86.2, PI - .2); fence_run('fence_kennin_a', (95.0, 95.6), (107.0, 95.6)); fence_run('fence_kennin_a', (75.4, 86.4), (81.4, 87.0)); fence_run('fence_kennin_a', (76.2, 80.4), (82.2, 81.0))
for x, z, s_ in ((102.6, 69.0, .9), (81.6, 78.4, .85), (108.0, 88.6, .85), (89.6, 63.0, .9)): small('bush_yukitsuri_a', x, z, None, s_, r=.8) if sdp(x, z) > .8 else None
for i in range(5): small('flower_peony_a', 96.6 + i * 1.05, 90.6 + .25 * (i % 2), PI + R(-.3, .3), R(.85, 1.05), r=.35)
for i in range(900):                                                                           # rim of stones, then ranks of trimmed bushes
    a = R(0, 2 * PI); x, z = R(gx0 + 2, gx1 - 2), R(gz0 + 2, gz1 - 2); d = sdp(x, z)
    if .55 < d < 1.15 and len(OBJ.get('rock_c', [])) < 28: small('rock_c', x, z, s=R(.45, .85), tilt=.5, r=.55)
for i in range(1500):
    x, z = R(gx0 + 1.6, gx1 - 1.6), R(gz0 + 1.6, gz1 - 1.6); d = sdp(x, z); s = R(.55, 1.05); n = pick(dict(bush_round_a=.46, bush_round_b=.3, bush_pine_a=.12, bush_camellia_a=.08, shrub_nandina_a=.06))
    if d < 1.6 or onpath(x, z) < SIZE[n][0] * .5 * s or noise(x / 5, z / 5, 110) < -.12 + .05 * max(0, d - 5): continue
    if sum(len(OBJ.get(k, [])) for k in ('bush_round_a', 'bush_round_b', 'bush_pine_a')) < 84: small(n, x, z, s=s, r=SIZE[n][0] * .5 * s * .86, tilt=.5 if n[:10] == 'bush_round' else 0)
for i in range(700):                                                                           # what grows on the bank and in the shallows
    x, z = R(gx0 + 2, gx1 - 2), R(gz0 + 2, gz1 - 2); d = sdp(x, z)
    if .1 < d < 1.0 and sum(len(OBJ.get(k, [])) for k in ('flower_narcissus_a', 'grass_moss_a')) < 34: small(random.choice(['flower_narcissus_a', 'grass_moss_a', 'fern_a']), x, z, s=R(.7, 1), r=.45, bookit=True)
for i in range(300):
    x, z = R(83, 107), R(65, 84); d = sdp(x, z)
    if -3.4 < d < -1.3 and len(OBJ.get('reeds_lotus_a', [])) < 7 and gap(x, z, 1.2) > .3: put('reeds_lotus_a', x, z, R(0, 6), R(.75, 1), y=0)
p = np.array(world(*BK, BKD, 0, 5.6))
def stones(q, st=1.15):
    for x, z in resample(q, st, 1): 
        if gap(x, z, .3) > 0 and sdp(x, z) > .3: put('stepstone_a', x, z, R(-.4, .4), R(.85, 1.1), tilt=1, bookit=False, lift=.02)
stones([(76, 84), (84, 84.6), (99, 85.6)]); stones([(84.4, 84.4), (88.4, 82), tuple(p)]); stones([world(*BK, BKD, 0, -5.6), (100, 66), (107, 63.6)])

# ---- dojo of the Crane (docs/DOJO.md): hall, gate, raked square, archery bank; the training props are cloned by src/dojo
wx0, wx1, wz0, wz1 = 42, 70, 110, 134
wall_line((wx0, wz0), (wx1, wz0), skip=(3,)); wall_line((wx1, wz0), (wx1, wz1)); wall_line((wx1, wz1), (wx0, wz1)); wall_line((wx0, wz1), (wx0, wz0))
for x in (wx0, wx1):
    for z in (wz0, wz1): put('wall_corner', x, z)
dj = lambda x, y: (56 - x, 125.6 + y)                                                          # plan of DOJO.md -> world
for n_, x, y, s_ in (('dojo_a', 0, 0, 1), ('dojo_gate_a', 0, -15.6, 1), ('dojo_square_a', 6.6, -11.6, 1), ('dojo_bank_a', -11.8, 6.9, 1), ('dojo_basin_a', -2.7, -9.9, 1), ('lantern_stone_a', -1.8, -14.2, 1), ('lantern_stone_a', 1.8, -14.2, 1), ('nobori_a', -2.7, -14.6, 1), ('nobori_a', 2.7, -14.6, 1)): put(n_, *dj(x, y), PI, s_, y=DJ, bookit=False)
put('plum_a', *dj(-8.8, -14.3), .6, .62, y=DJ - .1, bookit=False); book(56, 122, 14, 12, 0, 'dojo'); book(56, 107.4, 1.8, 2.4, 0, 'door')
tree('pine_c', 48.6, 106.6, .9, 2.2); tree('plum_cherry', 64.8, 106.0, .75); tree('plum_camellia', 73.4, 116.0, 1); tree('plum_camellia', 38.8, 118.0, 1.05)
for x in (44.6, 47.9, 62.6, 65.9): small('bush_row_a', x, 108.7, 0, .92, r=.6)
small('lantern_stone_a', 52.6, 107.6, PI); small('lantern_stone_a', 59.4, 107.6, PI); small('bench_a', 61.6, 107.2, PI); small('weaponrack_a', 67.4, 108.6, PI); small('boots_a', 53.4, 109.0, PI); small('yukidaruma_a', 50.4, 107.8, 2.6)
small('haypile_a', 40.4, 126, 0); stack(72.0, 124.0, PI / 2, 3)                                    # over the wall from outside

# ---- shrine clearing (ref 1)
put('offering_a', *world(*SHR, PI / 2 - .25, 0, 3.6), PI / 2 - .25, .85); 
for k in (-1, 1): put('lantern_stone_a', *world(*SHR, PI / 2 - .25, k * 2.6, 5.4), PI / 2 - .25)
for i in range(4): put('jizo_a', *world(*SHR, PI / 2 - .25, -4.4 - i * .8, 1.6 - i * .25), PI / 2 - .1, R(.8, 1.05))
put('torii_small', -84.8, 46.25, 1.72, 1.4); put('bench_a', *world(*SHR, PI / 2 - .25, 5.6, 2.4), PI / 2 - .9)
for lx, lz, n, s in ((-6.0, -3, 'shrub_bare_a', 1.1), (5.4, -3.4, 'shrub_bare_a', 1.2), (6.8, -.6, 'shrub_bare_a', 1), (-7.2, 0, 'berries_a', 1), (4.2, -5.4, 'berries_a', 1), (-3.6, -5.6, 'rock_c', 1), (7.8, 1.6, 'rock_c', 1.1)): x, z = world(*SHR, PI / 2 - .25, lx, lz); small(n, x, z, s=s)

# ---- farm: persimmons, hens, a horse, and one snowman for each hen
by(FARMH, 'haypile_a', 2.1, 0, side=-1); by(FARMH, 'haypile_a', 4.9, -1.2, side=-1, s=.9); by(FARMH, 'firewood_a', .6, 0, PI / 2, side=1); by(FARMH, 'firewood_a', .6, -2.6, PI / 2, side=1); stack(*world(FARMS['x'], FARMS['z'], FARMS['ry'], -3.3, 0), FARMS['ry'] + PI / 2, 3)
put('well_a', -66.6, 145.6, .3); put('cart_a', -53.4, 147.0, -.9); tree('persimmon_a', -62.8, 143.2, 1.05); tree('persimmon_a', -70.0, 149.8, .95); tree('persimmon_a', -51.4, 143.4, .9); tree('persimmon_a', -71.4, 156.4, .8); put('lantern_post_a', -57.4, 146.0, PI)
for n_, x, z, r_, s_ in (('coop_a', -66.2, 150.4, 2.4, 1), ('chopblock_a', -57.6, 149.6, .6, 1), ('mortar_a', -63.2, 147.2, .4, 1), ('millstone_a', -65.2, 148.4, 1, 1), ('bucket_a', -64.4, 145.2, 0, 1), ('fishrack_a', -55.0, 150.0, -.2, 1), ('sled_a', -51.6, 147.6, .8, 1), ('baskets_a', -61.8, 149.6, 2, 1), ('sacks_a', -51.8, 152.0, 2.6, 1), ('barrel_a', -57.0, 151.2, 0, 1), ('shovel_a', -58.6, 150.6, 0, 1), ('jizo_a', -55.2, 143.2, .2, 1), ('stump_moss_a', -72.2, 146.2, 0, .7)): small(n_, x, z, r_, s_)
for i in range(5): small('yukidaruma_a', -69.8 + i * 1.02, 143.2 - .18 * abs(i - 2), PI + R(-.2, .2), .55 + .07 * i, r=.35)
ivy(FARMS, 1, (-1.0,)); along_wall(FARMS, 0, ['crate_a', 'crate_a', 'sled_a!'])                    # the storehouse everyone says is empty: a sledge behind it, and tracks that go to the wood
foot((-49.2, 161.4), (-46, 166), (-41, 169)); foot((-66.6, 147.2), (-62.5, 150.4)); foot((-57.4, 148), (-51, 151.6))
def fence(pts):
    pts = np.array(pts, float)
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.hypot(*(b - a)); n = max(1, round(L / 3)); f = (b - a) / n
        for i in range(n):
            c = a + f * (i + .5); ry = math.atan2(-f[1], f[0])
            if gap(*c, 1.2) > -.4 and onpath(*c) > 1.4 and slope(*c) < 30: put('fence_a', *c, ry, 1, tilt=1.0)
fence([(-73.5, 161), (-75, 147), (-70, 140.4), (-60.5, 139.6)]); fence([(-52, 139.6), (-45.8, 143)]); fence([(-46, 161), (-60, 163.6), (-73.5, 161)])

# the sacred cedar behind the well, older than the village, with its rope
sq = lambda lx, lz: world(*SHR, PI / 2 - .25, lx, lz); sa = PI / 2 - .25
x, z = sq(3.6, -9.6); put('cedar_sacred', x, z, sa, 1.12, bookit=False, sink=.05); book(x, z, 1.5, 1.5, 0, 'tree')
for lx, lz, n, a, s in ((3.4, 5.6, 'kitsune_a', 0, 1), (-1.9, 6.9, 'kitsune_b', 0, 1), (7.0, 5.0, 'ema_a', -.9, 1), (-6.4, 5.6, 'omikuji_a', .9, 1), (4.8, 8.4, 'tsukubai_a', -1.2, .9), (3.9, -7.0, 'lantern_stone_a', 0, .9), (-1.6, -7.2, 'lantern_stone_a', 0, .9), (-4.6, -7.6, 'bush_camellia_a', 0, 1), (6.4, -7.4, 'bush_camellia_a', 0, .9), (9.8, -6.4, 'log_snow_a', 1.2, .8), (8.8, -2.6, 'stump_moss_a', 0, 1), (.2, -6.4, 'offering_a', 0, .7), (2.4, -10.6, 'grass_moss_a', 0, 1), (-.8, -9.6, 'grass_moss_a', 1, .9), (3.0, -8.0, 'fern_bracken_a', 1, .8), (-8.8, -4.2, 'grass_sasa_b', 0, 1), (8.6, 4.6, 'grass_sasa_b', 1, .9)): x, z = sq(lx, lz); small(n, x, z, sa + a, s, **({'r': .6} if n[:5] in ('grass', 'bush_', 'fern_') else {}))

# ---- mountain stairs and the high shrine (ref 2)
put('torii_a', *T0, A0 + PI, 1, y=TY - .05, bookit=False); [book(*world(*T0, A0, k * 2.8, 0), .5, .5, 0, 'torii') for k in (-1, 1)]
for i, (x, z, a, y) in enumerate(SMALL): put('torii_small', x, z, a + PI, 1.38, y=min(h(*world(x, z, a, k * 2.1, q)) for k in (-1, 0, 1) for q in (-.4, .4)) - .04, bookit=False); [book(*world(x, z, a, k * 1.75, 0), .3, .3, 0, 'torii') for k in (-1, 1)]
for k in (-1, 1): put('lantern_stone_a', *world(*T0, A0, k * 4.7, -1.2), A0 + PI)
for i, (p0, p1, a, y, n) in enumerate(FLIGHTS):
    for f in (.25, .8): sd = 1 if (i + (f > .5)) % 2 else -1; q = p0 + (p1 - p0) * f; q = world(*q, a, sd * 2.5, 0); (put('lantern_stone_a', *q, a - sd * PI / 2, .85) if gap(*q, .4) > 0 else None)
LS = put('shrine_well', *(np.array(LEDGE) + u * 2.2), A0 + PI, .95, y=LY); sh = np.array(LEDGE) + u * 2.2
put('offering_a', *world(*sh, A0 + PI, 0, 3.7), A0 + PI, .9)
for k in (-1, 1): put('lantern_stone_a', *world(*sh, A0 + PI, k * 3.0, 4.6), A0 + PI)
for i in range(5): put('jizo_a', *world(*sh, A0 + PI, 4.4 + i * .8, .6 - i * .35), A0 + PI, R(.8, 1.05))
put('bench_a', *world(*sh, A0 + PI, -5.6, 5.4), A0 + PI); tree('pine_c', *world(*sh, A0 + PI, -7.6, 1.6), 1.0, 2.0)

# ---- bandit camp in a ruined yard
cw = lambda dx, dz: (CAMP[0] + dx, CAMP[1] + dz)
FIRES = [cw(5, 3.4), cw(-7, -5.5)]
for q in FIRES: put('campfire_a', *q, R(0, 3))
for (fx, fz), angs in ((FIRES[0], (.2, 1.35)), (FIRES[1], (-2.7, -1.5, 2.5))):
    for a in angs: x, z = fx + 5.6 * math.sin(a), fz + 5.6 * math.cos(a); (put('tent_a', x, z, a + PI) if gap(x, z, 1.8) > 0 else print('  tent refused', a))
for dx, dz, r, t in ((-3, 14.6, .1, .06), (1.0, 14.9, -.05, -.05), (14.6, -4.0, 1.45, .08), (5.0, -16.4, .3, 0), (-15.4, 2.0, 1.5, .05), (-15.0, 6.2, 1.62, -.06)):
    x, z = cw(dx, dz); o = put('wall_a', x, z, r, 1); 
    if o: o += [round(t, 3), round(t * .6, 3)]; o[1] -= .22
o = put('torii_small', *cw(13.4, 4.6), -1.9, 1.35); o += [.05, .13]; o[1] -= .1
for dx, dz, r, n in ((9.4, 8.6, .4, 3), (-12.4, -1.6, 1.2, 3), (1.4, -13.2, 2, 2)): stack(*cw(dx, dz), r, n)
for n, dx, dz, r in (('cart_a', -2.6, 5.4, .8), ('barrel_a', 1.2, 6.6, 0), ('barrel_a', 2.0, 7.2, 0), ('sacks_a', -.6, 8.0, .4), ('nobori_a', 10.6, -.2, -1.2), ('nobori_a', -4.4, -12.6, .3), ('firewood_a', 8.6, 5.9, .9), ('firewood_a', -10.4, -6.8, 1.4), ('crate_a', -3.8, -5.6, .3), ('barrel_a', -8.4, -2.4, 0), ('haypile_a', -13.0, 9.4, .3), ('dummy_a', 2.6, -6.0, -.8), ('bench_a', 5.0, 5.6, PI), ('bench_a', 2.8, 2.6, PI / 2)): small(n, *cw(dx, dz), r)
foot(cw(0, 15), cw(1, 6), cw(4, 0), cw(0, -5), cw(-5, 0), cw(1, 6), w=1.1, k=.78); foot(cw(4, 0), cw(10, 1), w=.7, k=.74); foot(cw(-5, 0), cw(-10, 2), w=.7, k=.74)
for n, dx, dz, r in (('palanquin_a', 14.5, -2.4, .9), ('chest_a', -9.8, -2.8, .5), ('weaponrack_a', 11.2, 3.2, -1.3), ('brazier_a', -4.4, 10.8, 0), ('cloth_a', -11.6, 3.4, 1.2), ('baskets_a', -8.6, 8.8, .4), ('barrel_a', -9.4, 9.6, 0), ('sacks_a', -7.4, 10.0, 1), ('stump_moss_a', 13.6, 10.4, 0), ('log_stack_a', -2.2, -16.8, .2), ('banner_stand_a', -6.6, 13.4, .3), ('bottle_a', 0, 0, 0)):
    if n not in ('bottle_a', 'chest_a'): small(n, *cw(dx, dz), r)
if 'palanquin_a' in OBJ: o = OBJ['palanquin_a'][-1]; o += [0, .5] if len(o) < 6 else []               # stolen, and tipped over

# ---- small stories along the trails
tr = {n: q for n, q, _ in PATHS}
def beside(name, path_, k, side, off, ry=0.0, s=1.0, **kw):
    q = tr[path_]; i = int(np.clip(k * (len(q) - 1), 1, len(q) - 2)); t = q[i + 1] - q[i - 1]; a = math.atan2(t[0], t[1]); x, z = q[i][0] + side * math.cos(a) * off, q[i][1] - side * math.sin(a) * off; return small(name, x, z, a - side * PI / 2 + ry, s, **kw)
for p_, ks in (('shore_west', (.12, .3, .47, .66)), ('shore_east', (.14, .33, .53, .76)), ('shore_north', (.25, .5, .74)), ('lane_west', (.42, .72)), ('trail_bamboo', (.3, .62, .86)), ('trail_terrace', (.5,)), ('trail_shrine', (.4,))):
    for i, k in enumerate(ks): beside('lantern_stone_a', p_, k, 1 if i % 2 else -1, 2.4)
beside('jizo_a', 'shore_west', .2, -1, 2.4); beside('jizo_a', 'shore_west', .21, -1, 2.4); beside('jizo_a', 'shore_north', .4, 1, 2.3); beside('signpost_a', 'lane_west', .4, -1, 2.3); beside('signpost_a', 'shore_west', .34, 1, 2.3, PI); beside('signpost_a', 'shore_east', .97, -1, 2.6); beside('signpost_a', 'lane_east', .55, 1, 3.0); beside('bench_a', 'shore_west', .55, 1, 2.6); beside('bench_a', 'shore_east', .45, -1, 2.6, 0); beside('bench_a', 'shore_north', .55, 1, 2.6); beside('cart_a', 'lane_west', .85, 1, 2.8, .4)
def shore_boat(a, ry=0):
    d = np.array([math.cos(a), math.sin(a)]); r = 40.0
    while lake_sd(d[0] * r, -40 + d[1] * r) < .6: r += .3
    put('boat_a', d[0] * r, -40 + d[1] * r, math.atan2(-d[0], -d[1]) + ry, 1, tilt=.8)
for a, r in ((2.6, .3), (.3, -.4), (-1.9, .2)): shore_boat(a, r)
put('lantern_stone_a', 5.4, -26.8, PI); put('lantern_stone_a', -5.4, -26.8, PI); tree('pine_c', -11.4, -41, .72, .4); tree('plum_cherry', 11.4, -44.5, .6)
# along every trail of the new land something made by hand each 30 to 45 m: it says that people come here, and where to
nz_ = lambda n: next((k for k, v in dict(sud=('route_sud', 'ancetres', 'renard', 'bois_sud'), ouest=('ote_michi', 'bois_noir', 'poterne', 'charbon'), haut=('gorge', 'lacets', 'lac_haut', 'crete', 'crete_nord', 'corniche', 'guet', 'pont_ouest'), est=('rizieres', 'hameau_bas', 'grues', 'grotte', 'route_col', 'col_dehors', 'sources', 'moulin', 'passerelle')).items() if n in v), 'est')
ALONG = dict(sud=['jizo_a', 'lantern_stone_a', 'log_snow_a', 'stump_moss_a', 'hokora_a', 'firewood_a', 'stupa_a'], ouest=['lantern_stone_a', 'stump_moss_a', 'jizo_a', 'log_snow_a', 'firewood_a', 'bench_a', 'log_stack_a'], haut=['jizo_a', 'rock_c', 'lantern_stone_a', 'stupa_a', 'rock_a', 'bench_a', 'hokora_a'], est=['jizo_a', 'bench_a', 'lantern_stone_a', 'haypile_a', 'signpost_a', 'firewood_a', 'hokora_a', 'sled_a'])
for n_, (q, hw_) in NEWP.items():
    k, i, z0_ = R(14, 26), 0, nz_(n_); lst = ALONG[z0_][:]; random.shuffle(lst)
    while k < len(q) - 9:
        j = int(k); t = q[j + 1] - q[j - 1]; a = math.atan2(t[0], t[1]); nme = lst[i % len(lst)]; sd = 1 if random.random() < .5 else -1
        for sg in (sd, -sd):
            x, z = q[j][0] + sg * math.cos(a) * (hw_ + SIZE[nme][2] * .5 + .55), q[j][1] - sg * math.sin(a) * (hw_ + SIZE[nme][2] * .5 + .55)
            if slope(x, z) < (11 if nme[:3] == 'log' else 20) and bil(RIVERD, x, z) > 5 and bil(RICE, x, z) < .1 and small(nme, x, z, a - sg * PI / 2, 1 if nme != 'jizo_a' else .95):
                if nme == 'jizo_a': [small('jizo_a', *world(x, z, a - sg * PI / 2, e * .75, R(-.1, .1)), a - sg * PI / 2, R(.7, .9), r=.3) for e in ((1,) if i % 2 else (-1, 1))]
                if nme == 'bench_a': small('stump_moss_a', *world(x, z, a - sg * PI / 2, 2.4, 0), 0, .6)
                break
        k += R(30, 46); i += 1
# a signpost wherever trails meet
ends = [(n, q[e][:2]) for n, (q, _) in NEWP.items() for e in (0, -1)]
for n, p in ends:
    if any(math.hypot(o[0] - p[0], o[2] - p[1]) < 15 for o in OBJ.get('signpost_a', [])): continue
    for k in range(60):
        a, r_ = R(0, 6.28), R(2.0, 4.6); x, z = p[0] + r_ * math.cos(a), p[1] + r_ * math.sin(a)
        if .5 < onpath(x, z) < 1.8 and math.hypot(x + 190, z + 190.8) > 3 and slope(x, z) < 20 and bil(RIVERD, x, z) > 4 and small('signpost_a', x, z, math.atan2(p[0] - x, p[1] - z)): break


# ================================================================== the new places (docs/WORLD2.md, section 6): the buildings and what holds the ground. Small dressing comes later.
def cliff(name, x, z, ry, s=1.0, sink=2.0, y=None): put(name, x, z, ry, s, y=(min(h(*world(x, z, ry, a * SIZE[name][0] * .4 * s, b * 3)) for a in (-1, 0, 1) for b in (0, 1)) - sink * s) if y is None else y)
def row(name, a, b, step, ry, y=None, skip=lambda t: False, s=1.0):
    """copies of a wall piece from a to b, `step` metres apart"""
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.hypot(*(b - a)) / step))
    for i in range(n):
        c = a + (b - a) * (i + .5) / n
        if not skip(c): put(name, *c, ry, s, y=y)
# -- mill
put('watermill_a', -59, -158, 0, y=11.4); put('bridge_wood_a', -39, -129, PI / 2, y=5.35, tag='bridge'); put('bridge_log_a', -49.5, -168.5, PI / 2, y=11.7, tag='bridge')
for i in range(4): put('sluice_a', *lerp(np.array([-53.4, -176.5]), np.array([-53.6, -161.8]), (i + .5) / 4), PI / 2 + .01, y=14.0 - i * .16)
# -- gorge and frozen fall
def gorge_wall(n, x, z, ry, s):
    """a column wall: pushed back until the path at its foot is free, sunk until it does not rise through the path or the bridge above it"""
    w, H_w, d = [v * s for v in SIZE[n]]; F = lambda: [world(x, z, ry, p, q) for p in np.linspace(-w / 2, w / 2, 9) for q in np.linspace(-d / 2, d / 2 + .3, 4)]
    y = min(h(*world(x, z, ry, 0, 2.5)), h(*world(x, z, ry, 0, 4))) - 1; foot_ = y
    for _ in range(16):
        if all(onpath(*c) > .9 or h(*c) > foot_ + 9 for c in F()): break
        x, z = world(x, z, ry, 0, -.5)
    for c in F():
        if h(*c) > foot_ + 9 and onpath(*c) < 1.6: y = min(y, h(*c) - H_w - .15)
        if abs(c[1] + 236.5 + (c[0] + 37.5) * .166) < 2.4: y = min(y, 44.3 - H_w)
    put(n, x, z, ry, s, y=y)
for sx, xs in ((1, (-42.5, -41.5, -45.5, -51, -56.5)), (-1, (-19.5, -18.5, -22.5, -28, -33.5))):
    for i, (x, z) in enumerate(zip(xs, (-206, -217, -228, -240, -251))): gorge_wall('basalt_wall_b' if i == 0 else 'basalt_wall_a', x, z, sx * PI / 2 + R(-.15, .15), R(.95, 1.06))
for x, z, a in ((-58.5, -265, 1.0), (-38.5, -266, -1.0)): put('basalt_wall_a', x, z, a, y=22.4)                 # at the foot of the head wall, not on its slope
put('waterfall_ice_a', -48, -272.4, 0, y=23.6); put('rope_bridge_a', -37.5, -236.5, 1.406, y=45.0, bookit=False)
for t in np.linspace(-17, 17, 9): book(-37.5 + t * math.sin(1.406), -236.5 + t * math.cos(1.406), 1.2, 1.2, 1.406, 'bridge')
for _ in range(400):
    if len(OBJ.get('basalt_stub_a', [])) >= 12: break
    k = random.randrange(len(RIVER)); x, z = RIVER[k][0] + R(-10, 10), RIVER[k][1] + R(-1, 1)
    if -272 < z < -200 and onpath(x, z) > 2.6 and gap(x, z, 1.3) > 0 and bil(RIVERD, x, z) > RIVER[k][3] - .6 and slope(x, z) < 34: put('basalt_stub_a', x, z, R(0, 6.28), R(.7, 1.1), sink=.2)
# -- upper lake
put('jetty_a', 58, -312, PI, y=52.6); put('rock_b', 92, -338, .4, .8, tilt=.4); put('hokora_a', 92, -338, PI + .6, y=h(92, -338) + 1.7, bookit=False); tree('pine_c', 4, -313.5, 1.05, 2.0)
# -- onsen
put('bathhouse_a', 203, -257, -PI / 2 + .2, y=48.0); put('onsen_pool_a', 188, -249, .3, y=48.0); put('onsen_pool_b', 199, -240, 0, y=48.0); put('onsen_pool_b', 209, -241, 0, .8, y=48.0)
# -- lookout
put('lookout_a', 291, -120, -PI / 2 - .15, y=86.0); put('hokora_a', 296, -115, -PI / 2, y=86.0)
# -- marsh and cave
put('bridge_wood_a', 91, -13, -.35, y=3.3, tag='bridge'); put('bridge_plank_a', 182, -6, 0, y=1.55, tag='bridge')
for x, z, a in ((148, -30, 1.45), (152, -29.6, 1.75), (182, -24.2, 1.6), (187, -24.8, 1.3), (212, -31.6, 1.3), (216, -32.4, 1.4), (244, -36.8, 1.45), (249, -36.9, 1.65)): put('boardwalk_a', x, z, a, y=h(x, z) + .2, bookit=False)
put('cave_a', 297, -25, -PI / 2, y=1.2, bookit=False); book(297, -25, 6, 9, 0, 'cave'); put('ice_curtain_a', 285.5, -24, -PI / 2, y=1.2, bookit=False); put('altar_cave_a', 303, -27, -PI / 2, y=1.2, bookit=False); put('torii_small', 279, -30, -PI / 2, 1.2, y=h(279, -30) - .05); put('bridge_log_a', 274, -21.5, 0, y=1.35, tag='bridge')
cliff('cliff_c', 304, -42, -2.2); cliff('cliff_d', 306, -7, -1.0, 1, 3.6); cliff('cliff_d', 317, -24, -PI / 2, y=11.5)
# -- hamlet
for n_, x, z, a, y in (('gassho_a', 290, 83, 0, 24), ('gassho_a', 303, 83, 0, 24), ('gassho_a', 302, 101, PI, 24), ('gassho_a', 335, 88, -PI / 2, 28), ('gassho_b', 289, 100.5, PI, 24), ('gassho_b', 263, 117, PI, 18), ('gassho_b', 276, 117, PI, 18)): put(n_, x, z, a, y=y); book(*world(x, z, a, 0, SIZE[n_][2] / 2 + 1.2), 1.2, 1.4, a, 'door')
for i in range(4): put('steps_a', 316.6 + 2.4 * i, 90, -PI / 2, y=24 + i)
put('hokora_a', 281, 79, .5, y=24.0); put('well_a', 296, 92, .3, y=24.0)
# -- terraces: field walls stand against every riser
TW = []
for _ in range(9000):
    x, z = R(212, 262), R(60, 138)
    if slope(x, z) < 40 or onpath(x, z) < 1.6 or len(TW) >= 86: continue
    a, b = float(bil(gxx, x, z)), float(bil(gyy, x, z)); l = math.hypot(a, b); ry = math.atan2(-a, -b); lo, hi_ = h(x - a / l * 1.3, z - b / l * 1.3), h(x + a / l * 1.3, z + b / l * 1.3)
    if hi_ - lo < 1.3 or hi_ - lo > 3 or any(math.hypot(x - p, z - q) < (5.3 if abs(lo - r_) < 1.2 else 1.5) for p, q, r_ in TW): continue
    TW.append((x, z, lo)); put('terrace_wall_a', x, z, ry, y=lo - .12, bookit=False); book(x, z, 3, .45, ry, 'terrace')
# -- checkpoint
G2 = (264, 256, -2.44); put('checkpoint_gate_a', *G2, y=54.0, bookit=False); [book(*world(*G2, k * 3.4, 0), 1.1, 1.8, G2[2], 'gate') for k in (-1, 1)]
for k in (-1, 1):
    for i in range(4): put('palisade_a', *world(*G2, k * (6.5 + 4 * i), 0), G2[2])
put('guard_hut_a', 256, 256, -2.98, y=54.0); put('guard_hut_a', 252, 235, -.6, y=54.0); put('campfire_a', 256, 246, .3, y=54.0); cliff('cliff_c', 306, 312, -2.4); put('scree_a', 300.5, 300, .4, 1.3)
# -- cemetery and fox shrine
CEM = (-100, 238, math.radians(15))
for i in range(9): lx, lz = (-4, 4)[i % 2] if i < 8 else 0, -8 + 4.4 * (i // 2) if i < 8 else -12.5; q = world(*CEM, lx, lz); (put('stupa_b' if 'stupa_b' in SIZE else 'stupa_a', *q, CEM[2] + R(-.06, .06), R(.9, 1.1) if i < 8 else 1.5, y=24.0) if onpath(*q) > .8 else None)
for i in range(400):
    if len(OBJ.get('grave_a', [])) + len(OBJ.get('grave_b', [])) >= 46: break
    q = world(*CEM, round(R(-8.5, 8.5)) * 2.1, round(R(-6, 6)) * 2.2 + R(-.25, .25))
    if onpath(*q) > 1.0 and gap(*q, .55) > .1: o = put(random.choice(['grave_a', 'grave_b']), *q, CEM[2] + R(-.16, .16), R(.85, 1.15), y=24.0); o += [round(R(-.1, .1), 3), round(R(-.1, .1), 3)]
put('inari_a', 10, 304, PI, y=40.0); q = NEWP['renard'][0]; L__ = len(q) - 1
for i in range(14):
    k = int(L__ - 3 - i * 2.6)
    if k > 2: t = q[k + 1] - q[k - 1]; a = math.atan2(t[0], t[1]); put('torii_small', q[k][0], q[k][1], a + PI + R(-.05, .05), 1.12 + R(-.05, .05), y=min(h(*world(q[k][0], q[k][1], a, s_ * 1.7, 0)) for s_ in (-1, 0, 1)) - .08, bookit=False); [book(*world(q[k][0], q[k][1], a, s_ * 1.6, 0), .3, .3, 0, 'torii') for s_ in (-1, 1)]
# -- castle: ishigaki first (y 0 of the piece = its foot, 13 m under the top)
for x, z, a in ((-278, 88, 0), (-278, 44, PI / 2), (-322, 44, PI), (-322, 88, -PI / 2)): put('ishigaki_corner', x, z, a, y=57.0, bookit=False); book(x, z, 6, 6, a, 'ishigaki')
for n_, x, z, a in [('ishigaki_a', x, 88, 0) for x in (-312, -288)] + [('ishigaki_a', -322, z, -PI / 2) for z in (54, 62, 70, 78)] + [('ishigaki_a', -278, z, PI / 2) for z in (54, 62, 70, 78)] + [('ishigaki_a', x, 44, PI) for x in (-312, -304, -288)] + [('ishigaki_b', -306, 88, 0), ('ishigaki_b', -294, 88, 0), ('ishigaki_b', -294, 44, PI)]: put(n_, x, z, a, y=57.0, bookit=False); book(*world(x, z, a, 0, 1.6), SIZE[n_][0] / 2, 3.2, a, 'ishigaki')
row('castle_wall_a', (-322, 87.2), (-278, 87.2), 4, 0, 70.0, lambda c: abs(c[0] + 300) < 4.5); row('castle_wall_a', (-278, 44.8), (-322, 44.8), 4, PI, 70.0, lambda c: abs(c[0] + 298) < 2.5); row('castle_wall_a', (-278.8, 86.4), (-278.8, 45.6), 4, PI / 2, 70.0); row('castle_wall_a', (-321.2, 45.6), (-321.2, 86.4), 4, -PI / 2, 70.0)
put('castle_keep_a', -306, 58, 0, y=70.0); put('castle_stair_a', -300, 92.5, 0, y=58.0); put('wall_gate', -300, 77, 0, 1.25, y=70.0, bookit=False); put('castle_gate_a', -270, 125, 0, y=58.0, bookit=False); [book(-270 + k * 4.4, 125, 2, 3, 0, 'gate') for k in (-1, 1)]
for i in range(6): put('steps_a', -298, 41.8 - 2.4 * i, PI, y=69.0 - i)
put('castle_turret_a', -283, 83, 0, y=70.0, bookit=False); put('castle_turret_a', -283, 49, PI / 2, y=70.0, bookit=False); put('castle_turret_a', -319, 122, 0, .85, y=58.0); put('guard_hut_a', -316, 100, PI / 2, y=58.0); put('guard_hut_a', -285, 102, -PI / 2, 1.2, y=58.0)
for a_, b_, ry in (((-325, 127), (-277, 127), 0), ((-265, 123), (-265, 95), PI / 2), ((-325, 95), (-325, 127), -PI / 2)): row('ishigaki_b', a_, b_, 2, ry, 51.5, s=.5); a_, b_ = [np.array(v) - .6 * np.array([math.sin(ry), math.cos(ry)]) for v in (a_, b_)]; row('castle_wall_a', a_, b_, 4, ry, 58.0)
# -- charcoal burners, watchtower, fishers
put('charcoal_kiln_a', -232.5, -79, 0, y=32.0); put('charcoal_kiln_a', -240, -66, 1.2, y=32.0); put('charcoal_hut_a', -248, -79, PI / 2, y=32.0)
for x, z, a in ((-226.6, -72.6, 1.5), (-228, -68.8, 1.7), (-246, -68, .4), (-249.2, -72.4, 0)): small('log_stack_a', x, z, a)
put('watchtower_ruin_a', -203, -188, .6, y=57.6)
for a in (-2.6, -1.9, -1.2, .75, 1.5, 2.2, 2.9): q = (-200 + 11.5 * math.sin(a), -184 + 10.5 * math.cos(a)); (put('palisade_a', *q, a) if onpath(*q) > 1 else None)
put('tent_a', -191, -181, -1.2); put('tent_a', -196, -176, PI - .4); put('campfire_a', -197, -183, 0)
put('jetty_a', 63, -58, -PI / 2, y=.75); put('jetty_a', 62, -68, -PI / 2, .7, y=.7); put('fisher_hut_a', 71, -51, -PI / 2, y=1.5); put('fisher_hut_a', 72, -68, -PI / 2 - .2, y=1.5); [small('net_rack_a', x, z, a) for x, z, a in ((66.4, -63.4, 1.4), (74.4, -60, 1.6))]
for x, z, r_ in ((58.6, -55.6, .2), (55.2, -60.6, -.1), (55.6, -66.4, .3)): put('boat_a', x, z, r_ + PI / 2, y=-.12, bookit=False)
# -- shadows of the plan that must stay on top of high ground
for n_, x, z, a in (('cliff_c', 262, -196, -PI / 2), ('cliff_d', 262, -150, -PI / 2), ('cliff_c', 276, -104, -PI / 2), ('cliff_d', 300, -70, -PI / 2), ('cliff_c', 326, -30, -PI / 2)):
    w_, _, d_ = SIZE.get(n_, (10, 0, 5))                                                          # below the path, never on it: slide down the slope until the trail is free
    while x > 220 and min(float(bil(PD, *world(x, z, a, p, q))) for p in np.linspace(-w_ / 2, w_ / 2, 7) for q in np.linspace(-d_ / 2, d_ / 2, 4)) < 2.2: x -= .5
    cliff(n_, x, z, a)

# ================================================================== life in the new places (docs/WORLD2.md, section 6): what people use, and the small story each place tells
def scene(rows, pad_=None, y=None):
    for n, x, z, a, *s in rows:
        s = s[0] if s else 1
        if pad_: p_ = PADS[pad_]; x, z = world(p_[1], p_[2], math.radians(p_[3]), x, z); a += math.radians(p_[3])
        if n in TREES: (tree(n, x, z, s, a) if onpath(x, z) > .8 else MISS.append((n, round(x), round(z))))
        else: small(n, x, z, a, s, **({'r': .55} if n[:5] in ('grass', 'bush_', 'fern_', 'flowe') else {}))
PADS = {p[0]: p for p in TP.PAD}
# mill: flour, wet boots of a child, hens
scene([('sacks_a', -61.4, -152.4, .2), ('sacks_a', -62.9, -152.7, -.2, .9), ('cart_a', -70.6, -161.2, .3), ('millstone_a', -56.4, -152.6, .4), ('millstone_a', -55.4, -153.3, 1.4, .9), ('barrel_a', -64.6, -152.4, 0), ('firewood_a', -65.0, -158.8, PI / 2), ('coop_a', -71.6, -157.6, 1.4), ('bucket_a', -54.6, -161.4, .4), ('baskets_a', -64.6, -156.4, 1.6), ('bench_a', -60.0, -150.6, 0), ('sled_a', -68.6, -157.8, .3), ('stump_moss_a', -69.2, -162.4, 0, .8), ('persimmon_a', -71.4, -153.4, 1, 1), ('shrub_nandina_a', -63.6, -161.6, 0), ('haypile_a', -65.4, -164.6, 0, .9), ('log_stack_a', -68.8, -166.0, .3)])
# gorge: someone came to pray under the fall this morning
scene([('offering_a', -55.0, -262.0, 2.4, .7), ('lantern_stone_a', -56.6, -260.6, 2.2, .9), ('jizo_a', -53.6, -262.8, 2.6, .8), ('broom_a', -55.8, -261.0, 1)])
# upper lake: the man at the hole in the ice, the children's snow hut on the shore
scene([('kamakura_a', 21, -302.6, PI), ('yukidaruma_a', 24.6, -302.4, PI - .2), ('yukidaruma_a', 25.6, -302.6, PI, .6), ('sled_a', 17.6, -304.4, .8), ('sled_a', 28.0, -305.4, 2.0), ('bench_a', 47.4, -302.8, PI), ('bush_pine_a', 40.0, -303.4, 0, 1), ('bush_pine_a', -6, -309.6, 1, 1.1), ('rock_a', 72.4, -310.0, 1, .9), ('bush_pine_a', 74.6, -308.6, 2, .9), ('pine_d', 100, -318, 1, .7), ('bare_birch', 12.4, -298, 1, .8), ('bare_birch', 14.6, -296.4, 1, .95), ('bare_birch', 9.8, -296.0, 2, .7), ('nets_a', 62.0, -303.4, 2.8), ('barrel_a', 60.0, -309.0, 0)])
for n_, x, z, a in (('brazier_a', 45.4, -326.4, 0), ('sacks_a', 43.6, -324.8, 1), ('bucket_a', 45.6, -325.0, .4), ('sled_a', 41.6, -327.0, 1.2)): put(n_, x, z, a, .9, y=max(h(x, z), 52.02))
# hot springs: warm stone, green leaves in the snow, a towel too many
scene([('lantern_stone_a', -14, 4.5, 1), ('lantern_stone_a', 6.6, 4.6, PI), ('bench_a', -11.6, 6.8, 2.8), ('bench_a', -1.4, 1.0, PI), ('bucket_a', -3.0, 2.2, 1), ('bucket_a', -12.6, 1.4, 2, .8), ('umbrella_closed_a', -.2, -3.6, -PI / 2), ('umbrella_open_a', -2.6, -.4, .5), ('parasol_a', -13.8, -3.6, 0), ('geta_a', -4.2, 1.2, .5), ('rock_b', -16.4, 7.6, 1, .6), ('rock_a', -4.4, 11.6, 2, .8), ('rock_c', 2.0, 5.6, 0, .9), ('rock_c', -11.2, -4.4, 1, .9), ('rock_c', 15.8, 13.0, 2, 1), ('bush_yatsude_a', -14.8, -.8, 1), ('bush_yatsude_a', -3.4, 7.4, 1), ('bush_aoki_a', 7.4, 13.0, 0), ('bush_camellia_a', 13.0, 3.2, 1), ('fern_bracken_a', -13.0, -5.0, 0, .8), ('fern_bracken_a', 8.4, 6.6, 0, .8), ('fern_a', -5.0, 4.6, 0), ('fern_a', -3.2, -2.4, 0), ('grass_moss_a', -12.6, 5.4, 0, .9), ('grass_moss_a', -2.6, 5.0, 0, .9), ('grass_moss_a', 9.8, 5.2, 0, .8), ('grass_sasa_b', -17.0, 11.0, 0), ('grass_sasa_b', 16.6, 9.4, 0), ('firewood_a', 13.6, -9.8, .2), ('firewood_a', 13.6, -11.0, .2), ('chopblock_a', 9.8, -12.6, 0), ('plum_cherry', -16.6, -9.6, 1, .85), ('maple_a', 14.8, 9.6, 1, .85), ('komainu_a', -17.6, -6.4, -PI / 2, .7)], 'onsen')
# lookout: forty little stones, one for each time somebody came
scene([('lantern_stone_a', 294.6, -122.4, -PI / 2), ('bench_a', 285.2, -117.2, -PI / 2), ('pine_c', 297.6, -124.6, 2, .7), ('pine_c', 296.8, -109.8, 1, .65), ('pine_d', 283.4, -128.4, 2, .6), ('bush_pine_a', 288.4, -125.6, 0), ('bush_pine_a', 297.4, -118.8, 1), ('rock_c', 287.4, -112.4, 1, .9)])
book(-57, -143.5, 4, 4.5, 0, 'clear'); book(87.6, -20.8, 3.6, 3.6, 0, 'clear')
for i in range(18): a = -.6 + i * .11; x, z = 285.4 + 2.0 * math.sin(a * 2) * .3 + i * .27, -113.6 - .12 * (i % 3); put('rock_c', x, z, R(0, 6), R(.13, .2), bookit=False, tilt=0)
# cave of the dragon
scene([('lantern_stone_a', 277.4, -27.0, -PI / 2), ('lantern_stone_a', 277.6, -33.0, -PI / 2), ('hokora_a', 275.4, -35.2, -PI / 2), ('offering_a', 281.0, -32.6, -PI / 2, .8), ('komainu_a', 280.6, -27.4, -PI / 2, .8), ('komainu_b', 280.6, -33.4, -PI / 2, .8), ('nets_a', 264.6, -33.0, 2), ('boat_a', 262.4, -25.6, 1.8), ('bare_willow', 258.0, -40.0, 1, .85)])
# hamlet: smoke, snow being shovelled, hens, a square where children were called in
scene([('lantern_post_a', 284.4, 93.8, 0), ('lantern_post_a', 309.6, 90.2, PI), ('lantern_post_a', 297.4, 94.6, 0), ('bench_a', 295.0, 89.6, 0), ('bench_a', 309.8, 94.8, PI), ('bucket_a', 297.6, 91.2, .4), ('firewood_a', 284.0, 80.6, PI / 2), ('firewood_a', 284.0, 83.4, PI / 2), ('firewood_a', 296.6, 82.0, PI / 2), ('firewood_a', 309.4, 82.4, PI / 2), ('firewood_a', 308.4, 101.4, PI / 2), ('firewood_a', 294.4, 101.6, PI / 2), ('chopblock_a', 312.6, 86.4, .4), ('coop_a', 291.6, 93.6, .3), ('mortar_a', 300.4, 95.0, .8), ('sled_a', 286.6, 93.6, 1.2), ('ladder_a', 296.0, 86.2, PI / 2), ('shovel_a', 298.0, 87.6, 0), ('broom_a', 277.2, 110.6, PI), ('yukidaruma_a', 306.4, 95.0, PI), ('yukidaruma_a', 307.4, 95.2, PI, .6), ('cart_a', 283.8, 105.4, .5), ('haypile_a', 283.0, 111.6, 0), ('haypile_a', 296.4, 106.8, 0), ('haypile_a', 269.6, 119.6, 0, .9), ('barrel_a', 296.8, 85.2, 0), ('sacks_a', 309.0, 86.4, 1), ('baskets_a', 295.0, 97.2, 2), ('fishrack_a', 281.6, 97.8, .4), ('persimmon_a', 313.6, 99.8, 1), ('persimmon_a', 281.4, 90.4, 1, .9), ('persimmon_a', 262.6, 109.4, 1), ('persimmon_a', 326.6, 96.8, 1), ('plum_camellia', 328.6, 81.6, 1), ('bush_camellia_a', 296.4, 80.0, 1), ('shrub_nandina_a', 309.2, 104.6, 1), ('jizo_a', 281.4, 87.0, PI / 2 + .3), ('jizo_a', 281.2, 86.2, PI / 2 + .3, .8), ('jizo_a', 281.6, 87.8, PI / 2 + .3, .7), ('offering_a', 283.0, 78.8, .5, .7), ('kamakura_a', 264.4, 106.6, .4), ('hibachi_a', 330.2, 91.6, 0), ('bench_a', 329.0, 86.0, -PI / 2), ('stump_moss_a', 314.8, 82.4, 0, .7)])
fence_run('fence_a', (316.4, 96.0), (316.4, 105.0)); fence_run('fence_a', (258.4, 122.6), (279.4, 122.6))
foot((282, 92.4), (290, 92.0), (298, 92.6), (306, 91.8), (315, 92.6), w=1.3, k=.82); foot((300, 92), (301, 98), (290, 103), (276, 108), w=.8, k=.76); foot((312, 92), (318, 90), (327, 88), w=.6, k=.74)
foot((-57, -140), (-58, -146), (-60, -151), w=.9, k=.78); foot((-60, -151), (-66, -155.6), (-66.6, -162), w=.6, k=.74); foot((69, -47), (68.6, -56), (69.4, -66), (70, -73), w=.8, k=.76)
cm_ = PADS['cimetiere']; cw_ = lambda a, b: world(cm_[1], cm_[2], math.radians(cm_[3]), a, b); foot(cw_(0, 15), cw_(0, 4), cw_(0, -9), w=1.0, k=.8); foot(cw_(-13, 2), cw_(0, 3), cw_(14, 2), w=.6, k=.74)
foot((-300, 118), (-300, 108), (-300, 96), w=1.4, k=.82); foot((-300, 108), (-290, 104), (-280, 113), w=.9, k=.76); foot((-300, 106), (-310, 103), w=.8, k=.75)
nr_ = 0
for _ in range(1500):                                                                            # rice racks on the flats of the terraces
    if nr_ >= 8: break
    x, z = R(214, 260), R(64, 136)
    if bil(RICE, x, z) > .8 and slope(x, z) < 9 and onpath(x, z) > 2.5 and gap(x, z, 3.2) > .3: put('hasagake_a', x, z, R(-.4, .4), 1); nr_ += 1
# checkpoint: everybody waits for the road to open
scene([('noticeboard_a', 1.5, -9.5, .2), ('stall_b', -13.2, 1.8, 1.7), ('cart_a', -6.6, 8.6, .8), ('cart_a', -8.8, 4.2, .4), ('weaponrack_a', 5.6, 8.2, PI), ('brazier_a', 8.4, -4.0, 0), ('banner_stand_a', 9.8, 4.2, -1.6), ('barrel_a', -10.6, -3.6, 0), ('barrel_a', -11.5, -4.0, 0), ('sacks_a', -10.2, -5.2, .8), ('bench_a', -11.0, 5.4, 1.5), ('bench_a', 3.6, -3.4, 0), ('lantern_post_a', 11.6, -3.2, 0), ('lantern_post_a', -9.6, -8.4, 0), ('nobori_a', 12.6, 3.8, 0), ('nobori_a', 12.6, -5.2, 0), ('palanquin_a', -4.4, -9.8, 1.4), ('drum_a', 3.4, 10.0, PI), ('firewood_a', -14.6, -2.4, PI / 2), ('log_stack_a', -14.6, 9.0, 0), ('haypile_a', -13.6, 11.0, 0), ('pine_d', -15.8, -11.6, 1, .8)], 'col')
stack(*world(254, 244, math.radians(-50), 11.4, 9.6), .4, 3); scene([('cart_a', 297.8, 297.0, 2.4), ('sacks_a', 295.4, 295.0, 1), ('signpost_a', 270.4, 266.6, 2.2)])
if OBJ['cart_a'][-1][0] > 297: o = OBJ['cart_a'][-1]; o[1] -= .12; o[5:] = [.04, .2]                         # its wheel broke when the slope came down
# cemetery: one grave has fresh rice, a sword and no name
scene([(n, x, z, a, s) for n, x, z, a, s in [('jizo_a', -17, -7.6 + i * 1.25, PI / 2, .8 + .05 * (i % 4)) for i in range(12)]], 'cimetiere')
scene([('lantern_stone_a', -7.4, -13, 0), ('lantern_stone_a', 7.4, -13, 0), ('lantern_stone_a', 17.4, -4, -PI / 2), ('lantern_stone_a', 17.4, 6, -PI / 2), ('lantern_stone_a', -13.4, 9.4, PI / 2), ('lantern_stone_a', 11.6, 12.4, PI), ('offering_a', 0, -10.4, 0, .9), ('tsukubai_a', 13.8, 10.0, PI), ('stupa_a', 15.2, -11.6, -.4, .9), ('stupa_a', -14.8, -12.0, .4, 1.1), ('broom_a', 12.4, 11.0, 0), ('bench_a', 15.6, 1.4, -PI / 2), ('stump_moss_a', -18.4, 11.6, 0), ('log_snow_a', 18.0, 12.8, .4, .8), ('grass_moss_a', -10.6, -12.6, 0), ('grass_moss_a', 9.8, -11.6, 1), ('grass_moss_a', -16.0, 10.4, 1), ('fern_bracken_a', 18.6, -10.6, 0), ('fern_bracken_a', -18.6, -11.0, 0), ('bush_camellia_a', 18.4, 9.0, 0)], 'cimetiere')
# fox shrine: every offering has been nibbled
scene([('kitsune_a', 7.6, 299.6, PI), ('kitsune_b', 12.4, 299.6, PI), ('offering_a', 10.2, 300.6, PI, .8), ('lantern_stone_a', 6.6, 302.4, PI), ('lantern_stone_a', 13.6, 302.4, PI), ('maple_a', 3.4, 306.4, 1), ('maple_a', 16.4, 307.0, 1, .9), ('plum_camellia', 2.6, 299.0, 1), ('plum_camellia', 17.4, 300.0, 1, .9), ('bush_camellia_a', 14.8, 295.4, 1), ('grass_sasa_b', 4.6, 294.4, 1), ('grass_litter_a', 4.6, 303.8, 1), ('grass_litter_a', 15.6, 304.4, 1), ('bench_a', 14.8, 297.4, -PI / 2 - .3), ('stump_moss_a', 3.0, 296.4, 0, .8)])
# castle: the lower yard works, the upper one is raked and silent
scene([('dummy_a', -309, 117, 0), ('dummy_a', -306.6, 117.2, .2), ('dummy_a', -304.2, 117, -.2), ('weaponrack_a', -288.6, 98.4, 0), ('weaponrack_a', -288.4, 107.6, PI), ('brazier_a', -293.6, 102.6, 0), ('brazier_a', -275.6, 119.4, 0), ('banner_stand_a', -275.8, 116.6, 0), ('banner_stand_a', -264.8, 116.6, 0) if False else ('banner_stand_a', -277.8, 122.6, 0), ('haypile_a', -311.4, 106.4, 0), ('haypile_a', -318.4, 107.6, 0), ('sacks_a', -311.6, 98.6, .6), ('cart_a', -307.4, 104.4, 1.4), ('barrel_a', -312.0, 95.6, 0), ('barrel_a', -311.2, 95.0, 0), ('well_a', -303.6, 111.4, .2), ('bucket_a', -301.8, 111.6, 0), ('bench_a', -285.6, 110.2, -PI / 2), ('palanquin_a', -271.6, 112.6, .1), ('firewood_a', -291.0, 96.8, 0), ('noticeboard_a', -276.4, 111.4, -PI / 2), ('plum_a', -316.4, 114.0, 1, .9), ('plum_a', -285.6, 116.2, 1, .9), ('lantern_stone_a', -294.6, 109.4, 0), ('lantern_stone_a', -305.2, 109.4, 0), ('armour_a', -289.8, 104.4, -PI / 2)])
stack(-314.6, 124.4, 0, 3, y=None)
scene([('pine_c', -285, 74.6, 1, .85), ('pine_c', -286.6, 60.4, 2, .8), ('pine_lean', -315.6, 78.0, 2, .8), ('lantern_stone_a', -296, 73.4, 0), ('lantern_stone_a', -304, 73.4, 0), ('lantern_stone_a', -289.6, 53.0, 0), ('lantern_stone_a', -289.8, 67.8, -PI / 2), ('bench_a', -281.2, 52.6, PI / 2), ('bush_round_a', -288.4, 72.2, 0), ('bush_round_b', -283.8, 63.6, 0, .9), ('bush_round_a', -284.6, 56.8, 0, .9), ('bush_row_a', -292.2, 84.4, 0), ('bush_row_a', -308.0, 84.4, 0), ('bush_row_a', -311.8, 84.4, 0), ('rock_c', -286.4, 67.4, 1), ('rock_a', -285.0, 69.4, 1, .6), ('tsukubai_a', -290.2, 62.6, -PI / 2), ('bush_yukitsuri_a', -314.6, 72.0, 0), ('bush_yukitsuri_a', -316.8, 68.4, 0, .9), ('grass_moss_a', -287.6, 65.6, 0), ('plum_camellia', -317.4, 83.0, 1), ('komainu_a', -309.0, 71.6, 0), ('komainu_b', -303.0, 71.6, 0)])
# charcoal burners: the bandits take a third of every load
scene([('log_stack_a', -252.6, -68.6, .2), ('log_stack_a', -224.8, -79.6, 1.4), ('firewood_a', -246.0, -83.6, PI), ('firewood_a', -243.2, -83.4, PI), ('firewood_a', -236.4, -83.2, .1), ('sacks_a', -236.4, -77.4, .4), ('sacks_a', -237.4, -76.4, 1), ('sacks_a', -243.8, -75.4, 1.6), ('cart_a', -231.4, -70.8, .8), ('sled_a', -243.6, -71.4, 2), ('chopblock_a', -240.6, -72.0, .4), ('barrel_a', -243.6, -81.4, 0), ('bench_a', -243.4, -78.2, PI / 2), ('lantern_post_a', -241.2, -84.6, 0), ('stump_moss_a', -230.4, -64.6, 0, .8), ('stump_moss_a', -233.0, -62.4, 0, .7), ('stump_moss_a', -226.2, -65.0, 0, .9), ('stump_moss_a', -249.4, -62.6, 0, .8), ('stump_moss_a', -245.0, -60.4, 0, .7), ('stump_moss_a', -224.0, -84.6, 0, .8), ('ladder_a', -249.4, -75.8, 0), ('bucket_a', -234.6, -74.2, 0)])
# tower of the crows
scene([('weaponrack_a', -205.8, -181.6, .4), ('sacks_a', -194.6, -179.8, 1), ('barrel_a', -192.6, -183.8, 0), ('barrel_a', -192.0, -184.8, 0), ('firewood_a', -199.6, -192.0, .4), ('brazier_a', -207.6, -183.0, 0), ('bench_a', -197.2, -180.4, PI), ('nobori_a', -195.0, -187.6, .6), ('cloth_a', -201.4, -178.0, 2.6), ('baskets_a', -190.2, -177.4, 1), ('stump_moss_a', -188.4, -188.8, 0)])
stack(-206.4, -192.4, .8, 3)
# landing: two bowls are set every evening
scene([('fishrack_a', 74.6, -57.2, -1.6), ('fishrack_a', 74.8, -63.6, -1.5), ('fishrack_a', 65.6, -54.6, 1.5), ('nets_a', 66.0, -66.8, 1.4), ('nets_a', 73.6, -72.4, -.3), ('barrel_a', 66.6, -49.6, 0), ('barrel_a', 66.4, -48.6, 0), ('barrel_a', 67.4, -70.4, 0), ('bucket_a', 66.2, -58.4, 1), ('bucket_a', 67.4, -53.0, 0), ('baskets_a', 67.0, -65.4, 1), ('bench_a', 67.0, -61.2, -PI / 2), ('teaset_a', 66.6, -62.6, 0), ('crate_a', 74.4, -53.6, 0), ('firewood_a', 74.8, -49.0, PI / 2), ('lantern_post_a', 66.4, -56.6, -PI / 2), ('bare_willow', 66.4, -79.4, 1, .95), ('bare_willow', 70.6, -40.4, 1, 1), ('stump_moss_a', 77.0, -47.0, 0, .7), ('hokora_a', 78.4, -57.6, PI / 2), ('chopblock_a', 75.2, -69.0, 0)])
# foot of the thousand steps, and the ledge at the top
q0 = np.array(LOWER); scene([('tsukubai_a', q0[0] - 3.4, q0[1] + 1.8, 2.2), ('bench_a', q0[0] + 3.6, q0[1] + 2.4, -2.4), ('noticeboard_a', q0[0] - 4.8, q0[1] - 1.4, 1.6), ('plum_cherry', q0[0] - 8, q0[1] + 6.5, 1, .85), ('jizo_a', q0[0] + 4.4, q0[1] + .4, -1.8), ('jizo_a', q0[0] + 4.7, q0[1] - .4, -1.8, .8)])
scene([('ema_a', *world(*sh, A0 + PI, 5.6, 5.2), A0 + PI - .7), ('kitsune_a', *world(*sh, A0 + PI, 1.7, 5.4), A0 + PI, .9), ('kitsune_b', *world(*sh, A0 + PI, -1.7, 5.4), A0 + PI, .9), ('bush_pine_a', *world(*sh, A0 + PI, 7.8, 2.0), 1), ('stupa_a', *world(*sh, A0 + PI, -4.8, -.8), A0 + PI, .8)])


# ---- rock faces: models stand wherever the ground is too steep for snow, close to where people walk; far walls keep the terrain's own ledges
def faces(limit, reach, tries, r_in):
    n = 0; box_ = 430
    for k in range(tries):
        if n >= limit: break
        x, z = R(-box_, box_), R(-box_, box_); sl = slope(x, z); rd = float(bil(RIMD, x, z))
        if sl < 47 or rd > 46 or onpath(x, z) > reach or onpath(x, z) < 8: continue
        a, b = float(bil(GX8, x, z)), float(bil(GZ8, x, z)); g_ = math.hypot(a, b)
        if g_ < .62: continue
        ry = math.atan2(-a, -b) + R(-.2, .2); drop = h(x + a / g_ * 5, z + b / g_ * 5) - h(x - a / g_ * 5, z - b / g_ * 5)
        if drop < 7: continue
        big_ = drop > 11.5; nm = pick({k_: v_ for k_, v_ in (dict(cliff_a=.3, cliff_b=.3, cliff_c=.3, cliff_d=.18) if big_ else dict(cliff_a=.6, cliff_c=.4)).items() if k_ in CAT}); s = R(.7, 1.0) if not big_ else R(.85, 1.25)
        if gap(x, z, r_in) < .3 or in_view(x, z) or any(onpath(*world(x, z, ry, q, SIZE[nm][2] * .5 * s)) < 2.2 for q in (-6, 0, 6)): continue
        cliff(nm, x, z, ry, s, 2.6); n += 1
        for _k in range(2): q = world(x, z, ry, R(-5, 5) * s, (SIZE[nm][2] * .5 + R(.5, 2.5)) * s); (put('scree_a', *q, ry + R(-.4, .4), R(.8, 1.2), tilt=.8, bookit=False) if _k == 0 and onpath(*q) > 2 else (small('rock_c' if R(0, 1) < .6 else 'rock_a', *q, s=R(.6, 1.1), tilt=.5, sink=.15) if onpath(*q) > 1.5 else None))
    return n

# ---- vegetation. w = where am I; every choice comes from distance to the lake, altitude, slope and two slow noises
VIEW = [((0, 60), (0, -40), 9, 8), (tuple(np.array(LEDGE) + u), (0, -40), 9, 26), ((-60, -10), (0, -40), 6, 12), (LEDGE, (-20, 110), 6, 22)]   # corridors kept open: from, to, start half width, end half width
VLEN = [200, 46, 40, 40]
SIGHTS = [((0, 47), (-48, -275), 4, 13, 322), ((0, 47), (70, -1090), 8, 24, 470), ((0, 20), (-300, 66), 8, 16, 150), ((60, 0), (298, 92), 6, 22, 235), ((30, -306), (70, -1090), 40, 60, 110), ((290, -118), (0, 90), 6, 40, 60), ((290, -118), (-300, 66), 6, 40, 60), ((290, -118), (32, -342), 6, 40, 60), ((283, 92), (150, 60), 10, 40, 70), ((-100, 224), (0, 183), 3, 8, 70), ((-272, 50), (0, 20), 12, 40, 50), ((-234, 150), (-300, 84), 4, 20, 62), ((-206, 112), (-290, 78), 4, 16, 62)]   # section 4 of the plan
for a_, b_, w0_, w1_, l_ in SIGHTS: VIEW.append((a_, b_, w0_, w1_)); VLEN.append(l_)
MENU = dict(pos=[13, 0, -82], look=[5, 9.5, 60]); VIEW.append(((MENU['pos'][0], MENU['pos'][2]), (0, 60), 4, 34)); VLEN.append(40)
def in_view(x, z):
    for (a, b, w0, w1), L in zip(VIEW, VLEN):
        dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz); t = ((x - a[0]) * dx + (z - a[1]) * dz) / l
        if -1 < t < L and abs((x - a[0]) * dz - (z - a[1]) * dx) / l < w0 + (w1 - w0) * t / L: return True
    return False
TREEP = []; TG = {}
def far(x, z, r):
    i, j = int(x // 7), int(z // 7)
    return all(math.hypot(x - a, z - b) >= max(r, .5 * (r + c)) for p in range(i - 1, i + 2) for q in range(j - 1, j + 2) for a, b, c in TG.get((p, q), ()))
def plant_tree(name, x, z, s, sp):
    row = put(name, x, z, R(0, 2 * PI), s, bookit=False, sink=.06); book(x, z, .5, .5, 0, 'tree'); TG.setdefault((int(x // 7), int(z // 7)), []).append((x, z, sp)); TREEP.append((x, z, s, name)); return row
for n in list(OBJ):
    if n in TREES:
        for o in OBJ[n]: TG.setdefault((int(o[0] // 7), int(o[2] // 7)), []).append((o[0], o[2], 4)); TREEP.append((o[0], o[2], o[4], n))
def pick(tab):
    r = random.random() * sum(tab.values())
    for k, v in tab.items():
        r -= v
        if r < 0: return k
    return k
# ---- shore of the lake: willows, leaning pines and piers, each group with room around it. a_ = angle seen from the island
def shore_pt(a, off):
    """point `off` metres from the water line on the ray a, and the way to the water (yaw of +z)"""
    c, s_ = math.cos(a), math.sin(a); r = 38.0
    while float(bil(LSD, c * r, -40 + s_ * r)) < off and r < 110: r += .2
    return c * r, -40 + s_ * r, math.atan2(-c, -s_)
def shore_tree(n, a, off, s=1.0):
    x, z, yaw = shore_pt(a, off)
    if onpath(x, z) < 2.6 or in_view(x, z) or gap(x, z, 1.3) < 0 or h(x, z) < .5: MISS.append((n, round(x), round(z))); return False
    tree(n, x, z, s, yaw - PI / 2 if n == 'pine_lean' else None, .15); return True
def pier(a, extras=()):
    """a landing stage with what fishermen leave beside it"""
    x, z, yaw = shore_pt(a, .3); px, pz = x + math.sin(yaw) * 2.0, z + math.cos(yaw) * 2.0
    if gap(px, pz, 1.8) < 0: print('  pier refused', a); return
    put('pier_a', px, pz, yaw, 1, y=0)
    for n, lx, lz, r_ in extras: q = world(px, pz, yaw, lx, lz); small(n, *q, yaw + r_)
pier(1.33, (('nets_a', -3.2, -4.6, PI), ('bucket_a', 1.9, -3.4, .4), ('bench_a', 3.6, -4.4, 0)))
pier(2.36, (('fishrack_a', 3.0, -4.8, .2), ('barrel_a', -1.9, -3.8, 0), ('nets_a', -4.2, -4.6, PI), ('lantern_post_a', 1.9, -3.4, 0)))
pier(.52, (('boat_a', -4.0, -2.4, .3), ('fishrack_a', 3.2, -4.6, 0), ('bucket_a', -1.8, -3.6, 0), ('lantern_stone_a', 2.0, -3.6, 0)))
pier(-1.32, (('boat_a', 3.4, -2.6, -.2), ('bench_a', -3.0, -4.4, 0), ('barrel_a', 1.8, -4.0, 0), ('lantern_stone_a', -1.9, -3.6, 0)))
pier(-2.75, (('nets_a', 3.2, -4.4, PI), ('sacks_a', -2.0, -3.8, 0)))
for a, off, s in ((1.98, 3.4, 1), (2.12, 4.2, .85), (2.62, 3.2, 1.05), (3.02, 3.6, .95), (-2.92, 4.2, 1), (-2.45, 3.4, .9), (-2.05, 3.6, 1), (-1.55, 3.2, 1.05), (-1.02, 3.8, .9), (.12, 3.4, 1), (.24, 4.4, .85), (.72, 3.2, 1.05), (1.02, 3.6, .95), (1.12, 5.0, .8)): shore_tree('bare_willow', a, off, s)
for a, off, s in ((2.24, 1.8, 1), (2.8, 1.6, .9), (-3.08, 1.7, 1), (-2.6, 1.8, .9), (-2.2, 1.6, 1), (-1.75, 1.8, .9), (-1.18, 1.7, 1), (.05, 1.7, .95), (.38, 1.8, .9), (.62, 1.7, 1), (1.17, 1.8, .85), (1.85, 1.8, .8)): shore_tree('pine_lean', a, off, s)
for a, off, n, s in ((2.5, 5.5, 'plum_cherry', .8), (.9, 6, 'plum_cherry', .85), (-1.42, 6, 'plum_cherry', .75), (2.7, 6.5, 'plum_camellia', 1), (.2, 7, 'plum_camellia', 1), (-2.3, 6, 'plum_camellia', 1), (-2.85, 7, 'maple_a', .8), (.46, 7, 'maple_a', .85)): shore_tree(n, a, off, s)
for k in range(260):                                                                            # headlands of stone with a dwarf pine on them
    if k > 200 or len([1 for o in OBJ.get('bush_pine_a', []) if bil(LSD, o[0], o[2]) < 6]) > 15: break
    a = R(-PI, PI); x, z, yaw = shore_pt(a, R(.2, 1.4))
    if abs(x) < 15 and z > 0 or gap(x, z, 2.2) < 0 or in_view(x, z): continue
    put(pick(dict(rock_a=.6, rock_c=.4)), x, z, R(0, 6.28), R(.7, 1.0), tilt=.45, sink=.25)
    for q in range(3): b = R(0, 6.28); small('rock_c', x + 2.2 * math.cos(b), z + 2.2 * math.sin(b), None, R(.4, .8), tilt=.5, sink=.12)
    b = yaw + PI + R(-.7, .7); small('bush_pine_a', x + 2.5 * math.sin(b), z + 2.5 * math.cos(b), None, R(.7, 1), r=.8)

# bamboo grove: tall moso in the heart, slender kinds at the rim, a few clumps bowed by snow over the path. Fewer and higher than before, one can see between the culms
nb = lambda *k: sum(len(OBJ.get(n, [])) for n in k)
for _ in range(9000):
    x, z = -90 + rng.normal() * 11.5, 108 + rng.normal() * 9.5; d = math.hypot((x + 90) / 25, (z - 108) / 20); pd = onpath(x, z); n = 'bamboo_moso' if random.random() < 1.15 - d and nb('bamboo_moso') < 74 else 'bamboo_a' if random.random() < .6 else 'bamboo_b'
    if d > 1 or pd < (1.9 if n == 'bamboo_moso' else 1.1) or gap(x, z, .6) < .4 or not far(x, z, (2.7 if n == 'bamboo_moso' else 1.75) + d * .7) or slope(x, z) > 38 or n != 'bamboo_moso' and nb('bamboo_a', 'bamboo_b') > 96: continue
    plant_tree(n, x, z, R(.84, 1.18), 2.6 if n == 'bamboo_moso' else 1.6)
q = tr['trail_bamboo']
for k in range(16, len(q) - 24, 7):                                                               # bowed clumps lean over the path (they lean to their own +z)
    if nb('bamboo_bent') >= 9: break
    t = q[k + 1] - q[k - 1]; a = math.atan2(t[0], t[1]); sd = 1 if k % 2 else -1; x, z = q[k][0] + sd * math.cos(a) * 3.0, q[k][1] - sd * math.sin(a) * 3.0
    if math.hypot((x + 90) / 27, (z - 108) / 22) < 1 and gap(x, z, .7) > .1: ry = a - sd * PI / 2; put('bamboo_bent', x, z, ry, R(.85, 1.05), bookit=False, sink=.05); book(x, z, .8, .8, 0, 'tree'); TG.setdefault((int(x // 7), int(z // 7)), []).append((x, z, 2)); TREEP.append((x, z, 1, 'bamboo_bent'))
OUTER = [('nord', lambda x, z: z < -276), ('est', lambda x, z: x > 105 and -52 < z < 140), ('ne', lambda x, z: x > 40 and z <= -52), ('no', lambda x, z: x < -20 and z < -85), ('ouest', lambda x, z: x < -95 and z < 150), ('so', lambda x, z: x < -30 and z >= 150), ('sud', lambda x, z: x < 125), ('se', lambda x, z: True)]
ZTAB = dict(nord=dict(pine_c=.32, pine_d=.18, bare_b=.28, bare_birch=.12, pine_b=.1), est=dict(bare_a=.32, bare_b=.22, bare_willow=.12, pine_a=.1, pine_d=.12, maple_a=.05, bare_young=.07), ne=dict(pine_b=.34, pine_d=.2, pine_red_a=.12, pine_a=.1, cedar_b=.08, bare_birch=.1, pine_young=.06), no=dict(cedar_b=.24, cedar_d=.2, bare_b=.14, bare_birch=.14, pine_b=.14, cedar_a=.08, cedar_young=.06),
            ouest=dict(cedar_a=.34, cedar_c=.2, cedar_b=.16, cedar_d=.2, cedar_young=.05, bare_b=.03, pine_d=.02), so=dict(cedar_a=.4, cedar_c=.3, cedar_d=.24, cedar_young=.06), sud=dict(cedar_b=.32, cedar_d=.26, cedar_a=.1, cedar_c=.1, pine_b=.08, pine_red_a=.08, cedar_young=.06), se=dict(bare_a=.26, bare_birch=.14, pine_a=.16, pine_red_a=.14, pine_red_b=.1, pine_b=.1, maple_a=.06, pine_young=.04))
ZDEN = dict(nord=.10, est=.30, ne=.66, no=.66, ouest=.95, so=.8, sud=.95, se=.55); GIANT = 'sugi_giant_a' if 'sugi_giant_a' in SIZE else 'cedar_c'
if GIANT: TREES.add(GIANT)
def giant(x, z, s=1.0):
    if gap(x, z, .9) < .05: return
    put(GIANT, x, z, R(0, 6.28), s if GIANT[:4] == 'sugi' else 1.5 * s, bookit=False, sink=.1); book(x, z, 1.1, 1.1, 0, 'tree'); TG.setdefault((int(x // 7), int(z // 7)), []).append((x, z, 7.5)); TREEP.append((x, z, 1.4, 'cedar_a'))
q = NEWP['ancetres'][0]
for k in range(16, 60, 8):                                                                     # the double row that leads to the graves
    t = q[k + 2] - q[k - 2]; a = math.atan2(t[0], t[1])
    for sd in (-1, 1): giant(*world(q[k][0], q[k][1], a, sd * 4.6 + R(-.4, .4), R(-.6, .6)), R(.92, 1.08))
for i in range(9): a = CEM[2] + i * 2 * PI / 9 + .3; x, z = CEM[0] + 24 * math.sin(a), CEM[1] + 21 * math.cos(a); (giant(x, z, R(.9, 1.12)) if onpath(x, z) > 2.2 else None)
def zone(x, z):
    for n_, f_ in OUTER:
        if f_(x, z): return n_
def forest(target, lim, inner):
    count = 0
    for _ in range(170000):
        if count >= target: break
        x, z = R(-lim, lim), R(-lim, lim); r = math.hypot(x, z)
        if (r > 172) == inner: continue
        rd = float(bil(RIMD, x, z)); y, sl = h(x, z), slope(x, z); pd = onpath(x, z)
        if rd > 62 or y < .7 or y > 82 or sl > (43 if inner else 46) or pd < 1.5 or in_view(x, z): continue
        d = float(bil(LSD, x, z)); ms = float(bil(MSD, x, z)); w_ = min(d, ms if x > 70 else 99, float(bil(RIVERD, x, z)) - 1.5)
        if w_ < 2.2 or bil(UE, x, z) < 5 or math.hypot((x + 90) / 27, (z - 108) / 22) < 1: continue
        clump = float(bil(CL26, x, z)); kind = float(bil(KI48, x, z)); village = rect_sd(0, 105, 40, 70, 0, x, z) < 0
        if inner:
            west = float(1 - sm(-74, -58, x)) * float(sm(-60, -20, z)) * float(1 - sm(118, 136, z)); dens = .10 + .5 * float(sm(18, 75, d)) + .45 * float(sm(130, 185, r)) + .45 * west + .55 * clump
            if village: dens = .10 + .3 * clump
            if x > 60 and 40 < z < 110: dens -= .25
            if west > .5: tab = dict(cedar_a=.32, cedar_c=.2, cedar_b=.15, cedar_d=.18, cedar_young=.07, bare_b=.04, pine_d=.03)
            elif village: tab = dict(plum_a=.12, plum_camellia=.16, pine_b=.12, bare_b=.12, bare_young=.13, persimmon_a=.1, maple_a=.1, cedar_d=.1, pine_young=.06)
            elif w_ < 26: tab = dict(pine_a=.24, pine_d=.16, pine_c=.14, bare_a=.14, bare_b=.1, bare_willow=.1, maple_a=.04, pine_young=.05, plum_camellia=.03)
            elif kind > .22: tab = dict(bare_a=.32, bare_b=.24, bare_birch=.16, maple_a=.06, pine_b=.1, bare_young=.1)
            elif kind < -.25: tab = dict(cedar_a=.26, cedar_b=.2, cedar_c=.16, cedar_d=.22, cedar_young=.08, pine_b=.06)
            else: tab = dict(pine_a=.24, pine_b=.16, pine_d=.18, pine_red_a=.13, pine_red_b=.09, cedar_d=.1, bare_a=.05, pine_young=.07)
        else:
            zn = zone(x, z); tab = ZTAB[zn]; dens = ZDEN[zn] * (1 + .75 * clump) * (1 - .5 * float(sm(50, 62, y))) * (1 - float(sm(64, 80, y))) * (1 - .45 * float(sm(26, 42, sl))) * (1 - .6 * float(sm(20, 60, rd)))
            if zn == 'est' and w_ < 22: tab = dict(bare_a=.3, bare_willow=.34, bare_b=.2, pine_c=.08, bare_young=.08)
            if zn == 'nord' and rd > 0: dens *= 2.2
            if bil(RICE, x, z) > .05 or 208 < x < 264 and 56 < z < 140: continue
        dens = min(max(dens, .015), 1)
        if random.random() > dens ** 1.25: continue
        n = pick(tab); s = R(.78, 1.22) * (1.12 if not inner and zn == 'ouest' else 1); w = SIZE[n][0]; sp = w * s * float(lerp(1.08, .58, dens))
        if pd < w * .2 * s + .9 or gap(x, z, w * .34 * s) < .15 or not far(x, z, sp): continue
        if math.hypot(x - SHR[0], z - SHR[1]) < 12.5 or rect_sd(56, 122, 14, 12, 0, x, z) < 3 + w * .3 * s or math.hypot(x - CAMP[0], z - CAMP[1]) < 18 or math.hypot(x - LEDGE[0], z - LEDGE[1]) < 10 or math.hypot(x + 128, z + 20) < 9 or math.hypot(x + 238, z + 74) < 25 or math.hypot(x + 200, z + 184) < 17: continue
        if rect_sd(-60, 152, 13, 10, .15, x, z) < 1 or any(abs(a) < p[4] + 3 and abs(b) < p[5] + 3 for p in TP.PAD for a, b in [local(p[1], p[2], math.radians(p[3]), x, z)]): continue
        plant_tree(n, x, z, s, sp); count += 1
    return count
GX8, GZ8 = blur(gxx, 6), blur(gyy, 6)
print('  rock faces', faces(110, 75, 120000, 5), '| trees inside', forest(1980, 176, True), 'outside', forest(2950, 440, False))

# conifers keep the ground bare: forest floor mask and thinner snow
FF = np.zeros_like(X)
for x, z, s, n in TREEP:
    k = {'cedar': 1.0, 'pine_': .85, 'bambo': .9}.get(n[:5], .28); r = SIZE[n][0] * s * .95 + .8; i0, i1, j0, j1 = [int(np.clip(v + S / 2, 0, N - 1)) for v in (x - r, x + r + 1, z - r, z + r + 1)]; q = (slice(j0, j1 + 1), slice(i0, i1 + 1)); FF[q] += k * .46 * (1 - sm(.1, 1, np.hypot(X[q] - x, Z[q] - z) / r))
FF = np.clip((blur(FF, 2) + .16 * noise(X / 6, Z / 6, 160) - .12) * (1 - PMASK * .8) * sm(0, 8, rect_sd(0, 105, 30, 68)) * sm(0, 3, rect_sd(GX, GZ, GH, GH)), 0, 1)

# rocks: shores, river, slopes, both sides of the mountain stairs, forest
nr = 0
for _ in range(16000):
    if nr >= 330: break
    x, z = R(-400, 400), R(-400, 400); rd = float(bil(RIMD, x, z)); d = min(float(bil(LSD, x, z)), float(bil(MSD, x, z)) if x > 70 else 99); pd = onpath(x, z); sl = slope(x, z); y = h(x, z)
    if rd > 12 or pd < 1.0 or d < -2.5 or sl > 42 or bil(UE, x, z) < 1 or bil(RICE, x, z) > .05 or bil(RIVERD, x, z) < 5: continue
    stairs_near = math.hypot(x - 119, z + 112) < 34 and pd < 8; shore = -1.6 < d < 2.4; cl = float(bil(CL15, x, z))
    if shore and (abs(x) < 16 and z > 0 or random.random() > .35 + cl): continue
    if not shore and not stairs_near and (random.random() > .06 + max(0, cl) * .5 + (sl > 30) * .3 + (y > 55) * .12): continue
    if rect_sd(0, 105, 34, 72, 0, x, z) < 0 or rect_sd(GX, GZ, GH, GH, 0, x, z) < 2 or rect_sd(56, 122, 14, 12, 0, x, z) < 2 or math.hypot(x - SHR[0], z - SHR[1]) < 9 or any(abs(a) < p[4] + 2 and abs(b) < p[5] + 2 for p in TP.PAD for a, b in [local(p[1], p[2], math.radians(p[3]), x, z)]): continue
    n = pick(dict(rock_a=.4, rock_b=.22, rock_c=.45, rock_d=.03 + .12 * (sl > 24))); s = R(.65, 1.2); w = max(SIZE[n][0], SIZE[n][2]) * s
    if gap(x, z, w * .5) < 0 or pd < w * .5 + .2: continue
    if in_view(x, z) and n in ('rock_d', 'rock_b'): continue
    put(n, x, z, R(0, 2 * PI), s, tilt=.45, sink=.22 * s); nr += 1
    if not shore and sl < 34 and random.random() < .6:
        for _k in range(2): a = R(0, 2 * PI); small('rock_c', x + math.cos(a) * w * .75, z + math.sin(a) * w * .75, s=R(.4, .8), tilt=.5, sink=.1)
for _ in range(900):                                                                           # the bed of the Shirakawa
    if len(OBJ.get('boulder_river_a', [])) >= 40: break
    k = random.randrange(4, len(RIVER) - 6); x, z, y, hw, sp = RIVER[k]; a = R(-1, 1); x += a * (hw + .6); s = R(.5, 1.15)
    if -281 < z < -266 or onpath(x, z) < .5 or gap(x, z, .8 * s) < .1: continue
    put('boulder_river_a', x, z, R(0, 6.28), s, y=min(h(x, z), y - .2) - .1)
for _ in range(1500):
    a = R(-PI, PI); q = R(35, 95); x, z = q * math.cos(a), -40 + q * math.sin(a); d = float(bil(LSD, x, z))
    if -.8 < d < 1.8 and len(OBJ.get('pebbles_a', [])) < 90 and gap(x, z, .5) > 0: put('pebbles_a', x, z, R(0, 6), R(.7, 1.3), tilt=1, bookit=False)

# small plants
def sow(names, n, cond, sc=(.75, 1.25), tries=90000, box_=390, r=.35, tilt=.7):
    k = 0
    for _ in range(tries):
        if k >= n: break
        x, z = R(-box_, box_), R(-box_, box_)
        if bil(RIMD, x, z) > 0 or h(x, z) < .7 or min(bil(UE, x, z) - 2, bil(RIVERD, x, z) - 4) < 0 or bil(RICE, x, z) > .2 or onpath(x, z) < .5 or not cond(x, z) or gap(x, z, r) < .1 or slope(x, z) > 40: continue
        nm = random.choice(names); put(nm, x, z, R(0, 2 * PI), R(*sc), tilt=tilt, bookit=False); k += 1; book(x, z, .25, .25, 0, 'plant')
    return k
def reeds():
    k = 0
    for _ in range(60000):
        if k >= 260: break
        a = R(-PI, PI); q = R(35, 95); x, z = q * math.cos(a), -40 + q * math.sin(a); d = float(bil(LSD, x, z))
        if -1.4 < d < .7 and h(x, z) > -.62 and not (abs(x) < 10 and z > 0) and noise(x / 11, z / 11, 140) > .0 and gap(x, z, .3) > 0: put('reeds_a', x, z, R(0, 6.28), R(.75, 1.2), bookit=False); k += 1; book(x, z, .3, .3, 0, 'plant')
reeds()
for _ in range(20000):                                                                         # belts of reeds along the crane marsh
    if len(OBJ['reeds_a']) >= 470: break
    x, z = R(66, 286), R(-46, 22); d = float(bil(MSD, x, z))
    if -1.6 < d < 1.0 and slope(x, z) < 32 and noise(x / 9, z / 9, 148) > .02 and gap(x, z, .3) > 0 and onpath(x, z) > .6: put('reeds_a', x, z, R(0, 6.28), R(.75, 1.25), bookit=False); book(x, z, .3, .3, 0, 'plant')
for x, z, s in ((84.2, 75.6, .75), (107.2, 79.6, .8)): put('reeds_a', x, z, R(0, 6), s, bookit=False)
ffl = lambda x, z: float(bil(FF, x, z)); lk = lambda x, z: float(bil(LSD, x, z)); NZ = {}; nz = lambda x, z, s, k: float(bil(NZ.setdefault(k, None) if NZ.get(k) is not None else NZ.__setitem__(k, noise(X / s, Z / s, k)) or NZ[k], x, z))
ingarden = lambda x, z: rect_sd(GX, GZ, GH, GH, 0, x, z) < 0
# ---- the plant societies. sowc plants groups of 3 to 7 of one kind where it belongs, as plants do, instead of an even sprinkle
def sowc(names, groups, cond, per=(3, 6), spread=2.6, sc=(.75, 1.15), box_=390, cx=0, cz=0, r=None, pd=.35, tilt=.7, low=.7, tries=60000, sl=36):
    got = 0; kinds = names if isinstance(names, list) else [names]
    for _ in range(tries):
        if got >= groups: break
        x0, z0 = cx + R(-box_, box_), cz + R(-box_, box_)
        if bil(RIMD, x0, z0) > 0 or h(x0, z0) < low or min(bil(UE, x0, z0) - 2, bil(RIVERD, x0, z0) - 3.6) < 0 or bil(RICE, x0, z0) > .2 or not cond(x0, z0): continue
        one = random.choice(kinds); put_ = 0
        for k in range(random.randint(*per) * 3):
            a, q = R(0, 6.28), spread * math.sqrt(R(0, 1)) * (.6 + .4 * SIZE[one][0] / 2); x, z = x0 + q * math.cos(a), z0 + q * math.sin(a); s = R(*sc); rr = (r or SIZE[one][0] * .3) * s
            if put_ >= per[1] or onpath(x, z) < pd + rr * .5 or h(x, z) < low or slope(x, z) > sl or gap(x, z, rr * .55) < 0 or min(bil(RIVERD, x, z) - 3.4, bil(UE, x, z) - 1) < 0: continue
            put(one, x, z, R(0, 6.28), s, tilt=tilt, bookit=False); book(x, z, rr * .7, rr * .7, 0, 'plant'); put_ += 1
        got += put_ > 0
    return got
vil = lambda x, z: rect_sd(0, 105, 40, 74, 0, x, z); grove = lambda x, z: math.hypot((x + 90) / 29, (z - 108) / 24); dojo_ = lambda x, z: rect_sd(56, 122, 15, 13, 0, x, z) < 0
wild = lambda x, z: vil(x, z) > 0 and not ingarden(x, z) and not dojo_(x, z)
edge_ = lambda x, z: .12 < ffl(x, z) < .5
sowc('grass_sasa_b', 34, lambda x, z: grove(x, z) < 1.05, (3, 6), 3.0, (.8, 1.2), 34, -90, 108); sowc('grass_sasa_a', 20, lambda x, z: grove(x, z) < 1.1, (3, 6), 3.0, (.8, 1.1), 34, -90, 108); sowc(['fern_a', 'grass_litter_b'], 14, lambda x, z: grove(x, z) < 1, (2, 4), 2.2, (.8, 1.2), 30, -90, 108)
near_ = lambda d: (lambda x, z: onpath(x, z) < d)                                                 # most of the undergrowth stands where somebody walks by
sowc(['grass_sasa_a', 'grass_sasa_b'], 150, lambda x, z: wild(x, z) and edge_(x, z) and near_(26)(x, z), (3, 6), 3.2)
sowc(['fern_bracken_a', 'fern_bracken_a', 'grass_sasa_a'], 120, lambda x, z: wild(x, z) and ffl(x, z) > .45 and near_(22)(x, z), (3, 6), 3.0)
sowc(['fern_a'], 90, lambda x, z: ffl(x, z) > .45 and near_(18)(x, z), (3, 6), 2.2, (.8, 1.3))
sowc(['grass_litter_b'], 70, lambda x, z: ffl(x, z) > .5 and near_(12)(x, z), (2, 4), 2.6)
sowc(['bush_aoki_a', 'bush_yatsude_a', 'bush_camellia_a'], 80, lambda x, z: wild(x, z) and .15 < ffl(x, z) < .8 and near_(20)(x, z) and h(x, z) < 45, (2, 3), 2.8, (.75, 1.1))
sowc(['grass_susuki_a'], 90, lambda x, z: wild(x, z) and ffl(x, z) < .15 and near_(30)(x, z) and nz(x, z, 21, 351) > .02, (3, 7), 3.4, (.75, 1.15))
sowc(['grass_susuki_a', 'grass_b'], 46, lambda x, z: 2.5 < lk(x, z) < 11 and not (abs(x) < 24 and z > 20), (3, 6), 3.0, (.7, 1.1), 110, 0, -40)
sowc(['grass_susuki_a'], 50, lambda x, z: 1.5 < bil(MSD, x, z) < 16 and x > 74, (3, 7), 3.4, (.8, 1.2), 110, 180, -12)
sowc(['bush_pine_a'], 46, lambda x, z: h(x, z) > 34 and ffl(x, z) < .3 and near_(24)(x, z), (2, 3), 3.0, (.8, 1.2))
for n, g, q_ in (('reeds_cattail_a', 40, (.0, .5)), ('reeds_a', 26, (.1, .7))):                    # cattails in the shallows of the lake and of the marsh
    got = 0
    for _ in range(9000):
        if got >= g: break
        mar = random.random() < .4; x, z = (R(66, 286), R(-46, 22)) if mar else (R(-88, 88), R(-116, 36)); d = float(bil(MSD if mar else LSD, x, z))
        if not -1.5 < d < .6 or h(x, z) < -.62 or abs(x) < 12 and z > 0 or gap(x, z, .5) < 0 or onpath(x, z) < .8: continue
        got += 1
        for k in range(random.randint(2, 5)): a = R(0, 6.28); u_, v_ = x + 1.6 * math.cos(a), z + 1.6 * math.sin(a); (put(n, u_, v_, R(0, 6.28), R(.75, 1.15), bookit=False), book(u_, v_, .3, .3, 0, 'plant')) if gap(u_, v_, .3) > 0 and -.75 < h(u_, v_) < .9 else None
k = 0
for _ in range(4000):                                                                           # dead lotus in the two sheltered bays
    if k >= 14: break
    x, z = R(-84, 84), R(-112, 32); d = float(bil(LSD, x, z))
    if -5 < d < -1.6 and -1.5 < h(x, z) < -.45 and nz(x, z, 17, 352) > .32 and gap(x, z, 1.5) > .4 and abs(x) > 12: put('reeds_lotus_a', x, z, R(0, 6.28), R(.8, 1.1), y=0); k += 1
# under single trees: what falls from them, and what flowers there
for x, z, s_, n in TREEP:
    if math.hypot(x, z - 20) > 230 or onpath(x, z) > 22: continue
    it = dict(mapl='grass_litter_a', pers='grass_litter_a', bare='grass_litter_a', plum='flower_fukujuso_a', pine='grass_litter_b').get(n[:4])
    if n in ('plum_camellia',): it = 'grass_moss_a'
    if it and random.random() < (.7 if n[:4] in ('mapl', 'plum') else .22): a = R(0, 6.28); u_, v_ = x + 1.3 * math.cos(a), z + 1.3 * math.sin(a); (put(it, u_, v_, R(0, 6.28), R(.7, 1.05), tilt=1, bookit=False), book(u_, v_, .3, .3, 0, 'plant')) if gap(u_, v_, .5) > -.2 and onpath(u_, v_) > .8 and slope(u_, v_) < 25 else None
# the floor of the forest: fallen trunks and old stumps, more of them where the wood is dark
for nme, cnt, s_ in (('log_snow_a', 34, (.75, 1.1)), ('stump_moss_a', 46, (.6, 1.1))):
    got = 0
    for _ in range(20000):
        if got >= cnt: break
        x, z = R(-300, 300), R(-300, 300)
        if ffl(x, z) < .35 or not 1.4 < onpath(x, z) < 24 or slope(x, z) > 24 or bil(RIVERD, x, z) < 6 or in_view(x, z) or not wild(x, z) or math.hypot(x - SHR[0], z - SHR[1]) < 11 or math.hypot(x - CAMP[0], z - CAMP[1]) < 17 or h(x, z) < 1: continue
        s = R(*s_); a = R(0, 6.28)
        if fits(nme, x, z, a, s) and (nme[:3] != 'log' or abs(h(x + 3 * math.cos(a) * s, z - 3 * math.sin(a) * s) + h(x - 3 * math.cos(a) * s, z + 3 * math.sin(a) * s) - 2 * h(x, z)) < .5 and slope(x, z) < 11) and slope(x, z) < 20 and onpath(x, z) > SIZE[nme][0] * .5 * s + .4:
            put(nme, x, z, a, s, tilt=.9); got += 1
            for k in range(3): b = R(0, 6.28); u_, v_ = x + SIZE[nme][0] * .4 * math.cos(b), z + 1.5 * math.sin(b); small(random.choice(['fern_a', 'fern_bracken_a', 'grass_moss_a']), u_, v_, None, R(.6, .95), r=.35, bookit=False)
# bare white slopes: outcrops, each a big stone with small ones, a dwarf pine and a young tree in its lee
got = 0
for _ in range(9000):
    if got >= 64: break
    x, z = R(-330, 330), R(-330, 330)
    if ffl(x, z) > .12 or not 3 < onpath(x, z) < 34 or not 6 < slope(x, z) < 34 or lk(x, z) < 6 or not wild(x, z) or bil(RIMD, x, z) > 0 or bil(RIVERD, x, z) < 8 or bil(RICE, x, z) > .05 or bil(UE, x, z) < 4 or bil(MSD, x, z) < 4 and x > 70 or gap(x, z, 3.2) < 0 or in_view(x, z) or any(abs(a) < p[4] + 3 and abs(b) < p[5] + 3 for p in TP.PAD for a, b in [local(p[1], p[2], math.radians(p[3]), x, z)]): continue
    put(pick(dict(rock_a=.5, rock_b=.35, rock_d=.15 if h(x, z) > 20 else 0)), x, z, R(0, 6.28), R(.75, 1.15), tilt=.45, sink=.3); got += 1
    for k in range(random.randint(2, 4)): b = R(0, 6.28); small('rock_c', x + R(2.6, 4) * math.cos(b), z + R(2.6, 4) * math.sin(b), None, R(.45, 1), tilt=.5, sink=.12)
    b = R(0, 6.28); small('bush_pine_a', x + 3.2 * math.cos(b), z + 3.2 * math.sin(b), None, R(.8, 1.1), r=.8)
    if h(x, z) < 60: b += 2; u_, v_ = x + 3.6 * math.cos(b), z + 3.6 * math.sin(b); (plant_tree(pick(dict(pine_young=.5, bare_young=.3, bare_birch=.2)), u_, v_, R(.8, 1.2), 2) if gap(u_, v_, .9) > 0 and onpath(u_, v_) > 2 and slope(u_, v_) < 36 else None)
    for k in range(3): b = R(0, 6.28); small('grass_susuki_a' if h(x, z) < 50 else 'grass_b', x + 3 * math.cos(b), z + 3 * math.sin(b), None, R(.7, 1.05), r=.5, tilt=.7, bookit=False)
# the plain plants of the first version, fewer, in between
sow(['grass_a', 'grass_b', 'grass_b'], 560, lambda x, z: lk(x, z) > .8 and nz(x, z, 14, 141) > .1 and ffl(x, z) < .6 and not (rect_sd(0, 105, 16, 60, 0, x, z) < 0) and near_(40)(x, z))
sow(['shrub_bare_a'], 210, lambda x, z: lk(x, z) > 2 and nz(x, z, 24, 143) > .05 and not ingarden(x, z), (.8, 1.3), r=.8)
sow(['berries_a', 'shrub_nandina_a'], 170, lambda x, z: lk(x, z) > 2 and nz(x, z, 24, 144) > .15 and not ingarden(x, z) and h(x, z) < 60, (.8, 1.2), r=.7)
sow(['bush_round_a', 'bush_round_b', 'bush_camellia_a', 'bush_aoki_a'], 40, lambda x, z: vil(x, z) < 0 and nz(x, z, 9, 145) > 0 and onpath(x, z) > 2, (.6, .95), r=.9)
sow(['flower_violet_a'], 60, lambda x, z: math.hypot(x + 88, z - 22) < 26 and nz(x, z, 9, 146) > 0 or (math.hypot(x - 84, z + 40) < 16 and nz(x, z, 7, 147) > .1), (.8, 1.2))
sow(['flower_red_a'], 34, lambda x, z: math.hypot(x - SHR[0], z - SHR[1]) < 12 or math.hypot(x - 116, z + 108) < 14 or (ingarden(x, z) and sdp(x, z) > 1.5), (.8, 1.15))
sow(['flower_narcissus_a', 'grass_sprouts_a', 'flower_fukujuso_a'], 46, lambda x, z: 1.2 < lk(x, z) < 6 and not (abs(x) < 14 and z > 0), (.8, 1.1), r=.5)
sow(['flower_hydrangea_a'], 22, lambda x, z: 0 < rect_sd(0, 153, 7, 12, 0, x, z) < 4 or 1 < math.hypot(x - 119, z + 112) - 2 < 32 and onpath(x, z) < 2.6, (.8, 1.1), r=.6, tries=200000)
PEOPLE = [('villager_f', -16.6, 89.55, (-16.6, 96), 'sit_bench'), ('villager_m', 13.4, 49.0, (14.8, 48.9), 'talk'), ('villager_m', 40.4, 94.6, (36.4, 98), 'talk'), ('villager_f', -8.6, 127.4, (-4, 127), 'sweep'), ('monk', *world(*SHR, PI / 2 - .25, .1, 5.0), SHR, 'pray'), ('monk', -11.4, 185.8, (-6, 186), 'sweep'), ('villager_f', 276.0, 109.2, (276, 104), 'sweep'), ('villager_m', 257.4, 247.6, (256, 246), 'warm_hands'), ('villager_m', 285.25, -117.2, (270, -117), 'sit_bench'), ('villager_f', 67.6, -56.6, (62, -57), 'talk'), ('villager_m', -61.0, 141.8, (-60, 148), 'sweep'), ('villager_f', 299.0, 93.2, (296, 92), 'talk')]

# ------------------------------------------------------------------ people, animals, regions
def npc(kind, x, z, face, role): yaw = math.atan2(face[0] - x, face[1] - z); return dict(kind=kind, x=round(float(x), 2), z=round(float(z), 2), yaw=round(yaw, 3), role=role)
px_, pt_ = street_at(76.4); sx_, st_ = street_at(118.6)
MORE = [npc(*a) for a in PEOPLE]
NPCS = [npc('villager_m', 12.9, 45.0, (15, 44.6), 'talk'), npc('villager_f', -7.4, 45.9, FIRES and (-8.2, 47.2), 'warm_hands'), npc('villager_m', -8.6, 49.55, (-8.4, 40), 'sit_bench'), npc('villager_f', px_ + 4.6, 76.4, (px_, 74), 'sweep'),
        npc('villager_f', -13.0, 96.6, (-10, 94.5), 'talk'), npc('monk', -7.6, 171.0, (-2, 172), 'sweep'), npc('monk', 0, 171.9, (0, 183), 'pray')] + MORE
ck = lambda k, dx, dz, r, g: dict(kind=k, x=round(CAMP[0] + dx, 2), z=round(CAMP[1] + dz, 2), r=r, group=g)
q = tr['shore_west']; w1, w2 = q[int(len(q) * .74)], q[int(len(q) * .60)]; q = tr['shore_north']; w3 = q[int(len(q) * .24)]
EN = [ck('bandit_a', 7.4, 1.2, 4, 'camp_est'), ck('bandit_b', 3.4, 5.4, 3, 'camp_est'), ck('bandit_a', 8.2, -2.6, 5, 'camp_est'), ck('bandit_chief', -7.4, -3.6, 2, 'camp_ouest'), ck('bandit_b', -5.0, -7.2, 4, 'camp_ouest'), ck('bandit_a', -9.8, -4.0, 5, 'camp_ouest'),
      dict(kind='bandit_a', x=round(float(w1[0]), 2), z=round(float(w1[1]), 2), r=11, group='sentier'), dict(kind='bandit_b', x=round(float(w2[0]), 2), z=round(float(w2[1]), 2), r=9, group='guetteur'), dict(kind='bandit_b', x=round(float(w3[0]), 2), z=round(float(w3[1]), 2), r=11, group='nord')]
for g_, rows_ in dict(tour_haut=[('bandit_chief', -202, -181, 2), ('bandit_b', -194, -186, 4), ('bandit_a', -206, -178, 5)], tour_porte=[('bandit_a', -190, -191, 5), ('bandit_b', -207, -173, 5)], pont=[('bandit_b', -72, -242, 8)], bois_noir=[('bandit_a', -186, -14, 12), ('bandit_a', -196, -24, 10)], route_sud=[('bandit_a', 122, 239, 9), ('bandit_b', 114, 232, 8), ('bandit_a', 130, 246, 7)]).items(): EN += [dict(kind=k, x=x, z=z, r=r, group=g_) for k, x, z, r in rows_]
tcx, tcz = world(TEA['x'], TEA['z'], TEA['ry'], -.4, -1.43)                                 # anchor_cat, on the tatami
CATS = [dict(x=round(tcx, 2), y=round(TEA['y'] + .55, 2), z=round(tcz, 2), yaw=round(TEA['ry'], 2)), dict(x=10.2, z=44.4, yaw=-1.2), dict(x=-17.4, z=88.3, yaw=.3)]
KOI = [dict(x=89.2, z=71.2, r=4.2, y=-.35, n=9), dict(x=101.4, z=77.2, r=4.0, y=-.35, n=8), dict(x=5.2, z=20, r=5, y=-.5, n=7), dict(x=-6, z=8, r=5, y=-.6, n=6)]
REG = [('lac', 'Lac Kagami', 0, -40, 70), ('pavillon', 'Pavillon du Miroir', 0, -40, 19), ('village', 'Village de Yukimori', 0, 98, 56), ('rive', 'Place de la Rive', 0, 46, 16), ('pagode', 'Terrasse de la Pagode', 0, 184, 29), ('jardin', 'Jardin des Carpes', 94, 78, 22), ('dojo', 'Dojo de la Grue', 56, 121, 16), ('sanctuaire', 'Puits des Cèdres', -95, 45, 17), ('bambous', 'Bambouseraie', -90, 108, 24), ('ferme', 'Ferme aux Kakis', -60, 151, 18), ('torii', 'Sentier des Torii', 116, -108, 26), ('cimes', 'Autel des Cimes', 141, -136, 13), ('camp', 'Camp des Bandits', -115, -105, 24)]
REG += [('moulin', 'Moulin de la Blanche', -58, -158, 20), ('gorge', 'Gorge du Voile de Glace', -44, -234, 38), ('lac_haut', 'Lac d’en Haut', 32, -336, 62), ('onsen', 'Sources des Singes', 196, -250, 26), ('belvedere', 'Belvédère des Trois Vents', 290, -118, 20), ('corniche', 'Corniche du Levant', 340, -20, 34), ('marais', 'Marais des Grues', 185, -16, 60), ('grotte', 'Grotte du Dragon', 292, -25, 19), ('rizieres', 'Rizières en Terrasses', 236, 98, 32), ('hameau', 'Hameau de Kazahana', 302, 96, 40), ('col', 'Barrière du Col', 254, 244, 30), ('cimetiere', 'Cimetière des Cèdres', -98, 232, 28), ('renard', 'Autel du Renard', 10, 298, 18), ('chateau', 'Château de Shirasagi', -300, 84, 50), ('bois_noir', 'Bois Noir', -175, -6, 42), ('charbon', 'Camp des Charbonniers', -238, -74, 24), ('tour', 'Tour des Corbeaux', -200, -184, 24), ('peche', 'Débarcadère des Pêcheurs', 66, -60, 18)]
REG = sorted(REG, key=lambda r: -r[4])
# every named place needs a lit lantern on open ground: the paper map sends the traveller there
for id_, nme, rx, rz, rr in REG:
    if id_ in ('lac', 'pavillon') or any(math.hypot(o[0] - rx, o[2] - rz) < rr * .85 and slope(o[0], o[2]) < 16 for n in ('lantern_stone_a', 'lantern_post_a') for o in OBJ[n]): continue
    done = False
    for k in range(9000):
        q = rr * .85 * math.sqrt((k % 3000) / 3000); a = k * 2.39996; u = 1 + k // 3000; x, z = rx + q * math.cos(a), rz + q * math.sin(a)
        if h(x, z) > .8 and .5 < onpath(x, z) < 2.8 * u and slope(x, z) < 11 * u and gap(x, z, .5) > .6 / u - .2 and bil(RIVERD, x, z) > 4 and bil(UE, x, z) > 2: put('lantern_post_a' if id_ in ('moulin', 'onsen', 'hameau', 'col', 'charbon', 'peche', 'tour') else 'lantern_stone_a', x, z, a); done = True; break
    print('  lantern for', nme, 'ok' if done else 'NOT FOUND')
sx, sz = 3.0, 47.6
MENU['pos'][1] = round(max(h(MENU['pos'][0], MENU['pos'][2]), 0) + 2.4, 2)
PLAY = [[int(a), round(float(r_) + 10, 1)] for a, r_ in ((a, np.interp(a, [v[0] for v in TP.RIM_R] + [360], [v[1] for v in TP.RIM_R] + [408])) for a in range(0, 360, 10))]
WATERS = [dict(id='lac', kind='lake', y=0, box=[-84, -112, 80, 34], planar=True), dict(id='marais', kind='lake', y=0, box=[60, -52, 312, 20], planar=False), dict(id='haut', kind='ice', y=52.02, c=[TP.UPPER[0], TP.UPPER[1]], r=[TP.UPPER[2] + 4, TP.UPPER[3] + 4])]
fall_ = [i for i, p in enumerate(RIVER) if -278.5 < p[1] < -266]
RIVERS = [dict(id='shirakawa', pts=RIVER, cols=['x', 'z', 'y', 'halfWidth', 'speed'], ice=.55, falls=[[-48, -277, 51, 24]])]
ROUTES = [('farine', 'mill', ['moulin', 'shore_north', 'shore_east', 'street'], 'pere_meuniere', [7, 11], 'sack'), ('bois', 'charbon', ['bois_noir', 'trail_shrine', 'shore_west', 'street'], 'freres_charbon', [6, 12], 'charcoal'), ('riz', 'hameau', ['rizieres', 'trail_dojo_east', 'lane_east', 'street'], 'fermier_cheval', [6, 16], 'cart'), ('poisson', 'peche', ['shore_east', 'street'], 'femme_pecheur', [9, 12], 'baskets'), ('ronde', 'chateau', ['ote_michi', 'trail_shrine', 'trail_bamboo', 'lane_west', 'street'], 'gardes_chateau', [8, 18], 'spear'), ('releve', 'col', ['route_sud', 'street'], 'gardes_col', [6, 18], 'spear'), ('pelerins', 'rive', ['shore_east', 'stairs_torii', 'crete_nord'], 'pelerins', [8, 17], 'staff'), ('moine', 'pagode', ['trail_terrace', 'ancetres'], 'moine', [16, 18], 'lantern'), ('colporteur', 'col', ['route_col', 'rizieres', 'lane_east', 'street', 'route_sud'], 'colporteur', [8, 20], 'pack'), ('enfants', 'hameau', ['rizieres', 'hameau_bas'], 'enfants_hameau', [14, 17], 'sledge')]
ROUTES = [{'id': a, 'from': b, 'path': c, 'who': d_, 'hours': e_, 'load': f_} for a, b, c, d_, e_, f_ in ROUTES]
ANIMALS = [dict(kind=k, x=x, z=z, r=r_, n=n_, hours=hh_) for k, x, z, r_, n_, hh_ in (('monkey', 199, -243, 16, 9, [0, 24]), ('crane', 196, -12, 38, 8, [0, 24]), ('duck', 52, -66, 12, 6, [6, 19]), ('duck', 150, -14, 20, 10, [6, 19]), ('deer', -128, -20, 30, 5, [5, 20]), ('deer', 90, -200, 45, 4, [5, 20]), ('deer', -160, 215, 40, 4, [5, 20]), ('fox', 20, -330, 60, 2, [18, 8]), ('fox', -110, 215, 35, 1, [18, 8]), ('fox_white', 10, 285, 30, 1, [0, 24]), ('serow', 250, -170, 40, 3, [7, 18]), ('hare', 230, 120, 40, 3, [0, 24]), ('hare', 60, 250, 50, 2, [0, 24]), ('boar', -205, -20, 40, 3, [20, 5]), ('kite', 290, -118, 90, 2, [8, 17]), ('crow', -200, -184, 24, 12, [6, 19]), ('crow', -100, 238, 26, 7, [6, 19]), ('crow', -300, 66, 34, 6, [6, 19]), ('owl', -100, 238, 26, 1, [20, 5]), ('horse', 284, 107, 2, 1, [0, 24]), ('horse', 246, 246, 2, 1, [0, 24]), ('horse', -316, 104, 2, 2, [0, 24]), ('hen', 290, 92, 9, 5, [6, 18]), ('hen', -62, -152, 6, 2, [6, 18]), ('dog', 293, 95, 12, 1, [0, 24]), ('dog', -238, -74, 10, 1, [0, 24]), ('cat', -58, -152, 5, 1, [0, 24]), ('cat', 297, 90, 10, 2, [0, 24]), ('cat', 68, -58, 6, 1, [0, 24]), ('swan', 40, -350, 20, 5, [18, 8]))]
if os.environ.get('CUTS', '1') == '1': import world_cuts; world_cuts.apply(globals())                          # the ground leaves rock faces, castle walls and the corniche free; loose things follow it
if os.environ.get('FILL', '1') == '1': import level_fill; level_fill.apply(globals())                          # medium shapes on open snow: rice terraces, the path to the well, drifts, tracks
def lies(n, o):
    """False for a stone that hangs over a ledge or a plant half under a bank: 1 m cells make edges that no tilt can follow"""
    w, hh, d = [v * o[4] for v in SIZE[n]]; tx, tz = (o[5], o[6]) if len(o) > 5 else (0, 0); e = [o[1] + math.tan(tz) * a * w - math.tan(tx) * b * d - h(*world(o[0], o[2], o[3], a * w, b * d)) for a, b in ((0, 0), (.4, .4), (-.4, .4), (.4, -.4), (-.4, -.4))]
    return max(e) < hh * .48 if n[:4] == 'rock' else min(e) > -.75
for n in [n for n in OBJ if re.match('rock_|grass|fern(?!_ivy)|reeds(?!_lotus)|shrub(?!_pot|_kado|_yuki|_komo)|berries|bush(?!_yuki)|flower', n)]: OBJ[n] = [o for o in OBJ[n] if lies(n, o)]
for n in ('grass_susuki_a', 'shrub_nandina_a', 'reeds_a'): OBJ[n] = [o for o in OBJ[n] if not (285 < o[0] < 305 and -37 < o[2] < -20 and o[1] < 1.35)]              # nothing grows in the mouth of the cave
for n, q, _ in PATHS:                                                                            # beside the shore bridge the trail keeps off the abutment
    if n == 'shore_north': m_ = (q[:, 0] > -43.5) & (q[:, 0] < -33.5); q[m_, 1] = np.minimum(q[m_, 1], -129.0)
hidden = {k: len(v) for k, v in OBJ.items() if k not in CAT}
LAYOUT = dict(n=N, size=int(S), water=0, spawn=[sx, round(h(sx, sz), 3), sz, round(PI + .10, 4)], menu=MENU, objects=dict(sorted((k, v) for k, v in OBJ.items() if k in CAT)), regions=[dict(id=a, name=b, x=c, z=d, r=e) for a, b, c, d, e in REG], enemies=EN, npcs=NPCS, cats=CATS, koi=KOI,
              paths=[[[round(float(a), 1), round(float(b), 1)] for a, b in np.r_[q[::4], q[-1:]]] for n, q, _ in PATHS if n != 'stairs'], pathNames=[n for n, q, _ in PATHS if n != 'stairs'], play=PLAY, waters=WATERS, rivers=RIVERS, routes=ROUTES, animals=ANIMALS, sights=[{'from': list(a), 'to': list(b), 'w0': c, 'w1': d, 'len': e} for a, b, c, d, e in SIGHTS])
if os.environ.get('MISS'): print('  no room for', len(MISS), MISS)
if hidden: print('  waiting for a catalogue line:', hidden)

# ------------------------------------------------------------------ masks and files
# ---- trails people see: the trodden band of the old trails is darker, footpaths lead to every door, seat and shrine; patches of beach along the lake
TRAIL = (PMASK > .3) & (PMASK < .83); PMASK = np.where(TRAIL, np.minimum(.82, PMASK * (1.34 + .2 * noise(X / 5, Z / 5, 340))), PMASK)
PPTS = np.concatenate([resample(q[:, :2], 1.5, 0) for n, q, _ in PATHS if n != 'stairs'] + [np.array([(x, z) for x in np.arange(-11, 12, 1.5) for z in np.arange(42, 53, 1.5)])])
def join(x, z, reach=16, k=.7, w=.5):
    """a footpath from a thing to the nearest street or trail, unless something solid is in between"""
    d = np.hypot(PPTS[:, 0] - x, PPTS[:, 1] - z); i = int(d.argmin()); L = d[i]
    if L > reach or onpath(x, z) < .4: return
    b = PPTS[i]; n_ = max(3, int(L / 1.2)); side = R(-.9, .9) * min(1, L / 8); nx, nz = -(b[1] - z) / L, (b[0] - x) / L; pts = [(x + (b[0] - x) * t + nx * side * math.sin(PI * t), z + (b[1] - z) * t + nz * side * math.sin(PI * t)) for t in np.linspace(0, 1, n_)]
    if any(gap(*p, 0, ('door', 'tree', 'plant', 'npc', 'fa')) < -.15 for p in pts[1:-1]): return
    foot(*pts, w=w, k=k)
for ho in HOUSES:
    if ho['name'] in HM:
        _, zb, zf, dx, bx, _ = HM[ho['name']]; join(*world(ho['x'], ho['z'], ho['ry'], dx, zf + .5), k=.8, w=.6)
        if bx is not None: c = world(ho['x'], ho['z'], ho['ry'], bx, zb - .3); foot(c, world(ho['x'], ho['z'], ho['ry'], bx, zb - 2.4), world(ho['x'], ho['z'], ho['ry'], bx + R(-1.5, 1.5), zb - 4.6), k=.66)
for n, rr in (('bench_a', 12), ('well_a', 14), ('hokora_a', 16), ('pier_a', 22), ('stall_a', 9), ('stall_b', 9), ('tsukubai_a', 10), ('kamakura_a', 14), ('brazier_a', 10), ('mortar_a', 10), ('chopblock_a', 10), ('tent_a', 14), ('fisher_hut_a', 14), ('guard_hut_a', 14), ('gassho_a', 14), ('gassho_b', 14), ('charcoal_hut_a', 14), ('charcoal_kiln_a', 14), ('fishrack_a', 14), ('coop_a', 9)):
    for o in OBJ.get(n, []): f = SIZE[n][2] * .5 * o[4] + .3 if SIZE[n][2] > 2.5 else .7; join(o[0] + math.sin(o[3]) * f * (-1 if n == 'pier_a' else 1), o[2] + math.cos(o[3]) * f * (-1 if n == 'pier_a' else 1), rr)
FM = np.zeros_like(PMASK)
for pts, w, k in FOOT:
    q = resample(np.array(pts, float), .8, 1); D, _ = along(q, 4); m_ = 1 - sm(w, w + 1.0, D + .35 * noise(X / 2.3, Z / 2.3, 341)); FM = np.maximum(FM, m_); PMASK = np.maximum(PMASK, np.minimum(.82, k * m_ * (1.02 + .22 * noise(X / 3.1, Z / 3.1, 342))))
ld_ = np.where(np.abs(X) < 200, LSD, 99); PMASK = np.maximum(PMASK, .74 * sm(-.5, .3, ld_) * (1 - sm(.9, 2.6, ld_ + .8 * noise(X / 4, Z / 4, 343))) * sm(-.15, .3, noise(X / 12, Z / 12, 344)))
for x, z, s_, _n in TREEP:                                                                       # no footpath runs into a trunk
    if abs(x) > 340 or abs(z) > 340 or onpath(x, z) < .6: continue
    i, j = int(x + S / 2), int(z + S / 2); w = (slice(max(j - 2, 0), j + 3), slice(max(i - 2, 0), i + 3)); PMASK[w] = np.minimum(PMASK[w], .15 + sm(.6, 1.9, np.hypot(X[w] - x, Z[w] - z)))
for n in ('campfire_a', 'brazier_a', 'chopblock_a', 'mortar_a', 'coop_a', 'charcoal_kiln_a', 'log_stack_a'):                                                 # bare trampled ground where people work
    for o in OBJ.get(n, []): i, j = int(o[0] + S / 2), int(o[2] + S / 2); w = (slice(max(j - 5, 0), j + 6), slice(max(i - 5, 0), i + 6)); PMASK[w] = np.maximum(PMASK[w], .74 * (1 - sm(.9, 2.9, np.hypot(X[w] - o[0], Z[w] - o[2]) + .6 * noise(X[w] / 1.9, Z[w] / 1.9, 345))))
print('  footpaths', len(FOOT))
nn = noise(X / 11, Z / 11, 150) * .12 + noise(X / 4, Z / 4, 151) * .06
SNOW = .82 + nn - .26 * FF - .62 * PMASK - .55 * sm(36, 56, SLOPE); hol = blur(H, 14) - H; SNOW = lerp(SNOW, np.clip(.5 + hol * .55, 0, 1.2), sm(40, 52, SLOPE)); SNOW *= sm(-.1, 1.0, H)
wd = np.clip((gxx * .7 + gyy * .7) * 1.6, -1, 1); SNOW = np.where(H > 40, SNOW + sm(48, 66, H) * (.10 * wd - .22 * np.maximum(wd, 0) * (noise(X / 5, Z / 5, 152) > 0)), SNOW)                     # north-west faces of the high ground are blown thin
SNOW = lerp(SNOW, .95, RICE * .8); SNOW = np.where(UE < 1, .12 + .5 * sm(.1, .5, noise((X * .7 + Z * .7) / 14, (Z * .7 - X * .7) / 4, 153)), SNOW); SNOW *= sm(1.0, 4.5, RIVERD)
for x, z, r_ in ((188, -249, 7.5), (199, -240, 5), (209, -241, 5), (-232.5, -79, 6), (256, 246, 2.4), (-197, -183, 2.4)): e_ = np.hypot(X - x, Z - z); SNOW *= .08 + .92 * sm(r_ * .75, r_ * 1.25, e_ + noise(X / 2.4, Z / 2.4, 154))
SNOW = np.where(np.hypot(X + 238, Z + 74) < 22, np.minimum(SNOW, .45 + .1 * noise(X / 5, Z / 5, 155)), SNOW)
SNOW *= 1 - .4 * FM                                                                             # feet press the snow thin
for x, z in FIRES + [(-8.2, 47.2)]: SNOW *= .15 + .85 * sm(.6, 2.6, np.hypot(X - x, Z - z))
u8 = lambda a: np.round(np.clip(a, 0, 1) * 255).astype('u1').tobytes(); q16 = np.round((H + 8) * 256); assert 0 <= q16.min() and q16.max() < 65535
blob = b'YKF2' + struct.pack('<Ifff', N, S, -8.0, 1 / 256) + bytes(12) + q16.astype('<u2').tobytes() + u8(PMASK) + u8(SNOW) + u8(FF)
os.makedirs(os.path.join(OUT, 'public'), exist_ok=True); os.makedirs(os.path.join(OUT, 'docs/renders'), exist_ok=True); fb, fl = os.path.join(OUT, 'public/field.bin'), os.path.join(OUT, 'public/layout.json')
open(fb + '.new', 'wb').write(blob); json.dump(LAYOUT, open(fl + '.new', 'w'), ensure_ascii=False, separators=(',', ':')); os.replace(fb + '.new', fb); os.replace(fl + '.new', fl)       # both at once: the game never reads a mixed pair
tot = lambda *k: sum(len(v) for n, v in OBJ.items() if n.startswith(k))
print(f"[level] h {H.min():.1f}..{H.max():.1f}  trees {sum(len(OBJ.get(n, [])) for n in TREES)}  plants {tot('reeds','grass','fern','shrub','berries','bush','flower')}  rocks {tot('rock')}  cliffs {tot('cliff')}  props {tot('barrel', 'crate', 'cart', 'hay', 'lantern', 'bench', 'wall')}  objects {sum(map(len, OBJ.values()))}")
print('       ', {k: len(v) for k, v in sorted(OBJ.items())})

# ------------------------------------------------------------------ map render
def png(path_, img):
    img = np.clip(img * 255, 0, 255).astype(np.uint8); hh, ww = img.shape[:2]; raw = b''.join(b'\0' + img[i].tobytes() for i in range(hh)); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path_, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', ww, hh, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def render_map(file, x0=-512, z0=-512, span=1024, px=2048, extra=()):
    k = px / span; gx, gz = np.meshgrid(x0 + (np.arange(px) + .5) / k, z0 + (np.arange(px) + .5) / k); u, v = np.clip(gx + S / 2, 0, S - .1), np.clip(gz + S / 2, 0, S - .1); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    s = lambda f: (f[j, i] * (1 - a) + f[j, i + 1] * a) * (1 - b) + (f[j + 1, i] * (1 - a) + f[j + 1, i + 1] * a) * b
    y, sx, sz = s(H), s(gxx), s(gyy); l = np.sqrt(sx * sx + sz * sz + 1); lit = np.clip((sx * .55 + sz * .45 + .7) / l, 0, 1.3); c = np.stack([lit * .86, lit * .92, lit * 1.0], -1) * .95
    sl = np.degrees(np.arctan(l * l - 1) ** .5) if False else np.degrees(np.arctan(np.sqrt(sx * sx + sz * sz))); st = sm(44, 54, sl)[..., None]; c = c * (1 - st) + st * lit[..., None] * np.array([.42, .40, .42])
    p = s(PMASK)[..., None]; c = c * (1 - p * .6) + p * .6 * np.array([.62, .52, .40]) * lit[..., None]; w = (y < 0)[..., None]; c = np.where(w, np.array([.12, .24, .36]) + .03 * y[..., None] / 4, c)
    c = np.where((s(UE) < 0)[..., None], np.array([.62, .80, .90]) * lit[..., None], c); c = np.where((s(RIVERD) < 3.2)[..., None], np.array([.16, .36, .52]), c); con = (np.abs(((y / 5) % 1) - .5) > .46)[..., None] & ~w; c = np.where(con, c * .86, c)
    COL = {'machiya': (.75, .2, .15), 'minka': (.75, .35, .1), 'teahouse': (.9, .4, .1), 'storehouse': (.5, .3, .25), 'pagoda': (.8, .05, .1), 'pavilion': (.85, .1, .1), 'hall': (.7, .1, .1), 'gate': (.85, .1, .1), 'torii': (.95, .1, .05), 'shrine': (.9, .1, .1), 'bell': (.7, .2, .1), 'bridge': (.8, .15, .1), 'wall': (.25, .22, .25), 'steps': (.5, .5, .55), 'lantern': (1, .65, .1), 'cedar': (.08, .25, .22), 'pine': (.12, .36, .22), 'bamboo': (.35, .6, .2), 'bare': (.45, .38, .45), 'maple': (.8, .25, .1), 'persimmon': (.9, .5, .1), 'plum': (.85, .35, .55), 'rock': (.3, .3, .33), 'cliff': (.35, .28, .28), 'reeds': (.65, .6, .3), 'bush': (.3, .45, .3), 'tent': (.6, .5, .2), 'campfire': (1, .4, 0), 'castle': (.95, .95, .98), 'ishi': (.4, .4, .45), 'gassho': (.6, .42, .2), 'basalt': (.15, .15, .2), 'terrace': (.35, .33, .33), 'watermill': (.6, .35, .15), 'bath': (.8, .4, .2), 'onsen': (.3, .7, .7), 'jetty': (.5, .35, .2), 'sugi': (.03, .18, .16)}
    def stamp(x, z, hw, hd, ry, col, round_=False):
        r = math.hypot(hw, hd); a0, a1 = int(max((x - r - x0) * k, 0)), int(min((x + r - x0) * k + 1, px)); b0, b1 = int(max((z - r - z0) * k, 0)), int(min((z + r - z0) * k + 1, px))
        if a1 <= a0 or b1 <= b0: return
        q = (slice(b0, b1), slice(a0, a1)); lx, lz = local(x, z, ry, gx[q], gz[q]); m = (lx * lx / hw ** 2 + lz * lz / hd ** 2 < 1) if round_ else (np.abs(lx) < hw) & (np.abs(lz) < hd); c[q][m] = c[q][m] * .25 + np.array(col) * .75
        if not round_ and hd > 2: m = m & (lz > hd - max(.8, 1.5 / k)); c[q][m] = (1, .9, .5)
    for nm in sorted(OBJ, key=lambda n: SIZE[n][1]):
        col = next((v for kk, v in COL.items() if nm.startswith(kk)), (.55, .42, .3)); t = nm in TREES or nm.startswith(('bush', 'reeds', 'rock', 'grass', 'fern', 'shrub', 'berries', 'flower'))
        for o in OBJ[nm]: f = .3 if nm in TREES else .5; stamp(o[0], o[2], max(SIZE[nm][0] * o[4] * f, .7 / k), max(SIZE[nm][2] * o[4] * f, .7 / k), o[3], col, t)
    for x, z, r, col in extra: stamp(x, z, r, r, 0, col, True)
    png(file, c)
ex = [(e['x'], e['z'], 1.2, (1, 0, 1)) for e in EN] + [(e['x'], e['z'], 1.0, (0, .4, 1)) for e in NPCS] + [(sx, sz, 1.4, (0, 1, 0))]
render_map(os.path.join(OUT, 'docs/renders/level_map.png'), extra=ex)
if 'zoom' in os.environ.get('MAP', ''): render_map(os.environ['MAPOUT'], *[float(v) for v in os.environ['MAP'].split(':')[1].split(',')], 1280, ex)
