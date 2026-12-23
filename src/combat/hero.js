// The player's sword: combo, heavy cut, fast draw, guard and parry, aim assist, lock-on, silent kills, executions and drops from above.
import { V, clamp, wrap, sm, yawTo, flatDist, fwd, timing, lunge, Blade } from './util.js';
const CUTS = [
  { clip: 'attack1', dmg: 19, cost: .09, reach: 1.7 }, { clip: 'attack2', dmg: 20, cost: .09, reach: 1.7 }, { clip: 'attack3', dmg: 30, cost: .12, reach: 2.2, strong: true } ],
  HEAVY = { clip: 'heavy', dmg: 48, cost: .24, reach: 2.4, heavy: true }, IAI = { clip: 'attack2', dmg: 36, cost: .12, reach: 2.7, strong: true, from: .1, speed: 1.12 };
export const PARRY = .18;

export class Hero {
  constructor(C) { this.C = C; this.G = C.G; this.P = C.P; this.blade = new Blade(this.P.actor.katana); this.ribbon = C.fx.ribbon(); this.buf = null; this.combo = 0; this.comboT = 0; this.cut = null; this.guard = false; this.guardT = 9; this.guardOff = 9; this.engage = 0; this.hint = null; this.flick = 0; this.kill = null; this.stock = 0; }
  update(dt) {
    const { P, C, G } = this, I = G.input; this.comboT += dt; this.engage = Math.max(0, this.engage - dt); if (this.buf && (this.buf.t -= dt) <= 0) this.buf = null; if (P.dead) { this.drop(); return; }
    if (I.hit('attack')) this.buf = { heavy: false, t: .32 }; if (I.hit('heavy')) this.buf = { heavy: true, t: .32 }; if (I.hit('lock')) this.toggleLock(); this.lock(dt);
    this.hint = this.opportunity(); if (this.cut && I.hit('dodge') && !this.cut.fixed && (this.cut.stage < 1 || this.cut.stage > 2)) P.cancelAction?.();   // the player module still holds the dodge in its own buffer
    this.doGuard(I, dt); if (this.buf && this.ready()) { const b = this.buf; this.buf = null; this.attack(b.heavy); } P.fighting = C.active || this.engage > 0;
  }
  drop() { this.cut = null; this.kill = null; this.buf = null; if (this.guard) this.setGuard(false); }
  ready() { const { P } = this, s = P.state; if (P.script || P.seat || P.roll || P.room?.none) return false; if (this.cut) return !this.cut.fixed && P.action && P.action.t >= this.cut.next; if (this.hint?.type === 'drop') return !P.busy; if (P.busy) return P.actionState === 'block' || (P.action && P.action.t > (P.action.until ?? 9)); return s === 'ground' || s === 'block'; }

  // ------------------------------------------------------------------ choice of the target
  heading() { const { P } = this; return P.mag > .3 && P.dir ? Math.atan2(P.dir.x, P.dir.z) : P.camYaw + Math.PI; }
  target(max = 4.6) {
    const { P, C } = this, L = P.lockTarget; if (L?.pos && !L.dead && flatDist(L.pos, P.pos) < 6 && Math.abs(L.pos.y - P.pos.y) < 1.8) return L; const y = this.heading(); let best = null, bs = 1e9;
    for (const e of C.targets(P.pos, max)) { const d = flatDist(e.pos, P.pos), a = Math.abs(wrap(yawTo(P.pos, e.pos) - y)); if (Math.abs(e.pos.y - P.pos.y) > 1.6 || a > (d < 1.9 ? 1.9 : 1.05)) continue; const s = d + a * 1.7 + (e.dummy ? 2.2 : 0) + (e.prop ? 4 : 0); if (s < bs && !(e.prop && d > 2)) { bs = s; best = e; } } return best;
  }
  opportunity() {
    const { P, C } = this; if (P.dead || P.script || P.seat || this.cut?.fixed || P.inWater) return null; const y = this.heading(); let best = null, bd = 9;
    for (const e of C.enemies) {
      if (e.held || e.far > 22) continue; const d = flatDist(e.pos, P.pos), dy = P.pos.y - e.pos.y, a = Math.abs(wrap(yawTo(P.pos, e.pos) - y)); let type = null;
      if (dy > 2.1 && dy < 15 && d < 5.2 && d > .2 && (a < 1.3 || d < 1.5) && P.state !== 'mantle') { const h = V(P.pos.x, P.pos.y + 1.2, P.pos.z), t = V(e.pos.x, e.pos.y + 1.5, e.pos.z), o = h.clone().add(fwd(yawTo(P.pos, e.pos)).multiplyScalar(Math.min(.8, d))); if (C.col.clear(h, o) && C.col.clear(o, t)) type = 'drop'; }
      else if (Math.abs(dy) < .9 && P.grounded !== false && P.state !== 'air') { if (e.broken > .15 && d < 2.9 && a < 1.2) type = 'execute'; else if (!e.aware && e.alert < .97 && d < 2.5 && a < 1.2 && Math.abs(wrap(yawTo(e.pos, P.pos) - e.yaw)) > 1.75) type = 'assassinate'; }
      if (type && d < bd) { bd = d; best = { type, target: e, text: type === 'execute' ? 'Exécuter' : 'Assassiner' }; } } return best;
  }

