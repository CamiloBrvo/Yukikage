// One bandit: senses, idle life around the camp, movement on the ground, combat stance, attacks, reactions, death under the snow.
import * as THREE from 'three';
import { makeActor } from '../player/actor.js';
import { Springs } from '../player/springs.js';
import { Pose } from '../player/pose.js';
import { surfaceOf } from '../player/parkour.js';
import { V, clamp, damp, wrap, sm, rand, yawTo, flatDist, fwd, timing, lunge, Blade } from './util.js';

/** guard: chance to block, slip: chance to jump back, gap: seconds between two attacks, ring: distance kept while circling, tough: resistance of the posture, tempo: speed of the attack clips */
export const KINDS = {
  bandit_a: { name: 'Bandit', health: 84, dmg: [18, 26], run: 3.7, walk: 1.25, guard: .38, slip: .12, gap: [1.2, 2.5], ring: 3.1, tough: 1, tempo: .92, tint: 0x5a3b2c, attacks: [['e_attack1', .68], ['e_attack2', .32]] },
  bandit_b: { name: 'Éclaireur', health: 62, dmg: [14, 20], run: 4.7, walk: 1.4, guard: .18, slip: .42, gap: [.9, 2], ring: 3.5, tough: .8, tempo: 1.1, tint: 0x3c4a5c, attacks: [['e_attack1', .8], ['e_attack2', .2]] },
  bandit_chief: { name: 'Chef des bandits', health: 230, dmg: [22, 36], run: 3.5, walk: 1.15, guard: .42, slip: .05, gap: [1.4, 2.6], ring: 3.0, tough: 2.1, tempo: .95, tint: 0x7a1f1a, attacks: [['e_attack1', .4], ['e_attack2', .28], ['heavy', .32]] },
};
const TURN = 7, H = 1.72, R = .32, up = V(0, 1, 0), t1 = V(), t2 = V(), wp = V();

export class Enemy {
  constructor(C, spec, i) {
    const G = C.G, k = this.k = KINDS[spec.kind] ?? KINDS.bandit_a; Object.assign(this, { C, G, spec, i, kind: spec.kind, name: k.name, group: spec.group ?? 'g' + i, col: G.world.col, home: V(spec.x, 0, spec.z), pos: V(), vel: V(), push: V(), yaw: rand(-3, 3), maxHealth: k.health, health: k.health, posture: 0, alert: 0, aware: false, state: 'idle', armed: false, dead: false, broken: 0, blocking: false, act: null, eye: 1.55, radius: R, height: H });
    this.senseT = rand(.12); this.think = 0; this.wait = rand(1, 5); this.goal = null; this.cd = rand(.6, 2); this.circle = Math.random() < .5 ? 1 : -1; this.circleT = rand(1, 3); this.steer = 0; this.steerT = 0; this.lost = 0; this.token = 0; this.combo = 0; this.hitsTaken = 0; this.hitT = 9; this.wantYaw = this.yaw; this.sees = false; this.lastSeen = V(); this.sleeping = false; this.blockT = 0; this.reactT = 0; this.stepT = 0; this.far = 99; this.out = 0;
  }
  async init() {
    const a = this.actor = await makeActor(this.G, this.kind, { tint: this.k.tint }); a.root.name = 'enemy_' + this.i; if (a.standIn && this.kind === 'bandit_chief') a.root.scale.setScalar(1.08); this.anim = a.anim; this.springs = new Springs(a); this.pose = new Pose(a); this.blade = new Blade(a.katana); this.ribbon = null; a.anim.onStep = f => this.footstep(f); this.saya = a.bones.saya; this.reset(); return this;
  }
  reset() {
    Object.assign(this, { health: this.maxHealth, posture: 0, alert: 0, aware: false, state: 'idle', dead: false, broken: 0, blocking: false, act: null, token: 0, sees: false, lost: 0, goal: null, deadT: 0, wait: rand(1, 5), dropped: null, buried: false }); this.pos.copy(this.home); this.col.capsule(this.pos.setY(this.G.world.height(this.pos.x, this.pos.z) + .25), R + .1, H - .2); const g = this.col.ground(this.pos.x, this.pos.y, this.pos.z, 1.2, 4); this.pos.y = g ? g.point.y : this.G.world.height(this.pos.x, this.pos.z); this.vel.set(0, 0, 0); this.push.set(0, 0, 0);
    this.setArmed(false); this.anim.stopUpper(0); this.anim.play('idle', { fade: 0, restart: true, loop: true, from: rand(1.5) }); this.actor.show(true); this.springs.reset(); if (this.mound) this.mound.visible = false; this.place(1 / 60);
  }
  setArmed(v) { this.armed = v; this.actor.setWeapon(v); this.blade?.reset(); }
  footstep(f) { if (this.far > 20 || Math.hypot(this.vel.x, this.vel.z) < .4) return; const b = this.actor.bones[f ? 'foot_R' : 'foot_L'], pos = b ? b.getWorldPosition(V()).setY(this.pos.y) : this.pos.clone(), sp = Math.hypot(this.vel.x, this.vel.z); this.C.emit('step', { pos, surface: surfaceOf(this.G, this.pos, this.support, null), speed: sp, run: sp > 2.6, who: this }); }

