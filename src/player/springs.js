// Secondary motion of hair, scarf, coat and scabbard: one particle per bone, pulled towards the animated pose, moved by inertia, gravity and gusts of wind, kept outside the legs, the torso and the floor.
import * as THREE from 'three';
const V = () => new THREE.Vector3(), a = V(), b = V(), c = V(), d = V(), w = V(), up = V(), o2 = V(), d2 = V(), q = new THREE.Quaternion(), qp = new THREE.Quaternion(), qi = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
// chain: [bones], tail length of the last bone, stiffness (1/s2), damping (1/s), gravity share, wind share, max angle from the rest pose
const CHAINS = [
  { b: ['hair1', 'hair2'], tail: .09, k: 210, c: 11, g: .3, w: .45, max: .85 },
  { b: ['scarf1', 'scarf2', 'scarf3'], tail: .2, k: 34, c: 4.6, g: .6, w: 1.05, max: 1.75, fold: .62 },
  { b: ['coatB1', 'coatB2'], tail: .24, k: 52, c: 6.6, g: .55, w: .6, max: 1.35 }, { b: ['coatF1', 'coatF2'], tail: .22, k: 72, c: 8, g: .5, w: .42, max: 1.35 },
  { b: ['coatS1_L', 'coatS2_L'], tail: .23, k: 70, c: 8, g: .5, w: .5, max: 1.15 }, { b: ['coatS1_R', 'coatS2_R'], tail: .23, k: 70, c: 8, g: .5, w: .5, max: 1.15 },
];
// [from bone, to bone, radius at from, radius at to]
const LIMBS = [['thigh_L', 'shin_L', .105, .075], ['thigh_R', 'shin_R', .105, .075], ['shin_L', 'foot_L', .075, .055], ['shin_R', 'foot_R', .075, .055], ['hips', 'chest', .13, .15], ['chest', 'head', .15, .09]];
const BACK = .172, bk = V(), sd = V(), across = V();                                             // the scarf tails stay this far behind the axis of the torso: closer, their ends sink into the belt and stick out as white shards
const SAYA = .74, SWAY = .10;                                                  // length below the mouth of the scabbard; how far it may swing (rad)

