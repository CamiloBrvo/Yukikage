// Finds the best thing within reach and lets the hero use it (G.interact).
//
// A target is { pos, reach, verb | verb(), run(player), ok?(player), weight, room, own (collision item owner ignored by the line of sight) }.
// Other systems add theirs with G.interact.add(target), or through G.life.interactables [{ pos, label, verb, run(player) }].
// Longer actions first walk the hero to a spot (approach), which any movement of the player cancels.
// More fields, used by src/play (docs/ACTS.md): again { verb, run, ok? } = the same key held .38 s ; uses { kind: { verb, run(player, item), ok? } } = what the thing in the hand does here ; learn: true = after three times only the key is shown ; swim: true = offered to a swimmer too, side() = metres from its rim (jump works there).
// Targets lie on a grid of 12 m: remove(t) takes one away, a target that moves is removed and added again.
import * as THREE from 'three';
import { BellWave } from './bellwave.js';
import { Play } from '../play/play.js';
import { Grid } from '../play/util.js';
import { SIGNS, JIZO, PRAY, WELL, TEA, BELL, pick } from './texts.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z), yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z), chest = V(), dir = V();
/** local offset (x, z in the object's own axes) -> world point */
const off = (o, x, z, y = 0) => V(o.pos.x + Math.cos(o.ry) * x * o.s + Math.sin(o.ry) * z * o.s, o.pos.y + y * o.s, o.pos.z - Math.sin(o.ry) * x * o.s + Math.cos(o.ry) * z * o.s);
const HOLD = .38, HOURS = 1.9;   // hours of the day per second while E is held

class Interact {
  constructor(G) { this.G = G; this.list = []; this.grid = new Grid(12); this.press = null; this.current = null; this.walk = null; this.t = 0; this.held = 0; this.waiting = false; this.seat = null; this.wave = new BellWave(G); this.collect(); G.events.on('state', ({ to }) => { if (to !== 'play') { this.waiting = false; this.held = 0; } if (to === 'title') this.clear(); }); }
  add(t) { this.list.push(t); t.cell = this.grid.add(t.pos, t); return t; }
  remove(t) { const i = this.list.indexOf(t); if (i < 0) return; this.list.splice(i, 1); this.grid.remove(t.cell, t); if (this.current === t) { this.current = null; this.t = 0; } }
  emit(n, d) { this.G.events.emit(n, d); }
  say(text, time) { this.G.ui?.hud?.talk?.(text, null, time) ?? null; }

