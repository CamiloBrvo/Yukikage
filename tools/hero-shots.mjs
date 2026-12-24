// node tools/hero-shots.mjs <out dir> [name ...]   the hero in the real game: day, dusk, night under a lantern; front view and gameplay camera. Server on :5190.
// env GLB=<file>: this page alone gets that file instead of public/models/samurai.glb, to judge a version before it is published.
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const [out, ...only] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
// env PATCH='<from>=>><to>': a line of src/render/materials.js is replaced for this page alone, to find out whether a fault lies in the model or in the light.
// names run_back, run_side, sprint_back, sprint_side: four moments of a real run on the square, with the springs of the engine at work.
// h: hour, w: weather, cam: 'game' or [distance, azimuth from the front in degrees, height, look height], at: [x, z, yaw]
const SQ = [3, 47.6, 3.24], LAN = [-0.6, 63.2, 3.6], S = { day_front: { h: 11, w: 'clear', cam: [3.4, 12, 1.3, .95], at: SQ }, day_game: { h: 11, w: 'clear', cam: 'game', at: SQ }, day_b34: { h: 11, w: 'clear', cam: [3.2, 215, 1.9, 1.0], at: SQ }, day_f34: { h: 11, w: 'clear', cam: [3.2, 45, 1.5, 1.0], at: SQ }, day_face: { h: 11, w: 'clear', cam: [1.05, 28, 1.62, 1.6], at: SQ }, dusk_front: { h: 17.6, w: 'cloudy', cam: [3.2, -30, 1.3, .95], at: SQ }, dusk_game: { h: 17.6, w: 'cloudy', cam: 'game', at: SQ }, night_front: { h: 21, w: 'clear', cam: [3.0, 20, 1.35, 1], at: LAN }, night_game: { h: 21, w: 'clear', cam: 'game', at: LAN }, night_face: { h: 21, w: 'clear', cam: [1.05, 25, 1.62, 1.6], at: LAN } };
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try {
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } }); p.on('pageerror', e => console.log('[pageerror]', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('[error]', m.text().slice(0, 300)); });
  if (process.env.GLB) await p.route(/samurai\.glb/, r => r.fulfill({ path: process.env.GLB, contentType: 'model/gltf-binary' }));
  if (process.env.PATCH) { const [a, c] = process.env.PATCH.split('=>>'); await p.route(/render\/materials\.js/, async r => { const q = await r.fetch(), t = await q.text(); console.log('patch', t.includes(a)); await r.fulfill({ response: q, body: t.replaceAll(a, c) }); }); }
  await p.goto('http://localhost:5190/?test&q=high&skip=audio'); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 55000 });
  for (const [n, s] of Object.entries(S)) { if (only.length && !only.includes(n)) continue;
    await p.evaluate(s => { const G = window.__game; if (G.state !== 'play') G.start(); G.sky?.setHours?.(s.h); G.weather?.force?.(s.w, true); const [x, z, y] = s.at; G.freeCam = null; G.player.teleport(x, undefined, z); G.player.yaw = y; G.player.camYaw = y + Math.PI; }, s); await p.waitForTimeout(1500);
    await p.evaluate(s => { const G = window.__game, q = G.player.pos; if (s.cam === 'game') return; const [d, a, hy, ly] = s.cam, w = G.player.yaw + a * Math.PI / 180; G.freeCam = { pos: [q.x + Math.sin(w) * d, q.y + hy, q.z + Math.cos(w) * d], look: [q.x, q.y + ly, q.z] }; }, s); await p.waitForTimeout(900); await p.screenshot({ path: `${out}/game_${n}.jpg`, type: 'jpeg', quality: 90 }); }
  const RUN = { run_back: [180 + 25, 0], run_side: [95, 0], sprint_back: [180 + 25, 1], sprint_side: [-95, 1] };
  for (const [n, [az, fast]] of Object.entries(RUN)) { if (!only.includes(n)) continue;
    await p.evaluate(() => { const G = window.__game; if (G.state !== 'play') G.start(); G.sky?.setHours?.(11); G.weather?.force?.('clear', true); G.freeCam = null; G.player.teleport(3, undefined, 60); G.player.yaw = 3.24; G.player.camYaw = 3.24 + Math.PI; }); await p.waitForTimeout(1200);
    if (fast) await p.keyboard.down('ShiftLeft'); await p.keyboard.down('KeyW'); await p.waitForTimeout(1100);
    await p.evaluate(az => { const G = window.__game, a = az * Math.PI / 180, F = () => { if (!window.__chase) return; const q = G.player.pos, w = G.player.yaw + a; G.freeCam = { pos: [q.x + Math.sin(w) * 2.9, q.y + 1.35, q.z + Math.cos(w) * 2.9], look: [q.x, q.y + .95, q.z] }; requestAnimationFrame(F); }; window.__chase = 1; F(); }, az);
    for (let i = 0; i < 4; i++) { await p.waitForTimeout(90); await p.screenshot({ path: `${out}/${n}${i}.jpg`, type: 'jpeg', quality: 88, clip: { x: 340, y: 60, width: 600, height: 720 } }); }
    await p.evaluate(() => { window.__chase = 0; }); await p.keyboard.up('KeyW'); if (fast) await p.keyboard.up('ShiftLeft'); }
  console.log(await p.evaluate(() => { const G = window.__game; return `fps ${G.fps.toFixed(1)}`; }));
} finally { await b.close(); }
