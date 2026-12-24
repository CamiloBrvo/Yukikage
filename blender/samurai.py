"""The hero: a young ronin. Run: Blender -b --factory-startup -P blender/samurai.py -- [build] [views ...]
build writes public/models/samurai.glb and a working .blend in $TMPDIR; views (see VIEWS and POSES) render docs/renders/samurai_*.jpg from that .blend."""
import bpy, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, rig as RIG, human_lib as H, hero_kit as K, hero_face as FA, hero_hair as HR, hero_cloth as HC, hero_gear as HG, hero_hand as HH, hero_shoulder as SH, hero_scarf as SC, hero_coat as CO
from human_lib import V, ss, mix, bump, rgb, unit, TAU, sheet, tube, curve, spline, project, fbm, noise
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['build']
BLEND = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'yk_samurai.blend')
RED, RED_D, NAVY, NAVY_D, BEIGE, BEIGE_D, TEAL, PURPLE, INK = (rgb(c) for c in ('93291f', '55160f', '1e2738', '10151f', 'c4b18c', '8a7757', '1f6466', '543776', '16161c'))
CL, SK, HA = 'cloth_hero', 'skin_hero', 'hair_hero'
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- painters
def cloth(base, dark, weave=.05, blotch=.10, edge=None, light=1.18, scale=9, extra=None):
    """woven cloth: calm colour, broad hand-painted value changes, fine threads. edge(P, st) -> 0..1 wear near hems"""
    def paint(P, N, st):
        u, v = st.T; b = fbm(P, scale, 2); b = .55 * b + .75 * fbm(P * V(1, 1, .16), 34, 12, 2); c = mix(base[None], dark[None], np.clip(.25 + .55 * b, 0, 1) * blotch * 4.6); c = c * (1 + weave * .5 * (np.sin(u * TAU * 330) + np.sin(v * TAU * 330)) * .22 + weave * noise(np.stack([u * 900, v * 60, u * 0], 1), 1, 2) * .7)[:, None]; c = c * (1 + .10 * np.clip(N[:, 2], -.6, 1))[:, None]
        if edge is not None: e = np.clip(edge(P, st), 0, 1); c = mix(c, np.clip(c * light + .02, 0, 1), e * (.55 + .45 * noise(P, 160, 4)))
        if extra is not None: c = extra(P, N, st, c)
        return np.clip(c, 0, 1)
    return paint


def wraps(pitch, slant=.12, base=BEIGE, dark=BEIGE_D):
    """bandage: overlapping turns with a shadow under each edge"""
    def paint(P, N, st):
        u, v = st.T; t = (v + slant * .25 * np.sin(u * TAU / max(u.max(), 1e-3)) * pitch * 3) / pitch; f = t - np.floor(t); k = np.floor(t); c = base[None] * (1 + .06 * np.sin(k * 7.1) + .05 * fbm(P, 60, 2) + .035 * np.sin(u * TAU * 420) * np.sin(v * TAU * 420))[:, None]; c = mix(c, dark[None] * .62, ss(.16, .0, f) * .85); return np.clip(mix(c, dark[None], ss(.75, 1, f) * .25 + .25 * np.clip(fbm(P, 22, 5), 0, 1)), 0, 1)
    return paint


# ---------------------------------------------------------------- body and head
FACE = FA.HeroFace()
class Torso(H.Body):
    """a man's chest: the pectorals are one broad flat shelf that is fullest just under the collarbone, not two points at half height"""
    def __call__(s, P, arms=True):
        P = np.array(P, H.F); P[:, 0] = np.abs(P[:, 0]); x, y, z = P.T; r = s.prof(z); rx, ry, cy = r.T; q = np.stack([x, y - cy], 1); k0 = np.sqrt((q[:, 0] / rx) ** 2 + (q[:, 1] / ry) ** 2); k1 = np.sqrt((q[:, 0] / rx ** 2) ** 2 + (q[:, 1] / ry ** 2) ** 2)
        d = np.maximum(np.where(k1 < 1e-4, -np.minimum(rx, ry), k0 * (k0 - 1) / np.maximum(k1, 1e-6)), np.maximum(z - 1.53, .80 - z)); d = H.smin(d, H.rcone(P, (0, .030, 1.42), (0, .008, 1.575), .058 * s.n, .054 * s.n), .05); d = H.smin(d, H.rcone(P, (.035, .030, 1.505), (.155 * s.sh, .016, 1.452), .030, .040), .05)
        d = H.smin(d, H.ell(P, (.070, -.048, 1.392), (.086, .043, .046), H.rotm(-12, 10, 0)), .05)
        if arms: d = H.smin(d, H.chain(P, s.arm), .045); d = H.smin(d, H.ell(P, H.SH + V(.008, 0, -.006), (.056 * s.a, .058 * s.a, .060 * s.a)), .03)
        return d