  // ------------------------------------------------------------------ what the world offers
  collect() {
    const { G } = this, W = G.world, room = p => W.roomAt(p) ?? null, npcs = W.layout.npcs ?? [];
    for (const d of W.doors) this.add({ kind: 'door', pos: d.center.clone(), reach: 1.75, own: d.obj, ref: d, weight: -.35, verb: () => d.target ? 'Fermer' : 'Ouvrir', ok: P => !d.target || flat(P.pos, d.center) > .62, run: P => this.door(P, d) });
    for (const l of W.lamps) if (l.obj.name !== 'bridge_section') this.add({ kind: 'lamp', pos: l.pos.clone(), reach: l.fire ? 1.9 : 1.55, low: 2.75, own: l.obj, room: room(l.pos), ref: l, weight: l.fire ? .45 : .3, verb: () => l.on ? (l.fire ? 'Étouffer le feu' : 'Éteindre') : l.fire ? 'Raviver le feu' : 'Allumer', run: P => this.lamp(P, l) });
    for (const a of W.anchors) if (/^anchor_sit/.test(a.name) && a.obj.name !== 'bench_a') { const r = room(V(a.pos.x, a.pos.y + .7, a.pos.z)), tea = !!r && /machiya|minka|teahouse/.test(a.obj.name), verb = /pavilion/.test(a.obj.name) ? 'Contempler le lac' : !r ? 'S’asseoir' : /machiya/.test(a.obj.name) ? 'S’asseoir à table' : /minka/.test(a.obj.name) ? 'S’asseoir près du foyer' : /teahouse/.test(a.obj.name) ? 'S’installer au kotatsu' : 'S’asseoir'; this.add({ kind: 'sit', pos: V(a.pos.x, a.pos.y + .35, a.pos.z), reach: 1.7, own: a.obj, room: r, weight: .1, verb, ok: P => this.freeSeat(a.pos), run: P => this.sit(P, a.pos, a.ry, { tea }) }); }
    for (const o of W.objects) switch (o.name) {
      case 'bench_a': for (const x of [-.42, .42]) { const p = off(o, x, 0); if (npcs.some(n => Math.hypot(n.x - p.x, n.z - p.z) < .7)) continue; this.add({ kind: 'bench', pos: off(o, x, 0, .5), reach: 1.6, own: o, weight: .15, verb: 'S’asseoir', ok: () => this.freeSeat(p), run: P => this.bench(P, o, x) }); } break;
      case 'offering_a': this.add({ kind: 'pray', pos: off(o, 0, 0, .9), reach: 2, own: o, weight: 0, verb: 'Se recueillir', run: P => this.pray(P, o, .95, PRAY) }); break;
      case 'jizo_a': this.add({ kind: 'jizo', pos: off(o, 0, 0, .75), reach: 1.6, own: o, weight: .1, verb: 'S’incliner', run: P => this.pray(P, o, .8, JIZO) }); break;
      case 'well_a': this.add({ kind: 'well', pos: off(o, 0, 0, 1), reach: 2.1, own: o, weight: 0, verb: 'Boire', run: P => this.drink(P, o) }); break;
      case 'signpost_a': this.add({ kind: 'sign', pos: off(o, 0, .1, 1.45), reach: 2, own: o, weight: 0, verb: 'Lire', ok: P => { const f = off(o, 0, 1); return (P.pos.x - o.pos.x) * (f.x - o.pos.x) + (P.pos.z - o.pos.z) * (f.z - o.pos.z) > -.1; }, run: P => this.read(P, o) }); break;
      case 'belltower_a': this.add({ kind: 'bell', pos: off(o, .9, .05, 2.2), reach: 2.4, own: o, weight: -.1, verb: 'Sonner la cloche', ok: P => { const s = off(o, .98, .58), y = W.col.ground(s.x, o.pos.y + 1.4, s.z, .5, 3)?.point.y; return y === undefined || P.pos.y > y - .45; }, run: P => this.bell(P, o) }); break;
    }
  }
  freeSeat(p) { for (const n of this.G.life?.interactables ?? []) if (n.pos && flat(n.pos, p) < .6) return false; return true; }