  // ------------------------------------------------------------------ actions (whole body, one at a time)
  do(name, { speed = 1, fade = .1, move = 0, track = false, onEvent = null, onEnd = null, from = 0, dur = null, armor = false } = {}) { const old = this.act; this.act = null; old?.onEnd?.(true); const [d, ev] = timing(this.anim, name); this.anim.play(name, { fade, speed, from, restart: true, loop: false }); const fn = typeof move === 'function' ? move : Math.abs(move) > .01 ? lunge(this.anim, name, move) : () => 0; this.act = { name, t: from, d, dur: dur ?? d, speed, ev: Object.entries(ev).filter(e => e[1] >= from).sort((a, b) => a[1] - b[1]), at: ev, fn, last: fn(from / d), onEvent, onEnd, track, armor }; this.setBlock(false); return this.act; }
  stepAct(dt) { const a = this.act; if (!a) return; a.t += dt * a.speed; while (a.ev.length && a.t >= a.ev[0][1]) { const [n] = a.ev.shift(); a.onEvent?.(n); if (this.act !== a) return; } if (a.t >= a.dur) { this.act = null; a.onEnd?.(false); } }
  setBlock(v) { if (this.blocking === v) return; this.blocking = v; if (v) this.anim.play('block', { layer: 'upper', fade: .09, loop: true }); else if (this.anim.upper === 'block') this.anim.stopUpper(.16); }

  // ------------------------------------------------------------------ senses
  head() { return t1.set(this.pos.x, this.pos.y + 1.6, this.pos.z); }
  sense(dt) {
    const P = this.C.P, G = this.G, d = P.pos.distanceTo(this.pos), night = G.sky?.night ?? 0, w = G.weather; this.sees = false; if (P.dead) { this.alert = Math.max(0, this.alert - dt * .4); return; }
    let range = 23 - 10 * night - 7 * (w?.name === 'blizzard' ? 1 : w?.name === 'mist' ? .7 : (w?.snow ?? 0) * .35); if (night > .5 && this.C.litBy(P.pos)) range += 7; if (this.aware) range = Math.max(range, 24); const off = Math.abs(wrap(yawTo(this.pos, P.pos) - this.yaw)), cone = this.aware ? 2.6 : d < 3 ? 1.35 : 1.05;
    if (d < range && off < cone && Math.abs(P.pos.y - this.pos.y) < 14) { const crouch = P.state === 'roll' || P.state === 'sit' ? .7 : 1.35, c = t2.set(P.pos.x, P.pos.y + crouch, P.pos.z); this.sees = this.col.clear(this.head(), c) || (P.grounded && this.col.clear(this.head(), c.setY(P.pos.y + .75))); }
    if (this.sees) { this.lastSeen.copy(P.pos); this.lost = 0; if (!this.aware) { const near = 1 - d / range; this.notice(dt * (.45 + near * near * 5 + (P.armed ? .25 : 0)) * (P.speed < .3 && d > 6 ? .6 : 1)); } } else { this.lost += dt; if (!this.aware) this.alert = Math.max(0, this.alert - dt * .16); }
  }
  /** a noise of the player: loudness in metres */
  hear(pos, loud) { if (this.dead || this.sleeping) return; const d = this.pos.distanceTo(pos); if (d > loud * 1.2) return; let k = 1 - d / (loud * 1.2); if (d > 1.5 && !this.col.clear(this.head(), t2.set(pos.x, pos.y + 1, pos.z))) k *= .45; if (k <= .02) return; if (this.aware) { if (this.lost > 1) { this.lastSeen.copy(pos); this.lost = Math.min(this.lost, 2); } return; } this.lastSeen.copy(pos); this.notice(k * .34, .93); }
  /** max: noises alone never unveil the player */
  notice(k, max = 9) { if (this.aware || this.dead) return; const a = this.alert; this.alert = Math.max(a, Math.min(max, a + k)); if (this.alert > .38 && this.state === 'idle') { this.state = 'suspect'; this.wait = rand(.7, 1.3); this.goal = null; this.inspect = 0; } if (this.alert >= 1) this.spot(); }
  /** the fight begins for this one */
  spot(quiet = false) { if (this.aware || this.dead) return; this.aware = true; this.alert = 1; this.lost = 0; this.state = 'fight'; this.goal = null; this.cd = rand(.5, 1.3); this.lastSeen.copy(this.C.P.pos); if (!quiet) this.C.emit('enemy.alert', { enemy: this }); this.C.rally(this); }
  forget() { this.aware = false; this.alert = Math.min(this.alert, .3); this.state = 'return'; this.goal = null; this.C.release(this); this.setBlock(false); if (this.armed) this.stowSoon = rand(1.2, 2.6); }

