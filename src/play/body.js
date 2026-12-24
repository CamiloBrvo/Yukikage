// Small moving things: pieces, snowballs, arrows of straw, logs, barrels. One sphere each against the real colliders; they fall asleep after a second of rest and sink into the snow later.
import * as THREE from 'three';
import { V, damp } from './util.js';
const MAX = 48, d = V(), n = V(), ax = V(), q = new THREE.Quaternion(), t = V();
export class Bodies {
  constructor(play) { this.play = play; this.list = []; this.awake = 0; }
  /** o: { obj, vel, r = .1, spin (Vector3 rad/s), g = 14, bounce = .3, grip = 3, life = 40 (s of rest before it sinks; Infinity = never), roll (cylinder radius: turns with the ground), axis (local axis of the cylinder), onHit(hit, speed, body) -> true to stop it, onRest(body), filter, sink = .4 } */
  add(o) {
    if (this.list.length >= MAX) { const i = this.list.findIndex(b => b.asleep && b.life < 1e8); const b = this.list.splice(i < 0 ? 0 : i, 1)[0]; this.free(b); }
    const b = { r: .1, g: 14, bounce: .3, grip: 3, life: 40, sink: .4, t: 0, still: 0, asleep: false, spin: V(), hits: 0, ...o, pos: o.pos ?? o.obj.position }; if (b.pos !== o.obj.position) { o.obj.position.copy(b.pos); b.pos = o.obj.position; } this.list.push(b); return b;
  }
  free(b) { b.gone = true; b.obj.removeFromParent(); b.onGone?.(b); }
  remove(b) { const i = this.list.indexOf(b); if (i >= 0) this.list.splice(i, 1); this.free(b); }
  update(dt) {
    const P = this.play.P.pos, col = this.play.W.col, W = this.play.W; this.awake = 0;
    for (let i = this.list.length - 1; i >= 0; i--) {
      const b = this.list[i], p = b.pos; b.t += dt; if (b.gone) { this.list.splice(i, 1); continue; }
      if (b.asleep) { if (b.life > 1e8) continue; b.life -= dt; if (b.life < 0) { p.y -= b.sink * dt * .5; if (b.life < -2) { this.list.splice(i, 1); this.free(b); } } continue; }
      if (Math.abs(p.x - P.x) > 45 || Math.abs(p.z - P.z) > 45) { if (b.far) { b.far(b); continue; } p.y = Math.max(W.height(p.x, p.z) + b.r * .6, W.water - .3); b.asleep = true; b.onRest?.(b); continue; }
      this.awake++; b.vel.y -= b.g * dt; const sp = b.vel.length(), step = sp * dt; let ground = false;
      if (step > 1e-6) { d.copy(b.vel).divideScalar(sp); const h = col.raycast(p, d, step + b.r, { filter: b.filter ?? null });
        if (h) { b.hits++; const vn = b.vel.dot(h.normal); p.addScaledVector(d, Math.max(0, h.distance - b.r)); if (b.onHit?.(h, -vn, b)) { if (b.gone) { const j = this.list.indexOf(b); if (j >= 0) this.list.splice(j, 1); } continue; }
          b.vel.addScaledVector(h.normal, -vn * (1 + (-vn > 1.2 ? b.bounce : 0))); ground = h.normal.y > .5; n.copy(h.normal); } else p.addScaledVector(b.vel, dt); }
      if (!ground) { const y = W.height(p.x, p.z) + b.r; if (p.y < y) { p.y = y; if (b.vel.y < 0) { if (b.vel.y < -1.4 && b.onHit?.({ point: t.copy(p).setY(y - b.r).clone(), normal: V(0, 1, 0), item: null }, -b.vel.y, b)) continue; b.vel.y *= b.vel.y < -1.4 ? -b.bounce : 0; } ground = true; W.col.normal(p.x, p.z, n); } }
      if (p.y < W.water - .1 && W.height(p.x, p.z) < W.water - .2) { if (!b.wet) { b.wet = true; this.play.emit('splash', { pos: V(p.x, W.water, p.z), strength: Math.min(1, b.r * 2.5) }); if (b.onWater?.(b)) continue; } if (b.float) { b.vel.y = damp(b.vel.y, (W.water + b.float - p.y) * 6, 8, dt); b.vel.x *= 1 - 1.5 * dt; b.vel.z *= 1 - 1.5 * dt; } else { b.vel.multiplyScalar(1 - 3 * dt); if (p.y < W.water - .7) { this.list.splice(i, 1); this.free(b); continue; } } }
      if (ground) { const k = Math.exp(-b.grip * dt); b.vel.x *= k; b.vel.z *= k; if (b.roll) { b.vel.x += n.x * 9 * dt; b.vel.z += n.z * 9 * dt; ax.set(b.vel.z, 0, -b.vel.x).divideScalar(b.roll); b.spin.copy(ax); } else b.spin.multiplyScalar(Math.exp(-9 * dt)); }
      const w = b.spin.length(); if (w > .01) b.obj.quaternion.premultiply(q.setFromAxisAngle(ax.copy(b.spin).divideScalar(w), w * dt)); if (b.lay && ground) b.lay(b, n, dt);
      b.still = b.vel.lengthSq() < .12 && (ground || b.wet) ? b.still + dt : 0; if (b.still > .8 || b.t > 25) { b.asleep = true; b.onRest?.(b); }
    }
  }
}
