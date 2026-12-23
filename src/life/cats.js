// The cats: they sleep, sit, stretch, stroll around their place, trot after a calm traveller, run from noise, and love to be petted.
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { loadModel } from '../core/world.js';
import { actorMaterial } from '../render/materials.js';
import { Animator } from '../player/animator.js';
import { repaint } from './paint.js';
import { V, wrap, flat, yawTo, rand, clamp, damp, stand, Walker } from './walk.js';
const FAR = 60, WALK = .5, RUN = 2.4, UP = V(0, 1, 0), t1 = V(), q = new THREE.Quaternion(), qp = new THREE.Quaternion(), qw = new THREE.Quaternion();
/** other coats from the calico: 1 grey and white, 2 ginger and white. The eyes (green) are left alone */
function coat(k, r, g, b) { const m = Math.max(r, g, b), s = m > 0 ? (m - Math.min(r, g, b)) / m : 0; if (g > r) return [r, g, b]; if (k === 1) { const v = r * .30 + g * .55 + b * .15, a = clamp(s * 1.6, 0, 1); return [r + (v * .92 - r) * a, g + (v * .95 - g) * a, b + (v * 1.02 - b) * a]; } const d = clamp((.42 - m) / .16, 0, 1); return [r + (r * 1.6 + .36 - r) * d, g + (g * 1.2 + .17 - g) * d, b + (b + .02 - b) * d]; }
function dress(mesh, k) { if (k) repaint(mesh, 'cat' + k, /cat/.test(mesh.material.name) && !/skin/.test(mesh.material.name), (r, g, b) => coat(k, r, g, b), true); }

