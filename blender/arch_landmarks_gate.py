"""gate_a: two-storey vermilion gate (romon) over the street, 4 m passage"""
from arch_landmarks_kit import *
from arch_landmarks_hall import *
from arch_landmarks_hall import RED, REDD, IVORY, WHITE, GREEN, GREEND, BLUE, BLACK
XC = [-4.05, -2.22, 2.22, 4.05]; YC = [-1.9, 0., 1.9]; CT = 3.72; ZF = 4.80; UX, UY, UT = 3.75, 1.62, 6.34
ROOF = Roof('irimoya', 5.9, 3.6, ze=7.42, s0=.45, s1=.115, lift=.72, L=1.95, p=2.8, ext=.2, Gv=3.95, under=.24, ov=1.97)

def build_gate_a(q=0):
    k = Kit(q, 31); hi = not q
    # stone sill, paved passage
    k.box('stone_block', (0, 0, -.42), (9.3, 5.0, 1.0), sub=1.2, tint=(.72, .76, .84), faces='xXyY'); k.box('stone_block', (0, 0, .05), (9.4, 5.1, .14), bev=.03, sub=1.1, tint=(.88, .92, .99)); k.box('stone_block', (0, 0, -.38), (4.4, 6.4, .8), bev=.03, sub=1.2, tint=(.82, .86, .93))
    for g in (-1, 1):
        for s in (-1, 1): k.snow([V(g * 2.6, s * 2.36, .115), V(g * 4.66, s * 2.36, .115)], .36, .14, step=.3)
        k.snow([V(g * 4.56, -2.45, .115), V(g * 4.56, 2.45, .115)], .3, .15, step=.3)
    # lower frame
    for x in XC:
        for y in YC: k.lathe('stone_block', [(.34, 0), (.34, .06), (.27, .13)], (x, y, .11), 12 if hi else 6, (.85, .9, .97)); column(k, x, y, .22, CT, r=.2)
    for y in YC:
        k.beam('wood_red', (-4.35, y, CT - .14), (4.35, y, CT - .14), .18, .26, tint=RED, cuts=6 if hi else 0, end=('plaster_white', 'plaster_white'), endt=IVORY); k.beam('wood_red', (-4.05, y, CT - .66), (4.05, y, CT - .66), .14, .2, tint=RED, cuts=6 if hi else 0)
        k.box('plaster_white', (0, y, CT - .4), (8.1, .06, .34), sub=1, tint=WHITE, faces='yY')
    for x in XC:
        for z, h in ((CT - .14, .26), (CT - .66, .2)): k.beam('wood_red', (x, -2.2, z), (x, 2.2, z), .16, h, tint=RED, cuts=3 if hi else 0, end=('plaster_white', 'plaster_white') if h > .2 else None, endt=IVORY)
    rectbeam(k, 4.05, 1.9, CT + .05, .42, .1, over=.32, cap=False)
    # side bays: red dado, green lattices, white plaster
    for g in (-1, 1):
        for s in (-1, 1):
            k.M = rotz(0 if s < 0 else 180); a, b = sorted((g * 2.42, g * 3.85)); k.box('wood_red', ((a + b) / 2, -1.9, .72), (b - a, .08, .95), sub=.6, tint=REDD, faces='yY'); [k.beam('wood_red', (a, -1.93, z), (b, -1.93, z), .14, .16, tint=RED) for z in (.3, 1.22)]; lattice(k, a + .08, b - .08, -1.9, 1.38, 2.9); k.beam('wood_red', ((a + b) / 2, -1.95, .3), ((a + b) / 2, -1.95, 1.2), .07, .08, up=V(0, 1, 0), tint=RED); k.M = np.eye(4)
        for sx in (2.22, 4.05):
            for y0, y1 in ((-1.7, -.2), (.2, 1.7)):
                k.box('plaster_white', (g * sx, (y0 + y1) / 2, 1.65), (.1, y1 - y0, 2.9), sub=.7, tint=WHITE, faces='xX'); [k.beam('wood_red', (g * sx, y0, z), (g * sx, y1, z), .16, .16, tint=RED) for z in (.3, 1.22, 2.2)]
                if sx > 3: k.M = rotz(90 * g); lattice(k, *sorted((g * y0 + g * .1, g * y1 - g * .1)), -sx - .06, 1.36, 2.1); k.M = np.eye(4)
        # the great doors, folded back against the passage walls
        if hi:
            x = g * 2.06; k.box('wood_red', (x, .98, 1.62), (.07, 1.52, 2.7), bev=.012, tint=REDD, faces='xXyYzZ'); [k.box('wood_red', (x - g * .05, .98, z), (.04, 1.5, .13), bev=.01, tint=RED) for z in (.4, 1.15, 2.0, 2.85)]
            for z in (.4, 1.15, 2.0, 2.85):
                for y in np.linspace(.4, 1.56, 5): k.lathe('metal_gold', [(.05, 0), (.04, .025), (0, .04)], (x - g * .07, y, z), 7, ax=(-g, 0, 0))
    # ceiling of the passage and beams
    k.box('wood_red', (0, 0, CT + .2), (8.0, 3.7, .06), sub=1.2, tint=(.55, .5, .5), faces='zZ')
    if hi:
        for x in np.linspace(-1.8, 1.8, 7): k.beam('wood_red', (x, -1.9, CT + .12), (x, 1.9, CT + .12), .1, .12, bev=0, tint=RED)
    # first bracket tier and gallery
    zb = CT + .1; k0 = [(x, -1.9, 0, abs(x) > 4) for x in XC] + [(x, 1.9, 180, abs(x) > 4) for x in XC] + [(4.05, 0, 90, 0), (-4.05, 0, 270, 0)]; rectwall(k, 4.02, 1.88, zb, ZF - .05, sub=.9)
    cols = [(x, -1.9, 0, x == 4.05) for x in XC] + [(4.05, y, 90, y == 1.9) for y in YC] + [(x, 1.9, 180, x == -4.05) for x in XC] + [(-4.05, y, 270, y == -1.9) for y in YC]; br = tier(k, cols, zb, ZF - .1, 2, .92)
    for r in (0, 180):
        k.M = rotz(r); [strut(k, a, -1.92, zb, .42) for a in (-3.13, -.75, .75, 3.13)]; k.beam('wood_red', (0, -1.92, zb), (0, -1.92, zb + .5), .1, .12, up=V(0, 1, 0), tint=RED) if hi else None; k.M = np.eye(4)
    bx, by = 4.05 + br.R + .42, 1.9 + br.R + .42; rectbeam(k, 4.05 + br.R, 1.9 + br.R, zb + br.H - .03, .15, .15, over=.35); k.box('wood_red', (0, 0, ZF - .02), (2 * bx, 2 * by, .1), bev=.015, sub=1.2, tint=(.72, .66, .66)); k.box('plaster_white', (0, 0, ZF - .09), (2 * bx - .06, 2 * by - .06, .07), tint=IVORY, faces='xXyY')
    if hi:
        for sd in range(4):                                                       # joist ends under the gallery
            k.M = rotz(90 * sd); a, b = (bx, by) if sd % 2 == 0 else (by, bx); n = int(2 * a / .3)
            for i in range(n + 1): x = (i - n / 2) * .3; k.beam('wood_red', (x, -b + .6, ZF - .17), (x, -b + .05, ZF - .17), .1, .1, bev=0, tint=RED, caps=(0, 1), top=False); k.plate('plaster_white', (x, -b + .044, ZF - .17), (0, -1, 0), .095, .095, tint=IVORY)
            k.M = np.eye(4)
        r = .1; railing(k, 'wood_red', [(-bx + r, -by + r), (bx - r, -by + r), (bx - r, by - r), (-bx + r, by - r)], ZF + .03, h=.66, post=1.05, tint=RED, closed=True, cap='metal_gold', capt=(.95, .9, .8), snow=.06, proj=.24)
        for sd in range(4): k.M = rotz(90 * sd); a, b = (bx, by) if sd % 2 == 0 else (by, bx); k.snow([V(-a + .2, -b + .26, ZF + .03), V(a - .2, -b + .26, ZF + .03)], .34, .09, step=.35); k.M = np.eye(4)
    else: [k.beam('wood_red', rotz(90 * sd)[:3, :3] @ V(-(bx, by)[sd % 2] - .1, -(by, bx)[sd % 2] + .1, z), rotz(90 * sd)[:3, :3] @ V((bx, by)[sd % 2] + .1, -(by, bx)[sd % 2] + .1, z), .1, .1, tint=RED) for sd in range(4) for z in (ZF + .1, ZF + .4, ZF + .68)]
    # upper storey
    UXC, UYC = [-UX, -1.3, 1.3, UX], [-UY, UY]
    for x in UXC:
        for y in UYC: column(k, x, y, ZF, UT, r=.16)
    for z, h in ((ZF + .12, .18), (UT - .1, .2)): rectbeam(k, UX, UY, z, .16, h, over=.22 if z > 6 else .08)
    rectbeam(k, UX, UY, UT + .05, .36, .1, over=.26, cap=False); z0, z1 = ZF + .2, UT - .1; rectwall(k, UX, UY, z0, z1, sub=.8)
    for r in (0, 180):
        k.M = rotz(r); lattice(k, -3.55, -1.5, -UY - .06, z0 + .3, z1 - .25); lattice(k, 1.5, 3.55, -UY - .06, z0 + .3, z1 - .25)
        for g in (-1, 1):
            k.box('wood_red', (g * .56, -UY - .03, (z0 + z1) / 2), (1.08, .1, z1 - z0 - .06), bev=.012, tint=RED)
            if hi: [k.box('wood_red', (g * .56, -UY - .09, z0 + (z1 - z0) * a), (.84, .03, (z1 - z0) * b), bev=.01, tint=REDD) for a, b in ((.25, .36), (.72, .42))]; k.lathe('metal_gold', [(.06, 0), (.05, .03), (0, .04)], (g * .1, -UY - .09, (z0 + z1) / 2), 8, ax=(0, -1, 0))
        k.M = rotz(r + 90); lattice(k, -1.2, 1.2, -UX - .06, z0 + .3, z1 - .25); k.M = np.eye(4)
    zb, zt = UT + .1, ROOF.ze + .24; rectwall(k, UX - .02, UY - .02, zb - .02, zt, sub=.9)
    cols = [(x, -UY, 0, x == UX) for x in UXC] + [(UX, y, 90, y == UY) for y in (-UY, UY)] + [(x, UY, 180, x == -UX) for x in UXC] + [(-UX, y, 270, y == -UY) for y in (-UY, UY)]; br = tier(k, cols, zb, zt - .1, 2, .92)
    for r, xs, b in ((0, (-2.52, 0, 2.52), UY), (180, (-2.52, 0, 2.52), UY), (90, (0,), UX), (270, (0,), UX)): k.M = rotz(r); [strut(k, a, -b - .02, zb, .42) for a in xs]; k.M = np.eye(4)
    rectbeam(k, UX + br.R, UY + br.R, zb + br.H + .06, .14, .16, over=.45); irimoya(k, ROOF, 9, ridge=.55)
    # plaque and lanterns
    if hi:
        k.M = move(0, -by - .02, ZF - .42) @ np.array([[1, 0, 0, 0], [0, .966, .259, 0], [0, -.259, .966, 0], [0, 0, 0, 1.]]); k.box('metal_gold', (0, 0, 0), (.72, .06, 1.0), bev=.02); k.box('plaster_white', (0, -.035, 0), (.56, .03, .84), tint=paint('1d2a3c')); [k.beam('metal_gold', (x0, -.055, z0), (x1, -.055, z1), .012, w, bev=0, tint=(1, .95, .85)) for x0, z0, x1, z1, w in ((-.17, .3, .17, .3, .045), (0, .36, 0, .06, .045), (-.17, .18, .17, .2, .04), (-.12, .06, .12, .06, .04), (-.18, -.1, .18, -.08, .045), (-.02, -.06, -.16, -.34, .045), (.02, -.08, .18, -.34, .045), (-.08, -.22, .1, -.22, .035))]; k.M = np.eye(4)
    c = V(0, 0, 2.98); lantern(k, c, .44, .92, 'glow_red', None, 'wood_dark', cord=.42)
    for x in (-3.13, 3.13): lantern(k, (x, -2.28, 2.55), .19, .46, 'glow_red', None, 'wood_dark', cord=.0); k.beam('wood_dark', (x, -1.9, 2.84), (x, -2.34, 2.84), .05, .05); lantern(k, (x, 2.28, 2.55), .19, .46, 'glow_red', None, 'wood_dark', cord=.0); k.beam('wood_dark', (x, 1.9, 2.84), (x, 2.34, 2.84), .05, .05)
    return k

