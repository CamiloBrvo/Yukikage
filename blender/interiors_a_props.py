"""The memorable objects and trade tools of the eight homes of interiors_a.py. Origins on the floor (or at the hook), fronts to -y."""
from interiors_a_kit import *


# ------------------------------------------------------------------------------------------------ sake shop
def turtle(p, s=1., t=(1.05, .72, .42)):
    """carved wooden turtle, the sign of Kameya, hung by two ropes; belly towards -y"""
    x, y, z = p; [stick((x + k * .3 * s, y, z), (x + k * .3 * s, y, z - .32 * s), .009, STRAW, .9, 5) for k in (-1, 1)]
    with at((x, y, z - .62 * s), sc=s):
        with at((0, 0, 0), rx=90): lathe(WL, [(.001, -.05), (.3, -.05), (.36, -.03), (.36, .0), (.31, .06), (.2, .115), (.001, .14)], n=16, tint=np.array([np.multiply(t, k) for k in (.6, .6, .7, 1.1, .95, 1.05, 1.15)]), sm=50)
        q = np.linspace(0, 2 * math.pi, 7) + .52; f = lambda r, a: (r * math.cos(a), -(.142 - .6 * r * r) - .006, r * math.sin(a)); [beam(f(.13, a), f(.13, b), .016, .012, WL, up=(0, -1, 0), ch=0, tint=.35, segs=1) for a, b in zip(q, q[1:])]; [beam(f(.13, a), f(.3, a), .016, .012, WL, up=(0, -1, 0), ch=0, tint=.35, segs=1) for a in q[:-1]]
        for a, r, l in ((90, .085, .17), (28, .07, .13), (152, .07, .13), (-28, .06, .12), (-152, .06, .12)): c, n_ = math.cos(math.radians(a)), math.sin(math.radians(a)); sweep(WL, [(c * .3, 0, n_ * .3), (c * (.36 + l * .5), -.01, n_ * (.36 + l * .5)), (c * (.36 + l), -.01, n_ * (.36 + l))], ring(1, 8), scale=[r * .9, r, r * .45], tint=np.multiply(t, 1.1), sm=70)
        [ball((k * .04, -.07, .45), .014, PLAIN, .08, 5, 3) for k in (-1, 1)]; sweep(WL, [(0, 0, -.33), (0, 0, -.44)], ring(1, 6), scale=[.04, .004], tint=t)
def sugidama(p, r=.28, t=(.34, .5, .26), snow=False):
    """ball of cedar needles that says: new sake"""
    x, y, z = p; stick((x, y, z), (x, y, z - .2), .008, STRAW, .8, 4); c = A(x, y, z - .2 - r); n, k = (12, 7) if S.lod else (20, 11); g = rnd('sg', x, y); a = np.linspace(-1, 1, k) * 1.57; R = r * (1 + .05 * (g.random((k, n)) - .5)); th = np.arange(n) / n * 6.283; P = np.stack([c[0] + R * np.cos(a)[:, None] * np.cos(th), c[1] + R * np.cos(a)[:, None] * np.sin(th), c[2] + R * np.sin(a)[:, None]], -1); grid(STRAW, P, wrap=True, sm=20, tint=np.asarray(t) * (.65 + .6 * g.random((k, n)))[..., None]); snow and lathe('snow_cap', [(r * .8, r * .62), (r * .6, r * .92), (.001, r * 1.12)], c, n=8 if S.lod else 14, sm=80)
def keg(o, rz=0, r=.23, h=.44, mark='tsuki', t=(1.2, 1.1, .85), band=(.75, .14, .08)):
    """straw-wrapped keg with a painted front"""
    with at(o, rz):
        lathe(STRAW, [(r * .93, 0), (r, .04), (r * 1.02, h * .5), (r, h - .04), (r * .93, h), (.001, h)], n=14, sm=50, tint=t); [lathe(STRAW, [(r, z), (r * 1.05, z + .012), (r, z + .024)], n=14, tint=.6) for z in (.05, h - .08)]; q = np.linspace(-.75, .75, 6); f = lambda z, k=1.03: np.stack([r * k * np.sin(q), -r * k * np.cos(q), np.full(6, z)], 1); grid(PLAIN, np.stack([f(h * .24), f(h * .76)]), sm=80, tint=(1.03, .99, .9)); grid(PLAIN, np.stack([f(h * .24, 1.036), f(h * .31, 1.036)]), sm=80, tint=band); k = r * 1.04; S.lod or kanji(mark, 0, 0, 0, r * .4, .2, .13, lambda u, v: A(k * math.sin(u * .4), -k * math.cos(u * .4) - .005, h * .53 + v * r * .4))
        cbox(-r * .85, r * .85, -r * .85, r * .85, 0, h)
def cradle(o, rz=0, i=1):
    """rocking basket with a red quilted cover"""
    with at(o, rz):
        for y in (-.32, .32): sweep(WL, [(x, y, .05 + .5 * x * x) for x in np.linspace(-.34, .34, 7)], [(-.018, -.022), (.018, -.022), (.018, .022), (-.018, .022)], tint=CEDAR)
        R = [np.c_[superring(.25 * k, .43 * k, 18, 3.4), np.full(18, z)] for z, k in ((.08, .8), (.22, .94), (.36, 1.03), (.385, 1.03), (.385, .95), (.25, .88))]; grid(STRAW, np.array(R), wrap=True, sm=40, tint=np.array([[np.multiply((1.05, .85, .55), k)] * 18 for k in (.8, 1, 1.1, .8, .8, .6)])); poly(PLAIN, [(*q, .27) for q in superring(.22, .38, 14, 3.4)], (1., .97, .9)); u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, .25, 6)); grid('fabric_red', np.stack([u * .24, v * .4, .3 + .1 * np.sqrt(np.clip(1 - u ** 4, 0, 1)) + .012 * np.sin(u * 9) * np.sin(v * 12)], -1), sm=80, tint=1.2); stick((-.1, .29, .32), (.1, .29, .32), .04, PLAIN, (.9, .85, .75), 7, caps=True)
        for q in (-1, 1): stick((q * .25, .4, .36), (q * .2, .4, .78), .012, WL, CEDAR, 5)
        stick((-.21, .4, .77), (.21, .4, .77), .012, WL, CEDAR, 5); [(stick((x, .4, .77), (x, .4, .66), .002, STRAW, 1, 3), ball((x, .4, .6), .028, PLAIN, c, 7, 4)) for x, c in ((-.1, (.95, .2, .12)), (0, (.95, .75, .25)), (.1, (.35, .5, .7)))]; cbox(-.27, .27, -.45, .45, 0, .4); anchor(f'anchor_bed_{i}', (0, 0, .3), use='cradle')
def soroban(o, rz=0):
    with at(o, rz): bx(-.16, .16, -.055, .055, 0, .008, WL, DARK); [bx(*q, 0, .022, WL, DARK) for q in ((-.16, .16, -.055, -.047), (-.16, .16, .047, .055), (-.16, -.152, -.055, .055), (.152, .16, -.055, .055))]; [bx(x - .008, x + .008, y - .005, y + .005, .009, .02, WL, CEDAR) for i, x in enumerate(np.linspace(-.13, .13, 9)) for y in (-.034 + .012 * (i % 2), -.018, .004, .03)]
def rackshelf(o, rz=0, w=2., h=1.5, d=.3, n=4, t=CEDAR, fill=None, back=True, seed=0):
    """open shelf; fill(level, x, z, rng) puts one thing and returns its width"""
    with at(o, rz):
        [bx(x - .018, x + .018, -d, 0, 0, h, WL, t) for x in ((-w / 2, 0, w / 2) if w > 1.7 else (-w / 2, w / 2))]; back and plane(WL, -w / 2, w / 2, 0, h, -.008, tint=np.multiply(t, .55), seg=2, rot=False); cbox(-w / 2, w / 2, -d, 0, 0, h); g = rnd('rs', seed)
        for l in range(n + 1): bx(-w / 2 - .02, w / 2 + .02, -d - .005, 0, h * l / n * .985 + .0, h * l / n * .985 + .024, WL, t)
        for l in range(n):
            x = -w / 2 + .09
            while fill and x < w / 2 - .09:
                with at((x, -d * .52, h * l / n * .985 + .025)): s = fill(l, x, h / n, g)
                x += s