  // ------------------------------------------------------------------ frame
  update(dt) {
    const C = this.C, P = C.P, cam = this.G.camera; this.far = this.pos.distanceTo(P.pos); if (this.dead) return this.updateDead(dt); this.sleeping = this.far > 90 && !this.aware; const dx = this.pos.x - cam.position.x, dz = this.pos.z - cam.position.z, e = cam.matrixWorld.elements, ahead = -(dx * e[8] + dz * e[10]); this.actor.show(this.far < 115 && (ahead > -9 || this.far < 12)); if (this.sleeping) return;
    this.senseT -= dt; if (this.senseT <= 0) { this.sense(.13); this.senseT = .13; } this.hitT += dt; this.reactT -= dt; if (this.hitT > 1.6) { this.posture = Math.max(0, this.posture - dt * .11); this.hitsTaken = 0; } if (this.broken > 0) { this.broken -= dt; if (this.broken <= 0) this.posture = 0; }
    this.want = this.want ?? V(); this.want.set(0, 0, 0); this.stepAct(dt); if (this.dead) return; if (!this.act && !this.held) this[this.state](dt); if (this.act?.track) this.wantYaw = yawTo(this.pos, P.pos);
    this.move(dt); this.animate(dt); this.place(dt);
  }
  idle(dt) {
    if (this.stowSoon > 0) { this.stowSoon -= dt; if (this.stowSoon <= 0 && this.armed) this.sheathe(); } if (this.health < this.maxHealth) this.health = Math.min(this.maxHealth, this.health + dt * 4);
    if (this.goal) { if (this.walkTo(this.goal, this.k.walk) || (this.goalT -= dt) < 0) { this.goal = null; this.wait = rand(4, 11); const f = this.C.fireNear(this.pos, 3.4); if (f) this.wantYaw = yawTo(this.pos, f.pos); } return; }
    this.wait -= dt; if (this.wait > 0) return; const r = this.spec.r ?? 4, f = Math.random() < .4 && this.C.fireNear(this.home, r + 5);
    for (let i = 0; i < 6; i++) { const a = rand(6.283), q = f ? V(f.pos.x + Math.sin(a) * 1.7, 0, f.pos.z + Math.cos(a) * 1.7) : V(this.home.x + Math.sin(a) * r * Math.sqrt(Math.random()), 0, this.home.z + Math.cos(a) * r * Math.sqrt(Math.random())); q.y = this.G.world.height(q.x, q.z); if (q.y > this.G.world.water + .15 && this.col.clear(V(this.pos.x, this.pos.y + .7, this.pos.z), V(q.x, q.y + .7, q.z))) { this.goal = q; this.goalT = 14; return; } } this.wait = 2;
  }
  suspect(dt) { // turns to the noise, then goes and looks
    this.wantYaw = yawTo(this.pos, this.lastSeen); this.wait -= dt; if (this.wait > 0) return; if (this.alert > .5 && this.inspect < 7 && flatDist(this.pos, this.home) < 26) { this.inspect += dt; if (!this.walkTo(this.lastSeen, this.k.walk * 1.15, 1.4)) return; } this.inspect = 9; this.wantYaw += Math.sin(this.G.now * 1.3 + this.i) * 1.1; if (this.alert < .2) { this.state = 'return'; this.goal = null; }
  }
  return(dt) { if (this.alert > .38 && this.sees) { this.state = 'suspect'; this.wait = .5; this.inspect = 0; return; } if (this.stowSoon > 0) { this.stowSoon -= dt; if (this.stowSoon <= 0 && this.armed) this.sheathe(); } if (this.walkTo(this.home, 1.7, 1.2)) { this.state = 'idle'; this.wait = rand(2, 5); this.stuckT = 0; } else if ((this.stuckT = (this.stuckT ?? 0) + dt) > 60 && this.far > 45) { this.pos.copy(this.home); this.stuckT = 0; } }
  draw() { this.drawing = true; this.anim.play('draw', { layer: 'upper', fade: .12, restart: true }); const [d, ev] = timing(this.anim, 'draw'); this.up = { t: 0, at: ev.drawn ?? .4, d, f: () => { this.setArmed(true); this.C.emit('draw', { who: this, pos: this.pos.clone() }); } }; }
  sheathe() { this.drawing = true; this.anim.play('sheathe', { layer: 'upper', fade: .15, restart: true }); const [d, ev] = timing(this.anim, 'sheathe'); this.up = { t: 0, at: ev.sheathed ?? .8, d, f: () => { this.setArmed(false); this.C.emit('sheathe', { who: this, pos: this.pos.clone() }); } }; }
  stepUpper(dt) { const u = this.up; if (!u) return; u.t += dt; if (u.f && u.t >= u.at) { u.f(); u.f = null; } if (u.t >= u.d - .1) { if (this.anim.upper === 'draw' || this.anim.upper === 'sheathe') this.anim.stopUpper(.18); this.up = null; this.drawing = false; } }

