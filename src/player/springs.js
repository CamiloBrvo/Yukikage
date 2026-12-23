// Secondary motion of hair, scarf and coat: one particle per bone, pulled towards the animated pose, moved by inertia, gravity and wind, kept outside the legs and the torso.
import * as THREE from 'three';
const V = () => new THREE.Vector3(), a = V(), b = V(), c = V(), d = V(), w = V(), up = V(), q = new THREE.Quaternion(), qp = new THREE.Quaternion(), qi = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
// chain: [bones], tail length of the last bone, stiffness (1/s2), damping (1/s), gravity share, wind share, max angle from the rest pose
const CHAINS = [
  { b: ['hair1', 'hair2'], tail: .09, k: 260, c: 14, g: .25, w: .35, max: .8 },
  { b: ['scarf1', 'scarf2', 'scarf3'], tail: .2, k: 42, c: 5.5, g: .55, w: 1, max: 1.7 },
  { b: ['coatB1', 'coatB2'], tail: .24, k: 60, c: 8, g: .5, w: .55, max: 1.25 }, { b: ['coatF1', 'coatF2'], tail: .22, k: 80, c: 9, g: .5, w: .4, max: 1.25 },
  { b: ['coatS1_L', 'coatS2_L'], tail: .23, k: 80, c: 9, g: .5, w: .45, max: 1 }, { b: ['coatS1_R', 'coatS2_R'], tail: .23, k: 80, c: 9, g: .5, w: .45, max: 1 },
];
// [from bone, to bone, radius at from, radius at to]
const LIMBS = [['thigh_L', 'shin_L', .105, .075], ['thigh_R', 'shin_R', .105, .075], ['shin_L', 'foot_L', .075, .055], ['shin_R', 'foot_R', .075, .055], ['hips', 'chest', .13, .15]];

export class Springs {
  constructor(actor) {
    this.actor = actor; const B = actor.bones; this.joints = []; this.limbs = LIMBS.filter(l => B[l[0]] && B[l[1]]).map(l => ({ a: B[l[0]], b: B[l[1]], ra: l[2], rb: l[3], pa: V(), pb: V(), cloth: l[0] !== 'hips' })); this.t = Math.random() * 9; this.first = true; this.prev = V();
    for (const ch of CHAINS) for (let i = 0; i < ch.b.length; i++) { const bone = B[ch.b[i]], next = B[ch.b[i + 1]]; if (!bone) break; this.joints.push({ bone, ch, i, len: next ? next.position.length() : ch.tail, rest: bone.quaternion.clone(), p: V(), v: V(), scarf: ch.b[0] === 'scarf1', coat: ch.b[0].startsWith('coat') }); }
  }
  reset() { this.first = true; }
  /** call after the animation of the frame; wind: world vector in m/s */
  update(dt, wind) {
    if (!this.joints.length || dt <= 0) return; dt = Math.min(dt, .05); this.t += dt; const root = this.actor.root; root.updateMatrixWorld(true); root.getWorldPosition(a); if (a.distanceTo(this.prev) > 3) this.first = true; this.prev.copy(a);
    for (const l of this.limbs) { l.pa.setFromMatrixPosition(l.a.matrixWorld); l.pb.setFromMatrixPosition(l.b.matrixWorld); }
    const n = Math.max(1, Math.ceil(dt / .017)), h = dt / n, tb = Math.sin(this.t * 1.7) * .4 + Math.sin(this.t * 4.3 + 1) * .25 + Math.sin(this.t * 9.1) * .12;
    for (const j of this.joints) {
      const { bone, ch } = j; bone.quaternion.copy(j.rest); bone.updateMatrixWorld(true); a.setFromMatrixPosition(bone.matrixWorld); bone.getWorldQuaternion(q); up.copy(Y).applyQuaternion(q); b.copy(a).addScaledVector(up, j.len);   // b: where the tip rests
      if (this.first) { j.p.copy(b); j.v.set(0, 0, 0); }
      for (let s = 0; s < n; s++) {
        w.copy(wind).multiplyScalar(ch.w * (1 + tb * (j.scarf ? 1.1 : .5) + .25 * Math.sin(this.t * 6 - j.i * 1.4))).sub(j.v); const drag = ch.c * .5;
        c.copy(b).sub(j.p).multiplyScalar(ch.k); c.y -= 9.8 * ch.g; c.addScaledVector(j.v, -ch.c * .5).addScaledVector(w, drag * .55); j.v.addScaledVector(c, h); if (j.v.lengthSq() > 144) j.v.setLength(12); j.p.addScaledVector(j.v, h);
        this.solve(j, a, up);
      }
      // turn the bone so that its Y axis points at the tip
      d.copy(j.p).sub(a).normalize(); qi.setFromUnitVectors(up, d); q.premultiply(qi); bone.parent.getWorldQuaternion(qp).invert(); bone.quaternion.copy(qp.multiply(q)); bone.updateMatrixWorld(true);
    }
    this.first = false;
  }
  solve(j, o, rest) {
    const old = d.copy(j.p); if (j.coat || j.scarf) for (const l of this.limbs) { if (j.scarf === l.cloth) continue; c.copy(l.pb).sub(l.pa); const k = Math.min(1, Math.max(0, w.copy(j.p).sub(l.pa).dot(c) / c.lengthSq())); c.multiplyScalar(k).add(l.pa); const r = l.ra + (l.rb - l.ra) * k + .025; w.copy(j.p).sub(c); const m = w.length(); if (m < r && m > 1e-4) j.p.addScaledVector(w, (r - m) / m); }
    w.copy(j.p).sub(o); const l = w.length() || 1; w.divideScalar(l); const ang = Math.acos(Math.min(1, Math.max(-1, w.dot(rest)))); if (ang > j.ch.max) { c.copy(rest).multiplyScalar(Math.sin(ang - j.ch.max)).addScaledVector(w, Math.sin(j.ch.max)).normalize(); w.copy(c); }
    j.p.copy(o).addScaledVector(w, j.len); c.copy(j.p).sub(old); if (c.lengthSq() > 1e-8) { const m = c.length(); c.divideScalar(m); const vn = j.v.dot(c); if (vn < 0) j.v.addScaledVector(c, -vn); }
  }
}
