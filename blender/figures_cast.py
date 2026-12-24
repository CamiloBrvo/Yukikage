"""Who looks like whom: writes public/models/people.json (or $OUT) for the kit people.glb.   python3 blender/figures_cast.py
Plain Python: faces, bodies, grips, presets by trade and one costume for every inhabitant of docs/households.json"""
import ast, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get('OUT') or os.path.join(ROOT, 'public', 'models')
src = open(os.path.join(ROOT, 'blender', 'figures_core.py')).read(); BODIES = eval(src[src.index('BODIES = ') + 9:].split('\n')[0], {'dict': dict})
TONES = json.load(open(os.path.join(ROOT, 'blender', 'figures_tones.json')))
ZONES = dict(free=0, main=1, second=2, accent=3, hair=4, skin=5, inner=6, face=7, crown=8, nape=9)
# tools live in the bone weapon_R. clip: the loop made for this tool; up: with other clips the shaft stands upright, its foot this far under the hand; hang: stays vertical; both: lies level between the hands
GRIP = {'broom': dict(clip='carry_broom', up=.93), 'spear': dict(clip='guard_stand', up=1.05), 'staff': dict(clip='carry_broom', up=.95), 'axe': dict(clip='chop_ready'), 'hammer': dict(clip='hammer_anvil'), 'umbrella': dict(clip='carry_umbrella'), 'lantern': dict(clip='carry_bucket', hang=True), 'bucket': dict(clip='carry_bucket', hang=True), 'basket': dict(clip='carry_bucket', hang=True), 'pipe': dict(clip='talk2'), 'tray': dict(clip='carry_tray', both=True), 'fan': dict(clip='talk'), 'rod': dict(clip='fish_wait'), 'shamisen': dict(clip='play_shamisen'), 'baby': dict(clip='baby_hold', both=True)}
P = {}
def soft(s): c = [int(s[i:i + 2], 16) for i in (0, 2, 4)]; g = .3 * c[0] + .59 * c[1] + .11 * c[2]; return ''.join(f'{round((v + (g - v) * .2) * .95):02x}' for v in c)          # the game's grade makes dyes brighter
def preset(n, face, hr, out, body, hat='', add='', tool='', **col): P[n] = dict(face=face, hair=hr, hat=hat, out=out, add=add, tool=tool, body=body, colors={k: '#' + (soft(v) if k in ('main', 'second', 'accent') else v) for k, v in col.items()})
preset('farmer', 'man', 'under', 'farmer', 'usual', 'suge', main='4d5f7a', second='8a8478', accent='6a6a70', hair='201c1c')
preset('merchant', 'round', 'chonmage', 'merchant', 'heavy', main='5a6d50', second='6a5a48', accent='8a6a3a', hair='201c1c')
preset('monk', 'elder', '', 'monk', 'old', main='34323a', second='b06f28')
preset('miko', 'maid', 'miko', 'miko', 'woman', main='f2f0ec', second='b8291c', hair='121014')
preset('fisherman', 'rough', 'ponytail', 'fisherman', 'strong', 'hachimaki', tool='rod', main='33507a', hair='2a2220')
preset('innkeeper', 'mother', 'under', 'innkeeper', 'matron', 'tenugui', tool='tray', main='3b4a70', second='8a4a3a', hair='1c181a')
preset('blacksmith', 'rough', 'crop beard', 'blacksmith', 'strong', tool='hammer', main='6a4a3a', second='3a4048', hair='1c181a')
preset('guard', 'man', 'under', 'guard', 'usual', 'jingasa', tool='spear', main='2f4468', second='3a3c44', accent='b8291c', hair='1c181a')
preset('musician', 'geisha', 'shimada', 'musician', 'woman', tool='shamisen', main='5a4a8a', second='c79a3e', accent='9c2c3a', hair='121014')
preset('traveller', 'youth', 'under', 'traveller', 'usual', 'kasa', tool='staff', main='7a6a50', second='4a4a58', accent='8a3a2a', hair='1c181a')
preset('woodcutter', 'rough', 'crop beard', 'woodcutter', 'strong', add='wood', tool='axe', main='7a3a30', second='4a463c', hair='3a2a20')
preset('bather', 'elder', 'bun_old', 'yukata', 'old', main='e8eef5', second='3a5080', hair='c9c5bd')
preset('townswoman', 'mother', 'bun_low', 'kimono', 'woman', main='7d3a52', second='8a6a3a', accent='77604a', hair='17151a')
preset('worker', 'youth', 'chonmage', 'happi', 'fine', main='2f5286', second='3a3a44', inner='d8d2c4', hair='1c181a')
preset('boy', 'boy', 'tuft', 'boy', 'child', main='3a5a88', second='b5382c', hair='1c181a')
preset('girl', 'girl', 'bob', 'girl', 'child', main='c25a4a', second='d8b050', hair='1c181a')
preset('water_carrier', 'youth', 'under', 'happi', 'strong', 'tenugui', add='yoke', main='4a5a72', second='3a3a44', inner='d8d2c4', hair='1c181a')
P['boy'].update(scale=.80, head=1.20); P['girl'].update(scale=.78, head=1.21)
HEX = lambda s: next(iter(re.findall(r'#([0-9a-f]{6})', s)), None)
hsh = lambda s: sum(ord(c) * (i + 3) for i, c in enumerate(s))
def person(p):
    i, a, m, c, look, tr, bd = p['id'], p['age'], p['sex'] == 'm', p['clothes'].lower(), p['look'].lower(), (p['trade'] + ' ' + p.get('relation', '')).lower(), p.get('body', ''); has = lambda s, *w: any(x in s for x in w); pick = lambda L: L[hsh(i) % len(L)]
    if bd == 'baby': return None                                              # add_baby or tool_baby on somebody else
    q = lambda n, **k: {**P[n], **{x: v for x, v in k.items() if x != 'colors'}, 'colors': {**P[n]['colors'], **k.get('colors', {})}}; h = HEX(c); old = a >= 60
    grey = '#b9b5ae' if a >= 66 else '#6f6b68' if a >= 56 or 'grey' in look and 'hair' in look or 'grey topknot' in look or 'grey streak' in look else None
    if a <= 14:
        n = 'boy' if m else 'girl'; o = q(n, hair=pick(['tuft', 'crop', 'tuft']) if m else pick(['bob', 'bob', 'tuft'])); o['scale'] = round(.60 + .028 * a, 3) if a < 13 else .90; o['head'] = round(1.36 - .022 * a, 3) if a < 13 else 1.08
        if 'hat' in look: o['hat'] = 'suge'; o['hair'] = 'under'
        if i == 'chinen': o = q('monk', face='boy', body='child', colors=dict(second='#85827a')); o.update(scale=.90, head=1.12)
    elif has(bd, 'guard'): o = q('guard', face=pick(['man', 'rough', 'youth']), tool='lantern' if 'lantern' in c else 'spear' if 'spear' in c else ''); o['colors']['main'] = '#26242a' if bd == 'castle_guard' else '#1f2d4a'
    elif bd == 'monk' or 'violet robe' in c: o = q('monk', face='elder' if a > 55 else 'man', body='old' if a > 55 else 'strong'); o['tool'] = 'broom' if 'sweep' in tr else ''; o['colors']['second'] = '#' + (h or 'a9742e')
    elif not m:
        fa = 'granny' if a >= 60 else 'mother' if a >= 34 else pick(['maid', 'maid', 'mother']) if a >= 27 else 'maid'; ha = 'bun_old' if a >= 60 else pick(['bun_low', 'bun_low', 'miko']) if a > 24 else pick(['miko', 'bun_low', 'miko']); o = q('townswoman', face=fa, hair=ha, body='old' if a >= 60 else pick(['matron', 'woman']) if a >= 40 else 'woman')
        if 'short hair' in look or 'cropped' in look: o['hair'] = 'bob'
        if has(c, 'headscarf', 'oilcloth'): o['hat'] = 'tenugui'; o['hair'] = 'under'
        if has(c, 'apron'): o['out'] = 'innkeeper'; o['colors']['second'] = '#7a7670'
        if has(c, 'bath'): o['out'] = 'yukata'; o['colors']['second'] = '#3a5080'
        if i == 'sakaki': o = q('miko')
        if i == 'otowa': o = q('musician')
        if i == 'shizuka': o['hat'] = 'hood'; o['hair'] = 'under'
        if i in ('ayame', 'sen'): o['face'], o['hair'] = 'geisha', 'shimada'
        if i == 'reiko': o['out'] = 'guard' if False else 'happi'; o['colors'].update(main='#e8e4dc', second='#22304f', inner='#d8d2c4'); h = None
        if h and o['out'] not in ('miko', 'musician'): o['colors']['main'] = '#' + soft(h)
    else:
        fa = 'elder' if old else pick(['man', 'round', 'rough', 'man']) if a >= 28 else 'youth'; ha = pick(['chonmage', 'crop', 'ponytail']) if not old else 'chonmage'; bo = 'old' if a >= 64 else pick(['usual', 'usual', 'strong', 'heavy', 'fine']); o = q('worker', face=fa, hair=ha, body=bo)
        if has(c, 'silk', 'formal', 'officer', 'purse') or has(tr, 'trades', 'accounts', 'governs', 'teaches', 'stamps'): o.update(out='merchant'); o['colors'].update(second='#4a4640', accent='#8a7a5a')
        if has(c, 'straw cape', 'coat') and has(tr, 'farm', 'ducks', 'fish', 'cape', 'rows') or 'straw cape' in c: o.update(out='farmer', hat='suge', hair='under'); o['colors'].update(second='#8a8478', accent='#6a6a70')
        if has(tr, 'fish') and not old: o = q('fisherman', face=fa)
        if has(tr, 'forge', 'hammer'): o = q('blacksmith', face=fa, body='strong')
        if has(tr, 'fell'): o = q('woodcutter', body='heavy')
        if has(c, 'travel', 'pilgrim'): o.update(out='traveller', hat='kasa' if 'pilgrim' in c else '', tool='staff' if 'staff' in c else ''); o['hair'] = 'under' if o['hat'] else o['hair']; o['colors'].update(second='#4a4a58', accent='#8a3a2a')
        if 'headband' in c: o['hat'] = 'hachimaki'; o['colors']['accent'] = '#e6e0d4' if 'white headband' in c else '#3a5a88'
        if 'straw hat' in c or 'straw hat' in look: o['hat'] = 'suge'; o['hair'] = 'under'
        if has(look, 'bald', 'shaved'): o['hair'] = ''; o['shave'] = 'monk'
        if has(look, 'goatee', 'beard', 'unshaven'): o['hair'] = (o['hair'] + (' beard_long' if a > 60 else ' beard')).strip()
        if 'pipe' in look: o['tool'] = 'pipe'
        if h: o['colors']['main'] = '#' + soft(h)
    if grey and a > 14: o['colors']['hair'] = grey
    if i == 'sayo': o['add'] = 'baby'
    if i == 'kagetsuna': return dict(model='bandit_chief')
    return o
