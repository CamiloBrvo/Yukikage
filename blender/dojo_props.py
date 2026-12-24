"""Movable things of the training: public/models/dojo_props.glb. Names start with dj_. Space of dojo.py (front = -Y = glTF +Z)."""
from dojo import *
from dojo_yard import arrow as arrow_, basin_col
import dojo as D
one = np.eye(4)
def K(q, s=1): return Kit(q, s)
def bandrope(k, r, z, n=1, x=0, y=0, tint=(.55, .42, .26), th=.012): [k.lathe(STR, [(r - .004, -th), (r + th, 0), (r - .004, th)], (x, y, z + i * th * 2.1), 12 if not k.q else 6, tint, caps=(0, 0)) for i in range(n)]
def cutplane(k, r, z0, slope, up_, L, tint=(1, .94, .78)):
    """half of a rolled mat cut by a slanted blade: section at z0 + slope * x. up_ True = the part above the cut"""
    n = 18 if not k.q else 8; a = np.arange(n) * 2 * math.pi / n; c, s = np.cos(a) * r, np.sin(a) * r; zc = z0 + slope * c; ze = np.full(n, L if up_ else 0.); A, B = (zc, ze) if up_ else (ze, zc); R = np.stack([np.stack([c, s, A + (B - A) * t], 1) for t in (0, .5, 1)]); R = np.concatenate([R, R[:, :1]], 1); u = np.linspace(0, 2 * math.pi * r, n + 1); k.grid(STR, R, np.stack([R[..., 2], np.broadcast_to(u, R.shape[:2])], -1), tint, flip=True)
    for z, g in ((zc, not up_), (ze, up_)): F = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]; uv = cuv('straw', [.5] + list(.5 + .49 * np.cos(a)), [.5] + list(.5 + .49 * np.sin(a))); idx = np.array(F).ravel(); k.add(AT, [(0, 0, z.mean())] + [(x, y, q) for x, y, q in zip(c, s, z)], F, uv[idx], None, closed=False, flip=not g)

BOK = dict(tint=(1., .86, .68))
def bokken_(q=0):
    """same grip origin and axes as the katana of samurai.glb: grip centre at 0, blade along +Z (glTF +Y), edge towards -Y (glTF +Z), tip at .83"""
    k = K(q); k.jit = 0; n = 18 if not q else 5; z = np.linspace(-.178, .815, n); sori = lambda z: .016 * np.clip((z - .0) / .83, -.2, 1) ** 2; P = np.stack([z * 0, sori(z), z], 1); G = []
    for i, p in enumerate(P): t = (z[i] + .178) / 1.0; w, h = .0125 - .0025 * t, .0175 - .0035 * t; tip = 1; G.append([p + V(x * w, -y * h, 0) for x, y in ((.55, 1), (1, .55), (1, -.6), (.6, -1), (-.6, -1), (-1, -.6), (-1, .55), (-.55, 1))])
    e = P[-1]; G.append([e + V(x * .006, -y * .010 + .004, .022 - .010 * (y > 0)) for x, y in ((.55, 1), (1, .55), (1, -.6), (.6, -1), (-.6, -1), (-1, -.6), (-1, .55), (-.55, 1))]); G = np.array(G); G = np.concatenate([G, G[:, :1]], 1); zz = np.r_[z, .837]; s = np.arange(9) * .012; k.grid(WL, G, np.stack([np.broadcast_to(zz[:, None] / 2, G.shape[:2]), np.broadcast_to(s / 2, G.shape[:2])], -1), BOK['tint'], flip=True)
    for g, f in ((0, True), (-1, False)): k.add(WL, G[g][:8], [tuple(range(8))], np.zeros((8, 2)), (.8, .68, .52), closed=False, flip=f)
    k.lathe(WD, [(.0145, .1045), (.034, .1050), (.036, .1075), (.034, .110), (.0145, .1105)], (0, .0002, 0), 14 if not q else 7, (.75, .6, .55)); 
    if not q: [k.lathe(PW, [(.0148, -.004), (.0162, 0), (.0148, .004)], (0, 0, zc), 10, paint('2b4066')) for zc in (-.150, -.142, .080, .088)]
    return k
