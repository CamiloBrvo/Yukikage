// Putting the katana away. Three ways, chosen by the moment: slow and complete when all is calm, on the move while walking, quick when somebody may still be there.
//
// It never holds the player back: the legs are free as soon as he moves, a dodge or a cut before the blade is in the mouth of the scabbard keeps the sword in the hand, after that the sword goes home at once.
// It replaces P.sheathe() of player.js (same contract: P.drawing while it lasts, P.armed becomes false at the click, event 'sheathe').
// Events: noto{ phase 'chiburi' | 'insert' | 'click', pos }
import * as THREE from 'three';
import { V, clamp, timing, sm, fwd } from './util.js';
const HOME = -.115, LENGTH = .72, UP = V(0, 1, 0), p = V(), aim = V(), q = new THREE.Quaternion(), QUIET = 8;

export class Noto {
  constructor(hero) { this.H = hero; this.P = hero.P; this.C = hero.C; this.G = hero.G; this.quiet = 0; this.fights = 0; this.up = null; this.G.events.on('combat', d => { if (!d.on && this.P.armed && !this.P.dead) this.tipT = 1.6; }); }
  /** the gesture is running */
  get on() { return !!this.up && this.P.up === this.up; }
  alert() { return this.C.enemies.some(e => !e.yielded && e.far < 26 && (e.aware || e.alert > .45)); }

  start() {
    const { P, C } = this, A = P.anim; if (!P.armed || P.drawing || P.dead) return false; const busy = P.speed > .35 || P.mag > .1 || P.busy || P.seat, kind = this.alert() ? 'noto_quick' : busy ? 'noto_walk' : 'noto', name = [kind, 'noto_quick', 'sheathe'].find(n => A.has(n)); if (!name) return false;
    if (this.H.guard) this.H.setGuard(false); P.up?.finish(); const [dur, ev] = timing(A, name), click = ev.sheathed ?? dur * .8, U = { name, t: 0, dur, click, insert: ev.insert ?? click * .62, chiburi: ev.chiburi ?? .15, rate: 1, still: name === 'noto', begun: false, done: false, step: dt => this.step(U, dt), finish: () => this.finish(U) }; this.up = P.up = U; P.drawing = true; A.play(name, { layer: 'upper', fade: name === 'noto' ? .32 : .16, restart: true, loop: false }); return true;
  }
  step(U, dt) {
    const { P } = this, A = P.anim; if (!U.begun) { U.begun = true; if (P.seat || P.busy || P.script || P.mag > .1 || P.state !== 'ground') U.still = false; if (U.still) { U.act = P.playAction(U.name, { state: 'ground', fade: .32, until: 0, control: 0, onEvent: n => { if (/^step/.test(n)) P.footstep?.(n === 'step_r' ? 1 : 0); }, onEnd: () => { U.act = null; } }); A.play(U.name, { layer: 'upper', fade: .32, restart: true, loop: false }); } }
    const hurry = this.alert() ? (U.name === 'noto' ? 2.3 : U.name === 'noto_walk' ? 1.5 : 1) : U.name === 'noto' && !U.act ? 1.7 : 1; if (hurry !== U.rate) { U.rate = hurry; A.setSpeed(hurry, 'upper'); if (U.act) { U.act.speed = hurry; A.setSpeed(hurry); } }
    const t0 = U.t; U.t += dt * U.rate; const at = t => t0 < t && U.t >= t; if (at(U.chiburi)) this.shake(); if (at(U.insert)) this.say('insert'); if (!U.told && U.t >= U.click - .25 * U.rate) { U.told = true; this.C.emit('sheathe', { pos: P.pos.clone(), slow: U.name === 'noto' }); }
    if (!U.done && U.t >= U.click) this.home(U); if (U.t >= U.dur - .18) this.finish(U);
  }
  say(phase) { this.C.emit('noto', { phase, pos: this.P.pos.clone() }); }
  /** the short sharp gesture that clears the blade */
  shake() { const { P, C, G } = this; this.say('chiburi'); C.emit('cloth', { pos: P.pos.clone() }); G.audio?.play?.('chiburi', { gain: .6 }); const b = this.H.blade.last; if (b && C.calm < 30 && this.H.blood) { const d = fwd(P.yaw), r = V(-d.z, -.5, d.x); for (let i = 0; i < 7; i++) C.fx.add(3, b.b.clone().lerp(b.a, Math.random() * .4), C.fx.fan(r, .4, 1.5, 3.6), .011, .4, [.098, .007, .009, .9], { g: 9.5, drag: 1 }); } this.H.blood = false; }
  /** the guard meets the scabbard */
  home(U) { const { P } = this; U.done = true; if (!U.told) this.C.emit('sheathe', { pos: P.pos.clone() }); U.told = true; const k = P.actor.katana, s = P.actor.bones.saya; P.armed = false; if (s && k.parent === s) { k.position.set(0, HOME, 0); k.quaternion.identity(); } P.actor.setWeapon(false); this.quiet = 0; this.say('click'); }
  finish(U) { const { P } = this; if (U.gone) return; U.gone = true; if (P.up === U) { P.up = null; P.anim.stopUpper(U.done ? .28 : .14); } if (!U.done) { if (U.t >= U.insert) this.home(U); else this.keep(); } P.drawing = false; if (this.up === U) this.up = null; const a = U.act; U.act = null; if (a && P.action === a && U.t < U.dur - .3) P.cancelAction(); }
  /** the sword stays in the hand */
  keep() { const { P } = this; if (P.actor.katana.parent !== P.actor.bones.weapon_R) P.actor.setWeapon(true); }
  /** something more urgent */
  break() { if (this.on) this.finish(this.up); }

