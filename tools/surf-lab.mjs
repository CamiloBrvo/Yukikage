// Close look at surfaces in the real game, same views before and after a change. tools/slot.sh node tools/surf-lab.mjs <prefix> [filter]   -> docs/shots/<prefix>_<view>.jpg
// rock views: the lens stands exactly in the middle of a rock's change from one model to the next (t = share still shown by the near model)
import { chromium } from 'playwright-core';
const [pre, filter = ''] = process.argv.slice(2), Q = process.env.Q || 'high';
const rock = (name, i, t, w = 'clear', from = [93, 63]) => ({ rock: [name, i, t, from], w, h: 11 }), hero = (x, y, z, yaw, h, w = 'clear') => ({ hero: [x, y, z, yaw], h, w });
const VIEWS = { rock10_t5: rock('rock_c', 10, .5), rock10_t5s: rock('rock_c', 10, .5, 'snow'), rock10_t2: rock('rock_c', 10, .25), rock12_t7: rock('rock_c', 12, .75), rock5_t5: rock('rock_c', 5, .5), fade_house: rock('machiya_a', 0, .5), fade_minka: rock('minka_a', 0, .5), fade_lantern: rock('lantern_stone_a', 26, .5), fade_pine: rock('pine_lean', 0, .5), rock10_near: rock('rock_c', 10, 2), rock10_far: rock('rock_c', 10, -.5),
  garden70: hero(96, null, 70, -1.57, 11), garden68: hero(96, null, 68, -1.57, 11), garden68s: hero(96, null, 68, -1.3, 11, 'snow'),
  hall1: hero(-20.5, 21.2, 184, 1.57, 18), hall2: hero(-17.5, 21.2, 184, -1.57, 18), hall3: hero(-20.5, 21.2, 184, 0, 18), hallday: hero(-20.5, 21.2, 184, 0, 11), step: { cam: [-22.6, 21.7, 186.5, -25.2, 20.9, 183.2], h: 18 }, walk: { cam: [-15.6, 23.2, 184, -22, 20.6, 184], h: 18 }, dojo: hero(56, 9.2, 125.6, 0, 18),
  gate: { cam: [2.5, 1.7, 88, -1, 3.2, 99], g: 1, h: 11 }, torii: { cam: [92, 1.7, -78, 98, 3.5, -90], g: 1, h: 11 }, porch: { cam: [-10.5, 21.6, 187.5, -20.5, 21.6, 184], h: 11 } };
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
try { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('console', m => { if (/error|warn/.test(m.type())) console.log(m.text().slice(0, 500)); }); p.on('pageerror', e => console.log('[pageerror]', e.message));
  await p.goto(`http://localhost:${process.env.PORT || 5190}/?test&q=${Q}`); await p.waitForFunction(() => window.__game?.ready, null, { timeout: 60000 });
  await p.addStyleTag({ content: '#ui, .hud, #hud { visibility: hidden !important }' });
  for (const [n, v] of Object.entries(VIEWS)) { if (filter && !new RegExp(filter).test(n)) continue;
    const info = await p.evaluate(v => { const G = window.__game, W = G.world; if (G.state !== 'play') G.start(); G.sky.setHours(v.h); G.weather.force(v.w ?? 'clear', true);
      if (v.hero) { const [x, y, z, a] = v.hero; G.freeCam = null; G.player.teleport(x, y ?? undefined, z); G.player.yaw = a; G.player.camYaw = a + Math.PI; return ''; }
      if (v.cam) { const c = [...v.cam]; if (v.g) { c[1] += W.height(c[0], c[2]); c[4] += W.height(c[3], c[5]); } G.freeCam = { pos: c.slice(0, 3), look: c.slice(3) }; return ''; }
      const [name, i, t, [fx, fz]] = v.rock, q = W.pools.find(q => q.name === name), [x, y, z, r] = q.sph.slice(i * 4, i * 4 + 4), lim = q.r[0] * G.quality.cull, d = lim - t * lim * .08 + r, dy = 1.5, l = Math.hypot(fx - x, fz - z), k = Math.sqrt(d * d - dy * dy) / l; G.freeCam = { pos: [x + (fx - x) * k, y + dy, z + (fz - z) * k], look: [x, y, z] }; return `lens ${G.freeCam.pos.map(a => a.toFixed(1))} distance ${d.toFixed(1)} cull ${G.quality.cull}`; }, v);
    await p.waitForTimeout(v.hero ? 2600 : 1500); const clip = v.rock && !n.startsWith('fade') ? { x: 540, y: 300, width: 200, height: 120 } : undefined; await p.screenshot({ path: `docs/shots/${pre}_${n}.jpg`, type: 'jpeg', quality: 92, clip }); console.log(n, info); }
} finally { await b.close(); }