BODY = Torso(chest=.935, shoulder=.98, arm=.95, waist=.885)
NECKED = Torso(neck=.80, chest=.91, waist=.86)
# lean: the ribs draw in under the armpit, so that light passes between the arm and the side (z, half width, half depth, centre y)
for _b, _k in ((BODY, 1.), (NECKED, .965)): _b.prof = curve([(z, w * _k, d * _k, c) for z, w, d, c in ((.80, .150, .105, .015), (.90, .160, .112, .016), (.98, .136, .095, .010), (1.07, .119, .085, .003), (1.16, .121, .089, .004), (1.27, .134, .102, .008), (1.36, .155, .1065, .012), (1.43, .142, .086, .018), (1.49, .085, .066, .022), (1.55, .055, .055, .020))])
KNOT = []


def head(): return [FA.bust(FACE, NECKED)] + FA.eyes(FACE)


def hair(): o, s = HR.build(FACE); KNOT[:] = HR.topknot(s); return o


# ---------------------------------------------------------------- upper clothes
def half(inner, outer, rows, cols, off, ease=1.):
    """left half of a bodice: strip that runs from the front waist over the shoulder down to the back waist, laid on the body at `off`(t, u)"""
    a = max(3, round(rows * .22)); si = spline(outer[0], a); ov = spline([outer[0][-1], *outer[1], outer[0][-1]], rows - 2 * a + 2)[1:-1]; I, O = spline(inner, rows), np.vstack([si, ov, si[::-1]]); u = np.linspace(0, 1, cols) ** ease; P = I[:, None] + (O - I)[:, None] * u[None, :, None]; t = np.linspace(0, 1, rows)[:, None]; return project(BODY, P, off(t, u[None]), 10)


def kimono():
    """dark under-kimono: bodice, crossed collar, short sleeves"""
    p = cloth(NAVY, NAVY_D, extra=lambda P, N, st, c: mix(c, np.clip(NAVY * 1.55, 0, 1)[None], .35 * ss(.86, .93, np.sin(P[:, 0] * TAU * 0 + fbm(P, 14, 9) * 9)) * .3)); I = [(0, -.105, .99), (0, -.105, 1.12), (.006, -.11, 1.235), (.040, -.09, 1.36), (.066, -.02, 1.475), (.045, .07, 1.495), (0, .09, 1.49), (0, .12, 1.35), (0, .10, 1.15), (0, .10, .99)]; O = [(.15, .0, .99), (.145, .0, 1.12), (.168, .005, 1.29)], [(.166, -.060, 1.36), (.176, .010, 1.465), (.168, .065, 1.41), (.166, .072, 1.35)]
    b = sheet(half(I, O, 24, 7, lambda t, u: .007 + 0 * t * u), CL, p, w=SH.w_sh, out=V(0, .01, 1.3), isl='kimono', dens=.8); X = b.P[b.T].mean(1); b.cull(~((X[:, 1] > .03) & (X[:, 0] < .13)) & ~(X[:, 0] > .112)); out = [b, b.mirror()] + SH.shell(BODY, CL, p)
    def band(path, off, wd, col, isl, lift=0., n=22, dip=.006):
        c = spline(path, n); hid = ss(-.055, -.005, c[:, 1])[:, None]; o_ = off * (1 - .62 * hid[:, 0]); c = project(BODY, c + hid * V(0, 0, .004), o_); N = unit(H.grad(BODY, c.astype(np.float32))); T = unit(np.gradient(c, axis=0)); B = unit(np.cross(T, N)); k = np.linspace(-1, 1, 5); prof = np.array([-dip, .0015, .003, .0015, -dip]); P = project(BODY, c[:, None] + B[:, None] * (wd * k)[None, :, None] * (1 - .45 * hid)[:, None], np.repeat(o_[:, None], 5, 1), 3) + N[:, None] * prof[None, :, None]; return sheet(P, CL, col, w=SH.w_sh, out=V(0, .01, 1.36), isl=isl, crease=70)
    path = [(0, .085, 1.488), (.050, .062, 1.490), (.068, .010, 1.478), (.064, -.045, 1.440), (.038, -.092, 1.345), (.002, -.11, 1.245), (-.045, -.11, 1.12), (-.070, -.10, 1.00)]; mir = lambda q: [(-x, y, z) for x, y, z in q]
    dk = cloth(NAVY_D * 1.15, NAVY_D * .7, edge=lambda P, st: ss(.004, .001, np.minimum(st[:, 0], st[:, 0].max() - st[:, 0]))); wh = cloth(rgb('a69d8a'), rgb('6f6655'), weave=.10, blotch=.16, edge=lambda P, st: ss(.003, .0, np.minimum(st[:, 0], st[:, 0].max() - st[:, 0]))); cut = lambda q: q[:5] + [(.012, -.106, 1.268)]; up = lambda q, d: [(x + (.90 * d if x > 0 else .90 * d * ss(-.03, .0, np.array(x)) ) * -1, y, z + d * .62) for x, y, z in q]
    # off-white under-collar: the same 7 to 10 mm on both sides, doubled cloth that stands on the skin
    out += [band(mir(up(cut(path), .0070)), .0088, .0190, wh, 'juban', dip=.0030), band(mir(path), .0148, .019, dk, 'eri', n=20), band(up(cut(path), .0070), .0112, .0190, wh, 'juban2', dip=.0030), band(path, .0190, .019, dk, 'eri2')]
    return out + [HG.sleeve('R', [(-.051, .010), (-.046, .024), (-.034, .039), (-.016, .0485), (.004, .0520), (.03, .0545), (.07, .0555), (.11, .0555), (.15, .0560), (.18, .0555), (.205, .0555), (.222, .0570), (.236, .0590)]), HG.sleeve('L', [(-.051, .010), (-.046, .024), (-.034, .039), (-.016, .0480), (.004, .0510), (.03, .054), (.07, .055), (.12, .0550), (.17, .055), (.205, .055), (.235, .052)])]