def text(s): return '+'.join([f"face_{s['face']}"] + [f'hair_{h}' for h in s['hair'].split()] + ([f"hat_{s['hat']}"] if s['hat'] else []) + [f"out_{s['out']}", 'hands'] + ([f"add_{s['add']}"] if s['add'] else []))
def main():
    H = json.load(open(os.path.join(ROOT, 'docs', 'households.json'))); cast = {p['id']: s for p in H['people'] if (s := person(p))}; d = dict(file='people', about='Kit: one skinned mesh per part on the skeleton of anims.glb; join the parts of a spec, multiply COLOR_0 by the colour of each vertex zone (_ZONE), move the vertices for the body. See tools/people-kit.js', zones=ZONES, tones={k: '#' + v for k, v in TONES.items()}, bodies=BODIES, axes=json.load(open(os.path.join(ROOT, 'blender', 'figures_axes.json'))), lods=['', '_lod1', '_lod2'], lodDist=[9, 28], grips=GRIP, presets=P, cast=cast)
    os.makedirs(OUT, exist_ok=True); t = os.path.join(OUT, 'people.json.tmp'); json.dump(d, open(t, 'w'), ensure_ascii=False, separators=(',', ':')); os.replace(t, t[:-4]); S = {text(s) for s in cast.values() if 'face' in s}; print(len(cast), 'persons,', len(S), 'different sets of parts')
if __name__ == '__main__': main()