def post(k, h=1.75, r=.14):
    """bound straw post on its foot"""
    hi = not k.q; k.beam(WD, (0, 0, -.35), (0, 0, h - .08), .12, .12, bev=.012, up=V(0, 1, 0)); 
    for g in (0, 90): d = V(math.cos(math.radians(g)), math.sin(math.radians(g)), 0); k.beam(WD, -d * .46 + UP * .05, d * .46 + UP * .05, .12, .11, bev=.014)
    n = 20 if hi else 8; zs = np.linspace(.42, h, 12 if hi else 4); a = np.arange(n + 1) * 2 * math.pi / n; rr = np.array([r * (1 + .06 * math.sin(i * 1.9)) * (.86 if i in (0, len(zs) - 1) else 1) for i in range(len(zs))]); rf = (1 + (.05 * np.cos(np.arange(n + 1) * math.pi)) * hi); G = np.stack([np.stack([ri * rf * np.cos(a), ri * rf * np.sin(a), np.full(n + 1, z)], 1) for ri, z in zip(rr, zs)]); k.grid(STR, G, np.stack([np.broadcast_to(zs[:, None], G.shape[:2]), np.broadcast_to(a * r, G.shape[:2])], -1), (1, .93, .76), flip=True); disc(k, 'straw', (0, 0, h), (0, 0, 1), r * .88, 12, dome=.03)
    if hi: [bandrope(k, r * 1.02, z, 2) for z in (.60, .92, 1.24, 1.54)]; [k.add(STR, [V(r * .95 * math.cos(t), r * .95 * math.sin(t), .44), V(r * .95 * math.cos(t + .1), r * .95 * math.sin(t + .1), .44), V(r * 1.25 * math.cos(t + .07), r * 1.25 * math.sin(t + .07), .30)], [(0, 1, 2)], np.zeros((3, 2)), (.95, .85, .62), closed=False) for t in np.arange(16) * .3927]
def dummy_straw(q=0):
    k = K(q, 2); post(k); k.cyl(STR, (-.52, 0, 1.33), (.52, 0, 1.33), .062, seg=10 if not q else 6, tint=(1, .93, .76), bev=.02); [k.lathe(STR, [(.060, -.012), (.074, 0), (.060, .012)], (x, 0, 1.33), 8, (.55, .42, .26), ax=(1, 0, 0), caps=(0, 0)) for x in (-.42, -.25, .25, .42)] if not q else None; k.lathe(STR, [(.06, 1.76), (.115, 1.82), (.125, 1.92), (.10, 2.02), (.04, 2.06), (0, 2.065)], (0, 0, 0), 14 if not q else 7, (1, .95, .8))
    if not q: bandrope(k, .075, 1.775, 2); cloth(k, [[(.129 * math.sin(t) * 1.0, -.129 * math.cos(t), z) for z in (1.89, 1.945)] for t in np.linspace(0, 6.283, 15)], RED); [cloth(k, [[(x + g * .02, .13 + .03 * j, 1.92 - .09 * j) for x in (g * .02, g * .055)] for j in range(4)], RED) for g in (-1, 1)]; card(k, 'wood', (0, -.155, 1.12), (0, -1, 0), .30, .30, part=(.12, .12, .88, .88)); k.box(WL, (0, -.146, 1.12), (.31, .014, .31), bev=.004)
    if not q: snowdome(k, (0, 0, .105), .19, .06); k.snow([V(-.50, 0, 1.385), V(-.16, 0, 1.39)], .09, .035); k.snow([V(.16, 0, 1.39), V(.50, 0, 1.385)], .09, .035); snowdome(k, (0, 0, 2.03), .088, .065)
    return k
def dummy_col(h=1.95): 
    k = Kit(1); k.box('col', (0, 0, h / 2), (.34, .34, h)); k.box('col', (0, 0, .05), (.9, .9, .12)); return k