PANTS, SKIRT = [], []
def haori():
    if not PANTS: hakama()
    out = CO.coat(BODY, clear_saya, [(p.P, p.T) for p in PANTS]); SKIRT[:] = [p for p in out if p.isl == 'skirt']; return out


def clear_saya(P, gap):
    """pulls the points of a skirt inwards where the scabbard passes, so that it rests on the cloth instead of cutting through it"""
    M = np.array(ARM.data.bones['saya'].matrix_local); a = M[:3, 3] - M[:3, 1] * .06; d = M[:3, 1]; t = np.clip((P - a) @ d, 0, .8); c = a + t[..., None] * d; o = V(0, .008, 0); r = np.linalg.norm((P - o)[..., :2], axis=-1); rc = np.linalg.norm((c - o)[..., :2], axis=-1); dz = (P - c)[..., 2]; k = np.where(dz > 0, ss(.085, .040, dz), ss(.24, .03, -dz)) * ss(.10, .04, np.abs((P - c) @ unit(V(-d[1], d[0], 0) * 0 + V(0, 1, 0)))) * ss(.0, .05, P[..., 0]); n = r + np.minimum(rc - gap - r, 0) * k; Q = P.copy(); Q[..., :2] = o[:2] + (P - o)[..., :2] * (n / np.maximum(r, 1e-6))[..., None]; return Q


def ring(z, off, n=40, body=BODY):
    """ring of points around the waist at heights z[rows] and offsets off[rows]"""
    a = np.arange(n) / n * TAU; P = np.array([[(.16 * math.sin(b), .008 - .11 * math.cos(b), h) for b in a] for h in z]); o = np.asarray(off, float); o = o[:, None] if o.ndim == 1 else o
    for _ in range(3): P = project(lambda Q: body(Q, arms=False), P, o, 5); P[..., 2] = np.asarray(z, float)[:, None]
    return P


def obi(): return HG.obi(ring)


# ---------------------------------------------------------------- legs
def hakama():
    if not PANTS: PANTS[:] = HC.hakama(BODY, clear_saya)[0]
    if SKIRT and not os.environ.get('NOCULL'):                                    # after the coat: what it always covers is left out
        import hero_pose as HP
        for p, k in zip(PANTS, CO.hidden(PANTS, SKIRT[0], HP.clips(), HP.skin, HP.top4)): p.cull(~k)
        SKIRT.clear()
    return list(PANTS)


KN, AN = V(.098, -.012, .505), V(.104, .022, .088)
CALF = curve([(.50, .052, .056, .0), (.42, .050, .054, .006), (.35, .0525, .058, .010), (.29, .050, .055, .010), (.22, .041, .045, .006), (.15, .034, .038, .001), (.105, .034, .040, -.004), (.07, .037, .046, -.008)])
def shin(): return HG.shin(CALF, KN, AN)