  fight(dt) {
    const C = this.C, P = C.P, k = this.k, d = flatDist(this.pos, P.pos), dy = P.pos.y - this.pos.y; if (!this.armed && !this.drawing) this.draw();
    const seen = this.sees || this.lost < 1.2, target = seen ? P.pos : this.lastSeen, home = flatDist(this.pos, this.home); if (P.dead || home > 46 || this.lost > 9 || (d > 34 && this.lost > 3)) return this.forget();
    this.wantYaw = yawTo(this.pos, target); this.cd -= dt; if (!seen) { C.release(this); if (this.walkTo(target, k.run * .8, 1)) this.wantYaw += Math.sin(C.time * 1.7 + this.i) * 1.2; return; }
    const reach = Math.abs(dy) < 1.3 && !P.climbing && !P.inWater; if (!reach) { // he is up there: spread below, watch, give up in the end
      C.release(this); this.out += dt; if (this.out > 22) { this.out = 0; return this.forget(); } if (d > 6.5) this.walkTo(target, k.run * .8, 5); else if (d < 3.4) this.walkAway(target, 1.3); else this.strafe(target, .7, dt); this.setBlock(false); return; } this.out = 0;
    if (this.blocking && (this.blockT -= dt) <= 0) this.setBlock(false);
    if (this.token) { this.token -= dt; const go = 2.15 + (this.next?.long ?? 0); if (d < go && this.armed && !this.drawing && Math.abs(wrap(this.wantYaw - this.yaw)) < .5) return this.strike(d); if (this.token <= 0) { C.release(this); this.cd = rand(.4, 1); } this.walkTo(P.pos, d > 4 ? k.run : k.run * .72, .9); return; }
    if (this.cd <= 0 && this.armed && !this.blocking && d < 8) { const w = Math.random(); let s = 0; const name = k.attacks.find(a => (s += a[1]) >= w)?.[0] ?? 'e_attack1'; if (C.request(this)) { this.token = 2.6; this.next = { name, long: name === 'heavy' ? .5 : name === 'e_attack2' ? .15 : 0 }; } else this.cd = rand(.25, .6); }
    const ring = k.ring + (this.i % 3) * .3; if (d > ring + 2.5) this.walkTo(P.pos, k.run, ring); else if (d > ring + .7) this.walkTo(P.pos, 1.7, ring); else if (d < ring - .8) this.walkAway(P.pos, 1.5); else this.strafe(P.pos, 1.05, dt);
  }
  strafe(c, sp, dt) { this.circleT -= dt; if (this.circleT <= 0) { this.circleT = rand(1.4, 3.8); this.circle = Math.random() < .3 ? 0 : Math.random() < .7 ? this.circle || 1 : -(this.circle || 1); } const f = fwd(yawTo(this.pos, c)), s = this.C.crowd(this) || this.circle; this.go(t1.set(-f.z * s, 0, f.x * s), sp * (s ? 1 : 0)); if (this.blocked) { this.circle = -this.circle || 1; this.circleT = 2; } }
  walkAway(c, sp) { const f = fwd(yawTo(c, this.pos)); this.go(f, sp); }
  /** true when there. Local avoidance is a fan of short rays */
  walkTo(c, sp, near = .5) { const d = flatDist(this.pos, c); if (d < near) return true; this.go(fwd(yawTo(this.pos, c)), sp * clamp(d / 1.2, .45, 1), d); if (this.state !== 'fight') this.wantYaw = Math.atan2(this.want.x, this.want.z); return false; }
  free(yaw, far) { const f = fwd(yaw), W = this.G.world, y = W.height(this.pos.x + f.x, this.pos.z + f.z); if (y < W.water + .05 && this.pos.y < 1) return false; if (this.support?.item == null && Math.abs(y - this.pos.y) > .95) return false; for (const h of [.55, 1.3]) if (this.col.raycast(wp.set(this.pos.x, this.pos.y + h, this.pos.z), f, far, { terrain: false })) return false; return true; }
  go(dir, sp, d = 9) {
    this.steerT -= this.C.dt; if (this.steerT <= 0) { this.steerT = this.far < 40 ? .14 : .4; const y = Math.atan2(dir.x, dir.z), far = Math.min(1.5, d); this.blocked = !this.free(y, far); if (!this.blocked) this.steer = Math.abs(this.steer) > .1 && this.free(y + this.steer * .5, far) ? this.steer * .5 : 0; else { const s = Math.sign(this.steer) || (Math.random() < .5 ? 1 : -1); this.steer = [.55, -.55, 1.05, -1.05, 1.6, -1.6, 2.2, -2.2].map(a => a * s).find(a => this.free(y + a, far)) ?? 2.8 * s; } }
    const a = Math.atan2(dir.x, dir.z) + this.steer; this.want.set(Math.sin(a) * sp, 0, Math.cos(a) * sp);
  }