def dummy_armour(q=0):
    """armoured opponent on a turning post; the arms are the node arm_turn"""
    k = K(q, 3); k.cyl(WD, (0, 0, -.35), (0, 0, 1.02), .085, seg=12 if not q else 6, cuts=2); [k.beam(WD, V(-math.cos(g), -math.sin(g), 0) * .52 + UP * .05, V(math.cos(g), math.sin(g), 0) * .52 + UP * .05, .13, .11, bev=.014) for g in (.785, 2.356)]; k.lathe(MG, [(.10, .90), (.11, .92), (.11, 1.0), (.10, 1.02)], (0, 0, 0), 12, (.5, .45, .4)); 
    if not q: [k.beam(WD, V(math.cos(a), math.sin(a), 0) * .38 + UP * .09, V(math.cos(a), math.sin(a), 0) * .08 + UP * .55, .07, .07, bev=.008) for a in (.785, 2.356, 3.927, 5.498)]
    k.M = move(0, 0, .90 - .30); armour(k, False); k.M = np.eye(4); k.cyl(WD, (0, 0, 1.0), (0, 0, 1.44), .06, seg=8); dry(k); dry(k, (MG,), tint=np.array(C.lin('c79a3e')) / np.array(C.lin('4b392e')))
    if not q:                                                                  # snow: a thin broken line on the crown of the helmet and on the feet, nothing on arms and shoulders
        for a, r0, r1, w in ((.785, .17, .34, .022), (.785 + math.pi, .25, .49, .026), (2.356, .14, .27, .020), (2.356 + math.pi, .22, .40, .026), (.785, .40, .49, .024), (2.356 + math.pi, .44, .50, .020)): d = V(math.cos(a), math.sin(a), 0); k.snow([d * t + UP * .104 for t in np.linspace(r0, r1, 4)], w, .013, step=.05)
        h = 1.50; k.snow([V(.105 * math.sin(t), .01 + .105 * math.cos(t), h + .098) for t in np.linspace(-1.1, .5, 6)], .035, .012, step=.05); k.snow([V(.055 * math.sin(t), .01 + .055 * math.cos(t), h + .142) for t in np.linspace(.9, 2.3, 5)], .03, .010, step=.04)
    return k
def arm_turn(q=0):
    """pivot = post axis, at shoulder height; local X = the arms. Left arm: wooden sword held forward; right arm: straw buffer"""
    k = K(q, 4); k.lathe(WD, [(.10, -.05), (.115, -.03), (.115, .03), (.10, .05)], (0, 0, 0), 12 if not q else 6, (.8, .65, .58)); k.beam(WD, (-.74, 0, 0), (.86, 0, 0), .075, .085, bev=.012, tint=(1, .85, .75)); k.cyl(STR, (.52, 0, 0), (.88, 0, 0), .085, seg=10 if not q else 6, tint=(1, .93, .76), bev=.025); [k.lathe(STR, [(.083, -.012), (.098, 0), (.083, .012)], (x, 0, 0), 10, (.55, .42, .26), ax=(1, 0, 0), caps=(0, 0)) for x in (.60, .70, .80)] if not q else None
    k.lathe(STR, [(.05, -.05), (.066, 0), (.05, .05)], (-.70, 0, 0), 8, (.55, .42, .26), ax=(1, 0, 0)); M = k.M; k.M = move(-.72, -.02, .03) @ np.array([[1, 0, 0, 0], [0, .259, -.966, 0], [0, .966, .259, 0], [0, 0, 0, 1.]]); b = bokken_(q); k.M = np.eye(4); k.merge(b, move(-.72, -.10, .05) @ np.array([[1, 0, 0, 0], [0, .259, -.966, 0], [0, .966, .259, 0], [0, 0, 0, 1.]])); dry(k, (WD, WL)); return k
