// What the hero holds: one thing at a time. Kinds are declared by the modules (hands.define), things stand in the world as items and go to the hand through a gesture that touches them.
//
// define(kind, { prop, side 'R'|'L'|'RL', carry, take, put, verb | verb(item), foot, lay (Euler when it lies on the ground), setup(item), gone (nothing is left when it is put down),
//   on(item) taken, off(item, how) put down or dropped, hold(item, dt) each frame in the hand, stay(item) at rest within 40 m, attack(item, I) the button, held(item, dt, I) called each frame while carried and free,
//   again { verb, run(item) } = E held, use(item) = E with nothing near (instead of putting it down), light { color, radius, power (where there is light already), dark (power where there is none), fire, node }, keep: attack puts it down and draws the sword, heavy: slows nothing but forbids seats })
import * as THREE from 'three';
import { V, Q, at, clamp, damp, flat, sm, yawTo } from './util.js';
const m = new THREE.Matrix4(), a = V(), b = V(), c = V(), d = V(), q = Q(), UP = V(0, 1, 0), E = new THREE.Euler();
export class Hand {
  constructor(play) { this.play = play; this.kinds = {}; this.list = []; this.item = null; this.clip = ''; this.quiet = 0; }
  define(kind, def) { this.kinds[kind] = { side: 'R', take: 'take_low', put: 'put_low', foot: 0, ...def, kind }; }
  can(kind) { const k = this.kinds[kind]; return !!k && this.play.has(k.prop); }
  /** a new thing of the world. home: where it goes back at dawn */
  spawn(kind, pos, ry = 0, o = {}) {
    const def = this.kinds[kind]; if (!def) return null; const obj = this.play.make(def.prop, true); if (!obj) return null; const it = { kind, def, obj, ry, pos: V(), home: { pos: pos.clone(), ry }, left: def.side === 'L', ...o }; def.setup?.(it);
    const g = n => obj.parts[n] ? this.play.matrixIn(obj, obj.parts[n]) : null; it.gR = g('anchor_grip') ?? new THREE.Matrix4(); it.gL = g('anchor_grip_L') ?? it.gR; it.foot = def.foot ?? obj.userData.foot ?? 0; if (obj.userData.foot !== undefined && def.foot === 0) it.foot = obj.userData.foot;
    this.list.push(it); this.place(it, pos, ry); return it;
  }
  /** stands it in the world. pos: point of the ground (or of the shelf) */
  place(it, pos, ry = it.ry) {
    this.play.G.scene.add(it.obj); it.held = false; it.ry = ry; it.pos.copy(pos); it.pos.y += it.foot; const L = it.def.lay; it.obj.position.copy(it.pos); if (L) { it.obj.quaternion.setFromEuler(E.set(L[0], L[1], L[2])).premultiply(q.setFromAxisAngle(UP, ry)); it.obj.position.y = pos.y + (L[3] ?? .04); } else it.obj.rotation.set(0, ry, 0); it.def.pendulum && it.obj.parts[it.def.pendulum]?.quaternion.identity(); it.obj.updateMatrixWorld(true);
    const gp = V().setFromMatrixPosition(it.left ? it.gL : it.gR); if (it.def.side === 'RL') gp.add(V().setFromMatrixPosition(it.gL)).multiplyScalar(.5); it.grip = gp.applyMatrix4(it.obj.matrixWorld);
    if (it.light) this.play.moveLight(it.light, this.lampAt(it)); it.def.stay?.(it, true); if (it.target) this.play.untarget(it.target); if (it.noTarget) return; const v = it.def.verb;
    it.target = this.play.target({ kind: 'take', pos: V(it.grip.x, Math.max(it.grip.y, pos.y + .35), it.grip.z), reach: 1.65, weight: it.def.weight ?? -.05, own: it.host ?? null, item: it, verb: () => typeof v === 'function' ? v(it) : v, learn: true, ok: () => !it.held && !it.flying && it !== this.item && (it.def.ok?.(it) ?? true), run: () => this.take(it), more: it.def.more?.(it) });
  }
  lampAt(it) { const n = it.obj.parts[it.def.light.node]; it.obj.updateWorldMatrix(true, false); return n ? n.getWorldPosition(V()) : it.pos.clone().setY(it.pos.y + .3); }
  lit(it, on) { const L = it.def.light; if (!L || !!it.light === on) return; if (on) it.light = this.play.light(this.lampAt(it), { color: L.color ?? 'warm', radius: L.radius, power: L.power, fire: !!L.fire }); else { this.play.dark(it.light); it.light = null; } it.obj.traverse(o => { if (o.isMesh && /^glow_/.test(o.userData.glow ?? o.material.name)) { if (L.fire) o.visible = on; o.userData.glow ??= o.material.name; o.material = on ? this.play.glow(o.userData.glow) : this.play.paint(0x9a8f7c); } }); }

