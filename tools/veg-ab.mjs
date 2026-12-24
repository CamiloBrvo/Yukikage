// Vegetation, try-out in the running game WITHOUT touching published files: node tools/veg-ab.mjs <out folder> <name> "<spec>" ...   (specs as in shot.mjs)
// env: TREES=/x/trees.glb PLANTS=/x/plants.glb serve these instead of the published ones; MAPLE=x,z,scale swaps the pale cherry behind the koi garden (plum_cherry near 91.4, 91.6) for a red maple; URL=http://localhost:5191
// NOVEIL=1 turns off the fading of plants in front of the hero (ambient.js)
// "walk:x,z,yaw,seconds" walks forward and takes a picture every second and prints which plants are faded
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const [dir, ...args] = process.argv.slice(2), E = process.env; fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
try {
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', e => console.log('[pageerror]', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('[error]', m.text().slice(0, 300)); });
  for (const [k, f] of [['trees', E.TREES], ['plants', E.PLANTS]]) if (f) await p.route(`**/models/${k}.glb*`, r => r.fulfill({ body: fs.readFileSync(f), contentType: 'model/gltf-binary' }));
  if (E.MAPLE) await p.route('**/layout.json*', async r => { const [x, z, s] = E.MAPLE.split(',').map(Number), L = JSON.parse(fs.readFileSync('public/layout.json')), O = L.objects, i = O.plum_cherry.findIndex(q => Math.hypot(q[0] - 91.4, q[2] - 91.6) < .5), q = O.plum_cherry.splice(i, 1)[0]; O.maple_a.push([x, q[1], z, 1.1, s]); r.fulfill({ body: JSON.stringify(L), contentType: 'application/json' }); });
  await p.goto(`${E.URL || 'http://localhost:5190'}/?test&q=high`); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 90000 });
  if (E.NOVEIL) await p.evaluate(() => { window.__game.life.ambient.veil.update = () => {}; });
  for (let i = 0; i < args.length; i += 2) { const name = args[i], [head, ...o] = args[i + 1].split(';'), opt = Object.fromEntries(o.map(s => s.split('=')));
    await p.evaluate(([head, opt]) => { const G = window.__game, W = G.world; if (G.state !== 'play') G.start(); const [k, v] = head.split(':'), n = v.split(',').map(Number); if (k === 'player' || k === 'walk') { G.freeCam = null; G.player.teleport(n[0], undefined, n[1]); G.player.yaw = n[2]; G.player.camYaw = n[2] + Math.PI; } else G.freeCam = { pos: [n[0], n[1] + W.height(n[0], n[2]), n[2]], look: [n[3], n[4] + W.height(n[3], n[5]), n[5]] }; G.sky.setHours(+(opt.h ?? 10)); G.weather.force(opt.w ?? 'clear', true); }, [head, opt]);
    if (head.startsWith('walk:')) { const T = +head.split(',')[3]; await p.evaluate(() => { const G = window.__game; G.input.keys?.add?.('KeyW'); }); const R = [];
      await p.keyboard.down('KeyW'); for (let t = 0; t < T * 4; t++) { await p.waitForTimeout(250); R.push(await p.evaluate(() => { const G = window.__game, v = G.life?.ambient?.veil ?? G.life?.amb?.veil, on = v ? [...v.on].map(([o, e]) => `${o.name}#${o.i}:${e.k.toFixed(2)}`) : null; return { x: +G.player.pos.x.toFixed(1), z: +G.player.pos.z.toFixed(1), veil: on }; })); if (t % 4 === 3) await p.screenshot({ path: `${dir}/${name}_${(t + 1) / 4}.jpg`, type: 'jpeg', quality: 86 }); } await p.keyboard.up('KeyW'); console.log(name, JSON.stringify(R)); }
    else { await p.waitForTimeout(+(opt.wait || 1500)); await p.screenshot({ path: `${dir}/${name}.jpg`, type: 'jpeg', quality: 88 }); } }
  console.log(await p.evaluate(() => { const G = window.__game, r = G.renderer.info.render; return `fps ${G.fps.toFixed(1)} calls ${r.calls} tris ${(r.triangles / 1e6).toFixed(2)}M`; }));
} finally { await b.close(); }