  /** answers at once after a guard or a beating, when the fight manager allows it */
  riposte() { if (this.dead || this.broken > 0 || !this.armed || !this.aware || flatDist(this.pos, this.C.P.pos) > 3.2 || !this.C.request(this, true)) return false; this.token = 1.5; this.next = { name: this.k.tough > 1.5 && Math.random() < .35 ? 'e_attack2' : 'e_attack1' }; this.hitsTaken = 0; this.strike(flatDist(this.pos, this.C.P.pos), .16); return true; }
  strike(d, from = 0) {
    const { name } = this.next ?? { name: 'e_attack1' }, k = this.k, C = this.C, heavy = name !== 'e_attack1', fierce = name === 'heavy', [, ev] = timing(this.anim, name), sp = k.tempo * (fierce ? .86 : 1), move = clamp(d - 1.2, .15, fierce ? 1.9 : 1.35); this.warned = false; this.cd = rand(...k.gap); this.setBlock(false);
    const a = this.do(name, { speed: sp, from, fade: from ? .1 : .14, move, track: true, armor: fierce, onEvent: n => {
      if (n === 'swing') { a.track = false; C.emit('swing', { pos: this.pos.clone(), heavy, n: 1, who: this }); this.swinging = true; if (this.ribbon ??= C.ribbonFor(this)) this.ribbon.set(...(fierce ? [1, .42, .3] : [.72, .78, .9]), fierce ? 1 : .7); }
      if (n === 'hit_start') { this.hot = { dmg: k.dmg[heavy ? 1 : 0], heavy, fierce, done: false }; } if (n === 'hit_end') this.cool = true;
      if (n === 'cancel' && this.combo < 1 && k.health > 100 && name === 'e_attack1' && Math.random() < .5 && flatDist(this.pos, C.P.pos) < 2.8) { this.combo++; this.next = { name: 'e_attack2' }; this.chain = true; this.strike(flatDist(this.pos, C.P.pos)); this.chain = false; } }, onEnd: () => { this.swinging = false; this.hot = null; this.cool = false; if (!this.chain) { this.combo = 0; C.release(this); } } });
    a.strike = true; a.firm = from ? from : ev.swing * .45; a.warn = Math.max(.05, ev.swing - .30 * sp); a.fierce = fierce;
  }
  /** called by the fight manager after the pose of the frame is known */
  attackFrame(dt) {
    const a = this.act; if (a?.strike && !this.warned && a.t >= a.warn) { this.warned = true; const b = this.blade.last ?? this.blade.tick().at(-1); this.C.fx.glint(b.b.clone().lerp(b.a, .15), a.fierce); this.C.emit('telegraph', { pos: this.pos.clone(), heavy: a.fierce, enemy: this }); }
    if (this.armed && this.far < 40) { const s = this.blade.tick(); if (this.swinging && this.ribbon) this.ribbon.push(s, dt); if (this.hot && !this.hot.done) this.C.strikePlayer(this, s, this.hot); } if (this.cool) { this.hot = null; this.cool = false; this.swinging = false; }
  }
  /** the player starts a cut at this one */
  react(heavy, sure = 0) {
    if (this.dead || !this.aware || this.act || this.reactT > 0 || !this.armed || this.drawing || this.broken > 0) return; this.reactT = .45; const k = this.k, r = Math.random() * (sure ? k.slip + k.guard : 1), tired = this.posture > .8 ? .4 : 1, pressed = this.hitsTaken >= 2 ? .35 : 0;
    if (r < k.slip + pressed * .5) { this.C.release(this); this.do('dodge_b', { speed: 1.05, fade: .07, move: -2 }); this.cd = Math.min(this.cd, rand(.2, .7)); } else if (r < k.slip + (k.guard + pressed) * tired && !(heavy && Math.random() < .5)) { this.setBlock(true); this.blockT = rand(.7, 1.2); }
  }