  /** a carried flame counts for more where it is alone: between `power` and `dark` of its kind, by the light that is there without it (every quarter of a second) */
  shine(it) {
    const D = it.def.light, l = it.light, pl = this.play, W = pl.W; if (!l || D.dark === undefined) return; let near = 0; const p = l.pos, r = l.room; for (const o of W.lamps) if (o !== l && o.on && (o.room ?? null) === (r ?? null)) { const d2 = o.pos.distanceToSquared(p), R = o.radius * (r ? 1.5 : 1); if (d2 < R * R) near += (o.power ?? 1) * (1 - d2 / (R * R)) * 3.5 / (d2 + 3.5); }
    const night = r ? .35 + .65 * (pl.G.sky?.night ?? 0) : pl.G.sky?.night ?? 0, want = D.power + (D.dark - D.power) * night * (1 - clamp(near / .55)), to = Math.abs(want - l.power) < .02 ? l.power : l.power + (want - l.power) * .4; if (to !== l.power) { l.power = to; W.lampsDirty = true; }
  }

  // ------------------------------------------------------------------ taking
  take(it, then = null) {
    const pl = this.play, P = pl.P; if (it.held || it === this.item) return; if (this.item) this.set(); const D = it.def, clip = D.take, r = () => { if (it.held) return; this.give(it); then?.(); };
    pl.reach(it.grip, clip, { yaw: it.face ?? undefined, near: .25, on: { touch: r }, until: pl.when(clip, 'touch', .4) + .12 }); pl.sound(D.sound ?? 'paper_rustle', it.grip, .5);
  }
  /** straight into the hand (also used when an act makes the thing) */
  give(it) {
    if (this.item && this.item !== it) this.set(); const pl = this.play; if (it.target) { pl.untarget(it.target); it.target = null; } it.held = true; this.item = it; this.once = false; this.clip = it.def.carry; this.quiet = 0; this.sway = V(); this.swv = V(); this.last = null;
    if (it.def.side !== 'RL') { const s = it.left ? pl.L : pl.R; if (s) { s.add(it.obj); m.copy(it.left ? it.gL : it.gR).invert().decompose(it.obj.position, it.obj.quaternion, it.obj.scale); } } else pl.G.scene.add(it.obj);
    if (it.def.light && it.lit) this.lit(it, true); it.def.on?.(it); pl.emit('hold', { kind: it.kind, on: true }); return it;
  }
  /** lets go of the object without placing it (an act takes it over) */
  release() { const it = this.item; if (!it) return null; this.item = null; it.held = false; this.play.P.anim.stopUpper(.2); it.obj.updateWorldMatrix(true, false); this.play.G.scene.attach(it.obj); this.play.emit('hold', { kind: it.kind, on: false }); return it; }
  forget(it) { if (this.item === it) this.release(); if (it.light) this.play.dark(it.light); it.light = null; if (it.target) this.play.untarget(it.target); it.obj.removeFromParent(); const i = this.list.indexOf(it); if (i >= 0) this.list.splice(i, 1); }
  /** down at the feet, at once */
  set(how = 'put', where = null) {
    const it = this.item; if (!it) return; const pl = this.play, P = pl.P; this.release(); if (it.def.gone) { it.def.off?.(it, how); return this.forget(it); }
    let p = where; if (!p) { p = at(P.pos, P.yaw, it.left ? .1 : it.def.side === 'RL' ? 0 : -.1, .5); if (!pl.W.col.clear(a.set(P.pos.x, P.pos.y + .5, P.pos.z), b.set(p.x, P.pos.y + .5, p.z), { terrain: false })) p.copy(P.pos); p.y = P.pos.y; p.y = pl.ground(p, .7, 2.5); if (p.y < pl.W.water) { const s = P.safe ?? P.pos; p.set(s.x, pl.ground(s), s.z); } }
    this.place(it, p, P.yaw); it.def.off?.(it, how); if (flat(p, it.home.pos) < 1.2 && Math.abs(p.y - it.home.pos.y) < 1) it.moved = false; else it.moved = true;
  }
  /** R, or E with nothing near: bends down and lays it on the ground */
  lay(then = null) {
    const it = this.item, pl = this.play, P = pl.P; if (!it || this.laying) return; if (P.busy || P.speed > 1.2 || P.state !== 'ground') { this.set(); then?.(); return; } this.laying = true; let ok = false;
    const go = () => { if (ok) return; ok = true; if (this.item === it) { this.set(); pl.sound(it.def.down ?? 'wood_put', it.pos, .6); } }; const h = pl.perform(it.def.side === 'RL' ? 'put_both' : it.left ? 'put_low_l' : 'put_low', { sure: true, on: { release: go }, until: .6, end: () => { this.laying = false; go(); then?.(); } }); if (!h) this.laying = false;
  }
  /** prompt when nothing is near: first what the button does, then how to put it down; silent once known */
  self() { const it = this.item, D = it?.def; return D?.again ? (this.me ??= { kind: 'take', pos: null, learn: true, verb: () => this.item?.def.useVerb ?? 'Poser', run: () => this.free(), get again() { return this.owner.item?.def.again; }, owner: this }) : null; }
  hint() { const D = this.item.def, v = this.play.data.verbs; if (this.quiet > 6) return null; if (D.tip && (v[D.tip] ?? 0) < 2) return { text: D.tip, key: 'attack', pos: null, dim: true }; const w = D.useVerb ?? 'Poser'; return (v[w] ?? 0) < 2 ? { text: w, pos: null, dim: true } : null; }
  /** E with nothing near */
  free() { const it = this.item, D = it.def; this.play.X.learnt(D.useVerb ?? 'Poser'); if (D.use) D.use(it); else this.lay(); }
  alarm(why) { const it = this.item; if (!it) return; if (why === 'combat' && it.def.weapon) return; this.laying = false; this.toss = null; this.set('drop'); }