# ------------------------------------------------------------------------------------------------ weaver and dyer
def loom(o, rz=0, cloth=(1.12, 1.1, 1.04), t=PINE):
    """tall-frame loom; the weaver sits at -y and looks to +y. 1.2 wide, 2.1 long, 1.6 high"""
    with at(o, rz):
        P = lambda x0, x1, y0, y1, z0, z1, k=1.: box(x0, x1, y0, y1, z0, z1, WL, ch=.01, tint=np.multiply(t, k), segs=1); a = .56
        for s in (-1, 1): x = s * a; [P(x - .04, x + .04, y - .04, y + .04, 0, h) for y, h in ((-.55, .82), (.12, 1.62), (1.25, 1.05))]; P(x - .03, x + .03, -.7, 1.4, .3, .39, .9); P(x - .03, x + .03, -.55, .14, .74, .82, .95); P(x - .03, x + .03, .1, 1.27, .97, 1.05, .95); beam((x, .12, 1.6), (x, 1.25, 1.05), .05, .06, WL, ch=0, tint=np.multiply(t, .9), segs=1)
        P(-a, a, .08, .16, 1.55, 1.63); P(-a, a, 1.2, 1.3, .3, .38, .8); P(-a - .1, a + .1, -.98, -.72, .3, .35, .95); [P(s * a - .03, s * a + .03, -.95, -.6, 0, .3, .8) for s in (-1, 1)]     # seat board
        stick((-a - .08, -.5, .78), (a + .08, -.5, .78), .055, WL, CEDAR, 8, caps=True); stick((-a - .1, 1.28, 1.0), (a + .1, 1.28, 1.0), .075, WL, CEDAR, 8, caps=True); stick((-a * .8, 1.28, 1.0), (a * .8, 1.28, 1.0), .11, PLAIN, cloth, 12, caps=True)
        w = .43; grid(PLAIN, np.array([[(-w, -.5, .836), (w, -.5, .836)], [(-w, -.08, .85), (w, -.08, .85)]])[::-1], tint=cloth, flip=False); grid(PLAIN, np.array([[(-w, -.5, .836), (w, -.5, .836)], [(-w, -.08, .85), (w, -.08, .85)]]), tint=np.multiply(cloth, .8)); stick((-w, -.5, .78), (w, -.5, .78), .062, PLAIN, cloth, 8)
        for i in range(27): x = -w + i * 2 * w / 26; beam((x, -.08, .85), (x * 1., 1.25, 1.08), .006, .003, PLAIN, ch=0, tint=cloth, caps=(0, 0), segs=1, sides='tb', ao=.3)
        for k, y in enumerate((.18, .3)): z = .9 + .05 * k; [stick((-w - .06, y, z + dz), (w + .06, y, z + dz), .009, WL, CEDAR, 5, caps=True) for dz in (-.13, .19)]; [beam((x, y, z - .13), (x, y, z + .19), .005, .003, PLAIN, up=(0, -1, 0), ch=0, tint=(.75, .7, .6), caps=(0, 0), segs=1) for x in np.linspace(-w, w, 15)]; [stick((s * .3, y, z + .19), (s * .3, .12, 1.55), .004, STRAW, .8, 4) for s in (-1, 1)]; stick((0, y, z - .13), (0, .05 + .12 * k, .1), .004, STRAW, .8, 4)
        P(-a + .02, a - .02, -.1, -.05, .76, .82, .8); P(-a + .02, a - .02, -.1, -.05, .98, 1.03, .8); [stick((s * (a - .07), -.075, 1.0), (s * (a - .07), .1, 1.55), .012, WL, t, 5) for s in (-1, 1)]; [P(x - .04, x + .04, -.25, .35, .06, .1, .8) for x in (-.12, .12)]
        sweep(WL, [(-.12, -.28, .865), (0, -.28, .87), (.12, -.28, .865)], ring(1, 6), scale=[.004, .022, .004], tint=CEDAR); cbox(-a - .1, a + .1, .0, 1.35, 0, 1.3); cbox(-a - .1, a + .1, -.62, 0, 0, .85); anchor('anchor_work_1', (0, -.86, 0), 180, use='loom')
def vats(o, rz=0, n=3, w=2.4, d=.78, h=.42, t=(.66, .52, .42)):
    """indigo vats sunk in a clay bench; copper-blue foam. The dyer stands at -y"""
    with at(o, rz):
        R = lambda z, k: np.c_[superring(w / 2 * k, d / 2 * k, 28, 6.), np.full(28, z)]; grid(PLAIN, np.array([R(0, 1.02), R(h - .04, 1.), R(h, .97), R(h, .02)]), wrap=True, sm=40, tint=np.array([[np.multiply(t, k)] * 28 for k in (.7, 1, 1.05, 1)])); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h)
        for i in range(n):
            x = (i - (n - 1) / 2) * w / n; r = .29; lathe(PLAIN, [(r, h - .01), (r * 1.08, h + .04), (r * 1.08, h + .07), (r * .96, h + .07), (r * .93, h + .01)], (x, 0, 0), n=16, tint=(.45, .3, .24), sm=50)
            if i == n - 1: lathe(WL, [(r * 1.1, h + .07), (r * 1.1, h + .1), (.001, h + .1)], (x, 0, 0), n=14, tint=PINE, sm=20); bx(x - .2, x + .2, -.03, .03, h + .1, h + .14, WL, CEDAR); continue
            lathe(PLAIN, [(r * .95, h + .025), (r * .5, h + .028), (.001, h + .03)], (x, 0, 0), n=16, tint=np.array([(.05, .09, .24), (.07, .13, .34), (.1, .2, .45)])); [ball((x + .1 * math.cos(q), .1 * math.sin(q), h + .02), .035 - .004 * q, PLAIN, (.22, .32, .62), 6, 3, .5) for q in (0, 1.1, 2.3, 3.6)]
            for q in range(3): a = q * 2.1 + i; brush_drip(x + r * math.cos(a), r * math.sin(a), h)
        x = -(n - 1) / 2 * w / n; stick((x + .1, .05, h - .05), (x - .16, -.32, h + .85), .016, WL, PINE, 6, caps=True); drape(x + w / n - .2, x + w / n + .2, .22, h + .42, h + .03, (.75, .95, 1.5), INDIGO, 2, .012, nz=2); stick((x + w / n - .3, .24, h + .43), (x + w / n + .3, .24, h + .43), .013, WL, PINE, 5); [stick((x + w / n + s * .27, .24, h), (x + w / n + s * .27, .24, h + .45), .013, WL, PINE, 5) for s in (-1, 1)]
def brush_drip(x, y, h): lathe(PLAIN, [(.03, h + .003), (.001, h + .004)], (x * 1.05, y * 1.05, 0), n=6, tint=(.1, .16, .36))
def swag(p0, p1, w=.36, sag=.28, t=(1., 1.2, 1.6), m=INDIGO, bands=(), n=12, twist=0.):
    """a wet length of cloth thrown between two joists, seen from below. w is measured across, horizontally"""
    a, b = A(*p0), A(*p1); u = np.linspace(0, 1, n + 1); c = a + (b - a) * u[:, None] - Z * (sag * 4 * u * (1 - u))[:, None]; d = unit((b - a) * [1, 1, 0]); s = np.cross(Z, d); v = np.linspace(-.5, .5, 5); P = np.array([[c[i] + s * w * k + Z * (.02 * math.sin(k * 9 + i * .9) + twist * k * math.sin(u[i] * 3.14)) for k in v] for i in range(n + 1)]); uv = np.array([[(k * w, q * np.linalg.norm(b - a)) for k in v] for q in u]); tn = np.ones((n + 1, 5, 3)) * np.asarray(t, float) * (.85 + .15 * np.cos(v * 6))[None, :, None]
    for b0, b1, cc in bands: tn[(u >= b0) & (u <= b1)] = cc
    grid(m, P, uv, tint=tn, sm=80); m == PLAIN and grid(m, P - Z * .004, uv, tint=tn, sm=80, flip=True); [stick(q - s * (w * .5 + .06), q + s * (w * .5 + .06), .013, WL, (.8, .72, .45), 5, caps=True) for q in (a + Z * .0, b + Z * .0)]
def wheel(o, rz=0):
    """spinning wheel; the spinner sits at -y"""
    with at(o, rz):
        bx(-.5, .45, -.05, .05, .03, .07, WL, CEDAR); [bx(x - .04, x + .04, -.17, .17, 0, .04, WL, CEDAR) for x in (-.42, .36)]; [stick((.2, s * .05, .06), (.2, s * .05, .37), .015, WL, CEDAR, 5) for s in (-1, 1)]; q = np.linspace(0, 6.283, 17); sweep(WL, [(.2 + .27 * math.cos(a), 0, .36 + .27 * math.sin(a)) for a in q], [(-.02, -.006), (.02, -.006), (.02, .006), (-.02, .006)], tint=PINE, caps=False, sm=50)
        for a in q[:-1:2]: stick((.2, 0, .36), (.2 + .265 * math.cos(a), 0, .36 + .265 * math.sin(a)), .006, WL, CEDAR, 4)
        stick((.2, -.09, .36), (.2, .09, .36), .02, WL, DARK, 6, caps=True); bx(-.4, -.34, -.03, .03, .06, .24, WL, CEDAR); stick((-.37, -.14, .22), (-.37, .05, .22), .007, IRON, .9, 5); lathe(PLAIN, [(.001, 0), (.028, .04), (.02, .1), (.001, .12)], (-.37, 0, 0), n=2, tint=1) if False else sweep(PLAIN, [(-.37, -.12, .22), (-.37, -.07, .22), (-.37, -.01, .22)], ring(1, 7), scale=[.006, .035, .012], tint=(1.05, 1.02, .94), sm=70); [stick((-.37, s * .02, .22 + s * .012), (.2, s * .012, .36 + s * .262), .0025, PLAIN, .9, 3) for s in (-1, 1)]; cbox(-.45, .48, -.14, .14, 0, .5)
def skeins(o, rz=0, n=5, w=1.2, cols=((.12, .2, .5), (.25, .4, .75), (.55, .7, .9), (.9, .93, .95), (.75, .3, .35))):
    """twisted hanks on a peg rail"""
    with at(o, rz):
        bx(-w / 2, w / 2, -.02, 0, -.025, .025, WL, DARK)
        for i in range(n): x = -w / 2 + (i + .5) * w / n; c = cols[i % len(cols)]; stick((x, 0, 0), (x, -.09, .02), .01, WL, PINE, 5); [sweep(PLAIN, [(x + s * .02, -.055, .02), (x + s * .05, -.055, -.1), (x + s * .055, -.055, -.3), (x + s * .025, -.055, -.44), (x, -.055, -.47)], ring(1, 6), scale=[.022, .03, .032, .028, .015], tint=np.multiply(c, 1 + .12 * s), sm=70, caps=False) for s in (-1, 1)]; lathe(PLAIN, [(.03, -.06), (.042, -.045), (.03, -.03)], (x, -.055, -.06), n=6, tint=(.75, .15, .1))
def hoop(o, rz=0, tilt=60):
    """embroidery frame on a small stand, a plum branch half done"""
    with at(o, rz):
        [bx(x - .02, x + .02, -.14, .14, 0, .03, WL, CEDAR) for x in (-.36, .36)]; [stick((x, 0, 0), (x, 0, .36), .014, WL, CEDAR, 5) for x in (-.36, .36)]
        with at((0, 0, .36), rx=-(90 - tilt)): bx(-.4, .4, -.012, .012, -.2, -.165, WL, PINE); bx(-.4, .4, -.012, .012, .165, .2, WL, PINE); plane(PLAIN, -.36, .36, -.17, .17, -.006, tint=(1.1, 1.06, 1.), seg=2); plane(PLAIN, -.36, .36, -.17, .17, .006, back=True, tint=(1.1, 1.06, 1.), seg=2); brush([(-.3, -.12), (-.1, -.02), (.08, .02), (.24, .11)], [.02, .016, .012, .005], -.012, (.4, .26, .2)); [disc(PLAIN, x, z, .02, -.014, (.95, .35, .45), 6) for x, z in ((-.18, -.03), (-.05, .03), (.03, -.03), (.12, .07), (.2, .06), (-.24, -.06))]
        cbox(-.4, .4, -.14, .14, 0, .45)


