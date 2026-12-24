// The things one strikes in the dojo: straw post, armoured dummy with its turning arm, swinging log, straw mats that are really cut, straw balls thrown at the hero. They register as targets of the fight (C.props), so every blow of the game works on them.
import * as THREE from 'three';
import { loadModel } from '../core/world.js';
import { gameMaterial, actorMaterial } from '../render/materials.js';
import { Collision } from '../core/collision.js';
import { V, clamp, wrap, rand, yawTo, flatDist, fwd, axisDistance } from '../combat/util.js';
const q = new THREE.Quaternion(), q1 = new THREE.Quaternion(), pt = V(), UP = V(0, 1, 0), FAR = 85;

/** pieces of dojo_props.glb, ready for the scene */
export class Kit {
  constructor(G) { this.G = G; }
  async load() { this.src = (await loadModel('dojo_props'))?.scene ?? null; return !!this.src; }
  node(name, actor = false) { const s = this.src?.getObjectByName(name); if (!s) return null; const o = s.clone(true); o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.setScalar(1); o.traverse(m => { if (!m.isMesh) return; m.material = (actor ? actorMaterial(m.material, { skinned: false }) : gameMaterial(m.material, { name: m.material.name })); m.castShadow = m.receiveShadow = true; if (actor) m.frustumCulled = false; }); return o; }
  /** the thing and its far version in one object */
  prop(name, far = 13) { const o = new THREE.LOD(), a = this.node(name), b = this.node(name + '_lod1'); if (!a) return null; o.addLevel(a, 0); if (b) o.addLevel(b, far); o.addLevel(new THREE.Group(), FAR); o.name = name; return o; }
  collider(name, m) { const s = this.src?.getObjectByName(name + '_col'); return s?.isMesh ? this.G.world.col.add(Collision.shape([s.geometry]), m, { kind: 'dummy_a', climb: false }) : null; }
}

class Post {
  constructor(D, name, p, ry, { radius = .34, height = 1.75, solid = true } = {}) {
    this.D = D; this.C = D.C; this.name = name; this.pos = p; this.ry = ry; const o = this.obj = D.kit.prop(name); o.position.copy(p); o.rotation.y = ry; this.base = o.quaternion.clone(); D.G.scene.add(o); o.updateMatrixWorld(true); if (solid) this.col = D.kit.collider(name, new THREE.Matrix4().compose(p, this.base, V(1, 1, 1)));
    this.t = { obj: this, pos: p, radius, height, surface: 'straw', dummy: true, prop: false, wobble: 0, wv: 0, ax: V(1, 0, 0), pool: null, eye: 1.4, post: this }; this.on = false; this.live(true);
  }
  /** a target of the fight, or not */
  live(v) { if (v === this.on) return; this.on = v; const L = this.C.props; if (v) L.push(this.t); else { const i = L.indexOf(this.t); if (i >= 0) L.splice(i, 1); if (this.C.P.lockTarget === this.t) this.C.P.lockTarget = null; } }
  update(dt) { const t = this.t; if (t.moving || this.was) { this.was = t.moving; this.obj.quaternion.setFromAxisAngle(t.ax, t.wobble).multiply(this.base); } }
  struck() {}
}
export class Straw extends Post { constructor(D, p, ry) { super(D, 'dj_dummy_straw', p, ry); } }

/** a log on a rope: a heavy push for whoever trains alone */
export class Log extends Post {
  constructor(D, p, ry) { super(D, 'dj_dummy_log', p, ry); this.t.surface = 'wood'; this.arms = ['log_swing', 'log_swing_l1'].map(n => this.obj.getObjectByName(n)).filter(Boolean); this.k = 0; this.s = 0; }
  struck(id, heavy) { this.k = Math.min(.5, this.k + (heavy ? .3 : .14)); }
  update(dt) { super.update(dt); if (this.k < .004) return; this.s += dt * 6.2832 / 2.3; this.k *= Math.exp(-.28 * dt); for (const a of this.arms) a.rotation.x = Math.sin(this.s) * this.k; }
}

