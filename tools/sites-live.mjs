// The same as shot.mjs, with an unpublished landmarks_b.glb served in place of the public one: GLB=<file> node tools/sites-live.mjs <name> "<spec>" ...
// Screenshots of the real game on the GPU. The dev server must be running on :5190.
// node tools/shot.mjs <name> "<spec>" [<name> "<spec>" ...]     files go to docs/shots/<name>.jpg
// spec: "title" | "cam:x,y,z,lookx,looky,lookz" (free camera, y values above the ground when prefixed: cam+:) | "player:x,z,yaw" | any of them followed by ";h=18.5;w=snow;wait=800;eval=<js using G>"
// env: Q=low|medium|high, URLQ="&greybox&skip=audio", SIZE=1440x810
import { chromium } from 'playwright-core'; import fs from 'node:fs';
const args = process.argv.slice(2), [w, h] = (process.env.SIZE || '1440x810').split('x').map(Number); fs.mkdirSync('docs/shots', { recursive: true });
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
try {
  const p = await b.newPage({ viewport: { width: w, height: h } }), seen = new Set();
  p.on('console', m => { const t = m.text(); if (/error|warn/.test(m.type()) && !seen.has(t.slice(0, 90))) { seen.add(t.slice(0, 90)); console.log(`[${m.type()}]`, t.slice(0, 900)); } }); p.on('pageerror', e => console.log('[pageerror]', e.stack?.slice(0, 600)));
  if (process.env.GLB) await p.route(/landmarks_b\.glb/, r => r.fulfill({ body: fs.readFileSync(process.env.GLB), contentType: 'model/gltf-binary' }));
  await p.goto(`http://localhost:5190/?test&q=${process.env.Q || 'high'}${process.env.URLQ || ''}`); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 60000 });
  const err = await p.evaluate(() => document.body.dataset.error); if (err) { console.log('BOOT ERROR', err); process.exitCode = 1; }
  else { for (let i = 0; i < args.length; i += 2) { const [name, spec] = [args[i], args[i + 1]], cut = spec.indexOf(';eval='), [head, ...o] = (cut < 0 ? spec : spec.slice(0, cut)).split(';'), opt = Object.fromEntries(o.map(s => [s.slice(0, s.indexOf('=')), s.slice(s.indexOf('=') + 1)])); if (cut >= 0) opt.eval = spec.slice(cut + 6);   // eval comes last and may contain ;
      await p.evaluate(([head, opt]) => { const G = window.__game, W = G.world; if (head === 'title') { G.freeCam = null; G.setState('title'); } else { if (G.state !== 'play') G.start(); const [k, v] = head.split(':'), n = v.split(',').map(Number);
          if (k === 'player') { G.freeCam = null; G.player.teleport(n[0], undefined, n[1]); G.player.yaw = n[2] || 0; G.player.camYaw = (n[2] || 0) + Math.PI; } else { const g = k === 'cam+' ? [W.height(n[0], n[2]), W.height(n[3], n[5])] : [0, 0]; G.freeCam = { pos: [n[0], n[1] + g[0], n[2]], look: [n[3], n[4] + g[1], n[5]] }; } }
        if (opt.h) G.sky?.setHours?.(+opt.h); if (opt.w) G.weather?.force?.(opt.w, true); if (opt.eval) new Function('G', opt.eval)(G); }, [head, opt]);
      await p.waitForTimeout(+(opt.wait || 900)); await p.screenshot({ path: `docs/shots/${name}.jpg`, type: 'jpeg', quality: 88 }); }
    console.log(await p.evaluate(() => { const G = window.__game, r = G.renderer.info.render; return `fps ${G.fps.toFixed(1)} calls ${r.calls} tris ${(r.triangles / 1e6).toFixed(2)}M`; })); }
} finally { await b.close(); }
