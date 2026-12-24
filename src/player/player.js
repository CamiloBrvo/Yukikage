// The hero: movement, parkour, swimming, weapon handling, scripted actions, animation choice. Shapes are examined in parkour.js, the camera lives in camera.js.
//
// WHAT OTHER SYSTEMS MAY USE (G.player = P)
//  read     P.pos (feet) vel yaw camYaw camPitch speed state armed drawing busy action health maxHealth stamina inWater climbing grounded room surface actor invulnerable dead
//  look     P.lookTarget = Vector3 | {pos} | null (the head turns to it)     P.lockTarget = {pos} | null (camera and strafing; Tab is handled by combat)
//  move     P.teleport(x, y | undefined, z, yaw?)     P.face(dir Vector3 | yaw, seconds = .12)     P.impulse(v Vector3)  adds a velocity that fades out, also during actions
//  weapon   P.draw() P.sheathe() P.toggleWeapon()  play on the 'upper' layer, P.armed changes at the 'drawn' / 'sheathed' event.  P.stow() puts it away at once (climbing, swimming)
//  fight    P.fighting = true keeps the guard stance and the c_* set without a lock (combat sets it)
//  actions  P.playAction(name, { layer 'base'|'upper', fade, speed, from, state = 'attack' (value of P.state), move, turn, control 0..1, until, loop, dur, onEvent(ev, t), onEnd(cancelled), interrupt }) -> handle | null
//             move   (default: the motion the clip was drawn for, 'root' in anims.json)  metres forward over the clip, or [[t01, metres], ...] cumulative curve, or fn(t01) -> metres | [forward, right] (collisions and slopes are respected)
//             turn   {pos} | Vector3 | yaw to face while it runs        control  share of normal steering that stays available
//             until  seconds after which moving, jumping or dodging cancels the rest (default: the 'cancel' event of the clip)
//             interrupt  may replace a running action (default true)
//           The timing works without the clip too: events and durations then come from FALLBACK below. handle = { name, t, dur, done, cancel(), speed }
//           P.busy is true while a 'base' action runs. P.cancelAction() stops it.
//  pose     P.sit({ pos, yaw, clip = 'sit', enter = 'sit_down', exit = 'stand_up' }) and P.stand(): any movement key also stands up. Emits sit{on}
//  health   P.hurt(dmg, from Vector3 | null, opts { silent, force, type }) -> true when it landed. P.onHurt = (dmg, from, opts) => false to swallow it (block, parry) or a new amount
//           P.heal(n), P.die(), P.respawn(x?, z?), P.useStamina(x) -> bool, P.regen = health per second out of danger
//  camera   P.camera.shake(.05 .. .4), P.camera.zoomTo, P.camera.snap()
import * as THREE from 'three';
import { makeActor } from './actor.js';
import { PlayerCamera } from './camera.js';
import { Springs } from './springs.js';
import { Pose } from './pose.js';
import { Parkour, BODY_R, BODY_H, WALL, HANG, WALKABLE, flat, rightOf, yawOf, surfaceOf, wallSurface, climbable } from './parkour.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, fwd = y => V(Math.sin(y), 0, Math.cos(y));
const WALK = 1.7, JOG = 4, SPRINT = 6.9, G_UP = 17, G_DOWN = 23, JUMP = 6.7, LIFT = .2, STEP = .46, SWIM_Y = -1.42;
/** clip speeds in m/s (anims.json may override them) */
const PACE = { walk: 1.5, jog: 3.6, sprint: 6.6, c_sprint: 6.6, walk_back: 1.3, strafe_l: 1.5, strafe_r: 1.5, c_walk: 1.5, c_run: 3.6, c_back: 1.3, c_left: 1.5, c_right: 1.5, swim: 1.6, climb_up: 1, climb_down: 1, climb_l: .8, climb_r: .8, hang_l: .8, hang_r: .8 };
/** used while a clip is missing: duration and events in seconds */
export const FALLBACK = { draw: [.75, { grab: .15, drawn: .35 }], sheathe: [1, { insert: .4, sheathed: .75 }], attack1: [.75, { swing: .16, hit_start: .2, hit_end: .34, cancel: .42 }], attack2: [.75, { swing: .15, hit_start: .19, hit_end: .33, cancel: .42 }], attack3: [1, { swing: .28, hit_start: .33, hit_end: .5, cancel: .68 }], heavy: [1.3, { swing: .5, hit_start: .55, hit_end: .72, cancel: .95 }],
  parry: [.5, { cancel: .3 }], block_hit: [.4, { cancel: .25 }], dodge_b: [.55, { cancel: .4 }], hit_f: [.5, { cancel: .3 }], hit_b: [.5, { cancel: .3 }], death: [2], stagger: [1.1], roll: [.8], land: [.4], land_hard: [.9], finisher: [1.8, { swing: .7, hit_start: .8, hit_end: 1, cancel: 1.5 }], mantle: [1.05], vault: [.7], climb_jump: [.6], drop: [.6], interact: [.8, { touch: .35 }], push_door: [.8, { touch: .3 }], pet: [2.5], pray: [3], ring: [1.6, { touch: .7 }], drink: [2.5], sit_down: [1.2], stand_up: [1], hat_tip: [1.1, { touch: .5 }], jump: [.5] };

class Player {
  constructor(G) {
    const [x, , z, yaw] = G.world.layout.spawn; this.G = G; this.spawn = [x, z, yaw]; this.pk = new Parkour(G); this.col = G.world.col;
    Object.assign(this, { pos: V(), vel: V(), yaw, moveYaw: yaw, camYaw: yaw + Math.PI, camPitch: .07, state: 'ground', armed: false, drawing: false, fighting: false, health: 100, maxHealth: 100, stamina: 1, regen: 2, speed: 0, inWater: false, climbing: false, grounded: true, room: null, surface: 'snow', lookTarget: null, lockTarget: null, busy: false, action: null, invulnerable: false, dead: false, visY: 0, onHurt: null, hat: false });
    this.push = V(); this.dir = V(); this.input = { x: 0, y: 0 }; this.mag = 0; this.jumpBuf = this.coyote = this.noGrab = this.blockT = this.slideT = this.airT = this.stuckT = this.stepT = this.idleT = this.hurtT = this.staminaT = this.turnRate = this.lean = this.pitch = this.roomT = this.holdT = this.pushT = this.boost = this.soundT = this.sinceSafe = 0; this.peak = 0; this.support = null; this.script = null; this.hold = null; this.wn = V(0, 0, 1); this.climbV = V(); this.safe = V(x, 0, z); this.seat = null; this.roll = null; this.idleClip = 'idle';
  }
  async init() {
    const a = this.actor = await makeActor(this.G, 'samurai'); a.root.name = 'hero'; a.root.rotation.order = 'YXZ'; this.pose = new Pose(a); this.springs = new Springs(a); this.camera = new PlayerCamera(this.G, this); a.anim.onEvent = (ev, clip) => this.clipEvent(ev, clip); a.anim.onStep = f => this.footstep(f); if (a.hat) a.hat.visible = this.hat;
    this.teleport(this.spawn[0], undefined, this.spawn[1], this.spawn[2]); this.animate(1 / 60); this.place(1 / 60); return this;
  }
  emit(n, d) { this.G.events.emit(n, d); }
  get anim() { return this.actor.anim; }

  // ------------------------------------------------------------------ public helpers
  teleport(x, y, z, yaw) {
    this.cancelAction(); this.endScript(); this.seat = null; this.roll = null; this.pos.set(x, y ?? this.col.ground(x, 200, z, 0, 400)?.point.y ?? this.G.world.height(x, z), z); this.vel.set(0, 0, 0); this.push.set(0, 0, 0); this.hold = null; this.visY = 0; if (yaw !== undefined) { this.yaw = this.moveYaw = yaw; this.camYaw = yaw + Math.PI; }
    this.setState(this.dead ? 'dead' : 'ground'); this.pose?.free(); this.trans = null; this.peak = this.pos.y; this.safe.copy(this.pos); this.stuckT = 0; this.springs?.reset(); this.camera?.snap();
  }
  setState(s) { if (s !== 'hang') this.hold = s === 'mantle' ? this.hold : null; if (this.state === s) return; this.state = s; this.climbing = s === 'climb' || s === 'hang' || s === 'mantle'; this.grounded = s === 'ground' || s === 'roll' || s === 'attack' || s === 'block' || s === 'hurt'; this.inWater = s === 'swim'; if (s === 'air') { this.peak = this.pos.y; this.airT = 0; this.stuckT = 0; } if (this.climbing || this.inWater) this.stow(); }
  face(d, time = .12) { this.faceTo = { yaw: typeof d === 'number' ? d : yawOf(d), t: time, k: 3 / Math.max(.02, time) }; }
  impulse(v) { this.push.add(v); }
  heal(n) { this.health = Math.min(this.maxHealth, this.health + n); }
  useStamina(x) { this.staminaT = .7; if (this.stamina < x * .5) return false; this.stamina = Math.max(0, this.stamina - x); return true; }
  hurt(dmg, from = null, opts = {}) {
    if (this.dead || (this.invulnerable && !opts.force)) return false; if (this.onHurt) { const r = this.onHurt(dmg, from, opts); if (r === false) return false; if (typeof r === 'number') dmg = r; }
    this.health = Math.max(0, this.health - dmg); this.hurtT = 0; this.emit('hurt', { amount: dmg, from }); this.camera.shake(clamp(dmg / 120, .06, .35)); if (this.health <= 0) { this.die(); return true; }
    if (this.climbing || this.state === 'swim' || opts.silent) return true; this.stand(true); const front = !from || fwd(this.yaw).dot(flat(V().subVectors(from, this.pos))) > -.2; this.playAction(front ? 'hit_f' : 'hit_b', { state: 'hurt', fade: .06 }); if (from && this.state !== 'air') this.push.add(flat(V().subVectors(this.pos, from)).multiplyScalar(2.2)); return true;
  }
  die() { if (this.dead) return; this.stand(true); this.cancelAction(); this.endScript(); this.dead = true; this.health = 0; this.deadT = 0; this.lockTarget = null; this.hold = null; this.setState('dead'); this.anim.stopUpper(.1); this.anim.play('death', { fade: .1, restart: true }); this.emit('death', {}); }
  respawn(x = this.spawn[0], z = this.spawn[1], yaw = this.spawn[2]) { this.dead = false; this.health = this.maxHealth; this.stamina = 1; this.stow(); this.state = 'air'; this.setState('ground'); this.teleport(x, undefined, z, yaw); this.emit('respawn', {}); }

