// How a bandit fights: distance, turns (attack tokens of combat.js), blows in a row, feints, the archer, the angry chief, calls, fear and surrender. Base class of Enemy.
//
// Fair play: every real blow glints before it falls (red = cannot be parried, step aside), a feint never glints, at most C.level.tokens fighters strike in turn and the next one waits a moment.
import { V, clamp, wrap, rand, choose, yawTo, flatDist, fwd, timing, pick, lunge, rootAt } from './util.js';
import { BLOWS } from './kinds.js';

export class Brain {
  // ------------------------------------------------------------------ one frame of the fight
  fight(dt) {
    const C = this.C, P = C.P, k = this.k, d = flatDist(this.pos, P.pos), dy = P.pos.y - this.pos.y; if (!this.armed && !this.drawing) { if (this.gear.node && k.weapon !== 'knife') this.setArmed(true); else this.draw(); }
    const seen = this.sees || this.lost < 1.2, target = seen ? P.pos : this.lastSeen, home = flatDist(this.pos, this.home); if (P.dead || home > 46 || this.lost > 9 || (d > 34 && this.lost > 3)) return this.forget();
    this.wantYaw = yawTo(this.pos, target); this.cd -= dt; if (this.wantCall && this.callHelp(d)) return; if (this.role === 'bow') return this.archer(dt, d, target, seen);
    if (!seen) { C.release(this); if (this.walkTo(target, k.run * .8, 1)) this.wantYaw += Math.sin(C.time * 1.7 + this.i) * 1.2; return; }
    const reach = Math.abs(dy) < 1.3 && !P.climbing && !P.inWater; if (!reach) { // he is up there: spread below, watch, give up in the end
      C.release(this); this.pause = 0; this.out += dt; if (this.out > 22) { this.out = 0; return this.forget(); } if (d > 6.5) this.walkTo(target, k.run * .8, 5); else if (d < 3.4) this.walkAway(target, 1.3); else this.strafe(target, .7, dt); this.setBlock(false); return; } this.out = 0;
    if (this.phase === 1 && k.phase2 && this.health < this.maxHealth * .5 && !(this.broken > 0)) return this.rage();
    if (this.blocking && (this.blockT -= dt) <= 0) this.setBlock(false);
    if (this.pause > 0) { this.pause -= dt; if (this.pause <= 0 && this.plan.length) return this.strike(); return; }                                    // after a feint
    if (this.token) { const b = BLOWS[this.plan[0]] ?? BLOWS.cut; this.token -= dt; if (d < b.go && this.armed && !this.drawing && Math.abs(wrap(this.wantYaw - this.yaw)) < .5) return this.strike(); if (this.token <= 0) { C.release(this); this.cd = rand(.4, 1); } this.walkTo(P.pos, d > 4 ? k.run : k.run * .72, .9); return; }
    const near = k.close && d < 2.1; if ((this.cd <= 0 || (near && this.cd < .5)) && this.armed && !this.blocking && d < 8) { if (this.wind < .25) this.cd = rand(.5, 1); else if (C.request(this)) { this.token = 2.6; const wall = this.stopped >= C.level.learn && k.breaker && C.hero?.guard; if (wall) this.stopped = 0; this.plan = choose(wall ? k.breaker : near ? k.close : this.phase > 1 ? k.phase2 : k.plans).slice(); if (k.more && !BLOWS[this.plan.at(-1)].red && Math.random() < C.level.more * (C.press ? C.level.pack : 1)) this.plan.push(k.more); } else this.cd = rand(.25, .6); }
    if (d > 4 && !this.token && this.cd > .8 && (this.mockT = (this.mockT ?? rand(5, 14)) - dt) < 0) { this.mockT = rand(9, 20); if (this.role !== 'spear' && C.enemies.filter(e => e.aware).length > 1) return this.mock(); }
    // waiting for his turn: a place around the hero, the right distance for the weapon
    const tired = this.wind < .4 ? .7 : 0, ring = k.ring + (this.i % 3) * .3 + tired; if (d > ring + 2.5) this.walkTo(P.pos, k.run, ring); else if (d > ring + .7) this.walkTo(P.pos, this.role === 'knife' ? 2.6 : 1.7, ring); else if (d < ring - .8) this.walkAway(P.pos, this.role === 'spear' ? 2.2 : 1.5); else this.strafe(P.pos, this.role === 'knife' ? 1.8 : 1.05, dt);
  }
  /** answers at once after a guard or a beating, when the fight manager allows it */
  riposte() { const P = this.C.P; if (this.dead || this.broken > 0 || !this.armed || !this.aware || this.role === 'bow' || flatDist(this.pos, P.pos) > 3.2 || !this.C.request(this, true)) return false; this.token = 1.5; this.plan = this.k.close ? choose(this.k.close).slice() : [this.role === 'knife' ? 'stab' : this.role === 'club' ? 'shove' : this.k.tough > 1.5 && Math.random() < .35 ? 'over' : 'cut']; this.hitsTaken = 0; this.strike(.16); return true; }
  /** the blow that is not stopped by a light cut: he has decided to go through */
  answer() { if (!this.riposte()) return false; if (this.act?.strike) { this.act.armor = this.act.answer = true; if (this.k.more && this.k.tough < 1.5 && !this.plan.length) this.plan = [this.k.more]; } return true; }
  /** two cuts in the same rhythm are enough: he finds his balance again, then covers himself, slips away, or strikes through the third */
  breakOut() {
    if (this.dead || !this.aware || !this.armed || this.broken > 0 || this.open > 0 || this.down > 0) return; this.posture = Math.max(0, this.posture - .3); const k = this.k, g = k.guard * .7, s = this.perched ? 0 : k.slip * .7, r = Math.random() * (g + s + .7); this.hitsTaken = 0; if (r < s) return this.slip(); if (r >= g + s && this.answer()) return; if (g > 0) { this.setBlock(true); this.blockT = rand(.6, 1); } else this.slip();
  }
  slip() { this.C.release(this); const side = Math.random() < .4, n = side ? pick(this.anim, Math.random() < .5 ? 'side_l' : 'side_r', 'dodge_b') : 'dodge_b'; this.do(n, { speed: 1.05, fade: .07, move: n === 'dodge_b' ? -2 : kk => [-.35 * kk, -rootAt(this.anim, n, kk * timing(this.anim, n)[0], 4)] }); this.cd = Math.min(this.cd, rand(.2, .7)); }