  // ------------------------------------------------------------------ throwing: the arm goes back while the button is held, then the thing flies where the eyes look
  /** o: { clip = 'throw', min, max (m/s), full (seconds for full strength), go(item, velocity, from, k) } */
  throw(o) { const P = this.play.P; if (this.toss) return; const c = o.clip ?? 'throw'; this.toss = { t: 0, hold: 0, wind: this.play.when(c, 'windup', .33), rel: this.play.when(c, 'release', .46), dur: P.anim.has(c) ? P.anim.duration(c) : .6, min: 9, max: 19, full: .7, ...o }; P.anim.play(c, { layer: 'upper', fade: .1, restart: true }); }
  aim(speed, from) { // the point the camera looks at, and the low arc that reaches it
    const G = this.play.G, cam = G.camera, dir = cam.getWorldDirection(V()), P = this.play.P, o = cam.position.clone().addScaledVector(dir, cam.position.distanceTo(P.pos) + .4), h = this.play.W.col.raycast(o, dir, 60), T = h ? h.point : o.addScaledVector(dir, 60), g = 11, x = Math.hypot(T.x - from.x, T.z - from.z) || .1, y = T.y - from.y, s2 = speed * speed, D = s2 * s2 - g * (g * x * x + 2 * y * s2), a = D > 0 ? Math.atan2(s2 - Math.sqrt(D), g * x) : .72, k = Math.cos(a) * speed / x; return V((T.x - from.x) * k, Math.sin(a) * speed, (T.z - from.z) * k); }
  stepToss(dt, I) {
    const T = this.toss, P = this.play.P, it = this.item, go = T.t >= T.wind; P.face(P.camYaw + Math.PI, .08); if (go && !T.free && I.is('attack') && T.hold < 1.6) { T.hold += dt; P.anim.setSpeed(0, 'upper'); this.play.take('attack'); return; } if (go) { T.free = true; P.anim.setSpeed(1, 'upper'); } T.t += dt; this.play.take('attack', 'heavy');
    if (T.t >= T.rel && !T.done) { T.done = true; const s = it.def.side === 'L' ? this.play.L : this.play.R, from = s.getWorldPosition(V()), k = clamp(T.hold / T.full), v = this.aim(T.min + (T.max - T.min) * k, from); this.play.sound('throw', from, .8); this.release(); it.obj.position.copy(from); T.go(it, v, from, k); P.anim.play(T.clip ?? 'throw', { layer: 'upper' }); }
    if (T.t >= T.dur - .15) { this.toss = null; if (/throw/.test(P.anim.upper)) P.anim.stopUpper(.15); }
  }

