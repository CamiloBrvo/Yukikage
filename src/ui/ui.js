// The interface: decides which screen is up, moves the camera of the title, and passes the frame on to the menus and the HUD.
//
// Listens to: progress ready state fatal prompt toast talk hurt combat death respawn draw climb mantle.   Emits: region{region, first}, ui{name}.
// prompt { text, key = 'interact', pos (world point) | null (low centre), more, hold 0..1, dim }     G.ui.hud.talk(text, who)     G.ui.hud.board({...})
import * as THREE from 'three';
import { Menu } from './menu.js';
import { Hud } from './hud.js';
import { Save } from './save.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), calm = matchMedia('(prefers-reduced-motion: reduce)');
class UI {
  constructor(G) {
    this.G = G; this.root = document.getElementById('ui'); this.save = new Save(G); this.hud = new Hud(this); this.shade(); this.menu = new Menu(this); this.t = 0; this.crane = null; this.region = null; this.regT = 0; const E = G.events, bar = this.root.querySelector('.ink'), O = window.__opening;
    E.on('progress', ({ k }) => { O?.progress(k); bar.setAttribute('aria-valuenow', Math.round(k * 100)); }); E.on('fatal', () => window.__fatal?.('Le jeu n’a pas pu démarrer. Rechargez la page pour réessayer.'));
    E.on('ready', () => this.ready()); E.on('state', s => this.state(s)); E.on('settings', () => this.apply()); addEventListener('pagehide', () => { if (this.live()) this.save.write(); }); document.addEventListener('visibilitychange', () => { if (document.hidden && this.live()) { this.save.write(); if (G.state === 'play' && !G.test) G.pause(); } });
  }
  shade() { const s = document.createElement('div'); s.className = 'shade'; this.root.prepend(s); }   // under the opening picture and the night
  live() { return this.started && !this.G.player?.dead; }
  ready() { const { G } = this, d = this.save.data; this.apply(); if (G.settings.weather !== 'auto') G.weather?.force(G.settings.weather, true); if (d.hours != null && !G.test) G.sky?.setHours(d.hours); if (G.sky && d.day) G.sky.day = d.day; }
  apply() { const { G } = this, S = G.settings; if (G.sky) G.sky.dayLength = (S.dayMinutes ?? 24) * 60; }
  // ------------------------------------------------------------------ screens
  state({ from, to }) {
    const { G } = this; this.root.dataset.screen = to; this.root.setAttribute('data-screen', to);
    if (from === 'loading') { this.root.querySelector('.ink')?.remove(); if (to === 'title') window.__opening?.ready(null, () => G.events.emit('ui', { name: 'open' })); } if (to === 'play') window.__opening?.close();
    if (to === 'title') { this.t = 0; this.started = false; this.menu.open(null); this.menu.trail = []; this.menu.open('title'); } else if (to === 'pause') { if (this.started) this.save.write(); this.menu.open(this.wantMap ? 'map' : 'pause'); this.wantMap = false; }
    else if (to === 'play') { G.freeCam = null; this.menu.open(null); G.input.pressed.clear(); G.input.down.clear(); this.started = true; G.canvas.focus?.({ preventScroll: true }); if (from === 'title') { this.region = null; this.regT = 2.2; } }
  }
  /** darkens the image, runs fn, lights it again */
  dip(fn, hold = 120) { if (this.dipping) return; this.dipping = true; this.root.classList.add('dip'); setTimeout(() => { try { fn(); } finally { setTimeout(() => { this.root.classList.remove('dip'); this.dipping = false; }, hold); } }, calm.matches ? 30 : 680); }
  begin(fresh) {
    if (this.dipping) return; const { G } = this, P = G.player; window.__opening?.close(); this.leaving = this.t; this.dip(() => {
      if (fresh) { if (this.save.exists) { this.save.clear(); this.hud.done = {}; this.hud.cur = null; G.sky?.setHours(16.5); if (G.sky) G.sky.day = 1; } const s = G.world.layout.spawn; P?.stow?.(); P?.teleport(s[0], undefined, s[2], s[3]); if (P) { P.health = P.maxHealth; P.stamina = 1; } }
      else if (this.save.data.pos && !this.played) { const [x, y, z] = this.save.data.pos; P?.teleport(x, y + .06, z, this.save.data.yaw); }
      this.played = true; this.leaving = null; G.start(); if (P && !calm.matches && !P.dead) this.arrive(P); });
  }
  arrive(P) { const back = V(-Math.sin(P.yaw), .5, -Math.cos(P.yaw)).normalize(), eye = V(P.pos.x, P.pos.y + 1.6, P.pos.z), hit = this.G.world.col.raycast(eye, back, 21), d = hit ? Math.max(0, hit.distance - .6) : 21; if (d < 4) return; this.crane = { t: 0, dur: 4.6, from: eye.clone().addScaledVector(back, d), side: V(Math.cos(P.yaw), 0, -Math.sin(P.yaw)).multiplyScalar(d * .12), at: V(P.pos.x, P.pos.y + 1.3, P.pos.z) }; }
  /** a narrow window (phone held upright) turns the title view towards the pavilion, which would be cut off */
  aim(l, p) { const o = this.G.world.layout.objects.pavilion_lake?.[0], k = Math.min(1, Math.max(0, (1.35 - this.G.camera.aspect) / .7)) * .8; if (!o || !k) return l; const d = V(o[0], 0, o[2]).sub(p).setY(0).normalize().multiplyScalar(Math.hypot(l.x - p.x, l.z - p.z)).add(p); l.x += (d.x - l.x) * k; l.z += (d.z - l.z) * k; return l; }
  resume(keep) { const { G } = this; if (G.state !== 'pause') return; if (keep && G.input.locked) G.setState('play'); else G.resume(); }
  quit() { this.dip(() => { this.G.quit(); }); }
  openMap() { const { G } = this; if (G.state !== 'play' || this.crane || G.player?.dead || this.dipping) return; this.mapSeen = this.wantMap = true; G.setState('pause'); G.events.emit('ui', { name: 'map' }); }
  // ------------------------------------------------------------------ frame
  update(dt) {
    const { G } = this, W = G.world; this.menu.update(dt); if (!W || !G.ready) return;
    if (G.state === 'title') { this.t += dt; const m = W.layout.menu, t = calm.matches ? 0 : this.t, a = Math.sin(t * .045), go = this.leaving != null ? Math.pow((this.t - this.leaving) / .7, 2) * 5 : 0; if (m) { const p = V(...m.pos), l = this.aim(V(...m.look), p), f = l.clone().sub(p).setY(0).normalize(), s = V(-f.z, 0, f.x); p.addScaledVector(s, a * 3.4).addScaledVector(f, go + Math.sin(t * .031) * 1.6); p.y += .25 + Math.sin(t * .06) * .22; l.addScaledVector(s, a * 1.4 - 15); G.freeCam = { pos: p.toArray(), look: l.toArray() }; } return; }
    if (G.state === 'pause') { if (this.menu.panel === 'pause' && (this.nowT = (this.nowT ?? 0) + dt) > 1) { this.nowT = 0; this.menu.now(); } return; } if (G.state !== 'play') return;
    if (G.settings.weather !== 'auto' && G.weather) { if (G.weather.name !== G.settings.weather) G.weather.force(G.settings.weather); G.weather.timer = 1e3; }
    const free = !G.test && !G.input.locked && !G.input.usingPad && !this.crane; this.freeT = free ? (this.freeT ?? 0) + dt : 0; if (this.freeT > 1.2) this.hud.say(this.hud.toast, 'Cliquez pour reprendre la vue', 'toastT', .4);   // the browser refused to hold the mouse
    if (this.crane) this.fly(dt); else if (this.view) this.hold(dt); this.places(dt); this.save.update(dt); this.hud.update(dt); this.root.classList.toggle('quiet', !!this.crane);
  }
  /** from high above down to the shoulder of the hero; any movement hurries it */
  fly(dt) { const c = this.crane, { G } = this, cam = G.camera, P = G.player; if (P.camera) P.camera.blend = 0; c.t += dt * (P.mag > .3 ? 2.6 : 1); const k = Math.min(1, c.t / c.dur), e = k * k * k * (k * (k * 6 - 15) + 10), to = cam.position.clone(), q = cam.quaternion.clone(); cam.position.lerpVectors(c.from, to, e).addScaledVector(c.side, Math.sin(e * Math.PI)); cam.lookAt(c.at.lerp(V(P.pos.x, P.pos.y + 1.3, P.pos.z), .1)); cam.quaternion.slerp(q, Math.pow(e, 3)); cam.updateMatrixWorld(); if (k >= 1) this.crane = null; }
  /** holds the camera on a composed view for `time` seconds, then hands it back; looking around or walking ends it */
  frame(pos, look, time) { if (this.G.world.col.clear(look, pos, { terrain: true, filter: i => i.kind !== 'belltower_a' })) this.view = { pos, look, time, t: 0, k: 0 }; }
  hold(dt) { const s = this.view, { G } = this, cam = G.camera, P = G.player; s.t += dt; if (P.mag > .3 || P.lockTarget || Math.abs(G.input.mx) + Math.abs(G.input.my) > 30) s.time = 0; s.k = Math.min(1, Math.max(0, s.k + (s.t < s.time ? dt / 1.1 : -dt / .9))); if (s.k <= 0 && s.t >= s.time) { this.view = null; return; } const e = s.k * s.k * (3 - 2 * s.k), q = cam.quaternion.clone(); cam.position.lerp(s.pos, e); cam.lookAt(s.look); const w = cam.quaternion.clone(); cam.quaternion.copy(q).slerp(w, e); if (e > .4) P.actor?.show?.(true); cam.updateMatrixWorld(); }
  places(dt) {
    if (this.crane || (this.regT -= dt) > 0) return; this.regT = .3; const p = this.G.player.pos, R = this.G.world.layout.regions ?? []; let b = null; for (const r of R) if (Math.hypot(p.x - r.x, p.z - r.z) < r.r + (r === this.region ? 5 : 0) && (!b || r.r < b.r)) b = r; if (b === this.region) return; this.region = b; if (!b) return;
    const first = !this.save.has('seen', b.id); this.save.add('seen', b.id); this.G.events.emit('region', { region: b, first }); if (first || !this.said) this.hud.place(b.name); this.said = true;
  }
}
export function create(G) { return new UI(G); }
