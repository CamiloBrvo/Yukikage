// One villager: his day (role), his way home at night or in a blizzard, his glances and his words.
import * as THREE from 'three';
import { makeActor } from '../player/actor.js';
import { Pose } from '../player/pose.js';
import { Springs } from '../player/springs.js';
import { surfaceOf } from '../player/parkour.js';
import { loadModel } from '../core/world.js';
import { actorMaterial } from '../render/materials.js';
import { repaint, hueShift } from './paint.js';
import { V, wrap, flat, yawTo, rand, clamp, choose, stand, Walker } from './walk.js';
import { Voice } from './dialogues.js';
/** other clothes for the same model: [hue, width, new hue, saturation, value] */
const CLOTHES = { villager_m: [null, [220, 34, 28, .95, 1.05]], villager_f: [null, [350, 30, 168, .5, .92], [350, 30, 222, .48, .95]] };
const FAR = 95, NEAR = 32, eye = V(), wind = V(), t1 = V();

export class Villager {
  constructor(L, spec, i) {
    const G = L.G, W = G.world, y = W.col.ground(spec.x, W.height(spec.x, spec.z), spec.z, spec.role === 'sit_bench' ? .3 : 1.2, 3)?.point.y ?? W.height(spec.x, spec.z);
    Object.assign(this, { L, G, W, spec, i, kind: spec.kind, role: spec.role, home: V(spec.x, y, spec.z), homeYaw: spec.yaw, voice: new Voice(i), eye: 1.55, state: 'work', act: null, t: rand(2, 9), talkT: 0, inside: false, far: 999, acc: rand(.1), offset: rand(-.4, .5), dead: false, sat: spec.role === 'sit_bench' });
    this.name = this.label = this.voice.p.label; this.w = new Walker(G, this.home.clone(), spec.yaw); this.pos = this.w.pos; this.pos.y = y;
    this.target = { pos: V(), label: this.label, verb: 'Parler', reach: 2.1, weight: -.1, enabled: true, run: P => this.talk(P) };
  }
  get yaw() { return this.w.yaw; }
  async init() {
    const a = this.actor = await makeActor(this.G, this.kind, { tint: { villager_m: 0x2b3b5c, villager_f: 0x8a3348, monk: 0xa9742e }[this.kind] }); a.root.name = 'villager_' + this.i; a.katana.visible = false; const c = CLOTHES[this.kind]?.[this.L.G.world.layout.npcs.filter((n, k) => k < this.i && n.kind === this.kind).length % 3]; if (c && !a.standIn) { const f = hueShift(...c); a.body.traverse(o => { if (o.isMesh && /cloth_/.test(o.material.name)) repaint(o, this.kind + c[2], true, f); }); } this.anim = a.anim; this.pose = new Pose(a); this.springs = new Springs(a); a.anim.onStep = f => this.footstep(f);
    if (this.role === 'sweep') { const g = await loadModel('figures'), b = g?.scene.getObjectByName('broom')?.clone(); if (b && a.bones.weapon_R) { b.traverse(o => { if (o.isMesh) { o.material = actorMaterial(o.material); o.castShadow = o.receiveShadow = true; } }); b.position.set(0, 0, 0); a.bones.weapon_R.add(b); this.broom = b; } }
    if (this.role === 'talk') this.open(); this.spots(); this.house = this.findHouse(); this.pose.lw = 0; if (this.wantsHome()) this.snapHome(); this.work(true); this.place(1 / 60); return this;
  }