def dummy_log(q=0):
    """frame of the hanging log; the log is the node log_swing (pivot at the beam)"""
    k = K(q, 5); hi = not q
    for g in (-1, 1):
        for s in (-1, 1): k.beam(WD, (g * 1.15, s * .62, -.25), (g * 1.05, s * .05, 2.55), .13, .13, bev=.014, up=V(1, 0, 0))
        k.beam(WD, (g * 1.12, -.42, .75), (g * 1.12, .42, .75), .09, .09); k.beam(WD, (g * 1.15, -.75, .04), (g * 1.15, .75, .04), .16, .12, bev=.014)
    k.beam(WD, (-1.35, 0, 2.60), (1.35, 0, 2.60), .17, .19, bev=.018, end=(PW, PW), endt=IVORY, cuts=2)
    if hi: k.snow([V(-1.32, 0, 2.695), V(1.32, 0, 2.695)], .17, .08); [k.tube(STR, [V(g * 1.06 + .10 * math.cos(t), .10 * math.sin(t), 2.44 + .02 * j) for t in np.linspace(0, 6.283, 9)], .014, 5, (.9, .78, .55)) for g in (-1, 1) for j in range(3)]
    return k
def log_swing(q=0):
    k = K(q, 6); hi = not q; z = -1.28
    for x in (-.52, .52): [k.tube(STR, [V(x, g * .10, -.02), V(x + .0, g * .165, z)], .013, 5, (.9, .78, .55)) for g in (-1, 1)]; k.lathe(STR, [(.165, -.03), (.182, 0), (.165, .03)], (x, 0, z), 12, (.6, .46, .3), ax=(1, 0, 0), caps=(0, 0)); k.tube(STR, [V(x, .11 * math.cos(t), .02 + .11 * math.sin(t)) for t in np.linspace(0, 6.283, 9)], .013, 5, (.9, .78, .55))
    k.lathe(WD, [(.135, -.82), (.155, -.79), (.160, -.2), (.156, .3), (.150, .79), (.13, .82)], (0, 0, z), 16 if hi else 7, (1, .88, .78), ax=(1, 0, 0), caps=(0, 0)); [disc(k, 'wood', (g * .821, 0, z), (g, 0, 0), .134, 14, part if False else None) for g in (-1, 1)]; k.lathe(STR, [(.158, -.20), (.185, -.17), (.188, .17), (.158, .20)], (0, 0, z), 14 if hi else 7, (1, .93, .76), ax=(1, 0, 0), caps=(0, 0)); [k.lathe(STR, [(.180, -.012), (.198, 0), (.180, .012)], (x, 0, z), 12, (.55, .42, .26), ax=(1, 0, 0), caps=(0, 0)) for x in (-.11, 0, .11)] if hi else None; return k
def log_col(): k = Kit(1); [k.box('col', (g * 1.12, 0, 1.25), (.2, 1.0 if False else .30, 2.7)) for g in (-1, 1)]; [k.box('col', (g * 1.15, 0, .05), (.2, 1.5, .14)) for g in (-1, 1)]; k.box('col', (0, 0, 2.62), (2.7, .2, .24)); return k
MR, MH, MZ = .075, .92, .58                                                       # rolled mat: radius, height, foot of the mat above the ground
def mat_stand(q=0):
    k = K(q, 7); [k.beam(WD, (-.34 if a else 0, 0 if a else -.34, .05), (.34 if a else 0, 0 if a else .34, .05), .11, .10, bev=.012) for a in (0, 1)]; k.cyl(WD, (0, 0, .05), (0, 0, MZ), .055, .048, seg=10 if not q else 6, tint=(1, .9, .8)); k.lathe(WD, [(.05, MZ - .05), (.082, MZ - .02), (.082, MZ)], (0, 0, 0), 12 if not q else 6, (.8, .7, .62)); k.cyl(WL, (0, 0, MZ), (0, 0, MZ + .16), .012, .004, seg=6)
    if not q: [k.beam(WD, V(math.cos(a), math.sin(a), 0) * .24 + UP * .09, V(math.cos(a), math.sin(a), 0) * .05 + UP * .32, .05, .05, bev=0) for a in np.arange(4) * 1.5708]
    return k
