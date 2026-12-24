// Before / after pictures of the acts: the same camera, hour and weather in the first version (:5191) and in this one (:5190). tools/slot.sh node tools/acts-ba.mjs
import { chromium } from 'playwright-core';
const out = 'docs/shots/avant-apres/actions', b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] }), views = {};
for (const [port, tag] of [[5190, 'apres'], [5191, 'avant']]) {
  const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage(); p.on('pageerror', e => console.log(tag, e.message)); await p.goto(`http://localhost:${port}/?test&q=high&skip=audio`); await p.waitForFunction(() => window.__game?.ready, null, { timeout: 180000 }); await p.addStyleTag({ content: '.mini, vite-error-overlay { display: none !important }' });
  await p.evaluate(() => { const G = window.__game; G.manual = true; G.ui.begin?.(false); G.setState('play'); }); await p.waitForTimeout(1200); await p.evaluate(() => { const G = window.__game; G.ui.crane = null; window.run = s => { for (let i = 0; i < s * 60; i++) G.frame(1 / 60); }; if (G.weather) { G.weather.auto = false; G.weather.force?.('clear', true); } });
  for (const n of ['01', '02', '03']) {
    const v = await p.evaluate(([n, v]) => { const G = window.__game, P = G.player, W = G.world, pl = G.play, H = pl?.hands, stand = (x, z, yaw) => { const y = (W.col.ground(x, 60, z, 0, 80)?.point.y ?? W.height(x, z)); P.teleport(x, y + .03, z, yaw); };
      G.freeCam = null; if (P.armed) P.stow?.(); if (H?.item) H.forget(H.item); pl?.leave?.('x'); const s = W.layout.spawn;
      if (n === '01') { G.sky.setHours(20.5); v ??= { x: s[0], z: s[2], yaw: s[3] }; stand(v.x, v.z, v.yaw); if (H) H.give(H.spawn('lantern', P.pos, 0, { noTarget: true })); }
      if (n === '02') { G.sky.setHours(15); if (!v) { const t = pl.mods.games.spots[0]; v = { x: t.pos.x, z: t.pos.z, yaw: t.yaw }; } stand(v.x, v.z, v.yaw); if (pl) { const t = G.interact.list.filter(t => t.verb === 'Pêcher').sort((a, b) => a.pos.distanceTo(P.pos) - b.pos.distanceTo(P.pos))[0]; run(.3); t?.run(P); } }
      if (n === '03') { G.sky.setHours(15); if (!v) { const B = pl.mods.games.mortars[0]; v = { x: B.pos.x + 1.6, z: B.pos.z + .6, m: B.pos.toArray() }; v.yaw = Math.atan2(v.m[0] - v.x, v.m[2] - v.z); } stand(v.x, v.z, v.yaw); if (pl) { run(.3); G.interact.list.find(t => t.kind === 'mochi' || /mochi/i.test(String(typeof t.verb === 'function' ? '' : t.verb)))?.run(P); } }
      run(n === '01' ? 1.5 : 3.6); if (!v.cam) { const a = P.yaw + (n === '01' ? .7 : n === '02' ? 1.3 : 1.5), d = n === '02' ? 4.2 : 3.4, y = P.pos.y; v.cam = { pos: [P.pos.x + Math.sin(a) * d, y + 1.5, P.pos.z + Math.cos(a) * d], look: [P.pos.x, y + 1, P.pos.z] }; } G.freeCam = v.cam; run(.3); return { ...v, what: [H?.item?.kind, pl?.activity?.id, P.pos.toArray().map(q => +q.toFixed(1)).join()] }; }, [n, views[n]]);
    views[n] = v; console.log(tag, n, v.what.join(' ')); await p.waitForTimeout(2500); await p.evaluate(() => { document.querySelectorAll('.region, .place, .prompt').forEach(e => e.style.opacity = 0); run(.05); }); await p.waitForTimeout(200); await p.screenshot({ path: `${out}/${n}-${tag}.jpg`, type: 'jpeg', quality: 90 });
  }
  await p.close();
}
await b.close();