  // ------------------------------------------------------------------ choice
  best(P, swim = false) {
    const W = this.G.world, p = P.pos, cy = P.camYaw + Math.PI, room = P.room ?? null, found = []; chest.set(p.x, p.y + 1.25, p.z);
    const item = this.play?.hand ?? null, both = item?.def.side === 'RL', look = (t, life) => {
      if (swim && !t.swim) return; const use = item && this.use(t, P); if (!use && ((t.uses && !t.verb) || (both && !life && !/^(door|take)$/.test(t.kind)))) return; const reach = t.reach ?? 2, dx = t.pos.x - p.x, dz = t.pos.z - p.z; if (Math.abs(dx) > reach || Math.abs(dz) > reach) return; const d = Math.hypot(dx, dz), dy = t.pos.y - p.y; if (d > reach || dy < -.6 || dy > (t.low ?? 2.8)) return; if (t.room !== undefined && t.room !== room) return; if (!use && t.ok && !t.ok(P)) return;
      const a = Math.atan2(dx, dz), f = Math.max(Math.cos(wrap(a - P.yaw)), Math.cos(wrap(a - cy)) - .1); if (d > .55 && f < .25) return; found.push([d * .8 + (1 - f) * 1.1 + (use ? -.4 : t.weight ?? (life ? -.2 : 0)), t]); };
    this.grid.near(p, 3.2, t => { look(t); }); for (const t of this.G.life?.interactables ?? []) if (t?.pos && t.run && t.enabled !== false) look(t, true);
    found.sort((a, b) => a[0] - b[0]); for (const [s, t] of found) { if (t === this.current && found[0][0] > s - .12) return t; dir.copy(t.pos).sub(chest); const l = dir.length(); if (l < .35 || !W.col.raycast(chest, dir.divideScalar(l).clone(), l - .25, { terrain: false, filter: i => i.ref !== t.own && !(i.ref?.obj && i.ref.obj === t.own) })) return t; } return null;
  }
  /** what the thing in the hand does with t, or null */
  use(t, P) { const it = this.play?.hand, u = it && t.uses?.[it.kind]; return u && (!u.ok || u.ok(P, it)) ? u : null; }
  word(t, v) { v = (typeof v === 'function' ? v() : v) || 'Interagir'; return t.learn && (this.play?.data?.verbs[v] ?? 0) >= 3 ? '\u200b' : v; }
  learnt(v) { v = typeof v === 'function' ? v() : v; const d = this.play?.data?.verbs; if (d && v) d[v] = Math.min(9, (d[v] ?? 0) + 1); }
  /** does the first or the second use of a target. Things that need both hands free first lay down what is held */
  go(t, P, again = false) {
    const it = this.play?.hand, u = again ? null : this.use(t, P), a = again && t.again; if (u) { this.learnt(u.verb); return u.run(P, it); } if (t.learn) this.learnt(a ? a.verb : t.verb);
    const run = () => a ? a.run(P) : t.run(P); if (it && !/^(door|lamp|sign|take|chat)$/.test(t.kind ?? 'chat')) return this.play.hands.lay(run); run();
  }
  show(p) { if (!p && !this.shown) return; this.shown = !!p; this.emit('prompt', p); }
  clear() { this.current = null; this.press = null; this.walk = null; this.waiting = false; this.show(null); }

  update(dt) {
    const { G } = this, P = G.player, I = G.input; this.wave.update(dt); if (!P?.pos) return; if (this.play?.update(dt)) { this.current = null; this.press = null; return; } const steer = Math.hypot(I.move.x, I.move.y) > .3;
    if (this.leave) { const L = this.leave; L.t += dt; P.pos.addScaledVector(L.dir, .62 * dt / .55); if (L.t > .55) this.leave = null; }
    if (P.seat) return this.seated(dt, P, I); if (this.seat) this.rise(P);
    if (this.walk) { if (steer || I.hit('jump') || I.hit('dodge') || I.hit('attack') || P.dead || P.lockTarget) { this.walk = null; P.cancelAction?.(); } else return this.approachStep(dt, P, I); }
    const swim = P.state === 'swim', able = (swim || P.state === 'ground') && !P.busy && !P.dead && !P.lockTarget && !P.fighting && !this.tension && !P.script && !G.ui?.crane && !G.ui?.view; if (!able) { this.current = null; this.press = null; this.show(null); return; }
    if ((this.t -= dt) <= 0) { this.t = .08; this.current = this.best(P, swim); } const it = this.play?.hand, board = G.ui?.hud?.boardAt; if (this.press) return this.pressing(dt, P, I);
    const t = this.current ?? (it && !board ? this.play.hands.self() : null); if (!t) { const h = it && !board ? this.play.hands.hint() : null; this.show(board ? { text: 'Refermer', pos: null } : h); if (I.hit('interact') && !G.ui?.hud?.closeBoard?.() && it) this.play.hands.free(); return; }
    const reading = t.kind === 'sign' && board, u = it && this.use(t, P), a = !u && t.again && (!t.again.ok || t.again.ok(P)) ? t.again : null; this.show({ text: reading ? 'Refermer' : this.word(t, u ? u.verb : t.verb ?? t.label), more: a && !reading ? this.word(t, a.verb).replace('\u200b', '') : '', pos: t.pos });
    if (swim && I.hit('jump') && t.side?.() < .7) return this.go(t, P); if (I.hit('interact')) { if (G.ui?.hud?.closeBoard?.() && reading) return; this.t = 0; if (a) { this.press = { t, a, h: 0 }; return; } this.go(t, P); this.show(null); }
  }