# ------------------------------------------------------------------------------------------------ scholar
def armillary(o, s=1.):
    """brass sphere of the heavens on a carved foot"""
    G_ = (1.5, 1.08, .5); m = PLAIN; q = np.linspace(0, 6.283, 19)
    with at(o, sc=s):
        lathe(WD, [(.17, 0), (.17, .03), (.06, .07), (.045, .2), (.08, .26), (.001, .27)], n=10, tint=.9, sm=30); [sweep(WL, [(.27 * math.cos(a), .27 * math.sin(a), .56 - .3 * k) for k in (0, .5, 1)][::1] if False else [(.29 * math.cos(a), .29 * math.sin(a), .56), (.25 * math.cos(a), .25 * math.sin(a), .38), (.07 * math.cos(a), .07 * math.sin(a), .24)], ring(.012, 5), tint=DARK) for a in (.8, 2.37, 3.94, 5.5)]
        for rx, ry, r, w in ((0, 0, .29, .02), (90, 0, .27, .012), (90, 90, .27, .012), (23, 10, .255, .02), (-38, 24, .2, .012)):
            with at((0, 0, .56), 0, rx, ry): sweep('metal_gold', [(r * math.cos(a), r * math.sin(a), 0) for a in q], [(-.004, -w / 2), (.004, -w / 2), (.004, w / 2), (-.004, w / 2)], tint=1.3, caps=False, sm=50)
        with at((0, 0, .56), 0, 23): stick((0, 0, -.28), (0, 0, .28), .006, 'metal_gold', 1.2, 5)
        ball((0, 0, .515), .045, PLAIN, (.3, .5, .72), 9, 6); ball((.16, .1, .62), .016, PLAIN, G_, 6, 4); cbox(-.2, .2, -.2, .2, 0, .8)
def longdesk(o, rz=0, w=2.3, d=.32, h=.27, seats=4, t=CEDAR, seed=0, first=1, use='lesson', gap=.42):
    """school bench: one long low table, a sheet, brush and ink stone per pupil who sits at -y"""
    with at(o, rz):
        box(-w / 2, w / 2, -d / 2, d / 2, h - .035, h, WL, ch=.01, tint=t); [bx(x - .02, x + .02, -d / 2 + .03, d / 2 - .03, 0, h - .035, WL, np.multiply(t, .8)) for x in (-w / 2 + .1, 0, w / 2 - .1)]; cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h); g = rnd('ld', seed)
        for i in range(seats): x = -w / 2 + (i + .5) * w / seats; sheet((x, -.02, h), (g.random() - .5) * 14, .2, .25, i + seed, g.random() < .6); inkstone((x + .17, .03, h), 5) if (i + seed) % 2 else stick((x + .14, -.1, h + .008), (x + .17, .09, h + .008), .006, WL, PINE, 5, caps=True); zab((x + (g.random() - .5) * .08, -d / 2 - gap + .02, 0), (g.random() - .5) * 16, .42, [(.75, .95, .6), (1.6, 1.5, 1.1), (.9, 1.1, 1.4), (1.5, .8, .6)][(i + seed) % 4], INDIGO, .05); anchor(f'anchor_sit_{first + i}', (x, -d / 2 - gap, 0), 180, use=use)
def mapwall(o, rz=0, w=1.7, h=1.1):
    """painted map of the valley: lake, island, street, pagoda, peaks"""
    with at(o, rz):
        bx(-w / 2 - .03, w / 2 + .03, -.012, 0, 0, h, PLAIN, (.36, .42, .3)); plane(PLAIN, -w / 2, w / 2, .05, h - .05, -.015, tint=(1., .92, .74), seg=2); X = lambda u: -w / 2 + u * w; Y = lambda v: .05 + v * (h - .1); q = np.arange(18) / 18 * 6.283; r = 1 + .12 * np.sin(q * 3 + 1) + .07 * np.sin(q * 5); poly(PLAIN, [(X(.42) + .3 * k * math.cos(a), -.019, Y(.52) + .23 * k * math.sin(a)) for a, k in zip(q, r)], (.4, .62, .78), ao=0); disc(PLAIN, X(.43), Y(.54), .045, -.022, (.62, .66, .4), 8); brush([(X(.43), Y(.32)), (X(.43), Y(.5))], .012, -.023, (.75, .15, .1)); brush([(X(.43), Y(.31)), (X(.45), Y(.2)), (X(.42), Y(.05))], .025, -.02, (.72, .6, .42))
        for i in range(12): s = -1 if i % 2 else 1; x, z = X(.435) + s * .055, Y(.07 + .02 * i); poly(PLAIN, [(x - .018, -.02, z), (x + .018, -.02, z), (x, -.02, z + .022)], (.3, .26, .24), ao=0)
        for x, z, s in ((.1, .8, .14), (.24, .88, .18), (.7, .84, .2), (.86, .72, .15), (.92, .45, .12), (.08, .35, .12), (.8, .15, .12)): poly(PLAIN, [(X(x) - s * .7, -.019, Y(z) - s * .35), (X(x) + s * .7, -.019, Y(z) - s * .35), (X(x), -.019, Y(z) + s * .45)], (.45, .52, .5), ao=0); poly(PLAIN, [(X(x) - s * .2, -.021, Y(z) + s * .22), (X(x) + s * .2, -.021, Y(z) + s * .22), (X(x), -.021, Y(z) + s * .45)], 1.1, ao=0)
        writing(X(.84), X(.97), Y(.03), Y(.5), -.018, 1, 5, rows=4); disc(PLAIN, X(.1), Y(.1), .035, -.018, (.85, .15, .1), 4); [stick((-w / 2 - .06, -.012, z), (w / 2 + .06, -.012, z), .016, WD, .9, 6, caps=True) for z in (0, h)]
def spyglass(o, rz=0, tilt=28):
    with at(o, rz): [stick((.02 * math.cos(a), .02 * math.sin(a), .62), (.26 * math.cos(a), .26 * math.sin(a), 0), .012, WL, CEDAR, 5) for a in (.5, 2.6, 4.7)]; at_ = at((0, 0, .66), 0, tilt); at_.__enter__(); [stick((0, y0, 0), (0, y1, 0), r, 'metal_gold' if k % 2 else PLAIN, 1.3 if k % 2 else (.35, .16, .12), 9, caps=True) for k, (y0, y1, r) in enumerate(((.3, .02, .028), (.02, -.02, .033), (-.02, -.26, .034), (-.26, -.3, .042)))]; at_.__exit__(); cbox(-.15, .15, -.15, .15, 0, .7)


# ------------------------------------------------------------------------------------------------ family, toys, carpentry
def toycastle(o, rz=0, s=1.):
    """keep built from the carpenter's offcuts, three storeys, almost finished"""
    C_ = [(1.5, 1.2, .85), (1.1, .75, .5), (1.6, 1.4, 1.1), (.8, .55, .4)]
    with at(o, rz, sc=s):
        g = rnd('tc'); z = 0
        for j in range(2):
            for i in range(5): a = .1; x = -.25 + i * .1 + .03 * j; [bx(x, x + .092, y, y + .09, z, z + .058, WL, C_[(i + j * 2 + k) % 4]) for k, y in enumerate((-.24 + .02 * j, .15 - .02 * j))]
            z += .06
        for w, h in ((.2, .13), (.14, .12), (.09, .1)):
            bx(-w, w, -w * .82, w * .82, z, z + h, PLAIN, (1.05, 1.02, .95)); [bx(x - .012, x + .012, -w * .82 - .003, -w * .82, z + h * .3, z + h * .75, PLAIN, .2) for x in (-w * .5, 0, w * .5)]; z += h; e = w + .055; V = [(-e, -e * .85, z), (e, -e * .85, z), (e, e * .85, z), (-e, e * .85, z), (-w * .62, -w * .5, z + .06), (w * .62, -w * .5, z + .06), (w * .62, w * .5, z + .06), (-w * .62, w * .5, z + .06)]; add(WL, V, [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2)], sm=0, tint=(.42, .5, .62)); z += .055
        add(WL, [(-.1, -.06, z), (.1, -.06, z), (.1, .06, z), (-.1, .06, z), (-.08, 0, z + .06), (.08, 0, z + .06)], [(0, 1, 5), (0, 5, 4), (2, 3, 4), (2, 4, 5), (1, 2, 5), (3, 0, 4)], sm=0, tint=(.42, .5, .62)); [ball((x, 0, z + .055), .014, PLAIN, (1.5, 1.1, .4), 5, 4) for x in (-.075, .075)]; stick((.22, .1, .12), (.22, .1, .42), .004, WL, PINE, 4); poly(PLAIN, [(.22, .1, .3), (.32, .1, .33), (.22, .1, .41)], (.9, .2, .12), True); cbox(-.24, .24, -.22, .22, 0, z)
def blocks(o, n=7, seed=0): 
    g = rnd('bl', seed)
    with at(o): 
        for i in range(n): r = .12 + .3 * g.random(); a = g.random() * 6.28; at_ = at((r * math.cos(a), r * math.sin(a), 0), g.random() * 90); at_.__enter__(); bx(-.045, .045, -.03, .03, 0, .055, WL if i % 3 else PLAIN, [(1.5, 1.2, .85), (1.1, .75, .5), (.9, .25, .15), (.35, .5, .7), (.95, .75, .3)][i % 5]); at_.__exit__()