  // ------------------------------------------------------------------ frame
  update(dt, I) {
    if (this.toss) { if (!this.item && !this.toss.done) this.toss = null; else return this.stepToss(dt, I); }
    const it = this.item, pl = this.play, P = pl.P; if (!it) return; const D = it.def; if ((P.climbing && !(P.state === 'mantle' && D.side !== 'RL')) || P.inWater || P.roll || P.dead) return this.set('drop'); if (P.seat && D.side === 'RL') return this.set();
    // the arm that carries: asked again each frame, silent while the whole body does something else
    const busy = (P.action && !P.action.carry) || pl.activity?.arms || (P.script && !pl.activity?.carry); if (busy) { if (P.anim.upper === this.clip && this.clip) P.anim.stopUpper(.16); } else if (this.clip && !P.up && P.anim.upper !== this.clip) P.anim.play(this.clip, { layer: 'upper', loop: !this.once, fade: .22 });
    if (it.light) pl.moveLight(it.light, this.lampAt(it)); D.hold?.(it, dt); this.quiet += dt; if (pl.activity || P.action || P.script || pl.X.walk) { if (I.hit('draw') && !pl.activity) pl.take('draw'); if (!pl.activity) { pl.take('attack', 'heavy'); I.down.delete('block'); I.pressed.delete('block'); } return; }
    if (I.hit('draw')) { pl.take('draw'); return this.lay(); }
    if (D.keep && (I.hit('attack') || I.hit('heavy') || I.hit('block'))) return this.set(); I.pressed.delete('block'); I.down.delete('block'); if (I.hit('heavy')) { I.pressed.delete('heavy'); I.pressed.add('attack'); } if (I.hit('attack')) { pl.take('attack'); if (D.tip) pl.X.learnt(D.tip); D.attack?.(it, I); } if (this.item === it) D.held?.(it, dt, I);
  }
  /** after the pose of the hero: loads held in both hands follow them, hanging bodies swing */
  late() {
    const it = this.item, pl = this.play; if (!it || !pl.R || !pl.L) return; const o = it.obj;
    if (it.def.side === 'RL') { a.setFromMatrixPosition(pl.R.matrixWorld); b.setFromMatrixPosition(pl.L.matrixWorld); const mid = this.toss ? c.copy(a) : c.copy(a).add(b).multiplyScalar(.5), yaw = this.toss ? pl.P.yaw : Math.atan2(b.x - a.x, b.z - a.z) - Math.PI / 2; if (it.def.chest) { const n = pl.P.actor.bones.chest; n && mid.setFromMatrixPosition(n.matrixWorld); }
      a.setFromMatrixPosition(it.gR); b.setFromMatrixPosition(it.gL); d.copy(a).add(b).multiplyScalar(.5); q.setFromAxisAngle(UP, yaw + (it.turn ?? 0)); o.quaternion.copy(q); o.position.copy(mid).sub(d.applyQuaternion(q)); o.updateMatrixWorld(true); }
    const hang = it.def.hangs, body = hang ? o.parent && o : it.def.pendulum && o.parts[it.def.pendulum]; if (body) { // hangs straight down whatever the arm does, with a little swing
      const dt = Math.min(pl.G.dt, .033), p = (hang ? body.parent : body).getWorldPosition(a); if (this.last) { b.copy(p).sub(this.last).divideScalar(Math.max(dt, .004)); d.copy(b).sub(this.lastV ?? b); this.lastV = (this.lastV ?? V()).copy(b); this.swv.x += -d.x * 1.1 - this.sway.x * 40 * dt; this.swv.z += -d.z * 1.1 - this.sway.z * 40 * dt; this.swv.multiplyScalar(Math.exp(-2.2 * dt)).clampLength(0, 4); this.sway.addScaledVector(this.swv, dt).clampLength(0, .55); } this.last = (this.last ?? V()).copy(p);
      const l = Math.hypot(this.sway.x, this.sway.z); q.identity(); if (l > .001) q.setFromAxisAngle(c.set(-this.sway.z / l, 0, this.sway.x / l), l); q.multiply(b0.setFromAxisAngle(UP, pl.P.yaw)); if (hang) d.set(0, -hang, 0).applyQuaternion(q); body.parent.getWorldQuaternion(b1).invert(); if (hang) body.position.copy(d.applyQuaternion(b1)); body.quaternion.copy(b1.multiply(q)); body.updateMatrixWorld(true); }
  }
  slow(P) {
    for (const it of [...this.list]) { if (it.light) this.shine(it); if (it.held) continue; const f = Math.hypot(it.pos.x - P.x, it.pos.z - P.z); it.obj.visible = f < 45; if (f < 45) it.def.stay?.(it, false); if (it.def.leash && it.moved && f > 40) this.home(it); }
    const it = this.item; if (it?.def.leash === 'hard' && flat(P, it.home.pos) > 40) { this.set(); this.home(it); }
  }
  home(it) { it.moved = false; if (it.held) return; it.def.back?.(it); if (!this.list.includes(it)) return; this.place(it, it.home.pos, it.home.ry); }
}
const b0 = Q(), b1 = Q();