def foot_field(P):
    x, y, z = P.T; d = H.rcone(P, (.104, .024, .135), (.104, .022, .060), .031, .034); d = H.smin(d, H.ell(P, (.104, .045, .048), (.031, .036, .040)), .02); d = H.smin(d, H.rcone(P, (.105, .005, .060), (.108, -.085, .036), .032, .020), .03); d = H.smin(d, H.ell(P, (.110, -.085, .036), (.043, .060, .021)), .025)
    t = H.ell(P, (.0905, -.158, .0335), (.0155, .038, .0155)); u = H.ell(P, (.1235, -.146, .0315), (.0265, .042, .0140), H.rotm(0, 0, 14)); return H.smax(H.smin(H.smin(d, t, .012), u, .012), .0195 - z, .008)


def feet():
    f = foot_field; P, T = H.surface_nets(f, H.axis(.05, .17, .004), H.axis(-.21, .10, .004), H.axis(.0, .13, .0035)); P, T = H.decimate(P, T, 560); T = T[P[T][:, :, 2].max(1) < .122]; wf = lambda X: H.w_leg(X); tabi = cloth(rgb('3b4152'), rgb('262a38'), extra=lambda P, N, st, c: mix(c, rgb('1b1e29')[None], .6 * bump(P[:, 0] - .1065, 0, .0016) * (P[:, 1] < -.10)))
    p = H.field_part(f, P, T, CL, tabi, lambda P, T: np.stack([P[T][:, :, 1] + 1, P[T][:, :, 2] + np.where(P[T][:, :, 0].mean(1) > .106, .2, 0)[:, None]], -1), isl='foot', dens=.7); p.W = wf(p.P); out = [p.cull(np.ones(len(T), bool))]
    # sole: woven straw, rounded rope edge
    n = 26; a = np.arange(n) / n * TAU; y = -.064 + .150 * np.cos(a); hw = curve([(-.214, .012), (-.200, .038), (-.150, .052), (-.09, .049), (-.02, .040), (.04, .037), (.075, .026), (.086, .008)]); cx = .1055 + .006 * ss(.0, -.12, y); x = cx + np.sign(np.sin(a)) * hw(y)[:, 0] * np.abs(np.sin(a)) ** .35; c = V(.108, -.064, 0); rope = .0016 * np.cos(np.arange(n) * math.pi); rows = []
    for k, z in ((.90, .001), (.99, .0), (1.05, .0045), (1.075, .0105), (1.05, .0170), (.98, .0205), (.90, .0190)): rows.append(np.stack([c[0] + (x - c[0]) * k + rope * (1.03 < k) * np.sign(x - c[0]), c[1] + (y - c[1]) * (1 + (k - 1) * .5), np.full(n, z)], 1))
    out.append(sheet(np.array(rows), 'straw', closed=True, w=wf, caps=(True, True), tint=V(.62, .55, .46)))
    def rope_(pts, rr=.0050, off=.004, n=9, closed=False, tint=V(.52, .43, .34)): q = project(f, spline(pts, n), off, 6); out.append(tube(np.c_[q, np.full(n, rr)], 4, 'straw', up=(0, .3, 1), w=wf, tint=tint, twist=2.))
    rope_([(.1065, -.128, .040), (.098, -.095, .062), (.078, -.050, .060), (.066, -.022, .024)]); rope_([(.1065, -.128, .040), (.118, -.095, .060), (.138, -.050, .055), (.146, -.030, .022)]); rope_([(.068, -.010, .024), (.075, -.025, .070), (.104, -.045, .088), (.134, -.022, .070), (.143, -.012, .024)], n=10)
    rope_([(.143, .030, .024), (.140, .010, .075), (.120, -.022, .104), (.090, -.022, .104), (.069, .010, .078), (.070, .050, .070), (.104, .083, .068), (.138, .050, .072), (.140, .015, .080)], n=17); rope_([(.068, .030, .024), (.070, .035, .055), (.074, .05, .07)], n=5)
    return out + [q.mirror() for q in out]


def scarf(): return SC.scarf(BODY, FACE)


def mixw(A, B, k): return A * (1 - k)[:, None] + B * k[:, None]


# ---------------------------------------------------------------- arms
def arms():
    out = [HH.hand('R', HH.paint(), tris=2150, mat=SK, h=.0015, start=-.015)]
    el = H.arm_tube([(.20, .043), (.24, .042), (.275, .0425), (.31, .0445), (.34, .046)], 12, SK, HH.paint(), 'R', isl='elbow', dens=.6); out.append(el)
    out.append(HG.forearm()); wl = lambda X: H.w_arm(X, True); q = H.WR * V(-1, 1, 1); out.append(HG.loose_end([q + V(.020, -.014, .022), q + V(.012, -.031, .006), q + V(.010, -.034, -.020), q + V(.012, -.030, -.045)], .009, wl, 'bend'))
    # turns of bandage across the palm
    pr = H.hand_field(); _, inv = H._hand_xf('R')
    def around(s0, s1, wd, off, isl): f = lambda q: pr(q)[0]; n = 20; a = np.arange(n) / n * TAU; g = []; [g.append(project(f, np.stack([s0 + (s1 - s0) * (.5 + .5 * np.cos(a)) + k * wd, .045 * np.cos(a), .009 + .020 * np.sin(a)], 1), o)) for k, o in ((-1, .0005), (-.8, off), (0, off + .0006), (.8, off), (1, .0005))]; g = np.array(g); return sheet(inv(g), CL, HG.wrap_paint(.05, 5, .04), closed=True, w=lambda X: HH.weights(X, thumb=np.zeros(len(X))), isl=isl)
    out += [around(.012, .020, .012, .0032, 'palm0'), around(.050, .030, .011, .0034, 'palm1'), around(.034, .056, .011, .0026, 'palm2')]
    return out


