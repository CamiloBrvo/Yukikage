// Corrections on top of the clips: feet planted on slopes and stairs, head turned towards what matters. Everything is undone before the next animation frame.
import * as THREE from 'three';
const V = () => new THREE.Vector3(), H = V(), K = V(), A = V(), T = V(), a = V(), b = V(), n = V(), K2 = V(), q = new THREE.Quaternion(), qw = new THREE.Quaternion(), qp = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), UP2 = V(), F = V();
const damp = (x, y, k, dt) => x + (y - x) * (1 - Math.exp(-k * dt)), wrap = v => Math.atan2(Math.sin(v), Math.cos(v));
export class Pose {
  constructor(actor) { this.actor = actor; this.saved = []; this.feet = ['L', 'R'].map(s => ({ th: actor.bones['thigh_' + s], sh: actor.bones['shin_' + s], ft: actor.bones['foot_' + s], d: 0, n: new THREE.Vector3(0, 1, 0) })).filter(f => f.th && f.sh && f.ft); this.w = 0; this.pelvis = 0; this.ly = 0; this.lp = 0; this.lw = 0; }
  /** before the mixer runs */
  restore() { for (const [bone, x, y, z, w] of this.saved) bone.quaternion.set(x, y, z, w); this.saved.length = 0; }
  /** world space rotation dq applied to a bone */
  spin(bone, dq) { const o = bone.quaternion; this.saved.unshift([bone, o.x, o.y, o.z, o.w]); bone.getWorldQuaternion(qw).premultiply(dq); bone.parent.getWorldQuaternion(qp).invert(); bone.quaternion.copy(qp.multiply(qw)); bone.updateMatrixWorld(true); }
  /** weight 0..1 ; y: height of the root ; ground(x, z) -> { y, normal } or null */
  plant(dt, weight, y, ground) {
    if (this.feet.length < 2) return; this.w = damp(this.w, weight, weight > this.w ? 9 : 16, dt); const body = this.actor.body; if (this.w < .01) { this.pelvis = 0; for (const f of this.feet) f.d = 0; body.position.y = 0; return; }
    for (const f of this.feet) { A.setFromMatrixPosition(f.ft.matrixWorld); const g = ground(A.x, A.z); f.d = damp(f.d, g ? Math.min(.45, Math.max(-.45, g.y - y)) : 0, 20, dt); f.n.lerp(g?.normal ?? UP, 1 - Math.exp(-12 * dt)).normalize(); }
    this.pelvis = damp(this.pelvis, Math.min(0, this.feet[0].d, this.feet[1].d), 16, dt); body.position.y = this.pelvis * this.w; body.updateMatrixWorld(true);
    for (const f of this.feet) {
      const lift = (f.d - this.pelvis) * this.w; H.setFromMatrixPosition(f.th.matrixWorld); K.setFromMatrixPosition(f.sh.matrixWorld); A.setFromMatrixPosition(f.ft.matrixWorld); T.copy(A); T.y += lift;
      if (lift > .004) { const l1 = H.distanceTo(K), l2 = K.distanceTo(A), d = Math.min(l1 + l2 - .004, Math.max(.2, H.distanceTo(T))); a.copy(T).sub(H).normalize(); n.copy(K).sub(H); n.addScaledVector(a, -n.dot(a)); F.set(0, 0, 1).applyQuaternion(body.getWorldQuaternion(q)); if (n.lengthSq() < 4e-4 || n.dot(F) < 0) { n.copy(F).addScaledVector(a, -F.dot(a)); } n.normalize();
        const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); K2.copy(H).addScaledVector(a, x).addScaledVector(n, h);
        q.setFromUnitVectors(b.copy(K).sub(H).normalize(), K2.clone().sub(H).normalize()); f.ft.getWorldQuaternion(this._f ??= new THREE.Quaternion()); this.spin(f.th, q.clone());
        K.setFromMatrixPosition(f.sh.matrixWorld); A.setFromMatrixPosition(f.ft.matrixWorld); q.setFromUnitVectors(b.copy(A).sub(K).normalize(), T.clone().sub(K).normalize()); this.spin(f.sh, q.clone());
        f.ft.getWorldQuaternion(qw); q.copy(this._f).multiply(qw.invert()); this.spin(f.ft, q.clone()); }
      UP2.copy(UP).lerp(f.n, this.w * .85).normalize(); if (UP2.y < .998) { q.setFromUnitVectors(UP, UP2); this.spin(f.ft, q.clone()); }
    }
  }
  /** target: world point or null ; yaw: facing of the body */
  look(dt, target, yaw, weight = 1) {
    const { neck, head } = this.actor.bones; if (!neck || !head) return; let ty = 0, tp = 0, w = 0;
    if (target) { H.setFromMatrixPosition(head.matrixWorld); H.y += .1; a.copy(target).sub(H); const dy = wrap(Math.atan2(a.x, a.z) - yaw); if (Math.abs(dy) < 2.1) { ty = Math.max(-1.15, Math.min(1.15, dy)); tp = Math.max(-.5, Math.min(.6, -Math.atan2(a.y, Math.hypot(a.x, a.z)))); w = weight; } }
    this.lw = damp(this.lw, w, 5, dt); this.ly = damp(this.ly, ty, 6, dt); this.lp = damp(this.lp, tp, 6, dt); if (this.lw < .01) return; F.set(Math.cos(yaw), 0, -Math.sin(yaw));
    for (const [bone, k] of [[neck, .4], [head, .6]]) { q.setFromAxisAngle(UP, this.ly * k * this.lw).multiply(qp.setFromAxisAngle(F, this.lp * k * this.lw)); this.spin(bone, q.clone()); }
  }
}