  // ------------------------------------------------------------------ cuts
  attack(heavy) {
    const { P, C } = this; if (this.guard) this.setGuard(false); if (this.hint && !(heavy && this.hint.type !== 'drop')) { const h = this.hint; return h.type === 'drop' ? this.dropOn(h.target) : this.finish(h.target, h.type); } if (P.drawing) return;
    const e = this.target(heavy ? 5.2 : 4.6); if (!P.armed) return this.iai(e, heavy); if (this.comboT > .55 && !this.cut) this.combo = 0; if (heavy) { this.combo = 0; if (P.stamina < HEAVY.cost * .5) heavy = false; } const cut = heavy ? HEAVY : CUTS[this.combo]; this.combo = heavy ? 0 : (this.combo + 1) % 3; this.launch(cut, e);
  }
  /** weapon still in the scabbard: the draw is the cut */
  iai(e, heavy) {
    const { P, C } = this; this.combo = 2; this.engage = 5; if (e) P.face?.(yawTo(P.pos, e.pos), .16); else P.face?.(this.heading(), .16); const [, ev] = timing(P.anim, 'draw'), at = ev.drawn ?? .4, t0 = Math.max(0, (ev.grab ?? .2) - .1), sp = 2.1; let out = false;
    const h = P.playAction('draw', { from: t0, speed: sp, fade: .05, state: 'attack', move: 0, dur: at + .02, until: 9, onEvent: n => { if (n === 'drawn' && !out) { out = true; this.unsheathe(); } }, onEnd: c => { this.cut = null; if (!out && !P.dead) { out = true; if (!c) this.unsheathe(); } if (!c) this.launch(heavy ? HEAVY : IAI, e, .05); } }); if (h) this.cut = { stage: 0, next: 99, fixed: true, handle: h };
  }
  unsheathe() { const { P } = this; if (P.armed) return; P.armed = true; P.actor.setWeapon(true); this.blade.reset(); this.C.emit('draw', { fast: true, pos: P.pos.clone() }); this.C.fx.glint(this.blade.tick().at(-1).b, false); }
  launch(c, e, fade = .07) {
    const { P, C } = this, tired = P.useStamina && !P.useStamina(c.cost), d = e ? flatDist(e.pos, P.pos) : 0, near = e ? (e.radius ?? .35) + .86 : 0, [dur, ev] = timing(P.anim, c.clip), own = P.rootAt?.(c.clip, dur)?.[0] ?? .5; const metres = e ? clamp(d - near, 0, c.reach) : own; const cut = { ...c, stage: 0, hit: new Set(), tired, fixed: false, next: Math.max(ev.hit_end + .05, (ev.cancel ?? .5) - (c.heavy ? 0 : .05)), target: e }; this.engage = 5; this.comboT = 0;
    const h = P.playAction(c.clip, { fade, from: c.from ?? 0, speed: (c.speed ?? 1) * (tired ? .82 : 1), state: 'attack', move: e ? k => metres * sm(Math.max(c.from ?? 0, ev.swing - .12), ev.hit_start + .05, k * dur) : lunge(P.anim, c.clip, metres), turn: e ?? this.heading(), until: ev.cancel, onEvent: n => this.event(cut, n), onEnd: () => { if (this.cut === cut) { this.cut = null; this.comboT = 0; } } }); if (!h) return; cut.handle = h; this.cut = cut;
  }
  event(cut, n) {
    const { P, C } = this; if (n === 'swing') { cut.stage = 1; C.emit('swing', { pos: P.pos.clone(), heavy: !!cut.heavy, n: this.combo, who: P }); C.emit('cloth', { pos: P.pos.clone() }); C.noise(P.pos, 6); this.trail = true; this.ribbon.set(.50, .74, 1, cut.heavy || cut.strong ? 1.15 : .95); for (const e of C.enemies) if (e.far < 3.8 && Math.abs(wrap(yawTo(P.pos, e.pos) - P.yaw)) < .9) e.react(!!cut.heavy); }
    if (n === 'hit_start') { cut.stage = 2; if (cut.handle) cut.handle.face = null; } if (n === 'hit_end') cut.closing = true;
  }
  /** after the pose of the frame: sweeps the blade */
  sweep(dt) {
    const { P, C, cut } = this; if (!P.armed) { this.blade.reset(); this.trail = false; return; } const s = this.blade.tick(); if (this.trail) this.ribbon.push(s, dt); if (cut?.landAt && cut.handle?.t >= cut.landAt) { cut.landAt = 0; cut.land(); this.trail = true; this.trailT = .08; } if (!cut || !cut.hit) { if (!cut || (this.trailT > 0 && (this.trailT -= dt) <= 0)) this.trail = false; return; }
    if (cut.stage === 2) { C.strikeWorld(cut, s); if (cut.closing) { cut.stage = 3; this.trailT = .06; } } if (cut.stage === 3 && (this.trailT -= dt) <= 0) this.trail = false;
  }

