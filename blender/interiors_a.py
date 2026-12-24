"""Eight lived-in homes and shops: in_ (furniture, upper rooms included) and fa_ (street dressing) of machiya_a 1-5 and minka_a 1-3 -> public/models/interiors_a.glb
blender -b --factory-startup -P blender/interiors_a.py [-- only=in_machiya_a_1,fa_minka_a_2 out=<folder>]      out: write the GLB there instead of public/models, for a test
Who lives where: docs/HOUSEHOLDS.md. Room plans: docs/INTERIORS.md. minka_a counts 1 square, 2 inn, 3 farm: the dojo is an asset of its own (docs/PASS2.md)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interiors_a_kit import *
from interiors_a_props import *
A_, UP, K_ = 'machiya_a', 'up', 'minka_a'; F0, FL, F2 = .20, .50, 3.62


def seat(i, x, y, z, rz, use, cushion=None, m=INDIGO, h=.06):
    cushion is not None and zab((x, y, z), rz + 6 * math.sin(i * 7), .5, cushion, m, h); anchor(f'anchor_sit_{i}', (x, y, z + (h * .8 if cushion is not None else 0)), rz, use=use)
def shelfbox(x, y, z, w, d, h, t):
    """open low shelf against the back wall"""
    [bx(a, a + .03, y - d, y, z, z + h, WL, t) for a in (x - w / 2, x - .015, x + w / 2 - .03)]; [bx(x - w / 2, x + w / 2, y - d, y, z + q, z + q + .03, WL, t) for q in (.04, h - .03)]; plane(WL, x - w / 2, x + w / 2, z, z + h, y - .01, tint=np.multiply(t, .5), seg=2); cbox(x - w / 2, x + w / 2, y - d, y, z, z + h)
def screenback(o, rz, n, w, h, fold, t):
    """paper on the back of a byobu(), a plain colour with a pale moon"""
    x, y = -n * w / 2 * math.cos(math.radians(fold)), 0.
    with at(o, rz):
        for i in range(n):
            f = fold * (1 if i % 2 else -1)
            with at((x, y, 0), rz=f): plane(PLAIN, .035, w - .035, .06, h - .04, .0145, back=True, tint=t, seg=.4)
            x += w * math.cos(math.radians(f)); y += w * math.sin(math.radians(f))
def spot(kind, i, x, y, z, rz, use): anchor(f'anchor_{kind}_{i}', (x, y, z), rz, use=use)


# ================================================================================================ machiya_a_1: Kameya, the turtle sake shop
def in_machiya_a_1():
    H = A_
    for w in 'lbr': skin(H, w, .52, 1.22, 'boards', (.62, .44, .34), u0=-1.4 if w in 'lr' else None, rail=.9)
    for w in 'lbr': skin(H, w, 1.25, 3.44, PLAIN, (.98, .68, .47), u0=-1.4 if w in 'lr' else None)
    skin(H, 'l', .22, 3.0, PLAIN, (.86, .6, .43), u1=-1.62); skin(H, 'f', .22, 3.0, PLAIN, (.86, .6, .43))
    # earth floor: casks of the house, the cat on the warm one
    cask((-2.6, -2.84, F0), .43, 1.08, mark='sake', rz=14); cask((-1.62, -2.92, F0), .4, 1.0, (1.1, .82, .58), mark='yama', rz=-6); cask((-.74, -2.98, F0), .33, .72, (1.35, 1.05, .75), rz=4); folded((-.74, -2.98, F0 + .72), 1, 12, .42, .4, cols=((1.7, .6, .45),)); anchor('anchor_cat', (-.74, -2.98, F0 + .77), 25)
    masus((-1.62, -2.98, F0 + 1.0), 3, 12); ladle((-1.38, -2.78, F0 + 1.05), 30, .3); [keg((x, y, F0 + z), rz) for x, y, z, rz in ((2.82, -2.98, 0, -70), (2.84, -2.48, 0, -95), (2.83, -2.74, .44, -84))]
    wagasa((2.9, -2.1, F0), -90, (.2, .3, .55)); spot('work', 3, 2.2, -2.75, F0, 90, 'crates')
    # the counter, its cups and the turtle above
    with at((-.62, -.42, FL)):
        box(-1.4, 1.34, -.26, .24, .5, .56, WL, ch=.014, tint=(.9, .58, .4)); planks(-1.36, 1.3, .0, .5, -.2, w=.2, t=.02, mat=WL, tint=(.7, .48, .36), ch=0); planks(-1.36, 1.3, 0, .5, .2, w=.4, t=.02, mat=WL, tint=.55, back=True, ch=0); [bx(x - .02, x + .02, -.2, .2, 0, .5, WL, (.6, .42, .32)) for x in (-1.36, 1.3)]; cbox(-1.4, 1.34, -.26, .24, 0, .56)
        for x, k in ((-1.1, 0), (-.98, 1), (-.4, 0), (.35, 1), (.48, 0), (.6, 1)): flask((x, .02 + .05 * k, .56), .16 + .02 * k, .034, band=[(.2, .32, .5), (.72, .16, .1)][k])
        tray2((-.7, -.05, .56), 4, .4, .26); [cupl((-.82 + .11 * i, -.09 + .07 * (i % 2), .574), [(.92, .9, .84), (.45, .55, .6)][i % 2]) for i in range(4)]; masu((.05, -.1, .56), .05, 20); masu((.17, -.02, .56), .05, -8); soroban((.92, .06, .56), 8); books((1.17, .02, .56), 2, 12, .16, .22, 4); lathe(PLAIN, [(.05, 0), (.075, .05), (.07, .12), (.055, .12), (.05, .1)], (-.12, .1, .56), n=9, tint=(.3, .42, .5)); [stick((-.12 + .015 * k, .1, .6), (-.12 + .04 * k, .1 + .02 * k, .8), .004, WL, PINE, 4) for k in (-1, 0, 1)]
    turtle((-.62, -.55, 3.28), 1.); spot('work', 1, -.35, .28, FL, 0, 'counter')
    [lantern((x, -1.55, 3.08), .17, .42, red=True, i=j, mark='tsuki', power=.55, radius=6) for j, x in ((1, -2.0), (2, .55))]; tags((-3.1, -2.55, 2.35), 90, 7, 1.4, .52, 1); shimenawa((-1.75, -1.62, 3.08), (.3, -1.62, 3.08))
    scroll2((-3.10, -.95, 3.0), 90, .56, 1.35, 'peak', (.62, .3, .22)); [fan((-3.11, y, z), 90, .24, c) for y, z, c in ((-.05, 2.42, (.95, .3, .18)), (.62, 2.72, (.2, .3, .5)))]
    # behind: warming hearth, guests around
    c = (-.95, 1.95); hearth((*c, FL), .72, .72, hook_z=2.78, pot='stew', lever='bar', frame=(.62, .42, .32)); [flask((c[0] + dx, c[1] + dy, FL + .1), .16, .034) for dx, dy in ((-.44, -.3), (.42, .34), (.45, .2))]
    for i, (dx, dy, r) in enumerate(((0, -.95, 180), (-.98, -.05, 90), (0, .95, 0), (.98, .05, -90))): seat(i + 1, c[0] + dx, c[1] + dy, FL, r, 'tea', [(1.6, .7, .55), (.9, 1.1, 1.5), (1.6, .7, .55), (2., 1.8, 1.3)][i])
    for i, (dx, dy, r) in enumerate(((-.72, -.7, 135), (.72, -.7, 225), (.7, .74, -45))): seat(i + 5, c[0] + dx, c[1] + dy, FL, r, 'meal')
    spot('cook', 1, c[0] - .15, c[1] + .86, FL, 0, 'hearth'); tray2((-1.9, 2.75, FL), 30, .34, .24, (.35, .3, .3)); [cupl((-1.95 + .1 * i, 2.74, FL + .015), (.45, .55, .6)) for i in range(2)]
    # right wall: the long shelf of bottles
    def goods(l, x, hh, g):
        k = g.integers(0, 5)
        if l == 2 or k == 0: [flask((.0 + .085 * i, .02 * (i % 2), 0), .18 + .02 * g.random(), .036, [(.92, .9, .84), (.5, .32, .22), (.4, .5, .5)][int(g.integers(0, 3))]) for i in range(2)]; return .19
        if k == 1: crock((.05, 0, 0), .095, .24, [(.45, .28, .2), (.3, .36, .4), (.7, .6, .45)][int(g.integers(0, 3))], (.92, .86, .7), 7); return .25
        if k == 2: masus((.06, -.03, 0), 2); return .27
        if k == 3: crock((.03, 0, 0), .075, .2, (.62, .62, .58), None, 7); return .2
        bowl((.03, 0, 0), .065, [(.75, .2, .14), (.3, .36, .42)][int(g.integers(0, 2))], 2); return .18
    rackshelf((3.08, 1.5, FL), -90, 3.0, 1.5, .28, 3, (.78, .5, .36), goods, seed=1); [sakekeg((2.9, y, FL + 1.52), .17, .3) for y in (.0, 2.72)]; [crate((2.8, y, FL), -90, .46, .4, .3, PINE, fill=lambda h: [flask((-.13 + .13 * i, -.08 + .16 * j, .04), .27, .045, (.42, .28, .2)) for i in range(3) for j in range(2)]) for y in (-.62, -1.12)]
    # back wall: washing-up bench, picture of the crane
    with at((-1.72, 3.36, FL)): box(-1., .78, -.2, .16, .42, .46, WL, ch=.01, tint=CEDAR); [bx(x, x + .05, -.18, .14, 0, .42, WL, CEDAR) for x in (-.96, .7)]; cbox(-1., .78, -.2, .16, 0, .46); folded((-.75, 0, .46), 4, 3, .3, .26, 2); tub((-.25, -.02, .46), .16, .16, water=True); [bowl((.1 + .16 * i, 0, .46), .07, [(.75, .2, .14), (.3, .36, .42), (.9, .88, .8)][i], 4 - i) for i in range(3)]; bskt((.5, -.05, 0), .2, .2, fill=None); crock((-.6, 0, 0), .15, .34, (.4, .3, .26))
    spot('work', 2, -2.05, 2.82, FL, 180, 'table'); scroll2((.12, 3.36, 2.5), 0, .52, 1.3, 'crane', (.62, .3, .22)); [hanging((-2.2 + .5 * i, 2.98, 3.27), 'garlic' if i % 2 else 'herbs', .45, i) for i in range(2)]
    [geta((1.0 + .28 * i, -1.72, .35), 4 * i - 3, [CEDAR, (.4, .3, .26)][i % 2], [(.8, .15, .1), (.2, .3, .5)][i % 2]) for i in range(1)]; boots((.45, -1.73, .35), 8)
    # upstairs: three beds, the cradle, a wedding coat, a speech that does not come
    u = F2; [skin(UP, w, 3.64, 4.4 if w != 'f' else 4.0, PLAIN, (.86, .56, .48), rail=.8) for w in 'lrbf']; goza(-.9, 2.3, .55, 3.0, u, (.95, .88, .7), rz=0)
    bed((.9, 2.05, u), 0, .82, 1.75, (1.9, .55, .45), i=2); bed((2.0, 2.05, u), 0, .84, 1.8, (.85, 1.05, 1.5), i=3); bed((2.1, -1.85, u), 0, .84, 1.8, (1.9, 1.75, 1.2), i=4); cradle((-.25, 2.2, u), 0, 1); seat(8, -.55, 1.35, u, 200, 'tea', (1.7, .7, .6)); lampstand((-.75, 2.75, u), 3, .62, .75, 5.5)

    with on(UP, 'r', .35, u, .05): tansu((0, -.42, 0), 0, 1.0, .42, .95, 4, (.72, .42, .32)); vase((-.25, -.2, .95), .22, .07, (.25, .35, .5), 3, 4, (1.05, .98, .95)); daruma((.22, -.2, .95), .09, eye2=False)
    robe((-1.3, -2.55, u), 180, (.13, .14, .17), (.5, .52, .5), 1.35, obi=(2., 1.95, 1.7)); desk((.55, -2.4, u), 178, .85, .4, .3); seat(9, .55, -1.8, u, 0, 'reading', (.9, 1.1, 1.5)); [(ball((.1 + .17 * i, -1.75 - .13 * (i % 3), u), .035, PLAIN, PAPER, 6, 4)) for i in (0, 3, 5, 6)]; andon((1.25, -2.7, u), 12, .24, .55, 4, .6); scroll2((2.95 + .15, -.55, 5.35), -90, .46, 1.25, 'pine', (.3, .36, .5)); lantern((.6, .15, 6.3), .17, .38, i=5, cord=.12, power=1.25, radius=9); nagamochi((-2.7, -1.3, u), 90, 1.0, .46, .46, (.8, .5, .38))
    banner((3.1, 1.75, u + .82), -90, 1.0, 1.1, (.17, .27, .5), (.92, .88, .78), lambda y: turtle_ink(0, .53, .27, y)); [fan((-1.9, 3.21, z), 0, r, c) for z, r, c in ((5.05, .3, (.95, .3, .18)),)]; shelfbox(-2.35, 3.22, u, 1.2, .3, .62, (.74, .46, .34)); folded((-2.65, 3.06, u + .62), 5, 4, .32, .26, 8); bowl((-2.2, 3.05, u + .62), .06, (.75, .2, .14), 2); temari((-1.95, 3.06, u + .62), .06)


# ================================================================================================ machiya_a_2: Orimoto, the loom and the blue vat
BL = [(.07, .13, .34), (.16, .3, .62), (.42, .6, .85), (.92, .96, 1.02)]        # four baths of indigo, on plain cloth
def in_machiya_a_2():
    H = A_; [skin(H, w, .22, 3.05, PLAIN, (.44, .6, .86), u1=-1.62 if w == 'l' else None) for w in 'lf']; [skin(H, w, 1.0, 3.44, PLAIN, (.7, .84, 1.06), u0=-1.4 if w in 'lr' else None) for w in 'lbr']; [skin(H, w, .52, .97, INDIGO, (.85, 1.0, 1.4), u0=-1.4 if w in 'lr' else None, rail=.9) for w in 'lbr']
    vats((-1.65, -2.92, F0), 0, 3); spot('work', 2, -2.1, -2.12, F0, 0, 'vat'); tub((-.05, -2.7, F0), .24, .34); [stick((.05 + .03 * i, -2.72, F0 + .1), (.12 + .05 * i, -2.95, F0 + 1.15), .014, WL, PINE, 5, caps=True) for i in range(2)]; tub((-.5, -2.25, F0), .19, .24); lantern((-.55, -1.3, 3.08), .16, .34, i=1, power=.36, cord=.36)
    # wet cloth thrown over the joists: deep blue to white
    for i, (x, t, fl) in enumerate(((-2.75, BL[0], BL[1]), (-2.2, BL[1], BL[3]), (-1.62, BL[2], BL[2]))): drape(x - .22, x + .22, -2.98, 3.02, 1.72 + .12 * i, t, PLAIN, 2, .03, fade=fl, seed=i, back=.5)
    stick((-3.1, -2.98, 3.03), (-1.2, -2.98, 3.03), .02, WL, (.8, .72, .45), 6, caps=True); [stick((x, -2.98, 3.03), (x, -2.98, 3.3), .006, STRAW, .8, 4) for x in (-2.95, -1.3)]
    for i, (y, t, b) in enumerate(((.35, BL[1], ((.3, .34, BL[3]), (.66, .7, BL[3]))), (1.05, BL[0], ()), (1.8, BL[2], ((.46, .54, BL[0]),)), (2.6, BL[1], ((.2, .24, BL[3]), (.4, .44, BL[3]), (.6, .64, BL[3]), (.8, .84, BL[3]))))): swag((-2.0 + .15 * (i % 2), y, 3.26), (.75, y, 3.26), .38, .36 + .05 * (i % 2), t, PLAIN, b)
    loom((-.42, .62, FL), 180); zab((-.42, 1.4, FL + .35), 0, .4, (1.6, .7, .7), INDIGO, .04)
    wavecloth((-3.115, -.62, 3.1), 90, 1.35, 1.2)
    # Haru's wheel, the bolts, the robin
    wheel((2.72, -.72, FL), -90); seat(1, 2.3, -.75, FL, 90, 'tea', None); bskt((2.78, -1.3, FL), .17, .2, fill=(1.08, 1.05, .98)); cubby((3.09, .95, FL), -90, 5, 4, 1.7, 1.5, .34, (.85, .62, .46), 3, 'cloth'); folded((2.9, .5, FL + 1.51), 4, -90, .34, .26, 1); bskt((2.9, 1.25, FL + 1.51), .17, .18, fill=(.3, .45, .8)); skeins((3.1, -.65, 2.35), -90, 5, 1.1)
    stick((-1.62, -.35, 2.7), (-1.62, -.35, 3.28), .006, STRAW, .8, 4); birdcage((-1.62, -.35, 2.72)); spot('pet', 1, -1.5, -.95, FL, 180, 'birdcage')
    # hearth in the back corner
    c = (-1.95, 2.72); hearth((*c, FL), .6, .6, pot='kettle', frame=(.8, .6, .46)); spot('cook', 1, c[0] + .55, c[1] - .52, FL, 225, 'hearth')
    for i, (dx, dy, r, u_, q) in enumerate(((0, -.82, 180, 'meal', (.8, 1., 1.5)), (.86, .1, -90, 'meal', (2., 2.1, 2.1)), (-.84, .0, 90, 'meal', (.8, 1., 1.5)), (.55, .62, -45, 'meal', (1.4, 1.7, 2.2)), (-.6, -.6, 135, 'tea', None), (.72, -.5, 235, 'tea', None))): seat(i + 2, c[0] + dx, c[1] + dy, FL, r, u_, q)
    altar((3.08, 2.72, FL), -90, .78, .56, .3, stand=.72, apos=(0, -.98, 0)); lampstand((2.75, 1.98, FL), 2, .7, .7, 6); bowl((2.72, 2.42, FL + .72), .06, (.9, .7, .35)); scroll2((.2, 3.36, 2.55), 0, .5, 1.45, 'iris', (.3, .42, .62)); jar((-2.95, 3.3, FL), .15, .42, (.3, .35, .42))
    # upstairs: the wedding cloth
    u = F2; [skin(UP, w, 3.64, 4.02 if w == 'f' else 4.62, PLAIN, (.5, .6, .74), rail=.8) for w in 'lrbf']; tatami(-1.35, 2.95, -2.6, -.75, u + .04)
    robe((-.1, -2.62, u + .04), 180, (.42, .085, .075), (.6, .3, .2), 1.45, w=1.45, obi=(.75, .95, 1.5), art='crane'); hoop((.95, -1.65, u + .04), 180, 55); seat(8, .95, -1.05, u + .04, 0, 'work', (1.7, .75, .8)); andon((1.75, -2.2, u + .04), 20, .26, .58, 3, .8); bolts((1.95, -1.3, u + .04), 5, .5, .05, 20, 9, [(2.2, 2.2, 2.1), (2.1, 1., 1.), (.8, 1., 1.5)]); bskt((2.55, -2.2, u + .04), .19, .17, fill=(.85, .35, .4)); swag((-.6, -1.9, 6.1), (-.6, .9, 5.95), .7, .42, (1.12, 1.1, 1.05), PLAIN)
    for i, (x, t) in enumerate(((-.75, (.7, .9, 1.4)), (.3, (1.1, 1.5, 1.9)), (1.35, (1.9, 1.1, 1.2)), (2.4, (.6, .75, 1.2)))): bed((x, 1.95, u), 0, .82, 1.75, t, i=i + 1)
    with on(UP, 'r', .2, u, .05): grainchest((0, -.3, 0), 0, 1.2, .5, .5, t=(.7, .5, .4)); folded((-.3, -.3, .53), 4, 2, .4, .3, 5); folded((.25, -.3, .53), 2, -6, .4, .3, 1)
    lantern((-.2, .3, 6.3), .17, .36, i=5, cord=.12, power=1.25, radius=9); scroll2((2.98, -1.6, 5.35), -90, .5, 1.1, 'words', (.4, .5, .7)); scroll2((2.05, 3.21, 5.42), 0, .46, 1.0, 'crane', (.62, .3, .34)); skeins((3.1, .25, 5.3), -90, 5, 1.0)
    stick((3.07, 1.05, 5.42), (3.07, 2.95, 5.42), .016, WL, (.8, .72, .45), 6, caps=True)
    with at((3.07, 2.0, 0), -90): [drape(x - .2, x + .2, 0, 5.42, z, t, PLAIN, 1, .012, seed=i, nz=2, bands=b) for i, (x, z, t, b) in enumerate(((-.66, 4.4, BL[0], ((.12, .2, BL[3]), (.26, .29, BL[3]))), (-.2, 4.25, (.82, .42, .48), ((.3, .42, (1.05, .98, .95)), (.55, .67, (1.05, .98, .95)), (.8, .92, (1.05, .98, .95)))), (.26, 4.4, BL[2], ((.1, .5, BL[1]),)), (.7, 4.32, (.98, .95, .88), ((.15, .18, BL[0]), (.22, .32, BL[0]), (.36, .39, BL[0])))))]


# ================================================================================================ machiya_a_3: the house of ten thousand pages
def in_machiya_a_3():
    H = A_; [skin(H, w, .52, 3.44, PLAIN, (.44, .56, .36), u0=-1.4 if w in 'lr' else None) for w in 'lbr']; [skin(H, w, .22, 3.05, PLAIN, (.62, .68, .48), u1=-1.62 if w == 'l' else None) for w in 'lf']; goza(-2.1, .85, -.62, 2.3, FL, (.85, .9, .7), .5)
    # doma: small stove, crates of books just delivered
    stove((-2.35, -2.98, F0), 180, 1, .85, .7, .6, (.62, .6, .54), ('kettle',), lamp=6); [crate((x, y, F0), r, .56, .42, .34, CEDAR, fill=lambda h: [books((dx, 0, .04), 8, 3, .2, .3, int(dx * 9) + 5) for dx in (-.13, .13)]) for x, y, r in ((-1.2, -3.05, 4),)]; crate((-.5, -3.0, F0), -8, .54, .42, .34, PINE, True); books((-.5, -3.0, F0 + .36), 6, 10, .22, .3, 8); books((-.62, -2.55, F0), 9, 40, .22, .3, 2); broomw((2.95, -2.95, F0), -110); strawhat((3.08, -2.35, 1.75), -90)
    # the class room
    longdesk((-.62, .42, FL), 0, 2.5, .32, .26, 3, first=1, seed=1); longdesk((-.62, 1.62, FL), 0, 2.5, .32, .26, 4, first=4, seed=2, gap=.36)
    box(-1.3, .1, 2.42, 2.84, FL + .27, FL + .31, WL, ch=.012, tint=(.6, .38, .3)); [bx(x, x + .04, 2.45, 2.81, FL, FL + .27, WL, (.5, .32, .26)) for x in (-1.24, 0)]; cbox(-1.3, .1, 2.42, 2.84, FL, FL + .31); Zd = FL + .31; openbook((-.62, 2.58, Zd), 180); brushes((-1.12, 2.68, Zd), 20, 6); inkstone((-.25, 2.6, Zd), 170); books((-.02, 2.66, Zd), 5, 12, .18, .25, 3); rolls((-.92, 2.62, Zd), 3, .3, .02, 65, 1); lathe(PLAIN, [(.03, 0), (.038, .05), (.032, .055), (.001, .02)], (-.36, 2.76, Zd), n=8, tint=(.55, .62, .5)); zab((-.62, 3.12, FL), 0, .56, (.7, .9, .55)); spot('work', 1, -.62, 3.1, FL + .06, 0, 'desk')
    lampstand((.42, 2.95, FL), 1, .72, .6, 7)
    # pigeonholes over the whole right wall; books wherever a book can stand
    cubby((3.09, .98, FL), -90, 7, 5, 3.1, 1.6, .33, (.74, .56, .4), 1); [books((2.95, y, FL + 1.62), n, -90 + r, .2, .27, n) for y, n, r in ((-.3, 4, 5), (.02, 6, -8), (2.2, 5, 12))]; cubby((3.09, 3.02, FL), -90, 2, 5, .8, 1.6, .33, (.74, .56, .4), 7)
    armillary((-2.62, 2.95, FL + .42), 1.05); bx(-2.98, -2.26, 2.62, 3.28, FL, FL + .42, WL, (.6, .42, .34), col=True); books((-2.15, 3.3, FL), 11, 8, .22, .3, 6); z = books((-1.72, 3.32, FL), 8, -12, .24, .3, 9); anchor('anchor_cat', (-1.72, 3.3, z), 20); books((-1.4, 3.36, FL), 5, 30, .2, .28, 12); books((.62, 3.2, FL), 7, 14, .22, .3, 13); rolls((-2.85, 2.35, FL), 9, .5, .03, 82, 4)
    hungsheets((-2.2, 1.95, 3.2), (.95, 1.95, 3.2), 6, 1, .28, .38); hungsheets((-2.2, .1, 3.22), (.95, .1, 3.22), 5, 4, .28, .38); scroll2((.12, 3.36, 2.55), 0, .54, 1.5, 'letters', (.42, .5, .34))
    for y, z, h_, a_ in ((-1.05, 3.05, 1.5, 'words'), (-.45, 3.05, 1.3, 'words'), (.2, 3.08, .95, 'pine')): scroll2((-3.10, y, z), 90, .44, h_, a_, (.42, .5, .34) if a_ == 'pine' else (.75, .68, .5))
    hibachi((-1.98, 1.02, FL), .21, .26, (.42, .5, .42)); anchor('anchor_lamp_7', (-1.98, 1.02, FL + .45), radius=4, power=.4); lantern((-.62, -1.55, 3.08), .15, .34, i=2, power=.5)
    [sandals((-1.2 + .3 * i, -1.72, .35), 5 * (i % 3) - 4) for i in range(6)]
    # upstairs: map of the valley, the stars, two beds
    u = F2; [skin(UP, w, 3.64, 4.02 if w == 'f' else 5.55, PLAIN, (.6, .66, .48)) for w in 'lrbf']; goza(-1.5, 1.4, -1.6, .75, u, (.9, 1., .75), .45); mapwall((3.02, -1.55, 4.05), -90, 1.95, 1.25); spyglass((-1.75, -2.55, u), 160, 26); low_table((-.1, -.45, u), 4, 1.1, .7, .3, (.72, .42, .32)); openbook((-.35, -.5, u + .3), 4); [cupl((.2 + .1 * i, -.35, u + .3), (.55, .62, .5), .034, .05) for i in range(2)]; mandarins((.3, -.6, u + .3), .1); seat(8, -.1, -1.1, u, 180, 'meal', (.7, .9, .55)); seat(9, -.1, .2, u, 0, 'meal', (1.7, 1.6, 1.2)); goban((1.35, -.35, u), 8)
    zab((.95, -2.45, u), 0, .56, (1.6, .7, .55)); seat(10, .95, -2.45, u, 180, 'reading'); books((1.45, -2.5, u), 6, 20, .22, .3, 21); books((.45, -2.7, u), 4, -20, .22, .3, 22); andon((1.85, -2.75, u), 10, .26, .6, 3, .8); bed((.9, 2.05, u), 0, .84, 1.8, (.62, .72, .5), i=1); bed((2.15, 2.05, u), 0, .74, 1.5, (1.8, .75, .55), i=2); lampstand((1.55, 2.85, u), 4, .5, .5, 5)
    with on(UP, 'b', -1.75, u, .05): cubby((0, 0, 0), 0, 3, 4, 1.2, 1.35, .3, (.74, .56, .4), 5)
    starchart((3.09, .95, u + .75), -90, 1.75, 1.15); scroll2((1.95, 3.21, 5.45), 0, .44, 1.0, 'pine', (.42, .5, .34)); lantern((.2, .5, 6.3), .17, .36, i=5, cord=.12, power=1.25, radius=9); [rolls((-1.9 + .3 * i, -.2 - .9 * i, u), 4, .5, .028, 30 * i - 20, i) for i in range(2)]; sheet((-.75, .35, u + .013), 20, .5, .4, 3); sheet((.55, .15, u + .013), -14, .3, .38, 1, True)


# ================================================================================================ machiya_a_4: the carpenter's noisy house
def in_machiya_a_4():
    H = A_; [skin(H, w, .52, 1.32, PLAIN, (.95, .62, .3), u0=-1.4 if w in 'lr' else None, rail=1.) for w in 'lbr']; [skin(H, w, 1.35, 3.44, PLAIN, (1.04, .93, .74), u0=-1.4 if w in 'lr' else None) for w in 'lbr']; [skin(H, w, .22, 3.05, PLAIN, (.98, .86, .66), u1=-1.62 if w == 'l' else None) for w in 'lf']
    # doma: family bath, stove
    bathtub((-2.55, -2.8, F0), .47, .64); tub((-1.88, -2.35, F0), .14, .18); bx(-2.0, -1.72, -3.2, -2.75, F0, F0 + .22, WL, CEDAR, col=True); stove((-.75, -3.03, F0), 180, 2, 1.3, .66, .6, (.86, .62, .42), ('rice', 'soup'), band=(.8, .3, .18), lamp=6); lantern((-1.6, -1.55, 3.08), .17, .36, i=1, power=.5); rack_tools((-3.09, -2.55, 0), 90, ('scoop', 'pan', 'sieve'), 1.1, 1.85)
    # meals around the low table
    c = (-1.35, 2.55); low_table((*c, FL), 0, 1.35, .8, .32, (.88, .55, .4)); zt = FL + .32
    for i, (dx, dy, r, t) in enumerate(((-.38, -.62, 180, (.75, 1., 1.6)), (.38, -.62, 180, (2.1, 1.7, .6)), (-.95, .0, 90, (1.9, .8, .5)), (.95, .0, -90, (.9, 1.2, .8)), (0, .68, 0, (1.7, 1.1, .8)))): seat(i + 1, c[0] + dx, c[1] + dy, FL, r, 'meal', t); k = .62; bowl((c[0] + dx * k, c[1] + dy * .42, zt), .058, [(.2, .3, .5), (.8, .6, .2), (.75, .2, .14), (.35, .5, .35), (.9, .88, .8)][i])
    stew((c[0], c[1], zt), .14); mandarins((c[0] + .38, c[1] + .16, zt), .1); bottle((c[0] - .3, c[1] + .2, zt), .2, .04, (.35, .42, .5)); seat(6, -2.7, 2.95, FL, 45, 'tea'); seat(7, -.25, 3.05, FL, -45, 'tea')
    # play floor: the castle
    goza(-1.75, .75, -.55, 1.35, FL, (.95, .82, .6), 1.2); toycastle((-.55, .5, FL + .012), 14, 1.35); blocks((-.05, .1, FL + .012), 9, 1); toyhorse((-1.25, -.05, FL + .012), -35, 1.3); top((.25, .85, FL + .012)); top((.42, .55, FL + .012), .035, (.3, .5, .75), 78); temari((-1.45, .75, FL + .012), .085); temari((.5, -.3, FL + .012), .065, (.35, .55, .4), (.95, .55, .25)); stick((.0, -.4, FL + .03), (.62, -.12, FL + .04), .014, WL, PINE, 6, caps=True); bx(.12, .16, -.41, -.29, FL + .015, FL + .05, WL, CEDAR)
    for i, (x, y, r) in enumerate(((-1.1, .95, 0), (-.9, -.35, 160), (.05, 1.1, 20), (.3, .15, 90))): spot('play', i + 1, x, y, FL, r, 'floor')
    [daruma((-2.95 + .22 * i, 3.38, FL), r, t, 15 - 9 * i, i % 2 == 0) for i, (r, t) in enumerate(((.13, (.9, .14, .08)), (.1, (.9, .14, .08)), (.075, (.95, .7, .2)), (.06, (.3, .5, .35))))]
    # carpenter's bench along the right wall
    workbench((2.8, .55, FL), -90, 2.0, .56, .72); spot('work', 1, 2.12, .55, FL, 90, 'bench'); rack_tools((3.1, .85, 0), -90, ('saw', 'chisels', 'mallet', 'adze', 'saw', 'rope'), 2.0, 1.95); [beam((2.82 + .05 * i, 2.5 + .14 * i, FL), (3.02 + .02 * i, 2.6 + .14 * i, 2.55 + .1 * (i % 2)), .16, .03, WL, up=(-1, 0, 0), ch=0, tint=np.multiply(PINE, .85 + .1 * i), segs=1) for i in range(5)]; cbox(2.75, 3.1, 2.4, 3.2, FL, 2.4); bskt((2.85, -.75, FL), .22, .24, fill=(1.3, 1., .7)); crate((2.8, -1.2, FL), -90, .5, .42, .3, CEDAR, fill=lambda h: [bx(-.2 + .09 * i, -.13 + .09 * i, -.16, .16, .04, .2 + .04 * (i % 3), WL, PINE) for i in range(4)])
    # kites, carp, first drawings
    kite((.15, 3.36, 2.12), 6, .82, 'face'); kite((-3.09, 2.75, 2.35), 90, .72, 'sun', False); carpstream((-1.7, .1, 2.86), (.7, 1.5, 2.9), .19); carpstream((-1.95, 1.45, 2.95), (-.35, 2.4, 2.95), .13, (.25, .42, .66), (.95, .95, .92)); [sheet((0, 0, 0), 0) for _ in ()]
    for i, (y, z) in enumerate(((-2.05, 1.55),)): at_ = on(H, 'l', y, z, .03); at_.__enter__(); plane(PLAIN, -.16, .16, -.2, .2, -.004, tint=PAPER, seg=2); disc(PLAIN, .05, .08, .05, -.008, (.9, .3, .15), 9); brush([(-.1, -.1), (-.02, .02), (.03, -.1), (.1, .0)], .014, -.008, (.2, .35, .6)); at_.__exit__()
    kite((-3.11, -.75, 2.35), 90, .95, 'sun', True); kite((-3.11, .22, 2.72), 84, .5, 'face', False)
    lampstand((.62, 2.45, FL), 2, .7, .55, 7); lantern((2.6, -.7, 3.28), .13, .28, i=3, power=.45, radius=5); spot('pet', 1, -.05, -2.3, F0, 0, 'dog'); goza(-.35, .3, -2.55, -2.0, F0, (.9, .8, .6)); [boots((.05 + .32 * i, -1.73, .35), 6 - 7 * i, np.multiply((1.05, .95, .7), 1 - .08 * i)) for i in range(2)]; geta((-.35, -1.72, .35), -6); bowl((.15, -2.75, F0), .08, (.45, .32, .24))
    # upstairs: five beds in a row
    u = F2; [skin(UP, w, 3.64, 4.02 if w == 'f' else 4.45, PLAIN, (.95, .66, .34), rail=1.) for w in 'lrbf']; [skin(UP, w, 4.48, 5.6, PLAIN, (1.04, .94, .76)) for w in 'lr']
    for i, (x, w, l, t) in enumerate(((-.82, .8, 1.8, (.8, .95, 1.4)), (.04, .7, 1.5, (.75, 1.05, 1.7)), (.84, .62, 1.2, (1., 1.35, .8)), (1.64, .7, 1.4, (2.2, 1.7, .6)), (2.52, .8, 1.75, (1.9, .85, .55)))): bed((x, 2.98 - l / 2 - .05, u), 0, w, l, t, i=i + 1)
    lantern((.6, .45, 6.3), .17, .36, i=5, cord=.12, power=1.25, radius=9); laundry((-1.7, -.35, 6.22), (2.6, -.35, 6.22), [('coat', (.35, .5, .8)), ('socks', PAPER), ('coat', (.95, .72, .25)), ('cloth', (1.05, 1.02, .96)), ('coat', (.42, .55, .35)), ('socks', (.9, .3, .2))])
    childart((3.12, 1.15, 4.98), -90); kite((2.0, 3.21, 5.0), -8, .62, 'face'); kite((-1.95, 3.21, 5.0), 7, .62, 'sun', False); carpstream((-.6, 2.85, 5.75), (2.3, 2.85, 5.8), .13, (.3, .5, .4), (1., .95, .85)); goza(-.55, 1.45, -2.3, -1.25, u, (.95, .85, .68), .5); seat(8, .3, -1.6, u, 0, 'work', (1.9, .85, .55)); bskt((.75, -1.95, u), .19, .17, fill=(.9, .7, .3)); folded((-.3, -1.95, u), 3, 12, .36, .3, 2); andon((1.15, -2.65, u), -8, .26, .58, 4, .8); bigtable((-1.35, -2.55, u), 0, 1.2, .46, .34, PINE); folded((-1.65, -2.55, u + .34), 4, 4, .34, .28, 6); folded((-1.1, -2.55, u + .34), 2, -5, .34, .28, 3); spot('work', 2, -1.35, -1.98, u, 0, 'table')
    with on(UP, 'r', -1.6, u, .05): nagamochi((0, -.3, 0), 0, 1.15, .5, .5, (.95, .62, .42)); temari((.2, -.3, .5), .08, (.35, .5, .75), (.95, .85, .7)); [vegdoll((-.2 - .16 * i, -.3, .5), ('turnip', 'daikon')[i], 10 * i) for i in range(2)]; kite((-.05, -.02, 1.35), -7, .7, 'sun')


# ================================================================================================ machiya_a_5: Akari-ya, where the lights are born
def in_machiya_a_5():
    H = A_; [skin(H, w, .52, 3.44, PLAIN, (.74, .3, .22), u0=-1.4 if w in 'lr' else None) for w in 'lbr']; [skin(H, w, .52, 1.0, PLAIN, (.42, .28, .24), u0=-1.4 if w in 'lr' else None, rail=.8, d=.016) for w in 'lbr']; [skin(H, w, .22, 3.05, PLAIN, (.62, .34, .27), u1=-1.62 if w == 'l' else None) for w in 'lf']
    # wax
    stove((-2.45, -2.98, F0), 180, 1, .95, .72, .56, (.55, .42, .36), ('wax',), lamp=8); diprack((-1.2, -2.85, F0), 0, 4, 9, 1.05, 1.2); spot('work', 1, -1.9, -2.05, F0, 0, 'wax'); [crock((x, -3.05, F0), .15, .34, (.75, .68, .5), None) for x in (-.36, .02)]; rack_tools((-3.09, -2.5, 0), 90, ('scoop', 'rope', 'pan'), 1.0, 1.85)
    # the great lantern
    c = (-.85, 1.3); goza(c[0] - 1.05, c[0] + 1.15, c[1] - 1.0, c[1] + .8, FL, (.85, .76, .58), .5); skeleton((*c, FL + .012), .5, 1.1); spot('work', 3, c[0] - .05, c[1] - 1.05, FL, 180, 'lantern'); [(cyl((c[0] + .72 + .14 * i, c[1] - .72 + .1 * (i % 2), FL + .012), .055, .06, PLAIN, (.9, .88, .8), 8, (PLAIN, q))) for i, q in enumerate(((.85, .1, .06), (.1, .1, .12), (.95, .7, .2)))]; stick((c[0] + .6, c[1] - .9, FL + .03), (c[0] + .85, c[1] - .85, FL + .08), .007, WL, PINE, 5); rolls((c[0] - .85, c[1] - .55, FL), 5, .6, .03, 12, 3); sheet((c[0] + .75, c[1] + .4, FL + .013), 24, .4, .5, 1, True)
    # the ceiling: dim moons, a few lit
    g = [(-2.6, .1, .15, 0, 0), (-1.9, -.75, .19, 1, 0), (-1.25, .35, .13, 0, 0), (-1.7, 1.25, .17, 0, 1), (-2.05, 2.35, .2, 1, 0), (-.95, 2.6, .15, 0, 0), (-.2, 2.1, .18, 0, 0), (.35, 1.1, .14, 1, 1), (.0, .1, .2, 0, 0), (.55, -.6, .15, 0, 1), (-.6, -.85, .14, 0, 0), (.45, 2.95, .16, 1, 0), (2.75, .5, .16, 0, 0), (2.7, 1.5, .19, 1, 0), (2.72, -.7, .14, 0, 1)]; n = 0
    for k, (x, y, r, lit, red) in enumerate(g):
        i = None
        if lit and k in (1, 4, 13, 7): n += 1; i = n
        lantern((x, y, 3.28), r, r * 2.1, lit=bool(lit), red=bool(red), cord=.08 + .1 * ((k * 5) % 4) / 3, i=i, mark=['tsuki', 'yama', None][k % 3], n=9, k=4, power=.45, radius=5.5)
    for y, z, r, c in ((-1.0, 2.45, .34, (.95, .28, .18)), (-.35, 2.72, .27, (.95, .72, .3)), (-1.02, 1.75, .27, (.9, .86, .76)), (.3, 2.95, .2, (.95, .28, .18))): fan((-3.115, y, z), 90, r, c, PAPER if c[0] > .92 else (.95, .3, .2))
    # bamboo on the right, shelf of finished lanterns, candles by weight
    bamboo((2.85, -1.15, FL), -90, 9, 2.3, 7); seat(1, 2.55, -.3, FL, -70, 'work', None); spot('work', 2, 2.45, -.35, FL, 90, 'bamboo'); bx(2.72, 2.98, -.5, -.2, FL, FL + .3, WL, CEDAR, col=True); [stick((2.45 + .02 * i, -.1 + .05 * i, FL + .012 + .01 * (i % 2)), (3.05, .15 + .04 * i, FL + .012 + .012 * (i % 3)), .007, WL, (1.15, 1.1, .65), 4) for i in range(7)]; beam((2.85, -.35, FL + .32), (2.68, -.28, FL + .33), .035, .006, IRON, ch=0, tint=1., segs=1)
    def lamps(l, x, hh, q):
        k = q.integers(0, 4)
        if k == 0: lathe(PLAIN, [(.05, 0), (.085, .05), (.09, .13), (.08, .2), (.05, .25)], (.03, 0, 0), n=9, sm=60, tint=np.array([PAPER if q.random() < .6 else (.95, .3, .2)] * 5)); [cyl((.03, 0, z), .055, .02, WD, .6, 8) for z in (0, .24)]; return .24
        if k == 1: [lathe(PLAIN, [(.085, .025 * j), (.088, .025 * j + .012), (.085, .025 * j + .024), (.05, .025 * j + .024)], (.03, 0, 0), n=10, tint=PAPER if j % 2 else (.95, .3, .2)) for j in range(4)]; return .24
        if k == 2: [candle((-.03 + .035 * (j % 4), -.05 + .05 * (j // 4), 0), .16 + .015 * (j % 3), .013, False, (1.1, 1.05, .9) if (j + l) % 3 else (.95, .25, .15)) for j in range(8)]; return .2
        paperbox((.03, 0, 0), .2, .2, .13, seed=int(x * 50)); return .28
    rackshelf((3.09, 1.42, FL), -90, 1.9, 1.5, .28, 4, (.66, .44, .34), lamps, seed=4); altar((3.08, 2.92, FL), -90, .7, .5, .28, fox=False, stand=.7, apos=(0, -.95, 0))
    c = (-2.15, 2.72); hibachi((*c, FL), .25, .28, (.72, .3, .2)); anchor('anchor_lamp_9', (*c, FL + .45), radius=4, power=.4); [seat(i + 2, c[0] + dx, c[1] + dy, FL, r, 'meal', t) for i, (dx, dy, r, t) in enumerate(((0, -.72, 180, (1.9, .8, .4)), (.75, .1, -90, (.9, 1.05, 1.3)), (-.7, .05, 90, (1.5, 1.2, .9))))]; meal((c[0] + .15, c[1] + .5, FL), 4); seat(5, c[0] + .62, c[1] - .6, FL, 225, 'tea')
    with at((-1.2, 3.34, FL)): box(-.72, .62, -.16, .16, .5, .54, WL, ch=.01, tint=(.66, .44, .34)); [bx(x, x + .04, -.14, .14, 0, .5, WL, (.6, .4, .32)) for x in (-.68, .54)]; cbox(-.72, .62, -.16, .16, 0, .54); [candle((-.6 + .11 * i, .0 + .03 * (i % 2), .54), .1 + .04 * ((i * 3) % 4), .016, i % 3 != 1, [(1.1, 1.05, .9), (.95, .25, .15)][i % 4 == 2]) for i in range(8)]; [paperbox((-.4 + .45 * i, 0, 0), .34, .26, .22, seed=i) for i in range(3)]
    scroll2((.18, 3.36, 2.6), 0, .5, 1.4, 'candle', (.45, .18, .14))
    # upstairs: paper drying, three beds, the red ones hidden
    u = F2; [skin(UP, w, 3.64, 4.02 if w == 'f' else 5.55, PLAIN, (.7, .38, .29)) for w in 'lrbf']; papers((-1.6, -.75, 6.2), (2.9, -.75, 6.2), 6, .5, .5, seed=1); papers((-1.2, -1.75, 5.98), (2.4, -1.75, 5.98), 5, .5, .46, seed=8)
    [bed((x, 2.0, u), 0, .82, 1.75, t, i=i + 1) for i, (x, t) in enumerate(((.1, (.8, .95, 1.2)), (1.2, (2., .95, .4)), (2.3, (1.2, .95, .75))))]
    with on(UP, 'r', -1.75, u, .05): cubby((0, 0, 0), 0, 4, 3, 1.7, 1.1, .36, (.66, .44, .34), 8, 'lantern')
    bigtable((-.2, -2.6, u), 0, 1.7, .55, .34, (.75, .5, .38)); sheet((-.55, -2.6, u + .34), 5, .5, .4, 2, True); [lantern((.25 + .3 * i, -2.55, u + .34 + .33), .12, .26, lit=i == 0, red=True, cord=.05, n=10, k=4) for i in range(2)]; anchor('anchor_lamp_5', (.25, -2.45, u + .55), radius=5.5, power=.45, color='red'); goza(-1.1, .75, -2.4, -1.5, u, (.8, .6, .5), .4); banner((3.1, 1.3, u + .55), -90, .9, 1.35, (.8, .16, .1), (1.05, .9, .6), lambda y: glyph('to', 0, .68, y, .3, .2, (1.05, .98, .88))); [fan((x, 3.21, z), 0, r, c, PAPER) for x, z, r, c in ((1.75, 4.95, .33, (.9, .25, .16)), (2.4, 5.12, .25, (.95, .72, .3)), (2.3, 4.68, .21, (.42, .55, .62)))]; [fan((3.11, y, z), -90, r, c, PAPER) for y, z, r, c in ((.05, 4.6, .3, (.95, .72, .3)), (2.55, 4.75, .34, (.42, .55, .62)))]; zab((-.3, -2.0, u), 0, .52, (2., .95, .4)); seat(6, -.3, -2.0, u, 0, 'reading')
    [lantern((x, y, z), r, r * 2.05, lit=False, red=bool(q), cord=.1, n=10, k=4) for x, y, z, r, q in ((-1.9, 2.6, 5.75, .17, 1), (-1.3, 2.8, 5.7, .13, 1), (-1.55, 2.2, 5.85, .15, 1), (2.6, .5, 5.75, .16, 0))]; lantern((.7, .45, 6.3), .18, .4, i=7, cord=.12, power=1.25, radius=9, mark='tsuki'); lampstand((.65, 2.85, u), 6, .5, .7, 6); nagamochi((-1.75, 2.88, u), 0, .95, .46, .44, (.75, .5, .38)); bamboo((-2.85, -2.7, u), 60, 6, 1.7, 9)


# ================================================================================================ minka_a_1: the house on the shore, round the irori
def in_minka_a_1():
    H = K_; [skin(H, w, .52, 3.72, PLAIN, (.5, .54, .62), u1=1.5 if w in 'fb' else None) for w in 'lfb']; [skin(H, w, .22, 3.72, PLAIN, (.42, .44, .5), u0=1.6 if w in 'fb' else None) for w in 'rfb']; skin(H, 'l', .52, 1.35, 'boards', (.6, .45, .36), rail=.8)
    h = (-1.15, -.10); goza(h[0] - 1.55, h[0] + 1.3, h[1] - 1.35, h[1] + 1.35, FL, (.82, .75, .58), .42); hearth((*h, FL), 1.0, 1.0, hook_z=2.9, fish=8, pot='stew', frame=(.5, .36, .3)); smokerack((h[0], h[1], 0), 1.2, 2.28, 3.35)
    C_ = [(.75, .95, 1.4), (1.7, .8, .95), (1.5, 1.35, 1.), (.75, .95, 1.4)]
    for i, (dx, dy, r) in enumerate(((0, -1.05, 180), (1.08, 0, -90), (0, 1.05, 0), (-1.1, 0, 90))): seat(i + 1, h[0] + dx, h[1] + dy, FL, r, 'hearth', C_[i])
    for i, (dx, dy, r) in enumerate(((-.62, -.95, 160), (.62, -.95, 200), (.62, .98, -20), (-.62, .98, 20))): seat(i + 5, h[0] + dx, h[1] + dy, FL, r, 'meal')
    seat(9, h[0] - .98, h[1] - .55, FL, 110, 'tea'); seat(10, h[0] + .98, h[1] + .5, FL, -70, 'tea'); spot('cook', 2, h[0] + .85, h[1] - .55, FL, 235, 'irori'); meal((h[0] + 1.55, h[1] - .62, FL), -90, (.35, .3, .3)); candle((h[0] + 1.55, h[1] - .38, FL), .12); bskt((h[0] - .75, h[1] - .72, FL + .012), .15, .13, fill=(1.05, .95, .8)); [stick((h[0] + .62 + .05 * i, h[1] + .72, FL + .03 + .04 * (i % 2)), (h[0] + .68 + .05 * i, h[1] + 1.12, FL + .04 + .04 * (i % 2)), .024, WD, .9, 6, caps=True) for i in range(4)]
    # beds along the left wall, a blue curtain drawn aside
    for i, (y, l, t) in enumerate(((-2.18, 1.75, (.6, .8, 1.2)), (-1.3, 1.75, (1.5, .7, .85)), (1.32, 1.45, (.9, .85, .8)), (2.2, 1.45, (1.9, 1.8, 1.7)))): bed((-4.16 + l / 2, y, FL), 90, .78, l, t, i=i + 1)
    spot('bed', 5, -3.3, -.45, FL + .02, 90, 'nap'); stick((-2.35, -2.7, 2.65), (-2.35, -.75, 2.65), .018, WL, (.8, .72, .45), 6, caps=True)
    with at((-2.35, 0, 0), 90): drape(-2.65, -2.1, 0, 2.64, .75, (1.2, 1.5, 2.2), INDIGO, 3, .04, seed=2, back=.02, bands=((.1, .13, (2.2, 2.3, 2.3)),)); drape(-1.2, -.85, 0, 2.64, .75, (1.2, 1.5, 2.2), INDIGO, 3, .04, seed=5, back=.02, bands=((.1, .13, (2.2, 2.3, 2.3)),))
    with on(H, 'l', 0, FL, .05): nagamochi((0, -.27, 0), 0, 1.15, .46, .46, (.7, .48, .38)); folded((-.25, -.27, .46), 3, 5, .42, .32, 4); strawhat((.3, -.27, .46), 0, .22, False)
    # Genzo's accounts, the ducks of Tahei
    low_table((.95, .35, FL), 90, .95, .48, .34, (.7, .48, .38)); scales((.95, .5, FL + .34), 90); books((.95, .08, FL + .34), 3, 80, .18, .25, 3); soroban((.85, .25, FL + .34), 95); spot('work', 1, .42, .35, FL, 90, 'counter'); duckboard((.02 + .0, 2.72 - .15, FL + .72), 0, 1.45, .9); [bale((.55, 2.3, FL + z), 0) for z in (0,)]; sack((-.35, 2.3, FL), 0, .21, .45, open_=(.95, .85, .6)); bskt((1.2, 1.75, FL), .22, .2, fill=(.85, .45, .3)); lampstand((-.62, 1.75, FL), 2, .75, .5, 6)
    # earth floor: hens, stove, everything one wears against the snow
    henhouse((3.88, -.95, F0), -90, 1.05, .52, .95); spot('pet', 1, 3.05, -.95, F0, 90, 'hens'); bskt((3.35, -1.55, F0), .13, .1, fill=(1.1, .9, .5), k=3); stove((3.15, 2.28, F0), 0, 2, 1.55, .72, .62, (.66, .5, .4), ('soup', 'kettle')); [sack((3.9, y, F0), -90, .22, .5) for y in (.05, .52)]; crock((3.88, 1.02, F0), .19, .48, (.4, .3, .27)); crock((3.92, 1.45, F0), .15, .36, (.55, .45, .35), (.85, .8, .68)); tub((2.1, 2.42, F0), .24, .34)
    strawhat((4.15, -1.9, 1.95), -90); cape((4.17, -1.45, 1.9), -90, .5, .8); snowshoes((4.16, -.9, 1.95), -90); cape((4.17, -2.35, 1.9), -90, .45, .6, (.85, .75, .5)); [boots((3.95, -2.45 + .22 * i, F0), -90, np.multiply((1.05, .95, .7), 1 - .1 * i)) for i in range(3)]; rack_tools((4.17, 1.7, 0), -90, ('sickle', 'rope', 'scoop'), .9, 1.6); broomw((1.95, 2.55, F0), 20)
    net((1.9, -1.6, 3.32), (3.9, -.2, 3.32), .55); net((2.0, .5, 3.32), (4.0, 1.4, 3.32), .5); fishline((-3.9, .75, 3.05), (-2.6, .75, 3.05), 5); [hanging((x, y, 3.3), k, .5, i) for i, (x, y, k) in enumerate(((.35, 1.5, 'daikon'), (.65, 1.5, 'daikon'), (1.0, 1.45, 'herbs'), (.2, -1.9, 'garlic'), (.5, -1.95, 'herbs')))]; lantern((2.6, .2, 3.3), .15, .34, i=1, cord=.35, power=.6, radius=7); lampstand((-2.6, 1.72, FL), 3, .5, .45, 5)


# ================================================================================================ minka_a_2: Yukidoke, the inn of melted snow
def in_minka_a_2():
    H = K_; [skin(H, w, .52, 1.4, 'boards', (.5, .36, .3), u1=1.5 if w in 'fb' else None, rail=.8) for w in 'lb']; [skin(H, w, 1.43, 3.72, PLAIN, (.3, .5, .38), u1=1.5 if w in 'fb' else None) for w in 'lb']; skin(H, 'f', .52, 3.72, PLAIN, (.3, .5, .38), u1=1.5); [skin(H, w, .22, 3.72, PLAIN, (.88, .78, .6), u0=1.6 if w in 'fb' else None) for w in 'rfb']
    # the long table of the guests
    t = (-.62, -1.72); goza(t[0] - 1.6, t[0] + 1.5, t[1] - .85, t[1] + .85, FL, (.82, .85, .66), 1.3); zt = bigtable((*t, FL), 0, 2.7, .58, .33, (.62, .36, .28))
    for i, (x, y, r, c) in enumerate(((-1.55, -1.15, 0, (1.8, .55, .45)), (-.75, -1.12, 0, (.8, 1.2, 1.)), (.1, -1.15, 0, (1.8, .55, .45)), (-1.25, -2.28, 180, (.8, 1.2, 1.)), (-.2, -2.3, 180, (2.1, 1.9, 1.3)))): seat(i + 1, x, y, FL, r, 'meal', c)
    for i, x in enumerate((-1.75, -1.2, -.7, -.15, .4)): y = t[1] + (.12 if i % 2 else -.12); bowl((x, y, zt), .062, [(.75, .18, .12), (.25, .34, .32), (.9, .88, .8)][i % 3], 1 + (i == 3)); [stick((x + .1, y - .1 + .012 * k, zt + .006), (x + .13, y + .1 + .01 * k, zt + .006), .0035, WL, PINE, 4) for k in range(2)]; flask((x + .2, t[1] + .03 * (-1) ** i, zt), .18, .036, band=[(.7, .16, .1), (.2, .4, .3)][i % 2]); cupl((x + .27, t[1] - .11 * (-1) ** i, zt))
    stew((t[0] + .1, t[1], zt), .13); lying = at((.52, t[1] + .1, zt + .036), 0, 0, 90); lying.__enter__(); flask((0, 0, 0), .18, .036); lying.__exit__()
    # beds behind the painted screen
    for i, (y, c) in enumerate(((2.26, (1.7, .6, .5)), (1.4, (.75, 1.1, .9)), (.54, (1.7, .6, .5)), (-.32, (.75, 1.1, .9)))): bed((-3.34, y, FL), 90, .76, 1.6, c, i=i + 1)
    byobu((-2.3, .25, FL), 90, 4, .46, 1.45, 20, (1.0, .84, .5)); screenback((-2.3, .25, FL), 90, 4, .46, 1.45, 20, (.95, 1.15, 1.0)); bed((-3.5, -2.2, FL), 90, .74, 1.3, (.7, .65, 1.3), i=5); spot('bed', 6, -3.3, -1.3, FL + .02, 90, 'nap'); spot('bed', 7, -.5, .6, FL + .02, 90, 'nap'); spot('work', 5, -2.62, 1.75, FL, 90, 'beds')
    with on(H, 'l', 0, 0, .02): framed((-2.45, 0, 1.6), 0, 1.45, 1.1, 'peak'); framed((1.0, 0, 1.6), 0, .95, 1.1, 'crane', ground=(.95, .86, .62))
    hibachi((-.7, .55, FL), .26, .3, (.24, .42, .36)); anchor('anchor_fire', (-.7, .55, FL + .32)); seat(6, -1.42, .5, FL, 90, 'tea', (2.1, 1.9, 1.3)); seat(7, .02, .62, FL, -90, 'tea', (1.8, .55, .45)); seat(8, -.7, 1.28, FL, 0, 'reading', (.7, .65, 1.3)); rolls((-1.02, 1.42, FL), 1, .3, .024, 40); anchor('anchor_cat', (-.18, .05, FL + .01), 200)
    # the counter, keys and bottles behind Masa
    box(.72, 1.18, 1.1, 2.42, FL + .5, FL + .56, WL, ch=.014, tint=(.62, .36, .28)); with_ = at((1.14, 1.76, FL), 90); with_.__enter__(); planks(-.64, .64, 0, .5, 0, w=.22, t=.02, mat=WL, tint=(.46, .32, .27), ch=0); with_.__exit__(); bx(.76, 1.12, 1.12, 1.15, FL, FL + .5, WL, (.46, .32, .27)); bx(.76, 1.12, 2.37, 2.4, FL, FL + .5, WL, (.46, .32, .27)); cbox(.72, 1.18, 1.1, 2.42, FL, FL + .56); zc = FL + .56; soroban((.92, 1.7, zc), 90); books((.95, 2.15, zc), 3, 95, .2, .28, 5); [flask((.9 + .09 * (i % 2), 1.2 + .07 * i, zc), .17, .035, band=(.2, .4, .3)) for i in range(3)]; lathe('metal_gold', [(.05, 0), (.045, .03), (.02, .055), (.006, .06), (.008, .08), (.001, .085)], (1.05, 1.9, zc), n=9, tint=1.2); spot('work', 1, .28, 1.75, FL, 90, 'counter')
    def bar(l, x, hh, g): k = g.integers(0, 3); flask((0, 0, 0), .2, .04, [(.92, .9, .84), (.42, .28, .2), (.36, .48, .44)][k], (.7, .16, .1)); return .115 + .03 * (g.random() < .2)
    with at((1.42, 2.6, FL)): rackshelf((0, 0, .95), 0, 1.15, 1.05, .22, 3, (.55, .38, .3), bar, seed=3)
    tags((-.05, 2.56, 2.62), 0, 8, 1.5, .5, 7, red=1)
    # earth floor: stove, tanuki, shoes, swords
    stove((3.12, 2.27, F0), 0, 3, 1.95, .72, .66, (.6, .56, .5), ('rice', 'soup', 'steamer'), i='stove', band=(.24, .42, .34)); spot('cook', 2, 2.45, 1.45, F0, 180, 'hearth'); tanuki((3.72, .15, F0), -62, 1.05); lantern((3.35, -.35, 3.3), .2, .46, red=True, i=1, cord=.45, power=.5, radius=7, mark='yado'); shoeshelf((4.18, -1.55, F0), -90, 1.4, 4, 3); [bskt((3.98, -1.95 + .4 * i, F0 + .92), .16, .15, fill=q, k=4) for i, q in enumerate(((.95, .5, .12), (.62, .78, .42)))]; swordrack((4.18, 1.32, 1.35), -90, 2, .75); [crock((3.95, y, F0), .17, .42, t_, (.9, .84, .7)) for y, t_ in ((.95, (.36, .28, .25)), (1.35, (.3, .4, .36)))]; daikon((2.2, 2.45, F0 + .02), 60); crate((2.0, 2.3, F0), 6, .5, .4, .28, PINE, fill=lambda h: ([cabbage((-.12 + .24 * i, .0, .12), .11) for i in range(2)], [daikon((-.02 + .05 * i, .0, .17), 5 * i) for i in range(2)]))
    [lantern((x, y, 3.3), .16, .36, i=j, mark=m, cord=c, power=.45, radius=6.5) for j, x, y, m, c in ((2, -1.7, -1.72, 'tsuki', .3), (3, .35, -1.72, 'yama', .3), (4, -3.2, 1.2, None, .35))]; [garlic((2.15 + .3 * i, 1.4, 3.28), 7) for i in range(2)]; hanging((2.8, 1.35, 3.28), 'herbs', .5, 2); seat(9, .55, .3, FL, 90, 'work', None); spot('work', 2, .3, -.35, FL, 90, 'floor'); spot('work', 3, -1.6, 2.0, FL, 0, 'floor'); spot('work', 4, .85, -1.1, FL, 60, 'tray'); vase((-3.95, -1.35, FL), .34, .09, (.3, .42, .36), 4, 6); tub((.35, 2.35, FL), .18, .22); [zab((-.3, 2.3, FL + .075 * k), 8 * k, .5, [(1.8, .55, .45), (.8, 1.2, 1.), (2.1, 1.9, 1.3)][k % 3]) for k in range(4)]


# ================================================================================================ minka_a_3: the persimmon farm, the horse under the same roof
def in_minka_a_3():
    H = K_; [skin(H, w, .52, 3.72, PLAIN, (.98, .78, .5), u1=1.5 if w in 'fb' else None) for w in 'lfb']; [skin(H, w, .22, 1.75, 'boards', (.62, .48, .38), u0=1.6 if w in 'fb' else None) for w in 'rb']; [skin(H, w, 1.78, 3.72, PLAIN, (.74, .62, .48), u0=1.6 if w in 'fb' else None) for w in 'rb']; skin(H, 'f', .22, 3.72, PLAIN, (.74, .62, .48), u0=1.6)
    # the stall
    rail((2.05, .42, F0), (4.12, .42, F0), 3); rail((2.05, .42, F0), (2.05, 1.35, F0), 2); hay((3.05, 1.6, F0), 1.05, .1, 2); hay((2.45, 2.35, F0), .42, .42, 5); manger((3.93, 1.75, F0), -90, 1.15); spot('pet', 1, 2.95, -.05, F0, 180, 'horse'); spot('pet', 2, 1.7, .55, F0 + .15, 110, 'horse'); spot('pet', 3, 3.0, 1.55, F0, -90, 'stall'); bridle((4.17, .1, 2.05), -90); bridle((4.17, -.35, 2.0), -90); fork((2.05, 2.62, F0), 10, 6); tub((3.75, -.02, F0), .22, .3); lathe(PLAIN, [(.19, .24), (.001, .24)], (3.75, -.02, F0), n=12, tint=(.35, .48, .55)); saddle((3.85, -.95, F0), -90); [bale((3.88, -2.0, F0 + z), 90, .22, .66) for z in (0,)]; bskt((3.9, -1.98, F0 + .44), .2, .18, fill=(.9, .5, .3)); strawhat((4.15, -1.6, 2.0), -90); cape((4.17, -2.15, 2.0), -90, .5, .85)
    # hearth
    h = (-1.05, -.1); hearth((*h, FL), 1.2, .78, hook_z=2.9, pot='kettle', lever='bar', frame=(.7, .52, .4))
    for i, (dx, dy, r, c) in enumerate(((-.35, -.92, 180, (2.2, 1.1, .45)), (.38, -.92, 180, (1.2, 1.1, 1.4)), (1.2, 0, -90, (1.6, 1.4, 1.1)), (-.35, .94, 0, (.7, .9, 1.3)), (.4, .94, 0, (2.2, 1.1, .45)))): seat(i + 1, h[0] + dx, h[1] + dy, FL, r, 'meal', c)
    for i, (dx, dy, r) in enumerate(((0, -.86, 180), (1.1, -.3, -90), (.05, .9, 0))): seat(i + 6, h[0] + dx, h[1] + dy, FL, r, 'hearth')
    seat(9, h[0] + 1.1, h[1] + .35, FL, -90, 'tea'); seat(10, h[0] - .95, h[1] + .62, FL, 45, 'tea'); spot('cook', 1, h[0] + .82, h[1] - .68, FL, 215, 'irori'); spot('cook', 2, h[0] - .8, h[1] - .7, FL, 140, 'hearth'); [daikon((h[0] + .3 * i - .3, h[1] - .42, FL + .1), 80 + 9 * i, .22, .026) for i in range(2)]; bowl((h[0] + .5, h[1] + .44, FL + .1), .06, (.85, .5, .2), 3)
    # five beds under the left window, checked quilts
    for i, (y, l, c) in enumerate(((2.3, 1.65, (.7, .9, 1.3)), (1.52, 1.65, (1.2, 1.1, 1.5)), (.76, 1.3, (1.1, .85, .6)), (.02, 1.15, (2.3, 1.1, .4)), (-.74, 1.5, (1.4, 1.35, 1.3)))): bed((-4.15 + l / 2, y, FL), 90, .68, l, c, i=i + 1)
    spot('bed', 6, -.1, 1.55, FL + .02, 90, 'nap'); spot('bed', 7, .4, -1.45, FL + .02, 0, 'nap')
    # curtain of persimmons and maize against the light
    stick((-4.05, -2.38, 3.12), (-2.2, -2.38, 3.12), .022, WL, (.8, .72, .45), 6, caps=True); [persimmons((-3.95 + .15 * i, -2.38 + .02 * (i % 2), 3.1), 10 - (i * 5) % 3, 1.45 + .12 * ((i * 3) % 4), .05) for i in range(12)]; spot('work', 1, -3.0, -1.7, FL, 0, 'strings'); bskt((-2.3, -1.95, FL), .26, .24, fill=(1.1, .42, .1), k=7); bskt((-3.75, -1.85, FL), .2, .16, fill=(1.1, .42, .1), k=5); [corn((x, y, 3.3), i) for i, (x, y) in enumerate(((.3, 1.75), (.62, 1.8), (.95, 1.72), (1.25, 1.8), (.45, 2.1), (.8, 2.12), (1.1, 2.08)))]; [garlic((x, -2.2, 3.28), 8) for x in (.35, .7)]; hanging((1.0, -2.2, 3.28), 'daikon', .55, 1); hanging((-.2, 1.9, 3.28), 'herbs', .5, 4)
    # grain, mill, straw
    millstone((.75, 1.55, FL), 200, .95); grainchest((.65, 2.36, FL), 0, 1.3, .44, .7); sack((-.35, 2.35, FL), 0, .2, .44, open_=(1.0, .82, .4)); [bskt((.3 + .5 * i, 2.36, FL + .73), .17, .15, fill=q) for i, q in enumerate(((.95, .8, .3), (.45, .2, .16)))]; masu((.55, 2.2, FL + .73), .07, 15)
    spot('work', 2, 1.05, -1.75, FL, -90, 'straw'); cyl((.55, -1.85, FL), .2, .24, WL, (.8, .6, .45), 12, (WL, PINE)); at_ = at((.5, -1.85, FL + .3), 30, 0, 90); at_.__enter__(); stick((0, 0, -.1), (0, 0, .1), .065, WL, PINE, 8, caps=True); at_.__exit__(); stick((.5, -1.85, FL + .3), (.75, -1.6, FL + .3), .016, WL, CEDAR, 5); hay((.9, -2.35, FL), .3, .2, 7); [boots((.1 + .24 * i, -2.4, FL), 10 * i) for i in range(2)]; [sweep(STRAW, [(1.15 + .1 * math.cos(q), -2.38 + .1 * math.sin(q), FL + .02 + .03 * j) for q in np.linspace(0, 6.283, 11)], ring(.016, 5), tint=1.1, caps=False) for j in range(3)]
    [winnow((-4.19, y, z), 90, r) for y, z, r in ((1.25, 2.2, .34), (1.98, 2.35, .27), (1.72, 1.72, .22))]; strawhat((-4.17, -1.25, 2.1), 90); [corn((-4.12, -1.95 + .22 * i, 2.75), i + 20) for i in range(3)]; stick((-4.12, -2.1, 2.76), (-4.12, -1.35, 2.76), .014, WL, PINE, 5)
    # Momo's vegetable family, near the big paper window
    goza(-1.95, -.75, -2.45, -1.55, FL, (1.1, 1., .7), 1.6); [vegdoll((-1.7 + .24 * i, -2.05 + .1 * (i % 2), FL + .012), k, 160 + 20 * i) for i, k in enumerate(('daikon', 'turnip', 'egg'))]; tray2((-1.05, -1.95, FL + .012), 10, .24, .18); [cupl((-1.1 + .08 * i, -1.95, FL + .026), (.9, .7, .4), .02, .025) for i in range(2)]; toyhorse((-1.55, -1.7, FL + .012), 120, .8, (.5, .3, .2)); spot('play', 1, -1.4, -1.55, FL, 0, 'floor'); spot('play', 2, -.75, -2.2, FL, 270, 'floor')
    lantern((2.9, -.55, 3.3), .15, .32, i=1, cord=.35, power=.6, radius=7); lampstand((-2.35, 1.05, FL), 2, .55, .6, 6); andon((-.45, -2.35, FL), 10, .24, .54, 3, .6); shimenawa((1.52, -.3, 3.25), (1.52, .8, 3.25), .04, 2); scroll2((-.35, 2.56, 2.5), 0, .46, 1.2, 'carp', (.7, .45, .2))


# ================================================================================================ street dressing
def plank_sign(x0, x1, y, z0, z1, marks, t=(.55, .4, .3), mt=(1., .74, .28)):
    """name board with raised characters, snow on its edge"""
    bx(x0, x1, y - .03, y + .03, z0, z1, WL, t, ch=.012, sides='trbl'); [bx(*q, WD, .8) for q in ((x0 - .03, x1 + .03, y - .045, y + .04, z1 - .01, z1 + .04), (x0 - .03, x1 + .03, y - .045, y + .04, z0 - .04, z0 + .01))]; n = len(marks); s = min((x1 - x0) / n, z1 - z0) * .36
    if not S.lod: [glyph(m, x0 + (i + .5) * (x1 - x0) / n, (z0 + z1) / 2, y - .036, s, .19, mt) for i, m in enumerate(marks)]
    loaf([(x0 - .02, y, z1 + .04), (x1 + .02, y, z1 + .04)], .08, .05, int(x0 * 7) + 3)
def roof_sign(cx, w, marks, **k):
    y, z = -4.18, 3.16
    [stick((cx + s * w * .35, y + .02, z - .06), (cx + s * w * .35, y + .02, z + .12), .03, WD, .9, 5) for s in (-1, 1)]; plank_sign(cx - w / 2, cx + w / 2, y, z + .08, z + .62, marks, **k)
def hangsign(p, w, h, mark, t=(1.1, .85, .6), mt=.05):
    """two-faced sign on an arm that sticks out into the street, seen by who walks along it"""
    x, y, z = p; stick((x, y + .5, z), (x, y - w / 2 - .06, z), .02, WD, .9, 5, caps=True); [stick((x, y + q * w * .35, z), (x, y + q * w * .35, z - .1), .006, IRON, .6, 4) for q in (-1, 1)]
    with at((x, y, z - .1), 90): bx(-w / 2, w / 2, -.025, .025, -h, 0, WL, t, ch=.01, sides='trbl'); (S.lod or not mark) or [glyph(mark, 0, -h * .5, -.03, w * .36, .18, mt)]
    if mark and not S.lod:
        with at((x, y, z - .1), -90): glyph(mark, 0, -h * .5, -.03, w * .36, .18, mt)
    loaf([(x, y - w / 2, z + .015), (x, y + w / 2, z + .015)], .06, .035, 5)
def bench(o, rz=0, w=1.2, d=.36, h=.42, t=(.8, .62, .48), snow=True):
    with at(o, rz): bx(-w / 2, w / 2, -d / 2, d / 2, h - .05, h, WL, t, ch=.01); [bx(x - .03, x + .03, -d / 2 + .04, d / 2 - .04, 0, h - .05, WL, np.multiply(t, .8)) for x in (-w / 2 + .12, w / 2 - .12)]; cbox(-w / 2, w / 2, -d / 2, d / 2, 0, h); snow and mound(-w / 2, -w * .1, -d / 2, d / 2, h, .05, 3)
def snowcap(x, y, z, r, h=.07): lathe('snow_cap', [(r * 1.04, -.01), (r * 1.06, h * .45), (r * .7, h * .92), (.001, h)], (x, y, z), n=8 if S.lod else 12, sm=80)
def potted(o, kind='pine', s=1., t=(.3, .4, .5)):
    with at(o, sc=s):
        lathe(PLAIN, [(.12, 0), (.19, .2), (.2, .26), (.17, .26), (.001, .22)], n=8 if S.lod else 12, tint=t); 
        if kind == 'pine': sweep(WD, [(0, 0, .2), (.06, 0, .42), (-.04, 0, .62), (.05, 0, .82)], ring(1, 6), scale=[.03, .026, .02, .01], tint=.9); [(ball((x, y, z), r, PLAIN, (.2, .34, .24), 7, 5, .5), snowcap(x, y, z + r * .75, r * .72, .05)) for x, y, z, r in ((.16, 0, .4, .16), (-.17, .03, .56, .17), (.06, -.03, .78, .16))]
        else: ball((0, 0, .2), .2, PLAIN, (.24, .38, .24), 9, 6, .95); snowcap(0, 0, .5, .15, .06); S.lod or [ball((.19 * math.cos(a), .19 * math.sin(a), .3 + .12 * math.sin(a * 2)), .022, PLAIN, (.9, .18, .12), 5, 4) for a in np.arange(9) * .7]
D0 = dict(z0=1.76, z1=2.42, y=-3.76)
def fa_machiya_a_1():
    noren(.62, 2.38, D0['z0'], D0['z1'], D0['y'], 3, INDIGO, True, 1.35); roof_sign(-.9, 1.7, ['sake', 'ya'], t=(.6, .22, .16)); sugidama((-.62, -4.35, 2.95), .27, snow=True); hangsign((2.95, -4.3, 2.72), .42, .62, 'sake', (.95, .3, .2), (1.1, .95, .7))
    for i, (x, z) in enumerate(((-1.02, 0), (-1.5, 0), (-1.26, .42))): keg((x, -3.92, .02 + z), 4 * (i % 3) - 4, .23, .42, ['sake', 'yama', 'tsuki'][i % 3], band=[(.75, .14, .08), (.2, .3, .5)][i % 2]); snowcap(x, -3.92, .425 + z, .2, .06) if z else None
    bench((-.3, -4.05, 0), 0, .8); S.lod or (masu((-.3, -4.05, .42), .05, 20), flask((-.12, -4.02, .42), .17, .036))
    if not S.lod: tags((-1.9, -3.64, 2.84), 0, 5, 1.1, .3, 3)
def fa_machiya_a_2():
    noren(.62, 2.38, 1.76, 2.42, -3.76, 4, INDIGO, False, (2.2, 2.35, 2.5)); hangsign((-.35, -4.25, 2.74), .4, .66, None, (.35, .5, .85)); stick((-3.1, -4.45, 2.66), (-.7, -4.45, 2.66), .022, WL, (.8, .72, .45), 5, caps=True); [stick((x, -4.45, 2.66), (x, -4.45, 2.9), .008, STRAW, .8, 4) for x in (-2.9, -.9)]
    for i in range(4): x = -2.8 + .56 * i; drape(x - .2, x + .2, -4.45, 2.67, 1.0 + .16 * (i % 2), BL[i], PLAIN, 1 if S.lod else 2, .03, fade=BL[max(0, i - 1)] if i % 2 else None, seed=i, back=.4, nz=1 if S.lod else 4)
    tub((-1.9, -4.0, .02), .27, .36, (1.2, 1., .8)); S.lod or lathe(PLAIN, [(.24, .3), (.001, .3)], (-1.9, -4.0, .02), n=12, tint=(.08, .14, .36)); tub((-1.3, -4.05, .02), .22, .3, (1.2, 1., .8), True); snowcap(-1.3, -4.05, .34, .2); [stick((-.75 + .06 * i, -3.74, .02), (-.82 + .1 * i, -3.64, 2.0), .02, WL, (1., .95, .6), 5) for i in range(3)]; potted((2.85, -3.98, 0), 'round', .95, (.2, .3, .55)); roof_sign(1.6, .9, ['ito'], t=(.25, .32, .5), mt=(1.05, 1.05, 1.))
def fa_machiya_a_3():
    noren(.62, 2.38, 1.8, 2.42, -3.76, 2, PLAIN, False, (.3, .4, .24)); bx(.1, .4, -3.75, -3.7, 1.0, 2.35, WL, (.75, .6, .46), ch=.01); S.lod or [kanji(m, .25, z, -3.755, .11, .18, .12) for m, z in (('sho', 2.1), ('yama', 1.7), ('ya', 1.3))]; loaf([(.08, -3.73, 2.35), (.42, -3.73, 2.35)], .07, .04, 2); bench((-1.7, -4.05, 0), 2, 1.5, .4, .4); 
    if not S.lod: books((-1.35, -4.05, .4), 5, 12, .22, .3, 3); books((-1.02, -4.08, .4), 3, -20, .22, .3, 6); [sandals((-1.0 + .26 * i, -3.85, .02), 8 * i) for i in range(4)]; hungsheets((-3.0, -4.5, 2.66), (-.6, -4.5, 2.66), 5, 2, .28, .4)
    potted((-.35, -4.2, 0), 'pine', 1.1, (.4, .5, .4)); wagasa((2.8, -3.82, .02), 0, (.75, .16, .1)); wagasa((2.98, -3.82, .02), 0, (.3, .42, .3), 9); broom_ = broomw((-3.1, -3.75, 0), 10, 5)
def fa_machiya_a_4():
    noren(.62, 2.38, 1.78, 2.42, -3.76, 3, PLAIN, True, (.92, .5, .16)); ladder((-2.7, -3.95, 0), 0, 2.6, .42, 7); [beam((-1.75 + .09 * i, -4.0 + .03 * i, .0), (-1.78 + .09 * i, -3.68, 2.35 - .15 * i), .2, .03, WL, up=(0, -1, 0), ch=0, tint=np.multiply(PINE, .8 + .08 * i), segs=1) for i in range(4)]; cbox(-1.95, -1.3, -4.0, -3.65, 0, 2.2)
    with at((-.45, -4.35, 0), 25): [bx(-.36, .36, y - .1, y + .1, .16, .19, WL, (1.1, .8, .55)) for y in (-.12, .12)]; [sweep(WL, [(x, -.42, .16), (x, -.36, .06), (x, 0, .03), (x, .36, .03)], [(-.02, -.02), (.02, -.02), (.02, .02), (-.02, .02)], tint=(.8, .25, .15)) for x in (-.26, .26)]; [bx(x - .02, x + .02, y - .02, y + .02, .04, .17, WL, CEDAR) for x in (-.26, .26) for y in (-.2, .2)]; mound(-.3, .1, -.2, .2, .19, .06, 2)
    if not S.lod: stick((-.05, -3.75, .02), (.05, -3.66, .85), .014, WL, PINE, 5); temari((.2, -3.85, .02), .08); roof_sign(-.9, 1.5, ['dai', 'ko'], t=(1.05, .8, .52), mt=(.12, .1, .09)); hangsign((-.4, -4.3, 2.74), .36, .5, 'ko', (1.3, 1., .65), .05); boots((2.75, -3.9, .02), 8); boots((3.0, -3.85, .02), -6, (.9, .8, .6))
    with at((-1.35, -5.05, 0), -12): [(ball((0, 0, z), r, 'snow_cap', 1., 8 if S.lod else 14, 8, .92)) for z, r in ((-.04, .3), (.44, .2))]; ball((-.07, -.19, .66), .022, PLAIN, .06, 5, 3); ball((.07, -.19, .66), .022, PLAIN, .06, 5, 3); sweep(PLAIN, [(0, -.19, .6), (0, -.33, .58)], ring(1, 6), scale=[.028, .004], tint=(1.0, .42, .1)); lathe(STRAW, [(.24, .78), (.12, .87), (.001, .95)], n=10, tint=1.05); drape(-.03, .03, -.2, .48, .22, (.9, .15, .1), PLAIN, 1, .01, nz=1); lathe(PLAIN, [(.17, .47), (.19, .5), (.165, .53)], n=10, tint=(.9, .15, .1)); cbox(-.24, .24, -.24, .24, 0, .85)
def fa_machiya_a_5():
    noren(.62, 2.38, 1.78, 2.42, -3.76, 3, 'fabric_red', True, 1.1); roof_sign(-1.2, 1.4, ['to', 'ya'], t=(.5, .16, .12), mt=(1.3, .95, .35)); stick((-3.15, -4.42, 2.72), (.35, -4.42, 2.72), .024, WD, 1., 5, caps=True)
    for i in range(6): x = -2.9 + .6 * i; lantern((x, -4.42, 2.7), .17, .4 + .06 * (i % 2), lit=True, red=i % 3 == 1, cord=.06, mark=None if S.lod else ['to', 'tsuki', 'yama'][i % 3], n=7 if S.lod else 12, k=3 if S.lod else 5, i=1 if i == 1 else 2 if i == 4 else None, power=.7, radius=6)
    with at((-2.0, -4.0, 0)): bx(-.7, .7, -.2, .2, .5, .54, WL, (.7, .5, .4)); [bx(x, x + .05, -.18, .18, 0, .5, WL, (.6, .42, .34)) for x in (-.66, .61)]; cbox(-.7, .7, -.2, .2, 0, .54); S.lod or ([candle((-.55 + .12 * i, .04 * (i % 2), .54), .14 + .03 * (i % 3), .018, False, [(1.1, 1.05, .9), (.95, .25, .15)][i % 3 == 1]) for i in range(5)], paperbox((.3, 0, .54), .3, .24, .16, seed=2))
    bamboo((2.9, -3.8, 0), 0, 3 if S.lod else 8, 2.5, 3); potted((-.35, -4.05, 0), 'round', .8, (.6, .2, .14))
def fa_minka_a_1():
    y = -3.63; drops(np.arange(-1.2, 1.25, .35), y, 3.0, .85, .05, (1.1, .42, .1)) if S.lod else [persimmons((x, y, 3.0), 6, .8 + .1 * (i % 3), .055) for i, x in enumerate(np.arange(-1.2, 1.25, .24))]
    fishline((-4.1, y, 2.92), (-1.7, y, 2.92), 4 if S.lod else 9); bskt((-3.6, -3.3, .5), .24, .24, fill=(.7, .72, .7)); stick((-4.2, -3.05, .5), (-3.3, -2.98, 2.7), .02, WL, (1., .95, .6), 5) ; S.lod or net((-3.0, -2.98, 2.35), (-2.2 + .0, -2.98, 2.35), .5, 8, 5); zab((-.35, -3.3, .5), 8, .5, (.75, .95, 1.4)); S.lod or (cupl((.05, -3.35, .5), (.55, .62, .55), .035, .055), strawhat((.4, -3.2, .5), 0, .24, False)); [boots((1.0 + .26 * i, -3.28, .5), 5 - 8 * i) for i in range(1 if S.lod else 2)]
    with at((4.0, -3.35, 0), -12): sack((0, 0, 0), 0, .24, .5); snowcap(0, 0, .52, .2); sack((.5, .1, 0), 20, .24, .48); snowcap(.5, .1, .5, .2)
def fa_minka_a_2():
    noren(1.87, 3.63, 1.76, 2.42, -3.04, 3, PLAIN, True, (.13, .32, .25)); y = -3.72
    [lantern((x, y, 2.98), .2, .5, lit=True, red=True, cord=.08, mark=None if S.lod else 'yado', n=8 if S.lod else 14, k=3 if S.lod else 6, i=j, power=.7, radius=6.5) for j, x in ((1, -.75), (None, -2.2), (2, 1.0), (None, -3.65))]
    plank_sign(-2.3, .6, -3.98, 3.02, 3.5, ['yama', 'yado'], (.22, .32, .27), (1.3, .95, .35)); [stick((x, -3.95, 2.9), (x, -3.95, 3.05), .025, WD, .9, 5) for x in (-2.0, .3)]; bench((-2.6, -3.38, .5), 0, 1.1, .32, .3, snow=False); [geta((.0 + .3 * i, -3.45, .5), 4 * i, [CEDAR, (.4, .3, .26)][i % 2]) for i in range(1 if S.lod else 3)]; tanuki((4.35, -3.4, 0), 14, .95) if not S.lod else (lathe(PLAIN, [(.28, 0), (.33, .3), (.18, .75), (.2, .95), (.001, 1.1)], (4.35, -3.4, 0), n=8, tint=(.6, .42, .28)),); snowcap(4.35, -3.37, 1.02, .2, .1); hangsign((3.95, -3.5, 2.7), .4, .6, 'yado', (.24, .36, .3), (1.2, .95, .5)); potted((1.62, -3.95, 0), 'round', .85, (.25, .36, .32)); S.lod or (flask((-2.35, -3.36, .8), .18, .036), cupl((-2.2, -3.4, .8)))
def fa_minka_a_3():
    y = -3.63; (drops(np.arange(-4.1, -1.6, .4), y, 3.0, .36, .05, (1.15, .78, .2)), drops(np.arange(-1.2, 1.3, .4), y, 3.0, .75, .06, (.95, .95, .88))) if S.lod else ([corn((x, y, 3.0), i, n=4) for i, x in enumerate(np.arange(-4.1, -1.6, .28))], [hanging((x, y, 3.0), 'daikon', .75, i) for i, x in enumerate(np.arange(-1.2, 1.3, .4))])
    hay((4.15, -3.55, -.02), .55, .7, 3, stick_=not S.lod); snowcap(4.15, -3.55, .5, .36, .2); fork((3.9, -3.02, 0), 10, 5, 1.7); bskt((-3.4, -3.3, .5), .28, .24, fill=(1.1, .42, .1), k=7); bskt((-2.75, -3.35, .5), .22, .18, fill=(1.05, 1., .9)); S.lod or [daikon((-2.1 + .1 * i, -3.3, .5), 4 * i, .34) for i in range(4)]; grainchest((-.6, -3.12, .5), 0, 1.0, .42, .5); [boots((1.05, -3.3, .5), 4)]
    with at((3.0, -2.96, 2.52)): sweep(IRON, [(.1 * math.cos(a), 0, .1 * math.sin(a)) for a in np.linspace(-.9, 4.04, 9)], [(-.02, -.012), (.02, -.012), (.02, .012), (-.02, .012)], tint=.9)      # horseshoe-like charm: a straw sandal ring for the horse


ALL = {f.__name__: f for f in (in_machiya_a_1, in_machiya_a_2, in_machiya_a_3, in_machiya_a_4, in_machiya_a_5, in_minka_a_1, in_minka_a_2, in_minka_a_3, fa_machiya_a_1, fa_machiya_a_2, fa_machiya_a_3, fa_machiya_a_4, fa_machiya_a_5, fa_minka_a_1, fa_minka_a_2, fa_minka_a_3)}
def trimmed(f):
    def g(): f(); f.__name__.startswith('in_') and trim('minka_a' if 'minka' in f.__name__ else 'machiya_a'); straw()
    g.__name__ = f.__name__; return g
ALL = {n: trimmed(f) for n, f in ALL.items()}
if __name__ == '__main__':
    import common as C, arch_houses_out as O
    opt = dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}
    if 'out' in opt: C.MODELS = opt['out']
    O.dress('interiors_a', ALL, files=['interiors_a_kit', 'interiors_a_props', 'interiors_a'], only=opt['only'].split(',') if 'only' in opt else None)