def mat(q=0): k = K(q, 8); cutplane(k, MR, 0, 0, True, MH); [bandrope(k, MR, z, 1) for z in (.10, .46, .82)] if not q else None; return k
CUT, SL = .50, .95                                                               # height of the cut in the middle, slope along X (about 43 degrees)
def mat_low(q=0): k = K(q, 8); cutplane(k, MR, CUT, SL, False, 0); bandrope(k, MR, .10, 1) if not q else None; return k
def mat_top(q=0):
    """upper half; origin at the middle of the cut, so that it can be thrown and turned about it"""
    k = K(q, 8); cutplane(k, MR, 0, SL, True, MH - CUT); bandrope(k, MR, .82 - CUT, 1) if not q else None; return k
def target_a(q=0):
    """paper target on a tripod; centre 1.05 above the ground"""
    k = K(q, 9); n = unit(V(0, -1, .10)); c = V(0, 0, 1.05); s = 26 if not q else 9; disc(k, 'target', c + n * .045, n, .36, s); k.lathe(WL, [(.36, -.01), (.366, .04), (.357, .046)], c, s, ax=n, caps=(0, 0)); disc(k, 'weave', c - n * .01, -n, .36, s, (.42, .34, .24)); [k.cyl(WL, (g * .12, .05, 1.42), (g * .42, -.02, 0), .018, seg=6, tint=(.85, .75, .6)) for g in (-1, 1)]; k.cyl(WL, (0, .05, 1.42), (0, .55, 0), .018, seg=6, tint=(.85, .75, .6)); bandrope(k, .05, 1.36, 2, y=.05) if not q else None; return k
def target_b(q=0):
    """wooden plate that hangs by two ropes; origin at the hanging point, .55 above the centre"""
    k = K(q, 10); k.box(WL, (0, 0, -.55), (.42, .035, .42), bev=.008); card(k, 'wood', (0, -.0185, -.55), (0, -1, 0), .405, .405); card(k, 'wood', (0, .0185, -.55), (0, 1, 0), .405, .405, part=(1, 0, 0, 1)); [k.cyl(STR, (g * .15, 0, -.35), (g * .02, 0, 0), .007, seg=4, tint=(.9, .78, .55)) for g in (-1, 1)]; return k
def mark_ring(q=0, R=2.4):
    """rope circle laid on the ground"""
    k = K(q, 11); n = 72 if not q else 24; a = np.linspace(0, 2 * math.pi * .985, n + 1); r = R + .010 * np.sin(a * 5) + .008 * np.sin(a * 11 + 1); m = 6 if not q else 3; b = np.arange(m + 1) * 2 * math.pi / m; G = np.stack([np.stack([(r + .022 * math.cos(q_)) * np.cos(a), (r + .022 * math.cos(q_)) * np.sin(a), .018 + .022 * math.sin(q_) + a * 0], 1) for q_ in b], 1); k.grid('skin_dojo_straw', G, cuv('weave', np.broadcast_to((np.arange(n + 1) % 2 * .9 + .05)[:, None], G.shape[:2]), np.broadcast_to(b / 6.3, G.shape[:2])), paint('d6bd84') * 1.2, flip=True)
    if not q: [k.lathe(STR, [(.030, -.012), (.034, 0), (.030, .012)], (R * math.cos(t), R * math.sin(t), .018), 6, RED if False else (.8, .3, .24), ax=(-math.sin(t), math.cos(t), 0)) for t in np.arange(8) * math.pi / 4 + .1]
    return k
def chalk(k, a, b, w=.05, seed=0):
    a, b = V(*a, 0), V(*b, 0); L = np.linalg.norm(b - a); n = max(4, int(L / .05)) if not k.q else 1; t = np.linspace(0, 1, n + 1); d = (b - a) / L; s = V(-d[1], d[0], 0); r = np.random.default_rng(seed); h = w / 2 * (1 + r.normal(0, .14, (2, n + 1))) if n > 1 else np.full((2, 2), w / 2); P = np.stack([a + d * L * t[:, None] + s * h[0][:, None], a + d * L * t[:, None] - s * h[1][:, None]]) + UP * .004; k.grid(PW, P, P[..., :2], (1, 1, .97), flip=True)