  // ------------------------------------------------------------------ kills
  finish(e, type) {
    const { P, C } = this; if (!P.armed) this.unsheathe(); const d = flatDist(e.pos, P.pos), [, ev] = timing(P.anim, 'finisher'), chief = e.maxHealth > 100 && type === 'execute' && e.health > e.maxHealth * .4; e.held = true; e.act = null; e.setBlock(false); C.release(e); if (type === 'assassinate') e.anim.play('idle', { fade: .2, loop: true }); this.engage = 4; const cut = { stage: 0, next: 99, fixed: true, target: e }; let done = false;
    const land = () => { if (done) return; done = true; e.held = false; const s = this.blade.last, p = V(e.pos.x, e.pos.y + 1.15, e.pos.z), dir = fwd(P.yaw); this.trail = false; C.fx.ink(p, V(-dir.z, .35, dir.x), true); C.emit('hit', { pos: p, surface: 'flesh', heavy: true, target: e, kill: !chief, silent: type === 'assassinate' }); C.stop(.09); C.shake(.09); if (chief) { e.broken = 0; e.posture = 0; e.hit({ dmg: e.maxHealth * .36, from: P.pos, heavy: true, sure: true }); } else { e.silent = type === 'assassinate'; e.die(P.pos); e.push.copy(dir).multiplyScalar(1.4); } if (type === 'assassinate') P.heal?.(6); };
    const h = P.playAction('finisher', { fade: .08, from: .1, speed: 1.05, state: 'attack', move: k => lungeIn(P, d - .92, k), turn: e, until: ev.cancel - .35, onEvent: n => { if (n === 'swing') { this.trail = true; this.ribbon.set(.5, .74, 1, 1.1); C.emit('swing', { pos: P.pos.clone(), heavy: true, n: 0, who: P }); } if (n === 'hit_start') { h.face = null; cut.landAt = ev.hit_start + (ev.hit_end - ev.hit_start) * .55; } if (n === 'cancel') cut.fixed = false; }, onEnd: () => { e.held = false; if (this.cut === cut) this.cut = null; P.invT = 0; } }); if (!h) { e.held = false; return; } P.invT = 1.5; cut.handle = h; cut.land = land; this.cut = cut;
  }
  /** from a roof: a leap with the sword overhead, the landing is the cut */
  dropOn(e) {
    const { P, C } = this; if (!P.startScript) return; P.cancelAction?.(); if (P.state === 'hang' || P.state === 'climb') P.setState('air'); if (!P.armed) this.unsheathe(); const p0 = P.pos.clone(), h = p0.y - e.pos.y, dur = clamp(.3 + Math.sqrt(2 * h / 21), .55, 1.35), [, ev] = timing(P.anim, 'heavy'), to = V(), cut = { stage: 0, next: 99, fixed: true, target: e }; this.cut = cut; P.invT = dur + 1; let rush = 0; C.emit('jump', { pos: p0 });
    const spot = () => { const y = flatDist(p0, e.pos) > .3 ? yawTo(p0, e.pos) : P.yaw; return to.set(e.pos.x - Math.sin(y) * .85, e.pos.y, e.pos.z - Math.cos(y) * .85); };
    P.startScript(dur, (k, p) => { spot(); if (k > .75) { e.held = true; } p.x = p0.x + (to.x - p0.x) * k; p.z = p0.z + (to.z - p0.z) * k; const a = .55; p.y = p0.y + (to.y - p0.y) * (k * k * 1.0) + a * 4 * k * (1 - k) * .5; if (k > .8 && !rush) { rush = 1; this.trail = true; this.ribbon.set(.5, .74, 1, 1.2); } }, () => {
      const g = C.col.ground(to.x, to.y, to.z, 1.2, 2); P.pos.set(to.x, g?.point.y ?? to.y, to.z); P.peak = P.pos.y; P.vel.set(0, 0, 0); P.setState('ground'); C.emit('land', { pos: P.pos.clone(), surface: P.surf?.() ?? 'snow', impact: .8 }); C.emit('swing', { pos: P.pos.clone(), heavy: true, n: 0, who: P }); C.shake(.2); C.fx.snow(P.pos, 14, .4); e.held = false;
      const pt = V(e.pos.x, e.pos.y + 1.2, e.pos.z), dir = fwd(P.yaw), chief = e.maxHealth > 100 && e.health > e.maxHealth * .55; let done = false; const land = () => { if (done) return; done = true; C.fx.ink(pt, V(dir.x * .3, -1, dir.z * .3), true); C.emit('hit', { pos: pt, surface: 'flesh', heavy: true, target: e, kill: !chief }); C.stop(.11); C.slow(.45, .4); if (chief) { e.hit({ dmg: e.maxHealth * .5, from: P.pos, heavy: true, sure: true }); e.crack(); } else { e.die(P.pos); e.push.copy(dir).multiplyScalar(1); } };
      const h = P.playAction('heavy', { from: Math.max(0, ev.hit_start - .05), fade: .05, state: 'attack', move: 0, until: ev.cancel, onEvent: n => { if (n === 'hit_start') land(); if (n === 'cancel') cut.fixed = false; }, onEnd: () => { land(); if (this.cut === cut) this.cut = null; this.trail = false; } }); if (!h) { land(); this.cut = null; } else cut.handle = h; }, { yaw: yawTo(p0, e.pos), clip: 'heavy', from: .1, speed: Math.max(.1, (ev.swing - .13) / dur), fade: .16, state: 'air' }); this.engage = 5;
  }

