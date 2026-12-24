// The people of the houses at their work, same cameras before and after: tools/slot.sh node tools/anims-lab.mjs run tools/anims-scenes.mjs <prefix> [name,name]
// [name, hour, house, n, who | [lens, look] in house axes, angle, distance, height, height looked at]
const L = [
  ['tea21', 21, 'teahouse_a', 1, [[0, -1.8, 2.0], [-.6, 1.8, 1.2]]], ['haru', 10, 'machiya_a', 2, 'Haru', .5, 1.5, .95, .5], ['wakana', 10, 'machiya_c', 2, 'Wakana', .5, 1.5, .95, .5],
  ['nami', 10, 'machiya_b', 5, 'Nami', .7, 1.5, 1.35, .95], ['naoki', 10, 'storehouse_a', 3, 'Naoki', 1.3, 2.4, 1.9, 1.1], ['hisa', 10, 'teahouse_a', 1, 'Hisa', .6, 1.5, .95, .55],
  ['bunta', 10, 'machiya_b', 2, 'Bunta', .6, 1.4, 1, .7], ['kinu', 10, 'machiya_b', 2, 'Kinu', -.6, 1.4, 1, .7], ['rokuro', 10, 'machiya_b', 1, 'Rokuro', .8, 1.6, 1.15, .55],
  ['loft11', 11, 'storehouse_a', 2, 'lie', 1.2, 1.9, 1.3, .15], ['minka3_21', 21, 'minka_a', 3, 'lie', 1.2, 2.2, 1.5, .15], ['minka1_21', 21, 'minka_a', 1, 'lie', 1.2, 2.2, 1.5, .15],
  ['trav11', 11, 'minka_a', 2, 'hat', .5, 1.7, 1.1, .7], ['gohei', 19.5, 'machiya_b', 5, 'Gohei', .6, 1.6, 1.1, .6], ['bois', 10, null, 0, 'bois_b', 1.1, 2.6, 1.4, .7]];
export default async ({ p, shot, args }) => {
  const [pre = 'x', only] = args, want = only?.split(','); for (const s of L) { if (want && !want.includes(s[0])) continue; const info = await p.evaluate(async ([name, h, house, n, who, a, d, hh, t]) => {
    const { G, W } = T; T.hour(h, 'clear'); let o = null, m = null; if (house) { o = T.house(house, n); if (!o) return 'no house'; const q = T.at(0, -4.5, 0); G.player.teleport(q.x, undefined, q.z); }
    const find = () => typeof who !== 'string' ? null : who === 'lie' ? G.life.npcs.find(n => n.asleep && n.spot?.house?.obj === o) : who === 'hat' ? G.life.npcs.find(n => n.inside && n.low && n.spot?.house?.obj === o && /kasa|suge|jingasa/.test(n.d.look?.hat ?? n.actor?.spec.hat ?? '')) : T.who(who.toLowerCase());
    await T.run(1); m = find(); if (!house && m) G.player.teleport(m.pos.x + 5, undefined, m.pos.z + 3); await T.run(2.5); for (let i = 0; i < 40 && m && !m.actor; i++) { await new Promise(r => setTimeout(r, 100)); await T.run(.2); } await T.run(1.5); m = find() ?? m; G.player.actor.root.visible = false;
    if (typeof who !== 'string') { T.lens(...who, [0, -4.5, 0]); await T.run(.6); } else if (m) { T.see(m, a, d, hh, t); await T.run(.6); T.see(m, a, d, hh, t); } else return 'nobody ' + T.inHouse(o).join(' ');
    return (m ? `${m.id} ${m.clip} things ${m.things?.map(x => x.name)} ` : '') + (o ? T.inHouse(o).join(' ') : ''); }, s); console.log(s[0], info); await shot(`${pre}_${s[0]}`); }
};