def sode(): return HG.sode()


ST = 'metal_steel'
def gauntlet():
    out = [HG.elbow()]
    pr = curve([(.31, .0475), (.36, .0470), (.42, .0415), (.48, .0355), (.54, .0315)]); under = H.arm_tube([(s, pr(s)[0] - .004) for s in np.linspace(.32, .545, 7)], 12, 'metal_dark', (1, 1, 1), 'L', tint=.55); out.append(under)
    for i in range(6):                                                         # articulated lames, each slides under the one above
        s0 = .322 + i * .0365; s1 = s0 + .0430; g = []
        for t, d in ((0, .0010), (.5, .0052), (.90, .0050), (.97, .0062), (1., .0035)): g.append((s0 + (s1 - s0) * t, pr(s0 + (s1 - s0) * t)[0] + d + .0010 * (i == 0)))
        l = H.arm_tube(g, 20, CL, HG.iron(seed=i), 'L', fn=lambda s, a: .0016 * np.maximum(np.cos(a), 0) ** 8, crease=32, isl=f'lame{i}'); out.append(l)
    # two ridged splints on the back of the forearm + gold rivets
    w = lambda X: H.w_arm(X, True); sp = lambda ang, s, R: H._arm_c(s) + (H.OUT * math.cos(ang) + H.FRONT * math.sin(ang)) * R
    for ang in (-.72, 0, .72):
        q = np.array([np.r_[sp(ang, s, pr(s)[0] + .0075), .0068 - .0022 * (s - .33) / .2, .0034] for s in np.linspace(.336, .525, 8)]); q[[0, -1], 3:] *= .45; O = unit(H.OUT * math.cos(ang) + H.FRONT * math.sin(ang)); t = tube(q, 6, ST, up=O, w=w, caps=(True, True), crease=30, tint=.24); out.append(t)
        for s in (.345, .418, .512): c = sp(ang, s, pr(s)[0] + .0100); T = H.D; B = np.cross(T, O); a = np.arange(6) / 6 * TAU; out.append(sheet(np.array([c + O * h + (T[None] * np.cos(a)[:, None] + B[None] * np.sin(a)[:, None]) * r for h, r in ((-.002, .0040), (.0014, .0034))]), 'metal_gold', closed=True, caps=(False, True), out=c - O * .01, w=w))
    # hand: dark mail glove with steel plates over the back and every phalanx
    out.append(HH.hand('L', HG.mail, tris=950, mat=CL, grow=.0012, iron=True, start=-.012)); _, inv = H._hand_xf('L'); field = H.hand_field(iron=True); f0 = lambda q: H.smin(*field(q), .010)
    def plate(cs, cf, ls, lf, off, lift=.0025, rows=5, cols=6, th=.0018, tint=.20):
        """curved plate over the back of the hand centred on (cs, cf)"""
        u, v = np.meshgrid(np.linspace(-1, 1, cols), np.linspace(-1, 1, rows)); q = np.stack([cs + ls * v * (1 - .10 * u * u), cf + lf * u * (1 - .08 * v * v), np.full(u.shape, .035)], -1); q = H._drop(f0, q.reshape(-1, 3), V(0, 0, 1), off).reshape(q.shape); q[..., 2] = np.maximum(q[..., 2], q[..., 2].max(1, keepdims=True) - lf * .75); q[..., 2] += lift * (1 - u * u) - .0012 * (v > .9) ; P = inv(q); return sheet(P, CL, HG.iron(.0022, 2., int(cs * 1e4) % 97, '5a636c'), th=th, hem=1, w=lambda X: HH.weights(X, 'L', np.full(len(X), float(cf > .034))), out=lambda X: X - H.OUT * .05, crease=45, dens=1.3)
    out.append(plate(.012, 0, .013, .026, .002)); out.append(plate(.040, .001, .021, .033, .003, .004)); 
    for i in range(4):
        B, r_ = HH.bones(i, .009); out.append(plate(B[1][0] - .003, B[1][1], .0095, .0084, .0024, .0014, 4, 5))
        for j, (k, w_) in enumerate(((.47, 1.02), (.46, .96), (.44, .86))): m = (B[j + 1] + B[j + 2]) / 2; l = np.linalg.norm(B[j + 2] - B[j + 1]); out.append(plate(m[0] + .001, m[1], l * k, r_ * w_, .0014, .0012, 4, 5))
    tp = [V(*q[:3]) for q in HH.THUMB]; m1, m2 = tp[1] * .45 + tp[2] * .55, tp[2] * .4 + tp[3] * .6; out.append(plate(m1[0], m1[1], .0125, .0088, .0016, .001, 4, 5)); out.append(plate(m2[0], m2[1], .0105, .0076, .0014, .001, 4, 5))
    return out