  // ------------------------------------------------------------------ guard
  setGuard(v) { const { P } = this; if (this.guard === v) return; this.guard = v; const A = P.anim; if (v) { this.guardT = this.guardOff > .22 ? 0 : PARRY; if (P.state === 'ground') P.setState('block'); } else { this.guardOff = 0; if (A.upper === 'block') A.stopUpper(.14); if (P.state === 'block' && !P.busy) P.setState('ground'); } }
  doGuard(I, dt) {
    const { P, C } = this; this.guardT += dt; this.guardOff += dt; const want = I.is('block') && !P.script && !P.seat && !P.roll && !P.dead && ['ground', 'block', 'attack', 'hurt'].includes(P.state); if (!want) { if (this.guard) this.setGuard(false); return; } if (!P.armed) { if (!P.drawing && !P.busy) P.draw?.(); return; }
    if (this.cut) { if (this.cut.fixed || (this.cut.stage > 0 && !(P.action?.t >= this.cut.next))) return; P.cancelAction?.(); } if (P.busy && P.actionState !== 'block') return; if (!this.guard) this.setGuard(true); this.engage = Math.max(this.engage, 2.5); if (P.state === 'ground') P.setState('block');
    if (!P.busy && !P.up && P.anim.upper !== 'block') P.anim.play('block', { layer: 'upper', fade: .07, loop: true }); const v = Math.hypot(P.vel.x, P.vel.z); if (v > 1.9 && !P.busy) P.vel.multiplyScalar(1.9 / v); const e = P.lockTarget ?? C.nearest(P.pos, 5, true); if (e && !P.busy) P.face?.(yawTo(P.pos, e.pos), .1); P.stamina = Math.max(0, P.stamina - dt * .03);
  }
  /** an enemy blade arrives. Returns 'parry' | 'block' | 'break' | null */
  guardAgainst(e, h, point) {
    const { P, C } = this; if (!this.guard || Math.abs(wrap(yawTo(P.pos, e.pos) - P.yaw)) > 1.35) return null; const dir = fwd(P.yaw);
    if (this.guardT <= PARRY) { P.playAction('parry', { state: 'block', fade: .03, move: 0, until: .12, speed: 1.1 }); C.fx.parry(point, dir.clone().multiplyScalar(-.3).add(V(0, .6, 0))); C.emit('parry', { pos: point.clone(), enemy: e }); C.stop(.10); C.slow(.38, .3); C.shake(.08); P.stamina = Math.min(1, P.stamina + .2); e.parried(); this.guardT = 0; return 'parry'; }
    const cost = h.fierce ? .5 : h.heavy ? .28 : .17, had = P.stamina >= cost * .6; P.useStamina?.(cost); C.fx.sparks(point, dir.clone().multiplyScalar(-1).add(V(0, .5, 0)), h.heavy ? 20 : 13, .9); C.emit('block', { pos: point.clone(), who: P, heavy: h.heavy }); C.stop(.05); C.shake(h.heavy ? .12 : .07); P.push?.addScaledVector(dir, h.fierce ? -4.4 : -2.4); if (!had) { P.stamina = 0; this.setGuard(false); return 'break'; } P.playAction('block_hit', { state: 'block', fade: .04, move: 0, until: .16 }); return 'block';
  }