export class Cat {
  constructor(L, { pos, yaw, coat: c = 0, indoor = false }, i) { Object.assign(this, { L, G: L.G, W: L.G.world, i, coat: c, indoor, home: pos.clone(), homeYaw: yaw, eye: .28, name: 'chat', t: rand(3, 12), far: 999, acc: 0, state: 'sleep', trust: 0, lookW: 0, lookY: 0, size: rand(.94, 1.06) * 1.12 }); this.w = new Walker(this.G, pos.clone(), yaw, { r: .13, h: .42, turn: 7 }); this.pos = this.w.pos; this.target = { pos: V(), label: 'Chat', verb: 'Caresser', reach: 1.7, weight: -.3, enabled: true, run: P => this.pet(P) }; }
  get yaw() { return this.w.yaw; }
  async init() {
    const g = await loadModel('figures'), src = g?.scene.getObjectByName('cat'); this.root = new THREE.Group(); this.root.name = 'cat_' + this.i; this.G.scene.add(this.root); if (!src) { this.missing = true; return this; }
    this.body = SkeletonUtils.clone(src); this.root.add(this.body); this.root.scale.setScalar(this.size); this.bones = {}; this.body.traverse(o => { if (o.isBone) this.bones[o.name] = o; if (o.isMesh) { dress(o, this.coat); o.material = actorMaterial(o.material); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
    this.anim = new Animator(this.body, g.animations.filter(a => a.name.startsWith('cat_')), {}); this.rest(Math.random() < .55 ? 'sleep' : 'sit', 0); this.draw(1 / 60); return this;
  }
  rest(s, fade = .45) { this.state = s; this.w.stop(); this.w.speed = 0; this.anim.play('cat_' + s, { fade, loop: true, from: rand(3) }); this.t = s === 'sleep' ? rand(25, 60) : rand(7, 18); }
  /** gets up; a sleeper stretches first */
  rise(then) { if (this.state === 'sleep') { this.state = 'stretch'; this.anim.play('cat_stretch', { fade: .5, restart: true, loop: false }); this.next = then; } else then(); }
  stroll() { const o = this.home, p = this.pos; for (let k = 0; k < 12; k++) { const a = rand(6.283), d = rand(1, this.indoor ? 1.8 : 4), x = o.x + Math.sin(a) * d, z = o.z + Math.cos(a) * d; let y = p.y; const n = Math.ceil(flat(p, { x, z }) / .25); for (let s = 1; s <= n && y !== null; s++) y = stand(this.W, p.x + (x - p.x) * s / n, p.z + (z - p.z) * s / n, y, .16, .5, .22); if (y === null || !n) continue; this.state = 'walk'; this.pace = WALK; this.w.follow([V(x, y, z)], () => this.rest(Math.random() < .3 ? 'sleep' : 'sit')); return; } this.rest('sit'); }
  flee(from) { if (this.state === 'run' || this.indoor || this.petting) return; const a = yawTo(from, this.pos); for (let k = 0; k < 9; k++) { const b = a + (k % 2 ? 1 : -1) * k * .22, p = this.pos; let y = p.y, d = 0; for (; d < 6; d += .3) { const n = stand(this.W, p.x + Math.sin(b) * (d + .3), p.z + Math.cos(b) * (d + .3), y, .16, .5, .3); if (n === null) break; y = n; } if (d < 2) continue; this.state = 'run'; this.pace = RUN; this.trust = 0; this.w.follow([V(p.x + Math.sin(b) * d, y, p.z + Math.cos(b) * d)], () => { this.w.want = yawTo(this.pos, from); this.rest('sit', .25); this.t = rand(8, 14); this.shy = 12; }); return; } }

  pet(P) {
    if (this.petting || this.missing) return; const I = this.G.interact; this.w.stop(); this.w.want = yawTo(this.pos, P.pos); if (this.state !== 'sit' && this.state !== 'sleep') this.rest('sit', .3); this.petting = { t: 0 };
    const a = yawTo(this.pos, P.pos), side = -.08, r = .66, spot = V(this.pos.x + Math.sin(a) * r + Math.cos(a) * side, P.pos.y, this.pos.z + Math.cos(a) * r - Math.sin(a) * side), go = () => { const A = P.playAction('pet', { state: 'ground', move: 0, fade: .25, turn: this.pos.clone(), until: .9, onEvent: e => { if (e === 'touch') { this.wake = false; this.state = 'pet'; this.anim.play('cat_pet', { fade: .4, loop: true }); } if (e === 'touch') this.G.events.emit('pet', { cat: this }); }, onEnd: () => this.petted() }); if (!A) this.petted(); else this.petting.on = true; };
    if (this.state === 'sleep') this.rest('sit', .7); if (I?.approach) I.approach(P, spot, a + Math.PI, go, .14); else go();
  }
  petted() { const ok = this.state === 'pet'; this.petting = null; if (ok) { this.trust = 45; this.purr = 6; this.after = 2.2; } }

  update(dt) {
    if (this.missing) return; const P = this.G.player, C = this.G.camera, F = this.G.freeCam ? t1.set(...this.G.freeCam.pos) : P?.pos ?? C.position; this.far = this.pos.distanceTo(F); const e = C.matrixWorld.elements, ahead = -((this.pos.x - C.position.x) * e[8] + (this.pos.y - C.position.y) * e[9] + (this.pos.z - C.position.z) * e[10]), on = this.far < FAR && (ahead > -1 || this.far < 4); this.root.visible = on; this.target.enabled = this.far < 4 && !this.petting && this.state !== 'run'; if (this.far > FAR) return;
    this.acc += dt; if (this.acc < (this.far > 22 || !on ? .08 : 0)) return; dt = Math.min(this.acc, .15); this.acc = 0; this.shy = Math.max(0, (this.shy ?? 0) - dt); this.trust = Math.max(0, this.trust - dt); this.think(dt, P); this.w.update(dt, this.pace ?? WALK); if (!this.w.moving && (this.state === 'sit' || this.state === 'pet')) this.w.yaw += 0; this.draw(dt);
  }
  think(dt, P) {
    const d = P ? this.pos.distanceTo(P.pos) : 99, A = this.anim, S = this.state; this.t -= dt; if (this.petting) { if ((this.petting.t += dt) > (this.petting.on ? 7 : 4.5)) this.petted(); else { if (P) { this.w.want = yawTo(this.pos, P.pos); if (this.petting.on) { const f = Math.sin(P.yaw), g = Math.cos(P.yaw), k = 1 - Math.exp(-5 * dt); this.pos.x += (P.pos.x + f * .66 - g * .10 - this.pos.x) * k; this.pos.z += (P.pos.z + g * .66 + f * .10 - this.pos.z) * k; } } return; } }
    if (S === 'pet') { if ((this.after -= dt) < 0) this.rest('sit', .5); return; } if (S === 'stretch') { if (A.top()?.done) { const f = this.next; this.next = null; f ? f() : this.rest('sit'); } return; }
    if (P && d < 4.5 && (P.speed ?? 0) > 4.6 && S !== 'sleep') return this.flee(P.pos); const calm = P && !P.dead && !P.armed && (P.speed ?? 0) < 3 && !this.G.combat?.active;
    if (S === 'follow') { const g = flat(this.pos, P.pos), lost = !calm || g > 9 || flat(this.pos, this.home) > 16 || (this.ft -= dt) < 0 || Math.abs(P.pos.y - this.pos.y) > 1.6; if (lost) { this.home2 = null; return this.rest('sit'); }
      if (g > 1.5) { if (!this.w.moving || (this.rt = (this.rt ?? 0) - dt) < 0) { this.rt = .4; const a = yawTo(P.pos, this.pos), to = V(P.pos.x + Math.sin(a) * 1.05, P.pos.y, P.pos.z + Math.cos(a) * 1.05); this.w.follow([to], () => {}); } this.pace = g > 3 ? 1.9 : clamp(g * .45, .5, .95); if (this.sitting) { this.sitting = false; } } else { this.w.stop(); this.w.want = yawTo(this.pos, P.pos); if (!this.sitting) { this.sitting = true; A.play('cat_sit', { fade: .45, loop: true }); if (Math.random() < .5) this.G.events.emit('meow', { cat: this, pos: this.pos }); } } return; }
    if (calm && !this.indoor && !this.shy && (S === 'sit' || S === 'walk') && d < 5 && d > 1.9 && Math.random() < dt * (this.trust ? .9 : .10)) { this.state = 'follow'; this.sitting = false; this.ft = this.trust ? rand(20, 34) : rand(8, 14); return; }
    if (S === 'sit') { if (P && d < 2.6 && calm) this.w.want = yawTo(this.pos, P.pos); if (this.t < 0) { const night = (this.G.sky?.night ?? 0) > .6; if (flat(this.pos, this.home) > 5) return this.back(); Math.random() < (night ? .6 : .3) ? this.rest('sleep', .8) : this.stroll(); } } else if (S === 'sleep') { if (this.t < 0 || (P && d < 1.6 && (P.speed ?? 0) > 3.2)) this.rise(() => this.stroll()); }
  }
  back() { this.state = 'walk'; this.pace = .8; this.w.go(this.home, ok => { if (!ok && this.far > 25) { this.pos.copy(this.home); } this.w.want = this.homeYaw; this.rest('sit'); }, { near: .5, max: 1600, r: .16, h: .5 }); }
  draw(dt) {
    const A = this.anim, v = this.w.speed, mv = this.state === 'walk' || this.state === 'run' || (this.state === 'follow' && !this.sitting); if (this.saved) { this.bones.head.quaternion.copy(this.saved); this.saved = null; }
    if (mv) { const k = clamp((v - .9) / .9, 0, 1), s = this.size; if (v > .06) A.blend('go', [{ name: 'cat_walk', w: 1 - k }, { name: 'cat_run', w: k }], { rate: (1 - k) * v / (.36 * s) + k * v / (.96 * s), fade: .25 }); else if (A.current !== 'go') A.play('cat_sit', { loop: true, fade: .4 }); else A.top().speed = .15; }
    const r = this.root, n = this.W.col.normal(this.pos.x, this.pos.z, t1), onGround = Math.abs(this.W.height(this.pos.x, this.pos.z) - this.pos.y) < .08; r.position.copy(this.pos); r.rotation.set(0, this.w.yaw, 0); if (onGround) { q.setFromUnitVectors(UP, n.lerp(UP, .25).normalize()); r.quaternion.premultiply(q); } A.update(dt);
    const P = this.G.player, h = this.bones.head; let y = 0, w = 0; if (P && h && (this.state === 'sit' || this.state === 'follow') && this.far < 6) { const a = wrap(yawTo(this.pos, P.pos) - this.w.yaw); if (Math.abs(a) < 1.9) { y = clamp(a, -1.05, 1.05); w = .85; } } this.lookW = damp(this.lookW, w, 4, dt); this.lookY = damp(this.lookY, y, 6, dt);
    if (h && this.lookW > .02) { r.updateMatrixWorld(true); this.saved = h.quaternion.clone(); const up = w ? Math.min(.45, .9 / Math.max(1, this.far)) : 0; this.lookP = damp(this.lookP ?? 0, up, 5, dt); q.setFromAxisAngle(UP, this.lookY * this.lookW).multiply(qp.setFromAxisAngle(t1.set(Math.cos(this.w.yaw), 0, -Math.sin(this.w.yaw)), -this.lookP * this.lookW)); h.getWorldQuaternion(qw).premultiply(q); h.parent.getWorldQuaternion(qp).invert(); h.quaternion.copy(qp.multiply(qw)); }
    this.target.pos.set(this.pos.x, this.pos.y + .3, this.pos.z);
  }
}