def mark_line(q=0): k = K(q, 12); chalk(k, (-.45, 0), (.45, 0)); return k
def mark_feet(q=0):
    """chalk: starting line, cross and the two feet of the guard; faces -Y"""
    k = K(q, 13); chalk(k, (-.40, .42), (.40, .42), seed=1); chalk(k, (-.10, -.78), (.10, -.58), .035, 2); chalk(k, (.10, -.78), (-.10, -.58), .035, 3)
    for x, y, a in ((.13, -.16, 4), (-.13, .20, -24)): t = np.linspace(0, 2 * math.pi, 15 if not q else 7); f = lambda s: np.stack([(.048 + .012 * np.cos(t)) * s * np.sin(t), -.125 * s * np.cos(t), t * 0 + .004], 1) @ rotz(a)[:3, :3].T + V(x, y, 0); k.grid(PW, np.stack([f(1), f(.72)]), f(1)[None, :, :2].repeat(2, 0), (1, 1, .97), flip=True)
    return k
def stick(q=0): k = K(q, 14); s = 10 if not q else 6; k.lathe(WL, [(.010, 0), (.0135, .008), (.0145, .20), (.0125, .385), (.007, .398), (0, .40)], (0, 0, -.10), s, (1, .9, .74)); return k      # held like a sword: origin in the palm
def straw_ball(q=0):
    k = K(q, 15); ball(k, V(0, 0, 0), .085) if not q else k.lathe(STR, [(0, -.085), (.075, -.04), (.075, .04), (0, .085)], (0, 0, 0), 6, (1, .93, .76)); return k
def arrow(q=0): k = K(q, 16); arrow_(k, V(0, 0, 0), V(0, -1, 0)); return k                                                                                                                                # nock at the origin, flies towards the front
def tube_ground(d): return dict(ground=None, ao=.4, samples=10, strength=.5, **d)

def make(triple):
    out = []; S = lambda n, f, **o: out.append(f(0).finish(n, **{**dict(ao=.35, samples=12, strength=.7, ground=None), **o})) or out.append(f(1).finish(n + '_lod1', **{**dict(ao=.35, samples=6, strength=.7, ground=None), **o})) or out[-2]
    def child(p, n, f, at_): o = f(0).finish(n, ao=.4, samples=12, strength=.7, ground=None); o.location = at_; o.parent = p; l = bpy.data.objects.get(p.name + '_lod1'); c = f(1).finish(n + '_l1', ao=0); c.location = at_; c.parent = l; out.extend((o, c))
    out += triple('dj_dummy_straw', dummy_straw, dummy_col, ao=.8); out += triple('dj_dummy_armour', dummy_armour, dummy_col, ao=.6); child(out[-3], 'arm_turn', arm_turn, (0, 0, 1.36)); m = [o for o in out if o.name == 'dj_dummy_armour'][0]
    out += triple('dj_dummy_log', dummy_log, log_col, ao=.8); child([o for o in out if o.name == 'dj_dummy_log'][0], 'log_swing', log_swing, (0, 0, 2.60))
    S('dj_bokken', bokken_, ao=0); S('dj_mat_stand', mat_stand, ground=0., ao=.5); S('dj_mat_whole', mat); S('dj_mat_low', mat_low); S('dj_mat_top', mat_top); S('dj_target_a', target_a, ground=0.); S('dj_target_b', target_b); S('dj_mark_ring', mark_ring, ao=0); S('dj_mark_line', mark_line, ao=0); S('dj_mark_feet', mark_feet, ao=0); S('dj_drum_stick', stick, ao=0); S('dj_straw_ball', straw_ball); S('dj_arrow', arrow, ao=0); return out
