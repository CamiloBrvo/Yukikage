// The rooms of interiors_c.glb through the player's own camera, with frame times: tools/slot.sh node tools/interiors_c-play.mjs [hour] ; OUT=<dir>
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const h = +(process.argv[2] || 21), dir = process.env.OUT || 'docs/shots'; fs.mkdirSync(dir, { recursive: true });
const S = [['machiya_c', 3, 1, -2.6], ['machiya_c', 4, 1, -2.6], ['machiya_c', 5, 1, -2.6], ['machiya_c', 6, 1, -2.6], ...[1, 2, 3, 4, 5, 6].map(n => ['storehouse_a', n, 0, -.9])];
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try { const p = await b.newPage({ viewport: { width: 1440, height: 810 }, deviceScaleFactor: 1.5 }); p.on('pageerror', e => console.log('[pageerror]', e.message));
  await p.goto('http://localhost:5190/?test&q=high&skip=audio,combat'); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 90000 });
  for (const [k, n, x, y] of S) { await p.evaluate(([k, n, x, y, h]) => { const G = window.__game, W = G.world, V = G.player.pos.constructor, o = W.objects.find(q => q.name === k && q.i === n - 1), f = new V(x, .6, -y).applyMatrix4(o.matrix), d = new V(-.25, 0, -1).transformDirection(o.matrix); if (G.state !== 'play') G.start(); G.freeCam = null; G.sky.setHours(h); G.weather.force('clear', true); G.player.teleport(f.x, f.y, f.z); G.player.yaw = Math.atan2(d.x, d.z); G.player.camYaw = G.player.yaw + Math.PI; }, [k, n, x, y, h]);
    await p.waitForTimeout(2600); const t = await p.evaluate(() => new Promise(r => { const a = []; let l = performance.now(); const f = q => { a.push(q - l); l = q; a.length < 90 ? requestAnimationFrame(f) : r(a.slice(5).sort((x, y) => x - y)[42].toFixed(1)); }; requestAnimationFrame(f); }));
    await p.screenshot({ path: `${dir}/play_${k[0]}${n}.jpg`, type: 'jpeg', quality: 86 }); console.log(k, n, 'median ms', t, await p.evaluate(() => { const r = __game.renderer.info.render; return `calls ${r.calls} tris ${(r.triangles / 1e6).toFixed(2)}M room ${__game.player.room ? 'yes' : 'no'}`; })); }
} finally { await b.close(); }