  // ------------------------------------------------------------------ body
  move(dt) {
    const W = this.G.world, a = this.act; let vx = this.want.x, vz = this.want.z; if (this.blocking) { vx *= .5; vz *= .5; }
    if (a) { const m = a.fn(clamp(a.t / a.d, 0, 1)), v = clamp((m - a.last) / dt, -9, 9); a.last = m; const f = fwd(this.yaw); vx = f.x * v; vz = f.z * v; this.vel.set(vx, 0, vz); } else { const k = 1 - Math.exp(-9 * dt); this.vel.x += (vx - this.vel.x) * k; this.vel.z += (vz - this.vel.z) * k; }
    if (!this.held) { const s = this.C.separation(this, t2); this.vel.x += s.x; this.vel.z += s.z; } const turn = wrap(this.wantYaw - this.yaw); if (!a || a.track) this.yaw = wrap(this.yaw + clamp(turn * (1 - Math.exp(-TURN * dt)), -5.5 * dt, 5.5 * dt)); if (this.held) return;
    const mx = (this.vel.x + this.push.x) * dt, mz = (this.vel.z + this.push.z) * dt; this.push.multiplyScalar(Math.exp(-6.5 * dt)); if (Math.abs(mx) + Math.abs(mz) < 1e-5 && this.support !== undefined) return;
    const ox = this.pos.x, oz = this.pos.z, p = t1.set(ox + mx, this.pos.y + .3, oz + mz); this.col.capsule(p, R, H - .3); let nx = p.x, nz = p.z; const h = W.height(nx, nz); if ((h < W.water + .02 && this.pos.y < 1) || h - this.pos.y > .5) { nx = ox; nz = oz; } this.pos.x = nx; this.pos.z = nz;
    const g = this.col.ground(nx, this.pos.y, nz, .55, 1.6); if (g) { if (this.act && g.point.y < this.pos.y - .8) { this.pos.x = ox; this.pos.z = oz; } else { this.support = g; this.pos.y = g.point.y > this.pos.y ? damp(this.pos.y, g.point.y, 22, dt) : Math.max(g.point.y, this.pos.y - 7 * dt); } } else this.pos.y = Math.max(W.height(nx, nz), this.pos.y - 7 * dt); this.pos.y = Math.max(this.pos.y, W.height(nx, nz));
  }
  pace(n) { return this.anim.meta[n]?.speed || { walk: 1.5, jog: 3.6, sprint: 6.6, c_walk: 1.6, c_run: 4, c_back: 1.5, c_left: 1.5, c_right: 1.5 }[n] || 1.5; }
  animate(dt) {
    this.stepUpper(dt); const A = this.anim, v = Math.hypot(this.vel.x, this.vel.z); if (!this.act) {
      if (v < .22) { const fire = !this.aware && this.state === 'idle' && this.C.fireNear(this.pos, 3.2); A.play(this.aware || this.armed ? 'c_idle' : fire && Math.abs(wrap(yawTo(this.pos, fire.pos) - this.yaw)) < .5 ? 'warm_hands' : 'idle', { fade: .28, loop: true }); }
      else { const f = fwd(this.yaw), a = (this.vel.x * f.x + this.vel.z * f.z) / v, b = (-this.vel.x * f.z + this.vel.z * f.x) / v, c = this.armed, k = sm(1.8, 3.2, v), F = Math.max(0, a) ** 2, parts = c ? [['c_walk', F * (1 - k)], ['c_run', F * k], ['c_back', Math.max(0, -a) ** 2], ['c_left', Math.max(0, -b) ** 2], ['c_right', Math.max(0, b) ** 2]] : [['walk', 1 - k], ['jog', k]]; let st = 0, w = 0; for (const [n, x] of parts) if (x > .001) { st += x * this.pace(n) * A.duration(n); w += x; } A.blend(c ? 'guard' : 'move', parts.map(([name, w]) => ({ name, w })), { fade: .18, rate: clamp(v / (st / w || 1), .4, 2.4) }); } }
    if (this.far < 60 || (this.skip = !this.skip)) A.update(this.far < 60 ? dt : dt * 2);
  }
  place(dt) {
    const r = this.actor.root; r.position.copy(this.pos); r.rotation.set(0, this.yaw, 0); r.updateMatrixWorld(true); if (!r.visible || this.far > 26 || this.dead) return; if (!this.pose) return; const P = this.C.P, look = (this.aware || this.state === 'suspect') && !this.act; this.pose.look(dt, look && P ? wp.set(P.pos.x, P.pos.y + 1.5, P.pos.z) : null, this.yaw, .8); const w = this.G.weather?.wind ?? .3; r.updateMatrixWorld(true); this.springs.update(dt, t2.set(.8, .15, .55).multiplyScalar(1.2 + w * 6));
  }
  /** before the pose is written again */
  restore() { this.pose?.restore(); }

