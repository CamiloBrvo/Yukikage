// node tools/hero-shots.mjs <out dir> [name ...]   the hero in the real game: day, dusk, night under a lantern; front view and gameplay camera. Server on :5190.
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const [out, ...only] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
// h: hour, w: weather, cam: 'game' or [distance, azimuth from the front in degrees, height, look height], at: [x, z, yaw]
const SQ = [3, 47.6, 3.24], LAN = [-0.6, 63.2, 3.6], S = { day_front: { h: 11, w: 'clear', cam: [3.4, 12, 1.3, .95], at: SQ }, day_game: { h: 11, w: 'clear', cam: 'game', at: SQ }, day_face: { h: 11, w: 'clear', cam: [1.05, 28, 1.62, 1.6], at: SQ }, dusk_front: { h: 17.6, w: 'cloudy', cam: [3.2, -30, 1.3, .95], at: SQ }, dusk_game: { h: 17.6, w: 'cloudy', cam: 'game', at: SQ }, night_front: { h: 21, w: 'clear', cam: [3.0, 20, 1.35, 1], at: LAN }, night_game: { h: 21, w: 'clear', cam: 'game', at: LAN }, night_face: { h: 21, w: 'clear', cam: [1.05, 25, 1.62, 1.6], at: LAN } };
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } }); p.on('pageerror', e => console.log('[pageerror]', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('[error]', m.text().slice(0, 300)); });
  await p.goto('http://localhost:5190/?test&q=high&skip=audio'); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 55000 });
  for (const [n, s] of Object.entries(S)) { if (only.length && !only.includes(n)) continue;
    await p.evaluate(s => { const G = window.__game; if (G.state !== 'play') G.start(); G.sky?.setHours?.(s.h); G.weather?.force?.(s.w, true); const [x, z, y] = s.at; G.freeCam = null; G.player.teleport(x, undefined, z); G.player.yaw = y; G.player.camYaw = y + Math.PI; }, s); await p.waitForTimeout(1500);
    await p.evaluate(s => { const G = window.__game, q = G.player.pos; if (s.cam === 'game') return; const [d, a, hy, ly] = s.cam, w = G.player.yaw + a * Math.PI / 180; G.freeCam = { pos: [q.x + Math.sin(w) * d, q.y + hy, q.z + Math.cos(w) * d], look: [q.x, q.y + ly, q.z] }; }, s); await p.waitForTimeout(900); await p.screenshot({ path: `${out}/game_${n}.jpg`, type: 'jpeg', quality: 90 }); }
  console.log(await p.evaluate(() => { const G = window.__game; return `fps ${G.fps.toFixed(1)}`; }));
} finally { await b.close(); }
