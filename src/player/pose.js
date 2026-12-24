// Corrections on top of the clips: feet locked where they stand (slopes, stairs, turns), hands and feet on the real surface of a wall, breathing, head turned towards what matters. Everything is undone before the next animation frame.
import * as THREE from 'three';
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), H = V(), K = V(), A = V(), T = V(), B = V(), a = V(), b = V(), n = V(), K2 = V(), q = Q(), q2 = Q(), qw = Q(), qp = Q(), qf = Q(), UP = new THREE.Vector3(0, 1, 0), UP2 = V(), F = V(), R = V();
const { damp, clamp } = THREE.MathUtils, wrap = v => Math.atan2(Math.sin(v), Math.cos(v)), sm = (x, y, v) => { const t = clamp((v - x) / (y - x), 0, 1); return t * t * (3 - 2 * t); };
/** critically damped spring: s = { x, v } */
const spring = (s, to, w, dt) => { const e = Math.exp(-w * dt), d = s.x - to, k = (s.v + w * d) * dt; s.v = (s.v - w * k) * e; s.x = to + (d + k) * e; return s.x; };
const TOE = .034;                                                              // height of the ball of the foot (toe bone) when the sole is on the ground
export class Pose {
  constructor(actor) {
    this.actor = actor; this.saved = []; const bn = actor.bones, side = (s, m) => ({ th: bn['thigh_' + s], sh: bn['shin_' + s], ft: bn['foot_' + s], toe: bn['toe_' + s], m, d: 0, n: V().set(0, 1, 0), held: false, lock: V(), yaw: 0, off: V(), dy: 0, press: 0 });
    this.feet = [side('L', 1), side('R', -1)].filter(f => f.th && f.sh && f.ft); this.hands = ['L', 'R'].map((s, i) => ({ th: bn['upperarm_' + s], sh: bn['forearm_' + s], ft: bn['hand_' + s], tip: bn['fingers1_' + s], m: i ? -1 : 1, press: 0 })).filter(h => h.th && h.sh && h.ft);
    this.w = this.pelvis = 0; this.ly = { x: 0, v: 0 }; this.lp = { x: 0, v: 0 }; this.lw = 0; this.phase = Math.random() * 6; this.effort = 0; this.breath = 1; this.chest = 0; this.on = V();
  }
  /** before the mixer runs */
  restore() { for (const [bone, x, y, z, w] of this.saved) bone.quaternion.set(x, y, z, w); this.saved.length = 0; }
  /** world space rotation dq applied to a bone */
  spin(bone, dq) { const o = bone.quaternion; this.saved.unshift([bone, o.x, o.y, o.z, o.w]); bone.getWorldQuaternion(qw).premultiply(dq); bone.parent.getWorldQuaternion(qp).invert(); bone.quaternion.copy(qp.multiply(qw)); bone.updateMatrixWorld(true); }
  /** forget the footholds (teleport, new state) */
  free() { for (const f of this.feet) { f.held = false; f.off.set(0, 0, 0); f.dy = 0; } }
  /** two-bone chain th-sh-ft: moves the end to T, keeps its orientation; side: direction in which the joint bends when the limb is straight */
  limb(l, side) {
    H.setFromMatrixPosition(l.th.matrixWorld); K.setFromMatrixPosition(l.sh.matrixWorld); A.setFromMatrixPosition(l.ft.matrixWorld); const l1 = H.distanceTo(K), l2 = K.distanceTo(A), d = Math.min(l1 + l2 - .003, Math.max(.18, H.distanceTo(T))); a.copy(T).sub(H).normalize(); n.copy(K).sub(H); n.addScaledVector(a, -n.dot(a)); if (n.lengthSq() < 4e-4 || (side && n.dot(side) < 0 && n.lengthSq() < .004)) n.copy(side ?? UP).addScaledVector(a, -a.dot(side ?? UP)); n.normalize();
    const x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); K2.copy(H).addScaledVector(a, x).addScaledVector(n, h); B.copy(H).addScaledVector(a, d); l.ft.getWorldQuaternion(qf);
    q.setFromUnitVectors(b.copy(K).sub(H).normalize(), n.copy(K2).sub(H).normalize()); this.spin(l.th, q);
    K.setFromMatrixPosition(l.sh.matrixWorld); A.setFromMatrixPosition(l.ft.matrixWorld); q.setFromUnitVectors(b.copy(A).sub(K).normalize(), n.copy(B).sub(K).normalize()); this.spin(l.sh, q);
    l.ft.getWorldQuaternion(q2); q.copy(qf).multiply(q2.invert()); this.spin(l.ft, q);
  }
  /** weight 0..1 ; y: height of the root ; ground(x, z) -> { y, normal } or null ; hold: 0 lets the feet travel (they still follow the relief) */
  plant(dt, weight, y, ground, hold = 1) {
    if (this.feet.length < 2) return; this.w = damp(this.w, weight, weight > this.w ? 9 : 16, dt); const { body, root } = this.actor; if (this.w < .01) { this.pelvis = 0; for (const f of this.feet) f.d = 0; this.free(); body.position.y = 0; return; }
    root.getWorldPosition(b); if (b.distanceTo(this.on) > .6 + dt * 9) this.free(); this.on.copy(b); body.getWorldQuaternion(q); F.set(0, 0, 1).applyQuaternion(q); const yaw = Math.atan2(F.x, F.z);
    for (const f of this.feet) {
      A.setFromMatrixPosition(f.ft.matrixWorld); if (f.toe) B.setFromMatrixPosition(f.toe.matrixWorld); else B.copy(A); const g = ground((A.x + B.x) / 2, (A.z + B.z) / 2), up = Math.min(A.y - .095, B.y - TOE) - y - body.position.y; f.d = damp(f.d, g ? clamp(g.y - y, -.45, .45) : 0, 20, dt); f.n.lerp(g?.normal ?? UP, 1 - Math.exp(-12 * dt)).normalize();
      // a foot on the ground stays where it came down, whatever the root does; the clip decides when it is lifted
      if (hold > .5 && this.w > .5 && up < (f.held ? .022 : .012)) { if (!f.held) { f.held = true; f.lock.copy(B).add(f.off); f.yaw = yaw - f.dy; } a.copy(f.lock).sub(B); a.y = 0; f.dy = wrap(yaw - f.yaw); if (a.length() > .20 || Math.abs(f.dy) > .75) { f.held = false; f.skip = .16; } else f.off.copy(a); }
      else f.held = false; if (f.skip > 0) { f.skip -= dt; f.held = false; }
      if (!f.held) { const e = Math.exp(-13 * dt); f.off.multiplyScalar(e); f.dy *= e; }
    }
    this.pelvis = damp(this.pelvis, Math.min(0, this.feet[0].d, this.feet[1].d), 16, dt); body.position.y = this.pelvis * this.w; body.updateMatrixWorld(true);
    for (const f of this.feet) {
      const lift = (f.d - this.pelvis) * this.w; if (Math.abs(f.dy) > .01) { q.setFromAxisAngle(UP, -f.dy * this.w); f.toe && B.setFromMatrixPosition(f.toe.matrixWorld); this.spin(f.ft, q); if (f.toe) { b.setFromMatrixPosition(f.toe.matrixWorld); R.copy(B).sub(b); R.y = 0; } else R.set(0, 0, 0); } else R.set(0, 0, 0);
      if (lift > .003 || f.off.lengthSq() > 9e-6 || R.lengthSq() > 9e-6) { T.setFromMatrixPosition(f.ft.matrixWorld).addScaledVector(f.off, this.w).add(R); T.y += Math.max(0, lift); this.limb(f, F); F.set(0, 0, 1).applyQuaternion(body.getWorldQuaternion(q)); }
      UP2.copy(UP).lerp(f.n, this.w * .85).normalize(); if (UP2.y < .998) { q.setFromUnitVectors(UP, UP2); this.spin(f.ft, q); }
    }
  }
  /** on a wall: brings palms and soles onto its real surface. f: direction into the wall, cast(point, reach) -> distance or null, plane: distance from the root at which the clips were drawn */
  touch(dt, weight, f, cast, plane = .42) {
    const o = this.actor.root.getWorldPosition(this._o ??= V()); for (const l of [...this.hands, ...this.feet]) {
      const tip = l.tip ?? l.toe ?? l.ft, back = l.tip ? .055 : .085; A.setFromMatrixPosition(tip.matrixWorld); const deep = (A.x - o.x) * f.x + (A.z - o.z) * f.z; let to = 0;
      if (weight > .01 && deep > plane - .20) { K.copy(A).addScaledVector(f, -.32); const d = cast(K, .75); if (d !== null) { const gap = d - .32 - (plane - deep); to = clamp(gap, -.16, .13) * weight * sm(plane - .20, plane - back - .02, deep); } }
      l.press = damp(l.press, to, 16, dt); if (Math.abs(l.press) > .004) { T.setFromMatrixPosition(l.ft.matrixWorld).addScaledVector(f, l.press); this.limb(l, l.tip ? null : b.copy(UP).multiplyScalar(.4).addScaledVector(f, 1)); }
    }
  }
  /** closes the right hand on the handle when the clip that plays was drawn with an empty hand */
  grip(dt, weight) {
    this.gw = damp(this.gw ?? 0, weight, 14, dt); if (this.gw < .02) return; const an = this.actor.anim, B = this.actor.bones; if (!this.fist) { const c = an.clips.get('c_idle'); if (!c) return; this.fist = ['fingers1_R', 'fingers2_R', 'thumb_R'].map(k => [B[k], c.hi.tracks.find(t => t.name === k + '.quaternion')]).filter(x => x[0] && x[1]).map(([bone, t]) => [bone, new THREE.Quaternion().fromArray(t.values)]); }
    for (const [bone, to] of this.fist) { const o = bone.quaternion; this.saved.unshift([bone, o.x, o.y, o.z, o.w]); o.slerp(to, this.gw); bone.updateMatrixWorld(true); }
  }
  /** chest and shoulders rise and fall; effort 0..1 makes it faster and deeper */
  breathe(dt, k = 1) {
    const { spine2, chest, clavicle_L: cl, clavicle_R: cr, neck } = this.actor.bones; if (!chest || !spine2) return; const e = this.effort; this.phase += dt * (1.5 + 3.6 * e); const s = Math.sin(this.phase) + .22 * Math.sin(this.phase * 2 + .8), m = k * (.004 + .016 * e); if (m < .0015) return; this.actor.body.getWorldQuaternion(q2); R.set(1, 0, 0).applyQuaternion(q2);
    this.spin(spine2, q.setFromAxisAngle(R, -s * m)); if (neck) this.spin(neck, q.setFromAxisAngle(R, s * m * .9)); F.set(0, 0, 1).applyQuaternion(q2); if (cl && cr) { this.spin(cl, q.setFromAxisAngle(F, s * m * 1.7)); this.spin(cr, q.setFromAxisAngle(F, -s * m * 1.7)); }
  }
  /** target: world point or null ; yaw: facing of the body. The head leads, the neck follows, the chest gives a little (this.chest). */
  look(dt, target, yaw, weight = 1) {
    const { neck, head, chest } = this.actor.bones; if (!neck || !head) return; if (this.breath > 0) this.breathe(dt, this.breath); let ty = 0, tp = 0, w = 0;
    if (target) { H.setFromMatrixPosition(head.matrixWorld); H.y += .1; a.copy(target).sub(H); const dy = wrap(Math.atan2(a.x, a.z) - yaw), lim = this.seen ? 2.3 : 1.9; this.seen = Math.abs(dy) < lim && a.lengthSq() > .09; if (this.seen) { ty = clamp(dy, -1.2, 1.2); tp = clamp(-Math.atan2(a.y, Math.hypot(a.x, a.z)), -.5, .6); w = weight; } } else this.seen = false;
    this.lw = damp(this.lw, w, 4.5, dt); if (w > .01) { spring(this.ly, ty, 8.5, dt); spring(this.lp, tp, 8.5, dt); } else { this.ly.v *= .8; this.lp.v *= .8; if (this.lw < .01) { this.ly.x = this.lp.x = 0; } } if (this.lw < .01) return; F.set(Math.cos(yaw), 0, -Math.sin(yaw)); const y = this.ly.x * this.lw, p = this.lp.x * this.lw, c = this.chest * sm(.25, .9, Math.abs(y)); b.set(Math.sin(yaw), 0, Math.cos(yaw));
    if (c > .01 && chest) this.spin(chest, q.setFromAxisAngle(UP, y * c)); this.spin(neck, q.setFromAxisAngle(UP, y * (.42 - c * .4)).multiply(q2.setFromAxisAngle(F, p * .4))); this.spin(head, q.setFromAxisAngle(UP, y * (.58 - c * .6)).multiply(q2.setFromAxisAngle(F, p * .6)).multiply(q2.setFromAxisAngle(b, clamp(this.ly.v, -2.5, 2.5) * .022 * this.lw)));
  }
}