def toyhorse(o, rz=0, s=1., t=(.95, .22, .13)):
    """pull-along horse, painted"""
    with at(o, rz, sc=s):
        bx(-.075, .075, -.17, .17, .05, .075, WL, PINE); [lathe(WL, [(.001, -.012), (.045, -.012), (.045, .012), (.001, .012)], (0, 0, 0), n=2) if False else sweep(WL, [(x - .012, y, .045), (x + .012, y, .045)], ring(.045, 9), tint=(1.5, 1.2, .8)) for x in (-.09, .09) for y in (-.11, .11)]; [stick((x, y, .07), (x * .8, y * .9, .2), .017, PLAIN, t, 6) for x in (-.04, .04) for y in (-.1, .1)]; sweep(PLAIN, [(0, .15, .22), (0, .1, .235), (0, -.08, .235), (0, -.13, .25)], ring(1, 9), scale=[.03, .058, .058, .045], tint=t, sm=70); sweep(PLAIN, [(0, -.1, .24), (0, -.15, .33), (0, -.17, .38), (0, -.23, .35)], ring(1, 8), scale=[.045, .036, .036, .02], tint=t, sm=70); [bx(-.008, .008, y, y + .035, z, z + .05, PLAIN, .15) for y, z in ((-.1, .3), (-.12, .34), (-.14, .38), (-.07, .26))]; sweep(PLAIN, [(0, .15, .25), (0, .21, .2), (0, .21, .1)], ring(1, 5), scale=[.015, .02, .004], tint=.15); bx(-.062, .062, -.05, .05, .285, .3, PLAIN, (.95, .75, .25)); stick((0, -.17, .06), (.1, -.5, .008), .003, STRAW, .9, 4)
def top(o, r=.045, t=(.9, .2, .12), tilt=24, rz=0):
    with at(o, rz, tilt): lathe(PLAIN, [(.001, 0), (.012, .015), (r, .045), (r, .058), (r * .55, .062), (.007, .064), (.006, .1), (.001, .1)], n=10, tint=np.array([(1.3, 1., .6), (1.3, 1., .6), t, t, (1.1, 1.05, .9), (.3, .45, .7), (1.3, 1., .6), (1.3, 1., .6)]), sm=40)
