// Lab of the gestures: the same moment of the game before and after a change of the clips, of src/player or of the patches below, which belong to files of other teams.
//   tools/slot.sh node tools/anims-lab.mjs run <script.mjs> [args]     script: export default async ({ p, shot, sheet, args }) => {...}   (window.T holds the helpers written in help())
//   node tools/anims-lab.mjs check | print | apply                     do the patches still fit the files on disk ; print them ; write them into the files (their owners or the integrator only)
// env: PATCH=1 serves the patched files (nothing is written)   BEFORE=<dir> serves <dir>/player/*.js, <dir>/life/*.js and <dir>/models/* in place of the live ones   MODELS=<dir> other anims*.glb/json   OUT=<dir>   SIZE Q SKIP
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { PATCHES } from './anims-patches.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), env = process.env, [cmd, ...rest] = process.argv.slice(2);
/** served: vite has rewritten the imports, so patches of import lines are matched on their tail */
function patched(file, t, served = false) { for (const p of PATCHES) { if (p.file !== file) continue; let { find, put } = p; if (served && p.imports) { t = p.served(t); continue; } const n = t.split(find).length - 1; if (n !== 1) throw new Error(`${file}: found ${n} times: ${find.slice(0, 90)}`); t = t.replace(find, () => put); } return t; }
if (cmd === 'check' || cmd === 'apply') { // everything is patched in memory first: either all the files change, or none
  const out = [...new Set(PATCHES.map(p => p.file))].map(f => [f, patched(f, fs.readFileSync(path.join(ROOT, f), 'utf8'))]), next = path.join(ROOT, 'tools/anims-next');
  for (const [f, t] of out) { if (cmd === 'apply') fs.writeFileSync(path.join(ROOT, f), t); console.log(f, 'ok'); }
  // the clip of the potter fits the seat of hand.js only: it goes live with the patches, not before
  if (cmd === 'apply' && fs.existsSync(next)) for (const f of fs.readdirSync(next)) { const to = path.join(ROOT, 'public/models', f); fs.copyFileSync(path.join(next, f), to + '.new'); fs.renameSync(to + '.new', to); console.log('public/models/' + f, 'ok'); }
}
else if (cmd === 'print') { let n = 0; for (const p of PATCHES) console.log(`**${++n}. ${p.file}** ${p.why}\n\nFind (once):\n\`\`\`js\n${p.find}\n\`\`\`\nReplace with:\n\`\`\`js\n${p.put}\n\`\`\`\n`); }
else if (cmd === 'run') await run();
else console.log(fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n').filter(l => l.startsWith('//')).join('\n'));

async function run() {
  const { chromium } = await import('playwright-core'), [w, h] = (env.SIZE || '960x540').split('x').map(Number), out = env.OUT || path.join(ROOT, 'docs/shots'); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] }), late = setTimeout(() => { console.log('too long'); b.close().finally(() => process.exit(2)); }, +(env.MAX || 240) * 1000); late.unref();
  try {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 }), seen = new Set(); p.on('console', m => { const t = m.text(); if (/error|warn/.test(m.type()) && !/404|WebSocket|\[vite\]|GPU stall/.test(t) && !seen.has(t.slice(0, 80))) { seen.add(t.slice(0, 80)); console.log(`[${m.type()}]`, t.slice(0, 500)); } }); p.on('pageerror', e => console.log('[pageerror]', e.stack?.slice(0, 500)));
    await p.routeWebSocket(/.*/, () => { });
    const js = (f, body) => ({ contentType: 'text/javascript', headers: { 'cache-control': 'no-store' }, body });
    if (env.PATCH) for (const f of new Set(PATCHES.map(q => q.file))) await p.route(u => u.pathname === '/' + f, async r => { const res = await r.fetch(); await r.fulfill(js(f, patched(f, await res.text(), true))); });
    if (env.BEFORE) { const three = (await (await fetch('http://localhost:5190/src/player/pose.js')).text()).match(/from ["']([^"']*three[^"']*)["']/)[1]; for (const d of ['player', 'life']) await p.route(u => u.pathname.startsWith(`/src/${d}/`), async r => { const f = path.join(env.BEFORE, d, path.basename(new URL(r.request().url()).pathname)); if (!fs.existsSync(f) || /three\/addons|import\.meta/.test(fs.readFileSync(f, 'utf8'))) return r.fallback(); await r.fulfill(js(f, fs.readFileSync(f, 'utf8').replace(/from 'three'/g, `from '${three}'`))); }); }
    const M = env.MODELS || (env.BEFORE && path.join(env.BEFORE, 'models')); if (M) await p.route(/\/models\/[^/]+$/, r => { const f = path.join(M, path.basename(new URL(r.request().url()).pathname)); return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith('json') ? 'application/json' : 'model/gltf-binary' }) : r.fallback(); });
    await p.goto(`http://localhost:5190/?test&q=${env.Q || 'high'}&skip=${env.SKIP ?? 'audio'}`); await p.waitForFunction(() => window.__game?.ready || document.body.dataset.error, null, { timeout: 120000 }); const err = await p.evaluate(() => document.body.dataset.error); if (err) throw new Error(err);
    await p.addStyleTag({ content: 'body *:not(#view) { visibility: hidden !important } #view { visibility: visible !important }' }); await p.evaluate(help);
    const shot = async (n, clip) => { await p.evaluate(() => T.show()); const f = path.join(out, n + '.jpg'); await p.screenshot({ path: f, type: 'jpeg', quality: 88, ...(clip ? { clip } : {}) }); return f; };
    /** several pictures side by side: list = [[label, base64 jpeg]] */
    const sheet = async (n, list, cols = 4, cw = 480) => { const url = await p.evaluate(async ([l, cols, cw]) => { const I = []; for (const [, d] of l) { const im = new Image(); im.src = 'data:image/jpeg;base64,' + d; await im.decode(); I.push(im); } const ch = Math.round(cw * I[0].height / I[0].width), c = document.createElement('canvas'); c.width = Math.min(cols, I.length) * cw; c.height = Math.ceil(I.length / cols) * ch; const x = c.getContext('2d'); x.font = '14px sans-serif'; I.forEach((im, i) => { const X = i % cols * cw, Y = (i / cols | 0) * ch; x.drawImage(im, X, Y, cw, ch); x.fillStyle = '#000'; x.fillText(l[i][0], X + 7, Y + 17); x.fillStyle = '#fff'; x.fillText(l[i][0], X + 6, Y + 16); }); return c.toDataURL('image/jpeg', .87); }, [list, cols, cw]); fs.writeFileSync(path.join(out, n + '.jpg'), Buffer.from(url.split(',')[1], 'base64')); };
    const grab = async clip => { await p.evaluate(() => T.show()); return (await p.screenshot({ type: 'jpeg', quality: 88, ...(clip ? { clip } : {}) })).toString('base64'); };
    await (await import(pathToFileURL(path.resolve(rest[0])))).default({ p, shot, sheet, grab, args: rest.slice(1), env });
  } finally { clearTimeout(late); await b.close(); }
}