  // ------------------------------------------------------------------ weapon
  draw() { if (this.armed || this.drawing || this.climbing || this.inWater || this.dead || this.seat) return false; this.drawing = true; this.upper('draw', { grab: () => this.actor.setWeapon(true), drawn: () => { this.armed = true; this.actor.setWeapon(true); this.emit('draw', {}); } }, () => { this.drawing = false; }); return true; }
  sheathe() { if (!this.armed || this.drawing || this.dead) return false; this.drawing = true; const calm = this.speed < .3 && this.mag < .1 && !this.fighting && !this.lockTarget && this.anim.has('noto'); this.upper(calm ? 'noto' : 'sheathe', { sheathed: () => { this.armed = false; this.actor.setWeapon(false); this.emit('sheathe', {}); } }, () => { this.drawing = false; }); return true; }
  toggleWeapon() { return this.armed ? this.sheathe() : this.draw(); }
  stow() { if (this.drawing) { this.up = null; this.drawing = false; this.anim.stopUpper(.12); if (!this.armed) this.actor.setWeapon(false); } if (this.armed) { this.armed = false; this.actor.setWeapon(false); this.emit('sheathe', {}); } }
  /** clip on the upper body with one-time events, guaranteed to fire even when the clip is missing or cut */
  upper(name, on, end) { this.up?.finish(); const has = this.anim.play(name, { layer: 'upper', fade: .14, restart: true }), [d, ev] = this.timing(name), todo = Object.entries(ev).filter(([k]) => on[k]).sort((a, b) => a[1] - b[1]), U = this.up = { t: 0, name, step: dt => { U.t += dt; while (todo.length && U.t >= todo[0][1]) on[todo.shift()[0]](); if (U.t >= d - .16 && !todo.length) U.finish(); }, finish: () => { if (this.up !== U) return; this.up = null; for (const [k] of todo) on[k](); if (has) this.anim.stopUpper(.2); end?.(); } }; }
  timing(name) { const m = this.anim.meta[name], f = FALLBACK[name] ?? [.8]; if (this.anim.has(name)) return [this.anim.duration(name), { ...(m?.events?.length ? {} : f[1]), ...Object.fromEntries((m?.events ?? []).map(e => [e.name, e.t])) }]; return [m?.duration ?? f[0], m?.events ? Object.fromEntries(m.events.map(e => [e.name, e.t])) : f[1] ?? {}]; }
  /** displacement the clip was drawn for: [forward, up] at time t, or null */
  rootAt(name, t) { const r = this.anim.has(name) && this.anim.meta[name]?.root; if (!r) return null; if (t <= r[0][0]) return [r[0][1], r[0][2]]; for (let i = 1; i < r.length; i++) if (t <= r[i][0]) { const a = r[i - 1], b = r[i], k = (t - a[0]) / (b[0] - a[0]); return [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; } return [r.at(-1)[1], r.at(-1)[2]]; }
  clipEvent() { /* timing is driven by playAction and upper(), so that it also works without clips */ }

  // ------------------------------------------------------------------ scripted actions
  playAction(name, o = {}) {
    if (this.dead) return null; const { layer = 'base', fade = .1, speed = 1, from = 0, state = 'attack', move, turn: face = null, control = 0, until, loop = false, dur, onEvent, onEnd, interrupt = true } = o;
    if (layer === 'upper') { const [, ev] = this.timing(name); this.upper(name, Object.fromEntries(Object.keys(ev).map(k => [k, () => onEvent?.(k, ev[k])])), () => onEnd?.(false)); return { name, cancel: () => this.up?.name === name && this.up.finish() }; }
    if (this.action) { if (!interrupt) return null; this.cancelAction(); } if (this.script || this.climbing || (this.state === 'swim' && state !== 'hurt')) return null; if (this.roll) this.roll = null; const [d, ev] = this.timing(name), fn = move === undefined ? k => this.rootAt(name, k * d)?.[0] ?? 0 : typeof move === 'function' ? move : Array.isArray(move) ? curve(move) : k => move * sm(.05, .75, k);
    this.anim.play(name, { fade, speed, from, loop, restart: true }); const h = { name, t: from, dur: dur ?? (loop ? Infinity : d), speed, done: false, fn, face, control, until: until ?? ev.cancel ?? Infinity, ev: Object.entries(ev).filter(e => e[1] >= from).sort((a, b) => a[1] - b[1]), onEvent, onEnd, last: at(fn, from / d), clip: d, fade, cancel: () => { if (this.action === h) this.cancelAction(); } };
    if (name === 'draw' && !this.armed) { h.onEvent = (n, t) => { if (n === 'grab') this.actor.setWeapon(true); onEvent?.(n, t); }; h.onEnd = c => { onEnd?.(c); if (!this.armed) this.actor.setWeapon(false); }; }
    this.action = h; this.busy = true; if (this.state !== 'air') this.setState(state); this.actionState = state; return h;
  }
  cancelAction() { const h = this.action; if (h) this.endAction(h, true); }
  endAction(h, cancelled = false) { if (h.done) return; h.done = true; if (this.action === h) { this.action = null; this.busy = false; if (!this.dead && this.grounded) this.setState('ground'); } h.onEnd?.(cancelled); }
  stepAction(dt) { const h = this.action; if (!h) return; h.t += dt * h.speed; while (h.ev.length && h.t >= h.ev[0][1] && !h.done) { const [n, t] = h.ev.shift(); h.onEvent?.(n, t); } if (h.done) return; if (h.t >= h.dur) return this.endAction(h); if (h.t > h.until && (this.mag > .3 || this.jumpBuf > 0)) this.endAction(h, true); }

  sit({ pos = this.pos, yaw = this.yaw, clip = 'sit', enter = 'sit_down', exit = 'stand_up' } = {}) { if (this.dead || this.climbing || this.inWater || this.seat) return false; this.cancelAction(); this.sheathe(); const p0 = this.pos.clone(), y0 = this.yaw, p1 = pos.clone(); this.seat = { clip, exit, t: 0, ready: this.timing(enter)[0] * .9 }; this.vel.set(0, 0, 0); this.setState('sit'); this.anim.play(enter, { restart: true, fade: .2 }); this.seat.move = k => { this.pos.lerpVectors(p0, p1, sm(0, 1, k)); this.yaw = y0 + wrap(yaw - y0) * sm(0, .8, k); }; this.emit('sit', { on: true }); return true; }
  stand(now = false) { const s = this.seat; if (!s) return; this.seat = null; this.setState('ground'); this.emit('sit', { on: false }); if (!now && !this.dead) this.playAction(s.exit, { state: 'ground', until: this.timing(s.exit)[0] * .75, fade: .15 }); }

  // ------------------------------------------------------------------ frame
  update(dt) {
    if (!(dt > 0)) return; const I = this.G.input; this.pose.restore(); this.gather(I, dt);
    this.jumpBuf = I.hit('jump') ? .16 : Math.max(0, this.jumpBuf - dt); this.dodgeBuf = I.hit('dodge') ? .14 : Math.max(0, (this.dodgeBuf ?? 0) - dt); for (const k of ['noGrab', 'boost', 'invT']) this[k] = Math.max(0, (this[k] ?? 0) - dt);
    // R asked in the middle of a cut: done as soon as the hands are free
    if (I.hit('draw')) this.weaponWish = 1.6; if (this.weaponWish > 0) { this.weaponWish -= dt; if (!this.busy && !this.drawing) { this.weaponWish = 0; this.toggleWeapon(); } } if (I.hit('hat') && !this.busy && !this.up && !this.climbing && !this.inWater && !this.dead) this.tipHat();
    this.up?.step(dt); this.stepAction(dt);
    if (this.dead) { this.deadT += dt; if (this.deadT > 6 && this.G.state === 'play') this.respawn(); }
    if (this.seat) { const s = this.seat; s.t += dt; if (s.move) { s.move(Math.min(1, s.t / .6)); if (s.t > .6) s.move = null; } if (s.t > s.ready && (this.mag > .3 || this.jumpBuf > 0 || this.dodgeBuf > 0)) { this.jumpBuf = this.dodgeBuf = 0; this.stand(); } }
    const n = Math.max(1, Math.ceil(dt / .0168)); if (this.script) this.runScript(dt); else for (let i = 0; i < n && !this.script; i++) this.step(dt / n);
    this.guard(dt); this.speed = Math.hypot(this.vel.x, this.vel.z); this.invulnerable = this.invT > 0 || this.dead;
    this.staminaT -= dt; if (this.staminaT <= 0) this.stamina = Math.min(1, this.stamina + dt * .4); this.hurtT += dt; if (this.hurtT > 8 && !this.dead && this.health < this.maxHealth) this.heal(this.regen * dt);
    this.roomT -= dt; if (this.roomT <= 0) { this.roomT = .15; const r = this.G.world.roomAt(V(this.pos.x, this.pos.y + .9, this.pos.z)); if (r !== this.room) { this.room = r; this.emit('room', { room: r }); } }
    this.animate(dt); this.place(dt); this.camera.update(dt);
  }
  gather(I, dt) {
    const x = this.dead ? 0 : I.move.x, y = this.dead ? 0 : I.move.y, f = V(-Math.sin(this.camYaw), 0, -Math.cos(this.camYaw)), r = rightOf(f); this.input = { x, y }; this.mag = Math.min(1, Math.hypot(x, y)); this.dir.set(f.x * y + r.x * x, 0, f.z * y + r.z * x); if (this.mag > .01) this.dir.normalize(); this.sprint = I.is('sprint') && this.mag > .3; this.jumpHeld = I.is('jump'); this.holdT = this.mag > .3 ? this.holdT + dt : 0;
  }
  /** last line of defence: never below the terrain, never NaN, never outside of the map */
  guard(dt) {
    const p = this.pos, W = this.G.world, bad = !Number.isFinite(p.x + p.y + p.z + this.vel.x + this.vel.y + this.vel.z); if (bad || p.y < -30) { console.warn('[player] rescued', bad ? 'NaN' : 'below the world'); this.vel.set(0, 0, 0); this.push.set(0, 0, 0); this.camYaw = Number.isFinite(this.camYaw) ? this.camYaw : 0; this.camPitch = Number.isFinite(this.camPitch) ? this.camPitch : .2; this.yaw = Number.isFinite(this.yaw) ? this.yaw : 0; this.teleport(this.safe.x, this.safe.y, this.safe.z); return; }
    const h = W.height(p.x, p.z); if (p.y < h - .02 && this.state !== 'swim') { p.y = h; if (this.state === 'air' && this.vel.y < 0) this.land({ point: p.clone(), normal: this.col.normal(p.x, p.z), item: null }); }
    const r = Math.hypot(p.x, p.z), M = W.S / 2 - 40; if (r > M) { p.x *= M / r; p.z *= M / r; } if (this.state === 'ground' && !this.slide && (this.sinceSafe += dt) > 1) { this.sinceSafe = 0; this.safe.copy(p); }
  }
  step(h) {
    switch (this.state) { case 'air': return this.airStep(h); case 'climb': return this.climbStep(h); case 'hang': return this.hangStep(h); case 'swim': return this.swimStep(h); case 'sit': case 'mantle': return; default: return this.groundStep(h); }
  }

  // ------------------------------------------------------------------ on the feet
  groundStep(h) {
    const act = this.action, armedMove = this.lockTarget && !this.room?.none, W = this.G.world; let want = V(), acc = 30;
    if (this.dead) acc = 12;
    else if (this.roll) { const R = this.roll; R.t += h; const k = Math.min(1, R.t / R.dur), v = R.dist / R.dur * (1.45 - .9 * k); want.copy(R.dir).multiplyScalar(v); acc = 200; if (k >= 1) { this.roll = null; this.vel.copy(R.dir).multiplyScalar(this.mag > .2 ? 3.8 : 1.4); if (this.state === 'roll') this.setState('ground'); } }
    else if (act) { const k = clamp((act.t) / act.clip, 0, 1), m = at(act.fn, k), f = fwd(this.yaw), r = rightOf(f); const df = (m[0] - act.last[0]) / h, ds = (m[1] - act.last[1]) / h; act.last = m; want.copy(f).multiplyScalar(clamp(df, -12, 12)).addScaledVector(r, clamp(ds, -12, 12)); if (act.control) want.addScaledVector(this.dir, this.mag * JOG * act.control); acc = 400; }
    else if (this.mag > .05) { let sp = this.sprint ? SPRINT : this.mag < .6 ? WALK * this.mag / .6 : WALK + (JOG - WALK) * (this.mag - .6) / .4; if (this.room) sp = Math.min(sp, this.sprint ? 3.6 : 2.3); if (this.inShallow) sp *= .62; if (armedMove) sp = this.sprint ? 5.2 : Math.min(sp, 2.7); want.copy(this.dir).multiplyScalar(sp); }
    const dv = V(want.x - this.vel.x, 0, want.z - this.vel.z), l = dv.length(), a = (this.mag < .05 && !this.roll && !act ? 26 : acc) * h; if (l > a) dv.multiplyScalar(a / l); this.vel.x += dv.x; this.vel.z += dv.z; this.vel.y = 0;

    // facing
    if (this.faceTo) { const F = this.faceTo; this.turnTo(F.yaw, F.k, h); if ((F.t -= h) <= 0) this.faceTo = null; } else if (act?.face != null) { const T = act.face, p = T.pos ?? T; this.turnTo(typeof T === 'number' ? T : Math.atan2(p.x - this.pos.x, p.z - this.pos.z), 14, h); }
    else if (this.roll) this.turnTo(this.roll.yaw, 22, h); else if (armedMove && !this.sprint && !act) { const p = this.lockTarget.pos ?? this.lockTarget; this.turnTo(Math.atan2(p.x - this.pos.x, p.z - this.pos.z), 12, h); }
    else if (this.mag > .05 && (!act || act.control)) this.turnTo(yawOf(this.dir), this.speed < 1 ? 13 : 11, h); if (this.mag > .05) this.moveYaw = yawOf(this.dir);

    // free running: vaults, wall runs, small steps
    const intent = this.mag > .3 && !act && !this.roll && !this.dead;
    if (intent && this.jumpBuf > 0) { if (this.tryJump()) return; } else if (this.jumpBuf > 0 && !act && !this.dead && (!this.roll || this.roll.t > this.roll.dur * .7)) { if (this.tryJump()) return; }
    if (this.dodgeBuf > 0 && !act && !this.roll && !this.dead) { this.dodgeBuf = 0; if (this.tryDodge()) return; }
    if (intent && !this.lockTarget && this.speed > 3.1 && !this.room) { const v = this.pk.vault(this.pos, this.dir, this.speed); if (v && v.dist < 2.4) return this.vaultOver(v); }

    const before = this.pos.clone(), mx = (this.vel.x + this.push.x) * h, mz = (this.vel.z + this.push.z) * h; this.push.multiplyScalar(Math.exp(-7 * h)); this.moveGround(mx, mz); const len = Math.hypot(mx, mz), got = len > 1e-5 ? ((this.pos.x - before.x) * mx + (this.pos.z - before.z) * mz) / len : 0;
    if (len > .004 && got < len * .8) { const k = Math.max(0, got / len), n = this.contact; if (n) { const vn = this.vel.x * n.x + this.vel.z * n.z; if (vn < 0) { this.vel.x -= n.x * vn; this.vel.z -= n.z * vn; } } else { this.vel.x *= k; this.vel.z *= k; }
      if (intent && this.wallHit(n)) { this.pushT += h; if (this.sprint && this.pushT > .05 && !this.room && !this.lockTarget && this.tryWall(true)) return; if (this.pushT > .22 && this.tryStepUp()) return; } } else this.pushT = Math.max(0, this.pushT - h * 3);

    // the floor
    const g = this.floor(); if (!g) { if (!this.dead && !act && !this.roll && (this.coyote += h) < .1 && this.speed > 2) { return; } this.coyote = 0; if (act && this.actionState !== 'hurt') this.cancelAction(); this.roll = null; this.setState('air'); if (this.dead) this.state = 'dead', this.vel.y = -9, this.pos.y = Math.max(W.height(this.pos.x, this.pos.z), this.pos.y - 9 * h); return; }
    this.coyote = 0; const oldY = this.pos.y; this.pos.y = g.y; this.support = g.hit; this.visY = clamp(this.visY + oldY - g.y, -.55, .55); this.inShallow = this.pos.y < W.water - .35;
    if (this.pos.y < W.water + SWIM_Y + .12) { this.enterWater(0); return; }
    // too steep: slides down
    const steep = g.hit && g.hit.normal.y < WALKABLE && (g.hit.item || this.pos.y > 1.2) && g.hit.item?.kind !== 'door' && !this.foothold(); this.slideT = steep ? this.slideT + h : Math.max(0, this.slideT - h * 2); this.slide = this.slideT > .1;
    if (this.slide) { const n = g.hit.normal, d = flat(n), s = clamp((WALKABLE + .12 - n.y) * 60, 14, 34); this.vel.x += d.x * s * h; this.vel.z += d.z * s * h; const sp = Math.hypot(this.vel.x, this.vel.z); if (sp > 7) { this.vel.x *= 7 / sp; this.vel.z *= 7 / sp; } this.soundT -= h; if (this.soundT <= 0) { this.soundT = .35; this.emit('slide', { pos: this.pos.clone() }); } }
  }
  /** a crack, a ridge or a rounded lip: the centre is steep but there is enough flat ground around it to stand */
  foothold() { let n = 0; const p = this.pos; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, g = this.col.ground(p.x + Math.sin(a) * .28, p.y, p.z + Math.cos(a) * .28, .4, .36); if (g && g.normal.y > WALKABLE && g.distance > .02) n++; } return n > 2; }
  wallHit(n) { return n && Math.abs(n.y) < .5 && -(n.x * this.dir.x + n.z * this.dir.z) > .72; }
  turnTo(y, k, h) { const d = wrap(y - this.yaw), s = d * (1 - Math.exp(-k * h)); this.yaw = wrap(this.yaw + s); this.turnRate += (s / h - this.turnRate) * Math.min(1, h * 12); }
  moveGround(mx, mz) {
    const n = Math.max(1, Math.ceil(Math.hypot(mx, mz) / .11)); this.contact = null;
    for (let i = 0; i < n; i++) {
      const p0x = this.pos.x, p0z = this.pos.z, t = V(p0x + mx / n, this.pos.y + LIFT, p0z + mz / n); let last = 0;
      for (let k = 0; k < 3; k++) { const x = t.x, z = t.z, c = this.col.capsule(t, BODY_R, BODY_H - LIFT); t.y = this.pos.y + LIFT; last = Math.hypot(t.x - x, t.z - z); for (const q of c) if (q.depth > .001 && Math.abs(q.normal.y) < .8 && (!this.contact || q.normal.x * mx + q.normal.z * mz < this.contact.x * mx + this.contact.z * mz)) this.contact = q.normal; if (last < .001) break; }
      if (last > .03) { const s = V(p0x, this.pos.y + LIFT, p0z); this.col.capsule(s, BODY_R, BODY_H - LIFT); if (Math.hypot(s.x - p0x, s.z - p0z) < .02) return; }   // squeezed between two walls: stay
      this.pos.x = t.x; this.pos.z = t.z; this.bank();
    }
  }
  /** steep ground (mountain sides) is a wall: moves the hero back out of it and removes the uphill speed */
  bank() { const p = this.pos, h = this.G.world.height(p.x, p.z); if (h <= p.y + .015 || h < 1.2) return false; const n = this.col.normal(p.x, p.z); if (n.y >= WALKABLE) return false; const f = flat(n), b = Math.min(.2, (h - p.y) * n.y / Math.sqrt(1 - n.y * n.y)); p.x += f.x * b; p.z += f.z * b; const vn = this.vel.x * f.x + this.vel.z * f.z; if (vn < 0) { this.vel.x -= f.x * vn; this.vel.z -= f.z * vn; } return true; }
  /** height of the support under the feet, looking a little ahead so that steps are climbed and not bumped into */
  floor() {
    const p = this.pos, c = this.col.ground(p.x, p.y, p.z, STEP + .06, .5), cy = c && c.point.y <= p.y + STEP ? c.point.y : -Infinity; let y = cy, hit = cy > -Infinity ? c : null;
    const m = Math.hypot(this.vel.x, this.vel.z), dx = m > .3 ? this.vel.x / m : this.mag > .05 ? this.dir.x : Math.sin(this.yaw), dz = m > .3 ? this.vel.z / m : this.mag > .05 ? this.dir.z : Math.cos(this.yaw);
    for (const [a, r] of [[0, .36], [.7, .33], [-.7, .33]]) { const co = Math.cos(a), si = Math.sin(a), ox = (dx * co + dz * si) * r, oz = (-dx * si + dz * co) * r, g = this.col.ground(p.x + ox, p.y, p.z + oz, STEP + .04, .4); if (!g || g.normal.y < .92 || !g.item || g.distance < .02) continue; const slope = hit ? -(hit.normal.x * ox + hit.normal.z * oz) / Math.max(.3, hit.normal.y) : 0, ex = hit ? cy + slope : -Infinity; if (g.point.y > ex + .09 && g.point.y > y && this.pk.free(V(p.x + ox * .3, g.point.y, p.z + oz * .3), .24)) { y = g.point.y; hit = g; } }
    if (!hit) for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, g = this.col.ground(p.x + Math.sin(a) * .22, p.y, p.z + Math.cos(a) * .22, .3, .32); if (g && g.normal.y > WALKABLE && g.point.y > y) { y = g.point.y; hit = g; } }
    return hit ? { y, hit } : null;
  }

  // ------------------------------------------------------------------ jumping, dodging, traversal decisions
  probeDir() { return this.mag > .1 ? this.dir.clone() : fwd(this.yaw); }
  tryJump() {
    this.jumpBuf = 0; const d = this.probeDir(), moving = this.mag > .3; if (!this.lockTarget && (this.tryWall(false, d) || (this.speed < 5.5 && this.tryEave(d)))) return true;
    this.cancelAction(); this.roll = null; const v = V(this.vel.x, JUMP, this.vel.z), sp = Math.hypot(v.x, v.z); if (moving && this.sprint && sp > 4 && !this.room) { v.x *= 7.4 / sp; v.z *= 7.4 / sp; } if (sp > 3) { const a = this.pk.aim(this.pos, v, G_UP, G_DOWN); if (a) { v.x = a.x; v.z = a.z; this.aimed = true; } }
    this.vel.copy(v); this.cut = false; this.setState('air'); this.anim.play('jump', { fade: .07, restart: true }); this.emit('jump', { pos: this.pos.clone() }); this.emit('cloth', { pos: this.pos.clone() }); return true;
  }
  /** something in front: mantle, vault, leap to an edge or start climbing. auto: triggered by running into it */
  tryWall(auto, d = this.dir) {
    const reach = auto ? .75 : .8 + this.speed * .12, w = this.pk.wall(this.pos, d, reach, [.5, .8, 1.2, 1.65]); if (!w || w.n.dot(d) > (auto ? -.76 : -.5)) return false; const dir = w.n.clone().negate(), root = V(this.pos.x + d.x * w.d + w.n.x * WALL, this.pos.y, this.pos.z + d.z * w.d + w.n.z * WALL);
    if (!auto && this.speed > 2 && !this.room) { const v = this.pk.vault(this.pos, dir, Math.max(3, this.speed)); if (v) { this.vaultOver(v); return true; } }
    const L = this.pk.ledge(root, dir, .4, 2.35, { needStand: true }); if (L) { this.mantle(L, auto ? .85 : 1); return true; } if (this.room && this.lowRoom()) return false;
    const far = this.pk.ledge(root, dir, 2.35, 3.25, { needStand: true }); if (far && this.pk.free(far.hang, .2, 1.7, .1, .1)) { this.leapTo(far); return true; }
    const hi = this.pk.wall(root, dir, 1.25, [1.2, 1.65, 2], 2); if (!hi && !auto && !this.room) { const O = this.pk.overhang(root, w.n); if (O) { this.swing(O); return true; } } if (!hi || (auto && hi.item.kind === 'door')) return false; this.startClimb(hi, root, auto ? .75 : .6); return true;
  }
  /** inside a house nobody climbs the walls; in a hall or a tower one may */
  lowRoom() { const u = this.pk.ray(V(this.pos.x, this.pos.y + 1, this.pos.z), V(0, 1, 0), 2.9, { terrain: false }); return !!u && /house|minka|machiya/.test(this.room.kind ?? ''); }
  /** an eave or a beam in reach of a good leap, without any wall below */
  tryEave(d) { if (this.room || this.lockTarget) return false; const L = this.pk.ledge(this.pos, d, 1.9, 3.35, { needStand: true, depths: [.5, .75, 1, 1.3, 1.6] }); if (!L || !L.item || L.n.dot(d) > -.5 || !this.pk.free(L.hang, .2, 1.7, .1, .1)) return false; this.leapTo(L); return true; }
  tryStepUp() { const w = this.pk.wall(this.pos, this.dir, .7, [.3, .5]); if (!w) return false; const L = this.pk.ledge(V(this.pos.x + this.dir.x * (w.d - WALL), this.pos.y, this.pos.z + this.dir.z * (w.d - WALL)), w.n.clone().negate(), .3, .82, { needStand: true }); if (!L || L.item?.ref?.name === 'door') return false; this.pushT = 0; this.mantle(L, .9); return true; }
  tryDodge() {
    const back = this.lockTarget && this.mag < .2, d = this.probeDir(); if (!this.room && !this.lockTarget && this.pos.y > this.G.world.height(this.pos.x, this.pos.z) + 1.6) { const L = this.pk.brink(this.pos, d); if (L) { this.dropToHang(L); return true; } }
    this.useStamina(.16); if (back) { this.invT = .3; this.playAction('dodge_b', { state: 'roll', move: -2.4, fade: .06, speed: 1.15 }); return true; } this.startRoll(d); return true;
  }
  startRoll(d, dist = 4.3) { const dur = clamp(this.timing('roll')[0], .6, .85); this.roll = { t: 0, dur, dist, dir: d.clone(), yaw: yawOf(d) }; this.invT = dur * .62; this.setState('roll'); this.anim.play('roll', { fade: .07, restart: true, speed: this.timing('roll')[0] / dur }); this.emit('roll', { pos: this.pos.clone() }); this.emit('cloth', { pos: this.pos.clone() }); }

  // scripts: short curved moves without collisions, computed so that both ends are free
  startScript(dur, fn, end, { yaw = null, clip = null, from = 0, fade = .12, state = 'mantle', speed = null } = {}) { this.endScript(); this.cancelAction(); this.roll = null; this.setState(state); this.pushT = 0; this.visAtStart = this.visY; this.script = { t: 0, dur, fn, end, y0: this.yaw, y1: yaw ?? this.yaw, last: this.pos.clone() }; if (clip) { const cd = this.timing(clip)[0]; this.anim.play(clip, { fade, restart: true, from: from * cd, speed: speed ?? cd * (1 - from) / dur }); } }
  runScript(dt) { const s = this.script; s.t += dt; const k = Math.min(1, s.t / s.dur), p = this.pos.clone(); s.fn(k, this.pos); this.vel.subVectors(this.pos, p).divideScalar(dt).clampLength(0, 9); this.yaw = wrap(s.y0 + wrap(s.y1 - s.y0) * sm(0, .7, k)); if (k >= 1) { this.script = null; this.vel.y = 0; s.end?.(); } }
  endScript() { this.script = null; }

  /** pulls up on L and ends standing on L.stand. The root follows the curve of the clip, entered later for low ledges. */
  mantle(L, slow = 1) {
    const p0 = this.pos.clone(), s = L.stand.clone(), h = Math.max(.12, L.top - p0.y), top = L.top, name = 'mantle', D = this.timing(name)[0], r = this.rootAt(name, 0) ? t => this.rootAt(name, t) : t => [.75 * sm(.4, .95, t), 1.95 * sm(.05, .75, t)]; this.wn.copy(L.n);
    let t0 = .07; while (t0 < D * .52 && r(t0 + .02)[1] < HANG - h - .1) t0 += .02; const t1 = Math.min(D, .93), sp = (h < 1.2 ? 1.25 : 1.32) * (this.sprint ? 1.12 : 1) / slow, dur = (t1 - t0) / sp, base = r(t0), end = r(t1), run = this.mag > .3, reach = clamp(.14 / dur, .12, .4), y0 = base[1];
    this.startScript(dur, (k, p) => { const q = r(t0 + (t1 - t0) * k), a = sm(0, reach, k), f = clamp((q[0] - base[0]) / Math.max(.05, end[0] - base[0]), 0, 1), u = top - HANG + q[1]; p.x = (p0.x + (L.hang.x - p0.x) * a) * (1 - f) + s.x * f; p.z = (p0.z + (L.hang.z - p0.z) * a) * (1 - f) + s.z * f; const up = top - HANG + y0; p.y = u + (p0.y - up) * (1 - a) + (s.y - top) * sm(.55, 1, f); },
      () => { this.pos.copy(s); this.land({ point: s, normal: L.normal, item: L.item }, true); if (this.mag > .3) this.vel.copy(this.dir).multiplyScalar(run ? 3.2 : 1.8); else this.vel.set(0, 0, 0); }, { yaw: yawOf(V(-L.n.x, 0, -L.n.z)), clip: name, from: t0 / D, speed: sp, fade: .1 }); this.emit('mantle', { pos: p0 }); this.emit('cloth', { pos: p0 });
  }
  vaultOver(v) {
    const p0 = this.pos.clone(), e = v.land.clone(), sp = clamp(this.speed, 3.4, 7), dist = Math.hypot(e.x - p0.x, e.z - p0.z), dur = clamp(dist / sp * 1.05, .42, .72), d = flat(V().subVectors(e, p0)), rise = clamp(v.h - .86, -.4, .5) + Math.max(0, (p0.y - e.y) * .3); this.jumpBuf = 0;
    this.startScript(dur, (k, p) => { p.x = p0.x + (e.x - p0.x) * k; p.z = p0.z + (e.z - p0.z) * k; p.y = p0.y + (e.y - p0.y) * sm(.2, .95, k) + rise * Math.sin(Math.min(1, k * 1.05) * Math.PI) ** 2; }, () => { this.pos.copy(e); this.setState('ground'); this.vel.copy(d).multiplyScalar(sp); this.emit('land', { pos: e.clone(), surface: this.surf(), impact: .25 }); }, { yaw: yawOf(d), clip: 'vault', fade: .08 }); this.emit('climb', { pos: v.edge.clone(), surface: wallSurface(v.item) }); this.emit('cloth', { pos: p0 });
  }
  /** jump up to a rim, then pull up when the player keeps pushing */
  leapTo(L, dur = null) { const p0 = this.pos.clone(), e = L.hang.clone(), d = dur ?? clamp(.22 + p0.distanceTo(e) * .13, .26, .55); this.jumpBuf = 0; this.startScript(d, (k, p) => { const u = sm(.12, .82, k); p.lerpVectors(p0, e, sm(.1, .85, k)); p.y = p0.y + (e.y - p0.y) * u; }, () => this.arrive(L), { yaw: yawOf(V(-L.n.x, 0, -L.n.z)), clip: 'climb_jump' }); this.emit('jump', { pos: p0 }); }
  /** around an eave: out from the wall, under the edge and up to hang from it */
  swing(L) {
    const p0 = this.pos.clone(), e = L.hang.clone(), dy = L.over ? p0.y + .45 : Math.min(p0.y, L.low - 1.86, e.y), dist = Math.hypot(e.x - p0.x, e.z - p0.z), mid = V(p0.x + (e.x - p0.x) * .72, Math.max(dy, p0.y - .9), p0.z + (e.z - p0.z) * .72); const face = yawOf(V(-L.n.x, 0, -L.n.z));
    this.startScript(clamp(.3 + dist * .16, .36, .72), (k, p) => { const t = sm(0, 1, k) * .6 + k * .4, a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t; p.set(p0.x * a + mid.x * b + e.x * c, p0.y * a + mid.y * b + e.y * c, p0.z * a + mid.z * b + e.z * c); }, () => this.arrive(L), { yaw: face, clip: 'climb_jump', fade: .1 }); this.emit('climb', { pos: L.edge.clone(), surface: 'wood' }); this.emit('cloth', { pos: p0 });
  }
  dropToHang(L) { const p0 = this.pos.clone(), e = L.hang.clone(), out = V(L.edge.x + L.n.x * .5, p0.y - .35, L.edge.z + L.n.z * .5); this.startScript(.6, (k, p) => { const t = sm(0, 1, k), a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t; p.set(p0.x * a + out.x * b + e.x * c, p0.y * a + out.y * b + e.y * c, p0.z * a + out.z * b + e.z * c); }, () => { this.grab(L); this.holdT = -.25; }, { yaw: yawOf(V(-L.n.x, 0, -L.n.z)), clip: 'drop', fade: .12 }); this.emit('cloth', { pos: p0 }); }
  /** at a rim after a leap: straight on to the roof while the player keeps pushing, else hang there */
  arrive(L) { if (L.stand && (this.input.y > .3 || (this.mag > .3 && this.dir.dot(L.n) < -.3))) { this.emit('climb', { pos: L.edge.clone(), surface: wallSurface(L.item) }); return this.mantle(L); } this.grab(L); }
  grab(L) { this.hold = L; this.wn.copy(L.n); this.pos.copy(L.hang); this.vel.set(0, 0, 0); this.climbV.set(0, 0, 0); this.setState('hang'); this.yaw = yawOf(V(-L.n.x, 0, -L.n.z)); this.emit('climb', { pos: L.edge.clone(), surface: wallSurface(L.item) }); }
  startClimb(w, root, boost = 0) { const n = w.n.clone(), p0 = this.pos.clone(), e = V(root.x, p0.y + (boost ? .35 : 0), root.z); this.jumpBuf = 0; this.wn.copy(n); this.climbItem = w.item; const up = this.pk.ray(V(p0.x, p0.y + 1.4, p0.z), V(0, 1, 0), .75, { terrain: false }); if (up) e.y = p0.y; this.startScript(.14, (k, p) => p.lerpVectors(p0, e, k), () => { this.setState('climb'); this.vel.set(0, 0, 0); this.climbV.set(0, boost ? 4.6 : 0, 0); this.boost = boost ? .22 : 0; this.grace = .2; }, { yaw: yawOf(V(-n.x, 0, -n.z)), clip: 'climb_up', fade: .1, state: 'mantle', speed: 1.6 }); this.emit('climb', { pos: w.point.clone(), surface: wallSurface(w.item) }); }

  // ------------------------------------------------------------------ in the air
  airStep(h) {
    this.airT += h; const g = this.vel.y > 0 && !this.cut ? G_UP : G_DOWN; if (this.vel.y > 2.2 && !this.jumpHeld && !this.cut && this.airT > .06 && !this.aimed && !this.action) { this.cut = true; this.vel.y *= .55; }
    if (this.jumpBuf > 0 && this.airT < .12 && this.vel.y <= 0 && !this.dead) { if (this.tryJump()) return; }
    this.vel.y = Math.max(-32, this.vel.y - g * h); if (this.mag > .05 && !this.action) { const hv = V(this.vel.x, 0, this.vel.z), s = hv.length(), lim = Math.max(3.6, s), to = this.dir.clone().multiplyScalar(lim).sub(hv), l = to.length(), a = (this.aimed ? 3 : 10) * h; if (l > a) to.multiplyScalar(a / l); this.vel.x += to.x; this.vel.z += to.z; this.turnTo(yawOf(this.dir), 7, h); }
    this.vel.x += this.push.x * h * 6; this.vel.z += this.push.z * h * 6; this.push.multiplyScalar(Math.exp(-6 * h)); this.peak = Math.max(this.peak, this.pos.y);
    // hands look for a hold
    const toward = this.mag > .3 ? this.dir : this.speed > 2.5 ? flat(this.vel) : null; if (toward && this.noGrab <= 0 && !this.action && !this.dead && this.airT > .08) {
      if (this.vel.y < 4.2) { const w = this.pk.wall(this.pos, toward, .5 + this.speed * .06, [.15, .5, .9, 1.35, 1.85]); if (w && w.n.dot(toward) < -.4) { const root = V(this.pos.x + toward.x * w.d + w.n.x * WALL, this.pos.y, this.pos.z + toward.z * w.d + w.n.z * WALL), L = this.pk.ledge(root, w.n.clone().negate(), .3, 2.3, { needStand: true });
        if (L && (L.top - this.pos.y > .45 || this.vel.y < 0)) { this.aimed = false; if (this.vel.y < -14) this.emit('climb', { pos: L.edge.clone(), surface: 'wood' }); if (L.top - this.pos.y < 1.5 || !this.pk.free(L.hang, .2, 1.7, .1, .1)) return this.mantle(L, .95); return this.leapTo(L, .14); }
        if (!this.room && (this.jumpHeld || this.vel.y < -4) && this.vel.y < 2.5) { const c = this.pk.wall(root, w.n.clone().negate(), .8, [.9, 1.4, 1.8], 2); if (c) { this.aimed = false; return this.startClimb(c, root, 0); } } } }
    }
    const p0 = this.pos.clone(), n = Math.max(1, Math.ceil(this.vel.length() * h / .16)); for (let i = 0; i < n; i++) { this.pos.addScaledVector(this.vel, h / n);
      for (const c of this.col.capsule(this.pos, BODY_R, BODY_H)) { const vn = this.vel.dot(c.normal); if (vn < 0) this.vel.addScaledVector(c.normal, -vn); } this.bank();
      if (this.vel.y <= .01 || this.pos.y < this.G.world.height(this.pos.x, this.pos.z)) { const hit = this.col.ground(this.pos.x, this.pos.y, this.pos.z, .38, .05); if (hit) { this.pos.y = hit.point.y; this.aimed = false; return this.land(hit); } for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3, r = this.col.ground(this.pos.x + Math.sin(a) * .2, this.pos.y, this.pos.z + Math.cos(a) * .2, .3, .03); if (r && r.normal.y > WALKABLE) { this.pos.y = Math.max(this.pos.y, r.point.y); this.aimed = false; return this.land(r); } } } }
    const W = this.G.world; if (this.pos.y < W.water - .85 && W.height(this.pos.x, this.pos.z) < W.water + SWIM_Y) { this.aimed = false; return this.enterWater(-this.vel.y); }
    if (this.pos.distanceTo(p0) < h * 1.2 && this.airT > .2) { if ((this.stuckT += h) > .25) this.unstick(); } else this.stuckT = 0;
  }
  land(hit, quiet = false) {
    const vy = -this.vel.y, fall = Math.max(0, this.peak - this.pos.y), soft = /haypile|snowpile/.test(hit.item?.kind ?? ''); this.support = hit; this.vel.y = 0; this.peak = this.pos.y; if (this.dead) { this.state = 'dead'; return; } const a = this.action; this.state = 'air'; this.setState(a ? this.actionState : 'ground'); if (quiet) return; const surface = this.surf();
    this.emit('land', { pos: this.pos.clone(), surface, impact: clamp(vy / 16, .1, 1), soft }); this.camera.shake(clamp((vy - 8) / 60, 0, .3)); this.visY = 0;
    if (fall > 12 && !soft) { this.hurt((fall - 12) * 7 + 12, null, { silent: true, force: true, type: 'fall' }); if (this.dead) return; } if (a) return;
    if (soft) { if (fall > 3) this.playAction('land_hard', { state: 'ground', until: .45 }); } else if (fall > 4 && this.mag > .3) this.startRoll(this.dir, 3.6); else if (fall > 5) this.playAction('land_hard', { state: 'ground', until: .5 }); else if (fall > 1 && this.mag < .3) { this.vel.multiplyScalar(.4); this.playAction('land', { state: 'ground', until: .06, fade: .06 }); }
  }
  surf() { return this.surface = surfaceOf(this.G, this.pos, this.support, this.room); }
  /** wedged somewhere: find the closest free place and step there */
  unstick() { this.stuckT = 0; const p = this.pos; for (let r = .25; r < 2.6; r += .3) for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6 + r, x = p.x + Math.sin(a) * r, z = p.z + Math.cos(a) * r, g = this.col.ground(x, p.y, z, .9, 4); if (g && g.normal.y > WALKABLE && g.distance > .02 && this.pk.free(g.point)) { const p0 = p.clone(), e = g.point.clone(); this.startScript(.22 + r * .08, (k, q) => q.lerpVectors(p0, e, sm(0, 1, k)), () => { this.pos.copy(e); this.setState('ground'); this.vel.set(0, 0, 0); }, { clip: 'jump' }); return true; } } this.setState('ground'); return false; }

  // ------------------------------------------------------------------ on the wall
  climbInput() { const f = V(-this.wn.x, 0, -this.wn.z), r = rightOf(f), cr = V(Math.cos(this.camYaw), 0, -Math.sin(this.camYaw)); return { f, r, x: this.input.x * (cr.dot(r) < -.25 ? -1 : 1), y: this.input.y }; }
  climbStep(h) {
    const { f, r, x, y } = this.climbInput(), fast = this.sprint ? 1.4 : 1, P = this.pk, pos = this.pos; if (this.dead) return this.letGo(0); this.grace = Math.max(0, (this.grace ?? 0) - h);
    if (this.dodgeBuf > 0) { this.dodgeBuf = 0; return this.letGo(.6); } if (this.jumpBuf > 0) { this.jumpBuf = 0; if (this.climbJump(f, r, x, y)) return; }
    const up = this.boost > 0 || y > .25, tv = V(x * 1.75 * fast, y * (y > 0 ? 2.2 : 2.6) * fast, 0); if (Math.abs(x) > .2 && Math.abs(y) < .2) tv.y = 0; if (this.boost <= 0) { this.climbV.x = damp(this.climbV.x, tv.x, 14, h); this.climbV.y = damp(this.climbV.y, tv.y, 14, h); }
    if (up) {
      const L = P.ledge(pos, f, .3, HANG + .16, { needStand: true }); if (L && P.cramped(L)) { const O = P.overhang(pos, this.wn); if (O) return this.swing(O); } if (L) { if (L.top - pos.y < 1.6 || !P.free(L.hang, .2, 1.7, .1, .1)) return this.mantle(L); this.pos.lerp(L.hang, .5); return this.mantle(L); }
      const roof = P.ray(V(pos.x, pos.y + 1.2, pos.z), V(0, 1, 0), .75 + this.climbV.y * h, { terrain: false }); if (roof) { this.climbV.y = Math.min(0, this.climbV.y); this.boost = 0; const O = P.overhang(pos, this.wn); if (O) return this.swing(O); }
    } else if (y < -.25) { const g = this.col.ground(pos.x, pos.y, pos.z, .25, .12); if (g && g.normal.y > WALKABLE) { pos.y = g.point.y; this.vel.set(0, 0, 0); this.noGrab = .3; this.support = g; this.setState('ground'); return; } }
    if (Math.abs(this.climbV.x) > .15) { const s = Math.sign(this.climbV.x), side = V(r.x * s, 0, r.z * s), o = V(pos.x, pos.y + 1.1, pos.z), b = P.ray(o, side, .5 + Math.abs(this.climbV.x) * h, { terrain: false });
      if (b) { const n = flat(b.normal); if (climbable(b.item) && Math.abs(b.normal.y) < .6 && n.dot(this.wn) < .7 && x * s > .2) return this.corner(b.point, n, b.item, .22); this.climbV.x = 0; }
      else { const o2 = V(pos.x + side.x * .24, pos.y + 1.1, pos.z + side.z * .24); if (!P.wall(V(o2.x, pos.y, o2.z), f, 1, [.5, 1.1, 1.6])) { if (x * s > .2) { const O = this.outer(pos, f, side, [1.1, 1.6, .5]); if (O) return this.corner(O.point, O.n, O.item, .36, side); } this.climbV.x = 0; } } }
    pos.addScaledVector(r, this.climbV.x * h); pos.y += this.climbV.y * h; this.vel.set(r.x * this.climbV.x, this.climbV.y, r.z * this.climbV.x);
    const w = P.wall(pos, f, 1.3, [.3, .85, 1.35, 1.75]); if (!w) { if (this.grace > 0) return; const L = P.ledge(pos, f, .2, 2.4, { needStand: true }); if (L) return this.mantle(L); return this.letGo(.2); }
    if (w.high < 1.5 && up && !P.wall(pos, f, 1.05, [1.75, 1.95, 2.1])) { const L = P.ledge(pos, f, 1.2, HANG + .3); if (L && !L.stand && P.free(L.hang, .2, 1.7, .1, .12)) { this.boost = 0; return this.grab(L); } }
    this.climbItem = w.item; const e = clamp(w.d - WALL, -5 * h, 4 * h); pos.addScaledVector(f, e); this.wn.lerp(w.n, 1 - Math.exp(-12 * h)).normalize(); this.turnTo(yawOf(V(-this.wn.x, 0, -this.wn.z)), 16, h);
    const t = V(pos.x, pos.y + .15, pos.z); this.col.capsule(t, .24, 1.55); pos.x = t.x; pos.z = t.z; const ty = this.G.world.height(pos.x, pos.z); if (pos.y < ty) { pos.y = ty; if (y < 0) this.setState('ground'); }
    if (pos.y < this.G.world.water + SWIM_Y - .1 && y < 0) return this.enterWater(0); this.handSound(h, this.climbV.length());
  }
  handSound(h, v) { if (v < .3) return; this.soundT -= h * v; if (this.soundT <= 0) { this.soundT = .62; this.emit('climb', { pos: V(this.pos.x, this.pos.y + 1.5, this.pos.z), surface: wallSurface(this.climbItem ?? this.hold?.item) }); } }
  /** the wall behind an outer corner */
  outer(pos, f, side, hs) { for (const hh of hs) for (const ahead of [.62, .8]) { const o = V(pos.x + side.x * .85 + f.x * ahead, pos.y + hh, pos.z + side.z * .85 + f.z * ahead), b = this.pk.ray(o, V(-side.x, 0, -side.z), 1.15, { terrain: false, filter: climbable }); if (b && Math.abs(b.normal.y) < .6 && b.distance > .03) { const n = flat(b.normal); if (n.dot(side) > .3) return { point: b.point, n, item: b.item }; } } return null; }
  corner(point, n, item, dur, side = null) {
    const p0 = this.pos.clone(), e = V(point.x + n.x * WALL, p0.y, point.z + n.z * WALL); if (!this.pk.free(e, .22, 1.6, .1, .12)) { this.climbV.x = 0; return; } const mid = side ? V(p0.x + side.x * .75, p0.y, p0.z + side.z * .75) : p0.clone().lerp(e, .5); const hang = this.hold && this.state === 'hang';
    this.startScript(dur, (k, p) => { const t = sm(0, 1, k), a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t; p.set(p0.x * a + mid.x * b + e.x * c, p0.y, p0.z * a + mid.z * b + e.z * c); }, () => { this.wn.copy(n); this.climbItem = item; this.grace = .15; if (hang) { const L = this.pk.ledge(this.pos, n.clone().negate(), HANG - .4, HANG + .4); if (L) return this.grab(L); } this.hold = null; this.setState('climb'); }, { yaw: yawOf(V(-n.x, 0, -n.z)) }); this.emit('climb', { pos: point.clone(), surface: wallSurface(item) });
  }
  climbJump(f, r, x, y) {
    const P = this.pk, pos = this.pos, away = V(-Math.sin(this.camYaw), 0, -Math.cos(this.camYaw)).dot(this.wn) > .55;
    if (y < -.3 || (away && y > .3)) { const d = away ? V(-Math.sin(this.camYaw), 0, -Math.cos(this.camYaw)) : this.wn.clone(), v = V(d.x * 5.4, 5.6, d.z * 5.4), a = P.aim(pos, v, G_UP, G_DOWN); this.vel.set(a?.x ?? v.x, v.y, a?.z ?? v.z); this.aimed = !!a; this.noGrab = .28; this.hold = null; this.yaw = this.moveYaw = yawOf(d); this.cut = true; this.setState('air'); this.anim.play('jump', { fade: .1, restart: true }); this.emit('jump', { pos: pos.clone() }); return true; }
    if (Math.abs(x) > .4 && y < .6) { const s = Math.sign(x), side = V(r.x * s, 0, r.z * s); for (const d of [2.3, 1.8, 1.3, .9]) { const q = V(pos.x + side.x * d, pos.y + .15, pos.z + side.z * d); if (P.ray(V(pos.x, pos.y + 1, pos.z), side, d + .3, { terrain: false })) continue; const L = P.ledge(q, f, 1.2, 2.5, { needStand: true }), w = L ? null : P.wall(q, f, 1.2, [.5, 1.2, 1.7], 2); if (L && P.free(L.hang, .2, 1.7, .1, .1)) { this.hold = null; this.leapTo(L, .42); return true; } if (w) { const p0 = pos.clone(), e = V(q.x + f.x * (w.d - WALL), q.y, q.z + f.z * (w.d - WALL)); if (!P.free(e, .22, 1.6, .1, .12)) continue; this.startScript(.4, (k, p) => { p.lerpVectors(p0, e, sm(0, 1, k)); p.y += Math.sin(k * Math.PI) * .22; }, () => { this.wn.copy(w.n); this.climbItem = w.item; this.climbV.set(0, 0, 0); this.hold = null; this.grace = .15; this.setState('climb'); this.emit('climb', { pos: w.point.clone(), surface: wallSurface(w.item) }); }, { yaw: yawOf(V(-w.n.x, 0, -w.n.z)), clip: 'climb_jump' }); this.emit('jump', { pos: p0 }); return true; } } return true; }
    if (this.state === 'hang' && this.hold?.stand) { this.mantle(this.hold, .8); return true; } const L = P.ledge(pos, f, 1.6, 3.3, { needStand: true }); if (L && P.free(L.hang, .2, 1.7, .1, .1)) { this.leapTo(L); return true; } if (this.state === 'climb') { this.boost = .26; this.climbV.set(0, 5, 0); this.anim.play('climb_jump', { fade: .08, restart: true, speed: 1.5 }); this.emit('jump', { pos: pos.clone() }); } return true;
  }
  letGo(back = .4) { this.hold = null; this.vel.set(this.wn.x * back, -.5, this.wn.z * back); this.noGrab = back > .3 ? .55 : .2; this.setState('air'); this.anim.play('fall', { fade: .18 }); this.emit('cloth', { pos: this.pos.clone() }); }

  // ------------------------------------------------------------------ hanging from an edge
  hangStep(h) {
    const { f, r, x, y } = this.climbInput(), P = this.pk, L = this.hold; if (this.dead || !L) return this.letGo(0); this.holdT = y > .3 ? this.holdT : Math.min(this.holdT, 0);
    if (this.dodgeBuf > 0) { this.dodgeBuf = 0; return this.letGo(.6); } if (this.jumpBuf > 0) { this.jumpBuf = 0; if (this.climbJump(f, r, x, y)) return; }
    if (y > .3 && this.holdT > .05) { const tight = L.stand && P.cramped(L); if (L.stand && !tight) return this.mantle(L); const O = P.overhang(this.pos, this.wn, 4.4); if (!O && tight) return this.mantle(L); if (O) return this.swing(O); if (P.wall(V(this.pos.x, this.pos.y + .5, this.pos.z), f, 1.1, [1.3, 1.75], 2)) { this.hold = null; this.climbV.set(0, 3.5, 0); this.boost = .15; return this.setState('climb'); } }
    if (y < -.4) { const w = P.wall(V(this.pos.x, this.pos.y - .3, this.pos.z), f, .9, [.4, .9, 1.4], 2); if (w) { this.hold = null; this.pos.y -= .22; this.climbV.set(0, -1.5, 0); this.grace = .1; return this.setState('climb'); } const g = this.col.ground(this.pos.x, this.pos.y, this.pos.z, .2, .5); if (g) return this.letGo(.2);
      const far = P.wall(this.pos, f, 3.2, [.2, .7, 1.2], 2); if (far) { const low = Math.min(this.pos.y - .3, this.under(f, far.d) - 1.95), p0 = this.pos.clone(), e = V(p0.x + f.x * (far.d - WALL), low, p0.z + f.z * (far.d - WALL)); if (P.free(e, .22, 1.7, .1, .12)) { const mid = V((p0.x + e.x) / 2, Math.min(p0.y, low) - .25, (p0.z + e.z) / 2); this.hold = null; this.startScript(clamp(.3 + far.d * .15, .4, .75), (k, p) => { const t = sm(0, 1, k), a = (1 - t) * (1 - t), b = 2 * t * (1 - t), c = t * t; p.set(p0.x * a + mid.x * b + e.x * c, p0.y * a + mid.y * b + e.y * c, p0.z * a + mid.z * b + e.z * c); }, () => { this.wn.copy(far.n); this.climbItem = far.item; this.climbV.set(0, 0, 0); this.grace = .2; this.setState('climb'); }, { yaw: yawOf(V(-far.n.x, 0, -far.n.z)), clip: 'climb_jump' }); return; } } }
    if (Math.abs(x) > .3) { const s = Math.sign(x), side = V(r.x * s, 0, r.z * s), v = 1.35 * (this.sprint ? 1.35 : 1) * Math.abs(x) * h, b = P.ray(V(this.pos.x, this.pos.y + 1.2, this.pos.z), side, .45, { terrain: false });
      if (b) { const n = flat(b.normal); if (climbable(b.item) && n.dot(this.wn) < .7) return this.corner(b.point, n, b.item, .25); this.vel.set(0, 0, 0); return; }
      const q = V(this.pos.x + side.x * v, this.pos.y, this.pos.z + side.z * v), N = P.ledge(V(q.x + side.x * .12, q.y, q.z + side.z * .12), f, HANG - .3, HANG + .3) && P.ledge(q, f, HANG - .3, HANG + .3);
      if (N) { this.climbV.x = s * v / h; this.pos.x = N.hang.x; this.pos.z = N.hang.z; this.pos.y = damp(this.pos.y, N.hang.y, 14, h); this.hold = N; this.wn.lerp(N.n, .3).normalize(); this.turnTo(yawOf(V(-this.wn.x, 0, -this.wn.z)), 14, h); this.vel.set(side.x * v / h, 0, side.z * v / h); this.handSound(h, v / h); return; }
      const o = V(this.pos.x + side.x * .95 + f.x * .85, this.pos.y, this.pos.z + side.z * .95 + f.z * .85), C = P.ledge(o, V(-side.x, 0, -side.z), HANG - .4, HANG + .4, { depths: [.62, .8, 1] }); if (C && P.free(C.hang, .2, 1.7, .1, .12)) { const p0 = this.pos.clone(), mid = V(p0.x + side.x * .8, p0.y, p0.z + side.z * .8), e = C.hang; this.startScript(.42, (k, p) => { const t = sm(0, 1, k), a = (1 - t) * (1 - t), bb = 2 * t * (1 - t), c = t * t; p.set(p0.x * a + mid.x * bb + e.x * c, p0.y + (e.y - p0.y) * t, p0.z * a + mid.z * bb + e.z * c); }, () => this.grab(C), { yaw: yawOf(V(-C.n.x, 0, -C.n.z)) }); return; } }
    this.climbV.x = damp(this.climbV.x, 0, 16, h); this.vel.set(0, 0, 0);
  }
  /** lowest ceiling between here and a wall */
  under(f, d) { let y = Infinity; for (let k = .2; k < d; k += .2) { const u = this.pk.ray(V(this.pos.x + f.x * k, this.pos.y + .3, this.pos.z + f.z * k), V(0, 1, 0), 3, { terrain: false }); if (u) y = Math.min(y, u.point.y); } return y; }

  // ------------------------------------------------------------------ in the lake
  enterWater(v) { const W = this.G.world; if (this.dead) return; this.cancelAction(); this.roll = null; this.setState('swim'); this.vel.y = clamp(-v * .35, -4, 0); this.vel.x *= .5; this.vel.z *= .5; this.coyote = 0; this.pushT = 0; this.emit('splash', { pos: V(this.pos.x, W.water, this.pos.z), size: clamp(v / 14, .15, 1) }); this.peak = W.water; }
  swimStep(h) {
    const W = this.G.world, sp = this.sprint ? 3 : 2, want = V(this.dir.x * this.mag * sp, 0, this.dir.z * this.mag * sp), k = 1 - Math.exp(-3.2 * h); this.vel.x += (want.x - this.vel.x) * k; this.vel.z += (want.z - this.vel.z) * k; const bob = Math.sin(this.G.now * 1.6) * .035, ty = W.water + SWIM_Y + bob; this.vel.y += ((ty - this.pos.y) * 26 - this.vel.y * 6.5) * h; if (this.mag > .05) { this.turnTo(yawOf(this.dir), 5, h); this.moveYaw = yawOf(this.dir); }
    const p0 = this.pos.clone(); this.pos.addScaledVector(this.vel, h); const t = V(this.pos.x, this.pos.y + .3, this.pos.z); let blocked = false; for (const c of this.col.capsule(t, BODY_R, BODY_H - .3)) { const n = flat(c.normal), vn = this.vel.x * n.x + this.vel.z * n.z; if (vn < 0) { this.vel.x -= n.x * vn; this.vel.z -= n.z * vn; blocked = true; } } this.pos.x = t.x; this.pos.z = t.z;
    const g = this.col.ground(this.pos.x, this.pos.y, this.pos.z, .7, .3), gy = g ? g.point.y : W.height(this.pos.x, this.pos.z); if (gy > W.water + SWIM_Y + .1 && gy < this.pos.y + .75) { this.pos.y = Math.max(this.pos.y, gy); this.support = g; if (gy > W.water + SWIM_Y + .22) { this.visY = clamp(this.pos.y - gy, -.3, .3); this.pos.y = gy; this.setState('ground'); return; } }
    this.dodgeBuf = 0; const d = this.probeDir(), jump = this.jumpBuf > 0; if (this.mag > .3 && (blocked || jump || this.pos.distanceTo(p0) < sp * h * .25)) this.pushT += h; else this.pushT = 0;
    if (jump || this.pushT > .12) { this.jumpBuf = 0; const c = this.pk.wall(this.pos, d, 1.3, [1.15, 1.45, 1.7, 2, 2.4, 2.55]); this.pushT = 0; if (c) { const dir = c.n.clone().negate(), root = V(this.pos.x + d.x * c.d + c.n.x * WALL, this.pos.y, this.pos.z + d.z * c.d + c.n.z * WALL), L = this.pk.ledge(root, dir, .8, 2.3, { needStand: true }) ?? this.pk.ledge(root, dir, 2.3, 3.66, { needStand: true }); if (L) { this.emit('splash', { pos: V(this.pos.x, W.water, this.pos.z), size: .3 }); if (L.top - this.pos.y > 2.1 && this.pk.free(L.hang, .2, 1.7, .1, .1)) return this.leapTo(L); return this.mantle(L, 1.2); } const up = this.pk.wall(root, dir, .9, [1.4, 1.9, 2.3], 2); if (up && (jump || c.item)) return this.startClimb(up, root, .6); } }
    if (this.speed > .6) { this.soundT -= h; if (this.soundT <= 0) { this.soundT = .85; this.emit('splash', { pos: V(this.pos.x, W.water, this.pos.z), size: .12 }); } }
  }

  // ------------------------------------------------------------------ appearance
  footstep(foot) { if (!this.grounded || this.speed < .4 || this.slide) return; const b = this.actor.bones[foot ? 'foot_R' : 'foot_L'], pos = b ? b.getWorldPosition(V()).setY(this.pos.y) : this.pos.clone(); this.emit('step', { pos, surface: this.surf(), speed: this.speed, run: this.speed > 2.6, who: this }); if (this.surface === 'water') this.emit('splash', { pos, size: .08 }); }
  tipHat() { if (!this.actor.hat) return; const flip = () => { this.hat = !this.hat; this.actor.hat.visible = this.hat; }; this.upper('hat_tip', { touch: flip }, null); if (!('touch' in this.timing('hat_tip')[1])) { const d = this.timing('hat_tip')[0] * .45, U = this.up, st = U.step; let done = false; U.step = dt => { if (!done && U.t > d) { done = true; flip(); } st(dt); }; const fin = U.finish; U.finish = () => { if (!done) { done = true; flip(); } fin(); }; } this.emit('cloth', { pos: this.pos.clone() }); }
  pace(n) { return this.anim.meta[n]?.speed || PACE[n] || 1.5; }
  animate(dt) {
    const A = this.anim, s = this.state, v = Math.hypot(this.vel.x, this.vel.z), guard = this.lockTarget || (this.armed && this.fighting); this.fast = Math.max(v, (this.fast ?? 0) - dt * 9); this.idleT = s === 'ground' && v < .3 && !this.busy ? this.idleT + dt : 0;
    const loco = (id, parts, sp, fade = .18) => { let stride = 0, w = 0; for (const p of parts) if (p.w > .001) { const d = A.clips.get(p.name)?.dur ?? .8; stride += p.w * this.pace(p.name) * d; w += p.w; } if (w) A.blend(id, parts, { fade, rate: clamp(sp / (stride / w || 1), .35, 2.6) }); if (!A.clips.size) this.fakeSteps(dt, sp); };
    if (s === 'dead' || s === 'sit' || this.script || this.roll || this.action) { if (s === 'sit' && this.seat?.t > this.seat.ready) A.play(this.seat.clip, { fade: .25, loop: true }); }
    else if (s === 'ground' || s === 'block') {
      if (this.slide) A.play('slide_snow', { fade: .15, loop: true });
      else if (this.transition(dt, v)) { /* a stop or a half turn is playing */ }
      else if (v < .28 && this.mag < .3) this.rest(dt, guard);
      else if (guard && !this.sprint && this.lockTarget) { const f = fwd(this.yaw), r = rightOf(f), a = (this.vel.x * f.x + this.vel.z * f.z) / Math.max(v, .01), b = (this.vel.x * r.x + this.vel.z * r.z) / Math.max(v, .01), k = sm(1.6, 3.2, v), c = this.armed, F = Math.max(0, a) ** 2; loco('guard', [{ name: c ? 'c_walk' : 'walk', w: F * (1 - k) }, { name: c ? 'c_run' : 'jog', w: F * k }, { name: c ? 'c_back' : 'walk_back', w: Math.max(0, -a) ** 2 }, { name: c ? 'c_left' : 'strafe_l', w: Math.max(0, -b) ** 2 }, { name: c ? 'c_right' : 'strafe_r', w: Math.max(0, b) ** 2 }], v); }
      else { const j = sm(1.6, 3.4, v), k = sm(4.2, 6.3, v), c = this.armed && A.has('c_run'); loco('move', [{ name: c ? 'c_walk' : 'walk', w: 1 - j }, { name: c ? 'c_run' : 'jog', w: j * (1 - k) }, { name: this.armed && A.has('c_sprint') ? 'c_sprint' : 'sprint', w: j * k }], v); }
    } else if (s === 'air') { if (A.current !== 'jump' || this.vel.y < -2.5) A.play('fall', { fade: this.airT < .3 ? .3 : .2, loop: true }); }
    else if (s === 'climb') { const x = this.climbV.x, y = this.climbV.y, m = Math.max(Math.abs(x), Math.abs(y)), name = m < .15 ? 'climb_idle' : Math.abs(y) >= Math.abs(x) ? (y > 0 ? 'climb_up' : 'climb_down') : x < 0 ? 'climb_l' : 'climb_r'; if (!(A.current === 'climb_jump' && this.boost > 0)) A.play(name, { fade: .16, loop: true, speed: m < .15 ? 1 : clamp(m / this.pace(name), .6, 2.2) }); }
    else if (s === 'hang') { const x = this.climbV.x; A.play(Math.abs(x) < .15 ? 'hang_idle' : x < 0 ? 'hang_l' : 'hang_r', { fade: .15, loop: true, speed: Math.abs(x) < .15 ? 1 : clamp(Math.abs(x) / .8, .7, 2) }); }
    else if (s === 'swim') { if (v > .35) A.play('swim', { fade: .35, loop: true, speed: clamp(v / this.pace('swim'), .6, 1.8) }); else A.play('swim_idle', { fade: .4, loop: true }); }
    this.anim.update(dt);
  }
  /** short clips between two speeds: braking after a run, reversing at full speed */
  transition(dt, v) {
    const A = this.anim, T = this.trans, run = !this.lockTarget && !this.up && !this.busy; if (T) { T.t += dt; const ok = T.name === 'stop' ? this.mag < .05 && T.t < T.dur - .22 : T.t < T.dur && this.mag > .3; if (ok && run && A.current === T.name) return true; this.trans = null; return false; }
    const top = A.top(); if (!run || !top?.parts || this.state !== 'ground' || this.pushT > 0) return false; const go = (name, speed) => { this.trans = { name, t: 0, dur: A.duration(name) / speed }; A.play(name, { fade: .09, restart: true, speed }); return true; };
    if (this.mag < .05 && this.fast > 3.3 && v < this.fast - .3 && v < 3.6 && !this.armed && A.has('stop')) { this.fast = 0; return go('stop', 1.05); }
    if (this.mag > .3 && v > 3.6 && A.has('skid') && (this.dir.x * this.vel.x + this.dir.z * this.vel.z) / v < -.55) return go('skid', 1.05); return false;
  }
  /** standing: weight on one leg, the hand on the scabbard, now and then something to do; steps on the spot when the body turns */
  rest(dt, guard) {
    const A = this.anim, top = A.top(), c = this.armed && A.has('c_idle'), tr = Math.abs(this.turnRate), piv = c && A.has('c_pivot') ? 'c_pivot' : 'pivot'; this.pivT = tr > 1.1 && A.has(piv) ? .22 : Math.max(0, (this.pivT ?? 0) - dt);
    if (this.pivT > 0) { this.idleT = Math.min(this.idleT, 2); A.play(piv, { fade: .12, loop: true, speed: clamp(tr * .55, 1, 2) }); return; } if (c) { A.play('c_idle', { fade: .24, loop: true }); return; } if (guard || !A.has('idle_hero')) { A.play('idle', { fade: .26, loop: true }); return; }
    if (this.idleClip !== 'idle' && this.idleClip !== 'idle_hero' && top?.name === this.idleClip && !top.done && this.idleT > 1) { if (top.dur - top.t > .3) return; }
    if (this.idleT < 3.2) { this.idleClip = 'idle'; this.rareT = 9 + Math.random() * 5; A.play('idle', { fade: .28, loop: true }); return; }
    if (this.idleT > this.rareT && !this.up) { const w = this.G.weather, out = !this.room, cold = out && ((w?.snow ?? 0) > .15 || (this.G.sky?.night ?? 0) > .5), L = ['idle_look', 'idle_adjust', 'idle_stretch', ...(out ? ['idle_cold'] : []), ...(cold ? ['idle_cold', 'idle_snow'] : [])].filter(n => A.has(n) && n !== this.lastRare); if (L.length) { const n = this.lastRare = L[Math.random() * L.length | 0]; this.rareT = this.idleT + A.duration(n) + 9 + Math.random() * 9; this.idleClip = n; A.play(n, { fade: .45, restart: true, loop: false }); return; } }
    this.idleClip = 'idle_hero'; A.play('idle_hero', { fade: .6, loop: true });
  }
  fakeSteps(dt, v) { this.stepT += dt * v / (v > 5 ? 2.1 : v > 2.6 ? 1.35 : .75); if (this.stepT > 1) { this.stepT -= 1; this.footstep(this.foot = !this.foot); } }
  place(dt) {
    const a = this.actor, w = this.G.weather, onFeet = this.state === 'ground' || this.state === 'attack' || this.state === 'block' || this.state === 'hurt'; this.visY = damp(this.visY, 0, this.state === 'ground' ? 15 : 22, dt); if (Math.abs(this.visY) < .001) this.visY = 0;
    const f = fwd(this.yaw), acc = (this.vel.x * f.x + this.vel.z * f.z - (this.lastF ?? 0)) / dt; this.lastF = this.vel.x * f.x + this.vel.z * f.z; this.turnRate *= Math.exp(-6 * dt); const moving = this.state === 'ground' && !this.busy; this.lean = damp(this.lean, moving ? clamp(-this.turnRate * this.speed * .0125, -.24, .24) : 0, 8, dt); this.pitch = damp(this.pitch, moving ? clamp(acc * .006, -.13, .13) : 0, 7, dt);
    a.root.position.set(this.pos.x, this.pos.y + this.visY, this.pos.z); a.root.rotation.set(this.pitch, this.yaw, this.lean); a.root.updateMatrixWorld(true);
    const effort = this.dead ? 0 : this.sprint && this.speed > 4 ? 1 : this.state === 'climb' || this.state === 'swim' ? .75 : this.fighting && this.armed ? .55 : this.speed > 3 ? .5 : 0; this.effort = damp(this.effort ?? 0, effort, effort > (this.effort ?? 0) ? .22 : .10, dt);
    const W = this.G.world, P = this.pose; P.effort = this.effort; P.breath = this.dead || this.roll ? 0 : this.busy ? .5 : 1; P.chest = this.armed || this.up || this.speed > 3 ? 0 : .3;
    P.plant(dt, onFeet && !this.slide ? 1 - .45 * sm(3, 6.5, this.speed) : 0, this.pos.y + this.visY, (x, z) => { const g = this.col.ground(x, this.pos.y, z, .5, .55); return g ? { y: g.point.y, normal: g.normal } : null; });
    const wall = this.state === 'climb' ? 1 : this.state === 'hang' ? .8 : 0; if (wall || this.wasWall) { const f = this._f ??= V(); f.set(-this.wn.x, 0, -this.wn.z).normalize(); P.touch(dt, wall, f, (p, l) => { const h = this.pk.ray(p, f, l, { terrain: false }); return h && h.normal.dot(f) < -.25 ? h.distance : null; }, WALL); this.wasWall = wall > 0 || P.hands.some(h => Math.abs(h.press) > .004); }
    this.lookT = (this.lookT ?? 0) - dt; if (this.lookT <= 0) { this.lookT = .25; this.auto = this.interest(); } const T = this.lookTarget ?? this.lockTarget ?? this.auto, tp = T ? (T.isVector3 ? T : T.pos ? V(T.pos.x, T.pos.y + (T.eye ?? 1.5), T.pos.z) : null) : this.camLook(), own = /^idle_(look|cold|snow|stretch|adjust)$/.test(this.anim.current) && !this.lookTarget;
    P.grip(dt, this.actor.inHand && !/^(c_|attack|heavy|draw|sheathe|noto|block|parry|dodge|finisher)/.test(this.up ? this.anim.upper : this.anim.current) ? 1 : 0); P.look(dt, tp, this.yaw, this.busy || this.roll || own || this.up?.name === 'noto' || this.state === 'mantle' || this.dead ? 0 : this.state === 'climb' || this.state === 'hang' ? .5 : this.speed > 3 ? .55 : .85);
    const wind = (1.2 + (w?.wind ?? .3) * 6) * (this.G.render?.rain ? .5 + 1.2 * this.G.render.rain.gust(this.pos) : 1); a.root.updateMatrixWorld(true); this.springs.update(dt, V(wind * .8, .15 * wind, wind * .55).multiplyScalar(this.room ? .06 : 1));
  }
  camLook() { const y = this.camYaw + Math.PI; return Math.abs(wrap(y - this.yaw)) < 1.5 ? V(this.pos.x + Math.sin(y) * 8, this.pos.y + 1.6 - Math.sin(this.camPitch - .15) * 5, this.pos.z + Math.cos(y) * 8) : null; }
  /** the closest living thing worth a glance; enemies are never lost from sight, others are looked at for a while, then left alone for a while */
  interest() {
    const now = this.G.now, t = this.near(); if (!t) { if (this.speed > 1 || this.room) return null; return this.sight(now); } if (t !== this.seen) { this.seen = t; this.seenT = now; } if (t.k || t.aware !== undefined) return t; return (now - this.seenT) % 8 < 4.6 ? t : null;
  }
  /** something to look at in the surroundings while standing: a fire, a bell, a cat's place, a sitting place */
  sight(now) { if (this.idleT < 2.5) return null; if (now > (this.sightT ?? 0)) { this.sightT = now + 3 + Math.random() * 4; const L = (this.G.world.anchors ?? []).filter(a => { const d = a.pos.distanceTo(this.pos); return d > 1.5 && d < 11 && /fire|bell|pray|cat|lamp/.test(a.name) && Math.abs(wrap(Math.atan2(a.pos.x - this.pos.x, a.pos.z - this.pos.z) - this.yaw)) < 1.3; }); this.sightP = L.length && Math.random() < .6 ? L[Math.random() * L.length | 0].pos : null; } return this.sightP; }
  near() { const L = [G => G.combat?.enemies, G => G.life?.npcs, G => G.life?.cats].flatMap(f => { const v = f(this.G); return Array.isArray(v) ? v : []; }); let best = null, bd = 7; for (const e of L) { if (!e?.pos || e.dead) continue; const d = e.pos.distanceTo(this.pos); if (d < bd && d > .6) { bd = d; best = e; } } return best; }
}
const curve = pts => k => { if (k <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (k <= pts[i][0]) { const [a, b] = [pts[i - 1], pts[i]]; return a[1] + (b[1] - a[1]) * (k - a[0]) / Math.max(1e-5, b[0] - a[0]); } return pts.at(-1)[1]; };
const at = (fn, k) => { const m = fn(clamp(k, 0, 1)); return Array.isArray(m) ? m : [m, 0]; };
export async function create(G) { return new Player(G).init(); }