def temari(o, r=.07, a=(.9, .25, .3), b=(.95, .8, .35)):
    k, n = 7, 12; q = np.linspace(-1, 1, k) * 1.57; th = np.arange(n) / n * 6.283; P = np.stack([o[0] + r * np.outer(np.cos(q), np.cos(th)), o[1] + r * np.outer(np.cos(q), np.sin(th)), o[2] + r + r * np.outer(np.sin(q), np.ones(n))], -1); tn = np.array([[a if (j // 2 + (abs(i - 3) > 1)) % 2 else b for j in range(n)] for i in range(k)], float); tn[3] = (1.05, 1.02, .95); grid(PLAIN, P, wrap=True, sm=80, tint=tn)
def daruma(o, r=.09, t=(.9, .14, .08), rz=0, eye2=True):
    with at(o, rz):
        lathe(PLAIN, [(r * .5, 0), (r * .92, r * .4), (r, r * .85), (r * .85, r * 1.45), (r * .4, r * 1.85), (.001, r * 1.92)], n=12, tint=t, sm=70); f = lambda u, v: A(r * 1.0 * math.sin(u), -r * 1.01 * math.cos(u) * math.sqrt(max(.1, 1 - ((v - .95) * .85) ** 2)), r * v); poly(PLAIN, [f(.62 * math.cos(a), 1.12 + .42 * math.sin(a)) - A(0, .003, 0) for a in np.arange(10) / 10 * 6.283], (1.1, .95, .78), ao=.2)
        for s in (-1, 1): poly(PLAIN, [f(s * .27 + .12 * math.cos(a), 1.2 + .12 * math.sin(a)) - A(0, .006, 0) for a in np.arange(7) / 7 * 6.283], 1.15, ao=0); (s < 0 or eye2) and poly(PLAIN, [f(s * .27 + .05 * math.cos(a), 1.2 + .055 * math.sin(a)) - A(0, .009, 0) for a in np.arange(6) / 6 * 6.283], .06, ao=0); beam(f(s * .1, 1.38) - A(0, .006, 0), f(s * .5, 1.44) - A(0, .006, 0), .02, .003, PLAIN, up=(0, -1, 0), ch=0, tint=.08); beam(f(s * .12, .9) - A(0, .006, 0), f(s * .4, .84) - A(0, .006, 0), .014, .003, PLAIN, up=(0, -1, 0), ch=0, tint=.08)
def kite(o, rz=0, s=1., kind='face', tail=True):
    """paper kite on a wall, centre at o"""
    with at(o, rz, sc=s):
        w, h = .42, .56; plane(PLAIN, -w, w, -h, h, -.012, tint=(1.08, 1.02, .9), seg=2); [stick((x, -.006, -h - .03), (x, -.006, h + .03), .007, WL, PINE, 4) for x in (-w, 0, w)]; [stick((-w - .03, -.006, z), (w + .03, -.006, z), .007, WL, PINE, 4) for z in (-h, h)]; B = lambda p, wd, t: brush(p, wd, -.018, t)
        if kind == 'face': plane(PLAIN, -w + .02, w - .02, .22, h - .02, -.014, tint=(.85, .14, .08), seg=2); B([(-.32, .12), (-.2, .2), (-.06, .1)], [.03, .09, .05], .1); B([(.06, .1), (.2, .2), (.32, .12)], [.05, .09, .03], .1); [disc(PLAIN, x, .0, .085, -.0165, 1.15, 12) for x in (-.19, .19)]; [disc(PLAIN, x, .0, .038, -.0195, .06, 8) for x in (-.17, .17)]; B([(0, .06), (-.05, -.13), (.05, -.13)], [.02, .03, .02], .2); B([(-.26, -.3), (-.12, -.22), (0, -.26), (.12, -.22), (.26, -.3)], [.02, .05, .04, .05, .02], .1); B([(-.2, -.36), (0, -.42), (.2, -.36)], [.03, .1, .03], (.85, .14, .08)); [B([(s_ * .36, -.12), (s_ * .3, -.42)], [.05, .08], (.25, .4, .62)) for s_ in (-1, 1)]
        else: disc(PLAIN, 0, .15, .26, -.0155, (.9, .2, .1), 18); [B([(-w, z), (-w * .4, z + .08), (w * .3, z - .03), (w, z + .06)], [.06, .09, .08, .05], c) for z, c in ((-.22, (.25, .42, .65)), (-.36, (.45, .62, .78)), (-.48, (.2, .3, .5)))]
        if tail: [drape(x - .035, x + .035, -.02, -h, -h - .5, (.95, .25, .15) if k else (.95, .75, .3), PLAIN, 1, .025, nz=4, seed=k) for k, x in enumerate((-.3, .3))]
def carpstream(p0, p1, r=.17, t=(.92, .28, .15), belly=(1.05, .98, .88)):
    """cloth carp swimming under the ceiling from p0 (mouth) to p1 (tail)"""
    a, b = A(*p0), A(*p1); n = 11; u = np.linspace(0, 1, n); d, L = unit(b - a), np.linalg.norm(b - a); s = np.cross(d, Z); c = a + (b - a) * u[:, None] + s * (.09 * np.sin(u * 7))[:, None] - Z * (.1 * np.sin(u * 4))[:, None]; rr = r * np.interp(u, [0, .08, .3, .7, .88, 1], [.72, .95, 1, .68, .42, .85]); m = 12; th = np.arange(m) / m * 6.283; fl = np.interp(u, [0, .8, 1], [1, .8, .25]); P = np.array([[c[i] + s * rr[i] * math.cos(q) * fl[i] + Z * rr[i] * 1.12 * math.sin(q) for q in th] for i in range(n)]); tn = np.array([[np.multiply(belly if math.sin(q) < -.35 else t, .8 if i % 2 and math.sin(q) > -.3 and i > 2 else 1.08) for q in th] for i in range(n)]); grid(PLAIN, P, wrap=True, sm=70, tint=tn); grid(PLAIN, P, wrap=True, sm=70, tint=tn * .5, flip=True)
    e = c[1] + d * .06; [(ball(e + s * k * r * .9 - Z * .04 + Z * .05, .05, PLAIN, 1.12, 8, 5), ball(e + s * k * r * 1.08 - Z * .0 + Z * .03, .028, PLAIN, .06, 6, 4)) for k in (-1, 1)]; [poly(PLAIN, [c[3] + s * k * r * .9, c[4] + s * k * r * 1.9 - Z * .16, c[5] + s * k * r * .9], t, True) for k in (-1, 1)]; stick(c[0] + Z * r * .8, A(p0[0], p0[1], p0[2] + r * 2.2), .004, STRAW, .8, 4); stick(c[-1] + Z * r * .9, A(*p1) + Z * r * 2.2, .004, STRAW, .8, 4)
def workbench(o, rz=0, w=1.8, d=.6, h=.72):
    """planing beam on trestles with plane, shavings, chisels, a half-made toy"""
    with at(o, rz):
        box(-w / 2, w / 2, -d / 2, d / 2, h - .07, h, WL, ch=.012, tint=(1.15, .92, .68)); [beam((x + s * .02, y, 0), (x, y * .8, h - .07), .06, .07, WL, ch=0, tint=CEDAR, segs=1) for x in (-w / 2 + .2, w / 2 - .2) for y, s in ((-d / 2 + .05, 1), (d / 2 - .05, -1))]; bx(-w / 2 + .1, w / 2 - .1, -d / 2 + .06, d / 2 - .06, .16, .19, WL, CEDAR); cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h); bx(-.6, .5, -.12, .02, h, h + .05, WL, (1.5, 1.25, .9))
        with at((.15, -.05, h + .05)): bx(-.13, .13, -.035, .035, 0, .05, WL, CEDAR); beam((.0, 0, .03), (.05, 0, .11), .05, .008, IRON, ch=0, tint=1.)
        for i in range(9): g = rnd('sh', i); x, y = -.6 + .15 * i, -.2 + .4 * g.random() * (i % 2); q = np.linspace(0, 5 + 2 * g.random(), 7); z0 = h if i % 3 else .0; yy = y if i % 3 else -d / 2 - .15 * g.random(); sweep(WL, [(x + .028 * (1 - .06 * a) * math.cos(a), yy + .012 * a, z0 + .03 + .028 * (1 - .06 * a) * math.sin(a)) for a in q], [(-.012, -.001), (.012, -.001), (.012, .001), (-.012, .001)], tint=(1.6, 1.35, 1.), caps=False)
        toyhorse((-.62, .12, h), 70, .7, (1.5, 1.2, .8)); [crate((x, 0, .19), 0, .42, .36, .2, CEDAR) for x in (-.45,)]; [stick((.3 + .06 * k, -.2, .21 + .05 * (k % 2)), (.34 + .06 * k, .2, .21 + .05 * (k % 2)), .024, WL, PINE, 5, caps=True) for k in range(5)]
def bathtub(o, r=.46, h=.62, water=True):
    """family bath of cedar with a step, a pail and a towel"""
    with at(o):
        cask((0, 0, 0), r, h, (1.35, 1.08, .78), None, False, 1, lid=False); water and lathe(PLAIN, [(r * .93, h * .865), (.001, h * .87)], n=16, tint=(.5, .7, .75)); drape(-.16, .16, -r - .02, h + .02, h - .3, (1.05, 1.02, .95), PLAIN, 1, .01, nz=2); brush([(-.16, h - .24), (.16, h - .24)], .03, -r - .045, (.25, .4, .7))
def laundry(p0, p1, items, sag=.08):
    """washing line; items: (kind, tint)"""
    a, b = A(*p0), A(*p1); stick(a, b, .016, WL, (.8, .72, .45), 5, caps=True); n = len(items); d = (b - a) / n; rz = math.degrees(math.atan2(d[1], d[0]))
    for i, (k, t) in enumerate(items):
        c = a + d * (i + .5)
        with at(c, rz):
            if k == 'cloth': drape(-.2, .2, 0, .01, -.55, t, PLAIN, 2, .02, seed=i, nz=3)
            elif k == 'coat': [plane(PLAIN, *q, .012 * s, back=s > 0, tint=np.multiply(t, u), seg=2) for s in (-1, 1) for q, u in (((-.16, .16, -.5, 0), 1.), ((-.3, -.16, -.2, 0), .9), ((.16, .3, -.2, 0), .9))]; brush([(-.05, 0), (.03, -.3), (.05, -.5)], .03, -.018, 1.05)
            else: [drape(x - .035, x + .035, 0, .0, -.22, t, PLAIN, 1, .008, nz=2, seed=i) for x in (-.07, .07)]


# ------------------------------------------------------------------------------------------------ candles and lanterns
def diprack(o, rz=0, rows=4, n=9, w=1.1, h=1.25):
    """frame with rods of hanging candles, forty to a rack"""
    with at(o, rz):
        [(bx(s * w / 2 - .025, s * w / 2 + .025, -.27, -.22, 0, h, WL, CEDAR), bx(s * w / 2 - .025, s * w / 2 + .025, .22, .27, 0, h, WL, CEDAR), bx(s * w / 2 - .03, s * w / 2 + .03, -.33, .33, h - .06, h, WL, CEDAR), bx(s * w / 2 - .02, s * w / 2 + .02, -.27, .27, .12, .17, WL, CEDAR)) for s in (-1, 1)]; bx(-w / 2, w / 2, -.28, .28, .17, .19, WL, PINE)
        for j in range(rows): y = -.24 + j * .48 / (rows - 1); stick((-w / 2 - .05, y, h + .015), (w / 2 + .05, y, h + .015), .012, WL, PINE, 5, caps=True); L = .22 + .03 * j; [(lathe(PLAIN, [(.001, -L), (.015 + .001 * j, -L + .015), (.011, -.03), (.001, -.02)], (x, y, h), n=6, tint=(1.12, 1.06, .9) if j else (.95, .24, .15), sm=60), beam((x, y, h), (x, y, h - .03), .005, .005, STRAW, ch=0, tint=.8, segs=1)) for x in np.linspace(-w / 2 + .09, w / 2 - .09, n)]
        cbox(-w / 2, w / 2, -.28, .28, 0, h)
def skeleton(o, r=.5, h=1.15, n=12, k=9, paper=.45):
    """the great festival lantern: bamboo ribs, half of them already covered with paper"""
    with at(o):
        f = lambda u: r * (.58 + .42 * math.sin(math.pi * (.1 + .8 * u)) ** .7); z = lambda u: .16 + u * h; [bx(-.3, .3, y - .03, y + .03, 0, .07, WL, CEDAR) for y in (-.2, .2)]; [lathe(WL, [(r * .6, zz), (r * .63, zz), (r * .63, zz + .07), (r * .56, zz + .07), (r * .56, zz)], n=16, tint=(.85, .2, .12), sm=30) for zz in (.08, .16 + h)]
        for j in range(k): u = (j + .5) / k; R = f(u); q = np.linspace(0, 6.283, 17); sweep(WL, [(R * math.cos(a), R * math.sin(a), z(u)) for a in q], ring(.007, 4), tint=(1.25, 1.1, .68), caps=False)
        for a in np.arange(n) / n * 6.283: sweep(WL, [(f(u) * .985 * math.cos(a), f(u) * .985 * math.sin(a), z(u)) for u in np.linspace(0, 1, 7)], ring(.005, 4), tint=(1.1, .95, .6), caps=False)
        a0 = np.linspace(-2.6, -2.6 + 6.283 * paper, 12); U = np.linspace(0, 1, 9); P = np.array([[(f(u) * 1.012 * math.cos(a), f(u) * 1.012 * math.sin(a), z(u)) for a in a0] for u in U]); tn = np.array([[(1.12, .3, .18) if .28 < u < .74 else PAPER for a in a0] for u in U], float); grid(PLAIN, P, sm=70, tint=PAPER, ao=.4); grid(PLAIN, P * [.985, .985, 1], sm=70, tint=np.multiply(PAPER, .8), flip=True, ao=.4)
        kk = f(.5) * 1.03; kanji('tsuki', 0, 0, 0, .3, .2, (.85, .12, .06), lambda uu, v: A(f(.5 + v * .26 / h) * 1.025 * math.sin(uu * .55 - .15), -f(.5 + v * .26 / h) * 1.025 * math.cos(uu * .55 - .15), z(.5) + v * .3)); cbox(-r * .8, r * .8, -r * .8, r * .8, 0, h)
def bamboo(o, rz=0, n=9, h=2.1, lean=8, t=(1.0, 1.05, .55)):
    """bundle of poles leaning in a corner"""
    g = rnd('bb', *o)
    with at(o, rz):
        for i in range(n): x, y = (g.random() - .5) * .28, (g.random() - .5) * .12; L = h * (.8 + .2 * g.random()); dy = math.tan(math.radians(lean)) * L; q = np.linspace(0, 1, 6); sweep(WL, [(x * (1 - .3 * u), y + dy * u, L * u) for u in q], ring(.02 + .006 * (i % 3), 6), tint=np.array([np.multiply(t, .8 + .35 * g.random())])[0], sm=60)
        lathe(STRAW, [(.17, .5), (.18, .53), (.17, .56)], (0, .06, 0), n=8, tint=.7)
def papers(p0, p1, n=4, w=.42, h=.62, t=PAPER, seed=0):
    """large sheets of washi drying on a rope"""
    a, b = A(*p0), A(*p1); stick(a, b, .006, STRAW, .9, 4); d = (b - a) / n; rz = math.degrees(math.atan2(d[1], d[0]))
    for i in range(n):
        with at(a + d * (i + .5), rz + (i % 2) * 3): drape(-w / 2, w / 2, 0, .0, -h * (.92 + .1 * (i % 2)), t if i % 3 != 1 else (.95, .3, .2), PLAIN, 1, .018, nz=3, seed=seed + i)


# ------------------------------------------------------------------------------------------------ farm on the shore
def smokerack(o, w=1.15, z=2.25, top=3.4, fish=True):
    """hidana: rack hung over the hearth where fish and boots dry in the smoke"""
    with at(o):
        [stick((s * w / 2 * .92, q * w / 2 * .92, z), (s * w / 2 * .92, q * w / 2 * .92, top), .012, STRAW, .85, 5) for s in (-1, 1) for q in (-1, 1)]; [bx(-w / 2, w / 2, y - .02, y + .02, z, z + .045, WL, DARK) for y in (-w / 2, w / 2)]; [bx(x - .02, x + .02, -w / 2, w / 2, z + .045, z + .085, WL, DARK) for x in np.linspace(-w / 2, w / 2, 7)]
        if fish: [brush_fish((x, y, z + .085), 80 + 9 * i, .12, (.6, .42, .28)) for i, (x, y) in enumerate(((-.38, -.2), (-.2, -.22), (-.02, -.18), (.16, -.2), (.35, -.22), (-.3, .22), (-.1, .2)))]; [sweep(PLAIN, [(x, -w / 2, z - .0), (x, -w / 2, z - .1), (x, -w / 2, z - .2)], ring(1, 6), scale=[.008, .026, .012], tint=(.62, .44, .3), sm=70) for x in (-.4, -.28, -.16)]
def duckboard(o, rz=0, w=1.7, h=.95, n=31):
    """old Tahei's count: thirty-one ducks painted on a long board, the last one red"""
    with at(o, rz):
        bx(-w / 2, w / 2, -.025, 0, 0, h, WL, (1.2, 1.02, .8)); bx(-w / 2 - .02, w / 2 + .02, -.03, 0, h, h + .035, WL, DARK); bx(-w / 2 - .02, w / 2 + .02, -.03, 0, -.035, 0, WL, DARK); c = 8; g = rnd('dk')
        for i in range(n):
            x, z = -w / 2 + (i % c + .5) * w / c + .02 * (g.random() - .5), h - (i // c + .5) * h / 4 - .01 + .02 * (g.random() - .5); s = .062; t = (.85, .14, .08) if i == n - 1 else [(.1, .1, .12), (.18, .3, .32), (.22, .16, .12)][i % 3]; brush([(x + s, z + .012), (x + s * .3, z - .012), (x - s * .5, z)], [.008, .05, .012], -.029, t); brush([(x + s * .75, z + .01), (x + s * .85, z + .045)], [.018, .026], -.0295, t); brush([(x + s * .95, z + .05), (x + s * 1.35, z + .045)], [.012, .004], -.03, (.9, .6, .15)); brush([(x + s * .2, z - .035), (x - s * .1, z - .05), (x + s * 1.1, z - .046)], .005, -.029, (.35, .5, .6))
def net(p0, p1, drop=.6, nx=12, nz=5, floats=True, t=(.75, .72, .6)):
    """fishing net gathered between two hooks, with cork floats"""
    a, b = A(*p0), A(*p1); u = np.linspace(0, 1, nx); top = a + (b - a) * u[:, None] - Z * (.35 * 4 * u * (1 - u))[:, None] * np.linalg.norm(b - a) * .3; d = unit(b - a); s = np.cross(d, Z); g = rnd('nt'); L = [top]
    for j in range(1, nz): L.append(top - Z * drop * (j / (nz - 1)) * (.8 + .3 * np.sin(u * 5 + 1))[:, None] + s * (.05 * np.sin(u * 11 + j))[:, None])
    for j in range(nz - 1):
        for i in range(nx - 1): (beam(L[j][i], L[j + 1][i + 1], .006, .004, STRAW, ch=0, tint=t, caps=(0, 0), segs=1, sides='tb'), beam(L[j][i + 1], L[j + 1][i], .006, .004, STRAW, ch=0, tint=t, caps=(0, 0), segs=1, sides='tb'))
    sweep(STRAW, top, ring(.012, 5), tint=.9); floats and [lathe(WL, [(.001, -.05), (.03, -.04), (.03, .04), (.001, .05)], top[i] - Z * .02, n=6, tint=(1.4, .75, .4), sm=60) for i in range(1, nx, 2)]
def scales(o, rz=0):
    """merchant's balance with a tray and brass weights"""
    with at(o, rz): bx(-.09, .09, -.07, .07, 0, .02, WL, DARK); stick((0, 0, .02), (0, 0, .4), .01, WL, DARK, 5); beam((-.22, 0, .39), (.22, 0, .37), .012, .014, 'metal_gold', ch=0, tint=1.2, segs=1); [([stick((x, 0, zz), (x + .06 * math.cos(q), .06 * math.sin(q), zz - .19), .0025, STRAW, .8, 3) for q in (0, 2.1, 4.2)], lathe('metal_gold', [(.02, zz - .205), (.075, zz - .19), (.07, zz - .185), (.001, zz - .2)], (x, 0, 0), n=10, tint=1.2)) for x, zz in ((-.21, .385), (.21, .365))]; ball((-.21, 0, .185), .035, PLAIN, (.9, .8, .55), 6, 4, .5); [cyl((.12 + .05 * i, -.1, 0), .017 - .003 * i, .04 - .008 * i, 'metal_gold', 1.2, 7) for i in range(3)]
def henhouse(o, rz=0, w=1.0, d=.5, h=.95, n=3, egg=True):
    """nest boxes with straw and a roost pole above"""
    with at(o, rz):
        [bx(-w / 2 + i * w / n - .012, -w / 2 + i * w / n + .012, -d / 2, d / 2, .12, .5, WL, CEDAR) for i in range(n + 1)]; bx(-w / 2, w / 2, -d / 2, d / 2, .12, .145, WL, CEDAR); bx(-w / 2 - .03, w / 2 + .03, -d / 2 - .03, d / 2 + .02, .5, .53, WL, PINE); bx(-w / 2, w / 2, d / 2 - .015, d / 2, .12, .5, WL, CEDAR); bx(-w / 2, w / 2, -d / 2, -d / 2 + .02, .12, .22, WL, PINE); [bx(x, x + .05, -d / 2 + .04, -d / 2 + .09, 0, .12, WL, CEDAR) for x in (-w / 2, w / 2 - .05)]; g = rnd('hn')
        for i in range(n): x = -w / 2 + (i + .5) * w / n; lathe(STRAW, [(.13, .145), (.15, .2), (.09, .19), (.001, .17)], (x, 0, 0), n=10, tint=(1.2, 1.05, .65), sm=30); [ball((x + .03 * k, .02 * k, .175), .024, PLAIN, (1.1, .95, .8), 6, 5, 1.15) for k in (range(-1, 2) if egg and i == 1 else ())]; [beam((x + .1 * math.cos(q * 1.3), -d / 2 + .02, .2), (x + .1 * math.cos(q * 1.3) + .06, -d / 2 - .06, .16 - .02 * q), .008, .004, STRAW, ch=0, tint=1.1, segs=1) for q in range(4)]
        stick((-w / 2 - .08, 0, h), (w / 2 + .08, 0, h), .02, WL, PINE, 6, caps=True); [stick((s * w / 2, 0, .5), (s * w / 2, 0, h), .016, WL, CEDAR, 5) for s in (-1, 1)]; cbox(-w / 2, w / 2, -d / 2, d / 2, 0, .53)
def snowshoes(o, rz=0): 
    with at(o, rz):
        for k in (-1, 1): q = np.arange(13) / 12 * 6.283; at_ = at((k * .14, -.03, -.2), 0, 0, k * 8); at_.__enter__(); sweep(WL, [(.11 * math.cos(a), 0, .19 * math.sin(a)) for a in q], ring(.011, 5), tint=PINE, caps=False); [stick((-.1, 0, z), (.1, 0, z), .006, STRAW, .8, 4) for z in (-.08, .0, .08)]; stick((-.04, -.004, -.18), (-.04, -.004, .18), .005, STRAW, .8, 4); stick((.04, -.004, -.18), (.04, -.004, .18), .005, STRAW, .8, 4); at_.__exit__()


# ------------------------------------------------------------------------------------------------ inn
def tanuki(o, rz=0, s=1.):
    """the badger of good inns: round belly, straw hat, flask and unpaid bills"""
    BR, BE = (.52, .34, .22), (1.05, .92, .7)
    with at(o, rz, sc=s):
        lathe(PLAIN, [(.27, 0), (.3, .05), (.33, .25), (.33, .45), (.25, .66), (.17, .76)], n=16, tint=np.array([np.multiply(BR, k) for k in (.7, .85, 1, 1.05, 1, .9)]), sm=75); P = [A(.27 * math.cos(a), -.335 - .035 * 0, .36 + .27 * math.sin(a)) for a in np.arange(14) / 14 * 6.283]; ball((0, -.115, .1), .265, PLAIN, BE, 14, 8, 1.02)
        ball((0, -.02, .7), .2, PLAIN, BR, 14, 7, .92); ball((0, -.14, .72), .115, PLAIN, BE, 10, 6, .8); ball((0, -.25, .8), .028, PLAIN, .08, 6, 4); [(ball((k * .085, -.17, .855), .045, PLAIN, (.16, .12, .1), 7, 5), ball((k * .085, -.205, .872), .024, PLAIN, 1.15, 6, 4), ball((k * .08, -.226, .882), .012, PLAIN, .05, 5, 3), ball((k * .15, .0, 1.0), .05, PLAIN, BR, 6, 4), sweep(PLAIN, [(k * .24, -.05, .58), (k * .34, -.15, .46), (k * .26, -.3, .42)], ring(1, 8), scale=[.07, .065, .05], tint=BR, sm=75), ball((k * .16, -.28, 0), .085, PLAIN, BR, 8, 5, .7)) for k in (-1, 1)]
        lathe(STRAW, [(.36, .99), (.2, 1.09), (.001, 1.17)], (0, .03, 0), n=16, tint=(1.05, .92, .6), sm=45); lathe(STRAW, [(.001, 1.15), (.2, 1.07), (.36, .985)], (0, .03, 0), n=16, tint=(.6, .5, .32), sm=45); beam((-.07, -.27, .72), (.07, -.27, .72), .014, .004, PLAIN, up=(0, -1, 0), ch=0, tint=.2)
        with at((.3, -.33, .24)): flask((0, 0, 0), .24, .06, (.92, .9, .82), (.7, .15, .1))
        with at((-.29, -.33, .3), 0, -8): bx(-.07, .07, -.012, .012, 0, .2, PLAIN, PAPER); writing(-.06, .06, .02, .18, -.016, 2, 4, rows=3)
        drape(-.14, .14, -.27, .66, .52, (.9, .14, .08), PLAIN, 1, .01, nz=1); cbox(-.3, .3, -.35, .3, 0, 1.1)
def shoeshelf(o, rz=0, w=1.4, n=4, rows=3, d=.3, h=.9):
    with at(o, rz):
        [bx(-w / 2 + i * w / n - .01, -w / 2 + i * w / n + .01, -d, 0, 0, h, WL, CEDAR) for i in range(n + 1)]; [bx(-w / 2 - .01, w / 2 + .01, -d - .005, 0, j * h / rows, j * h / rows + .02, WL, CEDAR) for j in range(rows + 1)]; plane(WL, -w / 2, w / 2, 0, h, -.006, tint=.6, seg=2); cbox(-w / 2, w / 2, -d, 0, 0, h)
        for i in range(n):
            for j in range(rows):
                k = (i * 3 + j * 5) % 7; c = (-w / 2 + (i + .5) * w / n, -d / 2 - .02, j * h / rows + .022)
                if k in (0, 3): geta(c, 0, [CEDAR, (.5, .35, .28)][k > 0], [(.8, .15, .1), (.25, .35, .6)][k > 0])
                elif k in (1, 5): boots((c[0], c[1] - .02, c[2]), 0, (1.05, .95, .7))
                elif k == 4: sandals(c)
                plane(PLAIN, c[0] - .025, c[0] + .025, c[2] + h / rows - .075, c[2] + h / rows - .035, -d - .008, tint=PAPER)
def swordrack(o, rz=0, n=2, h=.9, cols=((.12, .12, .14), (.5, .1, .08), (.2, .28, .2))):
    """wall rack where guests leave their blades"""
    with at(o, rz):
        [bx(x - .025, x + .025, -.03, 0, 0, h, WL, DARK) for x in (-.36, .36)]
        for i in range(n): z = .16 + i * (h - .2) / max(n - 1, 1); [bx(x - .02, x + .02, -.12, 0, z - .045, z - .015, WL, DARK) for x in (-.36, .36)]; q = np.linspace(-1, 1, 7); sweep(PLAIN, [(.05 + .42 * u, -.075, z + .012 + .03 * u * u) for u in q], [(.016 * math.cos(a), .026 * math.sin(a)) for a in np.arange(6) / 6 * 6.283], tint=cols[i % 3], sm=70); sweep(PLAIN, [(-.37 - .22 * u, -.075, z + .03 + .02 * u) for u in (0, .5, 1)], ring(.021, 6), tint=(.85, .8, .7) if i % 2 else (.15, .2, .3), sm=70); at_ = at((-.37, -.075, z + .03), 0, 0, 90); at_.__enter__(); lathe('metal_gold', [(.045, -.005), (.045, .005), (.001, .005)], n=9, tint=1.1); at_.__exit__()
def pot(o, r=.09, h=.13, t=(.4, .48, .45)): lathe(PLAIN, [(r * .6, 0), (r, h * .5), (r * .85, h), (r * .75, h), (r * .7, h * .75), (.001, h * .75)], o, n=10, tint=np.array([t, t, np.multiply(t, 1.4), t, np.multiply(t, .4), (.3, .22, .15)], float), sm=60)


# ------------------------------------------------------------------------------------------------ farm with a horse
def hay(o, r=.5, h=.45, seed=0, t=(1.15, 1., .55), stick_=True):
    with at(o):
        n, k = 16, 6; g = rnd('hy', seed); th = np.arange(n) / n * 6.283; q = np.linspace(0, 1, k); P = np.array([[(r * (1 - u ** 1.6 * .95) * math.cos(a) * (1 + .12 * g.random()), r * (1 - u ** 1.6 * .95) * math.sin(a) * (1 + .12 * g.random()), h * math.sin(u * 1.57) * (1 + .06 * g.random())) for a in th] for u in q]); grid(STRAW, P, wrap=True, sm=30, tint=np.asarray(t) * (.7 + .5 * g.random((k, n)))[..., None])
        for i in range(26 if stick_ else 0): a, u = g.random() * 6.283, g.random(); c = A(r * (1 - u ** 1.6 * .95) * math.cos(a), r * (1 - u ** 1.6 * .95) * math.sin(a), h * math.sin(u * 1.57)); d = unit(A(math.cos(a) + g.random() - .5, math.sin(a) + g.random() - .5, .9 * g.random() - .1)); beam(c, c + d * (.12 + .1 * g.random()), .012, .004, STRAW, ch=0, tint=np.multiply(t, .8 + .5 * g.random()), segs=1, caps=(0, 0))
def rail(p0, p1, posts=3, h=1.15, bars=(.55, 1.02), t=(1.05, .8, .58), r=.05, gate=None):
    """stall rail of round poles; keeps a man out as well"""
    a, b = A(*p0), A(*p1); d = b - a; [stick(a + d * u, a + d * u + Z * h, r * 1.15, WL, t, 7, caps=True) for u in np.linspace(0, 1, posts)]; [stick(a + Z * z - unit(d) * .06, b + Z * z + unit(d) * .06, r * .8, WL, np.multiply(t, 1.1), 7, caps=True) for z in bars]; [lathe(STRAW, [(r * 1.3, z - .04), (r * 1.4, z), (r * 1.3, z + .04)], a + d * u, n=7, tint=.8) for u in np.linspace(0, 1, posts) for z in bars]; rz = math.degrees(math.atan2(d[1], d[0])); L = np.linalg.norm(d); at_ = at(a, rz); at_.__enter__(); cbox(0, L, -.05, .05, 0, h); at_.__exit__()
def manger(o, rz=0, w=1.1):
    with at(o, rz): [bx(*q, WL, CEDAR) for q in ((-w / 2, w / 2, -.26, -.23, .5, .82), (-w / 2, w / 2, .2, .23, .5, .82), (-w / 2, -w / 2 + .03, -.26, .23, .5, .82), (w / 2 - .03, w / 2, -.26, .23, .5, .82), (-w / 2, w / 2, -.26, .23, .48, .51))]; [bx(x, x + .06, y, y + .06, 0, .5, WL, CEDAR) for x in (-w / 2, w / 2 - .06) for y in (-.26, .17)]; at_ = at((0, 0, .66)); at_.__enter__(); at2 = at((0, -.01, 0)); at2.__enter__(); [hay((x, 0, 0), .24, .26, k + 3, stick_=k == 0) for k, x in enumerate((-.26, .05, .3))]; at2.__exit__(); at_.__exit__(); cbox(-w / 2, w / 2, -.26, .23, 0, .85)
def saddle(o, rz=0, t=(.62, .12, .08)):
    """pack saddle on a trestle, red girth cloth, brass bells"""
    with at(o, rz):
        [beam((x + s * .22, 0, 0), (x, 0, .72), .05, .05, WL, ch=0, tint=CEDAR, segs=1) for x in (-.28, .28) for s in (0,)] ; [(beam((x, -.24, 0), (x, 0, .74), .05, .05, WL, ch=0, tint=CEDAR, segs=1), beam((x, .24, 0), (x, 0, .74), .05, .05, WL, ch=0, tint=CEDAR, segs=1)) for x in (-.3, .3)]; stick((-.42, 0, .74), (.42, 0, .74), .05, WL, CEDAR, 7, caps=True); u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 5)); f = lambda k, w, dz=0: np.stack([v * w, .34 * np.sin(u * 1.2) * k, .8 + dz + .0 - .34 * (1 - np.cos(u * 1.2)) * 1.1], -1); grid('fabric_red', f(1.05, .36), sm=80, tint=1.1, flip=True); grid('fabric_red', f(1.05, .36), sm=80, tint=.6); grid(STRAW, f(1.0, .3, .03), sm=80, tint=(1., .85, .55), flip=True)
        for x in (-.24, .24): sweep(WL, [(x, -.24, .7), (x, -.14, .9), (x, 0, 1.0), (x, .14, .9), (x, .24, .7)], [(-.025, -.03), (.025, -.03), (.025, .03), (-.025, .03)], tint=t, sm=50)
        [stick((-.26, y, .84), (.26, y, .84), .018, WL, DARK, 6) for y in (-.17, .17)]; [ball((-.2 + .1 * i, -.36, .56), .026, 'metal_gold', 1.2, 7, 5) for i in range(5)]; cbox(-.4, .4, -.32, .32, 0, .95)
def bridle(o, rz=0):
    with at(o, rz): stick((0, 0, 0), (0, -.09, .02), .014, WL, PINE, 5, caps=True); [sweep(PLAIN, [(k * .02, -.06, 0), (k * .13, -.06, -.2), (k * .12, -.06, -.42), (k * .04, -.06, -.55)], [(-.012, -.004), (.012, -.004), (.012, .004), (-.012, .004)], tint=(.42, .16, .1), sm=70) for k in (-1, 1)]; stick((-.13, -.06, -.26), (.13, -.06, -.26), .012, PLAIN, (.42, .16, .1), 5); [sweep('metal_gold', [(k * .12 + .035 * math.cos(a), -.06, -.44 + .035 * math.sin(a)) for a in np.linspace(0, 6.283, 9)], ring(.007, 4), tint=1.1, caps=False) for k in (-1, 1)]; sweep(STRAW, [(.03 + .1 * math.sin(a), -.07, -.65 + .1 * math.cos(a)) for a in np.linspace(0, 6.6, 12)], ring(.013, 5), tint=.9)
def millstone(o, rz=0, s=1.):
    """hand mill on a wide tub, flour around the stones"""
    ST = (.42, .45, .5)
    with at(o, rz, sc=s):
        [bx(*q, 0, .2, WL, CEDAR) for q in ((-.3, .3, -.24, -.18), (-.3, .3, .18, .24))]; lathe(WL, [(.46, .2), (.5, .36), (.47, .36), (.43, .25), (.001, .25)], n=18, tint=PINE, sm=30); lathe(PLAIN, [(.43, .27), (.3, .29), (.001, .29)], n=18, tint=(1.08, 1.02, .88)); lathe(PLAIN, [(.27, .26), (.27, .38), (.26, .395), (.26, .4), (.27, .415), (.27, .54), (.25, .56), (.21, .56), (.18, .53), (.001, .53)], n=18, tint=ST, sm=35); [beam((.05 * math.cos(a), .05 * math.sin(a), .5325), (.17 * math.cos(a), .17 * math.sin(a), .5325), .012, .004, PLAIN, ch=0, tint=.2, segs=1) for a in np.arange(8) * .785]; bx(.24, .36, -.03, .03, .44, .49, WL, CEDAR); stick((.32, 0, .48), (.32, 0, .72), .02, WL, PINE, 7, caps=True); lathe(PLAIN, [(.09, .53), (.05, .57), (.001, .58)], (-.06, .03, 0), n=8, tint=(.95, .75, .4)); cbox(-.42, .42, -.42, .42, 0, .56)
def grainchest(o, rz=0, w=1.15, d=.55, h=.72, open_=False, t=(1.05, .82, .6)):
    with at(o, rz):
        [bx(-w / 2, w / 2, -d / 2, d / 2, .06 + j * (h - .08) / 3, .055 + (j + 1) * (h - .08) / 3 - .006, WL, np.multiply(t, .9 + .1 * (j % 2))) for j in range(3)]; [bx(x - .035, x + .035, -d / 2 - .02, d / 2 + .02, 0, h, WL, np.multiply(t, .75)) for x in (-w / 2 + .06, w / 2 - .06)]; cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h + .03)
        if open_: poly(PLAIN, [(-w / 2 + .03, -d / 2 + .03, h - .01), (w / 2 - .03, -d / 2 + .03, h - .01), (w / 2 - .03, d / 2 - .03, h - .01), (-w / 2 + .03, d / 2 - .03, h - .01)], (.98, .86, .56)); masu((.2, -.05, h - .01), .07, 20); at_ = at((0, d / 2, h), 0, 72); at_.__enter__(); bx(-w / 2 - .02, w / 2 + .02, 0, d, 0, .03, WL, t); at_.__exit__()
        else: bx(-w / 2 - .03, w / 2 + .03, -d / 2 - .03, d / 2 + .02, h, h + .03, WL, t); bx(-.1, .1, -d / 2 - .045, -d / 2 - .03, h - .03, h + .02, IRON, .7)
def vegdoll(o, kind='daikon', rz=0):
    """Momo's family: a radish, a turnip, an aubergine with faces and scarves"""
    with at(o, rz):
        if kind == 'daikon': lathe(PLAIN, [(.02, 0), (.05, .04), (.052, .16), (.035, .24), (.001, .25)], n=9, tint=(1.1, 1.06, .96), sm=70); r, z = .053, .17; [beam((0, 0, .24), (s * .05, .01 * s, .35), .035, .006, STRAW, ch=0, tint=(.45, .72, .32), segs=1) for s in (-1, 0, 1)]
        elif kind == 'turnip': ball((0, 0, 0), .07, PLAIN, (.95, .45, .5), 9, 6, .85); r, z = .068, .075; [beam((0, 0, .11), (s * .05, .02, .2), .035, .006, STRAW, ch=0, tint=(.45, .72, .32), segs=1) for s in (-1, 0, 1)]
        else: lathe(PLAIN, [(.001, 0), (.055, .03), (.05, .09), (.03, .15), (.001, .165)], n=9, tint=(.26, .14, .32), sm=70); lathe(STRAW, [(.036, .135), (.02, .165), (.006, .2)], n=6, tint=(.35, .55, .28)); r, z = .052, .085
        [ball((k * .02, -r + .002, z), .007, PLAIN, .06 if kind != 'egg' else 1.1, 5, 3) for k in (-1, 1)]; brush([(-.015, z - .025), (0, z - .032), (.015, z - .025)], .005, -r - .003, (.8, .15, .1)); lathe(PLAIN, [(r * 1.02, z - .055), (r * 1.12, z - .045), (r * 1.0, z - .035)], n=9, tint=(.85, .15, .1) if kind != 'turnip' else (.25, .4, .7))
def fork(o, rz=0, lean=10, h=1.6):
    with at(o, rz), at((0, 0, 0), rx=-lean): stick((0, 0, .3), (0, 0, h), .016, WL, PINE, 6, caps=True); bx(-.12, .12, -.015, .015, .28, .32, WL, CEDAR); [stick((x, 0, .29), (x * 1.1, -.03, .0), .009, WL, CEDAR, 5) for x in (-.11, 0, .11)]
def shimenawa(p0, p1, r=.035, zig=4):
    """twisted straw rope with paper zigzags"""
    a, b = A(*p0), A(*p1); u = np.linspace(0, 1, 11); P = a + (b - a) * u[:, None] - Z * (.12 * 4 * u * (1 - u))[:, None]; [sweep(STRAW, P + np.array([[0, math.cos(k * 9 + s) * r * .45, math.sin(k * 9 + s) * r * .45] for k in u]), ring(1, 5), scale=r * (.35 + .55 * np.sin(u * 3.14)), tint=1.15, sm=70) for s in (0, 3.14)]
    for i in range(zig): c = a + (b - a) * (i + 1) / (zig + 1) - Z * (.06 + .1); [poly(PLAIN, [c + A(dx, -.03, -.055 * k), c + A(dx + .04, -.03, -.055 * k), c + A(dx + .05, -.03, -.055 * k + .055), c + A(dx + .01, -.03, -.055 * k + .055)], 1.12, True) for k, dx in ((0, 0), (1, .015), (2, 0))]


# ------------------------------------------------------------------------------------------------ large quiet pieces for the bare walls upstairs (fronts to -y, lower edge at z 0)
def banner(o, rz=0, w=.8, h=1.2, t=(.2, .32, .62), edge=(.95, .9, .8), draw=None):
    """hung cloth on two rods with one big painting"""
    with at(o, rz):
        [stick((-w / 2 - .06, -.03, z), (w / 2 + .06, -.03, z), .014, WD, .9, 6, caps=True) for z in (0, h)]; n = 7; X, ZZ = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(0, h, 5)); grid(PLAIN, np.stack([X, -.034 - .006 * np.sin(X * 9), ZZ], -1), sm=80, tint=np.asarray(t, float) * (.93 + .07 * np.sin(X * 9 + 1))[..., None], ao=.5)
        for z0, z1 in ((.03, .06), (h - .06, h - .03)): plane(PLAIN, -w / 2, w / 2, z0, z1, -.044, tint=edge, seg=2, ao=.5)
        draw and draw(-.05)