  /** a target with two uses: short = the first, held = the second */
  pressing(dt, P, I) {
    const p = this.press; if (I.is('interact')) { p.h += dt; if (p.h < HOLD) return this.show({ text: this.word(p.t, p.t.verb), more: this.word(p.t, p.a.verb), pos: p.t.pos, hold: p.h / HOLD }); this.press = null; this.go(p.t, P, true); return this.show(null); }
    this.press = null; this.go(p.t, P); this.show(null);
  }

  // ------------------------------------------------------------------ walking to a spot
  /** walks to `spot`, turns to `yaw`, then calls fn. Gives up quietly when something is in the way. */
  approach(P, spot, yaw, fn, near = .16) { if (P.armed) P.sheathe?.(); this.walk = { spot, yaw, fn, t: 0, near, stuck: 0, last: 9, via: this.detour(P.pos, spot) }; this.show(null); }
  /** one point to go round by when something stands in the straight way, else null */
  detour(a, b) {
    const col = this.G.world.col, folk = (this.G.life?.npcs ?? []).filter(n => n.pos && flat(n.pos, a) < 6), free = (p, q) => { const d = flat(p, q), n = Math.ceil(d / .25); for (let i = 1; i < n; i++) { const k = i / n, x = p.x + (q.x - p.x) * k, z = p.z + (q.z - p.z) * k; if (d * (1 - k) < .35) break; const y = col.ground(x, a.y + .4, z, .5, 1.2)?.point.y; if (y === undefined || Math.abs(y - a.y) > .5 || col.capsule(V(x, y + .5, z), .26, 1).length || folk.some(n => Math.hypot(n.pos.x - x, n.pos.z - z) < .55)) return false; } return true; };
    const d = flat(a, b); if (d < .7 || free(a, b)) return null; const nx = (b.z - a.z) / d, nz = -(b.x - a.x) / d; for (const s of [.7, 1.1, 1.6, 2.2]) for (const k of [.5, .25, .8]) for (const m of [1, -1]) { const v = V(a.x + (b.x - a.x) * k + nx * s * m, a.y, a.z + (b.z - a.z) * k + nz * s * m); if (free(a, v) && free(v, b)) return v; } return null;
  }
  approachStep(dt, P, I) {
    const w = this.walk; if (w.via && flat(P.pos, w.via) < .3) { w.via = null; w.t = w.stuck = 0; w.last = 9; } const to = w.via ?? w.spot, d = flat(P.pos, to) + (w.via ? w.near : 0); w.t += dt; w.stuck = w.last - d < .15 * dt ? w.stuck + dt : 0; w.last = d; I.move.x = I.move.y = 0;
    if (!w.turn && d > w.near && w.t < 3.2 && w.stuck < .5) { const a = yawTo(P.pos, to), k = Math.min(.55, .25 + d * .5), fx = -Math.sin(P.camYaw), fz = -Math.cos(P.camYaw), x = Math.sin(a), z = Math.cos(a); I.move.x = (x * -fz + z * fx) * k; I.move.y = (x * fx + z * fz) * k; return; }
    if (!w.turn) { if (w.via || d > .75) { this.walk = null; return; } w.turn = .001; P.face(w.yaw, .3); } w.turn += dt; if (w.turn > .3 && Math.abs(wrap(P.yaw - w.yaw)) > .12 && w.turn < .9) P.face(w.yaw, .12); else if (w.turn > .3 && !(P.drawing && w.turn < 2)) { this.walk = null; w.fn(); }
  }
  act(P, clip, o = {}) { const h = P.playAction(clip, { state: 'ground', move: 0, fade: .18, ...o }); return h; }

