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
preset('townswoman', 'mother', 'bun_low', 'hanten', 'woman', main='7d3a52', second='8a6a3a', accent='4a5262', hair='17151a')
preset('worker', 'youth', 'chonmage', 'happi', 'fine', main='2f5286', second='3a3a44', inner='d8d2c4', hair='1c181a')
preset('boy', 'boy', 'k_mop', 'boy', 'child', main='3a5a88', second='5a5248', accent='d9d0bf', hair='241b18')
preset('girl', 'girl', 'k_bob', 'girl', 'child', main='c25a4a', second='d8b050', accent='efe6d6', hair='241b18')
preset('toddler', 'tot', 'k_keshi', 'kidcoat', 'child', main='5f7a4a', second='6a4a3a', accent='c9a441', hair='241b18')
preset('water_carrier', 'youth', 'under', 'happi', 'strong', 'tenugui', add='yoke', main='4a5a72', second='3a3a44', inner='d8d2c4', hair='1c181a')
kid = lambda a: dict(scale=round(.455 + .0335 * a, 3), head=round(1.50 - .034 * a, 3))                    # 4 years 1.04 m, 8 years 1.28 m, 12 years 1.51 m; the head grows much slower than the body
P['boy'].update(kid(9)); P['girl'].update(kid(8)); P['toddler'].update(kid(5), shave='monk')
# children: hair (face and clothes follow the age), second, accent, and what differs
KIDS = dict(rin=('k_plait', 'a8322a', 'd9cdb4'), kenta=('k_mop', '4a4640', 'e6dcc8'), hana=('k_bob', 'b5382c', 'f0e6d2'), jiro=('k_keshi', '6a4a3a', 'c9a441'), sota=('k_under', '3a4048', 'b9b4a8'), yuki=('k_bob', 'b5342a', 'c23a30'), kohei=('k_under', '3a3a44', '8a8478'), momo=('k_buns', '4a5a72', 'f0e2c8'), ginta=('k_mop', '3a4a5e', 'c9bda6'),
            isamu=('k_keshi', '4a4e58', 'd8c9a4'), tatsu=('k_mop', '5a4a3a', 'c8d0cc'), umi=('k_plait', '3f5f7a', 'f2eee6'), kanta=('k_mop', '5a5650', '8a2f26'), nene=('k_bob', '7a5a6e', 'f0dcd8'), fumi=('k_plait', '3f4a5c', 'b5342a'), chika=('k_buns', 'a5793a', 'd8cfc0'), ichi=('k_plait', '2f5286', 'f0e6d2'), fuu=('k_buns', 'b5342a', 'f0e6d2'), tsurumaru=('k_mop', '2c3038', 'f0ece2'), take=('k_mop', '4a3a2c', 'a58a5a'))
# women: outfit, second (belt), accent (the layer on top)
WEAR = dict(tomi=('haori', '8a7a4a', '7a5a62'), kiku=('kimono', '6f8a54', 'f0e6d2'), haru=('shawl', '6a5a48', '6b5a48'), natsu=('hanten', '4a5a4a', '4f6690'), oume=('mino', '8a8a5a', 'a34a3a'), masa=('haori', 'a5843c', '8a6a4a'), shizuka=('haori', '8a7a9a', '6a6694'), fuji=('hanten', 'b5843c', '86684a'), ine=('shawl', '5a4a5a', '5e6652'), chiyo=('haori', 'b08a4a', '4a6a94'), kinu=('haori', '5a3a30', '9c4f42'), shino=('hanten', '7a5a3a', '8a6a5a'),
            kiyo=('haori', '5a4a72', '6e6a9a'), sae=('kimono', 'c9808a', 'f2ece0'), hisa=('haori', '7d3a52', '7a8294'), ayame=('musician', 'c9a04a', '9c2c3a'), ren=('hanten', '8a5a3a', '94604c'), wakana=('kimono', 'c98a5a', 'f0e6d2'), seiran=('kimono', '3a3a44', '9c2c22'), yone=('hanten', '4a5a72', 'a0644a'), shima=('kimono', '7a2f2a', 'c9c2b4'), sen=('uchikake', 'a8843c', 'a8322a'), asa=('hanten', '6a3a30', '6f8058'), kogiku=('mino', '5a4a3c', '4a6a7a'))
HEX = lambda s: next(iter(re.findall(r'#([0-9a-f]{6})', s)), None)
hsh = lambda s: sum(ord(c) * (i + 3) for i, c in enumerate(s))
def person(p):
    i, a, m, c, look, tr, bd = p['id'], p['age'], p['sex'] == 'm', p['clothes'].lower(), p['look'].lower(), (p['trade'] + ' ' + p.get('relation', '')).lower(), p.get('body', ''); has = lambda s, *w: any(x in s for x in w); pick = lambda L: L[hsh(i) % len(L)]
    if bd == 'baby': return None                                              # add_baby or tool_baby on somebody else
    q = lambda n, **k: {**P[n], **{x: v for x, v in k.items() if x != 'colors'}, 'colors': {**P[n]['colors'], **k.get('colors', {})}}; h = HEX(c); old = a >= 60
    grey = '#b9b5ae' if a >= 66 else '#6f6b68' if a >= 56 or 'grey' in look and 'hair' in look or 'grey topknot' in look or 'grey streak' in look else None
    if a <= 14:
        n = 'toddler' if a <= 6 else 'boy' if m else 'girl'; hr, se, ac = KIDS.get(i, ('k_mop' if m else 'k_bob', '4a4640', 'd9d0bf')); o = q(n, hair=hr); o.update(kid(a)); o['face'] = 'tot' if a <= 6 else 'lad' if a >= 12 else n; o['colors'].update(second='#' + soft(se), accent='#' + soft(ac), **(dict(main='#' + soft(h)) if h else {})); o.pop('shave', 0)
        if hr == 'k_keshi': o['shave'] = 'monk'
        if i in ('chika', 'isamu'): o['out'] = 'kidcoat'
        if 'hat' in look: o['hat'] = 'suge'; o['hair'] = 'k_under'
        if i == 'chinen': o = q('monk', face='boy', body='child', colors=dict(second='#85827a')); o.update(kid(a), hair='')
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
        if i in WEAR: o['out'], se, ac = WEAR[i]; o['colors'].update(main='#' + soft(h or '8e4a62'), second='#' + soft(se), accent='#' + soft(ac))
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