def starchart(o, rz=0, w=1.7, h=1.25):
    """the sky of the scholar: night-blue silk, circles of the heavens, constellations in gold, the moon"""
    def draw(y):
        g = rnd('star'); q = np.linspace(0, 2 * math.pi, 29); cx, cz = 0, h / 2; [brush(np.stack([cx + r * np.cos(q), cz + r * np.sin(q)], 1), .006, y - .001 * k, (.62, .68, .8)) for k, r in enumerate((.2, .36, .52))]; [brush([(cx + .2 * math.cos(a), cz + .2 * math.sin(a)), (cx + .52 * math.cos(a), cz + .52 * math.sin(a))], .004, y - .004, (.4, .47, .62)) for a in np.arange(12) * .5236]
        for a, P in ((.4, [(-.1, .0), (-.03, .02), (.03, -.01), (.09, .0), (.1, -.06), (.17, -.07), (.17, .01)]), (2.5, [(-.09, .05), (-.04, -.01), (.0, .05), (.05, -.02), (.1, .04)]), (4.4, [(-.08, -.05), (0, 0), (.07, .05), (.0, .07), (.0, -.08)])):
            P = [(cx + .36 * math.cos(a) + u, cz + .36 * math.sin(a) + v) for u, v in P]; brush(P, .005, y - .006, (1., .8, .4)); [disc(PLAIN, u, v, .013, y - .008, (1.15, .95, .55), 6) for u, v in P]
        for i in range(34): disc(PLAIN, (g.random() - .5) * w * .92, .1 + g.random() * (h - .2), .004 + .006 * g.random(), y - .007, (1., 1., .95), 5)
        disc(PLAIN, -w * .41, h * .8, .075, y - .008, (1.1, 1., .75), 14); disc(PLAIN, w * .41, h * .2, .07, y - .008, (.9, .3, .15), 14)
    banner(o, rz, w, h, (.09, .13, .3), (.85, .66, .3), draw)