/** the armoured dummy. A heavy blow sends its arm round; the side with the sword comes back at the one who struck */
export class Armour extends Post {
  constructor(D, p, ry) { super(D, 'dj_dummy_armour', p, ry, { radius: .36 }); this.arms = ['arm_turn', 'arm_turn_l1'].map(n => this.obj.getObjectByName(n)).filter(Boolean); this.a = 0; this.spin = null; this.open = 0; this.fierce = false; this.t.role = 'post'; this.foe = { pos: p, yaw: ry, role: 'post', k: { tough: 2 }, cd: 0, far: 0, parried() {}, dead: false, radius: .36 }; }
  struck(id, heavy) {
    const D = this.D, big = /^(heavy|leap|iaiFull|finisher)/.test(id); if (/^(kick|rise|heavy2)$/.test(id) && !this.fierce) { this.open = 1.7; D.sound('creak', this.pos, .8, 1.2); D.happen('opened', { post: this, id }); } else if (big) this.turn(); else if (!this.spin && !(this.open > 0)) this.jolt = .16;
  }
  turn() { if (this.spin) return; const slow = this.D.ses?.slow ?? 1; this.spin = { t: 0, d: 2.05 / slow, hit: 1.42 / slow, warned: false, done: !this.fierce }; this.D.sound('creak', this.pos, 1, .9); this.C.emit('swing', { pos: this.pos.clone(), heavy: true, n: 1, who: this.foe }); }
  sword(out = V()) { const s = Math.sin(this.ry + this.a), c = Math.cos(this.ry + this.a); return out.set(this.pos.x - .72 * c + .7 * s, this.pos.y + 1.36, this.pos.z + .72 * s + .7 * c); }
  update(dt) {
    super.update(dt); const S = this.spin; if (S) { // two turns, the second one slower: the sword passes in front at S.hit
      S.t += dt; const k = clamp(S.t / S.d, 0, 1), e = 1 - (1 - k) ** 2.2; this.a = e * 12.566; const P = this.C.P, d = flatDist(P.pos, this.pos); if (!S.done && !S.warned && S.t > S.hit - .42) { S.warned = true; this.C.fx.glint(this.sword(), false); this.C.emit('telegraph', { pos: this.pos.clone(), heavy: false, red: false, enemy: this.foe }); }
      if (!S.done && S.t >= S.hit) { S.done = true; this.blow(d); } if (k >= 1) { this.spin = null; this.a = 0; } }
    else { this.open = Math.max(0, this.open - dt); this.jolt = Math.max(0, (this.jolt ?? 0) - dt); const to = this.open > 0 ? 1.75 : Math.sin(this.jolt * 60) * this.jolt * .6; this.a += (to - this.a) * (1 - Math.exp(-(this.open > 0 ? 13 : 6) * dt)); if (Math.abs(this.a) < 1e-4) this.a = 0; }
    if (this.a !== this.last) { this.last = this.a; for (const a of this.arms) a.rotation.y = this.a; }
  }
  blow(d) {
    const D = this.D, C = this.C, H = C.hero, P = C.P; D.sound('swing_heavy', this.pos, .8); if (d > 1.95 || !D.ses) return D.happen('arm', { result: 'far' }); if (P.invT > 0 || P.invulnerable) { H.evaded(this.foe); return D.happen('arm', { result: 'slip' }); }
    const p = V(P.pos.x, P.pos.y + 1.25, P.pos.z).addScaledVector(fwd(yawTo(P.pos, this.pos)), .45), f = fwd(yawTo(this.pos, P.pos)), r = H.guardAgainst(this.foe, { dmg: 0, heavy: false, arrow: true }, p, V(f.z, 0, -f.x)); if (r === 'parry' || r === 'block') { this.spin.d = Math.max(this.spin.t + .5, this.spin.d); D.sound('hit_wood', p, .7); return D.happen('arm', { result: r }); } D.bump(this.pos, false); D.happen('arm', { result: 'hit' });
  }
}