  // ------------------------------------------------------------------ lock-on
  toggleLock() { const { P, C } = this; if (P.lockTarget) { P.lockTarget = null; return; } P.lockTarget = this.pick(P.camYaw + Math.PI, 18); }
  pick(yaw, max, not = null, side = 0) { const { P, C } = this; let best = null, bs = 1e9; for (const e of C.targets(P.pos, max)) { if (e === not || e.prop || Math.abs(e.pos.y - P.pos.y) > 7) continue; const a = wrap(yawTo(P.pos, e.pos) - yaw), d = flatDist(e.pos, P.pos); if (side ? a * side >= 0 || Math.abs(a) > 2 : Math.abs(a) > 1.1) continue; const s = Math.abs(a) * 7 + d * .5 + (e.dummy ? 8 : 0) + (e.aware ? 0 : 1.5); if (s < bs && C.col.clear(V(P.pos.x, P.pos.y + 1.5, P.pos.z), V(e.pos.x, e.pos.y + 1.4, e.pos.z))) { bs = s; best = e; } } return best; }
  lock(dt) { const { P, C, G } = this, L = P.lockTarget; this.flick = (this.flick + (G.input.mx || 0)) * Math.exp(-9 * dt); if (!L) return; if (L.dead) { P.lockTarget = C.active ? this.pick(P.camYaw + Math.PI, 10, L) ?? C.nearest(P.pos, 9, true) : null; return; } const d = L.pos.distanceTo(P.pos); if (d > 24 || P.climbing || P.inWater) { P.lockTarget = null; return; } if (Math.abs(this.flick) > 210) { const n = this.pick(yawTo(P.pos, L.pos), 14, L, Math.sign(this.flick)); this.flick = 0; if (n) P.lockTarget = n; } }
}
/** root motion of the finisher scaled to the distance of the victim, in the rhythm of the clip */
function lungeIn(P, metres, k) { return lunge(P.anim, 'finisher', clamp(metres, -.3, 2.4))(k); }