# ---------------------------------------------------------------- weapon: local glTF axes (x side, y along the blade, z edge)
bend = lambda y: -.026 * np.maximum(y - .05, 0) ** 2 / .6
def g2b(P): return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)
def loft(rows, mat, paint=(1, 1, 1), xf=g2b, **kw):
    """rows: (y, list of (x, z))"""
    return sheet(xf(np.array([[(x, y, z + bend(y)) for x, z in s] for y, s in rows])), mat, paint, closed=True, **kw)
def oval(a, b, n, ph=0.): t = np.arange(n) / n * TAU + ph; return [(a * math.sin(q), b * math.cos(q)) for q in t]


def katana():
    out = []; ys = np.r_[np.linspace(.118, .775, 16), .795, .812, .824, .830]; rows = []; tint = []
    for y in ys:
        k = 1 - .20 * (y - .11) / .72; e = np.clip((y - .785) / .045, 0, 1); top = .0145 * k; bot = -.0145 * k; edge = top - (top - bot) * e ** 1.9 * .96; th = .0034 * k * (1 - .75 * e); hm = edge - (.0085 + .0012 * math.sin(y * 95) + .0007 * math.sin(y * 211)) * (1 - e * .7) * k; sh = max(bot + .0085 * k * (1 - .6 * e), bot + .0004); hm = max(hm, sh + .0003); rows.append((y, [(0, edge), (th * .55, hm), (th, sh), (th * .7, bot), (-th * .7, bot), (-th, sh), (-th * .55, hm)])); tint += [1., .93, .50, .42, .42, .50, .93]
    b = loft(rows, ST, crease=9, caps=(False, True), tint=1.); b.tint = np.r_[tint, .8][:len(b.P)] if len(b.P) == len(tint) + 1 else .8; out.append(b)
    # habaki, guard, collars, pommel
    out.append(loft([(y, [(x * k, z * k) for x, z in ((0, .0155), (.0036, .008), (.0043, -.007), (.0032, -.0150), (-.0032, -.0150), (-.0043, -.007), (-.0036, .008))]) for y, k in ((.112, 1.03), (.132, .98), (.1325, .85))], 'metal_gold', caps=(False, True), crease=30))
    N = 28; wav = lambda r: oval(r, r * 1.05, N); out.append(loft([(.1045, wav(.012)), (.1045, wav(.031)), (.1035, wav(.033)), (.1040, wav(.0375)), (.1055, wav(.0390)), (.1085, wav(.0390)), (.1100, wav(.0375)), (.1105, wav(.033)), (.1105, wav(.031)), (.1105, wav(.012))], 'metal_dark', crease=40, tint=.95))
    out.append(loft([(.1108, oval(.0085, .0190, 12)), (.1128, oval(.0085, .0190, 12)), (.1128, oval(.004, .012, 12))], 'metal_gold', crease=35)); out.append(loft([(.084, oval(.0135, .0180, 12)), (.0855, oval(.0145, .0190, 12)), (.1020, oval(.0145, .0190, 12)), (.1035, oval(.0130, .0175, 12))], 'metal_gold', crease=40)); out.append(loft([(-.178, oval(.006, .010, 12)), (-.1760, oval(.0125, .0170, 12)), (-.168, oval(.0145, .0190, 12)), (-.159, oval(.0142, .0186, 12)), (-.158, oval(.012, .016, 12))], 'metal_gold', caps=(True, False), crease=40))
    def grip(P, N, st):
        y = P[:, 2]; a = np.arctan2(P[:, 0], -P[:, 1]); s = np.abs((y * 1.0 / .026) % 1 - .5) * 2; c = np.abs(np.abs(a) / (math.pi / 2) - 1); d = np.abs(c - s) ; hole = ss(.30, .38, 1 - np.maximum(s + c, 0) * 1.) if False else ss(.62, .50, s + c); w = INK[None] * (1.35 + .5 * np.sin((s - c) * 26))[:, None]; q = mix(w, rgb('cfc4ae')[None] * (1 + .15 * noise(P, 900, 3))[:, None], hole); return np.clip(mix(q, INK[None] * .6, bump(s + c, .60, .06) * .8), 0, 1)
    ys = np.linspace(-.160, .086, 20); out.append(loft([(y, oval(.0122 + .0008 * math.cos(y / .026 * TAU) - .0010 * bump(y, -.02, .06), .0168 + .0008 * math.cos(y / .026 * TAU) - .0014 * bump(y, -.02, .06), 12)) for y in ys], CL, grip, crease=80, isl='grip', dens=2.2)); return out