  // ------------------------------------------------------------------ being hit. Returns 'flesh' | 'block' | null
  hit({ dmg, from, heavy = false, strong = false, point, dir, sure = false }) {
    if (this.dead) return null; const C = this.C, k = this.k, front = Math.abs(wrap(yawTo(this.pos, from) - this.yaw)) < 1.25, back = flatDist(this.pos, from) > .01 ? fwd(yawTo(from, this.pos)) : fwd(this.yaw); this.hitT = 0;
    if (this.blocking && front && !sure) { this.posture += (heavy ? .55 : .24) / k.tough; this.push.addScaledVector(back, heavy ? 3.4 : 2); if (this.posture >= 1) this.crack(); else { this.guards = (this.guards ?? 0) + 1; const back2 = this.guards >= 2 || Math.random() < (k.tough > 1.5 ? .5 : .3); this.do('block_hit', { fade: .04, speed: heavy ? .8 : 1.1, dur: back2 ? .24 : null, onEnd: c => { if (!c && back2) { this.guards = 0; this.riposte(); } } }); this.setBlock(true); this.blockT = rand(.3, .7); this.cd = Math.min(this.cd, rand(.2, .7)); } return 'block'; }
    if (!this.aware) dmg *= 1.6; if (this.broken > 0) dmg *= 1.35; this.health = Math.max(0, this.health - dmg); this.posture += (heavy ? .36 : .17) / k.tough; this.hitsTaken++; this.setBlock(false); if (this.health <= 0) { this.die(from); return 'flesh'; } if (!this.aware) this.spot();
    this.push.addScaledVector(back, heavy ? 4.2 : 2.4); if (this.posture >= 1 && !(this.broken > 0)) this.crack(); else if (this.act?.armor || (k.tough > 1.5 && this.act?.strike && !heavy) || (this.act?.strike && this.act.t >= this.act.firm && !heavy && !strong)) { /* the blow goes through */ } else if (this.broken <= 0) { C.release(this); this.do(front ? 'hit_f' : 'hit_b', { fade: .045, speed: heavy ? .85 : 1.12, dur: this.hitsTaken >= 2 ? .3 : null, onEnd: c => { if (c || this.hitsTaken < 2) return; const q = Math.random(); if (q < .45 && this.riposte()) return; this.reactT = 0; this.react(false, 1); this.hitsTaken = 0; } }); this.cd = Math.max(this.cd, rand(.2, .6)); }
    return 'flesh';
  }
  /** the player turned the blade aside */
  parried() { this.C.release(this); this.hot = null; this.swinging = false; this.posture += .5 / this.k.tough; this.hitT = 0; this.push.addScaledVector(fwd(this.yaw), -2.6); if (this.posture >= 1) this.crack(); else this.do('stagger', { fade: .05, speed: 1.35, dur: .95 }); this.cd = rand(.7, 1.5); }
  /** posture broken: open to an execution */
  crack() { this.posture = 1; this.broken = 2.6; this.C.release(this); this.hot = null; this.do('stagger', { fade: .06, speed: .72, dur: 1.16, onEnd: c => { if (!c && !this.dead && this.broken > 0) this.do('stagger', { from: .9, speed: .12, dur: 1.1, fade: .3 }); } }); this.C.emit('enemy.broken', { enemy: this }); }
  die(from, clip = 'death') {
    if (this.dead) return; const C = this.C; this.dead = true; this.health = 0; this.deadT = 0; this.alert = 0; this.setBlock(false); this.act = null; this.hot = null; this.swinging = false; this.held = false; C.release(this); this.up = null; this.anim.stopUpper(.08); this.anim.play(clip, { fade: .09, restart: true }); this.dropAt = timing(this.anim, clip)[1].drop_weapon ?? .66; C.died(this);
  }
  updateDead(dt) {
    this.deadT += dt; const t = this.deadT, r = this.actor.root; if (this.buried) return; r.visible = this.far < 115; if (t < 3) { const m = this.push; if (m.lengthSq() > .01) { const p = t1.set(this.pos.x + m.x * dt, this.pos.y + .3, this.pos.z + m.z * dt); this.col.capsule(p, R, 1); this.pos.x = p.x; this.pos.z = p.z; m.multiplyScalar(Math.exp(-6 * dt)); const g = this.col.ground(p.x, this.pos.y, p.z, .6, 3); if (g) this.pos.y = g.point.y; } this.anim.update(dt); this.place(dt); if (this.armed && !this.dropped && t > this.dropAt) this.drop(); if (this.dropped) this.fall(dt); else if (this.far < 30) { r.updateMatrixWorld(true); this.springs.update(dt, t2.set(1, 0, .6)); } return; }
    const B = 16, k = sm(B, B + 12, t), z = sm(B + 9, B + 24, t); if (k <= 0) return; if (!this.mound) this.mound = this.C.mound(); const m = this.mound; m.visible = this.far < 115; const f = fwd(this.yaw), c = t1.copy(this.pos).addScaledVector(f, .12); m.position.set(c.x, this.G.world.height(c.x, c.z) > c.y - .3 ? c.y - .1 - z * .32 : c.y - .1 - z * .32, c.z); m.rotation.y = this.yaw; m.scale.set(1, Math.max(.02, k), 1); r.position.y = this.pos.y - k * .2 - z * .5; if (this.dropped) this.dropped.node.position.y = this.dropped.y - k * .12 - z * .1;
    if (t > B + 25) { this.buried = true; r.visible = false; m.visible = false; if (this.dropped) { this.actor.setWeapon(false); this.dropped = null; } }
  }
  drop() { const n = this.actor.katana; this.G.scene.attach(n); const g = this.col.ground(n.position.x, n.position.y, n.position.z, .8, 3), a = rand(6.28), q = new THREE.Quaternion().setFromUnitVectors(up, t1.set(Math.sin(a), 0, Math.cos(a))); q.multiply(new THREE.Quaternion().setFromAxisAngle(up, Math.abs(Math.sin(a)) > .7 ? 1.4 : 0)); this.dropped = { node: n, y: (g?.point.y ?? this.pos.y) + .03, v: 0, q, down: false }; this.armed = false; }
  fall(dt) { const d = this.dropped; if (d.down) return; d.v += 12 * dt; d.node.position.y -= d.v * dt; d.node.quaternion.slerp(d.q, 1 - Math.exp(-14 * dt)); if (d.node.position.y <= d.y) { d.node.position.y = d.y; d.node.quaternion.copy(d.q); d.down = true; this.C.fx.snow(d.node.position, 5, .16); this.C.emit('hit', { pos: d.node.position.clone(), surface: 'metal', heavy: false, soft: true, target: null }); } }
}