/** runs in the page: time by hand, houses in their own axes (x right, y inwards, z up as in Blender), people by name */
function help() {
  const G = window.__game, W = G.world, V3 = G.THREE.Vector3, real = G.render.render.bind(G.render), nap = () => new Promise(r => setTimeout(r, 0)); G.manual = true; G.render.render = () => { }; if (G.state !== 'play') G.start();
  const T = window.T = { G, W, obj: null,
    show() { G.frame(1e-5); real(); }, run: async (s, each) => { const n = Math.round(s * 60); for (let i = 0; i < n; i++) { G.frame(1 / 60); each?.(i / 60); if (i % 30 === 0) await nap(); } },
    hour(h, w = 'clear') { G.sky.setHours(h); G.weather?.force?.(w, true); },
    /** the n-th house of a kind (1 = first) */
    house(name, n = 1) { return T.obj = W.objects.filter(o => o.name === name)[n - 1]; },
    at(x, y, z, o = T.obj) { const c = Math.cos(o.ry), s = Math.sin(o.ry), q = -y; return new V3(o.pos.x + c * x + s * q, o.pos.y + z, o.pos.z - s * x + c * q); }, local(p, o = T.obj) { const c = Math.cos(o.ry), s = Math.sin(o.ry), dx = p.x - o.pos.x, dz = p.z - o.pos.z; return [c * dx - s * dz, -(s * dx + c * dz), p.y - o.pos.y].map(v => +v.toFixed(2)); },
    cam(a, b) { G.freeCam = { pos: a.toArray ? a.toArray() : a, look: b.toArray ? b.toArray() : b }; }, lens(a, b, hero = [0, -7, 0]) { T.cam(T.at(...a), T.at(...b)); const q = T.at(...hero); G.player.teleport(q.x, undefined, q.z); G.player.actor.root.visible = false; },
    who(id) { return G.life.npcs.find(n => n.id === id || n.name === id); },
    /** a view of somebody: angle round him from his front, distance, height of the lens and of the point looked at */
    see(n, a = .6, d = 1.8, h = 1.1, t = .55, hero = 9) { const y = n.yaw + a; T.cam([n.pos.x + Math.sin(y) * d, n.pos.y + h, n.pos.z + Math.cos(y) * d], [n.pos.x, n.pos.y + t, n.pos.z]); G.player.actor.root.visible = false; },
    inHouse(o = T.obj) { return G.life.npcs.filter(n => n.inside && n.spot?.house?.obj === o).map(n => `${n.id}:${n.clip}@${T.local(n.pos, o)}`); },
  };
}
