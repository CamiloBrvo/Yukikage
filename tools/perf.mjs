// Frame time of the whole game at the places the budget names, with the hero's own camera: node tools/perf.mjs [out.json] ["filter"]
// frame = G.frame() followed by a one-pixel read (the CPU part and the GPU part one after the other, so never faster than what a player gets); cpu = G.frame() alone; raf = interval between real frames (capped at 60 Hz).
// env: Q=low|medium|high, DPR=1.5, N=frames per view, MODES=day,dusk,night, SHOTS=folder, SRC=folder with another src/ to serve in place of the live one (before / after on the same machine load), EVAL=js run after boot
import { chromium } from 'playwright-core'; import fs from 'node:fs'; import path from 'node:path';
import { PLACES } from './perf-places.mjs';
const MODES = { day: [10, 'clear'], dusk: [17.6, 'clear'], night: [21.5, 'snow'] }, use = (process.env.MODES || 'day,dusk,night').split(','), [out, filter] = process.argv.slice(2), N = +(process.env.N || 70), SRC = process.env.SRC;
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-frame-rate-limit'] }), res = {};
try {
  const p = await b.newPage({ viewport: { width: 1440, height: 810 }, deviceScaleFactor: +(process.env.DPR || 1.5) }), seen = new Set();
  p.on('console', m => { const t = m.text(); if (/error|warn/.test(m.type()) && !seen.has(t.slice(0, 90))) { seen.add(t.slice(0, 90)); console.log(`[${m.type()}]`, t.slice(0, 500)); } }); p.on('pageerror', e => console.log('[pageerror]', e.stack?.slice(0, 500)));
  await p.goto(`http://localhost:5190/?test&q=${process.env.Q || 'high'}`); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 90000 }); if (process.env.EVAL) await p.evaluate(s => new Function('G', s)(window.__game), process.env.EVAL);
  for (const mode of use) for (const [name, at] of Object.entries(PLACES)) { if (filter && !new RegExp(filter).test(name)) continue;
    const r = await p.evaluate(async ([at, [h, w], N]) => {
      const G = window.__game, W = G.world, gl = G.renderer.getContext(), px = new Uint8Array(4), flush = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; G.manual = false; if (G.state !== 'play') G.start(); G.freeCam = null; G.sky.setHours(h); G.weather.force(w, true); const P = G.player; let yaw;
      for (const d of W.doors) if (d.open || d.target) d.toggle(0);
      if (typeof at === 'string') { const [k, i] = at.split(':'), o = W.objects.find(o => o.name === k && o.i === +i), r = W.rooms.find(r => r.obj === o); P.teleport(r.center.x, r.center.y - r.half.y + .1, r.center.z); yaw = r.ry + .6; } else { P.teleport(at[0], undefined, at[1]); yaw = at[2]; }
      P.yaw = yaw; P.camYaw = yaw + Math.PI; P.health = P.maxHealth; await new Promise(r => setTimeout(r, 1100)); const raf = []; let l = performance.now(); for (let i = 0; i < 40; i++) { await new Promise(r => requestAnimationFrame(r)); const n = performance.now(); raf.push(n - l); l = n; }
      G.manual = true; const f = [], c = []; for (let i = 0; i < N; i++) { const a = performance.now(); G.frame(1 / 60); const m = performance.now(); flush(); f.push(performance.now() - a); c.push(m - a); if (i % 10 === 9) await new Promise(r => setTimeout(r, 10)); } G.manual = false; const q = (a, k) => +a.slice().sort((x, y) => x - y)[Math.floor(a.length * k)].toFixed(1), i = G.renderer.info.render;
      return { med: q(f, .5), p20: q(f, .2), p95: q(f, .95), cpu: q(c, .5), raf: q(raf, .5), calls: i.calls, tris: +(i.triangles / 1e6).toFixed(2), room: !!P.room };
    }, [at, MODES[mode], N]); res[`${name}/${mode}`] = r; console.log(`${name}/${mode}`.padEnd(20), `frame ${r.med} (p20 ${r.p20}, p95 ${r.p95})  cpu ${r.cpu}  raf ${r.raf}  calls ${r.calls}  tris ${r.tris}M${r.room ? '  [room]' : ''}`);
    if (process.env.SHOTS) { fs.mkdirSync(process.env.SHOTS, { recursive: true }); await p.screenshot({ path: path.join(process.env.SHOTS, `${name}_${mode}.jpg`), type: 'jpeg', quality: 80 }); } }
  if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
} finally { await b.close(); }