  // ------------------------------------------------------------------ a blow, then the next one of the plan
  strike(from = 0, next = false) {
    const C = this.C, P = C.P, k = this.k, L = C.level, id = this.plan.shift() ?? 'cut', b = BLOWS[id], name = pick(this.anim, ...b.clip), d = flatDist(this.pos, P.pos), [D, ev] = timing(this.anim, name), sp = k.tempo * (b.tempo ?? 1) * rand(.94, 1.06) * (this.phase > 1 ? 1.07 : 1); if (b.clip[0] !== name) from = Math.min(from, ev.swing * .3);
    const step = clamp(d - b.near, b.near > 1.5 ? -.35 : .15, b.max); this.warned = false; this.cd = rand(...k.gap) * L.gap; this.wind = Math.max(0, this.wind - .26); this.setBlock(false); if (!next && !from && !b.red && !b.body && Math.random() < L.feint) { this.plan.unshift(id); this.trick = ev.swing - .10; } else this.trick = 0;
    const a = this.do(name, { speed: sp, from, fade: next ? .16 : from ? .1 : .14, move: b.slam || b.max > 3 ? kk => step * clamp((kk * D - (ev.swing - .3)) / (ev.hit_start + .04 - ev.swing + .3), 0, 1) : lunge(this.anim, name, step), track: true, armor: !!b.red && b.body !== 'grab', onEvent: n => this.blow(a, b, n), onEnd: () => { this.swinging = false; this.hot = null; this.cool = false; if (!this.chain) { this.plan = this.pause > 0 ? this.plan : []; if (!(this.pause > 0)) C.release(this); } } });
    a.strike = true; a.blow = b; a.firm = from ? from : ev.swing * .45; a.warn = Math.max(.04, ev.swing - (b.red ? .52 : .30) * sp); a.red = !!b.red; a.lift = b.clip[0] === 'jump_cut' && name === 'jump_cut'; a.late = !this.trick && !from && Math.random() < L.late ? ev.swing * .62 : 0;
  }
  blow(a, b, n) {
    const C = this.C, k = this.k; if (this.act !== a) return;
    if (n === 'swing') { a.track = false; C.emit('swing', { pos: this.pos.clone(), heavy: !!b.heavy, n: 1, who: this }); this.swinging = true; if (!b.body && (this.ribbon ??= C.ribbonFor(this))) this.ribbon.set(...(b.red ? [1, .42, .3] : [.72, .78, .9]), b.red ? 1 : k.weapon === 'club' ? .35 : .7); }
    if (n === 'hit_start' || n === 'hit1_start') this.hot = { dmg: k.dmg[b.heavy ? 1 : 0] * (b.k ?? 1), heavy: !!b.heavy, fierce: !!b.red, body: b.body, low: b.low, done: false }; if (n === 'hit_end' || n === 'hit1_end') this.cool = true;
    if (n === 'slam' && b.slam) { const p = this.blade.last?.b ?? this.pos; C.fx.snow(p, 16, .42); C.quake(p); }
    if (n === 'cancel' && this.plan.length) { const go = BLOWS[this.plan[0]].go + .5; if (flatDist(this.pos, C.P.pos) < go && !C.P.dead) { this.chain = true; this.strike(0, true); this.chain = false; if (a.answer && this.act?.strike) this.act.armor = this.act.answer = true; } else this.plan = []; }
  }
  /** called by the fight manager after the pose of the frame is known */
  attackFrame(dt) {
    const a = this.act; if (a?.strike) {
      if (this.trick && a.t >= this.trick) { this.trick = 0; this.pause = rand(.18, .38); this.act = null; this.swinging = false; this.anim.play('c_idle', { fade: .16, loop: true }); this.C.emit('cloth', { pos: this.pos.clone() }); return; }
      if (a.late && a.t >= a.late) { a.late = 0; a.keep = a.speed; a.slowT = rand(.18, .34); a.speed *= .22; this.anim.setSpeed(a.speed); } if (a.slowT > 0 && (a.slowT -= dt) <= 0) { a.speed = a.keep; this.anim.setSpeed(a.speed); }
      if (!this.warned && !this.trick && !(a.slowT > 0) && a.t >= a.warn) { this.warned = true; const b = this.blade.last ?? this.blade.tick().at(-1), p = a.blow.body === 'grab' ? V(this.pos.x, this.pos.y + 1.45, this.pos.z).addScaledVector(fwd(this.yaw), .35) : b.b.clone().lerp(b.a, .15); this.C.fx.glint(p, a.red); this.C.emit('telegraph', { pos: this.pos.clone(), heavy: a.red, red: a.red, enemy: this }); }
    }
    if (this.armed && this.far < 40) { const s = this.blade.tick(); if (this.swinging && this.ribbon && !a?.blow?.body) this.ribbon.push(s, dt); if (this.hot && !this.hot.done) { if (this.hot.body) this.C.strikeBody(this, this.hot); else this.C.strikePlayer(this, s, this.hot); } } if (this.cool) { this.hot = null; this.cool = false; this.swinging = false; }
  }
  /** the player cuts at this one out of a jump. The first one surprises; whoever sees it again within ten seconds reads it: he slips away or catches it on a firm guard, and answers */
  leapt() { const t = this.C.time; this.airs = t - (this.airT ?? -99) < 10 ? this.airs + 1 : 1; this.airT = t; const read = this.airs >= 2; if (read) { this.reactT = 0; this.airRead = t; } this.react(!read, read ? 1 : 0); }
  /** the player starts a cut at this one. low: at the legs */
  react(heavy, sure = 0, low = false) {
    if (this.dead || !this.aware || this.act || this.pair || this.reactT > 0 || !this.armed || this.drawing || this.broken > 0 || this.open > 0) return; this.reactT = .45; this.pause = 0; const k = this.k, L = this.C.level, G = k.guard * L.guard, r = Math.random() * (sure ? k.slip + G + .001 : 1), tired = (this.posture > .8 ? .4 : 1) * (this.wind < .3 ? .6 : 1), pressed = this.hitsTaken >= 2 ? .45 * this.C.wits : (this.C.hero?.combo ?? 0) > 2 ? .15 : 0, can = k.guard > 0;
    if (r < k.slip * tired + pressed * .5 && k.slip > 0 && !this.perched) this.slip();
    else if (can && r < k.slip + (G + pressed) * tired && !(heavy && Math.random() < .5) && !(low && Math.random() < .5)) { this.setBlock(true); this.blockT = rand(.7, 1.2); }
  }