def col_gate_a():
    k = Kit(1); B = lambda c, s: k.box('col', c, s); B((0, 0, -.4), (9.4, 5.1, 1.04)); B((0, 0, -.4), (4.4, 6.4, .84)); bx, by = 5.1, 2.95
    for g in (-1, 1):
        B((g * 3.13, 0, 2.2), (2.06, 3.96, 4.2)); [B((g * x, y, 1.9), (.4, .4, 3.7)) for x in (2.22, 4.05) for y in (-1.9, 1.9)]
        B((0, g * (by - .1), ZF + .36), (2 * bx, .2, .72)); B((g * (bx - .1), 0, ZF + .36), (.2, 2 * by - .2, .72))
    B((0, 0, CT - .1), (4.6, 4.0, 1.3)); B((0, 0, ZF - .42), (9.2, 4.9, .7)); B((0, 0, ZF - .07), (2 * bx, 2 * by, .2)); B((0, 0, 6.0), (2 * UX + .25, 2 * UY + .25, 2.8))
    ROOF.col(k, T=.33, us=(-1, -.8, -.4, .4, .8, 1), ds=(0, 1.95, 3.6), bottom=-.5); B((0, 0, float(ROOF.F(3.6)) + .2), (8.3, .4, .95)); return k
ANCHORS_gate_a = [('anchor_lamp_1', (0, 0, 2.95), dict(radius=9., power=1.2)), ('anchor_lamp_2', (3.13, -2.5, 2.5), dict(radius=6., power=.7)), ('anchor_lamp_3', (-3.13, -2.5, 2.5), dict(radius=6., power=.7)), ('anchor_lamp_4', (3.13, 2.5, 2.5), dict(radius=6., power=.7)), ('anchor_lamp_5', (-3.13, 2.5, 2.5), dict(radius=6., power=.7))]
