// Arrows in the air: they can be blocked, turned aside (a perfect parry sends them back), dodged, and stay planted where they land.
import * as THREE from 'three';
import { V, clamp, rand, fwd, yawTo, axisDistance, wrap } from './util.js';
import { weapon } from './gear.js';
import { wallSurface } from '../player/parkour.js';
const UP = V(0, 1, 0), d = V(), at = V(), MAX = 16;
export class Arrows {
  constructor(C) { this.C = C; this.list = []; this.free = []; }
  async init() { this.src = await weapon('arrow'); return this; }
  take() { let o = this.free.pop(); if (!o && this.list.length >= MAX) { const i = this.list.findIndex(s => s.stuck); if (i >= 0) o = this.list.splice(i, 1)[0].obj; } if (!o) { o = this.src?.clone(true) ?? new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .85).translate(0, .42, 0), new THREE.MeshStandardMaterial({ color: 0x8a6a45 })); this.C.G.scene.add(o); } o.visible = true; return o; }
  /** from: world point of the nock ; goal: point aimed at */
  shoot(who, from, goal, dmg, speed = 31) { const v = V().subVectors(goal, from), t = v.length() / speed; v.divideScalar(Math.max(.01, t)); v.y += 2.2 * t; this.list.push({ obj: this.take(), pos: from.clone(), vel: v, who, dmg, t: 0, stuck: null, foe: true }); }
  clear() { for (const s of this.list) { s.obj.visible = false; this.free.push(s.obj); } this.list.length = 0; }
  update(dt) {
    const { C } = this, P = C.P;
    for (let i = this.list.length - 1; i >= 0; i--) {
      const s = this.list[i]; s.t += dt; if (s.stuck) { if (s.t > s.stuck) { s.obj.visible = false; this.free.push(s.obj); this.list.splice(i, 1); } continue; }
      s.vel.y -= 4.4 * dt; const l = s.vel.length() * dt; if (l < 1e-5) continue; d.copy(s.vel).normalize(); const seg = { a: s.pos.clone().addScaledVector(d, .4), b: s.pos.clone().addScaledVector(d, .88 + l) }; let done = false;
      if (s.foe && !P.dead) { const low = P.state === 'roll' || P.state === 'sit', m = axisDistance(seg, P.pos, .15, low ? .85 : 1.65, at); if (m < .34) { const r = C.arrowHits(s, at.clone(), d.clone()); if (r === 'back') { done = true; s.foe = false; s.t = 0; const w = s.who, to = V(w.pos.x, w.pos.y + 1.15, w.pos.z).sub(s.pos); s.vel.copy(to.normalize().multiplyScalar(34)); } else if (r === 'off') { done = true; s.foe = false; s.dull = true; s.vel.set(rand(-3, 3), rand(2.5, 4.5), rand(-3, 3)).addScaledVector(fwd(P.yaw), 2); } else if (r) { s.obj.visible = false; this.free.push(s.obj); this.list.splice(i, 1); continue; } } }
      else if (!s.foe && !s.dull) for (const e of C.enemies) if (Math.abs(e.pos.x - s.pos.x) < 3 && Math.abs(e.pos.z - s.pos.z) < 3 && axisDistance(seg, e.pos, .2, 1.65, at) < .42) { C.fx.ink(at.clone(), d, true); C.emit('hit', { pos: at.clone(), surface: 'flesh', heavy: true, target: e }); e.hit({ dmg: 60, from: s.pos, heavy: true, sure: true, dir: d.clone(), post: .6 }); s.obj.visible = false; s.gone = true; break; }
      if (s.gone) { this.free.push(s.obj); this.list.splice(i, 1); continue; }
      if (!done) { const h = C.col.raycast(s.pos.clone().addScaledVector(d, .3), d, .56 + l); if (h) { s.pos.copy(h.point).addScaledVector(d, -.80); s.stuck = s.t + 14; if (h.item) { C.emit('hit', { pos: h.point.clone(), surface: wallSurface(h.item) === 'stone' ? 'metal' : 'wood', heavy: false, soft: true, target: null }); C.fx.chips(h.point, h.normal, 4); } else C.fx.snow(h.point, 4, .14); } else s.pos.addScaledVector(s.vel, dt); }
      s.obj.position.copy(s.pos); if (s.dull) s.obj.quaternion.setFromAxisAngle(at.set(1, 0, .3).normalize(), s.t * 17); else s.obj.quaternion.setFromUnitVectors(UP, d); if (s.t > 6) s.stuck = s.t;
    }
  }
}