  // ------------------------------------------------------------------ the archer: far, high or behind the others, one arrow at a time, runs from the blade
  archer(dt, d, target, seen) {
    const C = this.C, P = C.P, k = this.k; if (this.drawn > 0) return this.aim(dt, d, seen); this.gear.drawn = false;
    if (d < 1.9 && Math.abs(P.pos.y - this.pos.y) < 1 && this.cd < 1.2 && C.request(this)) { this.token = 1; this.plan = ['shove']; return this.strike(); }
    if (d < 6.5 && !this.perched && seen) { this.walkAway(P.pos, d < 4.5 ? k.run * .85 : 2); this.wantYaw = d < 4.5 ? Math.atan2(this.want.x, this.want.z) : this.wantYaw; if (this.blocked && this.cd <= 0) this.cd = .1; if (d > 3.2 && this.blocked === false) return; }
    if (seen && this.cd <= 0 && d < 30 && C.requestShot(this)) { const n = 'bow_draw'; this.drawn = 1; this.do(pick(this.anim, n, 'interact'), { fade: .15, speed: 1.05, track: true, onEvent: e => { if (e === 'nock') this.gear.drawn = true; }, onEnd: c => { if (c) { this.drawn = 0; this.gear.drawn = false; C.releaseShot(this); } else { this.aimT = rand(.45, .95) / C.level.aim; this.anim.play(pick(this.anim, 'bow_aim', 'c_idle'), { fade: .1, loop: true }); } } }); return; }
    if (this.perched) return; if (!seen) { this.walkTo(target, k.run * .6, 7); return; } if (d > k.ring + 6) this.walkTo(target, k.run * .8, k.ring); else if (d > 8) this.strafe(P.pos, 1.1, dt);
  }
  aim(dt, d, seen) {
    const C = this.C, P = C.P; if (this.act) return; this.anim.play(pick(this.anim, 'bow_aim', 'c_idle'), { fade: .1, loop: true }); if (!this.warned2 && this.aimT < .38) { this.warned2 = true; const p = this.hand('L'); this.C.fx.glint(p, false); C.emit('telegraph', { pos: this.pos.clone(), heavy: false, arrow: true, enemy: this }); }
    const free = seen && C.lane(this); if (this.aimT > 0 || !free) { this.aimT -= dt; if (this.aimT < -2.2) { this.drawn = 0; this.gear.drawn = false; this.warned2 = false; this.cd = rand(.5, 1); C.releaseShot(this); } if (this.aimT > 0) return; if (!free) return; }
    this.drawn = 0; this.warned2 = false; this.cd = rand(...this.k.gap) * C.level.gap; const from = this.hand('R'), v = 31, T = this.pos.distanceTo(P.pos) / v, lead = V(P.vel.x, 0, P.vel.z).multiplyScalar(T * rand(.25, .75) * C.level.aim), q = V(P.pos.x, P.pos.y + 1.12, P.pos.z).add(lead); this.gear.drawn = false; this.do(pick(this.anim, 'bow_shoot', 'interact'), { fade: .04 }); C.arrows.shoot(this, from, q, this.k.dmg[0], v); C.emit('swing', { pos: this.pos.clone(), heavy: false, n: 2, who: this, arrow: true }); C.releaseShot(this);
  }
  hand(s) { const b = this.actor.bones['hand_' + s]; return b ? b.getWorldPosition(V()) : V(this.pos.x, this.pos.y + 1.4, this.pos.z); }