  // ------------------------------------------------------------------ the gestures
  door(P, d) { const open = d.target ? 0 : 1; let done = false; const go = () => { if (done) return; done = true; if (!open && flat(P.pos, d.center) < .55) return; d.toggle(open); this.emit('door', { door: d, open: !!open }); }; const h = this.act(P, 'push_door', { turn: d.center.clone(), until: .5, onEvent: e => (e === 'slide' || e === 'touch' && !P.anim?.meta?.push_door) && go(), onEnd: c => { if (!c) go(); } }); if (!h) go(); }
  lamp(P, l) { let done = false; const go = () => { if (done) return; done = true; this.G.world.setLamp(l, !l.on); }; const h = this.act(P, 'interact', { turn: l.pos.clone(), until: .45, onEvent: e => e === 'touch' && go() }); if (!h) go(); }
  sit(P, pos, yaw, o = {}) { this.approach(P, pos, yaw, () => { if (P.sit({ pos: pos.clone(), yaw })) this.seat = { tea: o.tea, t: 0, yaw }; }, .3); }
  bench(P, o, x) {
    const front = off(o, x, .62), seat = off(o, x, .02), side = flat(P.pos, front) < flat(P.pos, off(o, x, -.62)) + .5; const spot = side ? front : off(o, x, -.62), yaw = o.ry + (side ? 0 : Math.PI);
    this.approach(P, spot, yaw, () => { seat.y = P.pos.y; if (!P.sit({ pos: seat, yaw, clip: 'sit_bench', enter: 'sit_bench' })) return; P.seat.ready = Infinity; P.anim?.play?.('sit_bench', { fade: .55, restart: true }); this.seat = { bench: V(Math.sin(yaw), 0, Math.cos(yaw)), t: 0, yaw }; }, .2);
  }
  rise(P) { if (this.seat.bench && !P.dead) this.leave = { dir: this.seat.bench, t: 0 }; this.seat = null; this.waiting = false; this.held = 0; this.show(null); }
  seated(dt, P, I) {
    const s = this.seat ??= { t: 0, yaw: P.yaw }, G = this.G; s.t += dt; if (s.bench && s.t > .9 && (Math.hypot(I.move.x, I.move.y) > .3 || I.hit('jump') || I.hit('dodge'))) { I.pressed.clear(); P.stand(true); return this.rise(P); } s.idle = I.mx || I.my ? 0 : (s.idle ?? 0) + dt; if (s.t < 1.6) { this.show(null); return; }
    if (s.idle > 5 && !matchMedia('(prefers-reduced-motion: reduce)').matches) P.camYaw += Math.sin(s.t * .05) * .035 * dt * Math.min(1, (s.idle - 5) / 3);   // the eyes wander
    if (I.is('interact') && !s.sip) this.held += dt; else { if (this.held > 0 && this.held < HOLD && s.tea) this.tea(P, s); this.held = 0; } this.waiting = this.held > HOLD && !!G.sky;
    if (this.waiting) { G.sky.skip(HOURS * .3, .3); if (G.weather?.auto && Number.isFinite(G.weather.timer)) G.weather.timer -= dt * HOURS * G.sky.dayLength / 24; }
    if (s.sip) { this.show(null); return; } const h = Math.min(1, this.held / HOLD); this.show({ text: s.tea ? 'Boire le thé' : 'Maintenir pour laisser filer les heures', more: s.tea ? 'Maintenir pour laisser filer les heures' : '', pos: null, hold: h, dim: s.t > 9 && !this.held });
  }
  tea(P, s) { s.sip = true; let said = false; const line = () => { if (said) return; said = true; this.say(pick('tea', TEA)); P.heal?.(15); }, end = () => { line(); s.sip = false; }; const h = P.playAction('drink', { layer: 'upper', onEvent: e => e === 'sip' && line(), onEnd: end }); if (!h) end(); else setTimeout(() => { if (s.sip) end(); }, 7000); }
  /** the side of the thing on which the hero stands already, `r` metres from its centre */
  around(P, o, r) { const a = yawTo(o.pos, P.pos); return V(o.pos.x + Math.sin(a) * r, P.pos.y, o.pos.z + Math.cos(a) * r); }
  pray(P, o, r, lines) { const f = off(o, 0, r / o.s), spot = flat(P.pos, f) < 1.7 ? f : this.around(P, o, r); this.approach(P, spot, yawTo(spot, o.pos), () => { let n = 0; this.act(P, 'pray', { until: 1.2, onEvent: e => { if (e === 'clap' && n++ === 0) this.emit('pray', { pos: P.pos.clone() }); }, onEnd: c => { if (!c || n) this.say(pick(lines === JIZO ? 'jizo' : 'pray', lines)); } }); }); }
  drink(P, o) { const spot = this.around(P, o, 1.32 * o.s); this.approach(P, spot, yawTo(spot, o.pos), () => { this.act(P, 'drink', { until: 1.2, onEvent: e => { if (e === 'sip') { P.heal?.(25); P.stamina = 1; this.say(pick('well', WELL)); } } }); }, .22); }
  read(P, o) {
    const W = this.G.world, c = this.G.camera, R = W.layout.regions ?? [], heading = Math.atan2(c.matrixWorld.elements[8], c.matrixWorld.elements[10]) + Math.PI, near = R.map(r => ({ r, d: Math.hypot(r.x - o.pos.x, r.z - o.pos.z) })).sort((a, b) => a.d - r_(a) - (b.d - r_(b))), here = near[0]?.r;
    const rows = near.filter(n => n.r !== here && n.d > 24 && n.r.id !== 'lac').sort((a, b) => a.d - b.d).slice(0, 3).map(({ r, d }) => ({ name: r.name, far: `${Math.round(d / 10) * 10}\u00a0pas`, angle: -wrap(yawTo(o.pos, r) - heading) * 180 / Math.PI }));
    P.face(yawTo(P.pos, o.pos), .25); this.G.ui?.hud?.board?.({ title: here?.name ?? 'Croisée des chemins', rows, line: SIGNS[here?.id] ?? 'La neige efface les noms. Les pas les retrouvent.' });
  }
  bell(P, o) {
    const a = off(o, .98, .58), b = off(o, .98, -.58), spot = flat(P.pos, a) < flat(P.pos, b) ? a : b, c = off(o, 0, 0, 2.31), yaw = yawTo(spot, off(o, .1, 0)); let rung = false; const strike = () => { if (rung) return; rung = true; this.emit('bell', { pos: c.clone(), power: 1 }); this.wave.start(c, o.pos.y); P.camera?.shake?.(.16); setTimeout(() => this.say(pick('bell', BELL), 6), 1900); };
    this.approach(P, spot, yaw, () => { this.G.ui?.frame?.(off(o, .75, 6.1, 2.3), off(o, .5, .1, 2.1), 4.6); this.act(P, 'ring', { until: 1.9, onEvent: e => e === 'strike' && strike(), onEnd: x => { if (!x) strike(); } }); }, .2);
  }
}
const r_ = n => n.d < n.r.r ? 1e3 - n.r.r : 0;   // a region that contains the sign comes first, the smallest one before the others
export async function create(G) { const X = new Interact(G); G.events.on('combat', d => { X.tension = !!d.on; if (d.on) X.walk = null; }); try { G.play = X.play = await new Play(G, X).init(); } catch (e) { console.error('[play]', e); G.play = X.play = null; } return X; }