  /** after the pose of the frame */
  update(dt) {
    const { P, C, G } = this, U = this.up; if (U && P.up !== U) { this.up = null; if (P.drawing && !P.up) P.drawing = false; } if (this.on) { if (P.roll || P.script || P.climbing || P.inWater || P.dead || P.state === 'air' && U.t > .2 && P.vel.y > 1 && U.t < U.insert || (P.action && P.action !== U.act)) this.break(); else if (!U.done && U.t >= U.insert) this.guide(U); }
    if (this.tipT > 0 && (this.tipT -= dt) <= 0 && P.armed && !C.active && !this.on) { if (this.fights++ % 4 === 0) C.emit('tip', { text: 'Rengainer', key: 'draw', time: 4.5 }); }
    const calm = P.armed && !this.on && !C.active && !P.busy && !P.roll && !P.script && !P.seat && !P.climbing && !P.inWater && !P.dead && !this.H.guard && !this.H.cut && P.state === 'ground' && !P.lockTarget && !this.alert(); this.quiet = calm ? this.quiet + dt : 0; if (this.quiet > QUIET && G.settings.autoSheathe !== false && P.speed < 5) { this.quiet = 0; P.sheathe(); }
  }
  /** from the mouth of the scabbard to the click: the hilt stays in the fist, the blade always passes through the mouth, the hand may only push */
  guide(U) {
    const { P } = this, B = P.actor.bones, k = P.actor.katana, s = B.saya, h = B.weapon_R; if (!s || !h) return; s.updateWorldMatrix(true, false); h.updateWorldMatrix(true, false); if (k.parent !== s) { s.attach(k); k.scale.setScalar(1); U.q = k.quaternion.clone(); U.y = k.position.y; }
    s.worldToLocal(h.getWorldPosition(p)); const t = sm(0, .18, U.t - U.insert), left = clamp((U.click - U.t) / (U.click - U.insert), 0, 1); U.y = Math.min(HOME, Math.max(U.y, p.y)); const f = clamp(1 - (HOME - U.y) / LENGTH, 0, 1), on = Math.max(sm(.72, 1, f), 1 - sm(0, .1, left)); if (left < .1) U.y += (HOME - U.y) * (1 - left / .1);
    p.set(p.x * (1 - on), U.y, p.z * (1 - on)); aim.set(0, .06 + f * .55, 0).sub(p).normalize(); q.setFromUnitVectors(UP, aim); k.position.copy(p); k.quaternion.copy(U.q).slerp(q, t); k.updateMatrixWorld(true);
  }
}