/** a rolled mat on its stake. A true cut parts it along the blade, the top slides off */
export class Mat extends Post {
  constructor(D, p, ry) {
    super(D, 'dj_mat_stand', p, ry, { radius: .1, height: 1.5, solid: false }); const mk = n => { const o = D.kit.node(n); o.position.copy(p); D.G.scene.add(o); return o; }; this.whole = mk('dj_mat_whole'); this.low = mk('dj_mat_low'); this.top = mk('dj_mat_top'); this.whole.position.y += .58; this.low.position.y += .58; this.t.radius = .15; this.renew();
  }
  renew() { this.cut = false; this.fall = null; this.whole.visible = true; this.low.visible = this.top.visible = false; this.live(true); }
  struck(id, heavy, tired) {
    if (this.cut) return; const D = this.D, C = this.C, b = C.hero?.blade?.last, w = C.hero?.ribbon?.rows; if (id === 'kick' || id === 'snow' || tired || D.ses?.def.wood) return D.happen('mat', { cut: false, post: this, id });
    // the plane of the blade: its edge and the way it travelled. The cut of the model climbs towards +x
    const e = V().subVectors(b.b, b.a).normalize(), back = w?.[Math.min(4, (w?.length ?? 1) - 1)], m = back ? V().subVectors(b.b, back.b) : V(1, -.6, 0); if (m.lengthSq() < 1e-5) m.set(1, -.6, 0); const n = e.cross(m).normalize(); if (n.y < 0) n.negate(); const h = V(-n.x, 0, -n.z); if (h.lengthSq() < .01) h.copy(fwd(C.P.yaw + 1.57)); h.normalize(); const yaw = Math.atan2(-h.z, h.x); this.cut = true; this.live(false); this.whole.visible = false; this.low.visible = this.top.visible = true; this.low.rotation.set(0, yaw, 0); this.low.updateMatrixWorld(true);
    this.top.position.set(this.pos.x, this.pos.y + 1.08, this.pos.z); this.top.rotation.set(0, yaw, 0); this.fall = { t: 0, v: V(), down: h.clone().multiplyScalar(-.73).setY(-.68), ax: V(h.z, 0, -h.x).negate(), w: 0, y0: this.top.quaternion.clone(), a: 0 }; D.sound('bamboo', this.pos, .7, 1.25); D.sound('hit_straw', this.pos, 1, 1.15); C.fx.straw(this.top.position, h.clone().negate(), heavy ? 20 : 12); D.happen('mat', { cut: true, post: this, id });
  }
  update(dt) {
    super.update(dt); const near = flatDist(this.pos, this.C.P.pos) < FAR; if (near !== this.near) { this.near = near; this.whole.visible = near && !this.cut; this.low.visible = this.top.visible = near && this.cut; } if (!this.cut && this.t.moving) this.whole.quaternion.setFromAxisAngle(this.t.ax, this.t.wobble); const F = this.fall; if (!F || F.rest) return; F.t += dt; const o = this.top;
    if (F.t < .34) { F.v.addScaledVector(F.down, 7.5 * dt); } else { F.v.y -= 9.8 * dt; F.w = Math.min(4.2, F.w + 9 * dt); } o.position.addScaledVector(F.v, dt); F.a = Math.min(1.5, F.a + F.w * dt); o.quaternion.copy(q.setFromAxisAngle(F.ax, F.a)).multiply(F.y0); const g = this.pos.y + .085; if (o.position.y < g + (1.5 - F.a) * .12) { o.position.y = g; F.a = 1.5; o.quaternion.copy(q.setFromAxisAngle(F.ax, 1.5)).multiply(F.y0); F.rest = true; this.D.sound('hit_straw', o.position, .5, .8); this.C.fx.snow(o.position, 5, .16); }
  }
}