def childart(o, rz=0, seed=0):
    """five drawings pinned in a row, not straight: house, cat, snowman, father with a saw, the lake"""
    K_ = (.16, .15, .17); RD, BL_, YL, GN = (.9, .25, .15), (.25, .42, .7), (.95, .72, .2), (.35, .55, .35)
    P = [lambda y: (poly(PLAIN, [(-.09, y, -.1), (.09, y, -.1), (.09, y, .0), (-.09, y, .0)], BL_, ao=0), poly(PLAIN, [(-.13, y, 0), (.13, y, 0), (0, y, .1)], RD, ao=0), disc(PLAIN, .1, .13, .025, y, YL, 8)),
         lambda y: (disc(PLAIN, 0, -.05, .075, y, YL, 10), disc(PLAIN, .02, .05, .05, y - .001, YL, 9), [poly(PLAIN, [(.02 + s * .045 - .02, y, .07), (.02 + s * .045 + .02, y, .07), (.02 + s * .05, y, .125)], YL, ao=0) for s in (-1, 1)], brush([(-.06, -.07), (-.13, -.02), (-.1, .07)], .018, y, YL), [disc(PLAIN, .02 + s * .018, .055, .007, y - .002, K_, 5) for s in (-1, 1)]),
         lambda y: (disc(PLAIN, 0, -.07, .07, y, (.62, .76, .9), 10), disc(PLAIN, 0, .04, .05, y - .001, (.62, .76, .9), 9), brush([(-.13, .02), (-.05, -.05)], .01, y, K_), brush([(.05, -.05), (.12, .03)], .01, y, K_), poly(PLAIN, [(0, y - .003, .05), (0, y - .003, .03), (.06, y - .003, .04)], RD, ao=0)),
         lambda y: (disc(PLAIN, 0, .09, .04, y, (.95, .75, .55), 9), brush([(0, .05), (0, -.05)], .07, y, YL), brush([(0, -.05), (-.05, -.15)], .02, y, K_), brush([(0, -.05), (.05, -.15)], .02, y, K_), brush([(.0, .02), (.12, .04)], .018, y, YL), brush([(.1, .0), (.13, .12)], .022, y, (.55, .58, .62))),
         lambda y: (poly(PLAIN, [(-.15, y, -.15), (.15, y, -.15), (.15, y, -.03), (-.15, y, -.03)], BL_, ao=0), poly(PLAIN, [(-.14, y - .001, -.03), (.02, y - .001, -.03), (-.06, y - .001, .1)], GN, ao=0), poly(PLAIN, [(-.02, y - .001, -.03), (.15, y - .001, -.03), (.07, y - .001, .06)], (.5, .62, .72), ao=0), disc(PLAIN, .1, .12, .025, y, RD, 8))]
    g = rnd('ca', seed)
    with at(o, rz):
        for i, f in enumerate(P):
            with at(((i - 2) * .47, 0, .1 * (g.random() - .5)), ry=(g.random() - .5) * 13): plane(PLAIN, -.18, .18, -.2, .2, -.008, tint=PAPER, seg=2, ao=.4); f(-.012); bx(-.012, .012, -.022, -.006, .16, .185, WL, PINE)
