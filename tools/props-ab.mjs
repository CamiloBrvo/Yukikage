// Same cameras, chosen models: any GLB found in $GLB replaces the published one (nothing is written there). HUD hidden.
// GLB=<folder> OUT=<folder> tools/slot.sh node tools/props-ab.mjs <name> "<spec>" ...
// spec: "player:x,z,yaw" | "cam+:x,y,z,lx,ly,lz" (y above ground) | "in:house,n,x,y,z,lx,ly,lz" (house frame, Blender axes) | "stand:house,n,x,y,z,yaw" (hero in the house) ; h=10;w=clear;wait=900;ms=1 (frame time)
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const a = process.argv.slice(2), dir = process.env.OUT || 'docs/shots', glb = process.env.GLB, [w, h] = (process.env.SIZE || '1280x720').split('x').map(Number); fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
try { const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: +(process.env.DPR || 1) }); p.on('pageerror', e => console.log('[pageerror]', e.message));
  if (glb) await p.route(/\/models\/\w+\.glb/, r => { const f = `${glb}/${new URL(r.request().url()).pathname.split('/').pop()}`; return fs.existsSync(f) ? (console.log('swapped', f.split('/').pop()), r.fulfill({ body: fs.readFileSync(f), contentType: 'model/gltf-binary' })) : r.continue(); });
  await p.goto('http://localhost:5190/?test&q=high&skip=audio,combat'); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 90000 }); const err = await p.evaluate(() => document.body.dataset.error); if (err) throw new Error(err);
  await p.evaluate(() => { const G = window.__game; G.start(); });
  for (let i = 0; i + 1 < a.length; i += 2) { const [head, ...o] = a[i + 1].split(';'), opt = Object.fromEntries(o.map(s => s.split('=')));
    await p.evaluate(([head, o]) => { const G = window.__game, W = G.world, V = G.player.pos.constructor, [k, v] = head.split(':'), n = v.split(','), f = n.map(Number); G.settings.minimap = 'none'; G.freeCam = null; G.sky.setHours(+(o.h ?? 10)); G.weather.force(o.w ?? 'clear', true); for (const e of document.body.children) if (e !== G.canvas && !e.contains(G.canvas) && !/SCRIPT|STYLE/.test(e.tagName)) e.style.visibility = 'hidden';
      if (k === 'player') { G.player.teleport(f[0], undefined, f[1]); G.player.yaw = f[2]; G.player.camYaw = f[2] + Math.PI; }
      else if (k === 'cam+') G.freeCam = { pos: [f[0], f[1] + W.height(f[0], f[2]), f[2]], look: [f[3], f[4] + W.height(f[3], f[5]), f[5]] };
      else { const q = W.objects.find(q => q.name === n[0] && q.i === f[1] - 1), at = (x, y, z) => new V(x, z, -y).applyMatrix4(q.matrix); const c = at(f[2], f[3], f[4]);
        if (k === 'stand') { const d = new V(Math.sin(f[5]), 0, Math.cos(f[5])).transformDirection(q.matrix); G.player.teleport(c.x, c.y, c.z); G.player.yaw = Math.atan2(d.x, d.z); G.player.camYaw = G.player.yaw + Math.PI; }
        else { const s = at(1.2, -1.2, .5); G.player.teleport(s.x, s.y, s.z); G.freeCam = { pos: c.toArray(), look: at(f[5], f[6], f[7]).toArray() }; } } }, [head, opt]);
    await p.waitForTimeout(+(opt.wait || 1500)); const t = opt.ms ? await p.evaluate(() => new Promise(r => { const a = []; let l = performance.now(); const f = q => { a.push(q - l); l = q; a.length < 90 ? requestAnimationFrame(f) : r(a.slice(5).sort((x, y) => x - y)[42].toFixed(1)); }; requestAnimationFrame(f); })) : '';
    await p.screenshot({ path: `${dir}/${a[i]}.jpg`, type: 'jpeg', quality: 88 }); console.log(a[i], t && `median ${t} ms`, await p.evaluate(() => { const G = __game, r = G.renderer.info.render, q = G.player.pos; return `calls ${r.calls} tris ${(r.triangles / 1e6).toFixed(2)}M hero ${q.x.toFixed(1)},${q.y.toFixed(1)},${q.z.toFixed(1)} room ${G.player.room ? 'yes' : 'no'}`; })); }
} finally { await b.close(); }
