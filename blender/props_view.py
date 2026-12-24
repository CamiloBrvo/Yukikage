"""Contact sheets of the props with a 1.78 m human silhouette, to docs/renders/props_<name>.jpg.
--view "a+b+c[:key=value,...]"   keys: az el lod(0|1) col(1) night(1) zoom out"""
import bpy, math, os, re
import numpy as np
from mathutils import Vector
import common as C, props_kit as K


def human():
    p = [(.0, .78), (.03, .0), (.14, .0), (.15, .45), (.19, .8), (.22, 1.1), (.32, .85), (.36, .87), (.27, 1.38), (.2, 1.47), (.07, 1.5), (.075, 1.56), (.1, 1.64), (.09, 1.73), (.04, 1.78)]; q = p + [(-x, z) for x, z in p[:0:-1]]; me = bpy.data.meshes.new('human'); n = len(q); me.from_pydata([(x, y, z) for y in (-.05, .05) for x, z in q], [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); m = bpy.data.materials.new('human'); m.use_nodes = True; next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.03, .06, .13, 1); me.materials.append(m); o = bpy.data.objects.new('human', me); bpy.context.scene.collection.objects.link(o); return o


def run(sheets, BUILD, build, assemble):
    for sh in sheets:
        C.reset(); names, _, op = sh.partition(':'); opt = dict(x.split('=') for x in op.split(',') if x); names = names.split('+'); sc = bpy.context.scene; x = 0.; hmax = .3 if opt.get('nohuman') else 1.8; dmax = 1; objs = []; h = human(); h.location.x = .4; x = .95
        if opt.get('nohuman'): h.hide_render = True; x = 0
        for n in names:
            n, _, rep = n.partition('*'); d = build(n); o, l1, *co = assemble(n, d); lod, col = int(opt.get('lod', 0)), int(opt.get('col', 0)); p = d['lod0']['pos'].reshape(-1, 3); w = np.ptp(p[:, 0]); r = float(opt.get('rot', 0)); o.hide_render = lod == 1 or col == 1; l1.hide_render = lod == 0 or col == 1
            for c in co: c.hide_render = col != 1; m = bpy.data.materials.get('col') or bpy.data.materials.new('col'); c.data.materials.append(m)
            cx = x - p[:, 0].min(); reps = range(int(rep or 1)); step = {'steps_a': (0, 2.4, 1.0)}.get(n, (np.ptp(p[:, 0]) if n not in ('wall_a', 'fence_a') else {'wall_a': 4, 'fence_a': 3}[n], 0, 0))
            for t in (o, l1, *co):
                t.location.x = cx; t.rotation_euler.z = math.radians(r)
                for i in reps:
                    if i: k = bpy.data.objects.new(t.name + str(i), t.data); sc.collection.objects.link(k); k.location = Vector((cx, 0, 0)) + Vector(step) * i; k.hide_render = t.hide_render
            if int(opt.get('night', 0)):
                for a in o.children:
                    if 'lamp' in a.name or 'fire' in a.name: l = bpy.data.lights.new('L', 'POINT'); l.energy = 35; l.color = C.lin('ffab5d'); l.shadow_soft_size = .1; q = bpy.data.objects.new('L', l); sc.collection.objects.link(q); q.location = Vector((cx, 0, 0)) + a.location + Vector((0, -.45, 0))
            x += w + step[0] * (len(reps) - 1) + float(opt.get('gap', .45)); hmax = max(hmax, p[:, 2].max() + step[2] * (len(reps) - 1)); dmax = max(dmax, np.ptp(p[:, 1]))
        C.textured_preview(); night = int(opt.get('night', 0)); g = bpy.data.meshes.new('g'); g.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('gr'); m.use_nodes = True; next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.42, .47, .55, 1); g.materials.append(m); go = bpy.data.objects.new('g', g); sc.collection.objects.link(go)
        if int(opt.get('noground', 0)): go.hide_render = True
        W = x - .45; asp = 1.5; el = float(opt.get('el', 14)); az = float(opt.get('az', 24)); view_h = max(hmax * 1.12 + dmax * math.sin(math.radians(el)), (W * math.cos(math.radians(az)) + dmax * .4) / asp * 1.04) / float(opt.get('zoom', 1)); lens = 50; dist = view_h / (24 / lens) * 1.0 + dmax * .5; t = (float(opt['tx']) if 'tx' in opt else W / 2, 0, float(opt.get('tz', hmax * .47)))
        sc.view_settings.look = 'None'; C.preview('props_' + opt.get('out', names[0].split('*')[0]), t, dist, az, el, size=(1200, 800), lens=lens, sun=.5 if night else 2.8, sky=('5f86b5', .28) if night else ('a9c0da', .85))