  // ------------------------------------------------------------------ places
  /** turns the back to a wall or a stall that is too close */
  open() { const o = V(this.home.x, this.home.y + 1.1, this.home.z), free = a => this.W.col.raycast(o, V(Math.sin(a), 0, Math.cos(a)), 6)?.distance ?? 6; if (free(this.homeYaw) > 2.4) return; let b = this.homeYaw, bd = 0; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.283, d = Math.min(free(a), free(a + .35), free(a - .35)) - .4 * Math.abs(wrap(a - this.homeYaw)) / 3; if (d > bd) { bd = d; b = a; } } this.homeYaw = this.w.yaw = this.w.want = wrap(b); }
  /** one or two spots nearby for small walks */
  spots() {
    this.second = null; if (this.role === 'sit_bench' || this.role === 'pray' || this.role === 'warm_hands') return; const o = this.home;
    for (let k = 0; k < 40 && !this.second; k++) { const a = rand(6.283), d = rand(3, 6.5), x = o.x + Math.sin(a) * d, z = o.z + Math.cos(a) * d; let y = o.y; for (let s = 1; s <= 12 && y !== null; s++) y = stand(this.W, o.x + (x - o.x) * s / 12, o.z + (z - o.z) * s / 12, y, .4); if (y !== null && Math.abs(y - o.y) < 1.2) this.second = V(x, y, z); }
  }
  /** the closest house: door, a spot outside, one inside, a seat */
  findHouse() {
    if (this.kind === 'monk') return null; const { W } = this; let best = null;
    for (const d of W.doors) { const l = flat(d.center, this.home); if (l > 24 || (best && l > best.l)) continue; for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const c = Math.cos(d.obj.ry), s = Math.sin(d.obj.ry), n = V(c * x + s * z, 0, -s * x + c * z), at = k => V(d.center.x + n.x * k, d.center.y - .6, d.center.z + n.z * k), i = at(-1.1), o = at(1.25), room = W.roomAt(i.clone().setY(d.center.y)); if (!room || W.roomAt(o.clone().setY(d.center.y))) continue;
      const fl = p => { const g = W.col.ground(p.x, d.center.y, p.z, .1, 2.4); if (g) p.y = g.point.y; return p; }; fl(i); fl(o); const seats = W.anchors.filter(a => a.obj === d.obj && a.name.startsWith('anchor_sit') && !this.L.seats.has(a)); if (seats.length) best = { l, door: d, inn: i, out: o, seat: seats[0], room }; } }
    if (best) this.L.seats.add(best.seat); return best;
  }
  /** time to be indoors: night (each at his own hour) or blizzard */
  wantsHome() { const h = this.G.sky?.hours ?? 12, o = this.offset, b = this.G.weather?.name === 'blizzard'; if (!this.house) return false; return b || (this.role !== 'warm_hands' && (h > 20.6 + o || h < 6.4 + o)); }

  // ------------------------------------------------------------------ days
  work(first = false) {
    this.state = 'work'; const A = this.anim, f = first ? 0 : .5; if (this.broom) this.broom.visible = this.role === 'sweep';
    if (this.role === 'sit_bench') { this.sat = true; A.play('sit_bench', { fade: f, loop: true, from: rand(2) }); } else if (this.role === 'sweep') A.play('sweep', { fade: f, loop: true, from: rand(1.6) }); else if (this.role === 'warm_hands') A.play('warm_hands', { fade: f, loop: true, from: rand(2) }); else A.play('idle', { fade: f, loop: true, from: rand(3) });
    this.w.want = this.atSecond ? this.w.want : this.homeYaw; this.t = rand(7, 16);
  }
  routine(dt) {
    const A = this.anim, w = this.w; if (this.pause > 0) this.pause -= dt; else if (this.wantsHome() && !(this.talkT > 0)) return this.goHome(); if ((this.t -= dt) > 0) return;
    switch (this.role) {
      case 'talk': case 'sweep': if (this.second && Math.random() < .6) { const to = this.atSecond ? this.home : this.second; this.state = 'walk'; w.go(to, () => { this.atSecond = to === this.second; w.want = this.atSecond ? rand(-3, 3) : this.homeYaw; this.work(); if (this.role === 'talk') A.play('idle', { fade: .3, loop: true }); }); this.t = 20; } else { if (this.role === 'talk') { A.play(Math.random() < .3 && A.has('hat_tip') && this.actor.hat ? 'hat_tip' : 'idle_look', { fade: .35, restart: true }); this.rest = true; } else if (A.current === 'sweep') { A.play('idle', { fade: .5, loop: true }); if (this.atSecond === undefined) w.want = this.homeYaw + rand(-.5, .5); } else return this.work(); this.t = rand(4, 7); } break;
      case 'pray': A.play('pray', { fade: .4, restart: true }); this.t = A.duration('pray') + rand(7, 14); this.rest = true; break;
      case 'warm_hands': if (this.up) { this.up = false; A.play('warm_hands', { fade: .7, loop: true }); this.t = rand(16, 30); } else { this.up = true; A.play('idle', { fade: .8, loop: true }); this.t = rand(5, 8); } break;
      default: this.t = 9;
    }
  }
  /** steps up from the bench, walks to the door, goes in, sits down */
  goHome() {
    if (this.leaving) return; this.leaving = true; const H = this.house, w = this.w, fail = () => { this.leaving = false; this.state = 'work'; if (this.unseen()) this.snapHome(); else { this.t = 0; this.pause = 3; } }; this.state = 'walk'; this.up = false;
    const start = () => (this.state = 'walk', w).go(H.out, ok => { if (!ok) return fail(); H.door.toggle(1); this.G.events.emit('door', { door: H.door, open: true }); this.state = 'wait'; this.later(.75, () => { this.state = 'walk'; w.follow([H.inn.clone()], () => { H.door.toggle(0); this.G.events.emit('door', { door: H.door, open: false }); if (this.broom) this.broom.visible = false; const s = H.seat.pos.clone(); w.go(s, ok2 => { if (!ok2) this.pos.set(s.x, s.y, s.z); this.settle(); }, { near: .95, max: 900 }); }, true); }); }, { near: .6 });
    if (this.sat) { this.standUp(start); } else start();
  }
  standUp(then) { this.sat = false; this.state = 'wait'; const f = V(Math.sin(this.yaw), 0, Math.cos(this.yaw)), p = this.pos.clone(), q = p.clone().addScaledVector(f, .62); this.anim.play('idle', { fade: .6, loop: true }); this.slide = { p, q, t: 0, d: .7 }; this.later(.9, then); }
  settle() { const s = this.house.seat; this.inside = true; this.leaving = false; this.state = 'inside'; this.w.stop(); this.w.speed = 0; this.slide = { p: this.pos.clone(), q: s.pos.clone(), t: 0, d: .8 }; this.w.want = s.ry; this.anim.play('sit_down', { fade: .3, restart: true }); this.later(this.anim.duration('sit_down') - .1, () => this.anim.play('sit', { fade: .25, loop: true })); }
  snapHome() { const s = this.house.seat; this.w.stop(); this.timer = this.slide = null; this.inside = true; this.leaving = this.sat = false; this.state = 'inside'; this.pos.copy(s.pos); this.w.yaw = this.w.want = s.ry; this.w.speed = 0; if (this.broom) this.broom.visible = false; this.anim.play('sit', { fade: 0, loop: true, restart: true }); }
  snapOut() { this.w.stop(); this.timer = this.slide = null; this.inside = this.leaving = false; this.atSecond = undefined; this.pos.copy(this.home); this.w.yaw = this.w.want = this.homeYaw; this.w.speed = 0; this.work(true); }
  goOut() {
    if (this.unseen()) return this.snapOut(); const H = this.house, w = this.w; this.state = 'wait'; this.anim.play('stand_up', { fade: .2, restart: true }); this.inside = false;
    this.later(this.anim.duration('stand_up'), () => { this.anim.play('idle', { fade: .3, loop: true }); this.state = 'walk'; w.go(H.inn, () => { H.door.toggle(1); this.G.events.emit('door', { door: H.door, open: true }); this.state = 'wait'; this.later(.75, () => { this.state = 'walk'; w.follow([H.inn.clone(), H.out.clone()], () => { H.door.toggle(0); this.G.events.emit('door', { door: H.door, open: false }); const h = this.home.clone(); if (this.role === 'sit_bench') h.addScaledVector(V(Math.sin(this.homeYaw), 0, Math.cos(this.homeYaw)), .62); w.go(h, () => { if (this.role === 'sit_bench') { this.slide = { p: this.pos.clone(), q: this.home.clone(), t: 0, d: .9 }; w.want = this.homeYaw; } this.atSecond = undefined; this.work(); }, { near: .5 }); }, true); }); }, { near: .6, max: 900 }); });
  }
  unseen() { return this.far > 55 || (this.far > 24 && !this.shown); }
  later(t, f) { this.timer = { t, f }; }

  // ------------------------------------------------------------------ words
  say(text) { this.G.events.emit('talk', { npc: this, text }); }
  talk(P) {
    if (this.talkT > 0 && this.talkT > this.talkD - 1.2) return; const W = this.G.weather, text = this.voice.next({ night: (this.G.sky?.night ?? 0) > .6, snow: (W?.snow ?? 0) > .3, inside: this.inside }); this.say(text); this.talkD = this.talkT = clamp(2.4 + text.length * .055, 3, 9);
    P.face?.(yawTo(P.pos, this.pos), .3); P.lookTarget = this; this.held = P; if (this.state === 'walk' && !this.leaving && !this.inside) { this.w.stop(); this.state = 'work'; this.atSecond = null; this.t = this.talkD + 2; this.anim.play('idle', { fade: .3, loop: true }); }
    if (this.state === 'work' && this.role === 'warm_hands' && !this.up) { this.up = true; this.anim.play('idle', { fade: .7, loop: true }); this.t = this.talkD + 5; } if (this.state === 'work' && !this.sat) { this.w.want = yawTo(this.pos, P.pos); if (this.role === 'sweep' || this.role === 'pray') this.anim.play('idle', { fade: .45, loop: true }); this.t = Math.max(this.t, this.talkD + 1.5); }
    if (!this.sat && !this.inside && !this.broom) this.anim.play(Math.random() < .5 ? 'talk' : 'talk2', { layer: 'upper', fade: .4, restart: true, loop: true });
  }
  endTalk() { this.talkT = 0; if (this.anim.upper) this.anim.stopUpper(.5); if (this.held) { if (this.held.lookTarget === this) this.held.lookTarget = null; this.held = null; } if (this.state === 'work' && !this.sat) { this.w.want = this.atSecond === undefined || this.atSecond === false ? this.homeYaw : this.w.want; if (this.role === 'sweep') this.t = 1.2; } }
  footstep(f) { if (this.far > 18 || this.w.speed < .3) return; const b = this.actor.bones[f ? 'foot_R' : 'foot_L'], pos = b ? b.getWorldPosition(V()).setY(this.pos.y) : this.pos.clone(); this.G.events.emit('step', { pos, surface: surfaceOf(this.G, this.pos, this.W.col.ground(this.pos.x, this.pos.y, this.pos.z, .4, .6), this.W.roomAt(t1.copy(this.pos).setY(this.pos.y + .8))), speed: this.w.speed, run: false, who: this }); }

  // ------------------------------------------------------------------ frame
  update(dt) {
    const P = this.G.player, cam = this.G.camera, F = this.G.freeCam ? eye.set(...this.G.freeCam.pos) : P?.pos ?? cam.position; this.far = this.pos.distanceTo(F); const e = cam.matrixWorld.elements, ahead = -((this.pos.x - cam.position.x) * e[8] + (this.pos.y - cam.position.y) * e[9] + (this.pos.z - cam.position.z) * e[10]); this.shown = this.far < FAR && (ahead > -3 || this.far < 8); this.actor.show(this.shown); this.target.enabled = this.far < 5 && this.state !== 'wait';
    if (this.far > FAR) { if (this.wantsHome() !== this.inside && this.house) this.inside ? this.snapOut() : this.snapHome(); return; }
    this.acc += dt; if (this.acc < (this.far > NEAR ? .09 : this.shown ? 0 : .05)) return; dt = Math.min(this.acc, .15); this.acc = 0;
    if (this.timer && (this.timer.t -= dt) <= 0) { const f = this.timer.f; this.timer = null; f(); }
    if (this.slide) { const s = this.slide; s.t = Math.min(1, s.t + dt / s.d); const k = s.t * s.t * (3 - 2 * s.t); this.pos.lerpVectors(s.p, s.q, k); if (s.t >= 1) this.slide = null; }
    if (this.talkT > 0) { this.talkT -= dt; if (this.talkT <= 0 || (P && flat(P.pos, this.pos) > 5)) this.endTalk(); else if (!this.sat && !this.inside && this.state === 'work') this.w.want = yawTo(this.pos, P.pos); } else if (this.state === 'work') this.routine(dt); else if (this.state === 'inside' && !this.wantsHome() && !this.timer) this.goOut();
    if (this.rest && this.anim.top()?.done) { this.rest = false; this.anim.play('idle', { fade: .45, loop: true }); }
    if (this.actor.hat) this.actor.hat.visible = !this.inside; this.steer(dt, P); this.actor.root.position.set(this.pos.x, this.pos.y + (this.inside && !this.slide ? .055 : 0), this.pos.z); this.place(dt);
  }
  steer(dt, P) {
    const w = this.w, d = P ? flat(P.pos, this.pos) : 99, same = P && Math.abs(P.pos.y - this.pos.y) < 1.4; let v = 1.12; if (same && w.moving && d < 1.5 && Math.abs(wrap(yawTo(this.pos, P.pos) - w.yaw)) < .9) { this.blocked = (this.blocked ?? 0) + dt; v = 0; if (this.blocked > 1.4) { v = .7; const k = wrap(yawTo(this.pos, P.pos) - w.yaw) > 0 ? -1 : 1, x = this.pos.x + Math.cos(w.yaw) * k * .7 * dt, z = this.pos.z - Math.sin(w.yaw) * k * .7 * dt; if (stand(this.W, x, z, this.pos.y) !== null) { this.pos.x = x; this.pos.z = z; } } } else if (d > 2) this.blocked = 0;     // lets the player pass
    if (this.state === 'walk') w.update(dt, v); else { const y = w.want; w.yaw += wrap(y - w.yaw) * (1 - Math.exp(-(this.sat ? 1 : 3.2) * dt)); w.speed = 0; }
    if (same && d < .62 && d > .01 && !this.G.player.script && !P.seat && P.push) P.push.addScaledVector(t1.set((P.pos.x - this.pos.x) / d, 0, (P.pos.z - this.pos.z) / d), (.62 - d) * 9);      // nobody stands inside another
    if (this.state === 'walk') { const s = w.speed; if (s > .12) { this.anim.blend('move', [{ name: 'walk', w: 1 }], { rate: s / 1.5 / .933, fade: .3 }); this.still = 0; } else if ((this.still = (this.still ?? 0) + dt) > .15) this.anim.play('idle', { fade: .35, loop: true }); }
    this.carry(dt);
  }
  /** the broom rests on the shoulder while walking, stands upright during a pause */
  carry(dt) { const b = this.broom; if (!b) return; const work = this.anim.current === 'sweep'; this.bk = THREE.MathUtils.damp(this.bk ?? 0, work ? 0 : 1, 7, dt); this.L.carryPose(b, this.actor, this.bk); }
  place(dt) {
    const a = this.actor, near = this.far < 22, P = this.G.player; this.pose.restore(); a.root.rotation.y = this.w.yaw; if (this.far > FAR) return; this.anim.update(dt); this.carryFix?.(); a.root.updateMatrixWorld(true);
    if (near && !this.sat && !this.inside && !this.slide) this.pose.plant(dt, this.w.speed > .1 ? .7 : 1, this.pos.y, (x, z) => { const g = this.W.col.ground(x, this.pos.y, z, .4, .5); return g ? { y: g.point.y, normal: g.normal } : null; });
    const d = P ? flat(P.pos, this.pos) : 99, praying = this.anim.current === 'pray', busy = this.anim.current === 'sweep'; let look = null; if (this.talkT > 0 || (d < 5.5 && !P?.dead && Math.abs(wrap(yawTo(this.pos, P.pos) - this.w.yaw)) < 1.7)) look = eye.set(P.pos.x, P.pos.y + (P.seat ? .95 : 1.55), P.pos.z); this.pose.look(dt, praying ? null : look, this.w.yaw, this.talkT > 0 ? .95 : busy ? .45 : .8);
    if (near) { a.root.updateMatrixWorld(true); const s = 1.2 + (this.G.weather?.wind ?? .3) * 5; this.springs.update(dt, wind.set(s * .8, .1 * s, s * .5).multiplyScalar(this.inside ? .05 : 1)); }
    this.target.pos.set(this.pos.x, this.pos.y + (this.sat || this.inside ? 1.05 : 1.35), this.pos.z);
  }
}