/** straw balls: thrown at the chest, turned aside by a guard or struck out of the air */
export class Balls {
  constructor(D) { this.D = D; this.C = D.C; this.list = []; this.pool = []; }
  throw(from, slow = 1, by = null) {
    const D = this.D, P = this.C.P, o = this.pool.pop() ?? D.kit.node('dj_straw_ball'); if (!o) return; D.G.scene.add(o); o.visible = true; o.scale.setScalar(1.25); const to = V(P.pos.x, P.pos.y + 1.22, P.pos.z), d = from.distanceTo(to), t = d / (7.2 * slow), v = to.sub(from).divideScalar(t); v.y += .5 * 6 * t; const foe = { pos: by?.pos ?? from.clone(), role: 'post', k: { tough: 2 }, cd: 0, parried() {}, dead: false }; this.list.push({ o, p: from.clone(), v, t: 0, foe, done: false }); D.sound('swing', from, .5, 1.3);
  }
  update(dt) {
    const { C, D } = this, P = C.P, H = C.hero; for (let i = this.list.length - 1; i >= 0; i--) {
      const b = this.list[i]; b.t += dt; b.v.y -= (b.done ? 9.8 : 6) * dt; b.p.addScaledVector(b.v, dt); b.o.rotation.x += dt * 9; b.o.rotation.z += dt * 5;
      if (!b.done) {
        const d = flatDist(b.p, P.pos), cut = H.cut, s = H.blade?.last; if (cut && !cut.body && cut.stage > 0 && cut.stage < 3 && d < 1.75 && s && gap(s, b.p) < .34) { this.off(b, 'cut', fwd(P.yaw).multiplyScalar(5).add(V(rand(-2, 2), 2.4, rand(-2, 2)))); }
        else if (d < .5 && b.p.y > P.pos.y + .3 && b.p.y < P.pos.y + 1.9) { if (P.invT > 0) { b.done = true; D.happen('ball', { how: 'slip' }); } else { const f = V().copy(b.v).normalize(), r = H.guardAgainst(b.foe, { dmg: 0, heavy: false, arrow: true }, b.p.clone(), f); if (r === 'parry' || r === 'block') this.off(b, r, f.multiplyScalar(-3.4).add(V(rand(-1.5, 1.5), 2.2, rand(-1.5, 1.5)))); else { this.off(b, 'hit', f.multiplyScalar(-1.2).setY(1)); D.bump(b.foe.pos, false, true); } } }
        else if (b.t > 2.6) { b.done = true; D.happen('ball', { how: 'past' }); }
      }
      const g = D.floor(b.p) + .1; if (b.p.y < g) { b.p.y = g; if (!b.done) { b.done = true; D.happen('ball', { how: 'past' }); } if (Math.abs(b.v.y) > 1) D.sound('hit_straw', b.p, .25, 1.4); b.v.y *= -.32; b.v.x *= .6; b.v.z *= .6; } b.o.position.copy(b.p); if (b.t > 7) { b.o.removeFromParent(); this.pool.push(b.o); this.list.splice(i, 1); }
    }
  }
  off(b, how, v) { b.done = true; b.v.copy(v); b.t = Math.max(b.t, 3.5); this.C.fx.straw(b.p, v.clone().multiplyScalar(.2), 12); this.D.sound('hit_straw', b.p, .9, 1.1); if (how === 'cut') { this.C.stop(.04); this.C.shake(.04); } this.D.happen('ball', { how }); }
  clear() { for (const b of this.list) { b.o.removeFromParent(); this.pool.push(b.o); } this.list.length = 0; }
}
/** distance of a point to the blade */
function gap(s, p) { const d = pt.subVectors(s.b, s.a), l = d.lengthSq(), k = clamp(((p.x - s.a.x) * d.x + (p.y - s.a.y) * d.y + (p.z - s.a.z) * d.z) / l, 0, 1); return Math.hypot(s.a.x + d.x * k - p.x, s.a.y + d.y * k - p.y, s.a.z + d.z * k - p.z); }