  // ------------------------------------------------------------------ nerves
  /** the first who sees the hero shouts to those who are further away; he can be stopped before the shout */
  callHelp(d) { this.wantCall = false; const far = this.C.enemies.filter(o => o !== this && !o.aware && !o.cowed && !o.yielded && o.pos.distanceTo(this.pos) < 28); if (d < 5 || !far.length || !this.anim.has('call')) return false; this.do('call', { fade: .16, track: false, onEvent: n => { if (n === 'call') { this.C.emit('enemy.call', { enemy: this, pos: this.pos.clone() }); this.C.rally(this, 28); } } }); this.wantYaw = yawTo(this.pos, far[0].pos); return true; }
  mock() { this.do(pick(this.anim, 'taunt'), { fade: .2, track: true, onEvent: n => { if (n === 'taunt') this.C.emit('enemy.taunt', { enemy: this }); } }); }
  /** half dead, the chief throws himself into the fight: sword overhead, longer rows of blows, leaps */
  rage() { this.phase = 2; this.set = 'jodan'; this.C.release(this); this.posture = 0; this.k = { ...this.base, gap: this.base.gap.map(x => x * .72), guard: this.base.guard * .6, ring: 3.3, run: this.base.run * 1.15 }; this.do(pick(this.anim, 'taunt'), { fade: .16, track: true, armor: true, speed: 1.15, onEvent: n => { if (n === 'taunt') { this.C.emit('enemy.rage', { enemy: this }); this.C.shake(.08); this.C.fx.snow(this.pos, 10, .3); } } }); this.cd = .2; this.C.rally(this, 30); }
  /** alone and badly hurt: some give up */
  nerve() { if (this.role === 'chief' || this.dead || this.health > this.maxHealth * .32 || this.tested) return; this.tested = true; const left = this.C.enemies.some(o => o !== this && o.aware && o.far < 22); if (!left && Math.random() < .4) this.lose = true; }
  /** the chief is down (or everybody is) */
  scare(from) { if (this.dead || this.yielded || this.role === 'chief') return; const r = Math.random(); if (r < .34) return; this.stopBlow(); this.setBlock(false); this.drawn = 0; this.state = 'afraid'; this.fearT = 0; this.give = r > .72 && this.role !== 'bow'; if (this.perched) { this.state = 'fight'; return; } const n = pick(this.anim, 'fear_back', 'dodge_b'); this.do(n, { fade: .12, speed: rand(.9, 1.15), move: lunge(this.anim, n, -.8), track: true, onEvent: e => { if (e === 'gasp') this.C.emit('enemy.fear', { enemy: this }); } }); }
  afraid(dt) {
    const P = this.C.P, d = this.far; this.fearT += dt; this.wantYaw = yawTo(this.pos, P.pos); if (this.give) { if (d < 9 || this.fearT > 4) return this.surrender(); } else if (this.fearT < 2.4 && d > 5) { this.anim.play(pick(this.anim, 'fear_idle', 'c_idle'), { fade: .2, loop: true, layer: 'base' }); return; }
    const a = fwd(yawTo(P.pos, this.pos)); this.go(a, this.k.run * 1.02); this.wantYaw = Math.atan2(this.want.x, this.want.z); if (d > 30 || this.fearT > 16) { this.cowed = true; this.forget(); this.alert = 0; }
  }
  surrender() { this.C.release(this); this.setBlock(false); this.aware = false; this.alert = 0; this.yielded = true; this.state = 'yield'; this.yieldT = 0; this.wantYaw = yawTo(this.pos, this.C.P.pos); this.C.emit('enemy.surrender', { enemy: this }); this.do(pick(this.anim, 'surrender', 'sit_down'), { fade: .18, track: true, onEvent: n => { if (n === 'drop_weapon' && !this.dropped) this.drop(); } }); }
  /** on his knees until the hero has gone; then he slips away, and will not fight again before the next life of the camp */
  yield(dt) { this.yieldT += dt; const up = this.yieldT > 6 && (this.far > 13 || this.yieldT > 50); if (!up) { this.anim.play(pick(this.anim, 'surrender_idle', 'sit'), { fade: .25, loop: true }); return; } this.yielded = false; this.cowed = true; this.state = 'return'; this.do(pick(this.anim, 'stand_up'), { fade: .3 }); }
}