def saya(arm):
    M = np.array(arm.data.bones['saya'].matrix_local); xf = lambda P: P @ M[:3, :3].T + M[:3, 3]; w = lambda X: H.one(X, 'saya'); global bend; keep = bend; bend = lambda y: keep(y + .115); lac = lambda P, N, st: np.clip(rgb('121116')[None] * (1 + .25 * fbm(P, 30, 2))[:, None] + .05 * np.clip(N[:, 2:3], 0, 1), 0, 1); k = lambda y: 1 - .10 * y / .74; out = []
    out.append(loft([(y, oval(.0135 * k(y), .0215 * k(y), 12)) for y in np.linspace(.012, .715, 13)], CL, lac, xf, w=w, isl='saya', dens=.7)); out.append(loft([(-.001, oval(.005, .012, 12)), (-.001, oval(.0140, .0220, 12)), (.001, oval(.0155, .0235, 12)), (.014, oval(.0155, .0235, 12)), (.016, oval(.0138, .0218, 12))], 'metal_gold', xf=xf, w=w, crease=40)); out.append(loft([(.700, oval(.0135, .0205, 12)), (.702, oval(.0142, .0212, 12)), (.736, oval(.0132, .0200, 12)), (.744, oval(.009, .014, 12))], 'metal_gold', xf=xf, w=w, caps=(False, True), crease=40))
    cd = cloth(PURPLE, PURPLE * .5, weave=.15)
    for i in range(3): y = .085 + i * .0085; out.append(loft([(y - .0036, oval(.0135, .0212, 10)), (y - .002, oval(.0170, .0250, 10)), (y + .002, oval(.0170, .0250, 10)), (y + .0036, oval(.0135, .0212, 10))], CL, cd, xf, w=w, isl='sageo'))
    out.append(loft([(.10 + t * .03, [(x + .019, z) for x, z in oval(.006 * r_, .011 * r_, 6)]) for t, r_ in ((-.6, .3), (-.3, 1), (.3, 1), (.6, .3))], CL, cd, xf, w=w, isl='sageo2', caps=(True, True)))
    bend = keep; return out


def kasa():
    """wide straw hat (node 'hat')"""
    n = 36; a = np.arange(n) / n * TAU; r = np.random.default_rng(4); c = V(0, .034, 0); prof = curve([(0, 1.925), (.02, 1.916), (.06, 1.888), (.14, 1.838), (.23, 1.788), (.31, 1.744), (.355, 1.716)]); rad = np.array([.012, .035, .060, .061, .11, .16, .161, .21, .26, .261, .31, .345, .356]); st = np.array([0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0]); rows = []; T = []
    for i, (q, s) in enumerate(zip(rad, st)): e = r.uniform(-.006, .008, n) * (i >= len(rad) - 1) ; rr = q + e; z = prof(q)[0] + .004 * s - .0015 * (np.arange(n) % 2) * (q > .03) + .004 * np.sin(a * 2 + 1) * q / .35; rows.append(np.stack([c[0] + rr * np.sin(a), c[1] - rr * np.cos(a), np.broadcast_to(z, a.shape)], 1)); T.append((.80 + .14 * (np.arange(n) % 2) + r.uniform(-.06, .06, n)) * (1 - .25 * (s == 0) * (i in (2, 5, 8))))
    R = np.array(rows); w = lambda X: H.one(X, 'head'); p = sheet(R, 'straw', closed=True, caps=(True, False), out=lambda P: P - V(0, 0, .3), w=w, th=.007, hem=1); k = np.linalg.norm(p.P[:, :2] - c[:2], axis=1); X = p.P; ang = np.arctan2(X[:, 0], -(X[:, 1] - c[1])); i = np.argmin(np.abs(k[:, None] - rad[None]), 1); j = np.round(ang / TAU * n).astype(int) % n; p.tint = np.array(T)[i, j][:, None] * V(.92, .82, .66)
    u = ang[p.T]; u = np.where((u.max(1) - u.min(1))[:, None] > math.pi, np.where(u < 0, u + TAU, u), u); p.ST = np.stack([k[p.T], u * .30], -1); out = [p]; q = np.stack([.357 * np.sin(a), .034 - .357 * np.cos(a), np.full(n, prof(.356)[0] - .004) + .004 * np.sin(a * 2 + 1)], 1); q = np.vstack([q, q[:1]]); out.append(tube(np.c_[q, np.full(len(q), .0048)], 5, 'straw', w=w, tint=V(.70, .58, .42))); q = np.array([(0, .034, 1.905, .020), (0, .034, 1.918, .018), (0, .034, 1.934, .011), (0, .034, 1.944, .003)]); out.append(tube(q, 8, 'straw', up=(0, 1, 0), w=w, caps=(False, True), tint=V(.70, .58, .42)))
    # inner head ring and chin cord
    q = np.stack([.090 * np.sin(a[::3]), .012 - .104 * np.cos(a[::3]), np.full(len(a[::3]), 1.758)], 1); q = np.vstack([q, q[:1]]); out.append(tube(np.c_[q, np.full(len(q), .007)], 5, CL, cloth(PURPLE, PURPLE * .5), w=w, isl='hatring')); 
    for s in (1, -1): out.append(tube(np.c_[spline([(s * .088, -.005, 1.752), (s * .087, -.018, 1.68), (s * .072, -.030, 1.590), (s * .035, -.052, 1.535), (0, -.066, 1.522)], 9), np.full(9, .0024)], 4, CL, PURPLE, up=(0, 1, 0), w=w, isl='chin'))
    return out


