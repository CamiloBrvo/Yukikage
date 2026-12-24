// Boot and main loop. Each system is loaded on its own: if one breaks, the others still run and the error is logged.
import * as THREE from 'three';
import { Events } from './core/events.js';
import { Input } from './core/input.js';
import { QUAL, guessTier } from './core/quality.js';
import { loadWorld } from './core/world.js';

const params = new URLSearchParams(location.search), skip = (params.get('skip') || '').split(','), test = params.has('test');
const canvas = document.getElementById('view'), renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
const store = k => { try { return JSON.parse(localStorage.getItem('yukikage.' + k)); } catch { return null; } };
const settings = { quality: 'auto', music: .7, sfx: .9, sensitivity: 1, invertY: false, ...store('settings') };
const tier = QUAL[params.get('q')] ? params.get('q') : QUAL[settings.quality] ? settings.quality : guessTier(renderer);
/** shared game context, see docs/CONTRACT.md */
const G = {
  THREE, renderer, canvas, params, test, settings, quality: { ...QUAL[tier] }, scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(58, innerWidth / innerHeight, .08, 1400),
  events: new Events(), input: new Input(canvas), state: 'loading', dt: 0, now: 0, fps: 60, timeScale: 1, ready: false,
  world: null, sky: null, player: null, combat: null, life: null, interact: null, audio: null, ui: null, render: null,
  saveSettings() { try { localStorage.setItem('yukikage.settings', JSON.stringify(settings)); } catch { /* private mode */ } G.events.emit('settings', settings); },
  start() { G.setState('play'); G.input.lock(); }, pause() { if (G.state === 'play') { G.setState('pause'); G.input.unlock(); } }, resume() { G.setState('play'); G.input.lock(); }, quit() { G.setState('title'); G.input.unlock(); },
  setState(s) { const from = G.state; if (s === from) return; G.state = s; G.events.emit('state', { from, to: s }); },
};
window.__game = G; G.input.fake = test;
const SYSTEMS = [ // [name on G, module]; update order
  ['ui', () => import('./ui/ui.js')], ['audio', () => import('./audio/audio.js')], ['render', () => import('./render/render.js')],
  ['player', () => import('./player/player.js')], ['combat', () => import('./combat/combat.js')], ['life', () => import('./life/life.js')], ['interact', () => import('./ui/interact.js')], ['dojo', () => import('./dojo/dojo.js')] ];
const ORDER = ['dojo', 'interact', 'player', 'combat', 'life', 'render', 'audio', 'ui'];
async function make(name, load) { if (skip.includes(name)) return; try { const m = await load(); G[name] = await m.create(G); } catch (e) { console.error(`[system ${name}]`, e); } }

const resize = () => { renderer.setPixelRatio(Math.min(devicePixelRatio, G.quality.dpr)); renderer.setSize(innerWidth, innerHeight, false); G.camera.aspect = innerWidth / innerHeight; G.camera.updateProjectionMatrix(); G.render?.resize?.(); };
addEventListener('resize', resize); G.resize = resize;
const step = (name, dt) => { const s = G[name]; if (!s?.update) return; try { s.update(dt); } catch (e) { s.errors = (s.errors || 0) + 1; if (s.errors < 4) console.error(`[update ${name}]`, e); } };

let last = 0;
/** one frame of the whole game; tests may call it directly with a fixed dt */
G.frame = dt => {
  G.dt = dt; G.now += dt; const play = G.state === 'play', gdt = play || G.state === 'title' ? dt * G.timeScale : 0; G.input.begin(dt);
  if (play && G.input.hit('pause')) G.pause();
  for (const n of ORDER) if (n === 'ui' || n === 'audio' || n === 'render') step(n, n === 'render' ? gdt : dt); else if (play) step(n, gdt);
  if (G.freeCam) { const f = G.freeCam; G.camera.position.set(...f.pos); G.camera.lookAt(...f.look); G.camera.updateMatrixWorld(); }   // tests only
  if (G.world) G.world.update(gdt); G.input.end(); if (G.render?.render) G.render.render(); else renderer.render(G.scene, G.camera);
};
const loop = t => { requestAnimationFrame(loop); const raw = Math.min(.25, (t - last) / 1000 || .016); last = t; G.fps += (1 / raw - G.fps) * .05; if (!G.manual) G.frame(Math.min(raw, .05)); };

/** prepares the shaders of the scene in parallel while the opening picture stays alive; without this the first frame blocks the page. ?warm=0 leaves it out */
async function warm() {
  if (params.get('warm') === '0') return; const rt = G.render?.post?.rtS ?? null;
  try { G.camera.updateMatrixWorld(); renderer.setRenderTarget(rt); const done = renderer.compileAsync(G.scene, G.camera); renderer.setRenderTarget(null); const tex = new Set(), add = v => { if (v?.isTexture && !v.isRenderTargetTexture && v.image) tex.add(v); };
    G.scene.traverse(o => { for (const m of o.material ? [o.material].flat() : []) { for (const k in m) add(m[k]); for (const k in m.uniforms ?? {}) add(m.uniforms[k]?.value); } });
    let t = performance.now(); for (const v of tex) { renderer.initTexture(v); if (performance.now() - t > 10) { await new Promise(r => setTimeout(r)); t = performance.now(); } }   // a few textures at a time
    await Promise.race([done, new Promise(r => setTimeout(r, 20000))]); } catch (e) { renderer.setRenderTarget(null); console.warn('[warm]', e); }
}
(async () => {
  try {
    resize(); await make(...SYSTEMS[0]); await make(...SYSTEMS[1]);
    const progress = k => G.events.emit('progress', { k }); progress(.02);
    G.world = await loadWorld(G, k => progress(k * .85)); for (const s of SYSTEMS.slice(2)) await make(...s); progress(.98); resize(); await warm();
    G.input.onUnlock = () => { if (G.state === 'play' && !test) G.pause(); };
    requestAnimationFrame(loop); await new Promise(r => setTimeout(r, 60)); progress(1); G.ready = true; G.setState('title'); G.events.emit('ready');
    if (params.has('play')) G.start();
  } catch (e) { console.error('[boot]', e); document.body.dataset.error = String(e.stack || e); G.events.emit('fatal', { error: e }); }
})();
