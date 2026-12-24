// Third person camera over the right shoulder: free orbit, wheel zoom, quick to avoid walls and slow to come back, lower and closer in houses, wider when running or high up, lock-on framing.
import * as THREE from 'three';
import { rightOf } from './parkour.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const R = .2, SIDES = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [.7, .7], [-.7, .7]];
export class PlayerCamera {
  constructor(G, P) {
    this.G = G; this.P = P; this.zoom = 1; this.zoomTo = 1; this.dist = 2.3; this.free = 2.3; this.side = .56; this.high = 1.5; this.fov = 55; this.pivot = V(); this.look = V(); this.idle = 9; this.shakeT = 0; this.shakeA = 0; this.first = true; this.blend = 0; this.from = V(); this.fromQ = new THREE.Quaternion(); this.roomK = 0; this.lockK = 0; this.slip = 0; this.slipTo = 0; this.shoulder = 1; this.long = this.extra = this.stillT = 0; this.calm = matchMedia('(prefers-reduced-motion: reduce)');
    G.events.on('state', ({ from, to }) => { if (from === 'title' && to === 'play' && !G.test) { this.blend = 1; this.from.copy(G.camera.position); this.fromQ.copy(G.camera.quaternion); } });
  }
  /** strength .05 (light) .. .4 (heavy) */
  shake(a) { this.shakeA = Math.max(this.shakeA, a); this.shakeT = 0; }
  snap() { this.first = true; }
  /** on a wall with the lens turned to the void there is no room behind the hero: the camera goes round to the nearest side with room */
  swerve(climb, cp, sp, dt) {
    const { P, G } = this; if (climb && P.state !== 'mantle') {
      const eye = V(P.pos.x, P.pos.y + 1.5, P.pos.z), room = o => { const a = P.camYaw + o, h = G.world.col.raycast(eye, V(Math.sin(a) * cp, sp, Math.cos(a) * cp), 3, { terrain: true }); return h ? h.distance : 3; };
      if (room(this.slipTo) < 1.9 || this.slipTo) { let to = 0; if (room(0) < 1.9) { let best = -9; for (const o of [.5, -.5, .9, -.9, 1.3, -1.3, 1.7, -1.7]) { const v = Math.min(room(o), 2.2) - Math.abs(o) * .35 - Math.abs(o - this.slipTo) * .25; if (v > best) { best = v; to = o; } } } this.slipTo = to; }
    } else if (!climb) this.slipTo = 0;
    this.slip = this.first ? this.slipTo : damp(this.slip, this.slipTo, climb ? 7 : 3.5, dt); return Math.abs(this.slip) < .002 ? 0 : this.slip;
  }
  // locked on: the lens stands to one side so that the hero never hides his opponent; it goes to the other side when a wall is in the way
  duelSide(line, dt) {
    const { P, G } = this, eye = V(P.pos.x, P.pos.y + 1.5, P.pos.z);
    if ((this.duelT = (this.duelT ?? 0) - dt) <= 0) {
      this.duelT = .15; const room = o => { const y = line + o, d = V(Math.sin(y) * 3 + Math.cos(y) * .56, .5, Math.cos(y) * 3 - Math.sin(y) * .56), l = d.length(); return G.world.col.raycast(eye, d.divideScalar(l), l, { terrain: true })?.distance ?? l; };
      const r = room(.3), l = room(-.45), left = this.duelLeft ?? false, want = left ? !(r > 2.9 || r > l + .3) : r < 2.4 && l > r + .5;
      this.duelN = want !== left ? (this.duelN ?? 0) + 1 : 0; if (this.duelN >= 3) { this.duelLeft = want; this.duelN = 0; }
    }
    return this.duelO = damp(this.duelO ?? .3, this.duelLeft ? -.45 : .3, 3, dt);
  }
  update(dt) {
    const { G, P } = this, I = G.input, S = G.settings, cam = G.camera, sens = .0022 * (S.sensitivity ?? 1), mx = I.mx * sens, my = I.my * sens * .8 * (S.invertY ? -1 : 1); if (mx || my) this.idle = 0; else this.idle += dt;
    if (I.wheel) this.zoomTo = Math.min(1.9, Math.max(.55, this.zoomTo * Math.pow(1.13, Math.sign(I.wheel)))); this.zoom = damp(this.zoom, this.zoomTo, 9, dt);
    P.camYaw -= mx; P.camPitch += my;
    const T = P.lockTarget, tp = T?.pos ?? (T?.isVector3 ? T : null); this.lockK = damp(this.lockK, tp ? 1 : 0, 5, dt);
    if (tp) { const dx = tp.x - P.pos.x, dz = tp.z - P.pos.z, d = Math.hypot(dx, dz); if (d > .3) P.camYaw += wrap(Math.atan2(-dx, -dz) + this.duelSide(Math.atan2(-dx, -dz), dt) - P.camYaw) * (1 - Math.exp(-(this.idle > .25 ? 6 : 1.5) * dt)); const want = Math.min(.5, Math.max(-.15, .2 - (tp.y - P.pos.y) / Math.max(2, d) * .6)); if (this.idle > .4) P.camPitch = damp(P.camPitch, want, 2.5, dt); }
    else if (this.idle > 1.1 && P.speed > 2 && P.state === 'ground') { const side = -Math.sin(P.moveYaw - P.camYaw); P.camYaw -= side * Math.min(1, (this.idle - 1.1) * .8) * .55 * dt; }   // drifts behind the hero when the mouse rests
    P.camYaw = wrap(P.camYaw); P.camPitch = Math.min(1.25, Math.max(-.95, P.camPitch));

    const climb = P.state === 'climb' || P.state === 'hang' || P.state === 'mantle', room = P.room ? 1 : 0; this.roomK = damp(this.roomK, room, 3, dt); const rk = this.roomK, run = Math.min(1, Math.max(0, (P.speed - 4) / 3)), above = Math.min(1, Math.max(0, (P.pos.y - G.world.height(P.pos.x, P.pos.z) - 2.5) / 8));
    const rest = P.state === 'ground' && P.speed < .3 && !tp && !room && !this.calm.matches && !G.render?.look?.covered(3.12); this.stillT = rest ? this.stillT + dt : 0; this.long = this.first ? 0 : damp(this.long, this.stillT > .8 ? 1 : 0, rest ? .9 : 3.2, dt); this.extra = this.first ? 0 : damp(this.extra, this.long * .82, 3.2, dt);
    const want = (2.3 + this.long * .82 + run * .65 + (climb ? 1.15 : 0) + above * 1.1 + this.lockK * .75) * (1 - rk * .16) * (rk > .5 ? Math.min(1.1, this.zoom) : this.zoom); this.free = damp(this.free, want, 3.2, dt);
    this.side = damp(this.side, climb ? .2 : P.state === 'swim' ? .25 : .56 - rk * .14 - run * .1, 4, dt); this.high = damp(this.high, P.state === 'swim' ? 1.62 : P.state === 'sit' ? 1.05 : P.state === 'roll' ? 1.25 : P.state === 'dead' ? .8 : 1.5 - rk * .04, P.state === 'roll' ? 8 : 5, dt);
    const pitch = P.camPitch - this.long * .112 * Math.min(1, Math.max(0, (P.camPitch + .1) / .15)), cp = Math.cos(pitch), sp = Math.sin(pitch), yaw = P.camYaw + this.swerve(climb, cp, sp, dt), back = V(Math.sin(yaw) * cp, sp, Math.cos(yaw) * cp), fwd = V(-Math.sin(yaw), 0, -Math.cos(yaw)), right = rightOf(fwd);
    // the point the camera turns around follows the body with a short delay; sideways motion leads a little
    const goal = V(P.pos.x, P.pos.y + P.visY, P.pos.z), fast = P.state === 'air' || P.state === 'mantle'; if (this.first) { this.pivot.copy(goal); this.free = want; this.look.set(0, 0, 0); } const kx = 1 - Math.exp(-(climb ? 13 : 14) * dt), ky = 1 - Math.exp(-(fast ? 11 : 13) * dt); this.pivot.x += (goal.x - this.pivot.x) * kx; this.pivot.z += (goal.z - this.pivot.z) * kx; this.pivot.y += (goal.y - this.pivot.y) * ky;
    if (this.pivot.distanceTo(goal) > 1.6) this.pivot.sub(goal).setLength(1.6).add(goal);
    this.look.x = damp(this.look.x, P.vel.x * .09, 3, dt); this.look.z = damp(this.look.z, P.vel.z * .09, 3, dt); const lead = right.dot(this.look);
    const col = G.world.col, eyeC = V(this.pivot.x, this.pivot.y + this.high, this.pivot.z), full = this.side + lead;
    const shifted = k => { const e = eyeC.clone(), sh = right.clone().multiplyScalar(full * k), l = sh.length(); if (l > .01) { sh.divideScalar(l); const h = col.raycast(e, sh, l + R, { terrain: true }); e.addScaledVector(sh, h ? Math.max(0, h.distance - R) : l); } return e; };
    // sphere cast made of a few parallel rays
    const u = V(0, 1, 0), camUp = u.clone().addScaledVector(back, -back.y).normalize(), o = V();
    const cast = e => { let d = this.free; for (const [i, j] of SIDES) { o.copy(e).addScaledVector(right, i * R).addScaledVector(camUp, j * R); if (i || j) { const s = o.clone().sub(e), l = s.length(), h = col.raycast(e, s.divideScalar(l), l, { terrain: true }); if (h) continue; } const h = col.raycast(o, back, this.free + R, { terrain: true }); if (h) d = Math.min(d, Math.max(.25, h.distance - R * (i || j ? .6 : 1))); } return d; };
    let eye = shifted(this.shoulder), d = cast(eye), to = 1;
    if (d < this.free * .85 || this.shoulder < .98) {
      // a lone post must not pull the lens onto the hero: look past it when both sides are open, or slide behind the back when only the shoulder is blocked
      const end = eyeC.clone().addScaledVector(back, this.free), l = end.clone().addScaledVector(right, -.75), r = end.clone().addScaledVector(right, .75);
      if (col.clear(eyeC, l) && col.clear(eyeC, r) && col.clear(l, r)) d = this.free;
      else { const mid = cast(eyeC), side = this.shoulder > .98 ? d : cast(shifted(1)); if (side < this.free * .85 && mid > side + .4) { to = 0; d = Math.max(d, mid); } }
    }
    this.shoulder = this.first ? to : damp(this.shoulder, to, to ? 3 : 14, dt);
    this.dist = this.first ? d : d < this.dist ? damp(this.dist, d, 38, dt) : damp(this.dist, d, 4.5, dt); this.dist = Math.min(this.dist, d + .12);
    const pos = eye.clone().addScaledVector(back, this.dist), floor = Math.max(G.world.height(pos.x, pos.z) + .22, G.world.water + .18); if (pos.y < floor) pos.y = floor;
    // near the camera the hero would fill the view: he fades out through visibility
    const near = this.dist < .55; if (near !== this.hidden) { this.hidden = near; P.actor?.show(!near); }
    if (this.shakeA > .001) { this.shakeT += dt; const s = this.shakeA, t = this.shakeT * 38; pos.addScaledVector(right, Math.sin(t) * s * .22).addScaledVector(camUp, Math.sin(t * 1.31 + 1) * s * .22); this.shakeA *= Math.exp(-7 * dt); }
    cam.position.copy(pos); const aim = eye.clone().addScaledVector(back, -6); if (tp && this.lockK > .01) aim.lerp(V((tp.x + P.pos.x) / 2 + right.x * .3, (tp.y + P.pos.y) / 2 + 1.15, (tp.z + P.pos.z) / 2 + right.z * .3), this.lockK * .55); cam.up.set(0, 1, 0); cam.lookAt(aim);
    const fov = 55 + run * 6 + above * 2 - this.lockK * 2; this.fov = damp(this.fov, fov, 4, dt); const pull = Math.min(1.356, Math.max(1, Math.min(this.dist / (2.3 * this.zoom), 1 + this.extra / 2.3))), long = Math.atan(Math.tan(this.fov * .0087266) / pull) / .0087266; if (Math.abs(cam.fov - long) > .02) { cam.fov = long; cam.updateProjectionMatrix(); }
    if (this.blend > 0) { this.blend = Math.max(0, this.blend - dt / 1.6); const e = this.blend * this.blend * (3 - 2 * this.blend); cam.position.lerp(this.from, e); cam.quaternion.slerp(this.fromQ, e); }
    cam.updateMatrixWorld(); this.first = false;
  }
}