# ---------------------------------------------------------------- build
GROUPS = ('head', 'hair', 'kimono', 'haori', 'obi', 'hakama', 'shin', 'feet', 'scarf', 'arms', 'sode', 'gauntlet')
def gather(names=GROUPS):
    """parts of the named groups (used by the full build and by hero_try.py)"""
    global ARM; ARM = bpy.data.objects.get('samurai') or RIG.build('samurai'); out = []
    for n in names: t0 = time.time(); p = saya(ARM) if n == 'saya' else KNOT if n == 'topknot' else kasa() if n == 'hat' else katana() if n == 'katana' else globals()[n](); out += p; print(f'  {n:9s} {sum(len(q.T) for q in p):6d} tris  {time.time() - t0:.1f}s')
    return out
TRY = {'headonly': lambda: gather(['head', 'hair', 'topknot']), 'all': lambda: gather([*GROUPS, 'saya', 'topknot'])}


def paint_all(parts, size=2048):
    """atlas A: cloth, armour; atlas B: skin and hair"""
    A, B = [p for p in parts if p.mat == CL], [p for p in parts if p.mat in (SK, HA)]; M = {ST: H.material(ST, None, 'b9bec4', .42, .85)}
    if A: M[CL] = K.material(CL, K.atlas(A, size, 'hero_cloth'), alpha=True)
    if B: im = K.atlas(B, size, 'hero_skin'); M[SK] = K.material(SK, im); M[HA] = K.material(HA, im, alpha=True)
    return M


def finish(name, parts, arm, size=2048): M = paint_all(parts, size); H.bake_ao(parts, dist=.2, strength=.9); return H.assemble(name, parts, arm, M)


def build():
    t0 = time.time(); C.reset(); body = gather([*GROUPS, 'saya']); arm = ARM; TK, HT, KT = list(KNOT), kasa(), katana(); allp = body + KT + HT + TK; print('  total', sum(len(p.T) for p in allp), {k: sum(len(p.T) for p in g) for k, g in (('body', body), ('katana', KT), ('hat', HT), ('topknot', TK))})
    M = paint_all(allp); print(f'  painted {time.time() - t0:.1f}s')
    for g, k in ((body + TK, dict(dist=.22, strength=.95)), (HT, dict(dist=.25, strength=.75)), (KT, dict(dist=.05, strength=.6))): H.bake_ao(g, **k)
    print(f'  ao {time.time() - t0:.1f}s'); H.assemble('samurai_body', body, arm, M); H.assemble('topknot', TK, arm, M); H.assemble('hat', HT, arm, M); kat = H.assemble('katana', KT, None, M)
    for o in [o for o in bpy.data.objects if o.name.startswith('_')]: bpy.data.objects.remove(o)
    K.export(os.environ.get('OUT') or os.path.join(C.MODELS, 'samurai.glb'), [arm, kat]); print(f'  done {time.time() - t0:.1f}s')


if ARGS[0] == 'build' and __name__ == '__main__': build()