export class Springs {
  constructor(actor) {
    this.actor = actor; const B = actor.bones; this.joints = []; this.limbs = LIMBS.filter(l => B[l[0]] && B[l[1]]).map(l => ({ a: B[l[0]], b: B[l[1]], ra: l[2], rb: l[3], pa: V(), pb: V(), body: l[0] === 'hips' || l[0] === 'chest', head: l[0] === 'chest' })); this.t = Math.random() * 90; this.first = true; this.prev = V(); this.floor = null;
    for (const ch of CHAINS) for (let i = 0; i < ch.b.length; i++) { const bone = B[ch.b[i]], next = B[ch.b[i + 1]]; if (!bone) break; this.joints.push({ bone, ch, i, len: next ? next.position.length() : ch.tail, rest: bone.quaternion.clone(), p: V(), v: V(), o: V(), seed: this.joints.length * 1.7, scarf: ch.b[0] === 'scarf1', coat: ch.b[0].startsWith('coat') }); }
    if (B.chest && B.scarf1) { actor.root.updateMatrixWorld(true); this.back = V().set(0, 0, -1).applyQuaternion(actor.root.getWorldQuaternion(q)).applyQuaternion(B.chest.getWorldQuaternion(qp).invert()); this.chest = B.chest; this.torso = this.limbs.find(l => l.a === B.hips && l.b === B.chest); }
    this.saya = B.saya ? { bone: B.saya, rest: B.saya.quaternion.clone(), p: V(), v: V() } : null;
  }
  reset() { this.first = true; }
  /** call after the animation of the frame; wind: world vector in m/s ; this.floor: height of the ground (default: the feet of the character) */
  update(dt, wind) {
    if (!this.joints.length || dt <= 0) return; dt = Math.min(dt, .05); this.t += dt; const root = this.actor.root, t = this.t; root.updateMatrixWorld(true); root.getWorldPosition(a); if (a.distanceTo(this.prev) > 3) this.first = true; this.prev.copy(a); const floor = this.floor ?? a.y;
    for (const l of this.limbs) { l.pa.setFromMatrixPosition(l.a.matrixWorld); l.pb.setFromMatrixPosition(l.b.matrixWorld); }
    if (this.torso) { bk.copy(this.back).applyQuaternion(this.chest.getWorldQuaternion(q)); across.copy(this.torso.pb).sub(this.torso.pa).cross(bk).normalize(); }
    // gusts: slow swells with a sharp rise, small flutter on top
    const swell = Math.max(0, Math.sin(t * .53) * .6 + Math.sin(t * .91 + 2) * .4) ** 2, gust = .62 + 1.15 * swell + .16 * Math.sin(t * 2.3 + 1), n = Math.max(1, Math.ceil(dt / .017)), h = dt / n; if (this.saya) this.scabbard(dt, floor);
    for (const j of this.joints) {
      const { bone, ch } = j; bone.quaternion.copy(j.rest); bone.updateMatrixWorld(true); a.setFromMatrixPosition(bone.matrixWorld); bone.getWorldQuaternion(q); up.copy(Y).applyQuaternion(q); b.copy(a).addScaledVector(up, j.len);   // b: where the tip rests
      if (this.first) { j.p.copy(b); j.v.set(0, 0, 0); j.o.copy(a); } const x0 = o2.copy(j.o); j.o.copy(a);
      for (let s = 0; s < n; s++) {
        const u = t - dt + h * (s + 1), fl = Math.sin(u * 8.3 - j.i * 1.5 + j.seed) * .20 + Math.sin(u * 13.1 - j.i * 2.2 + j.seed * 2) * .10; w.copy(wind).multiplyScalar(ch.w * (gust + fl * (j.scarf ? 1.5 : .8))); w.y += wind.length() * ch.w * fl * .35; w.sub(j.v); const drag = ch.c * .5;
        c.copy(b).sub(j.p).multiplyScalar(ch.k); c.y -= 9.8 * ch.g; c.addScaledVector(j.v, -ch.c * .5).addScaledVector(w, drag * .6); j.v.addScaledVector(c, h); if (j.v.lengthSq() > 144) j.v.setLength(12); j.p.addScaledVector(j.v, h);
        d.copy(x0).lerp(a, (s + 1) / n); this.solve(j, s === n - 1 ? a : d, up, floor);
      }
      // turn the bone so that its Y axis points at the tip
      d.copy(j.p).sub(a).normalize(); qi.setFromUnitVectors(up, d); q.premultiply(qi); bone.parent.getWorldQuaternion(qp).invert(); bone.quaternion.copy(qp.multiply(q)); bone.updateMatrixWorld(true);
    }
    this.first = false;
  }
  solve(j, o, rest, floor) {
    const x = j.p.x, y = j.p.y, z = j.p.z;
    if (j.coat || j.scarf) for (const l of this.limbs) { if (j.scarf ? !l.body : l.head) continue; c.copy(l.pb).sub(l.pa); const k = Math.min(1, Math.max(0, w.copy(j.p).sub(l.pa).dot(c) / c.lengthSq())); c.multiplyScalar(k).add(l.pa); const r = l.ra + (l.rb - l.ra) * k + .025; w.copy(j.p).sub(c); const m = w.length(); if (m < r && m > 1e-4) j.p.addScaledVector(w, (r - m) / m); }
    w.copy(j.p).sub(o); const l = w.length() || 1; w.divideScalar(l); const ang = Math.acos(Math.min(1, Math.max(-1, w.dot(rest)))); const max = j.i && j.ch.fold || j.ch.max; if (ang > max) { c.copy(rest).multiplyScalar(Math.sin(ang - max)).addScaledVector(w, Math.sin(max)).normalize(); w.copy(c); }
    // both tails hang on the same bones, 10 cm to each side: a joint that swings sideways lifts one of them and crumples it against the belt, pale side up. The swing is made at the neck, the lower joints mostly bend front to back
    if (j.scarf && this.torso) { const r = rest.dot(across), s = w.dot(across) - r, most = j.i ? .10 : .38; if (Math.abs(s) > most) w.addScaledVector(across, Math.sign(s) * most - s).normalize(); this.behind(w, o, j.len); }
    lay(w, o.y, j.len, floor + (j.scarf ? .03 : .022)); j.p.copy(o).addScaledVector(w, j.len); c.set(j.p.x - x, j.p.y - y, j.p.z - z); if (c.lengthSq() > 1e-8) { const m = c.length(); c.divideScalar(m); const vn = j.v.dot(c); if (vn < 0) j.v.addScaledVector(c, -vn); if (j.p.y < floor + .05) { j.v.x *= .8; j.v.z *= .8; } }
  }
  /** turns direction w of a scarf joint (at o, length l) away from the back while its end is behind the torso; past the flanks it is free */
  behind(w, o, l) {
    const { pa, pb } = this.torso; c.copy(pb).sub(pa); const len = c.length() || 1; c.divideScalar(len); d2.copy(o).addScaledVector(w, l).sub(pa); const up = d2.dot(c); if (up < -.32 || up > len + .2) return; sd.crossVectors(c, bk).normalize();
    const side = Math.abs(d2.dot(sd)), k = 1 - Math.min(1, Math.max(0, (side - .22) / .12)), miss = BACK * k - d2.dot(bk); if (k > 0 && miss > 0) w.addScaledVector(bk, miss / l).normalize();
  }
  /** the scabbard hangs from the belt: swings a little with the hips and slides along the floor instead of entering it */
  scabbard(dt, floor) {
    const { bone, rest, p, v } = this.saya; bone.quaternion.copy(rest); bone.updateMatrixWorld(true); a.setFromMatrixPosition(bone.matrixWorld); bone.getWorldQuaternion(q); up.copy(Y).applyQuaternion(q); b.copy(a).addScaledVector(up, SAYA); if (this.first) { p.copy(b); v.set(0, 0, 0); }
    const n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; for (let s = 0; s < n; s++) { v.addScaledVector(c.copy(b).sub(p), 190 * h).multiplyScalar(Math.exp(-15 * h)); p.addScaledVector(v, h); }
    d.copy(p).sub(a).normalize(); const ang = Math.acos(Math.min(1, Math.max(-1, d.dot(up)))), k = ang > 1e-4 ? SWAY * Math.tanh(ang / SWAY) / ang : 0; d.lerp(up, 1 - k).normalize(); lay(d, a.y, SAYA, floor + .03); qi.setFromUnitVectors(up, d); q.premultiply(qi); bone.parent.getWorldQuaternion(qp).invert(); bone.quaternion.copy(qp.multiply(q)); bone.updateMatrixWorld(true);
  }
}
/** raises direction w (from height y, length l) just enough for its end to stay above the floor */
function lay(w, y, l, floor) { const s = (floor - y) / l; if (w.y >= s) return; const y1 = Math.min(.95, s), m = Math.hypot(w.x, w.z); if (m < 1e-4) { w.set(Math.sqrt(1 - y1 * y1), y1, 0); return; } const k = Math.sqrt(1 - y1 * y1) / m; w.set(w.x * k, y1, w.z * k); }
